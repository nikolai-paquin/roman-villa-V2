import * as THREE from 'three/webgpu';
import type { Sim } from '../engine/sim.ts';
import { groundAt } from '../engine/nav.ts';
import { Flock } from '../engine/flock.ts';
import { Animals, type AnimalAt } from './animals.ts';
import './birds.ts';
import { Specks } from './specks.ts';
import { DogChain } from './chain.ts';
import type { Hero } from './hero.ts';
import { stand, type Objects } from './objects.ts';

/** The beasts of the farm: two oxen under the yoke by day and in their stalls at night, an old ox and the mule at home, the hens, and the grain thrown to them; and the creatures of the land, whom the simulation moves about. */
export class Herd {
  readonly group = new THREE.Group(); private readonly sim: Sim; private readonly animals: Animals; private readonly beasts: AnimalAt[]; private readonly flock: Flock | null; private readonly yoke = new THREE.Group(); private readonly corn: THREE.InstancedMesh; private readonly seeds: [number, number, number][] = []; private t = 0; private readonly specks: Specks | null; private readonly chain: DogChain | null; /** How often the watchdog's mouth has opened to bark, while it is being drawn. */ get barks() { return this.animals.barks('watchdog'); }
  /** Height of the yoke over the pole's end, or null while the cart stands without its oxen. */ hitch: number | null = null;
  private constructor(sim: Sim, animals: Animals, objects: Objects, hero: Hero) {
    this.sim = sim; this.animals = animals; this.group.name = 'herd'; this.group.add(animals.group, this.yoke); this.yoke.visible = false; this.specks = sim.world.creatures ? new Specks(sim.world.creatures, hero) : null; if (this.specks) this.group.add(this.specks.mesh); this.chain = sim.creatures?.watch ? new DogChain(sim, hero) : null; if (this.chain) this.group.add(this.chain.group);
    this.beasts = sim.world.beasts.map((b, i) => ({ id: b.id, kind: b.kind, x: b.home[0], y: 0, z: b.home[1], yaw: b.yaw, walked: 0, speed: 0, act: 'stand' as const, t: i * 37, ...(b.scale ? { scale: b.scale } : {}), ...(b.tint ? { tint: b.tint } : {}) }));
    const h = sim.world.hens, solid = sim.world.props.filter(p => p.solid && h && p.at[0] > h.rect[0] - 3 && p.at[0] < h.rect[0] + h.rect[2] + 3 && p.at[2] > h.rect[1] - 3 && p.at[2] < h.rect[1] + h.rect[3] + 3);
    const within = (x: number, z: number, r: number, b: { x: number; z: number; yaw: number; hw: number; hd: number }) => { const c = Math.cos(b.yaw), s = Math.sin(b.yaw), dx = x - b.x, dz = z - b.z; return Math.abs(dx * c + dz * s) < b.hw + r && Math.abs(-dx * s + dz * c) < b.hd + r; };
    const blocks = solid.map(p => ({ x: p.at[0], z: p.at[2], yaw: -(p.rotY ?? 0), hw: p.size[0] / 2, hd: p.size[2] / 2 })); this.flock = h ? new Flock(h.n, h.home, h.rect, (x, z) => groundAt(sim.world, x, z), (x, z, r) => blocks.some(b => within(x, z, r, b)) || !!sim.cart?.boxes(sim.yoked).some(b => within(x, z, r + .1, b))) : null;
    void objects.need('yoke').then(o => { if (!o) return; const m = stand(o); m.traverse(c => c.layers.set(1)); this.yoke.add(m); });
    const m = new THREE.MeshStandardNodeMaterial({ roughness: .8, metalness: 0 }); m.color.set('#b98f4c'); hero.movable(m, .3); this.corn = new THREE.InstancedMesh(new THREE.OctahedronGeometry(.0045, 0).scale(1.5, .7, .8), m, 220); this.corn.count = 0; this.corn.visible = false; this.corn.frustumCulled = false; this.corn.layers.set(1); this.corn.receiveShadow = true; this.group.add(this.corn); for (let i = 0; i < 220; i++) { const a = i * 2.39996, r = .72 * Math.sqrt((i + .5) / 220) * (.8 + .4 * Math.sin(i * 7.7) ** 2); this.seeds.push([Math.cos(a) * r, Math.sin(a) * r * .8, i * 1.7]); }
  }
  static async load(renderer: THREE.WebGPURenderer, sim: Sim, objects: Objects, hero: Hero) { return new Herd(sim, await Animals.load(renderer, hero), objects, hero); }
  private readonly l = new THREE.Vector3(); private readonly r = new THREE.Vector3(); private readonly m = new THREE.Matrix4(); private readonly o = new THREE.Object3D();
  update(dt: number, eye: THREE.Vector3) {
    const sim = this.sim, c = sim.cart, h = sim.hours, night = h < 5.6 || h > 18.4; this.t += dt; const list: AnimalAt[] = [];
    sim.herd().forEach(({ at, yaw, led }, i) => { const a = this.beasts[i], f = groundAt(sim.world, at[0] + Math.cos(yaw) * .6, at[1] + Math.sin(yaw) * .6), b = groundAt(sim.world, at[0] - Math.cos(yaw) * .6, at[1] - Math.sin(yaw) * .6); a.x = at[0]; a.z = at[1]; a.y = (f + b) / 2; a.pitch = Math.atan2(f - b, 1.2); a.yaw = yaw; a.t += dt; a.walked = led ? c!.walked : 0; a.speed = led ? c!.v : 0; const turn = Math.sin(a.t / 23 + i * 2.1); a.act = led ? 'stand' : h < 4.6 || h > 20.6 ? 'rest' : turn > -.35 ? 'eat' : 'stand'; if (Math.hypot(a.x - eye.x, a.z - eye.z) < 160) list.push(a); });
    if (this.flock) { const [x, , w, d] = this.flock.hens.length ? sim.world.hens!.rect : [0, 0, 0, 0]; if (Math.hypot(x + w / 2 - eye.x, sim.world.hens!.rect[1] + d / 2 - eye.z) < 75) { this.flock.tick(dt, [sim.pos, ...sim.people.map(p => p.pos)], sim.grain, night, sim.brisk); list.push(...this.flock.hens); } }
    sim.creatures?.list(list); this.specks?.update(h, eye); this.animals.place(list, dt, eye); this.collar(c); this.chain?.update(dt, eye, this.animals); this.grain();
  }
  /** The yoke lies across both necks with its pegs pointing down on either side of each; at night it hangs in the tool store. */
  private collar(c: Sim['cart']) {
    const [a, b] = this.sim.world.beasts.filter(q => q.yoke).sort((p, q) => p.yoke! - q.yoke!), on = this.sim.yoked && !!c && a && b && this.animals.neck(a.id, this.l) && this.animals.neck(b.id, this.r); this.yoke.visible = true;
    if (!on) { this.hitch = null; this.yoke.position.set(53.24, 1.215, 74.6); this.yoke.rotation.set(0, 0, 0); return; }
    const z = this.o.position.copy(this.r).sub(this.l).normalize().clone(), y = new THREE.Vector3(-Math.cos(c!.yaw), 0, -Math.sin(c!.yaw)), x = new THREE.Vector3().crossVectors(y, z).normalize(); y.crossVectors(z, x); this.m.makeBasis(x, y, z); this.yoke.quaternion.setFromRotationMatrix(this.m); this.yoke.position.copy(this.l).add(this.r).multiplyScalar(.5); this.yoke.position.y += .05; this.yoke.position.addScaledVector(y, -.09); this.hitch = this.yoke.position.y - .06;
  }
  private grain() { const g = this.sim.grain, n = g.t > 0 ? Math.round(220 * Math.min(1, g.t / 40)) : 0; if (n === this.corn.count) return; this.corn.visible = n > 0; for (let i = 0; i < n; i++) { const [x, z, turn] = this.seeds[i], X = g.at[0] + x, Z = g.at[1] + z; this.o.position.set(X, groundAt(this.sim.world, X, Z) + .006, Z); this.o.rotation.set(0, turn, 0); this.o.updateMatrix(); this.corn.setMatrixAt(i, this.o.matrix); } this.corn.count = n; this.corn.instanceMatrix.needsUpdate = true; }
}
