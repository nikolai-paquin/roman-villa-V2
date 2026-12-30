/** While the villa is being reviewed: writes down every picture that came late, where that was and what was going on, in `review/pauses.txt` of this project. Nothing of it is in a published page. */
export interface Pause { ms: number; /** How much of it was this page's own work, in ms. */ work: number; place: string; at: number[]; yaw: number; hours: number; /** What was prepared, fetched or let go since the picture before. */ since: Record<string, number>; [more: string]: unknown }
export class Pauses {
  private lines: string[] = []; private was: Record<string, number> = {}; private hold = 0; private readonly about = { screen: `${innerWidth}×${innerHeight}×${devicePixelRatio}`, browser: navigator.userAgent.replace(/^.*\) /, '') };
  constructor() { setInterval(() => this.send(), 8000); addEventListener('pagehide', () => this.send()); document.addEventListener('visibilitychange', () => { this.hold = 30; this.send(); }); }
  /** A break that was meant to be there: the menu, a screenshot, another window. */ rest(pictures = 20) { this.hold = pictures; }
  /** After each picture. `counts` are running totals; what changed in them since the last picture is written down. */
  see(ms: number, counts: Record<string, number>, about: () => Omit<Pause, 'ms' | 'since'>) {
    const since: Record<string, number> = {}; for (const k in counts) { const d = counts[k] - (this.was[k] ?? counts[k]); if (d) since[k] = d; } this.was = counts; if (this.hold > 0) { this.hold--; return; }
    if (ms > 42 && this.lines.length < 400) this.lines.push(JSON.stringify({ when: new Date().toISOString().slice(0, 19), ms: Math.round(ms), ...about(), since }));
  }
  /** Something else worth knowing, such as the picture being made less sharp. */ say(what: string, more: Record<string, unknown> = {}) { this.lines.push(JSON.stringify({ when: new Date().toISOString().slice(0, 19), what, ...more })); }
  private send() { if (!this.lines.length) return; const text = this.lines.splice(0).join('\n'); navigator.sendBeacon('/__review/pauses', new Blob([JSON.stringify({ ...this.about, text })], { type: 'application/json' })); }
}
