import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'; import { makeSim } from './setup.ts';

interface Part { name: string; vertices: number; indices: number; lo: number[]; span: number; v: [number, number]; i: [number, number] }
/** The drawn walls of every room: where their corners are, three to a face. Beams, bars and slats may cross a window; plaster, stone and paintings may not. */
async function walls(): Promise<{ name: string; p: Float32Array; lo: number[]; hi: number[] }[]> {
  await MeshoptDecoder.ready; const out = []; const dirs = ['public/proof/room', ...readdirSync('public/house').map(d => 'public/house/' + d)].filter(d => existsSync(d + '/room.json'));
  for (const d of dirs) {
    const bin = new Uint8Array(readFileSync(d + '/room.bin')); for (const p of (JSON.parse(readFileSync(d + '/room.json', 'utf8')) as { parts: Part[] }).parts) {
      if (p.name.startsWith('loose_') || !/__(stucco|fresco|marble|brick|fieldstone|limewash|plaster|ashlar|opus|rough)/.test(p.name)) continue; const v = new Uint8Array(p.vertices * 32), i = new Uint8Array(p.indices * 4); MeshoptDecoder.decodeVertexBuffer(v, p.vertices, 32, bin.subarray(p.v[0], p.v[0] + p.v[1])); MeshoptDecoder.decodeIndexBuffer(i, p.indices, 4, bin.subarray(p.i[0], p.i[0] + p.i[1]));
      const u = new Uint16Array(v.buffer), ix = new Uint32Array(i.buffer), q = new Float32Array(ix.length * 3), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; ix.forEach((k, n) => { for (let a = 0; a < 3; a++) { const c = p.lo[a] + u[k * 16 + a] / 65535 * p.span; q[n * 3 + a] = c; lo[a] = Math.min(lo[a], c); hi[a] = Math.max(hi[a], c); } }); out.push({ name: p.name, p: q, lo, hi }); } }
  return out;
}
/** How far along from `o` by `d` this face is met, or null. */
function met(q: Float32Array, n: number, o: number[], d: number[]): number | null {
  const e = (k: number, a: number) => q[n + k * 3 + a] - q[n + a], e1 = [e(1, 0), e(1, 1), e(1, 2)], e2 = [e(2, 0), e(2, 1), e(2, 2)], h = [d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0]], k = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (Math.abs(k) < 1e-9) return null;
  const s = [o[0] - q[n], o[1] - q[n + 1], o[2] - q[n + 2]], u = (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]) / k; if (u < 0 || u > 1) return null; const c = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]], w = (d[0] * c[0] + d[1] * c[1] + d[2] * c[2]) / k; if (w < 0 || u + w > 1) return null; const t = (e2[0] * c[0] + e2[1] * c[1] + e2[2] * c[2]) / k; return t > 0 && t < 1 ? t : null;
}

test('no wall is drawn across a doorway or a window', async () => {
  const sim = await makeSim(), all = await walls(), bad = new Set<string>(); assert.ok(all.length > 60, `only ${all.length} walls were read`);
  for (const b of sim.built) for (const op of b.complex.openings) {
    if (b.complex.id === 'granary' && op.sill) continue; /* its air holes are meant to be slatted */ const [x, z, w, d] = op.rect, thin = w < d, lo = op.sill ?? 0;
    for (const y of [lo + (op.head - lo) * .35, lo + (op.head - lo) * .75]) for (const k of [.3, .7]) {
      const A = b.toWorld(...(thin ? [x - .12, z + d * k] : [x + w * k, z - .12]) as [number, number]), B = b.toWorld(...(thin ? [x + w + .12, z + d * k] : [x + w * k, z + d + .12]) as [number, number]), o = [A[0], y, A[1]], dir = [B[0] - A[0], 0, B[1] - A[1]], from = [Math.min(A[0], B[0]), y, Math.min(A[1], B[1])], to = [Math.max(A[0], B[0]), y, Math.max(A[1], B[1])];
      for (const m of all) { if (from.some((q, a) => q > m.hi[a]) || to.some((q, a) => q < m.lo[a])) continue; for (let n = 0; n < m.p.length; n += 9) if (met(m.p, n, o, dir) !== null) { bad.add(`${m.name} across the opening at ${op.rect.join(', ')} of ${b.complex.id}`); break; } } } }
  assert.deepEqual([...bad], []);
});
