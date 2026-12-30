import { writeFileSync, mkdirSync } from 'node:fs';
import { world } from '../worlds/roman-villa/estate.ts'; import { buildComplex } from '../src/engine/build.ts'; import { buildNav } from '../src/engine/nav.ts';
const t = performance.now(), r = buildNav(world, world.complexes.map(buildComplex));
const json = JSON.stringify(r.navMesh); mkdirSync('public/baked', { recursive: true }); writeFileSync('public/baked/nav.json', json);
console.log(`walkable map: ${r.polys} polygons, ${r.removed} unreachable dropped, ${(json.length / 1e6).toFixed(1)} MB, ${((performance.now() - t) / 1000).toFixed(1)} s`);
