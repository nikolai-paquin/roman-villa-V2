// The whole estate with its creatures, driven from the console: at(x, z, yaw, pitch, hour), run(seconds), sheet(count, every, zoom). Nothing here is part of the game.
import RAPIER from '@dimforge/rapier3d-compat';
import { AVIARY, POND, parterres, world as plain } from '../worlds/roman-villa/estate.ts';
import { creatures } from '../worlds/roman-villa/creatures.ts';
import { buildComplex } from '../src/engine/build.ts';
import { DT, Sim, idle } from '../src/engine/sim.ts';
import { View } from '../src/render/view.ts';
const q = new URLSearchParams(location.search), say = document.querySelector<HTMLElement>('#say')!, canvas = document.querySelector<HTMLCanvasElement>('#view')!, paper = document.querySelector<HTMLCanvasElement>('#sheet')!;
const world = { ...plain, creatures: plain.creatures ?? creatures(POND, AVIARY, plain.trees.filter(t => t.kind === 'pine' && t.at[0] > 150).map(t => t.at), parterres) }, json = (u: string) => fetch(u).then(r => r.json()), [nav, day, light] = await Promise.all([json('/baked/nav.json'), json('/baked/harvest.json'), fetch('/baked/sky.bin').then(r => r.arrayBuffer()), RAPIER.init()]);
const sim = new Sim(RAPIER, world, world.complexes.map(buildComplex), nav, day), view = new View(sim, new Uint8Array(light), canvas, 'full', q.has('webgl'), true); await view.start(); const input = idle(), size = () => view.resize(innerWidth, innerHeight, 1); size(); addEventListener('resize', size);
const rest = () => new Promise(r => setTimeout(r));
const tick = async (dt: number) => { for (let i = 0; i < Math.round(dt / DT); i++) sim.step(input); view.draw(dt); await rest(); };
Object.assign(window, { sim, view, input, tick,
  /** Stand somewhere, look somewhere, at some hour. */
  at(x: number, z: number, yaw: number, pitch = 0, h = sim.hours, eye = 1.62) { paper.style.display = 'none'; sim.settings.eye = eye; sim.teleport([x, 0, z], yaw); input.yaw = yaw; input.pitch = pitch; sim.setHours(h); view.snap(); sim.step(input); view.draw(DT); return [sim.pos.map(v => +v.toFixed(2)).join(), h]; },
  /** Stand here and look at that. */
  async see(from: [number, number], to: [number, number, number], h: number, fov = 50, t = 1, eye = 1.6) { const w = window as any; w.aim = null; view.camera.fov = fov; view.camera.updateProjectionMatrix(); const dx = to[0] - from[0], dz = to[2] - from[1]; w.at(from[0], from[1], Math.atan2(dz, dx), Math.atan2(to[1] - eye, Math.hypot(dx, dz)), h, eye); await w.run(t); return sim.pos.map(v => +v.toFixed(1)).join(); },
  look(yaw: number, pitch = 0) { input.yaw = yaw; input.pitch = pitch; },
  async run(s: number, dt = 1 / 30) { for (let t = 0; t < s; t += dt) await tick(dt); say.textContent = `${sim.hours.toFixed(2)} h`; return sim.hours; },
  /** Stand `d` metres from an animal, on this side of it, and look at it. */
  async near(find: () => { x: number; y: number; z: number; id: string; act: string; mind?: string }, d: number, side: number, h: number, t = 2, up = .4, fov = 50) { const w = window as any; paper.style.display = 'none'; view.camera.fov = fov; view.camera.updateProjectionMatrix(); sim.creatures!.everywhere = true; sim.setHours(h); let a = find(); w.at(a.x + Math.cos(side) * d, a.z + Math.sin(side) * d, side + Math.PI, 0, h, 1.4); await w.run(t); const aim = () => { a = find(); const e = sim.eye, dx = a.x - e[0], dz = a.z - e[2]; w.look(Math.atan2(dz, dx), Math.atan2(a.y + up - e[1], Math.hypot(dx, dz))); }; aim(); w.aim = aim; await w.run(.1); return [a.id, a.mind, a.act, a.x.toFixed(1), a.z.toFixed(1), Math.hypot(a.x - sim.pos[0], a.z - sim.pos[2]).toFixed(1)].join(' '); },
  /** Some pictures one after the other on one sheet, each from the middle of the view. */
  async sheet(n = 6, every = .5, zoom = 1, cols = 3) { const d = devicePixelRatio, w = paper.width = innerWidth * d, rows = Math.ceil(n / cols), h = paper.height = innerHeight * d, c = paper.getContext('2d')!, W = w / cols, H = h / rows, dt = 1 / 30; for (let i = 0; i < n; i++) { (window as any).aim?.(); for (let t = 0; t < every; t += dt) { if (t + dt >= every) { for (let k = 0; k < 2; k++) sim.step(input); view.draw(dt); const sw = canvas.width / zoom, sh = sw * H / W; c.drawImage(canvas, (canvas.width - sw) / 2, (canvas.height - sh) / 2, sw, sh, (i % cols) * W, Math.floor(i / cols) * H, W - 2, H - 2); await rest(); } else await tick(dt); } } paper.style.display = 'block'; return n; } });
for (let i = 0; i < 3; i++) await tick(1 / 30); say.textContent = 'ready'; document.title = 'ready';
