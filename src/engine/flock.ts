import type { AnimalAt } from '../render/animals.ts';

/** How much room a hen takes, as a circle, and how close two may stand. */
export const HEN = { radius: .14, apart: .3 };
const TAU = Math.PI * 2, { sin, cos, atan2, hypot, min, max, abs } = Math, wrap = (a: number) => a - TAU * Math.round(a / TAU), clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v;
/** Which ways to try when the straight way is taken: a little aside first. */
const ASIDE = [0, .45, -.45, .9, -.9, 1.5, -1.5, 2.2, -2.2, 3], /** Along a wall: always round the same side, until the straight way is open again. */ ALONG = [.3, .6, 1, 1.4, 1.8, 2.3, 2.8];
type Mind = 'idle' | 'walk' | 'aside' | 'flee' | 'grain' | 'bed';
interface Hen extends AnimalAt { mind: Mind; /** Seconds left of what it is doing. */ left: number; to: [number, number]; pace: number; /** The way it has settled on, and when it thinks again. */ way: number; think: number; stuck: number; side: number; /** Following something round, for this many seconds yet. */ round: number; bold: number }

/** The hens of the yard. They scratch about near home, make way for people, run from anyone in a hurry, come for grain, and go to bed at night. No graphics, and the same every time for the same seed. */
export class Flock {
  readonly hens: AnimalAt[]; private readonly birds: Hen[] = []; private readonly rect: readonly number[]; private readonly home: [number, number]; private readonly height: (x: number, z: number) => number; private readonly blocked: (x: number, z: number, r: number) => boolean; private s: number; private started = false; private out = 0; private before: number[] = []; private people: { x: number; z: number; v: number }[] = [];

  constructor(n: number, home: [number, number], rect: [number, number, number, number], height: (x: number, z: number) => number, blocked: (x: number, z: number, r: number) => boolean, seed = 1) {
    this.rect = rect; this.height = height; this.blocked = blocked; this.s = seed | 0; this.home = this.free(home[0], home[1], 0) ? [...home] : this.nearest(home[0], home[1]);
    for (let i = 0; i < n; i++) {
      let at: [number, number] | null = null; for (let k = 0; k < 400 && !at; k++) { const near = k < 200, x = near ? home[0] + (this.r() - .5) * 8 : rect[0] + this.r() * rect[2], z = near ? home[1] + (this.r() - .5) * 8 : rect[1] + this.r() * rect[3]; if (this.inside(x, z, 0) && this.free(x, z, 0) && this.birds.every(b => hypot(b.x - x, b.z - z) > .6)) at = [x, z]; }
      const [x, z] = at ?? this.home; this.birds.push({ id: `hen-${seed}-${i}`, kind: 'hen', x, y: height(x, z), z, yaw: this.r() * TAU, pitch: 0, walked: 0, speed: 0, act: 'peck', t: this.r() * 100, look: 0, gone: !at, mind: 'idle', left: 1 + this.r() * 6, to: [x, z], pace: 0, way: 0, think: 0, stuck: 0, side: this.r() < .5 ? -1 : 1, round: 0, bold: this.r() });
    }
    this.hens = this.birds;
  }
  private r() { this.s = (this.s + 0x6d2b79f5) | 0; let t = Math.imul(this.s ^ (this.s >>> 15), 1 | this.s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  private inside(x: number, z: number, more: number) { const [a, b, w, d] = this.rect; return x > a - more && x < a + w + more && z > b - more && z < b + d + more; }
  private free(x: number, z: number, more: number) { return !this.blocked(x, z, HEN.radius + more); }
  private nearest(x: number, z: number): [number, number] { for (let r = .2; r < 6; r += .2) for (let k = 0; k < 16; k++) { const X = x + r * cos(k / 16 * TAU), Z = z + r * sin(k / 16 * TAU); if (this.free(X, Z, 0)) return [X, Z]; } return [x, z]; }
  /** Room among the others, or at least more than now. */
  private room(h: Hen, x: number, z: number) { for (const o of this.birds) { if (o === h || o.gone) continue; const d = hypot(o.x - x, o.z - z); if (d < HEN.apart && d <= hypot(o.x - h.x, o.z - h.z)) return false; } return true; }

  /** `near`: where people are, the visitor first; `brisk`: how many times faster than a real walk the visitor goes, so that their walk does not count as a run. */
  tick(dt: number, near: Iterable<readonly number[]>, grain: { t: number; at: [number, number] }, night: boolean, brisk = 1) {
    dt = clamp(dt, 0, .1); if (!dt) return; const birds = this.birds, was = this.before, now: number[] = []; this.people.length = 0; let pace = brisk;
    for (const p of near) { const k = pace; pace = 1; if (!this.inside(p[0], p[2], 6) || abs(p[1] - this.height(p[0], p[2])) > 2.2) continue; let d = 1.2; for (let i = 0; i < was.length; i += 2) d = min(d, hypot(was[i] - p[0], was[i + 1] - p[2])); now.push(p[0], p[2]); this.people.push({ x: p[0], z: p[2], v: d < 1 ? d / dt / k : 0 }); } this.before = now;
    if (!this.started) { this.started = true; if (night) for (const h of birds) h.gone = true; }
    // in the morning they come out of the door one after another
    this.out -= dt; if (!night && this.out <= 0) { const [x, z] = this.home, h = birds.find(b => b.gone); if (h && birds.every(b => b.gone || hypot(b.x - x, b.z - z) > .45)) { h.gone = false; h.x = x; h.z = z; h.y = this.height(x, z); h.speed = 0; h.left = 0; h.mind = 'idle'; this.out = 1 + this.r() * 2.5; this.stroll(h, 1.5); } }
    for (const h of birds) { if (h.gone) continue; h.t += dt; h.left -= dt; this.decide(h, dt, grain, night); this.move(h, dt); }
  }

  private stroll(h: Hen, least = .4) {
    const [hx, hz] = this.home; h.mind = 'walk'; h.act = 'stand'; h.pace = .22 + .26 * this.r(); h.left = 9; h.think = 0; h.stuck = 0; let best = -1e9;
    for (let k = 0; k < 6; k++) { const a = this.r() * TAU, d = least + this.r() * this.r() * 3.2, x = h.x + cos(a) * d, z = h.z + sin(a) * d; if (!this.inside(x, z, 0) || !this.free(x, z, 0)) continue; const v = -hypot(x - hx, z - hz) * .22 + this.r() * 2 + .4 * cos(a - h.yaw); if (v > best) { best = v; h.to = [x, z]; } }
    if (best === -1e9) { h.to = [...this.home]; }
  }
  private decide(h: Hen, dt: number, grain: { t: number; at: [number, number] }, night: boolean) {
    // who is closest, and is there reason to run?
    let who: { x: number; z: number; v: number } | null = null, d = 1e9; for (const p of this.people) { const q = hypot(p.x - h.x, p.z - h.z); if (q < d) { d = q; who = p; } } const fed = grain.t > 0 && hypot(grain.at[0] - h.x, grain.at[1] - h.z) < 16, brave = fed ? .55 : 1;
    const run = who && (d < .6 * brave || who.v > 2 && d < 2.2 * brave), aside = who && d < 1.2 * brave;
    h.look = who && d < 3.5 ? clamp(wrap(atan2(who.z - h.z, who.x - h.x) - h.yaw), -1, 1) * .8 : 0;
    if (who && (run || aside)) { if (h.mind !== 'flee' && (h.mind !== 'aside' || run)) { h.mind = run ? 'flee' : 'aside'; h.think = 0; h.side = this.r() < .5 ? -1 : 1; } h.left = run ? .7 : .35; h.act = 'stand'; h.pace = run ? 2 - .4 * h.bold : .75; const away = atan2(h.z - who.z, h.x - who.x); h.to = [h.x + cos(away) * 2, h.z + sin(away) * 2]; return; }
    if (h.mind === 'flee' || h.mind === 'aside') { if (h.left > 0) return; this.settle(h); }
    if (night) { const e = hypot(this.home[0] - h.x, this.home[1] - h.z); if (h.mind !== 'bed') { h.mind = 'bed'; h.left = 45; h.think = 0; h.act = 'stand'; h.pace = .4 + .25 * this.r(); h.to = [...this.home]; } if (e < .45 || h.left < 0) { h.gone = true; h.speed = 0; h.mind = 'idle'; } return; }
    if (h.mind === 'bed') this.settle(h);
    if (fed) {
      const e = hypot(grain.at[0] - h.x, grain.at[1] - h.z); if (h.mind !== 'grain') { if (h.left > 1.5 + h.bold) h.left = h.bold * 1.5; if (h.mind === 'idle' && h.left > 0) return; h.mind = 'grain'; h.act = 'stand'; h.stuck = 0; h.think = 0; h.left = 0; }
      // as close as the others let it, then eat; now and then a step to a better place
      if (h.act === 'peck') { h.pace = 0; if (h.left < 0) { h.left = 0; h.act = 'stand'; h.stuck = 0; } return; } h.to = [grain.at[0], grain.at[1]]; h.pace = e > 1.6 ? 1.5 - .4 * h.bold : .5; if (e < .3 + .12 * h.bold || h.stuck > (e < 1.1 ? .25 : 2.5)) { h.act = 'peck'; h.pace = 0; h.left = 2.5 + 4 * this.r(); } return;
    }
    if (h.mind === 'grain') this.settle(h);
    if (h.mind === 'walk') { if (hypot(h.to[0] - h.x, h.to[1] - h.z) < .12 || h.left < 0 || h.stuck > 1.2) this.settle(h); return; }
    if (h.left < 0) { if (this.r() < .72) this.stroll(h); else this.settle(h); } void dt;
  }
  private settle(h: Hen) { h.mind = 'idle'; h.pace = 0; h.stuck = 0; const peck = this.r() < .8; h.act = peck ? 'peck' : 'stand'; h.left = peck ? 3 + 8 * this.r() : 1 + 2.5 * this.r(); }

  private move(h: Hen, dt: number) {
    let want = h.pace, turn = 0; const hurry = h.mind === 'flee' ? 1 : h.mind === 'aside' ? .5 : 0;
    if (want > 0) {
      h.think -= dt; if (h.think <= 0) { // looks for a way that is open some steps ahead
        h.think = hurry ? .12 : .22 + .1 * h.bold; const aim = atan2(h.to[1] - h.z, h.to[0] - h.x), far = min(hurry ? .55 : .32, max(.12, hypot(h.to[0] - h.x, h.to[1] - h.z))); h.way = aim; const open = (w: number, d: number) => { const x = h.x + cos(w) * d, z = h.z + sin(w) * d; return this.inside(x, z, h.mind === 'bed' || h.mind === 'grain' ? 50 : hurry ? 2 : .5) && this.free(x, z, .02) && this.free(h.x + cos(w) * .05, h.z + sin(w) * .05, 0) && (d < .2 || this.free(h.x + cos(w) * d / 2, h.z + sin(w) * d / 2, 0)) && this.room(h, x, z); }; let found = false;
        const long = hypot(h.to[0] - h.x, h.to[1] - h.z); h.round -= .25; if (h.round > 0 && !hurry) { if (open(aim, far) && open(aim, min(long, .7)) && open(aim, min(long, 1.1))) h.round = 0; else for (const a of ALONG) if (open(aim + a * h.side, far)) { h.way = aim + a * h.side; found = true; break; } }
        if (!found) for (const a of ASIDE) if (open(aim + a * h.side, far)) { h.way = aim + a * h.side; found = true; if (abs(a) > .8 && !hurry && this.blocked(h.x + cos(aim) * far, h.z + sin(aim) * far, HEN.radius)) { h.side = a > 0 ? h.side : -h.side; h.round = 14; } break; } if (!found) want = 0;
      }
      turn = wrap(h.way - h.yaw); h.yaw += clamp(turn, -dt * (hurry ? 13 : 5.5), dt * (hurry ? 13 : 5.5)); h.yaw = wrap(h.yaw); want *= max(hurry ? .25 : 0, cos(clamp(wrap(h.way - h.yaw), -1.5, 1.5)));
    } else if (h.mind === 'grain' && h.act === 'peck') { const w = wrap(atan2(h.to[1] - h.z, h.to[0] - h.x) - h.yaw); if (abs(w) > .35) h.yaw = wrap(h.yaw + clamp(w, -dt * 2.5, dt * 2.5)); }
    const rate = hurry ? 12 : 3; h.speed += clamp(want - h.speed, -dt * rate * 1.5, dt * rate); if (h.speed < .015 && !want) h.speed = 0;
    if (h.speed > 0) {
      const s = h.speed * dt, x = h.x + cos(h.yaw) * s, z = h.z + sin(h.yaw) * s;
      if (this.free(x, z, 0) && this.room(h, x, z)) { h.x = x; h.z = z; h.walked += s; h.y = this.height(x, z); h.stuck = max(0, h.stuck - dt * .5); } else { h.speed = 0; h.think = min(h.think, .05); h.stuck += dt; if (this.r() < .05) h.side = -h.side; }
      const e = .12, rise = this.height(h.x + cos(h.yaw) * e, h.z + sin(h.yaw) * e) - this.height(h.x - cos(h.yaw) * e, h.z - sin(h.yaw) * e); h.pitch = (h.pitch ?? 0) + (clamp(atan2(rise, 2 * e), -.5, .5) - (h.pitch ?? 0)) * min(1, dt * 8);
    } else if (h.pace > 0) h.stuck += dt;
  }
}
