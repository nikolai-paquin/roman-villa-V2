import type { Warm } from './house.ts';
import { ease, idleWhenHidden } from './ease.ts';
import * as THREE from 'three/webgpu';
import { smoothstep, faceDirection, diffuseColor, float, max, mix, normalMap, normalView, normalViewGeometry, output, positionView, positionViewDirection, texture, uv, vec2, vec3, vec4 } from 'three/tsl';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { pictures } from './ktx.ts';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import type { Person } from '../engine/people.ts';
import type { Hero } from './hero.ts';
import { Motion, Pose, type ClipNote, type Hold, type Path } from './motion.ts';
import { home } from '../home.ts';
import { Handover } from './handover.ts';
import { MOUTHS } from '../engine/speech.ts';
interface Held { o: THREE.Object3D; prop: string; p: THREE.Vector3; q: THREE.Quaternion; when?: [number, number]; path?: Path }
/** Something worn that is no part of the figure's own file: a helmet, a sword at the hip. It lies in the file where it sits on the standing figure; `hang` is the place it swings from. */
interface Worn { prop: string; bone: string; hang?: [number, number, number] }
/** Where something that passes from the hand to the ground was last, and how far it has come on its way. */
interface Passed { list: string; k: number; seen: number; p: THREE.Vector3; q: THREE.Quaternion; fp: THREE.Vector3; fq: THREE.Quaternion; /** How the left hand last lay on the shield, seen from the shield. */ rel: { p: THREE.Vector3; q: THREE.Quaternion }; floor: boolean }

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
interface Family { file: string; far?: string; walkSpeed: number; clips: Record<string, ClipNote> }
interface Entry { name: string; family: string; file: string; far?: string; scale: number; eyeHeight: number; weave: Record<string, [number, number]>; gear?: Worn[]; /** Their own way of doing a movement: the captain stands on guard with his stick. */ own?: Record<string, string> }
/** What people.json says: who there is, which bones carry a head and eyes, and the movements of each family of clothes. */
interface Sheet { bones: Record<string, string>; weave: string; /** The rings of the mail shirts. */ rings?: string; /** Helmets, swords, shields, spears: one file for all who bear arms. */ gear?: string; families: Record<string, Family>; people: Record<string, Entry> }
const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v)), UP = new THREE.Vector3(0, 1, 0), RIGHT = new THREE.Vector3(1, 0, 0), AHEAD = new THREE.Vector3(0, 0, 1);

/** How each part of a figure takes the room's light: reflection strength, brightness, and how much of its own colour it keeps. */
const TAKE: Record<string, { shine: number; lift: number; colour: number }> = { skin_head: { shine: .3, lift: 1.15, colour: .95 }, skin_limbs: { shine: .3, lift: 1.15, colour: .95 }, eyes: { shine: .7, lift: .8, colour: 1 }, hair: { shine: .12, lift: 1.5, colour: .8 }, hairdo: { shine: .3, lift: 1.1, colour: 1 }, cloth: { shine: .35, lift: 1, colour: 1 }, linen: { shine: .35, lift: 1, colour: 1 }, leather: { shine: .6, lift: 1.15, colour: 1 }, person_far: { shine: .25, lift: 1.15, colour: .95 },
  mail: { shine: .92, lift: .6, colour: 1 }, silver: { shine: 1.15, lift: 1.05, colour: 1 }, gear_helmet: { shine: .5, lift: .78, colour: 1 }, gear_crested: { shine: .5, lift: .78, colour: 1 }, gear_sword: { shine: .5, lift: 1.1, colour: 1 }, gear_greave: { shine: .5, lift: 1.1, colour: 1 }, gear_shield: { shine: .45, lift: 1.05, colour: 1 }, gear_wood: { shine: .3, lift: 1.05, colour: 1 } };
/** Off come helmet and sword for this, and stay off until the next watch. */
const EASE = /^(sit|recline|sleep|lie_down|get_on|climb)/, ABED = /^(sleep|lie_down)/, WATCH = /^(guard|drill)$/, PASSES = new Set(['spear', 'shield', 'vine']);
const MOVE = 'move';
/** What a face can do (tools/person/portrait/join.py). On a phone only the last five, to save room. */
const FACE = ['squint', 'browIn', 'browDown', 'i', 'o', 'smile', 'blink', 'browUp', 'a', 'u', 'press'] as const, SLIM = 6;
/** What someone's mouth does at this moment, in the order of MOUTHS. Returns how much weight lies on the word, or null for silence. */
type Say = (who: Person, out: Float32Array) => number | null;
/** The middle of the bar a shield is held by, seen from the shield (tools/person/cast/gear.py). */
const BAR = new THREE.Vector3(0, .6, .0205);

/** Light goes a little way into skin and comes out again red and softened: small creases are filled, and the edge between light and shade is warm. */
class SkinLight extends (THREE.PhysicalLightingModel as N) {
  /** How open a place lies, from 0 to 1. The sun's shadow is too coarse to know that it cannot shine through a head onto the inside of the lips: with the sun behind, only what stands quite free gets any. */
  open: N = null;
  direct(a: N, b: N) { const from: N = (positionViewDirection as N).dot(a.lightDirection).negate().smoothstep(0, .6), d = this.open ? { ...a, lightColor: a.lightColor.mul(this.open.smoothstep((mix as N)(.16, .62, from), (mix as N)(.52, .96, from))) } : a; super.direct(d, b); const L = d.lightDirection, n = normalView as N, soft = (normalViewGeometry as N).normalize(), plain = n.dot(L), wrap = vec3(.15, .08, .06), bent = (k: number): N => (mix(n, soft, k) as N).normalize(), lit = vec3(bent(.55).dot(L), bent(.3).dot(L), plain).add(wrap).div(wrap.add(1)).clamp(0, 1); d.reflectedLight.directDiffuse.addAssign(d.lightColor.mul(lit.sub(plain.clamp(0, 1))).mul((diffuseColor as N).rgb).div(Math.PI)); }
}

/** Eyes, teeth and the wet rims of the lids: nothing of the sun when it stands behind the face one looks at. */
class EyeLight extends (THREE.PhysicalLightingModel as N) { direct(a: N, b: N) { super.direct({ ...a, lightColor: a.lightColor.mul(smoothstep(-.3, .2, (positionViewDirection as N).dot(a.lightDirection))) }, b); } }

/** One figure on screen. The simulation says where and why; this makes the body follow. */
class Figure {
  readonly root: THREE.Object3D; private readonly motion: Motion; private readonly family: Family; private readonly joints: THREE.Object3D[]; private readonly rest: Pose; private readonly pose: Pose; private readonly last: Pose; private readonly shown: Pose; private readonly gapQ: Float32Array; private readonly gapT: Float32Array;
  private readonly bone: Record<string, THREE.Object3D | undefined> = {}; private readonly faces: { mesh: THREE.Mesh; at: number[] }[] = []; private readonly words = new Float32Array(MOUTHS.length); private readonly look = new Float32Array(FACE.length); private warm = 0; private lift = 0; private readonly faceRest = new THREE.Quaternion(); private readonly upper: number[] = []; private readonly spine: number; private readonly pelvis: number;
  private key = ''; private back = false; private fade = 1; private fadeLong = .4; private go = 0; private spin = { left: 0, right: 0 }; private carryK = 0; private carry = ''; private head = { yaw: 0, pitch: 0 }; private dart = { yaw: 0, pitch: 0, t: 0 }; private readonly was = new THREE.Matrix4(); private fresh = true; private readonly hands = new Map<string, Held[]>(); private readonly thing: (name: string) => THREE.Object3D | null; private readonly own: Record<string, string>; private readonly worn: { pin: THREE.Group; prop: string }[] = []; private bare = false; private abed = false; private readonly passed = new Map<string, Passed>(); private beat = 0;
  constructor(root: THREE.Object3D, motion: Motion, family: Family, sheet: Sheet, scale: number, thing: (name: string) => THREE.Object3D | null, entry?: Entry) {
    this.own = entry?.own ?? {}; this.root = root; this.motion = motion; this.family = family; this.thing = thing; root.scale.setScalar(scale); const by = new Map<string, THREE.Object3D>(); root.traverse(o => { by.set(o.name, o); const d = (o as THREE.Mesh).morphTargetDictionary; if (d) this.faces.push({ mesh: o as THREE.Mesh, at: FACE.map(n => d[n] ?? -1) }); });
    for (const [k, name] of Object.entries(sheet.bones)) this.bone[k] = by.get(name); this.joints = motion.joints.map(n => by.get(n) ?? new THREE.Object3D()); const J = this.joints.length; this.rest = new Pose(J); this.pose = new Pose(J); this.last = new Pose(J); this.shown = new Pose(J); this.gapQ = new Float32Array(J * 4); this.gapT = new Float32Array(3);
    this.joints.forEach((b, j) => { b.quaternion.toArray(this.rest.q, j * 4); b.position.toArray(this.rest.t, j * 3); }); this.pelvis = motion.joints.indexOf('pelvis'); this.spine = motion.joints.indexOf('spine_01'); by.get('spine_01')?.traverse(o => { const j = motion.joints.indexOf(o.name); if (j >= 0 && j !== this.spine) this.upper.push(j); });
    root.updateMatrixWorld(true); const h = this.bone.head; if (h) { h.getWorldQuaternion(this.faceRest); root.getWorldQuaternion(this.p); this.faceRest.premultiply(this.p.invert()).invert(); }
    for (const g of entry?.gear ?? []) { const o = thing(g.prop), b = by.get(g.bone); if (!o || !b) continue; const pin = new THREE.Group(), from = root.worldToLocal(b.getWorldPosition(new THREE.Vector3())), hang = new THREE.Vector3(...g.hang ?? from.toArray()); pin.position.copy(hang).sub(from); o.position.copy(hang).negate(); pin.add(o); b.add(pin); this.worn.push({ pin, prop: g.prop }); }
  }
  private readonly q = new THREE.Quaternion(); private readonly p = new THREE.Quaternion(); private readonly r = new THREE.Quaternion(); private readonly s = new THREE.Quaternion(); private readonly v = new THREE.Vector3(); private readonly m = new THREE.Matrix4();
  /** Turns a bone by yaw then pitch as seen from the body, whatever way the bone's own axes point. */
  private bend(name: string, yaw: number, pitch: number) {
    const b = this.bone[name]; if (!b?.parent) return; b.parent.getWorldQuaternion(this.p); this.root.getWorldQuaternion(this.q); const q = this.q, inv = this.s.copy(this.p).invert();
    this.r.copy(q).multiply(new THREE.Quaternion().setFromAxisAngle(UP, yaw)).multiply(new THREE.Quaternion().setFromAxisAngle(RIGHT, -pitch)).multiply(q.clone().invert()); b.quaternion.premultiply(inv.multiply(this.r).multiply(this.p)); b.updateMatrixWorld(true);
  }
  /** Starts afresh next time: nothing to blend from after being out of sight. */
  forget() { this.fresh = true; this.passed.clear(); this.handover?.stop(); }
  /** Two movements that hold the same thing: standing on guard has a hold on the spear of its own, so the arms are not also kept as they are for walking. */
  private shares(clip: string, load: string) { const of = (n: string) => [...this.family.clips[n]?.holds ?? [], ...this.family.clips[n]?.lies ?? []].filter(h => PASSES.has(h.prop)).map(h => h.prop), a = of(load); return a.length > 0 && of(clip).some(p => a.includes(p)); }
  update(who: Person, dt: number, say?: Say) {
    const { motion, pose, last, joints } = this, J = joints.length, walkSpeed = this.family.walkSpeed * this.root.scale.x, src = who.clip === 'stow' ? 'heave' : this.own[who.clip] ?? who.clip, load = who.carry ? this.own[who.carry] ?? who.carry : '', moving = who.clip === 'idle' || !motion.has(src), key = moving ? MOVE : src, note = this.family.clips[src];
    this.root.position.set(who.pos[0], who.groundY, who.pos[2]); this.root.rotation.y = Math.PI / 2 - who.yaw; this.root.updateMatrix(); if (this.root.parent) this.root.matrixWorld.multiplyMatrices(this.root.parent.matrixWorld, this.root.matrix);
    // the movement itself
    pose.copy(this.rest); const k9 = 1 - Math.exp(-dt * 9), turning = who.turn ? who.turn.by > 0 ? 'right' : 'left' : ''; this.go += (clamp(who.speed / (walkSpeed * .55), 0, 1) - this.go) * k9; for (const side of ['left', 'right'] as const) this.spin[side] += ((turning === side ? 1 : 0) - this.spin[side]) * k9;
    if (moving) { motion.read('idle', who.clipT + who.def.id.length * 1.7, true, pose); if (this.go > .01) motion.read('walk', who.walked / walkSpeed, true, pose, this.go); for (const side of ['left', 'right'] as const) if (this.spin[side] > .01) { const n = `turn_${side}`; motion.read(n, turning === side ? who.turn!.t * motion.seconds(n) * .999 : motion.seconds(n) * .999, false, pose, this.spin[side]); } }
    else motion.read(src, who.clip !== 'stow' ? who.shown : Math.max(0, motion.seconds(src) - who.shown), note?.loop ?? true, pose); // putting a basket up is taking it down, backwards
    // a change of movement: keep the difference from the last picture and let it melt away
    if (key !== this.key || this.fresh) {
      const was = this.family.clips[this.key], back = who.clip === 'stow', ends = (n: ClipNote | undefined, first: boolean) => (first ? n?.from : n?.to)?.clip; // a load handed from the walk to the work, or back, stays in the same hands
      if (!this.fresh) { if (this.carryK > .5 && this.carry && !moving && ends(note, !back) === this.carry) { last.copy(this.shown); this.carryK = 0; } else if (load && ends(was, this.back) === load) { this.carry = load; this.carryK = 1; } } this.back = back;
      if (!this.fresh) { this.fade = 0; this.fadeLong = who.phase === 'in' || who.phase === 'undock' ? .28 : .5; this.m.copy(this.root.matrixWorld).invert().multiply(this.was); this.m.decompose(this.v, this.q, new THREE.Vector3()); // the last picture, seen from where the body hangs now
        const o = this.pelvis * 4, pt = this.pelvis * 3; this.s.fromArray(last.q, o).premultiply(this.q).toArray(last.q, o); const at = new THREE.Vector3().fromArray(last.t, pt).applyMatrix4(this.m); for (let i = 0; i < 3; i++) this.gapT[i] = at.getComponent(i) - pose.t[pt + i];
        for (let j = 0; j < J; j++) this.q.fromArray(last.q, j * 4).multiply(this.s.fromArray(pose.q, j * 4).invert()).toArray(this.gapQ, j * 4); } else this.fade = 1; this.key = key; this.fresh = false; }
    if (this.fade < 1) { this.fade = Math.min(1, this.fade + dt / this.fadeLong); const w = 1 - this.fade * this.fade * (3 - 2 * this.fade), pt = this.pelvis * 3; for (let i = 0; i < 3; i++) pose.t[pt + i] += this.gapT[i] * w; for (let j = 0; j < J; j++) { this.r.identity().slerp(this.q.fromArray(this.gapQ, j * 4), w).multiply(this.s.fromArray(pose.q, j * 4)).toArray(pose.q, j * 4); } }
    last.copy(pose); this.was.copy(this.root.matrixWorld);
    // something carried: the arms and back take it over, whatever the legs do
    const want = load && motion.has(load) && (moving || !this.shares(src, load)) ? load : ''; if (want) this.carry = want; this.carryK += ((want ? 1 : 0) - this.carryK) * (1 - Math.exp(-dt * 6));
    if (this.carryK > .01 && this.carry) { const over = this.over ??= new Pose(J); over.copy(this.rest); motion.read('idle', 0, true, over); motion.read(this.carry, who.clipT, true, over); const pv = this.pelvis * 4, sp = this.spine * 4, k = this.carryK;
      this.q.fromArray(pose.q, pv).invert().multiply(this.s.fromArray(over.q, pv)).multiply(this.r.fromArray(over.q, sp)); this.p.fromArray(pose.q, sp).slerp(this.q, k).toArray(pose.q, sp); for (const j of this.upper) this.p.fromArray(pose.q, j * 4).slerp(this.q.fromArray(over.q, j * 4), k).toArray(pose.q, j * 4); }
    this.shown.copy(pose);
    for (let j = 0; j < J; j++) { joints[j].quaternion.fromArray(pose.q, j * 4); joints[j].position.fromArray(pose.t, j * 3); } this.root.updateMatrixWorld(true); if (this.handover?.on) this.handover.stoop(dt);
    this.face(who, dt, say); this.hold(who, dt); if (this.worn.length) this.wear(who);
  }
  private over: Pose | null = null;
  /** Setting the shield down or taking it up, for those who have one. */
  private handover: Handover | null = null;
  /** Eyes lead and the head follows, turning from wherever the movement has it to whatever is being looked at. */
  private face(who: Person, dt: number, say?: Say) {
    const h = this.bone.head; if (!h) return; h.getWorldQuaternion(this.q); this.root.getWorldQuaternion(this.p); this.q.premultiply(this.p.invert()).multiply(this.faceRest); const f = this.v.copy(AHEAD).applyQuaternion(this.q), yaw = Math.atan2(f.x, f.z), pitch = Math.asin(clamp(f.y, -1, 1)), w = who.attend, far = who.gaze;
    const turn = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), dy = clamp(turn(-far.yaw * .85 - yaw), -1.05, 1.05) * w, dp = clamp(far.pitch * .8 - pitch, -.7, .7) * w, a = 1 - Math.exp(-dt * 4.5); this.head.yaw += (dy - this.head.yaw) * a; this.head.pitch += (dp - this.head.pitch) * a;
    if ((this.dart.t -= dt) < 0) this.dart = { yaw: (Math.random() - .5) * .05, pitch: (Math.random() - .5) * .035, t: .35 + Math.random() * 1.5 };
    this.bend('neck', this.head.yaw * .4, this.head.pitch * .4); this.bend('head', this.head.yaw * .6, this.head.pitch * .6); const W = this.words, weight = say?.(who, W) ?? null, talks = weight !== null; if (!talks) W.fill(0); this.lift += ((weight ?? 0) - this.lift) * Math.min(1, dt * 9); if (talks && who.speech) this.bend('head', 0, Math.sin(who.speech.t * 2.3) * .012 - this.lift * .055); // the head goes along with the weight of the words
    const ey = clamp((turn(-far.yaw - yaw) * w - this.head.yaw) + this.dart.yaw, -.5, .5), ep = clamp((far.pitch - pitch) * w - this.head.pitch + this.dart.pitch, -.32, .3); this.bend('leftEye', ey, ep); this.bend('rightEye', ey, ep);
    const [a9, i9, u9, e9, o9, s9, p9, t9] = W, greet = Math.sin(clamp(who.brow, 0, 1) * Math.PI), down = Math.max(0, -ep); this.warm += ((greet > 0 ? .42 : talks ? .10 : .05) - this.warm) * Math.min(1, dt * 1.6); const w9 = [.05 + who.blink * .25, 0, this.worn.length ? .16 : .05, i9 + e9 * .45 + s9 * .55, o9, this.warm, clamp(who.blink + down * .8 * (1 - who.blink), 0, 1), greet * .6 + this.lift * .45 + Math.max(0, ep) * .6, a9 + e9 * .55 + t9 * .32 + s9 * .05, u9, p9], k9 = 1 - Math.exp(-dt * 38);
    for (let j = 0; j < w9.length; j++) { const l = this.look; l[j] = j === 6 ? w9[j] : l[j] + (clamp(w9[j], 0, 1.1) - l[j]) * k9; } for (const g of this.faces) { const m = g.mesh.morphTargetInfluences!; for (let j = 0; j < g.at.length; j++) if (g.at[j] >= 0) m[g.at[j]] = this.look[j]; }
  }
  /** Where the lantern in their hand burns, if they have one. It is moved a little out from the leg beside it, which would otherwise glare. */
  lamp(at: THREE.Vector3) { const up = this.hands.get('peer|')?.[0]?.o, o = up?.visible ? up : this.carryK > .45 && this.carry === 'lantern' ? this.hands.get('lantern|')?.[0]?.o : null; if (!o) return false; o.getWorldPosition(at); this.v.copy(at).sub(this.root.position).setY(0).normalize(); at.addScaledVector(this.v, .28); at.y -= .28; return true; }
  /** Puts tools, bowls and baskets into the hands that use them. */
  private hold(who: Person, dt: number) {
    const back = who.clip === 'stow', on = who.phase === 'at' && who.clip !== 'idle' ? back ? who.hands ? 'heave' : '' : this.own[who.clip] ?? who.clip : '', of = who.hands ? who.hands.kg < .01 ? '_empty' : who.hands.what === 'grapes' || who.hands.what === 'must' ? '' : '_pulp' : who.clip === 'scoop' ? '_pulp' : '', now = [on, this.carryK > (this.passed.size && who.carry ? .01 : .45) && !(on && this.shares(on, this.carry)) && !this.family.clips[on]?.moves && !this.family.clips[on]?.holds?.some(h => h.prop === 'amphora') ? this.carry : ''].map(k => k && k + '|' + of); for (const [k, list] of this.hands) if (!now.includes(k)) for (const h of list) h.o.visible = false;
    for (const k of now) { if (!k) continue; let list = this.hands.get(k); if (!list) { list = []; const [clip, what] = k.split('|'), note = this.family.clips[clip]; const put = (prop: string, bone: string, at?: Hold['position'], q?: Hold['quaternion'], more: Partial<Held> = {}) => { const o = (prop === 'basket' && what ? this.thing('basket' + what) : null) ?? this.thing(prop), on = bone ? this.root.getObjectByName(bone) : this.root; if (!o || !on) return; if (at) o.position.fromArray(at); if (q) o.quaternion.fromArray(q); if (prop === 'mending' && this.worn.length) o.translateY(.030); /* over a mail shirt it lies higher on the lap */ on.add(o); list!.push({ o, prop, p: o.position.clone(), q: o.quaternion.clone(), ...more }); }; for (const h of note?.holds ?? []) put(h.prop, h.bone, h.position, h.quaternion, { when: h.when }); for (const h of note?.lies ?? []) put(h.prop, '', h.at, h.quaternion); for (const h of note?.moves ?? []) put(h.prop, '', undefined, undefined, { path: h }); if (clip === 'serve' && note?.pours_from) put('wine', '', note.pours_from.at, undefined, { when: note.moments?.pour }); if ((note?.holds?.length || note?.moves?.length) && !list.length) continue; this.hands.set(k, list); }
      const clip = k.slice(0, k.indexOf('|')), note = this.family.clips[clip], t = clip === on && note ? note.loop ? who.clipT % note.seconds : clamp(back ? note.seconds - who.clipT : who.clipT, 0, note.seconds) : 0;
      for (const h of list) { h.o.visible = !h.when || t >= h.when[0] && t < h.when[1]; if (h.path) this.along(h.path, t, h.o); else if (h.o.visible && PASSES.has(h.prop)) this.pass(h, k, dt); } }
    this.beat++; for (const [prop, w] of this.passed) if (this.beat - w.seen > 1) this.passed.delete(prop);
  }
  /** A shield set down, a spear taken in another grip: it stays where it was and then goes over, instead of jumping. */
  private pass(h: Held, list: string, dt: number) {
    const on = h.o.parent!, m = this.m.copy(this.root.matrixWorld).invert().multiply(on.matrixWorld); m.decompose(this.v, this.q, this.size); let w = this.passed.get(h.prop); if (!w) this.passed.set(h.prop, w = { list, k: 1, seen: 0, p: new THREE.Vector3(), q: new THREE.Quaternion(), fp: new THREE.Vector3(), fq: new THREE.Quaternion(), rel: { p: new THREE.Vector3(), q: new THREE.Quaternion() }, floor: on === this.root });
    if (h.prop === 'shield') { this.shield(h, w, m, list, dt); w.seen = this.beat; return; }
    if (w.list !== list) { w.list = list; w.k = 0; w.fq.copy(this.q).invert().multiply(w.q); w.fp.copy(w.p).applyMatrix4(this.m2.copy(m).invert()); }
    if (w.k < 1) { w.k = Math.min(1, w.k + dt / .6); const k = w.k * w.k * (3 - 2 * w.k); h.o.position.copy(w.fp).lerp(h.p, k); h.o.quaternion.copy(w.fq).slerp(h.q, k); } else { h.o.position.copy(h.p); h.o.quaternion.copy(h.q); }
    w.p.copy(h.o.position).applyMatrix4(m); w.q.copy(this.q).multiply(h.o.quaternion); w.seen = this.beat;
  }
  /** The shield goes between the fist behind it and the ground beside him, or is swung round in the fist. `m` is what it hangs from, seen from the body. */
  private shield(h: Held, w: Passed, m: THREE.Matrix4, list: string, dt: number) {
    const floor = h.o.parent === this.root, over = this.handover ??= new Handover(this.root), hand = this.root.getObjectByName('hand_l')!;
    if (w.list !== list) { const was = { p: w.p, q: w.q }; if (floor !== w.floor) over.begin(floor, was, w.rel); else { w.k = 0; w.fq.copy(this.q).invert().multiply(w.q); w.fp.copy(BAR).applyQuaternion(w.q).add(w.p).applyMatrix4(this.m2.copy(m).invert()); } w.list = list; w.floor = floor; }
    if (over.on) { over.carry({ p: h.p, q: h.q }, w); this.m2.copy(this.root.matrixWorld).invert().multiply(h.o.parent!.matrixWorld).invert().multiply(new THREE.Matrix4().compose(w.p, w.q, this.size.set(1, 1, 1))).decompose(h.o.position, h.o.quaternion, this.size); h.o.updateMatrixWorld(true); }
    else {
      h.o.position.copy(h.p); h.o.quaternion.copy(h.q); if (w.k < 1) { w.k = Math.min(1, w.k + dt / .6); const k = w.k * w.k * (3 - 2 * w.k), v = this.v.copy(BAR).applyQuaternion(h.q).add(h.p); h.o.quaternion.copy(w.fq).slerp(h.q, k); h.o.position.copy(BAR).applyQuaternion(h.o.quaternion).negate().add(v.lerpVectors(w.fp, v, k)); } // the bar stays in the fist
      w.p.copy(h.o.position).applyMatrix4(m); w.q.copy(this.q).multiply(h.o.quaternion); over.keep();
    }
    this.m2.copy(this.root.matrixWorld).invert().multiply(hand.matrixWorld).premultiply(new THREE.Matrix4().compose(w.p, w.q, this.size.set(1, 1, 1)).invert()).decompose(w.rel.p, w.rel.q, this.size);
  }
  private readonly m2 = new THREE.Matrix4(); private readonly size = new THREE.Vector3();
  /** Helmet and sword belong to the watch: they come off to eat, sit and sleep. The sword swings a little with the leg beside it. */
  private wear(who: Person) {
    if (EASE.test(who.clip)) { this.bare = true; this.abed ||= ABED.test(who.clip); } else if (who.carry === 'arms' || WATCH.test(who.clip)) this.bare = this.abed = false;
    for (const w of this.worn) { w.pin.visible = w.prop.startsWith('greave') ? !this.abed : !this.bare; if (w.prop === 'sword') w.pin.quaternion.identity().slerp(this.thigh ??= this.root.getObjectByName('thigh_r')?.quaternion ?? new THREE.Quaternion(), .45); }
  }
  private thigh: THREE.Quaternion | null = null;
  /** Sets a thing where its own path has it at this moment. The next basket waits on the ground before the first is up, so a loop never sees one jump. */
  private along(p: Path, t: number, o: THREE.Object3D) { const n = p.seconds.length, f = clamp(t * 15, 0, n - 1), a = Math.floor(f), b = Math.min(n - 1, a + 1), k = f - a; o.position.fromArray(p.at[a]).lerp(this.v.fromArray(p.at[b]), k); o.quaternion.fromArray(p.quaternion[a]).slerp(this.q.fromArray(p.quaternion[b]), k); }
}

interface Slot { who: Person; entry: Entry; figure: Figure | null; /** A light version for seeing across a courtyard. */ distant: Figure | null; /** Whichever of the two is on screen. */ on: Figure | null; state: 'far' | 'coming' | 'here' | 'missing'; /** How far the work of bringing them in has come, 0..1. */ part: number }
/** Within this many metres people are drawn in full. */
const close = () => ease.people;
/** Everyone who lives here. Each is fetched as the visitor comes near, and only those in sight are moved and drawn. */
export class People {
  readonly group = new THREE.Group(); readonly slots: Slot[]; private readonly sheet: Sheet; private readonly hero: Hero; private readonly loader: GLTFLoader; private readonly base: string; private readonly thing: (name: string) => THREE.Object3D | null; private weave: THREE.Texture | null = null; private rings: THREE.Texture | null = null; private readonly made = new Map<THREE.Material, THREE.Material>(); private readonly motions = new Map<string, Promise<Motion>>(); private busy = false; private tick = 0; private readonly at = new THREE.Vector3();
  /** What a speaker's mouth does; voice.ts knows. */
  mouth: Say | undefined;
  private constructor(sheet: Sheet, hero: Hero, loader: GLTFLoader, base: string, list: Person[], thing: (name: string) => THREE.Object3D | null) { this.sheet = sheet; this.hero = hero; this.loader = loader; this.base = base; this.thing = thing; this.slots = list.map(who => ({ who, entry: sheet.people[who.def.id], figure: null, distant: null, on: null, state: sheet.people[who.def.id] ? 'far' : 'missing', part: 0 })); }
  /** One of everything that is ever in somebody's hands, out of sight, so that it can be made ready behind the menu. The first lantern of the evening would hold the page up otherwise. */
  rack(): THREE.Group {
    const g = new THREE.Group(), names = new Set(['basket_empty', 'basket_pulp', 'wine']); g.name = 'rack'; g.visible = false; for (const f of Object.values(this.sheet.families)) for (const c of Object.values(f.clips)) for (const h of [...c.holds ?? [], ...c.lies ?? [], ...c.moves ?? []]) names.add(h.prop);
    for (const n of names) { const o = this.thing(n); if (o) g.add(o); } return g;
  }
  static async load(renderer: THREE.WebGPURenderer, hero: Hero, list: Person[], thing: (name: string) => THREE.Object3D | null, base = home + '/house/people/') {
    const r = await fetch(base + 'people.json'); if (!r.ok || !r.headers.get('content-type')?.includes('json')) return null; const sheet = await r.json() as Sheet, k = pictures(renderer);
    const p = new People(sheet, hero, new GLTFLoader().setKTX2Loader(k).setMeshoptDecoder(MeshoptDecoder), base, list, thing), weave = await k.loadAsync(base + sheet.weave).catch(() => null), rings = sheet.rings ? await k.loadAsync(base + sheet.rings).catch(() => null) : null; for (const t of [weave, rings]) if (t) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.anisotropy = t === rings ? 8 : 4; } p.weave = weave; p.rings = rings; return p;
  }
  private motion(family: string) { let m = this.motions.get(family); if (!m) this.motions.set(family, m = this.loader.loadAsync(this.base + this.sheet.families[family].file).then(g => { const names: string[] = []; g.scene.traverse(o => { if (o.name) names.push(o.name); }); return new Motion(names, g.animations); })); return m; }
  private readonly tools = new Map<string, THREE.Object3D>(); private arms: Promise<void> | null = null;
  /** The arms and armour that several people share. Fetched once, before the first who bears any. */
  private armoury(warm: Warm) {
    return this.arms ??= !this.sheet.gear ? Promise.resolve() : this.loader.loadAsync(this.base + this.sheet.gear).then(async g => { this.dress(g.scene); g.scene.traverse(o => o.layers.set(1)); for (const o of [...g.scene.children]) this.tools.set(o.name, o); g.scene.visible = false; this.group.add(g.scene); await warm(g.scene); this.group.remove(g.scene); }).catch(e => console.warn('The arms could not load:', e));
  }
  /** One of the arms, for near or for far, or anything else that people hold. */
  private tool(far: boolean) { return (name: string) => { const t = this.tools.get(far ? name + '_far' : name) ?? this.tools.get(name); if (!t) return this.thing(name); const g = new THREE.Group(); g.add(t.clone()); g.layers.set(1); return g; }; }
  private async bring(s: Slot, warm: Warm) {
    const [g, motion] = await Promise.all([this.file(s), this.motion(s.entry.family), s.entry.gear ? this.armoury(warm) : null]); this.files.delete(s); this.dress(g.scene, s.entry); const f = new Figure(g.scene, motion, this.sheet.families[s.entry.family], this.sheet, s.entry.scale, this.tool(false), s.entry); g.scene.traverse(o => o.layers.set(1)); f.update(s.who, 0); idleWhenHidden(g.scene).visible = false; this.group.add(g.scene); s.part = .6; await warm(g.scene, k => (s.part = .6 + .4 * k)); s.figure = f; s.state = 'here';
  }
  private readonly files = new Map<Slot, ReturnType<GLTFLoader['loadAsync']>>(); private file(s: Slot) { let p = this.files.get(s); if (!p) { this.files.set(s, p = this.loader.loadAsync(this.base + s.entry.file)); void p.then(() => (s.part = .5), () => {}); } return p; }
  private asked = false;
  /** One file for each kind of clothing holds the light versions of everyone who wears it. */
  private async bringDistant(warm: Warm) {
    for (const [name, fam] of Object.entries(this.sheet.families)) { if (!fam.far) continue; const list = this.slots.filter(s => s.entry?.family === name); if (!list.length) continue; const [g, motion] = await Promise.all([this.loader.loadAsync(this.base + fam.far), this.motion(name), list.some(s => s.entry.gear) ? this.armoury(warm) : null]); this.dress(g.scene, list[0].entry);
      for (const s of list) { const o = clone(g.scene); const others: THREE.Object3D[] = []; o.traverse(c => { if (c.name.startsWith('far_') && c.name !== s.entry.far) others.push(c); }); others.forEach(c => c.removeFromParent()); o.traverse(c => c.layers.set(1)); const f = new Figure(o, motion, fam, this.sheet, s.entry.scale, this.tool(true), s.entry); f.update(s.who, 0); idleWhenHidden(o).visible = false; this.group.add(o); if (s === list[0]) await warm(o); s.distant = f; } }
  }
  /** Swaps the file's plain materials for ones lit by the room. */
  private dress(o: THREE.Object3D, entry?: Entry) { o.traverse(c => { const m = c as THREE.Mesh; if (!m.isMesh) return; if (ease.phone) this.slim(m); const had = m.material as THREE.MeshStandardMaterial; m.castShadow = !had.transparent; m.receiveShadow = true; m.frustumCulled = false; let made = this.made.get(had); if (!made) this.made.set(had, made = this.material(had, entry?.weave?.[had.name])); m.material = made; }); }
  /** Every movement of a face takes room of its own on the graphics chip: a phone keeps the five that show most. */
  private slim(m: THREE.Mesh) { const d = m.morphTargetDictionary, g = m.geometry; if (!d) return; const keep = FACE.slice(SLIM).filter(n => n in d); for (const k of Object.keys(g.morphAttributes) as (keyof typeof g.morphAttributes)[]) { const all = g.morphAttributes[k]!; g.morphAttributes[k] = keep.map(n => all[d[n]]); } m.morphTargetDictionary = Object.fromEntries(keep.map((n, i) => [n, i])); m.morphTargetInfluences = keep.map(() => 0); }
  private material(s: THREE.MeshStandardMaterial, repeat?: [number, number]): THREE.Material {
    const m = new THREE.MeshStandardNodeMaterial(); m.name = s.name; m.color.copy(s.color); m.map = s.map; m.roughness = s.roughness; m.metalness = s.roughnessMap ? 0 : s.metalness; m.side = s.side; m.vertexColors = s.vertexColors; m.alphaTest = s.alphaTest; m.transparent = s.transparent; m.depthWrite = s.depthWrite; let thread: N = float(1), open: N = float(1), metal: N = null;
    if (s.roughnessMap) { const o: N = texture(s.roughnessMap, uv()); m.roughnessNode = s.name.startsWith('skin') ? o.g.mul(.72).add(.27) /* skin that is out in the sun all day is dry */ : o.g.mul(s.roughness); if (s.metalness > 0) m.metalnessNode = metal = o.b.mul(s.metalness * (s.name.startsWith('gear_') ? .92 : 1)); if (s.aoMap) { const worn = !!repeat; m.aoNode = worn ? (mix as N)(1, o.r, .6).max(.62) : (mix as N)(1, o.r, .65); if (worn) open = o.r.smoothstep(.02, .4).mul(.75).add(.25); } } // cloth crushed under an arm in the standing pose opens out when the arm lifts: there neither its shadow nor its creases can be believed
    if (s.name === 'mail' && repeat && this.rings && s.roughnessMap) { // real rings, up close; farther off, where a ring is finer than a pixel, what is left of them is that the shirt no longer shines like a sheet of metal
      const at: N = (uv() as N).mul(vec2(repeat[0], repeat[1])), w: N = texture(this.rings, at), xy: N = w.rg.mul(2).sub(1), lost: N = (max as N)(at.dFdx().length(), at.dFdy().length()).mul(8).smoothstep(.3, 2.4), o: N = texture(s.roughnessMap, uv()), wire: N = w.b.smoothstep(.16, .42);
      m.normalNode = (normalMap as N)(vec3(xy, xy.dot(xy).oneMinus().max(.04).sqrt()).mul(.5).add(.5)); m.roughnessNode = o.g.add(lost.mul(.26)).clamp(.2, 1); m.metalnessNode = metal = o.b.mul((mix as N)(wire, .85, lost)); m.aoNode = o.r.mul((mix as N)(w.b.mul(1.2).clamp(0, 1), .8, lost)); thread = (mix as N)(w.b.div(.62), 1, lost.mul(.6).add(.1));
    }
    // one look at one picture for three things: a graphics chip only allows sixteen pictures at once
    if (s.normalMap && s.name !== 'mail') { const at = vec2(s.normalScale.x, s.normalScale.y);
      if (repeat && this.weave) { // folds come from the figure's own maps, threads from a small repeating one
        const w: N = texture(this.weave, uv().mul(vec2(repeat[0], repeat[1]))), n: N = (texture(s.normalMap, uv()) as N).xyz.mul(2).sub(1); const kept: N = (normalMap as N)(vec3(n.xy.mul(open).add(w.rg.mul(2).sub(1).mul(.8)), n.z).mul(.5).add(.5), at), flat: N = (positionView as N).dFdx().cross((positionView as N).dFdy()).normalize(), face: N = flat.mul(flat.dot(positionViewDirection).sign());
        m.normalNode = (mix as N)(face, kept, kept.dot(face).smoothstep(.05, .45)).normalize(); // where a raised arm has turned the cloth further than its stored direction knows, believe the surface itself
        thread = (mix as N)(w.b.div(.62), 1, .25);
      } else m.normalNode = (normalMap as N)(texture(s.normalMap, uv()), at); }
    const take = TAKE[s.name] ?? (repeat ? TAKE.cloth : { shine: .5, lift: 1.1, colour: 1 });
    if (s.map) { const c: N = texture(s.map, uv()), grey = c.rgb.dot(vec3(.2126, .7152, .0722)); let a: N = c.a, own: N = (mix as N)(vec3(grey), c.rgb, take.colour).mul(take.lift);
      if (s.alphaTest > 0) { // small copies of a hair picture average out to nothing, so thin hair would vanish with distance: give the coverage back
        const img = s.map.image as { width: number; height: number }, px: N = (uv() as N).mul(vec2(img.width, img.height)), size: N = (max as N)(px.dFdx().length(), px.dFdy().length()).max(1).log2(); a = a.mul(size.mul(.22).add(1)); own = (mix as N)(own, vec3(.075, .055, .043), size.mul(.12).clamp(0, .35));
        // a hair card ends softly: how much of a pixel its hairs cover goes into the four samples a pixel has, so a hairline thins out into the skin instead of being cut out of it
        m.alphaToCoverage = true; m.alphaTest = .1; m.outputNode = vec4((output as N).rgb, a.sub(.12).mul(1.25).clamp(0, 1)); const hn = (normalViewGeometry as N).normalize(), hv = positionViewDirection as N; m.normalNode = hn.add(hv.mul(max(float(.2).sub(hn.dot(hv)), 0))).normalize().mul(faceDirection); /* a card seen from behind is lit like the hair it lies in, not like its own dark underside */ }
      m.colorNode = vec4(own.mul(thread), a); m.map = null; }
    if (s.name === 'eyes') { (m as N).setupLightingModel = () => new EyeLight(); if (s.roughnessMap) m.aoNode = (texture(s.roughnessMap, uv()) as N).g.smoothstep(.45, .72).mul(-.80).add(1); } // teeth and tongue, the dull parts of this picture, lie in the dark of the mouth
    if (s.name.startsWith('skin')) { (m as N).setupLightingModel = () => { const l = new SkinLight(); if (s.aoMap) l.open = (texture(s.aoMap, uv()) as N).r; return l; }; if (s.aoMap) { const gap: N = (texture(s.aoMap, uv()) as N).r; m.aoNode = (mix as N)(1, gap, .65).mul(gap.smoothstep(.10, .50).mul(.88).add(.12)); /* the inside of the lips must not mirror the sky */ const c: N = m.colorNode, deep: N = (texture(s.aoMap, uv()) as N).r.oneMinus(); m.colorNode = vec4(c.rgb.mul(vec3(1).add(vec3(.20, .01, -.04).mul(deep))), c.a); } } // where little light gets in, what there is has gone through skin
    const lit = this.hero.movable(m, metal && take.shine < 1 ? (mix as N)(take.shine, 1.15, metal) : take.shine, .55, undefined, s.name === 'mail' || s.name.startsWith('gear_') ? .8 : 0); // bronze plates on a leather belt shine as bronze does
    lit.lightMapNode = this.hero.kindly(lit.lightMapNode); return lit;
  }
  /** Ten more figures standing and walking about, for the speed test only. */
  private extras: { f: Figure; who: Person }[] = []; private crowded = false;
  async crowd(on: boolean, spots: [number, number, number, boolean][]) {
    if (on && !this.extras.length) { const s = this.slots.find(q => q.entry)!, fam = this.sheet.families[s.entry.family], motion = await this.motion(s.entry.family), g = await this.loader.loadAsync(this.base + s.entry.file); this.dress(g.scene, s.entry);
      spots.forEach(([x, z, yaw, walks], i) => { const who = { pos: [x, 0, z], groundY: 0, yaw, walked: i, speed: walks ? fam.walkSpeed : 0, turn: null, gaze: { yaw: .3 * Math.sin(i), pitch: 0 }, attend: 1, blink: 0, brow: 0, clip: 'idle', clipT: i * 1.3, shown: 0, carry: '', phase: 'stand', speech: null, def: { id: 'x'.repeat(i) } } as unknown as Person, o = clone(g.scene); o.traverse(c => c.layers.set(1)); this.group.add(o); this.extras.push({ who, f: new Figure(o, motion, fam, this.sheet, 1, this.thing) }); }); }
    this.crowded = on; this.extras.forEach(e => (e.f.root.visible = on));
  }
  get waiting() { return this.busy; } /** The light versions for a distance are in. */ distantIn = false; /** How many are in, of how many: guests who have yet to arrive too, or their coming would hold up a walk. */ get share(): [number, number] { const all = this.slots.filter(s => !ease.phone || !s.who.gone); return [all.filter(s => s.state === 'here' || s.state === 'missing').length, all.length]; } private readonly lampAt = new THREE.Vector3();
  /** `sees` tells whether a place is in a room that can be seen into from here. */
  update(dt: number, eye: THREE.Vector3, ahead: THREE.Vector3, sees: (x: number, z: number) => boolean, warm: Warm, walls: (x: number, z: number) => readonly [number, number, number, number] | null = () => null) {
    this.tick++; let next: Slot | null = null, best = 1e9, lamp = 1e9;
    for (const s of this.slots) {
      if (s.who.gone) { if (s.on) { s.on.root.visible = false; s.on = null; } if (!ease.phone && s.state === 'far' && best > 900) { best = 1000; next = s; } /* guests who have yet to arrive come last */ continue; }
      const p = s.who.pos, dx = p[0] - eye.x, dz = p[2] - eye.z, d = Math.hypot(dx, dz), open = sees(p[0], p[2]); if (s.state === 'far' && (!ease.phone || d < 6 || open && d < 11) && d - (open ? 40 : 0) < best) { best = d - (open ? 40 : 0); next = s; }
      const show = open && d < 170 && (d < 9 || (dx * ahead.x + dz * ahead.z) / d > .2), near = d < close() + (s.on === s.figure ? close() / 6 : 0), f = show ? near ? s.figure ?? s.distant : s.distant ?? s.figure : null;
      if (f !== s.on) { if (s.on) s.on.root.visible = false; f?.forget(); s.on = f; } if (!f) continue; f.root.visible = true;
      const every = ease.phone ? d > 30 ? 6 : d > 9 ? 2 : 1 : d > 60 ? 4 : d > 28 ? 2 : 1; if (!((this.tick + s.who.def.id.length) % every)) f.update(s.who, dt * every, this.mouth); if (d < lamp && f.lamp(this.at)) { lamp = d; this.lampAt.copy(this.at); }
    }
    this.hero.glimmer(0, lamp < 1e9 ? this.lampAt : null, lamp < 1e9 ? walls(this.lampAt.x, this.lampAt.z) : null);
    if (!this.asked) { this.asked = true; void this.bringDistant(warm).catch(e => console.warn('The far-off figures could not load:', e)).finally(() => (this.distantIn = true)); }
    if (next && !this.busy) { const s = next; if (!ease.phone) for (const a of this.slots.filter(o => o !== s && o.state === 'far' && !this.files.has(o) && !o.who.gone).slice(0, Math.max(0, 2 - this.files.size))) void this.file(a).catch(() => this.files.delete(a)); this.busy = true; s.state = 'coming'; void this.bring(s, warm).catch(e => { s.state = 'missing'; console.warn(`${s.who.def.name} could not load:`, e); }).finally(() => (this.busy = false)); }
    if (this.crowded) for (const { f, who } of this.extras) { const dx = who.pos[0] - eye.x, dz = who.pos[2] - eye.z, d = Math.hypot(dx, dz); f.root.visible = sees(who.pos[0], who.pos[2]) && (d < 9 || (dx * ahead.x + dz * ahead.z) / d > .2); /* walls hide them as they do everyone else */ if (!f.root.visible) continue; who.walked += who.speed * dt; (who as { clipT: number }).clipT += dt; f.update(who, dt); }
  }
}
