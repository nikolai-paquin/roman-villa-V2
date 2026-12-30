import type { World } from './schema.ts';
import type { Built } from './build.ts';

/** A grid holding how much sky reaches each spot, counting light that bounces off walls. 1 = open field. */
export interface Grid { nx: number; ny: number; nz: number; x: number; z: number; cell: number; cellY: number }
export const gridOf = (w: World): Grid => { const g = w.lightGrid; return { nx: Math.round(g.rect[2] / g.cell), ny: Math.round(g.top / g.cellY), nz: Math.round(g.rect[3] / g.cell), x: g.rect[0], z: g.rect[1], cell: g.cell, cellY: g.cellY }; };
export const RAYS = 256, SKY_RAYS = 640, OPEN = -1, GROUND = -2, SOLID = -3;

type B = [number, number, number, number, number, number];
interface Node { b: B; l?: Node; r?: Node; items?: B[] }
const build = (v: B[]): Node => {
  const b: B = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (const q of v) for (let i = 0; i < 3; i++) { b[i] = Math.min(b[i], q[i]); b[i + 3] = Math.max(b[i + 3], q[i + 3]); }
  if (v.length <= 4) return { b, items: v }; const e = [b[3] - b[0], b[4] - b[1], b[5] - b[2]], a = e.indexOf(Math.max(...e)); v.sort((p, q) => p[a] + p[a + 3] - q[a] - q[a + 3]); const m = v.length >> 1; return { b, l: build(v.slice(0, m)), r: build(v.slice(m)) };
};
const hit = (b: B, o: number[], i: number[], max: number) => { let t0 = 0, t1 = max; for (let k = 0; k < 3; k++) { const a = (b[k] - o[k]) * i[k], c = (b[k + 3] - o[k]) * i[k]; t0 = Math.max(t0, Math.min(a, c)); t1 = Math.min(t1, Math.max(a, c)); } return t0 <= t1 ? t0 : -1; };

/** For layers z0..z1: where each cell's bounce rays land, and how much open sky it sees (many more rays, since roof openings are small). Split so workers can share it. */
export function trace(world: World, built: Built[], z0: number, z1: number): { rays: Int32Array; sky: Float32Array; links: Uint8Array } {
  const g = gridOf(world), boxes: B[] = built.filter(b => !b.complex.rotY).flatMap(b => b.solids.map(s => [s.x, s.y0, s.z, s.x + s.w, s.y1, s.z + s.d] as B)), root = build(boxes.slice());
  const dirs = Array.from({ length: RAYS }, (_, i) => { const y = 1 - 2 * (i + .5) / RAYS, r = Math.sqrt(1 - y * y), a = i * 2.399963; return [Math.cos(a) * r, y || 1e-6, Math.sin(a) * r]; });
  const up = Array.from({ length: SKY_RAYS }, (_, i) => { const y = (i + .5) / SKY_RAYS, r = Math.sqrt(1 - y * y), a = i * 2.399963; return [Math.cos(a) * r, y, Math.sin(a) * r].map(v => 1 / (v || 1e-9)); });
  const sky = new Float32Array(g.nx * g.ny * (z1 - z0)); let c = 0; const links = new Uint8Array(sky.length); // bit 0..2: nothing solid between this cell and the next one along x, y, z
  const blocked = (o: number[], inv: number[]) => { const st: Node[] = [root]; while (st.length) { const n = st.pop()!; if (hit(n.b, o, inv, 80) < 0) continue; if (n.items) { for (const q of n.items) if (hit(q, o, inv, 80) >= 0) return true; } else st.push(n.l!, n.r!); } return false; };
  const out = new Int32Array(g.nx * g.ny * (z1 - z0) * RAYS); let k = 0;
  for (let z = z0; z < z1; z++) for (let y = 0; y < g.ny; y++) for (let x = 0; x < g.nx; x++) {
    const o = [g.x + (x + .5) * g.cell, (y + .5) * g.cellY, g.z + (z + .5) * g.cell];
    if (boxes.some(b => o[0] > b[0] && o[0] < b[3] && o[1] > b[1] && o[1] < b[4] && o[2] > b[2] && o[2] < b[5])) { out.fill(SOLID, k, k + RAYS); k += RAYS; c++; continue; }
    let seen = 0; for (const inv of up) if (!blocked(o, inv)) seen++; sky[c] = seen / SKY_RAYS / 2;
    for (let a = 0; a < 3; a++) { const inv = [1e9, 1e9, 1e9]; inv[a] = 1; const reach = a === 1 ? g.cellY : g.cell; if (!boxes.some(q => hit(q, o, inv, reach) >= 0)) links[c] |= 1 << a; } c++;
    for (const d of dirs) { const inv = d.map(v => 1 / (v || 1e-9)); let best = 80; const st: Node[] = [root];
      while (st.length) { const n = st.pop()!, t = hit(n.b, o, inv, best); if (t < 0) continue; if (n.items) { for (const q of n.items) { const u = hit(q, o, inv, best); if (u >= 0 && u < best) best = u; } } else st.push(n.l!, n.r!); }
      if (best >= 80) out[k++] = d[1] > 0 ? OPEN : GROUND; else { const p = o.map((v, i) => v + d[i] * Math.max(0, best - .25)); const cx = Math.floor((p[0] - g.x) / g.cell), cy = Math.floor(p[1] / g.cellY), cz = Math.floor((p[2] - g.z) / g.cell); out[k++] = cx < 0 || cy < 0 || cz < 0 || cx >= g.nx || cy >= g.ny || cz >= g.nz ? GROUND : cz * g.ny * g.nx + cy * g.nx + cx; } }
  }
  return { rays: out, sky, links };
}
/** Bounce the light a few times, then pack to bytes. Cells inside walls copy their darkest neighbour so daylight cannot leak through. */
export function settle(g: Grid, rays: Int32Array, sky: Float32Array, links: Uint8Array, bounces = 6): Uint8Array {
  const n = g.nx * g.ny * g.nz; let v = new Float32Array(n); const albedo = .58, ground = .34, open = .5 + .5 * ground;
  for (let b = 0; b < bounces; b++) { const next = new Float32Array(n); for (let i = 0; i < n; i++) { if (rays[i * RAYS] === SOLID) { next[i] = -1; continue; } let s = 0; for (let r = 0; r < RAYS; r++) { const h = rays[i * RAYS + r]; s += h === OPEN ? 0 : h === GROUND ? ground : Math.max(0, v[h]) * albedo; } next[i] = sky[i] + s / RAYS; } v = next; }
  for (let k = 0; k < 3; k++) { // smooth the leftover speckle, never across a wall
    const next = v.slice(); for (let i = 0; i < n; i++) { if (v[i] < 0) continue; let s = v[i] * 2, w = 2; [1, g.nx, g.nx * g.ny].forEach((d, a) => { if (links[i] >> a & 1 && i + d < n && v[i + d] >= 0) { s += v[i + d]; w++; } if (i >= d && links[i - d] >> a & 1 && v[i - d] >= 0) { s += v[i - d]; w++; } }); next[i] = s / w; } v = next; }
  const out = new Uint8Array(n);
  for (let z = 0; z < g.nz; z++) for (let y = 0; y < g.ny; y++) for (let x = 0; x < g.nx; x++) { const i = z * g.ny * g.nx + y * g.nx + x; let q = v[i];
    if (q < 0) { q = 9; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) { const X = x + c, Y = y + b, Z = z + a; if (X < 0 || Y < 0 || Z < 0 || X >= g.nx || Y >= g.ny || Z >= g.nz) continue; const w = v[Z * g.ny * g.nx + Y * g.nx + X]; if (w >= 0) q = Math.min(q, w); } if (q === 9) q = 0; }
    out[i] = Math.round(Math.sqrt(Math.min(1, q / open)) * 255); }
  return out;
}
export const sampleGrid = (g: Grid, d: Uint8Array, x: number, y: number, z: number) => { const i = Math.floor((x - g.x) / g.cell), j = Math.min(g.ny - 1, Math.max(0, Math.floor(y / g.cellY))), k = Math.floor((z - g.z) / g.cell); if (i < 0 || k < 0 || i >= g.nx || k >= g.nz) return 1; return (d[k * g.ny * g.nx + j * g.nx + i] / 255) ** 2; };
