/**
 * Scene03Set.tsx — Film 001 Scene 3 (orbit-tug, 20–28 s) washer + interior.
 *
 * Same locked v5 room and Scene-2 cutaway washer (topfrank2013 CC-BY-4.0
 * cutaway GLB, transparent porthole highlight disc, Blender Cloth bake
 * `FCBLT001` in the model drum, dim interior fill), shown under the shared
 * film camera in the wide parallax truck (20–24 s) and high-angle cheat
 * (24–28 s) with the full `machineStateAt` pose: rising spin speed, louder
 * rock (state.rockX/rockZ) and the creep offset (state.position/rotationY)
 * tugging the whole cabinet while the wet laundry turns inside the drum.
 *
 * The cloth cache is mapped once over the 8 s scene at 1x (t 0.05 -> 8.0 s,
 * no wrap; the cache is not loop-closed).
 */
import type { LightingVersion } from './LightingV5';
import type { WasherPose } from './washerAssets';
import { Scene02Set } from './Scene02Set';

/** Scene 3 window: film frames 600..839 (20–28 s), 240 frames. */
export const SCENE03_START_FRAME = 600;
export const SCENE03_FRAMES = 240;

export interface Scene03SetProps {
  version?: LightingVersion;
  state?: Partial<WasherPose>;
  frame: number;
}

export function Scene03Set({ version = 'v2', state, frame }: Scene03SetProps) {
  return (
    <Scene02Set
      version={version}
      state={state}
      frame={frame}
      startFrame={SCENE03_START_FRAME}
      sceneFrames={SCENE03_FRAMES}
      t0={0.05}
      t1={8.0}
    />
  );
}

export default Scene03Set;
