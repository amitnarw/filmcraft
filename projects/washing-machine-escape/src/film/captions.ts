// captions.ts — Film 001 (52 s, 30 fps) narration script v2 + caption track.
//
// Each script line owns a fixed interval; its words are split evenly across
// that interval (sequential, no gaps beyond line boundaries) to form
// WordTiming rows for buildCaptionTrack. Standalone em-dash tokens ("—") are
// stripped from the spoken text (words kept) so chunker word timings stay sane.
import {
  buildCaptionTrack,
  type TimedCaptionChunk,
  type WordTiming,
} from '../three/captionChunker';

export const CAPTION_FPS = 30;
export const CAPTION_FILM_DURATION_SEC = 52;

interface ScriptLine {
  startSec: number;
  endSec: number;
  text: string;
}

const SCRIPT_LINES: readonly ScriptLine[] = [
  {
    startSec: 0,
    endSec: 4,
    text: 'Your washing machine is inching away from the wall again.',
  },
  {
    startSec: 4,
    endSec: 11,
    text: 'Each spin thumps a little louder until the cabinet starts rocking and creeping across the floor, tugging its hoses behind it.',
  },
  {
    startSec: 11,
    endSec: 20,
    text: 'Inside the glass door, one heavy wet blanket has clumped and plastered itself against one side of the drum, while the rest of the laundry tumbles around it.',
  },
  {
    startSec: 20,
    endSec: 28,
    text: "As the speed builds, that lopsided lump becomes a rotating off-centre weight, tugging the drum — and the tub hanging around it — off-centre with every turn.",
  },
  {
    startSec: 28,
    endSec: 36,
    text: "On the way up it passes a wobbly speed where each tug lands in time with the tub's own sway. That's resonance, and the shake peaks there.",
  },
  {
    startSec: 36,
    endSec: 43,
    text: 'The rocking unloads the feet in turn; when the sideways tug beats friction, the machine creeps — walk, by walk — across the tiles.',
  },
  {
    startSec: 43,
    endSec: 47,
    text: 'It was never escaping. Spread the load out and spin it empty-quiet, and the culprit was the load, not a broken machine.',
  },
  {
    startSec: 47,
    endSec: 52,
    text: 'Same washer, same wall, smooth and silent — right where it started.',
  },
];

/** Drop standalone em/en-dash tokens; keep every spoken word, single-spaced. */
const spokenText = (text: string): string =>
  text
    .split(/\s+/)
    .filter((w) => w.length > 0 && w !== '—' && w !== '–')
    .join(' ');

/** Full narration text (spoken form), lines joined with a single space. */
export const SCRIPT_TEXT: string = SCRIPT_LINES.map((l) => spokenText(l.text)).join(' ');

const buildWordTimings = (): WordTiming[] => {
  const out: WordTiming[] = [];
  for (const line of SCRIPT_LINES) {
    const words = spokenText(line.text).split(' ');
    const n = words.length;
    const dur = line.endSec - line.startSec;
    for (let i = 0; i < n; i++) {
      out.push({
        text: words[i],
        start: line.startSec + (i / n) * dur,
        end: line.startSec + ((i + 1) / n) * dur,
      });
    }
  }
  return out;
};

/** Even per-word timings across each line's interval, in reading order. */
export const WORD_TIMINGS: WordTiming[] = buildWordTimings();

/** Total spoken word count (== WORD_TIMINGS.length). */
export const WORD_COUNT: number = WORD_TIMINGS.length;

/** Direct-swap caption track (1-5 word chunks, Remotion start/end frames). */
export const CAPTION_TRACK: TimedCaptionChunk[] = buildCaptionTrack(
  SCRIPT_TEXT,
  WORD_TIMINGS,
  { fps: CAPTION_FPS, filmDurationSec: CAPTION_FILM_DURATION_SEC },
);
