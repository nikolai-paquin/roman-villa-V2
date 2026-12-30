import * as THREE from 'three/webgpu';
import type { DoorState, Sim } from '../engine/sim.ts';
import type { Hero } from './hero.ts';

/** A closed ring of points swept along a line, with its corners as sharp edges, pictured lengthwise. All in metres; `scale` is how many metres the picture covers. */
function sweep(ring: [number, number][], stops: { x: number; k: number; dy: number; dz: number }[], scale: number, tint: [number, number, number], ends = true) {
  const P: number[] = [], M: number[] = [], U: number[] = [], T: number[] = [], I: number[] = [], n = ring.length, at = (i: number, j: number) => { const s = stops[i], [y, z] = ring[j % n]; return [s.x, y * s.k + s.dy, z * s.k + s.dz]; };
  let v = 0; for (let j = 0; j < n; j++) { const [y0, z0] = ring[j], [y1, z1] = ring[(j + 1) % n], w = Math.hypot(y1 - y0, z1 - z0), m = [0, (z0 - z1) / w, (y1 - y0) / w], out = m[1] * (y0 + y1) + m[2] * (z0 + z1) < 0 ? -1 : 1, first = P.length / 3, shade = .9 + .2 * ((j * 7) % 5) / 5;
    for (let i = 0; i < stops.length; i++) for (const [q, d] of [[j, 0], [j + 1, w]] as const) { P.push(...at(i, q)); M.push(0, m[1] * out, m[2] * out); U.push(stops[i].x / scale, (v + d) / scale); T.push(...tint.map(c => c * shade)); }
    for (let i = 0; i < stops.length - 1; i++) { const a = first + i * 2; if (out > 0) I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); else I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } v += w + .13; }
  if (ends) for (const i of [0, stops.length - 1]) { const first = P.length / 3, side = i ? 1 : -1; for (let j = 0; j < n; j++) { const p = at(i, j); P.push(...p); M.push(side, 0, 0); U.push(p[2] / scale + .3, p[1] / scale + .7); T.push(...tint.map(c => c * .8)); } for (let j = 1; j < n - 1; j++) I.push(first, first + j, first + j + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(M, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('tint', new THREE.Float32BufferAttribute(T, 3)); g.setIndex(I); return g;
}
const turnedOut = (g: THREE.BufferGeometry) => { // whichever way round a face was listed, it should look the way its normal points
  const p = g.attributes.position, n = g.attributes.normal, ix = g.index!, a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), m = new THREE.Vector3(); for (let i = 0; i < ix.count; i += 3) { a.fromBufferAttribute(p, ix.getX(i)); b.fromBufferAttribute(p, ix.getX(i + 1)).sub(a); c.fromBufferAttribute(p, ix.getX(i + 2)).sub(a); if (b.cross(c).dot(m.fromBufferAttribute(n, ix.getX(i))) < 0) { const q = ix.getX(i + 1); ix.setX(i + 1, ix.getX(i + 2)); ix.setX(i + 2, q); } } return g; };
const box = (w: number, h: number): [number, number][] => { const c = Math.min(w, h) * .2; return [[-h / 2, -w / 2 + c], [-h / 2, w / 2 - c], [-h / 2 + c, w / 2], [h / 2 - c, w / 2], [h / 2, w / 2 - c], [h / 2, -w / 2 + c], [h / 2 - c, -w / 2], [-h / 2 + c, -w / 2]]; };

/** The timber that bars a door for the night: across both leaves in iron brackets, or leaning against the wall by day. */
export class DoorBar {
  readonly group = new THREE.Group(); private readonly bars: { door: DoorState; bar: THREE.Mesh; across: THREE.Matrix4; aside: THREE.Matrix4; shut: boolean | null }[] = []; private readonly irons: { leaf: unknown; iron: THREE.Object3D }[] = []; private readonly sim: Sim;
  /** `aside`: where the bar leans while the door is open, foot and wall. */
  constructor(sim: Sim, hero: Hero, aside: { x: number; wall: number; into: 1 | -1 }) {
    this.sim = sim; const oak = hero.looseMaterial('wood_beam'), iron = hero.looseMaterial('bronze'), HIGH = 1.24, OFF = .115;
    for (const door of sim.doors) { const b = door.def.bar; if (!b) continue; const wide = door.leaves.reduce((n, l) => n + l.width, 0), long = wide - .07, mx = door.leaves.reduce((n, l) => n + l.hinge[0], 0) / door.leaves.length, mz = door.leaves.reduce((n, l) => n + l.hinge[1], 0) / door.leaves.length, inX = -b.out[0], inZ = -b.out[1];
      const bar = new THREE.Mesh(turnedOut(sweep(box(.115, .125), [[-.5, .9, 0, 0], [-.47, 1, 0, 0], [-.2, .97, .003, .002], [.12, 1.02, -.003, .003], [.38, .99, .002, -.002], [.47, .98, 0, 0], [.5, .88, 0, 0]].map(([x, k, dy, dz]) => ({ x: x * long, k, dy, dz })), 2, [.8, .68, .56])), oak); bar.castShadow = bar.receiveShadow = true; bar.matrixAutoUpdate = false; bar.name = 'door bar';
      const across = new THREE.Matrix4().makeRotationY(Math.abs(inX) > .5 ? Math.PI / 2 : 0).setPosition(mx + inX * OFF, HIGH, mz + inZ * OFF), lean = Math.asin(.34 / long), stand = new THREE.Matrix4().makeRotationZ(Math.PI / 2).premultiply(new THREE.Matrix4().makeRotationX(-aside.into * lean)).setPosition(aside.x, Math.cos(lean) * long / 2 + .012, aside.wall + aside.into * (.07 + .17));
      this.bars.push({ door, bar, across, aside: stand, shut: null }); this.group.add(bar);
      for (const l of door.leaves) { const irons = new THREE.Group(); for (const s of [.24, .78]) { // a strap on the leaf, a shelf under the bar, and a lip in front of it
          const strap = (y0: number, y1: number, z: number) => turnedOut(sweep([[-.004, -.024], [-.004, .024], [.004, .024], [.004, -.024]], [{ x: y0, k: 1, dy: 0, dz: 0 }, { x: y1, k: 1, dy: 0, dz: 0 }], .5, [.24, .22, .22])).rotateZ(Math.PI / 2).rotateY(Math.PI / 2).translate(0, 0, z);
          const shelf = turnedOut(sweep([[-.004, -.024], [-.004, .024], [.004, .024], [.004, -.024]], [{ x: 0, k: 1, dy: 0, dz: 0 }, { x: .148, k: 1, dy: 0, dz: 0 }], .5, [.24, .22, .22])).rotateY(-Math.PI / 2).translate(0, HIGH - .07, .03);
          for (const g of [strap(HIGH - .17, HIGH + .15, .034), strap(HIGH - .075, HIGH + .03, .178), shelf]) { const m = new THREE.Mesh(g.translate(l.width * s, 0, 0), iron); m.castShadow = m.receiveShadow = true; irons.add(m); } }
        // the leaf's own axes: x along it from the hinge; the inside may lie on either side of it
        const side = Math.sign(-Math.sin(l.dir) * inX + Math.cos(l.dir) * inZ) || 1; if (side < 0) irons.scale.z = -1; this.irons.push({ leaf: l, iron: irons }); } }
  }
  /** Hangs the brackets on the leaf as it is drawn now. */
  fix(leaf: unknown, mesh: THREE.Object3D) { for (const q of this.irons) if (q.leaf === leaf) mesh.add(q.iron); }
  update(eye: THREE.Vector3) { this.group.visible = this.bars.some(q => Math.hypot(eye.x - q.across.elements[12], eye.z - q.across.elements[14]) < 26); for (const q of this.bars) { const shut = this.sim.barred(q.door) && q.door.t < .02; if (shut === q.shut) continue; q.shut = shut; q.bar.matrix.copy(shut ? q.across : q.aside); q.bar.matrixWorldNeedsUpdate = true; } }
}
