/**
 * motionPost.ts - deterministic motion-post helpers for Filmcraft Three.js/Remotion.
 *
 * Clean-room implementation of 2026-12-27 craft rulebook rules 15, 28 and the
 * "we do not" list:
 *   - no TAA, velocity reprojection blur, SSR or SSGI (history-dependent);
 *   - aberration follows speed and vanishes when settled; it only touches a
 *     low-pass/bloom layer and keeps the central ~30% of the frame clean;
 *   - bloom threshold stays high (0.88-0.93, or 0.55 intensity / 1.1 threshold
 *     at exposure 1.1);
 *   - grain 0.03 (~ +/-1.5%) on 2x2 blocks BEFORE the HUD;
 *   - vignette 0.32 / 0.28; grade saturation +0.08 / contrast +0.05;
 *   - selection darkens the others, never brightens the winner.
 *
 * Pure frame functions only (hash32 seeded).  All numbers are STARTING VALUES
 * from the rulebook, not calibrated gates.  Opt-in module; nothing is wired
 * into an existing project.
 */
import { clamp01, hash32, smoothstep } from './frameClock';

export const POST_STARTING = {
  aberration: {
    /** Fraction of the frame width left untouched at the centre. */
    cleanCentreShare: 0.3,
    /** Starting max radial offset at 1080 short side, px (rule 15 has no number). */
    maxOffsetPx: 2.5,
    /** Speed magnitude at/below which aberration is exactly 0. */
    settleEpsilon: 0.01,
    referenceShortSidePx: 1080,
  },
  bloom: {
    /** High threshold band from the rulebook. */
    thresholdBand: [0.88, 0.93] as const,
    /** Default pair at exposure 1.0. */
    threshold: 0.9,
    intensity: 0.35,
    /** Alternate pair at exposure 1.1. */
    exposure11Threshold: 1.1,
    exposure11Intensity: 0.55,
    exposureSwitch: 1.05,
  },
  grain: {
    strength: 0.03,
    /** 0.03 strength -> ~ +/-1.5% half-amplitude. */
    halfAmplitude: 0.015,
    blockPx: 2,
  },
  vignette: {
    strength: 0.32,
    inner: 0.28,
  },
  grade: {
    saturationAdd: 0.08,
    contrastAdd: 0.05,
  },
  selection: {
    /** Unselected elements are darkened by this fraction, never the winner brightened. */
    othersDarken: 0.35,
  },
} as const;

/** Order of operations for the deterministic post chain; grain stays before HUD. */
export const POST_ORDER = Object.freeze([
  'low-pass/bloom layer',
  'aberration (velocity only, centre clean)',
  'bloom (high threshold)',
  'grade (saturation/contrast)',
  'vignette',
  'grain (2x2, before HUD)',
  'HUD overlay',
] as const);

/**
 * Normalised radius for screen-normalised coordinates x,y in [-1, 1]
 * (0 at centre, 1 at the middle of either edge).
 */
export function screenRadius(xNorm: number, yNorm: number): number {
  return Math.sqrt(xNorm * xNorm + yNorm * yNorm);
}

/**
 * Aberration weight at a pixel. 0 inside the central clean share (default 30%
 * of frame width), smooth ramp to 1 at the edges.  Works on low-pass/bloom
 * output only - the caller must not apply it to the sharp scene layer.
 */
export function aberrationMask(xNorm: number, yNorm: number, cleanCentreShare = POST_STARTING.aberration.cleanCentreShare): number {
  const clean = clamp01(cleanCentreShare);
  return smoothstep(clean, 1, screenRadius(xNorm, yNorm));
}

/**
 * Radial chromatic-aberration offset in px for a given motion speed.
 * Exactly 0 when speed is at/below the settle epsilon, so fringes never linger
 * on a settled frame.  `speed` is a scene-normalised magnitude (0..1+).
 */
export function aberrationOffsetPx(
  speed: number,
  opts: { maxPx?: number; settleEpsilon?: number; referenceShortSidePx?: number; shortSidePx?: number } = {},
): number {
  const {
    maxPx = POST_STARTING.aberration.maxOffsetPx,
    settleEpsilon = POST_STARTING.aberration.settleEpsilon,
    referenceShortSidePx = POST_STARTING.aberration.referenceShortSidePx,
    shortSidePx = referenceShortSidePx,
  } = opts;
  if (!Number.isFinite(speed) || Math.abs(speed) <= settleEpsilon) return 0;
  const s = clamp01(Math.abs(speed));
  // Ease in above the settle threshold so slow drift does not fringe.
  const t = clamp01((s - settleEpsilon) / (1 - settleEpsilon || 1e-9));
  const eased = t * t * (3 - 2 * t);
  return maxPx * eased * (shortSidePx / referenceShortSidePx);
}

export interface BloomParams {
  threshold: number;
  intensity: number;
}

/** Bloom pair by exposure: high threshold at 1.0, alternate pair at >= exposure 1.1. */
export function bloomParams(exposure = 1.0): BloomParams {
  if (exposure >= POST_STARTING.bloom.exposureSwitch) {
    return { threshold: POST_STARTING.bloom.exposure11Threshold, intensity: POST_STARTING.bloom.exposure11Intensity };
  }
  return { threshold: POST_STARTING.bloom.threshold, intensity: POST_STARTING.bloom.intensity };
}

/**
 * Deterministic grain offset on 2x2 pixel blocks, in [-halfAmplitude, +halfAmplitude].
 * Keyed by (seed, frame, block) so the same frame always gets the same grain,
 * independent of render order or concurrency.  Composite BEFORE the HUD.
 */
export function grainOffset(seed: number, frame: number, x: number, y: number, strength = POST_STARTING.grain.strength): number {
  const block = POST_STARTING.grain.blockPx;
  const bx = Math.floor(x / block);
  const by = Math.floor(y / block);
  const channel = Math.imul(frame | 0, 4099) ^ Math.imul(bx | 0, 131);
  const n = hash32(seed | 0, by | 0, channel);
  const halfAmp = (strength / POST_STARTING.grain.strength) * POST_STARTING.grain.halfAmplitude;
  return (n * 2 - 1) * halfAmp;
}

/** Vignette multiplier (1 at centre, down to 1-strength toward the edges). */
export function vignetteWeight(
  xNorm: number,
  yNorm: number,
  opts: { strength?: number; inner?: number } = {},
): number {
  const { strength = POST_STARTING.vignette.strength, inner = POST_STARTING.vignette.inner } = opts;
  const r = Math.min(1, screenRadius(xNorm, yNorm));
  return 1 - clamp01(strength) * smoothstep(clamp01(inner), 1, r);
}

/**
 * Grade a display-referred RGB triple (0..1) with saturation +8% around luma
 * and contrast +5% around mid-grey.  Starting values; HDR scene linear values
 * should be graded after tone mapping.
 */
export function gradeRgb(
  rgb: readonly [number, number, number],
  opts: { saturationAdd?: number; contrastAdd?: number } = {},
): [number, number, number] {
  const sat = opts.saturationAdd ?? POST_STARTING.grade.saturationAdd;
  const con = opts.contrastAdd ?? POST_STARTING.grade.contrastAdd;
  const [r, g, b] = rgb;
  const luma = 0.2126 * r + 0.7152 * g + 0.0722 * b;
  const satMul = 1 + sat;
  const conMul = 1 + con;
  const channel = (c: number): number => clamp01((luma + (c - luma) * satMul - 0.5) * conMul + 0.5);
  return [channel(r), channel(g), channel(b)];
}

/**
 * Selection multipliers: selected elements read at 1 (never brighter than
 * their normal value); when at least one element is selected, every other
 * element is darkened by othersDarken.  If nothing is selected, all are 1.
 */
export function selectionMultipliers(
  selected: readonly boolean[],
  othersDarken = POST_STARTING.selection.othersDarken,
): number[] {
  const any = selected.some(Boolean);
  if (!any) return selected.map(() => 1);
  const dark = 1 - clamp01(othersDarken);
  return selected.map((isSel) => (isSel ? 1 : dark));
}
