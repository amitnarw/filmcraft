/**
 * Set.tsx — Film 001 static set + washer exterior + owner figure.
 *
 * Everything is a closed-form function of `{ state, frame }`: no frame hooks,
 * no clocks, no unseeded randomness. Re-rendering any frame out of order
 * reproduces the identical scene.
 *
 * Coordinates (metres): washer front plane z=0 facing +Z, cabinet
 * x[-.30,.30], y[.06,.85], z[-.55,0]; door centre (0,.52,0). Room floor
 * x[-2.6,2.6], z[-.6,3.2]; back wall z=-.6. Ceiling at y=2.6 facing down
 * only (invisible from above); no front wall.
 */
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { useMemo, type ReactElement } from 'react';
import '@react-three/fiber';
import type { MachineState } from './types';
import { clamp01, lerp, mulberry32, smoothstep } from '../three/frameClock';
import {
  brushedMetalTexture,
  concreteAsphaltTexture,
  glossyPaintedMetalTexture,
  makePbrSet,
  woodTexture,
} from '../three/proceduralTextures';

/* ------------------------------------------------------------------ */
/* small helpers                                                       */
/* ------------------------------------------------------------------ */

type V3 = [number, number, number];

const mix3 = (a: readonly number[], b: readonly number[], u: number): V3 => [
  lerp(a[0], b[0], u),
  lerp(a[1], b[1], u),
  lerp(a[2], b[2], u),
];

function tubeGeo(points: readonly (readonly [number, number, number])[], radius: number, segments = 48): THREE.TubeGeometry {
  const curve = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(p[0], p[1], p[2])));
  return new THREE.TubeGeometry(curve, segments, radius, 10, false);
}

/** Crumpled cloth lump: sphere displaced by a direction-only trig noise field (seeded phases), smooth normals. */
function displacedClothGeo(radius: number, seed: number, amp = 0.24): THREE.SphereGeometry {
  const geo = new THREE.SphereGeometry(radius, 22, 16);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const len = Math.hypot(x, y, z) || 1;
    const dx = x / len;
    const dy = y / len;
    const dz = z / len;
    const n =
      Math.sin(dx * 5.1 + seed) * 0.5 +
      Math.sin(dy * 6.3 - seed * 1.7) * 0.3 +
      Math.sin(dz * 4.2 + seed * 2.3) * 0.35 +
      Math.sin((dx + dy) * 9.0 - seed) * 0.18;
    const f = 1 + amp * n;
    pos.setXYZ(i, x * f, y * f, z * f);
  }
  geo.computeVertexNormals();
  return geo;
}

/** Overcast garden sky: pale gradient, soft cloud ellipses, distant tree line. Seeded. */
function makeSkyTexture(): THREE.CanvasTexture {
  const W = 512;
  const H = 256;
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = H;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  const rng = mulberry32(99);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#aebfd0');
  g.addColorStop(0.45, '#cfd9d8');
  g.addColorStop(0.75, '#e9e8d8');
  g.addColorStop(1, '#efe6c8');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  // subtle warm sun glow, upper-left of the sky plane
  const sgx = W * 0.3;
  const sgy = H * 0.35;
  const sg = ctx.createRadialGradient(sgx, sgy, 4, sgx, sgy, 150);
  sg.addColorStop(0, 'rgba(255,248,220,0.5)');
  sg.addColorStop(0.45, 'rgba(255,242,200,0.22)');
  sg.addColorStop(1, 'rgba(255,242,200,0)');
  ctx.fillStyle = sg;
  ctx.fillRect(sgx - 150, sgy - 150, 300, 300);
  for (let i = 0; i < 26; i++) {
    const cx = rng() * W;
    const cy = rng() * H * 0.5;
    const rx = 30 + rng() * 90;
    const ry = rx * (0.22 + rng() * 0.15);
    const cg = ctx.createRadialGradient(cx, cy, 2, cx, cy, rx);
    const dark = rng() < 0.55;
    cg.addColorStop(0, dark ? 'rgba(150,164,178,0.35)' : 'rgba(245,246,240,0.4)');
    cg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = cg;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(1, ry / rx);
    ctx.translate(-cx, -cy);
    ctx.beginPath();
    ctx.arc(cx, cy, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
  // distant tree line along the bottom
  ctx.fillStyle = '#5d7350';
  ctx.beginPath();
  ctx.moveTo(0, H);
  for (let x = 0; x <= W; x += 16) {
    ctx.lineTo(x, H - 18 - Math.abs(Math.sin(x * 0.045)) * 26 - rng() * 6);
  }
  ctx.lineTo(W, H);
  ctx.closePath();
  ctx.fill();
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.name = 'gardenSky:albedo';
  t.needsUpdate = true;
  return t;
}

/** Sheer curtain panel: plane with a seeded sine-wave z ripple frozen in. */
function makeCurtainGeo(w: number, h: number, seed: number): THREE.PlaneGeometry {
  const geo = new THREE.PlaneGeometry(w, h, 16, 6);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const u = (x / w + 0.5) * Math.PI * 2;
    pos.setZ(i, Math.sin(u * 3 + seed) * 0.032 * (1 - Math.abs(y / h) * 0.55));
  }
  geo.computeVertexNormals();
  return geo;
}

/**
 * Leaf-cluster card texture (v4): transparent bg, 512px painted cluster with
 * 5-7 seeded twig strokes from the centre and ~700 leaves biased along those
 * twigs, radial falloff. `seed` selects the variant (101/202/303 for cards).
 */
function makeLeafTexture(seed = 60606): THREE.CanvasTexture {
  const S = 512;
  const C = S / 2;
  const cv = document.createElement('canvas');
  cv.width = S;
  cv.height = S;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  ctx.clearRect(0, 0, S, S);
  const rng = mulberry32(seed);
  const palettes: Record<number, string[]> = {
    101: ['#3d5a28', '#55763a', '#6d8f4c'],
    202: ['#355026', '#4d7034', '#688a48'],
    303: ['#2f4a20', '#476830', '#5f7f45'],
  };
  const greens = palettes[seed] ?? ['#3d5a28', '#55763a', '#6d8f4c'];
  const accents = ['#9dbb6a', '#b5c878'];
  // twig paths: centre -> mid (bent) -> tip, tapered strokes
  const twigs: { p0: [number, number]; p1: [number, number]; p2: [number, number] }[] = [];
  const twigCount = 5 + Math.floor(rng() * 3);
  for (let i = 0; i < twigCount; i++) {
    const ang = (i / twigCount) * Math.PI * 2 + rng() * 0.9;
    const len = 150 + rng() * 95;
    const bend = (rng() - 0.5) * 0.55;
    const p0: [number, number] = [C + (rng() - 0.5) * 30, C + (rng() - 0.5) * 30];
    const mx = p0[0] + Math.cos(ang + bend * 0.5) * len * 0.52;
    const my = p0[1] + Math.sin(ang + bend * 0.5) * len * 0.52;
    const p1: [number, number] = [mx, my];
    const p2: [number, number] = [p0[0] + Math.cos(ang + bend) * len, p0[1] + Math.sin(ang + bend) * len];
    twigs.push({ p0, p1, p2 });
    ctx.strokeStyle = rng() < 0.5 ? '#4a3a28' : '#5a4a36';
    ctx.lineCap = 'round';
    const segs: [number, number, number, number, number][] = [
      [p0[0], p0[1], p1[0], p1[1], 5.5],
      [p1[0], p1[1], p2[0], p2[1], 2.2],
    ];
    for (const [x0, y0, x1, y1, w] of segs) {
      ctx.lineWidth = w * (0.8 + rng() * 0.4);
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.lineTo(x1, y1);
      ctx.stroke();
    }
  }
  const onTwig = (twig: { p0: [number, number]; p1: [number, number]; p2: [number, number] }, u: number): [number, number, number] => {
    let x: number;
    let y: number;
    if (u < 0.52) {
      const v = u / 0.52;
      x = twig.p0[0] + (twig.p1[0] - twig.p0[0]) * v;
      y = twig.p0[1] + (twig.p1[1] - twig.p0[1]) * v;
    } else {
      const v = (u - 0.52) / 0.48;
      x = twig.p1[0] + (twig.p2[0] - twig.p1[0]) * v;
      y = twig.p1[1] + (twig.p2[1] - twig.p1[1]) * v;
    }
    const dir = Math.atan2(
      (u < 0.52 ? twig.p1[1] - twig.p0[1] : twig.p2[1] - twig.p1[1]),
      (u < 0.52 ? twig.p1[0] - twig.p0[0] : twig.p2[0] - twig.p1[0]),
    );
    return [x, y, dir];
  };
  let placed = 0;
  let guard = 0;
  while (placed < 700 && guard < 20000) {
    guard++;
    const twig = twigs[Math.floor(rng() * twigs.length)];
    const u = Math.pow(rng(), 0.8);
    const [bx, by, tdir] = onTwig(twig, u);
    const spread = 26 * (1 - u * 0.45);
    const off = (rng() + rng() - 1) * spread;
    const cx = bx + Math.cos(tdir + Math.PI / 2) * off + (rng() - 0.5) * 10;
    const cy = by + Math.sin(tdir + Math.PI / 2) * off + (rng() - 0.5) * 10;
    const nd = Math.hypot(cx - C, cy - C) / C;
    if (nd > 0.98) continue;
    // radial falloff: denser centre, sparser rim
    if (rng() > 1 - nd * 0.72) continue;
    const rx = 7 + rng() * 6;
    const ry = rx * (0.42 + rng() * 0.22);
    const rot = tdir + (rng() - 0.5) * 1.9;
    ctx.fillStyle = rng() < 0.08 ? accents[Math.floor(rng() * accents.length)] : greens[Math.floor(rng() * greens.length)];
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(rot);
    ctx.beginPath();
    ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
    placed++;
  }
  // soft foliage puffs behind the leaves so the card silhouette reads filled at distance
  for (let i = 0; i < 34; i++) {
    const px = C + (rng() - 0.5) * S * 0.62;
    const py = C + (rng() - 0.5) * S * 0.62;
    const pr = 18 + rng() * 34;
    const pg = ctx.createRadialGradient(px, py, 2, px, py, pr);
    const pc = greens[Math.floor(rng() * greens.length)];
    pg.addColorStop(0, pc + 'cc');
    pg.addColorStop(1, pc + '00');
    ctx.fillStyle = pg;
    ctx.beginPath();
    ctx.arc(px, py, pr, 0, Math.PI * 2);
    ctx.fill();
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.name = `gardenLeaf${seed}:albedo`;
  t.needsUpdate = true;
  return t;
}

/** Bark texture: vertical furrows, seeded wavy dark/light streaks. RepeatWrapping. */
function makeBarkTexture(): THREE.CanvasTexture {
  const S = 256;
  const cv = document.createElement('canvas');
  cv.width = S;
  cv.height = S;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  ctx.fillStyle = '#6a5138';
  ctx.fillRect(0, 0, S, S);
  const rng = mulberry32(80808);
  for (let i = 0; i < 90; i++) {
    const x0 = rng() * S;
    const w = 2 + rng() * 7;
    const dark = rng() < 0.55;
    ctx.strokeStyle = dark ? 'rgba(38,26,16,0.55)' : 'rgba(150,124,92,0.5)';
    ctx.lineWidth = w;
    ctx.beginPath();
    let x = x0;
    ctx.moveTo(x, -4);
    for (let y = 0; y <= S; y += 32) {
      x += (rng() - 0.5) * 7;
      ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  for (let i = 0; i < 260; i++) {
    ctx.fillStyle = rng() < 0.5 ? 'rgba(30,20,12,0.35)' : 'rgba(170,144,106,0.3)';
    ctx.fillRect(rng() * S, rng() * S, 1 + rng() * 2.5, 3 + rng() * 9);
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(2, 3);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.name = 'gardenBark:albedo';
  t.needsUpdate = true;
  return t;
}

/** Weathered fence texture: vertical planks every 36px, grain streaks, dark gaps, knots. */
function makeFenceTexture(): THREE.CanvasTexture {
  const S = 256;
  const cv = document.createElement('canvas');
  cv.width = S;
  cv.height = S;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  ctx.fillStyle = '#8a7a63';
  ctx.fillRect(0, 0, S, S);
  const rng = mulberry32(90909);
  const plankW = 36;
  for (let px = 0; px < S; px += plankW) {
    const tone = 118 + Math.floor(rng() * 34);
    ctx.fillStyle = `rgb(${tone},${tone - 16 - Math.floor(rng() * 8)},${tone - 38 - Math.floor(rng() * 10)})`;
    ctx.fillRect(px, 0, plankW, S);
    for (let i = 0; i < 22; i++) {
      const gx = px + 2 + rng() * (plankW - 4);
      ctx.strokeStyle = rng() < 0.5 ? 'rgba(74,60,42,0.35)' : 'rgba(180,162,132,0.35)';
      ctx.lineWidth = 0.8 + rng() * 1.4;
      ctx.beginPath();
      ctx.moveTo(gx, rng() * 30);
      ctx.lineTo(gx + (rng() - 0.5) * 4, S - rng() * 30);
      ctx.stroke();
    }
    ctx.fillStyle = 'rgba(36,28,18,0.9)';
    ctx.fillRect(px, 0, 2, S);
    ctx.fillStyle = 'rgba(190,172,140,0.35)';
    ctx.fillRect(px + 2, 0, 1, S);
  }
  for (let i = 0; i < 5; i++) {
    const kx = rng() * S;
    const ky = rng() * S;
    ctx.fillStyle = 'rgba(70,54,36,0.8)';
    ctx.beginPath();
    ctx.ellipse(kx, ky, 3 + rng() * 3, 5 + rng() * 5, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(6, 1);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.name = 'gardenFence:albedo';
  t.needsUpdate = true;
  return t;
}

/** Hedge volume: box displaced along its spine-normal by high-frequency trig noise. */
function makeHedgeGeo(): THREE.BoxGeometry {
  const geo = new THREE.BoxGeometry(5.4, 0.9, 0.55, 40, 10, 6);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const dx = x * 0.15;
    const dy = y;
    const dz = z;
    const len = Math.hypot(dx, dy, dz) || 1;
    const n =
      Math.sin(x * 23.0 + y * 17.0) * 0.45 +
      Math.sin(z * 31.0 + x * 13.0) * 0.3 +
      Math.sin((x + y) * 29.0 - z * 19.0) * 0.25;
    const amp = 0.09;
    pos.setXYZ(i, x + (dx / len) * n * amp, y + (dy / len) * n * amp, z + (dz / len) * n * amp);
  }
  geo.computeVertexNormals();
  return geo;
}

/** Lawn grass texture: mid-green fill, ~2600 seeded short strokes, soft blotches. RepeatWrapping. */
function makeGrassTexture(): THREE.CanvasTexture {
  const S = 256;
  const cv = document.createElement('canvas');
  cv.width = S;
  cv.height = S;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  ctx.fillStyle = '#56743c';
  ctx.fillRect(0, 0, S, S);
  const rng = mulberry32(70707);
  const strokes = ['#3d5a28', '#55763a', '#6d8f4c', '#7fa35a', '#2f4a1e', '#8aa85e', '#a8b878'];
  for (let i = 0; i < 12; i++) {
    const bx = rng() * S;
    const by = rng() * S;
    const br = 18 + rng() * 42;
    const g = ctx.createRadialGradient(bx, by, 0, bx, by, br);
    g.addColorStop(0, rng() < 0.5 ? 'rgba(46,74,32,0.22)' : 'rgba(148,176,102,0.16)');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(bx, by, br, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.lineWidth = 1.1;
  for (let i = 0; i < 2600; i++) {
    const x = rng() * S;
    const y = rng() * S;
    const len = 3 + rng() * 5;
    const lean = (rng() - 0.5) * 2;
    ctx.strokeStyle = strokes[Math.floor(rng() * strokes.length)];
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + lean, y - len);
    ctx.stroke();
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.name = 'gardenGrass:albedo';
  t.needsUpdate = true;
  return t;
}

/* ------------------------------------------------------------------ */
/* canvas textures (seeded)                                            */
/* ------------------------------------------------------------------ */

interface TileSet {
  map: THREE.CanvasTexture;
  roughnessMap: THREE.CanvasTexture;
}

/** 512px, 4x4 warm tiles over dark grout, seeded speckle. Repeat set for square world tiles. */
function makeTileSet(): TileSet {
  const S = 512;
  const N = 4;
  const cell = S / N;
  const groutPx = 6;
  const rng = mulberry32(777001);

  const albedo = document.createElement('canvas');
  albedo.width = S;
  albedo.height = S;
  const a = albedo.getContext('2d') as CanvasRenderingContext2D;
  a.fillStyle = '#403e39';
  a.fillRect(0, 0, S, S);

  const rough = document.createElement('canvas');
  rough.width = S;
  rough.height = S;
  const r = rough.getContext('2d') as CanvasRenderingContext2D;
  r.fillStyle = '#e9e9e9';
  r.fillRect(0, 0, S, S);

  for (let ty = 0; ty < N; ty++) {
    for (let tx = 0; tx < N; tx++) {
      const x0 = tx * cell;
      const y0 = ty * cell;
      const inset = groutPx / 2;
      const tone = 172 + Math.floor(rng() * 26);
      const warm = tone - 8 - Math.floor(rng() * 8);
      a.fillStyle = `rgb(${tone},${Math.max(0, warm)},${Math.max(0, warm - 16)})`;
      a.fillRect(x0 + inset, y0 + inset, cell - groutPx, cell - groutPx);
      // speckle
      for (let i = 0; i < 90; i++) {
        const sx = x0 + inset + rng() * (cell - groutPx);
        const sy = y0 + inset + rng() * (cell - groutPx);
        const light = rng() < 0.5;
        a.fillStyle = light ? 'rgba(255,250,238,0.10)' : 'rgba(38,34,28,0.12)';
        a.fillRect(sx, sy, 1 + rng() * 1.6, 1 + rng() * 1.6);
      }
      // soft blotches
      for (let i = 0; i < 3; i++) {
        const bx = x0 + rng() * cell;
        const by = y0 + rng() * cell;
        const br = 12 + rng() * 30;
        const g = a.createRadialGradient(bx, by, 0, bx, by, br);
        g.addColorStop(0, rng() < 0.5 ? 'rgba(90,82,66,0.10)' : 'rgba(255,252,240,0.07)');
        g.addColorStop(1, 'rgba(0,0,0,0)');
        a.fillStyle = g;
        a.beginPath();
        a.arc(bx, by, br, 0, Math.PI * 2);
        a.fill();
      }
      // bevel: shadow top/left, highlight bottom/right
      a.fillStyle = 'rgba(20,18,14,0.28)';
      a.fillRect(x0 + inset, y0 + inset, cell - groutPx, 2);
      a.fillRect(x0 + inset, y0 + inset, 2, cell - groutPx);
      a.fillStyle = 'rgba(255,252,242,0.14)';
      a.fillRect(x0 + inset, y0 + cell - groutPx - 2, cell - groutPx, 2);
      a.fillRect(x0 + cell - groutPx - 2, y0 + inset, 2, cell - groutPx);

      const rv = 168 + Math.floor(rng() * 28);
      r.fillStyle = `rgb(${rv},${rv},${rv})`;
      r.fillRect(x0 + inset, y0 + inset, cell - groutPx, cell - groutPx);
    }
  }

  const finishTex = (cv: HTMLCanvasElement, srgb: boolean, name: string): THREE.CanvasTexture => {
    const t = new THREE.CanvasTexture(cv);
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    // Floor is 5.2 x 3.8 m: repeat (6, 4.4) keeps world tiles square (~0.22 m, 4 per texture).
    t.repeat.set(6, 4.4);
    t.anisotropy = 8;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.name = name;
    t.needsUpdate = true;
    return t;
  };
  return {
    map: finishTex(albedo, true, 'floorTiles:albedo'),
    roughnessMap: finishTex(rough, false, 'floorTiles:roughness'),
  };
}

/** Picture print: amber sun disc on cream, seeded grain. */
function makePictureTexture(): THREE.CanvasTexture {
  const W = 256;
  const H = 320;
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = H;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  const rng = mulberry32(4242);
  const g = ctx.createLinearGradient(0, 0, W * 0.4, H);
  g.addColorStop(0, '#f6efdb');
  g.addColorStop(1, '#e9dcbc');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  for (let i = 0; i < 900; i++) {
    ctx.fillStyle = rng() < 0.5 ? 'rgba(120,98,60,0.06)' : 'rgba(255,255,248,0.10)';
    ctx.fillRect(rng() * W, rng() * H, 1.4, 1.4);
  }
  // amber disc with seeded ring texture
  const cx = W / 2;
  const cy = H * 0.46;
  const rad = 68;
  const sg = ctx.createRadialGradient(cx - 18, cy - 22, 6, cx, cy, rad);
  sg.addColorStop(0, '#e8a83e');
  sg.addColorStop(0.75, '#d9902c');
  sg.addColorStop(1, '#b96f1c');
  ctx.fillStyle = sg;
  ctx.beginPath();
  ctx.arc(cx, cy, rad, 0, Math.PI * 2);
  ctx.fill();
  for (let i = 0; i < 240; i++) {
    const ang = rng() * Math.PI * 2;
    const rr = Math.sqrt(rng()) * rad * 0.92;
    ctx.fillStyle = rng() < 0.5 ? 'rgba(146,84,22,0.16)' : 'rgba(255,214,140,0.18)';
    ctx.beginPath();
    ctx.arc(cx + Math.cos(ang) * rr, cy + Math.sin(ang) * rr, 1 + rng() * 2.4, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.strokeStyle = 'rgba(146,84,22,0.85)';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(cx, cy, rad - 7, 0, Math.PI * 2);
  ctx.stroke();
  // ground line + border
  ctx.strokeStyle = 'rgba(110,88,54,0.55)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(28, H * 0.82);
  ctx.lineTo(W - 28, H * 0.82);
  ctx.stroke();
  ctx.strokeStyle = 'rgba(122,100,62,0.7)';
  ctx.lineWidth = 3;
  ctx.strokeRect(10, 10, W - 20, H - 20);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.name = 'picturePrint:albedo';
  t.needsUpdate = true;
  return t;
}

/** Fascia label strip: transparent canvas, generic small-caps text + droplet icons. */
function makeFasciaLabelTexture(): THREE.CanvasTexture {
  const W = 512;
  const H = 64;
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = H;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  ctx.clearRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(208,214,218,0.95)';
  ctx.font = '600 16px Arial, sans-serif';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.fillText('TEMP 40°   SPIN 1200   DELAY', 14, 17);
  ctx.fillStyle = 'rgba(172,202,217,0.9)';
  for (let i = 0; i < 3; i++) {
    const cx = 436 + i * 28;
    const cy = 10;
    ctx.beginPath();
    ctx.moveTo(cx, cy - 8);
    ctx.bezierCurveTo(cx + 7, cy + 1, cx + 6, cy + 8, cx, cy + 8);
    ctx.bezierCurveTo(cx - 6, cy + 8, cx - 7, cy + 1, cx, cy - 8);
    ctx.fill();
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.name = 'fasciaLabel:albedo';
  t.needsUpdate = true;
  return t;
}

/** Bottle body: lathe profile with a shouldered neck (base at local y=0). */
function bottleLatheGeo(r: number, h: number): THREE.LatheGeometry {
  const pts: [number, number][] = [
    [0.001, 0],
    [0.85 * r, 0],
    [r, 0.04 * h],
    [r, 0.72 * h],
    [0.62 * r, 0.88 * h],
    [0.5 * r, h],
  ];
  return new THREE.LatheGeometry(pts.map((p) => new THREE.Vector2(p[0], p[1])), 20);
}

/** Bottle label: coloured ground, cream rounded rect, bold text duplicated for cylinder wrap. */
function makeLabelTexture(text: string, bg: string, fg: string): THREE.CanvasTexture {
  const W = 128;
  const H = 96;
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = H;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, W, H);
  const roundedRect = (x: number, y: number, w: number, h: number, r: number) => {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  };
  ctx.fillStyle = 'rgba(255,250,240,0.96)';
  roundedRect(8, 10, 112, 76, 10);
  ctx.fill();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'alphabetic';
  for (const cx of [32, 96]) {
    ctx.fillStyle = fg;
    ctx.font = '800 25px Arial, sans-serif';
    ctx.fillText(text, cx, 47);
    ctx.fillRect(cx - 13, 54, 26, 2.5);
    ctx.font = '600 15px Arial, sans-serif';
    ctx.fillText('1L', cx, 72);
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.name = 'bottleLabel:albedo';
  t.needsUpdate = true;
  return t;
}

/** Wall-clock face: cream dial, 12 ticks, 12/3/6/9 numerals, centre dot. */
function makeClockTexture(): THREE.CanvasTexture {
  const S = 256;
  const cv = document.createElement('canvas');
  cv.width = S;
  cv.height = S;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  const c = S / 2;
  ctx.fillStyle = '#efe8d6';
  ctx.fillRect(0, 0, S, S);
  ctx.strokeStyle = 'rgba(43,38,32,0.55)';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(c, c, 118, 0, Math.PI * 2);
  ctx.stroke();
  ctx.strokeStyle = '#2b2620';
  ctx.lineWidth = 4;
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const r0 = 96;
    const r1 = 110;
    ctx.beginPath();
    ctx.moveTo(c + Math.sin(a) * r0, c - Math.cos(a) * r0);
    ctx.lineTo(c + Math.sin(a) * r1, c - Math.cos(a) * r1);
    ctx.stroke();
  }
  ctx.fillStyle = '#2b2620';
  ctx.font = '700 30px Arial, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('12', c, c - 70);
  ctx.fillText('3', c + 70, c);
  ctx.fillText('6', c, c + 70);
  ctx.fillText('9', c - 70, c);
  ctx.beginPath();
  ctx.arc(c, c, 7, 0, Math.PI * 2);
  ctx.fill();
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  t.name = 'clockFace:albedo';
  t.needsUpdate = true;
  return t;
}

/** Broom bristles: seeded vertical tan/brown streaks. */
function makeBristleTexture(): THREE.CanvasTexture {
  const S = 128;
  const cv = document.createElement('canvas');
  cv.width = S;
  cv.height = S;
  const ctx = cv.getContext('2d') as CanvasRenderingContext2D;
  const rng = mulberry32(8080);
  ctx.fillStyle = '#8a7f63';
  ctx.fillRect(0, 0, S, S);
  const cols = ['#b09a6d', '#6e5a3a', '#c2aa7c', '#7a6a4a', '#57452c'];
  for (let i = 0; i < 220; i++) {
    const x = rng() * S;
    const y0 = rng() * S * 0.3;
    const len = S * (0.5 + rng() * 0.5);
    ctx.strokeStyle = cols[Math.floor(rng() * cols.length)];
    ctx.lineWidth = 0.8 + rng() * 1.4;
    ctx.beginPath();
    ctx.moveTo(x, y0);
    ctx.lineTo(x + (rng() - 0.5) * 3, Math.min(S, y0 + len));
    ctx.stroke();
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.name = 'bristles:albedo';
  t.needsUpdate = true;
  return t;
}

/** LED countdown display: one canvas redrawn per whole second. */
interface DisplayCanvas {
  canvas: HTMLCanvasElement;
  ctx: CanvasRenderingContext2D;
  tex: THREE.CanvasTexture;
}

function createDisplayCanvas(): DisplayCanvas {
  const canvas = document.createElement('canvas');
  canvas.width = 256;
  canvas.height = 100;
  const ctx = canvas.getContext('2d') as CanvasRenderingContext2D;
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.name = 'washerDisplay';
  return { canvas, ctx, tex };
}

function drawDisplay(d: DisplayCanvas, countdownSec: number): void {
  const { ctx } = d;
  const W = d.canvas.width;
  const H = d.canvas.height;
  ctx.fillStyle = '#060c0f';
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = 'rgba(80,200,225,0.05)';
  for (let y = 0; y < H; y += 4) ctx.fillRect(0, y, W, 1);
  const total = Math.max(0, Math.floor(countdownSec));
  const mm = String(Math.floor(total / 60)).padStart(2, '0');
  const ss = String(total % 60).padStart(2, '0');
  ctx.save();
  ctx.shadowColor = '#39c8e8';
  ctx.shadowBlur = 13;
  ctx.fillStyle = '#71e9ff';
  ctx.font = `700 ${Math.round(H * 0.60)}px ui-monospace, "SF Mono", Menlo, Consolas, monospace`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(`${mm}:${ss}`, W / 2, H * 0.52);
  ctx.restore();
  ctx.fillStyle = '#2e7d8f';
  ctx.font = `600 ${Math.round(H * 0.16)}px ui-monospace, monospace`;
  ctx.textAlign = 'right';
  ctx.fillText('MIN', W - 10, H - 12);
  d.tex.needsUpdate = true;
}

/* ------------------------------------------------------------------ */
/* materials                                                           */
/* ------------------------------------------------------------------ */

interface Mats {
  enamel: THREE.MeshStandardMaterial;
  enamelSide: THREE.MeshStandardMaterial;
  enamelTop: THREE.MeshStandardMaterial;
  enamelDryer: THREE.MeshStandardMaterial;
  brushed: THREE.MeshStandardMaterial;
  wood: THREE.MeshStandardMaterial;
  wall: THREE.MeshStandardMaterial;
  floor: THREE.MeshStandardMaterial;
  baseboard: THREE.MeshStandardMaterial;
  darkPanel: THREE.MeshStandardMaterial;
  knob: THREE.MeshStandardMaterial;
  drawerFace: THREE.MeshStandardMaterial;
  blackPlastic: THREE.MeshStandardMaterial;
  rubber: THREE.MeshStandardMaterial;
  bellows: THREE.MeshStandardMaterial;
  steel: THREE.MeshStandardMaterial;
  steelDark: THREE.MeshStandardMaterial;
  pvc: THREE.MeshStandardMaterial;
  hoseHot: THREE.MeshStandardMaterial;
  hoseCold: THREE.MeshStandardMaterial;
  drainGrey: THREE.MeshStandardMaterial;
  tapRed: THREE.MeshStandardMaterial;
  tapBlue: THREE.MeshStandardMaterial;
  glass: THREE.MeshStandardMaterial;
  chromeRing: THREE.MeshStandardMaterial;
  ghostFloor: THREE.MeshStandardMaterial;
  ghostWall: THREE.MeshStandardMaterial;
  puddle: THREE.MeshStandardMaterial;
  basketPlastic: THREE.MeshStandardMaterial;
  basketBand: THREE.MeshStandardMaterial;
  dryerDoor: THREE.MeshStandardMaterial;
  lintMesh: THREE.MeshStandardMaterial;
  outletWhite: THREE.MeshStandardMaterial;
  skin: THREE.MeshStandardMaterial;
  hair: THREE.MeshStandardMaterial;
  sweater: THREE.MeshStandardMaterial;
  slate: THREE.MeshStandardMaterial;
  boot: THREE.MeshStandardMaterial;
  sole: THREE.MeshStandardMaterial;
  towelCream: THREE.MeshStandardMaterial;
  towelBlue: THREE.MeshStandardMaterial;
  clothCream: THREE.MeshStandardMaterial;
  clothBlue: THREE.MeshStandardMaterial;
  clothRust: THREE.MeshStandardMaterial;
  clothSage: THREE.MeshStandardMaterial;
  fabricBump: THREE.Texture;
  windowFrame: THREE.MeshStandardMaterial;
  curtain: THREE.MeshStandardMaterial;
  lawn: THREE.MeshStandardMaterial;
  hedge: THREE.MeshStandardMaterial;
  leafLight: THREE.MeshStandardMaterial;
  leafDark: THREE.MeshStandardMaterial;
  leafCard: THREE.MeshStandardMaterial;
  leafCardB: THREE.MeshStandardMaterial;
  leafCardC: THREE.MeshStandardMaterial;
  trunk: THREE.MeshStandardMaterial;
  fence: THREE.MeshStandardMaterial;
  porcelain: THREE.MeshStandardMaterial;
  terracotta: THREE.MeshStandardMaterial;
  gravel: THREE.MeshStandardMaterial;
}

function std(color: string, roughness = 0.8, metalness = 0, extra: Partial<THREE.MeshStandardMaterialParameters> = {}): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({ color, roughness, metalness, envMapIntensity: 0.55, ...extra });
}

function buildMaterials(): Mats {
  // Enamel: glossy set is a dark graphite rack paint with a baked panel grid, so
  // only its roughness/bump are used (cropped inside one cell to avoid the baked
  // seams), over a clean white enamel colour.
  const glossy = makePbrSet(glossyPaintedMetalTexture, { size: 512, seed: 202 });
  for (const t of [glossy.roughnessMap, glossy.bumpMap]) {
    t.repeat.set(0.38, 0.24);
    t.offset.set(0.06, 0.40);
    t.needsUpdate = true;
  }
  const enamelParams: THREE.MeshPhysicalMaterialParameters = {
    color: '#edf0f2',
    roughnessMap: glossy.roughnessMap,
    bumpMap: glossy.bumpMap,
    bumpScale: 0.08,
    roughness: 1,
    metalness: 0.06,
    envMapIntensity: 1.0,
    clearcoat: 0.35,
    clearcoatRoughness: 0.28,
  };
  const brushedSet = makePbrSet(brushedMetalTexture, { size: 512, seed: 505 });
  const woodSet = makePbrSet(woodTexture, { size: 512, seed: 404 });
  const concreteSet = makePbrSet(concreteAsphaltTexture, { size: 512, seed: 303 });
  const tiles = makeTileSet();
  const grassTex = makeGrassTexture();
  grassTex.repeat.set(8, 6);
  const hedgeTex = makeLeafTexture(11111);
  hedgeTex.wrapS = THREE.RepeatWrapping;
  hedgeTex.wrapT = THREE.RepeatWrapping;
  hedgeTex.repeat.set(10, 3);
  const leafLightTex = makeLeafTexture(22222);
  leafLightTex.wrapS = THREE.RepeatWrapping;
  leafLightTex.wrapT = THREE.RepeatWrapping;
  leafLightTex.repeat.set(3, 2);
  const leafDarkTex = makeLeafTexture(33333);
  leafDarkTex.wrapS = THREE.RepeatWrapping;
  leafDarkTex.wrapT = THREE.RepeatWrapping;
  leafDarkTex.repeat.set(3, 2);
  const leafCardTexA = makeLeafTexture(101);
  const leafCardTexB = makeLeafTexture(202);
  const leafCardTexC = makeLeafTexture(303);
  const barkTex = makeBarkTexture();
  const fenceTex = makeFenceTexture();

  return {
    enamel: new THREE.MeshPhysicalMaterial(enamelParams),
    enamelSide: new THREE.MeshPhysicalMaterial({ ...enamelParams, transparent: true, opacity: 1 }),
    enamelTop: new THREE.MeshPhysicalMaterial({ ...enamelParams, transparent: true, opacity: 1 }),
    enamelDryer: new THREE.MeshPhysicalMaterial({ ...enamelParams, color: '#dde3e6' }),
    brushed: new THREE.MeshStandardMaterial({
      map: brushedSet.map,
      roughnessMap: brushedSet.roughnessMap,
      bumpMap: brushedSet.bumpMap,
      bumpScale: 0.25,
      color: '#ffffff',
      metalness: 0.9,
      roughness: 1,
      envMapIntensity: 1.15,
    }),
    wood: new THREE.MeshStandardMaterial({
      map: woodSet.map,
      roughnessMap: woodSet.roughnessMap,
      bumpMap: woodSet.bumpMap,
      bumpScale: 0.35,
      color: '#ffffff',
      metalness: 0,
      roughness: 0.95,
      envMapIntensity: 0.45,
    }),
    // Back/side walls: warm off-white carrying only the concrete set's fine grain.
    wall: new THREE.MeshStandardMaterial({
      color: '#e8e0d2',
      roughnessMap: concreteSet.roughnessMap,
      bumpMap: concreteSet.bumpMap,
      bumpScale: 0.4,
      roughness: 0.95,
      metalness: 0,
      envMapIntensity: 0.3,
      side: THREE.DoubleSide,
    }),
    floor: new THREE.MeshStandardMaterial({
      map: tiles.map,
      roughnessMap: tiles.roughnessMap,
      roughness: 1,
      metalness: 0.02,
      envMapIntensity: 0.4,
    }),
    baseboard: std('#d8d0bf', 0.8),
    darkPanel: std('#22272c', 0.5, 0.25),
    knob: std('#30363c', 0.42, 0.35, { bumpMap: brushedSet.bumpMap, bumpScale: 0.4 }),
    drawerFace: std('#d3d9dd', 0.45, 0.15, { envMapIntensity: 0.7 }),
    blackPlastic: std('#16181a', 0.62, 0.1),
    rubber: std('#222222', 0.95),
    bellows: std('#2e3236', 0.9),
    steel: std('#9aa1a8', 0.38, 0.85, { envMapIntensity: 1 }),
    steelDark: std('#5d646c', 0.48, 0.8),
    pvc: std('#eef0ee', 0.5),
    hoseHot: std('#9c4a3d', 0.72),
    hoseCold: std('#4f6f8f', 0.72),
    drainGrey: std('#8f9599', 0.85),
    tapRed: std('#b83a2a', 0.5, 0.15),
    tapBlue: std('#2f62a8', 0.5, 0.15),
    glass: new THREE.MeshPhysicalMaterial({
      color: '#232d31',
      transparent: true,
      opacity: 0.3,
      roughness: 0.07,
      metalness: 0,
      clearcoat: 1,
      clearcoatRoughness: 0.06,
      envMapIntensity: 1.6,
      depthWrite: false,
      side: THREE.DoubleSide,
    }),
    chromeRing: new THREE.MeshStandardMaterial({
      map: brushedSet.map,
      roughnessMap: brushedSet.roughnessMap,
      bumpMap: brushedSet.bumpMap,
      bumpScale: 0.2,
      color: '#f4f7f9',
      metalness: 0.95,
      roughness: 0.9,
      envMapIntensity: 1.25,
    }),
    ghostFloor: std('#fff3d9', 1, 0, { transparent: true, opacity: 0.35, depthWrite: false }),
    ghostWall: std('#fff6e0', 1, 0, { transparent: true, opacity: 0.16, depthWrite: false }),
    puddle: new THREE.MeshStandardMaterial({
      color: '#a8bfc4',
      roughness: 0.05,
      metalness: 0.6,
      transparent: true,
      opacity: 0.45,
      envMapIntensity: 1.5,
      depthWrite: false,
    }),
    basketPlastic: std('#b4c0c6', 0.55, 0.05, { envMapIntensity: 0.6 }),
    basketBand: std('#93a5ad', 0.6, 0.05),
    dryerDoor: std('#3a3f45', 0.35, 0.25, { envMapIntensity: 0.8 }),
    lintMesh: std('#b9bec2', 0.7, 0.2),
    outletWhite: std('#ece9e0', 0.55),
    skin: new THREE.MeshPhysicalMaterial({
      color: '#d69a6f',
      roughness: 0.58,
      sheen: 0.35,
      sheenColor: new THREE.Color('#ffcfb0'),
      bumpMap: concreteSet.bumpMap,
      bumpScale: 0.12,
      envMapIntensity: 0.5,
    }),
    hair: std('#4a3320', 0.85, 0, { bumpMap: brushedSet.bumpMap, bumpScale: 0.3 }),
    sweater: std('#8f5a44', 0.95, 0, { bumpMap: concreteSet.bumpMap, bumpScale: 0.08 }),
    slate: std('#39434e', 0.9, 0, { bumpMap: brushedSet.bumpMap, bumpScale: 0.06 }),
    boot: std('#2e2620', 0.55, 0, { envMapIntensity: 0.7 }),
    sole: std('#1b1b1b', 0.85),
    towelCream: std('#efe6d3', 0.95, 0, { bumpMap: concreteSet.bumpMap, bumpScale: 0.15 }),
    towelBlue: std('#7d9bbd', 0.95, 0, { bumpMap: concreteSet.bumpMap, bumpScale: 0.15 }),
    clothCream: std('#ece2cc', 0.95, 0, { bumpMap: concreteSet.bumpMap, bumpScale: 0.12 }),
    clothBlue: std('#7d9bbd', 0.95, 0, { bumpMap: concreteSet.bumpMap, bumpScale: 0.12 }),
    clothRust: std('#bc7a52', 0.95, 0, { bumpMap: concreteSet.bumpMap, bumpScale: 0.12 }),
    clothSage: std('#9fb0a0', 0.95, 0, { bumpMap: concreteSet.bumpMap, bumpScale: 0.12 }),
    fabricBump: concreteSet.bumpMap,
    windowFrame: std('#e9e6dd', 0.55, 0, { envMapIntensity: 0.6 }),
    curtain: new THREE.MeshStandardMaterial({
      color: '#ece2cc',
      roughness: 1,
      transparent: true,
      opacity: 0.38,
      side: THREE.DoubleSide,
      depthWrite: false,
      envMapIntensity: 0.4,
    }),
    lawn: std('#ffffff', 1, 0, { map: grassTex, bumpMap: concreteSet.bumpMap, bumpScale: 0.5, envMapIntensity: 0.25 }),
    hedge: std('#e8f0dd', 1, 0, { map: hedgeTex, bumpMap: concreteSet.bumpMap, bumpScale: 0.8, envMapIntensity: 0.2 }),
    leafLight: std('#ffffff', 0.95, 0, { map: leafLightTex, bumpMap: concreteSet.bumpMap, bumpScale: 0.5, envMapIntensity: 0.25 }),
    leafDark: std('#93a67f', 0.95, 0, { map: leafDarkTex, bumpMap: concreteSet.bumpMap, bumpScale: 0.5, envMapIntensity: 0.25 }),
    leafCard: new THREE.MeshStandardMaterial({ map: leafCardTexA, emissiveMap: leafCardTexA, emissive: '#2a3d16', emissiveIntensity: 0.5, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: '#ffffff', envMapIntensity: 0.25 }),
    leafCardB: new THREE.MeshStandardMaterial({ map: leafCardTexB, emissiveMap: leafCardTexB, emissive: '#2a3d16', emissiveIntensity: 0.35, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: '#d8e4c4', envMapIntensity: 0.25 }),
    leafCardC: new THREE.MeshStandardMaterial({ map: leafCardTexC, emissiveMap: leafCardTexC, emissive: '#2a3d16', emissiveIntensity: 0.22, alphaTest: 0.42, side: THREE.DoubleSide, roughness: 0.95, color: '#9db38a', envMapIntensity: 0.25 }),
    trunk: new THREE.MeshStandardMaterial({ map: barkTex, bumpMap: barkTex, bumpScale: 0.5, color: '#cbb59c', roughness: 0.95, metalness: 0, envMapIntensity: 0.3 }),
    fence: std('#ffffff', 0.95, 0, { map: fenceTex, bumpMap: concreteSet.bumpMap, bumpScale: 0.3, envMapIntensity: 0.3 }),
    porcelain: new THREE.MeshStandardMaterial({ color: '#eef1ec', roughness: 0.22, metalness: 0, envMapIntensity: 0.9 }),
    terracotta: std('#a85f3f', 0.85),
    gravel: std('#c9bb9c', 1, 0, { bumpMap: concreteSet.bumpMap, bumpScale: 0.5, envMapIntensity: 0.25 }),
  };
}

/* ------------------------------------------------------------------ */
/* shared prop builders                                                */
/* ------------------------------------------------------------------ */

/** Laundry basket at local origin, floor at y=0, rim top ~y=0.40 (clothes to ~0.44). */
function BasketMesh({ mats }: { mats: Mats }): ReactElement {
  const clothGeos = useMemo(
    () => ({
      a: displacedClothGeo(0.13, 1.3),
      b: displacedClothGeo(0.1, 4.1, 0.28),
      c: displacedClothGeo(0.095, 7.7, 0.28),
      d: displacedClothGeo(0.085, 2.9, 0.28),
    }),
    [],
  );
  const slats = useMemo(() => {
    const out: { pos: V3; rotY: number; rotZ: number }[] = [];
    for (let i = 0; i < 14; i++) {
      const a = (i / 14) * Math.PI * 2;
      out.push({ pos: [Math.cos(a) * 0.225, 0.19, Math.sin(a) * 0.225], rotY: Math.PI / 2 - a, rotZ: i % 2 === 0 ? 0.03 : -0.03 });
    }
    return out;
  }, []);
  return (
    <group>
      <mesh material={mats.basketPlastic} position={[0, 0.013, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[0.2, 0.22, 0.026, 24]} />
      </mesh>
      {slats.map((s, i) => (
        <mesh key={i} material={mats.basketPlastic} position={s.pos} rotation={[0, s.rotY, s.rotZ]} castShadow receiveShadow>
          <boxGeometry args={[0.045, 0.36, 0.014]} />
        </mesh>
      ))}
      {[
        { y: 0.1, tube: 0.009 },
        { y: 0.16, tube: 0.006 },
        { y: 0.22, tube: 0.006 },
        { y: 0.3, tube: 0.009 },
      ].map((band) => (
        <mesh key={band.y} material={mats.basketBand} position={[0, band.y, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <torusGeometry args={[0.232, band.tube, 8, 36]} />
        </mesh>
      ))}
      <mesh material={mats.basketPlastic} position={[0, 0.375, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
        <torusGeometry args={[0.24, 0.02, 10, 40]} />
      </mesh>
      {[-1, 1].map((side) => (
        <mesh key={side} material={mats.basketBand} position={[side * 0.24, 0.375, 0]} rotation={[0, Math.PI / 2, 0]} castShadow>
          <torusGeometry args={[0.055, 0.011, 8, 20]} />
        </mesh>
      ))}
      {/* clothes heap: crumpled displaced-cloth lumps */}
      <mesh geometry={clothGeos.a} material={mats.clothCream} position={[0, 0.34, 0]} scale={[1.25, 0.55, 1.1]} castShadow receiveShadow />
      <mesh geometry={clothGeos.b} material={mats.clothBlue} position={[0.08, 0.36, 0.05]} scale={[1, 0.6, 1]} castShadow />
      <mesh geometry={clothGeos.c} material={mats.clothRust} position={[-0.09, 0.35, -0.04]} scale={[1, 0.6, 1]} castShadow />
      <mesh geometry={clothGeos.d} material={mats.clothSage} position={[0.02, 0.39, -0.02]} scale={[1, 0.55, 1]} castShadow />
    </group>
  );
}

/** Shirt hanging from the rail; pivot at the bar, swings about Z. */
function Shirt({
  mats,
  x,
  phase,
  frame,
  resonanceAmp,
  color,
}: {
  mats: Mats;
  x: number;
  phase: number;
  frame: number;
  resonanceAmp: number;
  color: string;
}): ReactElement {
  const sway = Math.sin(frame * 0.11 + phase) * 0.02 * (1 + resonanceAmp * 3);
  return (
    <group position={[x, 1.82, -0.42]} rotation={[0, 0, sway]}>
      <mesh material={mats.steel} position={[0, -0.025, 0]}>
        <cylinderGeometry args={[0.007, 0.007, 0.05, 8]} />
      </mesh>
      <mesh position={[0, -0.1, 0]} castShadow>
        <boxGeometry args={[0.36, 0.05, 0.035]} />
        <meshStandardMaterial color={color} roughness={0.92} bumpMap={mats.fabricBump} bumpScale={0.2} />
      </mesh>
      <mesh position={[0, -0.33, 0]} scale={[1, 1, 0.22]} castShadow>
        <cylinderGeometry args={[0.155, 0.185, 0.42, 20]} />
        <meshStandardMaterial color={color} roughness={0.92} bumpMap={mats.fabricBump} bumpScale={0.2} />
      </mesh>
      {[-1, 1].map((side) => (
        <mesh key={side} position={[side * 0.2, -0.2, 0]} rotation={[0, 0, -side * 0.25]} castShadow>
          <boxGeometry args={[0.07, 0.2, 0.03]} />
          <meshStandardMaterial color={color} roughness={0.92} bumpMap={mats.fabricBump} bumpScale={0.2} />
        </mesh>
      ))}
      {/* hanger bar under the shoulders */}
      <mesh material={mats.steelDark} position={[0, -0.115, 0]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.006, 0.006, 0.4, 8]} />
      </mesh>
    </group>
  );
}

/* ------------------------------------------------------------------ */
/* owner figure                                                        */
/* ------------------------------------------------------------------ */

const OWNER_WATCH: V3 = [1.25, 0, -0.35];
const OWNER_CHASE: V3 = [0.72, 0, 0.35];
const OWNER_DOOR: V3 = [0.66, 0, 0.72];

interface OwnerPose {
  pos: V3;
  rotY: number;
}

function ownerPoseAt(tSec: number): OwnerPose {
  const u1 = smoothstep(36, 43, tSec);
  const u2 = smoothstep(43, 45, tSec);
  let pos = mix3(OWNER_WATCH, OWNER_CHASE, u1);
  pos = mix3(pos, OWNER_DOOR, u2);
  // Watch: beside the dryer, angled toward the washer (PI-0.7); door work: PI-0.35.
  const rotY = Math.PI - 0.7 + 0.35 * u2;
  return { pos, rotY };
}

interface ArmPose {
  shoulderX: number;
  shoulderZ: number;
  elbowX: number;
}

const mixArm = (a: ArmPose, b: ArmPose, u: number): ArmPose => ({
  shoulderX: lerp(a.shoulderX, b.shoulderX, u),
  shoulderZ: lerp(a.shoulderZ, b.shoulderZ, u),
  elbowX: lerp(a.elbowX, b.elbowX, u),
});

function OwnerFigure({ state, frame, mats }: { state: MachineState; frame: number; mats: Mats }): ReactElement {
  const t = frame / 30;
  const pose = ownerPoseAt(t);

  const watch = 1 - smoothstep(35, 37, t);
  const carry = 1 - smoothstep(41, 43, t);
  const door = smoothstep(43, 45, t);
  const reach = door * clamp01(state.ownerAction * 1.3);
  const chasePulse = smoothstep(36, 40, t) * (1 - smoothstep(43, 47, t));
  const crouchAmt = clamp01(state.ownerAction + chasePulse * 0.3);

  // Arm at x=-0.21 checks its watch, then carries, then steadies the door.
  const armL = mixArm(
    mixArm(
      mixArm({ shoulderX: -0.05, shoulderZ: 0.1, elbowX: -0.25 }, { shoulderX: -0.35, shoulderZ: 0.05, elbowX: -2.05 }, watch),
      { shoulderX: -0.55, shoulderZ: 0.35, elbowX: -1.05 },
      carry * 0.55,
    ),
    { shoulderX: -0.8, shoulderZ: 0.15, elbowX: -0.5 },
    door * 0.6,
  );
  // Arm at x=+0.21 carries, then reaches for the door handle.
  const armR = mixArm(
    mixArm({ shoulderX: -0.05, shoulderZ: -0.1, elbowX: -0.25 }, { shoulderX: -0.55, shoulderZ: -0.35, elbowX: -1.05 }, carry * 0.85),
    { shoulderX: -1.35, shoulderZ: -0.05, elbowX: -0.35 },
    reach,
  );

  const torsoPitch = 0.34 * crouchAmt + 0.16 * reach;
  const headPitch = 0.28 * watch + 0.22 * crouchAmt + 0.1 * reach;

  // Jointed-leg hip height: thigh pitched -0.62c, shin net +0.23c, so the
  // vertical leg length is 0.42cos(0.62c)+0.42cos(0.23c) and the ankle stays
  // at y=0 (0.84 standing, ~0.751 at full crouch). Hips also drift back -0.10c.
  const hipY = 0.42 * Math.cos(0.62 * crouchAmt) + 0.42 * Math.cos(0.23 * crouchAmt);
  const hipZ = -0.1 * crouchAmt;
  const torsoGroupY = hipY + 0.02;

  // Basket: rests on the floor (no in-hands illusion) — at the watch spot
  // until t=41, lerping along the floor to the door-work spot during 41-44.
  const basketWatch: V3 = [0.92, 0, 0.18];
  const basketDoor: V3 = [0.85, 0, 0.85];
  const basketPos = mix3(basketWatch, basketDoor, smoothstep(41, 44, t));

  const arm = (a: ArmPose, side: 1 | -1): ReactElement => (
    <group position={[side * 0.21, 0.56, 0]} rotation={[a.shoulderX, 0, a.shoulderZ]}>
      <mesh material={mats.sweater} castShadow>
        <sphereGeometry args={[0.065, 14, 10]} />
      </mesh>
      <mesh material={mats.sweater} position={[0, -0.15, 0]} castShadow>
        <cylinderGeometry args={[0.05, 0.038, 0.3, 12]} />
      </mesh>
      <group position={[0, -0.3, 0]} rotation={[a.elbowX, 0, 0]}>
        <mesh material={mats.sweater} castShadow>
          <sphereGeometry args={[0.042, 14, 10]} />
        </mesh>
        <mesh material={mats.sweater} position={[0, -0.13, 0]} castShadow>
          <cylinderGeometry args={[0.038, 0.03, 0.26, 12]} />
        </mesh>
        {/* wrist cuff (left also carries the watch band just below it) */}
        <mesh material={mats.slate} position={[0, -0.24, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.033, 0.01, 8, 20]} />
        </mesh>
        {side < 0 && (
          <mesh material={mats.blackPlastic} position={[0, -0.245, 0]}>
            <cylinderGeometry args={[0.04, 0.04, 0.022, 14]} />
          </mesh>
        )}
        <group position={[0, -0.29, 0]}>
          <mesh material={mats.skin} scale={[0.8, 1.05, 0.55]} castShadow>
            <sphereGeometry args={[0.045, 14, 10]} />
          </mesh>
          {[-0.024, -0.008, 0.008, 0.024].map((fx) => (
            <mesh
              key={fx}
              material={mats.skin}
              position={[fx, -0.055, 0]}
              rotation={[0.5, 0, fx * 4]}
              castShadow
            >
              <capsuleGeometry args={[0.008, 0.028, 4, 8]} />
            </mesh>
          ))}
          <mesh
            material={mats.skin}
            position={[-side * 0.038, -0.025, 0.018]}
            rotation={[0.5, 0, -side * 0.6]}
            castShadow
          >
            <capsuleGeometry args={[0.008, 0.028, 4, 8]} />
          </mesh>
        </group>
      </group>
    </group>
  );

  return (
    <>
      <group position={pose.pos} rotation={[0, pose.rotY, 0]}>
        {/* jointed legs: thigh pitches forward, shin bends back, boot stays flat;
            hipY tracks leg shortening so the soles stay planted at y=0 */}
        {[-1, 1].map((side) => (
          <group key={side} position={[side * 0.095, hipY, hipZ]} rotation={[-0.62 * crouchAmt, 0, 0]}>
            <mesh material={mats.slate} position={[0, -0.21, 0]} castShadow>
              <cylinderGeometry args={[0.078, 0.055, 0.42, 14]} />
            </mesh>
            <group position={[0, -0.42, 0]} rotation={[0.85 * crouchAmt, 0, 0]}>
              <mesh material={mats.slate} castShadow>
                <sphereGeometry args={[0.052, 14, 10]} />
              </mesh>
              <mesh material={mats.slate} position={[0, -0.21, 0]} castShadow>
                <cylinderGeometry args={[0.052, 0.042, 0.42, 14]} />
              </mesh>
              <group position={[0, -0.42, 0.02]} rotation={[-0.23 * crouchAmt, 0, 0]}>
                <mesh material={mats.boot} position={[0, 0.045, 0.035]} castShadow receiveShadow>
                  <boxGeometry args={[0.095, 0.055, 0.25]} />
                </mesh>
                <mesh material={mats.boot} position={[0, 0.05, 0.16]} scale={[1, 0.72, 1.15]} castShadow>
                  <sphereGeometry args={[0.048, 14, 10]} />
                </mesh>
                <mesh material={mats.sole} position={[0, 0.01, 0.035]} receiveShadow>
                  <boxGeometry args={[0.105, 0.02, 0.26]} />
                </mesh>
              </group>
            </group>
          </group>
        ))}
        <group position={[0, torsoGroupY, 0]}>
          <group rotation={[torsoPitch, 0, 0]}>
            <mesh material={mats.slate} position={[0, 0, 0]} scale={[1.02, 1, 0.72]} castShadow>
              <cylinderGeometry args={[0.145, 0.155, 0.2, 18]} />
            </mesh>
            <mesh material={mats.sweater} position={[0, 0.3, 0]} scale={[1, 1, 0.72]} castShadow>
              <cylinderGeometry args={[0.168, 0.16, 0.5, 20]} />
            </mesh>
            {/* sweater hem covers the waist junction */}
            <mesh material={mats.sweater} position={[0, 0.07, 0]} scale={[1, 1, 0.72]} rotation={[Math.PI / 2, 0, 0]} castShadow>
              <torusGeometry args={[0.158, 0.02, 10, 28]} />
            </mesh>
            <mesh material={mats.sweater} position={[0, 0.53, 0]} scale={[1.38, 0.62, 0.74]} castShadow>
              <sphereGeometry args={[0.155, 20, 14]} />
            </mesh>
            <mesh material={mats.slate} position={[0, 0.615, 0.012]} rotation={[Math.PI / 2, 0, 0]} castShadow>
              <torusGeometry args={[0.072, 0.022, 10, 24]} />
            </mesh>
            {arm(armL, -1)}
            {arm(armR, 1)}
            <group position={[0, 0.65, 0]} rotation={[headPitch, 0, 0]}>
              <mesh material={mats.skin} position={[0, 0.02, 0]} castShadow>
                <cylinderGeometry args={[0.045, 0.05, 0.09, 10]} />
              </mesh>
              <mesh material={mats.skin} position={[0, 0.15, 0]} scale={[1, 1.08, 0.96]} castShadow>
                <sphereGeometry args={[0.11, 22, 16]} />
              </mesh>
              <mesh material={mats.skin} position={[0, 0.13, 0.105]} castShadow>
                <sphereGeometry args={[0.02, 10, 8]} />
              </mesh>
              {[-1, 1].map((side) => (
                <mesh key={`eye${side}`} position={[side * 0.042, 0.175, 0.103]} scale={[1, 1.25, 0.5]}>
                  <sphereGeometry args={[0.011, 10, 8]} />
                  <meshStandardMaterial color="#241a12" roughness={0.35} />
                </mesh>
              ))}
              {[-1, 1].map((side) => (
                <mesh
                  key={`brow${side}`}
                  material={mats.hair}
                  position={[side * 0.042, 0.198, 0.104]}
                  rotation={[0, 0, -side * 0.15]}
                >
                  <boxGeometry args={[0.032, 0.006, 0.008]} />
                </mesh>
              ))}
              {[-1, 1].map((side) => (
                <mesh key={side} material={mats.skin} position={[side * 0.108, 0.14, 0]} scale={[0.55, 1, 0.8]} castShadow>
                  <sphereGeometry args={[0.025, 10, 8]} />
                </mesh>
              ))}
              <mesh material={mats.hair} position={[0, 0.16, -0.014]} rotation={[-0.55, 0, 0]} castShadow>
                <sphereGeometry args={[0.117, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.62]} />
              </mesh>
            </group>
          </group>
        </group>
      </group>
      <group position={basketPos} rotation={[0, pose.rotY, 0]} scale={0.82}>
        <BasketMesh mats={mats} />
      </group>
    </>
  );
}

/* ------------------------------------------------------------------ */
/* washer exterior                                                     */
/* ------------------------------------------------------------------ */

function WasherExterior({
  state,
  mats,
  displayTex,
}: {
  state: MachineState;
  mats: Mats;
  displayTex: THREE.CanvasTexture;
}): ReactElement {
  const fasciaTex = useMemo(makeFasciaLabelTexture, []);
  // Sliding right panel: purely state-driven transform (depth-write off once moved).
  mats.enamelSide.opacity = 1 - state.cutaway * 0.8;
  mats.enamelSide.depthWrite = state.cutaway < 0.03;
  mats.enamelTop.opacity = 1 - state.cutaway;
  mats.enamelTop.depthWrite = state.cutaway < 0.03;

  const feetX = [-0.24, 0.24];
  const feetZ = [-0.06, -0.49];

  return (
    <group position={state.position} rotation={[state.rockX, state.rotationY, state.rockZ]}>
      {/* side / back / top panels */}
      <mesh material={mats.enamel} position={[-0.29, 0.455, -0.275]} castShadow receiveShadow>
        <boxGeometry args={[0.02, 0.79, 0.55]} />
      </mesh>
      <mesh material={mats.enamel} position={[0, 0.455, -0.54]} castShadow receiveShadow>
        <boxGeometry args={[0.6, 0.79, 0.02]} />
      </mesh>
      {/* rear connector hints (cutaway / birdseye) */}
      {[-0.18, 0.18].map((x) => (
        <mesh key={x} material={mats.steel} position={[x, 0.72, -0.545]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.016, 0.016, 0.02, 6]} />
        </mesh>
      ))}
      {/* top panel fades out with cutaway (dollhouse) so Bird's-eye sees the tub */}
      <mesh
        material={mats.enamelTop}
        position={[0, 0.84, -0.275]}
        castShadow={state.cutaway < 0.03}
        receiveShadow
      >
        <boxGeometry args={[0.6, 0.02, 0.55]} />
      </mesh>
      {/* right panel slides out with cutaway */}
      <mesh
        material={mats.enamelSide}
        position={[0.3 + state.cutaway * 0.55, 0.455, -0.275]}
        castShadow={state.cutaway < 0.03}
        receiveShadow
      >
        <boxGeometry args={[0.02, 0.79, 0.55]} />
      </mesh>

      {/* rounded front corners + top front edge (bevel read) */}
      {[-0.298, 0.298].map((x) => (
        <mesh key={x} material={mats.enamel} position={[x, 0.455, -0.002]} castShadow receiveShadow>
          <cylinderGeometry args={[0.012, 0.012, 0.79, 12]} />
        </mesh>
      ))}
      <mesh material={mats.enamel} position={[0, 0.848, -0.002]} rotation={[0, 0, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.011, 0.011, 0.6, 12]} />
      </mesh>

      {/* front frame: four boxes around the door opening (centre 0,.52 r=.23) */}
      <mesh material={mats.enamel} position={[-0.265, 0.455, -0.0125]} castShadow receiveShadow>
        <boxGeometry args={[0.07, 0.79, 0.025]} />
      </mesh>
      <mesh material={mats.enamel} position={[0.265, 0.455, -0.0125]} castShadow receiveShadow>
        <boxGeometry args={[0.07, 0.79, 0.025]} />
      </mesh>
      <mesh material={mats.enamel} position={[0, 0.175, -0.0125]} castShadow receiveShadow>
        <boxGeometry args={[0.46, 0.23, 0.025]} />
      </mesh>
      <mesh material={mats.enamel} position={[0, 0.8, -0.0125]} castShadow receiveShadow>
        <boxGeometry args={[0.46, 0.1, 0.025]} />
      </mesh>
      {/* fascia ring masks the square opening corners, hidden behind the frame boxes */}
      <mesh material={mats.enamel} position={[0, 0.52, -0.005]} receiveShadow>
        <ringGeometry args={[0.2, 0.34, 48, 1]} />
      </mesh>

      {/* kick plate + vent slits */}
      <mesh material={mats.enamelDryer} position={[0, 0.11, 0.004]} castShadow receiveShadow>
        <boxGeometry args={[0.56, 0.1, 0.012]} />
      </mesh>
      {[-0.2, -0.1, 0, 0.1, 0.2].map((x) => (
        <mesh key={x} position={[x, 0.11, 0.011]}>
          <boxGeometry args={[0.065, 0.011, 0.004]} />
          <meshStandardMaterial color="#15181a" roughness={0.9} />
        </mesh>
      ))}

      {/* panel seams: top-panel front edge + kick-plate top edge */}
      <mesh material={mats.blackPlastic} position={[0, 0.838, 0.002]}>
        <boxGeometry args={[0.58, 0.006, 0.004]} />
      </mesh>
      <mesh material={mats.steelDark} position={[0, 0.162, 0.011]}>
        <boxGeometry args={[0.56, 0.005, 0.004]} />
      </mesh>

      {/* control strip */}
      <mesh material={mats.darkPanel} position={[0, 0.7825, 0.009]} castShadow receiveShadow>
        <boxGeometry args={[0.6, 0.135, 0.02]} />
      </mesh>
      <mesh material={mats.blackPlastic} position={[-0.198, 0.7825, 0.016]}>
        <boxGeometry args={[0.195, 0.11, 0.006]} />
      </mesh>
      <mesh material={mats.drawerFace} position={[-0.198, 0.7825, 0.018]} castShadow>
        <boxGeometry args={[0.185, 0.1, 0.014]} />
      </mesh>
      {/* detergent drawer compartment grooves */}
      {[-0.26, -0.136].map((x) => (
        <mesh key={x} material={mats.blackPlastic} position={[x, 0.7825, 0.026]}>
          <boxGeometry args={[0.004, 0.085, 0.003]} />
        </mesh>
      ))}
      <mesh material={mats.steel} position={[-0.25, 0.822, 0.027]}>
        <boxGeometry args={[0.09, 0.016, 0.003]} />
      </mesh>
      <mesh material={mats.blackPlastic} position={[-0.198, 0.752, 0.027]}>
        <boxGeometry args={[0.13, 0.013, 0.008]} />
      </mesh>
      <mesh position={[0.045, 0.8, 0.02]}>
        <planeGeometry args={[0.175, 0.068]} />
        <meshBasicMaterial map={displayTex} />
      </mesh>
      {/* generic label strip on the detergent drawer face (clear of the door ring) */}
      <mesh position={[-0.198, 0.745, 0.027]}>
        <planeGeometry args={[0.17, 0.022]} />
        <meshStandardMaterial map={fasciaTex} transparent roughness={0.6} depthWrite={false} />
      </mesh>
      {[-0.02, 0.045, 0.11].map((x) => (
        <mesh key={x} material={mats.steelDark} position={[x, 0.74, 0.022]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.0105, 0.0105, 0.01, 16]} />
        </mesh>
      ))}
      <mesh position={[0.17, 0.815, 0.02]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.0035, 0.0035, 0.004, 10]} />
        <meshBasicMaterial color="#57e6c9" />
      </mesh>
      {/* dial tick ring around the program knob */}
      {[-120, -90, -60, -30, 0, 30, 60, 90, 120].map((deg) => {
        const rad = (deg * Math.PI) / 180;
        return (
          <mesh
            key={deg}
            material={mats.clothCream}
            position={[0.235 + Math.sin(rad) * 0.045, 0.79 + Math.cos(rad) * 0.045, 0.02]}
            rotation={[0, 0, -rad]}
          >
            <boxGeometry args={[0.004, 0.01, 0.003]} />
          </mesh>
        );
      })}
      <mesh material={mats.knob} position={[0.235, 0.79, 0.024]} rotation={[Math.PI / 2, 0, 0]} castShadow>
        <cylinderGeometry args={[0.031, 0.033, 0.032, 24]} />
      </mesh>
      <mesh material={mats.clothCream} position={[0.235, 0.807, 0.041]}>
        <boxGeometry args={[0.005, 0.02, 0.004]} />
      </mesh>
      {/* fascia bottom steel trim + small square buttons right of the display */}
      <mesh material={mats.steel} position={[0, 0.718, 0.02]}>
        <boxGeometry args={[0.6, 0.008, 0.004]} />
      </mesh>
      {[0.155, 0.185].map((x) => (
        <mesh key={x} material={mats.steelDark} position={[x, 0.74, 0.022]}>
          <boxGeometry args={[0.018, 0.018, 0.01]} />
        </mesh>
      ))}

      {/* bellows: static with the cabinet (visible through glass / when door opens) */}
      {[
        { z: -0.02, r: 0.218 },
        { z: -0.05, r: 0.21 },
        { z: -0.08, r: 0.202 },
      ].map((rib) => (
        <mesh key={rib.z} material={mats.bellows} position={[0, 0.52, rib.z]} scale={[1, 1, 0.8]} castShadow={false}>
          <torusGeometry args={[rib.r, 0.02, 12, 56]} />
        </mesh>
      ))}
      {/* steel retaining bands clamping the bellows folds */}
      {[
        { z: -0.035, r: 0.219 },
        { z: -0.065, r: 0.203 },
      ].map((band) => (
        <mesh key={band.z} material={mats.steelDark} position={[0, 0.52, band.z]}>
          <torusGeometry args={[band.r, 0.004, 8, 56]} />
        </mesh>
      ))}

      {/* hinge barrels: parented to the cabinet (non-rotating) at the hinge axis x=-0.23 */}
      {[0.38, 0.66].map((y) => (
        <mesh key={y} material={mats.steelDark} position={[-0.23, y, 0.01]} castShadow>
          <cylinderGeometry args={[0.014, 0.014, 0.07, 12]} />
        </mesh>
      ))}
      {/* door: hinged at the left edge x=-0.23 */}
      <group position={[-0.23, 0.52, 0.01]} rotation={[0, -state.doorOpen * 1.55, 0]}>
        <mesh material={mats.chromeRing} position={[0.23, 0, 0.01]} castShadow>
          <torusGeometry args={[0.205, 0.032, 18, 64]} />
        </mesh>
        {/* curved door glass: deep bowl bulging inward into the drum (rim r=0.34*sin(0.6)=0.192) */}
        <mesh material={mats.glass} position={[0.23, 0, 0.286]} rotation={[-Math.PI / 2, 0, 0]}>
          <sphereGeometry args={[0.34, 48, 20, 0, Math.PI * 2, 0, 0.6]} />
        </mesh>
        <mesh material={mats.steelDark} position={[0.23, 0, 0.018]} castShadow>
          <torusGeometry args={[0.192, 0.011, 10, 56]} />
        </mesh>
        <mesh material={mats.chromeRing} position={[0.23, 0, 0.014]}>
          <torusGeometry args={[0.172, 0.008, 10, 56]} />
        </mesh>
        {/* door grip recess on the latch edge */}
        <mesh material={mats.blackPlastic} position={[0.415, 0.03, 0.028]} rotation={[0, 0, -0.15]} castShadow>
          <boxGeometry args={[0.03, 0.09, 0.025]} />
        </mesh>
        <mesh material={mats.steel} position={[0.435, 0, 0.02]}>
          <boxGeometry args={[0.02, 0.05, 0.012]} />
        </mesh>
      </group>

      {/* feet */}
      {feetX.map((x) =>
        feetZ.map((z) => {
          const isFront = z > -0.2;
          return (
            <group key={`${x}:${z}`}>
              <mesh material={mats.steelDark} position={[x, 0.03, z]} castShadow>
                <cylinderGeometry args={[0.022, 0.022, 0.06, 14]} />
              </mesh>
              <mesh material={mats.rubber} position={[x, 0.004, z]} receiveShadow>
                <cylinderGeometry args={[0.035, 0.037, 0.008, 18]} />
              </mesh>
              <mesh material={mats.steel} position={[x, 0.058, z]}>
                <cylinderGeometry args={[0.026, 0.026, 0.018, 6]} />
              </mesh>
              {isFront &&
                [0.035, 0.05].map((y) => (
                  <mesh key={y} material={mats.steel} position={[x, y, z]} rotation={[Math.PI / 2, 0, 0]}>
                    <torusGeometry args={[0.023, 0.0035, 8, 20]} />
                  </mesh>
                ))}
            </group>
          );
        }),
      )}

      {/* spray bottle riding on the washer top */}
      <group
        position={[0.17, 0.85, -0.36]}
        scale={Math.max(0.001, 1 - state.cutaway)}
      >
        <mesh position={[0, 0.0625, 0]} castShadow>
          <cylinderGeometry args={[0.033, 0.036, 0.125, 18]} />
          <meshStandardMaterial color="#f3ead6" roughness={0.35} envMapIntensity={0.7} />
        </mesh>
        <mesh position={[0, 0.06, 0]}>
          <cylinderGeometry args={[0.0345, 0.0345, 0.05, 18, 1, true]} />
          <meshStandardMaterial color="#f0e6cf" roughness={0.8} />
        </mesh>
        <mesh material={mats.steelDark} position={[0, 0.14, 0]}>
          <cylinderGeometry args={[0.011, 0.015, 0.03, 12]} />
        </mesh>
        <group position={[0, 0.165, 0]}>
          <mesh position={[0.02, 0, 0]} castShadow>
            <boxGeometry args={[0.09, 0.028, 0.024]} />
            <meshStandardMaterial color="#4a545e" roughness={0.45} />
          </mesh>
          <mesh material={mats.steelDark} position={[0.075, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
            <cylinderGeometry args={[0.007, 0.007, 0.03, 10]} />
          </mesh>
          <mesh material={mats.blackPlastic} position={[-0.012, -0.037, 0]} rotation={[0, 0, -0.5]}>
            <boxGeometry args={[0.05, 0.011, 0.013]} />
          </mesh>
        </group>
      </group>
    </group>
  );
}

/* ------------------------------------------------------------------ */
/* the set                                                             */
/* ------------------------------------------------------------------ */

export function LaundrySet({ state, frame }: { state: MachineState; frame: number }): ReactElement {
  const mats = useMemo(buildMaterials, []);
  const pictureTex = useMemo(makePictureTexture, []);

  const display = useMemo(createDisplayCanvas, []);
  const displaySecond = Math.floor(state.countdownSec);
  useMemo(() => {
    drawDisplay(display, displaySecond);
  }, [display, displaySecond]);

  const towelGeo = useMemo(() => new RoundedBoxGeometry(0.27, 0.05, 0.2, 3, 0.02), []);
  const sinkCabinetGeo = useMemo(() => new RoundedBoxGeometry(0.8, 0.8, 0.48, 2, 0.015), []);
  const clockTex = useMemo(makeClockTexture, []);
  const bristleTex = useMemo(makeBristleTexture, []);
  const detergentLabelTex = useMemo(() => makeLabelTexture('WASH', '#d98a2b', '#8a5420'), []);

  const skyTex = useMemo(makeSkyTexture, []);
  const curtainGeos = useMemo(
    () => ({ left: makeCurtainGeo(0.36, 1.08, 0.7), right: makeCurtainGeo(0.26, 1.08, 2.4) }),
    [],
  );
  const canopyCentres: { p: V3; s: number }[] = [
    { p: [-0.75, 3.0, 0], s: 1.15 },
    { p: [0.65, 3.2, 0.15], s: 1.3 },
    { p: [0.1, 3.55, -0.2], s: 1.05 },
    { p: [-0.2, 2.85, 0.3], s: 0.9 },
    { p: [0.35, 2.95, -0.35], s: 0.85 },
  ];
  const gardenGeos = useMemo(
    () => ({
      foliage: displacedClothGeo(0.5, 5.1, 0.3),
      canopy: displacedClothGeo(0.8, 9.3, 0.26),
      sillPlant: displacedClothGeo(0.055, 3.3, 0.3),
      leafCard: new THREE.PlaneGeometry(0.24, 0.24),
    }),
    [],
  );
  const canopyCards = useMemo(() => {
    // v4: 55 cards per clump on an ellipsoid shell, plane normal radial
    // (canopy-normal transfer) + spin about the normal + 0.35 rad jitter tilt.
    // ~30% inner cards (radius x0.45) use material C; outer cards cycle A/B/C.
    const rng = mulberry32(2026);
    const zAxis = new THREE.Vector3(0, 0, 1);
    const cards: { pos: V3; rot: V3; scale: number; mat: number }[] = [];
    canopyCentres.forEach((c, ci) => {
      for (let i = 0; i < 55; i++) {
        const inner = rng() < 0.3;
        let radius = c.s * (0.55 + 0.45 * rng());
        if (inner) radius *= 0.45;
        const u = rng() * 2 - 1;
        const theta = rng() * Math.PI * 2;
        const rh = Math.sqrt(Math.max(0, 1 - u * u));
        const off: V3 = [rh * Math.cos(theta) * radius * 0.95, u * radius * 0.7, rh * Math.sin(theta) * radius * 0.95];
        const normal = new THREE.Vector3(off[0], off[1], off[2]);
        if (normal.lengthSq() < 1e-6) normal.set(0, 1, 0);
        normal.normalize();
        // bias card normals toward the house (+Z): through the window the tree is
        // only ever seen from inside, so house-facing clusters read filled, not edge-on
        normal.lerp(new THREE.Vector3(0, 0, 1), 0.62).normalize();
        const alignQ = new THREE.Quaternion().setFromUnitVectors(zAxis, normal);
        const spinQ = new THREE.Quaternion().setFromAxisAngle(normal, rng() * Math.PI * 2);
        // random jitter axis (seeded unit vector), tilt up to 0.35 rad
        const ju = rng() * 2 - 1;
        const jt = rng() * Math.PI * 2;
        const jrh = Math.sqrt(Math.max(0, 1 - ju * ju));
        const jitterAxis = new THREE.Vector3(jrh * Math.cos(jt), ju, jrh * Math.sin(jt));
        const jitterQ = new THREE.Quaternion().setFromAxisAngle(jitterAxis, (rng() * 2 - 1) * 0.35);
        const finalQ = jitterQ.clone().multiply(spinQ).multiply(alignQ);
        const e = new THREE.Euler().setFromQuaternion(finalQ, 'XYZ');
        cards.push({
          pos: [c.p[0] + off[0], c.p[1] + off[1], c.p[2] + off[2]] as V3,
          rot: [e.x, e.y, e.z] as V3,
          scale: 1.15 + rng() * 0.85,
          mat: inner ? 2 : (ci * 55 + i) % 3,
        });
      }
    });
    return cards;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const subBranches = useMemo(() => {
    // 9 seeded sub-branches from main-limb ends/midpoints, angled outward/up.
    const rng = mulberry32(424242);
    const bases: V3[] = [
      [-0.85, 2.75, 0],
      [0.8, 2.9, 0],
      [0, 3.1, -0.3],
      [-0.45, 2.6, 0],
      [0.4, 2.7, 0.1],
    ];
    const yAxis = new THREE.Vector3(0, 1, 0);
    return Array.from({ length: 9 }, (_, i) => {
      const base = bases[i % bases.length];
      const az = rng() * Math.PI * 2;
      const el = 0.3 + rng() * 0.7;
      const dir = new THREE.Vector3(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el)).normalize();
      const len = 0.7 + rng() * 0.4;
      const r = 0.012 + rng() * 0.013;
      const mid = new THREE.Vector3(base[0] + dir.x * len * 0.5, base[1] + dir.y * len * 0.5, base[2] + dir.z * len * 0.5);
      const q = new THREE.Quaternion().setFromUnitVectors(yAxis, dir);
      const e = new THREE.Euler().setFromQuaternion(q, 'XYZ');
      return {
        pos: [mid.x, mid.y, mid.z] as V3,
        rot: [e.x, e.y, e.z] as V3,
        len,
        rTop: r * 0.55,
        rBot: r,
      };
    });
  }, []);
  const hedgeGeo = useMemo(() => makeHedgeGeo(), []);
  const fencePales = useMemo(() => {
    const rng = mulberry32(555);
    return Array.from({ length: 30 }, (_, i) => ({ x: -3.4 + i * 0.19, h: 1.4 + rng() * 0.14 }));
  }, []);
  const flowerDots = useMemo(() => {
    const rng = mulberry32(314);
    const cols = ['#d9b26a', '#c97b8a', '#e3ddc8'];
    return Array.from({ length: 14 }, (_, i) => ({
      x: -2.9 + rng() * 4.4,
      y: 0.45 + rng() * 0.75,
      z: -3.24 + rng() * 0.08,
      c: cols[i % cols.length],
    }));
  }, []);

  const geo = useMemo(() => {
    const drainCurve = new THREE.CatmullRomCurve3(
      [
        [0.1, 0.48, -0.56],
        [0.28, 0.34, -0.578],
        [0.44, 0.42, -0.58],
        [0.53, 0.6, -0.58],
        [0.55, 0.66, -0.58],
      ].map((p) => new THREE.Vector3(p[0], p[1], p[2])),
    );
    const rings: { pos: V3; quat: [number, number, number, number] }[] = [];
    const zAxis = new THREE.Vector3(0, 0, 1);
    for (let i = 0; i < 14; i++) {
      const u = 0.06 + (i / 13) * 0.88;
      const p = drainCurve.getPointAt(u);
      const tan = drainCurve.getTangentAt(u).normalize();
      const q = new THREE.Quaternion().setFromUnitVectors(zAxis, tan);
      rings.push({ pos: [p.x, p.y, p.z], quat: [q.x, q.y, q.z, q.w] });
    }
    return {
      hoseHot: tubeGeo(
        [
          [-0.18, 0.72, -0.52],
          [-0.21, 0.6, -0.565],
          [-0.17, 0.62, -0.578],
          [-0.2, 0.42, -0.575],
          [-0.14, 0.3, -0.565],
        ],
        0.011,
      ),
      hoseCold: tubeGeo(
        [
          [0.18, 0.72, -0.52],
          [0.21, 0.6, -0.565],
          [0.17, 0.62, -0.578],
          [0.2, 0.42, -0.575],
          [0.14, 0.3, -0.565],
        ],
        0.011,
      ),
      drainHose: new THREE.TubeGeometry(drainCurve, 48, 0.017, 12, false),
      drainRings: rings,
      cord: tubeGeo(
        [
          [-0.12, 0.42, -0.56],
          [-0.22, 0.28, -0.575],
          [-0.3, 0.34, -0.58],
          [-0.36, 0.52, -0.575],
        ],
        0.008,
      ),
      sock: tubeGeo(
        [
          [0, 0, 0],
          [0.1, 0.005, 0.05],
          [0.13, 0.008, 0.14],
          [0.06, 0.004, 0.2],
        ],
        0.016,
        24,
      ),
    };
  }, []);

  const scuffSpin = Math.atan2(-(0.57 - 0.02), -0.5 - 0);
  const bottles = [
    { x: -0.42, h: 0.22, r: 0.038, c: '#7a9e8f', cap: '#33544a' },
    { x: -0.27, h: 0.17, r: 0.045, c: '#c9b48a', cap: '#6e5a38' },
    { x: -0.1, h: 0.25, r: 0.033, c: '#5f7f9e', cap: '#2e4356' },
    { x: 0.08, h: 0.15, r: 0.05, c: '#a3a38f', cap: '#55554a' },
  ] as const;
  const bottleGeos = useMemo(() => bottles.map((b) => bottleLatheGeo(b.r, b.h)), []);

  return (
    <group>
      {/* ---------------- room shell ---------------- */}
      <mesh material={mats.floor} position={[0, 0, 1.3]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[5.2, 3.8]} />
      </mesh>
      {/* back wall with a real window opening: x[-1.45,-0.55], y[0.95,2.05] */}
      <mesh material={mats.wall} position={[0, 0.475, -0.6]} receiveShadow>
        <planeGeometry args={[5.2, 0.95]} />
      </mesh>
      <mesh material={mats.wall} position={[0, 2.625, -0.6]} receiveShadow>
        <planeGeometry args={[5.2, 1.15]} />
      </mesh>
      <mesh material={mats.wall} position={[-2.025, 1.5, -0.6]} receiveShadow>
        <planeGeometry args={[1.15, 1.1]} />
      </mesh>
      <mesh material={mats.wall} position={[1.025, 1.5, -0.6]} receiveShadow>
        <planeGeometry args={[3.15, 1.1]} />
      </mesh>

      {/* ---------------- window (rear wall, left of washer) + garden ---------------- */}
      <group position={[-1.0, 1.5, -0.6]}>
        <mesh material={mats.windowFrame} position={[0, -0.575, 0.07]} castShadow receiveShadow>
          <boxGeometry args={[1.02, 0.045, 0.17]} />
        </mesh>
        <mesh material={mats.windowFrame} position={[0, 0.535, 0]} castShadow>
          <boxGeometry args={[0.98, 0.07, 0.09]} />
        </mesh>
        <mesh material={mats.windowFrame} position={[0, -0.535, 0]} castShadow>
          <boxGeometry args={[0.98, 0.07, 0.09]} />
        </mesh>
        {[-0.455, 0.455].map((x) => (
          <mesh key={x} material={mats.windowFrame} position={[x, 0, 0]} castShadow>
            <boxGeometry args={[0.07, 1.14, 0.09]} />
          </mesh>
        ))}
        {[-0.5, 0.5].map((y) => (
          <mesh key={y} material={mats.windowFrame} position={[0, y, 0.02]}>
            <boxGeometry args={[0.86, 0.04, 0.04]} />
          </mesh>
        ))}
        {[-0.43, 0.43].map((x) => (
          <mesh key={x} material={mats.windowFrame} position={[x, 0, 0.02]}>
            <boxGeometry args={[0.04, 1.0, 0.04]} />
          </mesh>
        ))}
        {/* mullions cast the window pattern into the room */}
        <mesh material={mats.windowFrame} position={[0, 0, 0.01]} castShadow>
          <boxGeometry args={[0.045, 1.06, 0.05]} />
        </mesh>
        <mesh material={mats.windowFrame} position={[0, 0, 0.01]} castShadow>
          <boxGeometry args={[0.9, 0.045, 0.05]} />
        </mesh>
        <mesh position={[0, 0, -0.02]}>
          <planeGeometry args={[0.88, 1.08]} />
          <meshStandardMaterial
            color="#cfe0e2"
            transparent
            opacity={0.1}
            roughness={0.06}
            metalness={0}
            envMapIntensity={1.6}
            depthWrite={false}
            side={THREE.DoubleSide}
          />
        </mesh>
        <mesh material={mats.steel} position={[0.38, -0.05, 0.05]}>
          <boxGeometry args={[0.025, 0.11, 0.025]} />
        </mesh>
      </group>
      {/* curtain rod + sheer panels + sill plant */}
      <mesh material={mats.steel} position={[-1.0, 2.14, -0.5]} rotation={[0, 0, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.012, 0.012, 1.3, 12]} />
      </mesh>
      {[-1.66, -0.34].map((x) => (
        <mesh key={x} material={mats.steel} position={[x, 2.14, -0.5]} castShadow>
          <sphereGeometry args={[0.026, 12, 10]} />
        </mesh>
      ))}
      <mesh geometry={curtainGeos.left} material={mats.curtain} position={[-1.36, 1.52, -0.47]} scale={[0.5, 1, 1]} receiveShadow />
      <mesh geometry={curtainGeos.right} material={mats.curtain} position={[-0.64, 1.52, -0.47]} scale={[0.62, 1, 1]} receiveShadow />
      <group position={[-1.34, 0.95, -0.48]}>
        <mesh material={mats.terracotta} position={[0, 0.035, 0]} castShadow>
          <cylinderGeometry args={[0.045, 0.034, 0.07, 16]} />
        </mesh>
        <mesh material={mats.leafDark} geometry={gardenGeos.sillPlant} position={[0, 0.13, 0]} scale={[1.15, 0.9, 1.15]} castShadow />
        <mesh material={mats.leafLight} geometry={gardenGeos.sillPlant} position={[0.045, 0.11, 0.02]} scale={[0.8, 0.7, 0.8]} castShadow />
        <mesh material={mats.leafDark} geometry={gardenGeos.sillPlant} position={[-0.04, 0.105, -0.015]} scale={[0.75, 0.65, 0.75]} castShadow />
      </group>

      {/* garden outside: sky, lawn, fence, hedge, tree */}
      <group>
        <mesh position={[-0.5, 6, -13]}>
          <planeGeometry args={[34, 18]} />
          <meshBasicMaterial map={skyTex} fog={false} />
        </mesh>
        <mesh material={mats.lawn} position={[-0.5, -0.01, -4.8]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[11, 8.4]} />
        </mesh>
        <mesh material={mats.gravel} position={[-1.0, 0.005, -2.3]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[0.75, 3.4]} />
        </mesh>
        <group position={[0, 0, -4.3]}>
          {[0.55, 1.25].map((y) => (
            <mesh key={y} material={mats.fence} position={[-0.7, y, -0.03]} receiveShadow>
              <boxGeometry args={[5.8, 0.09, 0.03]} />
            </mesh>
          ))}
          {fencePales.map((p, i) => (
            <mesh key={i} material={mats.fence} position={[p.x, p.h / 2 - 0.02, 0]} receiveShadow>
              <boxGeometry args={[0.1, p.h, 0.025]} />
            </mesh>
          ))}
        </group>
        <mesh geometry={hedgeGeo} material={mats.hedge} position={[-0.6, 0.74, -3.55]} receiveShadow />
        {flowerDots.map((f, i) => (
          <mesh key={i} position={[f.x, f.y, f.z]}>
            <sphereGeometry args={[0.032, 8, 6]} />
            <meshStandardMaterial color={f.c} roughness={0.8} />
          </mesh>
        ))}
        <group position={[-2.3, 0, -3.4]}>
          <mesh material={mats.trunk} position={[0, 0.125, 0]} receiveShadow>
            <cylinderGeometry args={[0.13, 0.22, 0.25, 10]} />
          </mesh>
          <mesh material={mats.trunk} position={[0, 1.2, 0]} rotation={[0, 0, 0.06]} receiveShadow>
            <cylinderGeometry args={[0.09, 0.15, 2.4, 10]} />
          </mesh>
          <mesh material={mats.trunk} position={[0.14, 2.35, 0]} rotation={[0.04, 0, -0.12]} receiveShadow>
            <cylinderGeometry args={[0.06, 0.09, 1.0, 10]} />
          </mesh>
          {[
            { p: [-0.45, 2.3, 0] as V3, r: [0, 0, 0.7] as V3 },
            { p: [0.4, 2.45, 0.1] as V3, r: [0.2, 0, -0.75] as V3 },
            { p: [0.05, 2.6, -0.15] as V3, r: [-0.35, 0, 0.15] as V3 },
          ].map((b, i) => (
            <mesh key={i} material={mats.trunk} position={b.p} rotation={b.r}>
              <cylinderGeometry args={[0.03, 0.055, 1.25, 8]} />
            </mesh>
          ))}
          {subBranches.map((b, i) => (
            <mesh key={`sub${i}`} material={mats.trunk} position={b.pos} rotation={b.rot}>
              <cylinderGeometry args={[b.rTop, b.rBot, b.len, 6]} />
            </mesh>
          ))}
          {/* filled canopy core (leaf-textured) under the cards: silhouette mass */}
          {canopyCentres.map((c, i) => (
            <mesh
              key={`core${i}`}
              geometry={gardenGeos.canopy}
              material={i % 2 === 0 ? mats.leafDark : mats.leafLight}
              position={c.p}
              scale={[c.s * 0.72, c.s * 0.72 * 0.82, c.s * 0.72]}
              receiveShadow
            />
          ))}
          {canopyCards.map((card, i) => (
            <mesh
              key={`card${i}`}
              geometry={gardenGeos.leafCard}
              material={card.mat === 0 ? mats.leafCard : card.mat === 1 ? mats.leafCardB : mats.leafCardC}
              position={card.pos}
              rotation={card.rot}
              scale={card.scale}
            />
          ))}
        </group>
        {[-1.35, -1.0, -0.65].map((x, i) => (
          <mesh
            key={i}
            geometry={gardenGeos.foliage}
            material={i % 2 === 0 ? mats.hedge : mats.leafLight}
            position={[x, 0.4, -1.15 - (i % 2) * 0.12]}
            scale={[0.85, 0.62, 0.85]}
            receiveShadow
          />
        ))}
      </group>
      <mesh material={mats.wall} position={[-1.5, 1.6, 0.2]} rotation={[0, Math.PI / 2, 0]} receiveShadow>
        <planeGeometry args={[1.6, 3.2]} />
      </mesh>
      <mesh material={mats.wall} position={[1.5, 1.6, 0.2]} rotation={[0, -Math.PI / 2, 0]} receiveShadow>
        <planeGeometry args={[1.6, 3.2]} />
      </mesh>
      {/* ceiling: faces down only, so Bird's-eye shots from above see through it */}
      <mesh position={[0, 2.6, 1.3]} rotation={[Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[5.2, 3.8]} />
        <meshStandardMaterial color="#ddd5c4" roughness={0.95} emissive="#4a4238" emissiveIntensity={1.15} />
      </mesh>
      {/* tungsten pendant fixture (its point light lives in Film.tsx Lights) */}
      <mesh material={mats.blackPlastic} position={[0.85, 2.52, 0.35]}>
        <cylinderGeometry args={[0.006, 0.006, 0.16, 8]} />
      </mesh>
      <mesh position={[0.85, 2.38, 0.35]}>
        <cylinderGeometry args={[0.07, 0.17, 0.14, 24, 1, true]} />
        <meshStandardMaterial color="#31404a" metalness={0.3} roughness={0.5} side={THREE.DoubleSide} envMapIntensity={0.6} />
      </mesh>
      <mesh position={[0.85, 2.33, 0.35]}>
        <sphereGeometry args={[0.028, 12, 10]} />
        <meshBasicMaterial color="#ffdfae" />
      </mesh>

      <mesh material={mats.baseboard} position={[0, 0.05, -0.591]} receiveShadow>
        <boxGeometry args={[5.2, 0.1, 0.018]} />
      </mesh>
      <mesh material={mats.baseboard} position={[-1.491, 0.05, 0.2]} receiveShadow>
        <boxGeometry args={[0.018, 0.1, 1.6]} />
      </mesh>
      <mesh material={mats.baseboard} position={[1.491, 0.05, 0.2]} receiveShadow>
        <boxGeometry args={[0.018, 0.1, 1.6]} />
      </mesh>

      {/* ghost of the washer's start footprint: floor + wall */}
      <mesh material={mats.ghostFloor} position={[0, 0.0015, -0.275]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[0.62, 0.57]} />
      </mesh>
      <mesh material={mats.ghostWall} position={[0, 0.455, -0.593]}>
        <planeGeometry args={[0.62, 0.85]} />
      </mesh>

      {/* scuff trail along the walk path */}
      {Array.from({ length: 7 }, (_, i) => {
        const u = i / 6;
        const op = clamp01(state.scuffAmount * 1.5 - i * 0.09) * 0.5;
        return (
          <mesh
            key={i}
            position={[lerp(0, -0.5, u), 0.0025 + i * 0.0004, lerp(0.02, 0.57, u)]}
            rotation={[-Math.PI / 2, 0, scuffSpin]}
          >
            <planeGeometry args={[0.2, 0.05]} />
            <meshStandardMaterial color="#2b2620" roughness={1} transparent opacity={op} depthWrite={false} />
          </mesh>
        );
      })}

      {/* ---------------- hookups on the back wall ---------------- */}
      {([-1, 1] as const).map((side) => (
        <group key={side} position={[side * 0.18, 0.72, 0]}>
          <mesh material={mats.steel} position={[0, 0, -0.594]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.03, 0.03, 0.012, 18]} />
          </mesh>
          <mesh material={mats.steel} position={[0, 0, -0.555]} rotation={[Math.PI / 2, 0, 0]} castShadow>
            <cylinderGeometry args={[0.013, 0.013, 0.075, 12]} />
          </mesh>
          <mesh material={mats.steelDark} position={[0, 0, -0.515]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.011, 0.011, 0.03, 10]} />
          </mesh>
          <mesh material={side < 0 ? mats.tapRed : mats.tapBlue} position={[0, 0, -0.5]} castShadow>
            <torusGeometry args={[0.027, 0.0065, 10, 24]} />
          </mesh>
          <mesh material={side < 0 ? mats.tapRed : mats.tapBlue} position={[0, 0, -0.5]}>
            <boxGeometry args={[0.05, 0.008, 0.008]} />
          </mesh>
          <mesh material={side < 0 ? mats.tapRed : mats.tapBlue} position={[0, 0, -0.5]}>
            <boxGeometry args={[0.008, 0.05, 0.008]} />
          </mesh>
        </group>
      ))}
      <mesh geometry={geo.hoseHot} material={mats.hoseHot} castShadow />
      <mesh geometry={geo.hoseCold} material={mats.hoseCold} castShadow />
      <mesh geometry={geo.drainHose} material={mats.drainGrey} castShadow />
      {geo.drainRings.map((ring, i) => (
        <mesh key={i} material={mats.drainGrey} position={ring.pos} quaternion={ring.quat} castShadow>
          <torusGeometry args={[0.0185, 0.0035, 8, 18]} />
        </mesh>
      ))}
      {/* standpipe + dark opening */}
      <mesh material={mats.pvc} position={[0.55, 0.35, -0.58]} castShadow receiveShadow>
        <cylinderGeometry args={[0.034, 0.034, 0.7, 18]} />
      </mesh>
      <mesh material={mats.rubber} position={[0.55, 0.702, -0.58]}>
        <cylinderGeometry args={[0.027, 0.027, 0.006, 18]} />
      </mesh>
      <mesh material={mats.pvc} position={[0.55, 0.7, -0.58]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[0.034, 0.005, 8, 24]} />
      </mesh>
      {/* power cord + outlet */}
      <mesh geometry={geo.cord} material={mats.rubber} castShadow />
      <mesh material={mats.outletWhite} position={[-0.38, 0.55, -0.588]} receiveShadow>
        <boxGeometry args={[0.09, 0.13, 0.025]} />
      </mesh>
      <mesh material={mats.steelDark} position={[-0.38, 0.55, -0.573]}>
        <boxGeometry args={[0.05, 0.07, 0.006]} />
      </mesh>
      {/* floor drain + puddle sheen */}
      <mesh material={mats.brushed} position={[0.9, 0.004, 0.4]} receiveShadow>
        <cylinderGeometry args={[0.065, 0.065, 0.008, 28]} />
      </mesh>
      <mesh material={mats.steelDark} position={[0.9, 0.009, 0.4]}>
        <cylinderGeometry args={[0.045, 0.045, 0.004, 24]} />
      </mesh>
      <mesh material={mats.steel} position={[0.9, 0.011, 0.4]}>
        <cylinderGeometry args={[0.012, 0.012, 0.005, 12]} />
      </mesh>
      <mesh material={mats.puddle} position={[0.58, 0.0035, -0.28]} rotation={[-Math.PI / 2, 0, 0]} scale={[1, 1.03, 1]}>
        <circleGeometry args={[0.3, 40]} />
      </mesh>

      {/* ---------------- utility sink under the window ---------------- */}
      <group position={[-1.0, 0, -0.36]}>
        <mesh material={mats.enamelDryer} geometry={sinkCabinetGeo} position={[0, 0.46, -0.02]} castShadow receiveShadow />
        <mesh material={mats.blackPlastic} position={[0, 0.05, 0.215]}>
          <boxGeometry args={[0.72, 0.1, 0.015]} />
        </mesh>
        {[-0.195, 0.195].map((x) => (
          <mesh key={x} material={mats.drawerFace} position={[x, 0.48, 0.225]} castShadow receiveShadow>
            <boxGeometry args={[0.36, 0.62, 0.02]} />
          </mesh>
        ))}
        {[-0.07, 0.07].map((x) => (
          <mesh key={x} material={mats.steel} position={[x, 0.73, 0.252]} rotation={[0, 0, Math.PI / 2]} castShadow>
            <cylinderGeometry args={[0.008, 0.008, 0.12, 10]} />
          </mesh>
        ))}
        <mesh material={mats.wood} position={[0, 0.88, -0.02]} castShadow receiveShadow>
          <boxGeometry args={[0.86, 0.04, 0.54]} />
        </mesh>
        <mesh material={mats.chromeRing} position={[0, 0.9, -0.02]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <torusGeometry args={[0.2, 0.016, 12, 40]} />
        </mesh>
        <mesh material={mats.steelDark} position={[0, 0.8, -0.02]}>
          <cylinderGeometry args={[0.19, 0.15, 0.18, 28]} />
        </mesh>
        <mesh material={mats.puddle} position={[0, 0.875, -0.02]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[0.175, 28]} />
        </mesh>
        {/* faucet */}
        <mesh material={mats.chromeRing} position={[0, 0.94, -0.24]} castShadow>
          <cylinderGeometry args={[0.02, 0.024, 0.08, 14]} />
        </mesh>
        <mesh material={mats.chromeRing} position={[0, 1.05, -0.24]} castShadow>
          <cylinderGeometry args={[0.014, 0.014, 0.26, 12]} />
        </mesh>
        <mesh material={mats.chromeRing} position={[0, 1.17, -0.13]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.013, 0.013, 0.22, 12]} />
        </mesh>
        <mesh material={mats.chromeRing} position={[0, 1.14, -0.03]}>
          <cylinderGeometry args={[0.017, 0.015, 0.05, 12]} />
        </mesh>
        <mesh material={mats.steel} position={[0.09, 1.12, -0.24]} rotation={[0, 0, 0.4]}>
          <boxGeometry args={[0.09, 0.015, 0.02]} />
        </mesh>
        {[
          { x: -0.07, m: mats.tapRed },
          { x: 0.07, m: mats.tapBlue },
        ].map((c) => (
          <mesh key={c.x} material={c.m} position={[c.x, 0.93, -0.24]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.02, 0.02, 0.02, 14]} />
          </mesh>
        ))}
        {/* soap dispenser, sponge, cup on the counter */}
        <group position={[-0.3, 0.9, 0.12]}>
          <mesh position={[0, 0.055, 0]} castShadow>
            <cylinderGeometry args={[0.028, 0.03, 0.11, 16]} />
            <meshStandardMaterial color="#c9852f" roughness={0.35} envMapIntensity={0.7} />
          </mesh>
          <mesh material={mats.blackPlastic} position={[0, 0.125, 0]}>
            <cylinderGeometry args={[0.009, 0.009, 0.035, 10]} />
          </mesh>
          <mesh material={mats.blackPlastic} position={[0.02, 0.142, 0]}>
            <boxGeometry args={[0.05, 0.012, 0.014]} />
          </mesh>
        </group>
        <group position={[0.28, 0.9, 0.14]} rotation={[0, 0.4, 0]}>
          <mesh position={[0, 0.015, 0]} castShadow>
            <boxGeometry args={[0.11, 0.03, 0.07]} />
            <meshStandardMaterial color="#d9b84a" roughness={0.95} bumpMap={mats.fabricBump} bumpScale={0.3} />
          </mesh>
          <mesh position={[0, 0.034, 0]}>
            <boxGeometry args={[0.11, 0.008, 0.07]} />
            <meshStandardMaterial color="#5d7d4f" roughness={1} />
          </mesh>
        </group>
        <mesh material={mats.porcelain} position={[0.34, 0.945, -0.12]} castShadow>
          <cylinderGeometry args={[0.035, 0.045, 0.09, 16]} />
        </mesh>
        {/* towel hanging on the cabinet front */}
        <group position={[-0.22, 0.79, 0.245]}>
          <mesh material={mats.towelBlue} castShadow>
            <boxGeometry args={[0.26, 0.03, 0.05]} />
          </mesh>
          <mesh material={mats.towelBlue} position={[0, -0.2, 0.014]} rotation={[0.04, 0, 0]} castShadow>
            <boxGeometry args={[0.26, 0.4, 0.018]} />
          </mesh>
          <mesh material={mats.towelCream} position={[0, -0.35, 0.018]} rotation={[0.04, 0, 0]}>
            <boxGeometry args={[0.26, 0.03, 0.02]} />
          </mesh>
        </group>
      </group>

      {/* ---------------- shelf above the washer ---------------- */}
      <mesh material={mats.wood} position={[0.12, 1.48, -0.48]} castShadow receiveShadow>
        <boxGeometry args={[1.46, 0.03, 0.24]} />
      </mesh>
      {[-0.45, 0.69].map((x) => (
        <group key={x}>
          <mesh material={mats.steelDark} position={[x, 1.375, -0.592]} castShadow>
            <boxGeometry args={[0.035, 0.2, 0.015]} />
          </mesh>
          <mesh material={mats.steelDark} position={[x, 1.458, -0.5]} castShadow>
            <boxGeometry args={[0.035, 0.015, 0.2]} />
          </mesh>
        </group>
      ))}
      {bottles.map((b, i) => (
        <group key={b.x} position={[b.x, 1.495, -0.48]}>
          <mesh geometry={bottleGeos[i]} castShadow receiveShadow>
            <meshStandardMaterial color={b.c} roughness={0.45} envMapIntensity={0.6} />
          </mesh>
          <mesh position={[0, b.h * 0.45, 0]}>
            <cylinderGeometry args={[b.r + 0.0015, b.r + 0.0015, 0.07, 20, 1, true]} />
            <meshStandardMaterial color="#efe8d6" roughness={0.85} />
          </mesh>
          <mesh position={[0, b.h + 0.015, 0]} castShadow>
            <cylinderGeometry args={[b.r * 0.55, b.r * 0.55, 0.03, 14]} />
            <meshStandardMaterial color={b.cap} roughness={0.5} />
          </mesh>
        </group>
      ))}
      {/* folded towel stack */}
      {[mats.towelCream, mats.towelBlue, mats.towelCream].map((m, i) => (
        <mesh
          key={i}
          geometry={towelGeo}
          material={m}
          position={[0.5, 1.495 + 0.025 + i * 0.05, -0.48]}
          rotation={[0, i % 2 === 0 ? 0.06 : -0.05, 0]}
          castShadow
          receiveShadow
        />
      ))}
      {/* small trailing plant at the shelf end */}
      <group position={[0.76, 1.495, -0.48]}>
        <mesh material={mats.terracotta} position={[0, 0.03, 0]} castShadow>
          <cylinderGeometry args={[0.038, 0.028, 0.06, 14]} />
        </mesh>
        <mesh material={mats.leafLight} geometry={gardenGeos.sillPlant} position={[0, 0.1, 0]} scale={[1.1, 0.85, 1.1]} castShadow />
        <mesh material={mats.leafDark} geometry={gardenGeos.sillPlant} position={[0.03, 0.075, 0.02]} scale={[0.8, 0.6, 0.8]} castShadow />
      </group>

      {/* hanging rail, right */}
      <mesh material={mats.steel} position={[1.3, 1.82, -0.42]} rotation={[0, 0, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.014, 0.014, 0.62, 14]} />
      </mesh>
      {[1.08, 1.52].map((x) => (
        <group key={x} position={[x, 1.82, 0]}>
          <mesh material={mats.steel} position={[0, 0, -0.51]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.01, 0.01, 0.18, 10]} />
          </mesh>
          <mesh material={mats.steelDark} position={[0, 0, -0.593]}>
            <boxGeometry args={[0.05, 0.09, 0.014]} />
          </mesh>
        </group>
      ))}
      <Shirt mats={mats} x={1.16} phase={0} frame={frame} resonanceAmp={state.resonanceAmp} color="#7d9bbd" />
      <Shirt mats={mats} x={1.44} phase={1.7} frame={frame} resonanceAmp={state.resonanceAmp} color="#e4d9c2" />

      {/* wall clock above the rail */}
      <group position={[0.74, 2.24, -0.58]}>
        <mesh material={mats.steelDark} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.17, 0.17, 0.035, 32]} />
        </mesh>
        <mesh position={[0, 0, 0.019]}>
          <circleGeometry args={[0.145, 32]} />
          <meshStandardMaterial map={clockTex} roughness={0.85} />
        </mesh>
        <group position={[0, 0, 0.024]} rotation={[0, 0, -0.95]}>
          <mesh material={mats.blackPlastic} position={[0, 0.038, 0]}>
            <boxGeometry args={[0.014, 0.085, 0.004]} />
          </mesh>
        </group>
        <group position={[0, 0, 0.026]} rotation={[0, 0, 2.25]}>
          <mesh material={mats.blackPlastic} position={[0, 0.055, 0]}>
            <boxGeometry args={[0.01, 0.12, 0.004]} />
          </mesh>
        </group>
        <mesh material={mats.blackPlastic} position={[0, 0, 0.028]}>
          <sphereGeometry args={[0.014, 10, 8]} />
        </mesh>
      </group>

      {/* ---------------- picture, left wall (pivot at top edge) ---------------- */}
      <mesh material={mats.steelDark} position={[-1.49, 1.85, 0.05]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.008, 0.008, 0.03, 8]} />
      </mesh>
      <group position={[-1.48, 1.81, 0.05]} rotation={[0, Math.PI / 2, 0]}>
        <group rotation={[0, 0, (-state.pictureTiltDeg * Math.PI) / 180]}>
        <mesh position={[-0.09, -0.04, 0.002]} rotation={[0, 0, 0.55]}>
          <cylinderGeometry args={[0.0018, 0.0018, 0.2, 6]} />
          <meshStandardMaterial color="#4a4034" roughness={0.8} />
        </mesh>
        <mesh position={[0.09, -0.04, 0.002]} rotation={[0, 0, -0.55]}>
          <cylinderGeometry args={[0.0018, 0.0018, 0.2, 6]} />
          <meshStandardMaterial color="#4a4034" roughness={0.8} />
        </mesh>
        <mesh position={[0, -0.31, 0]} castShadow receiveShadow>
          <boxGeometry args={[0.5, 0.62, 0.03]} />
          <meshStandardMaterial color="#5a4630" roughness={0.65} envMapIntensity={0.5} />
        </mesh>
        <mesh position={[0, -0.31, 0.017]}>
          <planeGeometry args={[0.42, 0.54]} />
          <meshStandardMaterial map={pictureTex} roughness={0.92} />
        </mesh>
        </group>
      </group>

      {/* ---------------- dryer sibling, right ---------------- */}
      <group position={[0.7, 0, 0]}>
        <mesh material={mats.enamelDryer} position={[-0.29, 0.455, -0.275]} castShadow receiveShadow>
          <boxGeometry args={[0.02, 0.79, 0.55]} />
        </mesh>
        <mesh material={mats.enamelDryer} position={[0.29, 0.455, -0.275]} castShadow receiveShadow>
          <boxGeometry args={[0.02, 0.79, 0.55]} />
        </mesh>
        <mesh material={mats.enamelDryer} position={[0, 0.455, -0.54]} castShadow receiveShadow>
          <boxGeometry args={[0.6, 0.79, 0.02]} />
        </mesh>
        <mesh material={mats.enamelDryer} position={[0, 0.84, -0.275]} castShadow receiveShadow>
          <boxGeometry args={[0.6, 0.02, 0.55]} />
        </mesh>
        <mesh material={mats.enamelDryer} position={[0, 0.455, -0.0125]} castShadow receiveShadow>
          <boxGeometry args={[0.6, 0.79, 0.025]} />
        </mesh>
        <mesh material={mats.dryerDoor} position={[0, 0.52, 0.002]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.2, 0.2, 0.025, 44]} />
        </mesh>
        <mesh material={mats.brushed} position={[0, 0.52, 0.016]} castShadow>
          <torusGeometry args={[0.2, 0.014, 12, 56]} />
        </mesh>
        <mesh material={mats.brushed} position={[0, 0.52, 0.017]} castShadow>
          <torusGeometry args={[0.15, 0.011, 10, 48]} />
        </mesh>
        <mesh material={mats.steel} position={[0, 0.52, 0.018]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.05, 0.05, 0.01, 20]} />
        </mesh>
        <mesh material={mats.brushed} position={[0, 0.52, 0.024]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.022, 0.022, 0.008, 16]} />
        </mesh>
        <mesh material={mats.darkPanel} position={[0, 0.78, 0.008]} castShadow>
          <boxGeometry args={[0.6, 0.13, 0.02]} />
        </mesh>
        <mesh material={mats.knob} position={[0.22, 0.78, 0.022]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.028, 0.03, 0.03, 20]} />
        </mesh>
        {[-0.18, -0.11].map((x) => (
          <mesh key={x} material={mats.steelDark} position={[x, 0.75, 0.02]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.01, 0.01, 0.01, 14]} />
          </mesh>
        ))}
        {[-0.24, 0.24].map((x) =>
          [-0.06, -0.49].map((z) => (
            <mesh key={`${x}:${z}`} material={mats.steelDark} position={[x, 0.03, z]} castShadow>
              <cylinderGeometry args={[0.022, 0.022, 0.06, 12]} />
            </mesh>
          )),
        )}
        {/* clothes pile on top: crumpled cloth lumps */}
        <mesh geometry={gardenGeos.foliage} material={mats.clothBlue} position={[-0.12, 0.88, -0.3]} scale={[0.3, 0.16, 0.3]} castShadow receiveShadow />
        <mesh geometry={gardenGeos.canopy} material={mats.clothCream} position={[0.05, 0.89, -0.22]} scale={[0.16, 0.09, 0.16]} castShadow />
        <mesh geometry={gardenGeos.foliage} material={mats.clothSage} position={[0.16, 0.87, -0.38]} scale={[0.24, 0.13, 0.24]} castShadow />
      </group>
      {/* lint screen leaning at the dryer's side */}
      <group position={[1.04, 0.15, 0.05]} rotation={[-0.12, 0, -0.2]}>
        <mesh material={mats.lintMesh} castShadow receiveShadow>
          <boxGeometry args={[0.24, 0.3, 0.012]} />
        </mesh>
        <mesh material={mats.steel} position={[0, 0.135, 0.008]}>
          <boxGeometry args={[0.24, 0.02, 0.006]} />
        </mesh>
        <mesh material={mats.steel} position={[0, -0.135, 0.008]}>
          <boxGeometry args={[0.24, 0.02, 0.006]} />
        </mesh>
        <mesh material={mats.blackPlastic} position={[0, 0.09, 0.009]}>
          <boxGeometry args={[0.12, 0.022, 0.005]} />
        </mesh>
      </group>

      {/* ---------------- foreground props ---------------- */}
      <group position={[-1.15, 0, 1.95]} rotation={[0, 0.4, 0]}>
        <BasketMesh mats={mats} />
      </group>
      {/* lost sock near the basket */}
      <mesh geometry={geo.sock} position={[-0.95, 0.014, 1.85]} scale={[1, 0.6, 1]} castShadow>
        <meshStandardMaterial color="#7d8aa0" roughness={0.95} />
      </mesh>
      {/* broom leaning on the left wall, beside the sink */}
      <group position={[-1.44, 0, 0.3]} rotation={[0, 0, 0.16]}>
        <mesh material={mats.wood} position={[0, 0.72, 0]} castShadow>
          <cylinderGeometry args={[0.014, 0.014, 1.44, 10]} />
        </mesh>
        <mesh position={[0, 0.1, 0]} castShadow>
          <boxGeometry args={[0.16, 0.07, 0.05]} />
          <meshStandardMaterial color="#6e5a40" roughness={0.8} />
        </mesh>
        <mesh position={[0, 0.03, 0]} receiveShadow>
          <boxGeometry args={[0.17, 0.09, 0.055]} />
          <meshStandardMaterial map={bristleTex} bumpMap={bristleTex} bumpScale={0.4} roughness={1} />
        </mesh>
      </group>
      {/* detergent bottle, floor right of the washer */}
      <group position={[0.55, 0, 0.35]} rotation={[0, -Math.PI / 2, 0]}>
        <mesh position={[0, 0.095, 0]} castShadow receiveShadow>
          <cylinderGeometry args={[0.055, 0.058, 0.19, 20]} />
          <meshStandardMaterial color="#f3ead6" roughness={0.4} envMapIntensity={0.6} />
        </mesh>
        <mesh position={[0, 0.1, 0]}>
          <cylinderGeometry args={[0.0575, 0.0575, 0.048, 20, 1, true]} />
          <meshStandardMaterial map={detergentLabelTex} color="#ffffff" roughness={0.55} />
        </mesh>
        <mesh position={[0, 0.207, 0]} castShadow>
          <cylinderGeometry args={[0.022, 0.055, 0.035, 20]} />
          <meshStandardMaterial color="#f3ead6" roughness={0.4} envMapIntensity={0.6} />
        </mesh>
        <mesh position={[0, 0.235, 0]}>
          <cylinderGeometry args={[0.02, 0.02, 0.03, 14]} />
          <meshStandardMaterial color="#4a545e" roughness={0.5} />
        </mesh>
        <mesh position={[0, 0.265, 0]} castShadow>
          <cylinderGeometry args={[0.027, 0.027, 0.04, 16]} />
          <meshStandardMaterial color="#4a545e" roughness={0.5} />
        </mesh>
      </group>

      {/* folded ironing board leaning on the left wall, angled into the room */}
      <group position={[-1.38, 0, 0.8]} rotation={[0, Math.PI / 2 - 0.4, 0]}>
        <group position={[0, 0.68, 0]} rotation={[-0.13, 0, 0]}>
          <mesh position={[0, 0, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.34, 1.28, 0.035]} />
            <meshStandardMaterial color="#9fb6c4" roughness={1} bumpMap={mats.fabricBump} bumpScale={0.25} />
          </mesh>
          <mesh position={[0, 0, 0.02]}>
            <boxGeometry args={[0.28, 1.16, 0.008]} />
            <meshStandardMaterial color="#c3d2dd" roughness={1} bumpMap={mats.fabricBump} bumpScale={0.2} />
          </mesh>
          {[-0.35, 0.35].map((y) => (
            <mesh key={y} material={mats.steelDark} position={[0, y, 0.028]}>
              <boxGeometry args={[0.3, 0.025, 0.006]} />
            </mesh>
          ))}
          {[-0.1, 0.1].map((x) => (
            <mesh key={x} material={mats.steelDark} position={[x, -0.05, -0.035]}>
              <boxGeometry args={[0.03, 0.95, 0.02]} />
            </mesh>
          ))}
        </group>
      </group>

      {/* mop bucket, right foreground */}
      <group position={[1.18, 0, 1.05]} rotation={[0, -0.5, 0]}>
        <mesh position={[0, 0.15, 0]} castShadow receiveShadow>
          <cylinderGeometry args={[0.17, 0.13, 0.3, 20]} />
          <meshStandardMaterial color="#b8a24a" roughness={0.6} envMapIntensity={0.5} />
        </mesh>
        <mesh position={[0, 0.3, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <torusGeometry args={[0.17, 0.012, 10, 28]} />
          <meshStandardMaterial color="#b8a24a" roughness={0.6} />
        </mesh>
        <mesh material={mats.blackPlastic} position={[0, 0.38, -0.06]} castShadow>
          <boxGeometry args={[0.24, 0.18, 0.16]} />
        </mesh>
        <mesh material={mats.steel} position={[0, 0.52, -0.06]} rotation={[0.5, 0, 0]}>
          <cylinderGeometry args={[0.009, 0.009, 0.22, 10]} />
        </mesh>
        <mesh material={mats.wood} position={[0.17, 0.78, 0.02]} rotation={[0, 0, 0.38]} castShadow>
          <cylinderGeometry args={[0.013, 0.013, 1.3, 10]} />
        </mesh>
        <mesh material={mats.clothCream} position={[0.42, 0.2, 0.02]} rotation={[0, 0, 0.38]} castShadow>
          <boxGeometry args={[0.09, 0.18, 0.05]} />
        </mesh>
        {[
          [-0.12, -0.08],
          [0.12, -0.08],
          [-0.12, 0.08],
          [0.12, 0.08],
        ].map(([x, z]) => (
          <mesh key={`${x}:${z}`} material={mats.rubber} position={[x, 0.025, z]}>
            <sphereGeometry args={[0.028, 10, 8]} />
          </mesh>
        ))}
      </group>

      {/* ---------------- washer + owner ---------------- */}
      <WasherExterior state={state} mats={mats} displayTex={display.tex} />
      <OwnerFigure state={state} frame={frame} mats={mats} />
    </group>
  );
}
