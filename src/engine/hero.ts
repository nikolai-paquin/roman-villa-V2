import type { Built, MeshData } from './build.ts';
import type { Prop, Rect } from './schema.ts';

/** Rooms finished to final quality. Their plain blocks are left out and a finished model is drawn instead; walking and touching still use the blocks. */
export const HERO_ROOMS = ['entry', 'atrium', 'tablinum', 'peristyle'];
/** The house from its front wall to the terrace wall, along the main axis. */
export const HERO_AREA: Rect = [64, 46, 41.71, 20];

/** Which finished room a quad faces: its id, 'way' for the sides of a doorway between them, or null. */
export function heroQuad(b: Built, m: MeshData, i: number): string | null {
  const p = m.positions, n = m.normals, o = i * 12, c = [0, 1, 2].map(a => (p[o + a] + p[o + 3 + a] + p[o + 6 + a] + p[o + 9 + a]) / 4 + n[o + a] * .02);
  const room = b.roomAt(c[0], c[2], c[1]); if (room && HERO_ROOMS.includes(room)) return room; for (const id of HERO_ROOMS) { const r = b.complex.rooms.find(q => q.id === id)!.rect; if (c[1] < 2 && c[0] > r[0] && c[0] < r[0] + r[2] && c[2] > r[1] && c[2] < r[1] + r[3]) return id; } // tops of low walls inside the room
  if (room !== '') return null;
  const [x, z, w, d] = HERO_AREA; if (c[0] < x || c[0] > x + w || c[2] < z || c[2] > z + d) return null;
  return [[.6, 0], [-.6, 0], [0, .6], [0, -.6]].some(([dx, dz]) => HERO_ROOMS.includes(b.roomAt(c[0] + dx, c[2] + dz, 1) ?? '')) ? 'way' : null;
}
/** The finished house in pieces that are fetched on the way to them. The first piece is there from the start; a doorway between two pieces belongs to the earlier one. */
/** `outside`: the block of building whose outer walls belong to the piece. They face no room, so they come under the name 'outside'.
 *  `ground`: a piece in the open air: everything standing on these rectangles is its own, walls with their tops and outer sides, hedges and blocks. The first one says where it is.
 *  `building`: the piece is a building of its own, not a part of the villa. */
export interface Zone { id: string; rooms: string[]; outside?: Rect; ground?: Rect[]; building?: string }
export const ZONES: Zone[] = [
  { id: 'main', rooms: HERO_ROOMS }, { id: 'dine', rooms: ['dining', 'hall', 'serving'] }, { id: 'books', rooms: ['library', 'lightcourt'] }, { id: 'beds', rooms: ['lady', 'children', 'owner', 'linen', 'southway'] },
  { id: 'walk', rooms: ['loggia'] }, { id: 'cook', rooms: ['kitchen', 'northway', 'jars'] }, { id: 'bath', rooms: ['baths', 'changing', 'furnace'] }, { id: 'wine', rooms: ['press', 'wineyard'] },
  { id: 'work', rooms: ['steward', 'stores', 'weaving'] }, { id: 'front', rooms: ['waiting', 'doorkeeper', 'wardrobe', 'household'] },
  { id: 'cells', rooms: ['overseer', 'cell1', 'cell2', 'cell3', 'cell4', 'cell5', 'cell6', 'farmkitchen', 'porch'] }, { id: 'barns', rooms: ['oxen', 'stable', 'tools', 'carts'] }, { id: 'yard', rooms: ['yard', 'gate', 'hay', 'lodge'], outside: [30, 33.5, 34, 45] },
  { id: 'aviary', rooms: ['aviary'], ground: [[66, 7, 39.5, 26.5], [64, 33.4, 46.1, .2]] }, { id: 'terrace', rooms: ['terrace', 'stairs'], ground: [[110.1, 33.5, 31.4, 45], [141.2, 53.9, 6.4, 4.2]] }, { id: 'kgarden', rooms: ['kitchengarden'], ground: [[66, 78.5, 39.5, 22], [64, 78.4, 46.1, .2]] },
  { id: 'granary', rooms: ['granary'], building: 'granary', ground: [[2, 2, 60, 30]] }, { id: 'fold', rooms: ['fold'], ground: [[33, 88, 22, 13]] },
];
/** Pieces that stand in the open, and which of their rooms can be looked into from outside. */
export const OUTDOOR = ZONES.filter(z => z.outside || z.ground).map(z => ({ id: z.id, open: z.id === 'yard' ? ['yard', 'gate'] : z.rooms }));
const OUTER = ZONES.filter(z => z.outside).map(z => [z.id, z.outside!] as const);
const GROUND = ZONES.filter(z => z.ground).map(z => [z.id, z.ground!, !z.building && z.id !== 'fold'] as const);
const within = (r: Rect, x: number, z: number, m = 0) => x > r[0] - m && x < r[0] + r[2] + m && z > r[1] - m && z < r[1] + r[3] + m;
const OWNER = new Map(ZONES.flatMap(z => z.rooms.map(r => [r, z.id] as const)));
export const zoneOfRoom = (room: string | null | undefined) => (room ? OWNER.get(room) ?? null : null);
/** Every rectangle of a zone's rooms, or the ground of a piece that has no room in this building. */
export const zoneRects = (b: Built, id: string): Rect[] => { const own = b.complex.rooms.filter(r => OWNER.get(r.id) === id).flatMap(r => [r.rect, ...(r.also ?? [])]); return own.length ? own : ZONES.find(z => z.id === id)?.ground?.slice(0, 1) ?? []; };
/** Which piece of the finished house a quad belongs to and which room it faces ('way' for the sides of a doorway or window), or null for plain blocks. */
export function zoneQuad(b: Built, m: MeshData, i: number): [zone: string, room: string] | null {
  const p = m.positions, n = m.normals, o = i * 12, c = [0, 1, 2].map(a => (p[o + a] + p[o + 3 + a] + p[o + 6 + a] + p[o + 9 + a]) / 4 + n[o + a] * .02);
  if (!hasHero(b)) { const z = ZONES.find(q => q.building === b.complex.id), r = b.roomAt(...b.toWorld(c[0], c[2]), c[1]); return z ? [z.id, r === '' ? 'way' : r ?? 'outside'] : null; } // a building that is one piece
  const main = heroQuad(b, m, i); if (main) return ['main', main]; const room = b.roomAt(c[0], c[2], c[1]);
  const own = zoneOfRoom(room); if (own && own !== 'main') return [own, room!];
  if (room === null || room === '') for (const r of b.complex.rooms) { const z = OWNER.get(r.id); if (z && z !== 'main' && c[1] < 0 && [r.rect, ...(r.also ?? [])].some(q => c[0] > q[0] && c[0] < q[0] + q[2] && c[2] > q[1] && c[2] < q[1] + q[3])) return [z, r.id]; } // the sides of sunk floors
  if (room === null && c[1] < 9) for (const [id, [x, z, w, d]] of OUTER) if (Math.abs(n[o + 1]) < .5 && (Math.abs(c[0] - x) < .1 && n[o] < -.5 && c[2] > z && c[2] < z + d || Math.abs(c[2] - z) < .1 && n[o + 2] < -.5 && c[0] > x && c[0] < x + w || Math.abs(c[2] - z - d) < .1 && n[o + 2] > .5 && c[0] > x && c[0] < x + w)) return [id, 'outside'];
  if (room === null && c[1] < 3.6) for (const [id, G, walls] of GROUND) if (walls && G.some(r => within(r, c[0], c[2], .12))) return [id, 'outside'];
  if (room !== '') return null; let best = 99; for (const [dx, dz] of [[.6, 0], [-.6, 0], [0, .6], [0, -.6]]) { const k = ZONES.findIndex(z => z.rooms.includes(b.roomAt(c[0] + dx, c[2] + dz, 1) ?? '-')); if (k > 0) best = Math.min(best, k); }
  return best < 99 ? [ZONES[best].id, 'way'] : null;
}
/** The mesh sorted into plain blocks ('') and the stand-in blocks of each zone. */
export function byZone(b: Built, m: MeshData): Map<string, MeshData> {
  const out = new Map<string, MeshData>(); for (let i = 0; i < m.positions.length / 12; i++) { const z = zoneQuad(b, m, i)?.[0] ?? ''; let t = out.get(z); if (!t) out.set(z, (t = { positions: [], normals: [], colors: [], indices: [] })); const k = t.positions.length / 3; for (const key of ['positions', 'normals', 'colors'] as const) for (let j = 0; j < 12; j++) t[key].push(m[key][i * 12 + j]); t.indices.push(k, k + 1, k + 2, k, k + 2, k + 3); } return out;
}
/** The zone a fixed block stands in, or null. */
export const zoneProp = (b: Built, p: Prop): string | null => { for (const r of b.complex.rooms) { const z = OWNER.get(r.id); if (z && [r.rect, ...(r.also ?? [])].some(q => within(q, p.at[0], p.at[2]))) return z; } const open = GROUND.find(([, G]) => within(G[0], p.at[0], p.at[2]))?.[0]; if (open) return open; for (const r of b.complex.rooms) { const z = OWNER.get(r.id); if (z && within(r.rect, p.at[0], p.at[2], .36)) return z; } /* a post in the open side of a shed stands in the wall's line */ return null; };
/** Does this building hold the finished rooms? */
export const hasHero = (b: Built) => HERO_ROOMS.every(id => b.complex.rooms.some(r => r.id === id));
/** The mesh without the finished rooms. */
export function withoutHero(b: Built, m: MeshData): MeshData {
  const out: MeshData = { positions: [], normals: [], colors: [], indices: [] };
  for (let i = 0; i < m.positions.length / 12; i++) { if (heroQuad(b, m, i)) continue; const k = out.positions.length / 3; for (const key of ['positions', 'normals', 'colors'] as const) out[key].push(...m[key].slice(i * 12, i * 12 + 12)); out.indices.push(k, k + 1, k + 2, k, k + 2, k + 3); }
  return out;
}
/** Fixed blocks that a finished model replaces. */
export const heroProp = (b: Built, p: Prop) => HERO_ROOMS.some(id => { const [x, z, w, d] = b.complex.rooms.find(q => q.id === id)!.rect; return p.at[0] > x && p.at[0] < x + w && p.at[2] > z && p.at[2] < z + d; });
