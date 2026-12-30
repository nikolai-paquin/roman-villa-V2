// Adds up the core that every device downloads before anything can be drawn, squeezed the way a web host would send it. Behind the menu the rest of the estate follows (README, Loading). Usage: node tools/weigh.mjs <built folder>
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs'; import { join } from 'node:path'; import { fileURLToPath } from 'node:url'; import { gzipSync } from 'node:zlib';
const INDOORS = /^(fresco_(atrium|garden|study|upper)|mosaic_white|mosaic_border|floor_cubes|gravel|cocciopesto)_/;
export function weigh(D) {
  const P = join(D, 'proof/room'), W = join(D, 'house/people'), sum = {}, add = (k, f) => { if (!existsSync(f)) return; const b = readFileSync(f), n = /\.(ktx2|glb|m4a)$/.test(f) ? b.length : Math.min(b.length, gzipSync(b, { level: 6 }).length); sum[k] = (sum[k] ?? 0) + n; };
  const dir = (k, d, ok = () => true) => { if (existsSync(d)) for (const f of readdirSync(d)) if (ok(f)) add(k, join(d, f)); };
  add('program', join(D, 'index.html')); dir('program', join(D, 'assets')); dir('program', join(D, 'basis')); dir('walking map', join(D, 'baked'));
  add('rooms', join(P, 'room.bin')); add('rooms', join(P, 'room.json')); add('plants', join(P, 'plants.bin')); add('plants', join(P, 'plants.json')); add('light for moving things', join(P, 'probes.bin')); for (const f of ['meters.bin', 'meters.json']) add('light for moving things', join(D, 'house', f)); 
  dir('surfaces', P, f => /_(c|n)\.ktx2$/.test(f) && !INDOORS.test(f)); /* the indoor ones, and the light in the rooms, follow once one can walk */ dir('garden and land', join(D, 'land')); dir('people', W, f => /^(people\.json|weave.*|clips.*)$/.test(f)); add('people', join(D, 'house/voices/voices.json')); dir('objects', join(D, 'proof/objects')); return sum;
}
export const total = sum => Object.values(sum).reduce((a, b) => a + b, 0) / 1e6;
const all = d => readdirSync(d, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? all(join(d, e.name)) : statSync(join(d, e.name)).size), 0);
if (process.argv[1] === fileURLToPath(import.meta.url)) { const D = process.argv[2] ?? 'dist', sum = weigh(D); for (const [k, v] of Object.entries(sum)) console.log(k.padEnd(26), (v / 1e6).toFixed(1).padStart(6), 'MB'); console.log('the core, for every device'.padEnd(26), total(sum).toFixed(1).padStart(6), 'MB'); console.log('everything there is'.padEnd(26), (all(D) / 1e6).toFixed(0).padStart(6), 'MB'); }
