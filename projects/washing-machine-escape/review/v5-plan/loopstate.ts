import { machineStateAt } from '../../src/film/motion';

const pick = (f: number) => {
  const s = machineStateAt(f);
  return {
    f,
    pos: s.position.map((v) => +v.toFixed(6)),
    rotY: +s.rotationY.toFixed(6),
    rockX: +s.rockX.toFixed(6),
    rockZ: +s.rockZ.toFixed(6),
    tub: s.tubOffset.map((v) => +v.toFixed(6)),
    drum: +s.drumAngle.toFixed(4),
    blanket: +s.blanketAngle.toFixed(4),
  };
};

const a = machineStateAt(0);
const b = machineStateAt(1559);
console.log('f0   ', JSON.stringify(pick(0)));
console.log('f1559', JSON.stringify(pick(1559)));
const maxDiff = Math.max(
  Math.abs(a.rockX - b.rockX),
  Math.abs(a.rockZ - b.rockZ),
  Math.abs(a.tubOffset[0] - b.tubOffset[0]),
  Math.abs(a.tubOffset[1] - b.tubOffset[1]),
  Math.abs(a.tubOffset[2] - b.tubOffset[2]),
  Math.abs(a.position[0] - b.position[0]),
  Math.abs(a.position[1] - b.position[1]),
  Math.abs(a.position[2] - b.position[2]),
  Math.abs(a.rotationY - b.rotationY),
  Math.abs(a.drumAngle - b.drumAngle),
  Math.abs(a.blanketAngle - b.blanketAngle),
);
console.log('max |f0 - f1559| =', maxDiff);

// Continuity through the conform window: per-frame lean/tub step sizes.
for (const f of [1525, 1528, 1529, 1530, 1535, 1540, 1545, 1550, 1555, 1558, 1559]) {
  const prev = machineStateAt(f - 1);
  const cur = machineStateAt(f);
  console.log(
    `f${f} dRockX=${(cur.rockX - prev.rockX).toFixed(5)} dRockZ=${(cur.rockZ - prev.rockZ).toFixed(5)} dTubX=${(cur.tubOffset[0] - prev.tubOffset[0]).toFixed(6)} drum=${cur.drumAngle.toFixed(3)}`,
  );
}
