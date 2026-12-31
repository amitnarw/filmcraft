// Shared contract for Film 001 builders. Set coordinates (metres):
// washer front plane z=0 facing +Z (camera side), washer body z in [-0.55, 0],
// door centre T=(0,0.55,0), room x in [-1.5,1.5], y in [0,2.6], back wall z=-0.6.
// NOTE: ceiling + front wall are omitted from the 3D set so Bird's-eye / boom
// cameras can exceed the physical room (ShotComposer AN-04 / RG-03).

export type Vec3 = [number, number, number];

/** One garment's rendered pose in washer-local coordinates (metres). */
export interface GarmentPose {
  position: Vec3;
  rotZ: number;
  squashY: number;
}

export interface MachineState {
  /** cabinet world position (walk + return already applied) */
  position: Vec3;
  rotationY: number;
  /** cabinet rocking (radians) from unbalance tug */
  rockX: number;
  rockZ: number;
  /** inner tub offset from cabinet centre (x,z horizontal orbit + y), metres */
  tubOffset: Vec3;
  /** drum rotation angle, radians, monotonic in frame */
  drumAngle: number;
  /** 0..1 spin speed normalised */
  speedNorm: number;
  /**
   * Per-garment poses (8, spec order: blanket, jeans, towelA, towelB,
   * shirtA, shirtB, sweatshirt, shirtC) in washer-local coordinates,
   * from the deterministic drum-plane garment sim in motion.ts.
   * position is absolute washer-local ([x, 0.52+y, z]); render inside the
   * tub group, NOT the spinning drum group.
   */
  garments: GarmentPose[];
  /** 0..1 resonance amplitude envelope (peak ~t=32s) */
  resonanceAmp: number;
  /** 0..1 phase within current drum revolution */
  thumpPhase: number;
  /** blanket lump angle = drumAngle (stuck to drum wall) */
  blanketAngle: number;
  /** 0..1 cutaway amount: side panel removed, tub translucent */
  cutaway: number;
  /** 0..1 door swing open */
  doorOpen: number;
  /** 0..1 load redistributed (lump flattens out, clothes spread) */
  spreadAmount: number;
  /** 0..1 owner figure action intensity (reach/crouch) */
  ownerAction: number;
  /** 0..1 scuff trail opacity/length behind feet */
  scuffAmount: number;
  /** picture tilt degrees accumulated from resonance thumps */
  pictureTiltDeg: number;
  /** display countdown seconds remaining (visual only) */
  countdownSec: number;
}

export interface CameraPoseOut {
  position: Vec3;
  target: Vec3;
  /** vertical fov degrees (portrait) */
  fov: number;
  /** camera roll degrees (Dutch segment negative) */
  rollDeg: number;
  /** focus distance metres for DOF pass */
  focusDistance: number;
}

export interface ShotSpec {
  id: string;
  lexicon: string;
  startSec: number;
  endSec: number;
}
