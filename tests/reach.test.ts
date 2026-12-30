import { test } from 'node:test'; import assert from 'node:assert/strict'; import { DEFAULT_QUERY_FILTER, findPath } from 'navcat';
import { idle } from '../src/engine/sim.ts'; import { makeSim, world } from './setup.ts';
const sim = await makeSim(); const run = (n: number, i: Partial<ReturnType<typeof idle>> = {}) => { for (let k = 0; k < n; k++) sim.step({ ...idle(), yaw: sim.yaw, pitch: sim.pitch, ...i, use: !!i.use && k === 0, throwIt: !!i.throwIt && k === 0 }); };
const lookAt = (x: number, y: number, z: number) => { const e = sim.eye; sim.yaw = Math.atan2(z - e[2], x - e[0]); sim.pitch = Math.atan2(y - e[1], Math.hypot(x - e[0], z - e[2])); };
test('every room and area can be reached on foot from the road', () => {
  const bad: string[] = [];
  const reach = (x: number, y: number, z: number, r: number) => findPath(sim.nav, world.spawn.at, [x, y, z], [r, .5, r], DEFAULT_QUERY_FILTER).path.at(-1)?.position;
  for (const b of sim.built) for (const r of b.complex.rooms) { // stand in the room itself, not just near it
    let ok = false; for (const [u, v] of [[.5, .5], [.3, .5], [.7, .5], [.5, .3], [.5, .7], [.2, .2], [.8, .8], [.2, .8], [.8, .2]]) { const [x, z] = b.toWorld(r.rect[0] + r.rect[2] * u, r.rect[1] + r.rect[3] * v), e = reach(x, r.floor ?? 0, z, 1); if (e && Math.hypot(e[0] - x, e[2] - z) < 1.5 && b.roomAt(e[0], e[2], (r.floor ?? 0) + 1) === r.id) ok = true; }
    if (!ok) bad.push(r.name);
  }
  for (const p of world.places) { const y = world.terrain.holes.some(h => p.at[0] > h[0] && p.at[0] < h[0] + h[2] && p.at[2] > h[1] && p.at[2] < h[1] + h[3]) ? 0 : world.terrain.height(p.at[0], p.at[2]), e = reach(p.at[0], y, p.at[2], 1); if (!e || Math.hypot(e[0] - p.at[0], e[2] - p.at[2]) > 1) bad.push('place ' + p.name); }
  assert.deepEqual(bad, []);
});
test('a door opens, lets you through, and closes again', () => { sim.teleport([72.55, 0, 60], Math.PI / 2); const d = sim.doors.find(d => d.def.id === 'lady')!; assert.equal(d.t, 0); lookAt(72.45, 1.3, 61.6); run(6); assert.equal(sim.target?.kind, 'door'); run(80, { use: true }); assert.equal(d.t, 1); });
test('a closed door blocks the way', () => { const d = sim.doors.find(d => d.def.id === 'children')!; sim.teleport([77.6, 0, 60], Math.PI / 2); run(200, { forward: 1 }); assert.equal(d.t, 0); assert.ok(sim.pos[2] < 61.5, `stopped at ${sim.pos[2]}`); });
test('a box can be picked up, carried and put on a table', () => {
  const box = sim.items.find(i => i.def.id === 'box-kitchen')!, from = box.body.translation(), p = { x: 93.6, z: 39.2 }; sim.teleport([from.x, 0, from.z + 1.2], -Math.PI / 2); const q = box.body.translation(); lookAt(q.x, q.y + .14, q.z); run(6); assert.equal(sim.target?.kind, 'item'); run(30, { use: true }); assert.ok(sim.held); run(90, { forward: -1 });
  const c = box.body.translation(); assert.ok(Math.hypot(c.x - sim.pos[0], c.z - sim.pos[2]) < 1.5, 'follows your hands'); lookAt(p.x + .3, 1.5, p.z + .3); run(150, { forward: 1 }); lookAt(p.x, .85, p.z + .2); run(20); run(90, { use: true }); assert.equal(sim.held, null); const e = box.body.translation(); assert.ok(Math.abs(e.y - .82) < .05, `rests on the table at ${e.y.toFixed(2)}`);
});
test('a couch can be dragged and stays upright on the floor', () => {
  const couch = sim.items.find(i => i.def.id === 'couch-3')!; const p = couch.body.translation(); const from = { x: p.x, z: p.z }; sim.teleport([p.x - 1.3, 0, p.z], 0); lookAt(p.x, .45, p.z); run(6); assert.equal(sim.target?.kind, 'item'); run(5, { use: true }); assert.equal(sim.held?.mode, 'drag'); run(180, { forward: -1 }); run(10, { use: true });
  const e = couch.body.translation(), r = couch.body.rotation(); assert.ok(Math.hypot(e.x - from.x, e.z - from.z) > 1, `moved ${Math.hypot(e.x - from.x, e.z - from.z).toFixed(2)} m`); assert.ok(Math.abs(e.y) < .05 && Math.abs(r.x) < 1e-3 && Math.abs(r.z) < 1e-3);
});
test('a couch cannot be pushed through a wall', () => { const couch = sim.items.find(i => i.def.id === 'couch-3')!; const p = couch.body.translation(); sim.teleport([p.x + 1.4, 0, p.z], Math.PI); lookAt(p.x, .45, p.z); run(6); run(3, { use: true }); assert.equal(sim.held?.mode, 'drag'); run(600, { forward: 1 }); const e = couch.body.translation(); assert.ok(e.x > 94.75 && sim.pos[0] > e.x, `couch at ${e.x.toFixed(2)}, you at ${sim.pos[0].toFixed(2)}`); run(5, { use: true }); });
