/**
 * captionChunker.ts — punctuation-aware caption chunker + Remotion timing helper.
 *
 * Clean-room implementation of the 2026 measured caption grammar (03 §3.6 / §5 P0.4, 05 §6.4-6.5, 07):
 *   - burned-in, one line, white fill, near-black outline + soft shadow, no box, no highlight, no karaoke;
 *   - chunks of 1-5 words, median 2 (mean 2.50, p90 4), ~66.7 chunks/min, ~0.867 s median chunk;
 *   - 99.8% direct swaps: no fades, no gaps, no per-word fades;
 *   - first caption onset <= 0.10 s (default: chunk 1 starts at frame 0 = cold open);
 *   - last caption holds (house option) or clears 0.30-0.45 s before the end (refs: 0.33-0.80 s, 8/12 clips);
 *   - glyph geometry: fill 2.2-2.8% H, outline-inclusive envelope 2.9-3.2%, centre 77.5-78.4% H
 *     (measured refs: fill 2.22-2.58%, envelope 2.93-3.16%, centre 77.46-78.40%).
 *
 * Sentence splitting protects abbreviations/initialisms (D.C., U.S., e.g., Dr.), single initials,
 * and decimals/percentages (2.14, 94.5%, $184.26) from being cut.
 * Everything is pure / deterministic (no clocks, no randomness).
 */
import { clamp } from './frameClock';

/* ------------------------------------------------------------------ */
/* measured targets (constants used by captions + QA)                  */
/* ------------------------------------------------------------------ */

export const CAPTION_REFERENCE = { width: 1080, height: 1920, fps: 30 } as const;

export const CAPTION_GEOMETRY = {
  /** Gate band for white-fill glyph height as a fraction of frame height. */
  fillPct: { min: 0.022, target: 0.024, max: 0.028, measuredMin: 0.0222, measuredMax: 0.0258, measuredMedian: 0.0222 },
  /** Gate band for outline-inclusive glyph envelope. */
  envelopePct: { min: 0.029, target: 0.0298, max: 0.032, measuredMin: 0.0293, measuredMax: 0.0316, measuredMedian: 0.0293 },
  /** Vertical block centre (% of frame height). */
  centrePct: { min: 0.775, target: 0.7795, max: 0.784, measuredMin: 0.7746, measuredMax: 0.784 },
  widthPct: { measuredMin: 0.425, measuredMax: 0.552 },
  words: { min: 1, max: 5, medianTarget: 2, meanMeasured: 2.5, p90Measured: 4 },
  cadence: { chunksPerMinuteMedian: 66.7, chunkDurationMedianSec: 0.867, directSwapPct: 0.998, captionPresentPct: 0.989 },
  lines: 1,
  firstOnsetSecMax: 0.1,
  lastClearBeforeEndSec: { min: 0.33, max: 0.8 },
  lastClearHouseSec: 0.4,
} as const;

export const CAPTION_STYLE = {
  fill: '#ffffff',
  outline: '#05070a',
  fontWeight: 800,
  lineHeight: 1,
  transition: 'none',
  textShadow: '0 3px 8px rgba(0,0,0,0.55)',
  fontFamily: '"Inter", "Archivo", "Arial Black", sans-serif',
} as const;

const DEFAULT_FPS = 30;

/* ------------------------------------------------------------------ */
/* 1. safe sentence splitting                                          */
/* ------------------------------------------------------------------ */

/** Lower-case abbreviations (with or without final period) that must not end a sentence. */
const ABBREVIATIONS = new Set([
  'mr', 'mrs', 'ms', 'dr', 'prof', 'sr', 'jr', 'st', 'vs', 'etc', 'inc', 'ltd', 'co', 'corp', 'no', 'fig',
  'e.g', 'i.e', 'u.s', 'u.k', 'u.s.a', 'u.n', 'e.u', 'd.c', 'a.m', 'p.m', 'b.c', 'a.d', 'ft', 'approx',
  'est', 'dept', 'gov', 'sen', 'rep', 'gen', 'col', 'lt', 'sgt', 'capt', 'jan', 'feb', 'mar', 'apr', 'jun', 'jul', 'aug', 'sep', 'sept', 'oct', 'nov', 'dec',
]);

/** Token ending at `dotIndex` (letters/digits/dots only), e.g. "D.C.", "2.14.", "F.". */
function tokenBeforePeriod(text: string, dotIndex: number): string {
  let i = dotIndex;
  while (i > 0 && /[A-Za-z0-9.]/.test(text[i - 1])) i--;
  return text.slice(i, dotIndex + 1);
}

function isAbbreviation(token: string): boolean {
  const lower = token.toLowerCase();
  if (ABBREVIATIONS.has(lower)) return true;
  const core = lower.slice(0, -1); // drop the final period
  if (!core) return false;
  if (/^[a-z]\.$/.test(lower)) return true; // single initial: "John F. Kennedy"
  // Dotted initialisms: d.c, u.s, u.s.a, e.g, i.e, a.m, p.m
  return /^(?:[a-z]\.)+[a-z]$/.test(core);
}

/**
 * Split narration text into sentences without cutting at abbreviations, initialisms, initials,
 * decimal numbers or percentages. Conservative: when in doubt, do not split.
 */
export function splitSentences(input: string): string[] {
  const text = input.replace(/\s+/g, ' ').trim();
  if (!text) return [];
  const out: string[] = [];
  let start = 0;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (ch !== '.' && ch !== '!' && ch !== '?') continue;
    let j = i + 1;
    while (j < text.length && /[!?.]/.test(text[j])) j++; // absorb "?!", "..."
    while (j < text.length && /["'”’)\]]/.test(text[j])) j++; // closing quotes/brackets stay with the sentence
    if (j < text.length && !/\s/.test(text[j])) {
      i = j - 1; // punctuation inside a token, e.g. 2.14 or a URL
      continue;
    }
    if (ch === '.') {
      const token = tokenBeforePeriod(text, i);
      if (token.includes('..') || isAbbreviation(token)) {
        i = j - 1;
        continue;
      }
    }
    let k = j;
    while (k < text.length && /\s/.test(text[k])) k++;
    // A new sentence normally starts with a capital/digit/quote. Lowercase means the period
    // was part of something else ("... 2.14 percent", "Dr. smith"): keep it in this sentence.
    if (k < text.length && /[a-z]/.test(text[k])) {
      i = j - 1;
      continue;
    }
    out.push(text.slice(start, j).trim());
    start = j;
    while (start < text.length && /\s/.test(text[start])) start++;
    i = start - 1;
  }
  if (start < text.length) out.push(text.slice(start).trim());
  return out.filter((s) => s.length > 0);
}

/* ------------------------------------------------------------------ */
/* 2. word chunking (1-5 words, 2-word median, no dangling function words) */
/* ------------------------------------------------------------------ */

export interface ChunkOptions {
  minWords?: number; // default 1
  maxWords?: number; // default 5
  /** Preferred mean words per chunk; 2.5 reproduces the measured median-2 / mean-2.50 shape. */
  wordsPerChunk?: number; // default 2.5
  /** Move a function word off a chunk end ("the price of" | "the grid" -> "the price" | "of the grid"). */
  avoidDangling?: boolean; // default true
}

const SMALL_WORDS = new Set([
  'a', 'an', 'the', 'and', 'or', 'but', 'nor', 'so', 'yet', 'of', 'to', 'in', 'on', 'at', 'by', 'for', 'from', 'with', 'as',
  'is', 'are', 'was', 'were', 'be', 'been', 'being', 'am', 'that', 'this', 'these', 'those', 'it', 'its', 'he', 'she', 'they',
  'we', 'you', 'i', 'his', 'her', 'their', 'our', 'your', 'my', 'if', 'than', 'then', 'when', 'while', 'into', 'onto', 'upon',
  'per', 'via', 'not', 'no', 'do', 'does', 'did', 'has', 'have', 'had', 'will', 'would', 'can', 'could', 'should', 'may',
  'might', 'must', 'just', 'up', 'out', 'off', 'over', 'under', 'about',
]);

const WORD_RE = /[\p{L}\p{N}]/u;

export function tokenizeWords(text: string): string[] {
  return text.split(/\s+/).filter((w) => w.length > 0 && WORD_RE.test(w));
}

export function isSmallWord(word: string): boolean {
  return SMALL_WORDS.has(word.toLowerCase().replace(/[^\p{L}']/gu, ''));
}

const endsWithClauseBreak = (word: string): boolean => /[,;:—–][)"'”’]*$/.test(word);

/**
 * Chunk one sentence. Deterministic size plan: k = ceil(n / wordsPerChunk) chunks with the
 * remainder placed at the END (so phrases build toward the beat), then boundary repair for
 * dangling function words and clause punctuation. Every chunk is between 1 and maxWords.
 */
export function chunkSentence(sentence: string, opts: ChunkOptions = {}): string[][] {
  const minWords = Math.max(1, Math.min(5, Math.round(opts.minWords ?? 1)));
  const maxWords = Math.max(minWords, Math.min(8, Math.round(opts.maxWords ?? 5)));
  const preferred = Math.max(1.05, Math.min(maxWords, opts.wordsPerChunk ?? 2.5));
  const avoidDangling = opts.avoidDangling ?? true;
  const words = tokenizeWords(sentence);
  const n = words.length;
  if (n === 0) return [];

  let k = Math.max(1, Math.ceil(n / preferred), Math.ceil(n / maxWords));
  k = Math.min(k, n, Math.max(1, Math.floor(n / minWords)));
  const base = Math.floor(n / k);
  const extra = n % k;
  const sizes: number[] = Array.from({ length: k }, (_, i) => base + (i >= k - extra ? 1 : 0));

  // "The" | "bill rose" is a weak first caption: borrow a word from the next chunk instead.
  if (k > 1 && sizes[0] === 1 && sizes[1] > minWords && isSmallWord(words[0])) {
    sizes[0] += 1;
    sizes[1] -= 1;
  }

  const chunks: string[][] = [];
  let wi = 0;
  for (let c = 0; c < k; c++) {
    chunks.push(words.slice(wi, wi + sizes[c]));
    wi += sizes[c];
  }

  if (avoidDangling) {
    for (let i = 0; i < chunks.length - 1; i++) {
      const left = chunks[i];
      const right = chunks[i + 1];
      // 1) Never end a chunk on a function word if a one-word move fixes it. Do not strand
      //    a lone function word either ("of the" | "grid went up" must not become "of" | ...).
      if (left.length > minWords && isSmallWord(left[left.length - 1])) {
        const stranded = left.length === 2 && isSmallWord(left[0]);
        if (right.length < maxWords && !stranded) {
          right.unshift(left.pop() as string);
        } else if (left.length < maxWords && right.length > minWords) {
          left.push(right.shift() as string);
        }
      }
      // 2) Prefer to break right after a comma / semicolon / colon / dash.
      if (!endsWithClauseBreak(left[left.length - 1]) && left.length < maxWords && right.length > minWords) {
        if (endsWithClauseBreak(right[0]) && !isSmallWord(right[0])) left.push(right.shift() as string);
      }
    }
  }
  return chunks.filter((c) => c.length > 0);
}

export interface CaptionChunk {
  id: number;
  sentence: number;
  text: string;
  words: string[];
  /** Global word offsets in the chunked script (0-based, end exclusive). */
  wordStart: number;
  wordEnd: number;
}

/** Split + chunk a whole script. Pure; output order = reading order. */
export function chunkScript(script: string, opts: ChunkOptions = {}): CaptionChunk[] {
  const out: CaptionChunk[] = [];
  const sentences = splitSentences(script);
  let wordIndex = 0;
  sentences.forEach((sentence, si) => {
    for (const words of chunkSentence(sentence, opts)) {
      out.push({
        id: out.length,
        sentence: si,
        words,
        text: words.join(' '),
        wordStart: wordIndex,
        wordEnd: wordIndex + words.length,
      });
      wordIndex += words.length;
    }
  });
  return out;
}

/* ------------------------------------------------------------------ */
/* 3. timing from word timestamps (seconds)                            */
/* ------------------------------------------------------------------ */

/** Word alignment row (approved human read or caption timing): text plus start/end in seconds on the film timeline. */
export interface WordTiming {
  text: string;
  start: number;
  end: number;
}

export interface ChunkTime {
  chunk: CaptionChunk;
  /** First / last spoken word time in the chunk (seconds). */
  start: number;
  end: number;
}

/** Normalised key for matching script words to timing words: punctuation-insensitive. */
export const normaliseWord = (word: string): string => word.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '');

/**
 * Attach word timestamps to chunks. A timing row may hold several space-separated words;
 * its span is split across them by character count. Matching is sequential and tolerant of
 * up to 4 skipped timing tokens so an ASR/script spelling mismatch cannot desynchronise
 * the rest of the track.
 */
export function timeChunks(chunks: readonly CaptionChunk[], timings: readonly WordTiming[]): ChunkTime[] {
  if (chunks.length === 0) return [];
  const tokens: WordTiming[] = [];
  for (const t of timings) {
    const parts = t.text.split(/\s+/).filter((p) => normaliseWord(p).length > 0);
    if (parts.length === 0) continue;
    const dur = Math.max(0, t.end - t.start);
    const total = parts.reduce((a, p) => a + p.length, 0) || 1;
    let acc = 0;
    for (const p of parts) {
      const a = t.start + (acc / total) * dur;
      acc += p.length;
      tokens.push({ text: p, start: a, end: t.start + (acc / total) * dur });
    }
  }
  if (tokens.length === 0) throw new Error('timeChunks: no usable word timings');

  const out: ChunkTime[] = [];
  let cursor = 0;
  for (const chunk of chunks) {
    let start = Number.POSITIVE_INFINITY;
    let end = Number.NEGATIVE_INFINITY;
    for (const word of chunk.words) {
      const key = normaliseWord(word);
      if (!key) continue;
      let idx = -1;
      const limit = Math.min(tokens.length, cursor + 5);
      for (let k = cursor; k < limit; k++) {
        if (normaliseWord(tokens[k].text) === key) {
          idx = k;
          break;
        }
      }
      if (idx < 0) {
        if (cursor >= tokens.length) continue;
        idx = cursor; // unmatched word: consume the next timing slot, never go backwards
      }
      start = Math.min(start, tokens[idx].start);
      end = Math.max(end, tokens[idx].end);
      cursor = idx + 1;
    }
    if (!Number.isFinite(start)) {
      start = 0;
      end = 0;
    }
    out.push({ chunk, start, end: Math.max(end, start) });
  }
  return out;
}

/* ------------------------------------------------------------------ */
/* 4. direct swaps + Remotion frames                                   */
/* ------------------------------------------------------------------ */

export interface DirectSwapOptions {
  fps?: number; // default 30
  /** Film / sequence duration in seconds. Used for the last chunk's end. */
  filmDurationSec?: number;
  /** First chunk start (seconds). Default 0 = caption on screen at frame 0 (cold open, <= 0.10 s gate). */
  firstStartSec?: number;
  /** true: hold the last chunk to the final frame. false (default): clear before the end. */
  holdLast?: boolean;
  /** Seconds before film end where the last caption clears when holdLast is false. Default 0.4 (house 0.30-0.45). */
  lastClearBeforeEndSec?: number;
  /** Minimum frames per chunk when enforcing monotonic swaps. Default 1. */
  minFramesPerChunk?: number;
}

export interface TimedCaptionChunk extends CaptionChunk {
  startTime: number;
  endTime: number;
  /** Inclusive first frame. */
  startFrame: number;
  /** Exclusive end frame (render while startFrame <= frame < endFrame). */
  endFrame: number;
}

/**
 * Convert spoken chunk times into a direct-swap caption track. Every non-last chunk ends on
 * the exact frame the next chunk starts (endFrame === next.startFrame): no gap, no fade, no
 * cross-fade. Start frames come from the first spoken word of each chunk; the first chunk
 * defaults to frame 0 and each swap is guaranteed at least one frame.
 */
export function toDirectSwaps(timed: readonly ChunkTime[], opts: DirectSwapOptions = {}): TimedCaptionChunk[] {
  const n = timed.length;
  if (n === 0) return [];
  const fps = opts.fps ?? DEFAULT_FPS;
  const minFrames = Math.max(1, Math.round(opts.minFramesPerChunk ?? 1));
  const filmFrames = opts.filmDurationSec != null ? Math.max(1, Math.round(opts.filmDurationSec * fps)) : undefined;
  const firstStart = Math.max(0, opts.firstStartSec ?? 0);

  const starts: number[] = [];
  for (let i = 0; i < n; i++) {
    const rawSec = i === 0 ? firstStart : Math.max(0, timed[i].start);
    let sf = Math.round(rawSec * fps);
    if (i > 0) sf = Math.max(sf, starts[i - 1] + minFrames);
    if (filmFrames != null) sf = Math.min(sf, Math.max(0, filmFrames - 1));
    starts.push(sf);
  }

  const lastClearFrames = Math.max(0, Math.round((opts.lastClearBeforeEndSec ?? CAPTION_GEOMETRY.lastClearHouseSec) * fps));
  const out: TimedCaptionChunk[] = [];
  for (let i = 0; i < n; i++) {
    const startFrame = starts[i];
    let endFrame: number;
    if (i < n - 1) {
      endFrame = starts[i + 1]; // direct swap: no gap, previous ends exactly where next begins
    } else if (opts.holdLast) {
      endFrame = filmFrames ?? Math.max(startFrame + 1, Math.round(timed[i].end * fps));
    } else if (filmFrames != null) {
      endFrame = Math.max(startFrame + 1, filmFrames - lastClearFrames);
    } else {
      endFrame = Math.max(startFrame + 1, Math.round(timed[i].end * fps));
    }
    out.push({
      ...timed[i].chunk,
      startTime: startFrame / fps,
      endTime: endFrame / fps,
      startFrame,
      endFrame,
    });
  }
  return out;
}

export interface TrackOptions extends ChunkOptions, DirectSwapOptions {
  /** Film / sequence duration in seconds; strongly recommended so the last caption can clear. */
  filmDurationSec?: number;
}

/** One-call Remotion helper: script + word timings -> chunks with startFrame/endFrame. */
export function buildCaptionTrack(script: string, timings: readonly WordTiming[], opts: TrackOptions = {}): TimedCaptionChunk[] {
  const chunks = chunkScript(script, opts);
  return toDirectSwaps(timeChunks(chunks, timings), opts);
}

/** Which caption (if any) is on screen at an absolute frame. Direct-swap lookup, no state. */
export function activeCaptionAt(track: readonly TimedCaptionChunk[], frame: number): TimedCaptionChunk | null {
  for (const c of track) {
    if (frame >= c.startFrame && frame < c.endFrame) return c;
  }
  return null;
}

/* ------------------------------------------------------------------ */
/* 5. glyph size / placement constants + CSS helper                    */
/* ------------------------------------------------------------------ */

export interface GlyphMetricsOptions {
  /** Frame height in px; default 1920. */
  frameHeight?: number;
  /** Fill glyph height as a fraction of H; default 0.024 (gate 0.022-0.028). */
  fillPct?: number;
  /** Outline-inclusive envelope as a fraction of H; default 0.0298 (gate 0.029-0.032). */
  envelopePct?: number;
  /** Vertical block centre as a fraction of H; default 0.7795 (gate 0.775-0.784). */
  centrePct?: number;
  /** Cap height as a fraction of font size (Inter/Archivo ExtraBold ~0.72-0.73; calibrate at 1080p). */
  capHeightEm?: number;
  fontWeight?: number;
  fontFamily?: string;
}

export interface GlyphMetrics {
  frameHeight: number;
  fillPx: number;
  envelopePx: number;
  /** Outline thickness per side if the stroke is painted BENEATH the fill (paint-order: stroke). */
  outlinePx: number;
  /** Stroke width for CSS -webkit-text-stroke (centred stroke; total envelope grows by ~stroke). */
  cssStrokePx: number;
  capHeightEm: number;
  fontSizePx: number;
  centrePx: number;
  topPct: number;
  fontWeight: number;
  fontFamily: string;
  lineHeight: number;
}

/** Convert the measured percentage targets into px for a given frame height. */
export function captionGlyphMetrics(opts: GlyphMetricsOptions = {}): GlyphMetrics {
  const frameHeight = opts.frameHeight ?? CAPTION_REFERENCE.height;
  const fillPct = clamp(opts.fillPct ?? CAPTION_GEOMETRY.fillPct.target, 0.008, 0.15);
  const envelopePct = Math.max(fillPct, opts.envelopePct ?? CAPTION_GEOMETRY.envelopePct.target);
  const centrePct = clamp(opts.centrePct ?? CAPTION_GEOMETRY.centrePct.target, 0.5, 0.95);
  const capHeightEm = clamp(opts.capHeightEm ?? 0.727, 0.5, 1);
  const fillPx = fillPct * frameHeight;
  const envelopePx = envelopePct * frameHeight;
  return {
    frameHeight,
    fillPx,
    envelopePx,
    outlinePx: (envelopePx - fillPx) / 2,
    cssStrokePx: envelopePx - fillPx,
    capHeightEm,
    fontSizePx: fillPx / capHeightEm,
    centrePx: centrePct * frameHeight,
    topPct: centrePct * 100,
    fontWeight: opts.fontWeight ?? CAPTION_STYLE.fontWeight,
    fontFamily: opts.fontFamily ?? CAPTION_STYLE.fontFamily,
    lineHeight: CAPTION_STYLE.lineHeight,
  };
}

/**
 * Inline CSS for a Remotion DOM caption layer (one line, direct swap). Spread as style on a
 * positioned div inside AbsoluteFill; render only the active chunk (see activeCaptionAt).
 * Calibration note: fonts differ in cap-height; measure the rendered glyph fill/envelope on
 * the 1080x1920 frame and nudge capHeightEm / cssStrokePx to land in the gate bands above.
 */
export function captionCss(metrics: GlyphMetrics = captionGlyphMetrics()): Record<string, string | number> {
  return {
    position: 'absolute',
    left: 0,
    right: 0,
    top: `${metrics.topPct.toFixed(3)}%`,
    transform: 'translateY(-50%)',
    textAlign: 'center',
    whiteSpace: 'nowrap',
    fontFamily: metrics.fontFamily,
    fontWeight: metrics.fontWeight,
    fontSize: `${metrics.fontSizePx.toFixed(2)}px`,
    lineHeight: metrics.lineHeight,
    letterSpacing: '-0.01em',
    color: CAPTION_STYLE.fill,
    WebkitTextStroke: `${metrics.cssStrokePx.toFixed(2)}px ${CAPTION_STYLE.outline}`,
    paintOrder: 'stroke fill',
    textShadow: CAPTION_STYLE.textShadow,
    transition: CAPTION_STYLE.transition, // direct swap only: no fades, no slides
    pointerEvents: 'none',
  };
}

/* ------------------------------------------------------------------ */
/* 6. QA summary against the measured targets                          */
/* ------------------------------------------------------------------ */

export interface CaptionTrackStats {
  chunks: number;
  chunksPerMinute: number;
  meanWords: number;
  medianWords: number;
  maxWords: number;
  chunksWithOneWord: number;
  medianDurationSec: number;
  /** Number of consecutive pairs where endFrame !== next.startFrame. Direct swap target: 0. */
  nonSwapBoundaries: number;
  gapFrames: number;
  overlapFrames: number;
  firstStartFrame: number;
}

function median(sorted: readonly number[]): number {
  if (sorted.length === 0) return 0;
  const mid = sorted.length >> 1;
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

/** Compute gate-relevant caption stats (QA use; compare with CAPTION_GEOMETRY.cadence). */
export function summarizeCaptions(track: readonly TimedCaptionChunk[], fps = DEFAULT_FPS): CaptionTrackStats {
  const n = track.length;
  if (n === 0) {
    return { chunks: 0, chunksPerMinute: 0, meanWords: 0, medianWords: 0, maxWords: 0, chunksWithOneWord: 0, medianDurationSec: 0, nonSwapBoundaries: 0, gapFrames: 0, overlapFrames: 0, firstStartFrame: 0 };
  }
  const wordCounts = track.map((c) => c.words.length);
  const wordCountsSorted = [...wordCounts].sort((a, b) => a - b);
  const durations = track.map((c) => (c.endFrame - c.startFrame) / fps).sort((a, b) => a - b);
  let nonSwapBoundaries = 0;
  let gapFrames = 0;
  let overlapFrames = 0;
  for (let i = 0; i < n - 1; i++) {
    const delta = track[i + 1].startFrame - track[i].endFrame;
    if (delta !== 0) nonSwapBoundaries++;
    if (delta > 0) gapFrames += delta;
    if (delta < 0) overlapFrames -= delta;
  }
  const spanSec = (track[n - 1].endFrame - track[0].startFrame) / fps;
  return {
    chunks: n,
    chunksPerMinute: spanSec > 0 ? (n / spanSec) * 60 : 0,
    meanWords: wordCounts.reduce((a, b) => a + b, 0) / n,
    medianWords: median(wordCountsSorted),
    maxWords: wordCountsSorted[n - 1],
    chunksWithOneWord: wordCounts.filter((c) => c === 1).length,
    medianDurationSec: median(durations),
    nonSwapBoundaries,
    gapFrames,
    overlapFrames,
    firstStartFrame: track[0].startFrame,
  };
}
