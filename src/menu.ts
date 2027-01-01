import { home } from './home.ts';
/** The screen before and between walks: a title over pictures of the villa, and one panel at a time over the view. */
export class Menu {
  private readonly box: HTMLElement; private readonly tabs: HTMLButtonElement[]; private open: string | null = null; private turning = 0; private at = 0;
  constructor(box: HTMLElement) {
    this.box = box; this.tabs = [...box.querySelectorAll<HTMLButtonElement>('#tabs button')];
    for (const t of this.tabs) { t.setAttribute('aria-controls', `p-${t.dataset.p}`); t.onclick = () => this.show(this.open === t.dataset.p ? null : t.dataset.p!); } this.show(null); this.turn();
    addEventListener('keydown', e => { if (e.code === 'Escape' && !box.hidden && this.open) { e.stopImmediatePropagation(); this.show(null); } });
  }
  /** Opens one panel, or none. */
  show(name: string | null) { this.open = name; for (const t of this.tabs) { const on = t.dataset.p === name; t.setAttribute('aria-expanded', String(on)); document.getElementById(`p-${t.dataset.p}`)!.hidden = !on; } this.box.classList.toggle('open', !!name); document.getElementById('panels')!.scrollTop = 0; }
  offer(name: string, on: boolean) { this.tabs.find(t => t.dataset.p === name)!.hidden = !on; }
  leave() { clearInterval(this.turning); this.box.hidden = true; }
  /** Between walks the villa itself is the picture, and the map lies ready. */
  pause() { this.box.classList.remove('title'); this.box.hidden = false; this.show('map'); }
  /** Three more pictures take turns with the first while one waits. */
  private turn() {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return; const art = document.getElementById('art')!, names = ['garden', 'gate', 'lamplight', 'court'], first = art.querySelector('picture')!, list = [first]; first.className = 'on';
    this.turning = window.setInterval(() => {
      this.at = (this.at + 1) % names.length; let p = list[this.at];
      if (!p) { p = first.cloneNode(true) as HTMLPictureElement; p.className = ''; p.querySelector('source')!.srcset = `${home}/title/${names[this.at]}-tall.webp`; p.querySelector('img')!.src = `${home}/title/${names[this.at]}.webp`; art.append(p); list[this.at] = p; }
      const next = p; void p.querySelector('img')!.decode().then(() => { for (const q of list) q.className = q === next ? 'on' : ''; }).catch(() => {});
    }, 9000);
  }
}
