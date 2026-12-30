// Packs a zone for the browser: geometry and light maps to public/house/<zone>/. Usage: node tools/house/pack.mjs <zone> [--light-only|--mesh-only]
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { encodeToKTX2 } from 'ktx2-encoder';
import { Pack } from '../proof/pack_mesh.mjs';
const [Z, how, one] = process.argv.slice(2), S = new URL(`../../sources/house/${Z}/`, import.meta.url), O = new URL(`../../public/house/${Z}/`, import.meta.url); mkdirSync(O, { recursive: true });
if (how === '--one') { const r = await encodeToKTX2(new Uint8Array(readFileSync(new URL(`pack/${one}.hdr`, S))), { isHDR: true, imageType: 'hdr', isUASTC: true, hdrQualityLevel: 1, generateMipmap: true, needSupercompression: true, isPerceptual: false, isSetKTX2SRGBTransferFunc: false }); writeFileSync(new URL(`light_${one}.ktx2`, O), r); process.exit(0); }
if (how !== '--light-only') {
  const J = JSON.parse(readFileSync(new URL('pack/room.json', S))), raw = readFileSync(new URL('pack/room.f32', S)), F = new Float32Array(raw.buffer, raw.byteOffset, raw.length / 4), k = new Pack(), groups = new Map();
  for (const j of J) { const key = j.name.startsWith('loose_') ? j.name.replace(/\.\d+$/, '') : `${Z}__${j.material}`; (groups.get(key) ?? groups.set(key, []).get(key)).push(j); }
  for (const [key, list] of groups) { const V = new Float32Array(list.reduce((a, j) => a + j.tris * 39, 0)); let i = 0; for (const j of list) { V.set(F.subarray(j.offset, j.offset + j.tris * 39), i); i += j.tris * 39; } k.add(key, V); }
  writeFileSync(new URL('room.bin', O), k.bytes); writeFileSync(new URL('room.json', O), JSON.stringify({ parts: k.parts, ...JSON.parse(readFileSync(new URL('room.json', S))) })); console.log(`${Z}: ${k.parts.length} parts, ${k.tris} triangles, ${(k.at / 1048576).toFixed(2)} MB`);
}
if (how !== '--mesh-only') { const jobs = [...Array(8).keys()].map(i => 't' + i).concat('night', 'lamps').filter(s => existsSync(new URL(`pack/${s}.hdr`, S))), n = jobs.length; const next = () => { const j = jobs.shift(); if (j) return new Promise(r => spawn(process.execPath, [process.argv[1], Z, '--one', j], { stdio: 'ignore' }).on('exit', r)).then(next); }; await Promise.all(Array.from({ length: 5 }, next)); console.log(`${Z}: ${n} light maps`); }
