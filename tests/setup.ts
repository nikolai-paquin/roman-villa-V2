import { existsSync, readFileSync } from 'node:fs';
import RAPIER from '@dimforge/rapier3d-compat';
import { world } from '../worlds/roman-villa/estate.ts'; import { buildComplex } from '../src/engine/build.ts'; import { Sim } from '../src/engine/sim.ts';
export { world };
export async function makeSim() {
  const w = console.warn; console.warn = () => {}; await RAPIER.init(); console.warn = w;
  const baked = (f: string) => { const u = new URL('../public/baked/' + f, import.meta.url); return existsSync(u) ? JSON.parse(readFileSync(u, 'utf8')) : null; };
  return new Sim(RAPIER, world, world.complexes.map(buildComplex), baked('nav.json'), baked('harvest.json'));
}
export const random = (seed: number) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
