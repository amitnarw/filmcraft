/**
 * Interior.tsx — washer tub / drum / garments / suspension (Film 001).
 *
 * Pure from `MachineState`: every transform and opacity below is a function of
 * the state props only; all randomness is seeded (mulberry32) inside useMemo
 * builders, never Math.random, so out-of-order Remotion renders are stable.
 *
 * Local washer coords (integrator places this inside the cabinet group):
 * origin = floor centre of cabinet footprint, door centre (0,0.52,0),
 * drum/tub axis along Z, drum centre C = (0,0.52,-0.30).
 * TubGroup carries state.tubOffset; suspension lives outside it and stretches
 * between cabinet-fixed points and the offset tub points.
 * No castShadow inside (perf); the integrator's lights/shadows stay outside.
 */
import { useMemo } from 'react';
import '@react-three/fiber';
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { clamp01, mulberry32 } from '../three/frameClock';
import {
  brushedMetalTexture,
  concreteAsphaltTexture,
  makePbrSet,
} from '../three/proceduralTextures';
import type { MachineState, Vec3 } from './types';

/* ------------------------------------------------------------------ */
/* constants (washer-local metres)                                     */
/* ------------------------------------------------------------------ */

const DRUM_CENTRE: Vec3 = [0, 0.52, -0.3];
const GHOST_X = [-0.045, 0, 0.045] as const;

/** Shirt/sweatshirt colours by garment index (4,5,6,7), wet-darkened. */
const TOP_COLOURS = ['#a7b39c', '#cfc09c', '#8a6a4e', '#c3c9ce'] as const;

/** Towel colours (indices 2,3), wet-darkened. */
const TOWEL_COLOURS = ['#ddd2b8', '#7e9cb8'] as const;

/* ------------------------------------------------------------------ */
/* seeded geometry / texture builders (useMemo only)                   */
/* ------------------------------------------------------------------ */

/** 256px perforation alphaMap: black dots on white, straight grid so it tiles. */
function makePerforationAlphaMap(): THREE.CanvasTexture {
  const size = 256;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Interior: 2D canvas context unavailable');
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, size, size);
  ctx.fillStyle = '#000000';
  const cols = 24;
  const step = size / cols;
  for (let r = 0; r < cols; r++) {
    for (let c = 0; c < cols; c++) {
      ctx.beginPath();
      ctx.arc((c + 0.5) * step, (r + 0.5) * step, step * 0.22, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(14, 4);
  tex.anisotropy = 8;
  return tex;
}

/* ---- cloth textures: grayscale canvas maps, multiplied by material colour
        and reused as bumpMap. One builder call per material use so repeat
        can differ; all seeded (mulberry32), never Math.random. ---- */

function makeCanvas(size = 256): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Interior: 2D canvas context unavailable');
  return [canvas, ctx];
}

function toClothTexture(canvas: HTMLCanvasElement, repeat: [number, number]): THREE.CanvasTexture {
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeat[0], repeat[1]);
  tex.anisotropy = 8;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/** Plain-weave cotton: alternating warp/weft 2px stripes + speckle over #d9d9d9. */
function makeWeaveTexture(seed = 41, repeat: [number, number] = [6, 4]): THREE.CanvasTexture {
  const rng = mulberry32(seed);
  const size = 256;
  const [canvas, ctx] = makeCanvas(size);
  ctx.fillStyle = '#d9d9d9';
  ctx.fillRect(0, 0, size, size);
  const cell = 4;
  const cells = size / cell;
  for (let r = 0; r < cells; r++) {
    for (let c = 0; c < cells; c++) {
      const over = (c + r) % 2 === 0;
      ctx.fillStyle = over
        ? `rgba(255,255,255,${0.16 + rng() * 0.1})`
        : `rgba(70,70,70,${0.14 + rng() * 0.1})`;
      ctx.fillRect(c * cell, r * cell, cell, cell);
    }
  }
  // Warp (vertical) and weft (horizontal) 2px striping on top of the checker.
  for (let x = 0; x < size; x += cell) {
    ctx.fillStyle = 'rgba(255,255,255,0.10)';
    ctx.fillRect(x, 0, 2, size);
    ctx.fillStyle = 'rgba(70,70,70,0.08)';
    ctx.fillRect(x + 2, 0, 2, size);
  }
  for (let y = 0; y < size; y += cell) {
    ctx.fillStyle = 'rgba(70,70,70,0.08)';
    ctx.fillRect(0, y, size, 2);
    ctx.fillStyle = 'rgba(255,255,255,0.07)';
    ctx.fillRect(0, y + 2, size, 2);
  }
  for (let i = 0; i < 2200; i++) {
    const g = 120 + Math.floor(rng() * 120);
    ctx.fillStyle = `rgba(${g},${g},${g},0.25)`;
    ctx.fillRect(rng() * size, rng() * size, 1.3, 1.3);
  }
  return toClothTexture(canvas, repeat);
}

/** Terry towelling: thousands of tiny loop arcs, lighter/darker seeded. */
function makeTerryTexture(seed = 53, repeat: [number, number] = [4, 3]): THREE.CanvasTexture {
  const rng = mulberry32(seed);
  const size = 256;
  const [canvas, ctx] = makeCanvas(size);
  ctx.fillStyle = '#cfcfcf';
  ctx.fillRect(0, 0, size, size);
  ctx.lineWidth = 1;
  for (let i = 0; i < 3800; i++) {
    const x = rng() * size;
    const y = rng() * size;
    const r = 1 + rng() * 2.6;
    const start = rng() * Math.PI * 2;
    ctx.strokeStyle = rng() > 0.5 ? 'rgba(245,245,245,0.55)' : 'rgba(130,130,130,0.5)';
    ctx.beginPath();
    ctx.arc(x, y, r, start, start + 2 + rng() * 3);
    ctx.stroke();
  }
  for (let i = 0; i < 800; i++) {
    const g = 140 + Math.floor(rng() * 100);
    ctx.fillStyle = `rgba(${g},${g},${g},0.3)`;
    ctx.fillRect(rng() * size, rng() * size, 1.4, 1.4);
  }
  return toClothTexture(canvas, repeat);
}

/** Denim: diagonal twill lines (context rotated 45 deg) + horizontal slub streaks. */
function makeDenimTexture(seed = 67, repeat: [number, number] = [3, 3]): THREE.CanvasTexture {
  const rng = mulberry32(seed);
  const size = 256;
  const [canvas, ctx] = makeCanvas(size);
  ctx.fillStyle = '#8a8a8a';
  ctx.fillRect(0, 0, size, size);
  ctx.save();
  ctx.translate(size / 2, size / 2);
  ctx.rotate(Math.PI / 4);
  let k = 0;
  for (let x = -size; x < size; x += 4, k++) {
    ctx.fillStyle = k % 2 === 0 ? 'rgba(235,235,235,0.20)' : 'rgba(50,50,50,0.20)';
    ctx.fillRect(x, -size, 2, size * 2);
  }
  ctx.restore();
  ctx.lineWidth = 1.4;
  for (let i = 0; i < 90; i++) {
    const y = rng() * size;
    const x = rng() * size;
    const len = 20 + rng() * 90;
    ctx.strokeStyle = rng() > 0.5 ? 'rgba(230,230,230,0.35)' : 'rgba(60,60,60,0.35)';
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + len, y);
    ctx.stroke();
  }
  for (let i = 0; i < 1200; i++) {
    const g = 100 + Math.floor(rng() * 120);
    ctx.fillStyle = `rgba(${g},${g},${g},0.3)`;
    ctx.fillRect(rng() * size, rng() * size, 1.3, 1.3);
  }
  return toClothTexture(canvas, repeat);
}

/** Quilted blanket: puffy radial gradient per cell + dark diamond grid lines. */
function makeQuiltTexture(seed = 79, repeat: [number, number] = [3, 2]): THREE.CanvasTexture {
  const rng = mulberry32(seed);
  const size = 256;
  const [canvas, ctx] = makeCanvas(size);
  ctx.fillStyle = '#b0b0b0';
  ctx.fillRect(0, 0, size, size);
  const cell = 32;
  for (let r = 0; r < size / cell; r++) {
    for (let c = 0; c < size / cell; c++) {
      const cx = c * cell + cell / 2;
      const cy = r * cell + cell / 2;
      const grad = ctx.createRadialGradient(cx, cy, 2, cx, cy, cell * 0.72);
      grad.addColorStop(0, 'rgba(240,240,240,0.95)');
      grad.addColorStop(0.55, 'rgba(200,200,200,0.9)');
      grad.addColorStop(1, 'rgba(120,120,120,0.95)');
      ctx.fillStyle = grad;
      ctx.fillRect(c * cell, r * cell, cell, cell);
    }
  }
  ctx.strokeStyle = 'rgba(60,60,60,0.75)';
  ctx.lineWidth = 2;
  for (let d = -size; d <= size * 2; d += cell) {
    ctx.beginPath();
    ctx.moveTo(d, 0);
    ctx.lineTo(d + size, size);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(d + size, 0);
    ctx.lineTo(d, size);
    ctx.stroke();
  }
  for (let i = 0; i < 700; i++) {
    const g = 130 + Math.floor(rng() * 90);
    ctx.fillStyle = `rgba(${g},${g},${g},0.2)`;
    ctx.fillRect(rng() * size, rng() * size, 1.5, 1.5);
  }
  return toClothTexture(canvas, repeat);
}

/* ---- cloth geometries: smooth normals, vertex colours for fold AO.
        Displacement is a pure function of each vertex position (+ seeded
        phases), so coincident vertices move together and faces never tear. ---- */

/**
 * Folded cloth slab (blanket/towels/jeans waistband): rounded box whose top
 * is pushed by seeded trig folds along x; vertex shade follows the fold.
 */
function makeFoldedSlabGeo(
  w: number,
  d: number,
  t: number,
  seed: number,
  foldFreq: number = 9 / Math.max(w, 0.001),
): THREE.BufferGeometry {
  const geo = new RoundedBoxGeometry(w, t, d, 3, Math.min(0.02, t * 0.45));
  const rng = mulberry32(seed);
  const p1 = rng() * Math.PI * 2;
  const p2 = rng() * Math.PI * 2;
  const p3 = rng() * Math.PI * 2;
  const amp = Math.min(0.007, t * 0.16);
  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const fold =
      Math.sin(x * foldFreq + p1) * 0.55 +
      Math.sin((x * 0.7 + z * 1.35) * foldFreq * 0.9 + p2) * 0.3 +
      Math.sin(z * foldFreq * 1.6 + p3) * 0.15;
    const topness = clamp01(y / t + 0.5);
    pos.setY(i, y + fold * amp * (0.25 + 0.75 * topness));
    const shade = (0.76 + 0.26 * (fold * 0.5 + 0.5)) * (0.84 + 0.16 * topness);
    colors[i * 3] = shade;
    colors[i * 3 + 1] = shade;
    colors[i * 3 + 2] = shade;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  return geo;
}

/**
 * Soft cloth sheet (shirts): plane displaced by fold waves + edge curl,
 * right half folded back ~140 deg around the vertical centre line.
 */
function makeClothSheetGeo(w: number, h: number, seed: number): THREE.BufferGeometry {
  const geo = new THREE.PlaneGeometry(w, h, 18, 14);
  const rng = mulberry32(seed);
  const p1 = rng() * Math.PI * 2;
  const p2 = rng() * Math.PI * 2;
  const p3 = rng() * Math.PI * 2;
  const fx = (Math.PI * 2 * 2.2) / w;
  const fy = (Math.PI * 2 * 1.8) / h;
  const foldAngle = 2.4;
  const cosA = Math.cos(foldAngle);
  const sinA = Math.sin(foldAngle);
  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const wave =
      Math.sin(x * fx + p1) * 0.55 +
      Math.sin(y * fy + p2) * 0.3 +
      Math.sin((x + y) * fx * 0.6 + p3) * 0.15;
    const edge = Math.pow(Math.max(Math.abs(x) / (w / 2), Math.abs(y) / (h / 2)), 3);
    let z = wave * 0.016 + edge * 0.012;
    let xOut = x;
    if (x > 0) {
      xOut = x * cosA + z * sinA;
      z = -x * sinA + z * cosA;
    }
    pos.setXYZ(i, xOut, y, z);
    let shade = 0.76 + 0.26 * (wave * 0.5 + 0.5);
    if (x > 0) shade *= 0.9; // folded-under flap sits in its own shadow
    colors[i * 3] = shade;
    colors[i * 3 + 1] = shade;
    colors[i * 3 + 2] = shade;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  return geo;
}

/** Bent sleeve tube: cylinder curved along its length, faint wrinkle rings. */
function makeSleeveGeo(len: number, r: number, seed: number): THREE.BufferGeometry {
  const geo = new THREE.CylinderGeometry(r * 0.85, r, len, 14, 8);
  const rng = mulberry32(seed);
  const phase = rng() * Math.PI * 2;
  const phase2 = rng() * Math.PI * 2;
  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const u = y / len + 0.5;
    const bend = Math.sin(u * 1.35 + phase) * len * 0.14;
    const wrinkle = 1 + 0.07 * Math.sin(u * 16 + phase2);
    pos.setXYZ(i, x * wrinkle + bend, y, z * wrinkle);
    const shade = 0.84 + 0.16 * (0.5 + 0.5 * Math.sin(u * 9 + phase));
    colors[i * 3] = shade;
    colors[i * 3 + 1] = shade;
    colors[i * 3 + 2] = shade;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  return geo;
}

/**
 * Crumpled garment mass (unit sphere): low-freq bulges + ridged crease grooves
 * (abs-sin) so the silhouette breaks like bunched cloth, not a potato.
 * Vertex shade darkens in the creases (fold AO). Direction-only displacement.
 */
function makeGarmentMassGeo(seed: number): THREE.SphereGeometry {
  const geo = new THREE.SphereGeometry(1, 26, 18);
  const rng = mulberry32(seed);
  const p1 = rng() * Math.PI * 2;
  const p2 = rng() * Math.PI * 2;
  const p3 = rng() * Math.PI * 2;
  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const len = Math.hypot(x, y, z) || 1;
    const dx = x / len;
    const dy = y / len;
    const dz = z / len;
    const bulge =
      Math.sin(dx * 5 + p1) * 0.5 + Math.sin(dy * 6 + p2) * 0.3 + Math.sin((dx + dz * 0.7) * 8 + p3) * 0.25;
    const crease = Math.pow(Math.abs(Math.sin((dx * 2.5 + dy * 1.8 + dz * 1.2) * 3.1 + p1)), 2);
    const f = 1 + 0.13 * bulge - 0.11 * crease;
    pos.setXYZ(i, x * f, y * f, z * f);
    const shade = Math.min(1.05, Math.max(0.5, 0.66 + (f - 0.82) * 1.6));
    colors[i * 3] = shade;
    colors[i * 3 + 1] = shade;
    colors[i * 3 + 2] = shade;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  return geo;
}

/** Wet-cotton fabric material: colour x cloth map, sheen for the soft rim. */
function lightenedColor(hex: string, amount: number): THREE.Color {
  return new THREE.Color(hex).lerp(new THREE.Color('#ffffff'), amount);
}

interface FabricMaterialOptions {
  color: string;
  texture: THREE.Texture;
  bumpScale?: number;
  sheen?: number;
  sheenColor?: THREE.Color | string;
  vertexColors?: boolean;
  doubleSide?: boolean;
}

function makeFabricMaterial(options: FabricMaterialOptions): THREE.MeshPhysicalMaterial {
  return new THREE.MeshPhysicalMaterial({
    color: options.color,
    map: options.texture,
    bumpMap: options.texture,
    bumpScale: options.bumpScale ?? 0.04,
    roughness: 0.52,
    metalness: 0,
    sheen: options.sheen ?? 0.55,
    sheenColor: options.sheenColor ?? lightenedColor(options.color, 0.55),
    sheenRoughness: 0.85,
    vertexColors: options.vertexColors ?? false,
    side: options.doubleSide ? THREE.DoubleSide : THREE.FrontSide,
  });
}

/** 140 droplets in a disc of radius < 0.25 (local XY, z = 0). */
function makeDropletGeometry(): THREE.BufferGeometry {
  const rng = mulberry32(31);
  const count = 140;
  const arr = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const ang = rng() * Math.PI * 2;
    const rad = Math.sqrt(rng()) * 0.25;
    arr[i * 3] = Math.cos(ang) * rad;
    arr[i * 3 + 1] = Math.sin(ang) * rad;
    arr[i * 3 + 2] = 0;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(arr, 3));
  return geo;
}

/* ------------------------------------------------------------------ */
/* suspension link helpers (cabinet-fixed <-> moving tub)              */
/* ------------------------------------------------------------------ */

const UP = new THREE.Vector3(0, 1, 0);

interface LinkPose {
  mid: Vec3;
  rotation: Vec3;
  len: number;
}

/** Midpoint + orientation (local +Y along from->to) + length. Plain math, per render. */
function linkPose(from: Vec3, to: Vec3): LinkPose {
  const a = new THREE.Vector3(from[0], from[1], from[2]);
  const b = new THREE.Vector3(to[0], to[1], to[2]);
  const dir = b.clone().sub(a);
  const len = dir.length() || 1e-6;
  const mid = a.clone().add(b).multiplyScalar(0.5);
  const quat = new THREE.Quaternion().setFromUnitVectors(UP, dir.normalize());
  const e = new THREE.Euler().setFromQuaternion(quat);
  return { mid: [mid.x, mid.y, mid.z], rotation: [e.x, e.y, e.z], len };
}

/** Top suspension coil spring: 5 stacked rings + centre rod, stretched to fit. */
function SpringCoil({ from, to }: { from: Vec3; to: Vec3 }) {
  const { mid, rotation, len } = linkPose(from, to);
  const ringFractions = [-0.38, -0.19, 0, 0.19, 0.38] as const;
  return (
    <group position={mid} rotation={rotation}>
      <mesh>
        <cylinderGeometry args={[0.005, 0.005, len, 10]} />
        <meshStandardMaterial color="#565d63" metalness={0.85} roughness={0.45} />
      </mesh>
      {ringFractions.map((f, i) => (
        <mesh key={i} position={[0, f * len, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.027, 0.006, 8, 20]} />
          <meshStandardMaterial color="#8b939a" metalness={0.85} roughness={0.4} />
        </mesh>
      ))}
    </group>
  );
}

/** Lower friction damper: outer barrel (cabinet end) + inner rod (tub end). */
function Damper({ from, to }: { from: Vec3; to: Vec3 }) {
  const { mid, rotation, len } = linkPose(from, to);
  const outerLen = len * 0.55;
  const rodLen = len * 0.48;
  return (
    <group position={mid} rotation={rotation}>
      <mesh position={[0, -len / 2 + outerLen / 2, 0]}>
        <cylinderGeometry args={[0.015, 0.018, outerLen, 16]} />
        <meshStandardMaterial color="#2e3236" metalness={0.6} roughness={0.5} />
      </mesh>
      <mesh position={[0, len / 2 - rodLen / 2, 0]}>
        <cylinderGeometry args={[0.008, 0.008, rodLen, 12]} />
        <meshStandardMaterial color="#b9c0c6" metalness={0.9} roughness={0.3} />
      </mesh>
      <mesh position={[0, -len / 2, 0]}>
        <sphereGeometry args={[0.013, 12, 10]} />
        <meshStandardMaterial color="#2e3236" metalness={0.6} roughness={0.5} />
      </mesh>
      <mesh position={[0, len / 2, 0]}>
        <sphereGeometry args={[0.013, 12, 10]} />
        <meshStandardMaterial color="#2e3236" metalness={0.6} roughness={0.5} />
      </mesh>
    </group>
  );
}

/* ------------------------------------------------------------------ */
/* main component                                                      */
/* ------------------------------------------------------------------ */

export function WasherInterior({ state }: { state: MachineState }) {
  const stainless = useMemo(
    () => makePbrSet(brushedMetalTexture, { size: 512, seed: 505, repeat: [6, 2] }),
    [],
  );
  const concrete = useMemo(
    () => makePbrSet(concreteAsphaltTexture, { size: 512, seed: 303, repeat: [3, 1] }),
    [],
  );
  const perforation = useMemo(makePerforationAlphaMap, []);

  // Garment assets (true sizes; group scale is squash only). Top sheets,
  // sleeves and materials are indexed by garment index (0-3 are placeholders
  // that the per-kind JSX for blanket/jeans/towels never reads).
  const garmentAssets = useMemo(() => {
    const weave = makeWeaveTexture(41, [6, 4]);
    const weaveSweat = makeWeaveTexture(43, [6, 4]);
    const terry = makeTerryTexture(53, [4, 3]);
    const denim = makeDenimTexture(67, [3, 3]);
    const quilt = makeQuiltTexture(79, [3, 2]);

    const blanketGeo = makeGarmentMassGeo(101);
    const jeansWaistGeo = makeGarmentMassGeo(202);
    const jeansLegGeo = makeSleeveGeo(0.17, 0.032, 303);
    const towelGeos = [
      makeFoldedSlabGeo(0.16, 0.12, 0.035, 404, 60),
      makeFoldedSlabGeo(0.16, 0.12, 0.035, 505, 60),
    ];
    const shirtSheetA = makeGarmentMassGeo(606);
    const shirtSheetB = makeGarmentMassGeo(707);
    const sweatSheet = makeGarmentMassGeo(909);
    const shirtSheetC = makeGarmentMassGeo(808);
    const shirtSleeveGeo = makeSleeveGeo(0.09, 0.022, 111);
    const sweatSleeveGeo = makeSleeveGeo(0.1, 0.028, 222);
    const stripeGeo = new THREE.BoxGeometry(0.16, 0.004, 0.025);

    const blanketMat = makeFabricMaterial({
      color: '#5d7189',
      texture: quilt,
      bumpScale: 0.06,
      sheen: 0.4,
      sheenColor: '#9db4cc',
      vertexColors: true,
    });
    const jeansMat = makeFabricMaterial({
      color: '#46587a',
      texture: denim,
      bumpScale: 0.04,
      vertexColors: true,
    });
    const towelMatA = makeFabricMaterial({
      color: TOWEL_COLOURS[0],
      texture: terry,
      bumpScale: 0.06,
      vertexColors: true,
    });
    const towelMatB = makeFabricMaterial({
      color: TOWEL_COLOURS[1],
      texture: terry,
      bumpScale: 0.06,
      vertexColors: true,
    });
    const stripeMatA = makeFabricMaterial({ color: TOWEL_COLOURS[1], texture: terry, bumpScale: 0.06 });
    const stripeMatB = makeFabricMaterial({ color: TOWEL_COLOURS[0], texture: terry, bumpScale: 0.06 });
    const shirtMatA = makeFabricMaterial({
      color: TOP_COLOURS[0],
      texture: weave,
      vertexColors: true,
      doubleSide: true,
      sheenColor: lightenedColor(TOP_COLOURS[0], 0.7),
    });
    const shirtMatB = makeFabricMaterial({
      color: TOP_COLOURS[1],
      texture: weave,
      vertexColors: true,
      doubleSide: true,
      sheenColor: lightenedColor(TOP_COLOURS[1], 0.7),
    });
    const sweatMat = makeFabricMaterial({
      color: TOP_COLOURS[2],
      texture: weaveSweat,
      vertexColors: true,
      doubleSide: true,
      sheenColor: lightenedColor(TOP_COLOURS[2], 0.7),
    });
    const shirtMatC = makeFabricMaterial({
      color: TOP_COLOURS[3],
      texture: weave,
      vertexColors: true,
      doubleSide: true,
      sheenColor: lightenedColor(TOP_COLOURS[3], 0.7),
    });
    // Collars/cuffs have no colour attribute: same cloth, no vertexColors.
    const collarMatA = makeFabricMaterial({ color: TOP_COLOURS[0], texture: weave, doubleSide: true });
    const collarMatB = makeFabricMaterial({ color: TOP_COLOURS[1], texture: weave, doubleSide: true });
    const collarMatSweat = makeFabricMaterial({ color: TOP_COLOURS[2], texture: weaveSweat, doubleSide: true });
    const collarMatC = makeFabricMaterial({ color: TOP_COLOURS[3], texture: weave, doubleSide: true });
    const cuffMat = makeFabricMaterial({ color: '#6f5138', texture: weaveSweat, sheen: 0.4 });
    const patchMat = new THREE.MeshStandardMaterial({ color: '#d98a2b', roughness: 0.8, metalness: 0 });
    const jeansTrimMat = makeFabricMaterial({ color: '#3d4e6e', texture: denim, bumpScale: 0.04 });

    return {
      blanketGeo,
      jeansWaistGeo,
      jeansLegGeo,
      towelGeos,
      stripeGeo,
      blanketMat,
      jeansMat,
      towelMatA,
      towelMatB,
      stripeMatA,
      stripeMatB,
      patchMat,
      cuffMat,
      jeansTrimMat,
      topGeos: [blanketGeo, towelGeos[0], towelGeos[1], towelGeos[0], shirtSheetA, shirtSheetB, sweatSheet, shirtSheetC],
      topSleeveGeos: [shirtSleeveGeo, shirtSleeveGeo, shirtSleeveGeo, shirtSleeveGeo, shirtSleeveGeo, shirtSleeveGeo, sweatSleeveGeo, shirtSleeveGeo],
      topMats: [blanketMat, towelMatA, towelMatB, towelMatA, shirtMatA, shirtMatB, sweatMat, shirtMatC],
      collarMats: [blanketMat, towelMatA, towelMatB, towelMatA, collarMatA, collarMatB, collarMatSweat, collarMatC],
    };
  }, []);
  const dropletGeo = useMemo(makeDropletGeometry, []);

  const cutaway = clamp01(state.cutaway);
  const spread = clamp01(state.spreadAmount);
  const speed = clamp01(state.speedNorm);
  const resonance = clamp01(state.resonanceAmp);

  const tubOpacity = 1 - cutaway * 0.62;
  const [tx, ty, tz] = state.tubOffset;

  const ghostSide = resonance * 0.3;
  const ghostMid = resonance * 0.3 * (0.55 + 0.45 * Math.sin(state.thumpPhase * Math.PI * 2));

  const lifterAngles = [0, (Math.PI * 2) / 3, (Math.PI * 4) / 3] as const;

  return (
    <>
      {/* ============ TubGroup (moves with state.tubOffset) ============ */}
      <group position={state.tubOffset}>
        {/* Outer tub: open front (bellows opening) + rear cap — integrator fix:
            a closed front cap occluded the drum through the door glass. */}
        <mesh position={DRUM_CENTRE} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.3, 0.3, 0.42, 48, 1, true]} />
          <meshStandardMaterial
            color="#cfd4d6"
            roughness={0.6}
            metalness={0.05}
            transparent
            opacity={tubOpacity}
            depthWrite={cutaway < 0.05}
            side={THREE.DoubleSide}
          />
        </mesh>
        <mesh position={[0, 0.52, -0.51]}>
          <circleGeometry args={[0.3, 48]} />
          <meshStandardMaterial
            color="#cfd4d6"
            roughness={0.6}
            metalness={0.05}
            transparent
            opacity={tubOpacity}
            depthWrite={cutaway < 0.05}
          />
        </mesh>

        {/* Concrete counterweight, arc centred on top-front of tub */}
        <mesh
          position={[0, 0.52, -0.1]}
          rotation={[0, 0, Math.PI / 2 - 0.95]}
          scale={[1, 1, 0.55]}
        >
          <torusGeometry args={[0.305, 0.045, 10, 24, 1.9]} />
          <meshStandardMaterial
            map={concrete.map}
            roughnessMap={concrete.roughnessMap}
            bumpMap={concrete.bumpMap}
            bumpScale={0.35}
            roughness={1}
            metalness={0}
          />
        </mesh>
        {[-1, 1].map((sign) => (
          <mesh key={sign} position={[sign * 0.172, 0.772, -0.1]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.011, 0.011, 0.085, 12]} />
            <meshStandardMaterial color="#3a4046" metalness={0.8} roughness={0.4} />
          </mesh>
        ))}

        {/* Drum (spins about Z at C) */}
        <group position={DRUM_CENTRE} rotation={[0, 0, state.drumAngle]}>
          {/* Perforated drum wall */}
          <mesh rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.26, 0.26, 0.38, 48, 1, true]} />
            <meshStandardMaterial
              map={stainless.map}
              bumpMap={stainless.bumpMap}
              bumpScale={0.12}
              metalness={0.55}
              roughness={0.42}
              envMapIntensity={1.3}
              emissive="#10141a"
              emissiveIntensity={0.55}
              alphaMap={perforation}
              transparent
              side={THREE.DoubleSide}
            />
          </mesh>

          {/* Rear plate + spider + hub + shaft */}
          <mesh position={[0, 0, -0.19]}>
            <circleGeometry args={[0.26, 48]} />
            <meshStandardMaterial
              color="#9aa2a9"
              metalness={0.55}
              roughness={0.5}
              envMapIntensity={1.2}
              emissive="#14181d"
              emissiveIntensity={0.7}
              side={THREE.DoubleSide}
            />
          </mesh>
          {lifterAngles.map((ang, i) => (
            <group key={i} rotation={[0, 0, ang]}>
              <mesh position={[0.14, 0, -0.185]}>
                <boxGeometry args={[0.22, 0.03, 0.016]} />
                <meshStandardMaterial color="#9aa0a3" metalness={0.8} roughness={0.35} />
              </mesh>
            </group>
          ))}
          <mesh position={[0, 0, -0.18]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.038, 0.038, 0.035, 24]} />
            <meshStandardMaterial color="#9aa0a3" metalness={0.8} roughness={0.35} />
          </mesh>
          <mesh position={[0, 0, -0.245]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.016, 0.016, 0.11, 16]} />
            <meshStandardMaterial color="#6d747a" metalness={0.9} roughness={0.35} />
          </mesh>

          {/* 3 lifters inside the drum wall: capsules (axis along drum Z after
              the X-90 rotation; scale is in pre-rotation local space, so
              x squashes radially and z is the in-plane tangential width) */}
          {lifterAngles.map((ang, i) => (
            <group key={i} rotation={[0, 0, ang]}>
              <mesh position={[0.232, 0, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1.15, 1, 0.85]}>
                <capsuleGeometry args={[0.024, 0.3, 4, 10]} />
                <meshStandardMaterial color="#e6dfca" roughness={0.5} metalness={0} />
              </mesh>
            </group>
          ))}

        </group>

        {/* Garments from the motion.ts sim, in TubGroup (NOT the spinning
            drum group): positions/rotations are absolute washer-local, so
            the pile/carried/falling/pinned behaviour reads physically
            instead of rigidly orbiting with the drum.
            Group scale is squash only (widen X as Y squashes on landing);
            per-kind inner meshes are built at true size (garmentAssets).
            Index order matches motion.ts GARMENT_SPECS:
            0 blanket, 1 jeans, 2 towelA, 3 towelB,
            4 shirtA, 5 shirtB, 6 sweatshirt, 7 shirtC. */}
        {state.garments.map((pose, i) => (
          <group
            key={i}
            position={pose.position}
            rotation={[0, 0, pose.rotZ]}
            scale={[1 + (1 - pose.squashY) * 0.55, pose.squashY, 1]}
          >
            {i === 0 && (
              <>
                <mesh geometry={garmentAssets.blanketGeo} material={garmentAssets.blanketMat} scale={[0.155, 0.105, 0.11]} />
                {/* Amber motif: a matte patch on the blanket front surface (not emissive). */}
                <mesh position={[0.05, 0.032, 0.098]} rotation={[-0.33, -0.36, 0]} material={garmentAssets.patchMat}>
                  <circleGeometry args={[0.026, 20]} />
                </mesh>
              </>
            )}
            {i === 1 && (
              <>
                <mesh geometry={garmentAssets.jeansWaistGeo} material={garmentAssets.jeansMat} scale={[0.105, 0.06, 0.07]} />
                {/* waistband torus half-embedded in the mass top */}
                <mesh position={[0, 0.042, 0]} rotation={[1.15, 0, 0]} scale={[1.35, 1, 0.8]} material={garmentAssets.jeansTrimMat}>
                  <torusGeometry args={[0.045, 0.015, 8, 20]} />
                </mesh>
                <mesh
                  geometry={garmentAssets.jeansLegGeo}
                  material={garmentAssets.jeansMat}
                  position={[-0.048, -0.04, 0]}
                  rotation={[0, 0, -0.5]}
                />
                <mesh
                  geometry={garmentAssets.jeansLegGeo}
                  material={garmentAssets.jeansMat}
                  position={[0.048, -0.04, 0]}
                  rotation={[0, 0, 0.5]}
                />
              </>
            )}
            {(i === 2 || i === 3) && (
              <>
                {/* folded towel: two slabs stacked with a slight offset/turn */}
                <mesh
                  geometry={garmentAssets.towelGeos[i - 2]}
                  material={i === 2 ? garmentAssets.towelMatA : garmentAssets.towelMatB}
                  rotation={[0, 0, 0.08]}
                />
                <mesh
                  geometry={garmentAssets.towelGeos[i - 2]}
                  material={i === 2 ? garmentAssets.towelMatA : garmentAssets.towelMatB}
                  position={[0.008, 0.032, 0.004]}
                  rotation={[0, 0.15, -0.07]}
                />
                <mesh
                  geometry={garmentAssets.stripeGeo}
                  material={i === 2 ? garmentAssets.stripeMatA : garmentAssets.stripeMatB}
                  position={[0.008, 0.052, 0.03]}
                  rotation={[0, 0.15, -0.07]}
                />
              </>
            )}
            {i >= 4 && (
              <>
                <mesh
                  geometry={garmentAssets.topGeos[i]}
                  material={garmentAssets.topMats[i]}
                  scale={i === 6 ? [0.092, 0.066, 0.068] : [0.082, 0.06, 0.062]}
                />
                {/* sleeves half-embedded in the mass so they read as attached */}
                {[-1, 1].map((s) => (
                  <group key={s} position={[s * (i === 6 ? 0.062 : 0.055), 0.012, 0]} rotation={[0, 0, s * 1.15]}>
                    <mesh geometry={garmentAssets.topSleeveGeos[i]} material={garmentAssets.topMats[i]} position={[0, -0.018, 0]} />
                    {i === 6 && (
                      <mesh position={[0, -0.05, 0]} rotation={[Math.PI / 2, 0, 0]} material={garmentAssets.cuffMat}>
                        <torusGeometry args={[0.024, 0.007, 8, 18]} />
                      </mesh>
                    )}
                  </group>
                ))}
                {/* Collar: flattened torus half-embedded at the mass top. */}
                <mesh
                  position={[0, i === 6 ? 0.058 : 0.052, 0.01]}
                  rotation={[0.35, 0, 0]}
                  scale={[1, 0.65, 1]}
                  material={garmentAssets.collarMats[i]}
                >
                  <torusGeometry args={[0.027, 0.0075, 8, 20]} />
                </mesh>
              </>
            )}
          </group>
        ))}

        {/* Resonance ghosts at the tub sway extremes */}
        {GHOST_X.map((off, i) => (
          <mesh key={i} position={[off, 0.52, -0.3]}>
            <torusGeometry args={[0.3, 0.005, 8, 48]} />
            <meshStandardMaterial
              color="#2a1a05"
              emissive="#e08a1e"
              emissiveIntensity={1.2}
              transparent
              opacity={i === 1 ? ghostMid : ghostSide}
              depthWrite={false}
            />
          </mesh>
        ))}

        {/* Droplets flung around with the drum */}
        <group position={[0, 0.52, -0.14]} rotation={[0, 0, state.drumAngle * 0.55]}>
          <points geometry={dropletGeo} frustumCulled={false}>
            <pointsMaterial
              color="#bcd8e8"
              size={0.005}
              sizeAttenuation
              transparent
              opacity={speed * 0.42 * (1 - spread * 0.6)}
              depthWrite={false}
            />
          </points>
        </group>

        {/* Suds ring settled at the drum bottom (arc centred downward) */}
        <mesh position={[0, 0.32, -0.2]} rotation={[0, 0, Math.PI * 1.5 - 1.2]}>
          <torusGeometry args={[0.2, 0.018, 8, 40, 2.4]} />
          <meshStandardMaterial
            color="#f4f6f5"
            roughness={1}
            metalness={0}
            transparent
            opacity={0.15 + 0.6 * spread}
            depthWrite={false}
          />
        </mesh>
      </group>

      {/* ============ Suspension (cabinet-fixed <-> tub) ============ */}
      <SpringCoil from={[-0.22, 0.84, -0.3]} to={[-0.22 + tx, 0.8 + ty, -0.3 + tz]} />
      <SpringCoil from={[0.22, 0.84, -0.3]} to={[0.22 + tx, 0.8 + ty, -0.3 + tz]} />
      <Damper from={[-0.26, 0.1, -0.3]} to={[-0.24 + tx, 0.3 + ty, -0.3 + tz]} />
      <Damper from={[0.26, 0.1, -0.3]} to={[0.24 + tx, 0.3 + ty, -0.3 + tz]} />
    </>
  );
}
