import * as THREE from 'three/webgpu';
import { Fn, attribute, cameraPosition, cameraProjectionMatrix, cameraViewMatrix, float, mix, mx_noise_float, positionGeometry, screenSize, smoothstep, time, uniform, varying, vec3, vec4 } from 'three/tsl';
import { heavens, starfield, type Heavens } from '../engine/night.ts';
import type { World } from '../engine/schema.ts';
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type N = any;

/** A star's colour from how blue or yellow it measures. */
const hue = (bv: number): [number, number, number] => { const K: [number, number, number, number][] = [[-.3, .66, .77, 1], [0, .82, .89, 1], [.6, 1, .97, .92], [1, 1, .87, .7], [1.5, 1, .76, .52], [1.9, 1, .66, .4]]; let i = 1; while (i < K.length - 1 && K[i][0] < bv) i++; const [p, q] = [K[i - 1], K[i]], w = Math.min(1, Math.max(0, (bv - p[0]) / (q[0] - p[0]))); return [1, 2, 3].map(k => p[k] + (q[k] - p[k]) * w) as [number, number, number]; };
const FAR = 18000;

/** The night sky over Latium as it stood in October of 39 BC: the bright stars and the planets in their places, the moon in its phase, the Milky Way, all turning through the night. */
export class NightSky {
  readonly group = new THREE.Group(); now: Heavens; /** How far down the brightness of the stars one can see. */ private readonly limit = uniform(-9); private readonly turn = uniform(new THREE.Matrix3()); private readonly back = uniform(new THREE.Matrix3()); private readonly pole: THREE.Vector3; private readonly centre: THREE.Vector3; private readonly sky: World['sky'];
  private readonly wander: THREE.InstancedBufferAttribute; private readonly wanderMag: THREE.InstancedBufferAttribute; private readonly moonAt = uniform(new THREE.Vector3(0, 1, 0)); private readonly moonSun = uniform(new THREE.Vector3(1, 0, 0)); private readonly moonShow = uniform(0); private readonly moonWarm = uniform(0);
  constructor(sky: World['sky'], faint: number) {
    this.sky = sky; this.now = heavens(sky, 0, 21); const f = starfield(sky, faint); this.pole = new THREE.Vector3(...f.pole); this.centre = new THREE.Vector3(...f.centre);
    const list = [...f.stars, ...this.now.planets.map(p => ({ dir: [0, 0, 1] as [number, number, number], mag: p.mag, bv: 0 }))], n = list.length, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n;
    const dir = new Float32Array(n * 3), mag = new Float32Array(n), tone = new Float32Array(n * 3); list.forEach((s, i) => { dir.set(s.dir, i * 3); mag[i] = s.mag; tone.set(i < f.stars.length ? hue(s.bv) : this.now.planets[i - f.stars.length].colour, i * 3); });
    this.wander = new THREE.InstancedBufferAttribute(dir, 3); this.wanderMag = new THREE.InstancedBufferAttribute(mag, 1); g.setAttribute('dir', this.wander); g.setAttribute('mag', this.wanderMag); g.setAttribute('tone', new THREE.InstancedBufferAttribute(tone, 3)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 40000);
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }), at = (this.turn as N).mul((attribute as N)('dir', 'vec3')), M = (attribute as N)('mag', 'float'), seen = (this.limit as N).sub(M).clamp(0, 1), high = at.y.max(0);
    // the thick air near the horizon dims and reddens them, and makes them tremble
    const air = float(.21).div(high.add(.035)).sub(.2).clamp(0, 5.5), dimmed = float(10).pow(air.mul(-.4 * .7)), shake = (mx_noise_float as N)(vec3((time as N).mul(6.5), M.mul(37.3), at.x.mul(91))).mul(air.mul(.11).add(.05)).mul(1.6).add(1).max(.25), wide = float(2.6).sub(M).max(0).mul(.42).add(1.5).min(4.6);
    const power = varying(float(10).pow(M.mul(-.4 * .62)).min(3.4).mul(seen).mul(dimmed).mul(shake).mul(smoothstep(-.004, .02, at.y)) as N), colour = varying((attribute as N)('tone', 'vec3').mul(mix(vec3(1), vec3(1, .78, .55), air.mul(.16).clamp(0, .8)))), q = varying((positionGeometry as N).xy);
    m.vertexNode = Fn(() => { const c = (cameraProjectionMatrix as N).mul((cameraViewMatrix as N).mul(vec4(at.mul(FAR).add(cameraPosition), 1))).toVar(); return vec4(c.xy.add((positionGeometry as N).xy.mul(wide).mul(2).div(screenSize as N).mul(c.w).mul(seen.greaterThan(0).select(1, 0))), c.zw); })();
    const r = (q as N).length(); m.colorNode = (colour as N).mul(r.mul(r).mul(-4.2).exp().mul(smoothstep(1, .8, r))).mul(power).mul(.62); const stars = new THREE.Mesh(g, m); stars.frustumCulled = false; stars.name = 'stars'; stars.renderOrder = -2; this.group.add(stars);
    this.group.add(this.moon()); this.group.name = 'night sky';
  }
  /** The moon: a ball lit by the sun from where the sun is, with its grey seas, a little light on its dark side sent back by the earth, and a glow in the damp air. */
  private moon() {
    const m = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, fog: false }), at = this.moonAt as N, half = .0056 /* a little larger than life, as it seems to be */, wide = 9, q = varying((positionGeometry as N).xy.mul(wide)), side = at.cross(vec3(0, 1, 0)).normalize(), up = side.cross(at);
    m.vertexNode = Fn(() => { const p = at.add(side.mul((positionGeometry as N).x.mul(half * wide))).add(up.mul((positionGeometry as N).y.mul(half * wide))); return (cameraProjectionMatrix as N).mul((cameraViewMatrix as N).mul(vec4(p.mul(FAR).add(cameraPosition), 1))); })();
    const r = (q as N).length(), z = r.mul(r).oneMinus().max(0).sqrt(), n = side.mul((q as N).x).add(up.mul((q as N).y)).sub(at.mul(z)), sun = n.dot(this.moonSun as N), day = smoothstep(-.04, .22, sun), b = vec3((q as N).x, (q as N).y, z);
    const seas = smoothstep(-.12, .32, (mx_noise_float as N)(b.mul(1.35).add(vec3(3.7, 1.2, 8.1))).add((mx_noise_float as N)(b.mul(3.1).add(5)).mul(.32))).mul(.34).oneMinus().mul((mx_noise_float as N)(b.mul(9)).mul(.07).add(1)), disc = smoothstep(1.05, .97, r);
    const pale = mix(vec3(1, .97, .9), vec3(1, .72, .42), this.moonWarm as N), body = pale.mul(seas).mul(day.mul(1.05).add(.012)), glow = pale.mul(r.mul(r).mul(-.09).exp().mul(.02).add(r.mul(-1.1).exp().mul(.05))).mul(smoothstep(wide, wide * .5, r));
    m.colorNode = body.mul(disc).add(glow).mul(this.moonShow as N); m.opacityNode = disc.mul(this.moonShow as N).clamp(0, 1); m.blending = THREE.CustomBlending; m.blendSrc = THREE.OneFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.premultipliedAlpha = true;
    const o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); o.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 40000); o.frustumCulled = false; o.renderOrder = -1; o.name = 'moon'; return o;
  }
  /** The Milky Way for the sky's own picture, faint, broken and brightest towards the Archer. */
  band(dir: N): N {
    const d = (this.back as N).mul(dir), p = uniform(this.pole) as N, c = uniform(this.centre) as N, b = d.dot(p), l = d.dot(c), w = (mx_noise_float as N)(d.mul(3.1)).mul(.5).add((mx_noise_float as N)(d.mul(8.3).add(4)).mul(.32)).add((mx_noise_float as N)(d.mul(21)).mul(.16)), across = b.add(w.mul(.05)).div(.17), rift = b.sub(.015).add(w.mul(.07)).div(.035), body = across.mul(across).negate().exp().mul(w.mul(.9).add(.75).max(.1)).mul(rift.mul(rift).negate().exp().mul(smoothstep(-.35, .55, l)).mul(.72).oneMinus());
    return vec3(.86, .92, 1).mul(body).mul(l.mul(.42).add(.62)).mul(smoothstep(4.4, 6.4, this.limit as N)).mul(smoothstep(.02, .4, dir.y)).mul(.0085);
  }
  /** `sun` is the sun's height in degrees. Returns how strongly the moon lights the land, 0 to 1. */
  update(days: number, hours: number, sun: number) {
    const h = this.now = heavens(this.sky, days, hours), t = h.turn; (this.turn.value as THREE.Matrix3).set(t[0], t[1], t[2], t[3], t[4], t[5], t[6], t[7], t[8]); (this.back.value as THREE.Matrix3).copy(this.turn.value as THREE.Matrix3).transpose();
    const up = Math.min(1, Math.max(0, h.moon.altitude / 14)), shine = h.moon.lit ** 1.4 * up; this.limit.value = Math.min(6.6, -sun * .72 - 3.4) - 1.5 * shine; this.group.visible = sun < 3; if (!this.group.visible) return 0;
    const n = this.wander.count - h.planets.length, v = new THREE.Vector3(); h.planets.forEach((p, i) => { v.set(...p.dir).applyMatrix3(this.back.value as THREE.Matrix3); this.wander.setXYZ(n + i, v.x, v.y, v.z); this.wanderMag.setX(n + i, p.mag); }); this.wander.clearUpdateRanges(); this.wander.addUpdateRange(n * 3, h.planets.length * 3); this.wander.needsUpdate = true; this.wanderMag.clearUpdateRanges(); this.wanderMag.addUpdateRange(n, h.planets.length); this.wanderMag.needsUpdate = true;
    (this.moonAt.value as THREE.Vector3).set(...h.moon.dir); (this.moonSun.value as THREE.Vector3).set(...h.moon.sun); this.moonShow.value = Math.min(1, Math.max(0, (h.moon.altitude + 1.2) / 2)) * Math.min(1, Math.max(.0, (2 - sun) / 8)); this.moonWarm.value = Math.min(1, Math.max(0, 1 - h.moon.altitude / 16)) ** 1.5; return shine;
  }
}
