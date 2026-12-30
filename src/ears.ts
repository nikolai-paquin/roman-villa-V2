import type { Sim } from './engine/sim.ts';

export type Bus = 'voices' | 'sounds' | 'music';
/** The visitor's ears: one place through which voices, sounds and music are heard, with the echo of the room they are in. */
export class Ears {
  ctx: AudioContext | null = null; bus!: Record<Bus, GainNode>; private rooms!: Record<Bus, GainNode>; private readonly levels: Record<Bus, number> = { voices: 1, sounds: 1, music: 1 };
  /** `plain`: a phone, where cheaper sound placing and smaller recordings are used. */
  readonly plain: boolean;
  constructor(plain = false) { this.plain = plain; }
  get awake() { return this.ctx?.state === 'running'; }
  level(of: Bus, v: number) { this.levels[of] = v; if (this.ctx) this.bus[of].gain.setTargetAtTime(v, this.ctx.currentTime, .05); }
  /** Browsers only allow sound after a click, so this is called from one. */
  wake() {
    if (!this.ctx) {
      const c = this.ctx = new AudioContext({ latencyHint: this.plain ? 'balanced' : 'interactive' }), squeeze = c.createDynamicsCompressor(); squeeze.threshold.value = -14; squeeze.ratio.value = 3; squeeze.connect(c.destination);
      // plaster and stone: a short, soft echo made here rather than downloaded
      const n = Math.round(c.sampleRate * (this.plain ? .5 : .85)), tail = c.createBuffer(this.plain ? 1 : 2, n, c.sampleRate); for (let k = 0; k < tail.numberOfChannels; k++) { const d = tail.getChannelData(k); let soft = 0; for (let i = 0; i < n; i++) { const t = i / n; soft += ((Math.random() * 2 - 1) - soft) * (.75 - .55 * t); d[i] = i < c.sampleRate * .012 ? 0 : soft * (1 - t) ** 3.2; } }
      const echo = c.createConvolver(); echo.buffer = tail; echo.connect(squeeze); const gain = (v: number, to: AudioNode) => { const g = c.createGain(); g.gain.value = v; g.connect(to); return g; };
      this.bus = {} as Record<Bus, GainNode>; this.rooms = {} as Record<Bus, GainNode>; for (const b of ['voices', 'sounds', 'music'] as const) { this.bus[b] = gain(this.levels[b], squeeze); this.rooms[b] = gain(.1, echo); this.bus[b].connect(this.rooms[b]); }
    }
    void this.ctx.resume();
  }
  rest() { void this.ctx?.suspend(); }
  /** Where the head is and which way it points, and how much the walls answer (0 to 1). */
  update(sim: Sim, answer: number) {
    const c = this.ctx; if (!c || c.state !== 'running') return; const l = c.listener, [x, y, z] = sim.eye, [a, b, d] = sim.look, t = c.currentTime;
    if (l.positionX) { l.positionX.setTargetAtTime(x, t, .02); l.positionY.setTargetAtTime(y, t, .02); l.positionZ.setTargetAtTime(z, t, .02); l.forwardX.setTargetAtTime(a, t, .02); l.forwardY.setTargetAtTime(b, t, .02); l.forwardZ.setTargetAtTime(d, t, .02); } else { l.setPosition(x, y, z); l.setOrientation(a, b, d, 0, 1, 0); }
    this.rooms.voices.gain.setTargetAtTime(answer, t, .2); this.rooms.sounds.gain.setTargetAtTime(answer * .8, t, .2); this.rooms.music.gain.setTargetAtTime(answer * .9, t, .2);
  }
}
