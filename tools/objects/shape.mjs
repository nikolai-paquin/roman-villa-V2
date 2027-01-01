// Writes only the shape of finished objects, for Blender: node tools/objects/shape.mjs <near|far> <to.json> name [name ...]   {name: {p: [x, y, z, ...], i: [...]}} in metres, y up
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { existsSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), [which, to, ...names] = process.argv.slice(2), out = {};
for (const n of names) {
  const f = ['house', 'proof'].map(d => fileURLToPath(new URL(`../../public/${d}/objects/${n}.glb`, import.meta.url))).find(existsSync); if (!f) { console.warn(`${n} is not made yet`); continue; }
  const doc = await io.read(f), p = [], i = []; let one = null; doc.getRoot().listScenes()[0].traverse(q => { if (q.getName() === which) one = q; });
  const add = q => { const m = q.getMesh(), M = q.getWorldMatrix(); if (m) for (const s of m.listPrimitives()) { const a = s.getAttribute('POSITION'), k = p.length / 3, e = []; for (let v = 0; v < a.getCount(); v++) { a.getElement(v, e); for (let r = 0; r < 3; r++) p.push(+(M[r] * e[0] + M[4 + r] * e[1] + M[8 + r] * e[2] + M[12 + r]).toFixed(4)); } for (const v of s.getIndices().getArray()) i.push(v + k); } q.listChildren().forEach(add); }; add(one);
  out[n] = { p, i };
}
writeFileSync(to, JSON.stringify(out));
