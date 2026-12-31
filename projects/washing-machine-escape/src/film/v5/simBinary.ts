/**
 * simBinary.ts — parser + deterministic sampler for the Film 001 cloth/water
 * bakes (FCWAT001 legacy, FCWAT002 pattern garments). Pure TS (no three /
 * remotion / DOM) so it can be unit-tested from Node and reused in any renderer.
 *
 * Coordinate conventions
 * ----------------------
 * SIM WORLD (what the binaries store):
 *   axis = +X through the drum centre, gravity = -Y, +Z lateral.
 *   Sim point at drum angle a (rad), radius rho, axial x:
 *     sim = (x, -rho*cos(a), -rho*sin(a))         a=0 is the drum bottom.
 *   Lifters at sim angle base[k] + phi(frame). The +X end wall is the fixed
 *   glass door (low friction, zero surface velocity); -X is the drum back.
 *   Water cell (i,j): a = i*2pi/na, x = -halfLength + (j+0.5)*2*halfLength/nx,
 *   surface radius R - h. (u,v) = (+alpha, +axial) tangential velocities, m/s.
 *
 * DRUM-LOCAL (what ClothWaterV5 renders in, matching Film 001 washer-local):
 *   origin = drum centre, drum axis = +Z, glass door at +Z, +Y up, +X = screen
 *   right seen from the door. Metres. Mapping (a proper rotation, rot Y by
 *   -90deg, det +1):   local = (-sim.z, sim.y, sim.x)
 *   so local = (rho*sin(a), -rho*cos(a), x): a=0 bottom, a=pi/2 right.
 *
 * Place the component inside the washer cabinet / TubGroup at the drum centre
 * (Film 001 v4: C = (0, 0.52, -0.30)) WITHOUT putting it in the spinning drum
 * group: gravity and drum rotation are already baked into the frames.
 */

export const SIM_FPS = 30;
/** Baked loop length in frames. Frame 240 is the seam duplicate of frame 0. */
export const SIM_LOOP_FRAMES = 240;

export type SimFormat = 'FCWAT001' | 'FCWAT002';
export type SimPattern = 'rect' | 'tee' | 'trousers';

export interface SimGarment {
  index: number;
  name: string;
  vertexCount: number;
  triangleCount: number;
  sigmaDry: number;
  waterCap: number;
  tSolid: number;
  /** 3 * triangleCount static vertex indices (triangles). */
  indices: Uint32Array;
  /** 2 * vertexCount UVs. v2: file UVs (isotropic planar, [0,1]); v1: grid rest UVs. */
  uv: Float32Array;
  uvSource: 'file' | 'grid';
  /** v1 grid dims (row-major y*nx+x, rest x axial, rest y tangential). */
  grid?: { nx: number; ny: number };
  /** v2 rest positions (x, 0, y) in metres; absent for v1. */
  rest?: Float32Array;
  pattern: SimPattern;
}

export interface SimClothFrame {
  pos: Float32Array; // 3V, sim world
  nrm: Float32Array; // 3V, sim world
  wet: Float32Array; // V, 0..1
}

export interface SimWaterFrame {
  h: Float32Array; // na*nx, depth m, row-major i*nx+j
  u: Float32Array; // na*nx, +alpha tangential velocity m/s
  v: Float32Array; // na*nx, +axial velocity m/s
  /** v2 only: na*nx*3 world-space surface normals (inward into drum air). */
  n: Float32Array | null;
}

export interface SimFrameView {
  index: number;
  time: number;
  phi: number;
  omega: number;
  cloths: SimClothFrame[];
  water: SimWaterFrame;
}

export interface SimBake {
  format: SimFormat;
  version: number;
  fps: number;
  frameCount: number;
  garmentCount: number;
  waterNa: number;
  waterNx: number;
  loopClosed: boolean;
  rawFlags: number;
  drumRadius: number;
  drumHalfLength: number;
  lifterHeight: number;
  lifterHalfThickness: number;
  /** Three lifter base angles in sim radians (v1 default pi/3, pi, 5pi/3). */
  lifterBase: [number, number, number];
  gravity: number;
  rhoWater: number;
  garments: SimGarment[];
  frames: SimFrameView[];
  totalVertices: number;
  byteLength: number;
}

/* ------------------------------------------------------------------ */
/* parsing                                                             */
/* ------------------------------------------------------------------ */

function decodeName(bytes: Uint8Array, off: number, len: number): string {
  return new TextDecoder('utf-8').decode(bytes.subarray(off, off + len));
}

function inferPattern(name: string): SimPattern {
  if (name === 'trousers' || name === 'jeans') return 'trousers';
  if (name === 'shirt_a' || name === 'shirt_b' || name === 'sweatshirt') return 'tee';
  return 'rect';
}

/**
 * FCWAT001/002 strings/tables have no padding, so payloads are NOT guaranteed
 * 4-byte aligned. Use zero-copy views when aligned, else copy via DataView.
 */
function f32View(buffer: ArrayBuffer, off: number, count: number): Float32Array {
  if (off % 4 === 0) return new Float32Array(buffer, off, count);
  const out = new Float32Array(count);
  const dv = new DataView(buffer, off, count * 4);
  for (let i = 0; i < count; i++) out[i] = dv.getFloat32(i * 4, true);
  return out;
}

function u32View(buffer: ArrayBuffer, off: number, count: number): Uint32Array {
  if (off % 4 === 0) return new Uint32Array(buffer, off, count);
  const out = new Uint32Array(count);
  const dv = new DataView(buffer, off, count * 4);
  for (let i = 0; i < count; i++) out[i] = dv.getUint32(i * 4, true);
  return out;
}

export function parseSimBinary(buffer: ArrayBuffer): SimBake {
  const bytes = new Uint8Array(buffer);
  if (bytes.byteLength < 80) throw new Error('simBinary: buffer too small');
  const dv = new DataView(buffer);
  let magic = '';
  for (let i = 0; i < 8; i++) magic += String.fromCharCode(bytes[i]);
  if (magic !== 'FCWAT001' && magic !== 'FCWAT002') {
    throw new Error(`simBinary: bad magic "${magic}" (expected FCWAT001/FCWAT002)`);
  }
  const format = magic as SimFormat;
  const v2 = format === 'FCWAT002';
  let off = 8;

  const version = dv.getUint32(off, true); off += 4;
  const fps = dv.getUint32(off, true); off += 4;
  const frameCount = dv.getUint32(off, true); off += 4;
  const garmentCount = dv.getUint32(off, true); off += 4;
  const waterNa = dv.getUint32(off, true); off += 4;
  const waterNx = dv.getUint32(off, true); off += 4;
  let rawFlags = 0;
  let drumRadius: number, drumHalfLength: number, lifterHeight: number, lifterHalfThickness: number;
  let lifterBase: [number, number, number] = [Math.PI / 3, Math.PI, (5 * Math.PI) / 3];
  let gravity = 9.81;
  let rhoWater = 1000;
  if (v2) {
    rawFlags = dv.getUint32(off, true); off += 4;
    off += 4; // reserved
    drumRadius = dv.getFloat32(off, true); off += 4;
    drumHalfLength = dv.getFloat32(off, true); off += 4;
    lifterHeight = dv.getFloat32(off, true); off += 4;
    lifterHalfThickness = dv.getFloat32(off, true); off += 4;
    lifterBase = [
      dv.getFloat32(off, true),
      dv.getFloat32(off + 4, true),
      dv.getFloat32(off + 8, true),
    ];
    off += 12;
    gravity = dv.getFloat32(off, true); off += 4;
    rhoWater = dv.getFloat32(off, true); off += 4;
  } else {
    drumRadius = dv.getFloat32(off, true); off += 4;
    drumHalfLength = dv.getFloat32(off, true); off += 4;
    lifterHeight = dv.getFloat32(off, true); off += 4;
    lifterHalfThickness = dv.getFloat32(off, true); off += 4;
    rawFlags = dv.getUint32(off, true); off += 4;
    off += 4; // reserved
  }
  if (fps !== SIM_FPS) throw new Error(`simBinary: expected ${SIM_FPS} fps, got ${fps}`);

  const garments: SimGarment[] = [];
  for (let gi = 0; gi < garmentCount; gi++) {
    const nameLen = dv.getUint32(off, true); off += 4;
    const name = decodeName(bytes, off, nameLen); off += nameLen;
    let nx = 0;
    let ny = 0;
    let vertexCount: number, triangleCount: number;
    if (v2) {
      vertexCount = dv.getUint32(off, true); off += 4;
      triangleCount = dv.getUint32(off, true); off += 4;
    } else {
      nx = dv.getUint32(off, true); off += 4;
      ny = dv.getUint32(off, true); off += 4;
      vertexCount = dv.getUint32(off, true); off += 4;
      triangleCount = dv.getUint32(off, true); off += 4;
    }
    const sigmaDry = dv.getFloat32(off, true); off += 4;
    const waterCap = dv.getFloat32(off, true); off += 4;
    const tSolid = dv.getFloat32(off, true); off += 4;
    let rest: Float32Array | undefined;
    let uv: Float32Array;
    let uvSource: 'file' | 'grid';
    if (v2) {
      rest = f32View(buffer, off, vertexCount * 3); off += vertexCount * 12;
      uv = f32View(buffer, off, vertexCount * 2); off += vertexCount * 8;
      uvSource = 'file';
    } else {
      // v1 has no UVs: grid rest UVs from row-major vertex order (y*nx+x).
      uv = new Float32Array(vertexCount * 2);
      for (let y = 0; y < ny; y++) {
        for (let x = 0; x < nx; x++) {
          const k = 2 * (y * nx + x);
          uv[k] = nx > 1 ? x / (nx - 1) : 0;
          uv[k + 1] = ny > 1 ? y / (ny - 1) : 0;
        }
      }
      uvSource = 'grid';
    }
    const indices = u32View(buffer, off, triangleCount * 3); off += triangleCount * 12;
    garments.push({
      index: gi,
      name,
      vertexCount,
      triangleCount,
      sigmaDry,
      waterCap,
      tSolid,
      indices,
      uv,
      uvSource,
      grid: v2 ? undefined : { nx, ny },
      rest,
      pattern: inferPattern(name),
    });
  }

  // Directory (24 bytes/entry): u64 frame_offset, f32 time, phi, omega, 4 pad.
  const dirOff = off;
  const dirTime = new Float32Array(frameCount);
  const dirPhi = new Float32Array(frameCount);
  const dirOmega = new Float32Array(frameCount);
  const dirFrameOff = new Float64Array(frameCount);
  off += frameCount * 24;
  for (let f = 0; f < frameCount; f++) {
    const p = dirOff + f * 24;
    dirFrameOff[f] = Number(dv.getBigUint64(p, true));
    dirTime[f] = dv.getFloat32(p + 8, true);
    dirPhi[f] = dv.getFloat32(p + 12, true);
    dirOmega[f] = dv.getFloat32(p + 16, true);
  }

  // Per-frame views (zero-copy typed array views over the binary).
  const cellCount = waterNa * waterNx;
  const frames: SimFrameView[] = [];
  let totalVertices = 0;
  for (const g of garments) totalVertices += g.vertexCount;
  const minFrameBytes =
    totalVertices * 28 + cellCount * 12 + (v2 ? cellCount * 12 : 0);
  for (let f = 0; f < frameCount; f++) {
    const base = dirFrameOff[f];
    if (base + minFrameBytes > buffer.byteLength) {
      throw new Error(`simBinary: frame ${f} at ${base} exceeds file (${buffer.byteLength})`);
    }
    let p = base;
    const cloths: SimClothFrame[] = [];
    for (const g of garments) {
      const vc = g.vertexCount;
      const pos = f32View(buffer, p, vc * 3); p += vc * 12;
      const nrm = f32View(buffer, p, vc * 3); p += vc * 12;
      const wet = f32View(buffer, p, vc); p += vc * 4;
      cloths.push({ pos, nrm, wet });
    }
    const h = f32View(buffer, p, cellCount); p += cellCount * 4;
    const u = f32View(buffer, p, cellCount); p += cellCount * 4;
    const v = f32View(buffer, p, cellCount); p += cellCount * 4;
    let n: Float32Array | null = null;
    if (v2) {
      n = f32View(buffer, p, cellCount * 3); p += cellCount * 12;
    }
    frames.push({
      index: f,
      time: dirTime[f],
      phi: dirPhi[f],
      omega: dirOmega[f],
      cloths,
      water: { h, u, v, n },
    });
  }

  const loopClosed = (rawFlags & 1) === 1;
  return {
    format,
    version,
    fps,
    frameCount,
    garmentCount,
    waterNa,
    waterNx,
    loopClosed,
    rawFlags,
    drumRadius,
    drumHalfLength,
    lifterHeight,
    lifterHalfThickness,
    lifterBase,
    gravity,
    rhoWater,
    garments,
    frames,
    totalVertices,
    byteLength: bytes.byteLength,
  };
}

/* ------------------------------------------------------------------ */
/* deterministic frame mapping + sampling                              */
/* ------------------------------------------------------------------ */

export interface LoopOptions {
  /** Film-global frame at which the bake window starts (default 0). */
  startFrame?: number;
  /** First bake frame of the playback window (inclusive, default 0). */
  bakeIn?: number;
  /** One-past-last bake frame of the window (exclusive).
   *  Default: 240 for a loop-closed bake (frame 240 == frame 0), else frameCount. */
  bakeOut?: number;
  /** Bake frames per film frame (default 1). */
  rate?: number;
  /** Extra offset in bake frames added before wrapping/clamping (default 0). */
  frameOffset?: number;
  /** 'loop' wraps inside the window; 'clamp' holds the end frames.
   *  Default: 'loop' if the bake is loop-closed, else 'clamp'. */
  mode?: 'loop' | 'clamp';
}

export interface LoopSample {
  /** Position inside the window in bake frames (wrapped or clamped). */
  k: number;
  /** Bake frame indices to blend (absolute 0..frameCount-1). */
  fa: number;
  fb: number;
  /** Blend weight for fb, 0..1. 0 at integer film frames. */
  blend: number;
  /** Drum angle (rad, wrapped to [0, 2pi)) interpolated shortest-arc. */
  drumAngle: number;
  omega: number;
  time: number;
  mode: 'loop' | 'clamp';
  bakeIn: number;
  bakeOut: number;
}

const TAU = Math.PI * 2;

export function wrapAnglePositive(a: number): number {
  const r = a % TAU;
  return r < 0 ? r + TAU : r;
}

/** Shortest-arc interpolated drum angle between two baked frames. */
export function interpolateDrumAngle(phiA: number, phiB: number, blend: number): number {
  const a = wrapAnglePositive(phiA);
  let d = wrapAnglePositive(phiB) - a;
  if (d > Math.PI) d -= TAU;
  if (d < -Math.PI) d += TAU;
  return wrapAnglePositive(a + d * blend);
}

/**
 * Pure mapping from a film-global frame to baked frame pair + blend + drum pose.
 * At integer frames with default rate the blend is 0 (exact baked frame).
 */
export function sampleLoop(bake: SimBake, frame: number, opts: LoopOptions = {}): LoopSample {
  const startFrame = opts.startFrame ?? 0;
  const bakeIn = opts.bakeIn ?? 0;
  const loopMode = (opts.mode ?? (bake.loopClosed ? 'loop' : 'clamp')) === 'loop';
  const bakeOut = Math.min(opts.bakeOut ?? (bake.loopClosed ? Math.min(SIM_LOOP_FRAMES, bake.frameCount) : bake.frameCount), bake.frameCount);
  const len = bakeOut - bakeIn;
  if (bakeIn < 0 || len < 1 || bakeOut > bake.frameCount) {
    throw new Error(`sampleLoop: bad window [${bakeIn}, ${bakeOut}) for frameCount ${bake.frameCount}`);
  }
  const rate = opts.rate ?? 1;
  const local = (frame - startFrame) * rate + (opts.frameOffset ?? 0);
  let k: number;
  let a: number;
  let b: number;
  if (loopMode) {
    k = ((local % len) + len) % len;
    // Guard float noise just below an integer boundary.
    const nearest = Math.round(k);
    if (Math.abs(k - nearest) < 1e-6) k = nearest % len;
    a = Math.floor(k);
    b = (a + 1) % len;
    if (k >= len) { k = 0; a = 0; b = len > 1 ? 1 : 0; }
  } else {
    k = Math.min(Math.max(local, 0), len - 1);
    const nearest = Math.round(k);
    if (Math.abs(k - nearest) < 1e-6) k = nearest;
    a = Math.floor(k);
    if (a >= len - 1) { a = len - 1; b = a; k = len - 1; }
    else b = a + 1;
  }
  const blend = b === a ? 0 : Math.min(Math.max(k - a, 0), 1);
  const fa = bakeIn + a;
  const fb = bakeIn + b;
  const fA = bake.frames[fa];
  const fB = bake.frames[fb];
  const drumAngle = interpolateDrumAngle(fA.phi, fB.phi, blend);
  const omega = fA.omega + (fB.omega - fA.omega) * blend;
  let time = fA.time + (fB.time - fA.time) * blend;
  // Loop seam: time of frame 0 is 0 while frame 239 is ~7.967; unwrap forward.
  if (loopMode && fb === bakeIn && blend > 0 && fB.time < fA.time) {
    const period = fA.time + (fA.time - (bake.frames[Math.max(fa - 1, 0)].time || 0)) - fB.time;
    time = fA.time + blend * period;
  }
  return { k, fa, fb, blend, drumAngle, omega, time, mode: loopMode ? 'loop' : 'clamp', bakeIn, bakeOut };
}

/**
 * Lerp one cloth vertex (positions + normals + wetness) from two frames into
 * drum-local coordinates. dstPos/dstNrm lengths 3*V, dstWet V (wetA/wetB).
 * Pure float math, no allocations. Normal is renormalised.
 */
export function sampleGarmentInto(
  bake: SimBake,
  garmentIndex: number,
  fa: number,
  fb: number,
  blend: number,
  dstPos: Float32Array,
  dstNrm: Float32Array,
  dstWet: Float32Array,
): number {
  const vc = bake.garments[garmentIndex].vertexCount;
  const A = bake.frames[fa].cloths[garmentIndex];
  const B = bake.frames[fb].cloths[garmentIndex];
  const wA = blend;
  const wB = 1 - blend;
  const ap = A.pos, bp = B.pos;
  const an = A.nrm, bn = B.nrm;
  const aw = A.wet, bw = B.wet;
  let meanWet = 0;
  for (let i = 0; i < vc; i++) {
    const i3 = i * 3;
    // sim (x,y,z) -> drum-local (-z, y, x); blended on the fly.
    dstPos[i3] = -(ap[i3 + 2] * wB + bp[i3 + 2] * wA);
    dstPos[i3 + 1] = ap[i3 + 1] * wB + bp[i3 + 1] * wA;
    dstPos[i3 + 2] = ap[i3] * wB + bp[i3] * wA;
    let nx = -(an[i3 + 2] * wB + bn[i3 + 2] * wA);
    let ny = an[i3 + 1] * wB + bn[i3 + 1] * wA;
    let nz = an[i3] * wB + bn[i3] * wA;
    const l = Math.hypot(nx, ny, nz) || 1;
    const inv = 1 / l;
    dstNrm[i3] = nx * inv;
    dstNrm[i3 + 1] = ny * inv;
    dstNrm[i3 + 2] = nz * inv;
    const w = aw[i] * wB + bw[i] * wA;
    dstWet[i] = w;
    meanWet += w;
  }
  return meanWet / Math.max(vc, 1);
}

/** Fallback smooth normals from geometry (used only if a bake has zero normals). */
export function computeSmoothNormals(
  pos: Float32Array,
  indices: Uint32Array,
  out: Float32Array,
): void {
  out.fill(0);
  for (let t = 0; t < indices.length; t += 3) {
    const a = indices[t] * 3, b = indices[t + 1] * 3, c = indices[t + 2] * 3;
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2];
    const vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    out[a] += nx; out[a + 1] += ny; out[a + 2] += nz;
    out[b] += nx; out[b + 1] += ny; out[b + 2] += nz;
    out[c] += nx; out[c + 1] += ny; out[c + 2] += nz;
  }
  for (let i = 0; i < out.length; i += 3) {
    const l = Math.hypot(out[i], out[i + 1], out[i + 2]) || 1;
    out[i] /= l; out[i + 1] /= l; out[i + 2] /= l;
  }
}

export const SIM_ASSETS = {
  v1: 'assets/sim/cloth_water.bin',
  v2: 'assets/sim/cloth_water_v2.bin',
} as const;
