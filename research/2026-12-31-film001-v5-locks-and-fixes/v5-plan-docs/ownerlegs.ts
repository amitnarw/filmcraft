import { ownerPoseAtV5 } from '../../src/film/v5/OwnerV5';

const f = (v: number) => v.toFixed(3);
let prev = ownerPoseAtV5(42.9);
let maxJump = 0;
let maxJumpF = 0;
const rows: string[] = [];
for (let i = 1290; i <= 1559; i++) {
  const t = i / 30;
  const p = ownerPoseAtV5(t);
  const jump = Math.max(
    Math.abs(p.thighL - prev.thighL),
    Math.abs(p.thighR - prev.thighR),
    Math.abs(p.calfL - prev.calfL),
    Math.abs(p.footL - prev.footL),
  );
  if (jump > maxJump) {
    maxJump = jump;
    maxJumpF = i;
  }
  if (i % 3 === 0) {
    rows.push(
      `f${i} t=${t.toFixed(2)} thL=${f(p.thighL)} thR=${f(p.thighR)} knL=${f(p.calfL)} knR=${f(p.calfR)} ftL=${f(p.footL)} ftR=${f(p.footR)} pos=[${p.position.map(f).join(',')}]`,
    );
  }
  prev = p;
}
console.log(rows.join('\n'));
console.log(`max per-frame leg jump ${(maxJump * 57.2958).toFixed(2)} deg at f${maxJumpF}`);
console.log('43.00', JSON.stringify(ownerPoseAtV5(43)));
console.log('45.40', JSON.stringify(ownerPoseAtV5(45.4)));
console.log('45.45', JSON.stringify(ownerPoseAtV5(45.45)));
console.log('47.60', JSON.stringify(ownerPoseAtV5(47.6)));
