import type { Complex, Paint, Rect, Roof } from './schema.ts';

/** Everything below this is solid ground. Retaining walls run down to it. */
export const BASE = -4.5;
const INF = 1e6;

export interface Box { x: number; z: number; w: number; d: number; y0: number; y1: number }
export interface MeshData { positions: number[]; normals: number[]; colors: number[]; indices: number[] }
interface Span { y0: number; y1: number; paint: Paint; floorColor: string; ceilColor: string; room: string; water: boolean }
interface Column { covered: boolean; top: number; topPaint: Paint; spans: Span[] }

export interface Built {
  complex: Complex; solids: Box[]; mesh: MeshData; water: { rect: Rect; y: number; /** Where it is drawn. */ shown: Rect }[]; roofs: MeshData[];
  roomAt(x: number, z: number, y?: number): string | null;
  toWorld(x: number, z: number): [number, number]; toLocal(x: number, z: number): [number, number];
}

export const emptyMesh = (): MeshData => ({ positions: [], normals: [], colors: [], indices: [] });
const hex = (c: string) => { const n = parseInt(c.slice(1), 16); const f = (v: number) => { const s = v / 255; return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4; }; return [f(n >> 16), f((n >> 8) & 255), f(n & 255)]; };
const cache = new Map<string, number[]>();
export const linear = (c: string) => { let v = cache.get(c); if (!v) cache.set(c, (v = hex(c))); return v; };

export function quad(m: MeshData, a: number[], b: number[], c: number[], d: number[], n: number[], color: string) {
  const i = m.positions.length / 3, k = linear(color);
  for (const p of [a, b, c, d]) { m.positions.push(p[0], p[1], p[2]); m.normals.push(n[0], n[1], n[2]); m.colors.push(k[0], k[1], k[2]); }
  m.indices.push(i, i + 1, i + 2, i, i + 2, i + 3);
}

const uniq = (v: number[]) => [...new Set(v.map(n => Math.round(n * 1000) / 1000))].sort((a, b) => a - b);

/** Turns rectangles into a grid of columns, then into disjoint solid boxes and one watertight wall and floor mesh. */
export function buildComplex(c: Complex): Built {
  const rects: Rect[] = [...c.masses, ...c.openings, ...c.walls, ...c.patches].map(o => o.rect).concat(c.sky);
  for (const r of c.rooms) rects.push(r.rect, ...(r.also ?? []));
  const xs = uniq(rects.flatMap(r => [r[0], r[0] + r[2]])), zs = uniq(rects.flatMap(r => [r[1], r[1] + r[3]]));
  const nx = xs.length - 1, nz = zs.length - 1;
  const cols: Column[] = Array.from({ length: nx * nz }, () => ({ covered: false, top: BASE, topPaint: [], spans: [] }));
  const cells = (r: Rect, f: (col: Column) => void) => {
    for (let j = 0; j < nz; j++) { const cz = (zs[j] + zs[j + 1]) / 2; if (cz < r[1] || cz > r[1] + r[3]) continue;
      for (let i = 0; i < nx; i++) { const cx = (xs[i] + xs[i + 1]) / 2; if (cx >= r[0] && cx <= r[0] + r[2]) f(cols[j * nx + i]); } }
  };
  for (const m of c.masses) cells(m.rect, k => { k.covered = true; k.top = Math.max(k.top, m.top); k.topPaint = m.paint; });
  for (const r of c.rooms) for (const rect of [r.rect, ...(r.also ?? [])]) cells(rect, k => {
    k.covered = true;
    k.spans = [{ y0: r.floor ?? 0, y1: r.ceil ?? INF, paint: r.paint, floorColor: r.floorColor, ceilColor: r.ceilColor ?? '#d9cdb6', room: r.id, water: false }];
  });
  for (const p of c.patches) cells(p.rect, k => { const s = k.spans[0]; if (!s) return; s.floorColor = p.color; if (p.floor !== undefined) s.y0 = p.floor; if (p.water) s.water = true; });
  for (const s of c.sky) cells(s, k => { if (k.spans[0]) k.spans[k.spans.length - 1].y1 = INF; });
  for (const w of c.walls) cells(w.rect, k => { k.covered = true; k.spans = []; k.top = w.top; k.topPaint = w.paint; });
  for (const o of c.openings) cells(o.rect, k => {
    if (!k.covered || k.spans.some(s => s.y1 >= INF)) return;
    k.spans.push({ y0: o.sill ?? 0, y1: o.head, paint: [{ to: INF, color: '#cfc2a8' }], floorColor: '#b9a988', ceilColor: '#b9a988', room: '', water: false });
    k.spans.sort((a, b) => a.y0 - b.y0);
  });
  // The air above a solid column counts as open too.
  for (const k of cols) if (k.covered && !(k.spans.length && k.spans[k.spans.length - 1].y1 >= INF))
    k.spans.push({ y0: k.top, y1: INF, paint: k.topPaint, floorColor: '#c9b48f', ceilColor: '#000000', room: '^', water: false });

  const solidsOf = (k: Column) => { const out: [number, number][] = []; let y = BASE; for (const s of k.spans) { if (s.y0 > y + 1e-6) out.push([y, s.y0]); y = s.y1; } return out; };

  // Disjoint boxes, merged greedily along x and then z.
  const solids: Box[] = [];
  const live = new Map<string, Box>();
  for (let j = 0; j < nz; j++) {
    const row = new Map<string, Box>();
    const open = new Map<string, Box>();
    for (let i = 0; i < nx; i++) {
      const k = cols[j * nx + i]; const now = new Set<string>();
      if (k.covered) for (const [y0, y1] of solidsOf(k)) {
        const key = `${y0}|${y1}`; now.add(key);
        const b = open.get(key);
        if (b) b.w = xs[i + 1] - b.x; else open.set(key, { x: xs[i], z: zs[j], w: xs[i + 1] - xs[i], d: zs[j + 1] - zs[j], y0, y1 });
      }
      for (const [key, b] of open) if (!now.has(key)) { row.set(`${b.x}|${b.w}|${key}`, b); open.delete(key); }
    }
    for (const [key, b] of open) row.set(`${b.x}|${b.w}|${key}`, b);
    for (const [key, b] of live) if (!row.has(key)) { solids.push(b); live.delete(key); }
    for (const [key, b] of row) { const p = live.get(key); if (p) p.d = zs[j + 1] - p.z; else live.set(key, b); }
  }
  solids.push(...live.values());

  // Faces, seen from the open side, coloured by the room they face.
  const mesh = emptyMesh(), water: Built['water'] = [];
  const outside: Span = { y0: BASE, y1: INF, paint: [], floorColor: '', ceilColor: '', room: '', water: false };
  const at = (i: number, j: number) => (i < 0 || j < 0 || i >= nx || j >= nz) ? null : cols[j * nx + i];
  const wallRuns = new Map<string, { a: number; b: number; fixed: number; y0: number; y1: number; n: number[]; color: string; axis: 0 | 1 }>();
  const flush = (key: string) => { const r = wallRuns.get(key); if (!r) return; wallRuns.delete(key);
    if (r.axis === 0) { // wall runs along x at z = fixed
      const [p, q] = r.n[2] > 0 ? [r.a, r.b] : [r.b, r.a];
      quad(mesh, [p, r.y0, r.fixed], [q, r.y0, r.fixed], [q, r.y1, r.fixed], [p, r.y1, r.fixed], r.n, r.color);
    } else { const [p, q] = r.n[0] > 0 ? [r.b, r.a] : [r.a, r.b];
      quad(mesh, [r.fixed, r.y0, p], [r.fixed, r.y0, q], [r.fixed, r.y1, q], [r.fixed, r.y1, p], r.n, r.color); } };
  const wall = (seen: Set<string>, axis: 0 | 1, a: number, b: number, fixed: number, y0: number, y1: number, n: number[], color: string) => {
    const key = `${axis}|${fixed}|${y0.toFixed(3)}|${y1.toFixed(3)}|${n[0]}|${n[2]}|${color}`; const r = wallRuns.get(key);
    if (r && Math.abs(r.b - a) < 1e-6) r.b = b; else { flush(key); wallRuns.set(key, { a, b, fixed, y0, y1, n, color, axis }); }
    seen.add(key);
  };
  const side = (seen: Set<string>, me: Column | null, other: Column | null, axis: 0 | 1, a: number, b: number, fixed: number, n: number[]) => {
    const mine = me?.covered ? me.spans : [outside];
    if (!other?.covered) return; // the terrain or a neighbouring pad closes this side
    for (const s of mine) for (const [w0, w1] of solidsOf(other)) {
      const lo = Math.max(s.y0, w0), hi = Math.min(s.y1, w1); if (hi - lo < 1e-4) continue;
      const paint = s.paint.length ? s.paint : other.topPaint.length ? other.topPaint : [{ to: INF, color: '#b9a988' }];
      let y = lo; for (const band of paint) { const to = Math.min(band.to, hi); if (to > y + 1e-4) { wall(seen, axis, a, b, fixed, y, to, n, band.color); y = to; } }
      if (y < hi - 1e-4) wall(seen, axis, a, b, fixed, y, hi, n, paint[paint.length - 1].color);
    }
  };
  const sweep = (axis: 0 | 1) => {
    const [nu, nv] = axis === 0 ? [nx, nz] : [nz, nx]; const us = axis === 0 ? xs : zs, vs = axis === 0 ? zs : xs;
    const get = (u: number, v: number) => axis === 0 ? at(u, v) : at(v, u);
    for (let v = 0; v <= nv; v++) { for (let u = 0; u < nu; u++) {
      const seen = new Set<string>(); const back = get(u, v - 1), front = get(u, v);
      side(seen, back, front, axis, us[u], us[u + 1], vs[v], axis === 0 ? [0, 0, -1] : [-1, 0, 0]);
      side(seen, front, back, axis, us[u], us[u + 1], vs[v], axis === 0 ? [0, 0, 1] : [1, 0, 0]);
      for (const key of [...wallRuns.keys()]) if (!seen.has(key)) flush(key);
    } for (const key of [...wallRuns.keys()]) flush(key); }
  };
  sweep(0); sweep(1);
  for (let j = 0; j < nz; j++) { type Run = { x0: number; x1: number; y: number; up: boolean; color: string }; let runs: Run[] = [];
    const end = (r: Run) => r.up ? quad(mesh, [r.x0, r.y, zs[j + 1]], [r.x1, r.y, zs[j + 1]], [r.x1, r.y, zs[j]], [r.x0, r.y, zs[j]], [0, 1, 0], r.color)
      : quad(mesh, [r.x0, r.y, zs[j]], [r.x1, r.y, zs[j]], [r.x1, r.y, zs[j + 1]], [r.x0, r.y, zs[j + 1]], [0, -1, 0], r.color);
    for (let i = 0; i < nx; i++) { const k = cols[j * nx + i]; const want: Run[] = [];
      if (k.covered) for (const s of k.spans) {
        want.push({ x0: xs[i], x1: xs[i + 1], y: s.y0, up: true, color: s.floorColor });
        if (s.y1 < INF) want.push({ x0: xs[i], x1: xs[i + 1], y: s.y1, up: false, color: s.ceilColor });
      }
      const next: Run[] = []; for (const w of want) { const r = runs.find(o => o.y === w.y && o.up === w.up && o.color === w.color); if (r) { r.x1 = w.x1; next.push(r); runs = runs.filter(o => o !== r); } else next.push(w); }
      runs.forEach(end); runs = next;
    } runs.forEach(end); }
  for (const p of c.patches) if (p.water) { const s = p.spread ?? 0; water.push({ rect: p.rect, shown: [p.rect[0] - s, p.rect[1] - s, p.rect[2] + 2 * s, p.rect[3] + 2 * s], y: p.level ?? Math.min(-0.08, (p.floor ?? 0) + 0.8) }); }

  const cs = Math.cos(c.rotY), sn = Math.sin(c.rotY);
  const toWorld = (x: number, z: number): [number, number] => [c.origin[0] + x * cs + z * sn, c.origin[1] - x * sn + z * cs];
  const toLocal = (x: number, z: number): [number, number] => { const dx = x - c.origin[0], dz = z - c.origin[1]; return [dx * cs - dz * sn, dx * sn + dz * cs]; };
  const find = (v: number[], p: number) => { let lo = 0, hi = v.length - 1; if (p < v[0] || p > v[hi]) return -1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (v[m] <= p) lo = m; else hi = m; } return lo; };
  return {
    complex: c, solids, mesh, water, roofs: c.roofs.map(buildRoof), toWorld, toLocal,
    roomAt(x, z, y = 1) { const [lx, lz] = toLocal(x, z); const i = find(xs, lx), j = find(zs, lz); if (i < 0 || j < 0) return null;
      const s = cols[j * nx + i].spans.find(s => y >= s.y0 - 0.5 && y < s.y1); return s && s.room !== '^' ? s.room : null; },
  };
}

/** Height = eave + slope × distance to the nearest outside edge, so hips and valleys fall out by themselves. */
export function buildRoof(r: Roof): MeshData {
  const g = 0.5, o = r.overhang, snap = (v: number) => Math.round(v / g) * g;
  const box = (q: Rect, e: number): Rect => { const x0 = snap(q[0] - e), z0 = snap(q[1] - e), x1 = snap(q[0] + q[2] + e), z1 = snap(q[1] + q[3] + e); return [x0, z0, x1 - x0, z1 - z0]; };
  const inc = r.include.map(q => box(q, o)), hol = r.holes.map(q => box(q, -o)), ag = r.against.map(q => box(q, 0));
  const x0 = Math.min(...inc.map(q => q[0])) - g, z0 = Math.min(...inc.map(q => q[1])) - g, x1 = Math.max(...inc.map(q => q[0] + q[2])) + g, z1 = Math.max(...inc.map(q => q[1] + q[3])) + g;
  const nx = Math.round((x1 - x0) / g), nz = Math.round((z1 - z0) / g);
  const inR = (q: Rect[], x: number, z: number) => q.some(b => x > b[0] && x < b[0] + b[2] && z > b[1] && z < b[1] + b[3]);
  const kind = new Uint8Array(nx * nz); // 0 outside, 1 roof, 2 taller wall
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = x0 + (i + 0.5) * g, z = z0 + (j + 0.5) * g; kind[j * nx + i] = inR(ag, x, z) ? 2 : inR(inc, x, z) && !inR(hol, x, z) ? 1 : 0; }
  const vx = nx + 1, dist = new Int32Array(vx * (nz + 1)).fill(-1); let q: number[] = [];
  const cell = (i: number, j: number) => i < 0 || j < 0 || i >= nx || j >= nz ? 0 : kind[j * nx + i];
  for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const around = [cell(i - 1, j - 1), cell(i, j - 1), cell(i - 1, j), cell(i, j)]; if (around.includes(1) && around.includes(0)) { dist[j * vx + i] = 0; q.push(j * vx + i); } }
  while (q.length) { const next: number[] = []; for (const v of q) { const i = v % vx, j = (v - i) / vx;
    for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const a = i + di, b = j + dj; if (a < 0 || b < 0 || a > nx || b > nz) continue; const w = b * vx + a;
      if (dist[w] < 0 && [cell(a - 1, b - 1), cell(a, b - 1), cell(a - 1, b), cell(a, b)].includes(1)) { dist[w] = dist[v] + 1; next.push(w); } } } q = next; }
  const m = emptyMesh(), y = (v: number) => r.eave + Math.min(Math.max(0, dist[v]) * g * r.slope, r.maxRise);
  const P = (i: number, j: number) => [x0 + i * g, y(j * vx + i), z0 + j * g];
  const tri = (a: number[], b: number[], c: number[]) => { const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(n[0], n[1], n[2]); const k = m.positions.length / 3, col = linear('#b5603c');
    for (const p of [a, b, c]) { m.positions.push(...p); m.normals.push(n[0] / l, n[1] / l, n[2] / l); m.colors.push(...col); } m.indices.push(k, k + 1, k + 2); };
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { if (kind[j * nx + i] !== 1) continue;
    const a = P(i, j), b = P(i + 1, j), c = P(i, j + 1), d = P(i + 1, j + 1);
    if (Math.abs(b[1] - c[1]) > 1e-5) { tri(a, c, b); tri(b, c, d); } else { tri(a, c, d); tri(a, d, b); }
    const t = 0.16, f = '#8f4a2d';
    if (cell(i, j - 1) === 0) quad(m, [b[0], b[1] - t, b[2]], [a[0], a[1] - t, a[2]], a, b, [0, 0, -1], f);
    if (cell(i, j + 1) === 0) quad(m, [c[0], c[1] - t, c[2]], [d[0], d[1] - t, d[2]], d, c, [0, 0, 1], f);
    if (cell(i - 1, j) === 0) quad(m, [a[0], a[1] - t, a[2]], [c[0], c[1] - t, c[2]], c, a, [-1, 0, 0], f);
    if (cell(i + 1, j) === 0) quad(m, [d[0], d[1] - t, d[2]], [b[0], b[1] - t, b[2]], b, d, [1, 0, 0], f);
  }
  return m;
}
