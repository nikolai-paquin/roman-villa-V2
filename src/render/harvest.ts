import { ease } from './ease.ts';
import * as THREE from 'three/webgpu';
import { cameraViewMatrix, float, length, mix, mx_noise_float, mx_worley_noise_vec2, normalView, positionLocal, positionViewDirection, positionWorld, smoothstep, time, uniform, uv, vec2, vec3, vec4 } from 'three/tsl';
import type { Person } from '../engine/people.ts';
import type { Sim } from '../engine/sim.ts';
import type { Hero } from './hero.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
type P3 = [number, number, number];
type Parts = { material: string; geometry: THREE.BufferGeometry }[];
const HX = 64, HZ = 33.5, clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v)), BASKET = 20;
/** Press measures, as the model was built: the beam's pin and underside, the stone bed's top, a press bag, the boards on top, the drum. */
const PIN = [1.2, 1.35], BED = [3.2, .906], BAG = .086, BOARDS = .176, DRUM = [9.2, .74], ROWS = [2.3, 6.4];
/** Where baskets stand on the cart, from the front to the open back. */
const ON_CART: [number, number][] = [.84, .28, -.28, -.84].flatMap(u => [-.46, 0, .46].map(v => [u, v] as [number, number]));
const jig = (i: number, k = 1) => (Math.sin(i * 12.9898 * k) * 43758.5453 % 1 + 1) % 1;

/** Copies of one object made of several parts. */
class Many {
  readonly meshes: THREE.InstancedMesh[]; private n = 0; private readonly o = new THREE.Object3D(); private was = -1;
  constructor(parts: Parts, count: number, mat: (name: string) => THREE.Material, into: THREE.Object3D) { this.meshes = parts.map(p => { const m = new THREE.InstancedMesh(p.geometry, mat(p.material), count); m.castShadow = m.receiveShadow = true; m.boundingSphere = this.ball; m.count = 0; m.layers.set(1); into.add(m); return m; }); for (const m of this.meshes) { m.geometry.computeBoundingSphere(); const s = m.geometry.boundingSphere!; this.reach = Math.max(this.reach, s.center.length() + s.radius); } }
  /** All of them together lie in here. */ private readonly ball = new THREE.Sphere(); private readonly span = new THREE.Box3(); private readonly at = new THREE.Vector3(); private reach = 0;
  start() { this.n = 0; this.span.makeEmpty(); }
  put(x: number, y: number, z: number, turn: number, on?: THREE.Matrix4, scale = 1) { const o = this.o; o.position.set(x, y, z); o.rotation.set(0, turn, 0); o.scale.setScalar(scale); o.updateMatrix(); if (on) o.matrix.premultiply(on); this.span.expandByPoint(this.at.setFromMatrixPosition(o.matrix)); for (const m of this.meshes) m.setMatrixAt(this.n, o.matrix); this.n++; }
  end() { if (this.n) { this.span.getBoundingSphere(this.ball); this.ball.radius += this.reach; } for (const m of this.meshes) { m.count = this.n; m.visible = this.n > 0 && !this.hidden(); m.instanceMatrix.needsUpdate = true; } this.was = this.n; }
  get shown() { return this.was; }
  /** Do walls stand before all of them? */
  private hidden() { const b = this.span, r = this.reach; if (!Many.behind || ease.phone) return false; for (const x of [b.min.x - r, (b.min.x + b.max.x) / 2, b.max.x + r]) for (const z of [b.min.z - r, (b.min.z + b.max.z) / 2, b.max.z + r]) for (const y of [b.min.y + .1, b.max.y + r]) if (!Many.behind(x, y, z)) return false; return true; }
  /** Is this point out of sight behind walls? */ static behind: ((x: number, y: number, z: number) => boolean) | null = null;
}

interface Stream { mesh: THREE.Mesh; on: N; now: number }
/** Everything the vintage moves: the cart and its baskets, grapes, juice, the two presses, and berries that fall. It only shows what the simulation says there is. */
export class HarvestView {
  readonly group = new THREE.Group(); private readonly sim: Sim; private readonly hero: Hero; private readonly mat = (name: string) => this.hero.looseMaterial(name);
  private body: THREE.Object3D | null = null; private readonly wheels: THREE.Object3D[] = []; private full: Many | null = null; private empty: Many | null = null; private readonly lie = new THREE.Object3D();
  private press: { beam: THREE.Object3D; drum: THREE.Object3D; rope: THREE.Object3D; bags: THREE.Object3D[]; chocks: THREE.Object3D[]; boards: THREE.Object3D; angle: number; turn: number; from: number | null; stage: number }[] = []; private readonly level = new Map<string, { o: THREE.Object3D; y: number }>(); private readonly streams = new Map<string, Stream>();
  /** What the visitor carries, held low in view. */ readonly held = new THREE.Group(); private heldAs = '';
  constructor(sim: Sim, hero: Hero, behind: typeof Many.behind = null) { Many.behind = behind; this.sim = sim; this.hero = hero; this.group.name = 'harvest'; this.berries(); }
  private make(name: string) { const parts = this.hero.loose.get(name) as Parts | undefined; if (!parts) return null; const g = new THREE.Group(); for (const p of parts) { const m = new THREE.Mesh(p.geometry, this.mat(p.material)); m.castShadow = m.receiveShadow = true; g.add(m); } g.name = name; return g; }

  // ---- the cart
  /** Once the cart's pieces are here. */
  cartIn() {
    if (this.body || !this.sim.cart) return; const b = this.make('cart_body'); if (!b) return; this.body = b; this.group.add(this.lie); this.lie.add(b); this.lie.rotation.order = 'YZX'; for (const s of [-1, 1]) { const w = this.make('cart_wheel'); if (!w) continue; w.position.set(0, .6, s * this.sim.cart.def.half); w.rotation.order = 'YXZ'; if (s < 0) w.rotation.y = Math.PI; this.wheels.push(w); this.lie.add(w); }
    const rope = this.make('yoke_rope'); if (rope) { rope.position.set(this.sim.cart.def.pole, 1.15, 0); this.lie.add(rope); }
    b.traverse(o => o.layers.set(1)); this.lie.traverse(o => o.layers.set(1)); const f = this.hero.loose.get('grape_basket'), e = this.hero.loose.get('empty_basket'); if (f) this.full = new Many(f as Parts, 44, this.mat, this.group); if (e) this.empty = new Many(e as Parts, 44, this.mat, this.group);
  }
  /** How high the yoke holds the pole's end (world height), or null when it lies on the ground. */ hitch: number | null = null; private tilt = 0;
  private moveCart(dt: number) {
    const c = this.sim.cart; if (!c || !this.body) return; const l = c.lie(), end = c.def.pole, up = this.hitch !== null ? Math.asin(clamp((this.hitch - l.y - 1.15) / end, -.2, .2)) : l.pitch - Math.asin((1.15 - .16) / end); this.tilt += (up - this.tilt) * (Math.abs(up - this.tilt) > .15 ? 1 : 1 - Math.exp(-dt * 5)); const p = this.tilt, back = .6 * Math.sin(p); // it tips about its axle, not about the ground
    this.lie.position.set(c.axle[0] + Math.cos(c.yaw) * back, l.y + .6 * (1 - Math.cos(p)), c.axle[1] + Math.sin(c.yaw) * back); this.lie.rotation.set(-l.roll, -c.yaw, p); this.lie.updateMatrixWorld(true); this.wheels.forEach((w, i) => { w.rotation.z = (i ? -1 : 1) * c.rolled[i] / .6; });
    const h = this.sim.harvest, on = this.lie.matrixWorld, F = Math.ceil(h.get('cart') / BASKET - 1e-6), E = Math.min(12 - F, Math.round(h.get('empties'))); this.full?.start(); this.empty?.start();
    for (let i = 0; i < F; i++) this.full?.put(ON_CART[i][0] + jig(i) * .04, .92, ON_CART[i][1] + jig(i, 3) * .03, i * 2.1, on); for (let i = 0; i < E; i++) { const [u, v] = ON_CART[11 - i]; this.empty?.put(u + jig(i, 5) * .05, .92, v, i * 1.7, on); }
    // the pickers' baskets along the foot of the vineyard wall, clear of where the carter walks, waiting for the cart
    const ready = Math.ceil(h.get('rowend') / BASKET - 1e-6); for (let i = 0; i < 24; i++) { const x = 166.1 - (i >> 1) * .47 + jig(i, 7) * .05, z = 78.02 - (i % 2) * .43 + jig(i, 9) * .04, y = c.groundAt(x, z) - .01; (i < ready ? this.full : this.empty)?.put(x, y, z, i * 2.7); }
    this.full?.end(); this.empty?.end();
  }

  // ---- the press room
  /** Once the press room is here: hangs its moving parts and says which room each is in. */
  pressIn(room: THREE.Object3D, inside: [THREE.Object3D, string][]) {
    const put = (name: string, x: number, y: number, z: number) => { const o = this.make(name); if (!o) return null; o.position.set(HX + x, y, HZ + z); room.add(o); inside.push([o, 'press']); return o; };
    for (const z of ROWS) { const beam = put('press_beam', PIN[0], PIN[1], z), drum = put('press_drum', DRUM[0], DRUM[1], z), rope = put('press_rope', DRUM[0], DRUM[1], z), boards = put('press_boards', BED[0], 1.2, z); if (!beam || !drum || !rope || !boards) return; const some = (n: string) => [0, 1, 2, 3].map(i => { const o = put(n, BED[0] + (jig(i + z) - .5) * .02, 1, z + (jig(i + z, 2) - .5) * .02)!; o.rotation.y = i * 1.9 + z; return o; }); const bags = some('frail'), chocks = some('press_chock'); chocks.forEach((c, i) => { c.rotation.y = i % 2 ? Math.PI / 2 : 0; }); this.press.push({ beam, drum, rope, boards, bags, chocks, angle: .035, turn: 0, from: null, stage: 0 }); }
    const lv = (id: string, name: string, x: number, y: number, z: number) => { const o = put(name, x, y, z); if (o) this.level.set(id, { o, y }); }; lv('tank', 'tank_grapes', 12.35, .4, 2.1); lv('pulp', 'pulp_heap', 12.35, .345, 2.1); lv('vat', 'vat_must', 12.5, .1, 7.7); lv('jar-2', 'jar_must', 17, .1, 1.9); lv('jar-1', 'jar_must', 17, .1, 3.95); for (const id of ['vat', 'jar-1', 'jar-2']) { const l = this.level.get(id); if (l) this.froth(l.o); } lv('lora', 'jar_skins', 17, .1, 6);
    for (const [id, r] of [['jar-1', 'wineyard'], ['jar-2', 'wineyard'], ['lora', 'wineyard']]) { const l = this.level.get(id); if (l) inside.find(q => q[0] === l.o)![1] = r; }
    // juice: over the stone lips, along the channel in the floor, into the vat
    const fall = (id: string, x: number, y: number, z: number, dz: number, r: number) => { const c = new THREE.CatmullRomCurve3([[0, y, 0], [0, y - .012, dz * .4], [0, y - .12, dz * .8], [0, .02, dz]].map(p => new THREE.Vector3(HX + x + p[0], p[1], HZ + z + p[2]))); this.stream(id, new THREE.TubeGeometry(c, 14, r, 7), room, inside, true); };
    fall('tank', 13.07, .408, 3.105, .06, .016); fall('bed-1', BED[0], .872, 3.36, .09, .011); fall('bed-2', BED[0], .872, 5.34, -.09, .011);
    const run = (id: string, a: [number, number], b: [number, number], w = .085, y = .0075) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), g = new THREE.PlaneGeometry(l, w * 2, Math.max(1, Math.round(l * 3)), 2).rotateX(-Math.PI / 2); g.rotateY(-Math.atan2(b[1] - a[1], b[0] - a[0])).translate(HX + (a[0] + b[0]) / 2, y, HZ + (a[1] + b[1]) / 2); const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setX(i, u.getX(i) * l); this.stream(id, g, room, inside, false); };
    run('bed-1', [3.2, 3.42], [3.2, 4.93]); run('bed-2', [3.2, 5.28], [3.2, 4.77]); run('beds', [3.12, 4.85], [12.59, 4.85], .085, .0085); run('tank', [13.07, 3.15], [13.07, 4.93]); run('tank', [13.15, 4.85], [12.42, 4.85], .085, .0095); run('any', [12.5, 4.77], [12.5, 6.95], .085, .0088);
    { const c = new THREE.CatmullRomCurve3([[12.5, .012, 6.9], [12.5, .01, 6.96]].map(p => new THREE.Vector3(HX + p[0], p[1], HZ + p[2]))); void c; }
  }
  /** Fermenting juice: dark and shining, with small bubbles that crowd together at the edge and drift about in rafts. */
  private froth(o: THREE.Object3D) {
    const m = o.children.find(c => (c as THREE.Mesh).isMesh) as THREE.Mesh | undefined; if (!m) return; for (const c of [...o.children]) if (c !== m) o.remove(c); m.geometry.computeBoundingBox(); const R = m.geometry.boundingBox!.max.x, p = (positionLocal as N).xz, slow = (time as N).mul(.035), n = (k: number, w = 1): N => (mx_noise_float as N)(vec3(p.mul(k), slow.mul(w)));
    const drift = vec2(n(2.1), n(2.1, 1.3).add(3)).mul(.05), cells = (k: number): N => (mx_worley_noise_vec2 as N)(vec3(p.add(drift).mul(k), slow.mul(2))), rim = float(R).sub(length(p)).add(n(4).mul(.05)).add(n(13).mul(.02)), thick = smoothstep(.1, .015, rim).max(smoothstep(.12, .42, n(5.5).add(n(17).mul(.35))).mul(.85));
    const big = cells(42), small = cells(105), wall = (c: N) => smoothstep(.16, .0, c.y.sub(c.x)), dome = (c: N) => float(1).sub(c.x.mul(1.25)).clamp(0, 1), foam = thick.mul(mix(.55, 1, smoothstep(-.2, .3, n(30)))), lit = wall(big).mul(.35).add(wall(small).mul(.3)).add(dome(small).mul(.4)), cover = smoothstep(.12, .6, foam.add(lit.mul(.35).sub(.12)));
    const s = new THREE.MeshStandardNodeMaterial({ metalness: 0 }); s.colorNode = mix(vec3(.028, .004, .01), mix(vec3(.2, .04, .07), vec3(.56, .27, .33), lit.clamp(0, 1)), cover); s.roughnessNode = mix(float(.07), float(.42), cover); const h = dome(small).mul(.6).add(dome(big).mul(.5)).mul(cover); s.normalNode = (normalView as N).add((cameraViewMatrix as N).mul(vec4(h.dFdx().mul(-1.4).clamp(-.35, .35), 0, h.dFdy().mul(1.4).clamp(-.35, .35), 0)).xyz).normalize();
    this.hero.movable(s, 1.3); m.material = s; m.castShadow = false;
  }
  /** Moving juice: dark red, shining, sliding along its length. */
  private stream(id: string, g: THREE.BufferGeometry, room: THREE.Object3D, inside: [THREE.Object3D, string][], falls: boolean) {
    let s = this.streams.get(id); const on = s?.on ?? uniform(0), m = new THREE.MeshStandardNodeMaterial({ transparent: true, depthWrite: false, metalness: 0, side: falls ? THREE.DoubleSide : THREE.FrontSide }), q = uv() as N, speed = falls ? 2.2 : .55, a = vec2(q.x.mul(falls ? 3 : 7).sub((time as N).mul(speed * (falls ? 3 : 5))), q.y.mul(falls ? 4 : 5)), wave: N = (mx_noise_float as N)(vec3(a, (time as N).mul(.6)));
    const fine: N = (mx_noise_float as N)(vec3(a.mul(2.7), (time as N).mul(1.1))); m.colorNode = mix(vec3(.13, .012, .03), vec3(.42, .11, .16), smoothstep(.15, .75, wave.add(fine.mul(.5)))); m.roughnessNode = float(.09); m.normalNode = (normalView as N).add(vec3(wave, fine, 0).mul(falls ? .3 : .16)).normalize();
    const edge: N = falls ? float(1) : smoothstep(0, .16, q.y).mul(smoothstep(1, .84, q.y)), rim: N = (positionViewDirection as N).dot(normalView).abs().oneMinus().pow(3); m.opacityNode = edge.mul(on).mul(rim.mul(.25).add(falls ? .82 : .78)); this.hero.movable(m, 1.4); void positionWorld;
    const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; mesh.renderOrder = 2; room.add(mesh); inside.push([mesh, 'press']); if (!s) this.streams.set(id, (s = { mesh, on, now: 0 }));
  }
  private movePress(dt: number) {
    const h = this.sim.harvest, k = 1 - Math.exp(-dt * 1.6);
    this.press.forEach((p, i) => { const bed = h.get(`bed-${i + 1}`), cake = h.get(`cake-${i + 1}`), was = bed + cake / .6, bags = Math.min(4, Math.ceil(was / 22.5 - .02)), done = was > .5 ? clamp(cake / .6 / was) : 0; p.stage += (done - p.stage) * (Math.abs(done - p.stage) > .5 ? 1 : k);
      const each = BAG * (1 - .46 * p.stage); let y = BED[1]; p.chocks.forEach((c, j) => { c.visible = c.visible && j >= bags; }); p.bags.forEach((b, j) => { b.visible = b.visible && j < bags; if (j < bags) { b.position.y = y; b.scale.set(1 + .035 * p.stage, each / BAG, 1 + .035 * p.stage); y += each; } }); p.chocks.forEach((c, j) => { if (j >= bags) { c.position.y = y; y += BAG; } }); p.boards.position.y = y; const top = y + BOARDS;
      const work = cake > .3 || (this.sim.harvest.flow.get(`cake-${i + 1}`) ?? 0) > 0, want = Math.asin((top - PIN[1]) / (BED[0] - PIN[0])) + (work ? 0 : .03); p.angle += (want - p.angle) * k; p.beam.rotation.z = p.angle; const tip = PIN[1] + (DRUM[0] - PIN[0]) * Math.sin(p.angle); p.rope.scale.y = Math.max(.1, tip - DRUM[1]);
      p.drum.rotation.z = this.winding(i, dt, p); });
  }
  /** The drum turns with the hands on its bars: a quarter turn for each pull, then the pawl holds it. When the pull begins and ends, and how long one round takes. */
  pull: [number, number, number] = [.3, 1.62, 3];
  private winding(i: number, dt: number, p: { turn: number; from: number | null }) {
    const spot = `winch-${i + 1}`, who = this.sim.people.find(q => q.phase === 'at' && q.clip === 'winch' && q.spot?.id === spot), [a, b, long] = this.pull, Q = Math.PI / 2;
    if (who) { const n = Math.floor(who.clipT / long), t = who.clipT - n * long, s = clamp((t - a) / (b - a)), to = (p.from ??= Math.round(p.turn / Q) * Q + n * Q) - (n + s * s * s * (10 - 15 * s + 6 * s * s)) * Q; p.turn += (to - p.turn) * Math.min(1, dt * 9 + (n || t > a ? 1 : 0)); return p.turn; }
    p.from = null; if ((this.sim.turns.get(`help-winch-${i + 1}`) ?? 0) > 0) p.turn -= 1.05 * dt; return p.turn;
  }
  private moveLevels(dt: number) {
    const h = this.sim.harvest, k = 1 - Math.exp(-dt * 2.5), to = (id: string, y: number) => { const l = this.level.get(id); if (!l) return; l.y += (y - l.y) * (Math.abs(y - l.y) > .12 ? 1 : k); l.o.position.y = l.y; l.o.visible = l.o.visible && h.get(id) > .5; };
    to('tank', .33 + .33 * h.full('tank') ** .85); to('vat', .07 + .5 * h.full('vat')); for (const j of ['jar-1', 'jar-2']) to(j, .03 + .27 * h.full(j)); to('lora', .03 + .25 * h.full('lora')); const p = this.level.get('pulp'); if (p) { p.o.scale.y = .06 + .62 * h.full('pulp') ** .8; p.o.visible = p.o.visible && h.get('pulp') > 1; }
    const f = (id: string) => clamp((h.flow.get(id) ?? 0) * 9), tread = f('pulp'), a = f('cake-1') * .8, b = f('cake-2') * .8; for (const [id, v] of [['tank', tread], ['bed-1', a], ['bed-2', b], ['beds', Math.max(a, b)], ['any', Math.max(tread, a, b)]] as const) { const s = this.streams.get(id); if (s) { s.now += (v - s.now) * (1 - Math.exp(-dt * (v > s.now ? 1.2 : .5))); s.on.value = s.now < .02 ? 0 : s.now ** .5; } }
  }

  // ---- things that fall
  private readonly bits: { p: THREE.Vector3; v: THREE.Vector3; t: number; floor: number }[] = []; private berry!: THREE.InstancedMesh; private next = 0; private pour!: THREE.Mesh; private readonly pourOn = uniform(0); private readonly o = new THREE.Object3D();
  private berries() {
    const m = new THREE.MeshStandardNodeMaterial({ roughness: .42, metalness: 0 }); m.color.set('#3a2140'); this.hero.movable(m, .8); this.berry = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.0115, 1), m, 260); this.berry.frustumCulled = false; this.berry.castShadow = true; this.berry.layers.set(1); this.berry.visible = false; const c = new THREE.Color(); for (let i = 0; i < 260; i++) { this.bits.push({ p: new THREE.Vector3(), v: new THREE.Vector3(), t: 0, floor: 0 }); this.berry.setColorAt(i, c.setHSL(.86 - .16 * jig(i), .3 + .2 * jig(i, 2), .5 + .4 * jig(i, 3))); } this.group.add(this.berry);
    const j = new THREE.MeshStandardNodeMaterial({ transparent: true, metalness: 0, side: THREE.DoubleSide }), q = uv() as N, w: N = (mx_noise_float as N)(vec3(q.x.mul(6).sub((time as N).mul(7)), q.y.mul(4), time)); j.colorNode = mix(vec3(.13, .012, .03), vec3(.4, .1, .15), smoothstep(.1, .7, w)); j.roughnessNode = float(.1); j.normalNode = (normalView as N).add(vec3(w, w.mul(.6), 0).mul(.25)).normalize(); j.opacityNode = (this.pourOn as N).mul(.88); this.hero.movable(j, 1.4); /* a shape from the start, or it could not be made ready behind the menu */ this.pour = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(new THREE.Vector3(), new THREE.Vector3(0, .1, 0)), 14, .001, 7), j); this.pour.visible = false; this.pour.frustumCulled = false; this.pour.layers.set(1); this.group.add(this.pour);
    this.fill(0); this.held.add(this.heap!, this.under);
  }
  /** Lets a few berries go from a tipped basket. */
  spill(from: P3, yaw: number, floor: number, count = 3) { for (let i = 0; i < count; i++) { const b = this.bits[this.next = (this.next + 1) % this.bits.length], a = yaw + (Math.random() - .5) * 1.1, s = .25 + Math.random() * .45; b.p.set(from[0] + (Math.random() - .5) * .24, from[1] + Math.random() * .08, from[2] + (Math.random() - .5) * .24); b.v.set(Math.cos(a) * s, -.2 - Math.random() * .5, Math.sin(a) * s); b.t = 1.4; b.floor = floor; } }
  private moveBits(dt: number) { let any = 0; for (const b of this.bits) { if (b.t <= 0) continue; b.t -= dt; b.v.y -= 9.8 * dt; b.p.addScaledVector(b.v, dt); if (b.p.y < b.floor) b.t = 0; if (b.t <= 0) continue; this.o.position.copy(b.p); this.o.updateMatrix(); this.berry.setMatrixAt(any++, this.o.matrix); } this.berry.count = any; this.berry.visible = any > 0; if (any) this.berry.instanceMatrix.needsUpdate = true; }
  /** Movement marks: when a basket is upside down and when a jar runs, in seconds. */ marks = { tip: [1.62, 2.55] as [number, number], pour: [2, 4] as [number, number] };
  private work(dt: number, eye: THREE.Vector3) {
    let who: Person | null = null; for (const p of this.sim.people) { if (p.phase !== 'at' || Math.hypot(p.pos[0] - eye.x, p.pos[2] - eye.z) > 16) continue; if (p.clip === 'pour' && p.clipT > this.marks.pour[0] && p.clipT < this.marks.pour[1] + .3) who = p; if (p.clip === 'tip' && p.clipT > this.marks.tip[0] && p.clipT < this.marks.tip[1]) { const c = Math.cos(p.yaw), s = Math.sin(p.yaw); if (Math.random() < dt * 60) this.spill([p.pos[0] + c * .68, p.groundY + 1.02, p.pos[2] + s * .68], p.yaw, p.groundY + .4, 4); } }
    const on = who ? clamp((who.clipT - this.marks.pour[0]) / .35) * clamp((this.marks.pour[1] + .3 - who.clipT) / .5) : 0; this.pour.visible = on > .02; this.pourOn.value = on; if (who && on > .02) { const c = Math.cos(who.yaw), s = Math.sin(who.yaw), x = who.pos[0], z = who.pos[2], y = who.groundY, at = (f: number, up: number) => new THREE.Vector3(x + c * f, y + up, z + s * f), old = this.pour.geometry; this.pour.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([at(...this.mouth), at(this.mouth[0] + .06, this.mouth[1] - .05), at(this.mouth[0] + .1, this.mouth[1] - .22), at(this.mouth[0] + .115, .08)]), 14, .013 * (.6 + .4 * on), 7); old.dispose(); }
  }
  /** Where the jar's mouth is while it pours: ahead of the feet, and height. */ mouth: [number, number] = [.5, .47];

  // ---- the visitor's own load
  private heap: THREE.InstancedMesh | null = null; private readonly under = new THREE.Mesh(new THREE.CircleGeometry(1, 40).rotateX(-Math.PI / 2)); private heaped = -1;
  /** Grapes in the visitor's basket, berry by berry, heaped as high as what has been cut. */
  private fill(share: number) {
    if (!this.heap) {
      const m = new THREE.MeshStandardNodeMaterial({ metalness: 0 }), p = (positionLocal as N), rub: N = (mx_noise_float as N)(p.mul(95)).mul(.6).add((mx_noise_float as N)(p.mul(260)).mul(.4)), bloom: N = smoothstep(-.32, .34, rub);
      m.colorNode = mix(vec3(1), vec3(2.5, 3.5, 3.3), bloom); m.roughnessNode = mix(float(.24), float(.62), bloom); this.hero.movable(m, .55); this.heap = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 3), m, 330); this.heap.frustumCulled = false; this.heap.receiveShadow = true;
      const d = new THREE.MeshStandardNodeMaterial({ color: '#160a14', roughness: 1 }); this.hero.movable(d, 0); this.under.material = d; for (const o of [this.heap, this.under]) o.layers.set(1);
    }
    const step = Math.round(share * 24); if (step === this.heaped) return; this.heaped = step; const y0 = -.212 + .216 * (step / 24) ** .5, R = .106 + .03 * (y0 + .212) / .216, o = this.o, c = new THREE.Color(), heads = Array.from({ length: 7 }, (_, i) => i ? [R * .66 * Math.cos(i * 1.047 + .4), R * .66 * Math.sin(i * 1.047 + .4)] : [0, 0]); let n = 0;
    for (const [count, drop] of [[190, 0], [130, .0145]] as const) for (let i = 0; i < count; i++) {
      const r = R * Math.sqrt((i + .5) / count), a = i * 2.39996 + drop * 90 + (jig(i, 3) - .5) * .2, x = r * Math.cos(a), z = r * Math.sin(a), k = heads.reduce((b, h, j) => Math.hypot(x - h[0], z - h[1]) < Math.hypot(x - heads[b][0], z - heads[b][1]) ? j : b, 0), d = Math.hypot(x - heads[k][0], z - heads[k][1]) / (R * .5), s = .0098 + .0026 * jig(i, 5); if (step < 5 && jig(k + 1, 7) > (step + 1) / 5) continue;
      o.position.set(x, y0 + .017 * (1 - d * d) - .02 * (r / R) ** 2 - drop + (jig(i, 9) - .5) * .008, z); o.rotation.set(jig(i) * 3, jig(i, 2) * 6, 0); o.scale.set(s, s * 1.12, s); o.updateMatrix(); this.heap.setMatrixAt(n, o.matrix); const ripe = jig(k + 2, 4) * .5 + jig(i, 6) * .5; this.heap.setColorAt(n++, c.setRGB(.028 + .055 * ripe * ripe, .012 + .012 * ripe, .034 + .012 * (1 - ripe)).multiplyScalar(.8 + .5 * jig(i, 8)));
    }
    o.rotation.set(0, 0, 0); o.scale.setScalar(1); this.heap.count = n; this.heap.instanceMatrix.needsUpdate = true; if (this.heap.instanceColor) this.heap.instanceColor.needsUpdate = true; this.under.position.set(-.152, y0 - .03, 0); this.under.scale.setScalar(step < 5 ? .001 : R + .014); this.heap.position.set(-.152, 0, 0);
  }
  private gone = 0; private readonly last = new THREE.Vector3();
  private carry(dt: number, camera: THREE.Camera) {
    const b = this.sim.burden, as = b ? b.kg < .01 ? 'basket_empty' : b.what === 'grapes' ? 'basket' : 'basket_pulp' : ''; if (as !== this.heldAs) { this.held.clear(); const o = as && (this.make(as === 'basket' ? 'basket_empty' : as) ?? this.make('empty_basket')); if (o) { o.traverse(c => c.layers.set(1)); this.held.add(o); if (as === 'basket') { this.fill(0); this.held.add(this.heap!, this.under); } } this.heldAs = o ? as : ''; }
    this.held.visible = !!b; if (!b) return; if (as === 'basket') this.fill(clamp(b.kg / (b.small ? 7.8 : BASKET))); this.gone += Math.min(.2, Math.hypot(camera.position.x - this.last.x, camera.position.z - this.last.z)); this.last.copy(camera.position); const s = Math.sin(this.gone * 4.2) * .012, want = new THREE.Vector3(.05 + s, -.62 + Math.abs(s) * .8, -.6), q = camera.quaternion, e = new THREE.Euler().setFromQuaternion(q, 'YXZ'); e.x = clamp(e.x, -.5, .18) * .55; e.z = 0; const level = new THREE.Quaternion().setFromEuler(e); this.held.position.copy(want.applyQuaternion(level).add(camera.position)); this.held.quaternion.copy(level); void dt;
  }
  update(dt: number, camera: THREE.Camera) { this.moveCart(dt); if (this.press.length) this.movePress(dt); this.moveLevels(dt); this.work(dt, camera.position); this.moveBits(dt); this.carry(dt, camera); }
}
