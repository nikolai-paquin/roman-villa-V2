import { DEFAULT_QUERY_FILTER, createFindNearestPolyResult, findNearestPoly, findPath, moveAlongSurface, type QueryFilter } from 'navcat';
import { ready, vesselOf, type Hands } from './harvest.ts';
import { groundAt } from './nav.ts';
import type { Block, Line, PersonDef, Spot, Step, Vec3 } from './schema.ts';
import type { Item, Sim } from './sim.ts';

export const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)); const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v)), ease = (t: number) => t * t * (3 - 2 * t);
/** A turn on the spot takes this long for a quarter circle. */
const QUARTER = 1.15;
/** Setting a shield down or taking it up, as long as it lasts on screen (LONG in render/handover.ts). */
const HEFT = 1.3;
/** Everyone is modelled at this height and scaled to their own. */
export const MODEL = 1.71;
/** How a body gets into a seat or a bed: the clip, its length, and where one stands first, measured from the seat in model metres. */
const INTO = { sit: { clip: 'sit_down', long: 2.4333, stand: [0, .317], high: .45 }, lie: { clip: 'get_on', long: 4.7, stand: [.05, .612], high: .52 }, climb: { clip: 'climb', long: 3.7333, stand: [0, -1.45], high: 0 } } as const, LIE = 4.2667;
/** Work that is not put down to talk: the hands are full. */
const BUSY = new Set(['drill', 'sweep', 'table_work', 'knead', 'stir', 'wipe', 'tend', 'pick', 'dress_hair', 'sit_sew', 'sit_write', 'sit_eat', 'recline_eat', 'lean', 'tally', 'sit_read', 'tread', 'heave', 'stow', 'tip', 'load', 'winch', 'fill', 'pour', 'scoop', 'fork', 'feed', 'grind', 'cut', 'clip', 'rake', 'hoe', 'water', 'scatter', 'call', 'stoop', 'play_lyre', 'play_pipes', 'serve', 'light', 'peer']);
export type Phase = 'stand' | 'walk' | 'dock' | 'in' | 'at' | 'out' | 'undock' | 'drive';
/** Up on their feet, whether on the floor or in the treading tank. */
const upright = (s: Spot | null | undefined) => !s || s.pose === 'stand' || s.pose === 'climb';
/** Movements of someone sitting or lying that a quick reaction may cut into. */
const CLAPS = new Set(['sit', 'sit_talk', 'sit_drink', 'listen']);
/** Somebody sent for: a place made for the occasion and what to do there. */
export interface Call { at: () => { x: number; z: number; yaw: number } | null; step: Step }
export interface Speech { line: { id: string; text: string }; t: number; long: number; to: 'visitor' | Person }

/** One person: what the hour asks of them, where they are going, whom they have noticed, and what their body should be doing. No graphics here. */
export class Person {
  readonly def: PersonDef; readonly scale: number; readonly pos: Vec3; yaw: number; node = 0; groundY = 0;
  /** Metres a second right now, and the distance walked so far (drives the stride, so feet never slide). */
  speed = 0; walked = 0;
  /** A turn on the spot under way: how far through, which way, and how big. */
  turn: { t: number; from: number; by: number } | null = null;
  /** Where the eyes and head point, measured from the way the body faces. `notice` runs from 0 to 1 as attention settles on the visitor; `attend` is how far the head leaves the movement clip to look. */
  gaze = { yaw: 0, pitch: 0 }; notice = 0; attend = 1; blink = 0; brow = 0;
  /** The movement being played, seconds into it, and what the arms carry over it. */
  clip = 'idle'; clipT = 0; carry: Step['carry'] | 'amphora' | 'lead' | '' = ''; /** A basket or a jar of the harvest, and what is in it. */ hands: Hands | null = null;
  phase: Phase = 'stand'; block!: Block; step: Step | null = null; spot: Spot | null = null; index = -1; speech: Speech | null = null; met = -99; said = new Set<string>();
  /** Counters the tests read. `squeezed`: slipped past someone when there was no other way. `skipped`: gave up on a place and did something else. */
  stats = { arrived: 0, stuck: 0, squeezed: 0, longest: 0, rerouted: 0, skipped: 0 };
  /** Places this person has found shut, and until when. */
  readonly shut: { x: number; z: number; until: number }[] = []; squeeze = 0; /** Seconds they will still stand aside for the ox cart. */ aside = 0; private mind = 0; seat: Item | null = null;
  /** Beyond the edge of the estate and out of sight. */ gone = false; /** Asked to come at once. */ called: Call | null = null; /** A short reaction over whatever they do: clapping. */ react: { clip: string; left: number } | null = null; private held = 0;
  private left = 0; private path: Vec3[] = []; private near = 0; private greeted = 0; private patience = 0; private nextBlink = 2; private blinkT = -1; private glance = { yaw: 0, pitch: 0, t: 0 }; private seed: number; private best = 1e9; private via: [number, number] | null = null; private viaT = 0; private rethink = 0; private stuck = 0; stand: { at: Vec3; yaw: number; nav: Vec3; seat: Vec3 } | null = null; private slide = 0; private lying = false; private rise = 0; private retry = 0; private hush = 0; private search = 0; private anchor: [number, number] = [0, 0]; private jam = 0; /** Where one has just got up from a chair. */ private rose: [number, number] | null = null;

  constructor(def: PersonDef, sim: Sim, seed = 1) { this.def = def; this.scale = def.height / MODEL; this.seed = seed * 7919; this.pos = [0, 0, 0]; this.yaw = 0; this.jump(sim); }
  private rnd() { this.seed = Math.imul(this.seed ^ this.seed >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0; return (this.seed >>> 0) / 4294967296; }
  get resting() { return this.phase === 'in' || this.phase === 'at' || this.phase === 'out'; }
  /** Lying or sitting, so lower than someone on their feet. */
  get low() { return this.resting && !upright(this.spot) ? this.spot!.pose as 'sit' | 'lie' : null; }
  /** Seconds they will still stay at what they are doing. */
  get stays() { return this.left; }
  get asleep() { return this.phase === 'at' && this.clip === 'sleep'; }
  /** What they are busy with, for the visitor to read. */
  get what() { return this.asleep ? 'Asleep' : this.block.what; }
  /** Drops what they are doing, as soon as it can be dropped, to come when called. */
  come(call: Call) { if (this.gone || this.phase === 'drive' || this.hands) return false; this.called = call; if (this.phase === 'walk') { this.phase = 'stand'; this.retry = 0; } else if (this.phase === 'at') this.left = 0; return true; }
  private answerCall(sim: Sim): boolean { const c = this.called!, w = c.at(); this.called = null; if (!w) return false; const y = groundAt(sim.world, w.x, w.z), spot: Spot = { id: `call-${this.def.id}`, at: [w.x, y, w.z], yaw: w.yaw, pose: 'stand', own: true }, stand = this.standAt(sim, spot); if (!stand) return false; this.let(sim); this.step = c.step; this.spot = spot; this.stand = stand; this.go(sim); return true; }

  // ---- the day
  blockAt(h: number) { return this.def.day.find(b => b.from < b.to ? h >= b.from && h < b.to : h >= b.from || h < b.to) ?? this.def.day[0]; }
  /** Gets up from wherever they are, giving the place back. */
  rest(sim: Sim) { this.let(sim); this.phase = 'stand'; this.step = null; this.speech = null; this.gone = false; this.called = null; this.react = null; }
  /** Puts them straight where this hour finds them: at the start, after loading, or when the clock is moved by hand. */
  jump(sim: Sim) {
    this.let(sim); this.block = this.blockAt(sim.hours); this.index = -1; this.hands = null; this.path = []; this.turn = null; this.speed = 0; this.carry = ''; this.speech = null; this.shut.length = 0; this.phase = 'stand'; this.lying = false; this.slide = 0; this.gone = false; this.called = null; this.react = null; this.held = 0;
    for (let i = 0; i < this.block.steps.length; i++) { if (!this.choose(sim)) continue; const s = this.stand!; this.pos[0] = s.nav[0]; this.pos[1] = s.nav[1]; this.pos[2] = s.nav[2]; this.place(sim); this.yaw = s.yaw; this.pos[0] = s.at[0]; this.pos[2] = s.at[2]; this.carry = this.step!.carry ?? '';
      if (this.spot!.pose === 'stand') { this.settle(sim, true); if (this.step!.drive) return; } else { this.sitAt(sim); this.lying = this.step!.do === 'sleep'; this.rise = 1; this.slide = this.spot!.tuck ? 1 : 0; this.settle(sim); this.follow(sim); } this.left = this.long() * this.rnd(); return; }
    const s = sim.world.spots.find(q => q.pose === 'stand')!; this.pos[0] = s.at[0]; this.pos[1] = s.at[1]; this.pos[2] = s.at[2]; this.place(sim); this.retry = 2;
  }
  private long() { const [a, b] = this.step!.for; return a + (b - a) * this.rnd(); }
  /** Picks the next thing to do and books the place. */
  private choose(sim: Sim): boolean {
    if (this.block.first) { for (const i of this.order()) if (this.can(sim, this.block.steps[i]) && this.book(sim, this.block.steps[i])) { this.index = i; return true; } return false; }
    this.index = (this.index + 1) % this.block.steps.length; const step = this.block.steps[this.index]; if (!this.can(sim, step)) return false; if (this.book(sim, step)) return true; this.stats.skipped++; return false;
  }
  private book(sim: Sim, step: Step): boolean {
    let ids = Array.isArray(step.at) ? step.at : [step.at], from = Math.floor(this.rnd() * ids.length); if (step.hold) { const far = (id: string) => { const s = sim.spots.get(id)!; return Math.hypot(s.at[0] - this.pos[0], s.at[2] - this.pos[2]); }; ids = [...ids].sort((a, b) => far(a) - far(b)); from = 0; }
    for (let k = 0; k < ids.length; k++) { const s = sim.spots.get(ids[(from + k) % ids.length])!; if (sim.booked.has(s.id) && sim.booked.get(s.id) !== this) continue; const st = this.standAt(sim, s); if (!st) continue; this.let(sim); this.step = step; this.spot = s; this.stand = st; sim.booked.set(s.id, this); return true; } return false;
  }
  /** A list worked from the top: real work first, then whatever there is to pass the time, a different one each time. */
  private order() { const n = this.block.steps.length, all = Array.from({ length: n }, (_, i) => i), work = all.filter(i => !this.block.steps[i].else), rest = all.filter(i => this.block.steps[i].else), k = rest.findIndex(i => i > this.index); return [...work, ...(k > 0 ? [...rest.slice(k), ...rest.slice(0, k)] : rest)]; }
  /** Is there anything to do there right now? */
  can(sim: Sim, s: Step): boolean {
    const h = sim.harvest, c = sim.cart; if (s.hold) return !!this.hands; if (s.hours && (sim.hours < s.hours[0] || sim.hours >= s.hours[1])) return false; if (s.stop && (!c || c.at !== s.stop)) return false; if (s.when?.some(([id, is, kg]) => is === 'over' ? h.get(id) <= kg : h.get(id) >= kg)) return false;
    if (s.drive) return !!c && !this.hands && (c.goal === s.drive ? !sim.driver || sim.driver === this : !!s.stop && !c.goal && c.at !== s.drive); if (s.job) return ready(s.job, this.hands, h); return !this.hands || this.hands.kg < .01 && !this.hands.back;
  }
  private let(sim: Sim) { if (sim.driver === this) sim.driver = null; if (this.spot && sim.booked.get(this.spot.id) === this) sim.booked.delete(this.spot.id); if (this.spot) this.rose = null; if (this.seat) { if (this.spot?.tuck) this.rose = [this.pos[0], this.pos[2]]; if (this.spot?.tuck && this.slide > 0) sim.home(this.seat); this.slide = 0; sim.free(this.seat); this.seat = null; } this.spot = null; this.stand = null; }
  /** Where to stand before using a spot, or null when it cannot be used now. */
  standAt(sim: Sim, s: Spot) {
    const w = sim.spotAt(s); if (!w) return null; const o = s.pose === 'stand' ? [0, 0] : INTO[s.pose].stand, f = [Math.cos(w.yaw), Math.sin(w.yaw)], a = o[0] * this.scale, b = o[1] * this.scale, at: Vec3 = [w.at[0] + f[1] * a + f[0] * b, w.at[1], w.at[2] - f[0] * a + f[1] * b];
    const r = findNearestPoly(createFindNearestPolyResult(), sim.nav, at, [.6, 1.2, .6], DEFAULT_QUERY_FILTER); if (!r.success || Math.hypot(r.position[0] - at[0], r.position[2] - at[2]) > .55) return null; return { at, yaw: w.yaw, nav: [...r.position] as Vec3, seat: w.at };
  }
  private place(sim: Sim) { const r = findNearestPoly(createFindNearestPolyResult(), sim.nav, [...this.pos], [1.5, 1.5, 1.5], DEFAULT_QUERY_FILTER); if (!r.success) throw new Error(`${this.def.name} has nowhere to stand at ${this.pos}`); this.node = r.nodeRef; [this.pos[0], this.pos[1], this.pos[2]] = r.position; this.groundY = sim.floorAt(this.pos) ?? this.pos[1]; }
  private filter(sim: Sim): QueryFilter { const shut = this.shut.filter(s => s.until > sim.ticks); const keep = this.def.avoid?.length ? sim.rects(this.def.avoid) : []; if (!shut.length && !keep.length) return DEFAULT_QUERY_FILTER; return { ...DEFAULT_QUERY_FILTER, getCost: (a, b, ...rest) => { let c = DEFAULT_QUERY_FILTER.getCost(a, b, ...rest); const dx = b[0] - a[0], dz = b[2] - a[2], l = dx * dx + dz * dz || 1; const mx = (a[0] + b[0]) / 2, mz = (a[2] + b[2]) / 2; for (const [x, z, w, d] of keep) if (mx > x && mx < x + w && mz > z && mz < z + d) c = c * 5 + 6; for (const s of shut) { const t = clamp(((s.x - a[0]) * dx + (s.z - a[2]) * dz) / l, 0, 1); if (Math.hypot(a[0] + dx * t - s.x, a[2] + dz * t - s.z) < 1) c += 400; } return c; } }; }
  /** What the arms carry on the way: a full or empty basket or jar, or what the step asks for. */
  private load(): Person['carry'] { return this.hands ? this.hands.vessel === 'amphora' ? 'amphora' : 'shoulder' : this.step?.carry ?? ''; }
  private go(sim: Sim) { if (this.hands && !this.step!.job && !this.step!.hold && this.hands.kg < .01) this.hands = null; const p = findPath(sim.nav, [...this.pos], this.stand!.nav, [1.2, 1.5, 1.2], this.filter(sim)); this.path = p.path.map(q => [...q.position] as Vec3).slice(1); this.best = 1e9; this.stuck = 0; this.via = null; this.aside = 0; this.phase = 'walk'; this.clip = 'idle'; this.carry = this.load(); if (this.path.length) this.face(Math.atan2(this.path[0][2] - this.pos[2], this.path[0][0] - this.pos[0]), .9); }
  private face(yaw: number, least: number) { const by = wrap(yaw - this.yaw); if (!this.turn && Math.abs(by) > least) this.turn = { t: 0, from: this.yaw, by }; }
  private play(clip: string, t = 0) { if (this.clip !== clip) { if (this.carry === 'arms' && (clip === 'guard') !== (this.clip === 'guard')) this.hefts = HEFT; this.clip = clip; this.clipT = t; } }
  /** Seconds until the shield is down, or up again. Until then nobody turns, walks off or begins anything else. */ private hefts = 0;

  tick(sim: Sim, dt: number) {
    const v = sim.pos, dx = v[0] - this.pos[0], dz = v[2] - this.pos[2], d = Math.hypot(dx, dz), to = Math.atan2(dz, dx), rel = wrap(to - this.yaw); this.clipT += dt; this.hush -= dt; if (this.hefts > 0) this.hefts -= dt; if (this.squeeze > 0) this.squeeze -= dt;
    // attention: they notice someone in front of them within five metres, or right behind them
    const sees = !this.asleep && !this.gone && d < 7 && (d < 5.2 && Math.abs(rel) < 1.75 && sim.clearView(this.pos, v) || d < 1.5); this.notice = clamp(this.notice + (sees ? dt / .45 : -dt / 1.2), 0, 1); this.near = d < 2.7 && sees ? Math.min(3, this.near + dt) : Math.max(0, this.near - dt * .5);
    if (sees && this.notice > .4 && this.greeted <= 0) { this.greeted = 25; this.brow = 1; } this.greeted -= dt; this.brow = Math.max(0, this.brow - dt / 1.6);
    if (this.speech && (this.speech.t += dt) > this.speech.long) this.speech = null;
    if (this.turn) { const q = this.turn, long = QUARTER * Math.max(.55, Math.abs(q.by) / (Math.PI / 2)); q.t = Math.min(1, q.t + dt / long); this.yaw = wrap(q.from + q.by * ease(q.t)); if (q.t >= 1) this.turn = null; }
    const now = this.blockAt(sim.hours); if (now !== this.block && !(this.hands && this.block.first && this.block.steps.some(s => s.job && s.at !== this.spot?.id && this.can(sim, s) && (s.job.give || s.job.put))) && this.phase !== 'drive' && !(this.phase === 'at' && this.step?.job?.over)) { this.block = now; this.index = -1; this.left = 0; if (this.phase === 'walk') { this.phase = 'stand'; this.retry = 0; } }
    if (this.phase === 'stand') this.wait(sim, dt); else if (this.phase === 'walk') this.walk(sim, dt, rel, d); else if (this.phase === 'dock') this.dock(sim, dt); else if (this.phase === 'undock') this.undock(sim, dt); else if (this.phase === 'in') this.enter(sim, dt); else if (this.phase === 'out') this.leave(sim, dt); else if (this.phase === 'drive') this.driving(sim, dt); else this.at(sim, dt, to, d);
    if (this.gone) return; this.greet(sim, d, rel); { const e = sim.eye, ex = e[0] - this.pos[0], ez = e[2] - this.pos[2]; this.look(sim, dt, Math.hypot(ex, ez), wrap(Math.atan2(ez, ex) - this.yaw), e); }
  }
  private slow(dt: number) { this.speed = Math.max(0, this.speed - dt * 3.2); }
  /** Between two things to do. */
  private wait(sim: Sim, dt: number) { this.slow(dt); this.play('idle'); if (this.turn || (this.retry -= dt) > 0) return; if (this.called && this.answerCall(sim)) return; if (this.choose(sim)) this.go(sim); else this.retry = this.block.first ? 1.5 : this.index === this.block.steps.length - 1 ? 3 : 0; }
  private walk(sim: Sim, dt: number, rel: number, d: number) {
    if (this.speech?.to === 'visitor' && !this.turn && this.near > 0) { this.slow(dt); if (Math.abs(rel) > .75) this.face(this.yaw + rel, .75); return; } // stopped to talk
    if (this.turn) { this.slow(dt); return; }
    if (this.aside > 0) { if ((this.aside -= dt) <= 0 || sim.passed(this)) { this.go(sim); return; } if (!this.path.length) { this.slow(dt); return; } }
    else if ((this.mind -= dt) < 0) { this.mind = .5; const way = sim.aside(this); if (way) { this.path = way; this.aside = 25; this.via = null; this.best = 1e9; this.stuck = 0; } } // out of the oxen's road until they have gone by
    const c = this.path[0]; if (!c) { this.phase = 'dock'; this.stats.arrived++; this.shut.length = 0; return; }
    const left = Math.hypot(c[0] - this.pos[0], c[2] - this.pos[2]), last = this.path.length === 1;
    if (left < (last ? .12 : .3)) { this.path.shift(); this.best = 1e9; this.stuck = 0; return; }
    if (last && left < .55 && this.stuck > .5 && Math.hypot(sim.pos[0] - c[0], sim.pos[2] - c[2]) > .5) { this.path.length = 0; return; } // close enough to step straight onto the place
    const blocked = !sim.seat && d < 1.15 && Math.abs(rel) < .8; if (blocked && this.patience < 5) { this.patience += dt; this.speed = Math.max(0, this.speed - dt * 3.6); if (this.patience > 1.4) this.remark(sim, 'way', 40); return; } // stop for someone in the way, then go round
    if (!blocked) this.patience = Math.max(0, this.patience - dt * .25);
    if (this.via && (Math.hypot(this.via[0] - this.pos[0], this.via[1] - this.pos[2]) < .14 || (this.viaT -= dt) < 0)) this.via = null; // keep to one way round until past it
    if (!this.via && (this.rethink -= dt) < 0) { this.rethink = .12; const ahead = this.path.slice(0, 3).map(q => [q[0], q[2]] as [number, number]); if (sim.doorway(this, ahead)) { this.slow(dt); this.rethink = 0; return; } let w = sim.detour(ahead, this); if (w && !w.skip && Math.abs(wrap(Math.atan2(w.at[1] - this.pos[2], w.at[0] - this.pos[0]) - Math.atan2(c[2] - this.pos[2], c[0] - this.pos[0]))) > (this.rose && Math.hypot(this.rose[0] - this.pos[0], this.rose[1] - this.pos[2]) < .7 ? 2 : 1.4)) w = null; /* who has just got up may first step aside, out from between the chair and the table */ if (w?.skip) { this.path.splice(0, w.skip); this.best = 1e9; return; } if ((!w || this.stuck > 1 && w.at[0] === c[0] && w.at[1] === c[2]) /* nothing in the way, and yet no step forward: wedged between a table and the stool somebody left there */ && (this.search -= .12) < 0) { this.search = 1.2; const a = sim.around(this, this.path); if (a) { this.path.splice(0, a.skip, ...a.way); this.best = 1e9; return; } } if (w && (w.at[0] !== c[0] || w.at[1] !== c[2])) { this.via = w.at; this.viaT = 1.5; } }
    const aim = this.via ?? [c[0], c[2]], want = Math.atan2(aim[1] - this.pos[2], aim[0] - this.pos[0]), off = wrap(want - this.yaw); if (Math.abs(off) > 1.3 && this.speed < .2) { this.face(want, .9); return; }
    this.yaw = wrap(this.yaw + clamp(off * 4, -2.3, 2.3) * dt); const pace = this.def.pace * (this.carry ? .86 : 1) * (last ? clamp(left / .55, .3, 1) : 1) * clamp(1.25 - Math.abs(off), .25, 1); this.speed += clamp(pace - this.speed, -3.2 * dt, 1.8 * dt);
    this.advance(sim, this.pos[0] + Math.cos(this.yaw) * this.speed * dt, this.pos[2] + Math.sin(this.yaw) * this.speed * dt);
    if (Math.hypot(this.pos[0] - this.anchor[0], this.pos[2] - this.anchor[1]) > .5) { this.anchor = [this.pos[0], this.pos[2]]; this.jam = 0; } else if ((this.jam += dt) > 3 && d > 1.2) { this.jam = 0; this.squeeze = 1.6; this.stats.squeezed++; } // face to face in a doorway: edge past
    if (left < this.best - .02) { this.best = left; this.stuck = 0; } else if ((this.stuck += dt) > 2.5) this.balk(sim, d, dt); this.stats.longest = Math.max(this.stats.longest, this.stuck);
  }
  private advance(sim: Sim, x1: number, z1: number) {
    const x0 = this.pos[0], z0 = this.pos[2], [x, z] = sim.keepClear(this, x1, z1), r = moveAlongSurface(sim.nav, this.node, [...this.pos], [x, this.pos[1], z], DEFAULT_QUERY_FILTER);
    if (r.success) { [this.pos[0], this.pos[1], this.pos[2]] = r.position; this.node = r.nodeRef; } this.walked += Math.hypot(this.pos[0] - x0, this.pos[2] - z0); this.groundY = sim.floorAt(this.pos) ?? this.pos[1];
  }
  /** No way forward for a while: try another way round, then something else, and only at the very end slip past. Nobody ever walks through the visitor. */
  private balk(sim: Sim, d: number, dt: number) {
    const aim = this.path[0]; const again = this.stuck > 6 && this.stuck < 6 + dt * 1.5; if (this.stuck < 2.5 + dt * 1.5 || again) { this.stats.rerouted++; const l = Math.hypot(aim[0] - this.pos[0], aim[2] - this.pos[2]) || 1, k = Math.min(.8, l) / l; this.shut.push({ x: this.pos[0] + (aim[0] - this.pos[0]) * k, z: this.pos[2] + (aim[2] - this.pos[2]) * k, until: sim.ticks + 60 * 45 }); const was = this.stuck, old = this.path, long = (w: typeof old) => w.reduce((n, q, i) => n + Math.hypot(q[0] - (i ? w[i - 1] : this.pos)[0], q[2] - (i ? w[i - 1] : this.pos)[2]), 0); this.go(sim); if (!again && d > 1.4 && this.phase === 'walk' && sim.people.some(q => q !== this && Math.hypot(q.pos[0] - this.pos[0], q.pos[2] - this.pos[2]) < 1.6) && long(this.path) > long(old) * 1.3 + 8) { this.path = old; this.shut.pop(); this.squeeze = 1.6; this.stats.squeezed++; this.stats.rerouted--; } /* through half the house to get past somebody in a doorway? Nobody does that: turn sideways */ this.stuck = was + dt; return; }
    if (d < 1.4) { this.remark(sim, 'way', 30); if (this.stuck > 14) { this.phase = 'stand'; this.retry = 1; this.stuck = 0; } return; }
    if (this.stuck > 25) { this.stats.stuck++; this.stuck = 0; this.stats.skipped++; this.phase = 'stand'; this.retry = 1; } // furniture in every way there: do something else
  }
  /** The last step onto the exact place, backwards if need be. */
  private dock(sim: Sim, dt: number) {
    const s = this.stand!; if (!this.seat && (this.spot!.on || this.spot!.with)) { const w = this.standAt(sim, this.spot!); if (!w || Math.hypot(w.at[0] - s.at[0], w.at[2] - s.at[2]) > .1) { this.phase = 'stand'; this.retry = 1; this.stats.skipped++; return; } } // it was moved while they walked up
    if (this.turn) { this.slow(dt); return; } if (Math.abs(wrap(s.yaw - this.yaw)) > .03) { if (Math.abs(wrap(s.yaw - this.yaw)) > .35) { this.speed = 0; this.face(s.yaw, .35); return; } this.yaw = wrap(this.yaw + clamp(wrap(s.yaw - this.yaw), -1.6 * dt, 1.6 * dt)); }
    if (this.glide(sim, s.at, dt) && Math.abs(wrap(s.yaw - this.yaw)) <= .03) { this.yaw = s.yaw; if (this.spot!.pose === 'stand') this.settle(sim); else { this.sitAt(sim); this.phase = 'in'; this.rise = 0; this.slide = 0; this.play(INTO[this.spot!.pose].clip); this.clipT = 0; this.carry = ''; this.hands = null; } }
  }
  private glide(sim: Sim, at: Vec3, dt: number) {
    const dx = at[0] - this.pos[0], dz = at[2] - this.pos[2], l = Math.hypot(dx, dz); if (l < .004) { this.speed = 0; this.groundY = sim.floorAt(this.pos) ?? this.pos[1]; return true; }
    this.speed += clamp(clamp(l * 3, .12, .55) - this.speed, -3 * dt, 1.8 * dt); const m = Math.min(l, this.speed * dt); this.pos[0] += dx / l * m; this.pos[2] += dz / l * m; this.walked += m * (dx * Math.cos(this.yaw) + dz * Math.sin(this.yaw) < 0 ? -1 : 1); this.groundY = sim.floorAt(this.pos) ?? this.pos[1]; return false;
  }
  /** From here on the seat's own place is where the body hangs from. */
  private sitAt(sim: Sim) { const s = this.stand!; this.pos[0] = s.seat[0]; this.pos[2] = s.seat[2]; if (this.spot!.on) { this.seat = sim.items.find(i => i.def.id === this.spot!.on)!; sim.take(this.seat, this); } }
  /** Height of the body above the floor: seats and beds do not grow with people. */
  private lift() { const p = this.spot!.pose; if (p === 'stand') return 0; if (p === 'climb') return this.spot!.top ?? 0; const over = (this.spot!.top ?? INTO[p].high) - INTO[p].high * this.scale; return over * (p === 'sit' ? .5 : 1) * ease(this.rise); }
  private follow(sim: Sim) { const s = this.stand!, f = [Math.cos(s.yaw), Math.sin(s.yaw)], t = (this.spot!.tuck ?? 0) * ease(this.slide); this.pos[0] = s.seat[0] + f[0] * t; this.pos[2] = s.seat[2] + f[1] * t; if (this.seat && this.spot!.tuck) sim.shift(this.seat, [f[0] * t, f[1] * t]); this.groundY = (sim.floorAt([s.nav[0], s.nav[1], s.nav[2]]) ?? s.nav[1]) + this.lift(); }
  private enter(sim: Sim, dt: number) {
    const p = this.spot!.pose as 'sit' | 'lie' | 'climb', long = INTO[p].long;
    if (!this.lying) { if (this.clipT < long) { this.rise = clamp(this.clipT / long * 1.6 - .3, 0, 1); this.follow(sim); return; } this.rise = 1; if (this.spot!.tuck && this.slide < 1) { this.play('sit'); this.slide = Math.min(1, this.slide + dt / 1.1); this.follow(sim); return; } if (this.step!.do !== 'sleep') { this.settle(sim); this.follow(sim); return; } this.lying = true; this.clip = 'lie_down'; this.clipT = 0; }
    this.follow(sim); if (this.clipT >= LIE) this.settle(sim);
  }
  private settle(sim: Sim, straight = false) { this.phase = 'at'; if (this.spot!.away) this.gone = straight || this.gone; if (!straight) { const s = this.step!; if (s.lamps) sim.lamps.set(...s.lamps); if (s.pours) sim.pour(this); if (s.open) sim.admit(s.open, this); if (s.say) this.remark(sim, s.say, 0); } this.speed = 0; const j = this.step!.job; if (this.step!.drive) { this.phase = 'drive'; this.play('idle'); this.carry = 'lead'; sim.setOff(this, this.step!.drive); return; } if (j) this.carry = ''; else if (this.hands && !this.step!.hold && this.hands.kg < .01) this.hands = null; this.stale = 0; this.doing(sim); if (j?.over && !j.every) this.clipT = 0; if (j?.take && !this.hands) this.hands = { vessel: vesselOf(j.what!), what: j.what!, kg: 0, back: j.back }; if (j?.take) this.hands!.what = j.what!; this.left = j?.over && !j.every ? this.step!.for[0] : this.long(); const d = this.step!.door; if (d) sim.setDoor(d[0], d[1], this); if (this.step!.scene) sim.join(this.step!.scene, this); }
  /** The movement asked for, or lying at ease when the table one would eat from has been taken away. */
  private doing(sim: Sim) { this.work = this.step!.do === 'recline_eat' && this.spot!.needs && !sim.inPlace(this.spot!.needs) ? 'recline' : this.step!.do; this.play(this.work); }
  /** The movement that goes with what they do now. */ work = 'idle'; private stale = 0;
  /** Moves the weight that goes with the movement: all at once, over part of it, or steadily. */
  private labour(sim: Sim, dt: number) {
    const s = this.step!, j = s.job; if (!j || this.clip !== this.work) return; const h = sim.harvest, t = j.every ? this.clipT % j.every : this.clipT, end = !!j.over && !j.every && this.left <= dt; let kg = j.over ? t >= j.over[0] && t < j.over[1] || end ? Math.min(j.kg, j.kg / Math.max(1e-3, j.over[1] - j.over[0]) * dt) : 0 : j.kg * dt; let m = 0, tried = kg > 0;
    if (j.take) { if (end || j.over && j.over[1] - j.over[0] <= dt * 1.01 && kg > 0) kg = j.kg; kg = Math.min(kg, j.kg - this.hands!.kg); tried = kg > 1e-6; m = h.take(j.take, kg); this.hands!.kg += m; if (j.every ? this.hands!.kg >= j.kg - 1e-6 : false) this.left = 0; }
    else if (j.give) { if (end) kg = this.hands!.kg; m = h.give(j.give, Math.min(kg, this.hands!.kg)); this.hands!.kg -= m; if (this.hands!.kg < 1e-6) { this.hands!.kg = 0; tried = false; } }
    else if (j.put) { if (end && this.hands) { if (j.into) h.give(j.into, 1); this.hands = null; } tried = false; }
    else m = h.turn(j.from!, j.to!, kg);
    if (tried && !j.over) { this.stale = m > 1e-7 ? 0 : this.stale + dt; if (this.stale > 1.2) this.left = 0; } else if (j.every && tried && m < 1e-7) this.left = Math.min(this.left, j.every - t);
  }
  /** Beside the oxen, for as long as the road takes. */
  private driving(sim: Sim, dt: number) {
    const c = sim.cart!, [x, z] = c.place(c.def.driver[0], c.def.driver[1]), dx = x - this.pos[0], dz = z - this.pos[2], l = Math.hypot(dx, dz), m = Math.min(l, Math.max(c.v * 1.6, .35) * dt); if (l > 1e-6) { this.pos[0] += dx / l * m; this.pos[2] += dz / l * m; } this.pos[1] = sim.cart!.groundAt(this.pos[0], this.pos[2]); this.groundY = sim.floorAt(this.pos) ?? this.pos[1];
    this.speed += clamp(m / dt - this.speed, -3 * dt, 3 * dt); this.walked += m; this.yaw = wrap(this.yaw + clamp(wrap(c.yaw + wrap(c.heading - c.yaw) * .5 - this.yaw) * 3, -1.6, 1.6) * dt);
    if (!c.goal) { this.speed = 0; this.carry = ''; this.place(sim); this.phase = 'stand'; this.retry = .6; this.let(sim); }
  }
  private at(sim: Sim, dt: number, to: number, d: number) {
    this.labour(sim, dt); const step = this.step!, spot = this.spot!, stands = spot.pose === 'stand', free = !BUSY.has(step.do) && step.do !== 'sleep'; if (stands) this.slow(dt); else this.follow(sim);
    if (spot.away) { if (!this.gone) { if (sim.unseen(this.pos[0], this.pos[2], 26)) this.gone = true; } else if (this.left <= dt && this.held < 45 && !sim.unseen(this.pos[0], this.pos[2], 26)) { this.held += dt; return; } } /* nobody appears or vanishes on the road before the visitor's eyes */
    if (this.react && (this.react.left -= dt) <= 0) this.react = null;
if (step.along) this.work = sim.plays(step.along) ? step.do : 'listen'; const talks = this.speech && free; if (this.react && !talks && CLAPS.has(this.work)) { this.play(this.react.clip); } else if (!(this.hefts > 0)) this.play(talks ? stands ? this.carry ? 'idle' : this.speech!.line.id.length % 2 ? 'talk_a' : 'talk_b' : spot.pose === 'sit' ? 'sit_talk' : 'recline_talk' : this.work);
    if (stands && free && (this.near > 1.1 || this.speech?.to === 'visitor') && this.patience < 14 && d > .5) { this.patience += dt; if (!this.turn && !(this.hefts > 0)) this.face(to, .75); } // someone is standing with them, so they face them for a while
    else { if (this.near === 0) this.patience = Math.max(0, this.patience - dt * .4); if (stands && !this.turn && !this.speech && !(this.hefts > 0)) this.face(this.stand!.yaw, this.near < .2 ? .12 : 3); if (this.seat && !sim.stands(this.seat)) this.left = 0; }
    if (step.else && this.left > 1 && (sim.ticks + this.def.id.length * 7) % 60 === 0 && this.block.steps.some(s => !s.else && this.can(sim, s) && [s.at].flat().some(id => !sim.booked.has(id) && !!this.standAt(sim, sim.spots.get(id)!)))) this.left = .5;
    const busy = this.hefts > 0 || this.speech || sim.talking(this) || this.turn || step.pair && this.left <= dt && this.expects(sim, step.pair, dt); if ((this.left -= dt) > 0 || busy) return; if (this.gone && !this.block.steps.some(s => s.at === spot.id)) { this.gone = false; this.held = 0; } if (this.step!.do.startsWith('play_')) sim.applaud(this);
    if (this.called) { /* sent for: off at once */ } else if (this.block.first && this.block === this.blockAt(sim.hours)) { // from the top of the list again; staying put if that is where the work is
      const i = this.order().find(k => { const s = this.block.steps[k], ids = [s.at].flat(); return this.can(sim, s) && (ids.includes(spot.id) || ids.some(id => !sim.booked.has(id) && !!this.standAt(sim, sim.spots.get(id)!))); }); if (i === undefined || this.block.steps[i].hold && step.hold) { this.left = 2; if (!step.else) this.work = stands ? 'idle' : this.work; return; }
      const s = this.block.steps[i]; if ([s.at].flat().includes(spot.id)) { this.index = i; this.step = s; this.carry = s.job ? '' : s.carry ?? ''; if (stands || spot.pose === 'climb') this.settle(sim); else this.left = this.long(); return; } }
    else { const next = this.block.steps[(this.index + 1) % this.block.steps.length]; if (next !== step && (next.at === spot.id) && !(spot.pose === 'lie' && (next.do === 'sleep') !== this.lying)) { this.index = (this.index + 1) % this.block.steps.length; this.step = next; this.carry = next.carry ?? ''; this.settle(sim); return; }
    if (this.block.steps.length === 1 && this.block.steps[0] === step) { this.left = this.long(); return; } }
    if (step.scene) sim.part(step.scene, this); if (stands) { this.phase = 'undock'; this.play('idle'); this.carry = this.hands ? this.load() : this.carry; } else { this.phase = 'out'; if (this.lying) { this.clip = 'lie_down'; this.clipT = 0; } else { this.play('sit'); this.clipT = -9; } }
  }
  /** Whether the other of the two is still on the way here. Nobody waits for ever: after three quarters of a minute, or if the other has turned to something else, they go on alone. */
  private expects(sim: Sim, id: string, dt: number) {
    const p = sim.people.find(q => q.def.id === id), n = this.block.steps.length; if (!p || p.step?.pair !== this.def.id || p.asleep || (p.index - this.index + n) % n === 1 || p.index === this.index && (p.phase === 'at' ? p.left <= dt : p.phase === 'undock' || p.phase === 'stand')) { this.held = 0; return false; }
    return (this.held += dt) < 45 || (this.held = 0, false);
  }
  private leave(sim: Sim, dt: number) {
    const p = this.spot!.pose as 'sit' | 'lie' | 'climb', long = INTO[p].long;
    if (this.lying) { this.follow(sim); if (this.clipT >= LIE) { this.lying = false; this.clip = INTO[p].clip; this.clipT = 0; } return; }
    if (this.slide > 0) { this.play('sit'); this.slide = Math.max(0, this.slide - dt / 1.1); this.follow(sim); this.clipT = -9; return; } if (this.clipT < 0 || this.clip !== INTO[p].clip) { this.clip = INTO[p].clip; this.clipT = 0; }
    this.rise = clamp(1.3 - this.clipT / long * 1.6, 0, 1); this.follow(sim); if (this.clipT < long) return;
    const s = this.stand!; this.pos[0] = s.at[0]; this.pos[2] = s.at[2]; this.groundY = sim.floorAt(s.nav) ?? s.nav[1]; this.phase = 'undock'; this.play('idle');
  }
  private undock(sim: Sim, dt: number) { const s = this.stand!; if (this.hefts > 0) { this.slow(dt); return; } if (!this.glide(sim, s.nav, dt)) return; this.pos[1] = s.nav[1]; this.place(sim); this.phase = 'stand'; this.retry = 0; this.let(sim); }
  /** Seconds into a once-only clip as it should be drawn: getting up is sitting down played backwards. */
  get shown() { if (this.phase !== 'out') return this.clip === 'stow' ? this.clipT : Math.max(0, this.clipT); const long = this.clip === 'lie_down' ? LIE : this.spot && this.spot.pose !== 'stand' ? INTO[this.spot.pose].long : 0; return this.clip === 'lie_down' || this.clip === 'sit_down' || this.clip === 'get_on' || this.clip === 'climb' ? Math.max(0, long - this.clipT) : 0; }

  // ---- talking
  say(sim: Sim, line: { id: string; text: string }, to: Speech['to']) { this.speech = { line, t: 0, long: sim.voice?.[line.id] ?? .7 + line.text.length / 14, to }; this.said.add(line.id); if (to === 'visitor') this.hush = this.speech.long + 3; sim.spoke(this, line); }
  private fits(sim: Sim, l: Line) { const h = sim.hours; return (!l.hours || (l.hours[0] < l.hours[1] ? h >= l.hours[0] && h < l.hours[1] : h >= l.hours[0] || h < l.hours[1])) && !l.unheard?.some(id => { const p = sim.people.find(q => q.def.id === id); return p && !p.asleep && Math.hypot(p.pos[0] - this.pos[0], p.pos[2] - this.pos[2]) < 8; }); }
  private lines(sim: Sim, when: Line['when']) { return this.def.lines.filter(l => l.when === when && this.fits(sim, l)); }
  private last: Record<string, number> = {};
  /** Says something fitting unless they said the like a moment ago. */
  remark(sim: Sim, when: Line['when'], every: number) { if (this.speech || this.asleep || sim.ticks - (this.last[when] ?? -1e9) < every * 60) return false; const all = this.lines(sim, when); if (!all.length) return false; const fresh = all.filter(l => !this.said.has(l.id)), from = fresh.length ? fresh : all; this.last[when] = sim.ticks; this.say(sim, from[Math.floor(this.rnd() * from.length)], 'visitor'); return true; }
  private greet(sim: Sim, d: number, rel: number) {
    if (this.called || this.step?.do.startsWith('play_') && this.phase === 'at' || this.notice < .9 || d > 3.4 || Math.abs(rel) > 1.5 || this.speech || this.hush > 0 || this.phase === 'in' || this.phase === 'out' || sim.talking(this) || sim.quiet > 0) return; if (this.def.rooms.includes(sim.roomId()) && this.phase === 'at' && this.remark(sim, 'private', 240)) return; const day = sim.days * 24 + sim.hours;
    if (this.met < 0) { if (this.remark(sim, sim.dark ? 'night' : 'hello', 30) || this.remark(sim, 'hello', 30)) this.met = day; } else if (day - this.met > 3) { if (this.remark(sim, sim.dark ? 'night' : 'again', 60)) this.met = day; }
  }
  /** The visitor speaks to them. */
  answer(sim: Sim) {
    if (this.speech || this.asleep) return; sim.hush(this); this.near = 3; this.notice = 1; if (this.met < 0) { this.met = sim.days * 24 + sim.hours; if (this.remark(sim, sim.dark ? 'night' : 'hello', 0)) return; }
    const all = this.lines(sim, 'talk'), next = all.find(l => !this.said.has(l.id)); if (next) { this.say(sim, next, 'visitor'); return; } for (const l of all) this.said.delete(l.id); if (all.length) this.say(sim, all[0], 'visitor'); else this.remark(sim, 'again', 0);
  }
  /** Head and eyes follow whoever speaks, then the visitor when noticed; otherwise they wander a little, as anyone's do. */
  private look(sim: Sim, dt: number, d: number, rel: number, v: Vec3) {
    if ((this.glance.t -= dt) < 0) this.glance = { yaw: (this.rnd() - .5) * (this.phase === 'walk' ? .35 : .9), pitch: -.05 - this.rnd() * (this.phase === 'walk' ? .15 : .3), t: 1.4 + this.rnd() * 3.5 };
    const eye = this.groundY + (this.lying || this.spot?.pose === 'lie' && this.resting ? .98 : this.low === 'sit' ? 1.18 : 1.6) * this.scale, other = this.speech?.to === 'visitor' ? null : sim.partner(this); let y: number, p: number, see = false;
    if (other && this.phase === 'at') { const dx = other.pos[0] - this.pos[0], dz = other.pos[2] - this.pos[2]; y = clamp(wrap(Math.atan2(dz, dx) - this.yaw), -1.1, 1.1); p = clamp(Math.atan2((other.low ? 1.15 : 1.6) - (eye - this.groundY), Math.max(.6, Math.hypot(dx, dz))), -.5, .4); see = true; }
    else if (this.notice > .35 && Math.abs(rel) < 2.1) { y = clamp(rel, -1.25, 1.25); p = clamp(Math.atan2(v[1] - eye, Math.max(.5, d)), -.6, .5); see = true; } else { y = this.glance.yaw; p = this.glance.pitch; }
    const a = 1 - Math.exp(-dt * (see ? 6 : 3)); this.gaze.yaw += (y - this.gaze.yaw) * a; this.gaze.pitch += (p - this.gaze.pitch) * a; const own = this.asleep || this.phase === 'in' || this.phase === 'out' ? 0 : see ? BUSY.has(this.clip) && !this.speech ? .75 : 1 : this.clip === 'idle' || this.clip === 'listen' ? 1 : 0; this.attend += (own - this.attend) * (1 - Math.exp(-dt * 3.5));
    if (this.lying && this.clip === 'sleep') { this.blink = Math.min(1, this.blink + dt * 2); return; }
    if ((this.nextBlink -= dt) < 0) { this.blinkT = 0; this.nextBlink = 1.8 + this.rnd() * 4.2; } if (this.blinkT >= 0) { this.blinkT += dt; const t = this.blinkT; this.blink = t < .07 ? t / .07 : t < .11 ? 1 : t < .26 ? 1 - (t - .11) / .15 : 0; if (t > .26) this.blinkT = -1; } else this.blink = Math.max(0, this.blink - dt * 3);
  }
}
