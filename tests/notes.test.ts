import { test } from 'node:test'; import assert from 'node:assert/strict'; import { DEFAULT_QUERY_FILTER, findPath } from 'navcat';
import { makeSim, world } from './setup.ts';
const sim = await makeSim(), notes = world.notes ?? [];
test('every note says what it rests on, in few words', () => {
  assert.ok(notes.length >= 50); assert.equal(new Set(notes.map(n => n.id)).size, notes.length); assert.equal(new Set(notes.map(n => n.title)).size, notes.length); const bad: string[] = [];
  for (const n of notes) { const words = n.text.split(/\s+/).length; if (words < 25 || words > 75) bad.push(`${n.id}: ${words} words`); if (!n.from.trim()) bad.push(`${n.id}: no source`); if (n.link && !/^https:\/\//.test(n.link)) bad.push(`${n.id}: ${n.link}`); if (!n.at?.length && !n.who) bad.push(`${n.id}: hangs nowhere`); if (n.who && !sim.people.some(p => p.def.id === n.who)) bad.push(`${n.id}: nobody is called ${n.who}`); }
  assert.deepEqual(bad, []);
});
test('one can walk up to everything a note is about', () => {
  const bad: string[] = [];
  for (const n of notes) { if (n.who) continue; const near = n.near ?? 3.5; let best = 1e9;
    for (const [x, y, z] of n.at ?? []) for (let k = 0; k < 9; k++) { const a = k * Math.PI / 4, r = k === 8 ? 0 : near * .6, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r; const e = findPath(sim.nav, world.spawn.at, [px, y > 3 ? y - 1.5 : world.terrain.height(px, pz), pz], [1.2, 2.5, 1.2], DEFAULT_QUERY_FILTER).path.at(-1)?.position; if (e) best = Math.min(best, Math.hypot(e[0] - x, e[2] - z)); }
    if (best > near - .2) bad.push(`${n.id}: nearest ${best.toFixed(1)} m, shows from ${near} m`); }
  assert.deepEqual(bad, []);
});
