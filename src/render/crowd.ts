import * as THREE from 'three/webgpu';
import { attribute, positionLocal, texture, time, uv, vec3 } from 'three/tsl';
import type { Hero } from './hero.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
/** Stand-ins as heavy as the finished world will be: 40 leafy trees and 30 small objects. Used only by the speed test. */
export function crowd(hero: Hero) {
  const group = new THREE.Group(), o = new THREE.Object3D(); let seed = 9; const rnd = () => ((seed = Math.imul(seed ^ seed >>> 15, 0x2c1b3c6d) + 0x9e3779b9 | 0) >>> 0) / 4294967296;
  { // a tree: 2,600 leaf sprays on a rounded, broken crown (5,200 triangles) and a trunk
    const P: number[] = [], M: number[] = [], U: number[] = [], T: number[] = [], I: number[] = [], lumps = Array.from({ length: 9 }, () => { const a = rnd() * 6.28, r = .16 + rnd() * .12; return [Math.cos(a) * r, .62 + (rnd() - .4) * .34, Math.sin(a) * r, .14 + rnd() * .1]; });
    for (let i = 0; i < 2600; i++) { const [lx, ly, lz, lr] = lumps[i % 9], a = rnd() * 6.28, y = rnd() * 2 - 1, q = Math.sqrt(1 - y * y), n = [Math.cos(a) * q, y, Math.sin(a) * q], r = lr * (.72 + .3 * rnd()), c = [lx + n[0] * r, ly + n[1] * r * .8, lz + n[2] * r], s = .016 + rnd() * .012, u = 1024 + 128 * Math.floor(rnd() * 4), d = [rnd() - .5, rnd() - .5, rnd() - .5], g = [n[1] * d[2] - n[2] * d[1], n[2] * d[0] - n[0] * d[2], n[0] * d[1] - n[1] * d[0]], gl = Math.hypot(...g) || 1, e = g.map(v => v / gl), h = [n[1] * e[2] - n[2] * e[1], n[2] * e[0] - n[0] * e[2], n[0] * e[1] - n[1] * e[0]], k = P.length / 3, b = .5 + .3 * rnd() + .15 * n[1];
      for (const [p, w, uu, v] of [[-.6, -1, u + 4, 1 - 252 / 1024], [.6, -1, u + 124, 1 - 252 / 1024], [.6, 1, u + 124, 1 - 4 / 1024], [-.6, 1, u + 4, 1 - 4 / 1024]]) { P.push(...c.map((v0, j) => v0 + (e[j] * p + (h[j] * .8 + n[j] * .5) * w) * s)); M.push(...n); U.push(uu / 2048, v); T.push(b, b, b * .85); } I.push(k, k + 1, k + 2, k, k + 2, k + 3); }
    const leaf = new THREE.BufferGeometry(); leaf.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); leaf.setAttribute('normal', new THREE.Float32BufferAttribute(M, 3)); leaf.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); leaf.setAttribute('tint', new THREE.Float32BufferAttribute(T, 3)); leaf.setIndex(I);
    const m = new THREE.MeshStandardNodeMaterial({ side: THREE.DoubleSide, roughness: .6 }), pic = texture(hero.picture('leaves_c'), uv()) as N; m.colorNode = pic.rgb.mul((attribute as N)('tint', 'vec3')).mul(1.5); m.opacityNode = pic.a; m.alphaTest = .5; m.positionNode = (positionLocal as N).add(vec3((time as N).mul(1.2).add((positionLocal as N).x.mul(9)).sin(), 0, (time as N).add((positionLocal as N).z.mul(8)).cos()).mul((positionLocal as N).y.mul(.004))); hero.movable(m);
    const bark = new THREE.CylinderGeometry(.02, .035, .6, 10, 6).translate(0, .3, 0), n = bark.attributes.position.count; bark.setAttribute('tint', new THREE.Float32BufferAttribute(new Float32Array(n * 3).fill(.7), 3));
    for (const [g, mat] of [[leaf, m], [bark, hero.looseMaterial('wood_beam')]] as const) { const t = new THREE.InstancedMesh(g, mat, 40); for (let i = 0; i < 40; i++) { o.position.set(112 + (i % 8) * 3.6 + (i >> 3) % 2 * 1.6, 0, 44 + (i >> 3) * 5.4); o.rotation.y = i * 2.4; o.scale.setScalar(4.4 + (i * 7 % 5) * .4); o.updateMatrix(); t.setMatrixAt(i, o.matrix); } t.castShadow = t.receiveShadow = true; t.computeBoundingSphere(); group.add(t); }
  }
  { // thirty jars and jugs, each its own mesh of about 6,000 triangles
    const surfaces = ['terracotta', 'bronze', 'wood_fine'].filter(s => hero.has(s)); const spots: [number, number, number][] = [];
    for (let i = 0; i < 12; i++) spots.push([70.4 + i * .42, 0, 60.7]); for (let i = 0; i < 6; i++) spots.push([88.6 + i * .3, .79, 54.1]); for (let i = 0; i < 12; i++) spots.push([97.1 + i * .4, 0, 51.2 + (i % 2) * 10.2]);
    spots.forEach(([x, y, z], i) => { const h = y ? .22 : .5 + (i % 4) * .09, w = h * (.24 + (i % 3) * .03), pts = Array.from({ length: 49 }, (_, k) => { const t = k / 48; return new THREE.Vector2(Math.max(.001, w * (t < .04 ? t / .04 * .5 : .5 + .5 * Math.sin((t - .04) * 3.05) - (t > .8 ? (t - .8) * 1.1 : 0) + (t > .94 ? (t - .94) * 2.4 : 0))), t * h); }), g = new THREE.LatheGeometry(pts, 64), n = g.attributes.position.count; g.setAttribute('tint', new THREE.Float32BufferAttribute(new Float32Array(n * 3).fill(.78), 3));
      const m = new THREE.Mesh(g, hero.looseMaterial(surfaces[i % surfaces.length])); m.name = 'small'; m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; group.add(m); });
  }
  return group;
}
