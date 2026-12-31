/**
 * ClothWaterV5.tsx — deterministic Three.js/R3F playback of the baked
 * FCWAT001 / FCWAT002 cloth + shallow-water frames for Film 001 v5.
 *
 * Drum-local frame (metres): origin = drum centre, axis = +Z with the glass
 * door at +Z, +Y up, +X = screen right from the door. Place this group at the
 * drum centre in washer/cabinet-local coordinates (v4: [0, 0.52, -0.30]),
 * NOT inside a spinning drum group — gravity + drum rotation are baked.
 * Lifters (optional) follow the baked drum angle phi(frame).
 *
 * All buffers are preallocated; per-frame work only writes typed arrays and
 * flips needsUpdate. No per-frame allocation (only tiny loop-sample object),
 * no async per-frame loading, no state carried across frames.
 */
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { useThree } from '@react-three/fiber';
import { cancelRender, continueRender, delayRender, staticFile } from 'remotion';
import {
  SIM_ASSETS,
  parseSimBinary,
  sampleGarmentInto,
  sampleLoop,
  wrapAnglePositive,
  type LoopOptions,
  type LoopSample,
  type SimBake,
  type SimGarment,
} from './simBinary';
import {
  applyWetnessToMaterial,
  loadFabricTextures,
  lookForGarment,
  makeClothMaterial,
  makeWaterMaterial,
  writeWetColors,
  type FabricKey,
  type FabricTextures,
  type GarmentLook,
} from './clothMaterials';

const TAU = Math.PI * 2;

export interface ClothWaterV5Props {
  /** Film-global frame on the 30 fps timeline (e.g. 0..1560). */
  frame: number;
  /** Film-global frame mapped to bake window start (default 0). */
  startFrame?: number;
  /** First bake frame of the window, inclusive (default 0). */
  bakeIn?: number;
  /** One-past-last bake frame of the window (exclusive).
   *  Default 240 for looped bakes (frame 240 == frame 0), else frameCount. */
  bakeOut?: number;
  /** Bake frames per film frame (default 1). */
  rate?: number;
  /** Extra bake-frame offset (loop phase nudge, default 0). */
  frameOffset?: number;
  /** 'loop' wraps inside [bakeIn,bakeOut); 'clamp' holds the ends.
   *  Default: 'loop' for loop-closed bakes, else 'clamp'. */
  mode?: 'loop' | 'clamp';
  /** 'v2' (default) tries FCWAT002 then falls back to FCWAT001; 'v1' forces FCWAT001. */
  prefer?: 'v2' | 'v1';
  /** Explicit binary URL/static path override (bypasses prefer/fallback). */
  binaryUrl?: string;
  showWater?: boolean;
  showLifters?: boolean;
  /** Extra rotation about local Z applied to cloth + water + lifters (radians). */
  drumAngleOffset?: number;
  /** Water transmission (default 0.9). */
  waterTransmission?: number;
  position?: [number, number, number];
  rotation?: [number, number, number];
  scale?: number;
}

type FabricMap = Record<FabricKey, FabricTextures>;

interface LoadedAssets {
  bake: SimBake;
  textures: FabricMap;
}

const bakeCache = new Map<string, Promise<SimBake>>();
const fabricCache = new Map<string, Promise<FabricTextures>>();

function resolveUrl(path: string): string {
  return /^(?:[a-z]+:)?\/\//i.test(path) || path.startsWith('data:') ? path : staticFile(path);
}

async function fetchBake(url: string): Promise<SimBake> {
  if (url.startsWith('file://')) throw new Error('file:// URLs are not supported');
  const res = await fetch(url);
  if (!res.ok) throw new Error(`ClothWaterV5: fetch ${url} failed (HTTP ${res.status})`);
  const buf = await res.arrayBuffer();
  return parseSimBinary(buf);
}

function loadBake(urls: string[]): Promise<SimBake> {
  const key = urls.join('|');
  let p = bakeCache.get(key);
  if (!p) {
    p = (async () => {
      let lastError: unknown = null;
      for (const url of urls) {
        try {
          return await fetchBake(url);
        } catch (err) {
          lastError = err;
        }
      }
      throw lastError instanceof Error ? lastError : new Error(String(lastError));
    })();
    bakeCache.set(key, p);
    p.catch(() => bakeCache.delete(key));
  }
  return p;
}

function loadFabric(fabric: FabricKey): Promise<FabricTextures> {
  let p = fabricCache.get(fabric);
  if (!p) {
    const loader = new THREE.TextureLoader();
    p = loadFabricTextures(fabric, resolveUrl, loader);
    fabricCache.set(fabric, p);
    p.catch(() => fabricCache.delete(fabric));
  }
  return p;
}

/* ------------------------------------------------------------------ */
/* cloth runtime                                                       */
/* ------------------------------------------------------------------ */

interface ClothRuntime {
  geometry: THREE.BufferGeometry;
  material: THREE.MeshPhysicalMaterial;
  look: GarmentLook;
  wetScratch: Float32Array;
}

interface WaterRuntime {
  geometry: THREE.BufferGeometry;
  material: THREE.MeshPhysicalMaterial;
  update: (fa: number, fb: number, blend: number) => void;
}

interface Runtime {
  bake: SimBake;
  cloths: ClothRuntime[];
  water: WaterRuntime | null;
  lifterGeometry: THREE.BoxGeometry | null;
  lifterMaterial: THREE.MeshStandardMaterial | null;
  lifterAngles: [number, number, number] | null;
}

function createWaterRuntime(bake: SimBake, transmission: number): WaterRuntime {
  const na = bake.waterNa;
  const nx = bake.waterNx;
  const R = bake.drumRadius;
  const hl = bake.drumHalfLength;
  const ncell = na * nx;
  const cols = na + 1;
  const rows = nx + 1;
  const vcount = cols * rows;
  const posArr = new Float32Array(vcount * 3);
  const nrmArr = new Float32Array(vcount * 3);
  const colArr = new Float32Array(vcount * 3);
  const depthArr = new Float32Array(vcount);
  const speedArr = new Float32Array(vcount);
  const cellH = new Float32Array(ncell);
  const cellS = new Float32Array(ncell);

  const index = new Uint16Array(na * nx * 6);
  let ip = 0;
  for (let a = 0; a < na; a++) {
    for (let j = 0; j < nx; j++) {
      const v00 = a * rows + j;
      const v01 = v00 + 1;
      const v10 = (a + 1) * rows + j;
      const v11 = v10 + 1;
      index[ip++] = v00; index[ip++] = v01; index[ip++] = v11;
      index[ip++] = v00; index[ip++] = v11; index[ip++] = v10;
    }
  }

  const geometry = new THREE.BufferGeometry();
  const posAttr = new THREE.BufferAttribute(posArr, 3);
  posAttr.setUsage(THREE.DynamicDrawUsage);
  const nrmAttr = new THREE.BufferAttribute(nrmArr, 3);
  nrmAttr.setUsage(THREE.DynamicDrawUsage);
  const colAttr = new THREE.BufferAttribute(colArr, 3);
  colAttr.setUsage(THREE.DynamicDrawUsage);
  const depthAttr = new THREE.BufferAttribute(depthArr, 1);
  depthAttr.setUsage(THREE.DynamicDrawUsage);
  geometry.setAttribute('position', posAttr);
  geometry.setAttribute('normal', nrmAttr);
  geometry.setAttribute('color', colAttr);
  geometry.setAttribute('aWaterDepth', depthAttr);
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), R * 1.25);

  const material = makeWaterMaterial({ transmission });
  const shallow = new THREE.Color('#bfe3ee');
  const deep = new THREE.Color('#2f7f9c');
  const foam = new THREE.Color('#eef9ff');
  const shallowR = shallow.r, shallowG = shallow.g, shallowB = shallow.b;
  const deepR = deep.r, deepG = deep.g, deepB = deep.b;
  const foamR = foam.r, foamG = foam.g, foamB = foam.b;

  const update = (fa: number, fb: number, blend: number): void => {
    const A = bake.frames[fa].water;
    const B = bake.frames[fb].water;
    const tB = blend;
    const tA = 1 - blend;
    const hA = A.h, hB = B.h, uA = A.u, uB = B.u, vA = A.v, vB = B.v;
    for (let c = 0; c < ncell; c++) {
      cellH[c] = hA[c] * tA + hB[c] * tB;
      const uu = uA[c] * tA + uB[c] * tB;
      const vv = vA[c] * tA + vB[c] * tB;
      cellS[c] = Math.sqrt(uu * uu + vv * vv);
    }

    // Positions + depth/speed at the dual-grid vertices (cell corners).
    for (let a = 0; a < cols; a++) {
      const ia = a % na;
      const alpha = ia * TAU / na;
      const sinA = Math.sin(alpha);
      const cosA = Math.cos(alpha);
      const iPrev = (ia + na - 1) % na;
      const rowPrev = iPrev * nx;
      const rowCur = ia * nx;
      for (let j = 0; j < rows; j++) {
        const vi = a * rows + j;
        let hSum = 0;
        let sSum = 0;
        if (j > 0 && j < nx) {
          const c00 = rowPrev + j - 1;
          const c01 = rowPrev + j;
          const c10 = rowCur + j - 1;
          const c11 = rowCur + j;
          hSum = cellH[c00] + cellH[c01] + cellH[c10] + cellH[c11];
          sSum = cellS[c00] + cellS[c01] + cellS[c10] + cellS[c11];
          hSum *= 0.25;
          sSum *= 0.25;
        } else {
          const jj = j === 0 ? 0 : nx - 1;
          hSum = (cellH[rowPrev + jj] + cellH[rowCur + jj]) * 0.5;
          sSum = (cellS[rowPrev + jj] + cellS[rowCur + jj]) * 0.5;
        }
        const rho = R - Math.max(hSum, 0.0004);
        const x = -hl + (j / nx) * 2 * hl;
        const i3 = vi * 3;
        posArr[i3] = rho * sinA;
        posArr[i3 + 1] = -rho * cosA;
        posArr[i3 + 2] = x;
        depthArr[vi] = hSum;
        speedArr[vi] = sSum;
      }
    }

    // Normals from the actual height mesh: n = normalize(cross(t_x, t_alpha)).
    for (let a = 0; a < cols; a++) {
      const aM = a === 0 ? 0 : a - 1;
      const aP = a === cols - 1 ? cols - 1 : a + 1;
      // identical central stencil on both seam columns (a=0 and a=na)
      const seam = a === 0 || a === cols - 1;
      for (let j = 0; j < rows; j++) {
        const jm = j > 0 ? j - 1 : 0;
        const jp = j < nx ? j + 1 : nx;
        const vi = a * rows + j;
        const pC = vi * 3;
        let tx0: number, tx1: number, tx2: number;
        let ta0: number, ta1: number, ta2: number;
        if (seam) {
          const p1 = (1 * rows + j) * 3;
          const pn = ((na - 1) * rows + j) * 3;
          ta0 = posArr[p1] - posArr[pn];
          ta1 = posArr[p1 + 1] - posArr[pn + 1];
          ta2 = posArr[p1 + 2] - posArr[pn + 2];
        } else {
          const pP = (aP * rows + j) * 3;
          const pM = (aM * rows + j) * 3;
          ta0 = posArr[pP] - posArr[pM];
          ta1 = posArr[pP + 1] - posArr[pM + 1];
          ta2 = posArr[pP + 2] - posArr[pM + 2];
        }
        const pJp = (a * rows + jp) * 3;
        const pJm = (a * rows + jm) * 3;
        tx0 = posArr[pJp] - posArr[pJm];
        tx1 = posArr[pJp + 1] - posArr[pJm + 1];
        tx2 = posArr[pJp + 2] - posArr[pJm + 2];
        let nxv = tx1 * ta2 - tx2 * ta1;
        let nyv = tx2 * ta0 - tx0 * ta2;
        let nzv = tx0 * ta1 - tx1 * ta0;
        const inv = 1 / (Math.sqrt(nxv * nxv + nyv * nyv + nzv * nzv) || 1);
        nrmArr[pC] = nxv * inv;
        nrmArr[pC + 1] = nyv * inv;
        nrmArr[pC + 2] = nzv * inv;
        // depth / speed tint: shallow film pale, pool body teal, fast cells foam-white
        const d = Math.min(Math.max(depthArr[vi] / 0.055, 0), 1);
        const f = Math.min(Math.max(speedArr[vi] / 2.4, 0), 1) * 0.42;
        let r = shallowR + (deepR - shallowR) * d;
        let g = shallowG + (deepG - shallowG) * d;
        let b = shallowB + (deepB - shallowB) * d;
        r += (foamR - r) * f;
        g += (foamG - g) * f;
        b += (foamB - b) * f;
        colArr[pC] = r;
        colArr[pC + 1] = g;
        colArr[pC + 2] = b;
      }
    }
    posAttr.needsUpdate = true;
    nrmAttr.needsUpdate = true;
    colAttr.needsUpdate = true;
    depthAttr.needsUpdate = true;
  };

  return { geometry, material, update };
}

/* ------------------------------------------------------------------ */
/* component                                                           */
/* ------------------------------------------------------------------ */

export function ClothWaterV5({
  frame,
  startFrame = 0,
  bakeIn,
  bakeOut,
  rate,
  frameOffset,
  mode,
  prefer = 'v2',
  binaryUrl,
  showWater = true,
  showLifters = true,
  drumAngleOffset = 0,
  waterTransmission = 0.9,
  position,
  rotation,
  scale,
}: ClothWaterV5Props) {
  const [assets, setAssets] = useState<LoadedAssets | null>(null);
  const [handle] = useState(() => delayRender('ClothWaterV5: bake + fabric textures'));
  const released = useRef(false);
  const release = () => {
    if (!released.current) {
      released.current = true;
      continueRender(handle);
    }
  };

  const bakeUrls = useMemo(() => {
    if (binaryUrl) return [resolveUrl(binaryUrl)];
    const v2 = resolveUrl(SIM_ASSETS.v2);
    const v1 = resolveUrl(SIM_ASSETS.v1);
    return prefer === 'v2' ? [v2, v1] : [v1];
  }, [binaryUrl, prefer]);
  const bakeKey = bakeUrls.join('|');

  useEffect(() => {
    let cancelled = false;
    (async () => {
      const bake = await loadBake(bakeUrls);
      const fabrics = Array.from(new Set(bake.garments.map((g) => lookForGarment(g.name).fabric))) as FabricKey[];
      const entries = await Promise.all(fabrics.map(async (f) => [f, await loadFabric(f)] as const));
      const textures = Object.fromEntries(entries) as FabricMap;
      if (cancelled) return;
      setAssets({ bake, textures });
    })().catch((err) => {
      if (!cancelled) {
        cancelRender(err instanceof Error ? err : new Error(String(err)));
      }
    });
    return () => {
      cancelled = true;
      release();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [bakeKey]);

  useEffect(() => {
    if (assets) release();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [assets]);

  const runtime = useMemo<Runtime | null>(() => {
    if (!assets) return null;
    const { bake, textures } = assets;
    const cloths: ClothRuntime[] = bake.garments.map((g: SimGarment) => {
      const look = lookForGarment(g.name);
      const vc = g.vertexCount;
      const geometry = new THREE.BufferGeometry();
      const posAttr = new THREE.BufferAttribute(new Float32Array(vc * 3), 3);
      posAttr.setUsage(THREE.DynamicDrawUsage);
      const nrmAttr = new THREE.BufferAttribute(new Float32Array(vc * 3), 3);
      nrmAttr.setUsage(THREE.DynamicDrawUsage);
      const colAttr = new THREE.BufferAttribute(new Float32Array(vc * 3), 3);
      colAttr.setUsage(THREE.DynamicDrawUsage);
      const uvArr = new Float32Array(vc * 2);
      for (let i = 0; i < vc * 2; i++) uvArr[i] = g.uv[i] * look.uvRepeat;
      geometry.setAttribute('position', posAttr);
      geometry.setAttribute('normal', nrmAttr);
      geometry.setAttribute('color', colAttr);
      geometry.setAttribute('uv', new THREE.BufferAttribute(uvArr, 2));
      geometry.setIndex(new THREE.BufferAttribute(g.indices, 1));
      geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), bake.drumRadius * 1.9);
      const tex = textures[look.fabric] ?? textures[Object.keys(textures)[0] as FabricKey];
      const material = makeClothMaterial(look, tex);
      return { geometry, material, look, wetScratch: new Float32Array(vc) };
    });
    const water = showWater ? createWaterRuntime(bake, waterTransmission) : null;
    let lifterGeometry: THREE.BoxGeometry | null = null;
    let lifterMaterial: THREE.MeshStandardMaterial | null = null;
    let lifterAngles: [number, number, number] | null = null;
    if (showLifters) {
      lifterGeometry = new THREE.BoxGeometry(
        bake.lifterHeight,
        bake.lifterHalfThickness * 2,
        bake.drumHalfLength * 2 - 0.012,
      );
      lifterMaterial = new THREE.MeshStandardMaterial({
        color: '#c8ced4',
        metalness: 0.7,
        roughness: 0.36,
        envMapIntensity: 1.1,
      });
      lifterAngles = [bake.lifterBase[0], bake.lifterBase[1], bake.lifterBase[2]];
    }
    return { bake, cloths, water, lifterGeometry, lifterMaterial, lifterAngles };
  }, [assets, showWater, showLifters, waterTransmission]);

  const loop = useMemo<LoopSample | null>(() => {
    if (!assets) return null;
    const opts: LoopOptions = { startFrame, bakeIn, bakeOut, rate, frameOffset, mode };
    return sampleLoop(assets.bake, frame, opts);
  }, [assets, frame, startFrame, bakeIn, bakeOut, rate, frameOffset, mode]);

  const advance = useThree((s) => s.advance);
  const drawnRuntime = useRef<Runtime | null>(null);

  useLayoutEffect(() => {
    if (!runtime || !loop) return;
    const { bake, cloths, water } = runtime;
    const fa = loop.fa;
    const fb = loop.fb;
    const blend = loop.blend;
    for (let gi = 0; gi < cloths.length; gi++) {
      const c = cloths[gi];
      const posAttr = c.geometry.getAttribute('position') as THREE.BufferAttribute;
      const nrmAttr = c.geometry.getAttribute('normal') as THREE.BufferAttribute;
      const colAttr = c.geometry.getAttribute('color') as THREE.BufferAttribute;
      const meanWet = sampleGarmentInto(
        bake,
        gi,
        fa,
        fb,
        blend,
        posAttr.array as Float32Array,
        nrmAttr.array as Float32Array,
        c.wetScratch,
      );
      writeWetColors(c.wetScratch, colAttr.array as Float32Array);
      posAttr.needsUpdate = true;
      nrmAttr.needsUpdate = true;
      colAttr.needsUpdate = true;
      applyWetnessToMaterial(c.material, c.look, meanWet);
    }
    if (water) water.update(fa, fb, blend);
    // ThreeCanvas advances R3F on frame changes only; after the async asset
    // load (frame prop unchanged) draw once ourselves so the still shows data.
    if (drawnRuntime.current !== runtime) {
      drawnRuntime.current = runtime;
      advance(performance.now());
    }
  }, [runtime, loop, advance]);

  const R = assets?.bake.drumRadius ?? 0.24;
  const H = assets?.bake.lifterHeight ?? 0.036;
  const phi = loop?.drumAngle ?? 0;

  return (
    <group position={position} rotation={rotation} scale={scale}>
      <group rotation={[0, 0, drumAngleOffset]}>
        {runtime?.cloths.map((c, i) => (
          <mesh key={i} geometry={c.geometry} material={c.material} frustumCulled={false} />
        ))}
        {runtime?.water && (
          <mesh
            geometry={runtime.water.geometry}
            material={runtime.water.material}
            frustumCulled={false}
            renderOrder={2}
          />
        )}
        {runtime?.lifterGeometry &&
          runtime.lifterMaterial &&
          runtime.lifterAngles &&
          runtime.lifterAngles.map((base, k) => (
            <group key={k} rotation={[0, 0, wrapAnglePositive(base + phi) - Math.PI / 2]}>
              <mesh
                geometry={runtime.lifterGeometry!}
                material={runtime.lifterMaterial!}
                position={[R - H / 2 - 0.0005, 0, 0]}
                frustumCulled={false}
              />
            </group>
          ))}
      </group>
    </group>
  );
}

export default ClothWaterV5;
