import type { Vec3 } from './engine/schema.ts';
import type { Sim } from './engine/sim.ts';
import type { Person } from './engine/people.ts';
import { along, carry, during, madeOf, underfoot, type SoundPlan } from './engine/sounds.ts';
import type { Ears } from './ears.ts';
import { home } from './home.ts';

interface Clip { loop: boolean; takes: [number, number][]; gain?: number }
interface Loop { id: string; source: AudioBufferSourceNode | null; gain: GainNode; dull: BiquadFilterNode; pan: PannerNode | null; want: number; idle: number; begun: boolean }
/** One sound wanted now: which, how loud, and from where. */
interface Wish { key: string; id: string; level: number; at: Vec3 | null; dull: number; music?: number }
const CALLS: Record<string, string> = { bleat: 'sheep', honk: 'goose-honk', hiss: 'goose-hiss', quack: 'duck', coo: 'dove-coo', song: 'thrush', clatter: 'wings', cry: 'peacock' }, REACH: Record<string, number> = { bleat: 55, bark: 120, honk: 60, hiss: 14, quack: 35, coo: 26, song: 40, clatter: 32, cry: 140 };
const NOISES: Record<string, [string, number, number]> = { knock: ['knock', 1, 40], bar: ['bar', .8, 24], open: ['door-open', .6, 20], shut: ['door-shut', .75, 26], pour: ['pour', .5, 9], sip: ['sip', .3, 3], bite: ['bite', .35, 3], light: ['light', .35, 6], snuff: ['snuff', .3, 5], clap: ['clap', .55, 24], sit: ['sit', .35, 9], grab: ['grab', .3, 6], drop: ['drop-wood', .6, 18] };

/** Everything that is heard and is not speech: the air, water and fire, work, steps, animals, doors, things, and the music. */
export class Sounds {
  /** What has been played lately, for looking into it. */ readonly log: string[] = [];
  /** When each animal was last heard, so that a flock is not a machine. */ private readonly heard = new Map<string, number>();
  private readonly ears: Ears; private readonly plan: SoundPlan; private readonly clips: Record<string, Clip>; private readonly base: string; private readonly kept = new Map<string, { data: AudioBuffer | null; bytes: number; used: number }>(); private readonly loops = new Map<string, Loop>(); private readonly due = new Map<string, number>(); private readonly last = new Map<string, number>(); private now = 0; private since = 0; private walked = 0; private was: Vec3 | null = null; private readonly feet = new Map<string, number>(); private barks = 0; private rolled = 0; private piece = -1; private live = 0; private wishes: Wish[] = [];
  private constructor(ears: Ears, plan: SoundPlan, base: string, clips: Record<string, Clip>) { this.ears = ears; this.plan = plan; this.base = base; this.clips = clips; }
  static async load(ears: Ears, plan: SoundPlan | undefined, base = home + '/house/sounds/') { const r = plan && await fetch(base + 'sounds.json').catch(() => null); return r && r.ok && r.headers.get('content-type')?.includes('json') ? new Sounds(ears, plan!, base, await r.json()) : null; }

  // ---- recordings: fetched when first wanted, and let go when others need the room
  private need(id: string): AudioBuffer | null {
    const c = this.ears.ctx; if (!c || !this.clips[id]) return null; const k = this.kept.get(id); if (k) { k.used = this.now; return k.data; } const entry = { data: null as AudioBuffer | null, bytes: 0, used: this.now }; this.kept.set(id, entry);
    // a phone keeps them at half the sharpness, in half the memory
    const read = (d: ArrayBuffer) => this.ears.plain ? new OfflineAudioContext(1, 1, 24000).decodeAudioData(d) : c.decodeAudioData(d);
    fetch(`${this.base}${id}.m4a`).then(r => r.ok ? r.arrayBuffer() : Promise.reject(new Error(String(r.status)))).then(read).then(b => { entry.data = b; entry.bytes = b.length * b.numberOfChannels * 4; this.tidy(); }).catch(e => console.warn(`The sound "${id}" could not load:`, e)); return null;
  }
  private tidy() { let all = 0; for (const k of this.kept.values()) all += k.bytes; const most = this.ears.plain ? 26e6 : 90e6, busy = new Set([...this.loops.values()].map(l => l.id)); for (const [id, k] of [...this.kept].sort((a, b) => a[1].used - b[1].used)) { if (all < most) return; if (busy.has(id) || !k.data || this.now - k.used < 5) continue; all -= k.bytes; this.kept.delete(id); } }
  get memory() { let all = 0; for (const k of this.kept.values()) all += k.bytes; return all; }
  /** Fetches the sounds that must be there at once: steps, hands, doors. */
  ready() { for (const id of ['step-stone', 'step-earth', 'step-gravel', 'step-grass', 'door-open', 'door-shut', 'grab', 'sit']) this.need(id); }

  // ---- single sounds
  private place(at: Vec3 | null): PannerNode | null { if (!at) return null; const p = this.ears.ctx!.createPanner(); p.panningModel = 'equalpower'; p.distanceModel = 'linear'; p.rolloffFactor = 0; p.positionX.value = at[0]; p.positionY.value = at[1]; p.positionZ.value = at[2]; return p; }
  one(id: string, at: Vec3 | null, level: number, dull = 16000, rate = 1): boolean {
    if (level < .006) return false; const c = this.ears.ctx!, b = this.need(id), clip = this.clips[id]; if (!b || !clip || this.live > (this.ears.plain ? 8 : 18)) return false; let k = Math.floor(Math.random() * clip.takes.length); if (k === this.last.get(id)) k = (k + 1) % clip.takes.length; this.last.set(id, k);
    const [start, long] = clip.takes[k], s = c.createBufferSource(), g = c.createGain(), pan = this.place(at); s.buffer = b; s.playbackRate.value = rate * (.96 + Math.random() * .08); g.gain.value = level * (clip.gain ?? 1); let end: AudioNode = s; if (dull < 15000) { const f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = dull; end = end.connect(f); } end = end.connect(g); if (pan) end = end.connect(pan); end.connect(this.ears.bus.sounds); s.start(0, start, long); this.live++; s.onended = () => { this.live--; g.disconnect(); pan?.disconnect(); }; if (this.log.push(id) > 200) this.log.shift(); return true;
  }

  // ---- what never stops: started when wanted, faded when not
  private keep(list: Wish[]) {
    const c = this.ears.ctx!, t = c.currentTime, seen = new Set<string>();
    for (const w of list) {
      const clip = this.clips[w.id]; if (!clip) continue; let l = this.loops.get(w.key); if (l && l.id !== w.id) { this.drop(l); this.loops.delete(w.key); l = undefined; } const b = this.need(w.id); if (!l && !b) continue; seen.add(w.key);
      if (!l) { const gain = c.createGain(), dull = c.createBiquadFilter(), pan = this.place(w.at); gain.gain.value = 0; dull.type = 'lowpass'; dull.frequency.value = w.dull; dull.connect(gain); if (pan) gain.connect(pan).connect(this.ears.bus[w.music === undefined ? 'sounds' : 'music']); else gain.connect(this.ears.bus.sounds); l = { id: w.id, source: null, gain, dull, pan, want: 0, idle: 0, begun: false }; this.loops.set(w.key, l); if (this.log.push(`${w.id}~`) > 200) this.log.shift(); }
      if (!l.source && b && !l.begun) { const s = c.createBufferSource(), [a, long] = clip.takes[0]; s.buffer = b; if (w.music === undefined) { s.loop = true; s.loopStart = a; s.loopEnd = Math.min(b.duration, a + long); s.start(0, a + Math.random() * long * .9); } else if (w.music < long) s.start(0, a + Math.max(0, w.music), long - w.music); s.connect(l.dull); l.source = s; l.begun = true; }
      l.want = w.level * (clip.gain ?? 1); l.idle = 0; l.gain.gain.setTargetAtTime(l.want, t, w.at ? .18 : .9); l.dull.frequency.setTargetAtTime(w.dull, t, .15); if (l.pan && w.at) { l.pan.positionX.setTargetAtTime(w.at[0], t, .06); l.pan.positionY.setTargetAtTime(w.at[1], t, .06); l.pan.positionZ.setTargetAtTime(w.at[2], t, .06); }
    }
    for (const [key, l] of this.loops) if (!seen.has(key)) { if (l.idle++ === 0) l.gain.gain.setTargetAtTime(0, t, .4); if (l.idle > 14) { this.drop(l); this.loops.delete(key); } }
  }
  private drop(l: Loop) { try { l.source?.stop(); } catch { /* never begun */ } l.source?.disconnect(); l.gain.disconnect(); l.dull.disconnect(); l.pan?.disconnect(); }
  /** After the clock has jumped, or the visitor has. */
  cut() { for (const [k, l] of this.loops) { this.drop(l); this.loops.delete(k); } this.due.clear(); this.feet.clear(); this.was = null; this.piece = -1; }

  // ---- the villa, several times a second
  /** `sees` tells whether a place is in the open or in a room that can be seen from here. `dog` counts the watchdog's barks as it is drawn, or is null when it is not. */
  update(sim: Sim, dt: number, sees: (x: number, z: number) => boolean, dog: number | null) {
    if (!this.ears.awake) { sim.noises(); sim.creatures?.sounds(); return; } this.now += dt; const p = this.plan, [x, , z] = sim.eye, room = sim.roomId(), inside = sim.indoors, airy = room ? p.airy[room] ?? (inside ? .16 : 1) : 1;
    const far = (at: readonly number[]) => Math.hypot(at[0] - x, at[2] - z), roomAt = (ax: number, az: number) => { for (const b of sim.built) { const r = b.roomAt(ax, az); if (r) return r; } return null; };
    /** What a wall or a door between leaves of a sound: strength and brightness. */
    const through = (at: readonly number[]): [number, number] => { const there = roomAt(at[0], at[2]); if (there && there === room) return [1, 16000]; const open = there ? p.airy[there] ?? .16 : 1; if (there && !sees(at[0], at[2])) return [.32 + .3 * Math.min(open, airy), 600 + 1500 * Math.min(open, airy)]; if (inside && !there) return [.3 + .7 * airy, 900 + 11000 * airy * airy]; return [there ? 1 : 1, 14000]; };
    const once = (id: string, at: Vec3, loud: number, reach: number, rate = 1) => { const d = far(at); if (d >= reach) return; const [k, dull] = through(at); this.one(id, at, loud * k * carry(d, reach), Math.min(dull, 16000 - 11000 * Math.min(1, d / 90)), rate); };

    // doors, hands, cups
    for (const n of sim.noises()) { const e = NOISES[n.what]; if (!e) continue; let id = e[0]; if (n.what === 'grab' || n.what === 'drop') { const of = madeOf(p, sim.items.find(i => i.def.id === n.id)?.def.name ?? ''); id = n.what === 'drop' ? `drop-${of}` : of === 'soft' ? 'cloth' : 'grab'; } once(id, n.at, e[1] * Math.min(1, .4 + n.loud * .6), e[2]); }
    // animals
    for (const s of sim.creatures?.sounds() ?? []) { if (s.steady || s.what === 'hum' || s.what === 'rush') continue; if (s.what === 'bark') { if (s.id === 'watchdog') { if (dog === null) once('dog-bark', s.at, s.loud, REACH.bark); } else once('dog-small', s.at, s.loud * .7, REACH.bark); continue; } if (this.now - (this.heard.get(s.what) ?? -9) < (s.what === 'song' ? 1.1 : .3) || far(s.at) > REACH[s.what]) continue; this.heard.set(s.what, this.now); once(CALLS[s.what], s.at, s.loud * .7, REACH[s.what], s.id.length % 2 ? 1 : .94); }
    const w = sim.creatures?.watch; if (dog !== null && w) { if (dog > this.barks) once('dog-bark', [w.dog.x, w.dog.y + .6, w.dog.z], .95, REACH.bark, .93); this.barks = dog; } else if (dog === null) this.barks = 0;
    this.steps(sim, dt, once);

    if ((this.since += dt) < .12) return; const step = this.since; this.since = 0; const h = sim.hours, list: Wish[] = [];
    // the air
    for (const a of p.air) { let k = along(a.hours, h); const c = a.home ?? a.away; if (c) { const d = Math.hypot(x - c[0], z - c[1]), e = Math.min(1, Math.max(0, (d - c[2] + 15) / 30)); k *= a.home ? 1 - e : e; } k *= .1 + .9 * airy; if (k > .02) list.push({ key: a.id, id: a.id, level: k * .8, at: null, dull: 700 + 15000 * airy * airy }); }
    const near: Wish[] = [], wish = (key: string, id: string, at: Vec3, loud: number, reach: number) => { const d = far(at); if (d >= reach) return; const [k, dull] = through(at), level = loud * k * carry(d, reach); if (level > .008) near.push({ key, id, level, at, dull }); };
    p.steady.forEach((s, i) => { if (!s.hours || during(h, s.hours)) wish(`s${i}`, s.id, [...s.at], s.loud, s.reach); });
    for (const q of sim.people) {
      if (q.gone || q.phase !== 'at' || !q.step || far(q.pos) > 20) continue; const e = p.work[q.work] ?? p.work[q.step.do], at: Vec3 = [q.pos[0], q.groundY + 1, q.pos[2]]; if (e) wish(`w-${q.def.id}`, e[0], at, e[1], e[2]);
      const b = p.beats[q.work]; if (b && this.wait(`b-${q.def.id}`, step, b[3], b[3])) once(b[0], at, b[1], b[2]);
    }
    if (sim.wade) wish('wade', 'tread', [x, sim.groundY + .3, z], .55, 9); if (sim.wheel.v > .1) wish('wheel', 'cartwheels', [75, 2, 14.6], Math.min(.4, sim.wheel.v * .3), 14); if ([...sim.turns.values()].some(v => v > 0)) wish('turns', 'press', [70, 1.2, 38], .8, 18);
    for (const s of sim.creatures ? [sim.creatures.def.bees] : []) if (h > 7.5 && h < 17.3) { const bx = Math.min(s.hives.x[1], Math.max(s.hives.x[0], x)); wish('bees', 'bees', [bx, .9, s.hives.z], .5, 12); }
    const held = sim.held; if (held?.mode === 'drag') { const t = held.item.body.translation(), v = held.item.body.linvel(), speed = Math.hypot(v.x, v.z); if (speed > .12) wish('drag', 'drag', [t.x, .3, t.z], Math.min(.6, speed * .7), 14); }
    const cart = sim.cart; if (cart && Math.abs(cart.v) > .05) { const at: Vec3 = [cart.axle[0], 1, cart.axle[1]]; wish('cart', 'cartwheels', at, Math.min(.85, .35 + Math.abs(cart.v) * .5), 45); if (cart.s - this.rolled > .62 || cart.s < this.rolled) { this.rolled = cart.s; once('hoof', [cart.yoke[0], .2, cart.yoke[1]], .45, 24); } }
    // people talking in a room one is not in
    { const c = p.company, groups = new Map<string, { n: number; at: Vec3 }>(); for (const q of sim.people) { if (q.gone || q.asleep || !q.low || q.phase !== 'at' || !q.step?.scene || far(q.pos) > c.reach) continue; const g = groups.get(q.step.scene) ?? { n: 0, at: [0, 0, 0] as Vec3 }; g.n++; g.at[0] += q.pos[0]; g.at[1] += q.groundY + 1; g.at[2] += q.pos[2]; groups.set(q.step.scene, g); } for (const [id, g] of groups) { if (g.n < c.least) continue; const at: Vec3 = [g.at[0] / g.n, g.at[1] / g.n, g.at[2] / g.n], d = far(at); if (d > 5) wish(`c-${id}`, c.id, at, c.loud * Math.min(1, (d - 5) / 4), c.reach); } }
    // now and then
    p.calls.forEach((c, i) => { if (!during(h, c.hours) || !this.wait(`c${i}`, step, ...c.every)) return; let at: Vec3 | null = null; if (c.at === 'hens') { const b = sim.world.hens; at = b ? [b.home[0] + Math.random() * 6 - 3, .3, b.home[1] - Math.random() * 6] : null; } else if (c.at === 'flock') { const all = sim.creatures?.fold.all.filter(a => a.kind !== 'dog'); const a = all?.[Math.floor(Math.random() * all.length)]; at = a ? [a.x, a.y + .6, a.z] : null; } else at = [...c.at]; if (at) once(c.id, at, c.loud, c.reach, .94 + (i % 4) * .04); });
    // the music, from where it is being played, and at the moment the hands have reached
    { const m = p.music, a = sim.people.find(q => q.def.id === m.by), b = sim.people.find(q => q.def.id === m.with); if (a && sim.plays(m.by)) { const t = Math.max(0, m.long - a.stays); if (this.piece < 0) this.piece = Math.floor(((h + 24) % 24 - 17.55) * 5 * 60 / 142); const id = m.pieces[((this.piece % m.pieces.length) + m.pieces.length) % m.pieces.length], at: Vec3 = b && sim.plays(m.with) ? [(a.pos[0] + b.pos[0]) / 2, a.groundY + 1.1, (a.pos[2] + b.pos[2]) / 2] : [a.pos[0], a.groundY + 1.1, a.pos[2]], d = far(at); if (d < m.reach) { const [k, dull] = through(at); near.push({ key: 'music', id, level: m.loud * k * Math.max(.0, 1 / (1 + Math.max(0, d - 2) / 7) * Math.min(1, (m.reach - d) / 20)), at, dull, music: t }); } } else this.piece = -1; }
    near.sort((a, b) => +(b.music !== undefined) - +(a.music !== undefined) || b.level - a.level); near.length = Math.min(near.length, this.ears.plain ? 5 : 9); this.keep([...list, ...near]); this.wishes = [...list, ...near];
  }
  /** True each time a wait of between `a` and `b` seconds has passed. */
  private wait(key: string, dt: number, a: number, b: number) { const t = this.due.get(key); if (t === undefined) { this.due.set(key, a * Math.random() + .3); return false; } if (t > dt) { this.due.set(key, t - dt); return false; } this.due.set(key, a + Math.random() * (b - a)); return true; }
  private steps(sim: Sim, dt: number, once: (id: string, at: Vec3, loud: number, reach: number, rate?: number) => void) {
    const p = this.plan, floorAt = (x: number, z: number) => { for (const b of sim.built) { const r = b.roomAt(x, z); if (r) return b.complex.rooms.find(q => q.id === r)?.floorColor ?? null; if (r === '') return '#b9775a'; } return null; }, [x, , z] = sim.pos;
    if (this.was) { const d = Math.hypot(x - this.was[0], z - this.was[2]), v = dt > 0 ? d / dt : 0; if (d > 3) this.walked = 0; else if (!sim.seat) { this.walked += d; const { walk, run } = sim.settings, fast = v > (walk + run) / 2, stride = fast ? Math.max(1.12, run / 3.75) : Math.max(.74, walk / 2.57); /* as many steps a second at any pace */ if (this.walked > stride) { this.walked = 0; const on = sim.wade ? 'water' : underfoot(p, floorAt(x, z), x, z); this.one(`step-${on}`, null, on === 'stone' ? .16 : on === 'wood' ? .2 : .15, 16000, fast ? 1.06 : 1); } } } this.was = [...sim.pos];
    let n = 0; for (const q of [...sim.people].filter(q => !q.gone && q.speed > .2).map(q => [Math.hypot(q.pos[0] - x, q.pos[2] - z), q] as [number, Person]).sort((a, b) => a[0] - b[0])) { const [d, who] = q; if (d > 16 || ++n > (this.ears.plain ? 2 : 5)) break; const k = Math.floor(who.walked / .68), had = this.feet.get(who.def.id); this.feet.set(who.def.id, k); if (had === undefined || had === k) continue; once(`step-${underfoot(p, floorAt(who.pos[0], who.pos[2]), who.pos[0], who.pos[2])}`, [who.pos[0], who.groundY + .1, who.pos[2]], .17, 16, .97 + who.scale % .05); }
  }
  /** For looking into it: what is sounding now. */
  get state() { return { loops: [...this.loops].map(([k, l]) => `${k}:${l.id} ${l.want.toFixed(3)}${l.source ? '' : ' waiting'}`), live: this.live, megabytes: +(this.memory / 1e6).toFixed(1), wishes: this.wishes.length }; }
}
