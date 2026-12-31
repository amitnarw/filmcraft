/**
 * clothMaterials.ts — Film 001 v5 fabric + water materials.
 *
 * Fabrics come from Poly Haven CC0 textures (human-made, no AI):
 *   fleece  <- polar_fleece        (staging/room, colormass & Rico Cilliers)
 *   terry   <- terry_cloth         (staging/room, colormass & Rico Cilliers)
 *   gingham <- fabric_pattern_07   (staging/room, Rob Tuytel)
 *   jersey  <- cotton_jersey       (staging/room, colormass & Rico Cilliers)
 *   waffle  <- waffle_pique_cotton (staging/room, colormass & Rico Cilliers)
 *   denim   <- denim_fabric        (Poly Haven CC0, Rob Tuytel; fetched 1k)
 * Files in public/assets/cloth/<fabric>/{diff,nor,rough}.jpg are 1024px JPG
 * derivatives (staging 2k downscaled; denim native 1k). See README-cloth.md.
 *
 * Wetness: per-vertex colour (writeWetColors) darkens/cools albedo; the mean
 * garment wetness drives material roughness/sheen (applyWetnessToMaterial).
 */
import * as THREE from 'three';

export type FabricKey = 'fleece' | 'terry' | 'gingham' | 'jersey' | 'waffle' | 'denim';

export interface FabricPaths {
  map: string;
  normalMap: string;
  roughnessMap: string;
}

export const FABRIC_PATHS: Record<FabricKey, FabricPaths> = {
  fleece: { map: 'assets/cloth/fleece/diff.jpg', normalMap: 'assets/cloth/fleece/nor.jpg', roughnessMap: 'assets/cloth/fleece/rough.jpg' },
  terry: { map: 'assets/cloth/terry/diff.jpg', normalMap: 'assets/cloth/terry/nor.jpg', roughnessMap: 'assets/cloth/terry/rough.jpg' },
  gingham: { map: 'assets/cloth/gingham/diff.jpg', normalMap: 'assets/cloth/gingham/nor.jpg', roughnessMap: 'assets/cloth/gingham/rough.jpg' },
  jersey: { map: 'assets/cloth/jersey/diff.jpg', normalMap: 'assets/cloth/jersey/nor.jpg', roughnessMap: 'assets/cloth/jersey/rough.jpg' },
  waffle: { map: 'assets/cloth/waffle/diff.jpg', normalMap: 'assets/cloth/waffle/nor.jpg', roughnessMap: 'assets/cloth/waffle/rough.jpg' },
  denim: { map: 'assets/cloth/denim/diff.jpg', normalMap: 'assets/cloth/denim/nor.jpg', roughnessMap: 'assets/cloth/denim/rough.jpg' },
};

export interface FabricTextures {
  map: THREE.Texture;
  normalMap: THREE.Texture;
  roughnessMap: THREE.Texture;
}

export interface GarmentLook {
  fabric: FabricKey;
  /** Base tint multiplier (sRGB hex) on the diffuse map. */
  tint: string;
  /** UV repeat across the garment's [0,1] grid/pattern UV. */
  uvRepeat: number;
  normalScale: number;
  roughnessDry: number;
  roughnessWet: number;
  sheenDry: number;
  sheenWet: number;
  sheenRoughnessDry: number;
  sheenRoughnessWet: number;
}

const ROUGH_DRY = 1.0;
const ROUGH_WET = 0.62;

export const GARMENT_LOOKS: Record<string, GarmentLook> = {
  blanket: { fabric: 'fleece', tint: '#f3ead9', uvRepeat: 2.2, normalScale: 1.0, roughnessDry: ROUGH_DRY, roughnessWet: ROUGH_WET, sheenDry: 0.35, sheenWet: 0.6, sheenRoughnessDry: 0.85, sheenRoughnessWet: 0.55 },
  bath_towel: { fabric: 'terry', tint: '#ffffff', uvRepeat: 2.4, normalScale: 1.0, roughnessDry: ROUGH_DRY, roughnessWet: ROUGH_WET, sheenDry: 0.4, sheenWet: 0.75, sheenRoughnessDry: 0.85, sheenRoughnessWet: 0.5 },
  hand_towel: { fabric: 'gingham', tint: '#ffffff', uvRepeat: 2.6, normalScale: 0.55, roughnessDry: ROUGH_DRY, roughnessWet: 0.66, sheenDry: 0.3, sheenWet: 0.55, sheenRoughnessDry: 0.85, sheenRoughnessWet: 0.55 },
  shirt_a: { fabric: 'jersey', tint: '#f4ecdc', uvRepeat: 2.6, normalScale: 0.8, roughnessDry: ROUGH_DRY, roughnessWet: 0.58, sheenDry: 0.45, sheenWet: 0.7, sheenRoughnessDry: 0.8, sheenRoughnessWet: 0.48 },
  shirt_b: { fabric: 'jersey', tint: '#c2d0e2', uvRepeat: 2.6, normalScale: 0.8, roughnessDry: ROUGH_DRY, roughnessWet: 0.58, sheenDry: 0.45, sheenWet: 0.7, sheenRoughnessDry: 0.8, sheenRoughnessWet: 0.48 },
  trousers: { fabric: 'denim', tint: '#f2f4f8', uvRepeat: 2.6, normalScale: 1.0, roughnessDry: ROUGH_DRY, roughnessWet: 0.64, sheenDry: 0.2, sheenWet: 0.5, sheenRoughnessDry: 0.9, sheenRoughnessWet: 0.55 },
  sweatshirt: { fabric: 'jersey', tint: '#b3b794', uvRepeat: 2.2, normalScale: 0.9, roughnessDry: ROUGH_DRY, roughnessWet: 0.6, sheenDry: 0.42, sheenWet: 0.66, sheenRoughnessDry: 0.82, sheenRoughnessWet: 0.5 },
  small_towel: { fabric: 'waffle', tint: '#ffffff', uvRepeat: 2.2, normalScale: 1.0, roughnessDry: ROUGH_DRY, roughnessWet: 0.62, sheenDry: 0.4, sheenWet: 0.7, sheenRoughnessDry: 0.85, sheenRoughnessWet: 0.5 },
};

export const DEFAULT_GARMENT_LOOK: GarmentLook = {
  fabric: 'jersey',
  tint: '#e8e0d0',
  uvRepeat: 2.4,
  normalScale: 0.8,
  roughnessDry: ROUGH_DRY,
  roughnessWet: ROUGH_WET,
  sheenDry: 0.4,
  sheenWet: 0.65,
  sheenRoughnessDry: 0.82,
  sheenRoughnessWet: 0.5,
};

export function lookForGarment(name: string): GarmentLook {
  return GARMENT_LOOKS[name] ?? DEFAULT_GARMENT_LOOK;
}

/** Wet albedo multiplier in linear working space (darkens + slightly cools). */
export const WET_DARKEN = [0.44, 0.47, 0.54] as const;

/** Fill rgb vertex colours for wetness (0..1): 1 = dry, WET_DARKEN = soaked. */
export function writeWetColors(wet: Float32Array, out: Float32Array, wetWeight = 1): void {
  const r0 = WET_DARKEN[0], g0 = WET_DARKEN[1], b0 = WET_DARKEN[2];
  for (let i = 0, i3 = 0; i < wet.length; i++, i3 += 3) {
    const w = Math.min(Math.max(wet[i], 0), 1) * wetWeight;
    out[i3] = 1 + (r0 - 1) * w;
    out[i3 + 1] = 1 + (g0 - 1) * w;
    out[i3 + 2] = 1 + (b0 - 1) * w;
  }
}

/** Load one fabric's PBR triple. Caller caches; sets wrap/colour-space/anisotropy. */
export async function loadFabricTextures(
  fabric: FabricKey,
  resolveUrl: (relPath: string) => string,
  loader: THREE.TextureLoader,
): Promise<FabricTextures> {
  const paths = FABRIC_PATHS[fabric];
  const [map, normalMap, roughnessMap] = await Promise.all([
    loader.loadAsync(resolveUrl(paths.map)),
    loader.loadAsync(resolveUrl(paths.normalMap)),
    loader.loadAsync(resolveUrl(paths.roughnessMap)),
  ]);
  map.colorSpace = THREE.SRGBColorSpace;
  for (const t of [map, normalMap, roughnessMap]) {
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = 8;
    t.generateMipmaps = true;
    t.needsUpdate = true;
  }
  normalMap.colorSpace = THREE.NoColorSpace;
  roughnessMap.colorSpace = THREE.NoColorSpace;
  return { map, normalMap, roughnessMap };
}

export interface GarmentMaterialBundle {
  look: GarmentLook;
  material: THREE.MeshPhysicalMaterial;
  /** base sheen colour, kept for optional per-frame tweaks */
  sheenColor: THREE.Color;
}

/** Real cloth PBR material: double-sided, wet-gloss via material uniforms. */
export function makeClothMaterial(look: GarmentLook, textures: FabricTextures): THREE.MeshPhysicalMaterial {
  const tint = new THREE.Color(look.tint);
  const sheenColor = tint.clone().lerp(new THREE.Color('#ffffff'), 0.55);
  const mat = new THREE.MeshPhysicalMaterial({
    color: tint,
    map: textures.map,
    normalMap: textures.normalMap,
    normalScale: new THREE.Vector2(look.normalScale, look.normalScale),
    roughnessMap: textures.roughnessMap,
    roughness: look.roughnessDry,
    metalness: 0,
    sheen: look.sheenDry,
    sheenColor,
    sheenRoughness: look.sheenRoughnessDry,
    ior: 1.5,
    specularIntensity: 0.65,
    envMapIntensity: 0.95,
    vertexColors: true, // wetness darkening (rgb = 1 dry .. WET_DARKEN wet)
    side: THREE.DoubleSide,
    flatShading: false,
  });
  mat.name = `cloth-${look.fabric}`;
  mat.userData.sheenColorBase = sheenColor;
  return mat;
}

/** Mean wetness (0..1) -> roughness / sheen uniforms. */
export function applyWetnessToMaterial(mat: THREE.MeshPhysicalMaterial, look: GarmentLook, meanWet: number): void {
  const w = Math.min(Math.max(meanWet, 0), 1);
  mat.roughness = look.roughnessDry + (look.roughnessWet - look.roughnessDry) * w;
  mat.sheen = look.sheenDry + (look.sheenWet - look.sheenDry) * w;
  mat.sheenRoughness = look.sheenRoughnessDry + (look.sheenRoughnessWet - look.sheenRoughnessDry) * w;
  // wet tufts glint brighter (retro-reflective sheen picks up more light)
  const base = mat.userData.sheenColorBase as THREE.Color | undefined;
  if (base) mat.sheenColor.copy(base).multiplyScalar(1 + 0.35 * w);
}

export interface WaterMaterialOptions {
  transmission?: number;
}

/**
 * Water surface material: MeshPhysicalMaterial transmission (refraction of the
 * opaque pass only; no SSR/SSGI/TAA), low roughness for sun/area-light glints,
 * aqua volume attenuation, vertex colours for depth/speed tint. The shader is
 * patched to discard nearly-dry cells using the `aWaterDepth` vertex attribute
 * (metres); pass attribute name is fixed.
 */
export function makeWaterMaterial(opts: WaterMaterialOptions = {}): THREE.MeshPhysicalMaterial {
  const mat = new THREE.MeshPhysicalMaterial({
    color: 0xffffff,
    metalness: 0,
    roughness: 0.07,
    ior: 1.333,
    transmission: opts.transmission ?? 0.9,
    thickness: 0.03,
    attenuationColor: new THREE.Color('#4c98ad'),
    attenuationDistance: 0.22,
    clearcoat: 0.55,
    clearcoatRoughness: 0.06,
    specularIntensity: 1.0,
    envMapIntensity: 1.5,
    vertexColors: true,
    side: THREE.DoubleSide,
    transparent: false,
    depthWrite: true,
  });
  mat.name = 'cloth-water-surface';
  const depthThreshold = 0.0011;
  mat.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float aWaterDepth;\nvarying float vWaterDepth;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWaterDepth = aWaterDepth;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying float vWaterDepth;')
      .replace(
        '#include <clipping_planes_fragment>',
        `if (vWaterDepth < ${depthThreshold.toFixed(4)}) discard;\n#include <clipping_planes_fragment>`,
      );
  };
  mat.customProgramCacheKey = () => 'fcwat-water-surface-v1';
  return mat;
}
