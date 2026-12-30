// Turns a downloaded 3D object into one the browser can afford: true size, standing on its base, two levels of detail, small textures.
// Usage: node tools/objects/intake.mjs lamp [jug ...]   reads sources/objects/<name>.glb, writes public/proof/objects/<name>.glb (public/house/objects for things fetched on the way to their room)
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression, KHRMeshQuantization, KHRTextureBasisu } from '@gltf-transform/extensions';
import { dedup, flatten, join, mergeDocuments, prune, compactPrimitive, quantize, reorder, transformMesh, unpartition, weld } from '@gltf-transform/functions';
import { encodeToKTX2 } from 'ktx2-encoder';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import { existsSync, mkdirSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import sharp from 'sharp';

/** Longest side to match (x sideways, y height), metres; triangles close up; colour texture size; a turn about the upright if the maker faced it another way. */
const REAL = { lamp: { side: 'x', size: .17, near: 7000 }, jug: { side: 'y', size: .26, near: 7000 }, jar: { side: 'y', size: .4, near: 6000 }, loaf: { side: 'x', size: .21, near: 6000 }, basket: { side: 'x', size: .33, near: 14000, thin: true } };
/** The house's things: true size [x, y, z] in metres as the maker faced it, then a turn (degrees) so that seats face +z and beds have their heads towards +x. */
const HOUSE = { couch: { fit: [.96, .686, 2.1], turn: 90, near: 14000, big: true }, bed: { fit: [1.12, .737, 2.05], turn: 90, near: 14000, big: true }, sidetable: { fit: [.84, .56, .84], near: 7000 }, folding: { fit: [.62, .508, .56], near: 7000 }, wicker: { fit: [.74, .9, .71], turn: -90, near: 42500, thin: true }, brazier: { fit: [.57, .32, .6], near: 7000 },
  lyre: { fit: [.17, .62, .32], near: 6000 }, horse: { fit: [.15, .24, .3], near: 5000 }, vanity: { fit: [.3, .3, .25], near: 6000 }, scrolls: { fit: [.28, .4, .26], near: 7000 }, bust: { fit: [.36, .54, .285], near: 9000 }, fowl: { fit: [.36, .11, .36], near: 7000 }, starters: { fit: [.34, .063, .34], near: 7000 }, cup: { fit: [.11, .074, .17], near: 5000 }, krater: { fit: [.31, .49, .384], near: 8000 },
  cookpot: { fit: [.22, .26, .22], near: 4000 }, cauldron: { fit: [.34, .42, .34], near: 6000 }, mortar: { fit: [.34, .19, .34], near: 4000 }, larder: { fit: [.27, .95, .79], near: 12000, thin: true }, amphora: { fit: [.37, .98, .365], near: 5000 }, grapes: { fit: [.46, .335, .47], near: 14000, thin: true }, strigils: { fit: [.13, .32, .21], near: 6000 },
  plough: { fit: [.62, 1.05, 2.1], near: 8000 }, quern: { fit: [.46, .31, .46], near: 5000 }, yoke: { fit: [.55, .18, 1.6], near: 7000 }, packsaddle: { fit: [.5, .67, .62], near: 14000, thin: true }, heap: { fit: [.5, .2, .84], near: 16000, thin: true },
  herm: { fit: [.42, 1.5, .36], near: 11000 }, dolphin: { fit: [.5, .95, .5], near: 11000 }, gardenkrater: { fit: [.8, 1.05, .8], near: 13000 },
  lampbearer: { fit: [.615, 1.35, .65], turn: -90, near: 14000 }, roast: { fit: [.52, .17, .38], near: 14000, thin: true }, sweets: { fit: [.3, .13, .3], near: 14000 }, winejug: { fit: [.13, .27, .15], turn: -90, near: 12000 }, fishplate: { fit: [.31, .05, .31], turn: -90, near: 14000, thin: true }, kennel: { fit: [1.35, .95, 1.05], turn: -90, near: 12000, thin: true },
  bucket: { from: 'polyhaven/wooden_bucket_01/wooden_bucket_01.gltf', fit: [.33, .5, .31], near: 4200, thin: true }, axe: { from: 'polyhaven/wooden_axe/wooden_axe.gltf', fit: [.047, .72, .24], near: 2600 } }, FAR = 700;
const S = new URL('../../sources/objects/', import.meta.url), FIRST = new URL('../../public/proof/objects/', import.meta.url), LATER = new URL('../../public/house/objects/', import.meta.url); mkdirSync(LATER, { recursive: true });
await MeshoptEncoder.ready; await MeshoptDecoder.ready; await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const triangles = p => p.getIndices().getCount() / 3;

async function shrink(tex, side, colour, basis) {
  const { data, info } = await sharp(tex.getImage()).resize(side, side, { fit: 'fill', kernel: 'lanczos3' }).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  const base = { generateMipmap: true, needSupercompression: true, imageDecoder: async () => ({ width: info.width, height: info.height, data: new Uint8Array(data) }) };
  const how = colour === 'normal' ? { isUASTC: true, uastcLDRQualityLevel: 1, enableRDO: true, rdoQualityLevel: 1.6, isNormalMap: true, isPerceptual: false, isSetKTX2SRGBTransferFunc: false } : { isUASTC: false, qualityLevel: 190, compressionLevel: 2, isPerceptual: colour === 'colour', isSetKTX2SRGBTransferFunc: colour === 'colour' };
  tex.setImage(await encodeToKTX2(new Uint8Array(4), { ...base, ...how })).setMimeType('image/ktx2').setURI(''); basis.setRequired(true);
}

for (const name of process.argv.slice(2)) {
  const real = REAL[name] ?? HOUSE[name], O = REAL[name] ? FIRST : LATER; if (!real) throw new Error(`No real size given for ${name}`);
  const doc = await io.read(fileURLToPath(real.from ? new URL(`../${real.from}`, S) : new URL(`${name}.glb`, S))); doc.setLogger({ debug() {}, info() {}, warn: console.warn, error: console.error });
  for (const a of doc.getRoot().listAnimations()) a.dispose(); await doc.transform(flatten(), dedup(), weld(), join({ keepNamed: false }), prune());
  const node = doc.getRoot().listNodes().find(n => n.getMesh()), mesh = node.getMesh(); transformMesh(mesh, node.getMatrix()); node.setMatrix([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (const p of mesh.listPrimitives()) { const a = p.getAttribute('POSITION').getMinNormalized([]), b = p.getAttribute('POSITION').getMaxNormalized([]); for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], a[i]); hi[i] = Math.max(hi[i], b[i]); } }
  const one = real.fit ? 0 : real.size / (real.side === 'y' ? hi[1] - lo[1] : Math.max(hi[0] - lo[0], hi[2] - lo[2])), k = real.fit ? real.fit.map((f, i) => f / (hi[i] - lo[i])) : [one, one, one], was = mesh.listPrimitives().reduce((n, p) => n + triangles(p), 0), a = (real.turn ?? 0) * Math.PI / 180, cs = Math.round(Math.cos(a)), sn = Math.round(Math.sin(a));
  const place = m => { transformMesh(m, [k[0], 0, 0, 0, 0, k[1], 0, 0, 0, 0, k[2], 0, -(lo[0] + hi[0]) / 2 * k[0], -lo[1] * k[1], -(lo[2] + hi[2]) / 2 * k[2], 1]); if (real.turn) transformMesh(m, [cs, 0, -sn, 0, 0, 1, 0, 0, sn, 0, cs, 0, 0, 0, 0, 1]); }; place(mesh);
  // Things made of many loose pieces have a light version of their own, from tools/objects/far.sh
  const own = fileURLToPath(new URL(`far/${name}.glb`, S)), light = new Set(); let far = null; if (existsSync(own)) { const were = new Set(doc.getRoot().listNodes()), scenes = doc.getRoot().listScenes(); mergeDocuments(doc, await io.read(own)); const q = doc.getRoot().listNodes().find(n => !were.has(n) && n.getMesh()); far = q.getMesh(); transformMesh(far, q.getWorldMatrix()); place(far); for (const p of far.listPrimitives()) light.add(p.getMaterial()); for (const n of doc.getRoot().listNodes()) if (!were.has(n)) n.dispose(); for (const z of doc.getRoot().listScenes()) if (!scenes.includes(z)) z.dispose(); }
  const made = far; if (!far) { far = mesh.clone(); for (const p of far.listPrimitives()) { far.removePrimitive(p); const q = p.clone(); for (const s of q.listSemantics()) q.setAttribute(s, q.getAttribute(s).clone()); q.setIndices(q.getIndices().clone()); far.addPrimitive(q); } }
  // Collapses edges; if the model is made of many small pieces that will not collapse far enough, it is allowed across picture seams, and as a last resort redrawn roughly
  const cut = (m, want) => { for (const p of m.listPrimitives()) { const ix = Uint32Array.from(p.getIndices().getArray()), pos = Float32Array.from(p.getAttribute('POSITION').getArray()), goal = Math.max(3, Math.floor(ix.length * want / was / 3) * 3), err = want === FAR ? .3 : .015;
    let [r] = MeshoptSimplifier.simplify(ix, pos, 3, goal, err, ['Prune']); if (r.length > goal * 1.3) [r] = MeshoptSimplifier.simplify(ix, pos, 3, goal, err, ['Prune', 'Permissive']); if (want === FAR && r.length > goal * 2) [r] = MeshoptSimplifier.simplifySloppy(ix, pos, 3, null, goal, 1);
    p.getIndices().setArray(r.slice()); compactPrimitive(p); } }; cut(mesh, real.near); if (!made) cut(far, FAR);
  mesh.setName('near'); far.setName('far'); node.setName('near'); doc.getRoot().listScenes()[0].addChild(doc.createNode('far').setMesh(far));
  const basis = doc.createExtension(KHRTextureBasisu), done = new Set(), put = async (t, side, c) => { if (t && !done.has(t)) { done.add(t); await shrink(t, side, c, basis); } };
  for (const m of doc.getRoot().listMaterials()) { const l = light.has(m); m.setEmissiveTexture(null).setDoubleSided(!!real.thin && !l); await put(m.getBaseColorTexture(), l ? 512 : real.big ? 2048 : 1024, 'colour'); await put(m.getNormalTexture(), l ? 256 : real.big ? 1024 : 512, 'normal'); await put(m.getMetallicRoughnessTexture(), 512, 'data'); m.setOcclusionTexture(null); }
  await doc.transform(prune(), reorder({ encoder: MeshoptEncoder }), quantize({ quantizePosition: 14, quantizeTexcoord: 12 }), unpartition()); doc.createExtension(KHRMeshQuantization).setRequired(true); doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
  const out = fileURLToPath(new URL(`${name}.glb`, O)); writeFileSync(out, await io.writeBinary(doc)); const n = m => m.listPrimitives().reduce((a, p) => a + triangles(p), 0);
  console.log(`${name}: ${was} triangles in, ${n(mesh)} close up, ${n(far)} far off, ${(statSync(out).size / 1024).toFixed(0)} KB, ${[0, 1, 2].map(i => ((hi[i] - lo[i]) * k[i] * 100).toFixed(0)).join(' x ')} cm`);
}
for (const o of [FIRST, LATER]) writeFileSync(new URL('list.json', o), JSON.stringify(readdirSync(o).filter(f => f.endsWith('.glb')).map(f => f.slice(0, -4))));
