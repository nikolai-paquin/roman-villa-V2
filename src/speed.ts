import type { Sim } from './engine/sim.ts';
import { idle } from './engine/sim.ts';
import type { View } from './render/view.ts';

/** Where the test looks from: place, spot, heading, tilt, hour. */
export const VIEWS: [string, number, number, number, number, number][] = [['Atrium, towards the study', 70.6, 57.2, -.1, .05, 10.75], ['Atrium, back to the door', 84.6, 53.2, 2.75, .02, 10.75], ['Atrium by lamplight', 71.2, 59.8, -.55, .05, 20.5], ['Study', 87.2, 58.4, -.75, 0, 10.75], ['Inner garden, morning', 93.9, 47.4, .95, .03, 10.75], ['Inner garden, afternoon', 94.4, 60.6, -.6, 0, 14.25], ['Terrace walk, forty trees', 107, 56, .05, .02, 14.25], ['Farmyard, the day’s work shared out', 36, 56.3, .02, -.04, 6.4], ['Press room, treading and pressing', 68.4, 41.8, -.35, -.08, 9.2], ['Farm porch at supper', 52, 48.5, -1.35, -.04, 19], ['The lane, towards the gate', 2, 60, -.1, .02, 9.5], ['Terrace garden, towards the sea', 118, 56, .12, 0, 9.5], ['Aviary', 85.2, 29.5, -1.57, .02, 9.5], ['Olive grove', 118, 16, .35, 0, 9.5], ['Vineyard', 168.7, 50, .9, -.05, 9.5], ['Orchard', 136, 97, .5, 0, 9.5], ['Pasture', 24, 84, 1.2, 0, 16.5]];
export interface Result { place: string; middle: number; slow: number; draws: number; triangles: number; processor: number; chip: number | null }

/** Waits until the graphics chip has really finished the picture. */
export function finished(view: View): Promise<unknown> {
  const b = view.renderer.backend as unknown as { device?: GPUDevice; gl?: WebGL2RenderingContext };
  if (b.device) return b.device.queue.onSubmittedWorkDone(); b.gl!.readPixels(0, 0, 1, 1, b.gl!.RGBA, b.gl!.UNSIGNED_BYTE, new Uint8Array(4)); return Promise.resolve();
}
interface Timers { beginTimer(): unknown; endTimer(m: unknown): Promise<{ delta: number } | null>; timestampQueryPool: { resolveQueries(): void } | null }
/** Milliseconds the graphics chip itself needs for a picture, from its own clock, or null where the browser does not say. */
async function chipTime(view: View, draw: () => void, n = 21): Promise<number | null> {
  const b = view.renderer.backend as unknown as Timers, t: number[] = [];
  for (let i = 0; i < n; i++) { const m = b.beginTimer(); draw(); const e = b.endTimer(m); b.timestampQueryPool?.resolveQueries(); const r = await Promise.race([e, new Promise<null>(q => setTimeout(() => q(null), 400))]); if (r === null) { if (i > 2) return null; continue; } t.push(r.delta); }
  return t.length ? t.sort((p, q) => p - q)[t.length >> 1] : null;
}
/** Draws every view as fast as the machine can and times each picture. Call with the normal loop stopped. */
export async function speedTest(sim: Sim, view: View, progress: (text: string) => void, seconds = 3, only = VIEWS): Promise<Result[]> {
  const out: Result[] = [], frame = (view.renderer as unknown as { _nodes: { nodeFrame: { update(): void } } })._nodes.nodeFrame, hours = sim.hours;
  for (const [place, x, z, yaw, pitch, hour] of only) {
    progress(`${out.length + 1} of ${only.length}: ${place}`); sim.setHours(hour); sim.teleport([x, 0, z], yaw); const input = { ...idle(), yaw, pitch }, t: number[] = [], js: number[] = []; const draws: number[] = [], triangles: number[] = [], usual = (a: number[]) => a.sort((p, q) => p - q)[a.length >> 1]; view.snap(); let begin = 0;
    for (let i = 0; i < 2000; i++) { const a = performance.now(); view.renderer.info.reset(); sim.step(input); frame.update(); view.draw(1 / 60); const spent = performance.now() - a; const r = view.renderer.info.render as unknown as { drawCalls: number; triangles: number }; draws.push(r.drawCalls); triangles.push(r.triangles); await finished(view); const now = performance.now(); if (i === 25) { await view.settled(); begin = performance.now(); } if (i > 25) { t.push(now - a); js.push(spent); if (now - begin > seconds * 1000 && t.length > 20) break; } if (i % 12 === 0) await new Promise(r => setTimeout(r)); }
    t.sort((p, q) => p - q); out.push({ place, middle: 1000 / t[t.length >> 1], slow: 1000 / t[Math.floor(t.length * .95)], draws: usual(draws), triangles: usual(triangles), processor: usual(js), chip: await chipTime(view, () => { frame.update(); view.draw(1 / 60); }) });
  }
  sim.setHours(hours); return out;
}
export const machine = (view: View) => { const i = (view.renderer.backend as unknown as { device?: { adapterInfo?: GPUAdapterInfo } }).device?.adapterInfo, c = view.renderer.domElement; return `${[i?.vendor, i?.architecture, i?.description].filter(Boolean).join(' ') || 'Graphics chip not named by the browser'}, ${view.backend}, ${c.width} × ${c.height}`; };
