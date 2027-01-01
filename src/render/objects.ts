import { ease } from './ease.ts';
import * as THREE from 'three/webgpu';
import { normalMap, texture, uv } from 'three/tsl';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { pictures } from './ktx.ts';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import type { Hero } from './hero.ts';
import { home } from '../home.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
type Model = { near: THREE.Mesh[]; far: THREE.Mesh[] };
/** Finished models of things, by name. The first few come with the page, the rest when somebody needs them. Any that are not made yet are simply missing. */
export class Objects {
  private readonly made = new Map<string, Model>(); private readonly asked = new Map<string, Promise<Model | null>>(); private readonly loader: GLTFLoader; private readonly hero: Hero; private readonly where = new Map<string, string>();
  private constructor(loader: GLTFLoader, hero: Hero) { this.loader = loader; this.hero = hero; }
  static async load(renderer: THREE.WebGPURenderer, hero: Hero, first = home + '/proof/objects/', more = home + '/house/objects/') {
    const o = new Objects(new GLTFLoader().setKTX2Loader(pictures(renderer)).setMeshoptDecoder(MeshoptDecoder), hero), list = async (b: string): Promise<string[]> => { const r = await fetch(b + 'list.json').catch(() => null); return r?.ok && r.headers.get('content-type')?.includes('json') ? r.json() : []; };
    const [a, b] = await Promise.all([list(first), list(more)]); for (const n of b) o.where.set(n, more); for (const n of a) o.where.set(n, first); await Promise.all(a.map(n => o.need(n))); return o;
  }
  get(name: string) { return this.made.get(name); }
  /** `couch+couchthrow` is one thing made of two models that share their middle. */
  has(name: string) { return name.split('+').every(n => this.where.has(n)); }
  need(name: string): Promise<Model | null> { let p = this.asked.get(name); if (!p) { p = this.has(name) ? (name.includes('+') ? this.both(name) : this.bring(name)).catch(e => { console.warn(`"${name}" could not load:`, e); return null; }) : Promise.resolve(null); this.asked.set(name, p); } return p; }
  private async both(name: string): Promise<Model> { const all = (await Promise.all(name.split('+').map(n => this.need(n)))).filter(m => m !== null), o = { near: all.flatMap(m => m.near), far: all.flatMap(m => m.far) }; this.made.set(name, o); return o; }
  private async bring(name: string): Promise<Model> {
    const g = await this.loader.loadAsync(`${this.where.get(name)}${name}.glb`), pick = (n: string) => { const o: THREE.Mesh[] = []; g.scene.updateMatrixWorld(true); g.scene.getObjectByName(n)?.traverse(c => { if ((c as THREE.Mesh).isMesh) { c.matrixWorld.decompose(c.position, c.quaternion, c.scale); o.push(c as THREE.Mesh); } }); return o; };
    const made = new Map<THREE.Material, THREE.Material>(), near = pick('near'), far = pick('far'); for (const m of [...near, ...far]) { const s = m.material as THREE.MeshStandardMaterial; if (!made.has(s)) made.set(s, dress(this.hero, s, METAL.has(name) ? 'metal' : MIXED.has(name) ? 'mixed' : 'plain', LIFT[name] ?? 1)); m.material = made.get(s)!; m.castShadow = m.receiveShadow = true; } const cut = TURNS[name], o = cut ? { near: near.flatMap(m => split(m, cut)), far: far.flatMap(m => split(m, cut)) } : { near, far }; this.made.set(name, o); return o;
  }
}
/** Metal shows only what it reflects, and these rooms are dim, so it gets a stronger reflection and a little body colour. */
const METAL = new Set(['lamp', 'jug', 'cup', 'krater', 'cauldron', 'brazier', 'strigils', 'silver', 'tripod', 'incense', 'victory', 'cat', 'bronzehorse', 'elephant', 'carnyx', 'gaulhelmet']);
/** Metal together with wood, leather or cloth: their own picture tells which is which. */
const MIXED = new Set(['armour', 'trophy', 'chariot', 'throne', 'bisellium', 'spoils', 'strongbox', 'hanging', 'rhine']);
/** Some models come with darker colours than the real thing. */
const LIFT: Record<string, number> = { basket: 1.7, loaf: 1.35, lamp: 1.4, jar: 1.1, wicker: 2.1, folding: 1.5, mortar: 1.2, lyre: 1.3, scrolls: 1.2 };
function dress(hero: Hero, s: THREE.MeshStandardMaterial, kind: 'plain' | 'metal' | 'mixed', lift: number) { const m = new THREE.MeshStandardNodeMaterial(); m.color.copy(s.color).multiplyScalar(lift); m.map = s.map; m.roughness = s.roughness; m.metalness = s.metalness; m.roughnessMap = s.roughnessMap; m.metalnessMap = s.metalnessMap; m.side = s.side; if (s.normalMap) m.normalNode = (normalMap as N)(texture(s.normalMap, uv())); const metal = kind === 'metal' || kind === 'mixed' && !m.map; /* a rod or a gilt bead without a picture of its own */ if (metal) m.metalness = .78; else if (kind === 'mixed' && m.metalnessMap) m.metalness = .85; else { m.metalness = 0; m.metalnessMap = null; m.roughness = Math.max(m.roughness, 1); } return hero.movable(m, metal ? 2.4 : kind === 'mixed' ? 1.7 : 1); }
/** Things whose upper part goes round, and how high up it begins (metres). */
const TURNS: Record<string, number> = { quern: .108 };
/** Cuts a model in two at a height. The upper part can then be turned by itself. */
function split(m: THREE.Mesh, above: number): THREE.Mesh[] {
  const g = m.geometry, p = g.attributes.position, ix = g.index!, to = new THREE.Matrix4().compose(m.position, m.quaternion, m.scale), v = new THREE.Vector3(), y = Array.from({ length: p.count }, (_, i) => v.fromBufferAttribute(p, i).applyMatrix4(to).y), low: number[] = [], high: number[] = [];
  for (let i = 0; i < ix.count; i += 3) { const t = [ix.getX(i), ix.getX(i + 1), ix.getX(i + 2)]; ((y[t[0]] + y[t[1]] + y[t[2]]) / 3 < above ? low : high).push(...t); }
  return [low, high].map((t, i) => { const q = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(g.attributes)) q.setAttribute(k, a); q.setIndex(t); const o = m.clone(); o.geometry = q; o.userData = { turns: i === 1 }; return o; });
}
/** One copy to put in the world: full detail close to, light further off, gone when it is too small to see. */
export function stand(o: Model) { const l = new THREE.LOD(), g = (a: THREE.Mesh[]) => { const q = new THREE.Group(); q.add(...a.map(m => m.clone())); const up = q.children.filter(c => c.userData.turns); if (up.length) { const t = new THREE.Group(); t.name = 'runner'; t.add(...up); q.add(t); } return q; }; l.addLevel(g(o.near), 0); l.addLevel(g(o.far), ease.phone ? 2.6 : ease.rich ? 12 : 7); l.addLevel(new THREE.Object3D(), ease.phone ? 22 : ease.rich ? 80 : 40); return l; }
