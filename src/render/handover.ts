import * as THREE from 'three/webgpu';

/** Where a thing is and how it is turned. */
export interface Place { p: THREE.Vector3; q: THREE.Quaternion }
const place = (): Place => ({ p: new THREE.Vector3(), q: new THREE.Quaternion() }), ss = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** How long it takes to set a shield down or to take it up. The simulation lets nobody walk off sooner (HEFT in engine/people.ts). */
export const LONG = 1.3;
const LINE = new THREE.CatmullRomCurve3([0, 1, 2, 3, 4].map(() => new THREE.Vector3()), false, 'centripetal'); LINE.arcLengthDivisions = 48;
/**
 * The way of a wrist from the bar behind a shield (k = 0) to its upper edge (k = 1), seen from the shield, which looks
 * to +Z: off the bar, up behind the board, over the edge and down on it. Never straight, for that goes through the board.
 */
export function way(bar: THREE.Vector3, rim: THREE.Vector3, k: number, out: THREE.Vector3) {
  const [a, b, c, d, e] = LINE.points; a.copy(bar); b.set(bar.x * .8 + rim.x * .2, bar.y + .05, bar.z - .13); c.set(rim.x, rim.y + .07, rim.z - .15); d.set(rim.x, rim.y + .115, rim.z - .015); e.copy(rim); LINE.needsUpdate = true; return LINE.getPointAt(Math.min(1, Math.max(0, k)), out);
}
const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), D = new THREE.Vector3(), E = new THREE.Vector3(), Q = new THREE.Quaternion(), R = new THREE.Quaternion();
/** Turns a joint by `by`, as seen from the room. */
function turn(o: THREE.Object3D, by: THREE.Quaternion) { o.parent!.getWorldQuaternion(R); o.quaternion.premultiply(R).premultiply(by).premultiply(R.invert()); o.updateMatrixWorld(true); }
/** Bends an arm or a leg so that its end comes to `to`, or as near as it reaches. The elbow stays on the side it is on, drawn a little towards `side`. */
export function reach(top: THREE.Object3D, mid: THREE.Object3D, end: THREE.Object3D, to: Place, side: THREE.Vector3, much: number) {
  top.getWorldPosition(A); mid.getWorldPosition(B); end.getWorldPosition(C); const l = A.distanceTo(B), m = B.distanceTo(C); D.copy(to.p).sub(A); const far = Math.min((l + m) * .998, Math.max(Math.abs(l - m) * 1.02, D.length())); D.normalize();
  E.copy(B).sub(A).addScaledVector(side, much * l); E.addScaledVector(D, -E.dot(D)).normalize(); const c = (l * l + far * far - m * m) / (2 * l * far), s = Math.sqrt(Math.max(0, 1 - c * c));
  B.sub(A).normalize(); E.multiplyScalar(s).addScaledVector(D, c).normalize(); turn(top, Q.setFromUnitVectors(B, E)); // the upper half
  mid.getWorldPosition(B); end.getWorldPosition(C).sub(B).normalize(); E.copy(A).addScaledVector(D, far).sub(B).normalize(); turn(mid, Q.setFromUnitVectors(C, E)); // the lower half
  end.parent!.getWorldQuaternion(R); end.quaternion.copy(R.invert()).multiply(to.q); end.updateMatrixWorld(true);
}

/**
 * A guard sets his shield down beside him, or takes it up. He goes down a little in the knees, the shield comes to the
 * ground on its bar, the hand lets go and goes up behind it and over its edge; or all that the other way round.
 * The movements before and after know nothing of it: each picture of theirs is bent into shape here.
 */
export class Handover {
  /** Seconds since it began; over at LONG. */ t = LONG; down = true;
  private readonly root: THREE.Object3D; private readonly of: Record<string, THREE.Object3D>; private readonly fingers: THREE.Object3D[] = []; private readonly held: THREE.Quaternion[] = [];
  private readonly from = place(); private readonly start = place(); private readonly natural = place(); private readonly other = place(); private readonly feet = [place(), place()]; private readonly to = place(); private readonly rel = place(); private readonly m = new THREE.Matrix4(); private readonly n = new THREE.Matrix4(); private readonly side = new THREE.Vector3(); private readonly one = new THREE.Vector3(); private readonly w = new THREE.Quaternion();
  constructor(root: THREE.Object3D) {
    this.root = root; const of: Record<string, THREE.Object3D> = this.of = {}; root.traverse(o => { if (/^(pelvis|spine_01|(upperarm|lowerarm|hand|thigh|calf|foot)_[lr])$/.test(o.name)) of[o.name] = o; if (/^(index|middle|ring|pinky|thumb)_\d+_l$/.test(o.name)) { this.fingers.push(o); this.held.push(o.quaternion.clone()); } });
  }
  get on() { return this.t < LONG; }
  /** Begins from where the shield was last (seen from the body) and from how the hand lay on it then (seen from the shield). */
  begin(down: boolean, shield: Place, hand: Place) { this.down = down; this.t = 0; this.from.p.copy(shield.p); this.from.q.copy(shield.q); this.start.p.copy(hand.p); this.start.q.copy(hand.q); }
  stop() { this.t = LONG; }
  /** The fingers as they are on screen, to begin from next time. */
  keep() { this.fingers.forEach((f, i) => this.held[i].copy(f.quaternion)); }
  private where(o: THREE.Object3D, out: Place) { o.updateWorldMatrix(true, false); o.matrixWorld.decompose(out.p, out.q, this.one); }
  /** First the body: down in the knees and a little forward, while the feet and the spear hand stay where they are. */
  stoop(dt: number) {
    const o = this.of, k = (this.t = Math.min(LONG, this.t + dt)) / LONG, much = this.down ? ss(0, .34, k) * (1 - ss(.44, .84, k)) : ss(.14, .5, k) * (1 - ss(.58, 1, k)); this.where(o.hand_l, this.natural);
    const w = this.down ? ss(.38, .66, k) : ss(.36, .56, k); this.fingers.forEach((f, i) => f.quaternion.slerp(this.held[i], 1 - w)); if (much < 1e-4) return;
    this.where(o.hand_r, this.other); this.where(o.foot_l, this.feet[0]); this.where(o.foot_r, this.feet[1]); const up = this.side.set(0, 1, 0);
    o.pelvis.parent!.getWorldQuaternion(R); o.pelvis.position.addScaledVector(up.applyQuaternion(R.invert()), -.2 * much); o.pelvis.updateMatrixWorld(true); this.root.getWorldQuaternion(this.w);
    turn(o.spine_01, new THREE.Quaternion().setFromAxisAngle(this.side.set(1, 0, 0).applyQuaternion(this.w), .32 * much)); turn(o.spine_01, new THREE.Quaternion().setFromAxisAngle(this.side.set(0, 0, 1).applyQuaternion(this.w), -.12 * much));
    for (const [i, s, x] of [[0, 'l', .35], [1, 'r', -.35]] as const) reach(o['thigh_' + s], o['calf_' + s], o['foot_' + s], this.feet[i], this.side.set(x, 0, 1).applyQuaternion(this.w).normalize(), .6 * much);
    reach(o.upperarm_r, o.lowerarm_r, o.hand_r, this.other, this.side.set(-.5, -.2, -.8).applyQuaternion(this.w), .3 * much);
  }
  /**
   * Then the shield and the hand. `goal` is where the movement now playing has the shield: seen from the body if it
   * stands on the ground, from the hand if it is carried. What comes out is where it is now, seen from the body.
   */
  carry(goal: Place, out: Place) {
    const k = this.t / LONG, { down, natural, rel, to, m, n } = this, one = this.one.set(1, 1, 1), home = n.copy(this.root.matrixWorld).invert(), hand = new THREE.Matrix4().compose(natural.p, natural.q, this.root.getWorldScale(new THREE.Vector3())).premultiply(home);
    // where the shield ends up, and how the hand lies on it there
    const end = new THREE.Matrix4().compose(goal.p, goal.q, one), last = new THREE.Matrix4(); if (down) last.copy(end).invert().multiply(hand); else { last.copy(end).invert(); end.premultiply(hand); } end.decompose(out.p, out.q, one); const on = place(); last.decompose(on.p, on.q, one);
    const s = down ? ss(0, .42, k) : ss(.5, 1, k); out.p.lerpVectors(this.from.p, out.p, s); out.q.slerp(this.from.q, 1 - s);
    const h = down ? ss(.34, 1, k) : ss(0, .6, k), bar = down ? this.start : on, rim = down ? on : this.start, v = down ? h : 1 - h; way(bar.p, rim.p, v, rel.p); rel.q.slerpQuaternions(bar.q, rim.q, ss(.3, .85, v));
    m.compose(out.p, out.q, one.set(1, 1, 1)).multiply(n.compose(rel.p, rel.q, one)).premultiply(this.root.matrixWorld).decompose(to.p, to.q, one); this.root.getWorldQuaternion(this.w); reach(this.of.upperarm_l, this.of.lowerarm_l, this.of.hand_l, to, this.side.set(.45, 0, -.85).applyQuaternion(this.w), .5 * Math.sin(Math.PI * k));
  }
}
