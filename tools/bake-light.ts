import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import { existsSync, readFileSync, writeFileSync } from 'node:fs'; import { createHash } from 'node:crypto'; import { availableParallelism } from 'node:os';
import { world } from '../worlds/roman-villa/estate.ts'; import { buildComplex } from '../src/engine/build.ts'; import { gridOf, sampleGrid, settle, trace } from '../src/engine/light.ts';
const built = world.complexes.map(buildComplex);
if (!isMainThread) { const r = trace(world, built, workerData.a, workerData.b); parentPort!.postMessage(r, [r.rays.buffer as ArrayBuffer, r.sky.buffer as ArrayBuffer, r.links.buffer as ArrayBuffer]); }
else {
  // Only recalculate when the walls or the method have changed
  const key = createHash('sha1').update(JSON.stringify([world.lightGrid, built.map(b => b.solids)])).update(readFileSync('src/engine/light.ts')).digest('hex'), mark = 'public/baked/sky.key';
  if (existsSync(mark) && existsSync('public/baked/sky.bin') && readFileSync(mark, 'utf8') === key && !process.argv.includes('--force')) { console.log('indoor light: up to date'); process.exit(0); }
  const t = performance.now(), g = gridOf(world), n = Math.max(1, Math.min(12, availableParallelism() - 2)), jobs = 46, parts: { rays: Int32Array; sky: Float32Array; links: Uint8Array }[] = []; let next = 0;
  await Promise.all(Array.from({ length: n }, async () => { while (next < jobs) { const i = next++, a = Math.floor(i * g.nz / jobs), b = Math.floor((i + 1) * g.nz / jobs); parts[i] = await new Promise((ok, no) => { const w = new Worker(new URL(import.meta.url), { workerData: { a, b } }); w.once('message', ok); w.once('error', no); }); } }));
  const all = new Int32Array(parts.reduce((s, p) => s + p.rays.length, 0)), sky = new Float32Array(parts.reduce((s, p) => s + p.sky.length, 0)), links = new Uint8Array(sky.length); let o = 0, q = 0; for (const p of parts) { all.set(p.rays, o); o += p.rays.length; sky.set(p.sky, q); links.set(p.links, q); q += p.sky.length; }
  const v = settle(g, all, sky, links); writeFileSync(mark, key); writeFileSync('public/baked/sky.bin', v);
  console.log(`indoor light: ${g.nx}×${g.ny}×${g.nz} cells, ${(v.length / 1024).toFixed(0)} KB, ${((performance.now() - t) / 1000).toFixed(1)} s`);
  for (const [name, x, z] of [['road', 40, 56], ['atrium under the opening', 77.6, 56], ['atrium corner', 70.5, 60], ['tablinum', 89, 54], ['inner garden court', 99, 52], ['inner garden walk', 94, 48], ['terrace walk', 107, 60], ['dining room', 98, 68], ['library', 72, 75], ["owner's bedroom", 83, 63], ['service corridor', 75, 46], ['press room', 72, 38]] as const) console.log(`  ${name.padEnd(26)} ${(sampleGrid(g, v, x, 1.6, z) * 100).toFixed(1)}%`);
}
