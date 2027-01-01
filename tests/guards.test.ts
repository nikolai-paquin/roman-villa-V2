/* The armed men: the visitor finds the gate held, somebody is always up, and those who walk together stay together. */
import { test } from 'node:test'; import assert from 'node:assert/strict';
import { DT, idle } from '../src/engine/sim.ts'; import { makeSim, world } from './setup.ts';
const men = ['captain', 'guard1', 'guard2', 'guard3', 'guard4', 'guard5'], half = [...Array(48).keys()].map(i => i / 2);
const busy = (id: string, h: number) => world.people.find(p => p.id === id)!.day.find(b => b.from < b.to ? h >= b.from && h < b.to : h >= b.from || h < b.to)!;

test('at any hour somebody armed is on his feet', () => {
  for (const h of half) assert.ok(men.some(id => busy(id, h).steps.some(s => s.carry === 'arms')), `nobody is on guard at ${h}`);
});
test('whoever comes up the road in the morning meets two armed men at the gate and one at the door', async () => {
  const sim = await makeSim(); const at = () => sim.people.filter(p => men.includes(p.def.id)).map(p => p.spot?.id ?? ''), n = (what: string) => at().filter(s => s.startsWith(what)).length;
  assert.equal(n('post-gate'), 2, String(at())); assert.ok(n('post-door') + n('door-pace') >= 1, String(at()));
});
for (const [a, b, from] of [['guard1', 'guard3', 15.6], ['watchman', 'guard4', 23]] as const) test(`${a} and ${b} go round side by side`, async () => {
  const sim = await makeSim(); sim.teleport([20, 0, 49.5], 0); sim.setHours(from); const p = sim.people.find(q => q.def.id === a)!, q = sim.people.find(r => r.def.id === b)!, went = p.walked; let near = 0, all = 0;
  for (let i = 0; i < 260 / DT; i++) { sim.step(idle()); if (i > 60 / DT && i % 30 === 0) { all++; if (Math.hypot(p.pos[0] - q.pos[0], p.pos[2] - q.pos[2]) < 4) near++; } }
  assert.ok(p.walked - went > 60, `only walked ${(p.walked - went).toFixed(0)} m`); assert.ok(near / all > .85, `together only ${(near / all * 100).toFixed(0)}% of the time`);
});
