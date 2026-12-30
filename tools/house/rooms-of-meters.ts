// Notes which room each light meter stands in, so that light is never averaged across a wall. Run: node tools/house/rooms-of-meters.ts
import { writeFileSync } from 'node:fs';
import { world } from '../../worlds/roman-villa/estate.ts';
import { buildComplex } from '../../src/engine/build.ts';
const b = buildComplex(world.complexes[0]), ids = new Map<string, number>(), out = new Int16Array(108 * 60 * 4); let i = 0;
for (let y = 0; y < 4; y++) for (let z = 0; z < 60; z++) for (let x = 0; x < 108; x++) { const r = b.roomAt(30.1 + x * .75, 34 + z * .75) ?? '-'; if (!ids.has(r)) ids.set(r, ids.size); out[i++] = ids.get(r)!; }
writeFileSync('sources/house/all/room.i16', new Uint8Array(out.buffer)); console.log('meters in', ids.size, 'places');
