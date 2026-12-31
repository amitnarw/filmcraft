/**
 * ClothWaterPreview.tsx — temporary proof composition for ClothWaterV5 (not
 * wired into Film.tsx). Register via preview-entry.tsx to render stills:
 *   remotion still <preview-entry.tsx> ClothWaterProof out.png --frame=120
 * The drum shell here is proof-only dressing; the real scene uses the v5
 * washer asset and its own lights/environment.
 */
import { useEffect, useLayoutEffect } from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { ClothWaterV5 } from './ClothWaterV5';

const W = 1080;
const H = 1920;

type CamPreset = 'door' | 'top' | 'close';

const CAMS: Record<CamPreset, { pos: [number, number, number]; target: [number, number, number]; fov: number }> = {
  door: { pos: [0.03, 0.10, 0.92], target: [0.0, -0.02, -0.05], fov: 40 },
  top: { pos: [0.20, 0.34, 0.55], target: [0.0, -0.05, -0.04], fov: 38 },
  close: { pos: [0.02, 0.03, 0.34], target: [0.0, -0.05, -0.03], fov: 48 },
};

function CameraRig({ preset }: { preset: CamPreset }) {
  const camera = useThree((s) => s.camera);
  useLayoutEffect(() => {
    const c = CAMS[preset];
    camera.position.set(c.pos[0], c.pos[1], c.pos[2]);
    camera.lookAt(c.target[0], c.target[1], c.target[2]);
    camera.near = 0.02;
    camera.far = 30;
    if ('fov' in camera) {
      (camera as THREE.PerspectiveCamera).fov = c.fov;
      (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
    }
  }, [camera, preset]);
  return null;
}

function EnvRig() {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  useEffect(() => {
    const pmrem = new THREE.PMREMGenerator(gl);
    const env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    scene.environmentIntensity = 0.55;
    scene.background = new THREE.Color('#0d1013');
    return () => {
      scene.environment = null;
      env.dispose();
      pmrem.dispose();
    };
  }, [gl, scene]);
  return null;
}

function ProofDrumShell() {
  return (
    <group>
      {/* inner wall just outside sim R=0.24, open front/back */}
      <mesh rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.245, 0.245, 0.37, 72, 1, true]} />
        <meshStandardMaterial color="#9aa3ac" metalness={0.7} roughness={0.36} envMapIntensity={1.3} side={THREE.BackSide} />
      </mesh>
      {/* back plate */}
      <mesh position={[0, 0, -0.186]}>
        <circleGeometry args={[0.245, 72]} />
        <meshStandardMaterial color="#7d868f" metalness={0.65} roughness={0.42} envMapIntensity={1.2} />
      </mesh>
      {/* front rim + glass-gasket ring (torus lies in XY, axis Z — no rotation) */}
      <mesh position={[0, 0, 0.183]}>
        <torusGeometry args={[0.24, 0.013, 12, 72]} />
        <meshStandardMaterial color="#22262b" roughness={0.55} metalness={0.25} />
      </mesh>
    </group>
  );
}

export interface ClothWaterPreviewProps {
  startFrame?: number;
  prefer?: 'v2' | 'v1';
  showWater?: boolean;
  cameraPreset?: CamPreset;
}

export function ClothWaterPreview({
  startFrame = 0,
  prefer = 'v2',
  showWater = true,
  cameraPreset = 'door',
}: ClothWaterPreviewProps) {
  const localFrame = useCurrentFrame();
  const frame = startFrame + localFrame;
  return (
    <AbsoluteFill style={{ backgroundColor: '#0d1013' }}>
      <ThreeCanvas width={W} height={H} gl={{ antialias: true }}>
        <CameraRig preset={cameraPreset} />
        <EnvRig />
        <hemisphereLight args={['#dfeaf5', '#3a3630', 0.35]} />
        <directionalLight position={[-0.55, 1.15, 1.25]} intensity={3.0} color="#fff1dc" />
        <directionalLight position={[0.85, 0.35, 0.9]} intensity={1.1} color="#bcd7ff" />
        <directionalLight position={[-0.8, 0.2, 0.3]} intensity={0.7} color="#d6ebff" />
        <ProofDrumShell />
        <ClothWaterV5 frame={frame} prefer={prefer} showWater={showWater} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
}
