import { test } from 'node:test'; import assert from 'node:assert/strict';
import { world } from '../worlds/roman-villa/estate.ts'; import { buildComplex, buildRoof, BASE } from '../src/engine/build.ts';
const built = world.complexes.map(buildComplex);
const check = (m: { positions: number[]; normals: number[]; indices: number[] }, what: string) => { let bad = 0;
  for (let i = 0; i < m.indices.length; i += 3) { const [a, b, c] = [0, 1, 2].map(k => { const o = m.indices[i + k] * 3; return m.positions.slice(o, o + 3); }); const u = b.map((v, k) => v - a[k]), w = c.map((v, k) => v - a[k]);
    const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; const o = m.indices[i] * 3; if (n[0] * m.normals[o] + n[1] * m.normals[o + 1] + n[2] * m.normals[o + 2] <= 0) bad++; }
  assert.equal(bad, 0, `${what}: ${bad} triangles face the wrong way`); };
test('every wall, floor and roof triangle faces outwards', () => { built.forEach(b => { check(b.mesh, b.complex.id); b.roofs.forEach((r, i) => check(r, `${b.complex.id} roof ${i}`)); }); });
test('solid boxes never overlap', () => { for (const b of built) { const s = b.solids; let bad = 0; for (let i = 0; i < s.length; i++) for (let j = i + 1; j < s.length; j++) { const p = s[i], q = s[j], e = 1e-6; if (p.x < q.x + q.w - e && q.x < p.x + p.w - e && p.z < q.z + q.d - e && q.z < p.z + p.d - e && p.y0 < q.y1 - e && q.y0 < p.y1 - e) bad++; } assert.equal(bad, 0); assert.ok(s.every(k => k.y1 > k.y0 && k.y0 >= BASE)); } });
test('named rooms exist where the plan puts them, at the planned size', () => {
  const names = new Set(built.flatMap(b => b.complex.rooms.map(r => r.name))); const main = ['Entry', 'Atrium', 'Tablinum', 'Inner garden', 'Terrace walk', 'Dining room', 'Painted hall', "Owner's bedroom", "Lady's bedroom", "Children's room", 'Library', 'Kitchen', 'Baths', 'Press room', 'Wine yard'];
  assert.equal(main.filter(n => !names.has(n)).length, 0);
  for (const b of built) for (const r of b.complex.rooms) { const [x, z] = b.toWorld(r.rect[0] + r.rect[2] / 2, r.rect[1] + r.rect[3] / 2); assert.equal(b.roomAt(x, z, (r.floor ?? 0) + .5), r.id, `${r.name} centre`); }
});
test('rooms do not overlap', () => { for (const b of built) { const r = b.complex.rooms.flatMap(q => [q.rect, ...(q.also ?? [])].map(rect => ({ id: q.id, rect }))); for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) { const [a, c, w, d] = r[i].rect, [e, f, g, h] = r[j].rect, t = 1e-6; assert.ok(r[i].id === r[j].id || a >= e + g - t || e >= a + w - t || c >= f + h - t || f >= c + d - t, `${r[i].id} overlaps ${r[j].id}`); } } });
console.log('solids', built.map(b => b.solids.length), 'triangles', built.map(b => b.mesh.indices.length / 3), 'roof triangles', built.map(b => b.roofs.map(r => r.indices.length / 3)), 'props', world.props.length, 'trees', world.trees.length, 'doors', world.doors.length);
