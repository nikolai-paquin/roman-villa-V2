import type { CreaturesDef } from '../../src/engine/creatures.ts';
import type { Rect } from '../../src/engine/schema.ts';
import type { AVIARY, POND } from './estate.ts';
import { perches } from './perches.ts';

/** The animals of the land. Everything here is a number or a place; how they live is in `src/engine/sheep.ts` and `src/engine/birds.ts`. Metres and solar hours. */
export const creatures = (pond: typeof POND, aviary: typeof AVIARY, pines: [number, number][], parterres: Rect[]): CreaturesDef => ({
  flock: {
    shepherd: 'shepherd', sheep: 12, goats: 2, pasture: [0, 86.4, 59, 26], fold: [35, 91, 11, 8], gate: { at: [46, 95.1], within: [44.4, 95.1], before: [47.8, 95.4], open: 6.1, shut: 18 },
    graze: ['graze-1', 'graze-2', 'graze-3'], home: 17.25, drink: [11.4, 12.3], shade: { tree: [26, 82], crown: 8, hours: [12.4, 14.9] }, dog: [48.3, 92.5],
  },
  pond: { ...pond, squeeze: 1.25, rect: [2, 88.5, 30, 23.5], geese: 5, ducks: 3, rest: [20.8, 105] },
  aviary: {
    x: aviary.x, z: aviary.z, water: { level: -.35, in: .85, out: 2.2, shelter: 2.82, floor: -.335 }, ducks: 6, songbirds: 140, doves: 46, rect: [69.5, 7.5, 32.5, 14.2],
    galleries: [{ x: [80.85, 101.85], wall: 7.5, net: aviary.nets[0] }, { x: [80.85, 101.85], wall: 21.7, net: aviary.nets[1] }], ring: { r: [4.15, 5.07], y: [.471, 2.421], rows: 7, bays: 11 }, boughs: perches,
  },
  peafowl: { hens: 2, walks: [110.3, 35.2, 29.8, 41.6], beds: parterres, roost: [{ x: 140.7, y: .9, z: 52.2 }, { x: 140.7, y: .9, z: 45.4 }, { x: 140.7, y: .9, z: 59.4 }], parapet: .9 },
  doves: { n: 18, towers: { x: 140.7, z: [34.8, 41.8, 48.8, 62.4, 69.8, 77.2], half: .8, ledges: [1.848, 2.288, 2.728], eaves: 3.4 }, ridge: { x: 106.25, y: 7.21, z: [47, 66] }, floor: [110.4, 35.2, 29.4, 41.6], wheel: { x: 124, z: 56, r: 16, y: 13 } },
  starlings: { n: 700, over: [152, 44, 44, 52], hours: [16.95, 17.62], roost: pines },
  far: { n: 5, over: [20, -10, 170, 120], y: 26 },
  bees: { hives: { x: [92, 96], y: [.5, 1], z: 99.2 }, n: 100, roses: [[116, 43], [132.5, 43], [116, 69], [132.5, 69]] },
});
