/**
 * placeDressing.ts - deterministic place craft helpers for Filmcraft.
 *
 * Clean-room implementation of 2026-12-27 craft rulebook rules 31-35:
 *   - place fidelity ladder: massing -> dressed -> decorated -> hero ->
 *     lived-in streets;
 *   - every place field carries an evidence tag: measured / seen / guessed,
 *     and gaps stay visible;
 *   - suspects report is advisory: it never fails a build, is always printed,
 *     explains/ranks findings and is marked STALE when inputs change;
 *   - camera matching tolerances (~1 degree FOV, ~1 m position) and the
 *     8-image blind review packet cap;
 *   - shader compile budget (~80 ms per program cold), LOD distances, and
 *     explicit reporting when requested items are dropped (no silent drops).
 *
 * Pure data/functions, no three.js, no I/O.  Numbers are STARTING VALUES from
 * the rulebook, not calibrated gates.  Opt-in module; existing projects are
 * untouched.
 */
import { hash32 } from './frameClock';

/* ------------------------------------------------------------------ */
/* fidelity ladder                                                     */
/* ------------------------------------------------------------------ */

export const FIDELITY_LADDER = Object.freeze([
  'massing',
  'dressed',
  'decorated',
  'hero',
  'lived-in streets',
] as const);

export type FidelityTier = (typeof FIDELITY_LADDER)[number];

export interface LadderLayer {
  tier: FidelityTier;
  adds: readonly string[];
  note: string;
}

/** What each rung adds; a place is not done at massing unless the brief says so. */
export const FIDELITY_LAYERS: Readonly<Record<FidelityTier, Readonly<LadderLayer>>> = Object.freeze({
  massing: Object.freeze({
    tier: 'massing',
    adds: Object.freeze(['block volumes', 'site footprint', 'ground/terrain planes', 'street centre lines']),
    note: 'Grey-box volumes first; show the grey version before materials.',
  }),
  dressed: Object.freeze({
    tier: 'dressed',
    adds: Object.freeze(['wall colours', 'roofs', 'window openings']),
    note: 'Ordinary decoration; cheap/zero agents according to cost tier.',
  }),
  decorated: Object.freeze({
    tier: 'decorated',
    adds: Object.freeze(['doors', 'shopfront bands/awnings', 'signage/trim', 'entrances and steps']),
    note: 'Shopfront/doorway detail limited to visible fronts.',
  }),
  hero: Object.freeze({
    tier: 'hero',
    adds: Object.freeze(['one hero landmark/object', 'its silhouette and material read']),
    note: 'Spend up to half the detail effort on one hero; strong agent only here/close views.',
  }),
  'lived-in streets': Object.freeze({
    tier: 'lived-in streets',
    adds: Object.freeze(['trees/planters', 'lane markings and crossings', 'worn pavement patches', 'litter/small props']),
    note: 'Wear, planting and markings are what stop a block reading as a toy.',
  }),
});

const TIER_INDEX: Readonly<Record<FidelityTier, number>> = Object.freeze({
  massing: 0,
  dressed: 1,
  decorated: 2,
  hero: 3,
  'lived-in streets': 4,
});

export function ladderIndex(tier: FidelityTier): number {
  return TIER_INDEX[tier];
}

/** Layers included up to and including `tier`. */
export function ladderLayersThrough(tier: FidelityTier): LadderLayer[] {
  const upto = TIER_INDEX[tier];
  return FIDELITY_LADDER.slice(0, upto + 1).map((t) => FIDELITY_LAYERS[t]);
}

/** Next rung above `tier`, or null at the top. */
export function nextLadderTier(tier: FidelityTier): FidelityTier | null {
  const i = TIER_INDEX[tier];
  return i + 1 < FIDELITY_LADDER.length ? FIDELITY_LADDER[i + 1] : null;
}

/* ------------------------------------------------------------------ */
/* evidence tags                                                       */
/* ------------------------------------------------------------------ */

export const EVIDENCE_TAGS = Object.freeze(['measured', 'seen', 'guessed'] as const);
export type EvidenceTag = (typeof EVIDENCE_TAGS)[number];

export interface EvidenceField<T = unknown> {
  value: T;
  evidence: EvidenceTag;
  /** Optional note/source/date for the tag. */
  note?: string;
}

export function tagEvidence<T>(value: T, evidence: EvidenceTag, note?: string): EvidenceField<T> {
  return note ? { value, evidence, note } : { value, evidence };
}

export interface PlaceRecord {
  id: string;
  name: string;
  /** Region/style rule id used to derive the place, if any. */
  rule?: string;
  tier: FidelityTier;
  /** Every place fact should be tagged; numeric facts can go in metrics too. */
  fields: Record<string, EvidenceField>;
  /** Flat numeric metrics used by suspect rules (e.g. cameraFovErrorDeg). */
  metrics?: Record<string, number>;
  /** Optional extra input hash/salt. */
  hash?: string;
}

export interface EvidenceGap {
  field: string;
  evidence: EvidenceTag | 'missing';
  reason: string;
}

/**
 * Keep gaps visible: list every field missing a tag, not tagged with a known
 * evidence tag, or still marked guessed.  Advisory list, never hidden.
 */
export function evidenceGaps(record: PlaceRecord): EvidenceGap[] {
  const gaps: EvidenceGap[] = [];
  for (const [field, entry] of Object.entries(record.fields)) {
    if (!entry || typeof entry !== 'object' || !('evidence' in entry)) {
      gaps.push({ field, evidence: 'missing', reason: 'no evidence tag' });
      continue;
    }
    if (!(EVIDENCE_TAGS as readonly string[]).includes(entry.evidence)) {
      gaps.push({ field, evidence: 'missing', reason: 'unknown evidence tag' });
    } else if (entry.evidence === 'guessed') {
      gaps.push({ field, evidence: 'guessed', reason: 'guessed fact: keep visible until verified' });
    }
  }
  return gaps;
}

/* ------------------------------------------------------------------ */
/* camera matching and review packet                                   */
/* ------------------------------------------------------------------ */

export const PLACE_STARTING = {
  cameraMatch: {
    /** One camera per reference; trust overlays only after this fit (starting). */
    fovToleranceDeg: 1,
    positionToleranceM: 1,
    packetMaxImages: 8,
    rowsPerBlindSheet: 4,
  },
  shaderBudget: {
    /** ~80 ms per shader program cold (starting value). */
    compileMsPerProgramCold: 80,
  },
} as const;

export function cameraMatchesReference(fovErrorDeg: number, positionErrorM: number): boolean {
  return (
    Math.abs(fovErrorDeg) <= PLACE_STARTING.cameraMatch.fovToleranceDeg &&
    Math.abs(positionErrorM) <= PLACE_STARTING.cameraMatch.positionToleranceM
  );
}

/** Blind sheet rows that keep the packet at the 8-image cap (2 sides per row). */
export function maxBlindRows(): number {
  return Math.floor(PLACE_STARTING.cameraMatch.packetMaxImages / 2);
}

/* ------------------------------------------------------------------ */
/* suspects (advisory, never fails a build, STALE when inputs change)  */
/* ------------------------------------------------------------------ */

export type SuspectMode = 'max' | 'min';

export interface SuspectRule {
  id: string;
  /** Key in PlaceRecord.metrics. */
  metric: string;
  mode: SuspectMode;
  threshold: number;
  unit?: string;
  note?: string;
}

export const PLACE_SUSPECT_RULES: readonly SuspectRule[] = Object.freeze([
  Object.freeze({
    id: 'camera-fov-error',
    metric: 'cameraFovErrorDeg',
    mode: 'max',
    threshold: PLACE_STARTING.cameraMatch.fovToleranceDeg,
    unit: 'deg',
    note: 'rule 34: vertical FOV fit ~1 deg starting tolerance',
  }),
  Object.freeze({
    id: 'camera-position-error',
    metric: 'cameraPositionErrorM',
    mode: 'max',
    threshold: PLACE_STARTING.cameraMatch.positionToleranceM,
    unit: 'm',
    note: 'rule 34: camera position fit ~1 m starting tolerance',
  }),
]);

export interface SuspectFinding {
  id: string;
  metric: string;
  /** null when the metric was not supplied (printed as not measured, not a suspect). */
  measured: number | null;
  threshold: number;
  mode: SuspectMode;
  unit: string;
  /** measured / threshold (for min rules: threshold / measured); 0 when missing. */
  severity: number;
  /** True when the advisory threshold is crossed. */
  suspect: boolean;
  note: string;
}

export interface SuspectsReport {
  /** Deterministic fingerprint of inputs (record fields/metrics/salt/rules). */
  hash: string;
  stale: boolean;
  staleMarker: '' | 'STALE';
  /** Always printed; never fails a build. */
  failsBuild: false;
  findings: SuspectFinding[];
  suspectCount: number;
  evidenceGaps: EvidenceGap[];
  note: string;
}

function canonicalJson(value: unknown): string {
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (Array.isArray(value)) return '[' + value.map(canonicalJson).join(',') + ']';
  const obj = value as Record<string, unknown>;
  const keys = Object.keys(obj).sort();
  return '{' + keys.map((k) => JSON.stringify(k) + ':' + canonicalJson(obj[k])).join(',') + '}';
}

function fnv1aHex(text: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return (h >>> 0).toString(16).padStart(8, '0');
}

export interface SuspectsInput {
  record?: PlaceRecord;
  metrics?: Record<string, number>;
  rules?: readonly SuspectRule[];
  /** Previous report hash: when it differs the report is marked STALE. */
  previousHash?: string;
  /** Extra revision salt folded into the input hash. */
  salt?: string;
}

/**
 * Evaluate advisory place suspects.  Always returns a report; `failsBuild` is
 * literally false.  `stale` + `staleMarker: 'STALE'` are set when the input
 * hash differs from `previousHash`.  Findings are ranked by severity then id.
 */
export function evaluatePlaceSuspects(input: SuspectsInput): SuspectsReport {
  const rules = input.rules ?? PLACE_SUSPECT_RULES;
  const metrics = input.metrics ?? input.record?.metrics ?? {};
  const findings: SuspectFinding[] = rules.map((rule) => {
    const raw = metrics[rule.metric];
    const has = typeof raw === 'number' && Number.isFinite(raw);
    const measured = has ? (raw as number) : null;
    let suspect = false;
    let severity = 0;
    if (measured !== null) {
      if (rule.mode === 'max') {
        suspect = measured > rule.threshold + 1e-9;
        severity = rule.threshold !== 0 ? Math.abs(measured) / Math.abs(rule.threshold) : suspect ? Number.POSITIVE_INFINITY : 0;
      } else {
        suspect = measured < rule.threshold - 1e-9;
        severity = measured !== 0 ? rule.threshold / Math.abs(measured) : suspect ? Number.POSITIVE_INFINITY : 0;
      }
    }
    return {
      id: rule.id,
      metric: rule.metric,
      measured,
      threshold: rule.threshold,
      mode: rule.mode,
      unit: rule.unit ?? '',
      severity: Number.isFinite(severity) ? Math.round(severity * 1000) / 1000 : 999999,
      suspect,
      note: rule.note ?? (has ? '' : 'metric not supplied (not measured)'),
    };
  });
  findings.sort((a, b) => Number(b.suspect) - Number(a.suspect) || b.severity - a.severity || a.id.localeCompare(b.id));

  const hashSource = canonicalJson({
    fields: input.record?.fields ?? null,
    metrics,
    salt: input.salt ?? '',
    recordHash: input.record?.hash ?? '',
    rules,
  });
  const hash = fnv1aHex(hashSource) + '-' + hash32(0, hashSource.length, 17).toString(16).slice(2, 8);
  const stale = input.previousHash !== undefined && input.previousHash !== '' && input.previousHash !== hash;
  return {
    hash,
    stale,
    staleMarker: stale ? 'STALE' : '',
    failsBuild: false,
    findings,
    suspectCount: findings.filter((f) => f.suspect).length,
    evidenceGaps: input.record ? evidenceGaps(input.record) : [],
    note: 'advisory suspects report: never fails a build; always print; thresholds are starting values',
  };
}

/** Mark a previously printed report stale if the new report's hash differs. */
export function markSuspectsStale(previousHash: string, report: SuspectsReport): boolean {
  return previousHash !== '' && previousHash !== report.hash;
}

/* ------------------------------------------------------------------ */
/* budgets / LOD / no silent drops                                     */
/* ------------------------------------------------------------------ */

/** Advisory cold shader compile estimate, ms (programs * 80 ms starting value). */
export function shaderCompileEstimateMs(programCount: number): number {
  return Math.max(0, Math.floor(programCount)) * PLACE_STARTING.shaderBudget.compileMsPerProgramCold;
}

/** LOD index 0..thresholds.length for a distance (default thresholds are starting values). */
export function lodLevelForDistance(distM: number, thresholdsM: readonly number[] = [20, 60, 150]): number {
  let level = 0;
  for (const t of thresholdsM) {
    if (distM > t) level++;
    else break;
  }
  return Math.min(level, thresholdsM.length);
}

export interface DropReport {
  requested: number;
  rendered: number;
  dropped: number;
  /** True if anything requested was not rendered/drawn (must be printed, never silent). */
  silent: boolean;
}

/** Explicit drop accounting so nothing disappears silently (budget rule 35). */
export function dropReport(requested: number, rendered: number): DropReport {
  const req = Math.max(0, Math.floor(requested));
  const ren = Math.max(0, Math.floor(rendered));
  const dropped = Math.max(0, req - ren);
  return { requested: req, rendered: ren, dropped, silent: dropped > 0 };
}

/** Route check helper: does any segment between consecutive points cross a boundary value? */
export function routeCrossesBoundary(values: readonly number[], boundary: number): boolean {
  for (let i = 1; i < values.length; i++) {
    const a = values[i - 1] - boundary;
    const b = values[i] - boundary;
    if ((a < 0 && b >= 0) || (a >= 0 && b < 0)) return true;
  }
  return false;
}
