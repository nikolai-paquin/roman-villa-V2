// Compresses the prepared surfaces to KTX2. Usage: node pack_tex.mjs [name...]
import { encodeToKTX2 } from 'ktx2-encoder';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { spawn } from 'node:child_process';
const S = new URL('../../sources/proof/pack/', import.meta.url), O = new URL('../../public/proof/room/', import.meta.url); mkdirSync(O, { recursive: true });
const J = JSON.parse(readFileSync(new URL('tex.json', S))); const args = process.argv.slice(2);
if (args[0] === '--one') {
  const [, n, k] = args, [width, height] = J[n][k], data = new Uint8Array(readFileSync(new URL(`${n}_${k}.rgba`, S)));
  const base = { generateMipmap: true, needSupercompression: true, imageDecoder: async () => ({ width, height, data }) };
  const o = k === 'c' ? { ...base, isUASTC: false, qualityLevel: 200, compressionLevel: 2, isPerceptual: true, isSetKTX2SRGBTransferFunc: true } : { ...base, isUASTC: true, uastcLDRQualityLevel: 1, enableRDO: true, rdoQualityLevel: 1.6, isPerceptual: false, isSetKTX2SRGBTransferFunc: false };
  const t = Date.now(), r = await encodeToKTX2(new Uint8Array(4), o); writeFileSync(new URL(`${n}_${k}.ktx2`, O), r); console.log(`${n}_${k} ${width}x${height} ${(r.length / 1024).toFixed(0)} KB ${((Date.now() - t) / 1000).toFixed(1)}s`);
} else {
  const jobs = Object.keys(J).filter(n => !args.length || args.includes(n)).flatMap(n => Object.keys(J[n]).map(k => [n, k])).sort((a, b) => J[b[0]][b[1]][0] - J[a[0]][a[1]][0]);
  const next = () => { const j = jobs.shift(); if (!j) return; return new Promise(r => spawn(process.execPath, [process.argv[1], '--one', ...j], { stdio: 'inherit' }).on('exit', r)).then(next); };
  await Promise.all(Array.from({ length: 6 }, next));
}
