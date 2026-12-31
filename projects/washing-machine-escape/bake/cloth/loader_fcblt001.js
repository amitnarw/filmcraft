// Three.js loader sketch for FCBLT001 (Blender Cloth bake). Not wired into src/film (proof only).
// Binary layout: magic "FCBLT001" | int32 n_frames,n_verts,n_faces,json_len | JSON meta |
//   per frame: Float32[n_verts*3] positions, Float32[n_verts*3] normals | Int32[n_faces*4] quads |
//   Float32[n_verts*2] rest UVs | Float32[n_verts*3] rest positions
export async function loadClothBake(url) {
  const buf = await (await fetch(url)).arrayBuffer();
  const dv = new DataView(buf);
  const magic = new TextDecoder().decode(new Uint8Array(buf, 0, 8));
  if (magic !== "FCBLT001") throw new Error("bad magic " + magic);
  const nFrames = dv.getInt32(8, true), nVerts = dv.getInt32(12, true);
  const nFaces = dv.getInt32(16, true), jsonLen = dv.getInt32(20, true);
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 24, jsonLen)));
  let off = 24 + jsonLen;
  const posOff = off, nrmOff = posOff + nFrames * nVerts * 12;
  off = nrmOff + nFrames * nVerts * 12;
  const quadOff = off; off += nFaces * 16;
  const uvOff = off; off += nVerts * 8;
  // triangulate quads for Three.js
  const quads = new Int32Array(buf, quadOff, nFaces * 4);
  const index = new Uint32Array(nFaces * 6);
  for (let f = 0, k = 0; f < nFaces; f++) {
    const a = quads[f * 4], b = quads[f * 4 + 1], c = quads[f * 4 + 2], d = quads[f * 4 + 3];
    index.set([a, b, c, a, c, d], k); k += 6;
  }
  const uv = new Float32Array(buf.slice(uvOff, uvOff + nVerts * 8));
  const positions = new Float32Array(nVerts * 3);
  const normals = new Float32Array(nVerts * 3);
  const geometry = new THREE.BufferGeometry();
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute("normal", new THREE.BufferAttribute(normals, 3));
  geometry.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  // frame lookup: meta.frames[i] is Blender frame (1..301; t=(frame-61)/30 s). Use meta.frames to find index.
  function frameIndex(tSec /* film-local seconds, may be negative pre-roll >= -2 */) {
    const f = Math.max(1, Math.min(301, 61 + tSec * 30));
    return Math.max(0, Math.min(nFrames - 1, Math.round(f) - 1)); // step=1 assumption; else use frames array
  }
  function setFrame(i) {
    const p = new Float32Array(buf.slice(posOff + i * nVerts * 12, posOff + (i + 1) * nVerts * 12));
    const n = new Float32Array(buf.slice(nrmOff + i * nVerts * 12, nrmOff + (i + 1) * nVerts * 12));
    positions.set(p); normals.set(n);     // optional: lerp between i and i+1 at 60 fps
    geometry.attributes.position.needsUpdate = true; geometry.attributes.normal.needsUpdate = true;
  }
  // Drum pose synced to bake (rigid lifters; shell symmetric): theta(t), t in seconds from clip start, periodic 8 s.
  function drumTheta(t) {
    let tl = ((t % 8) + 8) % 8; if (t < 0) tl = t;  // pre-roll: settle then spin-up
    if (t < -0.5) return 0;
    if (t < 0) { const p = (t + 0.5) / 0.5, v0 = 2 * Math.PI * (6 - 2 * Math.PI * 0.4) / 8;
      return (3 * p * p - 2 * p * p * p) * 1.36 + (p * p * p - p * p) * 0.5 * v0; }
    return 1.36 + 2 * Math.PI * (6 * (tl / 8) - 0.4 * Math.sin(2 * Math.PI * tl / 8));
  }
  // 52 s film: cloth loop = 8 s (240 frames) + 2 s pre-roll; loop index from film-local t modulo 8; cloth never uses scripted pins.
  // Per-garment materials: meta.garment_vertex_ranges splits the single geometry into draw groups (setGeometryDrawRange per garment
  // or build 4 index ranges from quads; quads are ordered by garment in the bake).
  return { meta, geometry, setFrame, frameIndex, drumTheta, positions, normals };
}
