/**
 * probes.ts — SH L2 irradiance probe helpers for the baked laundry room.
 *
 * Data: `probes_sh_l2.json` (125 probes, 5x5x5 free-air grid in front of the
 * fixtures), real SH L2 radiance in three.js SphericalHarmonics3 basis order
 * (Y00, Y1-1, Y10, Y11, Y2-2, Y2-1, Y20, Y21, Y22). Irradiance convolution:
 *   E(n) = sum_lm A_l * sh[lm] * Y_lm(n)
 *   A0 = pi, A1 = 2*pi/3, A2 = pi/4
 * Outgoing diffuse radiance = albedo/pi * E(n) (deterministic, no raytracing).
 */
import type { Vec3 } from '../types';

export type Sh9 = readonly (readonly [number, number, number])[];
export type IrradianceRGB = [number, number, number];

export interface Probe {
  index: number;
  grid: [number, number, number];
  pos: Vec3;
  sh: Sh9;
}

export interface ProbeBake {
  format: string;
  grid: { x: number[]; y: number[]; z: number[] };
  probes: Probe[];
}

const SH_C0 = 0.28209479177387814;
const SH_C1 = 0.4886025119029199;
const SH_C2 = 1.0925484305920792;
const SH_C3 = 0.31539156525252005;
const SH_C4 = 0.5462742152960396;
const A0 = Math.PI;
const A1 = (2 * Math.PI) / 3;
const A2 = Math.PI / 4;

/** Irradiance E(n) for one probe SH (3 float combos in, [r,g,b] out). */
export function evalSH(sh: Sh9, nx: number, ny: number, nz: number): IrradianceRGB {
  const b0 = SH_C0;
  const b1 = SH_C1 * ny;
  const b2 = SH_C1 * nz;
  const b3 = SH_C1 * nx;
  const b4 = SH_C2 * nx * ny;
  const b5 = SH_C2 * ny * nz;
  const b6 = SH_C3 * (3 * nz * nz - 1);
  const b7 = SH_C2 * nx * nz;
  const b8 = SH_C4 * (nx * nx - ny * ny);
  const e: IrradianceRGB = [0, 0, 0];
  const terms = [b0, b1, b2, b3, b4, b5, b6, b7, b8];
  const weights = [A0, A1, A1, A1, A2, A2, A2, A2, A2];
  for (let k = 0; k < 9; k++) {
    const w = terms[k] * weights[k];
    const c = sh[k];
    e[0] += w * c[0];
    e[1] += w * c[1];
    e[2] += w * c[2];
  }
  return e;
}

function bracket(arr: readonly number[], v: number): { i0: number; i1: number; w: number } {
  if (v <= arr[0]) return { i0: 0, i1: 0, w: 0 };
  const last = arr.length - 1;
  if (v >= arr[last]) return { i0: last, i1: last, w: 0 };
  for (let i = 0; i < last; i++) {
    if (v >= arr[i] && v <= arr[i + 1]) {
      const span = arr[i + 1] - arr[i];
      return { i0: i, i1: i + 1, w: span > 1e-9 ? (v - arr[i]) / span : 0 };
    }
  }
  return { i0: last, i1: last, w: 0 };
}

/**
 * Trilinearly interpolated probe irradiance at a world point for a normal.
 * Points outside the probe grid clamp to the nearest probe cell.
 */
export function sampleProbeIrradiance(
  bake: ProbeBake,
  p: Vec3,
  n: Vec3,
  out: IrradianceRGB = [0, 0, 0],
): IrradianceRGB {
  const { x, y, z } = bake.grid;
  const bx = bracket(x, p[0]);
  const by = bracket(y, p[1]);
  const bz = bracket(z, p[2]);
  const lookup = (gx: number, gy: number, gz: number): Probe | undefined =>
    bake.probes.find((q) => q.grid[0] === gx && q.grid[1] === gy && q.grid[2] === gz);
  out[0] = 0;
  out[1] = 0;
  out[2] = 0;
  const len = Math.hypot(n[0], n[1], n[2]) || 1;
  const nx = n[0] / len;
  const ny = n[1] / len;
  const nz = n[2] / len;
  for (let ix = 0; ix < 2; ix++) {
    const gx = ix === 0 ? bx.i0 : bx.i1;
    const wx = ix === 0 ? 1 - bx.w : bx.w;
    for (let iy = 0; iy < 2; iy++) {
      const gy = iy === 0 ? by.i0 : by.i1;
      const wy = iy === 0 ? 1 - by.w : by.w;
      for (let iz = 0; iz < 2; iz++) {
        const gz = iz === 0 ? bz.i0 : bz.i1;
        const wz = iz === 0 ? 1 - bz.w : bz.w;
        const w = wx * wy * wz;
        if (w <= 0) continue;
        const pr = lookup(gx, gy, gz);
        if (!pr) continue;
        const e = evalSH(pr.sh, nx, ny, nz);
        out[0] += e[0] * w;
        out[1] += e[1] * w;
        out[2] += e[2] * w;
      }
    }
  }
  return out;
}
