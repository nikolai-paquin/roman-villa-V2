// Packs the finished room's geometry: welded, ordered for the graphics chip, quantised and compressed.
import { readFileSync, writeFileSync } from 'node:fs';
import { Pack } from './pack_mesh.mjs';
const S = new URL('../../sources/proof/pack/', import.meta.url), O = new URL('../../public/proof/room/', import.meta.url), J = JSON.parse(readFileSync(new URL('room.json', S))), raw = readFileSync(new URL('room.f32', S)), F = new Float32Array(raw.buffer, raw.byteOffset, raw.length / 4), k = new Pack();
const groups = new Map(); for (const j of J) { const key = j.name.startsWith('loose_') ? j.name.replace(/\.\d+$/, '') : `${j.name[0]}__${j.material}`; (groups.get(key) ?? groups.set(key, []).get(key)).push(j); } // things that share a surface and light map are drawn together
for (const [key, list] of groups) { const V = new Float32Array(list.reduce((a, j) => a + j.tris * 39, 0)); let i = 0; for (const j of list) { V.set(F.subarray(j.offset, j.offset + j.tris * 39), i); i += j.tris * 39; } k.add(key, V); }
writeFileSync(new URL('room.bin', O), k.bytes); writeFileSync(new URL('room.json', O), JSON.stringify({ parts: k.parts, ...JSON.parse(readFileSync(new URL('../../sources/proof/room.json', import.meta.url))) })); console.log(`${k.parts.length} parts, ${k.tris} triangles, ${k.verts} vertices, ${(k.at / 1048576).toFixed(2)} MB`);
