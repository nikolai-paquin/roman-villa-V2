import { Later } from './later.ts';
import { USUAL } from '../engine/usual.ts';
import { ease } from './ease.ts';
import { Thin } from './thin.ts';
import * as THREE from 'three/webgpu';
import { Fn, builtinAOContext, cameraViewMatrix, context, color, float, mix, mrt, normalView, luminance, normalWorld, pass, positionWorld, renderOutput, screenUV, smoothstep, texture, texture3D, uv, vec2, vec3, vec4, vertexColor } from 'three/tsl';
import { uniform } from './shared.ts';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { denoise } from 'three/addons/tsl/display/DenoiseNode.js';
import { SunLight } from 'three/addons/lights/SunLight.js';
import { DoorBar } from './doorbar.ts';
import { LeanSunNode } from './sun.ts';
import { Sky } from './sky.ts';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Prop, Tree } from '../engine/schema.ts';
import { linear, type MeshData } from '../engine/build.ts';
import { boundary, buildTerrain } from '../engine/terrain.ts';
import { groundAt } from '../engine/nav.ts';
import { gridOf, sampleGrid } from '../engine/light.ts';
import { sunAt } from '../engine/sun.ts';
import { HERO_AREA, ZONES, byZone, hasHero, heroProp, zoneProp } from '../engine/hero.ts';
import { AFAR, Hero } from './hero.ts';
import { crowd } from './crowd.ts';
import { NightSky } from './stars.ts';
import { Table } from './table.ts';
import { People } from './people.ts';
import { HarvestView } from './harvest.ts';
import { GardenView } from './garden.ts';
import { Herd } from './herd.ts';
import { Roofs } from './roofs.ts';
import { House, SHADE, type Warm } from './house.ts';
import { Objects, stand } from './objects.ts';
import { GroundMap, Land } from './land/index.ts';
import { Flora, LEAVES } from './flora.ts';
import { Still } from './still.ts';
import type { Part } from '../loading.ts';
import type { Item, Leaf, Sim } from '../engine/sim.ts';
import { home } from '../home.ts';

type SunShadow = { mapSize: THREE.Vector2; camera: THREE.OrthographicCamera; normalBias: number; bias: number; radius: number; intensity: number; autoUpdate: boolean; getCamera(half: number): THREE.Camera };
const geo = (m: MeshData, rot = 0, at: [number, number] = [0, 0]) => {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(m.positions, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(m.normals, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(m.colors, 3)); g.setIndex(m.indices);
  if (rot || at[0] || at[1]) { g.rotateY(rot); g.translate(at[0], 0, at[1]); } return g;
};
/** Widen every axis-aligned quad by a hair so no gap can show where big faces meet small ones. */
const seal = (m: MeshData): MeshData => { const p = m.positions.slice(); for (let i = 0; i + 11 < p.length; i += 12) for (let a = 0; a < 3; a++) { const c = (p[i + a] + p[i + 3 + a] + p[i + 6 + a] + p[i + 9 + a]) / 4; for (let v = 0; v < 4; v++) { const d = p[i + v * 3 + a] - c; if (Math.abs(d) > 1e-5) p[i + v * 3 + a] += Math.sign(d) * .0015; } } return { ...m, positions: p }; };
/** Clipped hedges are plain green blocks in the world; where real leaves are drawn the blocks go. */
const HEDGES = ['#4b6b35', '#5d7f3f'].map(linear);
const unhedged = (m: MeshData): MeshData => { const o: MeshData = { positions: [], normals: [], colors: [], indices: [] }; for (let i = 0; i < m.positions.length / 12; i++) { const c = m.colors.slice(i * 12, i * 12 + 3); if (HEDGES.some(h => h.every((v, a) => Math.abs(v - c[a]) < .012))) continue; const k = o.positions.length / 3; for (const key of ['positions', 'normals', 'colors'] as const) for (let j = 0; j < 12; j++) o[key].push(m[key][i * 12 + j]); o.indices.push(k, k + 1, k + 2, k, k + 2, k + 3); } return o; };
const tint = (g: THREE.BufferGeometry, hex: string) => { const c = linear(hex), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set(c, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); g.deleteAttribute('uv'); return g; };
const blob = (r: number, sy: number, x: number, y: number, z: number, hex: string, detail = 1) => { const g = new THREE.IcosahedronGeometry(1, detail).scale(r, r * sy, r).translate(x, y, z); return indexed(tint(g, hex)); };
const indexed = (g: THREE.BufferGeometry) => { if (!g.index) g.setIndex([...Array(g.attributes.position.count).keys()]); return g; };
const post = (r: number, h: number, hex: string, y = 0) => tint(new THREE.CylinderGeometry(r * .75, r, h, 7).translate(0, y + h / 2, 0), hex);

/** Where the ten extra people stand for the speed test: x, z, heading, walking or not. */
const SPOTS: [number, number, number, boolean][] = [[74.2, 53, .2, false], [79.6, 60.2, -.6, true], [82.4, 55.8, 3, false], [84.4, 52.4, 2.4, true], [90.6, 57.2, -2, false], [94.5, 50.6, 1.4, true], [98.6, 48.6, 1.2, false], [104, 57.5, 2.6, true], [101.4, 63.6, -2.2, false], [96.2, 62.8, -.7, true]];

/** `lite` for a computer that struggles, `phone` for less memory as well. */
export type Quality = 'full' | 'lite' | 'phone';
type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
/** Here and there a strip of the plain house shows between finished pieces: high on the atrium, beside a garden door. There it wears the same limewash as its neighbours. */
function limed(plain: THREE.MeshStandardNodeMaterial, hero: Hero) {
  const m = plain.clone() as THREE.MeshStandardNodeMaterial, n = normalWorld as N, p = positionWorld as N, along = vec3(n.z, 0, n.x.negate()) as N, at = vec2(p.dot(along).div(2.6), p.y.div(2.6)), upright: N = smoothstep(.3, .1, n.y.abs());
  const own = vertexColor() as N, pale: N = upright.mul(smoothstep(.35, .5, own.r.min(own.g).min(own.b))), raw = texture(hero.picture('limewash_n'), at) as N, xy = raw.xy.mul(2).sub(1).mul(.8).mul(pale);
  m.vertexColors = false; m.colorNode = (plain.colorNode as N).mul(mix(own.rgb, (texture(hero.picture('limewash_c'), at) as N).rgb.mul(vec3(1, .93, .8)), pale)); m.aoNode = plain.aoNode; m.emissiveNode = plain.emissiveNode;
  m.normalNode = (cameraViewMatrix as N).transformDirection(n.add(along.mul(xy.x)).add(vec3(0, xy.y, 0)).normalize()); return m;
}

export class View {
  readonly renderer: THREE.WebGPURenderer; readonly scene = new THREE.Scene(); readonly camera = new THREE.PerspectiveCamera(USUAL.view, 1, .06, 40000);
  private readonly sun = new SunLight(0xffffff, 3); private readonly hemi = new THREE.HemisphereLight(0xffffff, 0xffffff, 1); private readonly sky: Sky;
  /** The rooms on either side of each door leaf; null is the open air. */ private readonly sides = new Map<Leaf, (string | null)[]>(); private readonly thin = new Thin(LEAVES);
  private readonly doors: { leaf: Leaf; name: string; mesh: THREE.Mesh; height: number; plain: boolean; fill: number }[] = []; private readonly items: { item: Item; mesh: THREE.Object3D; /** The finished model it is still waiting for. */ want: string | null }[] = []; private objects!: Objects; house: House | null = null;
  private pipeline: THREE.RenderPipeline | null = null; private adapted = 0; private readonly grid = uniform(0); private readonly night = uniform(0);
  private readonly sim: Sim; private readonly light: Uint8Array; private readonly quality: Quality; hero: Hero | null = null; land: Land | null = null; private map: GroundMap | null = null;

  private readonly finished: boolean; /** Spares whatever never moves from being told the same again and again. */ still: Still | null = null;
  constructor(sim: Sim, light: Uint8Array, canvas: HTMLCanvasElement, quality: Quality, forceWebGL = false, finished = true) {
    this.sim = sim; this.light = light; this.quality = quality; ease.phone = quality === 'phone'; ease.rich = quality === 'full'; ease.people = ease.phone ? 7 : ease.rich ? 22 : 18; ease.shade = ease.rich ? 1.3 : 1; this.finished = finished; this.stars = new NightSky(sim.world.sky, quality === 'full' ? 3600 : 1600); this.sky = new Sky(this.stars);
    this.renderer = new THREE.WebGPURenderer({ canvas, antialias: true, reversedDepthBuffer: true, forceWebGL });
    this.renderer.toneMapping = THREE.AgXToneMapping; this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFShadowMap;
  }
  async start() { await this.renderer.init(); this.later = new Later(this.renderer, this.scene, this.camera, () => !this.hurry); await this.sky.load(); if (this.finished) { this.hero = await Hero.load(this.renderer, this.sun, this.sim.hours); { const pots = this.sim.world.props.filter(p => p.look === 'pot').map(p => [p.at[0], p.at[2]] as [number, number]), out = (p: [number, number]) => p[1] < 33; this.hero.pots = pots.filter(p => !out(p)); this.hero.potsOut = pots.filter(out); } this.hero.dress(this.renderer); this.still = new Still(this.renderer, r => this.hero!.glow(r)); this.map = await GroundMap.load(this.sim.world); this.hero.setDaylight(this.daylight()); this.land = await Land.load(this.hero, this.sim.world, this.quality === 'full', this.map, this.sky); this.objects = await Objects.load(this.renderer, this.hero); this.people = await People.load(this.renderer, this.hero, this.sim.people, name => { if (name === 'wine') return this.hero!.thread(); const parts = this.hero!.loose.get(name); if (!parts) return null; const o = this.assemble(parts); if (name === 'cup') o.material = this.hero!.silver(); if (name === 'taper') o.add(...this.hero!.flame(0, .158, 0, true)); const panes = name === 'lantern' ? parts.findIndex(p => p.material === 'linen') : -1; if (panes >= 0) this.hero!.kindle(o, panes ? o.children[panes - 1] as THREE.Mesh : o); return o; }).catch(e => { console.warn('The people could not load:', e); return null; }); if (this.people) this.scene.add(this.people.group); this.scene.add(...this.hero.lanterns.map(l => l.light)); this.table = new Table(this.sim, this.hero); this.scene.add(this.table.group); } this.build(); this.small(this.scene); this.post(); if (this.hero) await this.firstLook().catch(e => console.warn('The materials could not be prepared ahead:', e)); if (this.hero) void Promise.all([this.hero.indoors(this.sim.hours), this.hero.widen(), this.hero.more(home + '/house/doors/'), this.hero.more(home + '/house/held/'), this.hero.more(home + '/house/cart/').then(() => this.harvest?.cartIn()), Herd.load(this.renderer, this.sim, this.objects!, this.hero).then(h => { this.herd = h; this.scene.add(h.group); })]).then(() => { this.hang(); if (this.people) this.scene.add(this.people.rack()); }).catch(e => console.warn('Part of the house could not load:', e)).finally(() => (this.stocked = true)); }
  /** Small and living things go on a layer of their own, which the far half of the sun's shadow leaves out: their shadows are too fine to see out there. */
  private small(root: THREE.Object3D) { const s = (this.sun as unknown as { shadow: SunShadow }).shadow; this.camera.layers.enable(1); this.camera.layers.enable(LEAVES); this.camera.layers.enable(AFAR); s.getCamera(0).layers.enable(1); s.getCamera(0).layers.enable(SHADE); s.getCamera(1).layers.enable(SHADE); this.hero?.seeSmall(); const live = new Set<THREE.Object3D>(this.items.map(i => i.mesh)); if (this.people) live.add(this.people.group);
    root.traverse(o => { if (!(o as THREE.Mesh).isMesh) return; let own = o.name.startsWith('plant ') || o.name === 'small'; for (let p: THREE.Object3D | null = o; p && !own; p = p.parent) own = live.has(p); if (own) o.layers.set(1); }); }
  people: People | null = null; private roofs: Roofs | null = null; harvest: HarvestView | null = null; private garden: GardenView | null = null; herd: Herd | null = null; private readonly ahead = new THREE.Vector3();
  get backend() { return (this.renderer.backend as unknown as { isWebGPUBackend?: boolean }).isWebGPUBackend ? 'WebGPU' : 'WebGL 2'; }

  /** Daylight reaching each spot: from the precomputed grid round the house, and from the map of open sky over the land. */
  private dayTexture: THREE.Data3DTexture | null = null;
  private daylight() {
    const g = gridOf(this.sim.world), tex = this.dayTexture ??= new THREE.Data3DTexture(new Uint8Array(this.light), g.nx, g.ny, g.nz); tex.format = THREE.RedFormat; tex.type = THREE.UnsignedByteType; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.unpackAlignment = 1; tex.needsUpdate = true;
    const lo = vec3(g.x, 0, g.z), size = vec3(g.nx * g.cell, g.ny * g.cellY, g.nz * g.cell);
    return Fn(() => {
      const p = positionWorld.add(normalWorld.mul(.36)).sub(lo).div(size); const v = texture3D(tex, p.clamp(0, 1)).r; const e = p.sub(.5).abs();
      const dark = this.sim.built.filter(b => b.complex.dim).reduce((k, { complex: c }) => { const d = positionWorld.add(normalWorld.mul(.36)).xz.sub(vec2(...c.origin)), co = Math.cos(c.rotY), si = Math.sin(c.rotY), r = c.rooms[0].rect, q = vec2(d.x.mul(co).sub(d.y.mul(si)), d.x.mul(si).add(d.y.mul(co))).sub(vec2(r[0] + r[2] / 2, r[1] + r[3] / 2)).abs(); return k.mul(mix(float(1), float(.1), smoothstep(r[2] / 2 + .3, r[2] / 2 - .1, q.x).mul(smoothstep(r[3] / 2 + .3, r[3] / 2 - .1, q.y)).mul(smoothstep(4.4, 4, positionWorld.y)))) as never; }, float(1));
      const inside = smoothstep(.5, .497, e.x).mul(smoothstep(.5, .497, e.z)).mul(smoothstep(1, .97, p.y)); return mix(float(1), v.pow(1.5).max(.012), inside).mul(this.map ? this.map.sky(positionWorld) as never : float(1)).mul(dark); // stored as a square root; 1.5 also lifts the shade a little, as eyes do
    })();
  }
  private build() {
    const { sim, scene, hero } = this, { world } = sim, villa = sim.built.find(hasHero)!, inHero = (x: number, z: number) => !!hero && x > HERO_AREA[0] && x < HERO_AREA[0] + HERO_AREA[2] && z > HERO_AREA[1] && z < HERO_AREA[1] + HERO_AREA[3];
    const daylight = () => this.daylight();
    const plain = new THREE.MeshStandardNodeMaterial({ vertexColors: true, roughness: .94, metalness: 0 });
    plain.shadowSide = THREE.FrontSide; // outer faces cast, so sun cannot creep in where walls meet
    plain.aoNode = daylight(); plain.colorNode = mix(vec3(1.06, .98, .86), vec3(1), daylight().smoothstep(.02, .6)).mul(mix(this.plainRooms, float(1), daylight().smoothstep(.45, .9))); // light that has bounced off painted walls is warmer than sky light
    { // optional one-metre grid for judging size
      const f = (n: ReturnType<typeof float>) => smoothstep(.485, .5, n.fract().sub(.5).abs()), up = normalWorld.y.abs();
      const line = mix(f(positionWorld.y as never).max(f(positionWorld.x.add(positionWorld.z) as never)), f(positionWorld.x as never).max(f(positionWorld.z as never)), smoothstep(.6, .8, up));
      plain.emissiveNode = color('#1d4f8f').mul(line).mul(this.grid).mul(.6);
    }
    const add = (geom: THREE.BufferGeometry, cast = true, mat: THREE.Material = plain) => { const m = new THREE.Mesh(geom, mat); m.castShadow = cast; m.receiveShadow = true; m.matrixAutoUpdate = false; scene.add(m); return m; };
    let walls: THREE.Mesh | null = null;
    const apart = new Map<string, THREE.Mesh>(); // buildings of their own that a finished piece takes the place of
    for (const b of sim.built) { const { rotY, origin, id } = b.complex; const mesh = hero && b === villa ? byZone(b, b.mesh).get('')! : b.mesh; const m = add(geo(seal(this.land ? unhedged(mesh) : mesh), rotY, origin)); if (b === villa) walls = m; const z = hero && ZONES.find(q => q.building === id); if (z) apart.set(z.id, m); }
    { const holes = sim.built.flatMap(b => b.complex.roofs.flatMap(r => r.holes)), m = plain.clone() as THREE.MeshStandardNodeMaterial, day = daylight(); m.side = THREE.DoubleSide; m.vertexColors = false; m.colorNode = color('#b5603c'); m.aoNode = day;
      this.roofs = new Roofs(sim.built.flatMap(b => b.roofs.map(mesh => ({ mesh, rot: b.complex.rotY, origin: b.complex.origin }))), m, (x, z) => holes.some(h => x > h[0] && x < h[0] + h[2] && z > h[1] && z < h[1] + h[3])); scene.add(this.roofs.group); if (hero) { const roofs = this.roofs; void hero.need('tiles').then(() => roofs.finish(hero, day)).catch(e => console.warn('The roof tiles could not load:', e)); } }
    if (hero && walls) { const w = walls as THREE.Mesh; void hero.need('limewash').then(() => { w.material = limed(plain, hero); }).catch(e => console.warn('The outer plaster could not load:', e)); }
    if (this.land) scene.add(this.land.group); else { const land = add(geo(buildTerrain(world.terrain))); land.castShadow = false; }
    { const plainOnes = hero ? world.props.filter(p => p.look !== 'rowbaskets' && p.look !== 'vinebench' && !Land.PLANTS.has(p.look!) && !p.unseen && !heroProp(villa, p) && !zoneProp(villa, p)) : world.props.filter(p => !p.unseen); if (plainOnes.length) add(this.propGeometry(plainOnes)); }
    if (hero) { this.house = new House(hero, sim, villa, this.objects, m => add(geo(seal(unhedged(m)))), p => add(this.propGeometry(p.some(q => !Land.PLANTS.has(q.look!)) ? p.filter(q => !Land.PLANTS.has(q.look!)) : p)), apart); scene.add(this.house.group); const harvest = this.harvest = new HarvestView(sim, hero, (x, y, z) => this.house!.veil.blocks(x, y, z)); scene.add(harvest.group, harvest.held); const garden = this.garden = new GardenView(sim, hero, this.land); scene.add(garden.group, garden.held); if (this.land) { if (!ease.phone) this.land.grass.behind = (x, y, z) => this.house!.veil.blocks(x, y, z); this.land.flora.behind = (eye, x, y, z, last) => this.house!.hides(eye, x, y, z, last); this.land.flora.around = (eye, r, into) => this.house!.around(eye, r, into); } this.house.fitted = (id, into, inside) => { if (id === 'wine') harvest.pressIn(into, inside); if (id === 'aviary') garden.aviaryIn(into); if (id === 'fold') garden.foldIn(into); }; for (const z of this.house.zones) for (const m of [z.quads, z.blocks]) if (m) this.house.group.add(m); } if (hero) { hero.setDaylight(daylight()); scene.add(hero.group); } if (!this.land) add(mergeGeometries(boundary(world.terrain).map(b => tint(new THREE.BoxGeometry(b.w, 1.5, b.d).translate(b.x, b.y + .15, b.z), '#c3b48f')))!);
    if (hero) scene.add(hero.potted);
    if (hero) for (const p of world.props) if (p.model && heroProp(villa, p)) this.fixtures.push({ prop: p, room: villa.roomAt(p.at[0], p.at[2]) ?? '', want: true });
    if (!this.land) { this.trees(world.trees, plain); this.distance(plain); }

    const water = new THREE.MeshStandardNodeMaterial({ color: '#1f4a4c', roughness: .12, metalness: 0 }); water.aoNode = daylight();
    water.emissiveNode = this.sky.away.mul(daylight()).mul(.22);
    for (const b of sim.built) for (const w of b.water) if (inHero(w.rect[0], w.rect[1])) hero!.pool(w.rect[0] < 90 ? 'A' : 'B', ...w.rect, w.y, true); else { const m = add(new THREE.PlaneGeometry(w.rect[2], w.rect[3]).rotateX(-Math.PI / 2).translate(w.rect[0] + w.rect[2] / 2, w.y, w.rect[1] + w.rect[3] / 2), false, water); this.house?.zones.find(z => z.rects.some(q => w.rect[0] > q[0] && w.rect[0] < q[0] + q[2] && w.rect[1] > q[1] && w.rect[1] < q[1] + q[3]))?.blocks?.add(m); }

    for (const d of sim.doors) for (const l of d.leaves) {
      const h = d.def.height, parts = [tint(new THREE.BoxGeometry(l.width, h, .05).translate(l.width / 2, h / 2 + .01, 0), '#6a4529')];
      for (const y of [.12, .45, .8]) for (const s of [-1, 1]) parts.push(tint(new THREE.BoxGeometry(l.width - .08, .1, .02).translate(l.width / 2, h * y + .08, s * .03), '#4b2f1c'));
      const name = `${l.make ?? 'leaf'}_${l.width.toFixed(2)}_${h.toFixed(2)}`, fine = hero?.loose.get(name); const m = fine ? this.assemble(fine, 1, .8) : new THREE.Mesh(mergeGeometries(parts)!, plain); m.castShadow = m.receiveShadow = true; m.position.set(l.hinge[0], 0, l.hinge[1]); scene.add(m); this.leaf(m); { const mx = l.hinge[0] + Math.cos(l.dir) * l.width / 2, mz = l.hinge[1] + Math.sin(l.dir) * l.width / 2, rooms = [[.6, 0], [-.6, 0], [0, .6], [0, -.6]].map(([a, b]) => { for (const q of sim.built) { const r = q.roomAt(mx + a, mz + b); if (r !== null) return r; } return null; }).filter(r => r !== ''); this.sides.set(l, rooms); }
      this.doors.push({ leaf: l, name, mesh: m, height: h, plain: !fine, fill: 1 + (d.leaves.length > 1 ? .041 : .056) / l.width });
      if (hero) { // a dark backing, with sides and a top reaching back to the wall like a door stop, so that nobody can look past the leaf's edge
        const back = -l.swing * .045, stop = [new THREE.PlaneGeometry(l.width + .1, h + .08).translate(l.width / 2, h / 2 + .01, 0), new THREE.PlaneGeometry(l.width + .1, .06).rotateX(Math.PI / 2).translate(l.width / 2, h + .03, back * .66)];
        for (const x of d.leaves.length > 1 ? [-.03] : [-.03, l.width + .02]) stop.push(new THREE.PlaneGeometry(.045, h + .06).rotateY(Math.PI / 2).translate(x, h / 2, back / 2)); const dark = new THREE.Mesh(mergeGeometries(stop)!, this.gap); dark.position.set(l.hinge[0], 0, l.hinge[1]); dark.rotation.y = -l.dir; dark.visible = false; scene.add(dark); this.panels.push({ door: d, leaf: l, mesh: dark }); }
    }
    if (hero) hero.lift = () => { const back = this.thin.lift(), shut = this.doors.filter(d => !d.mesh.visible); for (const d of shut) d.mesh.visible = true; return () => { back(); for (const d of shut) d.mesh.visible = false; }; };
    if (hero && sim.doors.some(d => d.def.bar)) { this.bar = new DoorBar(sim, hero, { x: 65.95, wall: 53.55, into: 1 }); scene.add(this.bar.group); for (const d of this.doors) this.bar.fix(d.leaf, d.mesh); }
    for (const i of sim.items) { const real = i.def.model && this.objects.get(i.def.model); if (real) { const m = stand(real); scene.add(m); this.items.push({ item: i, mesh: m, want: null }); continue; } const fine = hero?.loose.get({ Box: 'crate', Stool: 'stool' }[i.def.name] ?? i.def.model ?? ''); if (fine) { const m = this.assemble(fine, i.def.name === 'Box' ? i.def.parts[0].size[1] / .42 : 1); m.castShadow = m.receiveShadow = true; scene.add(m); this.items.push({ item: i, mesh: m, want: null }); continue; }
      const mat = plain.clone() as THREE.MeshStandardNodeMaterial; mat.aoNode = plain.aoNode; const glow = uniform(new THREE.Color(0)); mat.emissiveNode = glow;
      const m = new THREE.Mesh(mergeGeometries(i.def.parts.map(p => tint(new THREE.BoxGeometry(...p.size).translate(...p.at), p.color)))!, mat); m.userData.glow = glow; m.castShadow = m.receiveShadow = true; scene.add(m); this.items.push({ item: i, mesh: m, want: i.def.model && hero ? i.def.model : null }); }

    (SunLight as unknown as { registerNode(n: unknown): void }).registerNode(LeanSunNode);
    const s = (this.sun as unknown as { shadow: SunShadow }).shadow; const side = this.quality === 'full' ? 3072 : ease.phone ? 1152 : 1536; s.mapSize.set(side, side); s.camera.far = this.quality === 'full' ? 170 : ease.phone ? 70 : 110; s.normalBias = this.quality === 'full' ? .12 : ease.phone ? .24 : .2; s.bias = -.0005; s.radius = 1.3; this.sun.castShadow = true;
    scene.add(this.sun, this.hemi); scene.add(this.sky, this.stars.group); scene.fogNode = this.sky.fog as never;
  }
  private bar: DoorBar | null = null;
  /** Swaps plain door leaves for finished ones once they have arrived. */
  /** Dark behind every shut door: the room beyond is not drawn then, and the sky would show through the crack. */
  private readonly panels: { door: Sim['doors'][number]; leaf: Leaf; mesh: THREE.Mesh }[] = []; private readonly gap = new THREE.MeshBasicNodeMaterial({ color: '#0d0806', side: THREE.DoubleSide });
  /** A door leaf is many small pieces: only the boards throw a shadow, and the ironwork is left out from further off. */
  private leaf(m: THREE.Mesh) { let most: THREE.Mesh = m, r = 0; m.traverse(o => { const c = o as THREE.Mesh; if (!c.isMesh || !c.castShadow) return; c.geometry.computeBoundingBox(); const b = c.geometry.boundingBox!.getSize(new THREE.Vector3()), iron = ((c.material as THREE.MeshStandardMaterial).metalness ?? 0) > .5, size = b.x * b.y * (iron ? .01 : 1); /* the wood throws the shadow: nails and hinges reach nearly as far, and sunlight would fall between them through a shut door */ if (size > r) { r = size; most = c; } }); m.traverse(o => { o.layers.set(1); if (o !== most && o !== m && !o.castShadow) o.userData.trim = true; }); m.traverse(o => (o.castShadow = o === most)); }
  private hang() { for (const d of this.doors) { const fine = d.plain && this.hero!.loose.get(d.name); if (!fine) continue; const m = this.assemble(fine, 1, .8); m.position.copy(d.mesh.position); this.leaf(m); this.scene.remove(d.mesh); this.scene.add(m); d.mesh = m; d.plain = false; this.bar?.fix(d.leaf, m); }
    for (const i of this.items) { if (!i.want || this.objects.has(i.want)) continue; const parts = this.hero!.loose.get(i.want); if (!parts) continue; const m = this.assemble(parts); m.traverse(c => c.layers.set(1)); m.position.copy(i.mesh.position); m.quaternion.copy(i.mesh.quaternion); this.scene.remove(i.mesh); this.scene.add(m); i.mesh = m; i.want = null; } }
  private fetching = 0; private fitting = 0;
  /** Finished models that stand in the main rooms for good. */ private readonly fixtures: { prop: Prop; room: string; want: boolean }[] = [];
  private get awaited() { return this.items.filter(i => i.want && this.objects.has(i.want)).length + this.fixtures.filter(f => f.want && this.objects.has(f.prop.model!)).length + this.fitting; }
  /** Asks for the finished models of things nearby, and swaps them in when they are there. */
  private fetchNear() { if (++this.fetching % (this.hurry ? 2 : 15)) return; const [x, , z] = this.sim.eye; for (const i of this.items) { if (!i.want || !this.objects.has(i.want)) continue; const at = i.mesh.position, d = Math.hypot(at.x - x, at.z - z); if (ease.phone ? d > 40 || (d > 16 && !this.house!.sees(at.x, at.z)) : this.fitting > 3) continue; const name = i.want; i.want = null; this.fitting++;
    void this.objects.need(name).then(async o => { if (!o) return; const m = stand(o); m.visible = false; m.traverse(c => c.layers.set(1)); this.scene.add(m); await this.warm(m); this.scene.remove(i.mesh); i.mesh = m; }).finally(() => this.fitting--); }
    for (const f of this.fixtures) { if (!f.want || !this.objects.has(f.prop.model!)) continue; const { at, rotY, lean, model } = f.prop; if (ease.phone ? !this.house!.sees(at[0], at[2]) && Math.hypot(at[0] - x, at[2] - z) > 16 : this.fitting > 3) continue; f.want = false; this.fitting++;
      void this.objects.need(model!).then(async o => { if (!o) return; const m = stand(o); m.visible = false; m.traverse(c => { c.layers.set(1); c.static = true; }); m.position.set(...at); m.rotation.set(lean ?? 0, rotY ?? 0, 0, 'YXZ'); this.scene.add(m); await this.warm(m); this.house!.keep(m, f.room); }).finally(() => this.fitting--); } }
  private passes: { compileAsync(r: THREE.Renderer): Promise<void> }[] = [];
  /** Programs made ready without holding up a picture. */ private later: Later | null = null;
  /** Things about to appear, each part drawn once beforehand: the first drawing of anything is slow, because its shadow, its pictures and its shape only then reach the graphics chip. */
  private readonly drill: { root: THREE.Object3D; parts: [THREE.Object3D, number][]; done: () => void; all: number; on?: (k: number) => void }[] = []; private few = 4; private haste = true; /** Nobody is walking, so a picture may take longer. */ get hurry() { return this.haste; } set hurry(v: boolean) { this.haste = v; if (!v) this.few = Math.min(this.few, 2); }
  /** Prepares everything under a hidden object for drawing, a little with each picture, so that showing it does not hold one up. */
  readonly warm: Warm = async (root, on) => {
    const parts: [THREE.Object3D, number][] = [], lods: THREE.LOD[] = [], hidden: THREE.Object3D[] = []; root.traverse(o => { const q = o as THREE.Mesh & THREE.LOD & { isSprite?: boolean; isPoints?: boolean; isLine?: boolean }; if (q.isLOD) { q.autoUpdate = false; lods.push(q); } if (q.isMesh || q.isSprite || q.isPoints || q.isLine) parts.push([o, o.layers.mask]); if (!o.visible && o !== root) { o.visible = true; hidden.push(o); } });
    const r = this.renderer as unknown as { compileAsync: (s: THREE.Object3D, c: THREE.Camera, t?: THREE.Object3D) => Promise<void> }, own = r.compileAsync, cull = parts.map(([o]) => o.frustumCulled); for (const [o] of parts) o.frustumCulled = false;
    const undo = this.bare(root); r.compileAsync = (_s, c) => own.call(r, root, c, this.scene); let wait: Promise<void>[]; try { wait = this.passes.map(p => p.compileAsync(this.renderer)); } finally { r.compileAsync = own; undo(); }
    for (const [o] of parts) o.layers.mask = 0; await Promise.all(wait); await new Promise<void>(done => this.drill.push({ root, parts: [...parts], done, all: parts.length, on }));
    await this.later?.all(); parts.forEach(([o, m], i) => { o.layers.mask = m; o.frustumCulled = cull[i]; }); for (const o of hidden) o.visible = false; for (const l of lods) l.autoUpdate = true;
  };
  /** Materials ready for the first picture, and how many it needs. */ private readonly mixed: [number, number] = [0, 0];
  /** Everything in the first picture needs its programs made ready by the graphics chip. Asked for all at once, by drawing it, they hold the whole page still for many seconds on a first visit; asked for ahead and a few at a time, the page goes on living meanwhile. */
  private async firstLook() {
    const r = this.renderer as unknown as { compileAsync: (s: THREE.Object3D, c: THREE.Camera, t?: THREE.Object3D) => Promise<void> }, own = r.compileAsync, by = new Map<THREE.Material, THREE.Mesh[]>(); this.scene.updateMatrixWorld(true);
    this.scene.traverseVisible(o => { const m = o as THREE.Mesh; if (m.isMesh && !Array.isArray(m.material) && (m.layers.mask & this.camera.layers.mask)) (by.get(m.material) ?? by.set(m.material, []).get(m.material)!).push(m); });
    const lists = [...by.values()]; this.mixed[1] = lists.length; const wait: Promise<void>[] = []; let since = performance.now();
    for (const list of lists) { const seen = new Set<string>(), some = list.filter(m => { const k = Object.keys(m.geometry.attributes).join() + !!(m as unknown as THREE.InstancedMesh).isInstancedMesh + m.receiveShadow; if (seen.has(k)) return false; seen.add(k); return true; }), cull = some.map(m => m.frustumCulled); for (const m of some) m.frustumCulled = false;
      r.compileAsync = async (_s, c) => { await Promise.all(some.map(m => own.call(r, m, c, this.scene))); }; try { wait.push(Promise.all(this.passes.map(p => p.compileAsync(this.renderer))).then(() => { this.mixed[0]++; })); } finally { r.compileAsync = own; some.forEach((m, i) => (m.frustumCulled = cull[i])); }
      if (performance.now() - since > 30) { await new Promise(q => setTimeout(q)); since = performance.now(); } }
    await Promise.all(wait);
  }
  /** Shows a thing and all it hangs from, and tells how to put that back. */
  private bare(root: THREE.Object3D) { const was: [THREE.Object3D, boolean][] = []; for (let p: THREE.Object3D | null = root; p && p !== this.scene; p = p.parent) { was.push([p, p.visible]); p.visible = true; } return () => { for (const [o, v] of was) o.visible = v; }; }
  /** Adds the next few new parts to this one picture. Most lie outside it or behind walls; what matters is that they are drawn. */
  private drawn = 0; /** How long the work on the last picture took, in ms, and how many pictures a reflection has waited for a quiet one. */ private spent = 0; private held = 0; private drillSome(): (() => void) | null {
    const d = this.drill[0]; if (!d) return null; const some = d.parts.splice(0, this.few), undo = this.bare(d.root); for (const [o, m] of some) o.layers.mask = m;
    return () => { undo(); for (const [o] of some) { o.layers.mask = 0; this.made.add(o); } d.on?.(1 - d.parts.length / (d.all || 1)); if (!d.parts.length) { this.drill.shift(); d.done(); } };
  }
  /** The rehearsal. Once everything is in, whatever has not been drawn yet is drawn once behind the menu: the light versions of people and animals, things put away till later, shadows that fall only from close by, and all that a pool may show. Otherwise each of them would hold up the walk when it first comes into sight. */
  private readonly made = new WeakSet<THREE.Object3D>(); private readonly pooled = new WeakSet<THREE.Object3D>(); private stage: THREE.Mesh[] | null = null; private glass: THREE.Mesh[] = []; private ready = ease.phone; private rehearsed = 0;
  private stocked = false;
  private rehearseSome(): (() => void) | null {
    if (this.ready || this.hero && !this.stocked || this.drill.length || (ease.phone ? this.near : this.share) < 1 || this.people && !ease.phone && (this.people.waiting || !this.people.distantIn) || !this.mirrored) return null; // a phone never holds more than what is near
    if (!this.stage) { const all: THREE.Mesh[] = []; this.scene.traverse(o => { const q = o as THREE.Mesh & { isSprite?: boolean; isPoints?: boolean; isLine?: boolean }; if ((q.isMesh || q.isSprite || q.isPoints || q.isLine) && (q.isSprite || q.geometry?.attributes.position)) all.push(q); }); this.stage = all.filter(o => !this.made.has(o)); this.glass = this.hero ? all.filter(o => !this.pooled.has(o) && o.isMesh && this.hero!.mirrored(o)) : []; if (!this.stage.length && !this.glass.length) { this.ready = true; this.stage = null; return null; } }
    const mirror = !this.stage.length, some = (mirror ? this.glass : this.stage).splice(0, mirror ? this.few * 4 : this.few), back: (() => void)[] = []; this.rehearsed += some.length;
    for (const o of some) { (mirror ? this.pooled : this.made).add(o); const cull = o.frustumCulled, cast = o.castShadow; o.frustumCulled = false; if (o.userData.cast) o.castShadow = true; back.push(() => { o.frustumCulled = cull; o.castShadow = cast; });
      for (let p: THREE.Object3D | null = o; p && p !== this.scene; p = p.parent) { const q = p as THREE.LOD, was = q.visible, auto = q.autoUpdate; q.visible = true; if (q.isLOD) q.autoUpdate = false; back.push(() => { q.visible = was; if (q.isLOD) q.autoUpdate = auto; }); } }
    const undo = () => { for (const f of back.reverse()) f(); if (this.stage && !this.stage.length && !this.glass.length) this.stage = null; /* look again: something may have come in meanwhile */ };
    if (!mirror) return undo; const s = (this.sun as unknown as { shadow: SunShadow }).shadow, on = s.autoUpdate; s.autoUpdate = false; this.hero!.mirrorOnce(this.renderer, this.scene, this.camera); s.autoUpdate = on; undo(); return () => {};
  }
  /** Something is still being drawn for the first time, or a reflection taken. */
  get waiting(): boolean { return this.drill.length > 0 || !this.ready || !this.mirrored; }
  /** The reflections of every place that is in have been taken. */
  private get mirrored(): boolean { return !this.hero || this.hero.taken(id => { const z = this.house?.zones.find(z => z.id === id); return z ? z.state === 'here' : !ease.phone; }); }
  /** How much of what stands near the visitor is in place, from 0 to 1. */
  get near(): number { return this.house?.nearby ?? 1; }
  /** What the estate is made of and how much of it is in, for the main screen. `came` tells how many megabytes have arrived from a folder: while the first pieces are on their way there is nothing else to count. */
  parts(came: (folder: string) => number): Part[] {
    const phone = ease.phone, here = (q: { state: string }) => q.state === 'here' || q.state === 'missing', far = (q: { part: number; state: string }) => q.state === 'missing' ? 1 : q.part, sum = <T>(list: readonly T[], f: (q: T) => number) => list.reduce((n, q) => n + f(q), 0);
    const main = ZONES.find(z => z.id === 'main')!.rooms.length, zones = phone && !this.house?.placed ? null : this.house?.zones.filter(z => !phone || here(z) || this.house!.wanted(z)) ?? null, others = zones ? sum(zones, z => z.rooms.size) : phone ? 0 : sum(ZONES, z => z.id === 'main' ? 0 : z.rooms.length), pieces = zones?.length ?? (phone ? 3 : ZONES.length - 1), mine = phone ? 10 : 18, core = phone ? 1.25 : 4; // the main rooms are as much work as four other pieces
    const [stand, plants] = Flora.count, list: Part[] = [
      { name: 'Rooms', done: (this.hero ? main : 0) + sum((zones ?? []).filter(here), z => z.rooms.size), total: phone && !zones ? 0 : main + others, share: (core * (this.hero ? 1 : Math.min(.95, came('proof') / mine)) + sum(zones ?? [], far)) / (core + pieces), weight: phone ? 66 : 46 },
      { name: 'Trees and plants', done: stand, total: plants || Flora.many(this.sim.world), share: this.land ? 1 : Math.min(.6, .6 * came('land') / 20) + (plants ? .3 * stand / plants : 0), weight: phone ? 15 : 8 }];
    if (this.mixed[1]) list.push({ name: 'Materials', done: this.mixed[0], total: this.mixed[1], share: this.house ? this.mixed[0] / this.mixed[1] : 0, weight: 12 }); else list.push({ name: 'Materials', done: 0, total: 0, share: this.hero || !this.house ? 0 : 1, weight: 12 });
    const last = !!this.house && (phone ? this.near : this.share) >= 1 && !this.waiting, ahead = this.stage ? this.stage.length + this.glass.length : 0, all = this.rehearsed + ahead, light: Part = { name: 'Light and shadow', done: this.rehearsed, total: all, share: last ? 1 : ahead ? .95 * this.rehearsed / all : 0, weight: phone ? 9 : 6 };
    if (phone) return [...list, light]; // there only what lies near is awaited
    const things = this.sim.items.length + this.fixtures.length, left = this.awaited, w = this.sim.world, beasts = w.beasts.length + (w.hens?.n ?? 0) + (this.sim.creatures?.many ?? 0), folk = this.people?.slots;
    list.push({ name: 'Furniture and objects', done: this.house ? things - left : 0, total: things, share: this.house ? 1 - left / things : 0, weight: 8 }, { name: 'Animals', done: this.herd ? beasts : 0, total: beasts, share: this.herd ? 1 : Math.min(.9, came('animals') / 13), weight: 4 },
      { name: 'People', done: folk?.filter(here).length ?? 0, total: this.sim.people.length, share: folk ? sum(folk, far) / folk.length : this.house ? 1 : 0, weight: 28 }, light); return list;
  }
  /** How much of the estate is in place, from 0 to 1. */
  get share(): number { const [a, b] = this.house?.share ?? [1, 1], [c, d] = this.people?.share ?? [1, 1], e = this.awaited, n = this.items.length + this.fixtures.length; return (a * 3 + c + n - e) / (b * 3 + d + n || 1); }
  /** One object from its separately surfaced parts. The first part carries the rest. */
  private assemble(parts: { material: string; geometry: THREE.BufferGeometry }[], scale = 1, reach = .12) {
    const made = parts.map(p => { const g = scale === 1 ? p.geometry : p.geometry.clone().scale(scale, scale, scale), m = new THREE.Mesh(g, this.hero!.looseMaterial(p.material, reach)); m.castShadow = p.material !== 'bronze'; m.receiveShadow = true; return m; });
    made.slice(1).forEach(m => made[0].add(m)); return made[0];
  }
  private table: Table | null = null; readonly stars: NightSky;
  /** The walls of the room a spot is in, or null out of doors. Rooms open to one another count as one. */
  private readonly walls = (x: number, z: number): readonly [number, number, number, number] | null => {
    for (const b of this.sim.built) { const id = b.roomAt(x, z); if (!id) continue; const rooms = b.complex.rooms, wide = id === 'entry' || id === 'atrium' || id === 'tablinum' ? rooms.filter(r => /^(entry|atrium|tablinum)$/.test(r.id)) : rooms.filter(r => r.id === id); if (b.complex.rotY || !wide.length) return null; const [ox, oz] = b.complex.origin, q = wide.map(r => r.rect), x0 = Math.min(...q.map(r => r[0])), z0 = Math.min(...q.map(r => r[1])); return [ox + x0, oz + z0, Math.max(...q.map(r => r[0] + r[2])) - x0, Math.max(...q.map(r => r[1] + r[3])) - z0]; } return null;
  };
  private propGeometry(props: Prop[]) {
    return mergeGeometries(props.map(p => { const [w, h, d] = p.size; const g = p.shape === 'box' ? new THREE.BoxGeometry(w, h, d) : p.shape === 'cyl' ? new THREE.CylinderGeometry(w / 2, w / 2, h, w > 3 ? 40 : 16) : p.shape === 'cone' ? new THREE.ConeGeometry(w / 2, h, w > 3 ? 24 : 16) : new THREE.SphereGeometry(.5, 14, 10).scale(w, h, d);
      if (p.rotY) g.rotateY(p.rotY); g.translate(p.at[0], p.at[1] + h / 2, p.at[2]); return tint(g, p.color); }))!;
  }
  private treeGeometry(k: Tree['kind']) { // one metre tall, scaled per tree
    const bark = '#6e5a42'; const parts = k === 'cypress' ? [post(.02, .12, bark), indexed(tint(new THREE.SphereGeometry(1, 9, 10).scale(.082, .48, .082).translate(0, .53, 0), '#334b2c'))]
      : k === 'olive' ? [post(.06, .42, bark), blob(.3, .72, .1, .66, .04, '#808d66'), blob(.25, .72, -.17, .6, .12, '#8d9a72'), blob(.24, .7, -.02, .74, -.18, '#76845d')]
      : k === 'fruit' ? [post(.035, .4, bark), blob(.33, .85, 0, .68, 0, '#6b8b42'), blob(.22, .8, .2, .58, .12, '#7c9a4c')]
      : k === 'pine' ? [post(.03, .82, '#7a5a44'), blob(.36, .32, 0, .88, 0, '#4a6a3a'), blob(.24, .34, .2, .82, .1, '#557643')]
      : [post(.05, .3, bark), blob(.34, 1.02, 0, .62, 0, '#47683a', 2)];
    return mergeGeometries(parts.map(indexed))!;
  }
  private trees(list: Tree[], mat: THREE.Material) {
    for (const k of ['cypress', 'olive', 'fruit', 'pine', 'bay'] as const) { const t = list.filter(q => q.kind === k); if (!t.length) continue; const m = new THREE.InstancedMesh(this.treeGeometry(k), mat, t.length), o = new THREE.Object3D();
      t.forEach((q, i) => { o.position.set(q.at[0], groundAt(this.sim.world, ...q.at) - .05, q.at[1]); o.rotation.y = i * 2.4; o.scale.setScalar(q.h); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; this.scene.add(m); }
  }
  /** Country beyond the boundary wall: scenery only, never walked on. */
  private distance(mat: THREE.Material) {
    const t = this.sim.world.terrain, [bx, bz, bw, bd] = t.bounds, m: MeshData = { positions: [], normals: [], colors: [], indices: [] };
    const axis = (a: number, b: number) => { const v: number[] = []; for (let x = a; x <= b + .01; x += (b - a) / 40) v.push(x); let s = 7; for (let d = s; d < 3600; d += s, s *= 1.13) v.push(a - d, b + d); return v.sort((p, q) => p - q); };
    const xs = axis(bx, bx + bw), zs = axis(bz, bz + bd), cl = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v)), ss = (a: number, b: number, v: number) => { const k = cl((v - a) / (b - a), 0, 1); return k * k * (3 - 2 * k); };
    const H = (x: number, z: number) => { const ex = cl(x, bx, bx + bw), ez = cl(z, bz, bz + bd), d = Math.hypot(x - ex, z - ez), dir = (x - 90) / Math.hypot(x - 90, z - 56); const near = t.height(ex, ez);
      const hill = (Math.sin(x * .0041 + 1.3) * Math.cos(z * .0036 + .4) + .55 * Math.sin(x * .0093 + z * .0061) + .25 * Math.sin(x * .021 - z * .017) + .75) * ss(60, 1500, d) * (dir > .1 ? 95 : 150) - ss(20, 420, d) * (dir > 0 ? 26 * dir : 0); return near + hill - (d === 0 ? .25 : 0); };
    const kinds = ['#a59a58', '#8f9a52', '#b0a066', '#7d8a4b', '#9c7e50', '#87954f'].map(linear);
    for (const z of zs) for (const x of xs) { const e = 6, a = H(x - e, z) - H(x + e, z), c = H(x, z - e) - H(x, z + e), l = Math.hypot(a, 2 * e, c); m.positions.push(x, H(x, z), z); m.normals.push(a / l, 2 * e / l, c / l); const k = Math.abs(Math.floor(Math.sin(Math.floor(x / 70) * 12.9 + Math.floor(z / 55) * 78.2) * 43758)) % kinds.length; m.colors.push(...kinds[k]); }
    const w = xs.length; for (let j = 0; j < zs.length - 1; j++) for (let i = 0; i < w - 1; i++) { const cx = (xs[i] + xs[i + 1]) / 2, cz = (zs[j] + zs[j + 1]) / 2; if (cx > bx + 3 && cx < bx + bw - 3 && cz > bz + 3 && cz < bz + bd - 3) continue; const a = j * w + i; m.indices.push(a, a + w, a + 1, a + 1, a + w, a + w + 1); }
    const mesh = new THREE.Mesh(geo(m), mat); mesh.receiveShadow = true; this.scene.add(mesh);
    const o = new THREE.Object3D(); for (const [k, n, hh] of [['olive', 260, 5], ['cypress', 90, 11], ['pine', 120, 12]] as const) { const im = new THREE.InstancedMesh(this.treeGeometry(k), mat, n); for (let i = 0; i < n; i++) { const a = i * 2.39996 + hh, r = 135 + 900 * ((i + 1) / n) ** 1.6, x = 97 + Math.cos(a) * r * 1.1, z = 57 + Math.sin(a) * r; o.position.set(x, H(x, z) - .2, z); o.rotation.y = i; o.scale.setScalar(hh * (.8 + (i * 37 % 10) / 22)); o.updateMatrix(); im.setMatrixAt(i, o.matrix); } im.frustumCulled = false; this.scene.add(im); }
  }
  /** Getting a new thing ready for the main picture would also redraw the soft shade and the sun's shadow, and with the main picture's settings. Everything in them would then be rebuilt, and rebuilt again for the next real picture. So they wait for that one. */
  private elsewhere = false; private steady(side: unknown[]) {
    const r = this.renderer as unknown as { _precompilationState: unknown; _nodes: { nodeFrame: { updateBeforeNode(n: unknown): void } } }, frame = r._nodes.nodeFrame, go = frame.updateBeforeNode.bind(frame), own = new Set(side);
    frame.updateBeforeNode = n => { if (own.has(n) && (r._precompilationState || this.elsewhere) || r._precompilationState && (n as { isShadowBaseNode?: boolean }).isShadowBaseNode) return; go(n); };
  }
  /** For the first drawing only the shape of things counts: which way each surface faces and how far off it is. One bare material does for all of them, at a fraction of the work. It borrows from the real one which sides are seen and where there are holes. */
  private shapeOnly(): THREE.Material {
    const m = new THREE.MeshBasicNodeMaterial(), r = this.renderer as unknown as { _currentSourceMaterial: (THREE.MeshStandardNodeMaterial & { maskNode?: unknown }) | null }; m.fog = false; m.name = 'shape only';
    const borrow = (key: string, get: (s: NonNullable<typeof r._currentSourceMaterial>) => unknown, plain: unknown) => Object.defineProperty(m, key, { enumerable: true, configurable: true, get: () => { const s = r._currentSourceMaterial; return s ? get(s) ?? plain : plain; }, set: () => {} });
    const holes = (s: THREE.Material) => s.alphaTest > 0; borrow('side', s => s.side, THREE.FrontSide); borrow('map', s => holes(s) ? s.map : null, null); borrow('opacityNode', s => holes(s) ? s.opacityNode : null, null); borrow('alphaTestNode', s => holes(s) ? s.alphaTestNode : null, null); borrow('maskNode', s => s.maskNode, null); borrow('colorNode', s => holes(s) && !s.opacityNode ? s.colorNode : null, null);
    return m;
  }
  /** Soft contact shadows where surfaces meet, applied to sky light only (never to direct sun). */
  private post() {
    const { scene, camera } = this; this.pipeline = new THREE.RenderPipeline(this.renderer); this.pipeline.outputColorTransform = false;
    if (this.quality !== 'full') { const only = pass(scene, camera, { samples: 4 }); this.passes = [only as never]; this.pipeline.outputNode = this.graded(only); return; }
    const pre = pass(scene, camera, { samples: 0 }); pre.setMRT(mrt({ output: normalView as never })); pre.transparent = false; (pre as unknown as { overrideMaterial: THREE.Material }).overrideMaterial = this.shapeOnly(); { const plain = new THREE.Layers(); plain.enable(1); pre.setLayers(plain); } /* leaves are left out: a second drawing of every one of them would cost much and change little */
    const depth = pre.getTextureNode('depth'), normal = pre.getTextureNode();
    const occ = ao(depth as never, normal as never, camera); occ.resolutionScale = .5; occ.radius.value = .7; occ.scale.value = 1.15; occ.thickness.value = 1;
    const clean = denoise(occ.getTextureNode() as never, { depth, normal, camera } as never) as unknown as { getTextureNode(): { sample(uv: unknown): { r: never } } };
    const main = pass(scene, camera, { samples: 4 }); const shade = uniform(1); main.contextNode = builtinAOContext(mix(float(1), clean.getTextureNode().sample(screenUV).r as never, shade as never) as never) as never; this.passes = [main as never];
    // reflections and pools are drawn under the same terms as the picture itself, only without the shade in the corners: every surface then needs one program, not three
    if (this.hero) this.hero.alike = draw => { const r = this.renderer as unknown as { contextNode: unknown }, was = r.contextNode; r.contextNode = (main as unknown as { _getContextNode(r: unknown): unknown })._getContextNode(r); shade.value = 0; this.elsewhere = true; try { draw(); } finally { r.contextNode = was; shade.value = 1; this.elsewhere = false; } };
    { const own = context({}) as unknown, p = pre as unknown as { contextNode: unknown; _getContextNode(r: unknown): unknown }; p.contextNode = own; p._getContextNode = () => own; } // whoever asks for the first drawing, it is made under the same terms: three.js would otherwise prepare every single thing for it afresh whenever that changed
    for (const q of [occ, clean] as unknown as { setup(b: unknown): unknown }[]) { const setup = q.setup.bind(q); let made: unknown = null; q.setup = b => (made ??= setup(b)); } // and these prepare themselves once, not again with every new surface
    this.steady([pre, occ, clean]);
    this.pipeline.outputNode = this.graded(main);
  }

  setGrid(on: boolean) { this.grid.value = on ? 1 : 0; }
  resize(w: number, h: number, ratio: number) { this.renderer.setPixelRatio(ratio); this.renderer.setSize(w, h, false); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); }
  private light0(hours: number, dt: number) {
    const s = sunAt(this.sim.world.sky, hours), a = s.altitude, day = Math.min(1, Math.max(0, (a + 6) / 14)), high = Math.min(1, Math.max(0, a / 28)), up = Math.min(1, Math.max(0, (a + .8) / 3));
    const shine = this.stars.update(this.sim.days, hours, a), moon = a < -4, m = this.stars.now.moon.dir; const from: [number, number, number] = moon ? m[1] > .12 ? m : [m[0], .12, m[2]] : s.dir; this.sun.position.set(...from); this.sun.color.set(moon ? '#8fa8d8' : '#fff4e2').lerp(new THREE.Color('#ff9a4d'), moon ? 0 : (1 - high) ** 2.2); this.sun.intensity = moon ? .15 * shine * Math.min(1, (-a - 4) / 6) : 5.2 * up * (.35 + .65 * high);
    if (this.hero && !moon) { this.hero.sunAt(hours, this.sun.color); this.sun.intensity = 1; }
    this.hemi.color.set('#26324c').lerp(new THREE.Color('#b8cfee'), day); this.hemi.groundColor.set('#141720').lerp(new THREE.Color('#b39c74'), day); this.hemi.intensity = .4 + 2.1 * day * (.35 + .65 * high); this.night.value = 1 - day;
    this.sky.update(this.renderer, this.camera.position, this.sim.days, hours, s, this.sun, this.hemi, this.night.value);
    if (this.hero) { this.hero.dark.value = 1 - day; const dim = 1 + 3.2 * (1 - day); /* the finished gardens keep some light after sunset, and so must whatever stands in them */ this.hero.outside.sky.value.copy(this.hemi.color).multiplyScalar(this.hemi.intensity * dim); this.hero.sunDirection.value.set(...s.dir); this.hero.sunColor.value.copy(this.sun.color).multiplyScalar(moon ? 0 : 1); this.hero.outside.ground.value.copy(this.hemi.groundColor).multiplyScalar(this.hemi.intensity * dim); this.lamps = Math.min(1, Math.max(0, (3 - a) / 5)); this.hero.update(hours, this.lamps); }
    // Eyes adjust: slower into the dark than back into the light
    const e = this.sim.eye, v = sampleGrid(gridOf(this.sim.world), this.light, e[0], e[1] - this.sim.groundY, e[2]), outdoors = (this.hemi.intensity + this.sun.intensity * .35) / 4.4, near = this.metered(e), own = this.hero?.lanterns.reduce((n, l) => n + l.power.value * .34 / (1 + l.at.value.distanceToSquared(this.camera.position)), 0) ?? 0 /* a lamp in the hand */, want = near !== null ? Math.min(9, (.6 / (this.hero!.seenAs(near) + own)) ** .8) / .6 : 1 / (.11 + .89 * v ** .5) * Math.min(4.2, outdoors ** -.62) / (1 + own * 2.4); const rate = want > this.adapted ? 1.1 : 2.6;
    this.adapted = this.adapted ? this.adapted + (want - this.adapted) * (1 - Math.exp(-rate * dt)) : want; this.renderer.toneMappingExposure = this.adapted * .6; if (this.hero) this.hero.enough.value = this.face * (1 - .55 * Math.max(this.night.value, near === null ? 0 : this.lamps)) / Math.max(.05, this.adapted * .6);
    // and to the colour of a room: half way back to neutral by day, much less by lamplight, which should stay warm
    this.plainRooms.value = near === null ? 1 : .38;
    const k = near === null ? 0 : this.look.adapt * (1 - .65 * this.lamps), t = this.hero?.tint, aim = t ? new THREE.Vector3(1 / Math.max(t.x, .2) ** k, 1 / Math.max(t.y, .2) ** k, 1 / Math.max(t.z, .2) ** k) : new THREE.Vector3(1, 1, 1); aim.multiplyScalar(1 / (.2126 * aim.x + .7152 * aim.y + .0722 * aim.z)); { const open = near === null ? this.night.value * (1 - (this.hero?.lanterns[0].power.value ?? 0) * 2) : 0; this.look.colour.value += (1.12 - .5 * open - this.look.colour.value) * (this.fresh ? 1 : 1 - Math.exp(-1.4 * dt)); } /* eyes see little colour by starlight */ this.look.white.value.lerp(aim, this.fresh ? 1 : 1 - Math.exp(-1.4 * dt)); this.fresh = false;
  }
  /** How bright a face at least looks by day, whatever stands behind it. */ face = .9; private lamps = 0; private turnOf = 0; private hourWas = -9;
  /** Rooms still waiting for their finish are toned down when seen from a finished one, or they glow through its doorways. */
  private readonly plainRooms = uniform(1);
  private fresh = true;
  /** How bright it is here and, just as much, where one is looking: standing in a sunny doorway should not leave the room ahead black. */
  private dimmed(e: readonly number[]) { const b = this.sim.built.find(q => q.complex.dim && q.roomAt(e[0], e[2], this.sim.groundY + 1)), d = b?.complex.dim; if (!d || !this.hero) return null; this.hero.tint.set(...d.tint); return d.light * (.1 + .9 * Math.min(1, (this.hemi.intensity + this.sun.intensity * .35) / 4.4)); }
  private metered(e: readonly number[]) {
    const h = this.hero, y = e[1] - this.sim.groundY, here = h?.brightness(e[0], y, e[2]) ?? this.dimmed(e); if (!h || here === null) return null; const to = this.camera.getWorldDirection(new THREE.Vector3()), l = Math.hypot(to.x, to.z) || 1, tint = h.tint.clone(), room = this.sim.open(e[0], e[1], e[2], to.x, to.z, 7) - .4; let sum = Math.log(here + 1e-4) * .6, n = .6;
    for (const d of [Math.min(3, room), Math.min(6.5, room)]) { if (d <= .2) continue; const x = e[0] + to.x / l * d, z = e[2] + to.z / l * d; let b = h.brightness(x, y, z); if (b !== null && b > here * 2 && this.sim.built.some(q => { const r = q.roomAt(e[0], e[2], this.sim.groundY + 1); return !!r && r === q.roomAt(x, z, this.sim.groundY + 1); })) b = here * 2; /* the same room, so it is a lamp over there: do not go blind for it */ if (b !== null && b > 1e-4) { sum += Math.log(b + 1e-4); n += 1; tint.addScaledVector(h.tint, .5); } }
    h.tint.copy(tint).multiplyScalar(1 / (.2126 * tint.x + .7152 * tint.y + .0722 * tint.z)); return Math.exp(sum / n);
  }
  snap() { this.adapted = 0; this.fresh = true; }
  private extras: THREE.Group | null = null;
  /** Brings in (or sends away) the stand-in crowd for the speed test. */
  async fill(on: boolean) { if (!this.hero) return; if (on && !this.extras) { this.extras = crowd(this.hero); this.scene.add(this.extras); } if (this.extras) this.extras.visible = on; await this.people?.crowd(on, SPOTS); if (on) this.small(this.scene); }
  /** Resolves when the light for the present hour has arrived. */
  private soft: THREE.MeshBasicNodeMaterial | null = null; private readonly contacts = new Map<Item, THREE.Mesh>();
  /** The soft dark patch where something rests on a table or floor. Without it, things seem to float. */
  private contact({ item, mesh }: { item: Item; mesh: THREE.Object3D }) {
    let c = this.contacts.get(item); if (!c) { if (!this.soft) { const m = this.soft = new THREE.MeshBasicNodeMaterial({ color: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), q = uv().sub(.5).abs().mul(2); m.opacityNode = smoothstep(float(1), float(.38), q.pow(2.6).x.add(q.pow(2.6).y).pow(1 / 2.6)).mul(.5); }
      let w = 0, d = 0; for (const p of item.def.parts) if (p.at[1] - p.size[1] / 2 < .1) { w = Math.max(w, Math.abs(p.at[0]) * 2 + p.size[0]); d = Math.max(d, Math.abs(p.at[2]) * 2 + p.size[2]); } c = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.42, d * 1.42).rotateX(-Math.PI / 2).translate(0, .003, 0), this.soft); this.contacts.set(item, c); this.scene.add(c); }
    const v = item.body.linvel(), up = 1 - 2 * (mesh.quaternion.x ** 2 + mesh.quaternion.z ** 2); c.visible = mesh.visible && this.sim.held?.item !== item && up > .96 && Math.abs(v.y) < .25; if (c.visible) { c.position.copy(mesh.position); c.quaternion.copy(mesh.quaternion); }
  }
  readonly look = { contrast: uniform(1.22), colour: uniform(1.12), light: uniform(1.2), white: uniform(new THREE.Vector3(1, 1, 1)), adapt: .32 };
  /** The film curve is deliberately flat, so depth and colour are put back afterwards: contrast about a middle grey, then a little more colour. */
  private graded(n: unknown) { const c = renderOutput(vec4((n as ReturnType<typeof vec4>).rgb.mul((this.look.white as unknown as ReturnType<typeof vec3>).mul(this.look.light)), 1) as never) as unknown as ReturnType<typeof vec4>, k = this.look.contrast, m = float(.42), v = c.rgb.max(0), s = v.div(m).pow(vec3(k)).mul(m), high = float(1).sub(float(1).sub(v).max(0).div(float(1).sub(m)).pow(vec3(k)).mul(float(1).sub(m))), e = mix(s, high, smoothstep(vec3(m).mul(.96), vec3(m).mul(1.04), v)), l = luminance(e), top = e.r.max(e.g).max(e.b), calm = float(1).sub(smoothstep(float(.74), float(1.04), top).mul(.36)); /* colours pale a little where they are nearly too bright, as on film; sunlit red would glow otherwise */ return vec4(mix(vec3(l.add(top.sub(l).mul(float(1).sub(calm)).mul(.5))), e, (this.look.colour as unknown as ReturnType<typeof float>).mul(calm)).clamp(0, 1), 1); }
  async settled() { await this.hero?.settled(this.sim.hours); await this.house?.settled(); for (let i = 0; i < 100 && this.people?.waiting; i++) await new Promise(r => setTimeout(r, 60)); }
  /** Is a room on either side of this door in sight? */
  private either(l: Leaf) { if (!this.house) return true; const rooms = this.sides.get(l)!; if (!this.house.any(rooms)) return false; const g = this.glimpsed.get(l); if (g && g.left-- > 0) return g.on; const on = this.house.glimpse(rooms, l.hinge[0], 0, l.hinge[1], 2.3, l.width); this.glimpsed.set(l, { on, left: on ? 6 : 2 }); return on; }
  /** Which leaves could be seen when last asked. */ private readonly glimpsed = new Map<Leaf, { on: boolean; left: number }>();
  /** Running totals, for finding out why a picture was late. */
  counts(): Record<string, number> { const r = this.renderer as unknown as { _pipelines: { caches: Map<string, unknown> } | null; info: { memory: Record<string, number> } }, m = r.info.memory, [rooms] = this.house?.share ?? [0]; return { programs: r._pipelines?.caches.size ?? 0, textures: m.textures ?? 0, shapes: m.geometries ?? 0, rooms, reflections: this.hero?.shots ?? 0 }; }
  draw(dt: number) { const t = performance.now(); this.picture(dt); this.spent = performance.now() - t; }
  private picture(dt: number) {
    const { sim, camera } = this, e = sim.eye, l = sim.look; camera.position.set(...e); camera.lookAt(e[0] + l[0], e[1] + l[1], e[2] + l[2]); if (this.hero) { const jump = Math.abs(sim.hours - this.hourWas) > .1; this.hourWas = sim.hours; if (jump) this.still?.stir(); for (const r of this.hero.tend(sim.lamps.lit, dt, jump)) if (!jump) this.hero.stale(this.house?.zones.find(z => z.rooms.has(r))?.id ?? r); } this.light0(sim.hours, dt);
    this.roofs?.update(camera.position); if (ease.phone) this.hero?.nearPots(camera.position); this.house?.update(this.warm, sim.hours, this.lamps); this.house?.grind(sim.people); if (this.house) this.fetchNear(); this.herd?.update(dt, camera.position); this.land?.update(dt, camera); this.garden?.update(dt, camera); if (this.harvest) { if (this.herd) this.harvest.hitch = this.herd.hitch; this.harvest.update(dt, camera); }
    for (const p of this.panels) p.mesh.visible = p.door.t < .015 && !p.door.target && this.either(p.leaf);
    // the solid leaf is a little smaller than its opening so that it never jams; the drawn one fills it
    for (const d of this.doors) { d.mesh.visible = this.either(d.leaf); if (!d.mesh.visible) continue; d.mesh.quaternion.copy(d.leaf.body.rotation() as THREE.Quaternion); d.mesh.scale.x = d.fill; d.mesh.position.set(-.033, 0, 0).applyQuaternion(d.mesh.quaternion); d.mesh.position.x += d.leaf.hinge[0]; d.mesh.position.z += d.leaf.hinge[1]; } this.bar?.update(camera.position);
    const aim = sim.target?.kind === 'item' ? sim.target.item : null;
    for (const i of this.items) { i.mesh.position.copy(i.item.body.translation() as THREE.Vector3); i.mesh.quaternion.copy(i.item.body.rotation() as THREE.Quaternion); const p = i.mesh.position; i.mesh.visible = i.item.body.isEnabled() && (!this.house || sim.held?.item === i.item || this.house.sees(p.x, p.z)); if (i.item.def.food?.bites) i.mesh.scale.setScalar(Table.left(i.item)); this.contact(i); (i.mesh.userData.glow as { value: THREE.Color } | undefined)?.value.set(i.item === aim ? '#6b3d08' : '#000000'); }
    this.people?.update(dt, camera.position, camera.getWorldDirection(this.ahead), (x, z) => !this.house || this.house.sees(x, z), this.warm, this.walls);
    this.table?.update(camera.position, i => !this.house || sim.held?.item === i || this.house.sees(i.body.translation().x, i.body.translation().z), this.walls);
    if (this.ready) this.thin.update(this.scene, camera.position, performance.now()); this.scene.matrixWorldAutoUpdate = false; this.scene.updateMatrixWorld(); // once for the whole picture: its shadows, mirrors and passes all use the same places
    if (this.hero) { this.hero.reflect(this.renderer, this.scene, sim.hours, this.hero.pools.map(p => p.mesh), (e, begun) => this.house ? this.house.prepare(e, begun || !ease.phone && e.hour < 0) : () => {}, this.hurry ? 6 : this.spent < 9 || ++this.held > 40 ? (this.held = 0, 1) : 0);
      // the mirror reuses the last shadows; on the lighter setting shadows are redrawn every second picture
      const s = (this.sun as unknown as { shadow: SunShadow }).shadow; s.autoUpdate = false; this.hero.mirrorPools(this.renderer, this.scene, camera, this.quality === 'full' ? .5 : ease.phone ? .2 : .3); s.autoUpdate = this.quality === 'full' || this.turnOf++ % (ease.phone ? 3 : 2) === 0; }
    const t = performance.now(), undo = this.drillSome() ?? this.rehearseSome(); if (this.pipeline) this.pipeline.render(); else this.renderer.render(this.scene, camera); if (undo) { undo(); const spent = performance.now() - t, rare = t - this.drawn > 400 && spent < 200 /* the page lies in the background and is drawn once in a while: make each picture count */, ms = Math.max(spent, dt * 1000 - 8), most = this.hurry ? 60 : 13; this.few = rare && this.hurry ? Math.min(160, this.few * 2) : ms > most ? Math.max(1, this.few >> 1) : Math.min(this.hurry ? 40 : 6, this.few + 1); } this.drawn = performance.now();
  }
}
