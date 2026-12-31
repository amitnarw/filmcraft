/**
 * Scene02Set.tsx — Film 001 Scene 2 (clump, 11–20 s) washer + interior.
 *
 * Identical v5 laundry room (reuses SetV5.buildStaticSet) but the washer uses
 * the cutaway GLB (`topfrank-hero-cutaway.glb`: same CC-BY-4.0 topfrank2013
 * model with the two opaque porthole glass parts removed so the model's own
 * perforated drum/lifters interior is visible), a thin transparent physical
 * glass disc over the porthole, the Blender Cloth bake (`ClothBlenderV5`)
 * inside the drum, and a dim interior point light so the laundry reads through
 * the glass under the baked exposure.
 */
import { useEffect, useLayoutEffect, useMemo } from 'react';
import { useThree } from '@react-three/fiber';
import * as THREE from 'three';
import {
  getLoadedGLTF,
  loadGLTF,
  useAssetPreload,
} from './AssetLoader';
import { buildStaticSet, preloadSetAssets } from './SetV5';
import type { LightingVersion } from './LightingV5';
import type { MachineState } from '../types';
import { WASHER_RIG, type WasherPose } from './washerAssets';
import { ClothBlenderV5 } from './ClothBlenderV5';
import { OwnerV5 } from './OwnerV5';
import { ScuffTrailV5 } from './ScuffTrailV5';

export const CUTAWAY_GLB = 'assets/washer/topfrank-hero-cutaway.glb';

/** Scene 2 window: film frames 330..599 (11–20 s), 270 frames. */
export const SCENE02_START_FRAME = 330;
export const SCENE02_FRAMES = 270;

/** Porthole glass disc in washer-local glTF coords (x depth, y up, z width). */
export const PORTHOLE_LOCAL = { x: 0.0862, y: 0.4686, z: -0.0013, radius: 0.1375 };
/** Model drum centre in washer-local glTF coords + drum radius. */
export const DRUM_LOCAL: [number, number, number] = [-0.16, 0.4686, 0.0];
export const MODEL_DRUM_RADIUS = 0.2;

export function preloadScene02Assets(version: LightingVersion): Promise<void> {
  return Promise.all([preloadSetAssets(version), loadGLTF(CUTAWAY_GLB)]).then(() => undefined);
}

function buildCutawayWasher(): { nodes: THREE.Object3D } {
  const src = getLoadedGLTF(CUTAWAY_GLB).scene;
  const nodes = src.clone(true);
  nodes.name = 'washer_cutaway_nodes';
  nodes.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const m of mats) {
      const tex = (m as THREE.MeshStandardMaterial).map;
      if (tex && tex.anisotropy < 8) {
        tex.anisotropy = 8;
        tex.needsUpdate = true;
      }
    }
  });
  return { nodes };
}

/** Deterministic glass cue: soft diagonal highlight streaks + edge sheen in a circle. */
function makeGlassTexture(): THREE.CanvasTexture {
  const cv = document.createElement('canvas');
  cv.width = 256;
  cv.height = 256;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  ctx.clearRect(0, 0, 256, 256);
  const grd = ctx.createLinearGradient(20, 10, 236, 246);
  grd.addColorStop(0.0, 'rgba(235,246,252,0.30)');
  grd.addColorStop(0.32, 'rgba(235,246,252,0.04)');
  grd.addColorStop(0.76, 'rgba(235,246,252,0.0)');
  grd.addColorStop(1.0, 'rgba(235,246,252,0.16)');
  ctx.fillStyle = grd;
  ctx.fillRect(0, 0, 256, 256);
  ctx.save();
  ctx.translate(58, 104);
  ctx.rotate(-0.62);
  ctx.fillStyle = 'rgba(255,255,255,0.22)';
  ctx.fillRect(0, 0, 118, 12);
  ctx.fillStyle = 'rgba(255,255,255,0.13)';
  ctx.fillRect(0, 22, 64, 6);
  ctx.restore();
  // circular alpha mask
  ctx.globalCompositeOperation = 'destination-in';
  ctx.beginPath();
  ctx.arc(128, 128, 127, 0, Math.PI * 2);
  ctx.fillStyle = '#000';
  ctx.fill();
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

export function makeGlassMaterial(): THREE.MeshPhysicalMaterial {
  return new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#dfeef5'),
    map: makeGlassTexture(),
    metalness: 0,
    roughness: 0.035,
    transparent: true,
    opacity: 0.9,
    depthWrite: false,
    side: THREE.DoubleSide,
    clearcoat: 1,
    clearcoatRoughness: 0.03,
    specularIntensity: 1,
    envMapIntensity: 2.4,
  });
}

export interface Scene02SetProps {
  version?: LightingVersion;
  state?: Partial<WasherPose>;
  /** Full film state (required when showOwner/showScuff is set). */
  motion?: MachineState;
  frame: number;
  /** Scene window overrides (default = Scene 2: film frames 330..599). */
  startFrame?: number;
  sceneFrames?: number;
  /** Cache clip time (s) at the first / last frame of the window. */
  t0?: number;
  t1?: number;
  /** Optional extra preload task (e.g. owner figure GLB). */
  extraPreload?: () => Promise<void>;
  /** Scenes 5–6 extras (off for locked Scenes 2–4). */
  showOwner?: boolean;
  showScuff?: boolean;
}

export function Scene02Set({
  version = 'v2',
  state,
  motion,
  frame,
  startFrame = SCENE02_START_FRAME,
  sceneFrames = SCENE02_FRAMES,
  t0 = 0.05,
  t1 = 8.0,
  extraPreload,
  showOwner = false,
  showScuff = false,
}: Scene02SetProps) {
  const { ready, release } = useAssetPreload(
    () => preloadScene02Assets(version).then(() => (extraPreload ? extraPreload() : undefined)),
    'Scene02Set assets',
  );
  if (!ready) return null;
  return (
    <Scene02SetContent
      version={version}
      state={state}
      motion={motion}
      frame={frame}
      startFrame={startFrame}
      sceneFrames={sceneFrames}
      t0={t0}
      t1={t1}
      showOwner={showOwner}
      showScuff={showScuff}
      release={release}
    />
  );
}

function Scene02SetContent({
  version,
  state,
  motion,
  frame,
  startFrame,
  sceneFrames,
  t0,
  t1,
  showOwner,
  showScuff,
  release,
}: {
  version: LightingVersion;
  state?: Partial<WasherPose>;
  motion?: MachineState;
  frame: number;
  startFrame: number;
  sceneFrames: number;
  t0: number;
  t1: number;
  showOwner: boolean;
  showScuff: boolean;
  release: () => void;
}) {
  const advance = useThree((s) => s.advance);
  const staticSet = useMemo(() => buildStaticSet(version), [version]);
  const washer = useMemo(() => buildCutawayWasher(), []);
  const glassGeo = useMemo(() => new THREE.CircleGeometry(PORTHOLE_LOCAL.radius, 48), []);
  const glassMat = useMemo(() => makeGlassMaterial(), []);

  const pos = state?.position ?? [0, 0, 0];
  const rotX = state?.rockX ?? 0;
  const rotY = state?.rotationY ?? 0;
  const rotZ = state?.rockZ ?? 0;

  useEffect(() => {
    advance(performance.now());
    const id = requestAnimationFrame(() => {
      advance(performance.now());
      release();
    });
    return () => cancelAnimationFrame(id);
  }, [advance, release]);

  return (
    <>
      <primitive object={staticSet} />
      <group position={[pos[0], pos[1], pos[2]]} rotation={[rotX, rotY, rotZ]}>
        <group position={[WASHER_RIG.basePosition[0], WASHER_RIG.basePosition[1], WASHER_RIG.basePosition[2]]} rotation={[0, WASHER_RIG.baseRotationY, 0]}>
          <primitive object={washer.nodes} />
          {/* transparent porthole glass (replaces the removed opaque disc + bowl) */}
          <mesh
            geometry={glassGeo}
            material={glassMat}
            position={[PORTHOLE_LOCAL.x, PORTHOLE_LOCAL.y, PORTHOLE_LOCAL.z]}
            rotation={[0, Math.PI / 2, 0]}
            renderOrder={6}
            castShadow={false}
            receiveShadow={false}
          />
          {/* Blender Cloth bake inside the model drum */}
          <ClothBlenderV5
            frame={frame}
            startFrame={startFrame}
            sceneFrames={sceneFrames}
            t0={t0}
            t1={t1}
            drumRadius={MODEL_DRUM_RADIUS}
            position={DRUM_LOCAL}
            rotation={[0, Math.PI / 2, 0]}
          />
          {/* dim interior fill so the drum contents read through the glass */}
          <pointLight position={[-0.035, 0.469, 0.0]} color="#ffe9cf" intensity={0.022} distance={0.6} decay={2} />
        </group>
      </group>
      {showScuff && motion ? <ScuffTrailV5 state={motion} /> : null}
      {showOwner && motion ? <OwnerV5 state={motion} frame={frame} /> : null}
    </>
  );
}
