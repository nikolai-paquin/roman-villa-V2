import * as THREE from 'three/webgpu';
import { attribute, float, mix, mx_noise_float, normalView, positionLocal, smoothstep, time, uv, vec3 } from 'three/tsl';
import { groundAt } from '../engine/nav.ts';
import type { Sim } from '../engine/sim.ts';
import type { Hero } from './hero.ts';
import type { Land } from './land/index.ts';
import { AVIARY } from '../../worlds/roman-villa/estate.ts';
type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
const smooth = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, TAU = Math.PI * 2, FOUNTAIN = [124.3, 56];

/** Outline of each fruit from the stalk's dent down to the blossom end (radius, height), its colours and how much it is flushed by the sun. */
const FRUIT: Record<string, { r: [number, number][]; skin: number[]; flush: number[]; flesh: number[]; crown?: boolean; lumps: number }> = {
  pear: { r: [[0, .083], [.007, .0835], [.013, .079], [.0175, .068], [.022, .054], [.0285, .036], [.0335, .018], [.034, .002], [.029, -.014], [.019, -.024], [.007, -.025], [0, -.022]], skin: [.42, .44, .1], flush: [.5, .22, .06], flesh: [.8, .74, .5], lumps: .03 },
  quince: { r: [[0, .062], [.008, .064], [.018, .061], [.03, .048], [.041, .026], [.045, .002], [.042, -.02], [.032, -.037], [.02, -.043], [.01, -.04], [0, -.034]], skin: [.62, .5, .07], flush: [.6, .42, .06], flesh: [.84, .74, .42], lumps: .1 },
  fig: { r: [[0, .054], [.004, .053], [.006, .046], [.011, .036], [.02, .021], [.026, .005], [.027, -.008], [.022, -.021], [.012, -.028], [.004, -.029], [0, -.027]], skin: [.07, .035, .085], flush: [.16, .15, .05], flesh: [.5, .1, .09], lumps: .05 },
  pomegranate: { r: [[0, .046], [.012, .047], [.028, .041], [.041, .024], [.046, .002], [.043, -.02], [.031, -.037], [.016, -.044], [.0125, -.047], [.013, -.055], [.0165, -.064], [.012, -.063], [.006, -.05], [0, -.048]], skin: [.27, .016, .016], flush: [.38, .07, .022], flesh: [.45, .02, .04], crown: true, lumps: .06 },
};

/** Moving things of the garden: the wheel table, the stars that tell the hour and the hand of the wind in the aviary, and the fruit a visitor picks. */
export class GardenView {
  readonly group = new THREE.Group(); /** What the visitor eats, held in view. */ readonly held = new THREE.Group();
  private readonly sim: Sim; private readonly hero: Hero; private readonly land: Land | null; private wheel: THREE.Object3D | null = null; private stars: THREE.Object3D | null = null; private hand: THREE.Object3D | null = null; private wind = Math.PI / 4;
  constructor(sim: Sim, hero: Hero, land: Land | null) { this.sim = sim; this.hero = hero; this.land = land; this.group.name = 'garden'; this.held.visible = false; this.jets(); }
  /** Four thin jets from the bronze spouts of the terrace fountain, each a smooth cord that breaks up as it falls. */
  private jets() {
    const [x, z] = FOUNTAIN, y = .335, level = .14; for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + i * Math.PI / 2, v = 1.35 + .05 * (i % 2), { parts, lands } = this.hero.alive.stream(x + Math.cos(a) * .29, y, z + Math.sin(a) * .29, Math.cos(a) * v, Math.sin(a) * v, level, .0062, .32); this.group.add(...parts); this.hero.drops.push(lands); }
  }
  private make(name: string, y: number, into: THREE.Object3D) { const parts = this.hero.loose.get(name); if (!parts) return null; const g = new THREE.Group(); for (const p of parts) { const m = new THREE.Mesh(p.geometry, this.hero.looseMaterial(p.material)); m.castShadow = m.receiveShadow = true; g.add(m); } g.name = name; g.position.set(AVIARY.x, y, AVIARY.z); into.add(g); return g; }
  /** Once the aviary is here. */
  aviaryIn(into: THREE.Object3D) { this.wheel = this.make('wheeltable', 0, into); this.stars = this.make('starring', 3.7, into); this.hand = this.make('windhand', 4.62, into); this.tell(0); }
  /** Once the fold is here: its gate turns on the tall stake. */
  foldIn(into: THREE.Object3D) { const parts = this.hero.loose.get('foldgate'), pen = this.sim.world.creatures?.flock.gate; if (!parts || !pen) return; const g = this.gate = new THREE.Group(); for (const p of parts) { const m = new THREE.Mesh(p.geometry, this.hero.looseMaterial(p.material)); m.castShadow = m.receiveShadow = true; g.add(m); } g.position.set(46.1, groundAt(this.sim.world, 46.1, 95.6), 96.2); into.add(g); }
  private gate: THREE.Object3D | null = null;
  /** The ring carries both stars: Lucifer shows the twelve hours of the day from east to west, Hesperus those of the night on the other half. The wind blows from the sea by day and down from the hills by night, never quite steadily. */
  private tell(dt: number) {
    const h = this.sim.hours, { latitude, declination } = this.sim.world.sky, half = Math.acos(-Math.tan(latitude * Math.PI / 180) * Math.tan(declination * Math.PI / 180)) * 12 / Math.PI, rise = 12 - half, day = half * 2, at = h >= rise && h < rise + day ? (h - rise) / day - 1 : ((h - rise - day + 24) % 24) / (24 - day);
    if (this.gate) { const k = this.sim.creatures?.gate ?? 1; this.gate.rotation.y = Math.PI + (.127 - Math.PI) * k * k * (3 - 2 * k); }
    if (this.stars) this.stars.rotation.y = -at * Math.PI; if (this.wheel) this.wheel.rotation.y = -this.sim.wheel.a;
    if (this.hand) { const sea = smooth(9, 10.6, h) * (1 - smooth(18, 20, h)), t = this.sim.ticks / 60, gust = Math.sin(t * .31) * .16 + Math.sin(t * .83 + 2) * .09 + Math.sin(t * 2.1 + 5) * .035, want = (sea * .35 + (1 - sea) * -2.5) + gust; this.wind += Math.atan2(Math.sin(want - this.wind), Math.cos(want - this.wind)) * (dt ? 1 - Math.exp(-dt * 1.4) : 1); this.hand.rotation.y = -this.wind; }
  }

  // ---- fruit in the hand
  private shown = ''; private readonly skins = new Map<string, THREE.Material>();
  private fruit(kind: string, bites: number) {
    const f = FRUIT[kind], curve = new THREE.SplineCurve(f.r.map(([x, y]) => new THREE.Vector2(x, y))), g = new THREE.LatheGeometry(curve.getPoints(54), 72).toNonIndexed(), smoothly = new THREE.LatheGeometry(curve.getPoints(54), 72); g.dispose(); const p = smoothly.getAttribute('position') as THREE.BufferAttribute, tint = new Float32Array(p.count * 4), v = new THREE.Vector3(), R = Math.max(...f.r.map(q => q[0]));
    const holes = Array.from({ length: bites }, (_, i) => { const y = .034 - i * .024, a = [1.35, .75, 1.95, 1.3][i % 4]; return { c: new THREE.Vector3(Math.cos(a) * R * 1.12, y, Math.sin(a) * R * 1.12), r: R * (.74 + .05 * (i % 2)) }; });
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i); const a = Math.atan2(v.z, v.x), l = 1 + f.lumps * (Math.sin(a * 2 + v.y * 40) * .4 + Math.sin(a * 5 + 1.7) * .22 + Math.sin(v.y * 90 + a * 3) * .2); v.x *= l; v.z *= l; if (f.crown && v.y < -.05) { const k = 1 + .3 * Math.cos(a * 6); v.y = -.05 + (v.y + .05) * k; } let eaten = 0;
      for (const { c, r } of holes) { const d = v.clone().sub(c), n = d.length(), teeth = r * (1 + .035 * Math.sin(Math.atan2(d.y, d.x) * 9)); if (n < teeth) { v.copy(c).addScaledVector(d.normalize(), teeth); eaten = 1; } }
      const sun = smooth(-.2, .9, Math.cos(a - 1.2)) * .8 + Math.sin(v.y * 160 + a * 7) * .06, fleck = .92 + .08 * Math.sin(a * 41 + v.y * 1300) * Math.sin(a * 17 - v.y * 700), c = eaten ? f.flesh : f.skin.map((s, k) => (s + (f.flush[k] - s) * Math.max(0, sun)) * fleck); p.setXYZ(i, v.x, v.y, v.z); tint.set([c[0], c[1], c[2], eaten], i * 4);
    }
    smoothly.computeVertexNormals(); { const n = smoothly.getAttribute('normal') as THREE.BufferAttribute, W = curve.getPoints(54).length; for (let k = 0; k < W; k++) { const a = k, b = 72 * W + k; v.fromBufferAttribute(n, a).add(new THREE.Vector3().fromBufferAttribute(n, b)).normalize(); n.setXYZ(a, v.x, v.y, v.z); n.setXYZ(b, v.x, v.y, v.z); } } smoothly.setAttribute('skin', new THREE.BufferAttribute(tint, 4));
    if (!this.skins.has('fruit')) { const m = new THREE.MeshStandardNodeMaterial({ side: THREE.DoubleSide }), t = (attribute as N)('skin', 'vec4'); const q = positionLocal as N, fine: N = (mx_noise_float as N)(q.mul(620)), wide: N = (mx_noise_float as N)(q.mul(70)), dot: N = smoothstep(.42, .62, (mx_noise_float as N)(q.mul(410).add(9))).mul((t.a as N).oneMinus()); m.colorNode = t.rgb.mul(wide.mul(.22).add(fine.mul(.1)).add(.96)).mul(mix(float(1), float(.55), dot)); m.roughnessNode = t.a.mul(-.16).add(.46).add(wide.mul(.14)); m.normalNode = (normalView as N).add(vec3((mx_noise_float as N)(q.mul(330)), (mx_noise_float as N)(q.mul(330).add(31)), 0).mul(t.a.mul(.16).add(.045))).normalize(); this.hero.movable(m, .5); this.skins.set('fruit', m); const s = new THREE.MeshStandardNodeMaterial({ color: '#4a3820', roughness: .9 }); this.hero.movable(s, .2); this.skins.set('stalk', s); }
    const out = new THREE.Group(), body = new THREE.Mesh(smoothly, this.skins.get('fruit')!), top = f.r[0][1], stalk = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0, top - .006, 0], [.001, top + .008, .001], [.006, top + .02, .002]].map(q => new THREE.Vector3(...q as [number, number, number]))), 8, .0017, 7), this.skins.get('stalk')!); out.add(body); if (!f.crown && !holes.length) out.add(stalk); if (f.crown) body.rotation.z = 2.15; /* the crown shows, as a hand turns it */ out.traverse(o => o.layers.set(1)); return out;
  }
  private readonly want = new THREE.Vector3(); private readonly turn = new THREE.Quaternion();
  private eat(camera: THREE.Camera) {
    const s = this.sim.snack, as = s ? s.kind + s.bites : ''; if (as !== this.shown) { this.held.traverse(o => (o as THREE.Mesh).geometry?.dispose()); this.held.clear(); if (s) this.held.add(this.fruit(s.kind, s.bites)); this.shown = as; } this.held.visible = !!s; if (!s) return;
    const up = smooth(0, .28, s.t) * (1 - smooth(.42, .8, s.t)), come = smooth(0, .35, s.age), k = s.bites || s.t < .8 ? up : 0; this.want.set(.155 - k * .125, -.17 - (1 - come) * .16 + k * .085, -.4 + k * .19); this.held.position.copy(this.want.applyQuaternion(camera.quaternion).add(camera.position)); this.held.quaternion.copy(camera.quaternion).multiply(this.turn.setFromEuler(new THREE.Euler(.3 - k * .3, -.45 + k * .3, -.2)));
  }
  update(dt: number, camera: THREE.Camera) {
    if (this.land && this.sim.cuts.length) for (const c of this.sim.cuts.splice(0)) this.land.flora.cut(c[0], c[1], c[2]); if (this.land) { const h = this.sim.harvest; if (h.cap.has('vines')) this.land.flora.hanging = h.get('vines') / h.cap.get('vines')!; }
    this.tell(dt); this.eat(camera); void TAU;
  }
}
