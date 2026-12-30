import assert from 'node:assert/strict'; import { test } from 'node:test'; import { readFileSync } from 'node:fs';
import { Flock, HEN } from '../src/engine/flock.ts'; import { bodyOf, type AnimalAt, type AnimalFile, type AnimalKind } from '../src/render/animals.ts';
/** A yard of 12 by 9 metres with a trough, a wall and a post in it. */
const RECT: [number, number, number, number] = [10, 20, 12, 9], boxes = [[14, 23, 2.4, .7], [18.5, 20, .4, 4.5], [12, 26, .3, .3]], height = (x: number, z: number) => .05 * x + .02 * z;
const blocked = (x: number, z: number, r: number) => x - r < RECT[0] - 1 || z - r < RECT[1] - 1 || x + r > RECT[0] + RECT[2] + 1 || z + r > RECT[1] + RECT[3] + 1 || boxes.some(([a, b, w, d]) => Math.hypot(x - Math.max(a, Math.min(a + w, x)), z - Math.max(b, Math.min(b + d, z))) < r);
const none = { t: 0, at: [0, 0] as [number, number] }, DT = 1 / 30, make = (seed = 7) => new Flock(9, [11, 21.5], RECT, height, blocked, seed), seen = (f: Flock) => f.hens.filter(h => !h.gone);
const sound = (f: Flock) => { const s = seen(f); for (const a of s) { assert.ok(!blocked(a.x, a.z, HEN.radius - .005), `${a.id} stands in a blocked place`); assert.ok(Math.abs(a.y - height(a.x, a.z)) < 1e-9); for (const b of s) if (a.id < b.id) assert.ok(Math.hypot(a.x - b.x, a.z - b.z) > HEN.apart - .01, `${a.id} and ${b.id} overlap`); } };

test('hens wander and peck without overlapping or standing in anything', () => {
  const f = make(); let peck = 0, walk = 0, n = 0; for (let i = 0; i < 30 * 240; i++) { f.tick(DT, [], none, false); if (i % 3 === 0) sound(f); for (const h of f.hens) { n++; if (h.speed > .05) walk++; else if (h.act === 'peck') peck++; } }
  assert.ok(peck / n > .4, `peck ${peck / n}`); assert.ok(walk / n > .05 && walk / n < .5, `walk ${walk / n}`); for (const h of f.hens) assert.ok(h.walked > 5, `${h.id} walked ${h.walked}`);
});
test('they make way for people, and run from one in a hurry', () => {
  const f = make(3); let worst = 9, fastest = 0; for (let lap = 0; lap < 6; lap++) for (let i = 0; i < 30 * 12; i++) { const x = 10.5 + i * DT * .95, z = 21 + lap * 1.2, p = [x, height(x, z), z]; f.tick(DT, [p], none, false); if (i % 2 === 0) sound(f); if (i > 45) /* each lap begins out of nowhere */ for (const h of f.hens) { worst = Math.min(worst, Math.hypot(h.x - x, h.z - z)); fastest = Math.max(fastest, h.speed); } }
  assert.ok(worst > .2, `a walker came within ${worst.toFixed(2)} m`); const g = make(4); for (let i = 0; i < 60; i++) g.tick(DT, [], none, false); for (let i = 0; i < 30 * 4; i++) { const x = 10.5 + i * DT * 3.2, z = 22; g.tick(DT, [[x, height(x, z), z]], none, false); sound(g); for (const h of g.hens) fastest = Math.max(fastest, h.speed); } assert.ok(fastest > 1.2 && fastest <= 2.0001, `fastest ${fastest}`);
});
test('grain gathers them, and they scatter again after it', () => {
  const f = make(11), at: [number, number] = [16.5, 26]; for (let i = 0; i < 30 * 20; i++) f.tick(DT, [], none, false); for (let i = 0; i < 30 * 30; i++) { f.tick(DT, [[17.4, height(17.4, 26), 26]], { t: 1, at }, false); sound(f); } const d = f.hens.map(h => Math.hypot(h.x - at[0], h.z - at[1])); assert.ok(d.every(v => v < 1.7), d.map(v => v.toFixed(2)).join(' ')); assert.ok(f.hens.filter(h => h.act === 'peck').length >= 6);
  for (let i = 0; i < 30 * 120; i++) f.tick(DT, [], none, false); const e = f.hens.reduce((s, h) => s + Math.hypot(h.x - at[0], h.z - at[1]), 0) / 9; assert.ok(e > 1.5, `still ${e.toFixed(2)} m from it`);
});
test('they go to bed at night and come out in the morning', () => {
  const f = make(5); for (let i = 0; i < 30 * 30; i++) f.tick(DT, [], none, false); for (let i = 0; i < 30 * 60; i++) { f.tick(DT, [], none, true); if (i % 3 === 0) sound(f); } assert.equal(seen(f).length, 0); for (let i = 0; i < 30 * 60; i++) { f.tick(DT, [], none, false); if (i % 3 === 0) sound(f); } assert.equal(seen(f).length, 9);
  const g = make(6); g.tick(DT, [], none, true); assert.equal(seen(g).length, 0);
});
test('the same seed gives the same flock, another seed another', () => {
  const run = (s: number) => { const f = make(s); for (let i = 0; i < 30 * 60; i++) f.tick(DT, [[10 + i * .006, 1, 24]], { t: i > 900 && i < 1300 ? 1 : 0, at: [15, 25] }, false); return JSON.stringify(f.hens); }; assert.equal(run(9), run(9)); assert.notEqual(run(9), run(10));
});
test('feet that carry weight stay where they are, and stay on the ground', () => {
  const files = JSON.parse(readFileSync(new URL('../public/house/animals/animals.json', import.meta.url), 'utf8')) as Record<AnimalKind, AnimalFile>;
  for (const [kind, pace] of [['ox', .8], ['mule', 1.2], ['hen', .45]] as const) {
    const f = files[kind], b = bodyOf(kind, 'a', f), a: AnimalAt = { id: 'a', kind, x: 60, y: 1, z: 40, yaw: .7, walked: 0, speed: 0, act: 'stand', t: 0 }, spots = (kind === 'hen' ? [['footL', 'toeL'], ['footR', 'toeR']] : [['hoofFL', 'toeFL'], ['hoofFR', 'toeFR'], ['hoofHL', 'toeHL'], ['hoofHR', 'toeHR']]).map(([j, m]) => ({ j: f.joints.findIndex(q => q[0] === j), m: f.marks[m], was: null as number[] | null })); let still = 0, carried = 0, n = 0;
    for (let i = 0; i < 60 * 16; i++) { const T = i / 60; a.t = T; a.speed = T < 2 ? 0 : T < 10 ? Math.min(pace, (T - 2) * pace) : Math.max(0, pace - (T - 10) * pace); a.yaw += a.speed * .06 / 60; a.x += Math.cos(a.yaw) * a.speed / 60; a.z += Math.sin(a.yaw) * a.speed / 60; a.walked += a.speed / 60; b.pose(a, 1 / 60); assert.ok(b.out.every(Number.isFinite)); let down = 0;
      for (const s of spots) { const at = [0, 1, 2].map(r => { const o = s.j * 12 + r * 4; return b.out[o] * s.m[0] + b.out[o + 1] * s.m[1] + b.out[o + 2] * s.m[2] + b.out[o + 3]; }); assert.ok(at[1] - 1 > -.012, `${kind} foot ${at[1] - 1} under the ground`); if (at[1] - 1 < (kind === 'hen' ? .0045 : .0005)) { down++; if (s.was) { if (Math.hypot(at[0] - s.was[0], at[2] - s.was[2]) * 60 < .002) still++; } s.was = at; } else s.was = null; } carried += down; n++; }
    assert.ok(carried / n > (kind === 'hen' ? 1.2 : 2.4), `${kind} stands on ${(carried / n).toFixed(2)} feet`); /* the rest are feet just leaving the ground or about to touch it */ assert.ok(still / carried > .94, `${kind}: only ${still / carried} of the feet on the ground are still`);
  }
});
