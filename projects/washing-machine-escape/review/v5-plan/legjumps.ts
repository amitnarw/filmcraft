import { ownerPoseAtV5 } from '../../src/film/v5/OwnerV5';

let prev = ownerPoseAtV5(1290 / 30);
const keys = ['thighL', 'thighR', 'calfL', 'calfR', 'footL', 'footR'] as const;
const rows: { f: number; what: string; deg: number }[] = [];
for (let i = 1291; i <= 1559; i++) {
  const t = i / 30;
  const p = ownerPoseAtV5(t);
  let best = 0;
  let who = '';
  for (const k of keys) {
    const d = Math.abs(p[k] - prev[k]);
    if (d > best) {
      best = d;
      who = k;
    }
  }
  rows.push({ f: i, what: who, deg: best * 57.2958 });
  const dy = Math.abs(p.position[1] - prev.position[1]);
  const dh = Math.hypot(p.position[0] - prev.position[0], p.position[2] - prev.position[2]);
  if (dy > 0.004 || dh > 0.04) {
    console.log(
      `MOVE f${i} t=${t.toFixed(3)} dy=${(dy * 1000).toFixed(2)}mm dh=${dh.toFixed(4)}m pos=[${p.position.map((v) => v.toFixed(3)).join(',')}]`,
    );
  }
  prev = p;
}
rows.sort((a, b) => b.deg - a.deg);
for (const r of rows.slice(0, 10)) console.log(`JUMP f${r.f} t=${(r.f / 30).toFixed(3)} ${r.what} ${r.deg.toFixed(2)}deg`);
for (const t of [43, 45.2, 45.45, 45.55, 47.3, 47.65, 51, 51.9667]) {
  const p = ownerPoseAtV5(t);
  console.log(
    `CHECK t=${t} pos=[${p.position.map((v) => v.toFixed(4)).join(',')}] thL=${p.thighL.toFixed(4)} thR=${p.thighR.toFixed(4)} knL=${p.calfL.toFixed(4)} ftR=${p.footR.toFixed(4)} rotY=${p.rotationY.toFixed(4)}`,
  );
}
