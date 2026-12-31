import { ownerPoseAtV5 } from '../../src/film/v5/OwnerV5';

const rows: string[] = [];
let prev = ownerPoseAtV5(43);
let maxStep = 0;
let maxStepF = 0;
let maxTurn = 0;
for (let f = 1290; f <= 1559; f++) {
  const t = f / 30;
  const p = ownerPoseAtV5(t);
  const dx = p.position[0] - prev.position[0];
  const dz = p.position[2] - prev.position[2];
  const d = Math.hypot(dx, dz);
  if (d > maxStep) {
    maxStep = d;
    maxStepF = f;
  }
  const dTurn = Math.abs(p.rotationY - prev.rotationY);
  if (dTurn > maxTurn) maxTurn = dTurn;
  if (f % 3 === 0 || f === 1290 || f === 1559) {
    rows.push(
      `f${f} t=${t.toFixed(2)} pos=[${p.position.map((v) => v.toFixed(3)).join(',')}] rot=${p.rotationY.toFixed(3)} step=${d.toFixed(4)} swing=${p.armSwing.toFixed(2)} lean=${p.walkLean.toFixed(2)}`,
    );
  }
  prev = p;
}
console.log(rows.join('\n'));
console.log(`max per-frame travel ${maxStep.toFixed(4)} m at f${maxStepF} (${(maxStep * 30).toFixed(2)} m/s)`);
console.log(`max per-frame turn ${(maxTurn * 57.2958).toFixed(2)} deg (${(maxTurn * 30 * 57.2958).toFixed(1)} deg/s)`);
console.log('start', JSON.stringify(ownerPoseAtV5(43)), 'end', JSON.stringify(ownerPoseAtV5(52)));
// Scene 5 continuity: last locked frame vs first scene-6 frame.
console.log('f1289', JSON.stringify(ownerPoseAtV5(1289 / 30)));
console.log('f1290', JSON.stringify(ownerPoseAtV5(1290 / 30)));
