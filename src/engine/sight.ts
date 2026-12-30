import type { Built } from './build.ts';
import type { Door, Rect } from './schema.ts';

/** A gap between two rooms: a doorway, an arch or a low window. `null` is the open air. */
interface Gap { a: string | null; b: string | null; rect: Rect; door: string | null; /** Its top and bottom, for looking at it from outside. */ y: [number, number]; /** Leads from under the sky into a room. */ out: boolean }
type V = [number, number];
const turn = (p: V, q: V) => p[0] * q[1] - p[1] * q[0];

/** Works out which rooms can be seen from a spot, looking any way, through whatever stands open: doors, arches and every window. Indoors it is worked out from above, exactly. Everything under the open sky (the land, the farmyard, the gardens, the courts) counts as one place, from which each door and window is looked at along straight lines past the walls. It may name a room too many, never one too few. */
export class Sight {
  private readonly gaps: Gap[] = []; private readonly at = new Map<string | null, Gap[]>(); private readonly built: Built; private readonly horizon: Horizon; /** Whatever has no ceiling; null is the land itself. */ private readonly sky: Set<string | null>; private readonly outer: Gap[] = []; private readonly courts: [string, Rect][] = [];
  /** The open air was in sight last time, and with it, perhaps, any outer wall and roof. */ air = false; private readonly spot = [1e9, 0, 0]; private readonly known = new Map<Gap | string, boolean>();
  constructor(b: Built, doors: Door[], extra: { a: string; rect: Rect }[] = []) {
    this.built = b;
    this.horizon = new Horizon(b); this.sky = new Set<string | null>([null, ...b.complex.rooms.filter(r => r.ceil === null).map(r => r.id)]); const wide = new Map(b.complex.rooms.map(r => [r.id, r.rect]));
    for (const { rect, sill, head } of b.complex.openings) { const [x, z, w, d] = rect, thin = w < d, mid: V = [x + w / 2, z + d / 2], side = (s: number) => b.roomAt(mid[0] + (thin ? s * (w / 2 + .25) : 0), mid[1] + (thin ? 0 : s * (d / 2 + .25))) || null, a = side(-1), c = side(1); if (a === c) continue;
      const door = doors.find(q => q.leaves.some(l => l.hinge[0] > x - .3 && l.hinge[0] < x + w + .3 && l.hinge[1] > z - .3 && l.hinge[1] < z + d + .3))?.id ?? null; this.gaps.push({ a, b: c, rect, door, y: [sill ?? 0, head], out: false }); }
    // rooms that simply run into each other, with no wall between
    const all = b.complex.rooms.flatMap(r => [r.rect, ...(r.also ?? [])].map(q => ({ id: r.id, q })));
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) { const [m, n] = [all[i], all[j]]; if (m.id === n.id) continue; const [mx, mz, mw, md] = m.q, [nx, nz, nw, nd] = n.q, x = Math.max(mx, nx), z = Math.max(mz, nz), w = Math.min(mx + mw, nx + nw) - x, d = Math.min(mz + md, nz + nd) - z; if (Math.min(w, d) > .02 || Math.min(w, d) < -.02 || Math.max(w, d) < .3) continue; const thin = w < d, rect: Rect = thin ? [x - .02, z, .04, d] : [x, z - .02, w, .04], first = thin ? mx < nx : mz < nz; this.gaps.push({ a: first ? m.id : n.id, b: first ? n.id : m.id, rect, door: null, y: [0, 3], out: false }); }
    for (const e of extra) this.gaps.push({ a: e.a, b: null, rect: e.rect, door: null, y: [0, 3], out: false });
    for (const g of this.gaps) { g.out = this.sky.has(g.a) !== this.sky.has(g.b); if (g.out) this.outer.push(g); } for (const id of this.sky) if (id) this.courts.push([id, wide.get(id)!]);
    for (const g of this.gaps) for (const k of [g.a, g.b]) (this.at.get(k) ?? this.at.set(k, []).get(k)!).push(g);
  }
  /** For each room last looked into: the slices of the view it is seen through, or null for all of it. */ readonly through = new Map<string, [V, V][] | null>();
  /** Has this room no ceiling? */ open(id: string) { return this.sky.has(id); }
  /** Can any part of this opening be seen from the eye, past the walls? Asked anew every hand's breadth, and a little generous at its edges. */
  private clear(g: Gap, x: number, y: number, z: number): boolean {
    let c = this.known.get(g); if (c !== undefined) return c; const [gx, gz, w, d] = g.rect, thin = w < d, fx = x < gx ? gx - .06 : gx + w + .06, fz = z < gz ? gz - .06 : gz + d + .06, long = thin ? d : w, n = Math.max(4, Math.min(14, Math.ceil(long / .22))), last = [-1]; c = false;
    for (const h of [g.y[0] + .15, (g.y[0] + g.y[1]) / 2, g.y[1] - .1]) { for (let i = 0; i <= n && !c; i++) { const t = (thin ? gz : gx) + .02 + (long - .04) * i / n; c = this.horizon.point([x, y, z], thin ? fx : t, h, thin ? t : fz, last); } if (c) break; } this.known.set(g, c); return c;
  }
  /** Can one look into this court over its walls? */
  private over(id: string, rect: Rect, x: number, y: number, z: number): boolean { let c = this.known.get(id); if (c === undefined) this.known.set(id, c = this.horizon.sees([x, y, z], rect, 2.6)); return c; }
  /** Rooms in sight from an eye at (x, y, z). `shut` says whether a door blocks the view just now. */
  from(x: number, y: number, z: number, shut: (door: string) => boolean): Set<string> {
    const out = new Set<string>(), eye: V = [x, z], through = this.through; through.clear(); this.air = false; if (Math.hypot(x - this.spot[0], y - this.spot[1], z - this.spot[2]) > .12) { this.spot[0] = x; this.spot[1] = y; this.spot[2] = z; this.known.clear(); }
    const slice = (room: string, a: V | null, b: V | null) => { const had = through.get(room); if (!a || !b || had === null) through.set(room, null); else if (had) had.push([a, b]); else through.set(room, [[a, b]]); };
    /** Follows the view through one opening, if it goes through. */
    const pass = (g: Gap, room: string | null, next: string | null, l: V | null, r: V | null, deep: number, skies: number) => {
      const [gx, gz, w, d] = g.rect; if (g.door && shut(g.door)) return; if (x > gx - .35 && x < gx + w + .35 && z > gz - .35 && z < gz + d + .35) { look(next, l, r, g, deep + 1, skies); return; } // standing in it
      if (g.a === room ? (w < d ? x > gx + w : z > gz + d) : (w < d ? x < gx : z < gz)) return; // a straight look cannot pass it from behind
      let a = l, b = r, blocked = false, near = false; const faces = w < d ? [[[gx, gz], [gx, gz + d]], [[gx + w, gz], [gx + w, gz + d]]] : [[[gx, gz], [gx + w, gz]], [[gx, gz + d], [gx + w, gz + d]]]; if (w < d ? x > gx : z > gz) faces.reverse();
      for (const face of faces) {
        let p: V = [face[0][0] - eye[0], face[0][1] - eye[1]], q: V = [face[1][0] - eye[0], face[1][1] - eye[1]]; if (turn(p, q) < 0) [p, q] = [q, p]; // p to q turns the same way as l to r
        if (!a || !b) { a = p; b = q; } else { if (turn(a, q) <= 0 || turn(p, b) <= 0) { blocked = true; break; } if (turn(a, p) > 0) a = p; if (turn(b, q) < 0) b = q; } if (turn(a, b) <= 1e-9) { blocked = true; break; } near = true;
      }
      if (!blocked) look(next, a, b, g, deep + 1, skies); else if (near) { if (next) { out.add(next); slice(next, null, null); } else this.air = true; } // only the thickness of the wall shows, and that is drawn with the room beyond
    };
    const look = (room: string | null, l: V | null, r: V | null, via: Gap | null, deep: number, skies: number) => {
      if (room !== null) { out.add(room); slice(room, l, r); } if (deep > 9) return;
      if (!this.sky.has(room)) { for (const g of this.at.get(room) ?? []) if (g !== via) pass(g, room, g.a === room ? g.b : g.a, l, r, deep, skies); return; }
      this.air = true; if (skies > 2) return; // under the sky: any court whose walls one can look over, and any door or window in a clear line
      for (const [id, rect] of this.courts) if (id !== room && (!l || !r || touches(l, r, eye, rect)) && this.over(id, rect, x, y, z)) { out.add(id); slice(id, l, r); }
      for (const g of this.outer) { if (g === via) continue; const from = this.sky.has(g.a) ? g.a : g.b; if (Math.hypot(g.rect[0] + g.rect[2] / 2 - x, g.rect[1] + g.rect[3] / 2 - z) > 1.5 && !this.clear(g, x, y, z)) continue; pass(g, from, from === g.a ? g.b : g.a, l, r, deep, skies + 1); }
    };
    const here = this.built.roomAt(x, z) || null, within = here ? [] : this.gaps.filter(({ rect: [gx, gz, w, d] }) => x > gx - .03 && x < gx + w + .03 && z > gz - .03 && z < gz + d + .03);
    if (!within.length) look(here, null, null, null, 0, 0); else for (const g of within) for (const side of [g.a, g.b]) look(side, null, null, side ? g : null, 1, 0); // in the thickness of a doorway: both rooms
    return out;
  }
}

/** Does any of this ground lie between two edges of the view? */
function touches(l: V, r: V, eye: V, [x, z, w, d]: Rect): boolean {
  if (eye[0] > x && eye[0] < x + w && eye[1] > z && eye[1] < z + d) return true; const c = [[x, z], [x + w, z], [x + w, z + d], [x, z + d]].map(([p, q]): V => [p - eye[0], q - eye[1]]);
  return !(c.every(p => turn(l, p) < 0) || c.every(p => turn(p, r) < 0));
}
/** Does a round thing `r` across its half show through any of these slices of the view? */
export function shows(slices: [V, V][] | null | undefined, eye: readonly [number, number], x: number, z: number, r: number): boolean {
  if (!slices) return true; const p: V = [x - eye[0], z - eye[1]]; if (Math.hypot(...p) < r + .5) return true;
  return slices.some(([a, b]) => turn(a, p) / Math.hypot(...a) > -r && turn(p, b) / Math.hypot(...b) > -r);
}
/** Tells whether something standing in the open can be seen over and between the walls. */
export class Horizon {
  private readonly walls: { x0: number; x1: number; z0: number; z1: number; y: number }[];
  constructor(b: Built) { this.walls = b.solids.filter(s => s.y1 > 1.9 && s.y0 < .5).map(s => ({ x0: s.x, x1: s.x + s.w, z0: s.z, z1: s.z + s.d, y: s.y1 })); }
  /** Does this wall cut the line from the eye to a point? */
  private cuts(q: { x0: number; x1: number; z0: number; z1: number; y: number }, ex: number, ey: number, ez: number, dx: number, dy: number, dz: number): boolean {
    let t0 = 0, t1 = .995;
    if (Math.abs(dx) < 1e-9) { if (ex < q.x0 || ex > q.x1) return false; } else { const a = (q.x0 - ex) / dx, b = (q.x1 - ex) / dx; t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b)); }
    if (Math.abs(dz) < 1e-9) { if (ez < q.z0 || ez > q.z1) return false; } else { const a = (q.z0 - ez) / dz, b = (q.z1 - ez) / dz; t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b)); }
    return t0 < t1 && Math.max(ey + dy * t0, ey + dy * t1) < q.y;
  }
  /** Does a wall stand between the eye and this point? */
  private hidden(ex: number, ey: number, ez: number, x: number, y: number, z: number, last: number[]): boolean {
    const dx = x - ex, dz = z - ez, dy = y - ey, w = this.walls; if (last[0] >= 0 && this.cuts(w[last[0]], ex, ey, ez, dx, dy, dz)) return true;
    for (let i = 0; i < w.length; i++) if (this.cuts(w[i], ex, ey, ez, dx, dy, dz)) { last[0] = i; return true; } return false;
  }
  /** Where the eye may be a moment from now: here, and `r` metres off all round, or as far as the walls let one go. */
  around(eye: { x: number; y: number; z: number }, r: number, into: { at: { x: number; y: number; z: number }; last: number[] }[]) {
    Object.assign(into[0].at, { x: eye.x, y: eye.y, z: eye.z }); const n = into.length - 1;
    for (let k = 0; k < n; k++) {
      const a = k / n * Math.PI * 2, dx = Math.cos(a) * r, dz = Math.sin(a) * r; let t = 1;
      for (const q of this.walls) { if (q.y < eye.y) continue; const ax = (q.x0 - eye.x) / dx, bx = (q.x1 - eye.x) / dx, az = (q.z0 - eye.z) / dz, bz = (q.z1 - eye.z) / dz, t0 = Math.max(Math.min(ax, bx), Math.min(az, bz)), t1 = Math.min(Math.max(ax, bx), Math.max(az, bz)); if (t0 > 0 && t0 < t1 && t0 < t) t = t0; }
      t = Math.max(0, t - (t < 1 ? .15 / r : 0)); Object.assign(into[k + 1].at, { x: eye.x + dx * t, y: eye.y, z: eye.z + dz * t });
    }
  }
  /** Can the top of something be seen from the eye? `last` remembers the wall that hid the one before, which is likely to hide this one too. */
  point(eye: readonly number[], x: number, y: number, z: number, last: number[] = [-1]): boolean { return !this.hidden(eye[0], eye[1], eye[2], x, y, z, last); }
  /** Can anything that stands on this ground, up to `top` high, be seen from the eye? Looks at points a few steps apart, so a sliver may be missed far away and never close by. */
  sees(eye: readonly number[], [x, z, w, d]: Rect, top: number): boolean {
    const away = Math.hypot(Math.max(x - eye[0], 0, eye[0] - x - w), Math.max(z - eye[2], 0, eye[2] - z - d)); if (away < 6) return true;
    const last = [-1], nx = Math.max(2, Math.ceil(w / 2.5)), nz = Math.max(2, Math.ceil(d / 2.5)); for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) for (const y of [top, .8]) if (!this.hidden(eye[0], eye[1], eye[2], x + w * i / nx, y, z + d * j / nz, last)) return true; return false;
  }
}
