import type { AnimalAt } from '../render/animals.ts';
import type { Built } from './build.ts';
import { groundAt, trunkRadius } from './nav.ts';
import type { Rect, World } from './schema.ts';

// What every animal on foot needs: a map of what is in the way, a way round it, and a step along it. No graphics.
export type P2 = [number, number];
/** Someone on foot near by. */
export interface Walker { x: number; y: number; z: number; /** Metres a second, smoothed. */ v: number; visitor: boolean; /** Seconds since they last moved. */ still: number }

export const TAU = Math.PI * 2, { sin, cos, atan2, hypot, min, max, abs, sqrt, floor, round, exp, PI } = Math;
export const wrap = (a: number) => a - TAU * Math.round(a / TAU), clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v, ease = (t: number) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }, lerp = (a: number, b: number, t: number) => a + (b - a) * t;
/** Is this hour within [from, to), also across midnight? */
export const within = (h: number, from: number, to: number) => from <= to ? h >= from && h < to : h >= from || h < to;
export const inRect = (r: Rect, x: number, z: number, more = 0) => x > r[0] - more && x < r[0] + r[2] + more && z > r[1] - more && z < r[1] + r[3] + more;
/** Metres from a point to a rectangle, 0 inside. */
export const toRect = (r: Rect, x: number, z: number) => hypot(max(r[0] - x, 0, x - r[0] - r[2]), max(r[1] - z, 0, z - r[1] - r[3]));

/** Chance that is the same every time. */
export class Dice {
  private s: number; constructor(seed: number) { this.s = seed | 0; } reset(seed: number) { this.s = seed | 0; }
  /** 0 up to 1. */ r() { this.s = (this.s + 0x6d2b79f5) | 0; let t = Math.imul(this.s ^ (this.s >>> 15), 1 | this.s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  of(a: number, b: number) { return a + (b - a) * this.r(); } pick<T>(l: readonly T[]): T { return l[floor(this.r() * l.length)]; }
}

interface Solid { x: number; z: number; c: number; s: number; hw: number; hd: number; r: number; y0: number; y1: number }
const CELL = 4, KEY = (i: number, k: number) => (i + 512) * 4096 + k + 512;
/** Everything that stands still, as animals need it: what is in the way at some height, and how high the ground lies. */
export class Land {
  private readonly cells = new Map<number, Solid[]>(); readonly world: World;
  constructor(world: World, built: readonly Built[]) {
    this.world = world;
    for (const b of built) for (const s of b.solids) { if (s.y1 < .15) continue; const [x, z] = b.toWorld(s.x + s.w / 2, s.z + s.d / 2); this.add(x, z, s.w, s.d, s.y0, s.y1, b.complex.rotY); }
    for (const p of world.props) if (p.solid) { if (p.shape === 'box') this.add(p.at[0], p.at[2], p.size[0], p.size[2], p.at[1], p.at[1] + p.size[1], p.rotY ?? 0); else this.add(p.at[0], p.at[2], 0, 0, p.at[1], p.at[1] + p.size[1], 0, p.size[0] / 2); }
    for (const t of world.trees) { const y = this.ground(t.at[0], t.at[1]); this.add(t.at[0], t.at[1], 0, 0, y - .5, y + 3, 0, trunkRadius(t.kind)); }
  }
  private add(x: number, z: number, w: number, d: number, y0: number, y1: number, rot = 0, r = 0) {
    const s: Solid = { x, z, c: cos(-rot), s: sin(-rot), hw: w / 2, hd: d / 2, r, y0, y1 }, ex = abs(s.c) * s.hw + abs(s.s) * s.hd + r + 1.2, ez = abs(s.s) * s.hw + abs(s.c) * s.hd + r + 1.2;
    for (let i = floor((x - ex) / CELL); i <= floor((x + ex) / CELL); i++) for (let k = floor((z - ez) / CELL); k <= floor((z + ez) / CELL); k++) { const q = KEY(i, k), l = this.cells.get(q); if (l) l.push(s); else this.cells.set(q, [s]); }
  }
  ground(x: number, z: number) { return groundAt(this.world, x, z); }
  /** Is there room for something of this radius (up to a metre) between these two heights? */
  free(x: number, z: number, r: number, low = this.ground(x, z) + .12, high = low + .7) {
    const l = this.cells.get(KEY(floor(x / CELL), floor(z / CELL))); if (l) for (const s of l) { if (s.y1 <= low || s.y0 >= high) continue; const dx = x - s.x, dz = z - s.z, a = max(0, abs(dx * s.c + dz * s.s) - s.hw), b = max(0, abs(-dx * s.s + dz * s.c) - s.hd), q = r + s.r; if (a * a + b * b < q * q) return false; } return true;
  }
  /** What one stands on here, coming from no higher than `y`. */
  top(x: number, z: number, y: number) { let h = this.ground(x, z); const l = this.cells.get(KEY(floor(x / CELL), floor(z / CELL))); if (l) for (const s of l) { if (s.y1 <= h || s.y1 > y) continue; const dx = x - s.x, dz = z - s.z; if (abs(dx * s.c + dz * s.s) <= s.hw + s.r && abs(-dx * s.s + dz * s.c) <= s.hd + s.r) h = s.y1; } return h; }
}

/** A piece of ground in squares, open or not, with the way round whatever is in between. */
export class Chart {
  readonly nx: number; readonly nz: number; readonly open: Uint8Array; private readonly rect: Rect; readonly cell: number; private readonly ways = new Map<number, Float32Array>();
  constructor(rect: Rect, cell: number, open: (x: number, z: number) => boolean) {
    this.rect = rect; this.cell = cell; this.nx = Math.ceil(rect[2] / cell); this.nz = Math.ceil(rect[3] / cell); this.open = new Uint8Array(this.nx * this.nz); for (let k = 0; k < this.nz; k++) for (let i = 0; i < this.nx; i++) this.open[k * this.nx + i] = +open(rect[0] + (i + .5) * cell, rect[1] + (k + .5) * cell);
  }
  private id(x: number, z: number) { const i = floor((x - this.rect[0]) / this.cell), k = floor((z - this.rect[1]) / this.cell); return i < 0 || k < 0 || i >= this.nx || k >= this.nz ? -1 : k * this.nx + i; }
  private mid(q: number): P2 { return [this.rect[0] + (q % this.nx + .5) * this.cell, this.rect[1] + (floor(q / this.nx) + .5) * this.cell]; }
  free(x: number, z: number) { const q = this.id(x, z); return q >= 0 && this.open[q] === 1; }
  clear(ax: number, az: number, bx: number, bz: number) { const d = hypot(bx - ax, bz - az), n = Math.ceil(d / (this.cell * .5)); for (let i = 1; i <= n; i++) if (!this.free(ax + (bx - ax) * i / n, az + (bz - az) * i / n)) return false; return true; }
  /** The nearest open place that `good` allows. */
  nearest(x: number, z: number, good: (x: number, z: number) => boolean = () => true): P2 {
    if (this.free(x, z) && good(x, z)) return [x, z]; let best: P2 | null = null, d = 1e9; const i0 = clamp(floor((x - this.rect[0]) / this.cell), 0, this.nx - 1), k0 = clamp(floor((z - this.rect[1]) / this.cell), 0, this.nz - 1);
    for (let r = 0; r < max(this.nx, this.nz); r++) { if (best && r * this.cell > d + this.cell) break; for (let k = k0 - r; k <= k0 + r; k++) { if (k < 0 || k >= this.nz) continue; const edge = k === k0 - r || k === k0 + r; for (let i = i0 - r; i <= i0 + r; i += edge ? 1 : max(1, 2 * r)) { if (i < 0 || i >= this.nx || !this.open[k * this.nx + i]) continue; const p = this.mid(k * this.nx + i), e = hypot(p[0] - x, p[1] - z); if (e < d && good(p[0], p[1])) { d = e; best = p; } } } } return best ?? [x, z];
  }
  /** How far every square is from this one on foot. The last few are remembered. */
  private far(goal: number) {
    let f = this.ways.get(goal); if (f) { this.ways.delete(goal); this.ways.set(goal, f); return f; } const { nx, nz, open } = this; f = new Float32Array(nx * nz).fill(1e6); f[goal] = 0; const D = 1.4142;
    for (let round = 0, more = true; more && round < 40; round++) { more = false; for (const way of [1, -1]) for (let a = 0; a < nz; a++) { const k = way > 0 ? a : nz - 1 - a; for (let b = 0; b < nx; b++) { const i = way > 0 ? b : nx - 1 - b, q = k * nx + i; if (!open[q]) continue; let v = f[q]; const w = v, up = k - way, side = i - way, on = i + way, U = up >= 0 && up < nz, S = side >= 0 && side < nx, O = on >= 0 && on < nx; if (S) v = min(v, f[q - way] + 1); if (U) { const p = q - way * nx; v = min(v, f[p] + 1); if (S && open[p] && open[q - way]) v = min(v, f[p - way] + D); if (O && open[p] && open[q + way]) v = min(v, f[p + way] + D); } if (v < w - 1e-4) { f[q] = v; more = true; } } } }
    this.ways.set(goal, f); if (this.ways.size > 14) this.ways.delete(this.ways.keys().next().value!); return f;
  }
  /** Where to head for on the way to (gx, gz): the farthest square of the way there that can be seen. Null when there is no way. */
  next(x: number, z: number, gx: number, gz: number): P2 | null {
    if (this.clear(x, z, gx, gz)) return [gx, gz]; const g = this.nearest(gx, gz), s = this.nearest(x, z), f = this.far(this.id(g[0], g[1])); let q = this.id(s[0], s[1]); if (f[q] > 9e5) return null; let seen: P2 = s; const { nx, nz, open } = this;
    for (let n = 0; n < 400 && f[q] > 0; n++) { const i = q % nx, k = floor(q / nx); let b = q; for (let c = max(0, k - 1); c <= min(nz - 1, k + 1); c++) for (let a = max(0, i - 1); a <= min(nx - 1, i + 1); a++) { const p = c * nx + a; if (open[p] && f[p] < f[b] && (a === i || c === k || open[k * nx + a] && open[c * nx + i])) b = p; } if (b === q) break; q = b; const p = this.mid(q); if (!this.clear(s[0], s[1], p[0], p[1])) break; seen = p; } return seen;
  }
}

/** An animal on its feet (or afloat) with somewhere to go. */
export interface Goer extends AnimalAt { /** Room it takes, as a circle. */ room: number; to: P2; pace: number; /** How fast it turns, rad a second. */ nimble: number; way: number; think: number; stuck: number; side: number; /** Turn to this while standing, if set. */ face: number | null; left: number; mind: string }
export const goer = (id: string, kind: AnimalAt['kind'], room: number, nimble: number, dice: Dice, more: Partial<AnimalAt> = {}): Goer => ({ id, kind, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, walked: 0, speed: 0, act: 'stand', t: dice.r() * 500, look: 0, room, to: [0, 0], pace: 0, nimble, way: 0, think: 0, stuck: 0, side: dice.r() < .5 ? -1 : 1, face: null, left: 0, mind: '', ...more });
export const putAt = (g: Goer, x: number, z: number, yaw: number) => { g.x = x; g.z = z; g.yaw = g.way = wrap(yaw); g.to = [x, z]; g.speed = g.pace = g.stuck = g.think = 0; g.side = g.id.charCodeAt(g.id.length - 1) % 2 ? 1 : -1; g.face = null; g.look = 0; };
const ASIDE = [0, .4, -.4, .8, -.8, 1.3, -1.3, 1.9, -1.9, 2.6, -2.6];
/** One step on the way. True when it has arrived, or stands because it has nowhere to go. */
export function go(g: Goer, dt: number, chart: Chart, others: readonly Goer[], people: readonly Walker[], near = .15): boolean {
  g.t += dt; const dx = g.to[0] - g.x, dz = g.to[1] - g.z, d = hypot(dx, dz), there = d < near || g.pace <= 0;
  if (there) { g.speed = max(0, g.speed - 2.5 * dt); if (g.face !== null) { const e = wrap(g.face - g.yaw); if (abs(e) > .04) g.yaw = wrap(g.yaw + clamp(e * 2.5, -g.nimble * .7, g.nimble * .7) * dt); } if (g.speed < .02) { g.speed = 0; return true; } }
  else {
    if ((g.think -= dt) <= 0) {
      g.think = .3 + (g.t * 7 % 1) * .15; const via = chart.next(g.x, g.z, g.to[0], g.to[1]); if (!via) { g.pace = 0; return true; } const straight = atan2(via[1] - g.z, via[0] - g.x), look = min(d, .55 + g.room + g.speed * .5); let best = 1e9;
      for (const o of ASIDE) { const a = straight + o * g.side; let cost = abs(o) + abs(wrap(a - g.yaw)) * .15; const px = g.x + cos(a) * look, pz = g.z + sin(a) * look; if (chart.free(g.x, g.z) && !chart.clear(g.x, g.z, px, pz)) cost += 6; if (cost < best) for (const q of others) { if (q === g || q.gone) continue; const e = hypot(q.x - px, q.z - pz), was = hypot(q.x - g.x, q.z - g.z), need = g.room + q.room; if (e < need && e < was) cost += 2.5 * (1 - e / need) + (q.speed < .1 ? .8 : 0); } if (cost < best) for (const q of people) { const e = hypot(q.x - px, q.z - pz); if (e < g.room + .6 && e < hypot(q.x - g.x, q.z - g.z)) cost += 4; } if (cost < best) { best = cost; g.way = a; } }
    }
  }
  const e = wrap(g.way - g.yaw); if (!there) g.yaw = wrap(g.yaw + clamp(e * 4, -g.nimble, g.nimble) * dt); const wish = there ? 0 : g.pace * (abs(e) > 1.2 ? .12 : max(.25, cos(e))) * clamp(d / (.25 + g.pace * .5), .3, 1); g.speed += clamp(wish - g.speed, -3 * dt, 2 * dt); if (g.speed < 0) g.speed = 0;
  const s = g.speed * dt, x = g.x + cos(g.yaw) * s, z = g.z + sin(g.yaw) * s, was = g.x, wz = g.z, out = !chart.free(g.x, g.z); if (out || chart.free(x, z)) { g.x = x; g.z = z; } else if (chart.free(x, g.z)) g.x = x; else if (chart.free(g.x, z)) g.z = z; const moved = hypot(g.x - was, g.z - wz); g.walked += moved;
  if (!there && moved < s * .4 + 1e-5) { g.stuck += dt; g.speed *= .9; g.think = min(g.think, .05); if (g.stuck > 1.2) { g.side = -g.side; g.stuck = .2; } } else g.stuck = max(0, g.stuck - dt * .5); return false;
}
/** Nobody stands inside another, and people always have room. */
export function apart(all: readonly Goer[], people: readonly Walker[], dt: number, chart: Chart, close = .8) {
  for (let i = 0; i < all.length; i++) {
    const a = all[i]; if (a.gone) continue; let px = 0, pz = 0; for (let k = 0; k < all.length; k++) { if (k === i || all[k].gone) continue; const b = all[k], need = (a.room + b.room) * close, dx = a.x - b.x, dz = a.z - b.z; if (abs(dx) > need || abs(dz) > need) continue; const d = hypot(dx, dz); if (d < need) { const q = (need - d) / need, l = d || 1; px += (d ? dx / l : cos(i)) * q; pz += (d ? dz / l : sin(i)) * q; } }
    for (const p of people) { const dx = a.x - p.x, dz = a.z - p.z, need = a.room + .28; if (abs(dx) > need || abs(dz) > need) continue; const d = hypot(dx, dz) || .01; if (d < need) { px += dx / d * 2.5 * (1 - d / need + .1); pz += dz / d * 2.5 * (1 - d / need + .1); } }
    if (px || pz) { const l = hypot(px, pz), v = min(1.6, l * 1.4) * dt / l, x = a.x + px * v, z = a.z + pz * v; if (chart.free(x, z)) { a.x = x; a.z = z; } else if (chart.free(x, a.z)) a.x = x; else if (chart.free(a.x, z)) a.z = z; }
  }
}
