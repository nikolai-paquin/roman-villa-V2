import { test } from 'node:test'; import assert from 'node:assert/strict';
import { idle } from '../src/engine/sim.ts'; import { Flock } from '../src/engine/flock.ts'; import { makeSim, world } from './setup.ts';
const sim = await makeSim(), run = (n: number, i: Partial<ReturnType<typeof idle>> = {}) => { for (let k = 0; k < n; k++) sim.step({ ...idle(), yaw: sim.yaw, pitch: sim.pitch, ...i, use: !!i.use && k === 0 }); };
/** Metres a second over one second of going straight on, once up to speed. */
const speed = (i: Partial<ReturnType<typeof idle>> = {}) => { run(30, { forward: 1, ...i }); const [x, , z] = sim.pos; run(60, { forward: 1, ...i }); return Math.hypot(sim.pos[0] - x, sim.pos[2] - z); };
const road = () => sim.teleport([...world.spawn.at], 0); // twenty metres towards the house with nothing in the way
test('one walks at 5 metres a second, and runs faster', () => { road(); const walk = speed(); assert.ok(Math.abs(walk - 5) < .1, `walks at ${walk.toFixed(2)}`); road(); const fast = speed({ run: true }); assert.ok(fast > 7.5 && fast < 8.2, `runs at ${fast.toFixed(2)}`); });
test('a loaf in the hand does not slow the walk, and stays in the hand', () => {
  const loaf = sim.items.find(i => i.def.id === 'loaf')!; road(); (sim as unknown as { grab(i: typeof loaf): void }).grab(loaf); loaf.body.setTranslation({ x: sim.pos[0] + .7, y: sim.pos[1] + 1.2, z: sim.pos[2] }, true); run(60); assert.ok(sim.held); const p0 = loaf.body.translation(), rest = Math.hypot(p0.x - sim.pos[0], p0.z - sim.pos[2]);
  const v = speed(); assert.ok(Math.abs(v - 5) < .1, `walks at ${v.toFixed(2)}`); assert.ok(sim.held, 'still held'); const p = loaf.body.translation(), ahead = (p.x - sim.pos[0]) * Math.cos(sim.yaw) + (p.z - sim.pos[2]) * Math.sin(sim.yaw); assert.ok(ahead > rest - .2, `${ahead.toFixed(2)} m ahead, ${rest.toFixed(2)} at rest`);
});
test('hens do not take the walk of a visitor for a run', () => {
  const pass = (v: number, brisk: number) => { const f = new Flock(9, [11, 21.5], world.hens!.rect, () => 0, () => false, 4); let fled = 0; for (let i = 0; i < 60; i++) f.tick(1 / 30, [], { t: 0, at: [0, 0] }, false); const e = f.hens[0]; for (let i = -30; i < 30; i++) { f.tick(1 / 30, [[e.x + i / 30 * v, 0, e.z + 1.7]], { t: 0, at: [0, 0] }, false, brisk); if ((e as unknown as { mind: string }).mind === 'flee') fled++; } return fled; };
  assert.equal(pass(5, sim.brisk), 0); assert.ok(pass(8, sim.brisk) > 0, 'but they do run from a run'); assert.ok(pass(5, 1) > 0, 'as they did before');
});
