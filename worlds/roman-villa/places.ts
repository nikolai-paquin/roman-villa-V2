import type { Place } from '../../src/engine/schema.ts';

/** The house's own front left corner, in metres. */
export const HX = 64, HZ = 33.5;
/** The places with a name on the map. They stand in a file of their own because the menu needs them long before the estate is there (src/front.ts). The first is where a visit begins. */
export const places: Place[] = [
  { name: 'Road', at: [3, 0, 57.4], yaw: -.03 }, { name: 'Farmyard', at: [38, 0, 56], yaw: 0 }, { name: 'Workers\' rooms', at: [41.5, 0, 40.2], yaw: -.05 }, { name: 'Stable', at: [37.4, 0, 72.2], yaw: 1.05 }, { name: 'Atrium', at: [HX + 6.4, 0, HZ + 22.55], yaw: 0 }, { name: 'Inner garden', at: [HX + 30.3, 0, HZ + 22.55], yaw: 0 },
  { name: 'Dining room', at: [HX + 32, 0, HZ + 35.1], yaw: 0 }, { name: 'Kitchen', at: [HX + 28.5, 0, HZ + 9.5], yaw: -Math.PI / 2 }, { name: 'Press room', at: [HX + 13.6, 0, HZ + 4.4], yaw: Math.PI },
  { name: 'Library', at: [HX + 13.6, 0, HZ + 36.6], yaw: 2.4 }, { name: 'Terrace garden', at: [112.5, 0, 56], yaw: 0 }, { name: 'Vineyard', at: [168.8, 0, 56], yaw: Math.PI }, { name: 'Aviary garden', at: [99, 0, 15.4], yaw: Math.PI },
  { name: 'Kitchen garden', at: [102, 0, 88.7], yaw: Math.PI }, { name: 'Granary', at: [39.6, 0, 27], yaw: -1.8 }, { name: 'Olive grove', at: [146, 0, 16], yaw: .1 }, { name: 'Orchard', at: [120, 0, 97], yaw: .4 }, { name: 'Pasture and pond', at: [27, 0, 102], yaw: 2.9 },
];
