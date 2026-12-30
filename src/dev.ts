import type { Sim } from './engine/sim.ts';
import type { View } from './render/view.ts';
/** Helpers for looking at the villa from a script while building it. Not part of the published page. */
export function helpers(v: { sim: Sim; view: View; enter(): void; look(yaw: number, pitch?: number): void; goTo(at: [number, number, number], yaw: number): boolean }) {
  const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
  /** Runs the picture loop by hand, which a hidden window does not do by itself. */
  const beat = async (n: number) => { const r = v.view.renderer as unknown as { getAnimationLoop?(): (t: number) => void; _animation: { _animationLoop: (t: number) => void } }, loop = r.getAnimationLoop?.() ?? r._animation._animationLoop; for (let i = 0; i < n; i++) { loop(performance.now()); await wait(12); } };
  const hide = (on = true) => { let s = document.getElementById('dev-hide'); if (on && !s) { s = document.createElement('style'); s.id = 'dev-hide'; s.textContent = '#hud { opacity: 0 !important }'; document.head.append(s); } else if (!on) s?.remove(); };
  /** Stands somewhere at an hour, waits for everything, and says what is in sight. */
  const shot = async (x: number, z: number, yaw: number, pitch = 0, hour = 10.75) => { hide(); if (Math.abs(v.sim.hours - hour) > .02) v.sim.setHours(hour); v.enter(); v.goTo([x, 0, z], yaw); v.look(yaw, pitch); await beat(5); await v.view.settled(); v.view.snap(); await beat(18); v.view.snap(); await beat(5); const h = v.view.hero!, b = h.brightness(v.sim.pos[0], 1.6, v.sim.pos[2]); return `${[...(v.view.house?.seen ?? [])].join(' ')} | bright ${b?.toFixed(3)} eye ${v.view.renderer.toneMappingExposure.toFixed(2)} | ${v.view.house?.zones.filter(z => z.state !== 'far').map(z => `${z.id}:${z.state}`).join(' ')}`; };
  /** Time stands still after `act`, so that a short moment can be looked at; this lets it run again. */
  const thaw = () => { delete (v.sim as unknown as { step?: unknown }).step; };
  /** Runs the day on until someone is doing a given thing, then stands in the same room and looks at them. */
  const act = async (id: string, clip: string, hour: number, dist = 2, turn = .5, look = 1, t = 1.2, long = 0) => {
    thaw(); const S = v.sim, p = S.people.find(q => q.def.id === id)!, none = { forward: 0, strafe: 0, run: false, yaw: S.yaw, pitch: 0, use: false, throwIt: false, spin: 0 }; S.setHours(hour);
    let n = 0; const now = () => p.phase === 'at' && p.clip === clip && (long ? p.clipT % long >= t && p.clipT % long < t + .1 : p.clipT > t); while (n < 60000 && !now()) { S.step(none); n++; } if (p.clip !== clip) return `${id} never does ${clip} (${p.clip})`;
    let best: { s: number; x: number; z: number } | null = null;
    for (const d of [dist, dist * .8, dist * 1.25, dist * .62]) for (const da of [0, .35, -.35, .7, -.7, 1.1, -1.1, 1.6, -1.6]) {
      const a = p.yaw + turn + da, x = p.pos[0] + Math.cos(a) * d, z = p.pos[2] + Math.sin(a) * d; try { S.teleport([x, p.groundY, z], 0); } catch { continue; }
      const q = S.pos; if (!S.clearView([q[0], p.groundY, q[2]], [p.pos[0], p.groundY, p.pos[2]])) continue; const s = Math.hypot(q[0] - x, q[2] - z) * 2 + Math.abs(da) * .4 + Math.abs(d - dist) * .6; if (!best || s < best.s) best = { s, x: q[0], z: q[2] };
    }
    if (!best) return 'nowhere to stand'; const h = S.hours; S.teleport([best.x, p.groundY, best.z], 0); S.step(none); S.step(none); S.step = i => { S.yaw = i.yaw; S.pitch = i.pitch; }; await shot(S.pos[0], S.pos[2], 0, 0, h); const dx = p.pos[0] - S.pos[0], dz = p.pos[2] - S.pos[2]; v.look(Math.atan2(dz, dx), Math.atan2(look - 1.6, Math.hypot(dx, dz))); await beat(30); v.view.snap(); await beat(6);
    return `${id} ${p.clip} at ${(p.pos[0] - 64).toFixed(1)}, ${(p.pos[2] - 33.5).toFixed(1)}, ${h.toFixed(2)} h`;
  };
  return { beat, shot, hide, wait, act, thaw };
}
