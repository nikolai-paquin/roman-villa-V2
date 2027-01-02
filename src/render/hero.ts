import { squares, thinned } from './veil.ts';
import { ease } from './ease.ts';
import { uniform } from './shared.ts';
import { Alive } from './alive.ts';
import * as THREE from 'three/webgpu';
import { Fn, attribute, billboarding, cameraPosition, cameraViewMatrix, screenUV, cameraWorldMatrix, float, mx_noise_float, time, lights, luminance, mix, normalMap, normalView, normalWorld, normalWorldGeometry, pmremTexture, positionLocal, positionViewDirection, positionWorld, pow4, roughness as roughnessNow, smoothstep, texture as picture, texture3D, transformNormalToView, uniform as each, uv, vec2, vec3, vec4 } from 'three/tsl';
import type { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { pictures } from './ktx.ts';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { HERO_AREA } from '../engine/hero.ts';
import { home } from '../home.ts';
/** The entry, atrium, study and inner garden, which have finer light meters of their own. */
const MAIN: [number, number, number, number][] = [[64.2, 53.5, 5.4, 5.1], [69.3, 50.9, 17, 10.3], [86.2, 52, 7.1, 7.5], [93.2, 46.5, 12.1, 19]];


// Shading nodes are untyped here: their published types cannot follow swizzles through functions.
type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
/** Places in materials that show a plain stand-in until the real picture has arrived. */
const waitingFor = new Map<THREE.Texture, N[]>();
const texture = (t: THREE.Texture, at?: N): N => { const n = (picture as N)(t, at), w = waitingFor.get(t); if (w) { n.mergeable = false; w.push(n); } return n; };
/** A floor of small even stones turns into ripples where each stone is only two or three dots of the screen wide. Before that it fades to the mean colour of its stones. `beat` is how often they repeat across the picture. */
const calmed = (t: THREE.Texture, at: N, beat?: number, laid = 0): N => { const n = texture(t, at); if (!beat) return n; const even = n.level(12), x = at.dFdx().length(), y = at.dFdy().length(); const c = mix(n, even, smoothstep(.1, .22, x.min(y).mul(beat)).max(smoothstep(.165, .4, x.max(y).mul(beat))).mul(.97)) as N; if (!laid) return c; /* no two baskets of stones were quite alike: broad soft patches, and finer ones within them */ const patch = (k: number, by: number) => (mx_noise_float as N)(vec3(at.mul(k), by)); return vec4(c.rgb.mul(patch(1.1, 3).add(patch(3.7, 9).mul(.7)).add(patch(13, 5).mul(.55)).mul(laid).add(1)), c.a); };
/** Things too far off for the soft shade where surfaces meet, which reaches less than a metre: the drawing that works it out leaves this layer out. */
export const AFAR = 4;
export interface Part { name: string; vertices: number; indices: number; lo: number[]; span: number; v: [number, number]; i: [number, number] }
interface RoomFile { parts: Part[]; troughs: number[][]; columns: number[][]; lamps: [number, number][]; loose: string[] }
interface PlantFile { parts: Part[]; put: { part: string; at: [number, number, number]; turn: number; scale: [number, number, number] }[] }
interface LightFile { grid: { x: number; y: number; z: number; nx: number; ny: number; nz: number; sx: number; sy: number; sz: number }; times: { hour: number; sun: number[]; sky: number[] }[]; order: string[] }

/** How each surface behaves. `bump` names the texture its relief comes from, with how often that repeats across the art. */
const LOOK: Record<string, { bump?: string; repeat?: [number, number]; rough?: number; relief?: number; metal?: number; /** How much a loose piece of it mirrors its surroundings. */ shine?: number; /** Colours its picture, where that came out too grey. */ tone?: [number, number, number]; /** How often its small even stones repeat across the picture, where they would turn into ripples in the distance. */ beat?: number }> = {
  fresco_atrium: { bump: 'stucco', repeat: [2.73, 3.42], rough: .72, relief: .55 }, fresco_study: { bump: 'stucco', repeat: [2.73, 3.42], rough: .72, relief: .55 }, fresco_upper: { bump: 'stucco', repeat: [2.73, 1.82], rough: .85, relief: .6 }, fresco_garden: { bump: 'stucco', repeat: [2.8, 2.8], rough: .8, relief: .55 },
  ...Object.fromEntries(['dining', 'library', 'lady', 'owner', 'children', 'hall'].map(n => ['fresco_' + n, { bump: 'stucco', repeat: [2.67, 2.67] as [number, number], rough: .74, relief: .55 }])), fresco_bath: { bump: 'stucco', repeat: [2.67, 2], rough: .6, relief: .5 }, fresco_shrine: { bump: 'stucco', repeat: [.35, .41], rough: .85, relief: .45 }, fresco_court: { bump: 'stucco', repeat: [4.97, 2.13], rough: .8, relief: .55 }, fresco_frieze: { bump: 'stucco', repeat: [5.95, 2.6], rough: .74, relief: .55 }, fresco_aviary: { bump: 'stucco', repeat: [1.775, 2.13], rough: .8, relief: .55 }, winds: { bump: 'stucco', repeat: [1.27, 1.27], rough: .8, relief: .35 },
  mosaic_sea: { rough: .55 }, mosaic_wave: { rough: .6 }, sectile: { rough: .9 }, limewash: { rough: 1 },
  mosaic_white: { rough: .8, beat: 66 }, mosaic_border: { rough: .8 }, floor_cubes: { rough: .75 }, marble: { rough: 1.15, relief: .4 }, bronze: { metal: 1 },
  loam: { rough: 1.5, tone: [.98, .97, .84] }, duff: { tone: [1.08, .95, .76] },
  lawn: { rough: 1.2, tone: [1.02, 1.12, .52] },
  grapeskin: { rough: 1.7, shine: .3 }, grapes: { rough: 1.3, shine: .5 }, must: { rough: 1.15, shine: .7 }, tiles: { rough: 1.1 }, mud: { rough: 1.1 }, trackway: { rough: 1.1 }, fieldstone: { rough: 1.1 },
};
/** Large pictures seen only inside the house, or in its inner garden: fetched as soon as the visitor can walk, with the average colour of each to stand in for it. */
const INDOORS: Record<string, [number, number, number]> = { fresco_atrium: [128, 62, 44], fresco_garden: [98, 116, 104], fresco_study: [70, 44, 38], fresco_upper: [186, 164, 132], mosaic_white: [196, 186, 166], mosaic_border: [150, 142, 128], floor_cubes: [150, 134, 116], gravel: [164, 148, 122], cocciopesto: [172, 122, 98] };
/** Surfaces first used in the rooms that arrive later. The older ones are in the first download. */
const LATER = new Set(['fresco_shrine', 'fresco_dining', 'fresco_library', 'fresco_lady', 'fresco_owner', 'fresco_children', 'fresco_hall', 'fresco_bath', 'fresco_court', 'fresco_frieze', 'limewash', 'clay', 'brick', 'dirt', 'herringbone', 'wool', 'sacking', 'leather', 'straw', 'sectile', 'mosaic_sea', 'mosaic_wave', 'mud', 'trackway', 'fieldstone', 'oldwood', 'planks', 'cobbles', 'bark', 'thatch', 'must', 'grapeskin', 'grapes', 'tiles', 'net', 'fresco_aviary', 'winds', 'lawn', 'loam', 'duff', 'walk', 'grain']);
/** The coarser light meters that cover the whole house. In the picture they lie behind the fine ones of the main rooms. */
interface Wide { packed?: number; x: number; y: number; z: number; nx: number; ny: number; nz: number; sx: number; sy: number; sz: number }
export interface Slot { a: N; b: N; lamps: N; blend: N; power: N }
/** Reflections are captured from the middle of each room and stretched to its walls. */
const MIRRORS = [{ id: 'atrium', at: [77.65, 2.2, 58.9], lo: [69.45, 0, 50.9], hi: [85.85, 7.7, 61.2] }, { id: 'study', at: [89.2, 1.9, 56.6], lo: [86.3, 0, 52], hi: [92.8, 5, 59.5] }, { id: 'garden', at: [99.25, 1.9, 60.6], lo: [93.25, 0, 46.5], hi: [105.25, 6.2, 65.5] }] as const;

/** Rooms with no lamps of their own, lit by those next door. */
const LENT: Record<string, string> = { entry: 'atrium', tablinum: 'atrium', peristyle: 'atrium', serving: 'dining' };
/** Light meters kept small: all the brightnesses as half floats, then for each its lean to three sides as a share of it. */
const spread = (b: ArrayBuffer) => { const n = b.byteLength / 5, level = halves(new Uint16Array(b, 0, n)), lean = new Int8Array(b, n * 2), f = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const l = f[i * 4] = level[i]; for (let k = 0; k < 3; k++) f[i * 4 + 1 + k] = l * lean[i * 3 + k] * 3 / 127; } return f; };
const halves = (h: Uint16Array) => { const f = new Float32Array(h.length); for (let i = 0; i < h.length; i++) f[i] = THREE.DataUtils.fromHalfFloat(h[i]); return f; };
const shown = (o: THREE.Object3D | null) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
export class RoomReflection extends (THREE as N).LightingNode { readonly light: N; constructor(light: N) { super(); this.light = light; } setup(b: N) { b.context.radiance.addAssign(this.light); } }

export class Hero {
  readonly group = new THREE.Group(); readonly room: RoomFile; readonly info: LightFile; readonly loose = new Map<string, { material: string; geometry: THREE.BufferGeometry }[]>();
  /** Shade is far darker than sunlight in truth. Eyes even that out; so does this curve: seen = gain × true ^ curve. */
  readonly tune = { gain: uniform(1.83), curve: uniform(.72), spec: uniform(1), relief: uniform(1) };
  readonly loader: KTX2Loader; private readonly tex = new Map<string, THREE.Texture>(); private readonly maps = new Map<string, THREE.Texture>(); private readonly waiting = new Map<string, Promise<void>>(); private readonly base: string;
  private readonly blend = uniform(0); readonly lampPower = uniform(0); private readonly black: THREE.DataTexture; private readonly slots: Record<'A' | 'B', Slot>;
  private readonly probes: Float32Array; private readonly grid: THREE.Data3DTexture[]; private readonly gridNow: Float32Array; private gridKey = ''; private readonly atlas: [number, number, number];
  private wide: Wide | null = null; private wideProbes: Float32Array | null = null; private wideNow = new Float32Array(0); private readonly wideOn = uniform(0); private readonly wideAt = { lo: uniform(new THREE.Vector3()), step: uniform(new THREE.Vector3(1, 1, 1)), top: uniform(new THREE.Vector3(1, 1, 1)) };
  private readonly env: { id: string; at: readonly number[]; use?: (t: THREE.Texture) => void; nodes: N[]; target: THREE.RenderTarget | null; hour: number }[] = []; private pmrem: N = null; readonly light: N; private readonly materials = new Map<string, THREE.MeshStandardNodeMaterial>();
  readonly outside = { sky: uniform(new THREE.Color()), ground: uniform(new THREE.Color()) }; private daylight: N = float(1); private readonly lamplit = uniform(0);

  static async load(renderer: THREE.WebGPURenderer, sun: THREE.Light, hours: number, base = home + '/proof/room/') {
    const loader = pictures(renderer); await MeshoptDecoder.ready;
    const [plants, plantBin, room, light, bin, probes] = await Promise.all([fetch(base + 'plants.json').then(r => r.json()) as Promise<PlantFile>, fetch(base + 'plants.bin').then(r => r.arrayBuffer()), fetch(base + 'room.json').then(r => r.json()), fetch(base + 'light.json').then(r => r.json()), fetch(base + 'room.bin').then(r => r.arrayBuffer()), fetch(base + 'probes.bin').then(r => r.arrayBuffer())]);
    const h = new Hero(loader, sun, base, room, light, halves(new Uint16Array(probes))); const used = new Set((room as RoomFile).parts.map(p => p.name.split('__')[1]));
    for (const m of used) if (INDOORS[m]) { h.standIn(m, 'c'); if (!LOOK[m]?.bump) h.standIn(m, 'n'); }
    await Promise.all([...[...used].filter(m => !INDOORS[m]).flatMap(m => [h.surface(m, 'c'), LOOK[m]?.bump ? null : h.surface(m, 'n')]), h.surface('leaves', 'c')]); h.build(new Uint8Array(bin)); h.planting = [plants, new Uint8Array(plantBin)]; return h;
  }
  private constructor(loader: KTX2Loader, sun: THREE.Light, base: string, room: RoomFile, info: LightFile, probes: Float32Array) {
    this.loader = loader; this.base = base; this.room = room; this.info = info; this.probes = probes; this.light = (lights as N)([sun]); this.near = (lights as N)([sun, ...this.lanterns.map(l => l.light)]);
    this.black = new THREE.DataTexture(new Uint16Array(4), 1, 1, THREE.RGBAFormat, THREE.HalfFloatType); this.black.needsUpdate = true;
    // three.js ties together texture slots that hold the same picture when a material is built; these must stay separate, because they change separately.
    this.slots = { A: this.slot(this.blend, this.lampPower), B: this.slot(this.blend, this.lampPower) };
    const g = info.grid, n = g.nx * g.ny * g.nz, [W, D, H] = this.atlas = [Math.max(g.nx, 108), g.nz + 60, g.ny]; this.gridNow = new Float32Array(n * 12);
    this.grid = [0, 1, 2].map(() => { const t = new THREE.Data3DTexture(new Uint16Array(W * D * H * 4), W, D, H); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; });
    for (const m of MIRRORS) this.env.push({ id: m.id, at: m.at, nodes: [], target: null, hour: -99 });
  }

  /** Three pictures of baked light that change by themselves: the hour before, the hour after, and the lamps. */
  slot(blend: N = uniform(0), power: N = uniform(0)): Slot { const own = () => { const t = texture(this.black, uv(1)) as N; t.mergeable = false; return t; }; return { a: own(), b: own(), lamps: own(), blend, power }; }

  // ---- loading
  private readonly asked = new Map<string, Promise<void>>();
  /** Fetches a surface's pictures once, whoever asks. */
  need(m: string): Promise<void> { let p = this.asked.get(m); if (!p) { const b = LOOK[m]?.bump, base = LATER.has(m) ? home + '/house/tex/' : this.base; p = Promise.all([this.has(m) || this.tex.has(m + '_c') ? null : this.surface(m, 'c', base), b ? (this.tex.has(b + '_n') ? null : this.surface(b, 'n', LATER.has(b) ? home + '/house/tex/' : this.base)) : this.tex.has(m + '_n') ? null : this.surface(m, 'n', base)]).then(() => {}); this.asked.set(m, p); } return p; }
  /** More loose pieces, such as door leaves of other sizes, from a file of their own. */
  async more(base: string) { const r = await fetch(base + 'room.json'); if (!r.ok || !r.headers.get('content-type')?.includes('json')) return; const file = await r.json() as { parts: Part[] }, [bin] = await Promise.all([fetch(base + 'room.bin').then(q => q.arrayBuffer()), ...[...new Set(file.parts.map(p => p.name.split('__')[1]))].map(m => this.need(m))]), bytes = new Uint8Array(bin); for (const p of file.parts) { const [where, what] = p.name.split('__'), k = where.slice(6); (this.loose.get(k) ?? this.loose.set(k, []).get(k)!).push({ material: what, geometry: this.unpack(p, bytes) }); } }
  /** Light meters for the whole house, for whatever moves about outside the main rooms. */
  async widen(base = home + '/house/') { const r = await fetch(base + 'meters.json'); if (!r.ok || !r.headers.get('content-type')?.includes('json')) return; const j = await r.json() as Wide, b = await fetch(base + 'meters.bin').then(r => r.arrayBuffer()); this.wideProbes = j.packed ? spread(b) : halves(new Uint16Array(b)); this.wide = j; this.wideNow = new Float32Array(j.nx * j.ny * j.nz * 12); this.wideAt.lo.value.set(j.x, j.y, j.z); this.wideAt.step.value.set(j.sx, j.sy, j.sz); this.wideAt.top.value.set(j.nx - 1, j.ny - 1, j.nz - 1); this.gridKey = ''; }
  private readonly late: [string, 'c' | 'n'][] = []; private inside: Promise<void> | null = null; private awaited = true;
  private standIn(m: string, k: 'c' | 'n') { const t = new THREE.DataTexture(new Uint8Array(k === 'c' ? [...INDOORS[m], 255] : [128, 128, 200, 255]), 1, 1); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = k === 'c' ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true; waitingFor.set(t, []); this.tex.set(`${m}_${k}`, t); this.late.push([m, k]); }
  /** The pictures and the baked light of the main rooms, which nobody can see from the road. */
  indoors(hours: number): Promise<void> {
    return this.inside ??= Promise.all([this.lightMaps(((q: { a: string; b: string; w: number }) => q.w < .5 ? q.a : q.b)(this.slotsAt(hours))), ...this.late.map(async ([m, k]) => { const plain = this.tex.get(`${m}_${k}`)!; await this.surface(m, k); const real = this.tex.get(`${m}_${k}`)!; for (const n of waitingFor.get(plain) ?? []) n.value = real; waitingFor.delete(plain); })]).then(() => { this.awaited = false; });
  }
  private async surface(m: string, k: 'c' | 'n', base = this.base) { const t = await this.loader.loadAsync(`${base}${m}_${k}.ktx2`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = k === 'c' ? 8 : 4; t.colorSpace = k === 'c' ? THREE.SRGBColorSpace : THREE.NoColorSpace; this.tex.set(`${m}_${k}`, t); }
  private lightMaps(step: string) {
    let p = this.waiting.get(step); if (!p) { p = Promise.all((['A', 'B'] as const).map(async a => { const t = await this.loader.loadAsync(`${this.base}light_${step}_${a}.ktx2`); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 2; this.maps.set(`${step}_${a}`, t); })).then(() => {}); this.waiting.set(step, p); } return p;
  }
  get steps() { return this.info.order; }
  private ready(step: string) { return this.maps.has(step + '_A') && this.maps.has(step + '_B'); }
  /** The two baked moments either side of an hour, and how far between them it is. */
  slotsAt(hours: number) { const t = this.info.times, k = [{ s: 'night', h: 5.75 }, ...t.map((q, i) => ({ s: 't' + i, h: q.hour })), { s: 'night', h: 18.05 }]; if (hours <= k[0].h || hours >= k[k.length - 1].h) return { a: 'night', b: 'night', w: 0 }; const i = k.findIndex(q => q.h > hours) - 1; return { a: k[i].s, b: k[i + 1].s, w: (hours - k[i].h) / (k[i + 1].h - k[i].h) }; }
  sunAt(hours: number, out: THREE.Color) { const t = this.info.times, k = [{ h: 6.25, c: [0, 0, 0] }, ...t.map(q => ({ h: q.hour, c: q.sun })), { h: 17.62, c: [0, 0, 0] }]; if (hours <= k[0].h || hours >= k[k.length - 1].h) return out.setRGB(0, 0, 0); const i = k.findIndex(q => q.h > hours) - 1, w = (hours - k[i].h) / (k[i + 1].h - k[i].h); return out.setRGB(...([0, 1, 2].map(c => k[i].c[c] * (1 - w) + k[i + 1].c[c] * w) as [number, number, number])); }

  // ---- shading
  seen(e: N): N { const l = (luminance as N)(e).max(1e-5), cold = e.z.sub(e.x).div(l).mul(.95).clamp(0, 1).mul((this.dark as N).oneMinus().mul(.6).add(.16)); // open shade is lit by blue sky alone, which the eye takes for white by day: without this, grey stone and dark soil turn blue there. Moonlight stays blue
    return mix(e, vec3(1.03, 1, .96).mul(l), cold).mul(l.pow(this.tune.curve.sub(1))).mul(this.tune.gain); }
  /** True light arriving at a point from all sides facing `n`, from the grid of baked light meters. */
  meter(p: N, n: N, wide = false): N { return this.facing(this.readAt(p, wide), n); }
  /** What the meters say at a point, before anyone asks which way: read once, it serves every question about that point. */
  private readAt(p: N, wide = false): N[] { const g = this.info.grid, [W, D, H] = this.atlas, w = this.wideAt, q = wide ? p.sub(w.lo).div(w.step).clamp(vec3(0), w.top) : p.sub(vec3(g.x, g.y, g.z)).div(vec3(g.sx, g.sy, g.sz)).clamp(vec3(0), vec3(g.nx - 1, g.ny - 1, g.nz - 1)), c = vec3(q.x.add(.5).div(W), q.z.add(.5 + (wide ? g.nz : 0)).div(D), q.y.add(.5).div(H)).toVar(); return this.grid.map(t => (texture3D as N)(t, c).toVar()); }
  private facing(v: N[], n: N): N { const d = vec4(1, n), s = v.map(q => q.dot(d).max(q.x.mul(.34))); /* turned away from a bright doorway, average less difference would fall to nothing */ return vec3(s[0], s[1], s[2]); }
  /** What a room's walls send back towards the eye off a surface. `boxed` lines the picture up with the walls, for surfaces that never move. */
  private mirror(i: number, boxed: boolean): N {
    const m = MIRRORS[i], half = vec3(...m.lo.map((l, k) => (m.hi[k] - l) / 2) as [number, number, number]), mid = vec3(...m.lo.map((l, k) => (m.hi[k] + l) / 2) as [number, number, number]);
    const dir = Fn(() => { const v = (positionViewDirection as N).negate().reflect(normalView), d = (pow4 as N)(roughnessNow).mix(v, normalView).normalize().transformDirection(cameraWorldMatrix).toConst(); if (!boxed) return d;
      const s = d.abs().max(1e-4).mul(d.step(0).mul(-2).add(1)).toConst(), t = mid.add(half.mul(s.sign())).sub(positionWorld).div(s), k = t.x.min(t.y).min(t.z).max(0); return (positionWorld as N).add(d.mul(k)).sub(vec3(...m.at)); })();
    const n = (pmremTexture as N)(this.env[i].target!.texture, dir, roughnessNow); this.env[i].nodes.push(n); return vec3(n);
  }
  private reflection(room: 'A' | 'B'): N { return (room === 'B' ? this.mirror(2, true) : mix(this.mirror(0, true), this.mirror(1, true), smoothstep(85.9, 86.2, (positionWorld as N).x)) as N).mul(this.tune.spec); }
  /** The picture for things standing in whichever later room the visitor is in or looking into. */
  readonly around: N[] = []; /** How bright it is where the nearest reflection was taken. */ readonly aroundLevel = uniform(.1); /** 1 when it was taken in the open, whose sky must not shine in the dark rooms beside it. */ readonly aroundOpen = uniform(0);
  /** A wing has one picture of its surroundings. A spot brighter or darker than where that was taken reflects more or less. */
  private compared(level: N, open: N = float(0)): N { const p = (positionWorld as N).add((normalWorldGeometry as N).mul(.25)); const k = (luminance as N)(this.meter(p, vec3(0), true)).div(level.max(.004)).clamp(.02, 5); return mix(this.daylight, k.max(k.pow(open.mul(.8).add(.2))), this.housed(p)); /* darker spots lose little: polished metal still shows the bright doorway */ }
  private inMain(soft = .3, p: N = positionWorld): N { return MAIN.map(([x, z, w, d]) => smoothstep(x - soft, x, p.x).mul(smoothstep(x + w + soft, x + w, p.x)).mul(smoothstep(z - soft, z, p.z)).mul(smoothstep(z + d + soft, z + d, p.z)) as N).reduce((a, b) => a.max(b)); }
  /** Which way a mirror picture is looked up for a surface, blurred by its roughness. */
  sideways(): N { return Fn(() => { const v = (positionViewDirection as N).negate().reflect(normalView); return (pow4 as N)(roughnessNow).mix(v, normalView).normalize().transformDirection(cameraWorldMatrix); })(); }
  private reflectionAround(): N { const x = (positionWorld as N).x, own = (pmremTexture as N)(this.around[0]?.value ?? this.env[0].target!.texture, this.sideways(), roughnessNow); this.around.push(own); const inside = mix(vec3(own).mul(this.compared(this.aroundLevel, this.aroundOpen)), this.reflectionMain(x), this.inMain()), up = this.sideways().y as N; return mix(mix(this.outside.ground.mul(.7), this.outside.sky.mul(up.max(0).mul(-.5).add(1.3)), smoothstep(-.12, .16, up)).mul(this.daylight), inside, this.housed()); }
  /** 1 inside the house and the farm wing, where the light meters stand; 0 in the gardens and fields. */
  /** 1 within the house and yard, 0 outside. It changes inside the walls' own thickness, or lamplight would shine out through their feet. */
  private housed(p: N = positionWorld): N { const w = this.wideAt, far = w.lo.add(w.top.mul(w.step)); return this.inMain(.3, p).max(smoothstep(w.lo.x, w.lo.x.add(.4), p.x).mul(smoothstep(far.x.add(.4), far.x, p.x)).mul(smoothstep(w.lo.z.sub(.4), w.lo.z, p.z)).mul(smoothstep(far.z.add(.2), far.z.sub(.2), p.z)).mul(this.wideOn)); }
  private reflectionMain(x: N): N { return (mix(mix(this.mirror(0, false), this.mirror(1, false), smoothstep(85.9, 86.2, x)), this.mirror(2, false), smoothstep(92.9, 93.2, x)) as N).mul(this.tune.spec); }
  private material(room: 'A' | 'B', name: string) { return this.surfaced(room, name, this.slots[room], () => this.reflection(room)); }
  /** A fixed surface of a finished room: its picture and relief, the baked light of its place, and the room's reflection. */
  surfaced(place: string, name: string, s: Slot, mirror: () => N, wide = false, level: N | null = null) {
    const key = `${place}__${name}`, had = this.materials.get(key); if (had) return had; const look = LOOK[name] ?? {}, c = this.tex.get(name + '_c')!, b = this.tex.get((look.bump ?? name) + '_n')!, m = new THREE.MeshStandardNodeMaterial();
    const raw = calmed(b, look.repeat ? uv().mul(vec2(...look.repeat)) : uv(), look.beat) as N, xy = raw.xy.mul(2).sub(1), t = (attribute as N)('tint', 'vec3');
    m.colorNode = (calmed(c, uv(), look.beat, .13) as N).rgb.mul(t.mul(t).mul(1.6)).mul(vec3(...(look.tone ?? [1, 1, 1]))); m.normalNode = (normalMap as N)(vec3(raw.xy, xy.dot(xy).oneMinus().max(.02).sqrt().mul(.5).add(.5)), vec2(this.tune.relief.mul(look.relief ?? 1))); m.roughnessNode = raw.z.mul(look.rough ?? 1).clamp(.06, 1); m.metalness = look.metal ?? 0; m.lightsNode = this.light; (m as N).reads = s;
    const flat = (mix(s.a, s.b, s.blend) as N).rgb.add(s.lamps.rgb.mul(s.power).mul(this.roomGlow)) as N, p = (positionWorld as N).add((normalWorldGeometry as N).mul(.25));
    const read = this.readAt(p, wide), ahead = this.facing(read, normalWorldGeometry).toVar(), turn = (luminance as N)(this.facing(read, normalWorld)).add(1e-4).div((luminance as N)(ahead).add(1e-4)).clamp(.35, 1.9); const e = flat.mul(turn).toVar();
    m.lightMapNode = this.seen(e).add(this.carried(positionWorld as N, normalWorld as N)); const bright = (luminance as N)(this.seen(flat)).div((luminance as N)(this.seen(ahead)).add(.02)).clamp(look.metal ? .45 : .1, 1).pow(look.metal ? .6 : 1.6); (m as N).setupEnvironment = () => new RoomReflection(mirror().mul(look.metal && level && place !== 'granary' /* it stands beyond the meters, and its picture is taken within */ ? this.compared(level) : level && /^(yard|cells|barns)$/.test(place) ? (luminance as N)(ahead).div(level.max(.004)).clamp(0, 1) /* one picture serves the open yard and the dark rooms off it, which must not shine with its sky */ : float(1)).mul(bright).mul(look.metal ? 1.7 : wide && /fresco|limewash|stucco/.test(name) ? .2 : name === 'must' ? .06 : /^(loam|mud|duff|grapeskin|grapes)$/.test(name) ? .1 : /^(dirt|trackway|straw|lawn)$/.test(name) ? .3 : 1 /* earth is full of holes and mirrors next to nothing: with more, dark soil in the shade shows the blue of the sky and not its own brown */)); if (name === 'net') { m.transparent = true; m.depthWrite = false; m.forceSinglePass = true; m.opacityNode = (texture(c, uv()) as N).a.mul(1.15).clamp(0, 1); } if (/^(linen|wool|sacking|leather|straw|net)$/.test(name)) m.side = THREE.DoubleSide; else m.shadowSide = name === 'wood_fine' ? THREE.BackSide : THREE.FrontSide; /* walls cast from their faces so no sun creeps in; furniture from its undersides so it does not shade itself */ this.materials.set(key, m); return m;
  }
  /** Lanterns that hang on the outer wall, each with the x behind which the meters take over. The open land has no meters, and whoever stood guard under one would be pitch black. */
  private readonly hung = [[29.66, 2.37, 53.62], [29.66, 2.37, 58.38]].map(q => vec3(q[0], q[1], q[2])); private readonly hungPower = uniform(0);
  private hanging(): N { const p = positionWorld as N, n = normalWorld as N; return this.hung.map(l => { const to = (l as N).sub(p), d2 = to.dot(to).add(.05), d = d2.sqrt(); return n.dot(to.div(d)).max(0).mul(.72).add(.28) /* the pale wall behind them throws much of it back */.div(d2.add(.5)).mul(smoothstep(11, 5, d)) as N; }).reduce((a, b) => a.add(b)).mul(vec3(1, .44, .14)).mul(this.hungPower).mul(smoothstep(30.3, 29.95, p.x)); }
  /** Light for things that move: from the meters inside the finished rooms, and the plain sky light anywhere else. `reach` is how far in front of the surface the light is read: a door hangs on one side of a thick wall, and its other face belongs to the room beyond. */
  ambient(even = 0, reach = .12): N {
    const n = normalWorld as N, p = reach > .2 ? (positionWorld as N).add((normalWorldGeometry as N).mul(reach)) : positionWorld as N, main = this.inMain(.3, p), w = this.wideAt, far = w.lo.add(w.top.mul(w.step)), house = smoothstep(w.lo.x, w.lo.x.add(.4), p.x).mul(smoothstep(far.x.add(.4), far.x, p.x)).mul(smoothstep(w.lo.z.sub(.4), w.lo.z, p.z)).mul(smoothstep(far.z.add(.2), far.z.sub(.2), p.z)).mul(this.wideOn), inside = main.max(house), at = reach > .2 ? p : p.add(n.mul(reach)), up = even ? n.mul(1 - even * .5) : n;
    const own = this.seen(mix(this.meter(at, up, true), this.meter(at, up), main)), plain = mix(vec3(1), vec3(1.42, .92, .5), this.lamplit), room = even ? mix(own, plain.mul(own.dot(vec3(.2126, .7152, .0722))), even) : own; // `even` keeps strong bounced colours from painting skin and cloth, but lamps stay warm
    return mix(mix(this.outside.ground, this.outside.sky, n.y.mul(.5).add(.5)).mul(this.daylight), room, inside);
  }
  /** Lights that move about: the nearest lantern someone carries, and the nearest lit lamp that can be picked up. On people, loose things and the ground they are ordinary lights; the finished rooms' walls reckon with them in `carried`. */
  readonly lanterns = [0, 1].map(() => ({ light: new THREE.PointLight('#ff9c4a', 0, 9, 2), at: uniform(new THREE.Vector3(0, -99, 0)), power: uniform(0), /** The walls of the room it is in. */ room: uniform(new THREE.Vector4(-1e4, -1e4, 1e4, 1e4)) })); private readonly near: N;
  /** Lamplight from the hand on a wall or floor: most where it faces the flame, a little everywhere from what the room sends back, and hardly any through a wall. */
  private carried(p: N, n: N): N {
    return this.lanterns.map(l => { const to = (l.at as N).sub(p), d2 = to.dot(to).add(.012), d = d2.sqrt(), face = n.dot(to.div(d)).max(0).mul(.84).add(.16), r = l.room as N, out = r.x.sub(p.x).max(p.x.sub(r.z)).max(r.y.sub(p.z)).max(p.z.sub(r.w)), here = smoothstep(.75, .15, out).mul(.93).add(.07); return vec3(1, .335, .068).mul(l.power).mul(face).div(d2).mul(smoothstep(9, 5, d)).mul(here) as N; }).reduce((a, b) => a.add(b));
  }
  /** How brightly each room's own lamps burn, 0 to 1, easing as they are lit and put out. */
  private readonly glows = new Map<string, number>(); private glowStep = 0;
  glow(room: string | undefined) { return room === undefined ? 1 : this.glows.get(LENT[room] ?? room) ?? 1; }
  /** The room a surface belongs to decides which lamps light it. */
  private readonly roomGlow = (each(1) as N).onObjectUpdate(({ object }: { object: THREE.Object3D }) => this.glow(object.userData.room as string | undefined));
  /** Follows the household's lamps. Returns the rooms whose lamps have just finished changing. */
  tend(rooms: ReadonlyMap<string, boolean>, dt: number, now = false): string[] {
    const done: string[] = []; for (const [r, on] of rooms) { const want = on ? 1 : 0, was = this.glows.get(r); if (was === want) continue; const v = was === undefined || now ? want : want > was ? Math.min(1, was + dt / .7) : Math.max(0, was - dt / .35); this.glows.set(r, v); if (v === want || Math.floor(v * 3) !== Math.floor((was ?? -1) * 3)) this.glowStep++; if (v === want) done.push(r); } return done;
  }
  /** Takes a new picture of a room's reflections at the next chance. */
  /** Has every place had its reflections photographed at least once? */
  taken(counts: (id: string) => boolean) { return this.env.every(e => e.hour >= 0 || !counts(e.id)); }
  stale(id: string) { for (const e of this.env) if (e.id === id) e.hour = -99; }
  /** Which room each upright row of light meters stands in, worked out once. */
  roomAt: ((x: number, z: number) => string | null) | null = null; private readonly rows = new Map<object, string[][]>();
  private row(g: { nx: number; nz: number; x: number; z: number; sx: number; sz: number }) { let r = this.rows.get(g); if (!r && this.roomAt) { const f = this.roomAt; r = []; for (let j = 0; j < g.nz; j++) for (let i = 0; i < g.nx; i++) { const x = g.x + i * g.sx, z = g.z + j * g.sz, own = f(x, z); r.push(own ? [own] : [...new Set([[.45, 0], [-.45, 0], [0, .45], [0, -.45]].map(([a, b]) => f(x + a, z + b)).filter((q): q is string => !!q))]); } /* inside a wall: whichever rooms are on its two sides */ this.rows.set(g, r); } return r; }
 private horn: THREE.MeshStandardNodeMaterial | null = null;
  /** `which` is 0 for somebody's lantern and 1 for a loose lamp. `room` gives the walls that hold its light in, or null out of doors. */
  glimmer(which: 0 | 1, at: THREE.Vector3 | null, room: readonly [number, number, number, number] | null = null, strong = .16) {
    const l = this.lanterns[which], s = performance.now() / 1000 + which * 3.7, want = at ? strong * (1 + .07 * Math.sin(s * 8.3) * Math.sin(s * 2.1)) : 0; if (at) { if (l.at.value.distanceToSquared(at) > 9) l.light.intensity = 0; l.at.value.copy(at); l.light.position.copy(at); const r = l.room.value; if (room) r.set(room[0], room[1], room[0] + room[2], room[1] + room[3]); else r.set(-1e4, -1e4, 1e4, 1e4); }
    l.light.intensity += (want - l.light.intensity) * .12; if (!at && l.light.intensity < .002) l.light.intensity = 0; l.power.value = l.light.intensity;
  }
  /** Lights a lantern: its horn panes glow round the little lamp inside, and the air around it a little. */
  kindle(o: THREE.Object3D, panes: THREE.Mesh) {
    if (!this.horn) { const m = this.horn = new THREE.MeshStandardNodeMaterial(), y = (positionLocal as N).y; m.colorNode = vec3(.42, .3, .15); m.roughness = .55; m.emissiveNode = mix(vec3(.9, .3, .06), vec3(1, .5, .15), y.add(.3).div(.05).pow(2).negate().exp()).mul(y.add(.3).div(.075).pow(2).negate().exp().mul(.2).add(.04)); this.movable(m); }
    panes.material = this.horn; const [, halo] = this.flame(0, -.3, 0, true); o.add(halo);
  }
  setDaylight(n: N) { this.daylight = n; }
  /** Prepares any material for something that moves about. */
  /** How much brighter leaves and open land stand at night than the starlight on them would make them: 0 by day, 1 at night. */
  readonly dark = uniform(0);
  /** Light for plants and land. Dark things out of doors would be plain black after sunset; an eye used to the night still makes them out. */
  open<T extends THREE.MeshStandardNodeMaterial>(m: T, shine = 1, lift = 2.6): T { this.movable(m, shine); (m as N).lightMapNode = this.ambient().mul((this.dark as N).mul(lift).add(1)).add(this.hanging()); return m; }
  /** The picture of a room's surroundings is taken from its middle. `local` is how far a shiny thing takes its tint from the light where it stands instead: grey iron in a lamplit doorway would otherwise shine blue with a sky it hardly sees. */
  movable<T extends THREE.MeshStandardNodeMaterial>(m: T, shine: number | N = 1, even = 0, reach = .12, local = 0): T { m.lightsNode = this.near; const here = m.lightMapNode = this.ambient(even, reach).add(this.hanging()); (m as N).setupEnvironment = () => { const all: N = this.reflectionAround().mul(shine); if (!local) return new RoomReflection(all); const r: N = vec3(all).toVar(), tint: N = vec3(here as N).div((luminance as N)(here).max(.002)).clamp(0, 2.2); return new RoomReflection(mix(r, tint.mul((luminance as N)(r)), local)); }; return m; }
  /** The least light a person is seen by, measured against how far the eye has opened (view.ts). An eye that knows a face makes it out even against a bright window, where a camera would show a black shape. */
  readonly enough = uniform(0);
  /** A person's own light with that much added where it is missing, a little more of it on what is turned to the one who looks. */
  kindly(light: N): N { const l = vec3(light).toVar(), y = (luminance as N)(l).max(.0005).toVar(), at = (cameraPosition as N).sub(positionWorld).normalize().add(vec3(0, .45, 0)).normalize(), w = (this.enough as N).mul((normalWorld as N).dot(at).mul(.5).add(.5).mul(.85).add(.15)).toVar(), own = l.div(y); return mix(own, own.mul(.5).add(vec3(.53, .49, .455)), w.div(w.add(y))).mul(y.mul(y).add(w.mul(w)).sqrt()); }
  has(name: string) { return this.tex.has(name + '_c') && this.tex.has(name + '_n'); }
  picture(name: string) { return this.tex.get(name)!; }
  private silvery: THREE.MeshStandardNodeMaterial | null = null; /** Polished silver, a little worn: the good cups. */
  silver() { if (this.silvery) return this.silvery; const m = this.silvery = new THREE.MeshStandardNodeMaterial(), t = (attribute as N)('tint', 'vec3'), wear = (texture(this.tex.get('marble_c')!, uv()) as N).g; m.colorNode = t.mul(t).mul(1.5).clamp(.12, 1).mul(vec3(.96, .93, .87)).mul(wear.mul(.35).add(.68)); m.roughnessNode = wear.oneMinus().mul(.3).add(.24); m.metalness = .94; this.movable(m, 1.15); return m; }
  /** Wine as it runs from a jug into a cup, seen from outside: a dark red thread. */
  thread() { const g = new THREE.CylinderGeometry(.0026, .0019, .075, 7).translate(0, -.0375, 0); if (this.red) return new THREE.Mesh(g, this.red); const m = this.red = new THREE.MeshStandardNodeMaterial(); m.colorNode = vec3(.17, .012, .022); m.roughness = .16; this.movable(m); return new THREE.Mesh(g, m); }
  private red: THREE.MeshStandardNodeMaterial | null = null;
  looseMaterial(name: string, reach = .12) { const key = `D${reach}__` + name, had = this.materials.get(key); if (had) return had; const c = this.tex.get(name + '_c')!, b = this.tex.get(name + '_n')!, m = new THREE.MeshStandardNodeMaterial(), raw = texture(b, uv()) as N, xy = raw.xy.mul(2).sub(1), t = (attribute as N)('tint', 'vec3');
    m.colorNode = (texture(c, uv()) as N).rgb.mul(t.mul(t).mul(1.6)); m.normalNode = (normalMap as N)(vec3(raw.xy, xy.dot(xy).oneMinus().max(.02).sqrt().mul(.5).add(.5))); m.roughnessNode = raw.z.mul(LOOK[name]?.rough ?? 1).clamp(.06, 1); m.metalness = LOOK[name]?.metal ?? 0; this.movable(m, LOOK[name]?.shine ?? (name.startsWith('wood') ? .25 : 1) /* or a brown door in a blue room turns violet */, name.startsWith('wood') ? .5 : 0, reach); this.materials.set(key, m); return m; }

  // ---- geometry
  private planting: [PlantFile, Uint8Array] | null = null; /** More pots with oleanders, wherever the world has one. */ pots: [number, number][] = []; /** Pots out in the gardens, for plants that the land grows. */ potsOut: [number, number][] = []; readonly potted = new THREE.Group();
  unpack(p: Part, bin: Uint8Array) {
    const v = new Uint8Array(p.vertices * 32), i = new Uint8Array(p.indices * 4); MeshoptDecoder.decodeVertexBuffer(v, p.vertices, 32, bin.subarray(p.v[0], p.v[0] + p.v[1])); MeshoptDecoder.decodeIndexBuffer(i, p.indices, 4, bin.subarray(p.i[0], p.i[0] + p.i[1]));
    const n = p.vertices, u16 = new Uint16Array(v.buffer), i16 = new Int16Array(v.buffer), f32 = new Float32Array(v.buffer), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), uv0 = new Float32Array(n * 2), uv1 = new Uint16Array(n * 2), tint = new Uint8Array(n * 4);
    for (let k = 0; k < n; k++) { for (let a = 0; a < 3; a++) { pos[k * 3 + a] = p.lo[a] + u16[k * 16 + a] / 65535 * p.span; nor[k * 3 + a] = i16[k * 16 + 4 + a] / 32736; tint[k * 4 + a] = v[k * 32 + 28 + a]; } uv0[k * 2] = f32[k * 8 + 4]; uv0[k * 2 + 1] = f32[k * 8 + 5]; uv1[k * 2] = u16[k * 16 + 12]; uv1[k * 2 + 1] = u16[k * 16 + 13]; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv0, 2)); g.setAttribute('uv1', new THREE.BufferAttribute(uv1, 2, true)); g.setAttribute('tint', new THREE.BufferAttribute(tint, 4, true)); g.setIndex(new THREE.BufferAttribute(n < 65536 ? Uint16Array.from(new Uint32Array(i.buffer)) : new Uint32Array(i.buffer), 1)); return g;
  }
  /** Walls, floors and furniture of the main rooms. */ readonly pieces: THREE.Mesh[] = [];
  private build(bin: Uint8Array) {
    for (const p of this.room.parts) { const g = this.unpack(p, bin), [where, what] = p.name.split('__'); if (where.startsWith('loose_')) { const k = where.slice(6); (this.loose.get(k) ?? this.loose.set(k, []).get(k)!).push({ material: what, geometry: g }); continue; }
      for (const q of !ease.phone && g.index!.count > 24000 ? squares(g, 9, 1500) : [g]) { const mesh = new THREE.Mesh(q); mesh.name = p.name; if (q !== g) mesh.userData.big = true; this.pieces.push(mesh); mesh.receiveShadow = true; mesh.static = true; mesh.castShadow = !/mosaic|fresco|bronze|floor|gravel|soil|cocciopesto/.test(what); mesh.matrixAutoUpdate = false; this.group.add(mesh); } }
  }
  /** Sunlight glowing through a leaf from behind: strongest looking towards the sun, and only where the sky light is open enough for sun to reach. */
  private through(): N { return (positionViewDirection as N).negate().dot((this.sunDirection as N).transformDirection(cameraViewMatrix)).max(0).pow(2.5).mul(this.sunColor).mul(.35).mul((luminance as N)(this.meter(positionWorld as N, normalWorld)).mul(2.5).clamp(0, 1)); }
  readonly sunDirection = uniform(new THREE.Vector3(0, 1, 0)); readonly sunColor = uniform(new THREE.Color());
  private readonly pottery: { mesh: THREE.InstancedMesh; all: { x: number; z: number; m: THREE.Matrix4 }[] }[] = []; private readonly pottedAt = new THREE.Vector3(1e9, 0, 0);
  /** On a phone only the potted plants within a few steps are drawn. */
  nearPots(eye: THREE.Vector3) { if (this.pottedAt.distanceToSquared(eye) < 1) return; this.pottedAt.copy(eye); for (const { mesh, all } of this.pottery) { let n = 0; for (const p of all) if (Math.hypot(p.x - eye.x, p.z - eye.z) < 13) mesh.setMatrixAt(n++, p.m); mesh.count = n; mesh.visible = n > 0; mesh.instanceMatrix.needsUpdate = true; } }
  private readonly beds: { near: THREE.InstancedMesh; far: THREE.InstancedMesh; all: { x: number; z: number; r: number; m: THREE.Matrix4; close: boolean }[]; key: string }[] = [];
  /** A bush has a lighter shape for seeing from further off. */
  private bed(near: THREE.InstancedMesh, put: { at: number[] }[]) { const far = new THREE.InstancedMesh(thinned(near.geometry, 3, 1.66), near.material, put.length), s = near.geometry.boundingSphere ?? (near.geometry.computeBoundingSphere(), near.geometry.boundingSphere!); far.name = near.name + ' far'; far.castShadow = near.castShadow; far.receiveShadow = true; far.boundingSphere = near.boundingSphere!.clone(); this.beds.push({ near, far, key: '', all: put.map((_, i) => { const m = new THREE.Matrix4(), c = s.center.clone(); near.getMatrixAt(i, m); c.applyMatrix4(m); return { x: c.x, z: c.z, r: s.radius * m.getMaxScaleOnAxis(), m, close: true }; }) }); for (let i = 0; i < put.length; i++) far.setMatrixAt(i, this.beds[this.beds.length - 1].all[i].m); this.group.add(far); }
  /** Draws each bush full or light by how far off it stands, and leaves out those that do not show. */
  showBeds(x: number, z: number, sees: (x: number, z: number, r: number) => boolean) {
    for (const b of this.beds) { let key = ''; for (const p of b.all) { const d = Math.hypot(p.x - x, p.z - z) - p.r; p.close = d < (p.close ? 11.5 : 10); key += d > 6 && !sees(p.x, p.z, p.r) ? '-' : p.close ? 'n' : 'f'; }
      if (key !== b.key) { b.key = key; let n = 0, f = 0; b.all.forEach((p, i) => { if (key[i] === 'n') b.near.setMatrixAt(n++, p.m); else if (key[i] === 'f') b.far.setMatrixAt(f++, p.m); }); b.near.count = n; b.far.count = f; b.near.instanceMatrix.needsUpdate = b.far.instanceMatrix.needsUpdate = true; } if (!b.near.count) b.near.visible = false; if (!b.far.count) b.far.visible = false; }
  }
  /** Hedges and potted oleanders, stirring a little in the air. */
  private plant() {
    const [file, bin] = this.planting!; this.pots.forEach(([x, z], i) => { const k = .82 + .2 * (i * 7 % 5) / 4; file.put.push({ part: 'pot', at: [x, 0, z], turn: i * 1.3, scale: [.86, .86, .86] }, { part: `oleander${i % 2}`, at: [x, -.05, z], turn: i * 2.4 + 1, scale: [k * .9, k, k * .9] }); }); const leaf = new THREE.MeshStandardNodeMaterial({ side: THREE.DoubleSide, roughness: .62 }), pic = texture(this.tex.get('leaves_c')!, uv()) as N, t = (attribute as N)('tint', 'vec3'), o = new THREE.Object3D();
    leaf.colorNode = pic.rgb.mul(t.mul(t).mul(2.7)); leaf.emissiveNode = pic.rgb.mul(t.mul(t)).mul(this.through()).mul(vec3(1.2, 1.35, .5)); leaf.opacityNode = pic.a; leaf.alphaTest = .5; const sway = (positionLocal as N).y.max(0).pow(1.5).mul(.02); leaf.positionNode = (positionLocal as N).add(vec3((time as N).mul(1.3).add((positionLocal as N).x.mul(4)).sin(), 0, (time as N).mul(1.1).add((positionLocal as N).z.mul(5)).cos()).mul(sway)); this.movable(leaf); (leaf as N).setupEnvironment = () => new RoomReflection(this.reflectionAround().mul(.25));
    for (const p of file.parts) { const [name, what] = p.name.split('__'), put = file.put.filter(q => q.part === name), m = new THREE.InstancedMesh(this.unpack(p, bin), what === 'leaf' ? leaf : this.looseMaterial(what), put.length); put.forEach((q, i) => { o.position.set(...q.at); o.rotation.y = q.turn; o.scale.set(...q.scale); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }); m.name = 'plant ' + name; if (ease.phone && name.startsWith('oleander')) { this.pottery.push({ mesh: m, all: put.map((q, i) => { const x = new THREE.Matrix4(); m.getMatrixAt(i, x); return { x: q.at[0], z: q.at[2], m: x }; }) }); m.frustumCulled = false; } m.receiveShadow = true; m.castShadow = !ease.phone || name === 'pot'; m.computeBoundingSphere(); this.group.add(m); if (!ease.phone && what === 'leaf' && m.geometry.index!.count > 6000) this.bed(m, put);
      if (name === 'pot' && this.potsOut.length) { const n = new THREE.InstancedMesh(m.geometry, m.material, this.potsOut.length); this.potsOut.forEach(([x, z], i) => { o.position.set(x, 0, z); o.rotation.y = i * 1.9; o.scale.setScalar(.72); o.updateMatrix(); n.setMatrixAt(i, o.matrix); }); n.name = 'pots out of doors'; n.castShadow = n.receiveShadow = true; n.computeBoundingSphere(); this.potted.add(n); } }
    this.planting = null;
  }
  /** Small oil flames on the lamp stands: a teardrop that leans and stretches, blue at the wick. */
  private readonly flameLight = uniform(0); private lit = 0; flame: (x: number, y: number, z: number, always: boolean) => THREE.Mesh[] = () => []; readonly flames = new THREE.Group();
  private lightLamps() {
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }), id = (attribute as N)('lamp', 'float'), t = (time as N).add(id.mul(7.3)), q = uv() as N, y = q.y, lean = (mx_noise_float as N)(vec3(t.mul(1.7), id, y.mul(.8))).mul(y.pow(1.6)).mul(.22), x = q.x.sub(.5).add(lean).abs().mul(2), tall = (mx_noise_float as N)(vec3(t.mul(3.1), id.mul(3), 0)).mul(.13).add(.8);
    const v = y.div(tall), wide = v.mul(3.1416).sin().max(0).pow(.75).mul(v.oneMinus().max(0).pow(.45)).mul(.56), body = smoothstep(wide, wide.mul(.35), x).mul(smoothstep(0, .06, v)).mul(smoothstep(1, .86, v)), hot = smoothstep(.95, .3, v).mul(smoothstep(.02, .3, v)), halo = x.mul(x).add(v.sub(.45).mul(1.1).pow(2)).mul(-5).exp().mul(.05);
    const burn: N = mix(vec3(1, .42, .1), vec3(1, .8, .42), hot).mul(body).mul(2.6).add(vec3(.1, .2, .9).mul(body).mul(smoothstep(.26, .04, v)).mul(.35)).add(vec3(1, .5, .16).mul(halo)); m.colorNode = burn.mul(this.flameLight); m.vertexNode = (billboarding as N)({ horizontal: true, vertical: false });
    // the soft bloom an eye sees round a naked flame
    const glow = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }), far = (uv() as N).sub(.5).length().mul(2), wide0 = new THREE.PlaneGeometry(.62, .62); wide0.boundingSphere = new THREE.Sphere(new THREE.Vector3(), .5); const bloom: N = vec3(1, .5, .17).mul(far.mul(far).mul(-9).exp().mul(.16).add(far.mul(-22).exp().mul(.5))).mul(smoothstep(1, .55, far)); glow.colorNode = bloom.mul(this.flameLight); glow.vertexNode = (billboarding as N)({ horizontal: true, vertical: true });
    m.fog = glow.fog = false; const always = m.clone() as THREE.MeshBasicNodeMaterial, glowing = glow.clone() as THREE.MeshBasicNodeMaterial; always.colorNode = burn; glowing.colorNode = bloom.mul(mix(.45, 1, this.flameLight)); always.vertexNode = m.vertexNode; glowing.vertexNode = glow.vertexNode;
    /** One flame with its glow, standing at a wick. */
    this.flame = (x, y, z, on) => { const id = ++this.lit, g = new THREE.PlaneGeometry(.062, .096, 1, 1).translate(0, .044, 0); g.setAttribute('lamp', new THREE.BufferAttribute(new Float32Array(4).fill(id), 1)); const f = new THREE.Mesh(g, on ? always : m), w = new THREE.Mesh(wide0, on ? glowing : glow); f.position.set(x, y, z); w.position.set(x, y + .037, z); f.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .044, 0), .15); return [f, w]; };
    for (const [a, b] of this.room.lamps) this.flames.add(...this.flame(a + .08, 1.408, b, false)); this.group.add(this.flames);
  }
  /** Gives everything its material. Needs the renderer, because reflections start as an empty capture. */
  dress(renderer: THREE.WebGPURenderer) {
    this.pmrem = new (THREE.PMREMGenerator as N)(renderer); const empty = new THREE.Scene(); empty.background = new THREE.Color(.02, .02, .02); for (const e of this.env) e.target = this.pmrem.fromScene(empty, 0, .1, 10, { size: 256 });
    for (const m of [...this.group.children] as THREE.Mesh[]) { const [r, n] = m.name.split('__'); m.material = this.material(r as 'A' | 'B', n); m.userData.room = 'atrium'; /* the only lamps of the main rooms stand there */ } this.plant(); this.lightLamps();
  }

  /** A still pool: mostly mirror at a glance, clear when looked straight into. */
  pool(home: string, x: number, z: number, w: number, d: number, y: number, mirror = false, soften?: () => N, into: THREE.Object3D = this.group, wild?: { deep: N; tint: N }) {
    const m = new THREE.MeshStandardNodeMaterial({ transparent: true, metalness: 0 }), p = (positionWorld as N).xz, struck = this.drops.filter(([a, b]) => a > x && a < x + w && b > z && b < z + d), rings = (q: N) => struck.reduce((s: N, [a, b], i) => { const far = q.sub(vec2(a, b)).length(); return s.add(far.mul(46).sub((time as N).mul(11 + i * .7)).sin().mul(far.mul(-3.4).exp()).mul(smoothstep(0, .05, far)).mul(.34)); }, float(0)), h = (q: N) => (mx_noise_float as N)(vec3(q.mul(2.1), (time as N).mul(.22))).add((mx_noise_float as N)(vec3(q.mul(5.3).add(7), (time as N).mul(.35))).mul(.35)).add(struck.length ? rings(q) : 0), e = .02;
    const tilt = vec3(h(p.sub(vec2(e, 0))).sub(h(p.add(vec2(e, 0)))).mul(.055), 1, h(p.sub(vec2(0, e))).sub(h(p.add(vec2(0, e)))).mul(.055)).normalize(); m.normalNode = (transformNormalToView as N)(tilt); m.roughnessNode = float(.03);
    const facing = (positionViewDirection as N).dot(normalView).clamp(0, 1), glance = facing.oneMinus().pow(5).mul(.98).add(.02); m.colorNode = wild?.tint ?? vec3(.012, .035, .032); m.opacityNode = wild ? glance.mul(1.4).add(.8).clamp(0, 1).mul(wild.deep) : glance.mul(1.4).add(.74).clamp(0, 1); m.lightsNode = this.light; m.lightMapNode = this.ambient(); const on = uniform(0), soft = ((soften ? soften() : this.reflection(home as 'A' | 'B')) as N).mul(glance.mul(1.4).add(.03)); // the mirror picture when this pool has it, the room's soft reflection otherwise
    const seen = mirror ? mix(soft, (texture(this.mirrorTarget.texture, vec2(screenUV.x.oneMinus(), screenUV.y).add(vec2(tilt.x, tilt.z).mul(.55))) as N).rgb.mul(glance.mul(1.4).add(.03)), on) : soft; m.emissiveNode = wild ? seen.div(glance.mul(1.4).add(.8).clamp(0, 1)) : seen.div(m.opacityNode); (m as N).setupEnvironment = () => null;
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, d, 1, 1).rotateX(-Math.PI / 2).translate(x + w / 2, y, z + d / 2), m); mesh.receiveShadow = true; into.add(mesh); this.pools.push({ mesh, home, on, y, box: new THREE.Box3(new THREE.Vector3(x, y - .01, z), new THREE.Vector3(x + w, y + .01, z + d)) }); return mesh;
  }

  /** Small waters, falling threads and fires. */ readonly alive = new Alive(this);
  /** Where jets of water strike a pool; rings run out from there. */ readonly drops: [number, number][] = [];
  readonly pools: { mesh: THREE.Mesh; home: string; on: N; y: number; box: THREE.Box3 }[] = []; private readonly mirrorTarget = new THREE.RenderTarget(16, 16, { type: THREE.HalfFloatType, samples: 4 }); private readonly under = new THREE.PerspectiveCamera(); private readonly frustum = new THREE.Frustum();
  /** Photographs the world from below the water for whichever pool is nearest and in view, so it can mirror the room exactly. */
  mirrorPools(renderer: THREE.WebGPURenderer, scene: THREE.Scene, camera: THREE.PerspectiveCamera, scale = .5) {
    camera.updateMatrixWorld(); this.frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse), camera.coordinateSystem, renderer.reversedDepthBuffer); const at = camera.position, near = this.pools.filter(p => at.y > p.y && shown(p.mesh) && this.frustum.intersectsBox(p.box)).map(p => ({ p, d: p.box.distanceToPoint(at) })).sort((a, b) => a.d - b.d)[0]; for (const p of this.pools) p.on.value = near?.p === p && near.d < 14 ? 1 : 0; if (!near || near.d >= 14) return false;
    const size = renderer.getDrawingBufferSize(new THREE.Vector2()), u = this.under, y = near.p.y; this.mirrorTarget.setSize(Math.round(size.x * scale), Math.round(size.y * scale)); const look = camera.getWorldDirection(new THREE.Vector3()), up = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion);
    u.coordinateSystem = camera.coordinateSystem; (u as N)._reversedDepth = (camera as N)._reversedDepth; u.fov = camera.fov; u.aspect = camera.aspect; u.near = Math.max(camera.near, .3); u.far = camera.far; u.updateProjectionMatrix(); u.position.set(at.x, 2 * y - at.y, at.z); u.up.set(up.x, -up.y, up.z); u.lookAt(at.x + look.x, 2 * y - at.y - look.y, at.z + look.z); u.updateMatrixWorld();
    const back = this.unveil?.(near.p); this.pools.forEach(p => (p.mesh.visible = false)); const away = this.outOfReach(scene, near.p); for (const o of away) o.visible = false;
    renderer.setRenderTarget(this.mirrorTarget); this.alike(() => renderer.render(scene, u)); renderer.setRenderTarget(null); this.pools.forEach(p => (p.mesh.visible = true)); for (const o of away) o.visible = true; back?.(); return true;
  }
  /** Runs a drawing under the same terms as the main picture. */ alike: (draw: () => void) => void = draw => draw();
  seeSmall() { this.under.layers.enable(1); if (!ease.phone) this.under.layers.enable(AFAR); }
  /** Walls and roofs hidden from the eye may still show in the water: brings back those that do, and gives how to undo it. */ unveil: ((pool: { box: THREE.Box3; home: string }) => () => void) | null = null; /** Can this large piece be seen from the water? */ overPool: (o: THREE.Mesh, pool: { box: THREE.Box3 }) => boolean = () => true;
  private readonly ball = new THREE.Sphere();
  /** What a pool cannot show: the other finished room, leaves and tiles beyond its own walls, and anything small or alive more than a few steps from the water. */
  private outOfReach(scene: THREE.Scene, pool: { box: THREE.Box3; home: string }): THREE.Object3D[] {
    const out: THREE.Object3D[] = []; scene.traverseVisible(o => { const m = o as THREE.Mesh; if (m.isMesh && !this.reaches(m, pool)) out.push(m); }); return out;
  }
  /** Could any pool ever show this? People and animals walk, so they always could. */
  mirrored(m: THREE.Mesh) { return (m as THREE.SkinnedMesh).isSkinnedMesh || this.pools.some(p => p.mesh !== m && this.reaches(m, p)); }
  private reaches(o: THREE.Mesh, pool: { box: THREE.Box3; home: string }): boolean {
    const inner = pool.home === 'A', later = inner || pool.home === 'B' ? '' : pool.home, b = this.ball;
      const m = o as THREE.SkinnedMesh; const [name, what] = m.name.split('__'), where = (m.userData.wing as string) ?? name;
      if (what && later) { if (where !== later && !where.startsWith('loose_')) return false; if (where === later) return !m.userData.big || this.overPool(m, pool); } if (what && (where === 'A' || where === 'B')) return !(inner ? where === 'B' && !/stucco|fresco|gravel|floor/.test(what) : where === 'A');
      if (m.isSkinnedMesh) { b.center.setFromMatrixPosition(m.skeleton.bones[0].matrixWorld); b.radius = .9; } else { const i = m as unknown as THREE.InstancedMesh, own = i.isInstancedMesh ? i.boundingSphere ?? (i.computeBoundingSphere(), i.boundingSphere) : m.geometry.boundingSphere ?? (m.geometry.computeBoundingSphere(), m.geometry.boundingSphere); if (!own) return true; b.copy(own).applyMatrix4(m.matrixWorld); }
      return pool.box.distanceToPoint(b.center) - b.radius <= (m.userData.big ? 60 : b.radius < 1.5 ? 5 : b.radius < 25 ? 9 : 60) && (!m.userData.big || this.overPool(m, pool));
  }
  /** Draws whatever is on stage just now the way a pool would, looking at nothing else. */
  mirrorOnce(renderer: THREE.WebGPURenderer, scene: THREE.Scene, camera: THREE.PerspectiveCamera) { const u = this.under; u.coordinateSystem = camera.coordinateSystem; (u as N)._reversedDepth = (camera as N)._reversedDepth; u.fov = camera.fov; u.aspect = camera.aspect; u.near = .3; u.far = 1; u.updateProjectionMatrix(); u.position.set(0, -400, 0); u.up.set(0, 0, 1); u.lookAt(0, -500, 0); u.updateMatrixWorld(); const was = this.pools.map(p => p.mesh.visible); this.pools.forEach(p => (p.mesh.visible = false)); renderer.setRenderTarget(this.mirrorTarget); this.alike(() => renderer.render(scene, u)); renderer.setRenderTarget(null); this.pools.forEach((p, i) => (p.mesh.visible = was[i])); }

  private readonly fineShade = { A: true, B: true };
  /** Columns, beams and furniture of the main rooms throw their own shadows only while one is near; from further off those of the plain walls do. */
  casting(x: number, z: number) { const off = (r: number[]) => Math.hypot(Math.max(r[0] - x, 0, x - r[0] - r[2]), Math.max(r[1] - z, 0, z - r[1] - r[3])), near = { A: Math.min(...MAIN.slice(0, 3).map(off)) < 11, B: off(MAIN[3]) < 14 }; for (const k of ['A', 'B'] as const) if (near[k] !== this.fineShade[k]) { this.fineShade[k] = near[k]; for (const m of this.group.children) if (m.name.startsWith(k + '__')) { m.userData.cast ??= m.castShadow; m.castShadow = near[k] && m.userData.cast; } } }
  /** Draws the two halves of the main rooms only while they can be seen. */
  reveal(inner: boolean, garden: boolean, green = true) { for (const m of this.group.children) { const w = m.name.slice(0, 3); if (w === 'pla') { m.visible = green; continue; } if (w === 'A__') m.visible = inner; else if (w === 'B__') m.visible = garden; } }

  // ---- every frame
  update(hours: number, lamps: number) { this.alive.at(hours); this.lamplit.value = Math.min(1, Math.max(0, lamps)); this.hungPower.value = this.lamplit.value * .9 * this.glow('gate');
    // The next hour's light waits until the clock moves, so arriving is quicker.
    const now = this.slotsAt(hours); let { a, b, w } = now; for (const s of w < .01 ? [a] : w > .99 ? [b] : [w < .5 ? a : b, a, b]) this.lightMaps(s);
    if (!this.ready(a) || !this.ready(b)) { const any = this.ready(a) ? a : this.ready(b) ? b : this.showing; if (any) { a = b = any; w = 0; } }
    if (this.ready(a) && this.ready(b)) { for (const r of ['A', 'B'] as const) { this.slots[r].a.value = this.maps.get(`${a}_${r}`)!; this.slots[r].b.value = this.maps.get(`${b}_${r}`)!; } this.blend.value = w; this.showing = w < .5 ? a : b; }
    { const s = performance.now() / 1000; this.lampPower.value = lamps * (1 + .035 * Math.sin(s * 9.1) * Math.sin(s * 2.3) + .025 * Math.sin(s * 17.7 + Math.sin(s * 3.1) * 2)); this.flameLight.value = lamps; this.flames.visible = lamps > 0 && this.glow('atrium') > .04; } if (lamps > 0) this.lightMaps('lamps');
    { const lit = lamps > 0 && this.ready('lamps'); if (!lit) this.lampPower.value = 0; for (const r of ['A', 'B'] as const) this.slots[r].lamps.value = lit ? this.maps.get(`lamps_${r}`)! : this.slots[r].a.value; }
    if (ease.phone) for (const key of [...this.maps.keys()]) { const step = key.slice(0, -2); if (!this.maps.has(key) || !this.ready(step) || step === now.a || step === now.b || step === this.showing || (step === 'lamps' && lamps > 0)) continue; for (const r of ['A', 'B'] as const) { const t = this.maps.get(`${step}_${r}`)!, slot = this.slots[r]; if (slot.a.value === t || slot.b.value === t || slot.lamps.value === t) continue; this.maps.delete(`${step}_${r}`); t.dispose(); } if (!this.maps.has(step + '_A') && !this.maps.has(step + '_B')) this.waiting.delete(step); } // a phone keeps only the light of this hour
    const key = `${now.a}${now.b}${now.w.toFixed(2)}${lamps.toFixed(1)}/${this.glowStep}`; if (key !== this.gridKey) { const jump = !this.gridKey || Math.abs(hours - this.gridHour) > .1; this.gridKey = key; this.gridHour = hours; this.job = this.remeter(now, lamps); if (jump) while (!this.job.next().done); }
    if (this.job?.next().done) this.job = null;
  }
  private gridHour = 0; private job: Generator<void> | null = null;
  /** Works out the light meters for this moment a little at a time, so no single picture has to wait for it. */
  private *remeter(now: { a: string; b: string; w: number }, lamps: number): Generator<void> {
    const o = this.info.order, [W, D] = this.atlas, half = THREE.DataUtils.toHalfFloat, blocks: [{ nx: number; ny: number; nz: number }, Float32Array, Float32Array, number][] = [[this.info.grid, this.probes, this.gridNow, 0]]; if (this.wide) blocks.push([this.wide, this.wideProbes!, this.wideNow, this.info.grid.nz]);
    for (const [g, from, to, back] of blocks) { const n = g.nx * g.ny * g.nz, size = n * 12, ia = o.indexOf(now.a) * size, ib = o.indexOf(now.b) * size, il = o.indexOf('lamps') * size, own = lamps ? this.row(g as never)?.map(r => r.length ? lamps * r.reduce((n, q) => n + this.glow(q), 0) / r.length : lamps) : undefined;
      for (let c = 0; c < 3; c++) { const d = this.grid[c].image.data as unknown as Uint16Array; for (let y = 0; y < g.ny; y++) { for (let z = 0; z < g.nz; z++) { let k = (c * n + (y * g.nz + z) * g.nx) * 4, q = ((y * D + z + back) * W) * 4; const at = z * g.nx; for (let e = 0; e < g.nx * 4; e++, k++, q++) { const v = from[ia + k] * (1 - now.w) + from[ib + k] * now.w + (lamps ? from[il + k] * (own ? own[at + (e >> 2)] : lamps) : 0); to[k] = v; d[q] = half(v); } } if (y % 3 === 2) yield; } } }
    for (const t of this.grid) t.needsUpdate = true; if (this.wide) this.wideOn.value = 1;
  }
  private showing = '';
  async settled(hours: number) { const { a, b } = this.slotsAt(hours); await Promise.all([this.indoors(hours), this.lightMaps(a), this.lightMaps(b), hours < 6.6 || hours > 17.2 ? this.lightMaps('lamps') : null]); }
  /** True light (all sides averaged) at a point, or null outside the finished rooms. */
  /** The colour of the light at the last place asked about, with its brightness taken out. */
  readonly tint = new THREE.Vector3(1, 1, 1);
  /** Says whether a spot is inside one of the rooms that arrive later. */
  later: (x: number, z: number) => boolean = () => false;
  brightness(x: number, y: number, z: number): number | null {
    const [ax, az, aw, ad] = HERO_AREA, main = x >= ax && x <= ax + aw && z >= az && z <= az + ad && !this.later(x, z); if (!main && !(this.wide && this.later(x, z) && x > this.wide.x - .5 && x < this.wide.x + this.wide.sx * (this.wide.nx - 1) + .5 && z > this.wide.z - .5 && z < this.wide.z + this.wide.sz * (this.wide.nz - 1) + .5)) return null; const g = main ? this.info.grid : this.wide!, now = main ? this.gridNow : this.wideNow, n = g.nx * g.ny * g.nz, i = Math.max(0, Math.min(g.nx - 1, Math.round((x - g.x) / g.sx))), j = Math.max(0, Math.min(g.ny - 1, Math.round((y - g.y) / g.sy))), k = Math.max(0, Math.min(g.nz - 1, Math.round((z - g.z) / g.sz))), o = (j * g.nz * g.nx + k * g.nx + i) * 4;
    const r = now[o], gr = now[n * 4 + o], b = now[n * 8 + o], l = .2126 * r + .7152 * gr + .0722 * b; this.tint.set(r, gr, b).multiplyScalar(1 / Math.max(l, 1e-5)); return l;
  }
  seenAs(e: number) { return this.tune.gain.value * e ** this.tune.curve.value; }
  /** A photograph of a room's reflections has six sides. One is taken with each picture, so that none has to wait for all six. */
  private shot: { e: Hero['env'][number]; side: number; hours: number } | null = null; private readonly rigs = new Map<number, THREE.CubeCamera>();
  /** Re-photographs a room's reflections when the light has moved on, `sides` at a time. Returns true while there is something to take. */
  reflect(renderer: THREE.WebGPURenderer, scene: THREE.Scene, hours: number, hide: THREE.Object3D[], ready: (e: { id: string; at: readonly number[]; hour: number }, begun: boolean) => (() => void) | null, sides = 1): boolean {
    if (!this.showing || this.awaited) return false; let did = false;
    for (let n = 0; n < sides; n++) {
      let back: (() => void) | null = null; if (this.shot) back = ready(this.shot.e, true) ?? (() => {}); else for (const e of this.env) { if (Math.abs(e.hour - hours) <= (e.hour > 8 && hours > 8 && hours < 16 ? 1 : .45)) continue; /* light changes slowly round noon */ back = ready(e, false); if (back) { this.shot = { e, side: 0, hours }; break; } }
      if (!this.shot || !back) return did; did = true; this.shots++; this.photograph(this.shot, renderer, scene, hide); back(); if (++this.shot.side === 6) this.shot = null;
    } return did;
  }
  /** Adds a place whose reflections are kept up to date like the main rooms'. `use` is told whenever there is a new picture. */
  addMirror(id: string, at: readonly number[], use: (t: THREE.Texture) => void) { this.env.push({ id, at, use, nodes: [], target: null, hour: -99 }); }
  /** Told before a picture is taken from elsewhere: things thinned out for the visitor's eye are whole again until it is done. */ lift: (() => () => void) | null = null;
  /** How many sides of reflections were taken so far. */ shots = 0;
  private photograph(shot: { e: Hero['env'][number]; side: number; hours: number }, renderer: THREE.WebGPURenderer, scene: THREE.Scene, hide: THREE.Object3D[]) {
    const { e, side } = shot, was = hide.map(o => o.visible), exposure = renderer.toneMappingExposure, size = e.use ? 128 : 256; hide.forEach(o => (o.visible = false)); const discs: N[] = [], away: THREE.Object3D[] = [];
    scene.traverse(o => { const s = o as N; if (s.isSky || s.showSunDisc) { s.showSunDisc.value = 0; discs.push(s); } if (o.layers.mask === 1 << AFAR) { o.layers.set(0); away.push(o); } }); const back = this.lift?.(); // far from the eye may be close to the mirror
    let rig = this.rigs.get(size); if (!rig) this.rigs.set(size, rig = new THREE.CubeCamera(.05, 600, new THREE.CubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, samples: (renderer.backend as N).isWebGPUBackend ? 4 : 0 }) as never)); // the same six cameras every time: new ones would have every surface prepared afresh. As many samples as the main picture, to share its programs; the older graphics mode cannot do that with a cube
    rig.position.set(...(e.at as [number, number, number])); if (rig.coordinateSystem !== renderer.coordinateSystem) { rig.coordinateSystem = renderer.coordinateSystem; rig.updateCoordinateSystem(); } rig.updateMatrixWorld(true); const target = rig.renderTarget as unknown as THREE.CubeRenderTarget; (target.texture as N).mipmapsAutoUpdate = side === 5;
    renderer.setRenderTarget(target as never, side); this.alike(() => renderer.render(scene, rig.children[side] as THREE.Camera)); renderer.setRenderTarget(null);
    back?.(); away.forEach(o => o.layers.set(AFAR)); hide.forEach((o, i) => (o.visible = was[i])); for (const s of discs) s.showSunDisc.value = 1; renderer.toneMappingExposure = exposure; if (side < 5) return;
    e.hour = shot.hours; const t = this.pmrem.fromCubemap(target.texture); for (const n of e.nodes) n.value = t.texture; e.use?.(t.texture); e.target?.dispose(); e.target = t;
  }
}
