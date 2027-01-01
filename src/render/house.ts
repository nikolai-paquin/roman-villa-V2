import { ease, idleWhenHidden } from './ease.ts';
import * as THREE from 'three/webgpu';
import { pmremTexture, roughness, vec3 } from 'three/tsl';
import { uniform } from './shared.ts';
import { OUTDOOR, ZONES, byZone, zoneOfRoom, zoneProp, zoneRects } from '../engine/hero.ts';
import type { Built, MeshData } from '../engine/build.ts';
import type { Prop, Rect } from '../engine/schema.ts';
import { Horizon, Sight, shows } from '../engine/sight.ts';
import { Veil, squares, type Apart } from './veil.ts';
import type { Sim } from '../engine/sim.ts';
import { AFAR, type Hero, type Part, type Slot } from './hero.ts';
import { stand, type Objects } from './objects.ts';
import type { Living } from './alive.ts';
import { home } from '../home.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
interface RoomFile extends Living { parts: Part[]; /** Where a light burns: [x, y, z, all day or not], and a fifth number where it is a fire. */ lamps: [number, number, number, number, number?][] }
/** The far half of the sun's shadow and the camera both leave this layer out of the picture; only shadows use it. */
export const SHADE = 2;
const gap = (r: Rect, x: number, z: number) => Math.hypot(Math.max(r[0] - x, 0, x - r[0] - r[2]), Math.max(r[1] - z, 0, z - r[1] - r[3])), later = () => new Promise(r => setTimeout(r));

/** Lets the browser draw whenever a long piece of work has used up its share of a picture. */
const breather = (ms = 4) => { let t = performance.now(); return async () => { if (performance.now() - t < ms) return; await later(); t = performance.now(); }; };

/** One piece's model cut up by the room each triangle faces, so that only rooms in sight are drawn. What faces no room (thickness of walls, outsides) comes under ''. All share the same corners. */
async function byRoom(g: THREE.BufferGeometry, rooms: Set<string>, roomAt: (x: number, z: number) => string | null, rest: () => Promise<void>): Promise<Map<string, THREE.BufferGeometry>> {
  const p = g.attributes.position, idx = g.index!, n = idx.count / 3, v = p.array as Float32Array, a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), u = new THREE.Vector3(), w = new THREE.Vector3(), known = new Map<number, string>(), lists = new Map<string, number[]>();
  const at = (x: number, z: number) => { const k = Math.round(x * 20) * 1e5 + Math.round(z * 20); let r = known.get(k); if (r === undefined) { const q = roomAt(x, z); known.set(k, r = q && rooms.has(q) ? q : ''); } return r; };
  for (let t = 0; t < n; t++) { if (t % 1024 === 1023) await rest(); const i = idx.getX(t * 3), j = idx.getX(t * 3 + 1), k = idx.getX(t * 3 + 2); a.fromArray(v, i * 3); b.fromArray(v, j * 3); c.fromArray(v, k * 3); u.subVectors(b, a).cross(w.subVectors(c, a)); const l = Math.hypot(u.x, u.z) || 1, flat = Math.hypot(u.x, u.z) < Math.abs(u.y), x = (a.x + b.x + c.x) / 3, z = (a.z + b.z + c.z) / 3, r = (flat ? '' : at(x + u.x / l * .09, z + u.z / l * .09)) || at(x, z), list = lists.get(r); if (list) list.push(i, j, k); else lists.set(r, [i, j, k]); }
  const out = new Map<string, THREE.BufferGeometry>(); if (lists.size < 2) return out.set([...lists.keys()][0] ?? '', g);
  for (const [r, list] of lists) { const q = new THREE.BufferGeometry(); for (const [k, at] of Object.entries(g.attributes)) q.setAttribute(k, at); q.setIndex(p.count > 65535 ? new THREE.Uint32BufferAttribute(list, 1) : new THREE.Uint16BufferAttribute(list, 1)); const box = new THREE.Box3().makeEmpty(); for (const i of list) box.expandByPoint(a.fromArray(v, i * 3)); q.boundingBox = box; q.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); out.set(r, q); await rest(); }
  return out;
}

/** Gets a hidden thing ready to be drawn, and tells how far that has come. */
export type Warm = (o: THREE.Object3D, on?: (k: number) => void) => Promise<void>;

/** The reflections that belong to the main rooms, which come with the page. */
const MAIN = new Set(['atrium', 'study', 'garden']);
/** The rooms the two halves of the main part stand in. */
const HALLS = ['entry', 'atrium', 'tablinum'], COURT = ['peristyle'];
/** Rooms with no window and no door to an open place: no sunlight gets in, so nothing in them needs to cast its shadow. */
const DARK = new Set(['weaving', 'stores', 'steward', 'linen', 'serving', 'jars', 'wardrobe']);

/** Pieces whose reflections were photographed under the sky. */
const AIRY = new Set(['yard', 'cells', 'barns', 'aviary', 'terrace', 'kgarden', 'granary', 'fold']);
/** Where each piece has its reflections photographed: inside, in the room that shines most. */
const MIRROR: Record<string, [number, number, number]> = { granary: [39.4, 1.7, 18.5], dine: [100, 1.7, 68.6], books: [74.45, 1.7, 73.5], beds: [71.95, 1.6, 64.1], walk: [107.9, 1.8, 56], cook: [92.85, 1.8, 40.6], bath: [100, 1.5, 37.3], wine: [71.6, 1.9, 38.4], work: [71.9, 1.5, 48.9], front: [66.75, 1.5, 49.6], cells: [57, 1.5, 39.5], yard: [49, 2, 55], barns: [41.5, 1.6, 73.2] };
/** One piece of the house: plain blocks until its finished rooms have arrived, and shadows from the blocks ever after. */
class Zone {
  readonly id: string; readonly rects: Rect[]; readonly rooms: Set<string>; readonly fine = new THREE.Group(); /** Flames that burn only after dark. */ readonly evening = new THREE.Group(); readonly quads: THREE.Mesh | null; readonly blocks: THREE.Mesh | null; readonly models: Prop[]; state: 'far' | 'coming' | 'here' | 'resting' | 'missing' = 'far'; /** The empty picture its light starts from. */ readonly blank: THREE.Texture;
  readonly slot: Slot; readonly maps = new Map<string, THREE.Texture>(); readonly asked = new Map<string, Promise<void>>(); showing = ''; mirror: THREE.Texture | null = null; readonly mirrors: N[] = []; /** Brightness where its reflections are taken. */ readonly level = uniform(.1); readonly from: [number, number, number]; near = 99; seen = false; files: Promise<{ file: RoomFile; bin: ArrayBuffer } | null> | null = null; /** Whatever throws a fine shadow. */ readonly casts: THREE.Mesh[] = []; /** Large pieces that belong to no room: outer walls, roofs, ground. */ readonly outer: THREE.Mesh[] = []; casting = true; /** Too far away for the shade in its corners to show. */ private away: [THREE.Object3D, number][] | null = null;
  set far(v: boolean) { if (v === !!this.away) return; if (v) { const list: [THREE.Object3D, number][] = this.away = []; this.fine.traverse(o => { list.push([o, o.layers.mask]); o.layers.set(AFAR); }); } else { for (const [o, m] of this.away!) o.layers.mask = m; this.away = null; } }
  /** The space it fills once it is here. */ readonly bounds = new THREE.Box3(); /** Everything in it, with the room it stands in. */ readonly inside: [THREE.Object3D, string][] = []; coming: Promise<void> | null = null; /** How far the work of bringing it in has come, 0..1. */ part = 0;
  constructor(id: string, rects: Rect[], rooms: string[], slot: Slot, quads: THREE.Mesh | null, blocks: THREE.Mesh | null, models: Prop[]) { this.id = id; this.rects = rects; this.rooms = new Set(rooms); this.slot = slot; this.blank = slot.a.value; this.quads = quads; this.blocks = blocks; this.models = models; idleWhenHidden(this.fine).visible = false; this.fine.name = 'zone ' + id; this.from = MIRROR[id] ?? [rects[0][0] + rects[0][2] / 2, 1.7, rects[0][1] + rects[0][3] / 2]; }
}

/** Brings the finished rooms in on the way to them, and draws only those that can be seen from where one stands. */
export class House {
  readonly group = new THREE.Group(); readonly zones: Zone[] = []; readonly sight: Sight; seen = new Set<string>(); private readonly shade: THREE.Mesh | null = null; private readonly hero: Hero; private readonly sim: Sim; private readonly objects: Objects; private readonly built: Built; private readonly shut: (id: string) => boolean; private busy: Promise<void> | null = null; private lighting: Promise<void> | null = null; private turn = 0; private now = { hours: 0, lamps: 0 };
  constructor(hero: Hero, sim: Sim, built: Built, objects: Objects, mesh: (m: MeshData) => THREE.Mesh, blocks: (p: Prop[]) => THREE.Mesh, apart = new Map<string, THREE.Mesh>()) {
    this.hero = hero; this.sim = sim; this.built = built; this.objects = objects; const parts = byZone(built, built.mesh), walk = zoneRects(built, 'walk')[0];
    this.veil = new Veil(this.horizon = new Horizon(built)); { const b = sim.built.find(q => q.complex.id === 'granary'); if (b && !ease.phone) { this.barn = { horizon: new Horizon(b), toLocal: (x, z) => b.toLocal(x, z) }; this.loft = (x, z) => b.roomAt(x, z); } }
    if (!ease.phone) { hero.overPool = (o, { box }) => this.veil.from(box, o); hero.unveil = pool => { const up: [THREE.Object3D, number][] = []; for (const z of this.zones) if (z.state === 'here' && z.fine.visible) for (const m of z.outer) if (m.layers.mask !== 1 && this.veil.from(pool.box, m)) { up.push([m, m.layers.mask]); m.layers.mask = 1; } return () => { for (const [m, k] of up) m.layers.mask = k; }; }; }
    this.sight = new Sight(built, sim.world.doors, [{ a: 'loggia', rect: [walk[0] + walk[2] - .2, walk[1], .2, walk[3]] }]); const state = new Map(sim.doors.map(d => [d.def.id, d])); this.shut = id => { const d = state.get(id); return !!d && d.t < .015 && !d.target; };
    for (const { id, rooms } of ZONES) { const m = parts.get(id); if (id === 'main') { if (m) { this.shade = mesh(m); this.shade.layers.set(SHADE); this.group.add(this.shade); } continue; }
      const props = sim.world.props.filter(p => zoneProp(built, p) === id && p.look !== 'pot'), z = new Zone(id, zoneRects(built, id), rooms, hero.slot(uniform(0), uniform(0)), m ? mesh(m) : apart.get(id) ?? null, props.some(p => !p.unseen) ? blocks(props.filter(p => !p.unseen)) : null, props.filter(p => p.model)); this.zones.push(z); this.group.add(z.fine); if (z.quads) this.group.add(z.quads); if (z.blocks) this.group.add(z.blocks); }
    { const under = new THREE.Mesh(new THREE.PlaneGeometry(47, 45.5).rotateX(-Math.PI / 2).translate(87.4, -1.5, 56), new THREE.MeshBasicNodeMaterial({ color: '#0d0906' })); under.matrixAutoUpdate = false; const farm = new THREE.Mesh(new THREE.PlaneGeometry(33.4, 44.4).rotateX(-Math.PI / 2).translate(47, -1.5, 56), under.material); farm.matrixAutoUpdate = false; this.group.add(under, farm); for (const [x, z, w, d] of [[110.1, 33.4, 31, 45.2], [66, 7, 39.6, 26.6], [66, 78.4, 39.6, 22.2]]) { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2).translate(x + w / 2, -1.5, z + d / 2), under.material); q.matrixAutoUpdate = false; this.group.add(q); } const way = new THREE.Mesh(new THREE.PlaneGeometry(7.24, 3.5).rotateX(-Math.PI / 2).rotateZ(-Math.atan2(3.2, 6.4)).translate(144.4, -2.05, 56), under.material); way.matrixAutoUpdate = false; this.group.add(way); } // earth, so that no hairline gap in a floor lets the sky through
    hero.roomAt = (x, z) => built.roomAt(x, z); hero.later = (x, z) => { const late = (id: string | null) => { const r = zoneOfRoom(id); return !!r && r !== 'main'; }, here = built.roomAt(x, z); if (here) return late(here);
      for (const [a, b] of [[.65, 0], [0, .65]]) { const p = built.roomAt(x + a, z + b), q = built.roomAt(x - a, z - b); if (p && q) return late(p) || late(q); } return false; }; // in the thickness of a wall, a doorway belongs to the rooms it joins
  }
  /** Is this spot in a room that can be seen from here? The open air always counts. */
  /** Is any of these rooms in sight? null stands for the open air. */
  any(rooms: readonly (string | null)[]) { return this.whole || !rooms.length || rooms.some(r => r === null ? this.air : !zoneOfRoom(r) || this.seen.has(r)); }
  sees(x: number, z: number) { const r = this.built.roomAt(x, z); return r === null || r === '' || !zoneOfRoom(r) || this.seen.has(r); }

  /** Told when a piece's rooms are drawn but not yet shown, so that moving things can be hung in them. */
  fitted: ((id: string, into: THREE.Object3D, inside: [THREE.Object3D, string][]) => void) | null = null;
  // ---- bringing a piece in
  /** Everything a piece is made of, fetched while the one before it is still being put together. */
  private files(z: Zone): Promise<{ file: RoomFile; bin: ArrayBuffer } | null> { return z.files ??= (async () => {
    const base = `${home}/house/${z.id}/`, r = await fetch(base + 'room.json').catch(() => null); if (!r?.ok || !r.headers.get('content-type')?.includes('json')) return null; const file = await r.json() as RoomFile, { a, b, w } = this.hero.slotsAt(this.now.hours);
    const jobs = [fetch(base + 'room.bin').then(q => q.arrayBuffer()), this.light(z, w < .5 ? a : b), this.now.lamps > 0 ? this.light(z, 'lamps') : null, ...[...new Set(file.parts.map(p => p.name.split('__')[1]))].map(s => this.hero.need(s)), ...z.models.map(p => this.objects.need(p.model!))] as const; let got = 0; for (const j of jobs) void Promise.resolve(j as unknown).then(() => (z.part = Math.max(z.part, .5 * ++got / jobs.length)), () => {}); const [bin] = await Promise.all(jobs) as unknown as [ArrayBuffer]; return { file, bin };
  })(); }
  private async bring(z: Zone, warm: Warm) {
    if (z.state === 'resting') return this.wake(z);
    z.state = 'coming'; const got = await this.files(z); if (!got) { z.state = 'missing'; return; } const { file, bin } = got, bytes = new Uint8Array(bin), rest = breather(), roomOf = (x: number, y: number) => this.built.roomAt(x, y) || (z.id === 'granary' ? this.loft?.(x, y) ?? null : null); z.files = null; this.lit(z);
    const mirror = () => { const n = (pmremTexture as N)(z.mirror ?? this.hero.around[0].value, this.hero.sideways(), roughness); z.mirrors.push(n); return vec3(n); };
    for (const p of file.parts) { const [where, what] = p.name.split('__'); if (where.startsWith('loose_')) { const k = where.slice(6), g = this.hero.unpack(p, bytes); (this.hero.loose.get(k) ?? this.hero.loose.set(k, []).get(k)!).push({ material: what, geometry: g }); continue; } const mat = this.hero.surfaced(z.id, what, z.slot, mirror, true, z.level), cast = !/mosaic|fresco|floor|gravel|soil|cocciopesto|limewash|sectile|dirt|clay|herringbone|mud|trackway|cobbles|must|straw|^net$/.test(what);
      for (const [room, whole] of await byRoom(this.hero.unpack(p, bytes), z.rooms, roomOf, rest)) for (const g of !ease.phone && whole.index!.count > 24000 ? squares(whole, 9, 1500) : [whole]) { const m = new THREE.Mesh(g, mat); m.static = true; m.name = `${room || z.id}__${what}`; m.userData.wing = z.id; if (room) m.userData.room = room; m.receiveShadow = true; m.castShadow = cast && !DARK.has(room); if (m.castShadow) { z.casts.push(m); m.userData.cast = true; } m.matrixAutoUpdate = false; z.fine.add(m); if (room) z.inside.push([m, room]); else { if (!g.boundingSphere) g.computeBoundingSphere(); if (g.boundingSphere!.radius >= 3) { z.outer.push(m); m.userData.big = true; } } } await rest(); }
    for (const [x, y, q, always, fire] of file.lamps) { if (fire) continue; const f = this.hero.flame(x, y, q, always > 0); (always ? z.fine : z.evening).add(...f); const r = roomOf(x, q); if (r && z.rooms.has(r)) for (const o of f) { o.userData.evening = !always; z.inside.push([o, r]); } } z.fine.add(z.evening);
    { const live = this.hero.alive, own = (list: THREE.Object3D[], x: number, y: number) => { z.fine.add(...list); const r = roomOf(x, y); if (r && z.rooms.has(r)) for (const o of list) z.inside.push([o, r]); };
      if (file.waters?.length) live.waters(file.waters, () => mirror().mul(this.hero.tune.spec)).forEach((o, i) => own([o], ...file.waters![i].rim[0])); for (const [x, y, q, vx, vz, low, r] of file.streams ?? []) { const { parts, lands } = live.stream(x, y, q, vx, vz, low, r); this.hero.drops.push(lands); own(parts, x, q); } for (const f of file.fires ?? []) own(live.fire(...f), f[0], f[2]); }
    for (const p of z.models) { const o = this.objects.get(p.model!); if (!o) continue; const m = stand(o); m.traverse(c => c.layers.set(1)); m.position.set(...p.at); m.rotation.set(p.lean ?? 0, p.rotY ?? 0, 0, 'YXZ'); z.fine.add(m); { const still = (c: THREE.Object3D) => { if (c.name === 'runner') return; c.static = true; for (const q of c.children) still(q); }; still(m); } m.traverse(c => { if (c.name === 'runner') this.runners.push({ o: c, x: p.at[0], z: p.at[2], by: p.rotY ?? 0 }); }); const r = roomOf(p.at[0], p.at[2]); if (r && z.rooms.has(r)) z.inside.push([m, r]); }
    for (const w of this.built.water) if (z.rects.some(q => gap(q, w.rect[0] + .1, w.rect[1] + .1) === 0)) this.hero.pool(z.id, ...w.shown, w.y, true, () => mirror().mul(this.hero.tune.spec), z.fine);
    this.fitted?.(z.id, z.fine, z.inside); z.part = Math.max(z.part, .6); await warm(z.fine, k => (z.part = Math.max(z.part, .7 + .3 * k)));
    this.arrive(z);
    this.hero.addMirror(z.id, z.from, t => { z.mirror = t; for (const n of z.mirrors) n.value = t; if (this.close === z) this.surround(z); });
  }
  private arrive(z: Zone) { if (z.quads) z.quads.layers.set(SHADE); if (z.blocks) z.blocks.visible = false; z.state = 'here'; z.part = 1; this.show(this.seen); }
  /** Phones only: a piece far behind walls gives its shapes and its light back, and stands as plain blocks meanwhile. The programs that draw it stay ready, so coming back takes no more than fetching the light. */
  private rest(z: Zone) {
    z.far = false; z.state = 'resting'; z.fine.visible = false; if (z.quads) z.quads.layers.set(0); if (z.blocks) z.blocks.visible = true;
    for (const o of z.fine.children) if (o.userData.wing && (o as THREE.Mesh).isMesh) (o as THREE.Mesh).geometry.dispose(); // three.js sends them again when they are next drawn
    const { slot } = z; slot.a.value = slot.b.value = slot.lamps.value = z.blank; for (const t of z.maps.values()) t.dispose(); z.maps.clear(); z.asked.clear(); z.showing = '';
  }
  private async wake(z: Zone) { z.state = 'coming'; const { a, b, w } = this.hero.slotsAt(this.now.hours); await Promise.all([this.light(z, w < .5 ? a : b), this.now.lamps > 0 ? this.light(z, 'lamps') : null]); this.lit(z); this.arrive(z); }
  private light(z: Zone, step: string) { let p = z.asked.get(step); if (!p) { p = this.hero.loader.loadAsync(`${home}/house/${z.id}/light_${step}.ktx2`).then(t => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 2; if (z.asked.get(step) !== p) { t.dispose(); return; } /* let go in the meantime */ z.maps.set(step, t); }).catch(() => { console.warn(`No light for ${z.id} at ${step}`); }); z.asked.set(step, p); } return p; }
  /** Puts the right two hours of light on a piece, or the nearest thing it has so far. */
  private lit(z: Zone) {
    const { hours, lamps } = this.now, s = this.hero.slotsAt(hours); let { a, b, w } = s; for (const q of w < .01 ? [a] : w > .99 ? [b] : [w < .5 ? a : b, a, b]) void this.light(z, q); if (lamps > 0) void this.light(z, 'lamps');
    if (!z.maps.has(a) || !z.maps.has(b)) { const any = z.maps.has(a) ? a : z.maps.has(b) ? b : z.showing; if (!any) return; a = b = any; w = 0; }
    z.slot.a.value = z.maps.get(a)!; z.slot.b.value = z.maps.get(b)!; z.slot.blend.value = w; z.showing = w < .5 ? a : b; const l = lamps > 0 && z.maps.get('lamps'); z.slot.lamps.value = l || z.slot.a.value; z.slot.power.value = l ? this.hero.lampPower.value : 0; z.evening.visible = lamps > 0;
    if (ease.phone) for (const [step, t] of z.maps) if (step !== s.a && step !== s.b && t !== z.slot.a.value && t !== z.slot.b.value && t !== z.slot.lamps.value) { z.maps.delete(step); z.asked.delete(step); t.dispose(); } // a phone keeps only the light of this hour
  }

  /** The light of rooms further off follows the hours too, one picture at a time, so that nothing changes before one's eyes on the way in. Hours long past are let go. */
  private keepLit() {
    const z = this.zones[this.turn = (this.turn + 1) % this.zones.length]; if (z.state !== 'here') return; const { a, b, w } = this.hero.slotsAt(this.now.hours), need = [w < .5 ? a : b, w < .5 ? b : a, ...this.now.lamps > 0 ? ['lamps'] : []];
    for (const [step, t] of z.maps) if (z.maps.size > 4 && !need.includes(step) && step !== 'lamps' && t !== z.slot.a.value && t !== z.slot.b.value && t !== z.slot.lamps.value) { z.maps.delete(step); z.asked.delete(step); t.dispose(); }
    if (need.every(s => z.maps.has(s))) { if (!z.seen) this.lit(z); return; } if (this.lighting) return; const step = need.find(s => !z.asked.has(s)); if (step) this.lighting = this.light(z, step).finally(() => (this.lighting = null));
  }
  /** It knows by now where the visitor stands. */ placed = false;
  /** Of the pieces wanted where the visitor stands, how large a part is in. */
  get nearby(): number { if (!this.placed) return 0; const all = this.zones.filter(z => z.state !== 'missing' && (z.state === 'here' || this.wanted(z))); return all.length ? all.filter(z => z.state === 'here').length / all.length : 1; }
  /** How many pieces are in, of how many. */
  get share(): [number, number] { return [this.zones.filter(z => z.state === 'here' || z.state === 'missing').length, this.zones.length]; }

  // ---- every frame
  private close: Zone | null = null;
  /** Upper millstones, and where each stands. */ private readonly runners: { o: THREE.Object3D; x: number; z: number; by: number }[] = [];
  /** The upper stone goes round with the hand on its peg: one turn in two seconds, clockwise from above, beginning on the far side. */
  grind(people: readonly { phase: string; clip: string; clipT: number; yaw: number; pos: readonly number[] }[]) {
    for (const r of this.runners) { const p = people.find(q => q.phase === 'at' && q.clip === 'grind' && Math.hypot(q.pos[0] - r.x, q.pos[2] - r.z) < .8); if (!p) continue; const a = -Math.PI / 2 - Math.PI * p.clipT, left = Math.cos(a), ahead = -Math.sin(a), c = Math.cos(p.yaw), s = Math.sin(p.yaw); r.o.rotation.y = Math.PI / 2 - r.by - Math.atan2(ahead * s - left * c, ahead * c + left * s); }
  }
  private surround(z: Zone) { this.close = z; if (z.mirror) for (const n of this.hero.around) n.value = z.mirror; }
  /** Furniture of the main rooms, and the room each piece stands in. */ private readonly kept: [THREE.Object3D, string][] = [];
  keep(o: THREE.Object3D, room: string) { this.kept.push([o, room]); o.visible = this.seen.has(room); }
  private show(seen: Set<string>) { this.seen = seen; for (const [o, r] of this.kept) o.visible = seen.has(r) && (this.whole || this.inSlice(o, r)); const main = this.hero; main.reveal(['entry', 'atrium', 'tablinum'].some(r => seen.has(r)), seen.has('peristyle'), ['peristyle', 'loggia', 'lightcourt', 'hall'].some(r => seen.has(r)) || !seen.size); if (!ease.phone) { const at = this.hereNow; main.showBeds(...this.eyeAt, (x, y, r) => { const q = this.built.roomAt(x, y); return this.whole || !q || q === at || seen.has(q) && shows(this.sight.through.get(q), this.eyeAt, x, y, r); }); } if (!this.whole && !ease.phone) for (const m of main.pieces) if (m.visible) m.visible = (m.name[0] === 'A' ? HALLS : COURT).some(r => seen.has(r) && this.inSlice(m, r) && !this.behind(m, r)); for (const z of this.zones) { z.seen = [...z.rooms].some(r => seen.has(r)); if (z.state === 'here') { const outside = this.whole || this.air && (!ease.phone || z.near < 46); /* its outer walls and its roof */ z.fine.visible = z.seen || outside; if (z.fine.visible) { for (const [o, r] of z.inside) o.visible = seen.has(r) && (!o.userData.evening || this.hero.glow(r) > .04) && (this.whole || (z.casting || this.inSlice(o, r)) && !this.behind(o, r, z.id === 'granary' ? this.barn : null)); if (!ease.phone) for (const m of z.outer) m.layers.mask = !this.whole && this.veil.hidden(m) ? m.castShadow ? 1 << SHADE : 0 : 1; } } } }
  private readonly round = new WeakMap<THREE.Object3D, [number, number, number]>(); private readonly eyeAt: [number, number] = [0, 0]; private eyeY = 1.6; private air = true; /** Rooms are shown whole while a picture is taken from somewhere other than the eye. */ private whole = false;
  /** Through a far doorway only part of a room shows: what stands beside that part need not be drawn. */
  private inSlice(o: THREE.Object3D, room: string): boolean { let c = this.round.get(o); if (!c) { const b = new THREE.Box3().setFromObject(o); if (b.isEmpty()) return true; c = [(b.min.x + b.max.x) / 2, (b.min.z + b.max.z) / 2, Math.hypot(b.max.x - b.min.x, b.max.z - b.min.z) / 2 + .4]; this.round.set(o, c); } return shows(this.sight.through.get(room), this.eyeAt, ...c); }
  /** Is this, in a room looked into over the walls, wholly behind one? Rooms seen through a door have their slices for that. */
  private behind(o: THREE.Object3D, room: string, apart: Apart | null = null) { return !ease.phone && room !== this.hereNow && this.sight.through.get(room) === null && this.veil.hidden(o, apart); }
  /** The room the visitor stands in. */ private hereNow: string | null = null;
  /** Can any part of something upright (its foot, its height, its half width) be seen in one of these rooms? Null is the open air. */
  glimpse(rooms: (string | null)[], x: number, y: number, z: number, high: number, wide: number): boolean {
    if (ease.phone || this.whole || Math.hypot(x - this.eyeAt[0], z - this.eyeAt[1]) < 4) return true; let open = false;
    for (const r of rooms) { if (r === null || this.sight.open(r)) { open ||= this.air || r !== null && this.seen.has(r); continue; } if (!this.seen.has(r)) continue; const s = this.sight.through.get(r); if (s ? shows(s, this.eyeAt, x, z, wide) : true) return true; }
    if (!open) return false; for (const a of [0, 1.57, 3.14, 4.71]) for (const h of [.15, .5, .95]) if (!this.veil.blocks(x + Math.cos(a) * wide, y + high * h, z + Math.sin(a) * wide)) return true; return false;
  }
  /** What of all this stands wholly behind walls. */ readonly veil: Veil; private barn: Apart | null = null; /** The granary stands apart, so the house does not know its room. */ private loft: ((x: number, z: number) => string | null) | null = null;
  /** Shows what a place's reflections need, takes the picture elsewhere, and hides it again. Null while that place is out of sight. */
  prepare(e: { id: string; at: readonly number[] }, always = false): (() => void) | null { const was = this.seen; if (always ? !MAIN.has(e.id) && this.zones.find(z => z.id === e.id)?.state !== 'here' : !(e.id === 'atrium' ? ['entry', 'atrium'].some(r => was.has(r)) : e.id === 'study' ? was.has('tablinum') : e.id === 'garden' ? was.has('peristyle') : this.zones.find(z => z.id === e.id && z.state === 'here')?.seen)) return null; this.whole = true; this.show(new Set([...was, ...this.sight.from(e.at[0], e.at[1], e.at[2], this.shut)])); return () => { this.whole = false; this.look(); this.show(was); }; }
  /** Rooms in sight of the eye, through doorways and, out of doors, over the walls. */
  private look(): Set<string> { const [x, z] = this.eyeAt, seen = this.sight.from(x, this.eyeY, z, this.shut); this.air = this.sight.air; if (this.air) for (const q of OUTDOOR) if (this.overWalls(q.id, x, z)) for (const r of q.open) if (!seen.has(r)) { seen.add(r); this.sight.through.set(r, null); } if (ease.phone) for (const r of seen) if (this.farOff(r, x, z)) seen.delete(r); return seen; }
  /** On a phone what lies far behind doors and walls is left out. */
  private farOff(room: string, x: number, z: number) { const own = this.zones.find(q => q.rooms.has(room)), out = own && OUTDOOR.some(q => q.id === own.id), r = this.built.complex.rooms.find(q => q.id === room)?.rect ?? own?.rects[0]; return !!r && gap(r, x, z) > (out ? 46 : 34); }
  update(warm: Warm, hours: number, lamps: number) {
    this.now = { hours, lamps }; const [x, y0, z] = this.sim.eye; this.eyeY = y0; this.hero.casting(x, z); this.eyeAt[0] = x; this.eyeAt[1] = z; this.hereNow = this.built.roomAt(x, z) || this.loft?.(x, z) || null; if (!ease.phone) this.veil.step(this.at3.set(x, y0, z)); const seen = this.look(); if (seen.has('terrace')) seen.add('stairs'); /* the farmyard's walls and gate can be seen from anywhere out of doors */ this.show(seen); const here = this.built.roomAt(x, z), under = !!here && !this.sight.open(here); /* indoors nothing may shine as if it stood in the sun outside */ let next: Zone | null = null, best: Zone | null = null, d0 = 1e9;
    for (const q of this.zones) { q.near = Math.min(...q.rects.map(r => gap(r, x, z))); if ((q.state === 'far' || q.state === 'resting') && this.wanted(q) && (!next || q.near - (q.seen ? 20 : 0) < next.near - (next.seen ? 20 : 0))) next = q; if (ease.phone && q.state === 'here' && !q.seen && q.near > (OUTDOOR.some(o => o.id === q.id) ? 40 : 28) && q !== this.close) this.rest(q); if (q.state === 'here') { const fine = q.near < (OUTDOOR.some(o => o.id === q.id) ? 30 : 10) * ease.shade; /* from further off the shadows of the plain walls do */ if (fine !== q.casting) { q.casting = fine; for (const m of q.casts) m.castShadow = fine; } q.far = !fine && q.near > 22 * ease.shade; if (q.seen || q.near < 12) this.lit(q); const d = q.near - (q === this.close ? 1.5 : 0); if (q.mirror && d < d0 && (!under || q.near === 0 || !AIRY.has(q.id))) { d0 = d; best = q; } } }
    this.placed = true; for (const q of this.zones) if (q.mirror) q.level.value = this.hero.brightness(...q.from) ?? .1; if (best && best !== this.close) this.surround(best); if (this.close) { this.hero.aroundLevel.value = this.close.level.value; this.hero.aroundOpen.value = /^(yard|cells)$/.test(this.close.id) ? 1 : 0; } if (!ease.phone) this.keepLit(); if (next && !this.busy) { const q = next; if (!ease.phone) for (const a of this.zones.filter(o => o !== q && o.state === 'far' && !o.files).sort((m, n) => m.near - n.near).slice(0, Math.max(0, 3 - this.zones.filter(o => o.state === 'far' && o.files).length))) void this.files(a).catch(() => { a.files = null; }); this.busy = q.coming = this.bring(q, warm).catch(e => { q.state = 'missing'; console.warn(`The rooms of "${q.id}" could not load:`, e); }).finally(() => (this.busy = null)); }
  }
  private horizon: Horizon | null = null; private readonly at3 = new THREE.Vector3();
  /** Does the house hide the top of whatever stands there? */
  /** Where the eye may be in a moment. What cannot be seen from any of these places need not be drawn. */
  around(eye: THREE.Vector3, r: number, into: { at: THREE.Vector3; last: number[] }[]) { (this.horizon ??= new Horizon(this.built)).around(eye, r, into); }
  hides(eye: THREE.Vector3, x: number, y: number, z: number, last: number[]) { return !(this.horizon ??= new Horizon(this.built)).point([eye.x, eye.y, eye.z], x, y, z, last); }
   private readonly looked = new Map<string, { at: string; seen: boolean }>();
  /** Can this open-air piece be seen from here, or does the house stand in the way? Asked anew every metre. */
  private overWalls(id: string, x: number, z: number): boolean {
    const zone = this.zones.find(q => q.id === id); if (!zone) return true; const at = `${Math.round(x)},${Math.round(z)},${zone.state}`, was = this.looked.get(id); if (was?.at === at) return was.seen;
    if (zone.state === 'here' && zone.bounds.isEmpty()) zone.fine.traverse(o => { const g = (o as THREE.Mesh).isMesh && !(o as THREE.InstancedMesh).isInstancedMesh ? (o as THREE.Mesh).geometry : null; if (g) { if (!g.boundingBox) g.computeBoundingBox(); o.updateWorldMatrix(true, false); zone.bounds.union(g.boundingBox!.clone().applyMatrix4(o.matrixWorld)); } });
    const b = zone.bounds, r = zone.rects[0], flat: Rect = b.isEmpty() ? r : [b.min.x, b.min.z, b.max.x - b.min.x, b.max.z - b.min.z], seen = (this.horizon ??= new Horizon(this.built)).sees([x, 1.75, z], flat, b.isEmpty() ? 6 : b.max.y); this.looked.set(id, { at, seen }); return seen;
  }
  /** Is it time to fetch this piece? What stands in the open is seen from far away, so it comes early. */
  wanted(z: Zone) { return !ease.phone || z.near < (ease.phone ? 9 : 15) || z.seen && z.near < (OUTDOOR.some(q => q.id === z.id) ? ease.phone ? 46 : 130 : ease.phone ? 26 : 40); }
  /** Resolves when every room near enough to matter is in, with its light. */
  async settled() { for (let i = 0; i < 20; i++) { if (this.busy) await this.busy; const [x, , z] = this.sim.eye; for (const q of this.zones) q.near = Math.min(...q.rects.map(r => gap(r, x, z))); if (!this.busy && !this.zones.some(q => (q.state === 'far' || q.state === 'resting') && this.wanted(q))) break; await new Promise(r => setTimeout(r, 20)); }
    const { a, b } = this.hero.slotsAt(this.now.hours); await Promise.all(this.zones.filter(q => q.state === 'here' && (q.seen || q.near < 12)).flatMap(q => [this.light(q, a), this.light(q, b), this.now.lamps > 0 ? this.light(q, 'lamps') : null])); }
}
