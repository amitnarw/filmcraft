// camera.ts — Film 001 camera rig: pure function of Remotion frame (30 fps).
//
// Keyframed shots interpolated with easeInOutCubic inside each shot and
// blended across shot boundaries over a centred 0.5 s window (evaluating both
// adjacent shots and lerping), so there are no hard cuts. Loop: frame 0 and
// frame 1560 (t = 52 s) return exactly the same pose — the last shot's `to`
// keyframe is shot 1's `from` keyframe, and endpoint poses are returned as
// the literal keyframe values (no accumulated float error).
//
// Set coordinates (metres): door centre T = (0, 0.55, 0), washer front plane
// z = 0 facing +Z. Targets stay near the door area throughout.
import {
  clamp,
  clamp01,
  easeInOutCubic,
  frameToSeconds,
  lerp,
  smoothstep,
  type Ease,
} from '../three/frameClock';
import type { CameraPoseOut, Vec3 } from './types';

export const CAMERA_FPS = 30;
export const CAMERA_DURATION_SEC = 52;
/** Full width of the cross-shot blend window, centred on each boundary. */
const BLEND_WINDOW_SEC = 0.5;

interface ShotPoseKey {
  position: Vec3;
  target: Vec3;
  /** Vertical fov, degrees (portrait). */
  fov: number;
}

interface Shot {
  startSec: number;
  endSec: number;
  from: ShotPoseKey;
  to: ShotPoseKey;
  rollFrom?: number;
  rollTo?: number;
  focusFrom: number;
  focusTo: number;
  easing: Ease;
  /** Piecewise focus override (shot 3 rack to the blanket at 16-18 s). */
  focusAt?: (tSec: number) => number;
  /** Piecewise roll override (shot 7 Dutch build/release, shot 8 settle). */
  rollAt?: (tSec: number) => number;
}

const ease = easeInOutCubic;

const SHOTS: readonly Shot[] = [
  // 1. 0-4 TR-06 Leading + AN-05 Worm's Eye
  {
    startSec: 0,
    endSec: 4,
    from: { position: [0.28, 0.42, 1.05], target: [0, 0.58, 0.05], fov: 95 },
    to: { position: [0.18, 0.4, 1.45], target: [0, 0.56, 0.15], fov: 95 },
    focusFrom: 1.15,
    focusTo: 1.35,
    easing: ease,
  },
  // 2. 4-11 TR-01 Dolly In + rack (hose to door). Manager fix: shot starts where
  //    shot 1 ends (z~1.5) — a slow creep only needs a matched micro-retreat, and
  //    the dolly then pushes in continuously; no pull-back whip at the boundary.
  {
    startSec: 4,
    endSec: 11,
    from: { position: [0.18, 0.42, 1.55], target: [0, 0.55, 0.1], fov: 90 },
    to: { position: [0, 0.6, 0.95], target: [0, 0.55, 0], fov: 78 },
    focusFrom: 1.45,
    focusTo: 1.0,
    easing: ease,
  },
  // 3. 11-20 CM-03 Frame-in-Frame dolly; focus racks glass -> blanket at 16-18 s.
  //    Manager fix: continuous from shot 2's end (z~0.95-1.1), dolly closes to
  //    z=0.62 at the glass; focus distances are cam-to-subject along THIS path:
  //    1.1 at 11 s, ~0.83 to glass at 16 s, rack to blanket depth ~0.95 by 18 s,
  //    settling ~0.78 at 20 s.
  {
    startSec: 11,
    endSec: 20,
    from: { position: [0, 0.62, 1.1], target: [0, 0.55, 0], fov: 71 },
    to: { position: [0, 0.6, 0.62], target: [0, 0.55, 0], fov: 71 },
    focusFrom: 1.1,
    focusTo: 0.78,
    easing: ease,
    focusAt: (t) => {
      if (t < 16) return lerp(1.1, 0.83, easeInOutCubic(clamp01((t - 11) / 5)));
      if (t < 18) return lerp(0.83, 0.95, smoothstep(16, 18, t));
      return lerp(0.95, 0.78, (t - 18) / 2);
    },
  },
  // 4. 20-24 TR-07 Parallax truck. Manager fix: truck closer (z~1.3) so the
  //    boundary from shot 3's glass close-up is a short arc back, not a whip
  //    to the front wall; panel slide carries the reveal.
  {
    startSec: 20,
    endSec: 24,
    from: { position: [-0.85, 0.66, 1.35], target: [-0.1, 0.55, 0], fov: 65 },
    to: { position: [0.5, 0.62, 1.25], target: [0, 0.55, 0], fov: 65 },
    focusFrom: 1.5,
    focusTo: 1.35,
    easing: ease,
  },
  // 5. 24-28 AN-04 high cheat
  {
    startSec: 24,
    endSec: 28,
    from: { position: [0, 2.35, 1.05], target: [0, 0.35, -0.15], fov: 90 },
    to: { position: [0.25, 2.4, 0.95], target: [0, 0.32, -0.18], fov: 90 },
    focusFrom: 2.35,
    focusTo: 2.4,
    easing: ease,
  },
  // 6. 28-32 OP-07 Telephoto locked (near-static drift)
  {
    startSec: 28,
    endSec: 32,
    from: { position: [-0.08, 0.62, 2.6], target: [0, 0.55, 0], fov: 34 },
    to: { position: [0.08, 0.62, 2.6], target: [0, 0.55, 0], fov: 34 },
    focusFrom: 2.6,
    focusTo: 2.6,
    easing: ease,
  },
  // 7. 32-36 RT-04 Dutch: roll builds over the last 60% to -24 deg, then
  //    eases back to -10 deg by 36 s.
  {
    startSec: 32,
    endSec: 36,
    from: { position: [0.05, 0.68, 2.55], target: [0, 0.55, 0], fov: 95 },
    to: { position: [0.05, 0.5, 2.0], target: [0, 0.55, 0], fov: 95 },
    rollFrom: 0,
    rollTo: -10,
    focusFrom: 2.55,
    focusTo: 2.1,
    easing: ease,
    rollAt: (t) =>
      t < 35.5
        ? -24 * smoothstep(33.5, 35.5, t)
        : lerp(-24, -10, smoothstep(35.5, 36, t)),
  },
  // 8. 36-43 TR-03 Truck + AN-05 low (counter-pan); roll settles -10 -> 0 over 36-38 s.
  {
    startSec: 36,
    endSec: 43,
    from: { position: [-1.05, 0.35, 2.45], target: [-0.25, 0.32, 0.25], fov: 100 },
    to: { position: [1.05, 0.35, 2.45], target: [-0.25, 0.32, 0.25], fov: 100 },
    rollFrom: -10,
    rollTo: 0,
    focusFrom: 2.4,
    focusTo: 2.4,
    easing: ease,
    rollAt: (t) => lerp(-10, 0, smoothstep(36, 38, t)),
  },
  // 9. 43-47 SC-06 OTS
  {
    startSec: 43,
    endSec: 47,
    from: { position: [-1.05, 0.85, 2.55], target: [0, 0.55, 0], fov: 63 },
    to: { position: [-0.95, 0.85, 2.45], target: [0, 0.55, 0], fov: 63 },
    focusFrom: 2.7,
    focusTo: 2.7,
    easing: ease,
  },
  // 10. 47-51 TR-04 Pedestal up
  {
    startSec: 47,
    endSec: 51,
    from: { position: [0.15, 0.38, 2.55], target: [0, 0.38, 0], fov: 77 },
    to: { position: [0.15, 1.85, 2.55], target: [0, 0.7, 0], fov: 77 },
    focusFrom: 2.55,
    focusTo: 2.8,
    easing: ease,
  },
  // 11. 51-52 RG-03 settle to loop: ends exactly at shot 1's start pose.
  {
    startSec: 51,
    endSec: 52,
    from: { position: [0.15, 1.85, 2.55], target: [0, 0.7, 0], fov: 77 },
    to: { position: [0.28, 0.42, 1.05], target: [0, 0.58, 0.05], fov: 95 },
    focusFrom: 2.8,
    focusTo: 1.15,
    easing: ease,
  },
];

const lerpVec3Out = (a: Vec3, b: Vec3, t: number): Vec3 => [
  lerp(a[0], b[0], t),
  lerp(a[1], b[1], t),
  lerp(a[2], b[2], t),
];

/** Evaluate one shot at time t (u clamped to [0, 1]; endpoints are exact keyframes). */
function evalShot(shot: Shot, tSec: number): CameraPoseOut {
  const span = shot.endSec - shot.startSec;
  const u = clamp01((tSec - shot.startSec) / span);
  let pose: CameraPoseOut;
  if (u <= 0) {
    pose = {
      position: [...shot.from.position],
      target: [...shot.from.target],
      fov: shot.from.fov,
      rollDeg: shot.rollFrom ?? 0,
      focusDistance: shot.focusFrom,
    };
  } else if (u >= 1) {
    pose = {
      position: [...shot.to.position],
      target: [...shot.to.target],
      fov: shot.to.fov,
      rollDeg: shot.rollTo ?? 0,
      focusDistance: shot.focusTo,
    };
  } else {
    const e = shot.easing(u);
    pose = {
      position: lerpVec3Out(shot.from.position, shot.to.position, e),
      target: lerpVec3Out(shot.from.target, shot.to.target, e),
      fov: lerp(shot.from.fov, shot.to.fov, e),
      rollDeg: lerp(shot.rollFrom ?? 0, shot.rollTo ?? 0, e),
      focusDistance: lerp(shot.focusFrom, shot.focusTo, e),
    };
  }
  const tInShot = clamp(tSec, shot.startSec, shot.endSec);
  if (shot.focusAt) pose.focusDistance = shot.focusAt(tInShot);
  if (shot.rollAt) pose.rollDeg = shot.rollAt(tInShot);
  return pose;
}

function lerpPose(a: CameraPoseOut, b: CameraPoseOut, w: number): CameraPoseOut {
  if (w <= 0) return a;
  if (w >= 1) return b;
  return {
    position: lerpVec3Out(a.position, b.position, w),
    target: lerpVec3Out(a.target, b.target, w),
    fov: lerp(a.fov, b.fov, w),
    rollDeg: lerp(a.rollDeg, b.rollDeg, w),
    focusDistance: lerp(a.focusDistance, b.focusDistance, w),
  };
}

/**
 * Camera pose at an absolute Remotion frame (30 fps, pure function of frame).
 * Frames outside [0, 1560] clamp to the loop endpoints; frame 0 and frame
 * 1560 return identical poses.
 */
export function cameraPoseAt(frame: number): CameraPoseOut {
  const tSec = clamp(frameToSeconds(frame, CAMERA_FPS), 0, CAMERA_DURATION_SEC);

  // Blend across each shot boundary over a centred 0.5 s window.
  const half = BLEND_WINDOW_SEC / 2;
  for (let i = 0; i < SHOTS.length - 1; i++) {
    const boundary = SHOTS[i].endSec;
    if (tSec >= boundary - half && tSec <= boundary + half) {
      const w = smoothstep(boundary - half, boundary + half, tSec);
      return lerpPose(evalShot(SHOTS[i], tSec), evalShot(SHOTS[i + 1], tSec), w);
    }
  }

  const shot =
    SHOTS.find((s) => tSec < s.endSec) ?? SHOTS[SHOTS.length - 1];
  return evalShot(shot, tSec);
}
