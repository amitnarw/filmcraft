/**
 * washerAssets.ts — Film 001 v5 hero washer asset contract.
 *
 * Asset: `topfrank2013` "Washing Machine" by Francesco Coldesina (CC-BY-4.0,
 * attribution required). Derived from the raw Sketchfab glTF
 * (`assets/staging/washer/sketchfab-downloads/extracted/scene.gltf`) in
 * Blender 4.5.9: welded duplicate verts at 0.5 raw units, normalized to
 * 0.85 m tall (raw height 4194.5 units), floor z=0, separated into
 * `WasherCabinet` (22 welded components + hinge hardware) and `WasherDoor`
 * (4 welded components: outer bowl, flat panel/ring, handle, handle bit),
 * door pivot on the real vertical hinge axis (normalized xy 0.112, -0.140),
 * closed by rotating +65 deg about that axis (the source door is fixed open
 * at 65 deg). Exported to `assets/derived/washer/topfrank-hero-separated.glb`
 * and copied to `public/assets/washer/`.
 *
 * GLB coordinate frame (glTF/Three, Y up) BEFORE the rig transform:
 *   x = depth: body back at x = -0.428, cabinet front at x = +0.117,
 *       closed door front at x = +0.146; y = height 0..0.85;
 *       z = width -0.29..+0.29. Front faces +x.
 * The rig group rotates -90 deg about Y so the front faces film +Z and
 * offsets z by -0.12 so the cabinet front sits on film z ~ 0 (same as v2 bake
 * manifest: pos (0,0,-0.12), rot -90 deg, body back z = -0.548).
 *
 * Door animation: `WasherDoor.rotation.y` = +65 deg (1.134 rad) is CLOSED;
 * rotation.y = 0 is the original open pose. Use `setWasherDoorOpen()`.
 */
import type { Object3D } from 'three';
import { Euler, Quaternion, Vector3 } from 'three';
import type { MachineState, Vec3 } from '../types';

export const WASHER_GLB = 'assets/washer/topfrank-hero-separated.glb';

export const WASHER_RIG = {
  /** rest transform of the washer assembly in film room coordinates */
  basePosition: [0, 0, -0.12] as Vec3,
  baseRotationY: -Math.PI / 2,
  heightM: 0.85,
  bodyBackLocalX: -0.428,
  cabinetFrontLocalX: 0.117,
  closedDoorFrontLocalX: 0.146,
  /** closed hinge rotation about local Y (radians); 0 = open 65 deg */
  doorClosedRotationY: (65 * Math.PI) / 180,
  /** vertical hinge axis in GLB-local x/z (pivot translation in the GLB) */
  hingeLocal: [0.112, 0.14] as [number, number],
  /** drum interior centre in washer-local (pre-rig) coordinates, axis along +x */
  drumCenterLocal: [-0.16, 0.469, 0] as Vec3,
  drumRadius: 0.185,
  nodeNames: { cabinet: 'WasherCabinet', door: 'WasherDoor' },
} as const;

/** Minimal washer pose props accepted by SetV5 (`MachineState` is assignable). */
export type WasherPose = Pick<MachineState, 'position' | 'rotationY' | 'rockX' | 'rockZ' | 'doorOpen'>;

/** Set the door opening: 0 = closed (Scene 1 default), 1 = open 65 deg. */
export function setWasherDoorOpen(door: Object3D | null | undefined, doorOpen: number): void {
  if (!door) return;
  const clamped = Math.min(1, Math.max(0, doorOpen));
  door.rotation.y = WASHER_RIG.doorClosedRotationY * (1 - clamped);
}

/**
 * World transform of the washer-local frame (pre-rig GLB coordinates) for a
 * given dynamic washer pose. Cloth/water/sim layers can multiply this by
 * washer-local points (e.g. `WASHER_RIG.drumCenterLocal`) to place dynamic
 * content inside the cabinet, or pass the returned position/quaternion to a
 * `<group>`.
 */
export function washerLocalToWorldPose(
  pose?: Partial<Pick<MachineState, 'position' | 'rotationY' | 'rockX' | 'rockZ'>>,
): { position: Vec3; rotation: Vec3; quaternion: [number, number, number, number] } {
  const pos = pose?.position ?? [0, 0, 0];
  const rockX = pose?.rockX ?? 0;
  const rotY = pose?.rotationY ?? 0;
  const rockZ = pose?.rockZ ?? 0;
  const qStateQuat = new Quaternion().setFromEuler(new Euler(rockX, rotY, rockZ, 'XYZ'));
  const qBase = new Quaternion().setFromAxisAngle(new Vector3(0, 1, 0), WASHER_RIG.baseRotationY);
  const q = qStateQuat.clone().multiply(qBase);
  const base = new Vector3(WASHER_RIG.basePosition[0], WASHER_RIG.basePosition[1], WASHER_RIG.basePosition[2]);
  base.applyQuaternion(qStateQuat).add(new Vector3(pos[0], pos[1], pos[2]));
  return {
    position: [base.x, base.y, base.z],
    rotation: [rockX, rotY, rockZ],
    quaternion: [q.x, q.y, q.z, q.w],
  };
}

export const WASHER_ATTRIBUTION =
  'Washing Machine (topfrank2013 / Francesco Coldesina), CC-BY-4.0, https://sketchfab.com/3d-models/washing-machine-67549616d13246cfb1a540f9d6969078 — modified: welded, normalized 0.85 m, door separated on hinge and closed for Scene 1.';
