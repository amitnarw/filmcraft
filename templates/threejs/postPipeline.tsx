/**
 * postPipeline.tsx — R3F / Remotion-friendly post stack pattern for new-standard films.
 *
 * Checked against the installed packages (25 Dec 2026):
 *   three 0.178.0 · @react-three/fiber 9.2.0 · @react-three/postprocessing 3.0.4 ·
 *   postprocessing 6.39.5 · n8ao 1.10.3.
 *
 * API findings that shape this file:
 *  1. GTAO is NOT available: @react-three/postprocessing 3.0.4 exports no GTAOPass/GTAO and
 *     postprocessing 6.39.5 has no GTAO effect. Available ambient occlusion is <N8AO> (from the
 *     transitive n8ao package, ISC) or <SSAO> (postprocessing, needs EffectComposer
 *     enableNormalPass). Fallback implemented: `ao="n8ao"` (default) or `ao="ssao"` or `ao="off"`.
 *  2. EffectComposer forces renderer.toneMapping = NoToneMapping while it is mounted, so ACES
 *     remapping is applied with the final <ToneMapping mode={ToneMappingMode.ACES_FILMIC} /> effect.
 *     GL_PROPS still carries ACES + exposure for any non-composer pass-through and for tooling.
 *  3. <Noise> wraps postprocessing's NoiseEffect, whose shader is driven by the effect clock
 *     (`time`), not a seed: grain is not frame-exact under Remotion's out-of-order / parallel
 *     frame rendering. It is kept here because it is the installed Noise component; if grain
 *     must be identical between preview and re-render, swap it for a seeded grain effect (the
 *     project already has one in src/compositions/look/GradeEffect.tsx) or set grainOpacity={0}.
 *  4. DepthOfField focusDistance / focusRange are in WORLD UNITS in postprocessing 6.39.5.
 *  5. EffectComposer children are effects/passes, not scene nodes: PostPipeline renders `children`
 *     as scene siblings and puts the composer beside them. Keep N8AO/SSAO first.
 *  6. Remotion gotcha: with <ThreeCanvas> frameloop="never", the first frame after mount can be
 *     black before the composer has sized its buffers. Use a one-frame advance after mount
 *     (see the project's src/compositions/look/renderAfterMount.tsx).
 *
 * Look values are house starting points from 03 §5 P1.1 (unverified against 1080p references):
 * bloom threshold ~0.8, intensity 0.35-0.6, radius 0.4-0.7; DoF half-res bokehScale 2-4; subtle
 * vignette; fine grain. Tune per stage, and only spend DoF/N8AO on stages that need it.
 */
import { Bloom, DepthOfField, EffectComposer, N8AO, Noise, SSAO, ToneMapping, Vignette } from '@react-three/postprocessing';
import { ToneMappingMode } from 'postprocessing';
import { useLayoutEffect, type ReactElement, type ReactNode } from 'react';
import { useThree } from '@react-three/fiber';
import { ACESFilmicToneMapping, HalfFloatType, SRGBColorSpace, type TextureDataType } from 'three';

/* ------------------------------------------------------------------ */
/* config                                                              */
/* ------------------------------------------------------------------ */

export type PostQuality = 'final' | 'draft';
export type AoMode = 'n8ao' | 'ssao' | 'off';

export interface BloomConfig {
  intensity: number;
  luminanceThreshold: number;
  luminanceSmoothing: number;
  mipmapBlur: boolean;
  radius: number;
  levels?: number;
}

export interface DofConfig {
  enabled: boolean;
  /** World units from the camera to the focal plane (default 2.4). */
  focusDistance: number;
  /** World-unit half-width of the in-focus band (default 2.2 = deep focus for diagrams). */
  focusRange: number;
  /** Blur radius multiplier; 2-4 is shallow, 0 = crisp. */
  bokehScale: number;
  /** 0.5 = half-res CoC/blur (house budget); 1 = full res. */
  resolutionScale: number;
}

export interface VignetteConfig {
  offset: number;
  darkness: number;
}

export interface N8AoConfig {
  quality: 'performance' | 'low' | 'medium' | 'high' | 'ultra';
  halfRes: boolean;
  aoRadius: number;
  distanceFalloff: number;
  intensity: number;
  aoSamples: number;
  denoiseSamples: number;
  denoiseRadius: number;
  screenSpaceRadius: boolean;
  depthAwareUpsampling: boolean;
}

export interface SsaoConfig {
  samples: number;
  rings: number;
  radius: number;
  intensity: number;
  luminanceInfluence: number;
  resolutionScale: number;
}

export interface PostConfig {
  /** MSAA samples on the composer's HDR buffer. 0 = off (rely on SMAA / resolution); 4 costs more VRAM. */
  multisampling: number;
  frameBufferType: TextureDataType;
  depthBuffer: boolean;
  /** Default AO for this quality. */
  ao: AoMode;
  n8ao: N8AoConfig;
  ssao: SsaoConfig;
  dof: DofConfig;
  bloom: BloomConfig;
  vignette: VignetteConfig;
  /** NoiseEffect opacity; 0 removes the effect. */
  grainOpacity: number;
  /** NoiseEffect premultiply: multiplies scene colour by noise (finer, highlight-weighted). */
  grainPremultiply: boolean;
  toneMappingMode: ToneMappingMode;
}

const FINAL_CONFIG: PostConfig = {
  multisampling: 0,
  frameBufferType: HalfFloatType,
  depthBuffer: true,
  ao: 'n8ao',
  // N8AO (n8ao 1.10.3): world-space radius, half-res + depth-aware upsample keeps RTX 3060 cost low.
  n8ao: {
    quality: 'performance',
    halfRes: true,
    aoRadius: 0.9,
    distanceFalloff: 0.8,
    intensity: 1.8,
    aoSamples: 8,
    denoiseSamples: 2,
    denoiseRadius: 10,
    screenSpaceRadius: false,
    depthAwareUpsampling: true,
  },
  // SSAO fallback: radius is in screen-space-ish units (postprocessing default 20 at 1080p; lower for small props).
  ssao: { samples: 16, rings: 4, radius: 0.12, intensity: 1.2, luminanceInfluence: 0.6, resolutionScale: 0.5 },
  // Per-stage choice: shallow for hero close-ups, deep for bills/maps/diagrams. Values are world units.
  dof: { enabled: true, focusDistance: 2.4, focusRange: 2.2, bokehScale: 2.5, resolutionScale: 0.5 },
  bloom: { intensity: 0.45, luminanceThreshold: 0.8, luminanceSmoothing: 0.2, mipmapBlur: true, radius: 0.55 },
  vignette: { offset: 0.32, darkness: 0.42 },
  grainOpacity: 0.035,
  grainPremultiply: true,
  toneMappingMode: ToneMappingMode.ACES_FILMIC,
};

export const POST_CONFIG: Record<PostQuality, PostConfig> = {
  final: FINAL_CONFIG,
  // Draft: no AO, lighter grain, same tone map/bloom shape so framing and exposure still read.
  draft: {
    ...FINAL_CONFIG,
    ao: 'off',
    n8ao: { ...FINAL_CONFIG.n8ao, quality: 'performance', aoSamples: 4, denoiseSamples: 1 },
    dof: { ...FINAL_CONFIG.dof, resolutionScale: 0.5 },
    bloom: { ...FINAL_CONFIG.bloom, luminanceSmoothing: 0.3 },
    vignette: { ...FINAL_CONFIG.vignette },
    grainOpacity: 0.02,
  },
};

/**
 * Spread onto <ThreeCanvas gl={GL_PROPS}> (or <Canvas gl={GL_PROPS}>). antialias is off because
 * the composer renders to its own HDR target; raise POST_CONFIG.multisampling if you need MSAA.
 */
export const GL_PROPS = {
  antialias: false,
  alpha: false,
  powerPreference: 'high-performance' as const,
  toneMapping: ACESFilmicToneMapping,
  toneMappingExposure: 1.0,
  outputColorSpace: SRGBColorSpace,
} as const;

/* ------------------------------------------------------------------ */
/* component                                                           */
/* ------------------------------------------------------------------ */

export interface PostPipelineProps {
  /** Scene content (meshes, lights, effects). Rendered beside the composer, never inside it. */
  children?: ReactNode;
  quality?: PostQuality;
  /** Override AO: 'n8ao' (default final), 'ssao' (normal pass), or 'off'. */
  ao?: AoMode;
  /** false disables DoF; a partial object merges over the preset; omit for preset defaults. */
  dof?: false | Partial<DofConfig>;
  bloom?: Partial<BloomConfig>;
  vignette?: Partial<VignetteConfig>;
  /** Noise opacity override (0 = no grain). */
  grainOpacity?: number;
  /** Renderer toneMappingExposure fed to ACES. EV +1 = 2.0. Default 1.0. */
  exposure?: number;
  enabled?: boolean;
  /** Optional world-space point for DoF auto-focus; omit to keep manual focusDistance. */
  dofTarget?: [number, number, number];
}

/**
 * PostPipeline = scene `children` + tuned EffectComposer:
 *   [N8AO | SSAO] -> DoF (half-res, optional) -> Bloom (mipmap) -> ToneMapping (ACES) -> Vignette -> Noise
 * All child effects are stable React nodes whose props are plain numbers from POST_CONFIG, so
 * the composer does not rebuild passes per frame. AO/bloom/DoF leaks in Remotion's first frame
 * are handled by the composer itself plus the one-frame-advance note at the top of the file.
 */
export function PostPipeline({
  children,
  quality = 'final',
  ao,
  dof,
  bloom,
  vignette,
  grainOpacity,
  exposure = 1.0,
  enabled = true,
  dofTarget,
}: PostPipelineProps) {
  const cfg = POST_CONFIG[quality];
  const gl = useThree((s) => s.gl);

  // Exposure drives three's tone mapping function inside ToneMappingEffect (and the base renderer).
  useLayoutEffect(() => {
    const prev = gl.toneMappingExposure;
    gl.toneMappingExposure = Math.max(0.05, exposure);
    return () => {
      gl.toneMappingExposure = prev;
    };
  }, [gl, exposure]);

  const aoMode: AoMode = ao ?? cfg.ao;
  const dofCfg: DofConfig | null = dof === false ? null : { ...cfg.dof, ...(dof ?? {}) };
  const dofOn = dofCfg !== null && dofCfg.enabled && dofCfg.bokehScale > 0;
  const bloomCfg: BloomConfig = { ...cfg.bloom, ...(bloom ?? {}) };
  const vigCfg: VignetteConfig = { ...cfg.vignette, ...(vignette ?? {}) };
  const grain = Math.max(0, grainOpacity ?? cfg.grainOpacity);

  // EffectComposer's children type is JSX.Element | JSX.Element[] (no null), so build the
  // active pass list explicitly; keys keep React reconciliation stable across stages.
  const effects: ReactElement[] = [];
  if (aoMode === 'n8ao') {
    effects.push(<N8AO key="n8ao" {...cfg.n8ao} />);
  } else if (aoMode === 'ssao') {
    effects.push(
      <SSAO
        key="ssao"
        samples={cfg.ssao.samples}
        rings={cfg.ssao.rings}
        radius={cfg.ssao.radius}
        intensity={cfg.ssao.intensity}
        luminanceInfluence={cfg.ssao.luminanceInfluence}
        resolutionScale={cfg.ssao.resolutionScale}
      />,
    );
  }
  if (dofOn && dofCfg) {
    effects.push(
      <DepthOfField
        key="dof"
        focusDistance={dofCfg.focusDistance}
        focusRange={dofCfg.focusRange}
        bokehScale={dofCfg.bokehScale}
        resolutionScale={dofCfg.resolutionScale}
        target={dofTarget}
      />,
    );
  }
  effects.push(
    <Bloom
      key="bloom"
      intensity={bloomCfg.intensity}
      luminanceThreshold={bloomCfg.luminanceThreshold}
      luminanceSmoothing={bloomCfg.luminanceSmoothing}
      mipmapBlur={bloomCfg.mipmapBlur}
      radius={bloomCfg.radius}
      levels={bloomCfg.levels}
    />,
    <ToneMapping key="tone" mode={cfg.toneMappingMode} />,
    <Vignette key="vignette" offset={vigCfg.offset} darkness={vigCfg.darkness} />,
  );
  if (grain > 0) effects.push(<Noise key="noise" premultiply={cfg.grainPremultiply} opacity={grain} />);

  return (
    <>
      {children}
      <EffectComposer
        enabled={enabled}
        multisampling={cfg.multisampling}
        frameBufferType={cfg.frameBufferType}
        depthBuffer={cfg.depthBuffer}
        stencilBuffer={false}
        enableNormalPass={aoMode === 'ssao'}
      >
        {effects}
      </EffectComposer>
    </>
  );
}

/**
 * Compile-safe usage shape. In Remotion wrap this in <ThreeCanvas width={1080} height={1920}
 * gl={GL_PROPS}>...</ThreeCanvas>. Not wired into any project.
 */
export function PostPipelineExample() {
  return (
    <PostPipeline
      quality="final"
      ao="n8ao"
      exposure={1.05}
      dof={{ enabled: true, focusDistance: 2.6, focusRange: 1.8, bokehScale: 2.5 }}
    >
      <color attach="background" args={['#0b1526']} />
      <ambientLight intensity={0.25} />
      <directionalLight position={[3, 5, 2]} intensity={2.2} />
      <mesh position={[0, 0.8, 0]} castShadow>
        <boxGeometry args={[0.9, 1.6, 0.9]} />
        <meshStandardMaterial color="#35d6ff" roughness={0.3} metalness={0.4} />
      </mesh>
    </PostPipeline>
  );
}
