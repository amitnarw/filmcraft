/**
 * weather.ts - deterministic atmosphere helpers for Filmcraft Three.js/Remotion.
 *
 * Clean-room implementation of 2026-12-27 craft rulebook rules 21-30:
 *   - one shared wind signal drives rain slant/sway/cloud/mist/wetness/pours;
 *   - clocks use two or three incommensurate sines, never one;
 *   - rain is built in three depth layers with depth-dependent speed/length;
 *   - splashes suit their catch surface: rings on water/puddles, puffs on
 *     roofs, beads on dry stone;
 *   - reflections copy only lit things; motes only where light falls; clouds
 *     cross the moon;
 *   - fog ends before the far plane so objects dissolve before culling;
 *   - ray-marched sky runs at reduced internal resolution with temporal
 *     history OFF (history is nondeterministic; the "we do not" list bans it).
 *
 * Pure closed-form functions of Remotion time/frame + seeded hashes.  All
 * constants are STARTING VALUES from the rulebook, not calibrated gates.
 * Opt-in module; not wired into any current film project.
 */
import { clamp01, hash32 } from './frameClock';

const TAU = Math.PI * 2;

export const WEATHER_STARTING = {
  wind: {
    /** Incommensurate frequencies, Hz; never a single sine. */
    frequenciesHz: [0.131, 0.317, 0.713] as const,
    amplitudes: [0.55, 0.3, 0.15] as const,
    baseDirectionDeg: 12,
    directionSwingDeg: 22,
  },
  rain: {
    /** Starting particle counts (research rule 24). */
    drops: 640,
    beads: 460,
    rings: 180,
    baseSlantDeg: 8,
    gustSlantAddDeg: 14,
  },
  fog: {
    /** Fog ends at least this fraction of the far plane before it. */
    farMarginFraction: 0.08,
    farMarginMinM: 1,
  },
  atmosphere: {
    /** Sky pass share of screen side (0.3-0.75); reduced internal resolution. */
    skyShareMin: 0.3,
    skyShareMax: 0.75,
    skyShareDefault: 0.5,
    /** History-dependent temporal accumulation is forbidden by house rule. */
    temporalHistory: false,
    depthCardSoftnessM: 16,
    noiseSize: 64,
    depthAwareOcclusion: true,
    resetHistoryOnCuts: true,
  },
} as const;

/* ------------------------------------------------------------------ */
/* one shared wind signal                                              */
/* ------------------------------------------------------------------ */

export interface WindSample {
  /** Signed wind in [-1, 1]. */
  value: number;
  /** Gust in [0, 1] (0 calm, 1 strongest gust). */
  gust: number;
  /** Direction in degrees: base direction plus swing from the same signal. */
  directionDeg: number;
}

export interface WindOptions {
  seed?: number;
  frequenciesHz?: readonly number[];
  amplitudes?: readonly number[];
  baseDirectionDeg?: number;
  directionSwingDeg?: number;
}

/**
 * The single shared wind signal for a frame/time: sum of (default three)
 * incommensurate sines with seed-derived phases, normalised to [-1, 1].
 * Feed the one returned sample to every effect that should move together.
 */
export function windAt(timeS: number, opts: WindOptions = {}): WindSample {
  const {
    seed = 0,
    frequenciesHz = WEATHER_STARTING.wind.frequenciesHz,
    amplitudes = WEATHER_STARTING.wind.amplitudes,
    baseDirectionDeg = WEATHER_STARTING.wind.baseDirectionDeg,
    directionSwingDeg = WEATHER_STARTING.wind.directionSwingDeg,
  } = opts;
  const n = Math.min(frequenciesHz.length, amplitudes.length);
  let sum = 0;
  let norm = 0;
  for (let i = 0; i < n; i++) {
    const phase = hash32(seed, i, 7) * TAU;
    sum += amplitudes[i] * Math.sin(TAU * frequenciesHz[i] * timeS + phase);
    norm += Math.abs(amplitudes[i]);
  }
  const value = norm > 0 ? Math.max(-1, Math.min(1, sum / norm)) : 0;
  const gust = clamp01(0.5 + 0.5 * value);
  return {
    value,
    gust,
    directionDeg: baseDirectionDeg + directionSwingDeg * value,
  };
}

/** Sway angle (degrees) for reeds/trees/hanging props from the same wind sample. */
export function swayAngleDeg(wind: WindSample, maxDeg = 3): number {
  return wind.value * maxDeg;
}

/** Rain slant in degrees from the horizontal for the same wind sample. */
export function rainSlantDeg(
  wind: WindSample,
  baseDeg = WEATHER_STARTING.rain.baseSlantDeg,
  gustAddDeg = WEATHER_STARTING.rain.gustSlantAddDeg,
): number {
  return baseDeg + gustAddDeg * wind.gust;
}

/** Cloud drift speed multiplier from the same wind sample. */
export function cloudSpeedScale(wind: WindSample, base = 1): number {
  return base * (0.6 + 0.8 * wind.gust);
}

/** Mist opacity from the same wind sample. */
export function mistOpacity(wind: WindSample, base = 0.12, gustAdd = 0.28): number {
  return clamp01(base + gustAdd * wind.gust);
}

/** Wetness proxy (0..1) from the same wind sample. */
export function wetnessFromWind(wind: WindSample, base = 0.35): number {
  return clamp01(base + (1 - base) * wind.gust);
}

/** Pour/runoff rate multiplier from the same wind sample. */
export function pourRateScale(wind: WindSample, base = 1): number {
  return base * (0.75 + 0.5 * wind.gust);
}

/* ------------------------------------------------------------------ */
/* rain layers and catch surfaces                                      */
/* ------------------------------------------------------------------ */

export type RainLayer = 'near' | 'mid' | 'far';

export interface RainLayerSpec {
  /** Relative fall speed (near fastest). */
  speed: number;
  /** Relative streak length. */
  length: number;
  /** Relative streak width. */
  width: number;
  /** Share of the total drop budget in this depth band. */
  share: number;
  /** Depth in normalised [0, 1] scene depth (near = 1). */
  depth: number;
  /** Wind slant multiplier for this layer. */
  slantScale: number;
}

export const RAIN_LAYERS: Readonly<Record<RainLayer, Readonly<RainLayerSpec>>> = Object.freeze({
  near: Object.freeze({ speed: 1.9, length: 1.7, width: 1.0, share: 0.22, depth: 0.15, slantScale: 1.0 }),
  mid: Object.freeze({ speed: 1.25, length: 1.15, width: 0.75, share: 0.34, depth: 0.5, slantScale: 0.7 }),
  far: Object.freeze({ speed: 0.75, length: 0.7, width: 0.5, share: 0.44, depth: 0.9, slantScale: 0.4 }),
});

/** Drops allocated to one depth layer from the total drop budget. */
export function rainDropCount(layer: RainLayer, totalDrops = WEATHER_STARTING.rain.drops): number {
  return Math.round(totalDrops * RAIN_LAYERS[layer].share);
}

export interface RainDrop {
  /** Normalised screen-space x in [0, 1) (wrapped). */
  x: number;
  /** Normalised screen-space fall y in [0, 1) (wrapped). */
  y: number;
  /** Normalised depth [0, 1] (near 0 .. far 1). */
  z: number;
  /** Streak length in layer units. */
  length: number;
  /** Streak width in layer units. */
  width: number;
}

const frac = (x: number): number => x - Math.floor(x);

/**
 * Deterministic drop position for a whole rain field: pure function of
 * (layer, index, seed, time, wind).  Wraps in x and y; depth-layer speed and
 * streak length are depth dependent.
 */
export function rainDrop(
  layer: RainLayer,
  index: number,
  seed: number,
  timeS: number,
  wind: WindSample,
): RainDrop {
  const spec = RAIN_LAYERS[layer];
  const jitter = hash32(seed, index, 3);
  const baseX = hash32(seed, index, 1);
  const baseY = hash32(seed, index, 2);
  const slantFactor = Math.tan((rainSlantDeg(wind) * Math.PI) / 180) * spec.slantScale;
  const x = frac(baseX + slantFactor * spec.speed * timeS * 0.12);
  const y = frac(baseY - spec.speed * timeS * 0.42);
  return {
    x,
    y,
    z: spec.depth,
    length: spec.length * (0.7 + 0.6 * jitter),
    width: spec.width * (0.8 + 0.4 * jitter),
  };
}

export type CatchSurface = 'water' | 'puddle' | 'roof' | 'stone';
export type SplashKind = 'ring' | 'puff' | 'bead';

/** Sensible splash for the catch surface: rings water/puddle, puffs roofs, beads dry stone. */
export function splashKindFor(surface: CatchSurface): SplashKind {
  if (surface === 'water' || surface === 'puddle') return 'ring';
  if (surface === 'roof') return 'puff';
  return 'bead';
}

/** Starting splash budgets per kind (rules 24); tune on stills/motion. */
export function splashBudget(): { drops: number; beads: number; rings: number } {
  return {
    drops: WEATHER_STARTING.rain.drops,
    beads: WEATHER_STARTING.rain.beads,
    rings: WEATHER_STARTING.rain.rings,
  };
}

/** Puddle ring radius over its life (normalised): expands and fades out. */
export function ringRadius(u: number, maxRadius = 1): number {
  const t = clamp01(u);
  return maxRadius * (1 - Math.pow(1 - t, 2));
}

/* ------------------------------------------------------------------ */
/* light-anchored effects                                              */
/* ------------------------------------------------------------------ */

/** Reflection weight: only lit things reflect (unlit intensity <= threshold is 0). */
export function reflectionWeight(litLuma: number, threshold = 0.05): number {
  if (!Number.isFinite(litLuma) || litLuma <= threshold) return 0;
  return clamp01((litLuma - threshold) / (1 - threshold));
}

/** Motes are visible only where light falls (lightAtPoint is a 0..1 illumination). */
export function moteVisibility(lightAtPoint: number, threshold = 0.15): number {
  if (!Number.isFinite(lightAtPoint) || lightAtPoint <= threshold) return 0;
  return clamp01((lightAtPoint - threshold) / (1 - threshold));
}

/** Clouds crossing the moon: transmittance through cloud cover over the moon disc. */
export function moonTransmittance(cloudCover: number, moonVisibility = 1, maxOcclusion = 0.85): number {
  const cover = clamp01(cloudCover) * clamp01(moonVisibility);
  return 1 - clamp01(maxOcclusion) * cover;
}

/* ------------------------------------------------------------------ */
/* fog and reduced-resolution atmosphere                               */
/* ------------------------------------------------------------------ */

/** Where fog must end so objects dissolve before the far culling plane. */
export function fogEndDistanceM(
  farPlaneM: number,
  marginFraction = WEATHER_STARTING.fog.farMarginFraction,
  minMarginM = WEATHER_STARTING.fog.farMarginMinM,
): number {
  const margin = Math.max(minMarginM, farPlaneM * marginFraction);
  return Math.max(0, farPlaneM - margin);
}

/** True when fog stops strictly before the far plane. */
export function fogEndsBeforeFarPlane(farPlaneM: number, fogEndM: number): boolean {
  return fogEndM < farPlaneM && fogEndM >= 0;
}

/**
 * Internal resolution of the reduced-resolution sky/atmosphere pass.
 * `share` is clamped to the rulebook 0.3-0.75 band of screen side, rounded
 * down to even pixel dimensions.
 */
export function skyInternalSize(
  screenWidth: number,
  screenHeight: number,
  share = WEATHER_STARTING.atmosphere.skyShareDefault,
): { width: number; height: number; share: number } {
  const s = Math.max(
    WEATHER_STARTING.atmosphere.skyShareMin,
    Math.min(WEATHER_STARTING.atmosphere.skyShareMax, share),
  );
  const even = (v: number): number => Math.max(2, Math.floor(v / 2) * 2);
  return { width: even(screenWidth * s), height: even(screenHeight * s), share: s };
}

/** Confirmed atmosphere settings; temporal history is always off (house rule). */
export const ATMOSPHERE = Object.freeze({
  temporalHistory: false,
  depthCardSoftnessM: WEATHER_STARTING.atmosphere.depthCardSoftnessM,
  noiseSize: WEATHER_STARTING.atmosphere.noiseSize,
  depthAwareOcclusion: WEATHER_STARTING.atmosphere.depthAwareOcclusion,
  resetHistoryOnCuts: WEATHER_STARTING.atmosphere.resetHistoryOnCuts,
  /** One generated deterministic 64^3 noise field; never random per frame. */
  noiseSeed: 20261227,
} as const);
