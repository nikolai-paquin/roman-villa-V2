/* How the household behaves around a visitor, and around furniture that has been moved. */
import { test } from 'node:test'; import assert from 'node:assert/strict';
import { DT, idle, type Sim } from '../src/engine/sim.ts'; import { makeSim } from './setup.ts';
const run = (sim: Sim, seconds: number, each?: () => boolean | void, input = idle()) => { for (let i = 0; i < seconds / DT; i++) { sim.step(input); if (each?.()) return true; } return false; }, who = (sim: Sim, id: string) => sim.people.find(p => p.def.id === id)!, wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

test('someone notices a visitor, greets them, faces them, then gets on with the day', async () => {
  const sim = await makeSim(), p = who(sim, 'steward'); sim.setHours(10.75); const heard: string[] = []; sim.onSpeech = (w, l) => heard.push(w.def.id + ' ' + l.id); const a = p.yaw + 1.2; sim.teleport([p.pos[0] + Math.cos(a) * 1.7, 0, p.pos[2] + Math.sin(a) * 1.7], a + Math.PI); const input = { ...idle(), yaw: sim.yaw }, off = () => wrap(Math.atan2(sim.pos[2] - p.pos[2], sim.pos[0] - p.pos[0]) - p.yaw);
  run(sim, 4, undefined, input); assert.ok(p.notice > .95, 'they should have noticed'); assert.ok(heard.some(h => h.startsWith('steward steward-hello')), 'they should have said hello: ' + heard); assert.ok(Math.abs(off()) < .8, `they should face the visitor, off by ${off()}`); assert.ok(Math.abs(p.gaze.yaw - off()) < .15, 'their eyes should be on the visitor');
  const before = p.walked; run(sim, 150, undefined, input); assert.ok(p.walked > before + 2, 'they should go back to work');
});
test('talking to someone works through what they have to say without repeating it', async () => {
  const sim = await makeSim(), p = who(sim, 'cook'); sim.setHours(10.75); const heard: string[] = []; sim.onSpeech = (w, l) => { if (w === p) heard.push(l.id); }; const a = p.yaw + .6; sim.teleport([p.pos[0] + Math.cos(a) * 1.6, 0, p.pos[2] + Math.sin(a) * 1.6], a + Math.PI); const input = { ...idle(), yaw: sim.yaw };
  for (let k = 0; k < 7; k++) { p.answer(sim); run(sim, 12, () => !p.speech, input); } assert.equal(new Set(heard).size, heard.length, 'said something twice: ' + heard); assert.ok(heard.filter(h => h.includes('-talk-')).length >= 5, String(heard));
});
test('people stop for someone in their way, never walk through them, and still arrive', async () => {
  const sim = await makeSim(), p = who(sim, 'steward'); sim.setHours(9); let nearest = 9, blocked = 0, i = 0; const input = idle();
  run(sim, 420, () => { if (p.phase === 'walk' && p.speed > .9 && i++ % 500 === 0) { const x = p.pos[0] + Math.cos(p.yaw) * 1.6, z = p.pos[2] + Math.sin(p.yaw) * 1.6; try { sim.teleport([x, 0, z], p.yaw + Math.PI); input.yaw = sim.yaw; blocked++; } catch { /* no floor there */ } } nearest = Math.min(nearest, Math.hypot(p.pos[0] - sim.pos[0], p.pos[2] - sim.pos[2])); }, input);
  if (process.env.WHY) console.log({ blocked, nearest, ...p.stats }); assert.ok(blocked > 1); assert.ok(nearest > .3, `came within ${nearest} m`); assert.ok(p.stats.arrived >= 2, `only reached ${p.stats.arrived} places`); assert.equal(p.stats.stuck, 0);
});
test('when a doorway is blocked with furniture, people find another way', async () => {
  const sim = await makeSim(), p = who(sim, 'steward'); sim.teleport([20, 0, 56], 0); sim.setHours(9); const couch = sim.items.find(i => i.def.id === 'couch-1')!; assert.ok(run(sim, 500, () => p.phase === 'walk' && p.spot?.id === 'hall-lamp'), 'he should set out for the hall'); couch.body.setTranslation({ x: 95.55, y: couch.body.translation().y, z: 75 }, true); couch.body.setRotation({ x: 0, y: Math.SQRT1_2, z: 0, w: Math.SQRT1_2 }, true);
  let through = false; const there = run(sim, 180, () => { if (Math.hypot(p.pos[0] - 95.55, p.pos[2] - 75) < .45) through = true; return p.phase === 'at' && p.spot?.id === 'hall-lamp'; }); if (process.env.WHY) console.log(p.pos, p.phase, p.stats); assert.ok(there, `he never got there: ${p.phase} at ${p.pos}`); assert.ok(!through, 'he walked through the couch'); assert.ok(p.stats.rerouted > 0, 'the serving door is on his way, so he should have had to go round');
});
test('a chair someone is sitting on cannot be pulled away', async () => {
  const sim = await makeSim(); sim.setHours(10.75); const p = sim.people.find(q => q.phase === 'at' && q.spot?.pose === 'sit' && sim.items.some(i => i.by === q))!; assert.ok(p, 'someone should be sitting'); const chair = sim.items.find(i => i.by === p)!, was = { ...chair.body.translation() }; const a = p.yaw; sim.teleport([p.pos[0] + Math.cos(a) * 1.5, 0, p.pos[2] + Math.sin(a) * 1.5], a + Math.PI); const input = { ...idle(), yaw: sim.yaw, pitch: -.7 }; run(sim, .2, undefined, input); sim.use(); assert.notEqual(sim.held?.item, chair); run(sim, 1, undefined, input); const now = chair.body.translation(); assert.ok(Math.hypot(now.x - was.x, now.z - was.z) < .02 && p.resting);
});
