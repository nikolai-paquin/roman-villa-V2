/**
 * The vintage: what is picked, trodden, pressed and poured in a day, by weight, and who does it. Early October, 39 BC.
 * Twenty kilos of grapes give eleven of juice under the feet and nine of pulp; the press takes two fifths of the pulp as juice and leaves the skins.
 */
import type { Beast, Block, CartDef, Spot, Step, Store, Task } from '../../src/engine/schema.ts';

/** The granary stands turned against the rest of the farm. */
export const GRANARY = { origin: [38, 14.2] as [number, number], rotY: 9 * Math.PI / 180 };
/** A place inside it, from its own metres to the world's. */
export const inGranary = (x: number, z: number): [number, number] => { const { origin: [a, b], rotY } = GRANARY, c = Math.cos(rotY), s = Math.sin(rotY); return [a + x * c + z * s, b - x * s + z * c]; };

const HX = 64, HZ = 33.5, E = 0, S = Math.PI / 2, W = Math.PI, N = -Math.PI / 2;
/** Kilos in one basket, and in one jar on the shoulder. */
export const BASKET = 20, JAR = 26;
/** How long the movements take and when the weight passes over, in seconds. They must agree with the movement files. */
export const TIMES = { heave: 2.8, stow: 2.8, tip: 4, tipAt: [1.62, 2.55], load: 5, loadAt: 3.1, fill: 4.9667, fillAt: [1.55, 2.45], pour: 6.1667, pourAt: [2, 4] } as { heave: number; stow: number; tip: number; tipAt: [number, number]; load: number; loadAt: number; fill: number; fillAt: [number, number]; pour: number; pourAt: [number, number] };

export const stores: Store[] = [
  { id: 'vines', start: 9000, cap: 9000 }, { id: 'rowend', start: 240, cap: 480 }, { id: 'cart', start: 0, cap: 12 * BASKET }, { id: 'empties', start: 12, cap: 12 },
  { id: 'tank', start: 130, cap: 440 }, { id: 'pulp', start: 40, cap: 260 }, { id: 'vat', start: 90, cap: 620 },
  { id: 'bed-1', start: 0, cap: 90 }, { id: 'cake-1', start: 0, cap: 90 }, { id: 'bed-2', start: 45, cap: 90 }, { id: 'cake-2', start: 0, cap: 90 },
  { id: 'jar-1', start: 260, cap: 640 }, { id: 'jar-2', start: 0, cap: 640 }, { id: 'lora', start: 60, cap: 420 },
];

/** Out of the yard by the gate, round below the pasture and the kitchen garden to the foot of the vines, and home by the same road. */
export const cart: CartDef = {
  road: [[30, 55.4], [36, 55.2], [42, 53.4], [45.4, 50], [46.6, 46.6], [50, 43.9], [55, 43.5], [59, 44.6], [60.7, 47.6], [60.8, 52], [60.6, 55.4], [57.6, 58.2], [52, 58.8], [44, 58.2], [36, 57], [30, 56.6], [26.4, 58.4], [25, 63], [25, 75], [27.4, 81.2], [34, 82.9], [58, 83.2], [62.6, 86.4], [64, 92], [64.8, 99.6], [69, 103.4], [80, 104], [98, 104], [106, 102.6], [109.4, 97], [111.4, 89], [116, 85.4], [128, 84.4], [142, 84], [152, 82], [160, 80.6], [168, 80.4], [174, 81.4], [177.6, 85.2], [176.6, 89.8], [171.4, 91.4], [165, 89.6], [159, 86.2], [152, 85], [142, 86], [128, 86.4], [117, 87.4], [113.4, 90.6], [111.4, 98], [107.4, 104.4], [98, 106], [80, 106], [68, 105.4], [62.8, 101], [62, 93], [60, 87.4], [56, 85.2], [34, 84.9], [25.6, 82.8], [23, 76], [23, 63], [24.2, 56.8], [27, 55.4]],
  stops: { press: [60.8, 52.7], vines: [171.2, 80.7] }, start: 'press', pole: 3.55, half: .86, pace: 1.05, driver: [3.9, -1.5],
};

const back = (id: string, side: number, fall = 0): Spot => ({ id, at: [-1.15 - .6 - fall, 0, side], yaw: 0, pose: 'stand', with: 'cart' });
export const spots: Spot[] = [
  { id: 'cart-side', at: [3.9, 0, -1.5], yaw: 0, pose: 'stand', with: 'cart' }, back('cart-back-l', -.42), back('cart-back-r', .42), back('cart-load', 0, .02),
  // the treading tank: over its front wall to the rail, or tipping over its side
  { id: 'tread-1', at: [HX + 11.5, 0, HZ + 2.3], yaw: N, pose: 'climb', top: .42 }, { id: 'tread-2', at: [HX + 12.38, 0, HZ + 2.3], yaw: N, pose: 'climb', top: .42 },
  ...([['tip-1', 10.53, 1.3, E], ['tip-2', 10.53, 3.02, E], ['scoop', 14.17, 2.6, W], ['stack', 7.75, 4.35, W], ['winch-1', 9.92, 1.995, W], ['winch-2', 9.92, 6.095, W], ['bed-1', 3.98, 3.42, Math.atan2(-1.12, -.78)], ['bed-2', 3.98, 7.52, Math.atan2(-1.12, -.78)], ['cake-1', 2.42, 3.42, Math.atan2(-1.12, .78)], ['cake-2', 2.42, 7.52, Math.atan2(-1.12, .78)], ['fill-1', 13.455, 6.745, S + Math.PI / 4], ['fill-2', 11.15, 7.7, E], ['pour-1', 16.2, 3.95, E], ['pour-2', 16.2, 1.9, E], ['lora', 16.2, 6, E], ['press-rest-1', 8.3, 3.75, E], ['press-rest-2', 14.1, 5.3, W], ['press-rest-3', 6.4, 8.2, N], ['press-rest-4', 8.6, 7.9, N], ['yard-wait-1', -1.6, 14.6, W], ['yard-wait-2', -5.4, 13.2, E], ['yard-wait-3', -2.2, 12.2, -2.4]] as [string, number, number, number][]).map(([id, x, z, yaw]): Spot => ({ id, at: [HX + x, 0, HZ + z], yaw, pose: 'stand' })),
];

const { heave, stow, tip, tipAt, load, loadAt, fill, fillAt, pour, pourAt } = TIMES, once = (long: number): [number, number] => [long, long];
/** The work itself, to be put on people's lists. Most pressing first. */
export const work = {
  tipGrapes: { at: ['tip-1', 'tip-2'], do: 'tip', for: once(tip), job: { give: 'tank', what: 'grapes', kg: BASKET, over: tipAt } },
  basketBack: { at: ['cart-back-l', 'cart-back-r'], do: 'stow', for: once(stow), stop: 'press', job: { put: 'basket', into: 'empties', kg: 0, over: [stow - .1, stow] } },
  basketDown: { at: 'stack', do: 'stow', for: once(stow), job: { put: 'basket', kg: 0, over: [stow - .1, stow] } },
  basketOff: { at: ['cart-back-l', 'cart-back-r'], do: 'heave', for: once(heave), stop: 'press', job: { take: 'cart', back: 'empties', what: 'grapes', kg: BASKET, over: [0, .05] } },
  tread: { at: ['tread-1', 'tread-2'], do: 'tread', for: [40, 70], job: { from: 'tank', to: [['vat', .55], ['pulp', .45]], kg: .14, least: 6 } },
  scoop: { at: 'scoop', do: 'scoop', for: [12, 12], job: { take: 'pulp', what: 'pulp', kg: BASKET, over: [0, 12], least: BASKET } },
  fillBed1: { at: 'bed-1', do: 'tip', for: once(tip), when: [['cake-1', 'under', 1]], job: { give: 'bed-1', what: 'pulp', kg: BASKET, over: tipAt } },
  fillBed2: { at: 'bed-2', do: 'tip', for: once(tip), when: [['cake-2', 'under', 1]], job: { give: 'bed-2', what: 'pulp', kg: BASKET, over: tipAt } },
  press1: { at: 'winch-1', do: 'winch', for: [36, 60], job: { from: 'bed-1', to: [['vat', .4], ['cake-1', .6]], kg: .55, least: 38 } },
  press2: { at: 'winch-2', do: 'winch', for: [36, 60], job: { from: 'bed-2', to: [['vat', .4], ['cake-2', .6]], kg: .55, least: 38 } },
  finish1: { at: 'winch-1', do: 'winch', for: [20, 30], when: [['cake-1', 'over', 4]], job: { from: 'bed-1', to: [['vat', .4], ['cake-1', .6]], kg: .55, least: .5 } },
  finish2: { at: 'winch-2', do: 'winch', for: [20, 30], when: [['cake-2', 'over', 4]], job: { from: 'bed-2', to: [['vat', .4], ['cake-2', .6]], kg: .55, least: .5 } },
  clear1: { at: 'cake-1', do: 'scoop', for: [12, 12], when: [['bed-1', 'under', .6]], job: { take: 'cake-1', what: 'skins', kg: 27, over: [0, 12], least: 2 } },
  clear2: { at: 'cake-2', do: 'scoop', for: [12, 12], when: [['bed-2', 'under', .6]], job: { take: 'cake-2', what: 'skins', kg: 27, over: [0, 12], least: 2 } },
  skins: { at: 'lora', do: 'tip', for: once(tip), job: { give: 'lora', what: 'skins', kg: 27, over: tipAt } },
  fill: { at: ['fill-1', 'fill-2'], do: 'fill', for: once(fill), job: { take: 'vat', what: 'must', kg: JAR, over: fillAt, least: JAR + 14 } },
  pour1: { at: 'pour-1', do: 'pour', for: once(pour), job: { give: 'jar-1', what: 'must', kg: JAR, over: pourAt } },
  pour2: { at: 'pour-2', do: 'pour', for: once(pour), job: { give: 'jar-2', what: 'must', kg: JAR, over: pourAt } },
  jarDown: { at: ['fill-1', 'fill-2'], do: 'idle', for: [1, 1], job: { put: 'amphora', kg: 0, over: [.8, 1] } },
  loadCart: { at: 'cart-load', do: 'load', for: [load * 12, load * 12], stop: 'vines', job: { from: 'rowend', to: [['cart', 1], ['empties', -1 / BASKET]], kg: BASKET, over: [loadAt, loadAt + .05], every: load, least: BASKET } },
  toPress: { at: 'cart-side', do: 'idle', for: [2, 2], drive: 'press', stop: 'vines', when: [['cart', 'over', 10 * BASKET]] },
  toPressLate: { at: 'cart-side', do: 'idle', for: [2, 2], drive: 'press', stop: 'vines', hours: [15.6, 24] },
  toVines: { at: 'cart-side', do: 'idle', for: [2, 2], drive: 'vines', stop: 'press', hours: [6, 14.6], when: [['cart', 'under', 1], ['empties', 'over', 11.5]] },
  onToPress: { at: 'cart-side', do: 'idle', for: [2, 2], drive: 'press' }, onToVines: { at: 'cart-side', do: 'idle', for: [2, 2], drive: 'vines' }, // taking the cart on when it stands halfway, after the clock was moved or a visit opened again
  wait: { at: ['press-rest-1', 'press-rest-3', 'press-rest-4', 'yard-wait-1', 'yard-wait-2', 'yard-wait-3'], do: 'idle', for: [20, 30], else: true, hold: true },
  cut: (at: string[]) => ({ at, do: 'pick', for: [90, 140], job: { from: 'vines', to: [['rowend', 1]], kg: .13 } }),
} satisfies Record<string, Step | ((...a: never[]) => Step)>;
/** A stretch of the day worked from a list: always the first thing on it that can be done. */
export const list = (from: number, to: number, what: string, ...steps: Step[]): Block => ({ from, to, what, steps, first: true });

/** Two oxen for the cart and an old one who stays at home, and the mule. */
export const beasts: Beast[] = [
  { id: 'celer', kind: 'ox', home: [31.42, 60.62], yaw: N, yoke: -1, scale: .88 }, { id: 'tardus', kind: 'ox', home: [33.2, 60.55], yaw: N, yoke: 1, scale: .9, tint: .86 },
  { id: 'old-ox', kind: 'ox', home: [31.45, 67.85], yaw: S, scale: .87, tint: .74 }, { id: 'mule', kind: 'mule', home: [39.45, 76.0], yaw: S, scale: .86 },
];
export const hens = { n: 9, home: [52, 69.95] as [number, number], rect: [44.5, 60.4, 11, 8.9] as [number, number, number, number] };

/** What the visitor may lend a hand with. */
export const tasks: Task[] = [
  { id: 'help-basket', label: 'Take a basket of grapes', at: [-.95, 1.15, 0], with: 'cart', stop: 'press', does: { take: 'cart', back: 'empties', what: 'grapes', kg: BASKET }, long: 0 },
  { id: 'help-tip', label: 'Tip the grapes in', at: [HX + 11.1, .85, HZ + 2.1], does: { give: 'tank', what: 'grapes', kg: BASKET }, long: 0 },
  { id: 'help-tip-front', label: 'Tip the grapes in', at: [HX + 12.35, .85, HZ + 3.25], does: { give: 'tank', what: 'grapes', kg: BASKET }, long: 0 },
  { id: 'help-back', label: 'Put the empty basket back', at: [-.95, 1.05, 0], with: 'cart', stop: 'press', does: { put: 'basket', into: 'empties', kg: 0 }, long: 0 },
  ...([[11.05, 2.2], [12.35, 3.3]] as const).map(([x, z], i): Task => ({ id: `help-tread-${i + 1}`, label: 'Climb in and tread the grapes', at: [HX + x, .85, HZ + z], does: { from: 'tank', to: [['vat', .55], ['pulp', .45]], kg: .14 }, long: 0, wade: [HX + 13.15, .34, HZ + 1.5] })),
  { id: 'help-winch-1', label: 'Pull the press down', at: [HX + 9.35, .95, HZ + 2.3], does: { from: 'bed-1', to: [['vat', .4], ['cake-1', .6]], kg: .55 }, long: 1.5 },
  { id: 'help-winch-2', label: 'Pull the press down', at: [HX + 9.35, .95, HZ + 6.4], does: { from: 'bed-2', to: [['vat', .4], ['cake-2', .6]], kg: .55 }, long: 1.5 },
  { id: 'help-hens', label: 'Throw the hens some grain', at: [52, .9, 69.6], does: { kg: 0 }, long: 0, hens: true },
];
