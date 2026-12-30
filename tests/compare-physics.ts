/** The same villa and the same loose objects in both physics engines: node tests/compare-physics.ts */
import RAPIER from '@dimforge/rapier3d-compat'; import initJolt from 'jolt-physics'; import { gzipSync } from 'node:zlib'; import { readFileSync } from 'node:fs';
import { world } from '../worlds/roman-villa/estate.ts'; import { buildComplex } from '../src/engine/build.ts';
type V = [number, number, number]; interface Box { at: V; half: V; mass: number }
interface Engine { name: string; add(b: Box): number; step(): void; at(i: number): V; speed(i: number): number; push(i: number, v: V): void; awake(): number }
const DT = 1 / 60, statics: Box[] = [];
for (const c of world.complexes) { const b = buildComplex(c); if (!c.rotY) for (const s of b.solids) statics.push({ at: [s.x + s.w / 2, (s.y0 + s.y1) / 2, s.z + s.d / 2], half: [s.w / 2, (s.y1 - s.y0) / 2, s.d / 2], mass: 0 }); }

async function rapier(): Promise<Engine> { await RAPIER.init();
  const w = new RAPIER.World({ x: 0, y: -9.81, z: 0 }), v: RAPIER.RigidBody[] = []; w.timestep = DT;
  for (const s of statics) w.createCollider(RAPIER.ColliderDesc.cuboid(...s.half).setTranslation(...s.at).setFriction(.6));
  return { name: 'Rapier', add: b => { const r = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(...b.at)); w.createCollider(RAPIER.ColliderDesc.cuboid(...b.half).setMass(b.mass).setFriction(.6).setRestitution(.05), r); return v.push(r) - 1; }, step: () => w.step(),
    at: i => { const p = v[i].translation(); return [p.x, p.y, p.z]; }, speed: i => { const p = v[i].linvel(); return Math.hypot(p.x, p.y, p.z); }, push: (i, a) => v[i].setLinvel({ x: a[0], y: a[1], z: a[2] }, true), awake: () => v.filter(b => !b.isSleeping()).length };
}
async function jolt(): Promise<Engine> {
  const J = await initJolt(), set = new J.JoltSettings(), pair = new J.ObjectLayerPairFilterTable(2); set.mMaxWorkerThreads = 0; pair.EnableCollision(0, 1); pair.EnableCollision(1, 1);
  const bp = new J.BroadPhaseLayerInterfaceTable(2, 2), l0 = new J.BroadPhaseLayer(0), l1 = new J.BroadPhaseLayer(1); bp.MapObjectToBroadPhaseLayer(0, l0); bp.MapObjectToBroadPhaseLayer(1, l1);
  set.mObjectLayerPairFilter = pair; set.mBroadPhaseLayerInterface = bp; set.mObjectVsBroadPhaseLayerFilter = new J.ObjectVsBroadPhaseLayerFilterTable(bp, 2, pair, 2);
  const j = new J.JoltInterface(set), sys = j.GetPhysicsSystem(), bi = sys.GetBodyInterface(), v: InstanceType<typeof J.Body>[] = []; sys.SetGravity(new J.Vec3(0, -9.81, 0));
  const make = (b: Box, still: boolean) => { const shape = new J.BoxShape(new J.Vec3(...b.half), Math.min(.01, ...b.half.map(h => h * .5))), s = new J.BodyCreationSettings(shape, new J.RVec3(...b.at), new J.Quat(0, 0, 0, 1), still ? J.EMotionType_Static : J.EMotionType_Dynamic, still ? 0 : 1); s.mFriction = .6; if (!still) { s.mRestitution = .05; s.mOverrideMassProperties = J.EOverrideMassProperties_CalculateInertia; s.mMassPropertiesOverride.mMass = b.mass; } const body = bi.CreateBody(s); bi.AddBody(body.GetID(), still ? J.EActivation_DontActivate : J.EActivation_Activate); return body; };
  for (const s of statics) make(s, true); sys.OptimizeBroadPhase();
  return { name: 'Jolt', add: b => v.push(make(b, false)) - 1, step: () => j.Step(DT, 1), at: i => { const p = v[i].GetPosition(); return [p.GetX(), p.GetY(), p.GetZ()]; }, speed: i => v[i].GetLinearVelocity().Length(), push: (i, a) => bi.SetLinearVelocity(v[i].GetID(), new J.Vec3(...a)), awake: () => v.filter(b => b.IsActive()).length };
}
const time = (e: Engine, n: number) => { const t: number[] = []; for (let i = 0; i < n; i++) { const a = performance.now(); e.step(); t.push(performance.now() - a); } t.sort((a, b) => a - b); return { avg: +(t.reduce((s, v) => s + v, 0) / n).toFixed(3), worst: +t[Math.floor(n * .99)].toFixed(3) }; };
const rows: Record<string, unknown>[] = [];
for (const make of [rapier, jolt]) for (const count of [100, 400]) {
  const e = await make(), yard = (i: number): V => [44 + (i % 20) * 1.1, 0, 44 + Math.floor(i / 20) * 1.3];
  const stacks = Math.floor(count / 8), tops: [number, V][] = []; // stacks of eight boxes standing in the farmyard
  for (let s = 0; s < stacks; s++) for (let k = 0; k < 8; k++) { const p = yard(s), id = e.add({ at: [p[0], .02 + .2 + k * .402, p[2]], half: [.26, .2, .2], mass: 7 }); if (k === 7) tops.push([id, [p[0], 0, p[2]]]); }
  for (let i = 0; i < 60; i++) e.step(); const settle = time(e, 540), lean = Math.max(...tops.map(([i, p]) => Math.hypot(e.at(i)[0] - p[0], e.at(i)[2] - p[2]))), fell = tops.filter(([i]) => e.at(i)[1] < 2.8).length, idle = e.awake();
  for (let s = 0; s < stacks; s++) e.push(s * 8 + 6, [2.5, .5, .6]); const crash = time(e, 300); // knock every stack over
  let under = 0, moving = 0; for (let i = 0; i < 600; i++) e.step(); for (let i = 0; i < stacks * 8; i++) { if (e.at(i)[1] < -.2) under++; if (e.speed(i) > .05) moving++; }
  // slide a couch into a wall for two seconds
  const c = e.add({ at: [80, .35, 56], half: [1.1, .33, .45], mass: 45 }); let deep = 0; for (let i = 0; i < 240; i++) { e.push(c, [0, -.2, 1.5]); e.step(); deep = Math.max(deep, e.at(c)[2]); }
  rows.push({ engine: e.name, objects: stacks * 8, 'standing ms': settle.avg, 'stacks fallen': `${fell}/${stacks}`, 'lean cm': +(lean * 100).toFixed(2), 'awake after 10 s': idle, 'crash ms': crash.avg, 'crash worst ms': crash.worst, 'through floor': under, 'never settled': moving, 'couch stops at z': +deep.toFixed(3) });
}
console.table(rows);
const gz = (p: string) => (gzipSync(readFileSync(p)).length / 1024).toFixed(0) + ' KB'; const rp = 'node_modules/@dimforge/rapier3d-compat/';
console.log('download, compressed: Rapier', gz(rp + (JSON.parse(readFileSync(rp + 'package.json', 'utf8')).module ?? 'rapier.mjs').replace('./', '')), '· Jolt', gz('node_modules/jolt-physics/dist/jolt-physics.wasm-compat.js'));
process.exit(0);
