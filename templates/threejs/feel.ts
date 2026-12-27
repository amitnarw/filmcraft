/**
 * feel.ts - deterministic motion-feel helpers for Filmcraft Three.js/Remotion.
 *
 * Clean-room implementation of the 2026-12-27 craft rulebook (rules 10-12):
 * hitstop, decaying camera shake, warm two-frame gain, telegraph, asymmetric
 * entrances/exits, word stagger and dead-still landed titles.
 *
 * Every number below is a STARTING VALUE taken from the research rulebook,
 * not a calibrated house gate.  Everything is a pure function of Remotion
 * frame/time: no Math.random, no clocks, no accumulated state, so tabbed
 * renders stay deterministic.  Opt-in: import what a scene needs; no existing
 * project is touched.
 */
import { clamp01, hash32, smoothstep } from './frameClock';

export const FEEL_STARTING = {
  hitstopS: { hit: 0.08, heavy: 0.14, parry: 0.12, kill: 0.12, player: 0.09 },
  shakePx: { hit: 7, heavy: 14, parry: 10, kill: 12 },
  /** Decay exp(-9 * dtSeconds); vertical shake is 0.6x horizontal. */
  shakeDecayRatePerS: 9,
  shakeVerticalScale: 0.6,
  /** Warm gain applied on the impact frame and the next frame (never white). */
  warmFlashGains: [0.6, 0.28] as const,
  /** Warm amber per-channel weights (normalised from rgb(255,196,128)). */
  warmFlashRgbWeights: [1, 196 / 255, 128 / 255] as const,
  /** Brightness gain ceiling. */
  brightnessCeiling: 1.68,
  /** Full-screen additive flash cap (the rest is scene grade only). */
  maxScreenFlash: 0.05,
  /** Telegraph: 0.7-1.0 s wind-up, glint at 60%, tremble in the last 40%. */
  windupS: { min: 0.7, max: 1.0 },
  glintAtProgress: 0.6,
  trembleFromProgress: 0.6,
  /** Exit is 40-50% of the entrance duration and accelerates out. */
  exitDurationRatio: { min: 0.4, max: 0.5 },
  /** Word stagger 60-120 ms; next element overlaps when previous is 30-50% done. */
  wordStaggerMs: { min: 60, max: 120 },
  overlapRatio: { min: 0.3, max: 0.5 },
  /** Landed text holds at least this long before it may exit. */
  minTextHoldS: 1.0,
} as const;

export type FeelStyle = 'hit' | 'heavy' | 'parry' | 'kill';

export interface FeelPreset {
  hitstopS: number;
  shakePx: number;
  flash: boolean;
  screenFlash: number;
  slowMoAfterS: number;
  slowMoRate: number;
}

export const FEEL_PRESETS: Readonly<Record<FeelStyle, Readonly<FeelPreset>>> = Object.freeze({
  hit: Object.freeze({ hitstopS: 0.08, shakePx: 7, flash: false, screenFlash: 0, slowMoAfterS: 0, slowMoRate: 1 }),
  heavy: Object.freeze({ hitstopS: 0.14, shakePx: 14, flash: false, screenFlash: 0, slowMoAfterS: 0, slowMoRate: 1 }),
  parry: Object.freeze({ hitstopS: 0.12, shakePx: 10, flash: true, screenFlash: 0.04, slowMoAfterS: 0, slowMoRate: 1 }),
  kill: Object.freeze({ hitstopS: 0.12, shakePx: 12, flash: true, screenFlash: 0.05, slowMoAfterS: 0.35, slowMoRate: 0.3 }),
});

/** Player-hit row from the research table: kept for reference, not a film preset. */
export const FEEL_PLAYER_HIT_STARTING = Object.freeze({
  hitstopS: 0.09,
  shakePx: 14,
  flash: true,
  screenFlash: 0.05,
});

const clamp = (x: number, lo: number, hi: number): number => (x < lo ? lo : x > hi ? hi : x);

/** Whole frames for a hitstop at fps (at 30 fps: 2-4 frames). */
export function hitstopFrames(style: FeelStyle, fps = 30): number {
  return Math.max(1, Math.round(FEEL_PRESETS[style].hitstopS * fps));
}

/** Scene time held during a hitstop: time freezes at impactS until holdS ends. */
export function heldSceneTime(timeS: number, impactS: number, holdS: number): number {
  if (timeS <= impactS || holdS <= 0) return timeS;
  return timeS < impactS + holdS ? impactS : timeS - holdS;
}

/** Local scene rate: 0 during a kill's slow-mo window, otherwise 1 (hitstop handled above). */
export function feelRate(style: FeelStyle, timeS: number, impactS: number): number {
  const p = FEEL_PRESETS[style];
  if (p.slowMoAfterS <= 0 || p.slowMoRate === 1) return 1;
  const from = impactS + p.hitstopS;
  return timeS >= from && timeS < from + p.slowMoAfterS ? p.slowMoRate : 1;
}

export interface ShakeOptions {
  /** Shake amplitude in 1080-reference px; defaults to the preset value. */
  ampPx?: number;
  fps?: number;
  seed?: number;
  /** Reference short side in px for scaling the amplitude (default 1080). */
  referenceSizePx?: number;
  /** Snap the final offset to whole pixels (default true). */
  snapPixels?: boolean;
  /** How long the shake window lasts, seconds (default 0.35). */
  windowS?: number;
}

/**
 * Decaying seeded camera shake at a Remotion frame, in output pixels.
 * Amplitude = ampPx * exp(-9*dt) * shortSide/1080, vertical = 0.6x horizontal,
 * snapped to whole pixels.  Outside the window the offset is exactly [0, 0].
 */
export function shakeOffsetPx(frame: number, startFrame: number, opts: ShakeOptions = {}): [number, number] {
  const {
    ampPx = 7,
    fps = 30,
    seed = 0,
    referenceSizePx = 1080,
    snapPixels = true,
    windowS = 0.35,
  } = opts;
  const dt = (frame - startFrame) / fps;
  if (dt < 0 || dt >= windowS) return [0, 0];
  const amp = ampPx * (referenceSizePx / 1080) * Math.exp(-FEEL_STARTING.shakeDecayRatePerS * dt);
  const nx = hash32(seed, frame, 11) * 2 - 1;
  const ny = (hash32(seed, frame, 23) * 2 - 1) * FEEL_STARTING.shakeVerticalScale;
  let x = nx * amp;
  let y = ny * amp;
  if (snapPixels) {
    x = Math.round(x);
    y = Math.round(y);
  }
  return [x, y];
}

export interface WarmFlash {
  /** Seconds since the impact frame (frame 0 = impact frame). */
  ageFrames: number;
  /** Raw per-frame gain amount: 0.6 on the impact frame, 0.28 on the next. */
  strength: number;
  /** Per-channel multiplicative grade gain (warm amber); [1,1,1] when inactive. */
  gain: readonly [number, number, number];
  /** Luminance-weighted gain, capped by the brightness ceiling. */
  luminanceGain: number;
  /** Full-screen additive amount, capped at maxScreenFlash; 0 when no flash. */
  screenFlash: number;
}

/**
 * Warm two-frame gain in place of a white hit flash.
 * Never produces a white-out: the RGB weights stay warm and the luminance
 * gain is capped at FEEL_STARTING.brightnessCeiling (1.68).
 */
export function warmFlashGain(
  frame: number,
  startFrame: number,
  opts: { enabled?: boolean; screenFlash?: number; ceiling?: number } = {},
): WarmFlash {
  const { enabled = true, screenFlash = 0, ceiling = FEEL_STARTING.brightnessCeiling } = opts;
  const age = frame - startFrame;
  const gains = FEEL_STARTING.warmFlashGains;
  const raw = enabled && age >= 0 && age < gains.length ? gains[age] : 0;
  const w = FEEL_STARTING.warmFlashRgbWeights;
  const lumWeight = 0.2126 * w[0] + 0.7152 * w[1] + 0.0722 * w[2];
  const strength = raw > 0 ? Math.min(raw, (ceiling - 1) / lumWeight) : 0;
  const gain: [number, number, number] = [1 + strength * w[0], 1 + strength * w[1], 1 + strength * w[2]];
  const luminanceGain = 0.2126 * gain[0] + 0.7152 * gain[1] + 0.0722 * gain[2];
  return {
    ageFrames: age,
    strength,
    gain,
    luminanceGain,
    screenFlash: strength > 0 ? clamp(screenFlash, 0, FEEL_STARTING.maxScreenFlash) : 0,
  };
}

/* ------------------------------------------------------------------ */
/* asymmetric entrances, exits, holds and stagger                      */
/* ------------------------------------------------------------------ */

export type EntranceEase = 'longTail' | 'smooth';

/** Entrance curve: lands on a long tail (default) and is dead still once u>=1. */
export function entranceCurve(u: number, ease: EntranceEase = 'longTail'): number {
  const t = clamp01(u);
  if (ease === 'smooth') return t * t * (3 - 2 * t);
  return 1 - Math.pow(1 - t, 4);
}

/** Exit curve: accelerates out and is 40-50% shorter than the entrance by default. */
export function exitCurve(u: number): number {
  const t = clamp01(u);
  return 1 - t * t * t;
}

export interface ElementTiming {
  /** Entrance duration in seconds. */
  entranceS: number;
  /** Hold time after landing; at least FEEL_STARTING.minTextHoldS. */
  holdS?: number;
  /** Exit duration ratio of entrance, clamped to the 0.4-0.5 band. */
  exitRatio?: number;
  /** Whether the element has an exit; default false (landed titles hold dead still). */
  exits?: boolean;
}

export type ElementPhase = 'before' | 'entering' | 'held' | 'exiting' | 'gone';

export interface ElementState {
  phase: ElementPhase;
  /** 0 before entrance, 1 landed/held, 0 gone; dead still = exactly 1 during held. */
  value: number;
  /** Whole seconds into the current phase. */
  phaseAgeS: number;
}

/**
 * Full entrance -> hold -> exit timeline for one element.
 * Default: no exit, landed element stays exactly 1 (dead still).  Text holds
 * at least 1.0 s after landing before any exit begins.
 */
export function elementState(ageS: number, timing: ElementTiming): ElementState {
  const entrance = Math.max(1e-6, timing.entranceS);
  const hold = Math.max(FEEL_STARTING.minTextHoldS, timing.holdS ?? FEEL_STARTING.minTextHoldS);
  if (ageS < 0) return { phase: 'before', value: 0, phaseAgeS: 0 };
  if (ageS < entrance) {
    return { phase: 'entering', value: entranceCurve(ageS / entrance), phaseAgeS: ageS };
  }
  const landed = ageS - entrance;
  if (!timing.exits) return { phase: 'held', value: 1, phaseAgeS: landed };
  const exitS = entrance * clamp(timing.exitRatio ?? FEEL_STARTING.exitDurationRatio.min, 0.25, 0.75);
  if (landed < hold) return { phase: 'held', value: 1, phaseAgeS: landed };
  const eAge = landed - hold;
  if (eAge < exitS) return { phase: 'exiting', value: exitCurve(eAge / exitS), phaseAgeS: eAge };
  return { phase: 'gone', value: 0, phaseAgeS: eAge - exitS };
}

/** Word stagger offsets in frames (step clamped to 60-120 ms). */
export function wordStaggerFrames(count: number, fps = 30, stepMs = 80): number[] {
  const ms = clamp(stepMs, FEEL_STARTING.wordStaggerMs.min, FEEL_STARTING.wordStaggerMs.max);
  const n = Math.max(0, Math.floor(count));
  const out: number[] = [];
  for (let i = 0; i < n; i++) out.push(Math.round((i * ms * fps) / 1000));
  return out;
}

/** Start time of the next element: overlaps the previous when it is 30-50% done. */
export function overlapStartS(prevStartS: number, prevDurationS: number, overlapRatio = 0.4): number {
  const r = clamp(overlapRatio, FEEL_STARTING.overlapRatio.min, FEEL_STARTING.overlapRatio.max);
  return prevStartS + prevDurationS * (1 - r);
}

/* ------------------------------------------------------------------ */
/* telegraph before payoff                                             */
/* ------------------------------------------------------------------ */

export interface TelegraphState {
  active: boolean;
  progress: number;
  /** Warm brightening cue before the payoff (0..1 smooth ramp). */
  brighten: number;
  /** Glint pulse centred at 60% of the wind-up. */
  glint: number;
  /** Tremble amplitude in px: 0 before the last 40%, ramps in over it. */
  tremblePx: number;
  /** True for exactly one frame window around the glint point. */
  glintFrame: number;
}

/**
 * Wind-up before a payoff (rule 11): brightening cue, glint at 60%, tremble in
 * the last 40%.  Only one major event should compete at a time; caller ensures
 * telegraph intervals do not overlap.
 */
export function telegraphState(
  frame: number,
  impactFrame: number,
  opts: { windupS?: number; fps?: number; glintPx?: number; tremblePx?: number } = {},
): TelegraphState {
  const { windupS = 0.85, fps = 30, glintPx = 2, tremblePx = 1.5 } = opts;
  const w = clamp(windupS, FEEL_STARTING.windupS.min, FEEL_STARTING.windupS.max);
  const windupFrames = Math.max(1, Math.round(w * fps));
  const start = impactFrame - windupFrames;
  const progress = (frame - start) / windupFrames;
  if (progress < 0 || progress > 1) {
    return { active: false, progress: clamp01(progress), brighten: 0, glint: 0, tremblePx: 0, glintFrame: start + Math.round(windupFrames * FEEL_STARTING.glintAtProgress) };
  }
  const glintFrame = start + Math.round(windupFrames * FEEL_STARTING.glintAtProgress);
  const glint = Math.max(0, 1 - Math.abs(frame - glintFrame) / glintPx);
  const trembleAmt = progress >= FEEL_STARTING.trembleFromProgress
    ? smoothstep(FEEL_STARTING.trembleFromProgress, 1, progress) * tremblePx
    : 0;
  return {
    active: true,
    progress,
    brighten: smoothstep(0.15, 0.9, progress),
    glint,
    tremblePx: trembleAmt,
    glintFrame,
  };
}
