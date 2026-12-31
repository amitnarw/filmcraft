import { ownerPoseAtV5 } from '../../src/film/v5/OwnerV5';

let prev = ownerPoseAtV5(1290 / 30);
let bestRot = 0;
let bestRotF = 0;
let bestMove = 0;
let bestMoveF = 0;
for (let i = 1291; i <= 1559; i++) {
  const p = ownerPoseAtV5(i / 30);
  const dr = Math.abs(p.rotationY - prev.rotationY) * 57.2958;
  const dm = Math.hypot(p.position[0] - prev.position[0], p.position[2] - prev.position[2]);
  if (dr > bestRot) {
    bestRot = dr;
    bestRotF = i;
  }
  if (dm > bestMove) {
    bestMove = dm;
    bestMoveF = i;
  }
  prev = p;
}
console.log(`max turn ${bestRot.toFixed(2)} deg/frame at f${bestRotF} t=${(bestRotF / 30).toFixed(3)}`);
console.log(`max travel ${bestMove.toFixed(4)} m/frame at f${bestMoveF} t=${(bestMoveF / 30).toFixed(3)}`);

// top 6 turn frames
const r: { f: number; d: number }[] = [];
prev = ownerPoseAtV5(1290 / 30);
for (let i = 1291; i <= 1559; i++) {
  const p = ownerPoseAtV5(i / 30);
  r.push({ f: i, d: Math.abs(p.rotationY - prev.rotationY) * 57.2958 });
  prev = p;
}
r.sort((a, b) => b.d - a.d);
for (const x of r.slice(0, 8)) console.log(`  f${x.f} ${x.d.toFixed(2)} deg`);
