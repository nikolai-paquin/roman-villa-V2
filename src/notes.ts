import type { Note } from './engine/schema.ts';
import type { Sim } from './engine/sim.ts';

/** What each kind of knowledge is called on the page. */
const SURE: Record<Note['sure'], string> = { written: 'Written down by an ancient author', dug: 'Dug up, or still standing', both: 'Written down, and dug up', later: 'Known from another time or place', guess: 'Our own guess' };
const READ = 'villa-notes', el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls = '', text = '') => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };

/** “How do we know this?”: notes that hang in the world, offered quietly to whoever stands before the thing, and all of them together in the menu. */
export class Notes {
  readonly all: Note[]; /** Offered on the way, or only in the menu. */ offer = true; private readonly read = new Set<string>(); private here: Note | null = null; private open: Note | null = null; private readonly card: HTMLElement; private readonly shelf: HTMLElement; private t = 0; private quiet = 0;
  constructor(all: Note[] | undefined, card: HTMLElement, shelf: HTMLElement) {
    this.all = all ?? []; this.card = card; this.shelf = shelf; try { for (const id of JSON.parse(localStorage.getItem(READ) ?? '[]')) this.read.add(id); } catch { /* private window */ }
    card.addEventListener('click', e => { if ((e.target as HTMLElement).closest('.shut')) this.shut(); }); this.list();
  }
  private fill(to: HTMLElement, n: Note, close: boolean) {
    const from = el('p', 'from'), sure = el('p', `sure ${n.sure}`, SURE[n.sure]); from.append('From: '); if (n.link) { const a = el('a', '', n.from); a.href = n.link; a.target = '_blank'; a.rel = 'noopener noreferrer'; from.append(a); } else from.append(n.from);
    to.replaceChildren(...close ? [el('h2', '', n.title)] : [], sure, el('p', 'text', n.text), from); if (close) { const b = el('button', 'shut', 'Close'); b.type = 'button'; const k = el('kbd', '', 'N'); b.prepend(k); to.append(b); }
  }
  /** The whole shelf, for the menu. */
  list() {
    if (!this.all.length) { this.shelf.hidden = true; return; } const c = el('b', '', `${this.read.size} of ${this.all.length} read`), top = el('p', 'lead', 'What an ancient author wrote, what was dug up, and what is only our guess. '); top.append(c);
    const list = el('div', 'list'); for (const n of this.all) { const d = el('details', this.read.has(n.id) ? 'read' : ''), body = el('div'); d.append(el('summary', '', n.title), body); d.addEventListener('toggle', () => { if (!d.open || body.childElementCount) return; this.fill(body, n, false); this.mark(n); d.className = 'read'; c.textContent = `${this.read.size} of ${this.all.length} read`; }); list.append(d); }
    this.shelf.replaceChildren(top, list);
  }
  private mark(n: Note) { if (this.read.has(n.id)) return; this.read.add(n.id); try { localStorage.setItem(READ, JSON.stringify([...this.read])); } catch { /* private window */ } }
  /** Where a note hangs now, if it hangs anywhere. */
  private at(n: Note, sim: Sim): [number, number, number][] { if (n.who) { const p = sim.people.find(q => q.def.id === n.who); return p && !p.gone ? [[p.pos[0], p.groundY + (p.low ? 1 : 1.5), p.pos[2]]] : []; } return n.at ?? []; }
  /** The nearest note about something in front of the visitor. */
  private find(sim: Sim): Note | null {
    const [x, y, z] = sim.eye, l = sim.look; let best: Note | null = null, least = 1e9;
    for (const n of this.all) { if (n.hours && !(sim.hours >= n.hours[0] && sim.hours < n.hours[1] || sim.hours + 24 >= n.hours[0] && sim.hours + 24 < n.hours[1])) continue; for (const [ax, ay, az] of this.at(n, sim)) { const dx = ax - x, dy = ay - y, dz = az - z, d = Math.hypot(dx, dz), near = n.near ?? 3.5; if (d > near || Math.abs(dy) > 5) continue; const k = (dx * l[0] + dz * l[2]) / (d || 1); if (d > .8 && k < .55) continue; const there = sim.roomAt?.(ax, az), here = sim.roomId(); if (there && here && there !== here && d > 1.6) continue; const w = d / near + (1 - k) * 1.4 + (this.read.has(n.id) ? .5 : 0); if (w < least) { least = w; best = n; } } }
    return best;
  }
  /** Several times a second: what could be read here. Returns the line to offer. */
  update(sim: Sim, dt: number): string { this.quiet -= dt; if ((this.t -= dt) <= 0) { this.t = .25; this.here = this.offer || this.open ? this.find(sim) : null; if (this.open && this.away(sim)) this.shut(); } return this.offer && this.here && this.here !== this.open && this.quiet <= 0 ? this.here.title : ''; }
  private away(sim: Sim) { const n = this.open!; return this.at(n, sim).every(p => Math.hypot(p[0] - sim.pos[0], p[2] - sim.pos[2]) > (n.near ?? 3.5) * 1.6 + 1); }
  /** The key: opens what is offered, or closes what is open. */
  key() { if (this.open && (!this.here || this.here === this.open)) { this.shut(); return; } if (this.here) this.show(this.here); }
  show(n: Note) { this.open = n; this.fill(this.card, n, true); this.card.hidden = false; this.mark(n); }
  shut() { this.open = null; this.card.hidden = true; this.quiet = 1.5; }
  get opened() { return this.open?.id ?? ''; }
}
