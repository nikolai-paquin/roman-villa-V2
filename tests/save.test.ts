/* A visit that is saved and opened again is as it was left. */
import { test } from 'node:test'; import assert from 'node:assert/strict';
import { DT, idle, type Saved } from '../src/engine/sim.ts'; import { makeSim } from './setup.ts';
test('saving and opening again puts everything back', async () => {
  const a = await makeSim(); a.setHours(14.2); a.days = 3; const box = a.items.find(i => i.def.how === 'carry')!, door = a.doors.find(d => d.def.id === 'children')!, talk = a.people.find(p => p.def.id === 'steward')!; box.body.setTranslation({ x: 77, y: 1, z: 59.5 }, true); a.teleport([72.55, 0, 60], 1.2); a.setDoor('children', true, talk); assert.equal(door.rest, 1); talk.met = 80; talk.said.add('steward-talk-1'); a.scenes.get('door')!.i = 2; for (let i = 0; i < 4 / DT; i++) a.step(idle());
  const kept = JSON.parse(JSON.stringify(a.save())) as Saved, b = await makeSim(); assert.ok(b.load(kept)); const box2 = b.items.find(i => i.def.id === box.def.id)!, p = box.body.translation(), q = box2.body.translation();
  assert.ok(Math.hypot(p.x - q.x, p.y - q.y, p.z - q.z) < .02, 'the box moved'); assert.ok(Math.abs(b.hours - a.hours) < .001); assert.equal(b.days, 3); assert.ok(Math.hypot(b.pos[0] - a.pos[0], b.pos[2] - a.pos[2]) < .05); assert.equal(b.doors.find(d => d.def.id === 'children')!.target, 1); assert.ok(b.people.find(p => p.def.id === 'steward')!.said.has('steward-talk-1')); assert.equal(b.scenes.get('door')!.i, 2);
  for (let i = 0; i < 10 / DT; i++) b.step(idle()); assert.equal(b.stats.offMap, 0); const again = JSON.stringify(b.save()); assert.ok(again.length < 40000, `a saved visit is ${again.length} letters`);
});
test('starting again undoes everything, and a damaged save is not trusted', async () => {
  const a = await makeSim(), blank = a.save(), box = a.items.find(i => i.def.how === 'carry')!; assert.equal(Object.keys(blank.items).length, 0); box.body.setTranslation({ x: 77, y: 1, z: 59.5 }, true); a.people[0].met = 5; assert.ok(a.load(blank)); const t = box.body.translation(); assert.ok(Math.hypot(t.x - box.def.at[0], t.z - box.def.at[2]) < .01); assert.equal(a.people[0].met, -99);
  assert.equal(a.load({} as Saved), false); assert.equal(a.load(null as unknown as Saved), false); assert.ok(a.load({ v: 1, hours: NaN, days: 0, pos: [1e9, 0, 0], yaw: 0, doors: { nonsense: [1, 1] }, items: { [box.def.id]: [NaN, 0, 0, 0, 0, 0, 1], nonsense: [1, 2, 3, 0, 0, 0, 1] }, people: {}, scenes: {} } as unknown as Saved)); for (let i = 0; i < 60; i++) a.step(idle()); assert.ok(Number.isFinite(a.pos[0]) && Number.isFinite(box.body.translation().x));
});
test('moving the clock while people sit leaves every chair where it can be used', async () => {
  const a = await makeSim(); for (const h of [7.5, 8, 10, 14, 7.5, 9.7, 7.6]) { a.setHours(h); for (let i = 0; i < 40; i++) a.step(idle()); }
  a.setHours(3); for (let i = 0; i < 40; i++) a.step(idle()); for (const s of a.world.spots) if (s.tuck) assert.ok(a.spotAt(s), `${s.id} can no longer be sat at`);
  a.setHours(7.5); const owner = a.people.find(p => p.def.id === 'owner')!; let sat = false; for (let i = 0; i < 30 / DT; i++) { a.step(idle()); sat ||= owner.spot?.id === 'stool-tablinum' && owner.resting; } assert.ok(sat, 'the owner never sat down to see callers');
});
