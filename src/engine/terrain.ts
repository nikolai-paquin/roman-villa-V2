import type { TerrainDef } from './schema.ts';
import { emptyMesh, linear, type MeshData } from './build.ts';

const lines = (a: number, b: number, extra: number[], step: number) => {
  const v = new Set<number>(extra.filter(e => e > a && e < b)); const key = [...v];
  for (let x = a; x < b; x += step) if (!key.some(k => Math.abs(k - x) < step * .3)) v.add(x);
  return [...v.add(a).add(b)].sort((p, q) => p - q);
};
/** The land inside the boundary wall, with holes where paved ground takes over. */
export function buildTerrain(t: TerrainDef, step = 1): MeshData {
  const [bx, bz, bw, bd] = t.bounds, xs = lines(bx, bx + bw, t.lines.x, step), zs = lines(bz, bz + bd, t.lines.z, step), m = emptyMesh();
  const e = .05, n = (x: number, z: number) => { const a = t.height(x - e, z) - t.height(x + e, z), c = t.height(x, z - e) - t.height(x, z + e), l = Math.hypot(a, 2 * e, c); return [a / l, 2 * e / l, c / l]; };
  for (const z of zs) for (const x of xs) { m.positions.push(x, t.height(x, z), z); m.normals.push(...n(x, z)); m.colors.push(...linear(t.color(x, z))); }
  const w = xs.length;
  for (let j = 0; j < zs.length - 1; j++) for (let i = 0; i < w - 1; i++) {
    const cx = (xs[i] + xs[i + 1]) / 2, cz = (zs[j] + zs[j + 1]) / 2;
    if (t.holes.some(h => cx > h[0] && cx < h[0] + h[2] && cz > h[1] && cz < h[1] + h[3])) continue;
    const a = j * w + i; m.indices.push(a, a + w, a + 1, a + 1, a + w, a + w + 1);
  }
  return m;
}
/** Low wall around the estate, in short lengths that follow the ground. */
export function boundary(t: TerrainDef, gaps: [number, number, number][] = []) {
  const [x, z, w, d] = t.bounds, i = 1.2, seg = 2, out: { x: number; y: number; z: number; w: number; d: number }[] = [];
  const run = (ax: number, az: number, along: 'x' | 'z', len: number) => { for (let s = 0; s < len; s += seg) { const px = along === 'x' ? ax + s + seg / 2 : ax, pz = along === 'z' ? az + s + seg / 2 : az;
    if (gaps.some(g => Math.hypot(g[0] - px, g[1] - pz) < g[2])) continue; out.push({ x: px, y: t.height(px, pz), z: pz, w: along === 'x' ? seg : .6, d: along === 'z' ? seg : .6 }); } };
  run(x + i, z + i, 'x', w - 2 * i); run(x + i, z + d - i, 'x', w - 2 * i); run(x + i, z + i, 'z', d - 2 * i); run(x + w - i, z + i, 'z', d - 2 * i);
  return out;
}
