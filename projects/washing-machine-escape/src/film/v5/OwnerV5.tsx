/**
 * OwnerV5.tsx — Film 001 v5 owner figure (Scenes 5–6).
 *
 * Asset: MakeHuman CC0 system assets + MPFB2 generated male
 * (`public/assets/character/owner_male_b.glb`, 19,158-vert body, 53-bone
 * `game_engine` FK rig, plain white tee + jeans, sneakers, short hair; see
 * `visual-asset-ledger.csv` row MH-owner_male_b). Loaded once through
 * AssetLoader; cloned with SkeletonUtils so the cached GLTF stays pristine.
 *
 * Deterministic: pose is a pure function of film frame/time. The figure
 * stands in the room watching the washer (watch spot) and shifts in toward it
 * (chase spot) over 36–43 s; Scene 6 (t >= 43 s) moves him in stepped footfalls
 * with a thigh/knee/ankle leg cycle, body bob and arm swing (turn to the
 * over-the-shoulder spot, closing step, settle, then three steps to the side
 * spot) instead of a constant-velocity glide. Rest pose
 * is a MakeHuman A-pose; arms are lowered at the sides with a small elbow bend,
 * and the torso leans / right arm reaches with `state.ownerAction`.
 */
import { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { clone as skeletonClone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { getLoadedGLTF, loadGLTF } from './AssetLoader';
import { clamp01, smoothstep } from '../../three/frameClock';
import type { MachineState, Vec3 } from '../types';

export const OWNER_GLB = 'assets/character/owner_male_b.glb';

export function preloadOwnerAssets(): Promise<void> {
  return loadGLTF(OWNER_GLB).then(() => undefined);
}

/* Owner staging spots in v5 room coords (metres). The room is z[-0.6,3.2];
 * the shelf unit occupies the rear-right (z<-0.1), so the owner stands on the
 * free floor to the right of the washer and faces it. Scene 6 (t > 43 s) adds
 * the over-the-shoulder foreground spot (43–45 s), then a step to the side at
 * the pedestal two-shot (45.4–46.9 s) so he leaves the closing loop close-up. */
const OWNER_WATCH: Vec3 = [1.12, 0, 0.62];
const OWNER_CHASE: Vec3 = [0.72, 0, 0.72];
const OWNER_OTS: Vec3 = [-0.04, 0, 1.22];
const OWNER_SIDE: Vec3 = [0.72, 0, 0.9];
const WATCH_ROT = Math.atan2(-1.38, -0.33);
const CHASE_ROT = Math.atan2(-1.22, -0.17);
const OTS_ROT = Math.atan2(-0.46, -0.67);
const SIDE_ROT = Math.atan2(-1.22, -0.35);
const SIDE_WATCH_ROT = Math.atan2(-0.72, -0.9);

const mix3 = (a: Vec3, b: Vec3, u: number): Vec3 => [
  a[0] + (b[0] - a[0]) * u,
  a[1] + (b[1] - a[1]) * u,
  a[2] + (b[2] - a[2]) * u,
];

const clampNum = (v: number, lo: number, hi: number): number =>
  v < lo ? lo : v > hi ? hi : v;

/** One leg's sagittal joint angles for a gait phase (radians). */
interface LegAngles {
  thighL: number;
  thighR: number;
  calfL: number;
  calfR: number;
  footL: number;
  footR: number;
}

const NO_LEGS: LegAngles = { thighL: 0, thighR: 0, calfL: 0, calfR: 0, footL: 0, footR: 0 };

export interface OwnerPose extends LegAngles {
  position: Vec3;
  rotationY: number;
  /** Arm counter-swing during a stepped walk (radians, ±0.18 max). */
  armSwing: number;
  /** Forward weight lean while a foot is travelling (0..1). */
  walkLean: number;
}

interface StepWalk {
  from: Vec3;
  to: Vec3;
  t0: number;
  t1: number;
  steps: number;
  /** Duration of the closing step that brings the rear foot up (seconds). */
  close: number;
}

interface StepWalkSample extends LegAngles {
  position: Vec3;
  /** Vertical body bob at mid-swing (metres). */
  bob: number;
  /** Travel progressed 0..1, in footfall bursts. */
  progress: number;
  /** Alternating arm swing, -1..1. */
  swing: number;
  /** 1 while a foot travels, 0 while both feet are planted. */
  active: number;
}

/** Thigh swing amplitude for a step of this length (hip-to-sole ≈ 0.9 m). */
const STEP_HIP_RAD = 0.11;
/** Peak knee flex while the swing foot clears the floor. */
const STEP_KNEE_RAD = 0.5;

/**
 * One stepped walk: the root travels only in the middle of each step slot and
 * holds while the foot plants, because constant-velocity root motion is exactly
 * what reads as sliding. Each slot carries the swing leg's thigh/knee/foot
 * cycle, the stance leg's counter-rotation, a body bob, an alternating arm
 * swing and a matching turn burst. After the last slot the trailing foot takes
 * one short closing step up beside the planted foot while the root finishes its
 * travel, so both feet end together instead of sliding home.
 */
function stepWalk(w: StepWalk, tSec: number): StepWalkSample {
  const totalSteps = w.steps + 0.5; // the closing step covers half a stride

  if (tSec >= w.t1) {
    const q = clampNum((tSec - w.t1) / w.close, 0, 1);
    const curve = Math.sin(Math.PI * q);
    const settle = 1 - smoothstep(0, 1, q);
    // The front foot (the leg that swung in the last slot) stays planted and
    // sweeps back under the body; the rear foot lifts and swings up beside it.
    const frontIsLeft = (w.steps - 1) % 2 === 0;
    const closingThigh = STEP_HIP_RAD * settle;
    const progress = clampNum((w.steps + 0.5 * smoothstep(0, 1, q)) / totalSteps, 0, 1);
    return {
      thighL: frontIsLeft ? -closingThigh : closingThigh,
      thighR: frontIsLeft ? closingThigh : -closingThigh,
      calfL: frontIsLeft ? 0 : -0.55 * STEP_KNEE_RAD * curve,
      calfR: frontIsLeft ? -0.55 * STEP_KNEE_RAD * curve : 0,
      footL: frontIsLeft ? 0 : -0.12 * curve,
      footR: frontIsLeft ? -0.12 * curve : 0,
      position: mix3(w.from, w.to, progress),
      bob: curve * 0.006,
      progress,
      swing: -curve * (frontIsLeft ? 1 : -1) * 0.5,
      active: curve * 0.5,
    };
  }

  const slot = (w.t1 - w.t0) / w.steps;
  const x = clampNum((tSec - w.t0) / slot, 0, w.steps);
  const idx = Math.min(w.steps - 1, Math.floor(x));
  const p = clampNum(x - idx, 0, 1);
  const swingWin = clampNum((p - 0.14) / 0.72, 0, 1);
  const travel = smoothstep(0.16, 0.84, p);
  const curve = Math.sin(Math.PI * swingWin);
  const sign = idx % 2 === 0 ? 1 : -1;
  const progress = clampNum((idx + travel) / totalSteps, 0, 1);

  const amp = smoothstep(w.t0 - 0.05, w.t0 + 0.22, tSec);
  // Sign convention (bone-local +X rotation, figure faces +Z): negative swings
  // a leg forward, positive swings it back. The body travels forward past the
  // planted foot, so the stance leg runs forward -> back (straight) while the
  // other leg swings back -> forward and is the one whose knee has to flex.
  const stanceThigh = -STEP_HIP_RAD + 2 * STEP_HIP_RAD * swingWin;
  const swingThigh = STEP_HIP_RAD - 2 * STEP_HIP_RAD * swingWin;
  // Knee flex spans the whole slot so the joint moves at a human speed instead
  // of snapping open at the ends of the narrower travel window.
  const legCurve = Math.sin(Math.PI * p);
  const swingCalf = -STEP_KNEE_RAD * legCurve;
  const stanceCalf = -0.1 * STEP_KNEE_RAD * legCurve;
  // Swing ankle dorsiflexes (toe up) to clear the floor; the stance ankle rolls
  // to toe-down as it pushes off, with a bell that is zero at both slot ends so
  // the ankle never snaps when the legs swap roles.
  const swingFoot = -0.2 * legCurve;
  const stanceFoot = 0.22 * Math.sin(Math.PI * clampNum((p - 0.4) / 0.6, 0, 1));
  const leftSwings = idx % 2 === 0;
  const a = (v: number) => v * amp;

  return {
    thighL: a(leftSwings ? swingThigh : stanceThigh),
    thighR: a(leftSwings ? stanceThigh : swingThigh),
    calfL: a(leftSwings ? swingCalf : stanceCalf),
    calfR: a(leftSwings ? stanceCalf : swingCalf),
    footL: a(leftSwings ? swingFoot : stanceFoot),
    footR: a(leftSwings ? stanceFoot : swingFoot),
    position: mix3(w.from, w.to, progress),
    bob: curve * 0.012,
    progress,
    swing: curve * sign,
    active: curve,
  };
}

/** Weight drop just after a walk ends (metres, negative = settle down). */
function settleDip(w: StepWalk, tSec: number): number {
  const tEnd = w.t1 + w.close;
  if (tSec < tEnd || tSec > tEnd + 0.35) return 0;
  return -0.006 * Math.sin((Math.PI * (tSec - tEnd)) / 0.35);
}

/* Scene 6 footfall plan: he turns and walks in three steps to the
 * over-the-shoulder spot, settles, then three steps to the side spot. */
const WALK_OTS: StepWalk = {
  from: OWNER_CHASE,
  to: OWNER_OTS,
  t0: 43.05,
  t1: 44.85,
  steps: 3,
  close: 0.35,
};
const WALK_SIDE: StepWalk = {
  from: OWNER_OTS,
  to: OWNER_SIDE,
  t0: 45.45,
  t1: 46.95,
  steps: 3,
  close: 0.35,
};

/**
 * Pure owner staging pose at film time tSec (seconds).
 * Frames 1080–1289 (t < 43 s) keep the locked Scene 5 smooth path exactly;
 * Scene 6 (t >= 43 s) replaces the glide with stepped footfalls, body bob and
 * arm swing, then a settle, so the figure reads as walking and turning.
 */
export function ownerPoseAtV5(tSec: number): OwnerPose {
  if (tSec < 43) {
    const u1 = smoothstep(36, 43, tSec);
    return {
      ...NO_LEGS,
      position: mix3(OWNER_WATCH, OWNER_CHASE, u1),
      rotationY: WATCH_ROT + (CHASE_ROT - WATCH_ROT) * u1,
      armSwing: 0,
      walkLean: 0,
    };
  }

  const u5 = smoothstep(47.3, 49.9, tSec);
  if (tSec < WALK_SIDE.t0) {
    const a = stepWalk(WALK_OTS, tSec);
    return {
      ...a,
      position: [a.position[0], a.bob + settleDip(WALK_OTS, tSec), a.position[2]],
      rotationY: CHASE_ROT + (OTS_ROT - CHASE_ROT) * a.progress,
      armSwing: a.swing,
      walkLean: a.active,
    };
  }
  const b = stepWalk(WALK_SIDE, tSec);
  return {
    ...b,
    // The settle weight drop from the OTS walk can still be finishing when the
    // second walk starts, so carry its tail through.
    position: [
      b.position[0],
      b.bob + settleDip(WALK_SIDE, tSec) + settleDip(WALK_OTS, tSec),
      b.position[2],
    ],
    rotationY:
      OTS_ROT + (SIDE_ROT - OTS_ROT) * b.progress + (SIDE_WATCH_ROT - SIDE_ROT) * u5,
    armSwing: b.swing,
    walkLean: b.active,
  };
}

function buildOwnerRoot(): THREE.Object3D {
  const src = getLoadedGLTF(OWNER_GLB).scene;
  const root = skeletonClone(src);
  root.name = 'owner_v5';
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!(mesh as THREE.SkinnedMesh).isSkinnedMesh && !mesh.isMesh) return;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    // The body mesh carries MakeHuman macro shape-key morphs that the clothes
    // mesh does not; zero the influences so the body matches the fitted tee
    // and jeans instead of poking through them.
    const skinned = mesh as THREE.SkinnedMesh;
    if (skinned.morphTargetInfluences && skinned.morphTargetInfluences.length > 0) {
      skinned.morphTargetInfluences.fill(0);
    }
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const m of mats) {
      const mat = m as THREE.MeshStandardMaterial;
      const name = (mat.name || '').toLowerCase();
      // MakeHuman exports every material alphaMode BLEND; force opaque depth
      // writes on skin/clothes/shoes/teeth and alpha-cutout on hair/lashes/eyes
      // so the skinned figure sorts correctly.
      const cutout =
        name.includes('eyebrow') ||
        name.includes('eyelash') ||
        name.includes('short01') ||
        name.includes('high-poly');
      mat.transparent = false;
      mat.depthWrite = true;
      mat.alphaTest = cutout ? 0.2 : 0;
      mat.side = THREE.FrontSide;
      mat.needsUpdate = true;
    }
  });
  return root;
}

const POSE_BONE_NAMES = [
  'upperarm_l',
  'upperarm_r',
  'lowerarm_l',
  'lowerarm_r',
  'thigh_l',
  'thigh_r',
  'calf_l',
  'calf_r',
  'foot_l',
  'foot_r',
  'spine_01',
  'spine_02',
  'head',
] as const;

interface BoneEntry {
  bone: THREE.Object3D;
  rest: THREE.Quaternion;
}

export interface OwnerV5Props {
  state: MachineState;
  frame: number;
}

export function OwnerV5({ state, frame }: OwnerV5Props) {
  const pose = useMemo(() => ownerPoseAtV5(frame / 30), [frame]);
  const groupRef = useRef<THREE.Group>(null);
  const root = useMemo(() => buildOwnerRoot(), []);
  const bones = useMemo<BoneEntry[]>(() => {
    const out: BoneEntry[] = [];
    for (const name of POSE_BONE_NAMES) {
      const bone = root.getObjectByName(name);
      if (bone) out.push({ bone, rest: bone.quaternion.clone() });
    }
    return out;
  }, [root]);

  useLayoutEffect(() => {
    const group = groupRef.current;
    if (!group) return;
    for (const b of bones) b.bone.quaternion.copy(b.rest);
    group.updateWorldMatrix(true, true);

    const qGroupInv = new THREE.Quaternion();
    const qParent = new THREE.Quaternion();
    const qDelta = new THREE.Quaternion();
    const qLocalDelta = new THREE.Quaternion();
    const axis = new THREE.Vector3();
    const rotateLocal = (name: string, ax: number, ay: number, az: number, angle: number) => {
      if (Math.abs(angle) < 1e-5) return;
      const entry = bones.find((b) => b.bone.name === name);
      if (!entry || !entry.bone.parent) return;
      group.updateWorldMatrix(true, true);
      group.getWorldQuaternion(qGroupInv).invert();
      entry.bone.parent.getWorldQuaternion(qParent).premultiply(qGroupInv);
      qDelta.setFromAxisAngle(axis.set(ax, ay, az).normalize(), angle);
      qLocalDelta.copy(qParent).invert().multiply(qDelta).multiply(qParent);
      entry.bone.quaternion.premultiply(qLocalDelta);
    };

    const action = clamp01(state.ownerAction);
    const reach = clamp01((action - 0.3) / 0.7);

    // Lower both A-pose arms to the sides (group-local Z = lateral forward axis).
    rotateLocal('upperarm_l', 0, 0, 1, -0.72);
    rotateLocal('upperarm_r', 0, 0, 1, 0.72);
    // Straighten the forearms (the MakeHuman rest pose holds them forward).
    rotateLocal('lowerarm_l', 1, 0, 0, 0.42);
    rotateLocal('lowerarm_r', 1, 0, 0, 0.42 - 0.18 * reach);
    // Lean in and reach slightly with the right arm as ownerAction grows.
    rotateLocal('spine_01', 1, 0, 0, 0.05 + 0.13 * reach);
    rotateLocal('spine_02', 1, 0, 0, 0.03 + 0.07 * reach);
    rotateLocal('upperarm_r', 1, 0, 0, -0.22 * reach);
    rotateLocal('head', 1, 0, 0, 0.04 + 0.1 * reach);
    // Stepped-walk counter-swing and forward weight lean (Scene 6 only; both
    // are exactly 0 in Scene 5, so the locked frames are unchanged).
    if (Math.abs(pose.armSwing) > 1e-5) {
      const swing = pose.armSwing * 0.18;
      rotateLocal('upperarm_l', 1, 0, 0, swing);
      rotateLocal('upperarm_r', 1, 0, 0, -swing);
    }
    if (pose.walkLean > 1e-5) {
      rotateLocal('spine_01', 1, 0, 0, 0.045 * pose.walkLean);
      rotateLocal('spine_02', 1, 0, 0, -0.025 * pose.walkLean);
    }
    // Leg cycle: thigh swings, knee flexes to clear the floor, ankle keeps the
    // sole roughly level. Order matters (parent thigh before child calf/foot);
    // rotateLocal re-reads the parent world rotation on every call.
    if (pose.thighL !== 0 || pose.thighR !== 0) {
      rotateLocal('thigh_l', 1, 0, 0, pose.thighL);
      rotateLocal('thigh_r', 1, 0, 0, pose.thighR);
      rotateLocal('calf_l', 1, 0, 0, pose.calfL);
      rotateLocal('calf_r', 1, 0, 0, pose.calfR);
      rotateLocal('foot_l', 1, 0, 0, pose.footL);
      rotateLocal('foot_r', 1, 0, 0, pose.footR);
    }
  }, [bones, pose, state.ownerAction]);

  return (
    <group
      ref={groupRef}
      name="owner_v5_instance"
      position={pose.position}
      rotation={[0, pose.rotationY, 0]}
    >
      <primitive object={root} />
    </group>
  );
}

export default OwnerV5;
