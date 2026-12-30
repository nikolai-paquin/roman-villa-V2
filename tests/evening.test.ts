/* The evening: guests come and go, the visitor sits, eats and drinks with them, lamps are lit and put out, and the night is watched. */
import { test } from 'node:test'; import assert from 'node:assert/strict';
import { DT, idle, type Sim } from '../src/engine/sim.ts'; import { watchOf } from '../src/engine/sun.ts'; import { makeSim, world } from './setup.ts';
const run = (sim: Sim, seconds: number, each?: () => boolean | void, input = idle()) => { for (let i = 0; i < seconds / DT; i++) { sim.step(input); input.use = input.also = false; if (each?.()) return true; } return false; }, who = (sim: Sim, id: string) => sim.people.find(p => p.def.id === id)!, item = (sim: Sim, id: string) => sim.items.find(i => i.def.id === id)!, H = (x: number, z: number): [number, number, number] => [64 + x, 0, 33.5 + z];
/** Turns the visitor to look straight at a point. */
const lookAt = (sim: Sim, at: readonly number[]) => { const e = sim.eye, i = idle(); i.yaw = Math.atan2(at[2] - e[2], at[0] - e[0]); i.pitch = Math.atan2(at[1] - e[1], Math.hypot(at[0] - e[0], at[2] - e[2])); return i; };

test('guests are nowhere to be seen before they come, arrive on foot, and are gone again at night', async () => {
  const sim = await makeSim(); sim.teleport(H(12, 19), 0); sim.setHours(13.9); const guests = sim.people.filter(p => p.def.guest); assert.equal(guests.length, 5); assert.ok(guests.every(p => p.gone)); let back = 0;
  run(sim, 60, () => { back += guests.filter(p => !p.gone).length; }); assert.equal(back, 0, 'nobody may show up early'); assert.ok(run(sim, 170, () => who(sim, 'neighbour').phase === 'at' && who(sim, 'neighbour').spot?.id === 'greet-1'), 'he should be welcomed in the atrium');
  sim.setHours(20.55); assert.ok(run(sim, 240, () => guests.every(p => p.gone)), 'they should have gone home: ' + guests.map(p => `${p.def.id} ${p.phase} ${p.spot?.id}`));
});
test('nobody appears or vanishes on the road in front of the visitor', async () => {
  const sim = await makeSim(); sim.setHours(14.05); sim.teleport([6, 0, 57.4], Math.PI); const p = who(sim, 'neighbour'), input = idle(); input.yaw = Math.PI; run(sim, 40, undefined, input); assert.ok(p.gone, 'he must wait until nobody looks');
  input.yaw = 0; assert.ok(run(sim, 20, () => !p.gone, input), 'and then set out');
});
test('the visitor can lie down to dinner, drink, be poured more, and get up again', async () => {
  const sim = await makeSim(); sim.setHours(15.3); sim.teleport(H(34.6, 35.1), 0); const couch = item(sim, 'couch-3').body.translation(), input = lookAt(sim, [couch.x, .45, couch.z]); run(sim, .1, undefined, input); assert.equal(sim.second()?.label, 'Lie down'); input.also = true; run(sim, 2, undefined, input); assert.ok(sim.seat && sim.seat.k === 1); assert.ok(Math.abs(sim.eye[1] - .99) < .08, `eyes at ${sim.eye[1]}`);
  const cup = item(sim, 'cup-guest'), look = lookAt(sim, Object.values(cup.body.translation()).slice(0, 3) as number[]); run(sim, .1, undefined, look); assert.equal(sim.second()?.label, 'Drink'); look.also = true; run(sim, 2, undefined, look); assert.ok(cup.wine < .85, `cup still at ${cup.wine}`); look.use = true; run(sim, 1, undefined, look); assert.equal(sim.held, null);
  cup.wine = .2; assert.ok(run(sim, 330, () => cup.wine > .9, look), 'somebody should fill it'); const up = idle(); up.forward = 1; run(sim, 2.5, undefined, up); assert.equal(sim.seat, null); assert.ok(!sim.booked.has('couch-3'));
});
test('nobody takes the visitor’s seat, and the visitor takes nobody else’s', async () => {
  const sim = await makeSim(); sim.setHours(15.4); for (const id of ['couch-1', 'couch-2', 'chair-dine-1', 'chair-dine-2']) assert.equal(sim.seatOn(item(sim, id)), null, id); assert.ok(sim.seatOn(item(sim, 'couch-3')));
  sim.setHours(12.5); sim.teleport(H(43, 11), Math.PI); sim.sitDown(sim.spots.get('walk-seat-2')!); assert.ok(sim.seat); run(sim, 60); assert.ok(sim.booked.get('walk-seat-2')?.def.id === ''); assert.ok(who(sim, 'owner').spot?.id !== 'walk-seat-2');
});
test('food gets less, and a bite taken is remembered', async () => {
  const sim = await makeSim(); sim.setHours(11); const loaf = item(sim, 'loaf'), p = loaf.body.translation(); sim.teleport([p.x, 0, p.z - .95], Math.PI / 2); const input = lookAt(sim, [p.x, p.y + .04, p.z]); run(sim, .1, undefined, input); assert.equal(sim.second()?.label, 'Tear off some bread'); input.also = true; run(sim, 2, undefined, input); assert.equal(loaf.bites, 1); const s = sim.save(), other = await makeSim(); other.load(s); assert.equal(item(other, 'loaf').bites, 1);
});
test('lamps burn by the hour, can be put out and lit, and are remembered', async () => {
  const sim = await makeSim(); sim.setHours(12); assert.ok(!sim.lamps.burns('dining')); sim.setHours(19); assert.ok(sim.lamps.burns('dining') && sim.lamps.burns('hall')); const at = world.stands!.find(s => s.room === 'dining' && s.at[0] < 100)!.at; sim.teleport([at[0] + 1.2, 0, at[2]], Math.PI); const input = lookAt(sim, at); run(sim, .1, undefined, input); assert.equal(sim.target?.kind, 'stand'); input.use = true; run(sim, .1, undefined, input); assert.ok(!sim.lamps.burns('dining')); const other = await makeSim(); other.load(sim.save()); assert.ok(!other.lamps.burns('dining') && other.lamps.burns('hall'));
  sim.setHours(17.2); assert.ok(!sim.lamps.burns('hall')); assert.ok(run(sim, 220, () => sim.lamps.burns('hall'))); assert.ok(sim.hours < 17.75); sim.setHours(23); assert.ok(!sim.lamps.burns('hall') && sim.lamps.burns('atrium'));
});
test('at night the front door is barred, and Syrus gets up for whoever knocks', async () => {
  const sim = await makeSim(); sim.setHours(23.4); sim.teleport([62.2, 0, 56.05], 0); const d = sim.doors.find(q => q.def.id === 'front')!; assert.ok(sim.barred(d) && sim.shutOut(d)); sim.toggle(d); assert.equal(d.target, 0); assert.ok(sim.noises().some(n => n.what === 'knock')); assert.ok(run(sim, 40, () => d.t > .9), 'he should open'); sim.teleport(H(6, 22.5), Math.PI); assert.ok(run(sim, 25, () => d.t < .05), 'and bar it again'); assert.ok(sim.barred(d) && !sim.shutOut(d)); sim.toggle(d); assert.equal(d.target, 1);
});
test('the watchdog goes round with the watchman, gives a stranger away, and lets a friend pass', async () => {
  const sim = await makeSim(), w = who(sim, 'watchman'), dog = sim.creatures!.watch!; sim.setHours(12); assert.ok(!dog.loose && Math.hypot(dog.dog.x - dog.home[0], dog.dog.z - dog.home[1]) < 2); sim.setHours(23); sim.teleport([w.pos[0] + 14, 0, w.pos[2]], 0); let far = 0; run(sim, 90, () => { far = Math.max(far, Math.hypot(dog.dog.x - w.pos[0], dog.dog.z - w.pos[2])); }); assert.ok(dog.loose && far < 6, `he was left ${far} m behind`);
  let barks = 0, came = false; sim.setHours(23); const a = w.yaw; sim.teleport([w.pos[0] + Math.cos(a) * 5, 0, w.pos[2] + Math.sin(a) * 5], a + Math.PI); run(sim, 30, () => { barks += sim.creatures!.sounds().filter(s => s.what === 'bark' && s.id === 'watchdog').length; came ||= w.phase === 'at' && w.work === 'peer'; }); assert.ok(barks >= 3, `${barks} barks`); assert.ok(came, 'Vibius should come and look');
  dog.feed(); sim.setHours(2); sim.teleport([w.pos[0] + Math.cos(w.yaw) * 5, 0, w.pos[2] + Math.sin(w.yaw) * 5], w.yaw + Math.PI); barks = 0; run(sim, 20, () => { barks += sim.creatures!.sounds().filter(s => s.what === 'bark' && s.id === 'watchdog').length; }); assert.equal(barks, 0);
});
test('the watches of the night are called, four of them', async () => { const seen = Array.from({ length: 48 }, (_, i) => watchOf(world.sky, 17 + i / 2)); assert.deepEqual([...new Set(seen)].sort(), [0, 1, 2, 3, 4]); const sim = await makeSim(), heard: string[] = []; sim.teleport([50, 0, 57], 0); sim.setHours(20.7); sim.onSpeech = (p, l) => { if ((l as { when?: string }).when === 'watch') heard.push(l.id); }; run(sim, 90); assert.deepEqual(heard, ['watchman-watch-2']); });
test('talk waits for the music, and the listeners clap', async () => {
  const sim = await makeSim(); sim.setHours(17.9); sim.teleport(H(34.6, 41.2), 0); let over = 0, claps = 0, pieces = 0, was = false; sim.onSpeech = (_p, l) => { if ('by' in l && sim.plays('lyrist')) over++; }; run(sim, 330, () => { const now = sim.plays('lyrist'); if (was && !now) pieces++; was = now; assert.equal(who(sim, 'piper').work === 'play_pipes' && who(sim, 'piper').phase === 'at' && !now, false); claps += sim.noises().filter(n => n.what === 'clap').length; }); assert.ok(pieces >= 2, `${pieces} pieces`); assert.ok(claps >= 4, `${claps} claps`); assert.equal(over, 0);
});
