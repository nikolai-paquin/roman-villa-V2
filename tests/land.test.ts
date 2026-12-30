/* The gardens and the land: grapes one cuts oneself, fruit, the turning table, birds that come to grain, and the gate of the fold. */
import { test } from 'node:test'; import assert from 'node:assert/strict';
import { DT, idle, type Sim } from '../src/engine/sim.ts'; import { groundAt } from '../src/engine/nav.ts'; import { makeSim } from './setup.ts'; import { Horizon, shows } from '../src/engine/sight.ts';
const weight = (s: Sim) => s.harvest.total([...s.people.map(p => p.hands), s.burden]), task = (s: Sim, id: string) => s.world.tasks.find(t => t.id === id)!, run = (s: Sim, seconds: number, each?: () => void) => { for (let i = 0; i < seconds / DT; i++) { s.step(idle()); each?.(); } };
/** Stands at a spot, looks at a point and says which piece of work the hand would take up. */
const aim = (s: Sim, x: number, z: number, at: readonly number[]) => { try { s.teleport([x, 0, z], 0); } catch { return null; } const [ex, ey, ez] = s.eye, dx = at[0] - ex, dz = at[2] - ez; if (Math.hypot(dx, dz) > 2.4) return null; const input = { ...idle(), yaw: Math.atan2(dz, dx), pitch: Math.atan2(at[1] - ey, Math.hypot(dx, dz)) }; for (let i = 0; i < 3; i++) s.step(input); return s.target?.kind === 'task' ? s.target.task.id : null; };
/** Tries places all round until the work comes to hand, as a visitor would. */
const comesToHand = (s: Sim, id: string) => { const t = task(s, id); for (const d of [1.2, 1.7, 2.1, .8]) for (let k = 0; k < 16; k++) { const a = k * Math.PI / 8, q = s.taskAt(t)!; if (aim(s, q[0] + Math.cos(a) * d, q[2] + Math.sin(a) * d, q) === id) return true; } return false; };

test('a visitor cuts grapes into a basket and tips them in at the end of the row, and none are lost', async () => {
  const s = await makeSim(); s.setHours(9); const all = weight(s), rows = task(s, 'cut-grapes').rows!; assert.equal(aim(s, 158, rows.z[5] + 1.45, [158.3, groundAt(s.world, 158.3, rows.z[5]) + 1.2, rows.z[5]]), 'cut-grapes', 'no grapes within reach of the lane between the rows');
  for (let i = 0; i < 40; i++) s.help(task(s, 'cut-grapes')); assert.ok(s.burden?.small); assert.ok(s.burden!.kg >= 7.6 && s.burden!.kg < 8.3, `${s.burden!.kg} kg in a small basket`); assert.ok(Math.abs(weight(s) - all) < 1e-6);
  const before = s.harvest.get('rowend'); assert.ok(comesToHand(s, 'cut-tip-1') || comesToHand(s, 'cut-tip-2'), 'nowhere to tip them'); const had = s.burden!.kg; s.help(task(s, 'cut-tip-1')); assert.ok(s.harvest.get('rowend') >= before + had - 1e-6); assert.equal(s.burden, null); assert.ok(Math.abs(weight(s) - all) < 1e-6, 'grapes went missing');
});
test('every fruit tree, the birds and the geese are within reach of someone on foot', async () => {
  const s = await makeSim(); s.setHours(9.5); const out = s.world.tasks.filter(t => t.fruit || t.toss).map(t => t.id); assert.ok(out.length > 20); assert.deepEqual(out.filter(id => { s.snack = null; s.grain.t = 0; return !comesToHand(s, id); }), []);
});
test('a picked fruit is eaten in four bites', async () => {
  const s = await makeSim(); s.setHours(9.5); s.help(task(s, 'pick-1')); assert.ok(s.snack); assert.equal(s.helps(task(s, 'pick-2')), false, 'one at a time'); s.teleport([20, 0, 58], 0); for (let i = 0; i < 4; i++) { run(s, 1); s.step({ ...idle(), use: true }); } assert.equal(s.snack?.bites, 4); run(s, 1.2); assert.equal(s.snack, null);
});
test('the table in the aviary turns when pushed, and comes to rest', async () => {
  const s = await makeSim(); s.setHours(9.5); assert.ok(comesToHand(s, 'wheel')); const a = s.wheel.a; s.help(task(s, 'wheel')); run(s, 2); assert.ok(Math.abs(s.wheel.a - a) > .5); run(s, 30); assert.equal(s.wheel.v, 0);
});
test('the fold is open while the flock is out and shut at night, also for the visitor', async () => {
  const s = await makeSim(), gate = s.world.creatures!.flock.gate.at, through = () => { s.teleport([gate[0] + 2.2, 0, gate[1]], Math.PI); for (let i = 0; i < 3 / DT; i++) s.step({ ...idle(), forward: 1, yaw: Math.PI }); return s.pos[0] < gate[0] - .5; };
  s.setHours(12); assert.ok(s.creatures!.gate > .9); assert.ok(through(), 'the open gate stops the visitor'); s.setHours(22); assert.ok(s.creatures!.gate < .1); assert.ok(!through(), 'one can walk through the closed gate');
});
test('gardens behind the house are left out from the road, and drawn wherever they can be seen', async () => {
  const s = await makeSim(), h = new Horizon(s.built[0]), terrace: [number, number, number, number] = [110.1, 34, 30.1, 44]; assert.equal(h.sees([3, 1.7, 61], terrace, 4), false); assert.equal(h.sees([160, 1.7, 56], terrace, 4), true); assert.equal(h.sees([112, 1.7, 90], terrace, 4), true); assert.equal(h.sees([124, 1.7, 56], terrace, 4), true);
});

test('through a doorway only what stands beside the gap is left out', () => {
  const gap: [[number, number], [number, number]][] = [[[10, -1], [10, 1]]], eye: [number, number] = [0, 0], either = gap.concat([[[10, 1], [10, -1]]]);
  assert.ok(shows(either, eye, 20, 0, .5), 'straight ahead'); assert.ok(shows(either, eye, 20, 2.4, .6), 'half behind the post'); assert.ok(!shows(either, eye, 20, 8, .5), 'well to the side');
  assert.ok(shows(null, eye, 20, 8, .5), 'the whole room is open to view'); assert.ok(shows(undefined, eye, 20, 8, .5), 'a room nothing is known of');
});
