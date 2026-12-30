import * as THREE from 'three/webgpu';
import { mx_noise_float, positionWorld, time, vec3 } from 'three/tsl';
import type { Item, Sim } from '../engine/sim.ts';
import type { Hero } from './hero.ts';
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type N = any;

/** What changes about small things as they are used: flames on lamps one can carry, wine in cups, food as it is eaten. */
export class Table {
  readonly group = new THREE.Group(); private readonly sim: Sim; private readonly hero: Hero; private readonly flames = new Map<Item, THREE.Group>(); private readonly wine = new Map<Item, THREE.Mesh>(); private readonly red: THREE.MeshStandardNodeMaterial; private readonly v = new THREE.Vector3(); private readonly at = new THREE.Vector3(); private readonly q = new THREE.Quaternion();
  constructor(sim: Sim, hero: Hero) {
    this.sim = sim; this.hero = hero; const m = this.red = new THREE.MeshStandardNodeMaterial({ roughness: .07, metalness: 0 }); m.color.set('#2c0509'); const p = (positionWorld as N).mul(38); m.normalNode = null; m.roughnessNode = (mx_noise_float as N)(vec3(p.x, (time as N).mul(.7), p.z)).mul(.03).add(.08); hero.movable(m, 1.3);
    for (const i of sim.items) {
      if (i.def.lamp) { const g = new THREE.Group(); g.add(...hero.flame(0, 0, 0, true)); g.visible = false; this.flames.set(i, g); this.group.add(g); }
      if (i.def.cup) { const d = new THREE.Mesh(new THREE.CircleGeometry(1, 28).rotateX(-Math.PI / 2), m); d.receiveShadow = true; d.visible = false; this.wine.set(i, d); this.group.add(d); }
    }
    this.group.traverse(o => o.layers.set(1)); this.group.name = 'small';
  }
  /** `shows` tells whether a thing at this spot is being drawn, `walls` which room holds its light. */
  update(eye: THREE.Vector3, shows: (i: Item) => boolean, walls: (x: number, z: number) => readonly [number, number, number, number] | null) {
    let best: Item | null = null, near = 20;
    for (const [i, g] of this.flames) { g.visible = i.lit && shows(i); if (!i.lit) continue; this.place(i, ...i.def.lamp!.wick); g.position.copy(this.v); const d = this.v.distanceTo(eye), small = Math.min(1, .3 + d * .28); g.children[0].scale.setScalar(.72); g.children[1].scale.setScalar(small); /* close to the eye a glow would fill the view */ if (g.visible && d < near) { near = d; best = i; this.at.copy(this.v); } }
    if (best) this.at.y += .04; this.hero.glimmer(1, best ? this.at : null, best ? walls(this.at.x, this.at.z) : null, .42);
    for (const [i, d] of this.wine) { const c = i.def.cup!; d.visible = i.wine > .04 && shows(i); if (!d.visible) continue; const k = .3 + .7 * i.wine; this.place(i, 0, c.y * k, 0); d.position.copy(this.v); d.scale.setScalar(c.r * (.62 + .38 * k)); /* wine lies level while the cup tips */ }
  }
  /** How much is left of something that is being eaten, as a scale. */
  static left(i: Item) { const n = i.def.food?.bites; return n ? 1 - .42 * Math.min(1, i.bites / n) : 1; }
  static eaten(i: Item) { const n = i.def.food?.bites; return !!n && i.bites >= n; }
  private place(i: Item, x: number, y: number, z: number) { const p = i.body.translation(), r = i.body.rotation(); this.q.set(r.x, r.y, r.z, r.w); this.v.set(x, y, z).applyQuaternion(this.q); this.v.x += p.x; this.v.y += p.y; this.v.z += p.z; }
  /** Whether anything is still in the visitor's own cup or hand. */
  get holds() { return this.sim.held?.item ?? null; }
}
