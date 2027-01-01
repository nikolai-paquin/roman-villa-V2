import * as THREE from 'three/webgpu';
import type { Horizon } from '../engine/sight.ts';

/** A building of its own, turned against the house: its walls are asked in its own directions. */
export interface Apart { horizon: Horizon; toLocal(x: number, z: number): [number, number] }
interface Entry { points: Float32Array; inner: Float32Array | null; apart: Apart | null; box: THREE.Box3; hidden: boolean; last: number[]; lastIn: number[] }
const MOST = 260;

/** Points spread over the surface of a thing, a step or so apart and a little in front of it. Whatever can be seen of it, one of them can be seen too. */
export function dots(o: THREE.Object3D, step = 1.3): Float32Array {
  const found = new Map<string, number[]>(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), u = new THREE.Vector3(), w = new THREE.Vector3(), put = (x: number, y: number, z: number, n: THREE.Vector3) => { const ax = Math.abs(n.x), ay = Math.abs(n.y), az = Math.abs(n.z), side = ay >= ax && ay >= az ? (n.y > 0 ? 0 : 1) : ax >= az ? (n.x > 0 ? 2 : 3) : n.z > 0 ? 4 : 5, k = `${Math.floor(x / step)},${Math.floor(y / step)},${Math.floor(z / step)},${side}`; if (!found.has(k)) found.set(k, [x + n.x * .07, y + n.y * .07, z + n.z * .07]); };
  o.traverse(q => {
    const m = q as THREE.Mesh, p = m.isMesh ? m.geometry?.attributes.position : null; if (!p) return; const ix = m.geometry.index, n = (ix ? ix.count : p.count) / 3, skip = Math.max(1, Math.floor(n / 5000));
    for (let t = 0; t < n; t += skip) {
      const at = (v: THREE.Vector3, k: number) => v.fromBufferAttribute(p, ix ? ix.getX(t * 3 + k) : t * 3 + k).applyMatrix4(m.matrixWorld); at(a, 0); at(b, 1); at(c, 2); u.subVectors(b, a); w.subVectors(c, a); const s = Math.max(1, Math.min(24, Math.ceil(Math.max(u.length(), w.length(), b.distanceTo(c)) / step))), nrm = u.clone().cross(w); if (nrm.lengthSq() < 1e-14) continue; nrm.normalize();
      for (let i = 0; i < s; i++) for (let j = 0; i + j < s; j++) { const e = (i + .33) / s, f = (j + .33) / s; put(a.x + u.x * e + w.x * f, a.y + u.y * e + w.y * f, a.z + u.z * e + w.z * f, nrm); }
    }
  });
  const all = [...found.values()], every = Math.max(1, all.length / MOST), out: number[] = []; if (every > 1.01 && step < 6) return dots(o, step * Math.min(1.8, Math.sqrt(every) * 1.05)); for (const q of all) out.push(...q); return new Float32Array(out);
}

/** What stands behind a wall need not be drawn. Rooms know that by their doors; this knows it for whatever lies under the open sky: garden stones, vats and sacks, outer walls and roofs, each asked point by point whether a wall of the house cuts the line to the eye. A few are asked with every picture, and from a few steps to each side as well, so that nothing appears late. */
export class Veil {
  private readonly of = new Map<THREE.Object3D, Entry>(); private readonly list: Entry[] = []; private readonly waiting: { o: THREE.Object3D; apart: Apart | null }[] = []; private at = 0; private due = 0; private readonly was = new THREE.Vector3(1e9, 0, 0);
  private readonly eyes = Array.from({ length: 5 }, () => ({ at: new THREE.Vector3(1e9, 0, 0), last: [-1] })); private readonly horizon: Horizon;
  constructor(horizon: Horizon) { this.horizon = horizon; }
  /** Is this thing wholly behind walls? A thing not yet known counts as seen. */
  hidden(o: THREE.Object3D, apart: Apart | null = null): boolean { const e = this.of.get(o); if (e) return e.hidden; if (e === undefined && !this.of.has(o)) { this.of.set(o, null as unknown as Entry); this.waiting.push({ o, apart }); } return false; }
  /** Do walls stand before this point, from here and from wherever one may be in a moment? */
  blocks(x: number, y: number, z: number): boolean { for (const e of this.eyes) if (this.horizon.point([e.at.x, e.at.y, e.at.z], x, y, z, e.last)) return false; return true; }
  private ask(e: Entry): boolean {
    if (e.box.distanceToPoint(this.eyes[0].at) < 4) return false; const p = e.points, n = p.length, from = e.last[1] ?? 0; // begin with the point that was seen the last time
    for (const eye of this.eyes) {
      const E = [eye.at.x, eye.at.y, eye.at.z], L = e.apart ? e.apart.toLocal(E[0], E[2]) : null, I = L ? [L[0], E[1], L[1]] : null;
      for (let k = 0; k < n; k += 3) { const i = (from + k) % n; if (!this.horizon.point(E, p[i], p[i + 1], p[i + 2], e.last)) continue; if (I && !e.apart!.horizon.point(I, e.inner![i], e.inner![i + 1], e.inner![i + 2], e.lastIn)) continue; e.last[1] = i; return false; }
    } return true;
  }
  /** Asks again about some of them, for at most so many milliseconds. After a jump, about all. */
  step(eye: THREE.Vector3, most = .6) {
    const moved = eye.distanceTo(this.was), t = performance.now(); if (moved > .25) { const far = moved > 4; this.was.copy(eye); this.horizon.around(eye, 2.6, this.eyes); this.due = this.list.length; if (far) most = 60; }
    for (let w = this.waiting.pop(); w; w = this.waiting.pop()) { w.o.updateWorldMatrix(true, true); const points = dots(w.o), box = new THREE.Box3(), v = new THREE.Vector3(), inner = w.apart ? new Float32Array(points.length) : null; for (let i = 0; i < points.length; i += 3) { box.expandByPoint(v.fromArray(points, i)); if (inner) { const [x, z] = w.apart!.toLocal(points[i], points[i + 2]); inner[i] = x; inner[i + 1] = points[i + 1]; inner[i + 2] = z; } } const e: Entry = { points, inner, apart: w.apart, box, hidden: false, last: [-1, 0], lastIn: [-1] }; if (!points.length) continue; e.hidden = this.ask(e); this.of.set(w.o, e); this.list.push(e); if (performance.now() - t > most * 2) break; }
    for (; this.due > 0 && performance.now() - t < most; this.due--) { const e = this.list[this.at = (this.at + 1) % this.list.length]; e.hidden = this.ask(e); }
  }
  private readonly pools = new Map<THREE.Box3, { eyes: number[][]; seen: Map<THREE.Object3D, boolean> }>();
  /** Can this be seen from the water of a pool? Neither moves, so it is worked out once. */
  from(box: THREE.Box3, o: THREE.Object3D): boolean {
    const e = this.of.get(o); if (!e) return true; let p = this.pools.get(box); if (!p) { const { min, max } = box, y = max.y + .06, a = .15; this.pools.set(box, p = { eyes: [[(min.x + max.x) / 2, y, (min.z + max.z) / 2], [min.x + a, y, min.z + a], [max.x - a, y, min.z + a], [max.x - a, y, max.z - a], [min.x + a, y, max.z - a]], seen: new Map() }); }
    let s = p.seen.get(o); if (s === undefined) { s = false; const last = [-1]; for (const q of p.eyes) { for (let i = 0; i < e.points.length && !s; i += 3) s = this.horizon.point(q, e.points[i], e.points[i + 1], e.points[i + 2], last); if (s) break; } p.seen.set(o, s); } return s;
  }
  get count(): [number, number] { return [this.list.filter(e => e.hidden).length, this.list.length]; }
}

/** Cuts a large shape into squares of so many metres, so that the parts out of sight can be left out. Small remains stay together. */
export function squares(g: THREE.BufferGeometry, side: number, least: number): THREE.BufferGeometry[] {
  const p = g.attributes.position, ix = g.index!, n = ix.count / 3, lists = new Map<string, number[]>();
  for (let t = 0; t < n; t++) { const i = ix.getX(t * 3), j = ix.getX(t * 3 + 1), k = ix.getX(t * 3 + 2), key = `${Math.floor((p.getX(i) + p.getX(j) + p.getX(k)) / 3 / side)},${Math.floor((p.getZ(i) + p.getZ(j) + p.getZ(k)) / 3 / side)}`, l = lists.get(key); if (l) l.push(i, j, k); else lists.set(key, [i, j, k]); }
  const rest: number[] = [], big: number[][] = []; for (const l of lists.values()) if (l.length / 3 < least) for (const i of l) rest.push(i); else big.push(l); if (rest.length) big.push(rest); return big.length < 2 ? [g] : big.map(l => pick(g, l));
}
/** A part of a shape: the same points, fewer faces. */
export function pick(g: THREE.BufferGeometry, list: number[]): THREE.BufferGeometry {
  const q = new THREE.BufferGeometry(), p = g.attributes.position, v = new THREE.Vector3(), box = new THREE.Box3().makeEmpty(); for (const [k, at] of Object.entries(g.attributes)) q.setAttribute(k, at); q.setIndex(p.count > 65535 ? new THREE.Uint32BufferAttribute(list, 1) : new THREE.Uint16BufferAttribute(list, 1));
  for (const i of list) box.expandByPoint(v.fromBufferAttribute(p, i)); q.boundingBox = box; q.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); return q;
}

/** A bush for seeing from further off: one leaf in so many, each that much larger about its own middle. What is far larger than a leaf (the dark heart of a hedge, a stem) stays whole and as it is. */
export function thinned(g: THREE.BufferGeometry, every: number, grow: number): THREE.BufferGeometry {
  const ix = g.index!, p = g.attributes.position, up = Int32Array.from({ length: p.count }, (_, i) => i), find = (i: number): number => { while (up[i] !== i) { up[i] = up[up[i]]; i = up[i]; } return i; };
  for (let t = 0; t < ix.count; t += 3) { const a = find(ix.getX(t)); up[find(ix.getX(t + 1))] = a; up[find(ix.getX(t + 2))] = a; }
  const leaf = new Map<number, number>(), sum: number[][] = []; for (let i = 0; i < p.count; i++) { const r = find(i); let l = leaf.get(r); if (l === undefined) { leaf.set(r, l = sum.length); sum.push([0, 0, 0, 0]); } const s = sum[l]; s[0] += p.getX(i); s[1] += p.getY(i); s[2] += p.getZ(i); s[3]++; }
  const wide = new Float32Array(sum.length); for (let i = 0; i < p.count; i++) { const l = leaf.get(find(i))!, s = sum[l]; wide[l] = Math.max(wide[l], Math.hypot(p.getX(i) - s[0] / s[3], p.getY(i) - s[1] / s[3], p.getZ(i) - s[2] / s[3])); }
  const usual = [...wide].sort((a, b) => a - b)[wide.length >> 1], big = (l: number) => wide[l] > usual * 4;
  if (sum.length < every * 8) return g; const list: number[] = []; for (let t = 0; t < ix.count; t += 3) { const l = leaf.get(find(ix.getX(t)))!; if (l % every === 0 || big(l)) list.push(ix.getX(t), ix.getX(t + 1), ix.getX(t + 2)); }
  const at = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const l = leaf.get(find(i))!, s = sum[l], by = big(l) ? 1 : grow; for (const [k, v] of [p.getX(i), p.getY(i), p.getZ(i)].entries()) { const m = s[k] / s[3]; at[i * 3 + k] = m + (v - m) * by; } }
  const q = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(g.attributes)) if (k !== 'position') q.setAttribute(k, a); q.setAttribute('position', new THREE.BufferAttribute(at, 3)); q.setIndex(list); q.computeBoundingBox(); q.computeBoundingSphere(); return q;
}
