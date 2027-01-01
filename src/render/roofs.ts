import * as THREE from 'three/webgpu';
import { attribute, float, mix, normalMap, positionWorld, texture, uv, vec2, vec3 } from 'three/tsl';
import type { MeshData } from '../engine/build.ts';
import { AFAR, type Hero } from './hero.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
type P3 = [number, number, number];
/** One row of flat tiles across and one tile up the slope, in metres. The tile picture holds two rows and one tile. */
const ROW = .45, TILE = .6, NEAR = 34, CHUNK = 12;
const hash = (a: number, b: number) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };

/** Collects corners for one mesh. */
class Pile {
  readonly p: number[] = []; readonly n: number[] = []; readonly uv: number[] = []; readonly t: number[] = []; readonly i: number[] = [];
  at(p: P3, n: P3, u: number, v: number, tint: number) { this.p.push(...p); this.n.push(...n); this.uv.push(u, v); this.t.push(tint); return this.p.length / 3 - 1; }
  geometry() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setAttribute('shade', new THREE.Float32BufferAttribute(this.t, 1)); g.setIndex(this.i); g.computeBoundingSphere(); return g; }
}
const add = (a: P3, b: P3, k = 1): P3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], dot = (a: P3, b: P3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a: P3, b: P3): P3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a: P3): P3 => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

/** A half-round tile lying along `up`, a little wider at its lower end so that it laps over the one below, as the real ones do. */
function round(o: Pile, from: P3, up: P3, out: P3, long: number, r0: number, r1: number, lift0: number, lift1: number, tint: number, u0: number, sides: number, plug: boolean) {
  const side = cross(up, out), ring: number[][] = [[], []];
  for (const e of [0, 1]) for (let s = 0; s <= sides; s++) { const a = Math.PI * s / sides, r = e ? r1 : r0, c = Math.cos(a), q = Math.sin(a), at = add(add(add(from, up, e * long), side, c * r), out, q * r * .92 + (e ? lift1 : lift0)); ring[e].push(o.at(at, unit(add([side[0] * c, side[1] * c, side[2] * c], out, q)), u0 + s / sides * .3, e * long / TILE, tint)); }
  for (let s = 0; s < sides; s++) o.i.push(ring[0][s], ring[1][s], ring[0][s + 1], ring[0][s + 1], ring[1][s], ring[1][s + 1]);
  if (plug) { // the open end at the eaves, stopped with mortar, and the lip of every lap
    const back: P3 = [-up[0], -up[1], -up[2]], mid = o.at(add(from, out, lift0), back, u0, 0, tint * .5), e: number[] = []; for (let s = 0; s <= sides; s++) { const a = Math.PI * s / sides; e.push(o.at(add(add(from, side, Math.cos(a) * r0), out, Math.sin(a) * r0 * .92 + lift0), back, u0 + s / sides * .3, .05, tint * .62)); } for (let s = 0; s < sides; s++) o.i.push(mid, e[s], e[s + 1]);
  }
}

interface Chunk { mid: THREE.Vector3; near: THREE.Mesh; far: THREE.Mesh }
/** Every roof on the estate, tiled by rule: flat tiles in the picture, half-round cover tiles over their joints, bigger ones along ridges and hips. */
export class Roofs {
  readonly group = new THREE.Group(); private readonly chunks: Chunk[] = []; private readonly plain: THREE.Mesh[] = [];
  /** `bare` says where a finished model already has its own row of tiles along the eaves. */
  constructor(roofs: { mesh: MeshData; rot: number; origin: [number, number] }[], first: THREE.Material, bare: (x: number, z: number) => boolean = () => false) {
    const near = new Map<string, Pile>(), far = new Map<string, Pile>(), pile = (m: Map<string, Pile>, p: P3) => { const k = `${Math.floor(p[0] / CHUNK)},${Math.floor(p[2] / CHUNK)}`; let q = m.get(k); if (!q) m.set(k, (q = new Pile())); return q; };
    for (const { mesh, rot, origin } of roofs) {
      const c = Math.cos(rot), s = Math.sin(rot), turn = (x: number, y: number, z: number): P3 => [x * c + z * s + origin[0], y, -x * s + z * c + origin[1]], spin = (x: number, y: number, z: number): P3 => [x * c + z * s, y, -x * s + z * c]; const pan = new Pile(), rows = new Map<string, { n: P3; e: P3; up: P3; u: number; d: number; list: [number, number][] }>(), edges = new Map<string, { a: P3; b: P3; n: P3[] }>(), key = (p: P3) => p.map(v => Math.round(v * 50)).join();
      for (let i = 0; i < mesh.indices.length; i += 3) {
        const I = [0, 1, 2].map(k => mesh.indices[i + k]), v = I.map(j => turn(mesh.positions[j * 3], mesh.positions[j * 3 + 1], mesh.positions[j * 3 + 2])), n = unit(spin(mesh.normals[I[0] * 3], mesh.normals[I[0] * 3 + 1], mesh.normals[I[0] * 3 + 2]));
        const top = n[1] > .3, flat = Math.hypot(n[0], n[2]) < .02, down: P3 = flat ? [0, 0, 1] : unit([n[0], 0, n[2]]), e: P3 = [-down[2], 0, down[0]], up = unit(cross(n, e)), way: P3 = up[1] < 0 ? [-up[0], -up[1], -up[2]] : up;
        const uvOf = (p: P3) => top ? [dot(p, e) / (ROW * 2), dot(p, way) / TILE] : [dot(p, [-n[2], 0, n[0]]) / (ROW * 2), .1 + p[1] * .2]; const j = v.map(p => { const [a, b] = uvOf(p); return pan.at(p, n, a, b, top ? 1 : .8); }); pan.i.push(...j);
        if (!top || flat) continue; const us = v.map(p => dot(p, e)), vs = v.map(p => dot(p, way)), d = dot(v[0], n), face = `${n.map(q => q.toFixed(2))}|${d.toFixed(1)}`;
        for (let k = 0; k < 3; k++) { const a = v[k], b = v[(k + 1) % 3], id = [key(a), key(b)].sort().join('/'), had = edges.get(id); if (had) had.n.push(n); else edges.set(id, { a, b, n: [n] }); }
        for (let r = Math.ceil(Math.min(...us) / ROW); r * ROW <= Math.max(...us); r++) { const u = r * ROW, cut: number[] = []; for (let k = 0; k < 3; k++) { const a = us[k], b = us[(k + 1) % 3]; if ((a - u) * (b - u) <= 0 && a !== b) cut.push(vs[k] + (vs[(k + 1) % 3] - vs[k]) * (u - a) / (b - a)); } if (cut.length < 2) continue; const lo = Math.min(...cut), hi = Math.max(...cut); if (hi - lo < 1e-3) continue; const id = `${face}|${r}`; let row = rows.get(id); if (!row) rows.set(id, (row = { n, e, up: way, u, d, list: [] })); row.list.push([lo, hi]); }
      }
      const m = new THREE.Mesh(pan.geometry(), first); m.castShadow = m.receiveShadow = true; this.plain.push(m); this.group.add(m);
      for (const { n, e, up, u, d, list } of rows.values()) { list.sort((a, b) => a[0] - b[0]); const runs: [number, number][] = []; for (const [a, b] of list) { const l = runs.at(-1); if (l && a <= l[1] + .02) l[1] = Math.max(l[1], b); else runs.push([a, b]); }
        const at = (v: number): P3 => add(add([n[0] * d, n[1] * d, n[2] * d], e, u), up, v);
        for (let [a, b] of runs) { if (b - a < .12) continue; a -= .03; { const q = at(a + .3); if (bare(q[0], q[2])) a += .66; } if (b - a < .12) continue;
          const count = Math.max(1, Math.round((b - a) / TILE)), long = (b - a) / count; for (let i = 0; i < count; i++) { const v = a + i * long, p = at(v), k = hash(u * 7.1 + n[0] * 3, v * 5.3 + n[2]), k2 = hash(v * 3.7, u * 9.1), skew = (k2 - .5) * .012; const q = add(add(p, e, skew), n, -.012 + (k - .5) * .008); round(pile(near, p), q, unit(add(up, e, (k - .5) * .02)), n, long + .05, .088, .07, .012, -.004, .78 + .38 * k, k2, 6, true); }
          for (let v = a; v < b - .05; v += 6) { const l = Math.min(6, b - v), p = at(v); round(pile(far, p), p, up, n, l, .084, .08, 0, 0, .93, u * .37, 3, v === a); } }
      }
      // ridges and hips: where two slopes meet and both fall away from the line
      const lines = new Map<string, { a: P3; d: P3; out: P3; list: [number, number][] }>(); for (const { a, b, n } of edges.values()) { if (n.length !== 2 || dot(n[0], n[1]) > .995) continue; let q = unit([b[0] - a[0], b[1] - a[1], b[2] - a[2]]); if (q[1] < -1e-3 || Math.abs(q[1]) <= 1e-3 && (q[0] < -1e-3 || Math.abs(q[0]) <= 1e-3 && q[2] < 0)) q = [-q[0], -q[1], -q[2]]; const out = unit(add(n[0], n[1])), in0 = cross(n[0], q), swell = dot(in0, n[1]) * Math.sign(dot(cross(n[0], n[1]), q) || 1); void swell;
        // convex if a point a little way down one slope lies under the other's plane
        const w = unit(cross(q, n[0])), foot = [w, [-w[0], -w[1], -w[2]] as P3].find(t => t[1] < -1e-4 || Math.abs(t[1]) <= 1e-4) ?? w; if (dot(foot, n[1]) > -1e-3 || foot[1] > 0) continue; const base = add(a, q, -dot(a, q)), id = `${key(q.map(v => v * .5) as P3)}|${key(base)}`, t0 = dot(a, q), t1 = dot(b, q); let l = lines.get(id); if (!l) lines.set(id, (l = { a: base, d: q, out, list: [] })); l.list.push([Math.min(t0, t1), Math.max(t0, t1)]); }
      for (const { a, d, out, list } of lines.values()) { list.sort((p, q) => p[0] - q[0]); const runs: [number, number][] = []; for (const [p, q] of list) { const l = runs.at(-1); if (l && p <= l[1] + .03) l[1] = Math.max(l[1], q); else runs.push([p, q]); }
        for (const [p, q] of runs) { if (q - p < .3) continue; const count = Math.max(1, Math.round((q - p) / .5)), long = (q - p) / count, side = unit(cross(d, out)), real = unit(cross(side, d)); const o: P3 = real[1] < 0 ? [-real[0], -real[1], -real[2]] : real; for (let i = 0; i < count; i++) { const v = p + i * long, k = hash(v * 3.1, a[0] + a[2]), at = add(add(a, d, v), o, -.02 + k * .01); round(pile(near, at), at, d, o, long + .05, .13, .108, .014, 0, .74 + .36 * k, k, 7, true); } for (let v = p; v < q - .05; v += 6) { const at = add(add(a, d, v), o, -.015); round(pile(far, at), at, d, o, Math.min(6, q - v), .125, .12, 0, 0, .9, 0, 3, false); } } }
    }
    for (const [k, g] of near) { const f = far.get(k), a = new THREE.Mesh(g.geometry(), first), b = new THREE.Mesh((f ?? new Pile()).geometry(), first); for (const m of [a, b]) { m.castShadow = m.receiveShadow = true; this.group.add(m); } b.castShadow = false; b.layers.set(AFAR); this.chunks.push({ mid: a.geometry.boundingSphere!.center.clone(), near: a, far: b }); }
    this.group.traverse(o => { o.matrixAutoUpdate = false; o.static = true; });
  }
  get triangles() { return this.chunks.reduce((n, c) => n + c.near.geometry.index!.count / 3, 0); }
  /** Puts fired clay on once its picture has arrived. Roofs lie in the open air, so they take plain sun and sky. */
  finish(hero: Hero, daylight: N) {
    const make = (cover: boolean) => { const m = new THREE.MeshStandardNodeMaterial({ metalness: 0, side: cover ? THREE.FrontSide : THREE.DoubleSide }), at: N = cover ? (uv() as N).mul(vec2(1, 1)) : uv(), raw = texture(hero.picture('tiles_n'), at) as N, xy = raw.xy.mul(2).sub(1), p = positionWorld as N; const big: N = p.x.mul(.61).add(p.z.mul(.37)).sin().mul(p.z.mul(.83).sub(p.x.mul(.29)).sin()), stain = big.mul(.5).add(.5);
      m.colorNode = (texture(hero.picture('tiles_c'), at) as N).rgb.mul((attribute as N)('shade', 'float')).mul((mix as N)(vec3(1.0, .93, .86), vec3(.8, .8, .74), stain)).mul(cover ? 1.0 : .88); m.normalNode = (normalMap as N)(vec3(raw.xy, xy.dot(xy).oneMinus().max(.02).sqrt().mul(.5).add(.5)), vec2(cover ? .7 : 1)); m.roughnessNode = raw.z.clamp(.45, 1) as N; m.aoNode = daylight ?? float(1); m.shadowSide = THREE.FrontSide; return m; };
    const pan = make(false), cover = make(true); for (const m of this.plain) m.material = pan; for (const c of this.chunks) c.near.material = c.far.material = cover;
  }
  /** Real tiles close by, plain ribs further off. */
  update(eye: THREE.Vector3) { for (const c of this.chunks) { const d = Math.hypot(c.mid.x - eye.x, c.mid.z - eye.z), on = d < NEAR + (c.near.visible ? 3 : 0); c.near.visible = on; c.far.visible = !on; } }
}
