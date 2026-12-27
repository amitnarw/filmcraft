/**
 * frameClock.ts — deterministic, frame-pure timing helpers for Remotion + Three.js.
 *
 * Film 003 needs (03-zack-picture-motion §5, P0.1/P1.4/P2):
 *   - every scene state is a pure function of the Remotion frame (no clocks, no Math.random);
 *   - fast continuous reframes: cut-free "snap" moves that start hard and settle without a cut;
 *   - short motion-blur bursts on snap windows only (4 sub-frames, 180 deg shutter);
 *   - seeded, smooth drift for a living-camera feel without per-frame noise pops;
 *   - cubic / expo / back eases reused by every camera path.
 *
 * Clean-room implementation. No external dependencies (safe to import anywhere).
 */

export const DEFAULT_FPS = 30;

export type Vec3 = readonly [number, number, number];
export type Ease = (u: number) => number;

/* ------------------------------------------------------------------ */
/* scalar helpers                                                      */
/* ------------------------------------------------------------------ */

export const clamp = (x: number, lo = 0, hi = 1): number => (x < lo ? lo : x > hi ? hi : x);
export const clamp01 = (x: number): number => clamp(x, 0, 1);
export const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;
export const smoothstep = (edge0: number, edge1: number, x: number): number => {
  const t = clamp01((x - edge0) / (edge1 - edge0 || 1e-9));
  return t * t * (3 - 2 * t);
};

export const lerpVec3 = (a: Vec3, b: Vec3, t: number): Vec3 => [
  lerp(a[0], b[0], t),
  lerp(a[1], b[1], t),
  lerp(a[2], b[2], t),
];

/* ------------------------------------------------------------------ */
/* seeded randomness (never Math.random)                               */
/* ------------------------------------------------------------------ */

/** Mulberry32: tiny, fast, deterministic 32-bit PRNG. Returns floats in [0, 1). */
export function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Stateless 3-input integer hash -> float in [0, 1). Same inputs, same output, any machine. */
export function hash32(a: number, b = 0, c = 0): number {
  let h = (a | 0) ^ Math.imul(b | 0, 0x9e3779b1) ^ Math.imul(c | 0, 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 16), 0x7feb352d);
  h = Math.imul(h ^ (h >>> 15), 0x846ca68b);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

/** Deterministic jitter in [-1, 1) keyed by (seed, frame, channel). */
export const seededJitter = (seed: number, frame: number, channel = 0): number =>
  hash32(seed, frame, channel) * 2 - 1;

/** Jitter vector in [-amp, +amp] per axis. */
export const jitterVec3 = (seed: number, frame: number, amp: Vec3, channel = 0): Vec3 => [
  seededJitter(seed, frame, channel) * amp[0],
  seededJitter(seed, frame, channel + 1) * amp[1],
  seededJitter(seed, frame, channel + 2) * amp[2],
];

/** 1D value noise in [0, 1): smooth interpolation between hashed integer lattice points. */
export function valueNoise1D(seed: number, x: number): number {
  const i = Math.floor(x);
  const f = x - i;
  const u = f * f * (3 - 2 * f);
  return lerp(hash32(seed, i), hash32(seed, i + 1), u);
}

export interface DriftOptions {
  /** Output amplitude in the caller's units (default 1). */
  amp?: number;
  /** Base frequency in Hz. House drift: 0.1-0.3 Hz (03 §5 P0.1). Default 0.2. */
  hz?: number;
  fps?: number;
  channel?: number;
}

/**
 * Smooth seeded drift in [-amp, +amp]: two octaves of value noise sampled at frame time.
 * Use for 0.3-0.8 deg heading wobble / 0.5-1% dolly breathing (03 §5 P0.1). Because it is a
 * function of frame time (not accumulated deltas) it is identical at any render order.
 */
export function smoothJitter(seed: number, frame: number, opts: DriftOptions = {}): number {
  const { amp = 1, hz = 0.2, fps = DEFAULT_FPS, channel = 0 } = opts;
  const x = frameToSeconds(frame, fps) * hz;
  const a = valueNoise1D(seed + channel * 101, x);
  const b = valueNoise1D(seed + channel * 101 + 17, x * 2.137 + 5.2);
  return (((a + 0.5 * b) / 1.5) * 2 - 1) * amp;
}

/* ------------------------------------------------------------------ */
/* frame <-> time                                                      */
/* ------------------------------------------------------------------ */

export const frameToSeconds = (frame: number, fps = DEFAULT_FPS): number => frame / fps;
export const secondsToFrame = (seconds: number, fps = DEFAULT_FPS): number => Math.round(seconds * fps);
/** Frame local to a <Sequence from={start}>: pass the absolute Remotion frame. */
export const localFrame = (frame: number, sequenceStart: number): number => frame - sequenceStart;

/* ------------------------------------------------------------------ */
/* shutter sampling + sub-frame accumulation (motion blur)             */
/* ------------------------------------------------------------------ */

export interface ShutterOptions {
  fps?: number;
  /** Sub-frames per output frame. 4 is the Film 003 budget (only on snap windows). */
  samples?: number;
  /** Shutter as a fraction of the frame interval: 0.5 = 180 deg, 0.25 = fast snap. */
  shutter?: number;
}

export interface ShutterSample {
  /** Absolute scene time in seconds to draw this sub-frame at. */
  time: number;
  /** Box-filter weight; all samples sum to 1. */
  weight: number;
}

/**
 * Centred open-shutter sampling: sub-frames span [t - span/2, t + span/2] with
 * span = shutter / fps, matching a physical 180-degree shutter. Pure function of frame.
 */
export function shutterSamples(frame: number, opts: ShutterOptions = {}): ShutterSample[] {
  const { fps = DEFAULT_FPS, samples = 4, shutter = 0.5 } = opts;
  const n = Math.max(1, Math.round(samples));
  const s = clamp(shutter, 0, 1);
  const t = frameToSeconds(frame, fps);
  const span = s / fps;
  const out: ShutterSample[] = [];
  for (let k = 0; k < n; k++) {
    const time = n === 1 || span === 0 ? t : t + ((k + 0.5) / n - 0.5) * span;
    out.push({ time, weight: 1 / n });
  }
  return out;
}

/** Convenience: just the sub-frame times (no weights). */
export const shutterSampleTimes = (frame: number, opts: ShutterOptions = {}): number[] =>
  shutterSamples(frame, opts).map((s) => s.time);

/**
 * Fixed-step sampling helper for analytic/explosion/flow bursts:
 * `count` times starting at `startTime` spaced by `step` seconds, centred on the frame.
 */
export function fixedSteps(startTime: number, step: number, count: number): number[] {
  const n = Math.max(1, Math.floor(count));
  const out: number[] = [];
  const offset = ((n - 1) / 2) * step;
  for (let k = 0; k < n; k++) out.push(startTime + k * step - offset);
  return out;
}

/**
 * Integer premultiplied RGBA8 accumulator for sub-frame motion blur.
 * Feed it raw readbacks (e.g. gl.readPixels) of each sub-frame, then call finish().
 * Accumulating in 32-bit integers avoids the banding of 8-bit canvas averaging.
 */
export class SubframeAccumulator {
  readonly width: number;
  readonly height: number;
  readonly pixels: number;
  private readonly rgb: Uint32Array;
  private readonly alpha: Uint32Array;
  private added = 0;

  constructor(width: number, height: number) {
    this.width = width;
    this.height = height;
    this.pixels = width * height;
    this.rgb = new Uint32Array(this.pixels * 3);
    this.alpha = new Uint32Array(this.pixels);
  }

  get samples(): number {
    return this.added;
  }

  reset(): void {
    this.rgb.fill(0);
    this.alpha.fill(0);
    this.added = 0;
  }

  /**
   * Add one RGBA8 buffer (length width*height*4). `flipY: true` treats the source as
   * bottom-up (WebGL readPixels order) and writes the result top-down (ImageData order).
   */
  add(rgba: Uint8Array | Uint8ClampedArray, opts: { flipY?: boolean } = {}): void {
    const { width: w, height: h, rgb, alpha } = this;
    if (rgba.length < this.pixels * 4) throw new Error('SubframeAccumulator.add: buffer too small');
    const flip = opts.flipY ?? false;
    for (let y = 0; y < h; y++) {
      const sy = flip ? h - 1 - y : y;
      let q = sy * w * 4;
      let p = y * w;
      for (let x = 0; x < w; x++, p++, q += 4) {
        const a = rgba[q + 3];
        if (a === 0) continue;
        rgb[p * 3] += rgba[q] * a;
        rgb[p * 3 + 1] += rgba[q + 1] * a;
        rgb[p * 3 + 2] += rgba[q + 2] * a;
        alpha[p] += a;
      }
    }
    this.added++;
  }

  /** Straight-alpha average, top-down rows. `out` defaults to a fresh Uint8ClampedArray. */
  finish(out: Uint8ClampedArray = new Uint8ClampedArray(this.pixels * 4)): Uint8ClampedArray {
    const n = Math.max(1, this.added);
    const { rgb, alpha } = this;
    for (let p = 0, q = 0; p < this.pixels; p++, q += 4) {
      const aSum = alpha[p];
      if (aSum === 0) {
        out[q] = out[q + 1] = out[q + 2] = out[q + 3] = 0;
        continue;
      }
      out[q] = Math.round(rgb[p * 3] / aSum);
      out[q + 1] = Math.round(rgb[p * 3 + 1] / aSum);
      out[q + 2] = Math.round(rgb[p * 3 + 2] / aSum);
      out[q + 3] = Math.round(aSum / n);
    }
    return out;
  }
}

/* ------------------------------------------------------------------ */
/* easing functions (cubic / expo / back)                              */
/* ------------------------------------------------------------------ */

export const easeInCubic: Ease = (u) => u * u * u;
export const easeOutCubic: Ease = (u) => 1 - Math.pow(1 - u, 3);
export const easeInOutCubic: Ease = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);

export const easeInExpo: Ease = (u) => (u <= 0 ? 0 : Math.pow(2, 10 * u - 10));
export const easeOutExpo: Ease = (u) => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * u));
export const easeInOutExpo: Ease = (u) =>
  u <= 0 ? 0 : u >= 1 ? 1 : u < 0.5 ? Math.pow(2, 20 * u - 10) / 2 : (2 - Math.pow(2, -20 * u + 10)) / 2;

const BACK_C1 = 1.70158;
const BACK_C2 = BACK_C1 * 1.525;
const BACK_C3 = BACK_C1 + 1;
export const easeInBack: Ease = (u) => BACK_C3 * u * u * u - BACK_C1 * u * u;
export const easeOutBack: Ease = (u) => 1 + BACK_C3 * Math.pow(u - 1, 3) + BACK_C1 * Math.pow(u - 1, 2);
export const easeInOutBack: Ease = (u) =>
  u < 0.5
    ? (Math.pow(2 * u, 2) * ((BACK_C2 + 1) * 2 * u - BACK_C2)) / 2
    : (Math.pow(2 * u - 2, 2) * ((BACK_C2 + 1) * (u * 2 - 2) + BACK_C2) + 2) / 2;

/**
 * Fast-start, hard-settle curve (quintic out). Good default for snap reframes where the
 * composition change should read in the first ~6 frames and settle over the rest.
 */
export const easeOutQuint: Ease = (u) => 1 - Math.pow(1 - u, 5);

/* ------------------------------------------------------------------ */
/* snapReframe: cut-free camera "snap" interpolation                   */
/* ------------------------------------------------------------------ */

/** Minimal camera pose. target is the look-at point; roll is radians about the view axis. */
export interface CameraPose {
  position: Vec3;
  target: Vec3;
  /** Vertical field of view in degrees. */
  fov?: number;
  roll?: number;
}

export interface SnapReframeOptions {
  /** Progress warp. Default easeOutQuint (fast attack, clean settle). */
  ease?: Ease;
  /**
   * Overshoot pulse as a fraction of the move distance. The pose travels past the target
   * early (looks like a whip/snap) then returns exactly to `to` at u = 1. Default 0.035.
   */
  overshoot?: number;
  /** Sideways arc in world units at the snap peak (lateral whip). Default 0.
   *  Signed: positive = camera-right relative to the from->to travel direction. */
  whip?: number;
  /** Peak roll kick in radians at the snap (normalised so the peak equals this value); always returns to the target roll. Default 0. */
  rollKick?: number;
}

const cmpPose = (p: Partial<CameraPose>): Required<CameraPose> => ({
  position: p.position ?? [0, 0, 0],
  target: p.target ?? [0, 0, 0],
  fov: p.fov ?? 40,
  roll: p.roll ?? 0,
});

/**
 * Cut-free reframe: interpolate from one camera pose to another with a snap pulse and
 * optional lateral whip / roll kick. Guarantees exact endpoints at u=0 (from) and u=1 (to)
 * and never mutates its inputs. Pure in u, so it is safe to drive from frameClock.
 *
 * Usage inside a per-frame camera rig:
 *   const pose = snapReframe(A, B, clamp01((t - 5.1) / 0.6), { overshoot: 0.04, whip: 0.25 });
 *   camera.position.set(...pose.position); camera.lookAt(...pose.target);
 */
export function snapReframe(from: CameraPose, to: CameraPose, u: number, opts: SnapReframeOptions = {}): CameraPose {
  const { ease = easeOutQuint, overshoot = 0.035, whip = 0, rollKick = 0 } = opts;
  const a = cmpPose(from);
  const b = cmpPose(to);
  const p = clamp01(u);
  if (p <= 0) return { position: [...a.position], target: [...a.target], fov: a.fov, roll: a.roll };
  if (p >= 1) return { position: [...b.position], target: [...b.target], fov: b.fov, roll: b.roll };

  const e = ease(p);
  // Secondary pulse: 0 at both ends, peaks at ~u=0.3 (fast snap attack), normalised to peak ~1
  // so `overshoot` is roughly the extra fraction of the move past the target.
  const drive = (Math.sin(Math.PI * Math.pow(p, 0.55)) * Math.pow(1 - p, 0.35)) / 0.88;
  const travel = e + overshoot * drive;

  const dx = b.position[0] - a.position[0];
  const dy = b.position[1] - a.position[1];
  const dz = b.position[2] - a.position[2];
  const len = Math.hypot(dx, dz) || 1;
  // Camera-right in the ground plane for a viewer looking along (dx, dz).
  const rx = dz / len;
  const rz = -dx / len;
  const side = whip * drive;
  // Normalised 0 -> peak(1) -> 0 roll envelope, so rollKick is the peak in radians.
  const kick = (Math.sin(Math.PI * Math.pow(p, 0.6)) * (1 - p)) / 0.7;

  const pos = (t: number): Vec3 => [
    lerp(a.position[0], b.position[0], t) + rx * side,
    lerp(a.position[1], b.position[1], t),
    lerp(a.position[2], b.position[2], t) + rz * side,
  ];
  return {
    position: pos(travel),
    // Aim leads slightly less than position so the snap reads as a move, not only a zoom.
    target: lerpVec3(a.target, b.target, e + overshoot * 0.6 * drive),
    fov: lerp(a.fov, b.fov, e),
    roll: lerp(a.roll, b.roll, e) + rollKick * kick,
  };
}
