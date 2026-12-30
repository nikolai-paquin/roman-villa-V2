// Where every plant of the estate stands. Pure data worked out from the layout: the same every time, on every machine.
import type { Rect, Tree, World } from '../../src/engine/schema.ts';
import { AVIARY, ORCHARD, POND, ROWS, beds, parterres } from './estate.ts';
import { cart } from './harvest.ts';

/** One plant: its kind and variant (see tools/land/grow.mjs), where it stands, how it is turned and stretched, and a tint. */
export interface Plant { k: string; v: number; at: [number, number, number]; turn: number; s: [number, number, number]; tint: [number, number, number] }
/** The rows of the vineyard: which ground they stand on, in lengths of two metres. */
export { ROWS } from './estate.ts';
export const FRUIT: Record<string, string> = { pear: 'Pear', pomegranate: 'Pomegranate', quince: 'Quince', fig: 'Fig' };
export const rng = (seed: number) => () => { seed |= 0; seed = seed + 0x6d2b79f5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/** How far a point is from the cart road. */
export const offRoad = (x: number, z: number) => { let d = 1e9; const r = cart.road; for (let i = 0; i < r.length; i++) { const [a, b] = r[i], [c, e] = r[(i + 1) % r.length], l = (c - a) ** 2 + (e - b) ** 2, t = l ? Math.min(1, Math.max(0, ((x - a) * (c - a) + (z - b) * (e - b)) / l)) : 0; d = Math.min(d, Math.hypot(x - a - (c - a) * t, z - b - (e - b) * t)); } return d; };
export const within = (r: readonly number[], x: number, z: number, m = 0) => x > r[0] - m && x < r[0] + r[2] + m && z > r[1] - m && z < r[1] + r[3] + m;

export function planting(world: World): Plant[] {
  const out: Plant[] = [], H = world.terrain.height, r = rng(1939), T = Math.PI * 2, near = (a: number, b: number) => a + (b - a) * r();
  const put = (k: string, v: number, x: number, z: number, o: { y?: number; turn?: number; s?: number | [number, number, number]; tint?: [number, number, number] } = {}) => { const s = o.s ?? 1; out.push({ k, v, at: [x, o.y ?? H(x, z), z], turn: o.turn ?? r() * T, s: typeof s === 'number' ? [s, s, s] : s, tint: o.tint ?? (q => [q, q * near(.97, 1.03), q * near(.94, 1.04)] as [number, number, number])(near(.92, 1.06)) }); };
  const rowOf = (t: Tree) => Math.max(0, Math.min(4, Math.round((t.at[1] - 89) / 5)));
  world.trees.forEach((t, i) => { const [x, z] = t.at, y = H(x, z) - .04;
    if (t.kind === 'cypress') { const k = t.h / 9; put('cypress', i % 2, x, z, { y, s: [k * near(.92, 1.12), k, k * near(.92, 1.12)] }); }
    else if (t.kind === 'olive') { const k = t.h / 4.35, q = near(.94, 1.08); put('olive', i % 3, x, z, { y, s: [k * near(1, 1.15), k, k * near(1, 1.15)], tint: [q * 1.02, q * 1.04, q * 1.06] }); }
    else if (t.kind === 'pine') { const k = t.h / 10.9; put('pine', i % 2, x, z, { y, s: k }); }
    else if (t.kind === 'fruit') { const k = ORCHARD[rowOf(t)]; put(k, k === 'pomegranate' ? i % 2 : 0, x, z, { y, s: t.h / (k === 'pear' ? 3.85 : 3.3) }); }
    else if (x > 110) put('topiary', z < 56 === x < 124 ? 0 : 1, x, z, { y: 0, s: 1, turn: 0 }); else put('bay', i % 2, x, z, { y: 0, s: t.h < 3 ? [.62, .56, .62] : t.h / 4.9 }); });

  // Clipped hedges in lengths of about a metre, butted together
  const run = (k: string, n: number, x0: number, z0: number, x1: number, z1: number, wide: [number, number]) => { const l = Math.hypot(x1 - x0, z1 - z0), m = Math.max(1, Math.round(l)), a = Math.atan2(x1 - x0, z1 - z0); for (let i = 0; i < m; i++) { const t = (i + .5) / m; put(k, Math.floor(r() * n), x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, { y: 0, turn: a + (r() < .5 ? Math.PI : 0), s: [wide[0], wide[1] * near(.98, 1.03), l / m * 1.02] }); } };
  for (const [x, z, w, d] of parterres) { const mid = x + w / 2, gapN = z < 50 /* the gap faces the cross walk */; for (const s of [0, 1]) { const zz = s ? z + d - .3 : z + .3, gap = gapN ? s === 1 : s === 0; if (gap) { run('box', 3, x, zz, mid - .8, zz, [1, 1]); run('box', 3, mid + .8, zz, x + w, zz, [1, 1]); } else run('box', 3, x, zz, x + w, zz, [1, 1]); run('box', 3, s ? x + w - .3 : x + .3, z + .6, s ? x + w - .3 : x + .3, z + d - .6, [1, 1]); }
    const bed: Rect = [x + 2.6, z + 3, w - 5.2, d - 6]; for (let a = bed[0] + .5; a < bed[0] + bed[2]; a += .92) for (let b = bed[1] + .5; b < bed[1] + bed[3]; b += .95) put('rose', Math.floor(r() * 2), a + near(-.16, .16), b + near(-.16, .16), { y: 0, s: near(.8, 1.12), tint: [near(.9, 1.1), near(.9, 1.05), near(.9, 1.1)] });
    for (const [a, b] of [[x + 1.15, z + 1.2], [x + w - 1.15, z + 1.2], [x + 1.15, z + d - 1.2], [x + w - 1.15, z + d - 1.2]]) if (!world.trees.some(t => Math.hypot(t.at[0] - a, t.at[1] - b) < 1.6)) put('myrtle', 0, a, b, { y: 0, s: near(1.1, 1.35) });
    for (let b = z + 2; b < z + d - 1.6; b += 1.25) for (const a of [x + 1.05, x + w - 1.05]) if (!world.trees.some(t => Math.hypot(t.at[0] - a, t.at[1] - b) < 1.3)) put(r() < .5 ? 'rosemary' : r() < .6 ? 'sage' : 'acanthus', 0, a + near(-.12, .12), b, { y: 0, s: near(.8, 1.1) }); }
  run('laurelhedge', 2, 68, 29.1, 102, 29.1, [1.05, 1.02]);
  // Acanthus at the foot of the herms and along the terrace walls, ivy on the walls
  for (const t of world.props) if (t.model === 'herm') for (const s of [-1, 1]) put('acanthus', r() < .5 ? 0 : 1, t.at[0] + (t.at[0] < 124 ? -.12 : .12), t.at[2] + s * .55, { y: 0, s: near(.62, .8) });
  for (let x = 112.6; x < 138; x += 2.1) for (const [z, s] of [[34.55, 1], [77.45, -1]] as const) if (r() < .72) put(r() < .7 ? 'acanthus' : 'myrtle', Math.floor(r() * 2) * +(r() < .7), x + near(-.4, .4), z + s * near(0, .2), { y: 0, s: near(.75, 1.05) });
  const ivy = (x: number, z: number, turn: number, top: number) => put('ivy', Math.floor(r() * 2), x, z, { y: H(x, z) - .02, turn, s: [1, top / 1.9 * near(.85, 1.05), near(.9, 1.3)] });
  for (let x = 68; x < 104; x += near(1.6, 5)) ivy(x, 34 - 1, Math.PI / 2, 2.2);
  for (const [x, z0, z1, turn] of [[65.98, 8, 33, Math.PI], [105.53, 9, 22, 0], [105.53, 80, 86, 0]] as const) for (let z = z0; z < z1; z += near(2.4, 6)) ivy(x, z, turn, near(1.4, 2.4));
  for (let x = 67; x < 105; x += near(2.5, 7)) ivy(x, 6.98, Math.PI / 2, near(1.2, 2.3)); for (let x = 67; x < 105; x += near(2.5, 6)) ivy(x, 100.53, -Math.PI / 2, near(1.2, 2));

  // Bird garden: dwarf myrtles in the pots, bushes under the small wood
  for (const p of world.props) if (p.look === 'pot' && within([80, 7, 24, 15], p.at[0], p.at[2])) put('pottedmyrtle', 0, p.at[0], p.at[2], { y: p.at[1], s: near(.9, 1.06) });
  for (let i = 0; i < 40; i++) { const x = near(66.9, 80), z = near(7.6, 23.4), d = Math.hypot(x - AVIARY.x, z - AVIARY.z); if (d < 7.2 || out.some(p => Math.hypot(p.at[0] - x, p.at[2] - z) < .9)) continue; put(r() < .5 ? 'acanthus' : 'myrtle', 0, x, z, { y: 0, s: near(.7, 1.1) }); }

  // Kitchen garden: what stands in the eighteen beds in October
  const crops: [string, number, number, number][] = [['cabbage', .56, .56, 1], ['leek', .3, .19, 1], ['lettuce', .4, .36, 1], ['chard', .46, .4, 1], ['onion', .28, .17, 1], ['cardoon', 1.05, .95, 1.15], ['parsley', .36, .3, 1], ['cabbage', .6, .6, 1.12], ['mint', .42, .36, 1]];
  beds.forEach(([x, z, w, d], i) => { const [k, dx, dz, s] = crops[(i * 4 + (i > 8 ? 3 : 0)) % 9], nx = Math.floor((w - .5) / dx), nz = Math.floor((d - .5) / dz); for (let a = 0; a <= nx; a++) for (let b = 0; b <= nz; b++) { if (r() < .06) continue; put(k, Math.floor(r() * 2) * +(k === 'cabbage'), x + w / 2 + (a - nx / 2) * dx + near(-.03, .03), z + d / 2 + (b - nz / 2) * dz + near(-.03, .03), { y: .28, s: s * near(.78, 1.12) }); } });
  for (let x = 68.4; x < 104; x += 1.9) { if (Math.abs(x - 94) < 3 || x > 102) continue; put(r() < .5 ? 'rosemary' : r() < .5 ? 'sage' : 'mint', 0, x, 99.7 + near(-.15, .1), { y: 0, s: near(.9, 1.25) }); }

  // Vines
  ROWS.z.forEach((z, row) => ROWS.runs.forEach(([a, b]) => { const n = Math.round((b - a) / 2), l = (b - a) / n; for (let i = 0; i < n; i++) { const x = a + (i + .5) * l, q = near(.9, 1.06), gold = r() < .22 ? 1.1 : 1; put('vine', (i * 3 + row * 5) % 4, x, z, { turn: 0, s: [l / 2, near(.95, 1.05), near(.95, 1.12)], tint: [q * gold, q, q * near(.8, 1)] }); } }));

  // Wild things along walls, roads and under the trees
  const [bx, bz, bw, bd] = world.terrain.bounds, open = (x: number, z: number) => !world.terrain.holes.some(h => within(h, x, z, .8)) && !within([24, 4, 28, 21], x, z) && Math.hypot(x - 15, z - 20) > 8.5 && offRoad(x, z) > 1.9 && !(x < 32 && Math.abs(z - 57.5) < 4.4) && Math.hypot(x - POND.x, z - POND.z) > POND.r * .95 && !within([34, 89, 20, 11], x, z, 1);
  const wild = (n: number, pick: () => [string, number, number, number]) => { for (let i = 0; i < n; i++) { const [k, x, z, s] = pick(); if (x > bx + 1.9 && x < bx + bw - 1.9 && z > bz + 1.9 && z < bz + bd - 1.9 && open(x, z)) put(k, 0, x, z, { s }); } };
  wild(330, () => { const side = r() * 2 * (bw + bd), e = near(1.9, 4.6) , k = r(); const [x, z] = side < bw ? [bx + side, bz + e] : side < 2 * bw ? [bx + side - bw, bz + bd - e] : side < 2 * bw + bd ? [bx + e, bz + side - 2 * bw] : [bx + bw - e, bz + side - 2 * bw - bd]; return [k < .34 ? 'thistle' : k < .6 ? 'fennel' : k < .72 ? 'myrtle' : k < .8 ? 'rosemary' : k < .9 ? 'sage' : 'acanthus', x, z, near(.7, 1.15) * (k > .6 && k < .8 ? 1.3 : 1)]; });
  const trunks = world.trees.filter(t => t.kind === 'olive' || t.kind === 'pine' || t.kind === 'fruit'); wild(420, () => { const t = trunks[Math.floor(r() * trunks.length)], a = r() * T, d = near(.5, 2.8); return [t.kind === 'fruit' ? 'crocus' : r() < .75 ? 'cyclamen' : 'crocus', t.at[0] + Math.cos(a) * d, t.at[1] + Math.sin(a) * d, near(.8, 1.2)]; });
  wild(170, () => [r() < .6 ? 'thistle' : 'fennel', near(-5, 190), r() < .5 ? near(-1, 30) : near(83, 112), near(.6, 1)]);
  for (let i = 0; i < 26; i++) { const a = i / 26 * T, d = POND.r * near(1, 1.35); put(r() < .5 ? 'fennel' : 'mint', 0, POND.x + Math.cos(a) * d, POND.z + Math.sin(a) * d / 1.25, { s: near(.7, 1) }); }
  // rushes stand in the shallows, in stands, and leave the bank open where the flock and the geese go down to drink
  for (const [a0, a1, n] of [[2.2, 3.5, 34], [4.35, 5.25, 26], [.75, 1.25, 12]] as const) for (let i = 0; i < n; i++) { const a = near(a0, a1), d = POND.r * near(.74, .96), k = near(.8, 1.15); { const x = POND.x + Math.cos(a) * d, z = POND.z + Math.sin(a) * d / 1.25; put('onion', 0, x, z, { y: H(x, z) - .3 * k, s: [1.7 * k, 2.6 * k, 1.7 * k], tint: [.8 * k, .86 * k, .7 * k] }); } }
  return out;
}
