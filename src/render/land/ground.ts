import { ease } from '../ease.ts';
import * as THREE from 'three/webgpu';
import { Fn, If, cameraPosition, float, hash, instanceIndex, int, mix, normalWorldGeometry, positionGeometry, positionWorld, smoothstep, texture, transformNormalToView, uniform, uniformArray, varying, vec2, vec3, vec4 } from 'three/tsl';
import type { World } from '../../engine/schema.ts';
import { buildTerrain } from '../../engine/terrain.ts';
import { fbm } from '../../../worlds/roman-villa/ground.ts';
import { POND } from '../../../worlds/roman-villa/estate.ts';
import type { Hero } from '../hero.ts';
import { LEAVES, LeafMaterial, breeze } from '../flora.ts';
import { MAP } from './map.ts';
import { stack } from './pictures.ts';
import { home } from '../../home.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
/** How many metres one picture of each surface covers. */
const TILE = [2.6, 2.4, 2.8, 2, 1.7, 1.6, 2.3, 2.2];
const SURFACES = 8;

/** What lies where on the estate: the baked map of surfaces, grass and open sky, and the height of the land. */
export class GroundMap {
  readonly a: THREE.DataTexture; readonly b: THREE.DataTexture; readonly field: THREE.DataTexture; readonly tall: THREE.DataTexture; readonly noise: THREE.DataTexture;
  static async load(world: World, base = home + '/land/') { const bin: ArrayBuffer = await fetch(base + 'ground.bin').then(r => r.arrayBuffer()); return new GroundMap(world, new Uint8Array(bin)); }
  private constructor(world: World, bin: Uint8Array) {
    const { nx, nz, x, z, cell } = MAP, n = nx * nz * 4, pic = (d: Uint8Array | Uint16Array, w: number, h: number, format: THREE.PixelFormat, type: THREE.TextureDataType, wrap: THREE.Wrapping = THREE.ClampToEdgeWrapping) => { const t = new THREE.DataTexture(d as Uint8Array<ArrayBuffer>, w, h, format, type); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = wrap; t.needsUpdate = true; return t; };
    this.a = pic(bin.slice(0, n), nx, nz, THREE.RGBAFormat, THREE.UnsignedByteType); this.b = pic(bin.slice(n, 2 * n), nx, nz, THREE.RGBAFormat, THREE.UnsignedByteType); this.field = pic(bin.slice(2 * n, 3 * n), nx, nz, THREE.RGBAFormat, THREE.UnsignedByteType);
const F = this.field.image.data as Uint8Array, h = new Uint16Array(nx * nz * 2); // height of the land and open sky in one picture; the place that leaves free in the other takes the clumps of the grass
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i, X = x + (i + .5) * cell, Z = z + (j + .5) * cell; const lawn = F[k * 4 + 1] > 0 && world.terrain.holes.some(q => X > q[0] && X < q[0] + q[2] && Z > q[1] && Z < q[1] + q[3]); h[k * 2] = THREE.DataUtils.toHalfFloat(lawn ? 0 : world.terrain.height(X, Z)); h[k * 2 + 1] = THREE.DataUtils.toHalfFloat(F[k * 4] / 255); F[k * 4] = Math.min(255, Math.max(0, (fbm(X * .31 + 5, Z * .31) - .22) * 1.8 * 255)); } this.tall = pic(h, nx, nz, THREE.RGFormat, THREE.HalfFloatType);
    // soft cloudy noise that repeats without a seam: four kinds in one picture
    const S = 128, d = new Uint8Array(S * S * 4), r = (i: number, j: number, k: number, m: number) => { const s = Math.sin(((i % m + m) % m) * 127.1 + ((j % m + m) % m) * 311.7 + k * 74.7) * 43758.5453; return s - Math.floor(s); }; for (let c = 0; c < 4; c++) for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) { let v = 0, a = .5; for (let m = 8 << (c >> 1); m <= 64; m *= 2, a *= .52) { const u = i / S * m, w = j / S * m, p = Math.floor(u), q = Math.floor(w), e = u - p, f = w - q, g = e * e * (3 - 2 * e), o = f * f * (3 - 2 * f); v += a * ((r(p, q, c * 9 + m, m) * (1 - g) + r(p + 1, q, c * 9 + m, m) * g) * (1 - o) + (r(p, q + 1, c * 9 + m, m) * (1 - g) + r(p + 1, q + 1, c * 9 + m, m) * g) * o); } d[(j * S + i) * 4 + c] = Math.min(255, Math.max(0, (v - .2) / .56 * 255)); }
    this.noise = pic(d, S, S, THREE.RGBAFormat, THREE.UnsignedByteType, THREE.RepeatWrapping); this.noise.generateMipmaps = true; this.noise.minFilter = THREE.LinearMipmapLinearFilter; this.noise.needsUpdate = true;
  }
  at(xz: N): N { return xz.sub(vec2(MAP.x, MAP.z)).div(vec2(MAP.nx * MAP.cell, MAP.nz * MAP.cell)); }
  cloud(xz: N, metres: number): N { return texture(this.noise, xz.div(metres)); }
  height(xz: N): N { return (texture(this.tall, this.at(xz)) as N).level(0).r; }
  /** How much of the open sky reaches a point on or above the land: little under trees, along walls and between vines, all of it higher up. */
  sky(p: N): N { const xz = p.xz, q = this.at(xz), e = q.sub(.5).abs(), on = e.x.lessThan(.499).and(e.y.lessThan(.499)), house = xz.x.greaterThan(30.02).and(xz.x.lessThan(110.4)).and(xz.y.greaterThan(33.52)).and(xz.y.lessThan(78.48)) /* the outer faces of its walls: any wider, and a bright strip with a straight edge runs along them */; const t = (texture(this.tall, q) as N).level(0), open = t.g, up = p.y.sub(t.r); return on.and(house.not()).select(mix(open, float(1), smoothstep(.5, 4.6, up)).max(.06), float(1)); }
}

/** The field by the road as the plough left it: from x to x, from z to z. The furrows lie two feet apart and bend a little, as an ox team turns. */
const TILTH = [-5.6, 26.2, 32.9, 51] as const;
/** Ridges and clods of the ploughed field, and small heaps of dung waiting to be spread before the sowing. It wears the ground's own material. */
function tilth(world: World, fine: boolean) {
  const [x0, x1, z0, z1] = TILTH, nx = fine ? 128 : 48, nz = fine ? 188 : 94, pos = new Float32Array(nx * nz * 3), idx: number[] = [], wild = (i: number, j: number) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = x0 + (x1 - x0) * i / (nx - 1), z = z0 + (z1 - z0) * j / (nz - 1), n = fbm(x * .45 + 3, z * .45), edge = Math.min(x - x0, x1 - x, z - z0, z1 - z) + (n - .5) * 1.6, k = Math.min(1, Math.max(0, edge / 1.1)), turn = z + .55 * Math.sin((x + 6) * .098) + .16 * (n - .5), ridge = (Math.sin(turn / .59 * Math.PI * 2) * .5 + .5) ** .8, clod = fbm(x * 2.9, z * 4.3 + 9) - .45 + (wild(i, j) - .5) * .3; let heap = 0; for (let a = 0; a < 5; a++) for (let b = 0; b < 3; b++) { const d = Math.hypot(x - (x0 + 4 + a * 6.1 + wild(a, b)), z - (z0 + 3.4 + b * 5.7 + wild(b, a))) / (.5 + .16 * wild(a + 3, b)); heap = Math.max(heap, Math.exp(-d * d * 1.3) * .34); }
    pos.set([x, world.terrain.height(x, z) + k * (ridge * .15 + clod * .11 + heap) - .045, z], (j * nx + i) * 3); if (i < nx - 1 && j < nz - 1) { const o = j * nx + i; idx.push(o, o + nx, o + 1, o + 1, o + nx, o + nx + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere(); return g;
}

/** The ground inside the boundary: eight scanned surfaces laid over one another by the map, the higher grains of one showing through the next. */
export async function ground(hero: Hero, world: World, map: GroundMap, base = home + '/land/') {
  const names = Array.from({ length: SURFACES }, (_, i) => i), [C, R] = await Promise.all([stack(hero.loader, names.map(i => `${base}ground${i}_c.ktx2`), 8), stack(hero.loader, names.map(i => `${base}ground${i}_n.ktx2`), 4)]);
  const data = buildTerrain(world.terrain), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(data.positions as number[], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(data.normals as number[], 3)); g.setIndex(data.indices as number[]); g.computeBoundingSphere();
  const m = new THREE.MeshStandardNodeMaterial({ metalness: 0 }), p = positionWorld as N, xz = p.xz, relief = vec4(0).toVar() as N;
  const laid = Fn(() => {
    const far = p.sub(cameraPosition).length().toVar(), rough = map.cloud(xz, 9).toVar(), q = map.at(xz.add(rough.rg.sub(.5).mul(1.1))).toVar(), wa = (texture(map.a, q) as N).toVar(), wb = (texture(map.b, q) as N).toVar(), sum = vec4(0).toVar(), nor = vec3(0).toVar(), all = float(0).toVar(), lie = (texture(map.tall, map.at(xz)) as N).toVar(), strewn = smoothstep(.985, .72, lie.g).mul(smoothstep(.42, .66, rough.b)).mul(.5); // fallen leaves blown together round trees and vines
    const other = smoothstep(.46, .56, map.cloud(xz.add(rough.ba.mul(1.6)), 17).r).toVar(); // the same picture over and over would show as a pattern: patches of it lie turned a quarter, and which do depends on the place alone, so that nothing changes as one walks up to it
    names.forEach(i => { const w = [wa.x, wa.y, wa.z, wa.w, wb.x, wb.y.add(strewn), wb.z, wb.w][i], u = xz.div(TILE[i]).add(i * .37), dx = u.dFdx().toVar(), dy = u.dFdy().toVar();
      If(w.greaterThan(.012), () => { const c = vec4(0).toVar(), r = vec4(0).toVar();
        If(other.lessThan(.999), () => { c.assign((texture(C, u) as N).depth(int(i)).grad(dx, dy)); r.assign((texture(R, u) as N).depth(int(i)).grad(dx, dy)); });
        If(other.greaterThan(.001), () => { const v = vec2(u.y.negate(), u.x).mul(.87).add(.31), vx = vec2(dx.y.negate(), dx.x).mul(.87), vy = vec2(dy.y.negate(), dy.x).mul(.87), q = (texture(R, v) as N).depth(int(i)).grad(vx, vy).toVar(); c.assign(mix(c, (texture(C, v) as N).depth(int(i)).grad(vx, vy), other)); r.assign(mix(r, vec4(q.y.oneMinus(), q.x, q.z, q.w), other)); });
        const s = w.mul(c.a.mul(2.3).add(.12).pow(2)); sum.addAssign(c.mul(s)); nor.addAssign(vec3(r.xy.mul(2).sub(1), r.z).mul(s)); all.addAssign(s); }); });
    const k = all.max(1e-4), c = sum.div(k), n = nor.div(k), wide = map.cloud(xz, 61); relief.assign(vec4(n, far));
    // broad patches of lighter and darker land, and where grass stands thick its own colour far off
    const grown = (texture(map.field, map.at(xz)) as N), straw = mix(vec3(.4, .3, .135), vec3(.155, .19, .062), grown.a), tone = c.rgb.mul(mix(vec3(.74, .78, .72), vec3(1.2, 1.15, 1.08), wide.b)).mul(rough.a.mul(.3).add(.85)).toVar(); const soaked = smoothstep(1.2, .84, xz.sub(vec2(POND.x, POND.z)).mul(vec2(1, 1.25)).length().div(POND.r).add(rough.r.sub(.5).mul(.3)).add(wide.r.sub(.3).mul(.5))); relief.w.assign(soaked);
    const [fx0, fx1, fz0, fz1] = TILTH, tilled = xz.x.greaterThan(fx0).and(xz.x.lessThan(fx1)).and(xz.y.greaterThan(fz0)).and(xz.y.lessThan(fz1)), up = p.y.sub(lie.r).div(.15).clamp(-.4, 1.3), crust = tilled.select(mix(vec3(.5, .46, .42), vec3(1.22, 1.16, 1.06), smoothstep(-.35, .95, up)), vec3(1)) as N; tone.mulAssign(crust); // furrows are dark and damp, their crests already dry
    return mix(mix(tone, straw.mul(rough.b.mul(.5).add(.75)), grown.g.mul(grown.b.add(.35).min(1)).mul(smoothstep(Grass.reach[0], Grass.reach[1], far).mul(.5).add(.12))), mix(tone, vec3(.2, .165, .12).mul(rough.b.add(.5)), .55).mul(.7), soaked);
  })();
  m.colorNode = laid; m.normalNode = Fn(() => { laid; const w = (normalWorldGeometry as N).add(vec3(relief.x, 0, relief.y.negate()).mul(relief.w.oneMinus().mul(1.15).add(.1))).normalize(); return (transformNormalToView as N)(w); })(); m.roughnessNode = mix(relief.z.clamp(.74, 1), float(.24), relief.w);
  { const d = p.sub(vec3(50.08, 1.70, 91.78)); m.emissiveNode = laid.mul(vec3(1, .33, .085)).mul(hero.lampPower).mul(float(.62).div(d.dot(d))).mul(smoothstep(6.5, 2, d.length())); } /* the shepherd's lantern shines past the edge of his own floor */
  hero.open(m, .25, 1.2); (m as N).setupEnvironment = () => null;
  const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; mesh.name = 'land'; const field = new THREE.Mesh(tilth(world, ease.rich), m); field.receiveShadow = true; field.matrixAutoUpdate = false; field.name = 'ploughed field'; mesh.add(field); return { mesh, C, R };
}

/** Grass that stands round the visitor wherever the map says so. Only the squares of land in view are drawn, and the graphics card works out every tuft from its place. */
/** Gardens with a floor of their own, on whose lawns grass is drawn too. */
const LAWNS = [[66.5, 7.5, 38.5, 26], [110.1, 34, 30.1, 44], [66.5, 78.5, 38.5, 21.5]];
export class Grass {
  /** Between which distances the last of the grass thins out: there the ground itself takes on its colour. */ static get reach(): [number, number] { return ease.phone ? [6, 30] : ease.rich ? [16, 70] : [9, 46]; }
  readonly group = new THREE.Group(); private readonly rings: { mesh: THREE.Mesh; tiles: THREE.Vector4[]; size: number; each: number; r1: number; max: number; most: number }[] = []; private readonly frustum = new THREE.Frustum(); private readonly box = new THREE.Box3(); private readonly world: World;
  /** Where the grass is seen from. */ readonly eye = uniform(new THREE.Vector2());
  /** Tufts of two sorts stand among each other: those that are there from afar, and those that fill in between them. Every tuft keeps its place, its shape and its size, and has a distance of its own at which it comes up, spread over many metres: were it the same for all, one would see the grass rise in a wave in front of one's feet. */
  constructor(hero: Hero, world: World, map: GroundMap, atlas: THREE.Texture, sprites: { at: number[]; w: number; h: number }[], full: boolean) {
    this.world = world; for (const [size, n, r0, r1, cards, max] of full ? [[3, 15, 13, 36, 3, 210], [6, 17, 28, 74, 3, 230]] as const : ease.phone ? [[3, 8, 5, 12, 2, 40], [6, 8, 10, 30, 2, 60]] as const : [[3, 12, 7, 20, 2, 110], [6, 13, 16, 48, 2, 130]] as const) {
      const each = n * n, g = new THREE.InstancedBufferGeometry(), pos: number[] = [], idx: number[] = []; for (let c = 0; c < cards; c++) { const a = c / cards * Math.PI, b = pos.length / 3; for (const [x, y] of [[-.5, 0], [.5, 0], [-.5, 1], [.5, 1]]) pos.push(x, y, a); idx.push(b, b + 1, b + 2, b + 2, b + 1, b + 3); } g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.instanceCount = 0;
      const tiles = Array.from({ length: max }, () => new THREE.Vector4()), mesh = new THREE.Mesh(g, this.material(hero, map, atlas, sprites, (uniformArray as N)(tiles), size, n, r0, r1, full ? 1 : ease.phone ? 1.7 : 1.25)); mesh.frustumCulled = false; mesh.layers.set(LEAVES); mesh.receiveShadow = true; mesh.castShadow = false; mesh.name = 'grass'; mesh.matrixAutoUpdate = false; this.group.add(mesh); this.rings.push({ mesh, tiles, size, each, r1, max, most: 0 }); }
  }
  private material(hero: Hero, map: GroundMap, atlas: THREE.Texture, sprites: { at: number[]; w: number; h: number }[], list: N, size: number, n: number, r0: number, r1: number, big: number) {
    const m = new LeafMaterial() as N, i = instanceIndex as N, tile = list.element(i.div(n * n)) as N, k = i.mod(n * n), cell = vec2(k.mod(n).toFloat(), k.div(n).toFloat()), seed = tile.x.mul(13.7).add(tile.y.mul(271.3)).add(k.toFloat().mul(1.37)).add(5000), h = (s: number) => (hash as N)(seed.add(s * 17.31)), a = h(1), b = h(2), c = h(3), d = h(4), e = h(5);
    const xz = tile.xy.add(cell.add(vec2(a, b)).mul(size / n)), q = map.at(xz), f = (texture(map.field, q) as N).level(0), away = xz.sub(this.eye as N).length(), clump = f.r, here = f.g.mul(clump.mul(.9).add(.5)).greaterThan(c), own1 = mix(float(r0), float(r1), h(6).pow(1.35)), grow = smoothstep(own1, own1.mul(.72), away), tall = f.b.mul(.62).add(.05).mul(d.mul(.75).add(.6)).mul(clump.mul(.7).add(.65)).mul(f.b.lessThan(.05).select(float(.76), float(1))), mown = f.b.lessThan(.05), isGreen = f.a.mul(1.15).greaterThan(e), short = f.b.lessThan(.2);
    const S = (j: number) => { const s = sprites[j]; return { r: vec4(...(s.at as [number, number, number, number])), w: float(s.w / s.h) }; }, pick = (A: ReturnType<typeof S>, B: ReturnType<typeof S>, w: N) => ({ r: w.select(A.r, B.r), w: w.select(A.w, B.w) }) as ReturnType<typeof S>, spr = pick(pick(S(3), S(2), short.or(d.greaterThan(.45))), pick(S(0), S(1), a.greaterThan(.5)), isGreen);
    const P = positionGeometry as N, ang = P.z.add(c.mul(6.28)), y = here.select(tall.mul(grow), float(0)), wide = spr.w.mul(y).mul(big).mul(mix(.92, .9, smoothstep(.1, .5, f.b))).mul(mown.select(float(1.15), float(1))), own = vec3(ang.cos().mul(P.x).mul(wide), P.y.mul(y), ang.sin().mul(P.x).mul(wide)), root = vec3(xz.x, map.height(xz).sub(y.mul(.09).add(.01)), xz.y), side = P.z.mul(1.9099).add(d.mul(2).floor()).round().mod(2).mul(2).sub(1), over = vec3(ang.sin().negate(), 0, ang.cos()).mul(side).mul(P.y.mul(y)).mul(mix(.55, .2, smoothstep(.12, .45, f.b))), lean = vec3(a.sub(.5), 0, b.sub(.5)).mul(P.y.mul(y).mul(.5)).add(over), at = root.add(own).add(lean).add(breeze(root, d).mul(P.y.mul(P.y)).mul(y.mul(2.2)));
    m.positionNode = at; const spot = varying(spr.r.xy.add(vec2(P.x.add(.5), P.y.oneMinus()).mul(spr.r.zw))) as N, pic = texture(atlas, spot) as N, T = varying(vec4(e, d, P.y, isGreen.select(1, 0))) as N; const dry = mix(vec3(.98, .86, .56), vec3(1.26, 1.14, .74), T.x), wet = mix(vec3(1, .8, .74), vec3(1.34, 1, .9), T.x), paint = pic.rgb.mul(mix(dry, wet, T.w)).mul(smoothstep(-.25, .8, T.z).mul(.55).add(.45)); const du = spot.mul(2048).dFdx().length().max(spot.mul(2048).dFdy().length()).max(1).log2().clamp(0, 6);
    m.side = THREE.DoubleSide; const sober = paint.mul(vec3(.8, .8, .68)).toVar(); /* the picture is no longer darkened at soft edges, so the blades themselves are a little deeper */ m.colorNode = vec4(sober, 1); m.through = sober; m.much = .9; const foot = varying(vec3(P.x.mul(2), P.y, mown.select(float(1), d.mul(.2).add(.3)))) as N; /* a tuft comes together at its foot, or its straight lower edge would cut lines into the soil */ m.opacityNode = pic.a.mul(du.mul(.3).add(1)).mul(smoothstep(-.2, .24, foot.z.add(foot.y.mul(foot.y.mul(1.4).add(.9))).sub(foot.x.abs()).add(pic.g.sub(.32).mul(1.5)).add((hash as N)(foot.x.mul(23).floor().add(foot.z.mul(977).floor())).sub(.5).mul(.34)))); m.alphaTest = .4; m.alphaToCoverage = true; m.roughnessNode = float(.8); m.metalness = 0; const bend = varying(vec3(a.sub(.5).mul(.7), 1, b.sub(.5).mul(.7))) as N; m.normalNode = (transformNormalToView as N)(bend.normalize()); m.aoNode = smoothstep(-.1, .75, T.z).mul(.75).add(.25); hero.open(m, 1, 1.6); m.setupEnvironment = () => null; return m as THREE.Material;
  }
  /** Do walls stand before this spot, from wherever one may be in a moment? */ behind: ((x: number, y: number, z: number) => boolean) | null = null;
  private readonly asked = new Map<number, { t: number; on: boolean }>(); private now = 0;
  /** Is a whole square of lawn out of sight behind walls? Each is asked again every few pictures. */
  private walled(x: number, z: number, s: number, top: number, d: number): boolean {
    if (!this.behind || d < 7) return false; const k = (Math.round(x) + 4096) * 65536 + (Math.round(z) + 4096) * 8 + (s > 4 ? 1 : 0); let q = this.asked.get(k); if (q && this.now < q.t) return q.on; if (!q) this.asked.set(k, q = { t: 0, on: false }); q.t = this.now + 6 + (k >> 3) % 5;
    q.on = [[.5, .5], [0, 0], [1, 0], [0, 1], [1, 1]].every(([a, b]) => this.behind!(x + a * s, top, z + b * s)); return q.on;
  }
  update(camera: THREE.PerspectiveCamera) {
    this.now++; if (Math.hypot(this.eye.value.x - camera.position.x, this.eye.value.y - camera.position.z) > 2) this.asked.clear(); this.eye.value.set(camera.position.x, camera.position.z);
    this.frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse), camera.coordinateSystem, (camera as N).reversedDepth); const { x, z } = camera.position, [bx, bz, bw, bd] = this.world.terrain.bounds, holes = this.world.terrain.holes;
    for (const r of this.rings) { const s = r.size, R = r.r1, found: [number, number, number][] = []; for (let j = Math.floor((z - R) / s); j <= (z + R) / s; j++) for (let i = Math.floor((x - R) / s); i <= (x + R) / s; i++) { const X = i * s, Z = j * s, cx = X + s / 2, cz = Z + s / 2, d = Math.hypot(cx - x, cz - z); if (d - s * .71 > R || X > bx + bw || X + s < bx || Z > bz + bd || Z + s < bz || holes.some(h => X > h[0] - .2 && X + s < h[0] + h[2] + .2 && Z > h[1] - .2 && Z + s < h[1] + h[3] + .2) && !LAWNS.some(h => X < h[0] + h[2] && X + s > h[0] && Z < h[1] + h[3] && Z + s > h[1])) continue; const y = this.world.terrain.height(cx, cz); this.box.min.set(X, y - .6, Z); this.box.max.set(X + s, y + 1.2, Z + s); if (this.frustum.intersectsBox(this.box) && !this.walled(X, Z, s, y + 1, d)) found.push([X, Z, d]); }
      found.sort((a, b) => a[2] - b[2]); const n = Math.min(r.max, found.length); if (n > r.most) r.most = n; for (let q = 0; q < n; q++) r.tiles[q].set(found[q][0], found[q][1], 0, 0); (r.mesh.geometry as THREE.InstancedBufferGeometry).instanceCount = n * r.each; r.mesh.visible = n > 0; }
  }
}
