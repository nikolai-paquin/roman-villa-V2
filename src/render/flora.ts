import { ease } from './ease.ts';
import * as THREE from 'three/webgpu';
import { PhysicalLightingModel } from 'three/webgpu';
import { attribute, batchColor, float, mix, normalMap, normalView, normalViewGeometry, positionLocal, positionView, positionViewDirection, smoothstep, specularColor, specularColorBlended, specularF90, texture, time, uv, vec2, vec3, vec4 } from 'three/tsl';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import type { World } from '../engine/schema.ts';
import { planting, type Plant } from '../../worlds/roman-villa/planting.ts';
import type { Hero } from './hero.ts';
import { SHADE } from './house.ts';
import { single, stack } from './land/pictures.ts';
import { home } from '../home.ts';

/** Leaves are drawn on a layer of their own: the first pass that looks for corners and creases leaves them out. */
export const LEAVES = 3;
type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
interface Piece { n: number; t: number; lo: number[]; span: number; v: [number, number]; i: [number, number] }
interface PlantsFile { kinds: Record<string, Record<string, Piece>[][]>; bunches: [number, number, number, number, number][][] }
/** How far each of the four levels of detail reaches (metres): one gives way to the next over the last fifth of that way, leaf by leaf, and a plant is gone at the end of the last. */
type Reach = [number, number, number, number];
const REACH: Record<string, Reach> = { tree: [13, 34, 85, 1e4], hedge: [5.5, 17, 48, 1e4], bush: [5, 14, 36, 130], vine: [7, 19, 48, 1e4], herb: [3.4, 8.5, 22, 62], wild: [4, 9, 22, 50] };
/** On a computer with a strong graphics chip every change of shape lies so far off that it is a matter of a few dots. */
const RICH: Record<string, Reach> = { tree: [34, 72, 150, 1e4], hedge: [32, 64, 120, 1e4], bush: [40, 70, 110, 300], vine: [24, 52, 100, 1e4], herb: [40, 62, 90, 190], wild: [38, 58, 84, 170] };
const CLASS: Record<string, keyof typeof REACH> = { olive: 'tree', pine: 'tree', pomegranate: 'tree', pear: 'tree', quince: 'tree', fig: 'tree', bay: 'tree', cypress: 'tree', box: 'hedge', laurelhedge: 'hedge', topiary: 'tree', ivy: 'bush', rose: 'bush', rosemary: 'bush', myrtle: 'bush', sage: 'herb', pottedmyrtle: 'bush', acanthus: 'bush', vine: 'vine', cardoon: 'bush', cabbage: 'herb', lettuce: 'herb', chard: 'herb', leek: 'herb', onion: 'herb', parsley: 'herb', mint: 'herb', thistle: 'wild', fennel: 'wild', cyclamen: 'wild', crocus: 'wild' };

/** Kinds that stand as trees of their own, each a little different from its neighbour. */
const TREES = new Set(['olive', 'pine', 'pomegranate', 'pear', 'quince', 'fig', 'bay', 'cypress']);

/** Sun on a leaf: what the upper side gives back, and the light that comes through it when the sun stands behind. */
export class LeafLight extends (PhysicalLightingModel as N) { private readonly leaf: N; private readonly much: number; constructor(leaf: N, much = 1) { super(); this.leaf = leaf; this.much = much; }
  direct(d: N, b: N) { super.direct(d, b); const l = d.lightDirection, back = l.dot(normalView).negate().clamp(0, 1).mul(.42), straight = (positionViewDirection as N).dot(l.negate()).clamp(0, 1).pow(5).mul(.75); d.reflectedLight.directDiffuse.addAssign(d.lightColor.mul(this.leaf).mul(vec3(1.25, 1.4, .5)).mul(back.add(straight)).mul(this.much / Math.PI)); } }
export class LeafMaterial extends (THREE.MeshStandardNodeMaterial as N) { through: N = null; much = 1; setupLightingModel() { return new LeafLight(this.through, this.much); }
  /** Leaves are matt: without this, low sun lays a grey veil over every side it grazes. */ setupSpecular() { super.setupSpecular(); (specularColor as N).assign(vec3(.022)); (specularColorBlended as N).assign(vec3(.022)); (specularF90 as N).assign(.14); } }

/** The air over the estate: a slow swell that passes across the land, with leaves trembling in it. Gives a shift in metres for something that bends by one. */
export const breeze = (p: N, own: N) => { const t = time as N, g = p.x.mul(.09).add(p.z.mul(.13)).sub(t.mul(.55)), swell = g.sin().mul(.5).add(g.mul(2.3).add(1).sin().mul(.3)).add(.75), k = t.mul(2.1).add(own.mul(6.28)).add(p.x.mul(.8)).add(p.z.mul(.6)); return vec3(swell.mul(.05).add(k.sin().mul(.018)), k.mul(.8).cos().mul(.008), swell.mul(.035).add(k.mul(1.27).cos().mul(.018))).mul(swell.mul(.6).add(.5)); };

interface Set0 { mesh: THREE.BatchedMesh; shade: THREE.BatchedMesh | null; geo: Map<string, number>; dark: Map<string, number>; paint: Float32Array }
interface Stand { p: Plant; reach: Reach; levels: Record<string, Piece>[]; ids: Record<string, [number, number, number]>; /** The level it is drawn at, -1 for none, and how much of that; the next level that comes in beside it, and how much of it. */ now: number; much: number; next: number; more: number; /** The level its shadow is thrown by. */ cast: number }

export class Flora {
  readonly group = new THREE.Group(); private readonly sets = new Map<string, Set0>(); private readonly stands: Stand[] = []; private turn = 0; private settled = false; /** Smaller numbers show less detail. */ detail = 1;
  private readonly near!: THREE.InstancedMesh; private readonly far!: THREE.InstancedMesh; private readonly bunches: { at: THREE.Vector3; m: THREE.Matrix4; rank: number }[] = []; private bunchAt = new THREE.Vector3(1e9, 0, 0); private left = 1;
  readonly atlas = new Map<string, THREE.Texture>(); /** Tells whether the house hides a spot from the eye. */ behind: ((eye: THREE.Vector3, x: number, y: number, z: number, last: number[]) => boolean) | null = null; around: ((eye: THREE.Vector3, r: number, into: { at: THREE.Vector3; last: number[] }[]) => void) | null = null;
  /** Here, and the places a few steps off: a tree is left out only while the house hides it from all of them, so that it is already there when one comes round the corner. */ private readonly eyes = Array.from({ length: 13 }, () => ({ at: new THREE.Vector3(1e9, 0, 0), last: [-1] }));

  static async load(hero: Hero, world: World, base = home + '/land/') {
    Flora.count = [0, Flora.many(world)]; const [file, bin, trees, garden, low, barkC, barkN] = await Promise.all([fetch(base + 'plants.json').then(r => r.json()) as Promise<PlantsFile>, fetch(base + 'plants.bin').then(r => r.arrayBuffer()), ...['trees', 'garden', 'low'].map(n => single(hero.loader, `${base}${n}.ktx2`)), stack(hero.loader, [0, 1, 2, 3].map(i => `${base}bark${i}_c.ktx2`), 4), stack(hero.loader, [0, 1, 2, 3].map(i => `${base}bark${i}_n.ktx2`), 4), MeshoptDecoder.ready] as const) as unknown as [PlantsFile, ArrayBuffer, THREE.Texture, THREE.Texture, THREE.Texture, THREE.CompressedArrayTexture, THREE.CompressedArrayTexture];
    const f = new Flora(hero, world, file, new Uint8Array(bin), { trees, garden, low }, barkC, barkN); await f.plant(world); return f;
  }
  /** How many plants stand already, and how many there will be. */ static count: [number, number] = [0, 0]; private static all = 0; static many(world: World) { return Flora.all ||= planting(world).length; }
  private constructor(hero: Hero, world: World, file: PlantsFile, bin: Uint8Array, atlas: Record<string, THREE.Texture>, barkC: THREE.Texture, barkN: THREE.Texture) {
    this.file = file; this.bin = bin; this.hero = hero; this.barks = [barkC, barkN]; for (const [k, t] of Object.entries(atlas)) this.atlas.set(k, t);
    const plants = this.plants = planting(world).map(p => this.own(p, file)), used = new Set(plants.map(p => `${p.k}/${p.v % file.kinds[p.k].length}`)), sheets = ['trees', 'garden', 'low', 'bark'], look: Record<string, THREE.Material> = { ...Object.fromEntries(Object.entries(atlas).map(([k, t]) => [k, this.leaf(hero, t)])), bark: this.bark(hero, barkC, barkN) }, dark: Record<string, THREE.Material> = { ...Object.fromEntries(Object.entries(atlas).map(([k, t]) => [k, this.leafShade(t)])), bark: new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }) };
    for (const s of sheets) { // one drawing for all plants that share a picture
      let v = 0, i = 0, sv = 0, si = 0, n = 0; const wanted: [string, Piece, number][] = []; for (const key of used) { const [k, q] = key.split('/'); file.kinds[k][+q].slice(0, 4).forEach((L, l) => { const p = L[s]; if (!p) return; wanted.push([`${key}/${l}`, p, l]); v += p.n; i += p.t; if (l) { sv += p.n; si += p.t; } }); } for (const p of plants) if (file.kinds[p.k][p.v % file.kinds[p.k].length].some(L => L[s])) n++;
      const mesh = new THREE.BatchedMesh(n * 2, v, i, look[s]), shade = new THREE.BatchedMesh(n, sv, si, dark[s]), geo = new Map<string, number>(), dk = new Map<string, number>(); for (const [key, p, l] of wanted) { const g = this.unpack(p, bin); g.computeBoundingBox(); { const b = g.boundingBox!, k = key.slice(0, key.lastIndexOf('/')), [h, r] = this.size.get(k) ?? [0, 0]; this.size.set(k, [Math.max(h, b.max.y), Math.max(r, b.max.x, -b.min.x, b.max.z, -b.min.z)]); } geo.set(key, mesh.addGeometry(g)); if (l) dk.set(key, shade.addGeometry(g)); g.dispose(); }
      const order = (list: { start: number; z: number }[]) => { list.sort((a, b) => a.start - b.start || a.z - b.z); }; for (const m of [mesh, shade]) { m.frustumCulled = false; m.sortObjects = true; m.setCustomSort(order as never); m.matrixAutoUpdate = false; this.group.add(m); }
      mesh.name = 'flora ' + s; mesh.layers.set(LEAVES); mesh.receiveShadow = true; mesh.castShadow = false; shade.name = 'flora shade ' + s; shade.layers.set(SHADE); shade.castShadow = true; this.sets.set(s, { mesh, shade, geo, dark: dk, paint: new Float32Array(0) });
    }
  }
  private plants: Plant[] = [];
  /** Every plant takes its place, a few hundred at a time so that the page can show how far it is. */
  private async plant(world: World) {
    const { file, bin, hero } = this, sheets = [...this.sets.keys()], m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), at = new THREE.Vector3(), k = new THREE.Vector3(), tint = new THREE.Vector4(); let since = performance.now();
    for (const p of this.plants as (Plant & { lean?: [number, number] })[]) { if (performance.now() - since > 24) { Flora.count = [this.stands.length, this.plants.length]; await new Promise(r => setTimeout(r)); since = performance.now(); }
       const v = p.v % file.kinds[p.k].length, levels = file.kinds[p.k][v].slice(0, 4), stand: Stand = { p: { ...p, v }, reach: (ease.rich ? RICH : REACH)[CLASS[p.k]], levels, ids: {}, now: -2, much: 0, next: -1, more: 0, cast: -2 }; m.compose(at.set(...p.at), q.setFromEuler(e.set(p.lean?.[0] ?? 0, p.turn, p.lean?.[1] ?? 0)), k.set(...p.s));
      for (const s of sheets) { const l = levels.findIndex(L => L[s]); if (l < 0) continue; const S = this.sets.get(s)!, key = `${p.k}/${v}/`, g = S.geo.get(key + l)!, dl = levels.findIndex((L, i) => i > 0 && L[s]), a = S.mesh.addInstance(g), b = S.mesh.addInstance(g), d = dl > 0 ? S.shade!.addInstance(S.dark.get(key + dl)!) : -1; for (const id of [a, b]) { S.mesh.setMatrixAt(id, m); S.mesh.setColorAt(id, tint.set(...p.tint, 1) as never); S.mesh.setVisibleAt(id, false); } if (d >= 0) { S.shade!.setMatrixAt(d, m); S.shade!.setVisibleAt(d, false); } stand.ids[s] = [a, b, d]; }
      this.stands.push(stand); }
    Flora.count = [this.stands.length, this.stands.length]; this.plants = [];
    for (const S of this.sets.values()) S.paint = (S.mesh as N)._colorsTexture.image.data;
    { // grapes: every bunch has a place and a rank in the picking
      const spots = world.spots.filter(s => /^vine-\d/.test(s.id)).map(s => s.at), vines = this.stands.filter(s => s.p.k === 'vine').map(s => ({ s, d: Math.min(...spots.map(a => Math.hypot(a[0] - s.p.at[0], (a[2] - s.p.at[2]) * 2.2)), 1e9) })).sort((a, b) => a.d - b.d); vines.forEach(({ s }, r) => file.bunches[s.p.v].forEach(([x, y, z, g, a], i) => { const w = new THREE.Vector3(s.p.at[0] + x * s.p.s[0], s.p.at[1] + y * s.p.s[1], s.p.at[2] + z * s.p.s[2]); this.bunches.push({ at: w, m: new THREE.Matrix4().compose(w, new THREE.Quaternion().setFromEuler(new THREE.Euler(0, a, 0)), new THREE.Vector3(g, g, g)), rank: (r + (i * .618 % 1) * 2.5) / vines.length }); }));
      const L = file.kinds.bunch[0], mat = this.grape(hero); (this as N).near = new THREE.InstancedMesh(this.unpack(L[0].grapes, bin), mat, 240); (this as N).far = new THREE.InstancedMesh(this.unpack(L[1].grapes, bin), mat, ease.rich ? 4000 : 1500); for (const g of [this.near, this.far]) { g.count = 0; g.frustumCulled = false; g.layers.set(LEAVES); g.receiveShadow = true; g.name = 'flora grapes'; this.group.add(g); } }
  }
  /** No two trees alike: which of the grown shapes a tree has, how it leans, how broad and how green it is, all from the place it stands on. */
  private own(p: Plant, file: PlantsFile): Plant & { lean?: [number, number] } { if (!TREES.has(p.k)) return p; const h = (n: number) => { const v = Math.sin(p.at[0] * 12.9898 + p.at[2] * 78.233 + n * 37.719) * 43758.5453; return v - Math.floor(v); }, tilt = p.k === 'cypress' ? .025 : p.k === 'olive' ? .09 : .05, w = 1 + (h(3) - .5) * .16, [a, b, c] = p.tint, warm = (h(4) - .5) * .14, q = 1 + (h(5) - .5) * .16; return { ...p, v: Math.floor(h(0) * file.kinds[p.k].length), lean: [(h(1) - .5) * 2 * tilt, (h(2) - .5) * 2 * tilt], s: [p.s[0] * w, p.s[1], p.s[2] * w], tint: [a * q * (1 + warm), b * q, c * q * (1 - warm)] }; }
  /** What the country outside needs of a tree: its simplest shape, with materials that take one tree per copy. */
  distant(k: string, v = 0, l = 4): { g: THREE.BufferGeometry; m: THREE.Material }[] { return Object.entries(this.file.kinds[k][v][l]).map(([s, p]) => ({ g: this.unpack(p, this.bin), m: this.plainLook[s] ??= s === 'bark' ? this.bark(this.hero, ...this.barks, true) : this.leaf(this.hero, this.atlas.get(s)!, true) })); }
  private readonly plainLook: Record<string, THREE.Material> = {}; private readonly file: PlantsFile; private readonly bin: Uint8Array; private readonly hero: Hero; private readonly barks: [THREE.Texture, THREE.Texture];
  private unpack(p: Piece, bin: Uint8Array) {
    const S = 20, v = new Uint8Array(p.n * S), i = new Uint8Array(p.t * 4); MeshoptDecoder.decodeVertexBuffer(v, p.n, S, bin.subarray(p.v[0], p.v[0] + p.v[1])); MeshoptDecoder.decodeIndexBuffer(i, p.t, 4, bin.subarray(p.i[0], p.i[0] + p.i[1])); const d = new DataView(v.buffer), pos = new Float32Array(p.n * 3), nor = new Float32Array(p.n * 3), uv0 = new Int16Array(p.n * 2), more = new Uint8Array(p.n * 4);
    for (let k = 0; k < p.n; k++) { const h = k * S; for (let a = 0; a < 3; a++) { pos[k * 3 + a] = p.lo[a] + d.getUint16(h + a * 2, true) / 65535 * p.span; nor[k * 3 + a] = d.getInt8(h + 6 + a) / 127; } uv0[k * 2] = d.getInt16(h + 10, true); uv0[k * 2 + 1] = d.getInt16(h + 12, true); more.set(v.subarray(h + 14, h + 18), k * 4); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv0, 2, true)); g.setAttribute('more', new THREE.BufferAttribute(more, 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(i.buffer), 1)); return g;
  }
  /** Bends with the air, and hides leaves whose turn to appear has not come. */
  private sway(fades = true): N { const more = (attribute as N)('more', 'vec4'), p = positionLocal as N, moved = p.add(breeze(p, more.w).mul(more.y)); const a = (batchColor as N).a; return fades ? a.greaterThan(more.w).or(a.greaterThan(.999)).select(moved, vec3(p.x, -400, p.z)) : moved; }
  /** Small copies of a leaf picture average out to nothing, so thin leaves would vanish with distance: this gives the cover back. */
  static cover(pic: N, size: number | THREE.Vector2 = 2048, k = .08) { const u = (uv() as N).mul(size), d = u.dFdx().length().max(u.dFdy().length()).max(1).log2().clamp(0, 6); return pic.a.mul(d.mul(k).add(1)); }
  /** A picture seen from its edge is a streak: it goes before that, except where it is part of something solid (which never sways). */
  private static edgeOn(still: N): N { const p = positionView as N, face = p.dFdx().cross(p.dFdy()).normalize().dot(positionViewDirection).abs(); return smoothstep(.1, .46, face).max(still.lessThan(.006).select(float(1), float(0))); }
  private leaf(hero: Hero, atlas: THREE.Texture, plain = false) {
    const m = new LeafMaterial() as N, pic = (texture(atlas, uv()) as N).bias(-.7) /* crisp leaves: the soft edge comes from the samples */, more = (attribute as N)('more', 'vec4'), hue = more.z, lit = more.x; m.side = THREE.DoubleSide; const paint = pic.rgb.mul(mix(vec3(.78, .83, .74), vec3(1.08, 1.02, .92), hue)).mul(lit.mul(.38).add(.62)).mul(smoothstep(0, .22, lit).mul(.6).add(.4)); m.colorNode = vec4(paint, 1); m.through = paint; const { width, height } = atlas.image as { width: number; height: number }, whole = Flora.cover(pic, new THREE.Vector2(width, height)).mul(Flora.edgeOn(more.y)); m.opacityNode = plain ? whole : whole.div((batchColor as N).a.max(.01)); m.alphaTest = .42; m.alphaToCoverage = true; m.roughnessNode = float(.74); m.metalness = 0; m.normalNode = normalViewGeometry; m.aoNode = lit.mul(.6).add(.4); if (!plain) m.positionNode = this.sway(); hero.open(m); m.lightMapNode = m.lightMapNode.mul(1.9) /* the sky shines on a leaf from both sides, and leaves pass it on to each other */; m.setupEnvironment = () => null; return m as THREE.Material;
  }
  private leafShade(atlas: THREE.Texture) { const m = new THREE.MeshBasicNodeMaterial({ side: THREE.DoubleSide }), pic = texture(atlas, uv()) as N; m.maskNode = pic.a.greaterThan(.36); m.positionNode = this.sway(false); return m; }
  private bark(hero: Hero, C: THREE.Texture, R: THREE.Texture, plain = false) {
    const m = new THREE.MeshStandardNodeMaterial(), more = (attribute as N)('more', 'vec4'), at = (uv() as N).mul(vec2(8, 64)), layer = more.z.mul(255 / 256 * 8).floor(), raw = (texture(R, at) as N).depth(layer), xy = raw.xy.mul(2).sub(1); m.colorNode = vec4((texture(C, at) as N).depth(layer).rgb.mul(more.x.mul(.4).add(.6)), 1); m.normalNode = (normalMap as N)(vec3(raw.xy, xy.dot(xy).oneMinus().max(.02).sqrt().mul(.5).add(.5)), vec2(1.3)); m.roughnessNode = raw.z.clamp(.5, 1); m.aoNode = more.x; if (!plain) m.positionNode = this.sway(); hero.open(m, .2); (m as N).setupEnvironment = () => null; return m;
  }
  /** Dark blue grapes with their pale bloom, glowing red where the sun comes through. */
  private grape(hero: Hero) { const m = new LeafMaterial() as N, more = (attribute as N)('more', 'vec4'), up = (normalViewGeometry as N).y, bloom = smoothstep(.2, .9, more.x).mul(.35).mul(up.mul(.3).add(.7)), skin = mix(vec3(.055, .02, .062), vec3(.1, .03, .05), more.z), paint = mix(skin, vec3(.2, .22, .34), bloom); m.colorNode = paint.mul(more.x.mul(.7).add(.3)); m.through = vec3(.16, .02, .05).mul(more.x); m.much = 1.4; m.roughnessNode = mix(float(.3), float(.62), bloom.mul(2.4)); m.aoNode = more.x; hero.movable(m, .5); return m as THREE.Material; }

  /** The bunches still hanging, as a share of the whole vineyard. */
  cut(x: number, y: number, z: number) { let near = .55, got: { at: THREE.Vector3; rank: number } | null = null; for (const q of this.bunches) { if (q.rank < 1 - this.left) continue; const d = Math.hypot(q.at.x - x, (q.at.y - y) * .7, q.at.z - z); if (d < near) { near = d; got = q; } } if (got) { got.rank = -1; this.bunchAt.x = 1e9; } }
  set hanging(v: number) { if (Math.abs(v - this.left) > .0004) { this.left = v; this.bunchAt.x = 1e9; } }
  private readonly size = new Map<string, [number, number]>();
  /** Is this spot out of sight, from here and from wherever one may be in a moment? */
  unseen(x: number, y: number, z: number): boolean { for (const e of this.eyes) if (!this.behind!(e.at, x, y, z, e.last)) return false; return true; }
  /** Does the house stand before the crown, its middle and both its sides? */
  private hidden(s: Stand, eye: THREE.Vector3, d: number): boolean { if (!this.behind) return false; const [x, y, z] = s.p.at, [h, r] = this.size.get(`${s.p.k}/${s.p.v}`)!, k = r * s.p.s[0] / d, sx = (z - eye.z) * k, sz = (eye.x - x) * k, top = y + h * s.p.s[1] + .6; return this.unseen(x, top, z) && this.unseen(x + sx, top, z + sz) && this.unseen(x - sx, top, z - sz); }
  private show(s: Stand, slot: 0 | 1, l: number, a: number) { for (const k in s.ids) { const S = this.sets.get(k)!, id = s.ids[k][slot], here = l >= 0 && a > 0 && !!s.levels[l][k]; S.mesh.setVisibleAt(id, here); if (here) S.mesh.setGeometryIdAt(id, S.geo.get(`${s.p.k}/${s.p.v}/${l}`)!); S.paint[id * 4 + 3] = a; (S.mesh as N)._colorsTexture.needsUpdate = true; } }
  private paint(s: Stand, slot: 0 | 1, a: number) { for (const k in s.ids) { const S = this.sets.get(k)!; S.paint[s.ids[k][slot] * 4 + 3] = a; (S.mesh as N)._colorsTexture.needsUpdate = true; } }
  private shadow(s: Stand) { const small = s.reach[3] < 1e3, n = s.now, l = n < 0 || small && n > 1 ? -1 : TREES.has(s.p.k) ? Math.max(2, n) /* the more shapes there are, the fewer steps of each may cast */ : Math.min(3, Math.max(1, n)); if (l === s.cast) return; s.cast = l; for (const k in s.ids) { const S = this.sets.get(k)!, id = s.ids[k][2]; if (id < 0) continue; const here = l > 0 && !!s.levels[l][k]; S.shade!.setVisibleAt(id, here); if (here) S.shade!.setGeometryIdAt(id, S.dark.get(`${s.p.k}/${s.p.v}/${l}`)!); } }
  /** Picks for each plant how finely it is drawn. What is seen follows from the distance alone, never from the time: over the last fifth of a level's reach the leaves of the next one come in, one by one, and then its own go. Whoever stands still sees nothing change, and whoever walks sees it spread over many steps. */
  update(_dt: number, eye: THREE.Vector3) {
    if (this.around && this.eyes[0].at.distanceToSquared(eye) > .01) this.around(eye, 2.8, this.eyes);
    const share = this.settled ? ease.phone ? 14 : 8 : 1, D = this.detail; this.turn = (this.turn + 1) % share;
    for (let i = this.turn; i < this.stands.length; i += share) {
      const s = this.stands[i], a = s.p.at, r = s.reach, d = Math.hypot(a[0] - eye.x, a[1] - eye.y, a[2] - eye.z); let l = -1, next = -1, much = 1, more = 0;
      if (!(d > 24 && this.hidden(s, eye, d))) for (let q = 0; q < 4; q++) { const end = r[q] * D * (ease.phone && q !== 1 ? .62 : 1); if (d >= end) continue; l = q; const t = Math.round(Math.max(0, d / end - .8) * 5 * 40) / 40; if (t > 0) { if (q < 3) { next = q + 1; more = Math.min(1, t * 2); much = Math.min(1, 2 - t * 2); } else much = 1 - t; } break; }
      if (l !== s.now) { s.now = l; s.much = much; this.show(s, 0, l, much); this.shadow(s); } else if (much !== s.much) { if (!s.much !== !much) this.show(s, 0, l, much); else this.paint(s, 0, much); s.much = much; }
      if (next !== s.next) { s.next = next; s.more = more; this.show(s, 1, next, more); } else if (more !== s.more) { s.more = more; this.paint(s, 1, more); }
    } this.settled = true;
    if (this.bunchAt.distanceToSquared(eye) > 1.2) { this.bunchAt.copy(eye); let a = 0, b = 0; const R = (ease.rich ? 60 : 34) * this.detail, close = ease.rich ? 36 : 9; for (const q of this.bunches) { if (q.rank < 1 - this.left) continue; const d = q.at.distanceToSquared(eye); if (d > R * R) continue; if (d < close && a < 240) this.near.setMatrixAt(a++, q.m); else if (b < this.far.instanceMatrix.count) this.far.setMatrixAt(b++, q.m); } this.near.count = a; this.far.count = b; this.near.visible = a > 0; this.far.visible = b > 0; this.near.instanceMatrix.needsUpdate = this.far.instanceMatrix.needsUpdate = true; }
  }
  /** Choose everything afresh at once, after a jump to another place. */
  jump() { this.settled = false; }
}
