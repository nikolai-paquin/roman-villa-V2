import type { AnimalAt } from '../render/animals.ts';
import type { Around, CreaturesDef, Group, Sound } from './creatures.ts';
import type { Vec3 } from './schema.ts';
import { sunAt } from './sun.ts';
import { Chart, Dice, Land, TAU, apart, atan2, clamp, cos, floor, go, goer, hypot, max, min, putAt, sin, sqrt, toRect, within, wrap, type Goer, type P2, type Walker } from './ways.ts';

interface Ewe extends Goer { /** Its place in the loose circle, as angle and distance (0..1). */ a: number; q: number; slot: P2; /** Bold ones let people nearer. */ bold: number; /** Seconds until it looks up at someone again. */ dull: number; wait: number; drank: boolean }
type Mode = 'fold' | 'graze' | 'drink' | 'shade' | 'home';
type Say = (what: Sound['what'], at: Vec3, loud: number, id: string) => void;
const GOLD = 2.39996;

/** The shepherd's flock and his dog. The flock keeps loosely about wherever he stands in the pasture, drinks at the pond towards noon, lies in the shade, and goes home in the evening. The dog has an eye on strangers. */
export class Fold implements Group {
  readonly all: AnimalAt[]; readonly wake = 62; gate = 0; readonly ewes: Ewe[] = []; readonly dog: Goer; readonly chart: Chart; private mode: Mode = 'fold'; private readonly dice = new Dice(1); private readonly d: CreaturesDef['flock']; private readonly pond: CreaturesDef['pond']; private readonly land: Land; private readonly say: Say;
  /** Where the flock keeps to now, and where its middle is. */ readonly anchor: P2 = [0, 0]; readonly middle: P2 = [0, 0]; private readonly beds: P2[] = []; private readonly spots: { x: number; z: number; before: P2 }[] = [];
  /** How well the dog knows the visitor, 0..1. */ private known = 0; private lost = 0; private barks = 0; private bark = 0; private post: P2 = [0, 0]; private guard = 0; private call = 0;

  constructor(def: CreaturesDef, land: Land, say: Say) {
    const d = this.d = def.flock, p = this.pond = def.pond; this.land = land; this.say = say; const dry = p.level + .02, near = (x: number, z: number) => hypot(x - p.x, z - p.z) < p.r * 1.3;
    this.chart = new Chart(d.pasture, .5, (x, z) => land.free(x, z, .45) && !(near(x, z) && land.ground(x, z) < dry)); const [x, z, w, h] = d.fold, dice = new Dice(77);
    for (let i = 0; i < d.sheep + d.goats; i++) { const goat = i >= d.sheep; this.ewes.push({ ...goer(`${goat ? 'goat' : 'sheep'}-${i}`, goat ? 'goat' : 'sheep', .4, goat ? 2.2 : 1.7, dice), a: i * GOLD, q: sqrt((i + .6) / (d.sheep + d.goats)), slot: [0, 0], bold: dice.r(), dull: 0, wait: 0, drank: false }); }
    for (const id of d.graze) { const q = land.world.spots.find(s => s.id === id); if (q) this.spots.push({ x: q.at[0], z: q.at[2], before: this.chart.nearest(q.at[0] + cos(q.yaw) * 6.8, q.at[2] + sin(q.yaw) * 6.8) }); }
    // places to lie inside the hurdles: apart from each other, and off the way in
    for (let n = 0, room = 1.75; this.beds.length < this.ewes.length; n++) { if (n % 400 === 399) room *= .93; const q: P2 = [x + .85 + dice.r() * (w - 1.7), z + .75 + dice.r() * (h - 1.5)]; if (q[0] > x + w - 2.4 && Math.abs(q[1] - d.gate.at[1]) < 1.5 && room > 1.2) continue; if (this.beds.every(b => hypot(b[0] - q[0], b[1] - q[1]) > room)) this.beds.push(q); }
    this.dog = goer('dog', 'dog', .4, 3.4, dice, { scale: 1.06 }); this.all = [...this.ewes, this.dog];
  }
  away(x: number, z: number) { return toRect(this.d.pasture, x, z); }

  private modeAt(h: number): Mode { const d = this.d; if (!within(h, d.gate.open, d.gate.shut)) return 'fold'; if (h >= d.home) return 'home'; if (h >= d.drink[0] && h < d.drink[1]) return 'drink'; if (h >= d.shade.hours[0] && h < d.shade.hours[1]) return 'shade'; return 'graze'; }
  /** Out of the sun: where the crown of the pine throws its shadow just now. */
  private shade(h: number): P2 { const { tree, crown } = this.d.shade, s = sunAt(this.land.world.sky, h).dir, l = hypot(s[0], s[2]), far = clamp(crown * l / max(.2, s[1]), 2, 14); return [tree[0] - s[0] / l * far, tree[1] - s[2] / l * far]; }
  /** Where the flock should keep to: beside the shepherd when he is out with it, else where he last was. */
  private lead(o: Around, h: number, jump: boolean): P2 {
    const d = this.d, he = o.people.find(p => p.def.id === d.shepherd); if (this.mode === 'shade') return this.shade(h); if (this.mode === 'drink') { const p = this.pond, a = atan2(d.fold[1] + d.fold[3] / 2 - p.z, d.fold[0] - p.x); return [p.x + cos(a) * (p.r + 3.5), p.z + sin(a) * (p.r / p.squeeze + 3)]; }
    if (he) for (const g of this.spots) if (hypot(he.pos[0] - g.x, he.pos[2] - g.z) < 2.5) return g.before;
    return jump ? this.spots[floor(h * 1.7) % this.spots.length].before : [this.anchor[0], this.anchor[1]];
  }
  /** Its own place near the anchor, on dry open ground and not on top of another's. */
  private place1(e: Ewe, wide: number) { const [ax, az] = this.anchor, r = .8 + wide * e.q, a = e.a + (this.dice.r() - .5) * .5; e.slot = this.chart.nearest(ax + cos(a) * r, az + sin(a) * r, (x, z) => this.outside(x, z) && this.ewes.every(q => q === e || hypot(q.slot[0] - x, q.slot[1] - z) > 1.15)); }
  private outside(x: number, z: number) { const [a, b, w, d] = this.d.fold; return x < a - .6 || x > a + w + .6 || z < b - .6 || z > b + d + .6; }
  private inside(x: number, z: number) { const [a, b, w, d] = this.d.fold; return x > a && x < a + w - .1 && z > b && z < b + d; }
  /** A place on the shore from which its mouth reaches the water, and which way to face there. */
  private shore(e: Ewe, i: number): [number, number, number] { const p = this.pond, a = atan2(this.anchor[1] - p.z, this.anchor[0] - p.x) + (i - (this.ewes.length - 1) / 2) * .205, c = cos(a), s = sin(a) / p.squeeze; let r = p.r * .5; while (r < p.r * 1.4 && this.land.ground(p.x + c * r, p.z + s * r) < p.level + .005) r += .06; const l = hypot(c, s), k = r + .52 * (e.kind === 'goat' ? 1.02 : 1) / l; return [p.x + c * k, p.z + s * k, atan2(-s, -c)]; }

  place(o: Around) {
    const h = o.hours, dice = this.dice, d = this.d; dice.reset(round1(h) * 7919 + 13); const m = this.mode = this.modeAt(h), late = m === 'home' && h > d.home + .2, early = m === 'graze' && h < d.gate.open + .12, pen = m === 'fold' || late || early; this.gate = m === 'fold' || early ? 0 : 1;
    if (m === 'home') this.mode = 'graze'; const at = this.lead(o, h, true); this.mode = early ? 'fold' : m === 'home' && !late ? 'graze' : m; this.anchor[0] = at[0]; this.anchor[1] = at[1]; for (const e of this.ewes) e.slot = [1e6, 1e6];
    this.ewes.forEach((e, i) => {
      e.t = dice.r() * 500; e.dull = 0; e.drank = false; e.wait = dice.r() * 3; e.walked = 0;
      if (pen) { const b = this.beds[i]; putAt(e, b[0], b[1], dice.r() * TAU); e.slot = b; this.settle(e, h, m === 'fold'); }
      else if (m === 'drink') { const s = this.shore(e, i); this.place1(e, 5); if (h < d.drink[0] + (d.drink[1] - d.drink[0]) * .5 && dice.r() < .6) { putAt(e, s[0], s[1], s[2]); this.drinks(e, s[2]); } else { putAt(e, ...e.slot, dice.r() * TAU); e.drank = h > d.drink[0] + (d.drink[1] - d.drink[0]) * .5; this.graze(e); } }
      else { this.place1(e, m === 'shade' ? 3.6 : 6); putAt(e, ...e.slot, dice.r() * TAU); if (m === 'shade') this.lies(e); else this.graze(e); }
      this.stand(e);
    });
    this.centre(); this.known = 0; this.lost = 0; this.barks = 0; this.guard = 0; this.call = 5 + dice.r() * 20; const g = this.dog; g.t = dice.r() * 500; g.walked = 0; this.posting(); if (within(h, 18.9, 5.4)) putAt(g, ...this.bed(), 2.6); else putAt(g, ...this.post, dice.r() * TAU); this.keeps(g, h); this.stand(g);
  }
  private bed(): P2 { return this.chart.nearest(...this.d.dog); }
  private centre() { let x = 0, z = 0; for (const e of this.ewes) { x += e.x; z += e.z; } this.middle[0] = x / this.ewes.length; this.middle[1] = z / this.ewes.length; }
  /** Where the dog lies: a little out from the flock, now on one side and now on another. */
  private posting() { const a = this.dice.r() * TAU, home = this.mode === 'fold' || this.mode === 'home', near = home ? this.d.gate.before : this.anchor, r = home ? 1.5 : 7; this.post = this.chart.nearest(near[0] + cos(a) * r, near[1] + sin(a) * r, (x, z) => this.outside(x, z)); this.guard = 60 + this.dice.r() * 90; }
  /** Feet on the ground, body along the slope. */
  private stand(g: Goer) { const k = .3, c = cos(g.yaw) * k, s = sin(g.yaw) * k, f = this.land.ground(g.x + c, g.z + s), b = this.land.ground(g.x - c, g.z - s); g.y = (f + b) / 2; g.pitch = Math.atan2(f - b, 2 * k); }

  // ---- what a sheep does next
  private graze(e: Ewe) { const r = this.dice.r(), goat = e.kind === 'goat'; e.pace = 0; if (r < (goat ? .5 : .66)) { e.mind = 'graze'; e.act = 'graze'; e.left = 8 + this.dice.r() * 16; } else if (r < (goat ? .95 : .93)) { e.mind = 'look'; e.act = 'stand'; e.look = (this.dice.r() - .5) * 1.6; e.left = 3 + this.dice.r() * (goat ? 9 : 4); } else { e.mind = 'lie'; e.act = 'lie'; e.left = 40 + this.dice.r() * 60; } }
  private lies(e: Ewe) { const r = this.dice.r(); e.pace = 0; e.look = (this.dice.r() - .5) * 1.2; if (r < (e.kind === 'goat' ? .55 : .84)) { e.mind = 'lie'; e.act = r < .12 ? 'sleep' : 'lie'; e.left = 70 + this.dice.r() * 160; } else { e.mind = 'look'; e.act = 'stand'; e.left = 10 + this.dice.r() * 25; } }
  private settle(e: Ewe, h: number, closed: boolean) { const deep = within(h, 18.7, 5.5), r = this.dice.r(); e.pace = 0; e.look = (this.dice.r() - .5) * 1.2; if (closed && r < (deep ? .92 : .45)) { e.mind = 'lie'; e.act = deep && r < .6 ? 'sleep' : 'lie'; e.left = 90 + this.dice.r() * 200; } else { e.mind = 'look'; e.act = 'stand'; e.left = 6 + this.dice.r() * 18; } }
  private drinks(e: Ewe, yaw: number) { e.mind = 'drink'; e.act = 'drink'; e.pace = 0; e.face = yaw; e.look = 0; e.left = 9 + this.dice.r() * 9; }
  private walkTo(e: Goer, to: P2, pace: number, mind = 'go') { e.to = [to[0], to[1]]; e.pace = pace; e.mind = mind; e.act = 'stand'; e.look = 0; e.face = null; e.think = 0; e.stuck = 0; e.left = 90; }

  tick(dt: number, o: Around, near: readonly Walker[]) {
    const h = o.hours, d = this.d, dice = this.dice, m = this.modeAt(h), people = near.filter(p => toRect(d.pasture, p.x, p.z) < 6), v = people.find(p => p.visitor) ?? null;
    if (m !== this.mode && !(m === 'fold' && this.mode === 'home' && !this.ewes.every(e => this.inside(e.x, e.z)))) {
      this.mode = m; if (m !== 'fold' && m !== 'home') { const at = this.lead(o, h, false); this.anchor[0] = at[0]; this.anchor[1] = at[1]; }
      const first = m === 'graze' && this.ewes.every(e => this.inside(e.x, e.z)), order = this.ewes.slice().sort((a, b) => hypot(a.x - d.gate.at[0], a.z - d.gate.at[1]) - hypot(b.x - d.gate.at[0], b.z - d.gate.at[1])); for (const e of this.ewes) e.slot = [1e6, 1e6];
      order.forEach((e, i) => { e.wait = first || m === 'home' ? 1 + i * 1.3 + dice.r() : dice.r() * 12; e.drank = false; if (m === 'fold' || m === 'home') e.slot = this.beds[this.ewes.indexOf(e)]; else this.place1(e, m === 'shade' ? 3.6 : m === 'drink' ? 5 : 6); }); this.posting();
    }
    this.gate = clamp(this.gate + (this.mode === 'fold' ? -dt : dt) / 2.5, 0, 1);
    if (this.mode === 'graze' || this.mode === 'shade') { const at = this.lead(o, h, false); if (hypot(at[0] - this.anchor[0], at[1] - this.anchor[1]) > (this.mode === 'shade' ? 3 : 2)) { this.anchor[0] = at[0]; this.anchor[1] = at[1]; for (const e of this.ewes) { this.place1(e, this.mode === 'shade' ? 3.6 : 6); e.wait = dice.r() * 25; } } }
    this.centre(); const boxes = this.carts(o); for (let i = 0; i < this.ewes.length; i++) { const e = this.ewes[i]; e.left -= dt; e.dull -= dt; e.wait -= dt; if (!this.fright(e, v, people)) this.next(e, i, h); if (go(e, dt, this.chart, this.ewes, people, e.mind === 'drinkgo' ? .12 : .3) && (e.mind === 'go' || e.mind === 'drinkgo' || e.mind === 'nibble')) { e.pace = 0; if (e.mind === 'nibble') { e.mind = 'graze'; e.left = 5 + dice.r() * 12; } } }
    this.minds(this.dog, dt, h, v); go(this.dog, dt, this.chart, this.ewes, people, .3); apart(this.all as Goer[], people, dt, this.chart); for (const e of this.all as Goer[]) { for (const b of boxes) if (hypot(e.x - b[0], e.z - b[1]) < b[2] && this.chart.free(e.x, e.z + dt)) e.z += dt; this.stand(e); }
    if ((this.call -= dt) < 0) { const deep = within(h, 19, 5.3), e = dice.pick(this.ewes); this.call = (deep ? 60 : this.mode === 'home' || this.mode === 'fold' ? 7 : 16) * (.4 + 1.2 * dice.r()); if (e.act !== 'sleep') this.say('bleat', [e.x, e.y + .6, e.z], .5 + .4 * dice.r(), e.id); }
  }
  private carts(o: Around): [number, number, number][] { return o.cart ? o.cart.boxes(o.yoked).filter(b => toRect(this.d.pasture, b.x, b.z) < 3).map(b => [b.x, b.z, max(b.hw, b.hd) + .6]) : []; }

  /** Someone too near, or running: off it goes, and the others close up. */
  private fright(e: Ewe, v: Walker | null, people: readonly Walker[]): boolean {
    if (e.mind === 'flee') { if (e.left > 0) return true; e.mind = ''; e.left = 0; }
    let who: Walker | null = null, d = 1e9; for (const p of people) { const q = hypot(p.x - e.x, p.z - e.z) + (p.visitor ? 0 : 1.1); if (q < d) { d = q; who = p; } } if (!who) return false; const wild = who.v > 2.6, asleep = e.act === 'sleep' || e.act === 'lie';
    if (d < (wild ? 5.5 : asleep ? 1.1 : 1.35 + .7 * (1 - e.bold))) { this.runs(e, who, wild); if (wild) { this.say('bleat', [e.x, e.y + .6, e.z], .9, e.id); for (const q of this.ewes) if (q !== e && q.mind !== 'flee' && hypot(q.x - e.x, q.z - e.z) < 7) this.runs(q, who, true); } return true; }
    if (v && who === v && d < 9 && e.dull < 0 && (e.mind === 'graze' || e.mind === 'look' || e.mind === 'lie')) { e.dull = 9 + 22 * this.dice.r(); if (e.mind !== 'lie') { e.mind = 'watch'; e.act = 'stand'; e.pace = 0; e.left = 2.5 + 3.5 * this.dice.r(); } }
    if (v && d < 11 && (e.mind === 'watch' || e.mind === 'lie' && e.dull > 6)) { const a = wrap(atan2(v.z - e.z, v.x - e.x) - e.yaw); e.look = clamp(a, -1, 1); if (e.mind === 'watch' && Math.abs(a) > 1.1) e.face = atan2(v.z - e.z, v.x - e.x); }
    return false;
  }
  private runs(e: Ewe, who: Walker, wild: boolean) {
    const a = atan2(e.z - who.z, e.x - who.x), far = wild ? 5 : 2.2, [mx, mz] = this.middle, pull = wild ? .45 : .15; let x = e.x + cos(a) * far, z = e.z + sin(a) * far; x += (mx + cos(a) * far - x) * pull; z += (mz + sin(a) * far - z) * pull; const pen = this.inside(e.x, e.z) && this.mode === 'fold';
    if (pen) { const [fx, fz, fw, fd] = this.d.fold; x = clamp(x, fx + .8, fx + fw - 1); z = clamp(z, fz + .8, fz + fd - .8); } const to = this.chart.nearest(x, z, pen ? () => true : (X, Z) => this.outside(X, Z) || this.inside(e.x, e.z)); this.walkTo(e, to, wild ? 2.1 + .5 * this.dice.r() : 1, 'flee'); e.left = wild ? 2 + this.dice.r() : 1.2; e.dull = 0;
  }
  private next(e: Ewe, i: number, h: number) {
    const m = this.mode, dice = this.dice, off = hypot(e.slot[0] - e.x, e.slot[1] - e.z), homeward = m === 'home' || m === 'fold';
    if (e.mind === 'go' && e.pace > 0 && e.left > 0) { if (homeward && h > this.d.gate.shut - .35) e.pace = max(e.pace, 1.7); return; }
    if (homeward) { if (e.wait > 0 && m === 'home') { if (e.left <= 0) this.graze(e); return; } if (off > .8) this.walkTo(e, e.slot, .85 + .25 * e.bold); else if (e.mind === 'go' || e.left <= 0) { e.face = null; this.settle(e, h, m === 'fold'); } return; }
    if (m === 'drink' && !e.drank && e.wait <= 0) {
      if (e.mind === 'drink') { if (e.left > 0) return; e.drank = true; this.walkTo(e, e.slot, .7); return; } const s = this.shore(e, i); if (e.mind !== 'drinkgo') { this.walkTo(e, this.chart.nearest(s[0], s[1]), .8, 'drinkgo'); return; }
      if (e.left < 0) { e.drank = true; this.walkTo(e, e.slot, .7); return; } if (e.pace > 0) return; e.face = s[2]; if (Math.abs(wrap(s[2] - e.yaw)) < .25) this.drinks(e, s[2]); return;
    }
    if (off > (m === 'shade' ? 1.6 : 4) && e.wait <= 0 && e.mind !== 'go') { this.walkTo(e, e.slot, off > 16 ? 1.5 + .4 * dice.r() : .65 + .3 * dice.r()); return; }
    if (e.mind !== 'go' && e.left > 0) return; e.face = null; if (m === 'shade') { this.lies(e); return; }
    // a few bites, a step or two, a few bites
    if (e.mind === 'graze' && dice.r() < .62) { const a = e.yaw + (dice.r() - .5) * 1.5, l = .5 + dice.r() * 1.3, x = e.x + cos(a) * l, z = e.z + sin(a) * l; if (this.chart.clear(e.x, e.z, x, z) && this.outside(x, z) && this.ewes.every(q => q === e || hypot(q.x - x, q.z - z) > .95)) { this.walkTo(e, [x, z], .26, 'nibble'); e.act = 'graze'; e.left = 9; return; } }
    if (dice.r() < .06) this.place1(e, 6); this.graze(e);
  }

  // ---- the dog
  /** Lying at its post, or asleep by the lean-to. */
  private keeps(g: Goer, h: number) { const deep = within(h, 18.9, 5.4), r = this.dice.r(); g.pace = 0; g.mind = 'lie'; g.wag = 0; g.face = null; g.look = (this.dice.r() - .5) * 1.4; g.act = deep ? (r < .85 ? 'sleep' : 'lie') : r < .62 ? 'lie' : r < .7 ? 'sleep' : 'stand'; g.left = deep ? 60 + 120 * this.dice.r() : g.act === 'stand' ? 5 + 8 * this.dice.r() : 25 + 50 * this.dice.r(); }
  private barking(g: Goer, dt: number) { if (this.barks > 0 && (this.bark -= dt) < 0) { this.barks--; this.bark = .32 + .5 * this.dice.r() ** 2; this.say('bark', [g.x, g.y + .6, g.z], .9, g.id); } }
  private minds(g: Goer, dt: number, h: number, v: Walker | null) {
    g.left -= dt; this.guard -= dt; this.barking(g, dt); const deep = within(h, 18.9, 5.4), dice = this.dice, dv = v ? hypot(v.x - g.x, v.z - g.z) : 1e9, df = v ? hypot(v.x - this.middle[0], v.z - this.middle[1]) : 1e9, strange = this.known < .5, turn = (p: { x: number; z: number }) => atan2(p.z - g.z, p.x - g.x);
    if (dv > 32) { this.lost += dt; if (this.lost > 240) this.known = 0; } else this.lost = 0; const near = strange ? deep ? 5 : 12 : 0, alarm = v && strange && (dv < near || df < near + 1);
    if (g.mind === 'visit' || g.mind === 'watch') {
      if (!v || df > 30 && dv > 5) { this.known = max(this.known, .5); g.mind = ''; g.left = 0; }
      else if (g.mind === 'visit') { g.look = clamp(wrap(turn(v) - g.yaw), -1, 1); if (dv < 2.7) { g.mind = 'watch'; g.pace = 0; g.act = 'stand'; g.left = 7 + 5 * dice.r(); g.face = turn(v); } else { const a = turn(v), l = dv - 2.2; g.to = this.chart.nearest(g.x + cos(a) * l, g.z + sin(a) * l); g.pace = dv > 6 ? 2.7 : 1.1; g.act = 'stand'; if (hypot(g.to[0] - g.x, g.to[1] - g.z) < .4) { g.pace = 0; g.face = turn(v); this.known += dt / 14; if (this.known > .5) { g.mind = ''; g.left = 0; } } } }
      else { // it stands and looks; whoever keeps still has nothing to fear
        g.face = turn(v); g.look = clamp(wrap(turn(v) - g.yaw), -.8, .8); const calm = v.still > .8; if (calm) this.known = min(1, this.known + dt / 5); g.wag = clamp((g.wag ?? 0) + (this.known > .45 ? dt * .6 : -dt), 0, 1); if (v.v > 2.6 && this.barks <= 0) this.barks = 2; if (dv > 4.2) { if (this.known < .5) g.mind = 'visit'; else g.left = min(g.left, 1.5); } if (dv < 1 && !calm) g.left = min(g.left, .3); if (g.left < 0) { this.known = max(this.known, .6); g.mind = ''; }
      }
      if (g.mind) return; g.face = null; g.left = 0;
    }
    if (alarm) { g.mind = 'visit'; g.act = 'stand'; g.pace = 2.7; g.face = null; g.think = 0; this.barks = 2 + floor(dice.r() * 3); this.bark = .3; return; }
    if (g.mind === 'go') { if (g.pace > 0 && hypot(g.to[0] - g.x, g.to[1] - g.z) > .4) return; this.keeps(g, h); return; }
    if (v && dv < 6) { g.look = clamp(wrap(turn(v) - g.yaw), -1, 1); g.wag = clamp((g.wag ?? 0) + dt * (dv < 4 ? .7 : -.5), 0, 1); if (g.act === 'sleep') g.act = 'lie'; if (dv < 1.6) { g.act = 'stand'; g.left = max(g.left, 3); } } else g.wag = max(0, (g.wag ?? 0) - dt * .5);
    if (deep) { const b = this.bed(); if (hypot(b[0] - g.x, b[1] - g.z) > 1) this.walkTo(g, b, 1); else if (g.left < 0) this.keeps(g, h); return; }
    // on the way it brings up the rear; else it lies a little way off and moves when the flock does
    const moving = this.ewes.reduce((s, e) => s + +(e.mind === 'go'), 0) > this.ewes.length * .4; if (moving) { const lag = this.ewes.reduce((b, e) => hypot(e.slot[0] - e.x, e.slot[1] - e.z) > hypot(b.slot[0] - b.x, b.slot[1] - b.z) ? e : b), a = atan2(lag.z - lag.slot[1], lag.x - lag.slot[0]); if (g.mind !== 'drive' || g.left < 0) { this.walkTo(g, this.chart.nearest(lag.x + cos(a) * 2.6, lag.z + sin(a) * 2.6, (x, z) => this.outside(x, z)), hypot(lag.x - g.x, lag.z - g.z) > 7 ? 2.4 : 1.1, 'drive'); g.left = 1.5; } return; }
    if (g.mind === 'drive') { this.posting(); this.walkTo(g, this.post, 1.2); return; }
    if (this.guard < 0 || hypot(this.post[0] - g.x, this.post[1] - g.z) > 9) { if (this.guard < 0) this.posting(); if (hypot(this.post[0] - g.x, this.post[1] - g.z) > 1.5) { this.walkTo(g, this.post, hypot(this.post[0] - g.x, this.post[1] - g.z) > 12 ? 2.4 : 1); return; } }
    if (g.left < 0) this.keeps(g, h);
  }
}
const round1 = (h: number) => Math.round(h * 60);
