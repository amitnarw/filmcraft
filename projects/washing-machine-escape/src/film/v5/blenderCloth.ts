/**
 * blenderCloth.ts — parser + frame sampler for the FCBLT001 Blender Cloth
 * cache (`public/assets/sim/laundry_cache.bin`, 29.4 MB, copied from
 * `review/v5-plan/cloth-proof-blender/`). Pure, deterministic, no DOM/Three.
 *
 * Layout (little-endian):
 *   "FCBLT001" | int32 n_frames, n_verts, n_faces, json_len | UTF-8 JSON meta |
 *   per frame: Float32[n_verts*3] positions, Float32[n_verts*3] normals |
 *   once: Int32[n_faces*4] quads, Float32[n_verts*2] rest UVs,
 *   Float32[n_verts*3] rest positions.
 * The JSON length makes the payload unaligned, so all views are copied once
 * into aligned typed arrays at parse time.
 * Coordinates: Blender drum frame, axis +X toward the door, +Z up
 * (metres). Drum/collider radius 0.24 m, axial [-0.188, 0.186]. Frames 1..301:
 * frame 61 = clip t=0 s, frame 301 = t=8 s (30 fps, step 1). The clip is NOT
 * loop-closed (mean pose diff 0.224 m), so callers map the cache once across a
 * scene and never wrap it.
 */

export interface BlenderClothGarment {
  name: string;
  fabric: string;
  vertexStart: number;
  vertexCount: number;
  /** local triangle indices (0..vertexCount-1) into this garment's slice */
  indices: Uint32Array;
}

export interface BlenderClothBake {
  nFrames: number;
  nVerts: number;
  nFaces: number;
  frameNumbers: number[];
  clipStartFrame: number;
  clipEndFrame: number;
  /** aligned [frame][pos(n*3), nrm(n*3)] float data */
  frames: Float32Array;
  floatsPerFrame: number;
  uv: Float32Array;
  garments: BlenderClothGarment[];
}

export function parseBlenderCloth(buf: ArrayBuffer): BlenderClothBake {
  const dv = new DataView(buf);
  const magic = new TextDecoder().decode(new Uint8Array(buf, 0, 8));
  if (magic !== 'FCBLT001') throw new Error(`blenderCloth: bad magic "${magic}"`);
  const nFrames = dv.getInt32(8, true);
  const nVerts = dv.getInt32(12, true);
  const nFaces = dv.getInt32(16, true);
  const jsonLen = dv.getInt32(20, true);
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 24, jsonLen)));
  const dataStart = 24 + jsonLen;
  const halff = nVerts * 3;
  const floatsPerFrame = halff * 2;
  const frameBytes = floatsPerFrame * 4;
  const quadOff = dataStart + nFrames * frameBytes;
  const uvOff = quadOff + nFaces * 16;

  // copy frame data into an aligned Float32Array (29 MB once)
  const aligned = new ArrayBuffer(nFrames * frameBytes);
  new Uint8Array(aligned).set(new Uint8Array(buf, dataStart, nFrames * frameBytes));
  const frames = new Float32Array(aligned);

  // copy quads + UVs via DataView (unaligned source offsets)
  const quads = new Int32Array(nFaces * 4);
  const qdv = new DataView(buf, quadOff, nFaces * 16);
  for (let i = 0; i < quads.length; i++) quads[i] = qdv.getInt32(i * 4, true);
  const uv = new Float32Array(nVerts * 2);
  const udv = new DataView(buf, uvOff, nVerts * 8);
  for (let i = 0; i < uv.length; i++) uv[i] = udv.getFloat32(i * 4, true);

  const ranges = meta.garment_vertex_ranges as Record<string, [number, number]>;
  const mats = (meta.garment_materials ?? {}) as Record<string, string>;
  const garments: BlenderClothGarment[] = Object.entries(ranges).map(([name, [vertexStart, vertexCount]]) => ({
    name,
    fabric: mats[name] ?? 'jersey',
    vertexStart,
    vertexCount,
    indices: new Uint32Array(0),
  }));
  // Bucket quads by garment, triangulate (a,b,c, a,c,d), rebase to local vertex ids.
  const buckets: number[][] = garments.map(() => []);
  for (let f = 0; f < nFaces; f++) {
    const a = quads[f * 4];
    let gi = garments.length - 1;
    for (let k = 0; k < garments.length; k++) {
      const g = garments[k];
      if (a >= g.vertexStart && a < g.vertexStart + g.vertexCount) {
        gi = k;
        break;
      }
    }
    const g = garments[gi];
    const b = buckets[gi];
    const ra = a - g.vertexStart;
    const rb = quads[f * 4 + 1] - g.vertexStart;
    const rc = quads[f * 4 + 2] - g.vertexStart;
    const rd = quads[f * 4 + 3] - g.vertexStart;
    b.push(ra, rb, rc, ra, rc, rd);
  }
  garments.forEach((g, i) => {
    g.indices = Uint32Array.from(buckets[i]);
  });

  const frameNumbers: number[] = meta.frames;
  const clipStartFrame = meta.clip_start_frame ?? 61;
  const clipEndFrame = meta.clip_end_frame ?? frameNumbers[frameNumbers.length - 1];

  return { nFrames, nVerts, nFaces, frameNumbers, clipStartFrame, clipEndFrame, frames, floatsPerFrame, uv, garments };
}

/** Write garment `gi` at continuous Blender frame `f` (lerped) into dst arrays. */
export function sampleBlenderGarment(
  bake: BlenderClothBake,
  gi: number,
  f: number,
  outPos: Float32Array,
  outNrm: Float32Array,
): void {
  const g = bake.garments[gi];
  const { nFrames, nVerts, frameNumbers, clipStartFrame, clipEndFrame, frames, floatsPerFrame } = bake;
  const fc = Math.min(clipEndFrame, Math.max(clipStartFrame, f));
  const i0 = Math.min(nFrames - 1, Math.max(0, Math.floor(fc) - frameNumbers[0]));
  const i1 = Math.min(nFrames - 1, i0 + 1);
  const w = i1 === i0 ? 0 : Math.min(1, Math.max(0, fc - Math.floor(fc)));
  const half = nVerts * 3;
  const p0 = i0 * floatsPerFrame;
  const p1 = i1 * floatsPerFrame;
  const vs = g.vertexStart * 3;
  const vc = g.vertexCount * 3;
  if (w <= 0) {
    outPos.set(frames.subarray(p0 + vs, p0 + vs + vc));
    outNrm.set(frames.subarray(p0 + half + vs, p0 + half + vs + vc));
  } else {
    for (let k = 0; k < vc; k++) {
      const a = p0 + vs + k;
      const b = p1 + vs + k;
      outPos[k] = frames[a] * (1 - w) + frames[b] * w;
      outNrm[k] = frames[a + half] * (1 - w) + frames[b + half] * w;
    }
  }
}
