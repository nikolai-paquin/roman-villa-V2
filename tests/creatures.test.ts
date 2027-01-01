/* The animals of the land: where they may stand, when they are at home, that a clock always finds them in the same places, and what they cost. */
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import RAPIER from '@dimforge/rapier3d-compat';
import { AVIARY, POND, parterres, world as plain } from '../worlds/roman-villa/estate.ts'; import { creatures } from '../worlds/roman-villa/creatures.ts'; import { buildComplex } from '../src/engine/build.ts'; import { groundAt, trunkRadius } from '../src/engine/nav.ts'; import { DT, Sim, idle, type Saved } from '../src/engine/sim.ts'; import type { AnimalAt } from '../src/render/animals.ts'; import { SPECKS, SPECK, specks } from '../src/engine/birds.ts';
const world = { ...plain, creatures: plain.creatures ?? creatures(POND, AVIARY, plain.trees.filter(t => t.kind === 'pine' && t.at[0] > 150).map(t => t.at), parterres) }, def = world.creatures;
await RAPIER.init(); const baked = (f: string) => JSON.parse(readFileSync(new URL('../public/baked/' + f, import.meta.url), 'utf8')), nav = baked('nav.json'), harvest = baked('harvest.json');
const make = (all = true) => { const s = new Sim(RAPIER, world, world.complexes.map(buildComplex), nav, harvest); s.creatures!.everywhere = all; return s; }, zoo = (s: Sim) => s.creatures!, run = (s: Sim, seconds: number, each = () => {}, every = 15) => { for (let i = 0; i < seconds / DT; i++) { s.step(idle()); if (i % every === 0) each(); } };

/** How much room each kind needs round its middle. */
const ROOM: Record<string, number> = { sheep: .26, goat: .24, dog: .2, goose: .13, duck: .08, peacock: .12, dove: .05 };
const solids = world.complexes.map(buildComplex).flatMap(b => b.solids.map(s => { const [x, z] = b.toWorld(s.x + s.w / 2, s.z + s.d / 2), t = b.complex.rotY; return { x, z, c: Math.cos(-t), s: Math.sin(-t), hw: s.w / 2, hd: s.d / 2, y0: s.y0, y1: s.y1, what: 'a wall', round: false }; })).concat(world.props.filter(p => p.solid).map(p => ({ x: p.at[0], z: p.at[2], c: Math.cos(-(p.rotY ?? 0)), s: Math.sin(-(p.rotY ?? 0)), hw: p.size[0] / 2, hd: (p.shape === 'box' ? p.size[2] : p.size[0]) / 2, y0: p.at[1], y1: p.at[1] + p.size[1], what: p.look ?? p.model ?? 'something', round: p.shape !== 'box' })));
const cells = new Map<string, typeof solids>(); for (const s of solids) { const r = Math.hypot(s.hw, s.hd) + .5; for (let i = Math.floor((s.x - r) / 4); i <= Math.floor((s.x + r) / 4); i++) for (let k = Math.floor((s.z - r) / 4); k <= Math.floor((s.z + r) / 4); k++) { const q = `${i},${k}`; if (!cells.has(q)) cells.set(q, []); cells.get(q)!.push(s); } }
/** What is wrong with where this one is, or nothing. */
function wrong(s: Sim, a: AnimalAt): string | null {
  const c = zoo(s), here = `${a.id} (${a.act}) at ${a.x.toFixed(2)}, ${a.y.toFixed(2)}, ${a.z.toFixed(2)}, ${s.hours.toFixed(3)} h`; if (![a.x, a.y, a.z, a.yaw, a.speed, a.walked].every(Number.isFinite)) return `${here}: not a number`;
  if (a.kind === 'thrush' || a.id.startsWith('cagedove')) { const [x, z, w, d] = def.aviary.rect; return a.x > x && a.x < x + w && a.z > z && a.z < z + d && a.y > -.05 && a.y < 3 ? null : `${here}: out of its cage`; }
  if (a.id.startsWith('ringduck')) { const r = Math.hypot(a.x - def.aviary.x, a.z - def.aviary.z); return r > .7 && r < 3 && Math.abs(a.y - def.aviary.water.level) < .06 ? null : `${here}: not on the water round the table`; }
  const dove = c.doves.doves.find(q => q === a), pea = c.peafowl.birds.find(q => q === a), g = groundAt(world, a.x, a.z); if (dove?.way3 || pea?.jump) return a.y > g - .02 ? null : `${here}: flies under the ground`; if (dove && dove.perch >= 0 || pea?.up) return a.y > g + .5 ? null : `${here}: its perch is on the ground`;
  if (a.afloat) return a.y > g - .02 && a.y < POND.level + .03 && g < POND.level - .04 ? null : `${here}: swims on land`; if (g < POND.level && /goose|duck/.test(a.kind) ? a.y < g - .06 || a.y > POND.level + .02 /* wading in or out */ : Math.abs(a.y - g) > .06) return `${here}: the ground is at ${g.toFixed(2)}`; if (Math.hypot(a.x - POND.x, (a.z - POND.z) * 1.25) < POND.r && g < POND.level - .2) return `${here}: stands in the pond`;
  const r = ROOM[a.kind], tree = world.trees.find(t => Math.hypot(t.at[0] - a.x, t.at[1] - a.z) < trunkRadius(t.kind) + r); if (tree) return `${here}: in a ${tree.kind}`;
  for (const q of cells.get(`${Math.floor(a.x / 4)},${Math.floor(a.z / 4)}`) ?? []) { if (q.y1 < g + .15 || q.y0 > g + .6) continue; const dx = a.x - q.x, dz = a.z - q.z, u = Math.max(0, Math.abs(dx * q.c + dz * q.s) - q.hw), v = Math.max(0, Math.abs(-dx * q.s + dz * q.c) - q.hd); if ((q.round ? Math.hypot(dx, dz) - q.hw : Math.hypot(u, v)) < r) return `${here}: in ${q.what}`; }
  const near = s.people.find(p => Math.hypot(p.pos[0] - a.x, p.pos[2] - a.z) < .22 && Math.abs(p.pos[1] - a.y) < 1); return near ? `${here}: inside ${near.def.id}` : null;
}
const everyone = (s: Sim) => zoo(s).groups.flatMap(g => g.all), inFold = (a: { x: number; z: number }) => { const [x, z, w, d] = def.flock.fold; return a.x > x && a.x < x + w && a.z > z && a.z < z + d; };
const check = (s: Sim, bad: Map<string, string>) => { for (const a of everyone(s)) { const w = wrong(s, a); if (w && !bad.has(a.id + w.split(': ')[1])) bad.set(a.id + w.split(': ')[1], w); } }, clean = (bad: Map<string, string>) => assert.equal(bad.size, 0, [...bad.values()].slice(0, 12).join('\n'));

test('all day long nobody stands in water, walls, trees or people, and the flock keeps its hours', () => {
  const s = make(), bad = new Map<string, string>(), f = zoo(s).fold, late: string[] = []; s.setHours(0); s.clock = 48; let slept = 0, drank = 0, shade = 0, flew = 0;
  run(s, 24 * 3600 / 48 - 1, () => {
    check(s, bad); const h = s.hours, home = f.ewes.filter(inFold).length; if ((h < 6 || h > 18.2) && home < 14) late.push(`${h.toFixed(2)} h: ${home} of 14 in the fold`); if (h > 7.2 && h < 17 && home) late.push(`${h.toFixed(2)} h: ${home} still in the fold`); if (h > 21) slept = Math.max(slept, everyone(s).filter(a => a.act === 'sleep').length); drank += +f.ewes.some(e => e.act === 'drink'); shade += +(h > 13 && h < 14.5 && f.ewes.filter(e => e.act === 'lie').length > 6); flew += +zoo(s).doves.doves.some(d => d.way3);
  }, 12);
  clean(bad); assert.deepEqual(late.slice(0, 6), []); assert.ok(slept > 60, `only ${slept} sleep at night`); assert.ok(drank && shade && flew, `drank ${drank}, lay in the shade ${shade}, flew ${flew}`);
});
test('the same at the ordinary pace of the clock, at every hour one comes in', () => {
  const s = make(), bad = new Map<string, string>(); for (let h = .5; h < 24; h += 1.17) { s.setHours(h); check(s, bad); run(s, 14, () => check(s, bad), 10); } clean(bad);
});
test('the flock is where the shepherd is', () => {
  const s = make(), f = zoo(s).fold, he = s.people.find(p => p.def.id === def.flock.shepherd)!; for (const h of [7, 9, 10.6, 15.8]) { s.setHours(h); run(s, 20); const spot = he.spot?.id ?? ''; if (!def.flock.graze.includes(spot)) continue; const d = f.ewes.map(e => Math.hypot(e.x - he.pos[0], e.z - he.pos[2])).sort((a, b) => a - b); assert.ok(d[7] < 14, `at ${h} half the flock is ${d[7].toFixed(1)} m away from ${spot}`); }
});
test('the same clock finds everyone in the same places, however one got there', () => {
  const at = (s: Sim) => everyone(s).map(a => [a.id, a.x, a.y, a.z, a.yaw, a.act, a.t].join()).join('\n'), a = make(), b = make(); b.setHours(3); run(b, 5);
  for (const h of [2, 6.4, 8.75, 11.8, 13.5, 17.5, 20]) { a.setHours(h); b.setHours(h); assert.equal(at(a), at(b), `different at ${h}`); run(a, 6); run(b, 6); assert.equal(at(a), at(b), `different six seconds after ${h}`); }
  a.setHours(9.4); run(a, 7); const kept = JSON.parse(JSON.stringify(a.save())) as Saved, c = make(), d = make(); assert.ok(c.load(kept)); assert.ok(d.load(kept)); assert.equal(at(c), at(d)); const bad = new Map<string, string>(); check(c, bad); clean(bad);
  const x = new Float32Array(SPECKS * SPECK), y = new Float32Array(SPECKS * SPECK), eye: [number, number, number] = [130, 1.6, 56]; for (const h of [9, 12, 17.3]) { const n = specks(def, h, eye, x); assert.equal(n, specks(def, h, eye, y)); assert.deepEqual(x, y); assert.ok(x.slice(0, n * SPECK).every(Number.isFinite)); assert.ok(h !== 17.3 || n >= def.starlings.n, 'no starlings at dusk'); }
});
test('they notice a visitor, and are heard', () => {
  const s = make(false), c = zoo(s), heard = new Set<string>(), listen = () => { for (const q of c.sounds()) { heard.add(q.what); assert.ok(q.loud >= 0 && q.loud <= 1 && q.at.every(Number.isFinite)); } };
  // among the doves on the gravel
  let up = 0; for (let h = 8; h < 11 && !up; h += .2) { s.teleport([124, 0, 58], 0); s.setHours(h); const d = c.doves.doves.find(q => q.perch < 0 && !q.way3); if (!d) continue; s.teleport([d.x + 1.5, 0, d.z], 0); run(s, 1.5, listen); up = c.doves.doves.filter(q => q.way3).length; } assert.ok(up > 2, `only ${up} doves flew up`); assert.ok(heard.has('clatter'));
  // among geese and sheep, where the dog comes to look
  s.teleport([24, 0, 92], 0); s.setHours(9.5); const g = c.pond.geese[0]; s.teleport([Math.max(3, g.x + 2), 0, g.z + 1], 0); run(s, 14, listen); assert.ok(heard.has('hiss') || heard.has('honk'), 'the geese kept quiet'); s.teleport([24, 0, 92], 0); s.setHours(9.8); run(s, 25, listen); assert.ok(heard.has('bark'), 'the dog kept quiet'); assert.ok(heard.has('bleat'), 'no sheep bleated'); assert.ok(heard.has('hum'), 'the hives are silent');
  // whoever is out of sight sleeps and costs nothing
  s.teleport([92, 0, 24], 0); s.setHours(12); s.step(idle()); const seen = c.list(); assert.ok(seen.some(a => a.kind === 'thrush') && !seen.some(a => a.kind === 'sheep' || a.kind === 'goose'));
});
test('they cost little', () => {
  const s = make(), c = zoo(s); let most = 0; for (const h of [7, 9.5, 12.8, 17.4, 23]) { s.setHours(h); for (let i = 0; i < 300; i++) c.tick(s, DT); const t = performance.now(); for (let i = 0; i < 1200; i++) c.tick(s, DT); most = Math.max(most, (performance.now() - t) / 20); } if (process.env.WHY) console.log(`at most ${most.toFixed(2)} ms for a second of play with everyone awake, ${(most / s.clock).toFixed(3)} ms for a second of game time`); assert.ok(most < 30, `${most.toFixed(1)} ms for each second of play`);
});
