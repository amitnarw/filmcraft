/**
 * Scene04Set.tsx — Film 001 Scene 4 (resonance, 28–36 s) washer + interior.
 *
 * Same locked v5 room and Scene-2 cutaway washer (topfrank2013 CC-BY-4.0
 * cutaway GLB, transparent porthole highlight disc, Blender Cloth bake
 * `FCBLT001` in the model drum, dim interior fill), shown under the shared
 * film camera: shot 6 OP-07 locked telephoto drift (28–32 s) then shot 7
 * RT-04 Dutch roll peaking at -24° and easing to -10° (32–36 s), with the
 * full `machineStateAt` pose in the resonance window (rock amplitude peaks,
 * creep offset grows).
 *
 * The cloth cache is mapped 1x over the 8 s scene (t 0.05 -> 8.0 s, no wrap;
 * the cache is not loop-closed).
 */
import type { LightingVersion } from './LightingV5';
import type { WasherPose } from './washerAssets';
import { Scene02Set } from './Scene02Set';

/** Scene 4 window: film frames 840..1079 (28–36 s), 240 frames. */
export const SCENE04_START_FRAME = 840;
export const SCENE04_FRAMES = 240;

export interface Scene04SetProps {
  version?: LightingVersion;
  state?: Partial<WasherPose>;
  frame: number;
}

export function Scene04Set({ version = 'v2', state, frame }: Scene04SetProps) {
  return (
    <Scene02Set
      version={version}
      state={state}
      frame={frame}
      startFrame={SCENE04_START_FRAME}
      sceneFrames={SCENE04_FRAMES}
      t0={0.05}
      t1={8.0}
    />
  );
}

export default Scene04Set;
