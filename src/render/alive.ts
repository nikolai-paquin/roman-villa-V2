import * as THREE from 'three/webgpu';
import { attribute, billboarding, float, max, mix, mx_noise_float, mx_worley_noise_float, normalView, positionLocal, positionViewDirection, positionWorld, smoothstep, time, transformNormalToView, uv, vec2, vec3 } from 'three/tsl';
import type { Hero } from './hero.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
/** What in a room moves by itself. Its model file lists them. */
export interface Living {
  /** Water standing in something: its edge as [x, z] points, how high it stands, how far one sees into it (0 = clear and shallow, 1 = dark and deep), and where something falls into it: [x, z, how hard]. */ waters?: { rim: [number, number][]; y: number; deep: number; drop?: [number, number, number] }[];
  /** A thread of water: where it leaves the spout [x, y, z], how fast and which way [vx, vz], how low it falls and how thick it is. */ streams?: [number, number, number, number, number, number, number][];
  /** A fire: [x, y, z] of its bed, how wide and tall the flames are, the half width and depth of its glowing coals, and from when to when it burns if not all day. */ fires?: [number, number, number, number, number, number, number, number?, number?][];
}
const n3 = mx_noise_float as N;

/** Small waters, falling threads of water and open fires, wherever a room has them. */
export class Alive {
  private readonly hero: Hero; private cord: THREE.MeshStandardNodeMaterial | null = null; private froth: THREE.MeshStandardNodeMaterial | null = null; private burning: THREE.MeshBasicNodeMaterial | null = null; private coal: THREE.MeshBasicNodeMaterial | null = null; private lit = 0; private readonly timed: { from: number; to: number; flames: THREE.Object3D; glow: THREE.Object3D; size: number }[] = []; private hour = 12;
  constructor(hero: Hero) { this.hero = hero; }
  /** Water that runs in a smooth cord and breaks up as it falls. */
  private get jet() {
    if (this.cord) return this.cord; const m = this.cord = new THREE.MeshStandardNodeMaterial({ transparent: true, metalness: 0, depthWrite: false }), q = uv() as N, run: N = n3(vec3(q.x.mul(9).sub((time as N).mul(8)), q.y.mul(5), (time as N).mul(2))), broken: N = smoothstep(.45, 1, q.x);
    m.colorNode = vec3(1.25, 1.42, 1.46); m.roughnessNode = float(.06); m.normalNode = (normalView as N).add(vec3(run, run.mul(-.7), 0).mul(.35)).normalize(); m.opacityNode = mix(float(.42), smoothstep(-.25, .3, run).mul(.62), broken);
    const lump: N = n3(vec3(q.x.mul(14).sub((time as N).mul(9)), 3, (time as N).mul(.7))), thick = attribute('thick', 'vec3') as N; m.positionNode = (positionLocal as N).add(thick.mul(lump.mul(mix(.16, .55, q.x)))); this.hero.movable(m, 3.6); return m;
  }
  private get foam() {
    if (this.froth) return this.froth; const f = this.froth = new THREE.MeshStandardNodeMaterial({ transparent: true, depthWrite: false, roughness: .9 }), at = (uv() as N).sub(.5).mul(2), d: N = at.length();
    f.colorNode = vec3(1.7, 1.85, 1.85); f.opacityNode = smoothstep(1, .15, d).mul(smoothstep(-.1, .55, n3(vec3(at.mul(4.5), (time as N).mul(5))).add(d.oneMinus().mul(.5)))).mul(.72); this.hero.movable(f, .3); return f;
  }
  /** A thread of water from a spout down to `level`, with the froth where it lands. Gives the two meshes and the place it lands on. */
  stream(x: number, y: number, z: number, vx: number, vz: number, level: number, r: number, up = 0): { parts: THREE.Mesh[]; lands: [number, number] } {
    const P: THREE.Vector3[] = []; let t = 0, h = y; for (; ; t += .012) { h = y + up * t - 4.9 * t * t; P.push(new THREE.Vector3(x + vx * t, Math.max(level, h), z + vz * t)); if (h <= level) break; } while (P.length < 4) P.push(P.at(-1)!.clone().add(new THREE.Vector3(0, -.001, 0)));
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 26, r, 7), o = g.attributes.normal, thick = new Float32Array(o.count * 3); for (let i = 0; i < o.count * 3; i++) thick[i] = (o.array as Float32Array)[i] * r; g.setAttribute('thick', new THREE.BufferAttribute(thick, 3));
    const lands: [number, number] = [x + vx * t, z + vz * t], w = Math.max(.06, r * 21), cord = new THREE.Mesh(g, this.jet), froth = new THREE.Mesh(new THREE.PlaneGeometry(w, w).rotateX(-Math.PI / 2).translate(lands[0], level + .004, lands[1]), this.foam); cord.renderOrder = 3; froth.renderOrder = 2; cord.receiveShadow = froth.receiveShadow = true; // or the sun would light them through the roof
    return { parts: [cord, froth], lands };
  }
  /** The standing water of one piece of the house, all in one drawing for each: a dark mirror at a glance, clear down to the stone when looked into, with rings where something falls in and light playing on the bottom. */
  waters(list: NonNullable<Living['waters']>, mirror: () => N): THREE.Mesh[] {
    const m = new THREE.MeshStandardNodeMaterial({ transparent: true, metalness: 0 }), p = (positionWorld as N).xz, d = attribute('drop', 'vec4') as N, edge = attribute('edge', 'float') as N, t = time as N;
    const h = (q: N) => { const far = q.sub(d.xy).length(); return n3(vec3(q.mul(7), t.mul(.4))).mul(.5).add(n3(vec3(q.mul(17).add(7), t.mul(.75))).mul(.16)).add(far.mul(92).sub(t.mul(15)).sin().mul(far.mul(-4.2).exp()).mul(smoothstep(0, .025, far)).mul(d.z)); }, e = .006;
    const tilt = vec3(h(p.sub(vec2(e, 0))).sub(h(p.add(vec2(e, 0)))).mul(.3), 1, h(p.sub(vec2(0, e))).sub(h(p.add(vec2(0, e)))).mul(.3)).normalize().toVar(); m.normalNode = (transformNormalToView as N)(tilt); m.roughnessNode = float(.04);
    const facing = (positionViewDirection as N).dot(normalView).clamp(0, 1), glance = facing.oneMinus().pow(5).mul(.97).add(.03), rim = smoothstep(.012, 0, edge), clear = d.w.oneMinus(), solid = glance.mul(1.4).add(mix(.3, .9, d.w)).add(rim.mul(.2)).clamp(0, 1).toVar();
    m.colorNode = mix(vec3(.03, .06, .052), vec3(.008, .016, .014), d.w); m.opacityNode = solid; m.lightsNode = this.hero.light; const light = this.hero.ambient(); m.lightMapNode = light;
    const wave = (k: number, s: number) => n3(vec3(p.mul(k).add(tilt.xz.mul(2)).add(s), t.mul(.55).add(s))).abs().oneMinus(), play = wave(9, 0).pow(9).mul(wave(12, 5).pow(5)).mul(clear.mul(clear)).mul(.34); // the net of light on the bottom
    m.emissiveNode = (mirror() as N).mul(glance.mul(1.5).add(.02).add(rim.mul(.12))).add(light.mul(play).mul(.3)).div(solid); (m as N).setupEnvironment = () => null;
    return list.map(({ rim: R, y, deep, drop }) => {
      const n = R.length, cx = R.reduce((a, q) => a + q[0], 0) / n, cz = R.reduce((a, q) => a + q[1], 0) / n, pos: number[] = [cx, y, cz], far: number[] = [], idx: number[] = []; for (const [a, b] of R) pos.push(a, y, b);
      // how far each corner is from the edge: nothing on the rim itself, the least distance in the middle
      far.push(Math.min(...R.map(([a, b], i) => { const [c, f] = R[(i + 1) % n], u = c - a, v = f - b, l = Math.hypot(u, v) || 1; return Math.abs((cx - a) * v - (cz - b) * u) / l; })), ...R.map(() => 0)); for (let i = 0; i < n; i++) idx.push(0, 1 + (i + 1) % n, 1 + i);
      const turned = R.reduce((a, q, i) => { const w = R[(i + 1) % n]; return a + q[0] * w[1] - w[0] * q[1]; }, 0) < 0; if (turned) for (let i = 0; i < idx.length; i += 3) [idx[i + 1], idx[i + 2]] = [idx[i + 2], idx[i + 1]];
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Array.from({ length: (n + 1) * 3 }, (_, i) => +(i % 3 === 1)), 3)); g.setAttribute('edge', new THREE.Float32BufferAttribute(far, 1)); g.setAttribute('drop', new THREE.Float32BufferAttribute(Array.from({ length: n + 1 }, () => [drop?.[0] ?? cx, drop?.[1] ?? cz, drop?.[2] ?? 0, deep]).flat(), 4)); g.setIndex(idx);
      const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.name = 'water'; return o;
    });
  }
  /** An open fire: tongues of flame that rise, part and vanish, and coals that breathe under them. */
  fire(x: number, y: number, z: number, w: number, h: number, rx: number, rz: number, from?: number, to?: number): THREE.Mesh[] {
    if (!this.burning) {
      const m = this.burning = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }), id = attribute('lamp', 'float') as N, t = (time as N).add(id.mul(11.7)), q = uv() as N, Y = q.y, X0 = q.x.sub(.5).mul(2);
      const sway = n3(vec3(X0.mul(1.3).add(id), Y.mul(1.5).sub(t.mul(1.35)), t.mul(.35))).mul(.62).add(n3(vec3(X0.mul(3.4), Y.mul(3.3).sub(t.mul(2.6)), id.add(t.mul(.6)))).mul(.3)), X = X0.add(sway.mul(smoothstep(0, .55, Y)).mul(.8));
      const tongue = (at: number, wide: number, tall: number, s: number) => { const v = Y.div(n3(vec3(t.mul(.9), s, id)).mul(.55).add(1).mul(tall)), shape = v.oneMinus().max(0).pow(.85).mul(smoothstep(-.12, .22, v)); return X.sub(n3(vec3(t.mul(.5), s + 9, id)).mul(.22).add(at)).abs().div(shape.mul(wide).add(1e-3)).oneMinus().mul(smoothstep(1, .9, v)).clamp(0, 1); };
      const tears = smoothstep(-.55, .25, n3(vec3(X.mul(3.2), Y.mul(2.6).sub(t.mul(2.2)), id.add(t.mul(.4)))).add(Y.oneMinus().mul(.5))), body = max(max(tongue(-.36, .44, .62, 1), tongue(.06, .5, .88, 2)), max(tongue(.44, .38, .55, 3), tongue(-.08, .34, .72, 4))).mul(tears).toVar();
      const hot = body.mul(Y.mul(.75).oneMinus()).toVar(), burn = mix(vec3(.9, .16, .015), mix(vec3(1, .44, .07), vec3(1, .78, .36), smoothstep(.35, .85, hot)), smoothstep(.04, .4, hot)).mul(smoothstep(0, .34, body)).mul(hot.mul(3.2).add(.5)).mul(smoothstep(0, .07, Y).mul(.75).add(.25)).mul(smoothstep(1, .8, X0.abs()));
      m.colorNode = burn; m.vertexNode = (billboarding as N)({ horizontal: true, vertical: false }); m.fog = false;
      const c = this.coal = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }), a = (positionWorld as N).xz, crack = (mx_worley_noise_float as N)(vec3(a.mul(34), 1.5)), breath = n3(vec3(a.mul(7), t.mul(.55))).mul(.5).add(.55), out = q.sub(.5).length().mul(2);
      c.colorNode = mix(vec3(.8, .07, .008), vec3(1, .42, .07), breath.mul(crack.oneMinus())).mul(smoothstep(.62, .1, crack)).mul(breath.max(0).pow(1.5)).mul(smoothstep(1, .35, out.add(n3(vec3(a.mul(18), 2)).mul(.3)))).mul(1.9); c.fog = false;
    }
    const id = ++this.lit, own = (g: THREE.BufferGeometry) => { g.setAttribute('lamp', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(id), 1)); return g; };
    const flames = new THREE.Mesh(own(new THREE.PlaneGeometry(w, h).translate(0, h / 2, 0)), this.burning), bed = new THREE.Mesh(own(new THREE.PlaneGeometry(rx * 2, rz * 2).rotateX(-Math.PI / 2)), this.coal!), glow = this.hero.flame(0, 0, 0, true)[1];
    flames.position.set(x, y, z); bed.position.set(x, y + .012, z); glow.position.set(x, y + h * .4, z); glow.scale.setScalar(h * 4.5); flames.renderOrder = 4; bed.renderOrder = 3; flames.frustumCulled = false; for (const o of [flames, bed, glow]) o.name = 'fire'; if (from !== undefined && to !== undefined) { this.timed.push({ from, to, flames, glow, size: h * 4.5 }); this.at(this.hour); } return [bed, flames, glow];
  }
  /** Fires that burn only part of the day are lit and die down; their coals glow on. */
  at(hours: number) { this.hour = hours; for (const f of this.timed) { const k = Math.max(.001, Math.min(1, (hours - f.from) * 4, (f.to - hours) * 4)); f.flames.scale.set(.4 + .6 * k, k, 1); f.glow.scale.setScalar(f.size * k); } }
}
