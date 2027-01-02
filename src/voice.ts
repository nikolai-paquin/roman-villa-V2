import type { Person } from './engine/people.ts';
import type { Sim } from './engine/sim.ts';
import type { Ears } from './ears.ts';
import { home } from './home.ts';
import { mouthAt, openTrack, type Track } from './engine/speech.ts';
interface Note { /** Seconds. */ s: number; /** Its sounds, one after the other (engine/speech.ts). */ l: string }
interface Playing { who: Person; id: string; source: AudioBufferSourceNode | null; /** The clock's time at which the line's first moment was, or would have been, heard. */ began: number; pan: PannerNode; dull: BiquadFilterNode; gain: GainNode }

/** Everyone's recorded lines: fetched when someone is near, and heard from where they stand. */
export class Voices {
  private readonly base: string; private readonly ears: Ears; private readonly notes: Record<string, Note>; private readonly kept = new Map<string, Promise<AudioBuffer | null>>(); private readonly playing = new Map<Person, Playing>(); private tick = 0;
  private constructor(ears: Ears, base: string, notes: Record<string, Note>) { this.ears = ears; this.base = base; this.notes = notes; }
  static async load(ears: Ears, base = home + '/house/voices/') { const r = await fetch(base + 'voices.json').catch(() => null); return r?.ok && r.headers.get('content-type')?.includes('json') ? new Voices(ears, base, await r.json()) : null; }
  private get ctx() { return this.ears.ctx; }
  /** Seconds each line lasts, for the simulation. */
  get times(): Record<string, number> { return Object.fromEntries(Object.entries(this.notes).map(([k, n]) => [k, n.s])); }
  private fetch(id: string) { let b = this.kept.get(id); if (!b && this.ctx && this.notes[id]) { const c = this.ctx; b = fetch(`${this.base}${id}.m4a`).then(r => r.ok ? r.arrayBuffer() : Promise.reject(new Error(String(r.status)))).then(d => c.decodeAudioData(d)).catch(e => { console.warn(`The line "${id}" could not load:`, e); return null; }); this.kept.set(id, b); if (this.kept.size > (this.ears.plain ? 24 : 70)) this.kept.delete(this.kept.keys().next().value!); } return b ?? Promise.resolve(null); }
  say(who: Person, id: string) {
    const c = this.ctx; if (!c || !this.notes[id]) return; this.hush(who); const pan = c.createPanner(), dull = c.createBiquadFilter(), gain = c.createGain(); pan.panningModel = this.ears.plain ? 'equalpower' : 'HRTF'; pan.distanceModel = 'inverse'; pan.refDistance = 1.7; pan.rolloffFactor = 1.15; dull.type = 'lowpass'; dull.frequency.value = 16000; const p: Playing = { who, id, source: null, began: 0, pan, dull, gain }; this.playing.set(who, p); this.place(p, null, true);
    dull.connect(gain).connect(pan).connect(this.ears.bus.voices); void this.fetch(id).then(b => { if (!b || this.playing.get(who) !== p) return; const late = who.speech?.line.id === id ? who.speech.t : 0; const s = c.createBufferSource(); s.buffer = b; s.connect(dull); const skip = late > .25 ? late : 0; s.start(0, skip); p.began = c.currentTime - skip; p.source = s; s.onended = () => { if (this.playing.get(who) === p) this.playing.delete(who); gain.disconnect(); pan.disconnect(); }; });
  }
  private hush(who: Person) { const p = this.playing.get(who); if (!p) return; this.playing.delete(who); if (this.ctx) p.gain.gain.setTargetAtTime(0, this.ctx.currentTime, .04); p.source?.stop(this.ctx!.currentTime + .2); }
  private place(p: Playing, clear: boolean | null, now = false) { const c = this.ctx!, t = c.currentTime, [x, , z] = p.who.pos, low = p.who.spot?.pose === 'stand' || !p.who.resting ? 1.55 : 1.05, set = (a: AudioParam, v: number, s: number) => now ? a.setValueAtTime(v, t) : a.setTargetAtTime(v, t, s); set(p.pan.positionX, x, .05); set(p.pan.positionY, p.who.groundY + low, .05); set(p.pan.positionZ, z, .05); if (clear !== null) { set(p.dull.frequency, clear ? 16000 : 850, .15); set(p.gain.gain, clear ? 1 : .4, .15); } }
  private readonly tracks = new Map<string, Track>(); private track(id: string) { let t = this.tracks.get(id); const l = this.notes[id]?.l; if (!t && l) { if (this.tracks.size > 40) this.tracks.delete(this.tracks.keys().next().value!); this.tracks.set(id, t = openTrack(id, l)); } return t; }
  /** What someone's mouth does at this moment, in the order of MOUTHS, and how much weight lies on the word. Nobody speaking: null. */
  readonly mouth = (who: Person, out: Float32Array): number | null => { const s = who.speech; if (!s) return null; const T = this.track(s.line.id); if (!T) return null; const q = this.playing.get(who), t = q?.source && q.id === s.line.id && this.ctx!.state === 'running' ? this.ctx!.currentTime - q.began : s.t; if (t > T.long + .3) return null; mouthAt(T, t, out); return T.stress(t); };
  /** Keeps voices in place. `clear` tells whether nothing solid stands between. */
  update(sim: Sim, clear: (who: Person) => boolean) {
    const c = this.ctx; if (!c || c.state !== 'running') return; const [x, , z] = sim.eye; for (const p of [...this.playing.values()]) { if (p.who.speech?.line.id !== p.id && p.source) { this.hush(p.who); continue; } this.place(p, clear(p.who)); }
    if (++this.tick % 40) return; // fetch what whoever is near will probably say next
    const near = sim.people.filter(p => !p.asleep && Math.hypot(p.pos[0] - x, p.pos[2] - z) < 9).sort((p, q) => Math.hypot(p.pos[0] - x, p.pos[2] - z) - Math.hypot(q.pos[0] - x, q.pos[2] - z)).slice(0, 3); for (const p of near) { const of = (w: string) => p.def.lines.filter(q => q.when === w); for (const q of [...p.met < 0 ? of('hello') : of('again'), ...of('talk').filter(q => !p.said.has(q.id)).slice(0, 2)]) void this.fetch(q.id); const s = p.phase === 'at' && p.step?.scene ? sim.scenes.get(p.step.scene) : null; for (const q of s?.def.lines.slice(s.i, s.i + 3) ?? []) void this.fetch(q.id); }
  }
}
