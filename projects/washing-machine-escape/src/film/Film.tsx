/**
 * Film 001 composition root (manager-integrated).
 * One continuous laundry-room world; per-frame state is a pure function of the
 * Remotion frame (motion.ts + camera.ts). Per-scene compositions pass
 * startFrame so the Review-UI chunk renderer renders local frames 0..len-1
 * while captions/camera/motion stay on the film-global timeline.
 */
import { useEffect, useLayoutEffect, useMemo, useState } from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import {
  BoxGeometry,
  Color,
  Fog,
  Mesh,
  MeshBasicMaterial,
  Object3D,
  PMREMGenerator,
  PlaneGeometry,
  RectAreaLight,
  Scene,
  type PerspectiveCamera,
} from 'three';
import { RectAreaLightUniformsLib } from 'three/examples/jsm/lights/RectAreaLightUniformsLib.js';

import { GL_PROPS, PostPipeline } from '../three/postPipeline';
import { activeCaptionAt, captionCss, captionGlyphMetrics } from '../three/captionChunker';
import { machineStateAt } from './motion';
import { cameraPoseAt } from './camera';
import { CAPTION_TRACK } from './captions';
import { LaundrySet } from './Set';
import { WasherInterior } from './Interior';
import type { CameraPoseOut } from './types';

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

// RectAreaLight (window softbox) requires the LTC uniforms lib before any
// RectAreaLight is created — init once at module load (docs requirement).
RectAreaLightUniformsLib.init();

function basicMat(r: number, g: number, b: number, side?: THREE_SIDES): MeshBasicMaterial {
  const m = new MeshBasicMaterial({ color: new Color(r, g, b) });
  if (side) m.side = side;
  return m;
}
type THREE_SIDES = MeshBasicMaterial['side'];

/**
 * Blender-World equivalent: a miniature of our own room + garden baked to a
 * PMREM environment, so PBR surfaces get soft image-based light and glossy
 * enamel/chrome reflect the actual window shape and garden bounce.
 */
function buildEnvScene(): Scene {
  const env = new Scene();
  const room = new Mesh(new BoxGeometry(12, 7, 12), basicMat(0.62, 0.57, 0.5, 2));
  room.material.side = 1; // BackSide
  room.position.y = 1.1;
  env.add(room);
  const floor = new Mesh(new PlaneGeometry(12, 12), basicMat(0.5, 0.42, 0.33));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -2.3;
  env.add(floor);
  // Window wall (-Z): bright overcast sky rectangle, garden green below it.
  const skyWin = new Mesh(new PlaneGeometry(3.4, 2.7), basicMat(5.2, 5.9, 6.8));
  skyWin.position.set(-1.7, 1.9, -5.9);
  env.add(skyWin);
  const gardenWin = new Mesh(new PlaneGeometry(3.4, 1.3), basicMat(0.55, 0.95, 0.5));
  gardenWin.position.set(-1.7, 0.15, -5.92);
  env.add(gardenWin);
  // Warm bounce card opposite the window + cool card on the left.
  const warmCard = new Mesh(new PlaneGeometry(5, 2.6), basicMat(1.7, 1.3, 0.85));
  warmCard.position.set(5.9, 1.2, 0.5);
  warmCard.rotation.y = -Math.PI / 2;
  env.add(warmCard);
  const coolCard = new Mesh(new PlaneGeometry(4, 2), basicMat(0.75, 0.9, 1.15));
  coolCard.position.set(-5.9, 1.6, 1);
  coolCard.rotation.y = Math.PI / 2;
  env.add(coolCard);
  return env;
}

function EnvironmentRig() {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  useEffect(() => {
    const pmrem = new PMREMGenerator(gl);
    const tex = pmrem.fromScene(buildEnvScene(), 0.06, 0.1, 100).texture;
    scene.environment = tex;
    (scene as { environmentIntensity?: number }).environmentIntensity = 0.3;
    scene.fog = new Fog(0xdfe6da, 9, 26);
    return () => {
      scene.environment = null;
      scene.fog = null;
      tex.dispose();
      pmrem.dispose();
    };
  }, [gl, scene]);
  return null;
}

function Lights() {
  const scene = useThree((s) => s.scene);
  const [target] = useState(() => new Object3D());
  useEffect(() => {
    target.position.set(0.35, 0.35, 0.7);
    scene.add(target);
    return () => {
      scene.remove(target);
    };
  }, [scene, target]);
  // Blender area-light-in-window equivalent: rect softbox matched to the real
  // window opening (0.9 x 1.1 m at x=-1.0, rear wall), aimed into the room.
  const windowLight = useMemo(() => {
    const l = new RectAreaLight('#eaf2ff', 3.2, 0.95, 1.15);
    l.position.set(-1.0, 1.5, -0.52);
    l.lookAt(0.25, 0.45, 1.1);
    return l;
  }, []);
  // Warm bounce card from the opposite side (poor-man's GI fill).
  const bounceLight = useMemo(() => {
    const l = new RectAreaLight('#ffe3b8', 0.5, 2.2, 1.4);
    l.position.set(1.45, 1.25, 0.9);
    l.lookAt(0, 0.55, 0);
    return l;
  }, []);
  return (
    <>
      <hemisphereLight args={['#dfeaf5', '#8a7a63', 0.14]} />
      <primitive object={windowLight} />
      <primitive object={bounceLight} />
      {/* Sun through the window: the only shadow caster. The wall planes do
          not cast, so the frame/mullions throw the window-shaped pattern. */}
      <directionalLight
        position={[-1.7, 2.7, -2.4]}
        intensity={2.7}
        color="#fff0da"
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-3}
        shadow-camera-right={3}
        shadow-camera-top={3}
        shadow-camera-bottom={-3}
        shadow-camera-near={0.5}
        shadow-camera-far={9}
        shadow-bias={-0.0003}
        shadow-normalBias={0.02}
        shadow-radius={4}
        shadow-intensity={1.0}
        target={target}
      />
      {/* Cool camera-right fill, shadowless */}
      <directionalLight position={[2.4, 2.1, 1.6]} intensity={0.15} color="#bcd3ff" />
      {/* Tungsten pendant practical (visible fixture in Set) — warm accent only */}
      <pointLight position={[0.85, 2.3, 0.35]} intensity={2.2} distance={7} decay={2} color="#ffd9a8" />
    </>
  );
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
          exposure={0.96}
          grainOpacity={postQuality === 'final' ? 0.015 : 0}
          dof={{
            focusDistance: pose.focusDistance,
            focusRange: 1.8,
            bokehScale: 2.0,
            resolutionScale: 0.5,
          }}
          bloom={{ intensity: 0.35, luminanceThreshold: 0.85 }}
          vignette={{ offset: 0.3, darkness: 0.45 }}
        >
          <CameraRig pose={pose} />
          <EnvironmentRig />
          <Lights />
          <LaundrySet state={state} frame={frame} />
          <group
            position={state.position}
            rotation={[state.rockX, state.rotationY, state.rockZ]}
          >
            <WasherInterior state={state} />
          </group>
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
