/**
 * SetV5.tsx — Film 001 v5 real-asset laundry-room set.
 *
 * One enclosed laundry room in film coordinates (metres): x[-1.5,1.5],
 * y[0,2.6], z[-0.6,3.2]; rear wall z=-0.6 with real window opening
 * x[-1.45,-0.55], y[0.95,2.05] (centre x=-1.0, y=1.5); washer hero near the
 * rear wall right of the window; cabinet + window left of the washer; steel
 * shelf right of the washer; wall clock upper right; garden outside.
 *
 * Every static asset is a real CC0 Poly Haven glTF/PBR set copied under
 * `public/assets/room/...` (see README-set.md for the full list, provenance,
 * normalization and the one derived garden LOD). The hero washer is the
 * CC-BY-4.0 topfrank2013 model with its door separated and closed
 * (`washersAssets.ts` / `public/assets/washer/topfrank-hero-separated.glb`).
 * Shell lightmaps (`lm_*.hdr`) are bound to the floor/ceiling/three wall
 * materials with planar `uv1` projections; the environment, sun and probe
 * fill live in `LightingV5.tsx`.
 *
 * Deterministic: no clocks, randomness or time-based state; the washer pose
 * and door angle are pure functions of the optional `state` prop.
 */
import { useEffect, useLayoutEffect, useMemo, useRef } from 'react';
import { useThree } from '@react-three/fiber';
import * as THREE from 'three';
import {
  getLoadedGLTF,
  getLoadedTexture,
  loadGLTF,
  loadHDR,
  loadJSON,
  loadTexture,
  useAssetPreload,
} from './AssetLoader';
import {
  LIGHTING_CALIB,
  LIGHTING_SETS,
  DEFAULT_LIGHTING_VERSION,
  getLightingBundle,
  prepareLightmapTexture,
  shellLightmapUv,
  type LightingCalibration,
  type LightingVersion,
  type ShellLightmapRole,
} from './LightingV5';
import type { ProbeBake } from './probes';
import {
  WASHER_GLB,
  WASHER_RIG,
  setWasherDoorOpen,
  type WasherPose,
} from './washerAssets';
import type { Vec3 } from '../types';

/* ------------------------------------------------------------------ */
/* asset manifest (public/assets/...)                                  */
/* ------------------------------------------------------------------ */

export const ROOM_TEXTURE_SETS = [
  'beige_wall_001',
  'terracotta_floor_tiles',
  'long_white_tiles',
  'painted_concrete_02',
  'white_stucco',
  'leafy_grass',
] as const;
export type RoomTextureSetId = (typeof ROOM_TEXTURE_SETS)[number];

export const ROOM_MODELS = {
  cabinet: 'assets/room/models/painted_wooden_cabinet/painted_wooden_cabinet_2k.gltf',
  shelves: 'assets/room/models/steel_frame_shelves_01/steel_frame_shelves_01_2k.gltf',
  bottleWhite: 'assets/room/models/multi_cleaner_bottle/multi_cleaner_bottle_2k.gltf',
  bottleGallon: 'assets/room/models/plastic_bottle_gallon/plastic_bottle_gallon_2k.gltf',
  bottlePink: 'assets/room/models/all_purpose_cleaner/all_purpose_cleaner_2k.gltf',
  bottle5l: 'assets/room/models/multi_cleaner_5_litre/multi_cleaner_5_litre_2k.gltf',
  basket: 'assets/room/models/wicker_basket_02/wicker_basket_02_2k.gltf',
  clock: 'assets/room/models/wall_clock/wall_clock_2k.gltf',
  picture: 'assets/room/models/hanging_picture_frame_02/hanging_picture_frame_02_2k.gltf',
  powerBox: 'assets/room/models/power_box_01/power_box_01_2k.gltf',
  plant: 'assets/room/models/potted_plant_01/potted_plant_01_2k.gltf',
  plantSmall: 'assets/room/models/potted_plant_04/potted_plant_04_2k.gltf',
  wateringCan: 'assets/room/models/watering_can_metal_01/watering_can_metal_01_2k.gltf',
  tree: 'assets/room/models/island_tree_02_lod.glb',
  shrub: 'assets/room/models/shrub_02/shrub_02_2k.gltf',
  celandine: 'assets/room/models/celandine_01/celandine_01_2k.gltf',
  fern: 'assets/room/models/fern_02/fern_02_2k.gltf',
} as const;

const TEX_BASE = 'assets/room/textures';

function texRel(id: RoomTextureSetId, suffix: 'diff' | 'nor_gl' | 'arm'): string {
  return `${TEX_BASE}/${id}/${id}_${suffix}_2k.jpg`;
}

/** Preload every asset SetV5 needs (+ lighting bundle for shell lightmaps). */
export function preloadSetAssets(version: LightingVersion): Promise<void> {
  const jobs: Promise<unknown>[] = [];
  for (const id of ROOM_TEXTURE_SETS) {
    jobs.push(loadTexture(texRel(id, 'diff'), 'srgb'));
    jobs.push(loadTexture(texRel(id, 'nor_gl'), 'linear'));
    jobs.push(loadTexture(texRel(id, 'arm'), 'linear'));
  }
  for (const rel of Object.values(ROOM_MODELS)) jobs.push(loadGLTF(rel));
  jobs.push(loadGLTF(WASHER_GLB));
  const ls = LIGHTING_SETS[version];
  jobs.push(loadHDR(ls.env));
  jobs.push(loadJSON<ProbeBake>(ls.probes));
  for (const rel of Object.values(ls.lightmaps)) jobs.push(loadHDR(rel));
  return Promise.all(jobs).then(() => undefined);
}

/* ------------------------------------------------------------------ */
/* material helpers                                                    */
/* ------------------------------------------------------------------ */

interface TexSet {
  diff: THREE.Texture;
  nor: THREE.Texture;
  arm: THREE.Texture;
}

function getTexSet(id: RoomTextureSetId): TexSet {
  return {
    diff: getLoadedTexture(texRel(id, 'diff'), 'srgb'),
    nor: getLoadedTexture(texRel(id, 'nor_gl'), 'linear'),
    arm: getLoadedTexture(texRel(id, 'arm'), 'linear'),
  };
}

interface PbrOpts {
  normalScale?: number;
  roughness?: number;
  metalness?: number;
  /** use ARM map green (roughness) / blue (metal) channels instead of constants */
  roughnessFromArm?: boolean;
  aoFromArm?: boolean;
  envMapIntensity?: number;
}

function pbrMaterial(set: TexSet, o: PbrOpts = {}): THREE.MeshStandardMaterial {
  const m = new THREE.MeshStandardMaterial({
    map: set.diff,
    normalMap: set.nor,
    normalScale: new THREE.Vector2(o.normalScale ?? 1, o.normalScale ?? 1),
    roughness: o.roughness ?? 1,
    metalness: o.metalness ?? 0,
  });
  if (o.roughnessFromArm) {
    m.roughnessMap = set.arm;
    m.metalnessMap = set.arm;
    m.roughness = o.roughness ?? 1;
    m.metalness = o.metalness ?? 0;
  }
  if (o.aoFromArm) m.aoMap = set.arm;
  if (o.envMapIntensity !== undefined) m.envMapIntensity = o.envMapIntensity;
  return m;
}

function applyLightmap(
  mat: THREE.MeshStandardMaterial,
  role: ShellLightmapRole,
  bundle: ReturnType<typeof getLightingBundle>,
  cal: LightingCalibration,
): void {
  const tex = bundle.lightmaps[role];
  prepareLightmapTexture(tex);
  mat.lightMap = tex;
  mat.lightMap.channel = 1; // planar lightmap UVs live in geometry `uv1`
  mat.lightMapIntensity = cal.lightMapIntensity;
  mat.envMapIntensity = cal.shellEnvMapIntensity;
  mat.needsUpdate = true;
}

/* ------------------------------------------------------------------ */
/* geometry helpers                                                    */
/* ------------------------------------------------------------------ */

interface BoxOpts {
  /** box-projected world UVs divided by this physical repeat (metres) */
  repeat?: number;
  uvOffset?: [number, number];
  /** planar lightmap uv1 role (shell surfaces covered by lm_*.hdr) */
  lmRole?: ShellLightmapRole;
  cast?: boolean;
  receive?: boolean;
}

/**
 * Box slab with Blender-style world box-projected UVs (matches the v2 Cycles
 * shell: `assets/staging/room` PBR sets are authored for physical repeats).
 */
function makeBox(
  name: string,
  min: Vec3,
  max: Vec3,
  mat: THREE.Material,
  opts: BoxOpts,
): THREE.Mesh {
  const w = max[0] - min[0];
  const h = max[1] - min[1];
  const d = max[2] - min[2];
  const cx = (min[0] + max[0]) / 2;
  const cy = (min[1] + max[1]) / 2;
  const cz = (min[2] + max[2]) / 2;
  const geo = new THREE.BoxGeometry(w, h, d);
  const pos = geo.attributes.position;
  const nor = geo.attributes.normal;
  const uv = geo.attributes.uv;
  const repeat = opts.repeat ?? 1;
  const [ou, ov] = opts.uvOffset ?? [0, 0];
  const lm = opts.lmRole;
  const uv1 = lm ? new Float32Array(pos.count * 2) : null;
  for (let i = 0; i < pos.count; i++) {
    const wx = pos.getX(i) + cx;
    const wy = pos.getY(i) + cy;
    const wz = pos.getZ(i) + cz;
    const nx = Math.abs(nor.getX(i));
    const ny = Math.abs(nor.getY(i));
    const nz = Math.abs(nor.getZ(i));
    // Blender coords b = (x, -z, y): box projection on b
    let u: number;
    let v: number;
    if (ny >= Math.max(nx, nz)) {
      u = wx;
      v = -wz;
    } else if (nz >= nx) {
      u = wx;
      v = wy;
    } else {
      u = -wz;
      v = wy;
    }
    uv.setXY(i, u / repeat + ou, v / repeat + ov);
    if (lm && uv1) {
      const [lu, lv] = shellLightmapUv(lm, wx, wy, wz);
      uv1[i * 2] = lu;
      uv1[i * 2 + 1] = lv;
    }
  }
  if (lm) geo.setAttribute('uv1', new THREE.BufferAttribute(uv1 as Float32Array, 2));
  uv.needsUpdate = true;
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = name;
  mesh.position.set(cx, cy, cz);
  mesh.castShadow = opts.cast ?? false;
  mesh.receiveShadow = opts.receive ?? true;
  return mesh;
}

/* ------------------------------------------------------------------ */
/* sky backdrop (outside the garden, stand-in for the Cycles Nishita sky) */
/* ------------------------------------------------------------------ */

function makeSkyTexture(): THREE.CanvasTexture {
  const cv = document.createElement('canvas');
  cv.width = 32;
  cv.height = 256;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  const g = ctx.createLinearGradient(0, 0, 0, 256);
  g.addColorStop(0.0, 'rgb(120,160,220)');
  g.addColorStop(0.42, 'rgb(160,195,232)');
  g.addColorStop(0.72, 'rgb(215,228,235)');
  g.addColorStop(1.0, 'rgb(242,240,232)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 32, 256);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

/* ------------------------------------------------------------------ */
/* glTF placement helper                                               */
/* ------------------------------------------------------------------ */

interface Placement {
  position: Vec3;
  rotY?: number; // degrees, same as v2 manifest rot_z_deg
  scale?: number;
  cast?: boolean;
  receive?: boolean;
  name?: string;
}

function addGltf(root: THREE.Object3D, rel: string, p: Placement): THREE.Object3D {
  const src = getLoadedGLTF(rel).scene;
  const obj = src.clone(true);
  obj.position.set(p.position[0], p.position[1], p.position[2]);
  if (p.rotY) obj.rotation.y = (p.rotY * Math.PI) / 180;
  if (p.scale !== undefined) obj.scale.setScalar(p.scale);
  obj.name = p.name ?? rel;
  obj.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    mesh.castShadow = p.cast ?? false;
    mesh.receiveShadow = p.receive ?? false;
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const m of mats) {
      const std = m as THREE.MeshStandardMaterial;
      for (const key of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap'] as const) {
        const tex = std[key];
        if (tex && tex.anisotropy < 8) {
          tex.anisotropy = 8;
          tex.needsUpdate = true;
        }
      }
    }
  });
  root.add(obj);
  return obj;
}

/* ------------------------------------------------------------------ */
/* static set builder                                                  */
/* ------------------------------------------------------------------ */

export function buildStaticSet(version: LightingVersion): THREE.Group {
  const root = new THREE.Group();
  root.name = 'LaundryRoomV5';
  const bundle = getLightingBundle(version);
  const cal = LIGHTING_CALIB[version];

  const beige = getTexSet('beige_wall_001');
  const terracotta = getTexSet('terracotta_floor_tiles');
  const whiteTiles = getTexSet('long_white_tiles');
  const trimSet = getTexSet('painted_concrete_02');
  const stucco = getTexSet('white_stucco');
  const grass = getTexSet('leafy_grass');

  // --- shell materials (Cycles v2 normalisation: walls flat roughness 0.90/0.95, weak normal) ---
  const matFloor = pbrMaterial(terracotta, {
    normalScale: 0.8,
    roughness: 1,
    roughnessFromArm: true,
    envMapIntensity: cal.shellEnvMapIntensity,
  });
  const matCeiling = pbrMaterial(beige, {
    normalScale: 0.05,
    roughness: 0.95,
    envMapIntensity: cal.shellEnvMapIntensity,
  });
  const matWallBack = pbrMaterial(beige, {
    normalScale: 0.12,
    roughness: 0.9,
    envMapIntensity: cal.shellEnvMapIntensity,
  });
  const matWallLeft = pbrMaterial(beige, {
    normalScale: 0.12,
    roughness: 0.9,
    envMapIntensity: cal.shellEnvMapIntensity,
  });
  const matWallRight = pbrMaterial(beige, {
    normalScale: 0.12,
    roughness: 0.9,
    envMapIntensity: cal.shellEnvMapIntensity,
  });
  const matWallFront = pbrMaterial(beige, {
    normalScale: 0.12,
    roughness: 0.9,
    envMapIntensity: 1,
  });
  applyLightmap(matFloor, 'floor', bundle, cal);
  applyLightmap(matCeiling, 'ceiling', bundle, cal);
  applyLightmap(matWallBack, 'wall_back', bundle, cal);
  applyLightmap(matWallLeft, 'wall_left', bundle, cal);
  applyLightmap(matWallRight, 'wall_right', bundle, cal);

  const matBand = pbrMaterial(whiteTiles, {
    normalScale: 0.5,
    roughness: 0.32,
    envMapIntensity: 0.6,
  });
  const matTrim = pbrMaterial(trimSet, {
    normalScale: 0.5,
    roughness: 0.82,
    envMapIntensity: 0.6,
  });
  const matStucco = pbrMaterial(stucco, {
    normalScale: 0.5,
    roughness: 1,
    roughnessFromArm: true,
    envMapIntensity: 0.6,
  });
  const matLawn = pbrMaterial(grass, {
    normalScale: 1,
    roughness: 1,
    roughnessFromArm: true,
    envMapIntensity: 0.5,
  });

  // window paint/glass: set geometry in both v1/v2 Cycles bakes (no window model in kit)
  const matWindowPaint = new THREE.MeshStandardMaterial({
    color: new THREE.Color('#e9e6dd'),
    roughness: 0.45,
    metalness: 0,
  });
  const matGlass = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color('#dfeaf0'),
    roughness: 0.03,
    metalness: 0,
    transparent: true,
    opacity: 0.1,
    depthWrite: false,
    clearcoat: 1,
    clearcoatRoughness: 0.03,
  });

  /* ---------------- room shell (v2 dimensions, metres) ---------------- */
  const R = { x0: -1.5, x1: 1.5, y0: 0, y1: 2.6, z0: -0.6, z1: 3.2, xt: 0.12, bt: 0.16 };
  const W = { x0: -1.45, x1: -0.55, y0: 0.95, y1: 2.05, cx: -1.0, cy: 1.5, z: -0.6 };

  // floor slab (top face y=0)
  root.add(makeBox('shell_floor', [R.x0, -0.1, R.z0], [R.x1, R.y0, R.z1], matFloor, { repeat: 2.08, lmRole: 'floor', receive: true }));
  // ceiling slab (bottom face y=2.6)
  root.add(makeBox('shell_ceiling', [R.x0, R.y1, R.z0], [R.x1, R.y1 + 0.12, R.z1], matCeiling, { repeat: 3.0, lmRole: 'ceiling', cast: true, receive: true }));
  // side + front walls
  root.add(makeBox('shell_wall_left', [R.x0 - R.xt, -0.12, R.z0 - R.bt], [R.x0, R.y1 + 0.12, R.z1 + R.xt], matWallLeft, { repeat: 3.0, lmRole: 'wall_left', cast: true }));
  root.add(makeBox('shell_wall_right', [R.x1, -0.12, R.z0 - R.bt], [R.x1 + R.xt, R.y1 + 0.12, R.z1 + R.xt], matWallRight, { repeat: 3.0, lmRole: 'wall_right', cast: true }));
  root.add(makeBox('shell_wall_front', [R.x0 - R.xt, -0.12, R.z1], [R.x1 + R.xt, R.y1 + 0.12, R.z1 + R.xt], matWallFront, { repeat: 3.0, cast: true }));
  // rear wall around the real window opening
  const zb0 = R.z0 - R.bt;
  const zb1 = R.z0;
  root.add(makeBox('shell_wall_back_left', [R.x0 - R.xt, -0.12, zb0], [W.x0, R.y1 + 0.12, zb1], matWallBack, { repeat: 3.0, lmRole: 'wall_back', cast: true }));
  root.add(makeBox('shell_wall_back_right', [W.x1, -0.12, zb0], [R.x1 + R.xt, R.y1 + 0.12, zb1], matWallBack, { repeat: 3.0, lmRole: 'wall_back', cast: true }));
  root.add(makeBox('shell_wall_back_below', [W.x0, -0.12, zb0], [W.x1, W.y0, zb1], matWallBack, { repeat: 3.0, lmRole: 'wall_back', cast: true }));
  root.add(makeBox('shell_wall_back_above', [W.x0, W.y1, zb0], [W.x1, R.y1 + 0.12, zb1], matWallBack, { repeat: 3.0, lmRole: 'wall_back', cast: true }));

  // splashback tile band: left wall above cabinet + back-wall strip right of window
  root.add(makeBox('band_left_wall', [R.x0, 0.88, R.z0], [R.x0 + 0.012, 1.44, 0.16], matBand, { repeat: 1.27, cast: false }));
  root.add(makeBox('band_back_wall_right', [W.x1, 0.88, R.z0], [-0.28, 1.44, R.z0 + 0.012], matBand, { repeat: 1.27, cast: false }));

  // dark skirting (painted_concrete_02, 0.09 high, 0.018 proud)
  root.add(makeBox('trim_baseboard_back', [R.x0, 0, R.z0], [R.x1, 0.09, R.z0 + 0.018], matTrim, { repeat: 4.0 }));
  root.add(makeBox('trim_baseboard_left', [R.x0, 0, R.z0], [R.x0 + 0.018, 0.09, R.z1], matTrim, { repeat: 4.0 }));
  root.add(makeBox('trim_baseboard_right', [R.x1 - 0.018, 0, R.z0], [R.x1, 0.09, R.z1], matTrim, { repeat: 4.0 }));

  /* ---------------- window frame / mullions / sill (rear-left) ---------------- */
  const win = new THREE.Group();
  win.name = 'window';
  const frameBox = (name: string, dx: number, dy: number, dz: number, ox: number, oy: number, oz: number, cast = true): THREE.Mesh =>
    makeBox(`window_${name}`, [W.cx + ox - dx / 2, W.cy + oy - dy / 2, W.z + oz - dz / 2], [W.cx + ox + dx / 2, W.cy + oy + dy / 2, W.z + oz + dz / 2], matWindowPaint, { cast, receive: true });
  win.add(frameBox('outer_top', 0.98, 0.07, 0.09, 0, 0.535, 0));
  win.add(frameBox('outer_bottom', 0.98, 0.07, 0.09, 0, -0.535, 0));
  win.add(frameBox('outer_jamb_l', 0.07, 1.14, 0.09, -0.455, 0, 0));
  win.add(frameBox('outer_jamb_r', 0.07, 1.14, 0.09, 0.455, 0, 0));
  win.add(frameBox('sash_h_top', 0.86, 0.04, 0.04, 0, 0.5, 0.02));
  win.add(frameBox('sash_h_bottom', 0.86, 0.04, 0.04, 0, -0.5, 0.02));
  win.add(frameBox('sash_v_left', 0.04, 1.0, 0.04, -0.43, 0, 0.02));
  win.add(frameBox('sash_v_right', 0.04, 1.0, 0.04, 0.43, 0, 0.02));
  win.add(frameBox('mullion_v', 0.045, 1.06, 0.05, 0, 0, 0.01));
  win.add(frameBox('mullion_h', 0.9, 0.045, 0.05, 0, 0, 0.01));
  win.add(frameBox('handle', 0.025, 0.11, 0.025, 0.38, -0.05, 0.05, false));
  // sill + reveal lining: white_stucco
  win.add(makeBox('window_sill_white_stucco', [W.cx - 0.52, 0.922 - 0.025, W.z + 0.075 - 0.105], [W.cx + 0.52, 0.922 + 0.025, W.z + 0.075 + 0.105], matStucco, { repeat: 1.998, cast: true }));
  win.add(makeBox('window_reveal_left', [W.x0 - 0.006 - 0.007, W.cy - 0.55, W.z - 0.07 - 0.085], [W.x0 - 0.006 + 0.007, W.cy + 0.55, W.z - 0.07 + 0.085], matStucco, { repeat: 1.998 }));
  win.add(makeBox('window_reveal_right', [W.x1 + 0.006 - 0.007, W.cy - 0.55, W.z - 0.07 - 0.085], [W.x1 + 0.006 + 0.007, W.cy + 0.55, W.z - 0.07 + 0.085], matStucco, { repeat: 1.998 }));
  win.add(makeBox('window_reveal_top', [W.cx - 0.45, W.y1 + 0.006 - 0.007, W.z - 0.07 - 0.085], [W.cx + 0.45, W.y1 + 0.006 + 0.007, W.z - 0.07 + 0.085], matStucco, { repeat: 1.998 }));
  // thin glass pane (no shadow casting)
  const glass = makeBox('window_glass_pane', [W.cx - 0.45, W.cy - 0.55, W.z - 0.022 - 0.003], [W.cx + 0.45, W.cy + 0.55, W.z - 0.022 + 0.003], matGlass, { cast: false, receive: false });
  glass.renderOrder = 2;
  win.add(glass);
  root.add(win);

  /* ---------------- garden seen through the rear-left window ---------------- */
  const garden = new THREE.Group();
  garden.name = 'garden';
  // lawn (leafy_grass, -0.10 top), garden wall + cap (white_stucco)
  garden.add(makeBox('garden_lawn', [-10, -0.16, -18], [10, -0.1, -0.755], matLawn, { repeat: 2.0, cast: false, receive: false }));
  garden.add(makeBox('garden_wall_white_stucco', [-6, -0.1, -4.85], [6, 1.45, -4.63], matStucco, { repeat: 1.998, cast: false, receive: false }));
  garden.add(makeBox('garden_wall_cap', [-6.05, 1.45, -4.9], [6.05, 1.52, -4.58], matStucco, { repeat: 1.998, cast: false, receive: false }));
  // real foliage (CC0 Poly Haven), placements from the v2 bake manifest
  addGltf(garden, ROOM_MODELS.tree, { position: [-2.3, -0.1, -4.55], rotY: 18, scale: 1, cast: false, receive: false, name: 'garden_tree' });
  addGltf(garden, ROOM_MODELS.shrub, { position: [-1.35, 0.26, -3.95], scale: 0.5, cast: false, receive: false, name: 'garden_shrub_row' });
  addGltf(garden, ROOM_MODELS.celandine, { position: [-1.1, -0.1, -2.65], scale: 1.2, cast: false, receive: false, name: 'garden_celandine' });
  addGltf(garden, ROOM_MODELS.fern, { position: [-1.45, -0.1, -1.95], scale: 0.78, cast: false, receive: false, name: 'garden_ferns' });
  // sky backdrop plane (deep behind the garden; stand-in for the Nishita sky)
  const sky = new THREE.Mesh(
    new THREE.PlaneGeometry(44, 28),
    new THREE.MeshBasicMaterial({
      map: makeSkyTexture(),
      color: new THREE.Color().setRGB(0.7, 0.74, 0.82),
      fog: false,
    }),
  );
  sky.name = 'garden_sky_backdrop';
  sky.position.set(-0.5, 8.0, -17.0);
  sky.castShadow = false;
  sky.receiveShadow = false;
  garden.add(sky);
  root.add(garden);

  /* ---------------- static dressing (CC0 Poly Haven glTF models) ---------------- */
  const cabScale = 0.86 / 1.181; // cabinet scaled to 0.86 m tall (v2 manifest)
  addGltf(root, ROOM_MODELS.cabinet, { position: [-1.0, 0, -0.6 + 0.282 * cabScale], scale: cabScale, cast: true, receive: true, name: 'sink_cabinet' });
  // steel shelf unit: glTF export is 10x too large -> uniform 0.1 => 1.097 x 2.14 x 0.502 m
  addGltf(root, ROOM_MODELS.shelves, { position: [0.89, 0, -0.349], scale: 0.1, cast: true, receive: true, name: 'shelf_unit' });
  // bottles on the second-from-top shelf (board top y ~ 1.495 m)
  addGltf(root, ROOM_MODELS.bottleWhite, { position: [0.555, 1.5, -0.345], cast: true, receive: true, name: 'bottle_cleaner_white' });
  addGltf(root, ROOM_MODELS.bottleGallon, { position: [0.725, 1.5, -0.34], cast: true, receive: true, name: 'bottle_gallon' });
  addGltf(root, ROOM_MODELS.bottlePink, { position: [0.925, 1.5, -0.34], rotY: 180, cast: true, receive: true, name: 'bottle_pink_cleaner' });
  addGltf(root, ROOM_MODELS.bottle5l, { position: [1.16, 1.5, -0.345], rotY: 200, cast: true, receive: true, name: 'bottle_5l_jug' });
  // small shelf plant on the top shelf
  addGltf(root, ROOM_MODELS.plantSmall, { position: [0.5, 2.005, -0.43], cast: true, receive: true, name: 'shelf_plant_aloe' });
  // cabinet top dressing (no free sink basin exists; cabinet top is dressed, not a sink)
  // Keep the window view open to the garden tree: plant sits on the floor beside the cabinet.
  addGltf(root, ROOM_MODELS.plant, { position: [-1.27, 0, 0.06], scale: 0.62, cast: true, receive: true, name: 'floor_plant' });
  addGltf(root, ROOM_MODELS.wateringCan, { position: [-1.27, 0.861, -0.4], rotY: 15, cast: true, receive: true, name: 'cabinet_watering_can' });
  // floor dressing
  addGltf(root, ROOM_MODELS.basket, { position: [-0.68, 0, 0.34], rotY: 10, cast: true, receive: true, name: 'floor_wicker_basket' });
  // wall dressing
  addGltf(root, ROOM_MODELS.clock, { position: [0.8, 2.33, -0.6], cast: true, receive: true, name: 'wall_clock' });
  addGltf(root, ROOM_MODELS.picture, { position: [-1.5, 1.66, 0.16], rotY: 90, cast: true, receive: true, name: 'wall_picture' });
  const powerBox = addGltf(root, ROOM_MODELS.powerBox, { position: [-0.04, 1.76, -0.595], cast: true, receive: true, name: 'power_box' });
  // The source breaker-box door is modelled open; keep the wall closed for the clean v5 room.
  powerBox.traverse((o) => {
    if (/door/i.test(o.name)) o.visible = false;
  });

  return root;
}

/* ------------------------------------------------------------------ */
/* washer builder                                                      */
/* ------------------------------------------------------------------ */

interface WasherParts {
  nodes: THREE.Object3D;
  door: THREE.Object3D | null;
}

function buildWasher(): WasherParts {
  const src = getLoadedGLTF(WASHER_GLB).scene;
  const nodes = src.clone(true);
  nodes.name = 'washer_hero_nodes';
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
  if (door) setWasherDoorOpen(door, 0);
  return { nodes, door };
}

/* ------------------------------------------------------------------ */
/* component                                                           */
/* ------------------------------------------------------------------ */

export interface SetV5Props {
  /** Room lighting data set (must match the `LightingV5` version prop). */
  version?: LightingVersion;
  /**
   * Optional dynamic washer pose (full `MachineState` is assignable). When
   * omitted the washer rests at its rig position (front plane z ~ 0). Scene 1
   * hook passes nothing or a rest state; `doorOpen` defaults to 0 (closed).
   */
  state?: Partial<WasherPose>;
  /** Explicit door override: 0 = closed (default), 1 = open 65 deg. */
  doorOpen?: number;
}

export function SetV5({ version = DEFAULT_LIGHTING_VERSION, state, doorOpen }: SetV5Props) {
  const { ready, release } = useAssetPreload(() => preloadSetAssets(version), 'SetV5 assets');
  if (!ready) return null;
  return <SetV5Content version={version} state={state} doorOpen={doorOpen} release={release} />;
}

function SetV5Content({
  version,
  state,
  doorOpen,
  release,
}: {
  version: LightingVersion;
  state?: Partial<WasherPose>;
  doorOpen?: number;
  release: () => void;
}) {
  const advance = useThree((s) => s.advance);
  const staticSet = useMemo(() => buildStaticSet(version), [version]);
  const washer = useMemo(() => buildWasher(), []);
  const outerRef = useRef<THREE.Group>(null);

  const pos = state?.position ?? [0, 0, 0];
  const rotX = state?.rockX ?? 0;
  const rotY = state?.rotationY ?? 0;
  const rotZ = state?.rockZ ?? 0;
  const open = doorOpen ?? state?.doorOpen ?? 0;

  useLayoutEffect(() => {
    setWasherDoorOpen(washer.door, open);
  }, [washer, open]);

  // Advance the frameloop='never' ThreeCanvas after the set mounts, then let
  // Remotion capture (see AssetLoader.useAssetPreload).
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
      <group ref={outerRef} position={[pos[0], pos[1], pos[2]]} rotation={[rotX, rotY, rotZ]}>
        <group position={[WASHER_RIG.basePosition[0], WASHER_RIG.basePosition[1], WASHER_RIG.basePosition[2]]} rotation={[0, WASHER_RIG.baseRotationY, 0]}>
          <primitive object={washer.nodes} />
        </group>
      </group>
    </>
  );
}
