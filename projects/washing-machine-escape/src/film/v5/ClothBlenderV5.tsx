/**
 * ClothBlenderV5.tsx — Three.js/R3F playback of the Blender 4.5 Cloth bake
 * (`FCBLT001`, `public/assets/sim/laundry_cache.bin`) inside the topfrank
 * washer drum for Film 001 v5 cutaway scenes.
 *
 * Four simulated garments (blanket/fleece, bath towel/terry, trousers/denim,
 * shirt/jersey) are sampled deterministically from the cache: no in-engine
 * simulation, no scripted garment motion. The cache spans 8 s (frames 61..301)
 * and is not loop-closed; the caller maps it once across the scene window.
 *
 * Mesh coordinates: cache Blender frame (bx toward door, by right, bz up) is
 * mapped to the local drum frame (X = screen right from the door, Y up,
 * Z toward the door) as (by, bz, bx) * scale, with scale = drumRadius /
 * cacheDrumRadius (the cache was baked for a 0.24 m drum; the model drum is
 * ~0.20 m). Mount inside the washer rig with rotation [0, PI/2, 0] at the
 * model drum centre.
 */
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { useThree } from '@react-three/fiber';
import { cancelRender, continueRender, delayRender, staticFile } from 'remotion';
import {
  parseBlenderCloth,
  sampleBlenderGarment,
  type BlenderClothBake,
} from './blenderCloth';
import {
  applyWetnessToMaterial,
  loadFabricTextures,
  lookForGarment,
  makeClothMaterial,
  type FabricKey,
  type FabricTextures,
  type GarmentLook,
} from './clothMaterials';

export interface ClothBlenderV5Props {
  /** Film-global frame (30 fps). */
  frame: number;
  /** Film-global frame where the scene window starts. */
  startFrame: number;
  /** Number of film frames in the scene window. */
  sceneFrames: number;
  /** Cache clip time (s) at the first / last frame of the scene window. */
  t0?: number;
  t1?: number;
  cacheUrl?: string;
  /** Drum radius the cache was baked for (Blender proof: 0.24 m). */
  cacheDrumRadius?: number;
  /** Drum radius the cloth should fit (topfrank washer drum: 0.20 m). */
  drumRadius?: number;
  /** Wetness 0..1 driving wet albedo + gloss (default 0.96). */
  wetness?: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
}

const DEFAULT_CACHE = 'assets/sim/laundry_cache.bin';

interface GarmentRuntime {
  geometry: THREE.BufferGeometry;
  material: THREE.MeshPhysicalMaterial;
  scratchPos: Float32Array;
  scratchNrm: Float32Array;
  vertexStart: number;
  vertexCount: number;
}

interface Runtime {
  bake: BlenderClothBake;
  garments: GarmentRuntime[];
}

const cachePromises = new Map<string, Promise<BlenderClothBake>>();
const fabricPromises = new Map<FabricKey, Promise<FabricTextures>>();

function resolveUrl(path: string): string {
  return /^(?:[a-z]+:)?\/\//i.test(path) || path.startsWith('data:') ? path : staticFile(path);
}

function getBake(url: string): Promise<BlenderClothBake> {
  let p = cachePromises.get(url);
  if (!p) {
    p = (async () => {
      const res = await fetch(resolveUrl(url));
      if (!res.ok) throw new Error(`ClothBlenderV5: fetch ${url} failed (HTTP ${res.status})`);
      return parseBlenderCloth(await res.arrayBuffer());
    })();
    cachePromises.set(url, p);
    p.catch(() => cachePromises.delete(url));
  }
  return p;
}

function getFabric(fabric: FabricKey): Promise<FabricTextures> {
  let p = fabricPromises.get(fabric);
  if (!p) {
    p = loadFabricTextures(fabric, resolveUrl, new THREE.TextureLoader());
    fabricPromises.set(fabric, p);
    p.catch(() => fabricPromises.delete(fabric));
  }
  return p;
}

function lookFor(name: string): GarmentLook {
  // cache names: blanket, bath_towel, trousers, shirt
  return lookForGarment(name === 'shirt' ? 'shirt_a' : name);
}

export function ClothBlenderV5({
  frame,
  startFrame,
  sceneFrames,
  t0 = 0,
  t1 = 8,
  cacheUrl = DEFAULT_CACHE,
  cacheDrumRadius = 0.24,
  drumRadius = 0.2,
  wetness = 0.96,
  position,
  rotation,
}: ClothBlenderV5Props) {
  const [handle] = useState(() => delayRender('ClothBlenderV5: cache + fabric textures', { timeoutInMilliseconds: 600000 }));
  const released = useRef(false);
  const release = () => {
    if (!released.current) {
      released.current = true;
      continueRender(handle);
    }
  };
  const [runtime, setRuntime] = useState<Runtime | null>(null);
  const advance = useThree((s) => s.advance);
  const firstDraw = useRef(false);

  useEffect(() => {
    let alive = true;
    (async () => {
      const bake = await getBake(cacheUrl);
      const fabrics = Array.from(new Set(bake.garments.map((g) => lookFor(g.name).fabric))) as FabricKey[];
      const entries = await Promise.all(fabrics.map(async (f) => [f, await getFabric(f)] as const));
      const textures = Object.fromEntries(entries) as Record<FabricKey, FabricTextures>;
      if (!alive) return;
      const scale = drumRadius / cacheDrumRadius;
      const garments: GarmentRuntime[] = bake.garments.map((g) => {
        const look = lookFor(g.name);
        const vc = g.vertexCount;
        const geometry = new THREE.BufferGeometry();
        const posAttr = new THREE.BufferAttribute(new Float32Array(vc * 3), 3);
        posAttr.setUsage(THREE.DynamicDrawUsage);
        const nrmAttr = new THREE.BufferAttribute(new Float32Array(vc * 3), 3);
        nrmAttr.setUsage(THREE.DynamicDrawUsage);
        const colAttr = new THREE.BufferAttribute(new Float32Array(vc * 3), 3);
        const uvArr = new Float32Array(vc * 2);
        for (let i = 0; i < vc; i++) {
          uvArr[i * 2] = bake.uv[(g.vertexStart + i) * 2] * look.uvRepeat;
          uvArr[i * 2 + 1] = bake.uv[(g.vertexStart + i) * 2 + 1] * look.uvRepeat;
        }
        geometry.setAttribute('position', posAttr);
        geometry.setAttribute('normal', nrmAttr);
        geometry.setAttribute('color', colAttr);
        geometry.setAttribute('uv', new THREE.BufferAttribute(uvArr, 2));
        geometry.setIndex(new THREE.BufferAttribute(g.indices, 1));
        geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), cacheDrumRadius * 1.2);
        const tex = textures[look.fabric];
        const material = makeClothMaterial(look, tex);
        material.envMapIntensity = 1.6;
        applyWetnessToMaterial(material, look, wetness);
        // wet albedo: cache has no per-vertex wetness -> uniform wet multiplier
        for (let i = 0; i < vc; i++) {
          colAttr.array[i * 3] = 0.5;
          colAttr.array[i * 3 + 1] = 0.53;
          colAttr.array[i * 3 + 2] = 0.59;
        }
        return {
          geometry,
          material,
          scratchPos: new Float32Array(vc * 3),
          scratchNrm: new Float32Array(vc * 3),
          vertexStart: g.vertexStart,
          vertexCount: vc,
        };
      });
      setRuntime({ bake, garments });
    })().catch((err) => {
      if (alive) cancelRender(err instanceof Error ? err : new Error(String(err)));
    });
    return () => {
      alive = false;
      release();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cacheUrl, cacheDrumRadius, drumRadius, wetness]);

  const tSec = useMemo(() => {
    const span = Math.max(1, sceneFrames - 1);
    const u = Math.min(1, Math.max(0, (frame - startFrame) / span));
    return t0 + (t1 - t0) * u;
  }, [frame, startFrame, sceneFrames, t0, t1]);

  useLayoutEffect(() => {
    if (!runtime) return;
    const { bake, garments } = runtime;
    const scale = drumRadius / cacheDrumRadius;
    const f = bake.clipStartFrame + tSec * 30;
    for (let gi = 0; gi < garments.length; gi++) {
      const g = garments[gi];
      sampleBlenderGarment(bake, gi, f, g.scratchPos, g.scratchNrm);
      const posAttr = g.geometry.getAttribute('position') as THREE.BufferAttribute;
      const nrmAttr = g.geometry.getAttribute('normal') as THREE.BufferAttribute;
      const p = posAttr.array as Float32Array;
      const n = nrmAttr.array as Float32Array;
      const sp = g.scratchPos;
      const sn = g.scratchNrm;
      // (bx, by, bz) -> local (by, bz, bx) * scale
      for (let k = 0; k < sp.length; k += 3) {
        p[k] = sp[k + 1] * scale;
        p[k + 1] = sp[k + 2] * scale;
        p[k + 2] = sp[k] * scale;
        n[k] = sn[k + 1];
        n[k + 1] = sn[k + 2];
        n[k + 2] = sn[k];
      }
      posAttr.needsUpdate = true;
      nrmAttr.needsUpdate = true;
    }
    if (firstDraw.current) {
      advance(performance.now());
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [runtime, tSec, advance]);

  useEffect(() => {
    if (runtime) {
      firstDraw.current = true;
      release();
      advance(performance.now());
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [runtime]);

  if (!runtime) return null;
  return (
    <group position={position} rotation={rotation}>
      {runtime.garments.map((g, i) => (
        <mesh key={i} geometry={g.geometry} material={g.material} frustumCulled={false} castShadow={false} receiveShadow={false} />
      ))}
    </group>
  );
}

export default ClothBlenderV5;
