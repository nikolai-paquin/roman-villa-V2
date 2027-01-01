// Takes out of a model file's list of contents what only repeats the format's defaults, and names nobody reads. In a file of movements, with thousands of short tracks, that is a sixth of it. node tools/person/slim.mjs <file.glb> ...
import { readFileSync, renameSync, writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
export function slim(glb) {
  const b = Buffer.from(glb), n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n).toString('utf8')), rest = b.subarray(20 + n), times = new Set((j.animations ?? []).flatMap(a => a.samplers.map(s => s.input))), places = new Set((j.meshes ?? []).flatMap(m => m.primitives.flatMap(p => [p.attributes.POSITION, ...(p.targets ?? []).map(t => t.POSITION)])));
  (j.accessors ?? []).forEach((a, i) => { delete a.name; if (a.normalized === false) delete a.normalized; if (a.byteOffset === 0) delete a.byteOffset; if (!times.has(i) && !places.has(i)) { delete a.min; delete a.max; } });
  for (const a of j.animations ?? []) for (const s of a.samplers) if (s.interpolation === 'LINEAR') delete s.interpolation;
  let t = Buffer.from(JSON.stringify(j)); t = Buffer.concat([t, Buffer.alloc((4 - t.length % 4) % 4, 32)]); const head = Buffer.from(b.subarray(0, 20)); head.writeUInt32LE(20 + t.length + rest.length, 8); head.writeUInt32LE(t.length, 12); return Buffer.concat([head, t, rest]);
}
if (process.argv[1] === fileURLToPath(import.meta.url)) for (const f of process.argv.slice(2)) { const was = readFileSync(f), now = slim(was); writeFileSync(f + '.part', now); renameSync(f + '.part', f); console.log(f, (was.length / 1e6).toFixed(2), '->', (now.length / 1e6).toFixed(2), 'MB'); }
