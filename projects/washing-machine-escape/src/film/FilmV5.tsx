/**
 * Film 001 v5 composition root — real sourced set + Cycles-baked lighting.
 * Scene 1 hook uses the closed-door topfrank2013 washer (CC-BY-4.0) and the
 * sourced laundry-room kit. Picture remains Three.js/Remotion; baked env,
 * SH probes and shell lightmaps come from the offline Cycles v2 bake.
 * Camera, motion, captions and scene ranges remain film-global from the
 * existing modules. Later cutaway scenes will add the v5 washer interior and
 * cloth/water playback on top of this same world.
 */
import { useLayoutEffect, useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useFrame, useThree } from '@react-three/fiber';
import type { PerspectiveCamera } from 'three';

import { GL_PROPS, PostPipeline } from '../three/postPipeline';
import { activeCaptionAt, captionCss, captionGlyphMetrics } from '../three/captionChunker';
import { machineStateAt } from './motion';
import { cameraPoseAt } from './camera';
import { CAPTION_TRACK } from './captions';
import { LightingV5, LIGHTING_CALIB } from './v5/LightingV5';
import { SetV5 } from './v5/SetV5';
import { Scene02Set, SCENE02_START_FRAME, SCENE02_FRAMES } from './v5/Scene02Set';
import { Scene03Set, SCENE03_START_FRAME, SCENE03_FRAMES } from './v5/Scene03Set';
import { Scene04Set, SCENE04_START_FRAME, SCENE04_FRAMES } from './v5/Scene04Set';
import { Scene05Set, SCENE05_START_FRAME, SCENE05_FRAMES } from './v5/Scene05Set';
import { Scene06Set, SCENE06_START_FRAME, SCENE06_FRAMES } from './v5/Scene06Set';
import type { CameraPoseOut } from './types';

/* Scene windows (film-global frames, 30 fps): Scene 1 locked v5 = 0..329;
 * Scene 2 (clump) = 330..599; Scene 3 (orbit-tug) = 600..839; Scene 4
 * (resonance) = 840..1079; Scene 5 (walk) = 1080..1289; Scene 6
 * (reveal-loop) = 1290..1559. */
const SCENE02_END = SCENE02_START_FRAME + SCENE02_FRAMES; // 600
const SCENE03_END = SCENE03_START_FRAME + SCENE03_FRAMES; // 840
const SCENE04_END = SCENE04_START_FRAME + SCENE04_FRAMES; // 1080
const SCENE05_END = SCENE05_START_FRAME + SCENE05_FRAMES; // 1290
const SCENE06_END = SCENE06_START_FRAME + SCENE06_FRAMES; // 1560

export interface WasherEscapeProps {
  /** film-global frame offset (0 for the full composition) */
  startFrame?: number;
  postQuality?: 'final' | 'draft';
}

function CameraRig({ pose }: { pose: CameraPoseOut }) {
  const camera = useThree((s) => s.camera);
  useLayoutEffect(() => {
    const pc = camera as PerspectiveCamera;
    pc.position.set(pose.position[0], pose.position[1], pose.position[2]);
    pc.lookAt(pose.target[0], pose.target[1], pose.target[2]);
    pc.rotateZ((pose.rollDeg * Math.PI) / 180);
    pc.near = 0.05;
    pc.far = 80;
    if ('fov' in pc) {
      pc.fov = pose.fov;
      pc.updateProjectionMatrix();
    }
  });
  return null;
}

/**
 * Video renders keep one page alive across frames; R3F/GL prop reconciliation
 * can reset gl.toneMappingExposure to the canvas default between frames.
 * Re-apply the radiometric v5 exposure on every R3F frame (before the post
 * composer renders) so every frame matches the individual stills.
 */
function ExposureLock({ value }: { value: number }) {
  const gl = useThree((s) => s.gl);
  useFrame(() => {
    gl.toneMappingExposure = Math.max(0.05, value);
  });
  return null;
}

export const WasherEscape: React.FC<WasherEscapeProps> = ({
  startFrame = 0,
  postQuality = 'final',
}) => {
  const localFrame = useCurrentFrame();
  const frame = startFrame + localFrame;
  const state = useMemo(() => machineStateAt(frame), [frame]);
  const pose = useMemo(() => cameraPoseAt(frame), [frame]);
  const caption = activeCaptionAt(CAPTION_TRACK, frame);
  const capStyle = useMemo(() => captionCss(captionGlyphMetrics({ frameHeight: 1920 })), []);

  return (
    <AbsoluteFill style={{ backgroundColor: '#171310' }}>
      <ThreeCanvas width={1080} height={1920} gl={GL_PROPS} shadows>
        <PostPipeline
          quality={postQuality}
          exposure={LIGHTING_CALIB.v2.exposure}
          grainOpacity={postQuality === 'final' ? 0.015 : 0}
          dof={{
            focusDistance: pose.focusDistance,
            focusRange: 1.8,
            bokehScale: 2.0,
            resolutionScale: 0.5,
          }}
          bloom={{ intensity: 0.35, luminanceThreshold: 0.85, radius: 0.55 }}
          vignette={{ offset: 0.3, darkness: 0.45 }}
        >
          <ExposureLock value={LIGHTING_CALIB.v2.exposure} />
          <CameraRig pose={pose} />
          <LightingV5 quality={postQuality === 'final' ? 'final' : 'draft'} version="v2" />
          {frame >= SCENE02_START_FRAME && frame < SCENE06_END ? (
            frame < SCENE02_END ? (
              /* Scene 2 (clump, locked): cutaway porthole + Blender Cloth bake in the drum. */
              <Scene02Set version="v2" state={state} frame={frame} />
            ) : frame < SCENE03_END ? (
              /* Scene 3 (orbit-tug, locked): same cutaway + cloth under truck / high-angle shots. */
              <Scene03Set version="v2" state={state} frame={frame} />
            ) : frame < SCENE04_END ? (
              /* Scene 4 (resonance, locked): same cutaway + cloth under telephoto / Dutch roll shots. */
              <Scene04Set version="v2" state={state} frame={frame} />
            ) : frame < SCENE05_END ? (
              /* Scene 5 (walk, locked): same cutaway + cloth + owner figure + floor scuff trail. */
              <Scene05Set version="v2" state={state} frame={frame} />
            ) : (
              /* Scene 6 (reveal-loop): door opens/closes, load spreads, closed-door GLB loop return. */
              <Scene06Set version="v2" state={state} frame={frame} />
            )
          ) : (
            /* Scene 1 hook (locked): door closed at 0. */
            <SetV5 version="v2" state={state} doorOpen={0} />
          )}
        </PostPipeline>
      </ThreeCanvas>
      {caption ? (
        <AbsoluteFill style={{ pointerEvents: 'none' }}>
          <div style={capStyle}>{caption.text}</div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

// Kept as a tag for tooling/tests that identify the v5 composition.
export const V5_LIGHTING_VERSION = 'v2' as const;
