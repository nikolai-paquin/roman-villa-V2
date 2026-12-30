/** One kind of thing the estate is made of: how many of them there are and how many are in, how far the work on them has come (0..1), and how much of the whole work they are. */
export interface Part { name: string; done: number; total: number; share: number; weight: number }

const KEY = 'villa-loading', STEPS = 20;
/** When each twentieth of the work is usually done, in seconds: for someone who has never been here, and for someone whose browser still has everything. */
const FIRST = [0, .8, 1.6, 2.4, 3.4, 4.6, 6.4, 8.6, 11.4, 13.6, 15.4, 17.2, 19, 20.8, 22.6, 24.6, 26.6, 29, 31.6, 35, 39], AGAIN = [0, .6, .9, 1.2, 1.6, 2, 2.5, 3.1, 3.8, 4.5, 5.2, 5.9, 6.6, 7.3, 8.1, 8.8, 9.5, 10.3, 11.4, 12.5, 13.2];
/** A phone waits only for what lies near, and that comes in evenly. */
const PHONE = Array.from({ length: STEPS + 1 }, (_, i) => i * .5);
const at = (list: number[], p: number) => { const q = Math.min(1, Math.max(0, p)) * STEPS, i = Math.min(STEPS - 1, Math.floor(q)); return list[i] + (list[i + 1] - list[i]) * (q - i); };
const count = new Intl.NumberFormat('en-US');

/** In words, and rounded: nobody can promise a second. */
export function inWords(seconds: number): string {
  if (seconds >= 100) return `About ${Math.round(seconds / 60)} minutes left`;
  if (seconds >= 52) return 'About a minute left';
  if (seconds > 7) return `About ${Math.max(10, Math.round(seconds / 5) * 5)} seconds left`;
  return 'A few seconds left';
}

/**
 * What the main screen says while the estate comes in: how much is done, what is arriving at the moment, and how long it will take.
 * Work does not go evenly: a hundred plants stand sooner than one person is dressed. So the page remembers when each twentieth of it was
 * done last time. That gives a bar that moves evenly, where half way along means half the time, and a guess of the rest, which is
 * stretched or squeezed by how fast this visit really goes.
 */
export class Loading {
  /** What is written on the bar, and under it. */ text = { percent: '0%', name: 'Getting started', count: '', left: '' };
  /** 0..1, as shown. */ shown = 0;
  private readonly usual: number[]; private readonly own: number[] = [0]; private readonly known: boolean; private readonly seen: [number, number][] = [[0, 0]];
  private clock = 0; private last = 0; private p = 0; private left = -1; private still = 0; private whole = true; private part = ''; private since = -9; private readonly counts = new Map<string, number>(); private readonly moved = new Map<string, number>(); private readonly named = new Set<string>(); private fresh: string[] = []; private readonly kind: string;
  private readonly box: Pick<Storage, 'getItem' | 'setItem'> | null;
  constructor(kind: string, box: Pick<Storage, 'getItem' | 'setItem'> | null = null) {
    this.box = box; this.kind = `${KEY}-${kind}`; let was: number[] | null = null; try { const v = JSON.parse(box?.getItem(this.kind) ?? 'null') as { t?: unknown; first?: boolean } | null, t = v?.t; if (Array.isArray(t) && t.length === STEPS + 1 && t.every((s, i) => Number.isFinite(s) && (!i || s >= t[i - 1])) && t[STEPS] > 1) was = v!.first && kind !== 'phone' ? AGAIN : t as number[]; } catch { /* nothing kept, or not by us */ }
    this.known = !!was; this.usual = was ?? (kind === 'phone' ? PHONE : FIRST);
  }
  /** `now` in seconds since the page began to load. Time spent in the background does not count: hardly anything happens there. */
  update(now: number, parts: Part[], done: boolean, watched = true) {
    const dt = Math.max(0, now - this.last); this.last = now; if (watched && dt < 5 || !this.clock) this.clock += dt; else this.whole = false;
    const all = parts.reduce((n, q) => n + q.weight, 0), p = done ? 1 : Math.min(.995, all ? parts.reduce((n, q) => n + q.weight * Math.min(1, q.share), 0) / all : 0), c = this.clock, T = this.usual, end = T[STEPS];
    if (p > this.p + 1e-6) { this.p = p; this.still = 0; } else this.still += dt; while (this.own.length <= Math.floor(this.p * STEPS + 1e-9)) this.own.push(c); this.seen.push([c, this.p]); while (this.seen.length > 2 && this.seen[1][0] < c - 8) this.seen.shift();
    // how fast it goes: over the whole time and over the last few seconds, against what is usual
    const t = at(T, this.p), [c0, p0] = this.seen[0], overall = (c + 1.2) / (t + 1.2), lately = (c - c0 + 1.5) / (t - at(T, p0) + 1.5), pace = c > 8 ? (overall + lately) / 2 : overall, guess = Math.max(done ? 0 : .5, pace * (end - t));
    this.left = this.left < 0 ? guess : Math.max(0, this.left - dt) + (guess - Math.max(0, this.left - dt)) * Math.min(1, dt * (guess < this.left ? .9 : .45));
    this.shown = done ? 1 : Math.max(this.shown, Math.min(.99, this.shown + (t / end - this.shown) * Math.min(1, dt * 3.5)));
    this.name(c, parts); const it = parts.find(q => q.name === this.part);
    this.text = { percent: `${Math.floor(this.shown * 100 + 1e-6)}%`, name: it?.name ?? 'Getting started', count: it?.total ? `${count.format(it.done)} / ${count.format(it.total)}` : '', left: this.still > 9 ? 'Still working. A slow connection takes longer.' : c < 1.2 && !this.known ? '' : inWords(this.left) };
    if (done && this.whole && this.own.length > STEPS) { this.whole = false; try { this.box?.setItem(this.kind, JSON.stringify({ t: this.own.map(s => +s.toFixed(1)), first: !this.known })); } catch { /* private window */ } }
  }
  /** Several kinds come in side by side. Each is named once it begins to arrive, even if that is over in a moment; after that the one that moved last, long enough to be read. */
  private name(c: number, parts: Part[]) {
    for (const q of parts) if ((this.counts.get(q.name) ?? 0) !== q.done) { this.counts.set(q.name, q.done); this.moved.set(q.name, c); if (!this.named.has(q.name) && !this.fresh.includes(q.name)) this.fresh.push(q.name); }
    const held = c - this.since, open = parts.filter(q => q.share < 1), on = open.some(q => q.name === this.part), to = (name: string) => { this.part = name; this.since = c; this.named.add(name); this.fresh = this.fresh.filter(n => n !== name); };
    if (this.part && held < .8) return; if (this.fresh.length) return to(this.fresh[0]); if (on && held < 2.4) return;
    const next = open.filter(q => this.moved.has(q.name)).sort((a, b) => this.moved.get(b.name)! - this.moved.get(a.name)!)[0] ?? open[0]; if (next && next.name !== this.part) to(next.name);
  }
}
