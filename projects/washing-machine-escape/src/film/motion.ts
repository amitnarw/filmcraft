// Pure, deterministic motion curves for Film 001.
//
// Every export is a function of frame/time only: no Math.random, no
// accumulation across calls, no hidden state. Given the same frame, every
// caller gets the same MachineState, in any order, any number of times.

import type { GarmentPose, MachineState, Vec3 } from "./types";

export const FPS = 30;
export const RUNTIME_SEC = 52;
export const RUNTIME_FRAMES = FPS * RUNTIME_SEC; // 1560

const TAU = Math.PI * 2;

export interface SceneRange {
  id: string;
  startSec: number;
  endSec: number;
}

export const SCENE_RANGES: ReadonlyArray<SceneRange> = [
  { id: "01-escape-hook", startSec: 0, endSec: 11 },
  { id: "02-clump", startSec: 11, endSec: 20 },
  { id: "03-orbit-tug", startSec: 20, endSec: 28 },
  { id: "04-resonance", startSec: 28, endSec: 36 },
  { id: "05-walk", startSec: 36, endSec: 43 },
  { id: "06-reveal-loop", startSec: 43, endSec: 52 },
];

/** A [time (sec), value] control point for piecewise(). */
export type PiecewisePoint = readonly [number, number];
export type PiecewisePoints = ReadonlyArray<PiecewisePoint>;

/**
 * Piecewise-linear interpolation through `points` ([time, value] pairs,
 * assumed in increasing time order). Clamps to the first/last value
 * outside the point range.
 */
export function piecewise(points: PiecewisePoints, t: number): number {
  if (points.length === 0) {
    return 0;
  }
  const first = points[0];
  if (!first || t <= first[0]) {
    return first ? first[1] : 0;
  }
  for (let i = 1; i < points.length; i++) {
    const prev = points[i - 1];
    const curr = points[i];
    if (!prev || !curr) {
      continue;
    }
    if (t <= curr[0]) {
      const span = curr[0] - prev[0];
      if (span <= 0) {
        return curr[1];
      }
      const alpha = (t - prev[0]) / span;
      return prev[1] + alpha * (curr[1] - prev[1]);
    }
  }
  const last = points[points.length - 1];
  return last ? last[1] : 0;
}

/** Smoothstep (Hermite) between edge0 and edge1, clamped to 0..1. */
export function smoothstep(edge0: number, edge1: number, x: number): number {
  if (edge0 === edge1) {
    return x >= edge1 ? 1 : 0;
  }
  const u = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return u * u * (3 - 2 * u);
}

const SPEED_POINTS: PiecewisePoints = [
  [0, 0.18],
  [3, 0.3],
  [11, 0.6],
  [20, 0.85],
  [28, 0.95],
  [36, 1],
  [43, 1],
  [47, 0.25],
  [50, 0.75],
  [52, 0.8],
];

/**
 * 0..1 spin speed normalised in time (seconds). C1-smooth over SPEED_POINTS:
 * smoothstep easing within each segment gives zero slope at every control
 * point, so velocity has no kinks (the previous piecewise-linear version
 * jerked visibly at each point).
 */
export function speedNormAt(tSec: number): number {
  const first = SPEED_POINTS[0];
  const last = SPEED_POINTS[SPEED_POINTS.length - 1];
  if (!first || tSec <= first[0]) {
    return first ? first[1] : 0;
  }
  if (!last || tSec >= last[0]) {
    return last ? last[1] : 0;
  }
  for (let i = 1; i < SPEED_POINTS.length; i++) {
    const prev = SPEED_POINTS[i - 1];
    const curr = SPEED_POINTS[i];
    if (!prev || !curr) {
      continue;
    }
    if (tSec <= curr[0]) {
      const span = curr[0] - prev[0];
      if (span <= 0) {
        return curr[1];
      }
      const u = (tSec - prev[0]) / span;
      const eased = u * u * (3 - 2 * u);
      return prev[1] + eased * (curr[1] - prev[1]);
    }
  }
  return last[1];
}

/** Visual drum rotation rate in revolutions/second (0.5 at rest -> 1.05 at full speed). */
export function revRateAt(tSec: number): number {
  return 0.5 + 0.55 * Math.pow(speedNormAt(tSec), 1.4);
}

/**
 * Story drum speed in rpm (35 wash tumble -> 150 spin), used only for the
 * garment sim's release-angle and pinning physics. The rendered drum keeps
 * using the stylised revRateAt above.
 */
export function rpmStoryAt(tSec: number): number {
  const s = speedNormAt(tSec);
  return 35 + 115 * s * s;
}

/**
 * Raw resonance envelope: a Gaussian peaking at t=32s (sigma 2.4s).
 * Callers that need the spread-damped value multiply by (1 - spreadAmount);
 * machineStateAt already does this for MachineState.resonanceAmp.
 */
export function resonanceAmpAt(tSec: number): number {
  const d = tSec - 32;
  return Math.exp(-(d * d) / (2 * 2.4 * 2.4));
}

/**
 * Drum angle (radians, unwrapped/monotonic) at `frame`: the summed per-frame
 * increments from frame 0. Visual stylisation only — see revRateAt,
 * not a literal 1400 rpm.
 */
export function drumAngleAt(frame: number): number {
  let angle = 0;
  for (let f = 0; f < frame; f++) {
    angle += (TAU * revRateAt(f / FPS)) / FPS;
  }
  return angle;
}

/* ------------------------------------------------------------------ */
/* Garment sim (deterministic, drum-plane, precomputed once)           */
/*                                                                     */
/* The load is simulated in drum-local 2D (centre 0,0; x right, y up;  */
/* bottom = -PI/2) at 240 Hz and recorded per frame. Modes:           */
/*   pile    - resting at the bottom; entrained by sweeping lifters   */
/*             when exposed (no lower-order pile garment nearby)      */
/*   carried - riding the wall on a lifter, slipping slightly; its    */
/*             orientation rotates WITH the garment angle about the   */
/*             drum centre (rot = angle + restOffset, unwrapped)      */
/*   falling - ballistic arc after release past the lifter's carry;   */
/*             spins backward (clockwise) as it falls                 */
/*   pinned  - plastered to the wall when rpmStory exceeds pinRpm     */
/*             (blanket adhesion drops its pinRpm 130->75 over        */
/*             11-20s, so it pins by ~16s); unpins as reveal slows    */
/* Redistribution (45.5s+) and loop conform (51s+) are applied        */
/* post-sim at record time, not as sim modes. Story: the heavy wet    */
/* blanket (order 0) entrains like the rest early, then its adhesion  */
/* grows 11-20s until it never releases and plasters to the wall      */
/* while everything else keeps tumbling around it; it peels to its    */
/* spread slot LAST during the reveal.                                */
/* ------------------------------------------------------------------ */

interface GarmentSpec {
  kind: string;
  /** collision radius (m, drum plane) */
  collR: number;
  /** centre radius when at the drum wall (m) */
  wallR: number;
  /** drum-local z layer (drum centre z=-0.30, depth z -0.49..-0.11) */
  z: number;
  /** lifter-carry offset past the point-mass release angle (rad, 0.5..0.8) */
  carryOff: number;
  /** story rpm above which the garment pins to the wall (blanket: dynamic, see pinRpmEff) */
  pinRpm: number;
  /** 0 = bottom layer .. 7 = top layer */
  order: number;
  restRot: number;
}

/** Spec order is the render order in Interior.tsx (index = kind). */
const GARMENT_SPECS: ReadonlyArray<GarmentSpec> = [
  { kind: "blanket", collR: 0.105, wallR: 0.19, z: -0.3, carryOff: 0.78, pinRpm: 130, order: 0, restRot: 0.3 },
  { kind: "jeans", collR: 0.07, wallR: 0.205, z: -0.24, carryOff: 0.66, pinRpm: 105, order: 2, restRot: -0.4 },
  { kind: "towelA", collR: 0.06, wallR: 0.21, z: -0.36, carryOff: 0.56, pinRpm: 115, order: 3, restRot: 0.15 },
  { kind: "towelB", collR: 0.06, wallR: 0.21, z: -0.2, carryOff: 0.61, pinRpm: 125, order: 4, restRot: -0.2 },
  { kind: "shirtA", collR: 0.055, wallR: 0.215, z: -0.28, carryOff: 0.52, pinRpm: 135, order: 5, restRot: 0.5 },
  { kind: "shirtB", collR: 0.055, wallR: 0.215, z: -0.33, carryOff: 0.58, pinRpm: 140, order: 6, restRot: -0.6 },
  { kind: "sweatshirt", collR: 0.065, wallR: 0.21, z: -0.17, carryOff: 0.64, pinRpm: 118, order: 1, restRot: 0.9 },
  { kind: "shirtC", collR: 0.05, wallR: 0.22, z: -0.41, carryOff: 0.5, pinRpm: 145, order: 7, restRot: -0.1 },
];

type GarmentMode = "pile" | "carried" | "falling" | "pinned";

interface GarmentSimState {
  mode: GarmentMode;
  x: number;
  y: number;
  vx: number;
  vy: number;
  /** polar angle where meaningful (pile/carried/pinned); maintained for all */
  angle: number;
  rot: number;
  /** rot - angle while carried/pinned (set at entrainment/catch, so rot is continuous) */
  restOffset: number;
  spinVel: number;
  landT: number;
  landRot: number;
}

interface GarmentTrackPose {
  x: number;
  y: number;
  rotZ: number;
  squashY: number;
}

function clampNum(v: number, lo: number, hi: number): number {
  return Math.min(hi, Math.max(lo, v));
}

function lerpNum(a: number, b: number, u: number): number {
  return a + (b - a) * u;
}

/** Wrap to [0, TAU). */
function wrapTau(a: number): number {
  return ((a % TAU) + TAU) % TAU;
}

/** Shortest signed delta from `from` to `to`, in [-PI, PI). */
function shortestAngleDelta(from: number, to: number): number {
  return wrapTau(to - from + Math.PI) - Math.PI;
}

function buildGarmentTrack(): GarmentTrackPose[][] {
  const DT = 1 / 240;
  const SUBSTEPS_PER_FRAME = 8; // 240 Hz / 30 fps
  const GRAVITY = 9.81;

  const pinRpmEff = (i: number, t: number): number => {
    const spec = GARMENT_SPECS[i];
    if (!spec) {
      return Infinity;
    }
    if (i === 0) {
      // Blanket: adhesion builds 11-20s, pinRpm falls 130 -> 75.
      return lerpNum(130, 75, smoothstep(11, 20, t));
    }
    return spec.pinRpm;
  };

  const states: GarmentSimState[] = GARMENT_SPECS.map((spec, i) => {
    const angle = -Math.PI / 2 + (i - 3.5) * 0.16;
    const radius = spec.wallR - (7 - spec.order) * 0.013;
    return {
      mode: "pile" as GarmentMode,
      x: Math.cos(angle) * radius,
      y: Math.sin(angle) * radius,
      vx: 0,
      vy: 0,
      angle,
      rot: spec.restRot,
      restOffset: spec.restRot - angle,
      spinVel: 0,
      landT: -10,
      landRot: spec.restRot,
    };
  });

  // Own unwrapped drum phase for the sim (drumAngleAt is frame-quantized).
  let phi = 0;
  const raw: GarmentTrackPose[][] = [];
  let maxRadiusViolation = 0;
  let sawNaN = false;

  const recordFrame = (t: number): void => {
    raw.push(
      states.map((g, i) => {
        const spec = GARMENT_SPECS[i];
        if (!spec) {
          return { x: 0, y: 0, rotZ: 0, squashY: 1 };
        }
        if (Number.isNaN(g.x) || Number.isNaN(g.y) || Number.isNaN(g.rot)) {
          sawNaN = true;
        } else {
          const violation = Math.hypot(g.x, g.y) - spec.wallR;
          if (violation > maxRadiusViolation) {
            maxRadiusViolation = violation;
          }
        }
        const landAge = t - g.landT;
        const squashY =
          landAge >= 0 && landAge <= 0.45
            ? 1 - 0.2 * Math.exp(-landAge * 7) * Math.cos(landAge * 30)
            : 1;
        // Sim rot stays continuous/unwrapped; record it mod TAU.
        return { x: g.x, y: g.y, rotZ: wrapTau(g.rot), squashY };
      }),
    );
  };

  for (let frame = 0; frame <= RUNTIME_FRAMES; frame++) {
    recordFrame(frame / FPS);
    if (frame === RUNTIME_FRAMES) {
      break;
    }
    for (let s = 0; s < SUBSTEPS_PER_FRAME; s++) {
      const stepIndex = frame * SUBSTEPS_PER_FRAME + s;
      const t = stepIndex * DT;
      const tNext = t + DT;
      const omega = TAU * revRateAt(t); // visual drum rate (angle advance)
      const rpmStory = rpmStoryAt(t); // story rate (release/pin physics)
      const wStory = (rpmStory * TAU) / 60;
      const phiPrev = phi;
      phi += omega * DT;

      for (let i = 0; i < states.length; i++) {
        const g = states[i];
        const spec = GARMENT_SPECS[i];
        if (!g || !spec) {
          continue;
        }
        const pinRpm = pinRpmEff(i, t);

        if (g.mode === "pile") {
          let entrained = false;
          for (let k = 0; k < 3 && !entrained; k++) {
            const lifterPrev = phiPrev + (k * 2 * Math.PI) / 3;
            const lifterNew = phi + (k * 2 * Math.PI) / 3;
            // Garment angle representative nearest this lifter's previous angle.
            const gRep =
              g.angle + TAU * Math.round((lifterPrev - g.angle) / TAU);
            if (lifterPrev <= gRep && gRep < lifterNew) {
              const blocked = states.some((other, j) => {
                const otherSpec = GARMENT_SPECS[j];
                return (
                  j !== i &&
                  other !== undefined &&
                  otherSpec !== undefined &&
                  other.mode === "pile" &&
                  otherSpec.order < spec.order &&
                  Math.abs(shortestAngleDelta(g.angle, other.angle)) <= 0.45
                );
              });
              if (!blocked) {
                entrained = true;
                g.mode = "carried";
                // Anchor orientation to the (unwrapped) carry angle so rot
                // is continuous at entrainment, then rotates with it.
                g.restOffset = g.rot - gRep;
                g.angle = gRep;
                g.x = Math.cos(g.angle) * spec.wallR;
                g.y = Math.sin(g.angle) * spec.wallR;
              }
            }
          }
          if (g.mode === "pile") {
            g.rot += shortestAngleDelta(g.rot, spec.restRot) * Math.min(1, DT * 7);
            // Pile garments have no velocity, so separation pushes could
            // strand one above the pile surface (even mid-drum). Settle
            // back toward floorY when above it; buried garments (init and
            // landed poses sit below floorY) are untouched.
            let countOtherPileNear = 0;
            for (let j = 0; j < states.length; j++) {
              const other = states[j];
              if (
                j !== i &&
                other &&
                other.mode === "pile" &&
                Math.abs(g.x - other.x) < 0.1
              ) {
                countOtherPileNear++;
              }
            }
            const pileFloorY =
              -Math.sqrt(
                Math.max(spec.wallR * spec.wallR - g.x * g.x, 0.0004),
              ) +
              spec.collR * 0.55 +
              0.028 * countOtherPileNear;
            if (g.y > pileFloorY) {
              g.y += (pileFloorY - g.y) * Math.min(1, DT * 8);
              g.angle = Math.atan2(g.y, g.x);
            }
          }
        } else if (g.mode === "carried") {
          const slip = 0.03 + 0.01 * (i % 3);
          g.angle += omega * DT * (1 - slip);
          g.x = Math.cos(g.angle) * spec.wallR;
          g.y = Math.sin(g.angle) * spec.wallR;
          // Orientation rides with the lifter: fixed offset from the
          // garment's own (unwrapped) angle about the drum centre.
          g.rot = g.angle + g.restOffset;
          if (rpmStory >= pinRpm) {
            g.mode = "pinned";
          } else {
            const thetaFromBottom = wrapTau(g.angle + Math.PI / 2);
            // Point-mass release angle from story speed, plus the
            // lifter-carry offset (garments ride higher than the model).
            const baseTheta = Math.acos(
              clampNum(-(wStory * wStory * spec.wallR) / GRAVITY, -1, 1),
            );
            const thetaRel = clampNum(baseTheta + spec.carryOff, 1.75, 3.05);
            if (thetaFromBottom >= thetaRel) {
              g.mode = "falling";
              // Tangential velocity omega x r, slightly damped.
              g.vx = -omega * g.y * 0.92;
              g.vy = omega * g.x * 0.92;
              // Tumbles backward relative to the drum rotation as it
              // falls (negative = clockwise when the drum turns CCW).
              g.spinVel = -omega * 0.8 * (0.7 + 0.3 * (i % 3));
            }
          }
        } else if (g.mode === "falling") {
          g.vy -= GRAVITY * DT;
          g.x += g.vx * DT;
          g.y += g.vy * DT;
          g.rot += g.spinVel * DT;
          g.spinVel *= 0.995;

          const r = Math.hypot(g.x, g.y);
          if (r > spec.wallR && r > 0) {
            const ang = Math.atan2(g.y, g.x);
            const scaleToWall = spec.wallR / r;
            g.x *= scaleToWall;
            g.y *= scaleToWall;
            const urx = Math.cos(ang);
            const ury = Math.sin(ang);
            const vr = g.vx * urx + g.vy * ury;
            const vtx = g.vx - vr * urx;
            const vty = g.vy - vr * ury;
            const radialNew = vr > 0 ? -vr * 0.08 : vr;
            g.vx = vtx * 0.75 + urx * radialNew;
            g.vy = vty * 0.75 + ury * radialNew;
            if (rpmStory >= pinRpm) {
              g.mode = "pinned";
              g.angle = ang;
              g.restOffset = g.rot - ang;
            } else if (g.y < 0.1) {
              for (let k = 0; k < 3; k++) {
                const lifterAngle = phi + (k * 2 * Math.PI) / 3;
                // Lifter within 0.3 rad behind (rotation is positive).
                if (wrapTau(ang - lifterAngle) <= 0.3) {
                  g.mode = "carried";
                  g.angle = ang;
                  g.restOffset = g.rot - ang;
                  break;
                }
              }
            }
          }

          if (g.mode === "falling") {
            let countPileNear = 0;
            for (let j = 0; j < states.length; j++) {
              const other = states[j];
              if (other && other.mode === "pile" && Math.abs(g.x - other.x) < 0.1) {
                countPileNear++;
              }
            }
            const floorY =
              -Math.sqrt(Math.max(spec.wallR * spec.wallR - g.x * g.x, 0.0004)) +
              spec.collR * 0.55 +
              0.028 * countPileNear;
            if (g.y < floorY && g.vy < 0) {
              g.y = floorY;
              g.mode = "pile";
              g.vx = 0;
              g.vy = 0;
              g.landT = tNext;
              g.landRot = g.rot;
              g.angle = Math.atan2(g.y, g.x);
            }
          }
        } else {
          // pinned: glued to the wall, orientation advances with the drum
          g.angle += omega * DT;
          g.x = Math.cos(g.angle) * spec.wallR;
          g.y = Math.sin(g.angle) * spec.wallR;
          g.rot = g.angle + g.restOffset;
          if (rpmStory < pinRpm * 0.75) {
            g.mode = "carried";
          }
        }
      }

      // Garment-garment separation (pinned garments are immovable here).
      for (let i = 0; i < states.length; i++) {
        const gi = states[i];
        const specI = GARMENT_SPECS[i];
        if (!gi || !specI) {
          continue;
        }
        for (let j = i + 1; j < states.length; j++) {
          const gj = states[j];
          const specJ = GARMENT_SPECS[j];
          if (!gj || !specJ) {
            continue;
          }
          if (gi.mode === "pinned" || gj.mode === "pinned") {
            continue;
          }
          const dx = gj.x - gi.x;
          const dy = gj.y - gi.y;
          const dist = Math.hypot(dx, dy);
          const threshold = (specI.collR + specJ.collR) * 0.8;
          if (dist < threshold) {
            const overlap = threshold - dist;
            const ux = dist > 1e-6 ? dx / dist : 1;
            const uy = dist > 1e-6 ? dy / dist : 0;
            const push = overlap / 2;
            gi.x -= ux * push;
            gi.y -= uy * push;
            gj.x += ux * push;
            gj.y += uy * push;
            if (gi.mode === "pile" || gi.mode === "falling") {
              gi.angle = Math.atan2(gi.y, gi.x);
            }
            if (gj.mode === "pile" || gj.mode === "falling") {
              gj.angle = Math.atan2(gj.y, gj.x);
            }
          }
        }
      }

      // Wall containment: separation pushes must not shove a centre past
      // its wall radius (the drum wall is a hard boundary in the plane).
      for (let i = 0; i < states.length; i++) {
        const g = states[i];
        const spec = GARMENT_SPECS[i];
        if (!g || !spec) {
          continue;
        }
        const rNow = Math.hypot(g.x, g.y);
        if (rNow > spec.wallR && rNow > 0) {
          const s = spec.wallR / rNow;
          g.x *= s;
          g.y *= s;
          if (g.mode === "pile" || g.mode === "falling") {
            g.angle = Math.atan2(g.y, g.x);
          }
        }
      }
    }
  }

  if (maxRadiusViolation > 0.005 || sawNaN) {
    console.warn(
      `[garment-sim] maxRadiusViolation=${maxRadiusViolation.toFixed(4)} nan=${sawNaN}`,
    );
  }

  // Post-sim: reveal redistribution (staggered; blanket order 0 peels last
  // because the stagger uses (7 - order)), then loop conform to frame 0.
  const frame0Poses = raw[0];
  const track: GarmentTrackPose[][] = raw.map((framePoses, frame) => {
    const t = frame / FPS;
    const loopBlend = smoothstep(51, 52, t);
    return framePoses.map((pose, i) => {
      const spec = GARMENT_SPECS[i];
      if (!spec || !frame0Poses) {
        return pose;
      }
      const home = frame0Poses[i];
      if (!home) {
        return pose;
      }
      const start = 45.5 + (7 - spec.order) * 0.18;
      const spreadBlend = smoothstep(start, start + 1.7, t);
      const slotAngle = -Math.PI / 2 + (i - 3.5) * 0.22;
      const slotR = 0.12 + (i % 2) * 0.03;
      let x = lerpNum(pose.x, Math.cos(slotAngle) * slotR, spreadBlend);
      let y = lerpNum(pose.y, Math.sin(slotAngle) * slotR, spreadBlend);
      let rotZ =
        pose.rotZ + shortestAngleDelta(pose.rotZ, spec.restRot) * spreadBlend;
      let squashY = lerpNum(pose.squashY, 1, spreadBlend);
      if (loopBlend > 0) {
        x = lerpNum(x, home.x, loopBlend);
        y = lerpNum(y, home.y, loopBlend);
        rotZ += shortestAngleDelta(rotZ, home.rotZ) * loopBlend;
        squashY = lerpNum(squashY, home.squashY, loopBlend);
      }
      return { x, y, rotZ, squashY };
    });
  });

  return track;
}

/** Precomputed per-frame garment poses (1561 frames), drum-plane local coords. */
const GARMENT_TRACK: ReadonlyArray<ReadonlyArray<GarmentTrackPose>> =
  buildGarmentTrack();

const WALK_POINTS: PiecewisePoints = [
  [0, 0],
  [11, 0.12],
  [20, 0.22],
  [28, 0.32],
  [36, 0.52],
  [43, 1],
  [47, 1],
  [51, 0],
  [52, 0],
];

const CUTAWAY_POINTS: PiecewisePoints = [
  [0, 0],
  [20, 0],
  [22, 1],
  [43, 1],
  [48, 0.45],
  [51, 0],
  [52, 0],
];

const OWNER_ACTION_POINTS: PiecewisePoints = [
  [0, 0.15],
  [10, 0.3],
  [36, 0.35],
  [40, 1],
  [43, 0.8],
  [47, 0.6],
  [50, 0.4],
  [52, 0.2],
];

const SCUFF_POINTS: PiecewisePoints = [
  [0, 0],
  [36, 0.35],
  [43, 1],
  [52, 1],
];

/** Tub offset + cabinet lean for one drive sample (phase in radians). */
function washerStagger(
  phase: number,
  speedNorm: number,
  resonanceAmp: number,
  spreadAmount: number,
): { tubOffset: Vec3; rockX: number; rockZ: number } {
  const tubR =
    (0.01 * speedNorm * speedNorm + 0.045 * resonanceAmp) *
    (1 - spreadAmount);
  const rockAmp =
    (0.008 + 0.02 * speedNorm + 0.055 * resonanceAmp) *
    (1 - 0.8 * spreadAmount);
  return {
    tubOffset: [
      Math.cos(phase) * tubR,
      Math.sin(phase * 2) * tubR * 0.15,
      Math.sin(phase) * tubR * 0.7,
    ],
    rockX: Math.cos(phase) * rockAmp * 0.6,
    rockZ: Math.sin(phase) * rockAmp,
  };
}

/** Frame-0 washer attitude: the loop target for the last frames of the film. */
const LOOP_HOME = washerStagger(0, speedNormAt(0), resonanceAmpAt(0), 0);

/** Time of the last film frame (frame 1559), where the loop conform lands. */
const LAST_FRAME_T = (RUNTIME_FRAMES - 1) / FPS;

/** Full machine state at `frame` (t = frame / FPS seconds). */
export function machineStateAt(frame: number): MachineState {
  const t = frame / FPS;

  const spreadAmount = smoothstep(45.5, 49.5, t);
  const walkAmt = piecewise(WALK_POINTS, t);

  const position: Vec3 = [-0.5 * walkAmt, 0, 0.55 * walkAmt];
  const rotationY = -0.18 * walkAmt;

  const speedNorm = speedNormAt(t);
  const resonanceAmp = resonanceAmpAt(t) * (1 - spreadAmount);

  const phase = drumAngleAt(frame);
  // Wrapped to [0, 2π) for rendering; blanketAngle is the same wrapped value.
  let wrappedAngle = ((phase % TAU) + TAU) % TAU;

  const stagger = washerStagger(phase, speedNorm, resonanceAmp, spreadAmount);
  let tubOffset: Vec3 = stagger.tubOffset;
  let rockX = stagger.rockX;
  let rockZ = stagger.rockZ;

  // Loop conform (Scene 6 tail only). From t = 51 s the lean, tub offset and
  // drum phase settle back onto the exact frame-0 attitude, so the last film
  // frame is the frame the Scene 1 hook starts on. Scenes 1–5 (t < 51 s) are
  // untouched.
  const loopBlend = smoothstep(51, LAST_FRAME_T, t);
  if (loopBlend > 0) {
    rockX = lerpNum(rockX, LOOP_HOME.rockX, loopBlend);
    rockZ = lerpNum(rockZ, LOOP_HOME.rockZ, loopBlend);
    tubOffset = [
      lerpNum(tubOffset[0], LOOP_HOME.tubOffset[0], loopBlend),
      lerpNum(tubOffset[1], LOOP_HOME.tubOffset[1], loopBlend),
      lerpNum(tubOffset[2], LOOP_HOME.tubOffset[2], loopBlend),
    ];
    // Blanket/drum angle is hidden behind the closed door by now; conforming
    // it keeps the whole recorded state identical at the seam.
    wrappedAngle += shortestAngleDelta(wrappedAngle, 0) * loopBlend;
  }

  const thumpPhase = (((phase / TAU) % 1) + 1) % 1;

  const cutaway = piecewise(CUTAWAY_POINTS, t);
  const doorOpen =
    smoothstep(44, 45.5, t) * (1 - smoothstep(49, 50, t));
  const ownerAction = piecewise(OWNER_ACTION_POINTS, t);
  const scuffAmount = piecewise(SCUFF_POINTS, t);
  const pictureTiltDeg = 4.5 * smoothstep(30, 38, t);
  const countdownSec = Math.max(0, Math.ceil(RUNTIME_SEC - t));

  const garmentFrame = Math.round(clampNum(frame, 0, RUNTIME_FRAMES));
  const garmentPoses = GARMENT_TRACK[garmentFrame];
  const garments: GarmentPose[] = GARMENT_SPECS.map((spec, i) => {
    const pose = garmentPoses ? garmentPoses[i] : undefined;
    return {
      position: [pose ? pose.x : 0, 0.52 + (pose ? pose.y : 0), spec.z] as Vec3,
      rotZ: pose ? pose.rotZ : spec.restRot,
      squashY: pose ? pose.squashY : 1,
    };
  });

  return {
    position,
    rotationY,
    rockX,
    rockZ,
    tubOffset,
    drumAngle: wrappedAngle,
    speedNorm,
    garments,
    resonanceAmp,
    thumpPhase,
    blanketAngle: wrappedAngle,
    cutaway,
    doorOpen,
    spreadAmount,
    ownerAction,
    scuffAmount,
    pictureTiltDeg,
    countdownSec,
  };
}
