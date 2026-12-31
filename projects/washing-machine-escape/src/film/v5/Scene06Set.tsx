/**
 * Scene06Set.tsx — Film 001 Scene 6 (reveal-loop, 43–52 s, film frames 1290–1559).
 *
 * Same locked v5 room, locked camera shots 9–11 (SC-06 OTS 43–47 s, TR-04
 * pedestal up 47–51 s, RG-03 settle to loop 51–52 s) and full `machineStateAt`
 * reveal: the porthole door swings open (44–45.5 s) on the cutaway washer while
 * the Blender Cloth bake (`FCBLT001`) keeps tumbling in the drum; spreadAmount
 * rises 45.5–49.5 s (resonance/rock and walk creep return to the start spot);
 * the door closes (49–50 s) and at t = 50 s the cutaway model is swapped for
 * the full closed-door topfrank2013 GLB (`topfrank-hero-separated.glb`) so the
 * last shot settles into the exact Scene 1 hook look (closed door, washer at
 * origin, no cloth, owner out of frame right, scuff trail gone with the walk
 * offset). Same CC-BY-4.0 topfrank2013 washer, MakeHuman CC0 owner figure
 * (`OwnerV5`, Scene 6 path at t > 43 s) and floor scuff trail (`ScuffTrailV5`)
 * as Scene 5.
 *
 * The cloth cache is mapped 1x over the 9 s scene window (t 0.05 -> 8.0 s, no
 * wrap) and hidden once the closed-door GLB takes over at t = 50 s.
 */
import { useEffect, useLayoutEffect, useMemo } from 'react';
import { useThree } from '@react-three/fiber';
import * as THREE from 'three';
import { getLoadedGLTF, loadGLTF, useAssetPreload } from './AssetLoader';
import { buildStaticSet } from './SetV5';
import type { LightingVersion } from './LightingV5';
import type { MachineState } from '../types';
import { WASHER_GLB, WASHER_RIG, setWasherDoorOpen } from './washerAssets';
import { ClothBlenderV5 } from './ClothBlenderV5';
import { OwnerV5, preloadOwnerAssets } from './OwnerV5';
import { ScuffTrailV5 } from './ScuffTrailV5';
import {
  CUTAWAY_GLB,
  DRUM_LOCAL,
  MODEL_DRUM_RADIUS,
  PORTHOLE_LOCAL,
  makeGlassMaterial,
  preloadScene02Assets,
} from './Scene02Set';
import { clamp01 } from '../../three/frameClock';

/** Scene 6 window: film frames 1290..1559 (43–52 s), 270 frames. */
export const SCENE06_START_FRAME = 1290;
export const SCENE06_FRAMES = 270;
/** Film frame t = 50.0 s: door shut again, swap cutaway model -> full GLB. */
const FULL_MODEL_FRAME = 1500;

export interface Scene06SetProps {
  version?: LightingVersion;
  state: MachineState;
  frame: number;
}

function prepareWasher(
  nodes: THREE.Object3D,
  name: string,
): { nodes: THREE.Object3D; door: THREE.Object3D | null } {
  nodes.name = name;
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
  const door = nodes.getObjectByName(WASHER_RIG.nodeNames.door) ?? null;
  return { nodes, door };
}

export function Scene06Set({ version = 'v2', state, frame }: Scene06SetProps) {
  const { ready, release } = useAssetPreload(
    () =>
      Promise.all([preloadScene02Assets(version), loadGLTF(WASHER_GLB), preloadOwnerAssets()]).then(
        () => undefined,
      ),
    'Scene06Set assets',
  );
  if (!ready) return null;
  return <Scene06SetContent version={version} state={state} frame={frame} release={release} />;
}

function Scene06SetContent({
  version,
  state,
  frame,
  release,
}: {
  version: LightingVersion;
  state: MachineState;
  frame: number;
  release: () => void;
}) {
  const advance = useThree((s) => s.advance);
  const staticSet = useMemo(() => buildStaticSet(version), [version]);
  const cutaway = useMemo(
    () => prepareWasher(getLoadedGLTF(CUTAWAY_GLB).scene.clone(true), 'washer_s06_cutaway'),
    [],
  );
  const full = useMemo(() => {
    const parts = prepareWasher(getLoadedGLTF(WASHER_GLB).scene.clone(true), 'washer_s06_full');
    if (parts.door) setWasherDoorOpen(parts.door, 0);
    return parts;
  }, []);
  const glassGeo = useMemo(() => new THREE.CircleGeometry(PORTHOLE_LOCAL.radius, 48), []);
  const glassMat = useMemo(() => makeGlassMaterial(), []);
  const showCutaway = frame < FULL_MODEL_FRAME;

  useLayoutEffect(() => {
    // Door swings open 44–45.5 s and shuts 49–50 s on the cutaway's hinged
    // WasherDoor; the glass disc only reads while the door is shut on it.
    setWasherDoorOpen(cutaway.door, state.doorOpen);
    glassMat.opacity = 0.9 * clamp01(1 - state.doorOpen * 8);
  }, [cutaway, glassMat, state.doorOpen]);

  useEffect(() => {
    advance(performance.now());
    const id = requestAnimationFrame(() => {
      advance(performance.now());
      release();
    });
    return () => cancelAnimationFrame(id);
  }, [advance, release]);

  const pos = state.position;

  return (
    <>
      <primitive object={staticSet} />
      <group position={[pos[0], pos[1], pos[2]]} rotation={[state.rockX, state.rotationY, state.rockZ]}>
        <group
          position={[
            WASHER_RIG.basePosition[0],
            WASHER_RIG.basePosition[1],
            WASHER_RIG.basePosition[2],
          ]}
          rotation={[0, WASHER_RIG.baseRotationY, 0]}
        >
          {showCutaway ? (
            <>
              <primitive object={cutaway.nodes} />
              {/* transparent porthole glass (replaces the removed opaque disc + bowl) */}
              <mesh
                geometry={glassGeo}
                material={glassMat}
                position={[PORTHOLE_LOCAL.x, PORTHOLE_LOCAL.y, PORTHOLE_LOCAL.z]}
                rotation={[0, Math.PI / 2, 0]}
                renderOrder={6}
                castShadow={false}
                receiveShadow={false}
                visible={glassMat.opacity > 0.01}
              />
              {/* Blender Cloth bake inside the model drum */}
              <ClothBlenderV5
                frame={frame}
                startFrame={SCENE06_START_FRAME}
                sceneFrames={SCENE06_FRAMES}
                t0={0.05}
                t1={8.0}
                drumRadius={MODEL_DRUM_RADIUS}
                position={DRUM_LOCAL}
                rotation={[0, Math.PI / 2, 0]}
              />
              {/* dim interior fill so the drum contents read through the porthole */}
              <pointLight
                position={[-0.035, 0.469, 0.0]}
                color="#ffe9cf"
                intensity={0.022}
                distance={0.6}
                decay={2}
              />
            </>
          ) : (
            <primitive object={full.nodes} />
          )}
        </group>
      </group>
      <ScuffTrailV5 state={state} />
      <OwnerV5 state={state} frame={frame} />
    </>
  );
}

export default Scene06Set;
