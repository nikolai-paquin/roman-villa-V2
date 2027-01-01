import * as THREE from 'three/webgpu';
import { ease } from './ease.ts';

/* eslint-disable @typescript-eslint/no-explicit-any */
type N = any;
/** What one drawing of a thing was last given. */
interface Given { age: number; gone: unknown; due: number; a: unknown; b: unknown; lamps: unknown; glow: number; /** Where it stood. */ at: Float32Array | null }
const same = (a: Float32Array, b: ArrayLike<number>) => { for (let i = 15; i >= 0; i--) if (a[i] !== Math.fround(b[i])) return false; return true; };
/** The pictures of light a surface reads. They change for others with the hour. */
export interface Read { a: { value: unknown }; b: { value: unknown }; lamps: { value: unknown } }

/**
 * three.js gives every thing its place, its pictures and its settings again for each picture it is drawn into, whether or not any of them
 * changed: for a thousand walls, pots and benches that took the processor longer than all the rest together. Whatever stands still is given
 * them only when something did change, and now and then to be sure. What changes for all alike (the camera, the sun, the clock) lies
 * in one shared place, and is still passed on for every picture.
 */
export class Still {
  private age = 0; private turn = 0; private readonly given = new WeakMap<object, Given>(); /** Off, all is done the way three.js does it, for comparing. */ on = !ease.phone;
  private readonly glow: (room: string | undefined) => number;
  constructor(renderer: THREE.WebGPURenderer, glow: (room: string | undefined) => number) {
    this.glow = glow; const r = renderer as N, nodes = r._nodes, was = nodes.needsRefresh.bind(nodes), FULL = 2, SHARED = 1, NONE = 0;
    // a picture that is thrown away may still be held by things that were not asked again: after that everyone is
    for (const o of [r.backend, r._textures]) for (const k of ['destroyTexture', '_destroyTexture']) if (typeof o[k] === 'function') { const f = o[k]; o[k] = (...q: unknown[]) => { this.age++; return f.apply(o, q); }; }
    nodes.needsRefresh = (ro: N): number => {
      const o = ro.object as THREE.Mesh; if (!this.on || !o.static && (!o.isMesh || !o.frustumCulled /* herds and swarms, drawn from lists of their own */ || (o as N).isSkinnedMesh || (o as N).isInstancedMesh || (o as N).isBatchedMesh || (o.geometry as N)?.isInstancedBufferGeometry)) return was(ro); const read = (o.material as N).reads as Read | undefined, glow = read ? this.glow(o.userData.room as string | undefined) : 0, gone = ro._geometries?.attributes?.disposeVersion; let g = this.given.get(ro);
      if (!g) { const n = was(ro); this.given.set(ro, { age: this.age, gone, due: 9, a: read?.a.value, b: read?.b.value, lamps: read?.lamps.value, glow, at: o.static ? null : new Float32Array(o.matrixWorld.elements) }); return n; }
      if (g.age !== this.age || g.gone !== gone || --g.due <= 0 || read && (g.a !== read.a.value || g.b !== read.b.value || g.lamps !== read.lamps.value || Math.abs(g.glow - glow) > .002) || g.at && !same(g.at, o.matrixWorld.elements)) { const first = g.due > 7; g.age = this.age; g.gone = gone; g.due = first ? g.due : 6 + (this.turn = (this.turn + 1) % 5); if (read) { g.a = read.a.value; g.b = read.b.value; g.lamps = read.lamps.value; } g.glow = glow; g.at?.set(o.matrixWorld.elements); const m = ro.getMonitor(); m.renderId = nodes.getNodeFrameForRender(ro).renderId; return FULL; }
      const m = ro.getMonitor(), id = nodes.getNodeFrameForRender(ro).renderId; if (m.renderId !== id) { m.renderId = id; return SHARED; } return NONE;
    };
  }
  /** Ask everything again for the next picture. */
  stir() { this.age++; }
}
