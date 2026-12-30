/** Screenshots for whoever is reviewing the villa: the picture stands still, one can draw on it and say what is wrong, and it is kept in this project's `review` folder with the place it was taken from. */
export interface About { place: string; at: [number, number, number]; yaw: number; pitch: number; hours: number; [more: string]: unknown }
interface Kept extends About { id: string; note: string; when: string }
const el = <K extends keyof HTMLElementTagNameMap>(tag: K, props: Record<string, unknown> = {}, ...inside: (Node | string)[]): HTMLElementTagNameMap[K] => { const e = document.createElement(tag); Object.assign(e, props); (e as HTMLElement).append(...inside); return e; };

export class Review {
  /** Open, with the picture standing still. */ open = false; private readonly sheet: HTMLElement; private readonly pic: HTMLCanvasElement; private readonly note: HTMLInputElement; private readonly told: HTMLElement; private about: About | null = null; private still: HTMLCanvasElement | null = null; private marks: [number, number][][] = []; private busy = false; private quiet = 0;
  /** What to do once it closes. */ private readonly done: () => void; private readonly list: HTMLElement; private readonly count: (n: number) => void;
  constructor(list: HTMLElement, done: () => void, count: (n: number) => void) {
    this.list = list; this.done = done; this.count = count; this.pic = el('canvas', { ariaLabel: 'Your screenshot. Draw on it to show what is wrong.' }); this.note = el('input', { type: 'text', placeholder: 'What should change here?', maxLength: 600, autocomplete: 'off' }); this.note.setAttribute('aria-label', 'What should change here?');
    const button = (text: string, f: () => void, cls = '') => { const b = el('button', { type: 'button', className: cls }, text); b.onclick = f; return b; };
    this.sheet = el('section', { id: 'shot', hidden: true, ariaLabel: 'Screenshot' }, this.pic, el('p', { className: 'tip' }, 'Draw on the picture to circle a problem.'), el('form', {}, this.note, button('Undo drawing', () => { this.marks.pop(); this.draw(); this.note.focus(); }), button('Throw away', () => this.close()), el('button', { type: 'submit', className: 'main' }, 'Save'))); this.told = el('p', { id: 'told', role: 'status', hidden: true });
    this.sheet.querySelector('form')!.onsubmit = e => { e.preventDefault(); void this.save(); };
    this.sheet.addEventListener('keydown', e => { e.stopPropagation(); if (e.code === 'Escape') this.close(); });
    let on = false; const at = (e: PointerEvent): [number, number] => { const r = this.pic.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
    this.pic.onpointerdown = e => { e.preventDefault(); on = true; this.pic.setPointerCapture(e.pointerId); this.marks.push([at(e)]); }; this.pic.onpointermove = e => { if (!on) return; this.marks.at(-1)!.push(at(e)); this.draw(); }; this.pic.onpointerup = this.pic.onpointercancel = () => { on = false; if ((this.marks.at(-1)?.length ?? 9) < 3) { const [x, y] = this.marks.pop()![0], r = this.pic.width / this.pic.height; this.marks.push(Array.from({ length: 33 }, (_, i) => [x + Math.cos(i / 16 * Math.PI) * .035, y + Math.sin(i / 16 * Math.PI) * .035 * r])); } /* a plain click draws a ring */ this.draw(); this.note.focus(); };
    document.body.append(this.sheet, this.told); void this.refresh();
  }
  /** Takes over a picture that has just been drawn. Must be called before the browser clears it. */
  take(from: HTMLCanvasElement, about: About) { const k = Math.min(1, 2200 / from.width), c = el('canvas', { width: Math.round(from.width * k), height: Math.round(from.height * k) }); c.getContext('2d')!.drawImage(from, 0, 0, c.width, c.height); this.still = c; this.about = about; this.marks = []; this.pic.width = c.width; this.pic.height = c.height; this.note.value = ''; this.open = true; this.sheet.hidden = false; this.draw(); this.note.focus(); }
  private draw() { const c = this.pic.getContext('2d')!, { width: w, height: h } = this.pic; c.drawImage(this.still!, 0, 0); c.lineJoin = c.lineCap = 'round'; for (const [style, thick] of [['#0009', .0062], ['#ff3b1f', .0036]] as const) { c.strokeStyle = style; c.lineWidth = w * thick; for (const m of this.marks) { c.beginPath(); m.forEach(([x, y], i) => i ? c.lineTo(x * w, y * h) : c.moveTo(x * w, y * h)); c.stroke(); } } }
  private close() { if (!this.open) return; this.open = false; this.sheet.hidden = true; this.still = null; this.done(); }
  private async save() {
    if (this.busy || !this.about) return; this.busy = true; const picture = this.pic.toDataURL('image/jpeg', .9), about = { ...this.about, note: this.note.value.trim(), when: new Date().toISOString(), marks: this.marks.map(m => { const x = m.map(p => p[0]), y = m.map(p => p[1]); return [Math.min(...x), Math.min(...y), Math.max(...x), Math.max(...y)].map(v => +v.toFixed(3)); }) }; this.close();
    try { const r = await fetch('/__review', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ ...about, picture }) }); if (!r.ok) throw new Error(String(r.status)); const { count } = await r.json() as { count: number }; this.say(`Screenshot ${count} saved`); void this.refresh(); }
    catch { const a = el('a', { href: picture, download: `villa-${about.place.toLowerCase().replace(/[^a-z0-9]+/g, '-')}-${Date.now()}.jpg` }); a.click(); this.say('Screenshot saved to your downloads'); } // no server of ours behind the page
    this.busy = false;
  }
  private say(text: string) { this.told.textContent = text; this.told.hidden = false; clearTimeout(this.quiet); this.quiet = window.setTimeout(() => (this.told.hidden = true), 2600); }
  /** The pictures kept so far, for the menu. */
  async refresh() {
    const all = await fetch('/__review').then(r => r.ok && r.headers.get('content-type')?.includes('json') ? r.json() as Promise<Kept[]> : []).catch(() => [] as Kept[]); this.count(all.length);
    this.list.replaceChildren(...all.length ? all.reverse().map(k => { const drop = el('button', { type: 'button' }, 'Remove'); drop.onclick = async () => { await fetch(`/__review/${k.id}`, { method: 'DELETE' }).catch(() => {}); void this.refresh(); }; const img = el('img', { src: `/__review/${k.id}.jpg`, alt: `Screenshot in the ${k.place}`, loading: 'lazy' }), a = el('a', { href: `/__review/${k.id}.jpg`, target: '_blank', rel: 'noopener' }, img); return el('figure', {}, a, el('figcaption', {}, el('b', {}, k.place), k.note || 'No note', drop)); }) : [el('p', {}, 'No screenshots yet. Press C while you walk.')]);
  }
}
