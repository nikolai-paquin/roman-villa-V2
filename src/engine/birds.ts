import type { AnimalAt } from '../render/animals.ts';
import type { Around, CreaturesDef, Group, Sound } from './creatures.ts';
import type { Vec3 } from './schema.ts';
import { Chart, Dice, Land, PI, TAU, abs, apart, atan2, clamp, cos, ease, floor, go, goer, hypot, inRect, lerp, max, min, putAt, sin, sqrt, toRect, within, wrap, type Goer, type P2, type Walker } from './ways.ts';

type Say = (what: Sound['what'], at: Vec3, loud: number, id: string) => void;
/** Birds go to sleep when it gets dark and are up before the sun. */
const dark = (h: number) => within(h, 18.7, 5.5), seedAt = (o: Around, k: number) => Math.round(o.hours * 60) * 7919 + k;
const visitor = (near: readonly Walker[]) => near.find(p => p.visitor)!;

// ---- the pond in the pasture
interface Wader extends Goer { /** How deep the water must be before it swims. */ draught: number; dull: number }
/** Five white geese that do everything in single file, and three ducks. */
export class Pond implements Group {
  readonly all: AnimalAt[]; readonly wake = 58; readonly geese: Wader[] = []; readonly ducks: Wader[] = []; private readonly d: CreaturesDef['pond']; private readonly land: Land; private readonly say: Say; private readonly chart: Chart; private readonly dice = new Dice(1); private readonly folk: Wader[];
  private task: 'graze' | 'swim' | 'rest' | 'sleep' = 'graze'; private left = 0; private file = false; private readonly crumbs: P2[] = []; private call = 0; private cross = 0; private fed: P2 | null = null;
  constructor(def: CreaturesDef, land: Land, say: Say) {
    const d = this.d = def.pond, dice = new Dice(31); this.land = land; this.say = say; this.chart = new Chart(d.rect, .4, (x, z) => land.free(x, z, .32)); for (let i = 0; i < d.geese; i++) this.geese.push({ ...goer(`goose-${i}`, 'goose', .3, 2.4, dice, { scale: .96 + .08 * dice.r() }), draught: .13, dull: 0 }); for (let i = 0; i < d.ducks; i++) this.ducks.push({ ...goer(`duck-${i}`, 'duck', .2, 2.6, dice, { coat: i % 2 ? 1 : 0 }), draught: .065, dull: 0 }); this.folk = [...this.geese, ...this.ducks]; this.all = this.folk;
  }
  away(x: number, z: number) { return toRect(this.d.rect, x, z); }
  private wet(x: number, z: number, deep: number) { const d = this.d; return hypot(x - d.x, z - d.z) < d.r && this.land.ground(x, z) < d.level - deep; }
  /** Somewhere on the water, or on the grass so far from its middle. */
  private water(q = .8): P2 { const d = this.d, a = this.dice.r() * TAU, r = d.r * .6 * q * sqrt(this.dice.r()); return [d.x + cos(a) * r, d.z + sin(a) * r / d.squeeze]; }
  private bank(from: number, to: number, a = this.dice.r() * TAU): P2 { const d = this.d, r = this.dice.of(from, to) * d.r; return this.chart.nearest(d.x + cos(a) * r, d.z + sin(a) * r / d.squeeze, (x, z) => this.land.ground(x, z) > d.level + .02); }
  private stand(g: Wader, dt: number) { const d = this.d, swims = this.wet(g.x, g.z, g.draught), f = this.land.ground(g.x, g.z), y = swims ? d.level : f; g.afloat = swims; g.y = dt ? g.y + clamp(y - g.y, -.5 * dt, .5 * dt) : y; }

  place(o: Around) {
    const dice = this.dice, h = o.hours, d = this.d; dice.reset(seedAt(o, 5)); this.crumbs.length = 0; this.file = false; this.cross = 0; this.call = 4 + dice.r() * 15; this.task = dark(h) ? 'sleep' : dice.pick(['graze', 'graze', 'swim', 'rest'] as const); this.left = 20 + dice.r() * 40; const mid = this.task === 'swim' ? this.water(.5) : this.task === 'sleep' ? d.rest : this.bank(1.35, 1.9);
    this.geese.forEach((g, i) => { g.t = dice.r() * 500; g.dull = 0; g.walked = 0; const a = i * 1.3 + dice.r(), r = i ? .8 + .35 * i : 0, p = this.task === 'swim' ? [mid[0] + cos(a) * r * .6, mid[1] + sin(a) * r * .5] as P2 : this.chart.nearest(mid[0] + cos(a) * r, mid[1] + sin(a) * r, (x, z) => this.land.ground(x, z) > d.level + .02); putAt(g, p[0], p[1], dice.r() * TAU); this.idle(g); this.stand(g, 0); });
    for (const k of this.ducks) { k.t = dice.r() * 500; k.dull = 0; k.walked = 0; const p = dark(h) ? this.bank(1.02, 1.12) : this.water(); putAt(k, p[0], p[1], dice.r() * TAU); this.dabbles(k, h); this.stand(k, 0); }
  }
  private idle(g: Wader) { const r = this.dice.r(), t = this.task; g.pace = 0; g.mind = 'idle'; g.face = null; g.look = 0; g.act = t === 'sleep' ? 'sleep' : t === 'rest' ? r < .7 ? 'rest' : r < .85 ? 'preen' : 'stand' : t === 'swim' ? r < .3 ? 'preen' : 'stand' : r < .72 ? 'graze' : r < .84 ? 'preen' : 'stand'; g.left = t === 'sleep' ? 90 : 5 + this.dice.r() * 12; }
  private heads(g: Wader, to: P2, pace: number, mind = 'go') { g.to = [to[0], to[1]]; g.pace = pace; g.mind = mind; g.act = 'stand'; g.face = null; g.think = 0; g.stuck = 0; g.left = 40; }
  private dabbles(k: Wader, h: number) { const r = this.dice.r(), swims = this.wet(k.x, k.z, k.draught); k.pace = 0; k.mind = 'idle'; k.look = 0; k.act = dark(h) ? 'sleep' : swims ? r < .58 ? 'dabble' : r < .78 ? 'preen' : 'stand' : r < .6 ? 'rest' : r < .8 ? 'preen' : 'peck'; k.left = dark(h) ? 90 : swims ? 6 + this.dice.r() * 14 : 30 + this.dice.r() * 40; }

  tick(dt: number, o: Around, near: readonly Walker[]) {
    const h = o.hours, dice = this.dice, night = dark(h), d = this.d, people = near.filter(p => toRect(d.rect, p.x, p.z) < 4), v = people.find(p => p.visitor) ?? null, lead = this.geese[0]; this.left -= dt; this.cross -= dt;
    // grain on the bank: they forget whatever they were at, and whom they were hissing at
    const corn = !night && o.grain.t > 0 && inRect(d.rect, o.grain.at[0], o.grain.at[1]) ? o.grain.at : null; if (corn && !this.fed) this.say('honk', [lead.x, lead.y + .6, lead.z], .9, lead.id); if (!corn && this.fed) { this.task = 'graze'; this.left = 30; this.file = false; for (const g of this.geese) this.idle(g); } this.fed = corn; if (corn) { this.file = false; this.left = 20; }
    // the geese agree on what to do; the old gander goes first
    if (night !== (this.task === 'sleep') || this.left < 0 && !this.file) { this.task = night ? 'sleep' : this.task === 'swim' ? 'graze' : dice.pick(['graze', 'swim', 'rest', 'swim'] as const); this.left = 35 + dice.r() * 50; this.file = true; this.crumbs.length = 0; this.heads(lead, night ? this.chart.nearest(...d.rest) : this.task === 'swim' ? this.water(.7) : this.bank(1.3, this.task === 'rest' ? 1.5 : 2.1), .52); if (!night) this.say('honk', [lead.x, lead.y + .6, lead.z], .6, lead.id); }
    if (this.file) { const c = this.crumbs, l = c[c.length - 1]; if (!l || hypot(l[0] - lead.x, l[1] - lead.z) > .22) { c.push([lead.x, lead.z]); if (c.length > 60) c.shift(); } if (lead.pace <= 0 && lead.mind === 'go') { this.file = false; for (const g of this.geese) this.idle(g); } }
    this.geese.forEach((g, i) => {
      g.left -= dt; g.dull -= dt; const e = v ? hypot(v.x - g.x, v.z - g.z) : 1e9;
      if (corn && (e > 1 || g.mind === 'corn')) this.pecks(g, i, corn);
      else if (v && g.act !== 'sleep' && this.meets(g, i, v, e)) { /* it has eyes only for him */ }
      else if (g.mind === 'flee' && g.left > 0) { /* off */ }
      else if (this.file) { if (i) { const k = this.crumbs.length - 1 - Math.round(i * .82 / .22), p = this.crumbs[max(0, k)] ?? [lead.x, lead.z], gap = hypot(p[0] - g.x, p[1] - g.z); if (k >= 0 || gap > 1) { g.to = [p[0], p[1]]; g.mind = 'file'; g.act = 'stand'; g.face = null; g.pace = clamp(.35 + gap * .55, .3, .95); } else g.pace = 0; } else if (g.mind !== 'go') this.heads(g, this.task === 'swim' ? this.water(.7) : this.bank(1.3, 2), .52); }
      else if (g.left < 0 || g.mind === 'meet' || g.mind === 'flee' || g.mind === 'file') {
        if (this.task === 'swim') { if (dice.r() < .7) this.heads(g, this.water(), .34, 'drift'); else this.idle(g); } else if (this.task === 'graze' && dice.r() < .6) { const a = g.yaw + (dice.r() - .5) * 2.4, l = .5 + dice.r() * 1.6, p: P2 = [g.x + cos(a) * l, g.z + sin(a) * l]; if (this.chart.clear(g.x, g.z, p[0], p[1]) && this.land.ground(p[0], p[1]) > d.level + .02 && hypot(p[0] - lead.x, p[1] - lead.z) < 5) { this.heads(g, p, .3, 'drift'); g.left = 8; } else this.idle(g); } else this.idle(g); }
      if (go(g, dt, this.chart, this.folk, people, .16) && (g.mind === 'go' || g.mind === 'drift')) { g.pace = 0; if (g.mind === 'drift') this.idle(g); } this.stand(g, dt);
    });
    for (const k of this.ducks) {
      k.left -= dt; const e = v ? hypot(v.x - k.x, v.z - k.z) : 1e9, swims = !!k.afloat; if (e < (swims ? 2.2 : 3.6) && k.mind !== 'flee') { const w = this.water(); this.heads(k, v ? [d.x - (v.x - d.x) / max(1, hypot(v.x - d.x, v.z - d.z)) * 2, d.z - (v.z - d.z) / max(1, hypot(v.x - d.x, v.z - d.z)) * 1.6] : w, .9, 'flee'); k.left = 6; this.say('quack', [k.x, k.y + .3, k.z], .7, k.id); }
      if (night && k.mind !== 'home' && k.act !== 'sleep') this.heads(k, this.bank(1.02, 1.12), .35, 'home');
      if (k.pace <= 0 && k.mind !== 'idle' || k.left < 0) { if (k.mind === 'idle' && !night) this.heads(k, dice.r() < .13 ? this.bank(1.02, 1.12) : this.water(), k.afloat ? .3 : .26); else this.dabbles(k, h); }
      if (go(k, dt, this.chart, this.folk, people, .16)) k.pace = 0; this.stand(k, dt);
    }
    apart(this.folk, people, dt, this.chart); if ((this.call -= dt) < 0) { const goose = dice.r() < .6, g = goose ? dice.pick(this.geese) : this.ducks.length ? dice.pick(this.ducks) : this.geese[0]; this.call = (night ? 90 : 14) * (.4 + dice.r()); if (g.act !== 'sleep') this.say(goose ? 'honk' : 'quack', [g.x, g.y + .5, g.z], .35 + .3 * dice.r(), g.id); }
  }
  /** Each has its own side of the scattered grain, and shifts a little as it eats. */
  private pecks(g: Wader, i: number, corn: P2) {
    const a = i * TAU / this.geese.length + .4, r = .62, x = corn[0] + cos(a) * r, z = corn[1] + sin(a) * r; if (g.mind !== 'corn') { this.heads(g, [x, z], .8 + .05 * i, 'corn'); return; } if (g.pace > 0 && hypot(g.to[0] - g.x, g.to[1] - g.z) > .16 && g.left > 0) return; g.pace = 0; g.act = 'graze'; g.face = atan2(corn[1] - g.z, corn[0] - g.x);
    if (g.left < 32) { const b = a + (this.dice.r() - .5) * .9; this.heads(g, [corn[0] + cos(b) * r * (.8 + .4 * this.dice.r()), corn[1] + sin(b) * r], .22, 'corn'); }
  }
  /** Necks up when someone comes; the two boldest go to meet him, hissing. */
  private meets(g: Wader, i: number, v: Walker, e: number): boolean {
    if (g.mind === 'flee' && g.left > 0) return true; const to = atan2(v.z - g.z, v.x - g.x); if (e < 1.1 || v.v > 2.6 && e < 4.5) { for (const q of this.geese) { this.heads(q, this.water(), 1.5, 'flee'); q.left = 5; } this.task = 'swim'; this.file = false; this.left = 40; this.say('honk', [g.x, g.y + .6, g.z], 1, g.id); return true; }
    if (e > 7 || g.dull > 0 || this.file && e > 3.5) { if (g.mind === 'meet') { g.mind = 'idle'; g.left = 0; } return false; }
    if (g.mind !== 'meet') { g.mind = 'meet'; g.left = 14 + this.dice.r() * 8; if (this.cross < 0) { this.cross = 3; this.say('honk', [g.x, g.y + .7, g.z], .9, g.id); } } if (g.left < 0) { g.dull = 14 + this.dice.r() * 14; g.mind = 'idle'; return false; }
    const rank = this.geese.reduce((n, q) => n + +(hypot(v.x - q.x, v.z - q.z) < e), 0), bold = rank < 2 && !g.afloat; g.look = 0; g.face = to; g.act = bold && e < 4 ? 'hiss' : 'alert'; g.pace = 0; if (bold && e < 4 && e > 1.9) { g.to = [g.x + cos(to), g.z + sin(to)]; g.pace = .38; g.think = min(g.think, .1); } if (g.act === 'hiss' && this.cross < 0) { this.cross = 1.6 + this.dice.r() * 2; this.say('hiss', [g.x, g.y + .5, g.z], .7, g.id); } void i; return true;
  }
}

// ---- through the air
/** A way through the air: a soft line through some points, measured along its length. */
interface Path { p: Vec3[]; s: number[]; long: number }
const path = (p: Vec3[]): Path => { const s = [0]; for (let i = 1; i < p.length; i++) s.push(s[i - 1] + max(.02, hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1], p[i][2] - p[i - 1][2]))); return { p, s, long: s[s.length - 1] }; };
const spot: Vec3 = [0, 0, 0], away: Vec3 = [0, 0, 0];
/** The place at `u` metres along, into `spot`, and the way it leads there, into `away`. */
function along({ p, s, long }: Path, u: number) {
  u = clamp(u, 0, long); let i = 0; while (i < p.length - 2 && u > s[i + 1]) i++; const l = s[i + 1] - s[i], t = (u - s[i]) / l, a = max(0, i - 1), b = min(p.length - 1, i + 2), t2 = t * t, t3 = t2 * t;
  for (let k = 0; k < 3; k++) { const m0 = (p[i + 1][k] - p[a][k]) / (s[i + 1] - s[a]) * l, m1 = (p[b][k] - p[i][k]) / (s[b] - s[i]) * l, p0 = p[i][k], p1 = p[i + 1][k]; spot[k] = (2 * t3 - 3 * t2 + 1) * p0 + (t3 - 2 * t2 + t) * m0 + (3 * t2 - 2 * t3) * p1 + (t3 - t2) * m1; away[k] = ((6 * t2 - 6 * t) * (p0 - p1) + (3 * t2 - 4 * t + 1) * m0 + (3 * t2 - 2 * t) * m1) / l; }
}
interface Perch { x: number; y: number; z: number; yaw: number; /** The way out into the open air. */ out: P2; /** At home here at night. */ home: boolean; tower: number }
interface Flier extends Goer { way3: Path | null; flown: number; wait: number; fast: number; end: { yaw: number; perch: number }; perch: number; seed: number }

// ---- the doves of the terrace
/** White and grey doves on the six towers of the terrace wall and the ridge of the roof. They come down to the gravel in parties, and go up all at once when someone walks among them. */
export class Doves implements Group {
  readonly all: AnimalAt[]; readonly wake = 80; readonly doves: Flier[] = []; readonly perches: Perch[] = []; private readonly d: CreaturesDef['doves']; private readonly land: Land; private readonly say: Say; private readonly chart: Chart; private readonly dice = new Dice(1); private party = 0; private round = 0; private hop = 0; private clap = 0;
  constructor(def: CreaturesDef, land: Land, say: Say) {
    const d = this.d = def.doves, t = d.towers, dice = new Dice(53); this.land = land; this.say = say; this.chart = new Chart(d.floor, .4, (x, z) => !def.peafowl.beds.some(r => inRect(r, x, z)) && land.free(x, z, .22, .05, .6) && land.ground(x, z) > -.05);
    t.z.forEach((z, tower) => { for (let k = 0; k < 4; k++) { const c = [0, 1, 0, -1][k], s = [1, 0, -1, 0][k], put = (a: number, o: number, y: number, yaw: number, home: boolean) => this.perches.push({ x: t.x + s * o + c * a, y, z: z + c * o - s * a, yaw, out: [s, c], home, tower }), face = atan2(c, s); for (const y of t.ledges) { for (const a of [-.45, 0, .45]) put(a, t.half - .01, y + .012, face, true); for (const a of [-.62, -.22, .22, .62]) put(a, t.half + .06, y, face + (a * 7 % 1 > 0 ? 1 : -1) * PI / 2, false); } for (const a of [-.3, .25]) put(a, .5, t.eaves + (.97 - .5) * .52 + .055, face + a * 4, false); } });
    for (let z = d.ridge.z[0]; z < d.ridge.z[1]; z += .42) this.perches.push({ x: d.ridge.x, y: d.ridge.y, z, yaw: dice.r() < .5 ? 0 : PI, out: [1, 0], home: false, tower: -1 });
    for (let i = 0; i < d.n; i++) this.doves.push({ ...goer(`dove-${i}`, 'dove', .15, 5, dice), way3: null, flown: 0, wait: 0, fast: 0, end: { yaw: 0, perch: -1 }, perch: -1, seed: dice.r() }); this.all = this.doves;
  }
  away(x: number, z: number) { return toRect(this.d.floor, x, z); }
  /** Room to sit: nobody there or on the way there. */
  private room(q: Perch, me: Flier) { return this.doves.every(o => { if (o === me) return true; const p = o.way3 ? o.end.perch >= 0 ? this.perches[o.end.perch] : null : o; return !p || hypot(p.x - q.x, p.z - q.z) > .3 || abs(p.y - q.y) > .25; }); }
  private seat(me: Flier, good: (q: Perch) => boolean): number { const n = this.perches.length; for (let k = 0; k < 60; k++) { const i = floor(this.dice.r() * n), q = this.perches[i]; if (good(q) && this.room(q, me)) return i; } for (let i = 0; i < n; i++) if (this.perches[i].home && this.room(this.perches[i], me)) return i; return 0; }
  private sits(b: Flier, i: number, night: boolean) { const q = this.perches[i]; b.perch = i; b.way3 = null; b.x = q.x; b.y = q.y; b.z = q.z; b.yaw = q.yaw; b.pitch = b.bank = 0; b.speed = b.pace = 0; b.mind = 'sit'; this.rests(b, night); }
  private rests(b: Flier, night: boolean) { const r = this.dice.r(); b.look = 0; b.act = night ? 'sleep' : r < .3 ? 'coo' : r < .5 ? 'preen' : r < .72 ? 'rest' : 'stand'; b.left = night ? 200 : b.act === 'coo' ? 6 + this.dice.r() * 9 : 7 + this.dice.r() * 22; }
  private down(b: Flier, at: P2) { b.perch = -1; b.way3 = null; putAt(b, at[0], at[1], b.yaw); b.y = this.land.ground(at[0], at[1]); b.pitch = b.bank = 0; b.mind = 'floor'; b.act = 'peck'; b.left = 2 + this.dice.r() * 5; }

  place(o: Around) {
    const dice = this.dice, h = o.hours, night = dark(h), d = this.d; dice.reset(seedAt(o, 11)); this.party = 15 + dice.r() * 50; this.round = 90 + dice.r() * 150; this.hop = 3; this.clap = 0; for (const b of this.doves) { b.way3 = null; b.perch = -1; b.x = -99; b.z = -99; b.walked = 0; b.speed = 0; b.end = { yaw: 0, perch: -1 }; }
    const some = night || !within(h, 6.3, 17.6) ? 0 : dice.r() < .7 ? 4 + floor(dice.r() * 6) : 0, mid = this.floor(); this.doves.forEach((b, i) => { b.t = dice.r() * 500; if (i < some) { const p = this.about(mid, 1.6, b); b.yaw = dice.r() * TAU; this.down(b, p); b.left = dice.r() * 6; b.stuck = 0; b.face = null; } else this.sits(b, this.seat(b, q => night ? q.home : i % 5 ? q.tower >= 0 : true), night); if (some && i < some) b.wait = 20 + dice.r() * 60; });
  }
  /** A clear place on the gravel. */
  private floor(): P2 { const [x, z, w, k] = this.d.floor; for (let i = 0; i < 40; i++) { const p: P2 = [x + w * (.2 + .75 * this.dice.r()), z + k * (.08 + .84 * this.dice.r())]; if (this.chart.free(p[0], p[1]) && this.chart.free(p[0] + 1, p[1]) && this.chart.free(p[0] - 1, p[1]) && this.chart.free(p[0], p[1] + 1) && this.chart.free(p[0], p[1] - 1)) return p; } return this.chart.nearest(x + w / 2, z + k / 2); }
  private about(mid: P2, r: number, me: Flier): P2 { const a = this.dice.r() * TAU, l = r * sqrt(this.dice.r()); return this.chart.nearest(mid[0] + cos(a) * l, mid[1] + sin(a) * l, (x, z) => this.chart.clear(mid[0], mid[1], x, z) && this.doves.every(b => b === me || b.perch >= 0 && !b.way3 || hypot((b.way3 ? b.way3.p[b.way3.p.length - 1][0] : b.x) - x, (b.way3 ? b.way3.p[b.way3.p.length - 1][2] : b.z) - z) > .34)); }
  /** Off it goes: to a perch, or to a place on the ground, with so many rounds over the garden first. */
  private flies(b: Flier, to: number | P2, rounds: number, wait: number) {
    const w = this.d.wheel, dice = this.dice, q = typeof to === 'number' ? this.perches[to] : null, e: Vec3 = q ? [q.x, q.y, q.z] : [(to as P2)[0], this.land.ground(...(to as P2)), (to as P2)[1]], s: Vec3 = [b.x, b.y, b.z], dx = e[0] - s[0], dz = e[2] - s[2], d = hypot(dx, dz) || 1, was = b.perch >= 0 ? this.perches[b.perch] : null, off: P2 = was ? was.out : rounds ? [cos(b.yaw), sin(b.yaw)] : [dx / d, dz / d], inn: P2 = q ? q.out : [-dx / d, -dz / d], p: Vec3[] = [s];
    p.push([s[0] + off[0] * .7, s[1] + .55 + (was ? -.1 : .3), s[2] + off[1] * .7]);
    if (rounds) { const cx = w.x + (dice.r() - .5) * 4, cz = w.z + (dice.r() - .5) * 5, r = w.r * (.86 + .26 * dice.r()), y = w.y * (.85 + .35 * dice.r()), side = this.turning, a0 = atan2(s[2] - cz, s[0] - cx) + side * .55, a1 = atan2(e[2] - cz, e[0] - cx) - side * .35, sweep = (side * (a1 - a0) % TAU + TAU) % TAU + (rounds - 1) * TAU + (((side * (a1 - a0) % TAU + TAU) % TAU) < 2 ? TAU : 0), n = Math.ceil(sweep / .75); for (let i = 0; i <= n; i++) { const a = a0 + side * sweep * i / n, up = ease(min(1, (i + 1) / 3)) * ease(min(1, (n - i + 1.5) / 3)); p.push([cx + cos(a) * r, lerp(s[1] + 2, y, up) + sin(a * 2 + b.seed * 6) * .7, cz + sin(a) * r]); } }
    else if (d > 3) p.push([(s[0] + e[0]) / 2 + off[0], max(s[1], e[1]) + .7 + d * .09, (s[2] + e[2]) / 2 + off[1]]); else if (abs(e[1] - s[1]) < .6) p.push([(s[0] + e[0]) / 2 + (off[0] + inn[0]) * .45, max(s[1], e[1]) + .55, (s[2] + e[2]) / 2 + (off[1] + inn[1]) * .45]);
    if (d > 3 || rounds) p.push([e[0] + inn[0] * 1.5, e[1] + .75, e[2] + inn[1] * 1.5]); p.push([e[0] + inn[0] * .38, e[1] + .16, e[2] + inn[1] * .38], e); b.way3 = path(p); b.flown = 0; b.wait = wait; b.fast = rounds ? 8.6 : clamp(3 + d * .25, 3.5, 7.5); b.end = { yaw: q ? q.yaw : atan2(dz, dx), perch: q ? to as number : -1 }; b.mind = 'air'; b.look = 0; if (rounds) b.end.yaw = q ? q.yaw : dice.r() * TAU;
  }
  private turning = 1;
  private wing(b: Flier, dt: number, night: boolean) {
    b.t += dt; if (b.wait > 0) { if ((b.wait -= dt) > 0) { b.act = b.act === 'sleep' ? 'sleep' : 'alert'; return; } b.perch = -1; if (this.clap < 7) { this.clap++; this.say('clatter', [b.x, b.y, b.z], .5 + .4 * this.dice.r(), b.id); } }
    const w = b.way3!, rest = w.long - b.flown; b.speed = min(b.fast, 2.2 + 3.2 * sqrt(b.flown), 1.1 + 2.1 * rest); b.flown += b.speed * dt; along(w, b.flown); const flat = hypot(away[0], away[2]), yaw = flat > .12 ? atan2(away[2], away[0]) : b.yaw, turn = wrap(yaw - b.yaw), end = clamp(1 - rest / 1.1, 0, 1), steep = atan2(away[1], max(flat, .2)); b.x = spot[0]; b.y = spot[1]; b.z = spot[2];
    const rate = clamp(turn / max(dt, 1e-3), -5, 5); b.yaw = wrap(b.yaw + clamp(end > .3 ? wrap(b.end.yaw - b.yaw) * min(1, dt * 7) : turn, -9 * dt, 9 * dt)); b.bank = (b.bank ?? 0) + (clamp(Math.atan(b.speed * rate / 9.8), -.95, .95) * (1 - end) - (b.bank ?? 0)) * min(1, dt * 5); b.pitch = (b.pitch ?? 0) + (clamp(steep * .6, -.5, .7) * (1 - end) + end * .25 - (b.pitch ?? 0)) * min(1, dt * 8);
    b.act = rest < 1.3 ? 'land' : b.flown > 7 && rest > 3 && (away[1] < -.16 || sin(b.flown * .22 + b.seed * TAU) > .72) ? 'glide' : 'fly'; if (rest <= .02) { if (b.end.perch >= 0) { this.sits(b, b.end.perch, night); if (!night) { b.act = 'stand'; b.left = 2 + this.dice.r() * 4; } } else { b.yaw = b.end.yaw; this.down(b, [spot[0], spot[2]]); b.wait = this.dice.of(35, 90); } }
  }
  tick(dt: number, o: Around, near: readonly Walker[]) {
    const h = o.hours, night = dark(h), dice = this.dice, d = this.d, v = visitor(near), people = near.filter(p => inRect(d.floor, p.x, p.z, 3)); this.clap = max(0, this.clap - dt * 4); this.party -= dt; this.round -= dt; this.hop -= dt;
    // someone among them: all who are down go up together
    let scare: Flier | null = null; for (const b of this.doves) { if (b.way3) continue; for (const p of people) { const e = hypot(p.x - b.x, p.z - b.z), low = b.y - p.y; if (b.perch < 0 ? e < (p.visitor ? 4 : 2) || p.v > 3 && e < 7 : low < 2.6 && e < (night ? .7 : 1.4)) { scare = b; break; } } if (scare) break; }
    if (scare) { const many = scare.perch < 0; this.turning = dice.r() < .5 ? -1 : 1; const rounds = 1 + +(dice.r() < .45); for (const b of this.doves) { if (b.way3 && b.wait <= 0) continue; const e = hypot(b.x - scare.x, b.z - scare.z); if (b === scare || many && (b.perch < 0 && e < 12 || b.perch >= 0 && e < 9 && dice.r() < .35)) this.flies(b, this.seat(b, q => b === scare || dice.r() < .8 ? true : q.tower < 0), many ? rounds : 0, b === scare ? .001 : .05 + e * .035 + dice.r() * .22); } this.party = 30 + dice.r() * 60; }
    const quiet = !night && within(h, 6.2, 17.8), fed = o.grain.t > 0 && inRect(d.floor, o.grain.at[0], o.grain.at[1]);
    if (quiet && (this.party < 0 || fed && this.party > 3 && this.party < 1e3)) { this.party = fed ? 1e3 + 40 : 80 + dice.r() * 90; const mid = fed ? this.chart.nearest(...o.grain.at) : this.floor(); if (fed || !people.some(p => hypot(p.x - mid[0], p.z - mid[1]) < 7)) { let n = fed ? 14 : 4 + floor(dice.r() * 7), wait = 0; for (const b of this.doves) if (n && !b.way3 && b.perch >= 0) { this.flies(b, this.about(mid, fed ? 1.2 : 1.8, b), 0, wait += .1 + dice.r() * .7); n--; } } } if (!fed && this.party > 1e3) this.party = 60;
    if (quiet && this.round < 0) { this.round = 200 + dice.r() * 260; this.turning = dice.r() < .5 ? -1 : 1; const r = 1 + floor(dice.r() * 2); for (const b of this.doves) if (!b.way3 && dice.r() < .8) this.flies(b, this.seat(b, () => true), r, dice.r() * .9); }
    if (this.hop < 0) { this.hop = 5 + dice.r() * 9; const b = dice.pick(this.doves); if (!b.way3 && b.perch >= 0 && !night) { const n = this.perches[b.perch].tower; this.flies(b, this.seat(b, q => dice.r() < .8 ? q.tower === n : true), 0, .001); } }
    if (h > 18.35 && h < 18.8 || night) for (const b of this.doves) if (!b.way3 && (b.perch < 0 || !this.perches[b.perch].home) && dice.r() < dt * .25) this.flies(b, this.seat(b, q => q.home), 0, .001);
    for (const b of this.doves) {
      if (b.way3) { this.wing(b, dt, night); continue; } b.left -= dt; const e = hypot(v.x - b.x, v.z - b.z);
      if (b.perch >= 0) { b.t += dt; b.look = e < 6 && !night ? clamp(wrap(atan2(v.z - b.z, v.x - b.x) - b.yaw), -1, 1) * .7 : 0; if (b.act === 'coo' && dice.r() < dt * .16) this.say('coo', [b.x, b.y + .15, b.z], .4 + .4 * dice.r(), b.id); if (b.left < 0 || night !== (b.act === 'sleep')) this.rests(b, night); continue; }
      b.wait -= dt; if (b.wait < 0 && b.mind === 'floor' && !fed) { this.flies(b, this.seat(b, () => true), 0, .001); continue; }
      if (go(b, dt, this.chart, this.doves.filter(q => !q.way3 && q.perch < 0), people, .08) && (b.pace > 0 || b.left < 0)) { const coos = dice.r(); if (b.pace > 0 || dice.r() < .35) { b.pace = 0; b.act = coos < .14 ? 'coo' : coos < .25 ? 'stand' : 'peck'; b.left = 1.5 + dice.r() * 5; if (b.act === 'coo') this.say('coo', [b.x, b.y + .15, b.z], .5, b.id); } else { const a = b.yaw + (dice.r() - .5) * 2.6, l = .3 + dice.r() * 1.1, x = b.x + cos(a) * l, z = b.z + sin(a) * l; if (this.chart.clear(b.x, b.z, x, z)) { b.to = [x, z]; b.pace = .24 + .1 * dice.r(); b.act = 'peck'; b.think = 0; b.left = 6; } else b.left = .5; } } if (b.pace > 0 && b.left < -1) b.pace = 0; b.y = this.land.ground(b.x, b.z);
    }
  }
}

// ---- the peafowl of the terrace
interface Pea extends Goer { train: number; roost: number; jump: { from: Vec3; to: Vec3; t: number } | null; up: boolean }
/** A peacock and his hens: they stroll along the walks, and spend the night on the parapet. */
export class Peafowl implements Group {
  readonly all: AnimalAt[]; readonly wake = 62; readonly birds: Pea[] = []; private readonly d: CreaturesDef['peafowl']; private readonly land: Land; private readonly say: Say; private readonly chart: Chart; private readonly dice = new Dice(1); private cry = 0;
  constructor(def: CreaturesDef, land: Land, say: Say) { const d = this.d = def.peafowl, dice = new Dice(71); this.land = land; this.say = say; this.chart = new Chart(d.walks, .4, (x, z) => !d.beds.some(r => inRect(r, x, z)) && land.free(x, z, .42)); for (let i = 0; i <= d.hens; i++) this.birds.push({ ...goer(i ? `peahen-${i}` : 'peacock', 'peacock', i ? .32 : .45, i ? 2.2 : 1.5, dice, { coat: i ? 1 : 0, scale: i ? .85 : 1 }), train: i ? .45 : 1.25, roost: i, jump: null, up: false }); this.all = this.birds; }
  away(x: number, z: number) { return toRect(this.d.walks, x, z); }
  private foot(r: { x: number; z: number }): P2 { return this.chart.nearest(r.x - 1.45, r.z); }
  private stand(b: Pea) { if (!b.up && !b.jump) b.y = this.land.ground(b.x, b.z); const x = b.x - cos(b.yaw) * b.train, z = b.z - sin(b.yaw) * b.train; b.behind = clamp(this.land.top(x, z, b.y + .12) - b.y, -1.2, .12); }
  private idle(b: Pea) { const r = this.dice.r(); b.pace = 0; b.mind = 'idle'; b.face = null; b.look = 0; b.act = r < .55 ? 'peck' : r < .75 ? 'stand' : r < .9 ? 'preen' : 'rest'; b.left = b.act === 'rest' ? 30 + 50 * this.dice.r() : 5 + 14 * this.dice.r(); }
  private strolls(b: Pea) { const [x, z, w, k] = this.d.walks, cock = this.birds[0]; for (let i = 0; i < 12; i++) { const a = this.dice.r() * TAU, l = 2 + this.dice.r() * 9, from = b === cock || cock.up ? b : cock, p: P2 = [clamp(from.x + cos(a) * l * (from === b ? 1 : .5), x, x + w), clamp(from.z + sin(a) * l * (from === b ? 1 : .5), z, z + k)]; if (this.chart.free(p[0], p[1]) && this.chart.next(b.x, b.z, p[0], p[1])) { b.to = p; b.pace = .42 + .16 * this.dice.r(); b.mind = 'go'; b.act = 'stand'; b.think = 0; b.left = 60; b.face = null; return; } } this.idle(b); }
  place(o: Around) {
    const dice = this.dice, h = o.hours, d = this.d, night = within(h, 18.35, 5.9); dice.reset(seedAt(o, 17)); this.cry = 10 + dice.r() * 60; let mid: P2 | null = null;
    for (const b of this.birds) { b.t = dice.r() * 500; b.walked = 0; b.jump = null; b.up = night; const r = d.roost[b.roost % d.roost.length]; if (night) { putAt(b, r.x, r.z, b.roost % 2 ? PI / 2 : -PI / 2); b.y = r.y; b.mind = 'roost'; b.act = 'sleep'; b.left = 1e6; } else { const c = mid ?? this.foot(dice.pick(d.roost)), a = dice.r() * TAU, p = this.chart.nearest(c[0] + (mid ? cos(a) * 3 : -dice.r() * 12), c[1] + (mid ? sin(a) * 3 : 0), (x, z) => !!this.chart.next(c[0], c[1], x, z)); mid ??= p; putAt(b, p[0], p[1], dice.r() * TAU); this.idle(b); } this.stand(b); }
  }
  private leaps(b: Pea, to: Vec3) { b.jump = { from: [b.x, b.y, b.z], to, t: 0 }; b.pace = 0; b.act = 'stand'; this.say('clatter', [b.x, b.y + .4, b.z], .6, b.id); }
  tick(dt: number, o: Around, near: readonly Walker[]) {
    const h = o.hours, d = this.d, dice = this.dice, night = within(h, 18.15, 5.9), people = near.filter(p => inRect(d.walks, p.x, p.z, 4)); if ((this.cry -= dt) < 0) { const c = this.birds[0]; this.cry = (within(h, 5.4, 8) || within(h, 17, 18.6) ? 35 : 150) * (.5 + dice.r()); if (c.act !== 'sleep') this.say('cry', [c.x, c.y + .8, c.z], 1, c.id); }
    for (const b of this.birds) {
      b.left -= dt; const j = b.jump, r = d.roost[b.roost % d.roost.length];
      if (j) { j.t += dt / .62; const t = min(1, j.t), up = j.to[1] > j.from[1]; b.t += dt; b.yaw = wrap(b.yaw + clamp(wrap(atan2(j.to[2] - j.from[2], j.to[0] - j.from[0]) - b.yaw), -6 * dt, 6 * dt)); b.x = lerp(j.from[0], j.to[0], t); b.z = lerp(j.from[2], j.to[2], t); b.y = lerp(j.from[1], j.to[1], up ? 1 - (1 - t) ** 2 : t * t) + sin(PI * t) * .22; b.pitch = sin(PI * t) * (up ? .4 : -.1); b.speed = 0; if (t >= 1) { b.jump = null; b.up = up; b.pitch = 0; b.way = b.yaw; b.to = [b.x, b.z]; b.y = j.to[1]; if (up) { b.mind = 'roost'; b.act = 'stand'; b.left = 3; } else this.idle(b); } this.stand(b); continue; }
      if (b.up) { b.t += dt; const e = wrap((b.roost % 2 ? PI / 2 : -PI / 2) - b.yaw); if (abs(e) > .03) b.yaw = wrap(b.yaw + clamp(e, -1.1 * dt, 1.1 * dt)); if (night) { if (b.left < 0) { b.act = 'sleep'; b.left = 1e6; } } else if (b.act === 'sleep') { b.act = 'preen'; b.left = 4 + dice.r() * 25; } else if (b.left < 0) { const f = this.foot(b); this.leaps(b, [f[0], this.land.ground(f[0], f[1]), f[1]]); } this.stand(b); continue; }
      let who: Walker | null = null, e = 1e9; for (const p of people) { const q = hypot(p.x - b.x, p.z - b.z) + (p.visitor ? 0 : .8); if (q < e) { e = q; who = p; } }
      if (who && (e < 2.1 || who.v > 2.6 && e < 5) && (b.mind !== 'flee' || b.left < .3)) { const a = atan2(b.z - who.z, b.x - who.x); let best: P2 = [b.x, b.z], far = -1e9; for (let k = -3; k <= 3; k++) { const q: P2 = [b.x + cos(a + k * .45) * 3.4, b.z + sin(a + k * .45) * 3.4], s = this.chart.nearest(q[0], q[1]), v = hypot(s[0] - who.x, s[1] - who.z) - abs(k) * .3 - (this.chart.clear(b.x, b.z, s[0], s[1]) ? 0 : 2); if (v > far) { far = v; best = s; } } b.to = best; b.pace = who.v > 2.6 ? 2.1 : .95; b.mind = 'flee'; b.act = 'stand'; b.left = 1.4; b.think = 0; b.face = null; }
      else if (b.mind === 'flee' && b.left > 0) { /* off */ }
      else if (night) { const f = this.foot(r); if (hypot(f[0] - b.x, f[1] - b.z) < .4) { this.leaps(b, [r.x, r.y, r.z]); } else if (b.mind !== 'home' || b.pace <= 0) { b.to = f; b.pace = .7; b.mind = 'home'; b.act = 'stand'; b.think = 0; b.face = null; } }
      else { if (who && e < 6 && b.act !== 'rest') b.look = clamp(wrap(atan2(who.z - b.z, who.x - b.x) - b.yaw), -1, 1); if (b.left < 0 || b.mind === 'flee' || b.mind === 'go' && b.pace <= 0) { if (b.mind === 'idle' && dice.r() < .6) this.strolls(b); else this.idle(b); } }
      if (go(b, dt, this.chart, this.birds, people, .2)) b.pace = 0; this.stand(b);
    }
    apart(this.birds.filter(b => !b.up && !b.jump), people, dt, this.chart);
  }
}

// ---- Varro's aviary
interface Paddler extends Goer { a: number; r: number; ta: number; tr: number }
interface Song extends AnimalAt { cage: number; perch: number; left: number; from: Vec3; to: Vec3; f: number; long: number; turn0: number; turn1: number; next: number; voice: string }
interface Rail { /** In the pavilion: angle, height, distance from the middle. In a gallery: x, y, z. */ p: Vec3; cage: number; ground: boolean; bough: boolean; face: number; row: number; taken: Song | null }
/** Songbirds and doves behind the nets of the two galleries and in the ring of the pavilion, and ducks on the water round the table. */
export class Aviary implements Group {
  readonly all: AnimalAt[]; readonly wake = 27; readonly ducks: Paddler[] = []; readonly songs: Song[] = []; readonly rails: Rail[] = []; private readonly d: CreaturesDef['aviary']; private readonly say: Say; private readonly dice = new Dice(1); private readonly cages: Rail[][] = []; private call = 0;
  constructor(def: CreaturesDef, _land: Land, say: Say) {
    const d = this.d = def.aviary, dice = new Dice(91); this.say = say; const add = (p: Vec3, cage: number, face: number, row: number, ground = false, bough = false) => this.rails.push({ p, cage, ground, bough, face, row, taken: null });
    // the racks stand in every other bay of the galleries: seven bars, rising towards the wall
    d.galleries.forEach((g, c) => { const s = Math.sign(g.wall - g.net), bay = (g.x[1] - g.x[0]) / 8, at = (x: number) => c ? g.x[0] + g.x[1] - x : x; for (let b = 0; b < 8; b++) { const a = g.x[0] + b * bay; if (b % 2 === 0) for (let i = 0; i < 7; i++) { const t = .12 + .86 * i / 6; for (let x = a + .26; x < a + 2.4; x += .3) add([at(x), .105 + 2 * t, g.net + s * (1 + 1.28 * t)], c, -s * PI / 2, i); } for (let x = a + .3; x < a + bay - .2; x += .32) add([at(x), .03, g.net + s * (.46 + .15 * (x * 7 % 1))], c, -s * PI / 2, -1, true); } });
    const { r, y, rows, bays } = d.ring; for (let b = 0; b < bays; b++) for (let i = 0; i < rows; i++) { const t = i / (rows - 1), R = lerp(r[0], r[1], t); for (let k = 0; k < 8; k++) add([(b + .5 + (k + .5) / 8) * PI / 6, lerp(y[0], y[1], t) + .014, R], 2, PI, i); }
    for (let k = 0; k < 40; k++) add([lerp(.42, TAU - .42, k / 39), .035, 4.35 + .3 * (k * .37 % 1)], 2, PI, -1, true); d.boughs.forEach((l, c) => { for (const [x, y, z, run] of l) if (c < 2) add([x, y, z], c, run + PI / 2, 4, false, true); else { const a = (atan2(z - d.z, x - d.x) + TAU) % TAU; add([a, y, hypot(x - d.x, z - d.z)], c, run + PI / 2 - a, 4, false, true); } }); for (const c of [0, 1, 2]) this.cages.push(this.rails.filter(q => q.cage === c));
    for (let i = 0; i < d.songbirds; i++) { const coat = [0, 2, 1, 2, 0, 1, 2][i % 7], kind = ['thrush', 'blackbird', 'finch'][coat]; this.songs.push({ id: `${kind}-${i}`, kind: 'thrush', x: 0, y: 0, z: 0, yaw: 0, pitch: 0, walked: 0, speed: 0, act: 'stand', t: dice.r() * 500, look: 0, coat, scale: [1, 1.12, .7][coat] * (.95 + .1 * dice.r()), cage: i % 10 < 4 ? 0 : i % 10 < 7 ? 1 : 2, perch: 0, left: 0, from: [0, 0, 0], to: [0, 0, 0], f: -1, long: 0, turn0: 0, turn1: 0, next: 0, voice: kind }); }
    // white, pied and grey ones among them: they are what one sees first from outside the net
    for (let i = 0; i < d.doves; i++) this.songs.push({ id: `cagedove-${i}`, kind: 'dove', x: 0, y: 0, z: 0, yaw: 0, pitch: 0, walked: 0, speed: 0, act: 'stand', t: dice.r() * 500, look: 0, tint: [1.2, .95, 1.2, .62][i % 4], scale: .9 + .08 * dice.r(), cage: i % 10 < 4 ? 0 : i % 10 < 8 ? 1 : 2, perch: 0, left: 0, from: [0, 0, 0], to: [0, 0, 0], f: -1, long: 0, turn0: 0, turn1: 0, next: 0, voice: 'dove' });
    for (let i = 0; i < d.ducks; i++) this.ducks.push({ ...goer(`ringduck-${i}`, 'duck', .2, 2.4, dice, { coat: i % 2, scale: .95 }), a: 0, r: 0, ta: 0, tr: 0 }); this.all = [...this.ducks, ...this.songs];
  }
  away(x: number, z: number) { return toRect(this.d.rect, x, z); }
  private real(p: Vec3, cage: number, to: Vec3) { if (cage < 2) { to[0] = p[0]; to[1] = p[1]; to[2] = p[2]; } else { to[0] = this.d.x + cos(p[0]) * p[2]; to[1] = p[1]; to[2] = this.d.z + sin(p[0]) * p[2]; } return to; }
  private apartFrom(a: Rail, b: Rail) { return a.cage < 2 ? hypot(a.p[0] - b.p[0], a.p[1] - b.p[1], a.p[2] - b.p[2]) : hypot((a.p[0] - b.p[0]) * 4.6, a.p[1] - b.p[1], a.p[2] - b.p[2]); }
  private sits(b: Song, i: number) { const q = this.cages[b.cage][i]; if (b.f < 0) for (const c of this.cages[b.cage]) if (c.taken === b) c.taken = null; q.taken = b; b.perch = i; b.f = -1; const v = this.real(q.p, b.cage, spot); b.x = v[0]; b.y = v[1]; b.z = v[2]; b.yaw = b.turn1; b.pitch = 0; b.speed = 0; }
  /** How far apart two of them sit: a dove takes more room. */
  private span(a: Song, b: Song, more = 0) { return .2 + more + (+(a.kind === 'dove') + +(b.kind === 'dove')) * .07; }
  private facing(q: Rail) { const flip = this.dice.r() < .72 ? 0 : PI, a = q.face + flip + (this.dice.r() - .5) * .7; return wrap(q.cage < 2 ? a : a + q.p[0]); }
  private does(b: Song, h: number) { const q = this.cages[b.cage][b.perch], r = this.dice.r(), loud = within(h, 5.4, 8) ? .26 : within(h, 16.4, 18.4) ? .18 : .08; b.look = (this.dice.r() - .5) * 1.4; if (dark(h)) { b.act = 'sleep'; b.left = 60 + 200 * this.dice.r(); return; } b.act = q.ground ? r < .8 ? 'peck' : 'stand' : r < loud ? b.kind === 'dove' ? 'coo' : 'sing' : r < loud + .2 ? 'preen' : r < loud + .26 ? 'alert' : 'stand'; b.left = b.act === 'sing' || b.act === 'coo' ? 7 + 12 * this.dice.r() : b.act === 'preen' ? 5 + 9 * this.dice.r() : q.ground ? 2 + 5 * this.dice.r() : (within(h, 5.4, 8.5) ? 1.2 : 2) + 7 * this.dice.r() ** 2; b.next = .3 + this.dice.r(); }
  place(o: Around) {
    const dice = this.dice, h = o.hours, night = dark(h); dice.reset(seedAt(o, 23)); this.call = 5; for (const q of this.rails) q.taken = null;
    for (const b of this.songs) { b.t = dice.r() * 500; b.walked = 0; b.f = -1; const l = this.cages[b.cage]; let i = 0; for (let k = 0; k < 80; k++) { i = floor(dice.r() * l.length); const q = l[i]; if (!q.bough && dice.r() < .55 || q.taken || q.row > 5 && b.kind === 'dove' || q.ground && (night || dice.r() < (b.kind === 'dove' ? .3 : .8)) || night && q.row < 3 || l.some(c => c.taken && this.apartFrom(c, q) < this.span(b, c.taken, .04))) continue; break; } b.turn1 = this.facing(l[i]); this.sits(b, i); this.does(b, h); b.left *= dice.r(); }
    const w = this.d.water; this.ducks.forEach((k, i) => { k.t = dice.r() * 500; k.a = k.ta = (i * 2 + .5) * PI / 6 + (night ? 0 : dice.r()); k.r = k.tr = night ? w.shelter : lerp(w.in, w.out, dice.r() ** 1.7); k.walked = 0; k.yaw = night ? wrap(k.a + PI) : dice.r() * TAU; k.speed = 0; k.mind = 'idle'; k.act = night ? 'sleep' : 'dabble'; k.left = night ? 60 : dice.r() * 12; this.floats(k); });
  }
  private floats(k: Paddler) { const d = this.d, w = d.water; k.x = d.x + cos(k.a) * k.r; k.z = d.z + sin(k.a) * k.r; k.afloat = k.r < w.out + .2; k.y = lerp(w.level, w.floor, clamp((k.r - w.out - .1) / .2, 0, 1)); }
  private paddle(k: Paddler, dt: number, h: number) {
    const w = this.d.water, night = dark(h), dice = this.dice; k.t += dt; k.left -= dt;
    if (k.mind === 'idle') { k.speed = max(0, k.speed - dt * .4); const inside = k.r > w.out + .2; if (inside) { const e = wrap(k.a + PI - k.yaw); k.yaw = wrap(k.yaw + clamp(e * 2, -1.2, 1.2) * dt); } if (night && !inside || !night && k.left < 0) { k.mind = 'go'; k.act = 'stand'; k.left = 40; const home = night || !inside && dice.r() < .16; if (home) { let best = k.a; for (let n = 0; n < 12; n++) { const a = (n + .5) * PI / 6, e = wrap(a - k.a); if (abs(e) < abs(best - k.a) + (best === k.a ? 9 : 0) && this.ducks.every(q => q === k || q.r < w.out + .2 && q.tr < w.out + .2 || abs(wrap(q.ta - a)) > .3)) best = k.a + e; } k.ta = best; k.tr = w.shelter; } else { k.ta = k.a + (dice.r() < .5 ? -1 : 1) * (.4 + 1.7 * dice.r()); k.tr = lerp(w.in, w.out, dice.r() ** 1.7); } } if (k.mind === 'idle') { if (k.left < 0) k.left = 60; return; } }
    // along the ring first, and into a shelter only straight in front of it
    const da = k.ta - k.a, deep = k.r > w.out + .02, enter = k.tr > w.out && abs(da) < .06, leave = deep && k.tr <= w.out, R = k.tr > w.out && !enter ? w.out : k.tr, vr = clamp((R - k.r) * 1.4, -.22, .22), blocked = this.ducks.some(q => q !== k && q.r < w.out + .1 && abs(q.r - k.r) < .3 && (d => d * Math.sign(da) > 0 && abs(d) * k.r < .5)(wrap(q.a - k.a))), va = leave || enter && deep ? 0 : clamp(da * k.r * 1.5, -.3, .3) * (blocked ? .15 : 1); if (blocked && dice.r() < dt) k.ta = k.a - Math.sign(da) * .8;
    const dir = atan2(va * cos(k.a) + vr * sin(k.a), -va * sin(k.a) + vr * cos(k.a)), v = hypot(va, vr); if (v > .02) k.yaw = wrap(k.yaw + clamp(wrap(dir - k.yaw) * 3, -k.nimble, k.nimble) * dt); const on = max(.15, cos(wrap(dir - k.yaw))), s = v * on * dt; k.a += va * on * dt / max(.5, k.r); k.r = clamp(k.r + vr * on * dt, w.in, w.shelter); k.speed = v * on; k.walked += s;
    if (abs(k.ta - k.a) * k.r < .05 && abs(k.tr - k.r) < .05 || k.left < 0) { k.mind = 'idle'; const inside = k.r > w.out + .2, r = dice.r(); k.act = night ? 'sleep' : inside ? r < .8 ? 'rest' : 'preen' : r < .55 ? 'dabble' : r < .75 ? 'preen' : 'stand'; k.left = night ? 60 : inside ? 40 + 60 * dice.r() : 5 + 13 * dice.r(); }
  }
  tick(dt: number, o: Around, near: readonly Walker[]) {
    const h = o.hours, dice = this.dice, night = dark(h), v = visitor(near), fed = o.grain.t > 0 && inRect(this.d.rect, o.grain.at[0], o.grain.at[1], 1.5); for (const k of this.ducks) { this.paddle(k, dt, h); this.floats(k); } if ((this.call -= dt) < 0) { this.call = 12 + dice.r() * 25; const k = dice.pick(this.ducks); if (k && !night) this.say('quack', [k.x, k.y + .2, k.z], .3 + .3 * dice.r(), k.id); }
    for (const b of this.songs) {
      b.t += dt; b.left -= dt; const l = this.cages[b.cage];
      if (b.f >= 0) { b.f = min(1, b.f + dt / b.long); const t = b.f, e = t * t * (3 - 2 * t) * .5 + t * .5, far = b.speed; for (let k = 0; k < 3; k++) spot[k] = lerp(b.from[k], b.to[k], e); spot[1] = min(2.95, spot[1] + sin(PI * e) * min(.3, .05 + .1 * far * b.long)); this.real(spot, b.cage, away); const dx = away[0] - b.x, dz = away[2] - b.z; if (hypot(dx, dz) > 1e-4 && t < .7) b.yaw = wrap(b.yaw + clamp(wrap(atan2(dz, dx) - b.yaw), -16 * dt, 16 * dt)); else b.yaw = wrap(b.yaw + clamp(wrap(b.turn1 - b.yaw), -16 * dt, 16 * dt)); b.x = away[0]; b.y = away[1]; b.z = away[2]; b.act = b.long < .24 ? 'stand' : t > .72 ? 'land' : 'fly'; if (t >= 1) { this.sits(b, b.perch); this.does(b, h); } continue; }
      if ((b.act === 'sing' || b.act === 'coo') && (b.next -= dt) < 0) { const dove = b.act === 'coo'; b.next = (dove ? 4.5 : 2.6) + dice.r() * 3.4; this.say(dove ? 'coo' : 'song', [b.x, b.y + .1, b.z], (dove ? .3 : .45) + .45 * dice.r(), b.id); }
      const e = v ? hypot(v.x - b.x, v.z - b.z) : 9, shy = !night && e < 1.25 + (v.v > 2.6 ? 1.2 : 0); if (night) { if (b.act !== 'sleep') this.does(b, h); if (b.left < 0) b.left = 100; if (!l[b.perch].ground) continue; } else if (b.act === 'sleep') { this.does(b, h); continue; } if (b.left > 0 && !shy) continue; if (!shy && dice.r() < .3) { this.does(b, h); continue; }
      // to another perch: mostly the next one, now and then right across
      const here = l[b.perch], wide = shy || dice.r() < .28 ? 4 : 1.1; let best = -1, luck = -1e9; for (let k = 0; k < 26; k++) { const i = floor(dice.r() * l.length), q = l[i], d = this.apartFrom(here, q); if (q.taken || d > wide || d < .15 || q.row > 5 && b.kind === 'dove') continue; let s = dice.r() + (q.bough ? .3 : 0) - (q.ground ? fed ? -1.5 : night ? 9 : b.kind === 'dove' ? .25 : .55 : 0) - d * .1; if (shy) { this.real(q.p, b.cage, spot); s += min(3, hypot(spot[0] - v.x, spot[2] - v.z)) * 1.5; } if (s > luck && !l.some(c => c.taken && c.taken !== b && this.apartFrom(c, q) < this.span(b, c.taken))) { luck = s; best = i; } }
      if (best < 0) { b.left = .3 + dice.r(); continue; } const q = l[best], d = this.apartFrom(here, q); here.taken = null; q.taken = b; b.perch = best; for (let k = 0; k < 3; k++) { b.from[k] = here.p[k]; b.to[k] = q.p[k]; } b.f = 0; b.long = d < .34 ? .2 : .2 + d / 3; b.speed = d / b.long; b.turn1 = this.facing(q); if (d > 1.5 && dice.r() < .3) this.say('clatter', [b.x, b.y, b.z], .12, b.id);
    }
  }
}

// ---- what is only a speck: a pure function of the clock
/** Seconds of ordinary play for an hour of the clock. */
const SECONDS = 300, TWIST = (i: number, k: number) => { let h = Math.imul(i + 1, 374761393) + Math.imul(k + 7, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
/** The middle of the cloud of starlings. */
function cloud(d: CreaturesDef['starlings'], t: number, to: Vec3) { const [x, z, w, k] = d.over; to[0] = x + w * (.5 + .34 * sin(t * .19) + .14 * sin(t * .083 + 1)); to[1] = 21 + 5.5 * sin(t * .13 + 2) + 2.5 * sin(t * .31); to[2] = z + k * (.5 + .33 * sin(t * .151 + .7) + .15 * cos(t * .067)); return to; }
const at0: Vec3 = [0, 0, 0], at1: Vec3 = [0, 0, 0], mid: Vec3 = [0, 0, 0];
function starling(d: CreaturesDef['starlings'], h: number, i: number, to: Vec3): boolean {
  const [from, till] = d.hours, late = till - .1 + .1 * TWIST(i, 5); if (h < from || h > late) return false; const t = h * SECONDS, a = TWIST(i, 1) * TAU, u = TWIST(i, 2) * 2 - 1, r = Math.cbrt(TWIST(i, 3)), q = sqrt(1 - u * u), lag = (r * u * .9 + TWIST(i, 4) * .35), s = t - lag; cloud(d, s, mid);
  const turn = s * .33 + sin(s * .21) * 1.4, wide = 9 + 4 * sin(s * .37), long = 13 + 5 * sin(s * .23 + 1), high = 5 + 2.4 * sin(s * .41 + 2), bx = r * q * cos(a + s * .15) * long, by = r * u * high, bz = r * q * sin(a + s * .15) * wide, c = cos(turn), n = sin(turn); to[0] = mid[0] + bx * c - bz * n + sin(t * 1.7 + a) * .5; to[1] = mid[1] + by + sin(bx * .25 + t * .9) * 1.6 + sin(t * 2.1 + i) * .35; to[2] = mid[2] + bx * n + bz * c + cos(t * 1.4 + a) * .5;
  const come = ease((h - from) / .06); if (come < 1) { to[0] = lerp(mid[0] + 160 + bx * 2, to[0], come); to[1] = lerp(55 + by, to[1], come); to[2] = lerp(mid[2] - 130 + bz * 2, to[2], come); } const down = ease((h - late + .028) / .028); if (down > 0) { const tree = d.roost[floor(TWIST(i, 6) * d.roost.length)]; to[0] = lerp(to[0], tree[0] + cos(a) * 1.6 * r, down); to[1] = lerp(to[1], 4.5 + 3 * TWIST(i, 7), down); to[2] = lerp(to[2], tree[1] + sin(a) * 1.6 * r, down); } return true;
}
/** Two crows, and swallows on their way south. */
function crow(d: CreaturesDef['far'], h: number, i: number, to: Vec3): boolean { if (!within(h, 7.2 + i * .3, 17.1 - i * .2)) return false; const [x, z, w, k] = d.over, t = h * SECONDS, s = i < 2 ? .07 : .16, a = t * s * (i % 2 ? -1 : 1) + i * 2.1; to[0] = x + w * (.5 + .4 * cos(a) + .1 * sin(a * 2.3 + i)); to[1] = d.y + (i < 2 ? 0 : -7) + 4 * sin(t * .09 + i * 2) + (i < 2 ? 0 : 3 * sin(t * .7 + i)); to[2] = z + k * (.5 + .4 * sin(a * (i < 2 ? 1 : 1.3)) + .1 * cos(a * 1.7)); return true; }
/** How busy the hives are, 0..1. */
export const busy = (h: number) => ease((h - 7) / 2.2) * ease((17.4 - h) / 1.6);
function bee(d: CreaturesDef['bees'], h: number, i: number, to: Vec3): boolean {
  if (TWIST(i, 1) > busy(h)) return false; const t = h * SECONDS, a = TWIST(i, 2) * TAU, home = i % 5 < 4 || !d.roses.length; if (!home) { const [x, z] = d.roses[floor(TWIST(i, 3) * d.roses.length)], s = t * (.5 + .3 * TWIST(i, 4)) + a, f = floor(s / 3), k = ease((s / 3 - f) * 2.2), p = (n: number, c: number) => TWIST(i * 97 + n, c) - .5; to[0] = x + lerp(p(f, 11), p(f + 1, 11), k) * 1.3 + .03 * sin(t * 9 + a); to[1] = .62 + lerp(p(f, 12), p(f + 1, 12), k) * .4 + .02 * sin(t * 13 + a); to[2] = z + lerp(p(f, 13), p(f + 1, 13), k) * 1.3 + .03 * cos(t * 8 + a); return true; }
  // out of the hive in a line, about in front of it, and home again
  const v = d.hives, x = lerp(v.x[0], v.x[1], (floor(TWIST(i, 5) * 4) + .5) / 4), y = TWIST(i, 6) < .5 ? v.y[0] : v.y[1], T = 9 + 10 * TWIST(i, 7), p = (t / T + TWIST(i, 8)) % 1, out = .25 + 5.5 * (p < .5 ? ease(p * 2) : ease(2 - p * 2)) ** 1.6, w = .07 + out * .16; to[0] = x + sin(a) * out * .5 + w * (sin(t * 2.3 + a * 3) + .5 * sin(t * 5.1 + a)); to[1] = y + .08 + out * .3 + w * .8 * sin(t * 2.9 + a * 5) + .02 * sin(t * 11 + a); to[2] = v.z - out - w * cos(t * 2.1 + a * 2) * .6; return out < 5.4;
}
/** Numbers for one speck: x, y, z, span, yaw, wing beat (in turns), pitch, kind (0 starling, 1 crow, 2 swallow, 3 bee). */
export const SPECK = 8, SPECKS = 820;
/** Writes everything in the air that is too small for a body, as seen from `eye`, and says how many there are. */
export function specks(def: CreaturesDef, h: number, eye: Vec3, out: Float32Array): number {
  let n = 0; const put = (f: (h: number, to: Vec3) => boolean, span: number, rate: number, kind: number, i: number) => { if (n >= out.length / SPECK || !f(h, at0)) return; const dt = .12 / SECONDS; if (!f(h + dt, at1)) { if (!f(h - dt, at1)) return; for (let k = 0; k < 3; k++) at1[k] = 2 * at0[k] - at1[k]; } const dx = at1[0] - at0[0], dy = at1[1] - at0[1], dz = at1[2] - at0[2], o = n++ * SPECK; out[o] = at0[0]; out[o + 1] = at0[1]; out[o + 2] = at0[2]; out[o + 3] = span; out[o + 4] = atan2(dz, dx); out[o + 5] = (h * SECONDS * rate + TWIST(i, 9)) % 1; out[o + 6] = clamp(atan2(dy, hypot(dx, dz)), -.9, .9); out[o + 7] = kind; };
  const s = def.starlings, c = def.far, b = def.bees; if (h >= s.hours[0] && h <= s.hours[1]) for (let i = 0; i < s.n; i++) put((q, to) => starling(s, q, i, to), .42, 9 + TWIST(i, 8) * 2, 0, i); for (let i = 0; i < c.n; i++) put((q, to) => crow(c, q, i, to), i < 2 ? .92 : .32, i < 2 ? 3.1 : 6, i < 2 ? 1 : 2, i);
  const near = min(hypot(eye[0] - b.hives.x[0], eye[2] - b.hives.z), ...b.roses.map(r => hypot(eye[0] - r[0], eye[2] - r[1]))) < 16; if (near && busy(h) > 0) for (let i = 0; i < b.n; i++) put((q, to) => bee(b, q, i, to), .021, 0, 3, i); return n;
}
/** The hum of the hives and the rush of wings at dusk, or null when there is none. */
export const hum = (def: CreaturesDef, h: number): Sound | null => { const b = def.bees.hives, l = busy(h); return l > .02 ? { what: 'hum', at: [(b.x[0] + b.x[1]) / 2, (b.y[0] + b.y[1]) / 2, b.z], loud: l, id: 'hives', steady: true } : null; };
export const rush = (def: CreaturesDef, h: number): Sound | null => { const d = def.starlings; if (h < d.hours[0] || h > d.hours[1]) return null; const at: Vec3 = [0, 0, 0]; cloud(d, h * SECONDS, at); return { what: 'rush', at, loud: ease((h - d.hours[0]) / .05) * ease((d.hours[1] - h) / .08), id: 'starlings', steady: true }; };
