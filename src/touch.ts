/** Fingers: the left thumb walks, any other finger looks around, and a tap does what a click would. */
export class Touch {
  /** The stick, from -1 to 1 each way, and whether it is pushed all the way out. */ readonly stick = { forward: 0, strafe: 0, run: false };
  /** What to do when the view is dragged by so many pixels, or tapped at a place. */ onLook: (dx: number, dy: number) => void = () => {}; onTap: (x: number, y: number) => void = () => {};
  private readonly base: HTMLElement; private readonly knob: HTMLElement; private walk: { id: number; x: number; y: number; t: number; far: boolean } | null = null; private readonly looks = new Map<number, { x: number; y: number; sx: number; sy: number; t: number; far: boolean }>();
  constructor(view: HTMLElement, base: HTMLElement) {
    this.base = base; this.knob = base.firstElementChild as HTMLElement; const R = 54;
    view.addEventListener('pointerdown', e => {
      if (e.pointerType !== 'touch') return; e.preventDefault(); view.setPointerCapture?.(e.pointerId); const t = performance.now();
      if (!this.walk && e.clientX < innerWidth * .42 && e.clientY > innerHeight * .3) { this.walk = { id: e.pointerId, x: e.clientX, y: e.clientY, t, far: false }; base.style.transform = `translate(${e.clientX}px,${e.clientY}px)`; this.knob.style.transform = ''; base.classList.add('on'); }
      else this.looks.set(e.pointerId, { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t, far: false });
    });
    view.addEventListener('pointermove', e => {
      const w = this.walk; if (w?.id === e.pointerId) { let x = e.clientX - w.x, y = e.clientY - w.y; const d = Math.hypot(x, y); if (d > 9) w.far = true; if (d > R) { x *= R / d; y *= R / d; if (d > R * 1.9) { w.x = e.clientX - x * 1.9; w.y = e.clientY - y * 1.9; base.style.transform = `translate(${w.x}px,${w.y}px)`; } } this.knob.style.transform = `translate(${x}px,${y}px)`; const k = Math.min(1, d / R), ease = k < .14 ? 0 : (k - .14) / .86; this.stick.forward = d ? -y / Math.hypot(x, y) * ease || 0 : 0; this.stick.strafe = d ? x / Math.hypot(x, y) * ease || 0 : 0; this.stick.run = d > R * 1.45; return; }
      const l = this.looks.get(e.pointerId); if (!l) return; const dx = e.clientX - l.x, dy = e.clientY - l.y; l.x = e.clientX; l.y = e.clientY; if (Math.hypot(e.clientX - l.sx, e.clientY - l.sy) > 11) l.far = true; if (l.far) this.onLook(dx, dy);
    });
    const up = (e: PointerEvent) => {
      const w = this.walk; if (w?.id === e.pointerId) { if (!w.far && e.type === 'pointerup' && performance.now() - w.t < 260) this.onTap(e.clientX, e.clientY); this.let(); return; }
      const l = this.looks.get(e.pointerId); if (l) { this.looks.delete(e.pointerId); if (!l.far && e.type === 'pointerup' && performance.now() - l.t < 320) this.onTap(e.clientX, e.clientY); }
    }; view.addEventListener('pointerup', up); view.addEventListener('pointercancel', up);
  }
  private let() { this.walk = null; this.stick.forward = this.stick.strafe = 0; this.stick.run = false; this.base.classList.remove('on'); }
  /** Lets go of everything, when the menu opens. */
  clear() { this.let(); this.looks.clear(); }
}
