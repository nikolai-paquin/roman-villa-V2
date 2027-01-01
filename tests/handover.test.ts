import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from 'three/webgpu';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Motion, Pose } from '../src/render/motion.ts';
import { Handover, LONG, way } from '../src/render/handover.ts';

const sheet = JSON.parse(readFileSync('public/house/people/people.json', 'utf8')).families.tunic.clips, glb = readFileSync('public/house/people/guard2.glb'), file = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString());
/** The bones of a guard as they stand in his file, without his body. */
function bones() {
  const all = file.nodes.map((n: { name?: string; translation?: number[]; rotation?: number[]; scale?: number[] }) => { const o = new THREE.Object3D(); o.name = n.name ?? ''; if (n.translation) o.position.fromArray(n.translation); if (n.rotation) o.quaternion.fromArray(n.rotation as [number, number, number, number]); if (n.scale) o.scale.fromArray(n.scale); return o; });
  const root = new THREE.Object3D(); file.nodes.forEach((n: { children?: number[] }, i: number) => n.children?.forEach(c => all[i].add(all[c]))); for (const o of all) if (!o.parent) root.add(o); root.position.set(3, .2, -5); root.rotation.y = 2.1; root.updateMatrixWorld(true); return root;
}
const hang = (h: { position: number[]; quaternion: number[] }) => ({ p: new THREE.Vector3().fromArray(h.position), q: new THREE.Quaternion().fromArray(h.quaternion) });
const held = hang(sheet.arms.holds.find((h: { prop: string }) => h.prop === 'shield')), lies = sheet.guard.lies.find((h: { prop: string }) => h.prop === 'shield'), stands = hang({ position: lies.at, quaternion: lies.quaternion });
const wrist = (p: THREE.Vector3, q: THREE.Quaternion) => { const m = new THREE.Matrix4().compose(p, q, new THREE.Vector3(1, 1, 1)).invert(); const o = { p: new THREE.Vector3(), q: new THREE.Quaternion() }; m.decompose(o.p, o.q, new THREE.Vector3()); return o; };
/** The board, seen from itself: its back at this place, and whether a place is in it. Its middle is hollow, for the fist. */
const back = (x: number) => .055 - 1.19 * x * x, within = (v: THREE.Vector3) => v.y > .01 && v.y < 1.175 && Math.abs(v.x) < .32 && Math.hypot(v.x, v.y - .6) > .08 && v.z > back(v.x) + .003 && v.z < back(v.x) + .03;

test('the way from the bar to the edge goes round the board, not through it', () => {
  const bar = wrist(held.p, held.q).p, rim = new THREE.Vector3(-.03, 1.2, .05), at = new THREE.Vector3(), last = new THREE.Vector3(); way(bar, rim, 0, last); assert.ok(last.distanceTo(bar) < 1e-6); let longest = 0;
  for (let i = 1; i <= 200; i++) { way(bar, rim, i / 200, at); longest = Math.max(longest, at.distanceTo(last)); assert.ok(!within(at), `in the board at ${i / 200}`); if (at.y < 1.19 && at.y > .72) assert.ok(at.z < back(at.x) - .03 || at.y > 1.15, `too near at ${i / 200}: ${at.toArray()}`); last.copy(at); }
  assert.ok(last.distanceTo(rim) < 1e-6); assert.ok(longest < .012, 'it goes evenly');
});

/** The movements as they really play: standing with the shield on the arm, and standing on guard with a hand on its edge. */
async function poses() {
  const raw = readFileSync('public/house/people/clips_tunic.glb'), g = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.byteLength) as ArrayBuffer, ''); const root = bones(), joints: THREE.Object3D[] = []; root.traverse(o => { if (o.name) joints.push(o); }); const motion = new Motion(joints.map(o => o.name), g.animations);
  const of = (names: string[]) => { const pose = new Pose(joints.length); joints.forEach((o, i) => { o.quaternion.toArray(pose.q, i * 4); o.position.toArray(pose.t, i * 3); }); for (const n of names) assert.ok(motion.read(n, 0, true, pose), n); return pose; }, carried = of(['idle', 'arms']), guard = of(['guard']), a = new THREE.Quaternion(), b = new THREE.Quaternion();
  return { root, stand(k: number) { joints.forEach((o, i) => { a.fromArray(carried.q, i * 4); b.fromArray(guard.q, i * 4); o.quaternion.copy(a).slerp(b, k); o.position.fromArray(carried.t, i * 3).lerp(new THREE.Vector3().fromArray(guard.t, i * 3), k); }); root.updateMatrixWorld(true); } };
}

for (const down of [true, false]) test(`setting the shield ${down ? 'down' : 'up again'}: no finger in the board, no jump, feet stay`, async () => {
  const { root, stand } = await poses(), by = (n: string) => root.getObjectByName(n)!, over = new Handover(root), hand = by('hand_l'), parts: THREE.Object3D[] = []; root.traverse(o => { if (/^(hand|index|middle|ring|pinky|thumb).*_l$/.test(o.name)) parts.push(o); });
  const out = { p: new THREE.Vector3(), q: new THREE.Quaternion() }, one = new THREE.Vector3(1, 1, 1), m = new THREE.Matrix4(), from = { p: new THREE.Vector3(), q: new THREE.Quaternion() }, rel = { p: new THREE.Vector3(), q: new THREE.Quaternion() }, seen = () => new THREE.Matrix4().copy(root.matrixWorld).invert().multiply(hand.matrixWorld);
  stand(down ? 0 : 1); const first = down ? seen().multiply(new THREE.Matrix4().compose(held.p, held.q, one)) : new THREE.Matrix4().compose(stands.p, stands.q, one); first.decompose(from.p, from.q, one); first.invert().multiply(seen()).decompose(rel.p, rel.q, one); over.keep(); over.begin(down, from, rel);
  const spear = by('hand_r'), feet = ['foot_l', 'foot_r'].map(by), v = new THREE.Vector3(), was = hand.getWorldPosition(new THREE.Vector3()), shield = from.p.clone(), before = new Map<THREE.Object3D, THREE.Vector3>(); let n = 0;
  while (over.on) {
    const k = Math.min(1, over.t / .28); stand(down ? k : 1 - k); const planted = [...feet, spear].map(o => o.getWorldPosition(new THREE.Vector3())); // the picture of the movement that plays
    over.stoop(1 / 60); if (!over.on) break; over.carry(down ? stands : held, out); n++; const at = over.t.toFixed(2);
    m.compose(out.p, out.q, one.set(1, 1, 1)).premultiply(root.matrixWorld).invert(); for (const o of parts) { const q = o.getWorldPosition(new THREE.Vector3()).applyMatrix4(m), p = before.get(o); assert.ok(!within(q), `${o.name} in the board at ${at}: ${q.toArray().map(a => a.toFixed(3))}`); if (p) for (let i = 1; i < 5; i++) assert.ok(!within(v.lerpVectors(p, q, i / 5)), `${o.name} went through the board at ${at}`); before.set(o, q); }
    hand.getWorldPosition(v); assert.ok(v.distanceTo(was) < .06, `the hand jumps ${v.distanceTo(was).toFixed(3)} at ${at}`); was.copy(v); assert.ok(out.p.distanceTo(shield) < .05, `the shield jumps at ${at}`); shield.copy(out.p);
    [...feet, spear].forEach((o, i) => assert.ok(o.getWorldPosition(v).distanceTo(planted[i]) < .02, `${o.name} moved at ${at}`));
  }
  assert.ok(n > 60 && Math.abs(n / 60 - LONG) < .05);
  // and when it is over, the movement that plays takes on without a jump
  stand(down ? 1 : 0); assert.ok(hand.getWorldPosition(v).distanceTo(was) < .03, 'the hand jumps at the end'); const end = down ? new THREE.Matrix4().compose(stands.p, stands.q, one) : seen().multiply(new THREE.Matrix4().compose(held.p, held.q, one)); assert.ok(out.p.distanceTo(new THREE.Vector3().setFromMatrixPosition(end)) < .03, 'the shield jumps at the end');
});

test('the simulation waits exactly as long as it takes', () => { assert.equal(Number(/const HEFT = ([\d.]+);/.exec(readFileSync('src/engine/people.ts', 'utf8'))![1]), LONG); });
