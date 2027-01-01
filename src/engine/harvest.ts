import type { CartDef, Job, Step, Vec3, World } from './schema.ts';

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v)), wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
/** What somebody has on the shoulder or in the arms: a basket or a jar, and what is in it. No kilos means it is empty. */
export interface Hands { vessel: 'basket' | 'amphora'; what: string; kg: number; /** The basket is counted: it has to go back into this store before anything else is done. */ back?: string; /** The visitor's own small basket, filled bunch by bunch. */ small?: boolean }
export const vesselOf = (what: string): Hands['vessel'] => what === 'must' ? 'amphora' : 'basket';

/** The harvest as weights: every kilo cut from the vines is in some store or in somebody's hands until night. */
export class Harvest {
  readonly amount = new Map<string, number>(); readonly cap = new Map<string, number>(); /** Kilos a second going into each store, smoothed, for the streams one sees. */ readonly flow = new Map<string, number>(); private readonly came = new Map<string, number>(); private readonly start = new Map<string, number>(); /** Levels hour by hour on an ordinary day, for when the clock is moved by hand. */ record: DayRecord | null = null;
  constructor(world: World) { for (const s of world.stores) { this.amount.set(s.id, s.start); this.start.set(s.id, s.start); this.cap.set(s.id, s.cap); this.flow.set(s.id, 0); } }
  get(id: string) { return this.amount.get(id) ?? 0; }
  room(id: string) { return (this.cap.get(id) ?? 0) - this.get(id); }
  /** How full a store is, from 0 to 1. */
  full(id: string) { return clamp(this.get(id) / (this.cap.get(id) || 1), 0, 1); }
  /** Takes up to `kg` out and says how much it was. */
  take(id: string, kg: number) { const m = clamp(kg, 0, this.get(id)); this.amount.set(id, this.get(id) - m); return m; }
  /** Puts up to `kg` in and says how much fitted. */
  give(id: string, kg: number) { const m = clamp(kg, 0, this.room(id)); this.amount.set(id, this.get(id) + m); if (m > 0) this.came.set(id, (this.came.get(id) ?? 0) + m); return m; }
  /** Turns up to `kg` of one thing into others, never more than there is room for. */
  turn(from: string, to: [string, number][], kg: number) { let m = Math.min(kg, this.get(from)); for (const [id, share] of to) if (share > 0) m = Math.min(m, this.room(id) / share); if (m <= 0) return 0; this.amount.set(from, this.get(from) - m); for (const [id, share] of to) { this.amount.set(id, this.get(id) + m * share); this.came.set(id, (this.came.get(id) ?? 0) + m * share); } return m; }
  tick(dt: number) { const k = 1 - Math.exp(-dt * 2.2); for (const [id, f] of this.flow) { const v = f + ((this.came.get(id) ?? 0) / dt - f) * k; this.flow.set(id, v < 1e-4 ? 0 : v); } this.came.clear(); }
  /** Everything there is, whoever has it. Baskets are counted, not weighed. */
  total(hands: Iterable<Hands | null>) { let t = 0; for (const [id, v] of this.amount) if (id !== 'empties') t += v; for (const h of hands) t += h?.kg ?? 0; return t; }
  reset() { for (const [id, v] of this.start) this.amount.set(id, v); this.flow.forEach((_, id) => this.flow.set(id, 0)); }
  /** The levels an ordinary day has at this hour. */
  at(hours: number) { this.reset(); const r = this.record; if (!r) return null; let i = 0; const h = (hours - r.from + 24) % 24; while (i + 1 < r.marks.length && r.marks[i + 1].h <= h + 1e-6) i++; const m = r.marks[i]; for (const [id, v] of Object.entries(m.kg)) if (this.amount.has(id)) this.amount.set(id, clamp(v, 0, this.cap.get(id)!)); return m.cart; }
}
/** One day as it went, hour by hour, made by running it once without pictures. */
export interface DayRecord { /** Marks what it was made from. */ made?: string; from: number; marks: { h: number; kg: Record<string, number>; cart: { s: number; goal: string } }[] }

/** Can this piece of work be done now, with these hands? */
export function ready(job: Job, hands: Hands | null, h: Harvest): boolean {
  const full = !!hands && hands.kg > .01;
  if (job.take) return !full && (!hands || hands.vessel === vesselOf(job.what!) && !hands.back) && h.get(job.take) >= (job.least ?? job.kg * .6);
  if (job.give) return full && hands!.what === job.what && h.room(job.give) >= Math.min(hands!.kg, job.kg) * .98;
  if (job.put) return !!hands && !full && hands.vessel === job.put && hands.back === job.into && (job.into ? h.room(job.into) >= .99 : true);
  return !full && h.get(job.from!) >= (job.least ?? .5) && job.to!.every(([id, share]) => h.room(id) > (job.over ? job.kg * share : 1));
}

/** An ox cart on its one closed road. The yoke leads along the road and the axle is drawn after it, as a real one is. */
export class Cart {
  readonly def: CartDef; readonly long: number; private readonly xs: Float64Array; private readonly zs: Float64Array; private readonly n: number; readonly stops = new Map<string, number>(); private readonly height: (x: number, z: number) => number;
  /** Metres along the road, speed, and how far the wheels have rolled. */ s = 0; v = 0; rolled = [0, 0]; /** Where it is bound, and where it stands. */ goal = ''; at = ''; yoke: [number, number] = [0, 0]; axle: [number, number] = [0, 0]; yaw = 0; /** The way the road runs under the yoke. */ heading = 0; /** Seconds it has waited for somebody in the road. */ waiting = 0; walked = 0;
  constructor(def: CartDef, height: (x: number, z: number) => number) {
    this.def = def; this.height = height; let p = def.road.map(q => [...q] as [number, number]);
    for (let k = 0; k < 4; k++) p = p.flatMap((a, i) => { const b = p[(i + 1) % p.length]; return [[a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25], [a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75]] as [number, number][]; }); // corners rounded off
    const run = [0]; for (let i = 0; i < p.length; i++) { const b = p[(i + 1) % p.length]; run.push(run[i] + Math.hypot(b[0] - p[i][0], b[1] - p[i][1])); } this.long = run.at(-1)!; this.n = Math.ceil(this.long / .2); this.xs = new Float64Array(this.n + 1); this.zs = new Float64Array(this.n + 1);
    for (let i = 0, j = 0; i <= this.n; i++) { const at = this.long * i / this.n; while (j < p.length - 1 && run[j + 1] < at) j++; const a = p[j], b = p[(j + 1) % p.length], t = (at - run[j]) / (run[j + 1] - run[j] || 1); this.xs[i] = a[0] + (b[0] - a[0]) * t; this.zs[i] = a[1] + (b[1] - a[1]) * t; }
    for (const [name, [x, z, after = 0]] of Object.entries(def.stops)) { let best = 0, d = 1e9; for (let i = Math.floor(after * this.n); i < this.n; i++) { const e = Math.hypot(this.xs[i] - x, this.zs[i] - z); if (e < d) { d = e; best = i; } } this.stops.set(name, best * this.long / this.n); }
    this.put(def.start);
  }
  /** The point `s` metres along the road. */
  point(s: number): [number, number] { const u = ((s % this.long) + this.long) % this.long / this.long * this.n, i = Math.floor(u), f = u - i, j = Math.min(this.n, i + 1); return [this.xs[i] + (this.xs[j] - this.xs[i]) * f, this.zs[i] + (this.zs[j] - this.zs[i]) * f]; }
  /** Puts it at a stop, or so many metres along, with the axle where it would have come to be. */
  put(where: string | number, goal = '') {
    this.s = typeof where === 'string' ? this.stops.get(where)! : where; this.at = typeof where === 'string' ? where : ''; this.goal = goal; this.v = 0; this.waiting = 0; const L = this.def.pole; let [ax, az] = this.point(this.s - 18); for (let d = -18 + L; d <= .001; d += .1) { const [x, z] = this.point(this.s + Math.min(0, d)), l = Math.hypot(x - ax, z - az) || 1; ax = x - (x - ax) / l * L; az = z - (z - az) / l * L; } this.axle = [ax, az]; this.follow(0);
  }
  private follow(dt: number) {
    const [x, z] = this.point(this.s), [ax, az] = this.axle, l = Math.hypot(x - ax, z - az) || 1, yaw = Math.atan2(z - az, x - ax), L = this.def.pole, nx = x - Math.cos(yaw) * L, nz = z - Math.sin(yaw) * L, on = (nx - ax) * Math.cos(yaw) + (nz - az) * Math.sin(yaw), swing = dt ? wrap(yaw - this.yaw) : 0; void l;
    if (dt) { this.rolled[0] += on + swing * this.def.half; this.rolled[1] += on - swing * this.def.half; } this.yoke = [x, z]; this.axle = [nx, nz]; this.yaw = yaw; const [bx, bz] = this.point(this.s + .6), [cx, cz] = this.point(this.s - .2); this.heading = Math.atan2(bz - cz, bx - cx);
  }
  go(stop: string) { this.goal = stop; this.at = ''; }
  get moving() { return !!this.goal; }
  /** Metres still to go. */
  /** Where somebody is as the oxen see it: metres ahead of the yoke, and to the side. */
  from(x: number, z: number): [number, number] { const c = Math.cos(this.heading), n = Math.sin(this.heading), dx = x - this.yoke[0], dz = z - this.yoke[1]; return [dx * c + dz * n, -dx * n + dz * c]; }
  /** Has it gone by whoever stands at a point, or is it still far from there? Measured along the road, which bends. */
  past(x: number, z: number) { let on = 0, d = 1e9; for (let k = -12; k <= 14; k += .4) { const [a, b] = this.point(this.s + k), e = Math.hypot(a - x, b - z); if (e < d) { d = e; on = k; } } return on < -5.4 || on > 12 || d > 4; }
  /** A point beside the road, so many metres on from here, or null where a bend brings the road back to it. */
  beside(on: number, side: number): [number, number] | null { const [x, z] = this.point(this.s + on), [x1, z1] = this.point(this.s + on + .4), l = Math.hypot(x1 - x, z1 - z) || 1, at: [number, number] = [x - (z1 - z) / l * side, z + (x1 - x) / l * side]; for (let d = -1; d < on + 6; d += .5) { const [a, b] = this.point(this.s + d); if (Math.hypot(a - at[0], b - at[1]) < Math.abs(side) - .2) return null; } return at; }
  get left() { return this.goal ? ((this.stops.get(this.goal)! - this.s) % this.long + this.long) % this.long : 0; }
  /** Moves on, slowing for its stop and for anyone in front. */
  tick(dt: number, people: Iterable<readonly number[]>) {
    if (!this.goal) { this.v = 0; return; } const c = Math.cos(this.heading), n = Math.sin(this.heading); let gap = 1e9;
    for (const p of people) { const dx = p[0] - this.yoke[0], dz = p[2] - this.yoke[1], u = dx * c + dz * n, v = Math.abs(-dx * n + dz * c); if (u > .4 && u < 5 && v < 1.25) gap = Math.min(gap, u - 1.9); }
    const left = this.left, want = gap < .05 ? 0 : Math.min(this.def.pace, Math.sqrt(2 * .3 * Math.max(0, gap)), Math.sqrt(2 * .3 * left) + .04); this.v += clamp(want - this.v, -1.6 * dt, .32 * dt); this.waiting = this.v < .02 ? this.waiting + dt : 0;
    const m = Math.min(left, this.v * dt); this.s = (this.s + m) % this.long; this.walked += m; this.follow(dt); if (left - m < .004) { this.at = this.goal; this.goal = ''; this.v = 0; }
  }
  /** From the cart's own measure (forward from the axle, sideways to the right) to the world. */
  place(u: number, v: number): [number, number] { const c = Math.cos(this.yaw), n = Math.sin(this.yaw); return [this.axle[0] + c * u - n * v, this.axle[1] + n * u + c * v]; }
  /** Boxes that others walk round: the body, and the two beasts. */
  boxes(beasts = true) { const [bx, bz] = this.place(0, 0), [ox, oz] = this.place(this.def.pole - .75, 0); return [{ x: bx, z: bz, yaw: this.yaw, hw: 1.2, hd: this.def.half + .1 }, beasts ? { x: ox, z: oz, yaw: this.yaw, hw: 1.6, hd: .98 } : { x: ox - Math.cos(this.yaw) * .9, z: oz - Math.sin(this.yaw) * .9, yaw: this.yaw, hw: 1.6, hd: .1 }]; }
  /** Lie of the ground: height at the axle, tilt forward and sideways. */
  lie() { const h = this.height, a = this.place(0, -this.def.half), b = this.place(0, this.def.half), ya = h(...a), yb = h(...b), y = (ya + yb) / 2, front = h(...this.yoke); return { y, pitch: Math.atan2(front - y, this.def.pole), roll: Math.atan2(yb - ya, this.def.half * 2) }; }
  groundAt(x: number, z: number) { return this.height(x, z); }
  save(): CartSaved { return { s: Math.round(this.s * 1e3) / 1e3, goal: this.goal, at: this.at }; }
  load(q: CartSaved | null | undefined) { if (!q || !Number.isFinite(q.s)) { this.put(this.def.start); return; } if (q.goal && this.stops.has(q.goal)) this.put(clamp(q.s, 0, this.long), q.goal); else if (q.at && this.stops.has(q.at)) this.put(q.at); else this.put(this.def.start); }
}
export interface CartSaved { s: number; goal: string; at?: string }
export type { Job, Step, Vec3 };
