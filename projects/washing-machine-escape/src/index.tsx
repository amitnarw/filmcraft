import { registerRoot, Composition } from 'remotion';
import { WasherEscape } from './film/FilmV5';
import { RUNTIME_FRAMES, SCENE_RANGES } from './film/motion';

// Per-scene composition ids match review/review-log.csv slugs so
// scripts/render-scene.cjs can derive the composition from scene.slug.
const SCENE_SLUGS = [
  'escape-hook',
  'clump',
  'orbit-tug',
  'resonance',
  'walk',
  'reveal-loop',
] as const;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="WasherEscape"
        component={WasherEscape}
        durationInFrames={RUNTIME_FRAMES}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ startFrame: 0, postQuality: 'final' as const }}
      />
      {SCENE_RANGES.map((range, i) => (
        <Composition
          key={range.id}
          id={SCENE_SLUGS[i]}
          component={WasherEscape}
          durationInFrames={Math.round((range.endSec - range.startSec) * 30)}
          fps={30}
          width={1080}
          height={1920}
          defaultProps={{
            startFrame: Math.round(range.startSec * 30),
            postQuality: 'final' as const,
          }}
        />
      ))}
    </>
  );
};

registerRoot(RemotionRoot);
