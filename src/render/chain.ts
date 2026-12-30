import * as THREE from 'three/webgpu';
import { groundAt } from '../engine/nav.ts';
import type { Sim } from '../engine/sim.ts';
import type { Hero } from './hero.ts';
import type { Animals } from './animals.ts';

const LINK = .046, STEP = LINK * .74, LONG = 2.3;
/** The watchdog's chain: forged links from a ring in the ground to the ring at its collar, lying where they fall. By night, when the dog is loose, it lies by itself. */
export class DogChain {
  readonly group = new THREE.Group(); private readonly sim: Sim; private readonly links: THREE.InstancedMesh; private readonly at: THREE.Vector3[]; private readonly was: THREE.Vector3[]; private readonly home: THREE.Vector3; private readonly end = new THREE.Vector3(); private readonly m = new THREE.Matrix4(); private readonly x = new THREE.Vector3(); private readonly y = new THREE.Vector3(); private readonly z = new THREE.Vector3(); private still = 0;
  constructor(sim: Sim, hero: Hero) {
    this.sim = sim; const w = sim.creatures!.watch!, [x, z] = w.home, y = groundAt(sim.world, x, z), n = Math.round(LONG / STEP) + 1; this.home = new THREE.Vector3(x, y + .07, z);
    const iron = new THREE.MeshStandardNodeMaterial({ roughness: .52, metalness: .85 }); iron.color.set('#3b332c'); hero.movable(iron, 1); const rock = new THREE.MeshStandardNodeMaterial({ roughness: .95 }); rock.color.set('#6c604f'); hero.movable(rock, 1);
    // one forged link: a bent rod with straight sides
    const path = new THREE.CatmullRomCurve3(Array.from({ length: 16 }, (_, i) => { const a = i / 16 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); return new THREE.Vector3(Math.sign(c) * Math.abs(c) ** .7 * LINK / 2, Math.sign(s) * Math.abs(s) ** .8 * LINK * .3, 0); }), true); const link = new THREE.TubeGeometry(path, 18, .0036, 5, true);
    this.links = new THREE.InstancedMesh(link, iron, n - 1); this.links.castShadow = this.links.receiveShadow = true; this.links.frustumCulled = false;
    const staple = new THREE.Mesh(new THREE.TorusGeometry(.055, .008, 6, 20).translate(0, .035, 0), iron), stone = new THREE.Mesh(new THREE.CylinderGeometry(.17, .2, .09, 9).translate(0, .005, 0), rock); staple.rotation.y = .7; for (const o of [staple, stone]) { o.position.set(x, y + (o === staple ? .045 : 0), z); o.castShadow = o.receiveShadow = true; }
    this.group.add(this.links, staple, stone); this.group.traverse(o => o.layers.set(1)); this.group.name = 'chain';
    this.at = Array.from({ length: n }, (_, i) => new THREE.Vector3(x + Math.cos(w.dog.yaw + i * .05) * i * STEP * .7, y + .012, z + Math.sin(w.dog.yaw + i * .05) * i * STEP * .7)); this.was = this.at.map(p => p.clone());
  }
  update(dt: number, eye: THREE.Vector3, animals: Animals) {
    const w = this.sim.creatures!.watch!, near = eye.distanceTo(this.home) < 32; this.group.visible = near; if (!near) return; const held = !w.loose && animals.ring('watchdog', this.end); if (held) this.still = 0; else this.still += dt; if (this.still > 4) return;
    const p = this.at, n = p.length, steps = Math.min(3, Math.max(1, Math.round(dt * 60))), floor = this.home.y - .07 + .008;
    if (held && p[n - 1].distanceTo(this.end) > .8) for (let i = 0; i < n; i++) { p[i].lerpVectors(this.home, this.end, i / (n - 1)); p[i].y = Math.max(floor, p[i].y - .3); this.was[i].copy(p[i]); }
    for (let s = 0; s < steps; s++) {
      for (let i = 1; i < n; i++) { const a = p[i], b = this.was[i], low = a.y <= floor + .002, drag = low ? .55 : .985, vx = (a.x - b.x) * drag, vy = (a.y - b.y) * .985, vz = (a.z - b.z) * drag; b.copy(a); a.x += vx; a.y += vy - 9.81 / 3600; a.z += vz; }
      for (let k = 0; k < 14; k++) { p[0].copy(this.home); if (held) p[n - 1].copy(this.end); for (let i = 1; i < n; i++) { const a = p[i - 1], b = p[i], dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, l = Math.hypot(dx, dy, dz) || 1e-6; if (l <= STEP) continue; /* links slide together but never stretch */ const e = (l - STEP) / l, wa = i === 1 ? 0 : held && i === n - 1 ? 1 : .5, wb = 1 - wa; a.x += dx * e * wa; a.y += dy * e * wa; a.z += dz * e * wa; b.x -= dx * e * wb; b.y -= dy * e * wb; b.z -= dz * e * wb; } for (const q of p) if (q.y < floor) q.y = floor; }
    }
    for (let i = 0; i < n - 1; i++) { const a = p[i], b = p[i + 1]; this.x.subVectors(b, a); if (this.x.lengthSq() < 1e-8) this.x.set(1, 0, 0); this.x.normalize(); this.y.set(0, 1, 0); if (Math.abs(this.x.y) > .95) this.y.set(0, 0, 1); this.z.crossVectors(this.x, this.y).normalize(); this.y.crossVectors(this.z, this.x); /* every other link stands on edge; on the ground they lean */ const t = i % 2 ? .35 : 1.25, c = Math.cos(t), q = Math.sin(t); const u = this.y.clone().multiplyScalar(c).addScaledVector(this.z, q), v = this.z.clone().multiplyScalar(c).addScaledVector(this.y, -q); this.m.makeBasis(this.x, u, v); this.m.setPosition((a.x + b.x) / 2, (a.y + b.y) / 2 + .004, (a.z + b.z) / 2); this.links.setMatrixAt(i, this.m); }
    this.links.instanceMatrix.needsUpdate = true;
  }
}
