/**
 * Reference wiring for the four 2026-12-27 craft modules.
 *
 * Copy this file with the modules into a project as a starting example, then
 * adapt values to the director's intent. Every value below is a pure function
 * of the Remotion frame (or a value derived from the frame) so 1-tab and 6-tab
 * renders stay identical. All constants inside the modules are STARTING VALUES
 * from the research rulebook, not calibrated gates.
 *
 * Where each sample lands in a real Three.js/Remotion scene:
 *   - feel:      local scene time / rate -> scene clock; shakeX/Y -> camera
 *                offset px; flash.gain -> scene grade (not HUD); title.value ->
 *                DOM/3D caption opacity or transform.
 *   - motionPost: aberrationPx -> low-pass/bloom layer only (never sharp scene;
 *                central ~30% stays clean); bloom -> composer threshold /
 *                intensity; grain -> 2x2 grain pass BEFORE the HUD; graded ->
 *                display-referred grade; selection -> dim non-selected items.
 *   - weather:   wind sample feeds rain slant, sway, clouds, mist, wetness and
 *                pour rate together; near/mid/far layers use rainDrop(...);
 *                fogEndM must stay below the camera far plane; skySize is the
 *                reduced internal atmosphere resolution (history off).
 *   - placeDressing: evaluatePlaceSuspects returns an advisory report only;
 *                print it with evidenceGaps; it never fails a build.
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import {
  FEEL_PRESETS,
  elementState,
  feelRate,
  heldSceneTime,
  shakeOffsetPx,
  telegraphState,
  warmFlashGain,
  type FeelStyle,
} from './feel';
import {
  aberrationOffsetPx,
  bloomParams,
  gradeRgb,
  grainOffset,
  selectionMultipliers,
  vignetteWeight,
} from './motionPost';
import {
  ATMOSPHERE,
  cloudSpeedScale,
  fogEndDistanceM,
  mistOpacity,
  pourRateScale,
  rainDropCount,
  rainSlantDeg,
  skyInternalSize,
  splashKindFor,
  swayAngleDeg,
  wetnessFromWind,
  windAt,
} from './weather';
import {
  cameraMatchesReference,
  dropReport,
  evaluatePlaceSuspects,
  evidenceGaps,
  ladderLayersThrough,
  lodLevelForDistance,
  maxBlindRows,
  routeCrossesBoundary,
  shaderCompileEstimateMs,
  tagEvidence,
} from './placeDressing';

export interface CraftFrameOptions {
  impactFrame: number;
  style?: FeelStyle;
  seed?: number;
}

/** Sample every craft value for one Remotion frame. Pure; no state. */
export function sampleCraftFrame(frame: number, fps: number, opts: CraftFrameOptions) {
  const { impactFrame, style = 'heavy', seed = 7 } = opts;
  const t = frame / fps;
  const impactS = impactFrame / fps;
  const preset = FEEL_PRESETS[style];

  // feel.ts: local scene clock, shake, warm flash and telegraph
  const localTimeS = heldSceneTime(t, impactS, preset.hitstopS);
  const rate = feelRate(style, t, impactS);
  const [shakeX, shakeY] = shakeOffsetPx(frame, impactFrame, {
    ampPx: preset.shakePx,
    fps,
    seed,
  });
  const flash = warmFlashGain(frame, impactFrame, {
    enabled: preset.flash,
    screenFlash: preset.screenFlash,
  });
  const telegraph = telegraphState(frame, impactFrame, { fps });
  const title = elementState(t - 0.4, { entranceS: 0.35, exits: true });

  // motionPost.ts: speed-only aberration, bloom pair, grain, grade, selection
  const speed = 0.02; // replace with the normalised camera speed solved for this frame
  const aberrationPx = aberrationOffsetPx(speed, { shortSidePx: 1080 });
  const bloom = bloomParams(1.0);
  const grain = grainOffset(seed, frame, 10, 10);
  const vignette = vignetteWeight(0.9, 0.9);
  const graded = gradeRgb([0.8, 0.7, 0.6]);
  const selection = selectionMultipliers([true, false]);

  // weather.ts: one wind sample drives every weather motion
  const wind = windAt(t, { seed });
  const weather = {
    wind,
    rainSlantDeg: rainSlantDeg(wind),
    swayAngleDeg: swayAngleDeg(wind),
    cloudSpeedScale: cloudSpeedScale(wind),
    mistOpacity: mistOpacity(wind),
    wetness: wetnessFromWind(wind),
    pourRateScale: pourRateScale(wind),
    nearDrops: rainDropCount('near'),
    roofSplash: splashKindFor('roof'),
    fogEndM: fogEndDistanceM(200),
    skySize: skyInternalSize(1080, 1920),
    atmosphere: ATMOSPHERE,
  };

  return {
    t,
    localTimeS,
    rate,
    shakeX,
    shakeY,
    flash,
    telegraph,
    title,
    aberrationPx,
    bloom,
    grain,
    vignette,
    graded,
    selection,
    weather,
  };
}

/** Example place record + advisory suspects report (placeDressing.ts). */
export function examplePlaceReport() {
  const record = {
    id: 'example-place',
    name: 'Example street',
    tier: 'dressed' as const,
    fields: {
      frontageM: tagEvidence(12, 'measured' as const, 'survey note'),
      windowRhythm: tagEvidence('3 bays', 'seen' as const, 'reference still'),
      roofMaterial: tagEvidence('slate', 'guessed' as const),
    },
    metrics: { cameraFovErrorDeg: 0.6, cameraPositionErrorM: 0.8 },
  };
  const report = evaluatePlaceSuspects({ record });
  return {
    record,
    report,
    gaps: evidenceGaps(record),
    cameraOk: cameraMatchesReference(0.6, 0.8),
    blindRows: maxBlindRows(),
    layers: ladderLayersThrough(record.tier),
    compileBudgetMs: shaderCompileEstimateMs(4),
    lod: lodLevelForDistance(75),
    drops: dropReport(100, 100),
    crossesBoundary: routeCrossesBoundary([0, 50, 100], 40),
  };
}

export const CraftSceneExample: React.FC<{ impactFrame?: number; style?: FeelStyle; seed?: number }> = ({
  impactFrame = 45,
  style = 'heavy',
  seed = 7,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = sampleCraftFrame(frame, fps, { impactFrame, style, seed });

  // In a real scene:
  //   camera.position.x += s.shakeX; camera.position.y += s.shakeY;  (sceneClock uses s.localTimeS/s.rate)
  //   gradeUniforms.warmGain = s.flash.gain; bloom.threshold = s.bloom.threshold; ...
  //   subtitle.style.opacity = String(s.title.value);
  return (
    <AbsoluteFill>
      <div
        data-craft-example
        style={{
          position: 'absolute',
          left: 48,
          top: 48,
          font: '24px sans-serif',
          opacity: s.title.value,
        }}
      >
        {`f${frame} t=${s.t.toFixed(2)}s shake=(${s.shakeX},${s.shakeY})px flash=${s.flash.luminanceGain.toFixed(2)} rain=${s.weather.rainSlantDeg.toFixed(1)}deg`}
      </div>
    </AbsoluteFill>
  );
};
