// Writes the exact walls, floors and surroundings of the finished rooms for Blender. Run: node tools/proof/export-shell.ts
import { mkdirSync, writeFileSync } from 'node:fs';
import { world } from '../../worlds/roman-villa/estate.ts';
import { buildComplex, type MeshData } from '../../src/engine/build.ts';
import { HERO_AREA, HERO_ROOMS, heroProp, heroQuad, withoutHero } from '../../src/engine/hero.ts';
import { buildTerrain } from '../../src/engine/terrain.ts';
import { sunAt } from '../../src/engine/sun.ts';

const villa = world.complexes[0], real = buildComplex(villa);
// One flat colour per room, so walls come out as single quads instead of painted bands.
const one = [{ to: Infinity, color: '#808080' }];
const plain = buildComplex({ ...villa, rooms: villa.rooms.map(r => ({ ...r, paint: one, floorColor: '#808080' })), patches: villa.patches.map(p => ({ ...p, color: '#808080' })), walls: villa.walls.map(w => ({ ...w, paint: one })) });
const quads: { room: string; p: number[][]; n: number[] }[] = [];
for (let i = 0; i < plain.mesh.positions.length / 12; i++) { const room = heroQuad(plain, plain.mesh, i); if (!room) continue; const o = i * 12;
  quads.push({ room, p: [0, 1, 2, 3].map(v => plain.mesh.positions.slice(o + v * 3, o + v * 3 + 3).map(q => +q.toFixed(4))), n: plain.mesh.normals.slice(o, o + 3) }); }
const near = (x: number, z: number, m = 14) => x > HERO_AREA[0] - m && x < HERO_AREA[0] + HERO_AREA[2] + m && z > HERO_AREA[1] - m && z < HERO_AREA[1] + HERO_AREA[3] + m;
const flat = (m: MeshData) => ({ p: m.positions.map(v => +v.toFixed(3)), c: m.colors.map(v => +v.toFixed(3)), i: m.indices });
const inside = (x: number, z: number) => x > HERO_AREA[0] && x < HERO_AREA[0] + HERO_AREA[2] && z > HERO_AREA[1] && z < HERO_AREA[1] + HERO_AREA[3];
const hours = [6.6, 7.6, 9, 10.75, 12.5, 14.25, 16, 17.2];
mkdirSync('sources/proof', { recursive: true });
writeFileSync('sources/proof/shell.json', JSON.stringify({
  area: HERO_AREA, rooms: Object.fromEntries(villa.rooms.filter(r => HERO_ROOMS.includes(r.id)).map(r => [r.id, r])), openings: villa.openings.filter(o => near(o.rect[0], o.rect[1], 0)), sky: villa.sky, patches: villa.patches.filter(p => inside(p.rect[0], p.rect[1])),
  quads, context: flat(withoutHero(real, real.mesh)), roofs: real.roofs.map(flat), land: flat(buildTerrain(world.terrain)), props: world.props.filter(p => near(p.at[0], p.at[2])), heroProps: world.props.filter(p => heroProp(real, p)), walls: villa.walls.filter(w => inside(w.rect[0] + w.rect[2] / 2, w.rect[1] + w.rect[3] / 2)),
  doors: world.doors.filter(d => d.leaves.some(l => near(l.hinge[0], l.hinge[1], 1))), hours, suns: hours.map(h => sunAt(world.sky, h)), roofSpecs: villa.roofs,
}));
const by: Record<string, number> = {}; for (const q of quads) by[q.room] = (by[q.room] ?? 0) + 1; console.log(by, 'props', world.props.filter(p => inside(p.at[0], p.at[2])).length, hours.map(h => `${h}: ${sunAt(world.sky, h).altitude.toFixed(0)}°`).join('  '));
