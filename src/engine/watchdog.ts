import type { AnimalAt } from '../render/animals.ts';
import type { Around, Group, Sound } from './creatures.ts';
import type { Vec3, World } from './schema.ts';
import { Chart, Dice, Land, TAU, atan2, clamp, cos, floor, go, goer, hypot, max, min, putAt, sin, within, wrap, type Goer, type P2, type Walker } from './ways.ts';

type Say = (what: Sound['what'], at: Vec3, loud: number, id: string) => void;
/** How far the chain lets it go. */
export const CHAIN = 1.9;

/** The watchdog. By day it lies on its chain inside the farm gate; at night it goes round with the watchman, a few steps behind in his own footsteps, and gives strangers away. It never bites: it stands, barks, and waits for someone it knows. */
export class Watch implements Group {
  readonly all: AnimalAt[]; readonly wake = 60; readonly dog: Goer; /** It has seen a stranger in the dark: whoever is on watch should come. */ alarm = false; /** Fed once, a friend for good. */ friend = false; /** Off the chain. */ loose = false;
  readonly home: P2; private readonly def: NonNullable<World['watchdog']>; private readonly land: Land; private readonly say: Say; private readonly dice = new Dice(5); private readonly chart: Chart;
  /** How well it knows the visitor, 0..1. */ known = 0; private away_ = 0; private barks = 0; private bark = 0; private quiet = 0; private trail: P2[] = []; private met = new Set<string>(); private chew = 0; private him: Vec3 | null = null;
  constructor(world: World, land: Land, say: Say) {
    this.def = world.watchdog!; this.land = land; this.say = say; const [x, z] = this.home = this.def.home; this.chart = new Chart([x - CHAIN - 1, z - CHAIN - 1, CHAIN * 2 + 2, CHAIN * 2 + 2], .25, (a, b) => hypot(a - x, b - z) < CHAIN && land.free(a, b, .34));
    this.dog = goer('watchdog', 'watchdog', .42, 3.6, this.dice); this.all = [this.dog];
  }
  away(x: number, z: number) { const d = hypot(x - this.home[0], z - this.home[1]); return this.loose || this.him ? min(d, this.him ? hypot(x - this.him[0], z - this.him[2]) : d) : d; }
  /** What it is given it eats, and does not forget. */
  feed() { this.friend = true; this.known = 1; this.barks = 0; this.chew = 3; }
  private out(o: Around) { return within(o.hours, ...this.def.hours); }
  private ground(g: Goer) { g.y = this.land.top(g.x, g.z, (this.him?.[1] ?? 0) + .35); }
  private keeper(o: Around) { return o.people.find(p => p.def.id === this.def.with); }
  place(o: Around) {
    const g = this.dog, m = this.keeper(o); this.dice.reset(floor(o.hours * 60) * 31 + 7); g.t = this.dice.r() * 500; this.known = this.friend ? 1 : 0; this.barks = 0; this.quiet = 0; this.alarm = false; this.chew = 0; this.met.clear(); this.trail.length = 0; this.loose = this.out(o) && !!m; this.him = this.loose ? m!.pos : null; g.walked = 0; g.speed = 0; g.wag = 0;
    if (this.loose) { const [x, , z] = m!.pos; let at: P2 = [x, z]; for (let k = 0; k < 12; k++) { const a = k * TAU / 12, p: P2 = [x + cos(a) * 1.1, z + sin(a) * 1.1]; if (this.land.free(p[0], p[1], .35, m!.pos[1] + .12, m!.pos[1] + .8) && !o.people.some(q => q !== m && !q.gone && hypot(q.pos[0] - p[0], q.pos[2] - p[1]) < .8)) { at = p; break; } } putAt(g, at[0], at[1], atan2(z - at[1], x - at[0])); g.act = 'stand'; g.mind = 'with'; g.left = 6; } else { putAt(g, ...this.chart.nearest(...this.home), this.def.yaw); this.lies(g); } this.ground(g);
  }
  private lies(g: Goer) { const r = this.dice.r(); g.mind = 'chain'; g.pace = 0; g.face = null; g.look = (this.dice.r() - .5) * 1.2; g.act = r < .5 ? 'lie' : r < .75 ? 'sleep' : r < .9 ? 'sit' : 'stand'; g.left = g.act === 'stand' ? 6 + 8 * this.dice.r() : 30 + 60 * this.dice.r(); }
  private barking(g: Goer, dt: number) { if (this.barks > 0 && (this.bark -= dt) < 0) { this.barks--; this.bark = .36 + .45 * this.dice.r() ** 2; this.say('bark', [g.x, g.y + .7, g.z], 1, g.id); } }
  tick(dt: number, o: Around, near: readonly Walker[]) {
    const g = this.dog, dice = this.dice, m = this.keeper(o), v = near.find(p => p.visitor) ?? null, dv = v ? hypot(v.x - g.x, v.z - g.z) : 1e9, out = this.out(o) && !!m; g.left -= dt; this.quiet -= dt; this.barking(g, dt); if (dv > 40 && !this.friend) { this.away_ += dt; if (this.away_ > 300) this.known = 0; } else this.away_ = 0;
    // on and off the chain: when he is there to do it, or when nobody sees
    const him = m ? hypot(m.pos[0] - this.home[0], m.pos[2] - this.home[1]) : 1e9; if (out && !this.loose && (him < 3 || dv > 30)) { this.loose = true; this.trail.length = 0; if (him >= 3) { this.place(o); return; } } if (!out && this.loose && (him < 3 && hypot(g.x - this.home[0], g.z - this.home[1]) < 3.5 || dv > 30)) { this.loose = false; if (him >= 3) { this.place(o); return; } this.lies(g); }
    this.him = this.loose && m ? m.pos : null;
    // a stranger: the visitor, until somebody vouches for them, and guests as they pass
    const by = m && hypot(m.pos[0] - g.x, m.pos[2] - g.z) < 7 && v && hypot(m.pos[0] - v.x, m.pos[2] - v.z) < 3.4; if (by) this.known = min(1, this.known + dt / 3); if (v && dv < 5 && v.still > 1) this.known = min(1, this.known + dt / (this.loose ? 40 : 14));
    let who: Walker | null = v && this.known < .5 && dv < (this.loose ? 9.5 : 8) && Math.abs(v.y - g.y) < 1.5 && this.sees(g, v.x, v.z) ? v : null;
    if (!who) for (const p of o.people) { if (!p.def.guest || p.gone || this.met.has(p.def.id)) continue; const d = hypot(p.pos[0] - g.x, p.pos[2] - g.z); if (d < 7) { who = { x: p.pos[0], y: p.pos[1], z: p.pos[2], v: 1, visitor: false, still: 0 }; if (d < 4.5) this.met.add(p.def.id); break; } }
    if (this.chew > 0) { this.chew -= dt; g.act = 'eat'; g.pace = 0; g.wag = 1; if (this.chew <= 0) { g.act = 'stand'; g.left = 5; } this.move(g, dt); return; }
    if (who) {
      const a = atan2(who.z - g.z, who.x - g.x), d = hypot(who.x - g.x, who.z - g.z); if (g.mind !== 'guard') { g.mind = 'guard'; this.barks = 3 + floor(dice.r() * 3); this.bark = .15; this.quiet = 4; if (this.loose && who.visitor) this.alarm = true; }
      g.face = a; g.look = clamp(wrap(a - g.yaw), -.8, .8); g.wag = 0; if (this.quiet < 0) { this.barks = 2 + floor(dice.r() * 3); this.bark = 0; this.quiet = 3.5 + dice.r() * 4; if (this.loose && who.visitor && dv < 7) this.alarm = true; }
      g.act = this.barks > 0 ? 'bark' : d < 3.5 ? 'growl' : 'alert';
      if (!this.loose) { const k = min(CHAIN - .25, max(0, hypot(who.x - this.home[0], who.z - this.home[1]) - 1.2)), b = atan2(who.z - this.home[1], who.x - this.home[0]); g.to = this.chart.nearest(this.home[0] + cos(b) * k, this.home[1] + sin(b) * k); g.pace = hypot(g.to[0] - g.x, g.to[1] - g.z) > .3 ? 2.2 : 0; } else g.pace = 0; this.move(g, dt); return;
    }
    if (g.mind === 'guard') { g.mind = this.loose ? 'with' : 'chain'; g.act = 'stand'; g.face = null; g.left = 4 + dice.r() * 4; this.barks = 0; }
    if (v && dv < 3.5 && this.known >= .5) { g.look = clamp(wrap(atan2(v.z - g.z, v.x - g.x) - g.yaw), -1, 1); g.wag = min(1, (g.wag ?? 0) + dt * .7); } else g.wag = max(0, (g.wag ?? 0) - dt * .4);
    if (!this.loose || !m) { if (g.left < 0) { if (dice.r() < .35) { const a = dice.r() * TAU, r = CHAIN * .7 * Math.sqrt(dice.r()); g.to = this.chart.nearest(this.home[0] + cos(a) * r, this.home[1] + sin(a) * r); g.pace = .8; g.act = 'stand'; g.left = 4; g.mind = 'stroll'; } else this.lies(g); } if (g.mind === 'stroll' && (g.pace <= 0 || hypot(g.to[0] - g.x, g.to[1] - g.z) < .25)) this.lies(g); this.move(g, dt); return; }
    // in the watchman's footsteps
    const t = this.trail, [mx, , mz] = m.pos, end = t[t.length - 1]; if (!end) t.push([g.x, g.z], [mx, mz]); else if (hypot(end[0] - mx, end[1] - mz) > .3) t.push([mx, mz]); if (t.length > 400) t.splice(0, 200); let behind = hypot(mx - g.x, mz - g.z); if (behind > 25 && dv > 20) { this.place(o); return; }
    while (t.length > 1 && hypot(t[0][0] - g.x, t[0][1] - g.z) < .35) t.shift(); behind = hypot(t[0][0] - g.x, t[0][1] - g.z); for (let i = 1; i < t.length; i++) behind += hypot(t[i][0] - t[i - 1][0], t[i][1] - t[i - 1][1]);
    const wish = behind < 1.7 ? 0 : clamp(.7 + (behind - 1.7) * .8, .7, 3), a = atan2(t[0][1] - g.z, t[0][0] - g.x), e = wrap(a - g.yaw); g.t += dt; if (wish) { g.act = 'stand'; g.left = 6 + dice.r() * 8; g.yaw = wrap(g.yaw + clamp(e * 5, -g.nimble, g.nimble) * dt); g.look = 0; } else if (g.left < 0) { g.act = dice.r() < .7 ? 'sit' : 'stand'; g.left = 10 + dice.r() * 20; g.look = (dice.r() - .5) * 1.4; }
    g.speed += clamp((wish ? wish * (Math.abs(e) > 1 ? .2 : 1) : 0) - g.speed, -4 * dt, 2.5 * dt); if (g.speed < .02) g.speed = 0; const s = min(g.speed * dt, hypot(t[0][0] - g.x, t[0][1] - g.z)); g.x += cos(a) * s; g.z += sin(a) * s; g.walked += s;
    for (const q of o.people) { // and out from under everybody's feet
      if (q.gone || Math.abs(q.pos[1] - g.y) > 1) continue; const r = q === m ? .42 : .55, dx = g.x - q.pos[0], dz = g.z - q.pos[2], d = hypot(dx, dz); if (d > r) continue; const k = min(r - d, 1.4 * dt), u = d > .02 ? dx / d : -sin(g.yaw), v = d > .02 ? dz / d : cos(g.yaw);
      for (const [ux, uz] of [[u, v], [-v, u], [v, -u]]) { const x = g.x + ux * k, z = g.z + uz * k; if (this.land.free(x, z, .25, g.y + .12, g.y + .8)) { g.x = x; g.z = z; break; } }
    }
    this.ground(g);
  }
  private sees(g: Goer, x: number, z: number) { const d = hypot(x - g.x, z - g.z), n = Math.ceil(d / .6); for (let i = 1; i < n; i++) if (!this.land.free(g.x + (x - g.x) * i / n, g.z + (z - g.z) * i / n, .05, g.y + 1, g.y + 1.4)) return false; return true; }
  /** On its feet or not, within the chain. */
  private move(g: Goer, dt: number) { if (this.loose) { g.t += dt; g.speed = 0; if (g.face !== null) g.yaw = wrap(g.yaw + clamp(wrap(g.face - g.yaw) * 3, -g.nimble, g.nimble) * dt); } else go(g, dt, this.chart, [], [], .2); this.ground(g); }
}
