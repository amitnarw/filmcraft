/**
 * ScuffTrailV5.tsx — Film 001 v5 floor scuff trail behind the creeping washer
 * (Scenes 5–6). Deterministic: two rows of dark drag streaks along the
 * cabinet's walked path, revealed by `state.scuffAmount`.
 */
import type { MachineState } from '../types';

const STREAKS = 8;

export function ScuffTrailV5({ state }: { state: MachineState }) {
  const amt = state.scuffAmount;
  if (amt <= 0) return null;
  const dx = state.position[0];
  const dz = state.position[2];
  const len = Math.hypot(dx, dz);
  if (len < 1e-4) return null;
  const ux = dx / len;
  const uz = dz / len;
  const px = uz;
  const pz = -ux;
  const theta = Math.atan2(-uz, ux);
  const items = [];
  for (const side of [-1, 1]) {
    for (let i = 0; i < STREAKS; i++) {
      const u = i / (STREAKS - 1);
      const op = Math.max(0, Math.min(1, amt * 1.5 - i * 0.075)) * 0.5;
      if (op <= 0.002) continue;
      const cx = ux * (len * u) + px * side * 0.18;
      const cz = 0.02 + uz * (len * u) + pz * side * 0.18;
      items.push(
        <mesh
          key={`${side}-${i}`}
          position={[cx, 0.0035 + i * 0.00025, cz]}
          rotation={[-Math.PI / 2, 0, theta]}
        >
          <planeGeometry args={[0.17, 0.055]} />
          <meshBasicMaterial color="#0c0907" transparent opacity={op * 0.8} depthWrite={false} />
        </mesh>,
      );
    }
  }
  return <group name="scuff_trail_v5">{items}</group>;
}

export default ScuffTrailV5;
