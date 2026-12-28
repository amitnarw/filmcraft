/**
 * energyFx.tsx — clean-room, props-driven R3F effect kit for new-film explanatory "energy" beats.
 *
 * All effects are additive, unlit, deterministic functions of the Remotion frame (or an
 * explicit `time` prop in seconds), and dispose their own GPU resources. Use them as
 * in-world overlays, not HUD: attach RippleOverlay to a bill/map/gauge plane, route
 * FlowStreaks along a wire/route curve, park GlowSprites on LEDs/meter hubs, and fire
 * SparkBurst on transformer/arc beats.
 *
 * Usage:
 *   <RippleOverlay size={[1.6, 1.0]} position={[0, 0, 0.012]} pulse={(t - 23.2) / 0.9}
 *                  color="#ff3b30" coreColor="#fff0d0" rings={5} />        // rate shock / auction pulse
 *   <FlowStreaks points={[[0,0,0], [2,0,0.4], [4,0,0]]} count={18} color="#35d6ff" speed={0.45} />
 *   <GlowSprite position={[0.3, 1.2, 0]} size={0.9} color="#ffb340" pulse={0.12} />
 *   <SparkBurst origin={[0, 2.2, 0]} burstAt={10.2} life={0.7} color="#ffd27a" hotColor="#ffffff" />
 *
 * Notes:
 *  - Additive layers need a bloom/tonemap pass to read as light (see postPipeline.tsx); keep
 *    total additive overdraw modest on the RTX 3060 and prefer additive blending over big planes.
 *  - `pulse` (RippleOverlay) is the 0..1 age of one shock; pass a value outside [0, 1] to hide it.
 *    Omit `pulse` to auto-loop at `speed` cycles/second.
 *  - Points sprites are camera-facing; FlowStreaks draws a tail of N points per streak, so
 *    `tail` controls comet length and GPU cost is count * tail.
 */
import { useEffect, useLayoutEffect, useMemo } from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import * as THREE from 'three';
import { clamp, clamp01, lerp, mulberry32, smoothstep } from './frameClock';

export type Vec3Tuple = [number, number, number];

/** Seconds on the Remotion timeline, or an explicit override (useful for tests/stills). */
export function useEffectTime(timeOverride?: number): number {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return timeOverride ?? frame / fps;
}

/* ------------------------------------------------------------------ */
/* shared radial glow texture (white core -> transparent edge)         */
/* ------------------------------------------------------------------ */

function makeRadialTexture(size = 64, falloff = 2.4): THREE.CanvasTexture {
  if (typeof document === 'undefined') throw new Error('energyFx: needs a DOM canvas (Remotion Studio/render).');
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('energyFx: 2D canvas context unavailable');
  const img = ctx.createImageData(size, size);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const dx = ((x + 0.5) / size) * 2 - 1;
      const dy = ((y + 0.5) / size) * 2 - 1;
      const r = Math.min(1, Math.hypot(dx, dy));
      const q = (y * size + x) * 4;
      img.data[q] = 255;
      img.data[q + 1] = 255;
      img.data[q + 2] = 255;
      img.data[q + 3] = Math.round(Math.pow(1 - r, falloff) * 255);
    }
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}

/* ------------------------------------------------------------------ */
/* 1. RippleOverlay — rate-shock / auction-pulse ring shader            */
/* ------------------------------------------------------------------ */

export const RIPPLE_VERTEX = /* glsl */ `
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

export const RIPPLE_FRAGMENT = /* glsl */ `
precision highp float;

uniform float uTime;
uniform float uPulse;   // 0..1 age of the shock front
uniform float uRings;   // trailing contour count (1..7)
uniform float uRadius;  // front radius at uPulse = 1 (UV space, 1 = plane edge)
uniform float uOpacity;
uniform float uSeed;
uniform vec3 uColor;
uniform vec3 uCoreColor;

varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 345.45));
  p += dot(p, p + 34.345);
  return fract(p.x * p.y);
}

float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
    f.y
  );
}

void main() {
  vec2 p = vUv * 2.0 - 1.0;
  float r = length(p);
  float a = atan(p.y, p.x);
  float age = clamp(uPulse, 0.0, 1.0);

  // Organic angular warp so the front reads as a shock, not a perfect target.
  float warp = vnoise(vec2(a * 2.4 + uSeed, r * 5.0 - uTime * 0.35));
  float rr = r + (warp - 0.5) * 0.045;

  float front = mix(0.04, uRadius, age);
  float life = 1.0 - smoothstep(0.72, 1.0, age);

  float rings = 0.0;
  float count = clamp(uRings, 1.0, 7.0);
  for (int i = 0; i < 7; i++) {
    float fi = float(i);
    if (fi >= count) break;
    float centre = front - fi * 0.075;
    float width = 0.016 + 0.006 * fi;
    float ring = smoothstep(width, 0.0, abs(rr - centre));
    float trail = smoothstep(front - 0.55, front, rr); // older rings dissolve inside the front
    rings += ring * trail * (1.0 - fi / (count + 1.0));
  }

  float lead = smoothstep(0.035, 0.0, abs(rr - front));      // bright leading edge
  float core = exp(-rr * rr * 16.0) * (1.0 - smoothstep(0.0, 0.55, age));
  float edge = smoothstep(1.0, 0.78, r);                     // keep the quad border clean

  float alpha = clamp((lead * 1.25 + rings * 0.75 + core * 0.9) * edge * life, 0.0, 1.0) * uOpacity;
  if (alpha < 0.004) discard;

  vec3 col = mix(uColor, uCoreColor, clamp(lead * 0.6 + core, 0.0, 1.0));
  gl_FragColor = vec4(col, alpha);
}
`;

export interface RippleOverlayProps {
  /** Plane size in world units: scalar (square) or [width, height]. Default 2. */
  size?: number | [number, number];
  position?: Vec3Tuple;
  rotation?: Vec3Tuple;
  scale?: number | Vec3Tuple;
  /** Ring colour (e.g. '#ff3b30' rate shock, '#35d6ff' data pulse). Default '#ff3b30'. */
  color?: string;
  /** Hot leading-edge / core colour. Default '#fff0d0'. */
  coreColor?: string;
  /** 0..1 progress of a single shock. Negative or > 1 hides the overlay. Omit to auto-loop. */
  pulse?: number;
  /** Auto-loop cycles per second when `pulse` is omitted. Default 1.2. */
  speed?: number;
  /** Trailing rings (clamped 1..7). Default 5. */
  rings?: number;
  /** Max front radius in UV space at pulse = 1 (1.0 = plane edge). Default 1.05. */
  radius?: number;
  opacity?: number;
  seed?: number;
  time?: number;
  renderOrder?: number;
  depthTest?: boolean;
}

/**
 * Additive ripple overlay mesh. For a one-off "rate shock" attach it just above the bill /
 * map / gauge surface and drive `pulse = (t - shockTime) / shockDuration` (e.g. 0.7-1.0 s).
 */
export function RippleOverlay({
  size = 2,
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  scale = 1,
  color = '#ff3b30',
  coreColor = '#fff0d0',
  pulse,
  speed = 1.2,
  rings = 5,
  radius = 1.05,
  opacity = 0.95,
  seed = 1,
  time,
  renderOrder = 5,
  depthTest = false,
}: RippleOverlayProps) {
  const t = useEffectTime(time);
  const [pw, ph] = typeof size === 'number' ? [size, size] : size;
  const geometry = useMemo(() => new THREE.PlaneGeometry(pw, ph), [pw, ph]);
  const material = useMemo(
    () =>
      new THREE.ShaderMaterial({
        uniforms: {
          uTime: { value: 0 },
          uPulse: { value: 0 },
          uRings: { value: 5 },
          uRadius: { value: 1.05 },
          uOpacity: { value: 1 },
          uSeed: { value: 1 },
          uColor: { value: new THREE.Color(color) },
          uCoreColor: { value: new THREE.Color(coreColor) },
        },
        vertexShader: RIPPLE_VERTEX,
        fragmentShader: RIPPLE_FRAGMENT,
        transparent: true,
        depthWrite: false,
        depthTest,
        blending: THREE.AdditiveBlending,
        toneMapped: false,
        side: THREE.DoubleSide,
      }),
    // eslint-disable-next-line react-hooks/exhaustive-deps -- material is created once; props sync in the layout effect
    [],
  );

  useEffect(
    () => () => {
      geometry.dispose();
      material.dispose();
    },
    [geometry, material],
  );

  // Auto-loop phase when no manual pulse is supplied; manual pulses outside [0, 1] hide the mesh.
  const pulseValue = pulse ?? (t * speed) % 1;
  const hidden = opacity <= 0 || pulseValue < 0 || pulseValue > 1 || !Number.isFinite(pulseValue);

  useLayoutEffect(() => {
    const u = material.uniforms;
    u.uTime.value = t;
    u.uPulse.value = clamp01(pulseValue);
    u.uRings.value = clamp(rings, 1, 7);
    u.uRadius.value = radius;
    u.uOpacity.value = clamp01(opacity);
    u.uSeed.value = seed % 977;
    (u.uColor.value as THREE.Color).set(color);
    (u.uCoreColor.value as THREE.Color).set(coreColor);
    material.depthTest = depthTest;
  }, [material, t, pulseValue, rings, radius, opacity, seed, color, coreColor, depthTest]);

  if (hidden) return null;
  return (
    <mesh
      geometry={geometry}
      material={material}
      position={position}
      rotation={rotation}
      scale={scale}
      renderOrder={renderOrder}
      frustumCulled={false}
    />
  );
}

/* ------------------------------------------------------------------ */
/* 2. FlowStreaks — seeded comet trails along a 3D path                 */
/* ------------------------------------------------------------------ */

export interface FlowStreaksProps {
  /** Path waypoints in world space (ignored when `curve` is given). Needs >= 2 points. */
  points?: ReadonlyArray<readonly [number, number, number]>;
  /** Optional pre-built curve (e.g. a TubeGeometry path). Takes precedence over `points`. */
  curve?: THREE.Curve<THREE.Vector3>;
  /** Number of streaks. Default 14. */
  count?: number;
  /** Samples per streak (tail resolution; cost = count * tail). Default 5. */
  tail?: number;
  /** Fraction of the path spanned by one tail. Default 0.035. */
  tailLength?: number;
  /** Laps per second (path lengths/second). Default 0.35. */
  speed?: number;
  /** Per-streak speed variation 0..1. Default 0.35. */
  speedVariance?: number;
  seed?: number;
  /** Point sprite diameter in world units. Default 0.1. */
  size?: number;
  color?: string;
  hotColor?: string;
  opacity?: number;
  /** Lateral scatter amplitude in world units. Default 0.015. */
  jitter?: number;
  /** Wrap at the path ends (closed loop). Default false. */
  loop?: boolean;
  /** Fade streaks in/out near both ends of an open path. Default true. */
  fadeEnds?: boolean;
  time?: number;
  renderOrder?: number;
  depthTest?: boolean;
}

/**
 * Flowing energy streaks along a wire / route / cable curve. Deterministic: each streak has a
 * seeded phase, speed and lateral offset; position is a pure function of `t` and arc length.
 */
export function FlowStreaks({
  points,
  curve,
  count = 14,
  tail = 5,
  tailLength = 0.035,
  speed = 0.35,
  speedVariance = 0.35,
  seed = 7,
  size = 0.1,
  color = '#35d6ff',
  hotColor = '#eaffff',
  opacity = 1,
  jitter = 0.015,
  loop = false,
  fadeEnds = true,
  time,
  renderOrder = 4,
  depthTest = true,
}: FlowStreaksProps) {
  const t = useEffectTime(time);
  const n = Math.max(1, Math.round(count));
  const m = Math.max(1, Math.round(tail));
  // Value-based dependency so inline point literals do not rebuild GPU buffers every frame.
  const pointsKey = points ? points.map((p) => `${p[0]},${p[1]},${p[2]}`).join(';') : '';

  const built = useMemo(() => {
    const c =
      curve ??
      (points && points.length >= 2
        ? new THREE.CatmullRomCurve3(
            points.map((p) => new THREE.Vector3(p[0], p[1], p[2])),
            loop,
            'centripetal',
          )
        : null);
    if (!c) return null;

    // Per-streak constants from one seeded PRNG.
    const rng = mulberry32(seed >>> 0);
    const phase = new Float32Array(n);
    const rate = new Float32Array(n);
    const lateral = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      phase[i] = rng();
      rate[i] = 1 + (rng() * 2 - 1) * speedVariance;
      // Random direction on the unit sphere for lateral scatter.
      const z = rng() * 2 - 1;
      const a = rng() * Math.PI * 2;
      const r = Math.sqrt(Math.max(0, 1 - z * z));
      lateral[i * 3] = Math.cos(a) * r * jitter;
      lateral[i * 3 + 1] = z * jitter;
      lateral[i * 3 + 2] = Math.sin(a) * r * jitter;
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * m * 3), 3));
    geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * m * 3), 3));
    const tex = makeRadialTexture(64, 2.6);
    const mat = new THREE.PointsMaterial({
      map: tex,
      size,
      sizeAttenuation: true,
      vertexColors: true,
      transparent: true,
      opacity: clamp01(opacity),
      depthWrite: false,
      depthTest: true,
      blending: THREE.AdditiveBlending,
      toneMapped: false,
    });
    return { curve: c, phase, rate, lateral, geo, tex, mat };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- pointsKey tracks point values; live props are synced in the layout effect
  }, [curve, pointsKey, loop, n, m, seed, size, jitter, speedVariance]);

  useEffect(
    () => () => {
      if (!built) return;
      built.geo.dispose();
      built.mat.dispose();
      built.tex.dispose();
    },
    [built],
  );

  useLayoutEffect(() => {
    if (!built) return;
    const { curve: c, phase, rate, lateral, geo } = built;
    const pos = geo.getAttribute('position') as THREE.BufferAttribute;
    const col = geo.getAttribute('color') as THREE.BufferAttribute;
    const pArr = pos.array as Float32Array;
    const cArr = col.array as Float32Array;
    const base = new THREE.Color(color);
    const hot = new THREE.Color(hotColor);
    const tmp = new THREE.Vector3();

    for (let i = 0; i < n; i++) {
      const headU = (((phase[i] + t * speed * rate[i]) % 1) + 1) % 1;
      const lx = lateral[i * 3];
      const ly = lateral[i * 3 + 1];
      const lz = lateral[i * 3 + 2];
      for (let j = 0; j < m; j++) {
        // Tail sample j trails the head by j * tailLength (wrapped when looping).
        const rear = j * tailLength;
        let u = headU - rear;
        if (loop) u = ((u % 1) + 1) % 1;
        let w = 1;
        if (!loop) {
          if (u < 0 || u > 1) w = 0;
          else if (fadeEnds) w = smoothstep(0, 0.08, u) * (1 - smoothstep(0.92, 1, u));
        }
        c.getPointAt(clamp01(u), tmp);
        const k = (i * m + j) * 3;
        pArr[k] = tmp.x + lx;
        pArr[k + 1] = tmp.y + ly;
        pArr[k + 2] = tmp.z + lz;

        // Head is hot and bright; tail cools toward `color` and fades to black (invisible additively).
        const tailW = Math.pow(1 - j / m, 1.6);
        const bright = tailW * w * clamp01(opacity);
        const mixHot = tailW * tailW * 0.65;
        cArr[k] = lerp(base.r, hot.r, mixHot) * bright;
        cArr[k + 1] = lerp(base.g, hot.g, mixHot) * bright;
        cArr[k + 2] = lerp(base.b, hot.b, mixHot) * bright;
      }
    }
    pos.needsUpdate = true;
    col.needsUpdate = true;
    built.mat.opacity = clamp01(opacity);
    built.mat.depthTest = depthTest;
    built.mat.size = size;
  }, [built, t, n, m, speed, tailLength, loop, fadeEnds, opacity, color, hotColor, depthTest, size]);

  if (!built) return null;
  return <points geometry={built.geo} material={built.mat} renderOrder={renderOrder} frustumCulled={false} />;
}

/* ------------------------------------------------------------------ */
/* 3. GlowSprite — additive radial glow billboard                      */
/* ------------------------------------------------------------------ */

export interface GlowSpriteProps {
  position?: Vec3Tuple;
  /** World-space glow diameter (sprite scale). Default 1. */
  size?: number;
  color?: string;
  /** 0..1 additive intensity. Default 1. */
  intensity?: number;
  time?: number;
  /** Deterministic breathing amplitude (fraction of size). 0 = steady. Default 0. */
  pulse?: number;
  /** Breathing frequency in Hz. Default 1.6. */
  pulseHz?: number;
  /** Phase offset in radians so nearby glows do not pulse together. Default 0. */
  phase?: number;
  /** Radial falloff exponent: 2 = soft halo, 4 = tight hot core. Default 2.4. */
  falloff?: number;
  depthTest?: boolean;
  renderOrder?: number;
}

/** Additive glow billboard for LEDs, meter hubs, lamp filaments, portal/portal-like blooms. */
export function GlowSprite({
  position = [0, 0, 0],
  size = 1,
  color = '#ffb340',
  intensity = 1,
  time,
  pulse = 0,
  pulseHz = 1.6,
  phase = 0,
  falloff = 2.4,
  depthTest = true,
  renderOrder = 3,
}: GlowSpriteProps) {
  const t = useEffectTime(time);
  const texture = useMemo(() => makeRadialTexture(96, clamp(falloff, 0.6, 6)), [falloff]);
  const material = useMemo(
    () =>
      new THREE.SpriteMaterial({
        map: texture,
        transparent: true,
        depthWrite: false,
        depthTest,
        blending: THREE.AdditiveBlending,
        toneMapped: false,
      }),
    [texture], // material is rebuilt only when the falloff texture changes; live props sync below
  );
  const sprite = useMemo(() => new THREE.Sprite(material), [material]);

  useEffect(
    () => () => {
      material.dispose();
      texture.dispose();
    },
    [texture, material],
  );

  useLayoutEffect(() => {
    material.opacity = clamp01(intensity);
    material.color.set(color);
    material.depthTest = depthTest;
    const breathe = 1 + pulse * Math.sin(t * pulseHz * Math.PI * 2 + phase);
    const s = Math.max(0, size * breathe);
    sprite.position.set(position[0], position[1], position[2]);
    sprite.scale.set(s, s, 1);
    sprite.renderOrder = renderOrder;
    sprite.visible = intensity > 0 && s > 0;
  }, [sprite, material, t, position, size, color, intensity, pulse, pulseHz, phase, depthTest, renderOrder]);

  return <primitive object={sprite} />;
}

/* ------------------------------------------------------------------ */
/* 4. SparkBurst — seeded ballistic sparks (transformer arcs, impacts)  */
/* ------------------------------------------------------------------ */

export interface SparkBurstProps {
  origin?: Vec3Tuple;
  /** Trigger time in seconds (same clock as `time`). Default 0. */
  burstAt?: number;
  /** Maximum particle life in seconds. Default 0.8. */
  life?: number;
  count?: number;
  seed?: number;
  /** Initial speed range [min, max] in world units/s. Default [2.2, 6.5]. */
  speed?: [number, number];
  /** Downward acceleration in world units/s^2. Default 5.5. */
  gravity?: number;
  /** Emission axis. Default [0, 1, 0]. */
  direction?: Vec3Tuple;
  /** 0 = narrow jet, 1 = full sphere. Default 0.55. */
  spread?: number;
  /** Point sprite diameter in world units. Default 0.085. */
  size?: number;
  color?: string;
  hotColor?: string;
  intensity?: number;
  time?: number;
  renderOrder?: number;
  depthTest?: boolean;
}

/**
 * Deterministic spark burst: each particle has seeded velocity, life fraction and drag-free
 * ballistic motion p(t) = origin + v*age + 0.5*g*age^2 (always downward). Before `burstAt`
 * and after every particle's life the colours are zeroed, so the points are invisible.
 */
export function SparkBurst({
  origin = [0, 0, 0],
  burstAt = 0,
  life = 0.8,
  count = 48,
  seed = 11,
  speed = [2.2, 6.5],
  gravity = 5.5,
  direction = [0, 1, 0],
  spread = 0.55,
  size = 0.085,
  color = '#ffd27a',
  hotColor = '#ffffff',
  intensity = 1,
  time,
  renderOrder = 6,
  depthTest = true,
}: SparkBurstProps) {
  const t = useEffectTime(time);
  const n = Math.max(1, Math.round(count));

  const built = useMemo(() => {
    const rng = mulberry32(seed >>> 0);
    const axis = new THREE.Vector3(direction[0], direction[1], direction[2]);
    if (axis.lengthSq() < 1e-8) axis.set(0, 1, 0);
    axis.normalize();
    // Orthonormal basis around the emission axis.
    const helper = Math.abs(axis.y) < 0.95 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0);
    const t1 = new THREE.Vector3().crossVectors(axis, helper).normalize();
    const t2 = new THREE.Vector3().crossVectors(axis, t1).normalize();

    const vel = new Float32Array(n * 3);
    const lifeFac = new Float32Array(n);
    const cone = clamp01(spread);
    const minS = Math.min(speed[0], speed[1]);
    const maxS = Math.max(speed[0], speed[1]);
    for (let i = 0; i < n; i++) {
      const cosMax = Math.cos(Math.PI * cone); // cone = 1 -> cosMax = -1 (full sphere)
      const cosTheta = 1 - rng() * (1 - cosMax);
      const sinTheta = Math.sqrt(Math.max(0, 1 - cosTheta * cosTheta));
      const phi = rng() * Math.PI * 2;
      const mag = lerp(minS, maxS, Math.pow(rng(), 0.8));
      const k = i * 3;
      vel[k] = (axis.x * cosTheta + (t1.x * Math.cos(phi) + t2.x * Math.sin(phi)) * sinTheta) * mag;
      vel[k + 1] = (axis.y * cosTheta + (t1.y * Math.cos(phi) + t2.y * Math.sin(phi)) * sinTheta) * mag;
      vel[k + 2] = (axis.z * cosTheta + (t1.z * Math.cos(phi) + t2.z * Math.sin(phi)) * sinTheta) * mag;
      lifeFac[i] = 0.55 + 0.45 * rng();
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    const tex = makeRadialTexture(64, 2.2);
    const mat = new THREE.PointsMaterial({
      map: tex,
      size,
      sizeAttenuation: true,
      vertexColors: true,
      transparent: true,
      opacity: clamp01(intensity),
      depthWrite: false,
      depthTest,
      blending: THREE.AdditiveBlending,
      toneMapped: false,
    });
    return { vel, lifeFac, geo, tex, mat };
    // `direction` and `speed` are compared by value below; arrays are treated as immutable props.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [n, seed, life, gravity, spread, size, intensity, depthTest, direction[0], direction[1], direction[2], speed[0], speed[1]]);

  useEffect(
    () => () => {
      built.geo.dispose();
      built.mat.dispose();
      built.tex.dispose();
    },
    [built],
  );

  useLayoutEffect(() => {
    const { vel, lifeFac, geo } = built;
    const pos = geo.getAttribute('position') as THREE.BufferAttribute;
    const col = geo.getAttribute('color') as THREE.BufferAttribute;
    const pArr = pos.array as Float32Array;
    const cArr = col.array as Float32Array;
    const base = new THREE.Color(color);
    const hot = new THREE.Color(hotColor);
    const age = t - burstAt;
    const [ox, oy, oz] = origin;
    const gain = clamp01(intensity);

    for (let i = 0; i < n; i++) {
      const k = i * 3;
      const pl = Math.max(1e-4, life * lifeFac[i]);
      let fade = 0;
      let heat = 0;
      if (age >= 0 && age <= pl) {
        const remain = 1 - age / pl;
        fade = Math.pow(remain, 1.35) * gain;
        heat = remain * remain; // hot white at birth, cooling to `color`
      }
      pArr[k] = ox + vel[k] * age;
      pArr[k + 1] = oy + vel[k + 1] * age - 0.5 * gravity * age * age;
      pArr[k + 2] = oz + vel[k + 2] * age;
      cArr[k] = lerp(base.r, hot.r, heat) * fade;
      cArr[k + 1] = lerp(base.g, hot.g, heat) * fade;
      cArr[k + 2] = lerp(base.b, hot.b, heat) * fade;
    }
    pos.needsUpdate = true;
    col.needsUpdate = true;
    built.mat.opacity = gain;
  }, [built, t, burstAt, origin, life, gravity, color, hotColor, intensity, n]);

  return <points geometry={built.geo} material={built.mat} renderOrder={renderOrder} frustumCulled={false} />;
}
