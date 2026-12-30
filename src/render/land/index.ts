import { ease } from '../ease.ts';
import * as THREE from 'three/webgpu';
import { atan, mix, normalView, positionViewDirection, positionWorld, smoothstep, vec2, vec3 } from 'three/tsl';
import type { World } from '../../engine/schema.ts';
import { Flora } from '../flora.ts';
import type { Hero } from '../hero.ts';
import { country, type Stones } from './country.ts';
import { Grass, GroundMap, ground } from './ground.ts';
import type { Sky } from '../sky.ts';
import { POND } from '../../../worlds/roman-villa/estate.ts';
import { home } from '../../home.ts';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type N = any;
/** Everything that grows, and the ground it grows on. */
export class Land {
  readonly group = new THREE.Group(); readonly map: GroundMap; readonly flora: Flora; readonly grass: Grass; private last = new THREE.Vector3(1e9, 0, 0); private readonly stones: Stones;
  /** Blocks of the plain world that plants stand in for. */
  static readonly PLANTS = new Set(['vine', 'crop']);
  static async load(hero: Hero, world: World, full: boolean, map: GroundMap, sky: Sky) { const haze = sky.haze;
    const [flora, land, atlas] = await Promise.all([Flora.load(hero, world), ground(hero, world, map), fetch(home + '/land/atlas.json').then(r => r.json()) as Promise<Record<string, { at: number[]; w: number; h: number }>>]);
    if (!full) flora.detail = .68; const out = await country(hero, world, flora, land, sky, full); hero.pool('A', POND.x - 8, POND.z - 7, 16, 14, POND.level, false, () => { // the far bank and the hills dark along the edge, then the sky from the horizon up
      const up = (positionViewDirection as N).dot(normalView as N).clamp(0, 1), sky = mix((haze as N).mul(1.1), (haze as N).mul(vec3(.42, .66, 1.12)), smoothstep(.06, .5, up)) as N; return mix((haze as N).mul(vec3(.25, .29, .24)), sky, smoothstep(.035, .12, up)); }, out.group, (() => { const q = (positionWorld as N).xz.sub(vec2(POND.x, POND.z)), far = q.mul(vec2(1, 1.25)).length().div(POND.r).add((atan as N)(q.y, q.x).mul(3).sin().mul(.05)); return { deep: smoothstep(.9, .74, far), tint: mix(vec3(.028, .034, .02), vec3(.075, .06, .036), smoothstep(.45, .82, far)) }; })());
    return new Land(map, flora, land.mesh, out.group, new Grass(hero, world, map, flora.atlas.get('low')!, ['grass0', 'grass1', 'grass2', 'grass3'].map(k => atlas[k]), full), out.stones);
  }
  private constructor(map: GroundMap, flora: Flora, land: THREE.Mesh, out: THREE.Group, grass: Grass, stones: Stones) { this.stones = stones; this.map = map; this.flora = flora; this.grass = grass; this.group.add(land, out, flora.group, grass.group); this.group.name = 'the land'; out.traverse(o => { if (o.userData.tops && !stones.some(q => q.near === o)) this.lots.push(o as THREE.Mesh); }); for (const { near } of stones) near.visible = false; }
  update(dt: number, camera: THREE.PerspectiveCamera) { if (this.last.distanceTo(camera.position) > 9) { this.flora.jump(); this.fresh = true; } this.last.copy(camera.position); camera.updateMatrixWorld(); this.flora.update(dt, camera.position); this.grass.update(camera);
    for (let n = this.fresh ? this.lots.length : Math.ceil(this.lots.length / 10); n > 0 && this.lots.length; n--) { const m = this.lots[this.next = (this.next + 1) % this.lots.length]; m.visible = !this.stones.some(q => q.far === m && q.near.visible) && this.inSight(m); } this.fresh = false;
    if (this.seenFrom.distanceToSquared(camera.position) > 1.4) { this.seenFrom.copy(camera.position); for (const { near, far } of this.stones) { const b = near.boundingSphere!, close = b.center.distanceTo(camera.position) - b.radius < (ease.phone ? 3 : 16); if (near.visible === close) continue; near.visible = close; far.visible = !close && this.inSight(far); } } }
  private readonly seenFrom = new THREE.Vector3(1e9, 0, 0); private readonly lots: THREE.Mesh[] = []; private next = 0; private fresh = true;
  /** Is any of these trees or stones not hidden by the house, from here or from a few steps off? */
  private inSight(m: THREE.Mesh) { const t = m.userData.tops as number[]; if (!this.flora.behind) return true; for (let i = 0; i < t.length; i += 3) if (!this.flora.unseen(t[i], t[i + 1], t[i + 2])) return true; return false; }
}
export { GroundMap };
