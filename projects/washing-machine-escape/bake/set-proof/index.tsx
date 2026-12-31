/**
 * Throwaway lighting/set proof entry for Film 001 v5 (NOT wired into src/index.tsx).
 * Renders the SetV5 + LightingV5 modules from src/film/v5 with film camera poses
 * and the film PostPipeline so the manager can verify the look before wiring
 * Film.tsx. Run from projects/remotion:
 *   node node_modules/@remotion/cli/remotion-cli.js still ../washing-machine-escape/bake/set-proof/index.tsx ProofHero out.png --frame=0
 */
import { useLayoutEffect } from 'react';
import { AbsoluteFill, Composition, registerRoot } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import type { PerspectiveCamera } from 'three';
import { GL_PROPS, PostPipeline } from '../../src/three/postPipeline';
import { cameraPoseAt } from '../../src/film/camera';
import type { CameraPoseOut, Vec3 } from '../../src/film/types';
import { LIGHTING_CALIB } from '../../src/film/v5/LightingV5';
import { LightingV5 } from '../../src/film/v5/LightingV5';
import { SetV5 } from '../../src/film/v5/SetV5';

function CameraRig({ pose }: { pose: CameraPoseOut }) {
  const camera = useThree((s) => s.camera);
  useLayoutEffect(() => {
    const pc = camera as PerspectiveCamera;
    pc.position.set(pose.position[0], pose.position[1], pose.position[2]);
    pc.lookAt(pose.target[0], pose.target[1], pose.target[2]);
    pc.rotateZ((pose.rollDeg * Math.PI) / 180);
    pc.near = 0.05;
    pc.far = 80;
    pc.fov = pose.fov;
    pc.updateProjectionMatrix();
  });
  return null;
}

const pose = (position: Vec3, target: Vec3, fov: number, focusDistance = 1.2): CameraPoseOut => ({
  position,
  target,
  fov,
  rollDeg: 0,
  focusDistance,
});

const HERO = cameraPoseAt(0); // film hero pose (camera.ts shot 1 start)
const WIDE = pose([-0.55, 1.15, 2.85], [-0.55, 0.85, -0.4], 66, 2.6);
const CLOSEUP = pose([0, 0.6, 0.62], [0, 0.55, 0], 71, 0.8);

const ProofFrame: React.FC<{ cam: CameraPoseOut; width: number; height: number }> = ({ cam, width, height }) => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    <ThreeCanvas width={width} height={height} gl={GL_PROPS} shadows>
      <PostPipeline
        quality="draft"
        exposure={LIGHTING_CALIB.v2.exposure}
        dof={{ enabled: false }}
        bloom={{ intensity: 0.35, luminanceThreshold: 0.85, radius: 0.55 }}
        vignette={{ offset: 0.3, darkness: 0.45 }}
        grainOpacity={0}
      >
        <CameraRig pose={cam} />
        <LightingV5 quality="draft" version="v2" />
        <SetV5 version="v2" />
      </PostPipeline>
    </ThreeCanvas>
  </AbsoluteFill>
);

const W = 540;
const H = 960;

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="ProofHero" component={() => <ProofFrame cam={HERO} width={W} height={H} />} durationInFrames={1} fps={30} width={W} height={H} />
    <Composition id="ProofWide" component={() => <ProofFrame cam={WIDE} width={W} height={H} />} durationInFrames={1} fps={30} width={W} height={H} />
    <Composition id="ProofCloseup" component={() => <ProofFrame cam={CLOSEUP} width={W} height={H} />} durationInFrames={1} fps={30} width={W} height={H} />
  </>
);

registerRoot(RemotionRoot);
