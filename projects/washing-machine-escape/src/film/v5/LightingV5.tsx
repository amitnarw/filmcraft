/**
 * LightingV5.tsx — Film 001 v5 baked lighting rig for Three.js/Remotion.
 *
 * Mounts into the R3F scene via `useThree`:
 *   1. Baked environment: `env_equirect.hdr` (Radiance RGBE, scene-linear) ->
 *      PMREM -> `scene.environment`, rotated -90 deg about Y to align the
 *      baked room/window equirect with world coordinates.
 *   2. Sun: one shadow-casting DirectionalLight matching the Cycles bake rig
 *      (toward sun (-0.28, 0.788, -0.55); colour (1.0, 0.96, 0.90)); the real
 *      room shell + window frame cast the window-shaped mullion pattern.
 *   3. Probe fill: SH L2 probe irradiance at the room centre -> HemisphereLight
 *      (sky = E(up), ground = E(down)) as a deterministic, physically derived
 *      ambient add-on for props / dynamic bodies.
 *
 * Static shell lightmaps (`lm_*.hdr`) are bound to the shell materials inside
 * SetV5 (same cached loader + shared calibration table `LIGHTING_CALIB`).
 *
 * No TAA / SSR / SSGI / history-dependent tricks: every buffer is a pure
 * function of the frame. Nothing here depends on time.
 */
import { useEffect, useMemo, useState } from 'react';
import { useThree } from '@react-three/fiber';
import {
  DirectionalLight,
  EquirectangularReflectionMapping,
  Euler,
  HemisphereLight,
  LinearFilter,
  Object3D,
  PCFSoftShadowMap,
  PMREMGenerator,
  type WebGLRenderer,
} from 'three';
import {
  getLoadedHDR,
  getLoadedJSON,
  loadHDR,
  loadJSON,
  useAssetPreload,
} from './AssetLoader';
import { sampleProbeIrradiance, type ProbeBake } from './probes';

export type LightingVersion = 'v1' | 'v2';

export interface LightingSet {
  env: string;
  probes: string;
  lightmaps: Record<'floor' | 'ceiling' | 'wall_back' | 'wall_left' | 'wall_right', string>;
}

/** Baked data locations under `public/`. v2 = real-asset bake; v1 = blockout. */
export const LIGHTING_SETS: Record<LightingVersion, LightingSet> = {
  v2: {
    env: 'assets/lighting/v2/env_equirect.hdr',
    probes: 'assets/lighting/v2/probes_sh_l2.json',
    lightmaps: {
      floor: 'assets/lighting/v2/lm_floor.hdr',
      ceiling: 'assets/lighting/v2/lm_ceiling.hdr',
      wall_back: 'assets/lighting/v2/lm_back_wall.hdr',
      wall_left: 'assets/lighting/v2/lm_left_wall.hdr',
      wall_right: 'assets/lighting/v2/lm_right_wall.hdr',
    },
  },
  v1: {
    env: 'assets/lighting/v1/env_equirect.hdr',
    probes: 'assets/lighting/v1/probes_sh_l2.json',
    lightmaps: {
      floor: 'assets/lighting/v1/lm_floor.hdr',
      ceiling: 'assets/lighting/v1/lm_ceiling.hdr',
      wall_back: 'assets/lighting/v1/lm_back_wall.hdr',
      wall_left: 'assets/lighting/v1/lm_left_wall.hdr',
      wall_right: 'assets/lighting/v1/lm_right_wall.hdr',
    },
  },
};

export const DEFAULT_LIGHTING_VERSION: LightingVersion = 'v2';

export interface LightingCalibration {
  /** ACES toneMappingExposure for PostPipeline / renderer (calibrated vs v2 targets). */
  exposure: number;
  /** scene.environmentIntensity (PMREM env IBL). */
  envIntensity: number;
  /** scene.environmentRotation.y in radians (equirect alignment). */
  envRotationY: number;
  /** DirectionalLight sun intensity (colour 1.0, 0.96, 0.90). */
  sunIntensity: number;
  /** Shell lightMapIntensity (v2 maps store true irradiance E). */
  lightMapIntensity: number;
  /** envMapIntensity left on shell materials that carry a lightmap. */
  shellEnvMapIntensity: number;
  /** Probe HemisphereLight gain (multiplies SH irradiance E_up/E_down). */
  probeGain: number;
  /** RGB tint on the probe fill (compensates ACES-vs-AgX cool shadow bias; [1,1,1] = raw SH). */
  probeTint: [number, number, number];
  /** Shadow map size for the sun. */
  shadowMapSize: number;
  /** Sun shadow ortho half-extent (metres). */
  shadowExtent: number;
}

export const LIGHTING_CALIB: Record<LightingVersion, LightingCalibration> = {
  v2: {
    exposure: 9.0,
    envIntensity: 0.42,
    envRotationY: -Math.PI / 2,
    sunIntensity: 2.5,
    lightMapIntensity: 1.65,
    shellEnvMapIntensity: 0.16,
    probeGain: 1.25,
    probeTint: [1.18, 1.0, 0.82],
    shadowMapSize: 2048,
    shadowExtent: 6.5,
  },
  v1: {
    exposure: 4.0,
    envIntensity: 0.45,
    envRotationY: -Math.PI / 2,
    sunIntensity: 4.0,
    lightMapIntensity: 0.42,
    shellEnvMapIntensity: 0.08,
    probeGain: 1.0,
    probeTint: [1, 1, 1],
    shadowMapSize: 2048,
    shadowExtent: 6.5,
  },
};

/** Direction toward the sun in film coordinates (from the Cycles bake). */
export const SUN_TOWARD: [number, number, number] = [-0.28, 0.788, -0.55];
export const SUN_COLOR: [number, number, number] = [1.0, 0.96, 0.9];

/** Lightmap planar UV projections (same as bake `lightmaps_meta.json` / proof). */
export type ShellLightmapRole = keyof LightingSet['lightmaps'];
export function shellLightmapUv(role: ShellLightmapRole, x: number, y: number, z: number): [number, number] {
  if (role === 'floor' || role === 'ceiling') return [(x + 1.5) / 3.0, (z + 0.6) / 3.8];
  if (role === 'wall_back') return [(x + 1.5) / 3.0, y / 2.6];
  return [(z + 0.6) / 3.8, y / 2.6];
}

/* ------------------------------------------------------------------ */
/* preload                                                             */
/* ------------------------------------------------------------------ */

export interface LightingBundle {
  env: ReturnType<typeof getLoadedHDR>;
  probes: ProbeBake;
  lightmaps: Record<ShellLightmapRole, ReturnType<typeof getLoadedHDR>>;
}

export function preloadLighting(version: LightingVersion): Promise<void> {
  const set = LIGHTING_SETS[version];
  return Promise.all([
    loadHDR(set.env),
    loadJSON<ProbeBake>(set.probes),
    ...(Object.keys(set.lightmaps) as ShellLightmapRole[]).map((role) => loadHDR(set.lightmaps[role])),
  ]).then(() => undefined);
}

export function getLightingBundle(version: LightingVersion): LightingBundle {
  const set = LIGHTING_SETS[version];
  const lightmaps = {} as Record<ShellLightmapRole, ReturnType<typeof getLoadedHDR>>;
  for (const role of Object.keys(set.lightmaps) as ShellLightmapRole[]) {
    lightmaps[role] = getLoadedHDR(set.lightmaps[role]);
  }
  return { env: getLoadedHDR(set.env), probes: getLoadedJSON<ProbeBake>(set.probes), lightmaps };
}

/** Prepare a baked lightmap texture for `material.lightMap` (uv1 channel). */
export function prepareLightmapTexture(tex: ReturnType<typeof getLoadedHDR>): void {
  tex.minFilter = LinearFilter;
  tex.magFilter = LinearFilter;
  tex.generateMipmaps = false;
  tex.flipY = false;
  tex.needsUpdate = true;
}

/* ------------------------------------------------------------------ */
/* component                                                           */
/* ------------------------------------------------------------------ */

export interface LightingV5Props {
  /** 'final' = 2048 shadow map; 'draft' = 1024. Buffer/sampling stays deterministic. */
  quality?: 'final' | 'draft';
  /** Baked data set; defaults to v2 (real-asset bake). */
  version?: LightingVersion;
  /** Toggle the probe-derived hemisphere fill (default true). */
  enableProbes?: boolean;
  /** Override individual calibration values (e.g. exposure for look-dev). */
  calibration?: Partial<LightingCalibration>;
}

export function LightingV5({
  quality = 'final',
  version = DEFAULT_LIGHTING_VERSION,
  enableProbes = true,
  calibration,
}: LightingV5Props) {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const advance = useThree((s) => s.advance);
  const cal = useMemo<LightingCalibration>(
    () => ({ ...LIGHTING_CALIB[version], ...(calibration ?? {}) }),
    [version, calibration],
  );
  const [target] = useState(() => new Object3D());
  const [sun] = useState(() => new DirectionalLight());
  const [hemi] = useState(() => new HemisphereLight());

  const { ready, release } = useAssetPreload(() => preloadLighting(version), 'LightingV5');

  // Sun object setup (kept stable across frames, only parameters update).
  useEffect(() => {
    sun.color.setRGB(SUN_COLOR[0], SUN_COLOR[1], SUN_COLOR[2]);
    sun.castShadow = true;
    sun.shadow.bias = -0.0004;
    sun.shadow.normalBias = 0.02;
    sun.shadow.radius = 2.5;
    sun.shadow.camera.near = 0.5;
    sun.shadow.camera.far = 30;
  }, [sun]);

  useEffect(() => {
    if (!ready) return;
    const bundle = getLightingBundle(version);

    // --- environment IBL ---
    const prevEnv = scene.environment;
    const prevEnvIntensity = scene.environmentIntensity;
    const prevEnvRotation = scene.environmentRotation.clone();
    const prevBackground = scene.background;
    const prevShadowType = gl.shadowMap.type;
    const prevShadowEnabled = gl.shadowMap.enabled;

    const envTex = bundle.env;
    envTex.mapping = EquirectangularReflectionMapping;
    const pmrem = new PMREMGenerator(gl);
    const envRT = pmrem.fromEquirectangular(envTex).texture;
    pmrem.dispose();
    scene.environment = envRT;
    scene.environmentIntensity = cal.envIntensity;
    scene.environmentRotation = new Euler(0, cal.envRotationY, 0);
    scene.background = null;

    // --- sun + shadow ---
    const size = quality === 'draft' ? Math.min(1024, cal.shadowMapSize) : cal.shadowMapSize;
    if (sun.shadow.mapSize.x !== size) {
      sun.shadow.mapSize.set(size, size);
      sun.shadow.map?.dispose();
      sun.shadow.map = null;
    }
    const ext = cal.shadowExtent;
    sun.shadow.camera.left = -ext;
    sun.shadow.camera.right = ext;
    sun.shadow.camera.top = ext;
    sun.shadow.camera.bottom = -ext;
    sun.shadow.camera.updateProjectionMatrix();
    sun.intensity = cal.sunIntensity;
    const len = Math.hypot(SUN_TOWARD[0], SUN_TOWARD[1], SUN_TOWARD[2]) || 1;
    sun.position.set(
      (SUN_TOWARD[0] / len) * 9,
      0.6 + (SUN_TOWARD[1] / len) * 9,
      0.2 + (SUN_TOWARD[2] / len) * 9,
    );
    target.position.set(0, 0.6, 0.2);
    scene.add(target);
    sun.target = target;
    scene.add(sun);

    gl.shadowMap.enabled = true;
    gl.shadowMap.type = PCFSoftShadowMap;

    // --- probe-derived hemisphere fill ---
    let hemiAdded = false;
    if (enableProbes) {
      const eUp = sampleProbeIrradiance(bundle.probes, [0, 1.1, 1.3], [0, 1, 0]);
      const eDown = sampleProbeIrradiance(bundle.probes, [0, 1.1, 1.3], [0, -1, 0]);
      const k = cal.probeGain;
      const tint = cal.probeTint;
      hemi.color.setRGB(eUp[0] * k * tint[0], eUp[1] * k * tint[1], eUp[2] * k * tint[2]);
      hemi.groundColor.setRGB(eDown[0] * k * tint[0], eDown[1] * k * tint[1], eDown[2] * k * tint[2]);
      hemi.intensity = 1;
      scene.add(hemi);
      hemiAdded = true;
    }

    return () => {
      if (hemiAdded) scene.remove(hemi);
      scene.remove(sun);
      scene.remove(target);
      sun.target = null as unknown as Object3D;
      scene.environment = prevEnv;
      scene.environmentIntensity = prevEnvIntensity;
      scene.environmentRotation.copy(prevEnvRotation);
      scene.background = prevBackground;
      gl.shadowMap.type = prevShadowType;
      gl.shadowMap.enabled = prevShadowEnabled;
      envRT.dispose();
    };
  }, [ready, version, cal, quality, enableProbes, gl, scene, sun, target, hemi]);

  // ThreeCanvas renders with frameloop='never' and only advances when the
  // Remotion frame changes; after async assets mount we must advance R3F
  // ourselves (twice, across a rAF, so the post composer settles) and only
  // then release the delayRender hold so Remotion captures a drawn frame.
  useEffect(() => {
    if (!ready) return;
    advance(performance.now());
    const id = requestAnimationFrame(() => {
      advance(performance.now());
      release();
    });
    return () => cancelAnimationFrame(id);
  }, [ready, advance, release]);

  return null;
}

/** Convenience for non-R3F callers that need the calibrated exposure. */
export function lightingCalibration(version: LightingVersion = DEFAULT_LIGHTING_VERSION): LightingCalibration {
  return LIGHTING_CALIB[version];
}

/** Renderer helper used by standalone proofs (PostPipeline does this in Film). */
export function applyCalibratedExposure(gl: WebGLRenderer, version: LightingVersion = DEFAULT_LIGHTING_VERSION): void {
  gl.toneMappingExposure = LIGHTING_CALIB[version].exposure;
}
