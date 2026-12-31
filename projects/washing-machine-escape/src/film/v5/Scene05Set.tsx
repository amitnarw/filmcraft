/**
 * Scene05Set.tsx — Film 001 Scene 5 (walk, 36–43 s) washer + interior + owner.
 *
 * Same locked v5 room and Scene-2 cutaway washer (topfrank2013 CC-BY-4.0
 * cutaway GLB, transparent porthole highlight disc, Blender Cloth bake
 * `FCBLT001` in the model drum, dim interior fill), plus the MakeHuman CC0
 * owner figure (`OwnerV5`) and the floor scuff trail (`ScuffTrailV5`), shown
 * under the shared film camera shot 8 TR-03 truck + AN-05 low with the Dutch
 * roll settling −10°→0° over 36–38 s and the full `machineStateAt` pose
 * (growing creep offset, rocking, scuffAmount 0.35→1, ownerAction rising).
 *
 * The cloth cache is mapped 1x over the 7 s scene (t 0.05 -> 7.05 s, no wrap;
 * the cache is not loop-closed).
 */
import type { LightingVersion } from './LightingV5';
import type { MachineState } from '../types';
import { Scene02Set } from './Scene02Set';
import { preloadOwnerAssets } from './OwnerV5';

/** Scene 5 window: film frames 1080..1289 (36–43 s), 210 frames. */
export const SCENE05_START_FRAME = 1080;
export const SCENE05_FRAMES = 210;

export interface Scene05SetProps {
  version?: LightingVersion;
  state: MachineState;
  frame: number;
}

export function Scene05Set({ version = 'v2', state, frame }: Scene05SetProps) {
  return (
    <Scene02Set
      version={version}
      state={state}
      motion={state}
      frame={frame}
      startFrame={SCENE05_START_FRAME}
      sceneFrames={SCENE05_FRAMES}
      t0={0.05}
      t1={7.05}
      showOwner
      showScuff
      extraPreload={preloadOwnerAssets}
    />
  );
}

export default Scene05Set;
