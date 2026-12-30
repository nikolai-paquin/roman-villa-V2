// What covers the ground at every spot: which scanned surface, and how thick and high the grass stands.
import type { World } from '../../src/engine/schema.ts';
import { POND } from './estate.ts';
import { ROWS, offRoad, within } from './planting.ts';

/** The surfaces, in the order of the pictures ground0 to ground7. */
export const GROUND = ['dry grass', 'green grass', 'trodden earth', 'dry soil', 'gravel', 'fallen leaves', 'stony track', 'dark soil'] as const;
export interface Cover { /** Shares of the eight surfaces. */ w: number[]; /** Grass: how thick (0-1), how high (1 = 60 cm), how green. */ thick: number; high: number; green: number }
const ss = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); }, hash = (x: number, z: number) => { const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = (x: number, z: number) => { const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (hash(i, j) * (1 - a) + hash(i + 1, j) * a) * (1 - b) + (hash(i, j + 1) * (1 - a) + hash(i + 1, j + 1) * a) * b; };
export const fbm = (x: number, z: number) => noise(x, z) * .53 + noise(x * 2.1 + 7, z * 2.1 + 3) * .29 + noise(x * 4.3 + 1, z * 4.3 + 9) * .18;
/** Paths that feet have worn. */
const TRODDEN: [number, number, number][][] = [
  [[31, 28.8, 1.5], [24, 29, 1.6], [20, 27, 1.4], [15.5, 27, 1.2]], [[28.4, 30, 2], [28.6, 43, 1.8], [28.2, 54, 2]], [[31, 28.8, 1.5], [48, 29, 1.7], [64, 29.4, 1.4]], [[36, 28.6, 1], [37.8, 24.4, 1.4]],
  [[105.8, 24.7, .8], [107.6, 27, .8], [107.8, 40, .9]], [[105.8, 88.7, .8], [107.4, 85, .8], [107.8, 78, .9]], [[148, 56, 1.4], [152, 57, 1.1], [168.8, 57.2, 1], [190, 57.4, .7]], [[168.8, 31.5, 1.2], [168.8, 80, 1.3]], [[149.6, 32, .8], [149.2, 56, 1], [149.6, 80, .9]],
  [[53, 84, .7], [50.5, 89.6, .7]], [[47, 95.6, .9], [38, 103, .5], [22, 102, .7], [18.5, 101, 1]], [[26.4, 60, .8], [26.6, 80, .7]], [[65.2, 21, .7], [62, 25, .7], [60, 28, .8]], [[65.2, 88.7, .7], [62.8, 88, .7]], [[108.5, 28, .7], [118, 15.5, .6], [150, 15.5, .45], [186, 16, .3]], [[113, 86.5, .5], [116.4, 100, .5], [150, 100.5, .4]],
];
const worn = (x: number, z: number) => { let k = 0; for (const p of TRODDEN) for (let i = 0; i + 1 < p.length; i++) { const [a, b, r] = p[i], [c, d, s] = p[i + 1], l = (c - a) ** 2 + (d - b) ** 2, t = Math.min(1, Math.max(0, ((x - a) * (c - a) + (z - b) * (d - b)) / l)), w = r + (s - r) * t; k = Math.max(k, 1 - ss(w * .45, w * 1.25, Math.hypot(x - a - (c - a) * t, z - b - (d - b) * t))); } return k; };

export function coverAt(world: World, x: number, z: number): Cover {
  const n = fbm(x * .11, z * .11), m = fbm(x * .37 + 40, z * .37), f = fbm(x * 1.1, z * 1.1 + 20), w = [0, 0, 0, 0, 0, 0, 0, 0], jag = (f - .5) * 1.1, [bx, bz, bw, bd] = world.terrain.bounds;
  // the plain field: straw-coloured after the summer, green coming back where rain has stood and shade falls
  const north = ss(78, 90, z), pond = Math.hypot(x - POND.x, (z - POND.z) * 1.25) / POND.r; let green = ss(.42, .68, n * .6 + m * .4 + north * .1 + (1 - ss(1.1, 2.6, pond)) * .3), thick = .72 + .28 * m, high = .3 + .3 * ss(.4, .7, n), bare = ss(.66, .8, m) * .45;
  const inPasture = x < 63 && z > 82; if (inPasture) { high = .12 + .1 * m; thick = .9; green = Math.min(1, green + .18); }
  if (x > 110 && z < 31) { high = .28 + .3 * ss(.35, .65, n); bare += .12; } // olives
  if (x > 111 && x < 160 && z > 87) { high = .2 + .16 * n; green = Math.min(1, green + .35); thick = .95; } // orchard
  const edge = Math.min(x - bx, bx + bw - x, z - bz, bz + bd - z), rim = 1 - ss(1.6, 4.6, edge + jag); high += rim * .45; thick = Math.min(1, thick + rim * .3);
  w[0] = (1 - green) * (1 - bare); w[1] = green * (1 - bare); w[2] = bare * .5; w[3] = bare * .5;
  const lay = (k: number, a: number, grass = 1 - a) => { a = Math.min(1, Math.max(0, a)); for (let i = 0; i < 8; i++) w[i] *= 1 - a; w[k] += a; thick *= Math.max(0, grass); };
  // fallen leaves and needles under the trees
  for (const t of world.trees) { const d = Math.hypot(x - t.at[0], z - t.at[1]), R = t.kind === 'pine' ? 5 : t.kind === 'fruit' ? 2.3 : t.kind === 'olive' ? 2 : t.kind === 'cypress' ? 1.2 : 1.6; if (d < R * 1.6) { const a = (1 - ss(R * .3, R * 1.5, d + jag * R * .5)) * (t.kind === 'pine' ? .92 : t.kind === 'cypress' ? .7 : .55); lay(5, a, 1 - a * .85); if (d < .7) lay(3, .6 * (1 - d / .7)); } }
  // the vineyard: hoed earth in strips along the rows, weeds between
  if (x > 148.4 && z > 31 && z < 81.5) { const inV = ss(148.4, 150, x + jag) * ss(31, 32.4, z + jag) * (1 - ss(79.4, 81.2, z + jag)), k = (z - ROWS.z[0]) / 2.9, off = Math.abs(k - Math.round(k)) * 2.9, inRow = ROWS.runs.some(([a, b]) => x > a - .6 && x < b + .6); if (inRow) { const row = 1 - ss(.5, .95, off + jag * .35); lay(3, inV * (.62 + .38 * row), 1 - inV * (.45 + .55 * row)); high = high * (1 - inV) + inV * (.12 + .16 * m); if (off < .55) lay(5, .3 * inV * ss(.45, .7, m)); } else lay(2, inV * .5); }
  // the field by the road: ploughed in October, lifted stubble left at the turns
  if (x < 27.5 && z > 31.5 && z < 52.2) { const a = ss(-6.2, -4.8, x + jag) * (1 - ss(25.2, 26.6, x + jag)) * ss(32.4, 33.6, z + jag * .6) * (1 - ss(50.4, 51.4, z + jag * .6)); lay(7, a, 1 - a * .985); high = high * (1 - a) + a * .16; }
  // the threshing floor, the granary's yard, the fold
  { const d = Math.hypot(x - 15, z - 20); lay(2, 1 - ss(7, 10.5, d + jag * 1.6)); const floor = 1 - ss(6.2, 7.4, d); lay(0, floor * .5, 1 - floor); if (within([23, 3, 30, 23], x, z, 3)) { const a = 1 - ss(0, 3.4, Math.max(23 - x, x - 53, 3 - z, z - 26, 0) + jag); lay(2, .75 * a, 1 - a * .8); } if (within([34.6, 90.4, 11.8, 9], x, z, 2.5)) { const a = 1 - ss(0, 2.4, Math.max(34.6 - x, x - 46.4, 90.4 - z, z - 99.4, 0) + jag); lay(2, a, 1 - a * .97); } }
  // ground close to buildings and garden walls is trodden and dry
  { let d = 9; for (const h of world.terrain.holes) d = Math.min(d, Math.hypot(Math.max(h[0] - x, 0, x - h[0] - h[2]), Math.max(h[1] - z, 0, z - h[1] - h[3]))); const a = 1 - ss(.4, 2.6, d + jag * .8); if (x < 112) lay(2, a * .8, 1 - a * .75); if (x > 105 && x < 110.4 && z > 33 && z < 79) lay(4, .55 + .4 * m, .12); else if (d < .5) { thick = Math.max(thick, .6); high = Math.max(high, .35); } }
  // where feet and wheels go
  const p = worn(x, z); lay(2, p * .92, 1 - p * .97); high *= 1 - p * .6;
  { const d = offRoad(x, z), a = 1 - ss(1.2, 2.2, d + jag * .7), rut = Math.exp(-(((d - .72) / .3) ** 2)); if (a > 0) { lay(6, a * (.5 + .5 * rut), 1 - a * (.35 + .65 * rut)); lay(2, a * (1 - rut) * .55, 1 - a * .3); high = high * (1 - a) + a * .1; } }
  if (x < 31.5) { const zz = 59 - 3 * ss(-4, 26, x), d = Math.abs(z - zz), a = 1 - ss(2.3, 3.3, d + jag * .6), rut = Math.exp(-(((d - .85) / .34) ** 2)); if (a > 0) { lay(6, a * .85); lay(2, a * (.25 + .55 * rut)); lay(4, a * .3 * m); } }
  // mud at the water's edge
  { const a = 1 - ss(.86, 1.22, pond + jag * .12); lay(7, a, 1 - ss(0, .7, a)); if (pond > .9 && pond < 1.5) high += .25 * (1 - Math.abs(pond - 1.2) / .3); }
  const sum = w.reduce((a, b) => a + b, 0) || 1; return { w: w.map(v => v / sum), thick: Math.max(0, Math.min(1, thick)), high: Math.max(0, Math.min(1, high)), green: Math.max(0, Math.min(1, green)) };
}
