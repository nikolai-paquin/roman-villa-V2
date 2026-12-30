import { DEFAULT_QUERY_FILTER, type NavMesh } from 'navcat';
import { generateTiledNavMesh, floodFillNavMesh } from 'navcat/blocks';
import { findNearestPoly, createFindNearestPolyResult, getNodeByRef } from 'navcat';
import type { World } from './schema.ts';
import type { Built } from './build.ts';
import { boundary, buildTerrain } from './terrain.ts';

export const AGENT = { radius: .28, height: 1.75, climb: .24, slope: 42 };
const TRUNK = { cypress: .22, olive: .3, fruit: .14, pine: .3, bay: .45 } as const;
export const trunkRadius = (k: keyof typeof TRUNK) => TRUNK[k];

/** Every fixed solid in the world as triangles, for the walkable-surface map. */
export function navInput(world: World, built: Built[]) {
  const pos: number[] = [], idx: number[] = [];
  const box = (cx: number, cz: number, w: number, d: number, y0: number, y1: number, rot = 0) => {
    const o = pos.length / 3, c = Math.cos(rot), s = Math.sin(rot);
    for (const y of [y0, y1]) for (const [a, b] of [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]]) pos.push(cx + a * c + b * s, y, cz - a * s + b * c);
    for (const f of [[4, 7, 6, 5], [0, 1, 2, 3], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]) idx.push(o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]);
  };
  const cyl = (cx: number, cz: number, r: number, y0: number, y1: number, rz = r, n = 10) => {
    const o = pos.length / 3; for (const y of [y0, y1]) for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; pos.push(cx + Math.cos(a) * r, y, cz + Math.sin(a) * rz); }
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; idx.push(o + i, o + n + i, o + n + j, o + i, o + n + j, o + j); if (i > 1) idx.push(o + n, o + n + i, o + n + i - 1); }
  };
  for (const b of built) {
    for (const s of b.solids) { const [x, z] = b.toWorld(s.x + s.w / 2, s.z + s.d / 2); box(x, z, s.w, s.d, s.y0, s.y1, b.complex.rotY); }
    for (const w of b.water) { const [x, z] = b.toWorld(w.rect[0] + w.rect[2] / 2, w.rect[1] + w.rect[3] / 2); box(x, z, w.rect[2], w.rect[3], -1, .6, b.complex.rotY); }
  }
  for (const p of world.props) if (p.solid) { if (p.shape === 'box') box(p.at[0], p.at[2], p.size[0], p.size[2], p.at[1], p.at[1] + p.size[1], p.rotY ?? 0); else cyl(p.at[0], p.at[2], p.size[0] / 2, p.at[1], p.at[1] + p.size[1]); }
  for (const t of world.trees) { const y = groundAt(world, t.at[0], t.at[1]); cyl(t.at[0], t.at[1], TRUNK[t.kind], y - .5, y + 2); }
  for (const [x, z, rx, rz] of world.terrain.ponds ?? []) cyl(x, z, rx, -1.5, 1.6, rz, 24);
  for (const b of boundary(world.terrain)) box(b.x, b.z, b.w, b.d, b.y - 1, b.y + .9);
  const t = buildTerrain(world.terrain), o = pos.length / 3; for (const v of t.positions) pos.push(v); for (const i of t.indices) idx.push(o + i);
  return { positions: pos, indices: idx };
}
export const groundAt = (w: World, x: number, z: number) => w.terrain.holes.some(h => x > h[0] && x < h[0] + h[2] && z > h[1] && z < h[1] + h[3]) ? 0 : w.terrain.height(x, z);

export function buildNav(world: World, built: Built[], cs = .1): { navMesh: NavMesh; polys: number; removed: number } {
  const ch = .06, tile = 160;
  const { navMesh } = generateTiledNavMesh(navInput(world, built), {
    cellSize: cs, cellHeight: ch, tileSizeVoxels: tile, tileSizeWorld: tile * cs,
    walkableRadiusWorld: AGENT.radius, walkableRadiusVoxels: Math.ceil(AGENT.radius / cs - 1e-6), walkableClimbWorld: AGENT.climb, walkableClimbVoxels: Math.floor(AGENT.climb / ch + 1e-6),
    walkableHeightWorld: AGENT.height, walkableHeightVoxels: Math.ceil(AGENT.height / ch), walkableSlopeAngleDegrees: AGENT.slope,
    borderSize: Math.ceil(AGENT.radius / cs) + 3, minRegionArea: 12, mergeRegionArea: 40, maxSimplificationError: .9, maxEdgeLength: 120, maxVerticesPerPoly: 6, detailSampleDistance: .6, detailSampleMaxError: .06,
  });
  // Drop roofs, table tops and anything else you could never walk to.
  const near = findNearestPoly(createFindNearestPolyResult(), navMesh, world.spawn.at, [1, 2, 1], DEFAULT_QUERY_FILTER);
  if (!near.success) throw new Error('The starting point is not on walkable ground');
  const { reachable, unreachable } = floodFillNavMesh(navMesh, [near.nodeRef]);
  for (const r of unreachable) { const n = getNodeByRef(navMesh, r); n.flags = 0; const tl = navMesh.tiles[n.tileId]; if (tl?.polys[n.polyIndex]) tl.polys[n.polyIndex].flags = 0; }
  return { navMesh, polys: reachable.length, removed: unreachable.length };
}
