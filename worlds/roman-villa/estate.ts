import { beasts, cart, GRANARY, hens, inGranary, stores, tasks } from './harvest.ts';
import { creatures } from './creatures.ts';
import { evenings, stands, watchdog } from './evening.ts';
import { notes } from './notes.ts';
import { sounds } from './sounds.ts';
import { household } from './household.ts';
import { riches } from './riches.ts';
import type { Complex, Door, Movable, Opening, Paint, PersonDef, Place, Prop, Rect, Room, Task, Tree, World } from '../../src/engine/schema.ts';

/*
 * The estate, in metres. +x runs from the road, through the house, to the vineyard. +z is to the right as you walk in.
 * House rooms are written from the house's own front left corner and moved into place by H().
 * Sizes follow the plan page: Villa of the Mysteries, Settefinestre and Boscoreale where noted there.
 */
const HX = 64, HZ = 33.5;
const H = (x: number, z: number, w: number, d: number): Rect => [HX + x, HZ + z, w, d];
const TOP = Infinity;

// Plain colours stand in for finished surfaces. Reception rooms carry the red, ochre and sea green of the plan.
const limewash: Paint = [{ to: 0.9, color: '#a8583f' }, { to: TOP, color: '#e8dfcb' }];
const farmwall: Paint = [{ to: 0.6, color: '#b9a585' }, { to: TOP, color: '#ddd0b4' }];
const rubble: Paint = [{ to: TOP, color: '#c9b893' }];
const plain: Paint = [{ to: 1.1, color: '#9c4a37' }, { to: 1.18, color: '#3a2a24' }, { to: TOP, color: '#e9e0cd' }];
const rough: Paint = [{ to: TOP, color: '#d8ccb3' }];
const hedge: Paint = [{ to: TOP, color: '#4b6b35' }];
const box: Paint = [{ to: TOP, color: '#5d7f3f' }];
const rich = (dado: string, field: string, frieze = '#efe5cf'): Paint => [{ to: 0.85, color: dado }, { to: 0.95, color: '#2c1d19' }, { to: 2.9, color: field }, { to: 3.02, color: '#2c1d19' }, { to: TOP, color: frieze }];
const red = rich('#3b2a26', '#a63a28'), ochre = rich('#7a2c22', '#d9a441'), sea = rich('#7a2c22', '#7fa79a'), blue = rich('#3b2a26', '#4f7f9a');
const mosaic = '#e6dfd0', cocciopesto = '#b9775a', paving = '#cfc3a8', dirt = '#c2a676', grass = '#8a9c50', path = '#dccca2', soil = '#8a6844';

const room = (id: string, name: string, rect: Rect, ceil: number | null, paint: Paint, floorColor: string, more: Partial<Room> = {}): Room => ({ id, name, rect, ceil, paint, floorColor, ...more });

const houseRooms: Room[] = [
  room('entry', 'Entry', H(.5, 20.05, 4.5, 5), 4.3, red, mosaic),
  room('waiting', 'Waiting room', H(.5, 13.9, 4.5, 5.7), 3.6, plain, cocciopesto),
  room('doorkeeper', "Doorkeeper's room", H(.5, 25.5, 4.5, 3.5), 3.2, rough, cocciopesto),
  room('wardrobe', 'Clothes store', H(.5, 29.45, 4.5, 3.7), 3.2, rough, cocciopesto),
  room('household', 'Household sleeping room', H(.5, 35.5, 4.5, 9), 3.2, rough, cocciopesto),
  room('atrium', 'Atrium', H(5.45, 17.4, 16.4, 10.3), 7.7, ochre, mosaic),
  room('tablinum', 'Tablinum', H(22.3, 18.5, 6.5, 7.5), 5, red, mosaic),
  room('peristyle', 'Inner garden', H(29.25, 13, 12, 19), 4.2, sea, paving),
  room('loggia', 'Terrace walk', H(41.7, .5, 4.4, 44), 4.4, sea, paving),
  room('press', 'Press room', H(.5, .5, 14.3, 8.8), 5, rough, cocciopesto),
  room('wineyard', 'Wine yard', H(15.25, .5, 9.5, 11), null, rough, dirt),
  room('kitchen', 'Kitchen', H(25.2, .5, 7.3, 11), 4.5, rough, cocciopesto),
  room('baths', 'Baths', H(32.95, .5, 8.3, 6.6), 4.2, blue, mosaic),
  room('furnace', 'Furnace', H(32.95, 7.55, 1.6, 5), 2.6, rough, dirt),
  room('changing', 'Changing room', H(35, 7.55, 6.25, 5), 3.4, blue, mosaic),
  room('jars', 'Jar store', H(.5, 9.75, 14.3, 1.75), 2.6, rough, dirt),
  room('northway', 'Service corridor', H(.5, 11.95, 28.3, 1.5), 2.8, plain, cocciopesto, { also: [H(27.35, 13.45, 1.45, 4.6), H(16.85, 13.45, 1.5, 3.95)] }),
  room('steward', "Steward's room", H(5.45, 13.9, 5, 3.05), 3.2, plain, cocciopesto),
  room('stores', 'Stores', H(10.9, 13.9, 5.5, 3.05), 3.2, rough, cocciopesto),
  room('weaving', 'Weaving room', H(18.8, 13.9, 8.1, 3.05), 3.2, plain, cocciopesto),
  room('southway', 'Service corridor', H(.5, 33.6, 29.8, 1.45), 2.8, plain, cocciopesto, { also: [H(21.85, 26.45, 7.4, 1.25), H(23.1, 27.7, 1.5, 5.9)] }),
  room('lady', "Lady's bedroom", H(5.45, 28.15, 5, 5), 4, ochre, mosaic),
  room('children', "Children's room", H(10.9, 28.15, 5.5, 4.7), 4, ochre, mosaic),
  room('owner', "Owner's bedroom", H(16.85, 28.15, 5.8, 3.3), 4, red, mosaic),
  room('linen', 'Linen room', H(25.05, 28.15, 3.75, 5), 3.2, rough, cocciopesto),
  room('library', 'Library', H(5.45, 35.5, 10, 9), 4.2, red, mosaic),
  room('lightcourt', 'Light court', H(15.9, 35.5, 11, 9), null, sea, grass),
  room('serving', 'Serving room', H(27.35, 38.5, 4.45, 6), 3.2, plain, cocciopesto, { also: [H(27.35, 35.05, 1.45, 3.45)] }),
  room('dining', 'Dining room', H(30.75, 32.45, 10.5, 5.3), 4.6, ochre, mosaic),
  room('hall', 'Painted hall', H(32.25, 38.5, 9, 6), 4.6, red, mosaic),
];

const cells = Array.from({ length: 6 }, (_, k) => room(`cell${k + 1}`, k < 5 ? `Workers' room ${k + 1}` : "Guards' room", [35 + k * 4.15, 34, 3.7, 3.95], 2.9, rough, dirt));
const farmRooms: Room[] = [
  room('yard', 'Farmyard', [34.5, 40.5, 29.5, 30], null, farmwall, dirt),
  room('overseer', "Overseer's room", [30.5, 34, 4.05, 6], 2.9, plain, cocciopesto),
  room('porch', 'Farmyard porch', [35, 38.4, 28.5, 2.1], 2.8, farmwall, dirt),
  ...cells,
  room('farmkitchen', 'Farm kitchen', [59.9, 34, 3.6, 3.95], 2.9, rough, dirt),
  room('hay', 'Fodder store', [30.5, 40.5, 3.55, 5], 2.9, rough, dirt),
  room('lodge', "Watchmen's lodge", [30.5, 46, 3.55, 7.5], 2.9, rough, dirt),
  room('gate', 'Gate', [30, 54, 4.5, 4], 3.5, farmwall, path),
  room('oxen', 'Ox stalls', [30.5, 58.5, 3.55, 11.5], 2.9, rough, dirt),
  room('stable', 'Stable', [30.5, 71, 15, 7], 3, rough, dirt),
  room('tools', 'Tool store', [45.95, 71, 7.5, 7], 3, rough, dirt),
  room('carts', 'Cart shed', [53.9, 71, 9.6, 7], 3, rough, dirt),
];
const gardenRooms: Room[] = [
  room('aviary', 'Aviary garden', [66.5, 7.5, 38.5, 26], null, limewash, grass),
  room('kitchengarden', 'Kitchen garden', [66.5, 78.5, 38.5, 21.5], null, limewash, path),
  room('terrace', 'Terrace garden', [110.1, 34, 30.1, 44], null, limewash, grass),
];

const cut = (rect: Rect, head: number, sill = 0): Opening => ({ rect, head, sill });
const doors: Door[] = [];
/**
 * Cuts an opening and hangs a door in it. `side` is the way the leaf swings (+1 towards +x or +z).
 * `hinge` 0 or 1 is the low or high end. Two leaves ignore it.
 */
/** Doors of farm and service rooms and in garden walls are of boards, not panels. Which way is out: towards higher x or z (1) or lower (-1). */
const boards = (id: string): 1 | -1 | 0 => /^(gate|service|press|kgwest|aviarywest|tools)$/.test(id) ? -1 : /^(kgeast|aviaryeast|overseer|lodge|cell\d)$/.test(id) ? 1 : 0;
function door(id: string, name: string, rect: Rect, head: number, side: 1 | -1, o: { two?: boolean; hinge?: 0 | 1; open?: boolean; leaf?: number; bar?: Door['bar'] } = {}): Opening {
  const [x, z, w, d] = rect, alongZ = w < d, lo = alongZ ? z : x, len = alongZ ? d : w;
  const face = (alongZ ? x : z) + (side > 0 ? (alongZ ? w : d) + 0.04 : -0.04); // hung on the face of the wall, so it can fold flat
  const leaf = (end: 0 | 1, width: number) => {
    const at = lo + (end ? len - .035 : .035);
    const dir = alongZ ? (end ? -Math.PI / 2 : Math.PI / 2) : (end ? Math.PI : 0);
    const swing = (alongZ ? -1 : 1) * (end ? -1 : 1) * side;
    const out = boards(id), faces = Math.round(alongZ ? -Math.sin(dir) : Math.cos(dir));
    return { hinge: (alongZ ? [face, at] : [at, face]) as [number, number], dir, width, swing, ...(out ? { make: faces === out ? 'plank' as const : 'plankb' as const } : {}) };
  };
  doors.push({ id, name, height: head - 0.02, open: o.open ?? false, ...(o.bar ? { bar: o.bar } : {}), leaves: o.two ? [leaf(0, len / 2 - .045), leaf(1, len / 2 - .045)] : [leaf(o.hinge ?? 0, len - .06)] });
  return cut(rect, head);
}

const openings: Opening[] = [
  // House: the main axis
  door('front', 'Front door', H(0, 21.3, .5, 2.5), 3.6, 1, { two: true, open: true, bar: { by: 'doorkeeper', at: [HX + 2.9, HZ + 22.55, Math.PI], out: [-1, 0], hours: [20.8, 6.05] } }),
  cut(H(5, 20.8, .45, 3.5), 4), cut(H(21.85, 19.8, .45, 5.5), 4.7), cut(H(28.8, 20.65, .45, 3.8), 4), cut(H(41.25, 20.65, .45, 3.8), 4),
  // Entry and atrium
  door('waiting', 'Waiting room door', H(2.2, 19.6, 1, .45), 2.1, -1),
  door('doorkeeper', "Doorkeeper's door", H(2.2, 25.05, 1, .45), 2.1, 1),
  door('lady', 'Bedroom door', H(7.975, 27.7, 1.1, .45), 2.5, 1), door('children', "Children's room door", H(14.125, 27.7, 1.1, .45), 2.5, 1), door('owner', 'Bedroom door', H(18.225, 27.7, 1.1, .45), 2.5, 1),
  door('steward', "Steward's door", H(7.975, 16.95, 1.1, .45), 2.2, -1), door('stores', 'Store door', H(14.125, 16.95, 1.1, .45), 2.2, -1),
  // Service side
  door('press', 'Press room doors', H(0, 7.2, .5, 1.9), 2.8, 1, { two: true, open: true }),
  door('service', 'Service door', H(0, 12.1, .5, 1.2), 2.2, 1),
  cut(H(14.8, 4.6, .45, 1.6), 2.7), door('jars', 'Jar store door', H(3, 9.3, 1, .45), 2.1, -1), cut(H(10, 11.5, 1, .45), 2.1),
  door('wineyard', 'Wine yard door', H(19.4, 11.5, 1.2, .45), 2.2, -1), cut(H(27.9, 11.5, 1.2, .45), 2.2), cut(H(32.5, 9.4, .45, .95), 2),
  door('changing', 'Changing room door', H(37.2, 12.55, 1.1, .45), 2.2, -1), door('baths', 'Bath door', H(35.8, 7.1, 1.1, .45), 2.1, -1),
  door('weaving', 'Weaving room door', H(22, 13.45, 1.1, .45), 2.1, 1, { open: true }), door('link', 'Service door', H(28.8, 15.2, .45, 1.1), 2.2, -1),
  // South side
  door('wardrobe', 'Clothes store door', H(2.2, 33.15, 1, .45), 2.1, -1), door('household', 'Sleeping room door', H(2.2, 35.05, 1, .45), 2.1, 1),
  door('library', 'Library door', H(9.5, 35.05, 1.2, .45), 2.5, 1), cut(H(20.5, 35.05, 1.6, .45), 2.5), cut(H(15.45, 38.5, .45, 3), 3.2, .9),
  door('linen', 'Linen room door', H(24.6, 30, .45, 1), 2.1, 1), door('serving', 'Serving door', H(30.3, 33.7, .45, 1.2), 2.1, -1),
  cut(H(33.75, 32, 4.5, .45), 3.6), cut(H(41.25, 33.8, .45, 2.6), 3.4), door('hall', 'Painted hall doors', H(41.25, 40.2, .45, 2.6), 3.4, -1, { two: true, open: true }),
  door('hallserving', 'Serving door', H(31.8, 41, .45, 1), 2.1, -1),
  door('north', 'Garden door', H(43.2, 0, 1.3, .5), 2.4, 1), door('south', 'Garden door', H(43.2, 44.5, 1.3, .5), 2.4, -1),
  // House windows: small, high and shuttered, no glass
  cut(H(27, 0, .9, .5), 3.3, 2.2), cut(H(30, 0, .9, .5), 3.3, 2.2), cut(H(4, 0, 1, .5), 4, 2.8), cut(H(9, 0, 1, .5), 4, 2.8), cut(H(36, 0, 1.8, .5), 3.6, 2.1),
  cut(H(0, 16.4, .5, .7), 3, 2.2), cut(H(0, 35.9, .5, .7), 2.9, 2.1), cut(H(8, 44.5, 1.2, .5), 3.3, 1.5), cut(H(12.4, 44.5, 1.2, .5), 3.3, 1.5), cut(H(29.2, 44.5, .9, .5), 2.9, 1.9), cut(H(36, 44.5, 1.5, .5), 3.4, 1.2),
  // Farm buildings
  door('gate', 'Farm gate', [30, 54, .4, 4], 3.4, 1, { two: true, open: true }),
  door('overseer', "Overseer's door", [34.55, 38.8, .45, 1], 2.1, -1, { open: true }),
  ...Array.from({ length: 6 }, (_, k) => door(`cell${k + 1}`, "Workers' room door", [36.3 + k * 4.15, 37.95, 1, .45], 2.05, -1, { open: true })),
  cut([61, 37.95, 1.2, .45], 2.2), cut([34.05, 42.4, .45, 1.3], 2.2), door('lodge', 'Lodge door', [32.95, 53.5, 1, .5], 2.1, -1, { open: true }), cut([34.05, 63, .45, 2.4], 2.6),
  cut([36, 70.5, 3, .5], 2.7), door('tools', 'Tool store doors', [48.6, 70.5, 1.8, .5], 2.4, 1, { two: true, open: true }), cut([54.4, 70.5, 8.6, .5], 2.8),
  cut([30, 48.4, .5, .6], 2.4, 1.8), cut([30, 65, .5, .6], 2.4, 1.8), cut([40, 78, .8, .5], 2.5, 1.8),
  // Doors through the garden walls
  door('aviaryeast', 'Aviary garden door', [105, 24, .5, 1.3], 2.2, -1, { open: true }), door('aviarywest', 'Aviary garden door', [66, 20, .5, 1.3], 2.2, 1),
  door('kgeast', 'Kitchen garden door', [105, 88, .5, 1.3], 2.1, -1, { open: true }), door('kgwest', 'Kitchen garden door', [66, 88, .5, 1.3], 2.1, 1),
];

const ring = (r: Rect, t: number, top: number, paint: Paint, gap?: Rect) => {
  const [x, z, w, d] = r; const sides: Rect[] = [[x, z, w, t], [x, z + d - t, w, t], [x, z + t, t, d - 2 * t], [x + w - t, z + t, t, d - 2 * t]];
  if (!gap) return sides.map(rect => ({ rect, top, paint }));
  return sides.flatMap(rect => { // cut the gap out of whichever side it crosses
    const [a, b, c, e] = rect, [g, h, i, j] = gap;
    if (g >= a + c || g + i <= a || h >= b + e || h + j <= b) return [rect];
    return (c > e ? [[a, b, g - a, e], [g + i, b, a + c - g - i, e]] : [[a, b, c, h - b], [a, h + j, c, b + e - h - j]]) as Rect[];
  }).filter(q => q[2] > .01 && q[3] > .01).map(rect => ({ rect, top, paint }));
};
export const parterres: Rect[] = [[111.8, 36, 9, 14.6], [128, 36, 9.6, 14.6], [111.8, 61.4, 9, 14.6], [128, 61.4, 9.6, 14.6]];
export const beds: Rect[] = Array.from({ length: 9 }, (_, i) => [69 + i * 3.9, 80.8, 2.4, 5.6] as Rect).concat(Array.from({ length: 9 }, (_, i) => [69 + i * 3.9, 90.8, 2.4, 6.6] as Rect));

/** Varro's own aviary as he describes it (On Farming 3.5): a walled court 72 by 48 feet with a netted colonnade along each long side and two narrow fish basins, and at its head a round, domed dining pavilion with a ring of netted birds between two rings of columns, a ledge for the guests, a pond with ducks and a wheel for a table. */
export const AVIARY = { court: [80.7, 7.5, 21.3, 14.2] as Rect, nets: [10, 19.2], basins: [[82.4, 10.75, 17.6, 1.3], [82.4, 17.15, 17.6, 1.3]] as Rect[], x: 75, z: 14.6, outer: 5.3, inner: 4, ledge: 3.85, pond: 2.6, columns: 12, table: .68 };
const STEPS = 20, RISE = .16, RUN = .32;
/** The threshold between the garden wall's two ends, then the steps down to the vines. */
const stairs: Room[] = [room('stairs', 'Terrace steps', [140.2, 54.4, 1, 3.2], null, limewash, paving, { floor: 0 }), ...Array.from({ length: STEPS }, (_, i) => room('stairs', 'Terrace steps', [141.2 + i * RUN, 54.4, RUN, 3.2], null, limewash, paving, { floor: -(i + 1) * RISE }))];

const villa: Complex = {
  id: 'villa', origin: [0, 0], rotY: 0,
  masses: [
    { rect: [30, 33.5, 34, 7], top: 3.6, paint: farmwall }, { rect: [30, 40.5, 4.5, 30], top: 3.6, paint: farmwall }, { rect: [30, 70.5, 34, 8], top: 3.6, paint: farmwall },
    { rect: [30, 53.5, 4.5, 5], top: 4.6, paint: farmwall },
    { rect: H(0, 0, 46.1, 45), top: 5.4, paint: limewash }, { rect: H(5, 16.95, 17.3, 11.2), top: 8.2, paint: limewash },
  ],
  rooms: [...houseRooms, ...farmRooms, ...gardenRooms, ...stairs],
  openings,
  sky: [H(11.4, 20.8, 4.5, 3.5), H(31.75, 16.5, 7, 12)],
  walls: [
    ...ring([66, 7, 39.5, 27], .5, 3.2, limewash).filter(w => w.rect[1] < 33), ...ring([66, 78, 39.5, 22.5], .5, 2.4, limewash).filter(w => w.rect[1] !== 78),
    { rect: [110.1, 33.5, 31.1, .5], top: 1, paint: limewash }, { rect: [110.1, 78, 31.1, .5], top: 1, paint: limewash },
    { rect: [140.2, 34, 1, 20.4], top: .9, paint: limewash }, { rect: [140.2, 57.6, 1, 20.4], top: .9, paint: limewash },
    ...[34, 41, 48, 61.6, 69, 76.4].map(z => ({ rect: [139.9, z, 1.6, 1.6] as Rect, top: 3.4, paint: limewash })),
    { rect: [141.2, 53.9, 6.4, .5], top: .3, paint: limewash }, { rect: [141.2, 57.6, 6.4, .5], top: .3, paint: limewash },
    ...parterres.flatMap(r => ring(r, .6, .75, box, [r[0] + r[2] / 2 - .8, r[1] < 50 ? r[1] + r[3] - 1 : r[1] - .5, 1.6, 1.5])),
    ...ring([122.1, 53.8, 4.4, 4.4], .35, .5, rubble),
    ...beds.map(rect => ({ rect, top: .32, paint: [{ to: TOP, color: '#7d5b38' }] })),
    { rect: [AVIARY.court[0], 21.7, AVIARY.court[2], .4], top: 3.2, paint: limewash }, ...AVIARY.basins.flatMap(([x, z, w, d]) => ring([x - .25, z - .25, w + .5, d + .5], .25, .4, rubble)),
    ...ring([68, 28.4, 34, 1.4], .7, 1.4, hedge),
    ...ring([31.25 + HX, 16 + HZ, 8, 13], .5, .55, box, [HX + 34.4, HZ + 15, 1.7, 15]).filter(w => w.rect[3] > w.rect[2]),
  ],
  patches: [
    { rect: H(10.9, 20.65, 5.5, 3.8), color: '#c9c0ad', floor: -.35, water: true },
    { rect: H(31.75, 16.5, 7, 12), color: grass }, { rect: H(33.65, 19.4, 3.2, 6.2), color: '#c9c0ad', floor: -.45, water: true }, { rect: H(38, 1, 2.8, 5.6), color: '#c9c0ad', floor: -1, water: true },
    { rect: [110.1, 54.4, 30.1, 3.2], color: path }, { rect: [122.7, 34, 3.2, 44], color: path }, { rect: [119, 51, 10.6, 10], color: path }, { rect: [110.1, 34, 1.4, 44], color: path },
    ...parterres.map(r => ({ rect: [r[0] + 2.6, r[1] + 3, r[2] - 5.2, r[3] - 6] as Rect, color: '#a8566b' })),
    { rect: [122.45, 54.15, 3.7, 3.7], color: '#c9c0ad', floor: -.4, water: true, level: .14 },
    { rect: [80.7, 10.15, 24.3, 8.9], color: path }, { rect: [102, 19.05, 3, 5], color: path }, { rect: [66.5, 24, 38.5, 1.4], color: path },
    { rect: [AVIARY.x - 1.75, AVIARY.z - 1.75, 3.5, 3.5], color: '#c9c0ad', floor: -.8, water: true, level: -.35, spread: .87 }, ...AVIARY.basins.map(rect => ({ rect, color: '#c9c0ad', floor: -.45, water: true, level: .2 })),
  ],
  roofs: [
    { include: [H(0, 0, 46.1, 45)], holes: [H(15.25, .5, 9.5, 11), H(32, 16.5, 6.5, 12), H(15.9, 35.5, 11, 9)], against: [H(5, 17, 17.5, 11)], eave: 5.45, slope: .38, maxRise: 2.3, overhang: .5 },
    { include: [H(5, 17, 17.5, 11)], holes: [H(11.4, 20.8, 4.5, 3.5)], against: [], eave: 8.25, slope: .3, maxRise: 1.6, overhang: .5 },
    { include: [[30, 33.5, 34, 7], [30, 40.5, 4.5, 13], [30, 58.5, 4.5, 12], [30, 70.5, 34, 8]], holes: [], against: [[29, 53.5, 6, 5], [64, 33, 2, 46]], eave: 3.65, slope: .42, maxRise: 2, overhang: .5 },
    { include: [[30, 53.5, 4.5, 5]], holes: [], against: [], eave: 4.65, slope: .42, maxRise: 2, overhang: .5 },
  ],
};

const granary: Complex = {
  id: 'granary', origin: GRANARY.origin, rotY: GRANARY.rotY, dim: { light: .062, tint: [1.62, .88, .42] },
  masses: [{ rect: [-14, -9, 28, 18], top: 4.4, paint: farmwall }],
  rooms: [room('granary', 'Granary', [-13.4, -8.4, 26.8, 16.8], 4.1, rough, dirt, { floor: .1 })],
  openings: [cut([-1.4, 8.4, 2.8, .6], 3.1, .1), ...[-10, -5.5, 5, 9.5].flatMap(x => [cut([x, 8.4, .5, .6], 3.4, 2.6), cut([x, -9, .5, .6], 3.4, 2.6)])],
  sky: [], walls: [], patches: [],
  roofs: [{ include: [[-14, -9, 28, 18]], holes: [], against: [], eave: 4.45, slope: .4, maxRise: 4, overhang: .5 }],
};

// ---------------------------------------------------------------- terrain
const smooth = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const pads: Rect[] = [[30, 33.5, 80.1, 45], [66, 7, 39.5, 26.5], [66, 78.5, 39.5, 22], [110.1, 33.5, 31.1, 45], [141.2, 53.9, 6.4, 4.2]];
const away = (x: number, z: number) => Math.min(...[...pads, [22, 2, 32, 25] as Rect, [8, 13, 14, 14] as Rect].map(([a, b, w, d]) => Math.hypot(Math.max(a - x, 0, x - a - w), Math.max(b - z, 0, z - b - d))));
const roadZ = (x: number) => 59 - 3 * smooth(-4, 26, x);
/** The pond in the pasture: its middle, how far the water reaches, and how high it stands. */
export const POND = { x: 14, z: 100, r: 6.2, level: -.16 };
function height(x: number, z: number) {
  const terrace = smooth(24, 33.5, z) * (1 - smooth(78.5, 88, z)) * smooth(122, 141, x);
  const drop = -3.2 * mix(smooth(114, 150, x), 1, terrace) - Math.max(0, x - 152) * .03;
  const roll = (Math.sin(x * .11 + 1) * Math.cos(z * .13) + .6 * Math.sin(x * .05 - z * .07)) * .32;
  const calm = smooth(1, 14, away(x, z)) * smooth(2, 9, Math.abs(z - roadZ(Math.min(x, 30))) + Math.max(0, x - 30) * .5);
  const land = drop + roll * calm, far = Math.hypot(x - POND.x, (z - POND.z) * 1.25) / POND.r, shore = smooth(.62, 1.75, far + Math.sin(Math.atan2(z - POND.z, x - POND.x) * 3) * .06);
  return mix(POND.level - .5 * (1 - smooth(0, 1, far)) + .02 * far, land, shore);
}
function terrainColor(x: number, z: number) {
  if (x < 31 && Math.abs(z - roadZ(x)) < 2.7) return '#d9c9a0';
  if (x > 26 && x < 30.5 && z > 27 && z < 58) return '#cdbb8c';
  if (z > 26.5 && z < 31.5 && x > 12 && x < 65) return '#cdbb8c';
  if (x < 26 && z > 33 && z < 51) return Math.floor(z / 1.6) % 2 ? '#8b6440' : '#a0774c';
  if (x > 147 && z > 30 && z < 81) return '#a88453';
  if (x < 62 && z > 82) return '#8b9a4d';
  if (x > 105 && x < 112) return '#bfae74';
  return (Math.sin(x * .7) + Math.cos(z * .9 + x * .2)) > .9 ? '#b7a55f' : '#aea35a';
}

// ---------------------------------------------------------------- blocks
const props: Prop[] = [];
const block = (shape: Prop['shape'], x: number, y: number, z: number, w: number, h: number, d: number, color: string, more: Partial<Prop> = {}) => props.push({ shape, at: [x, y, z], size: [w, h, d], color, solid: true, ...more });
const h = (shape: Prop['shape'], x: number, y: number, z: number, w: number, hh: number, d: number, color: string, more: Partial<Prop> = {}) => block(shape, HX + x, y, HZ + z, w, hh, d, color, more);
const wood = '#7d5636', dark = '#5b3c26', stone = '#ddd5c4', bronze = '#6d6a44', linen = '#e4d9c0', clay = '#b0623d';
const column = (x: number, z: number, height: number, r = .24, color = stone) => { block('cyl', x, 0, z, r * 2, height, r * 2, color); block('box', x, 0, z, r * 2.7, .16, r * 2.7, color); block('box', x, height - .2, z, r * 2.7, .2, r * 2.7, color, { solid: false }); };

for (let z = 16.5; z <= 28.51; z += 3) { column(HX + 31.75, HZ + z, 4.2); column(HX + 38.75, HZ + z, 4.2); }
for (const z of [16.5, 28.5]) for (const x of [34.08, 36.42]) column(HX + x, HZ + z, 4.2);
for (let i = 0; i <= 14; i++) { const z = 1 + i * 3.071; if (Math.abs(z - 22.55) > 1.2) column(HX + 45.75, HZ + z, 4.4, .25); }
for (let x = 36.5; x < 63; x += 3.3) block('box', x, 0, 40.3, .22, 2.8, .22, wood, { look: 'post' });
for (const x of [57.2, 60.1]) block('box', x, 0, 70.7, .26, 2.8, .26, wood, { look: 'post' });
for (const x of [-9, -4.5, 0, 4.5, 9]) for (const z of [-3, 3]) { const [a, b] = [38 + x * Math.cos(granary.rotY) + z * Math.sin(granary.rotY), 14.2 - x * Math.sin(granary.rotY) + z * Math.cos(granary.rotY)]; block('box', a, 0, b, .4, 4.1, .4, wood, { rotY: granary.rotY, look: 'granarypost' }); }
for (const x of [-10.5, -6.5, 6.5, 10.5]) { const z = -6.4; const [a, b] = [38 + x * Math.cos(granary.rotY) + z * Math.sin(granary.rotY), 14.2 - x * Math.sin(granary.rotY) + z * Math.cos(granary.rotY)]; block('box', a, 0, b, 3.2, 1.6, 3.2, '#d8b967', { rotY: granary.rotY, look: 'grainbin' }); }
block('box', 36.8, 0, 6.55, 9.2, 1, .95, '#c9b28a', { rotY: granary.rotY, look: 'grainsacks' }); block('box', 26.1, 0, 21.8, 1.3, .8, .7, '#c9b28a', { rotY: granary.rotY, look: 'grainsacks' });
const store = (look: string, x: number, z: number, w: number, hh: number, d: number, more: Partial<Prop> = {}) => { const [a, b] = inGranary(x, z); block('box', a, .1, b, w, hh, d, '#c9b28a', { rotY: granary.rotY, look, ...more }); };
// This year's sacks stacked either side of the way in, wheat tipped out to dry, the scales, the counting table, jars of beans and lentils
store('sackstack', 0, -.5, 2.8, 1.3, 1.75); store('sackstack', -5.4, .4, 2.8, 1.05, 1.75); store('sackstack', -9.7, .7, 2.8, 1.05, 1.75); store('sackstack', 10.1, 6, 2.8, .8, 1.75); store('sackstack', 6.6, 6, 2.6, 1.05, 1.75); store('wheatheap', 9.8, .8, 2.5, .75, 2.4, { shape: 'cyl' }); store('grainjars', -5.95, 7.72, 4.5, 1.05, .95); store('counting', 3.3, 4.6, 1.5, .78, .65, { color: wood }); store('scales', -2.6, 3, 1.5, 1, .55, { color: wood });

// Atrium and tablinum
h('box', 18.3, 0, 22.55, 1.5, .85, .75, stone); h('box', 6.1, 0, 19, .7, .75, 1.3, dark); h('box', 6.1, 0, 26.2, .7, .75, 1.3, dark);
h('box', 25.4, 0, 20.6, 2, .78, .9, dark); h('box', 28.2, 0, 24.9, .6, 1.9, 1.4, wood);
// Clay pots with oleander at the corners of the inner garden
for (const [x, z] of [[32.75, 17.65], [37.75, 17.65], [32.75, 27.35], [37.75, 27.35]]) block('cyl', HX + x, 0, HZ + z, .5, .5, .5, '#b5653c');
// Bronze lamp stands along the atrium walls
for (const [x, z] of [[7.5, 17.75], [19.8, 17.75], [7.5, 27.35], [19.8, 27.35]]) h('cyl', x, 0, z, .34, 1.5, .34, bronze);
// The rest of the house. `look` tells the modeller what a block is; `face` is the way its front points; w is its width and d its depth seen from the front.
const FACE = { s: 0, e: Math.PI / 2, n: Math.PI, w: -Math.PI / 2 };
const TONE: Record<string, string> = { shelf: wood, books: dark, cupboard: dark, chest: dark, pallet: linen, cot: linen, hearth: '#c4a98b', oven: '#c4a98b', stove: '#c4a98b', sink: stone, marblebench: stone, labrum: stone, pillar: stone, trough: stone, well: stone, mountingblock: stone, millstand: stone, hay: '#cdb067', haystack: '#d9ba62', dung: '#5e4a33', abacus: stone, amphorae: clay, dolium: clay, pot: clay, tread: '#c4a98b', vat: '#7a3040', pressbed: stone, sacks: linen, logs: dark, boiler: '#6b5a48' };
const put = (look: string, x: number, z: number, w: number, hh: number, d: number, face: keyof typeof FACE = 's', more: Partial<Prop> & { y?: number } = {}) => { const { y = 0, shape = 'box', ...rest } = more; block(shape, HX + x, y, HZ + z, w, hh, d, TONE[look] ?? wood, { look, ...(FACE[face] ? { rotY: FACE[face] } : {}), ...rest }); };
const real = (model: string, x: number, y: number, z: number, w: number, hh: number, d: number, rotY = 0, solid = false) => block('box', HX + x, y, HZ + z, w, hh, d, bronze, { model, rotY, solid });
real('lampbearer', 32.45, 0, 37.22, .5, 1.35, .5, Math.PI, true); // a bronze boy holds a lamp for the diners
block('box', 35.2, 0, 50, 1.05, .95, 1.35, '#a86a48', { model: 'kennel', rotY: Math.PI / 2 }); // the watchdog's old jar
const lampstand = (x: number, z: number) => h('cyl', x, 0, z, .34, 1.5, .34, bronze, { look: 'lampstand' });
// Lady's bedroom
real('bed', 9.75, 0, 31, 2.05, .55, 1.12, FACE.w, true); put('table', 5.76, 30.3, 1.1, .74, .55, 'e'); real('vanity', 5.72, .74, 30.3, .3, .3, .25, FACE.e); put('chest', 8.3, 32.86, 1.1, .6, .5, 'n'); put('cupboard', 6.3, 32.86, 1.2, 1.75, .5, 'n'); lampstand(10.1, 28.55); lampstand(5.85, 28.55);
// Children's room (they are away at their aunt's until the grapes are in)
put('cot', 11.4, 31.2, .8, .5, 1.6); put('cot', 15.9, 31.6, .8, .5, 1.6); put('lowtable', 13.6, 30.5, .85, .42, .6); put('chest', 13.6, 32.58, 1, .5, .45, 'n'); lampstand(11.25, 28.5);
// Owner's bedroom
real('bed', 22.02, 0, 29.8, 2.05, .55, 1.12, FACE.w, true); put('table', 17.15, 30, 1.2, .76, .55, 'e'); put('chest', 20.2, 31.2, 1.1, .55, .45, 'n'); lampstand(17.2, 28.5); lampstand(21.15, 28.45);
// Library and its court
put('books', 5.72, 40, 7.2, 2.4, .5, 'e'); put('books', 7.6, 35.77, 2.9, 2.4, .5); put('books', 13.3, 35.77, 3.9, 2.4, .5); put('desk', 11, 40, 2.2, .76, 1.1); put('pillar', 10.8, 44.12, .4, 1.15, .4, 'n'); real('bust', 10.8, 1.15, 44.12, .36, .54, .285, Math.PI / 2); put('chest', 8.6, 44.2, 1.2, .5, .5, 'n'); put('chest', 13, 44.2, 1.2, .5, .5, 'n'); lampstand(14.95, 36.6); lampstand(14.95, 43.95); lampstand(6.45, 44.05);
put('labrum', 21.4, 40, 1.5, .9, 1.5, 's', { shape: 'cyl' }); put('marblebench', 26.45, 40, 2.4, .45, .45, 'w'); for (const [x, z] of [[17, 36.6], [25.8, 36.6], [17, 43.4], [25.8, 43.4]]) put('pot', x, z, .8, .62, .8, 's', { shape: 'cyl' });
// Serving room, dining room and painted hall
put('shelf', 27.6, 40.9, 2.6, 1.9, .45, 'e'); put('worktable', 29.3, 44.1, 1.8, .85, .7, 'n'); put('stove', 31.44, 43.3, 1.9, .85, .68, 'w'); put('amphorae', 31.32, 39, .85, 1, .8, 'w');
put('abacus', 34.2, 37.44, 1.5, .85, .5, 'n'); real('krater', 34.2, .85, 37.42, .31, .49, .384, Math.PI); real('brazier', 31.45, 0, 36.15, .57, .32, .6, 0, true); for (const [x, z] of [[31.15, 37.35], [40.85, 37.35], [40.85, 32.85], [31.15, 32.85]]) lampstand(x, z);
put('table', 36.75, 44.17, 1.5, .74, .55, 'n'); put('pillar', 32.7, 38.95, .4, 1.15, .4); put('pillar', 40.8, 38.95, .4, 1.15, .4); real('bust', 32.7, 1.15, 38.95, .36, .54, .285, .4 - Math.PI / 2); real('bust', 40.8, 1.15, 38.95, .36, .54, .285, -.4 - Math.PI / 2); for (const [x, z] of [[32.65, 44.1], [40.85, 44.1], [34.6, 38.9], [38.9, 38.9]]) lampstand(x, z);
// Linen room and clothes store
put('shelf', 28.53, 30.65, 4.6, 2, .5, 'w'); put('worktable', 26.7, 28.5, 1.7, .85, .65); put('baskets', 25.5, 32.6, .8, .55, .8);
put('shelf', .78, 31.2, 3.2, 2, .5, 'e'); put('chest', 4.25, 32.86, 1.1, .6, .5, 'n'); put('chest', 4.7, 30.9, 1.1, .6, .5, 'w'); put('rail', 2.9, 29.7, 2.8, 1.9, .4);
// Terrace walk
for (const z of [6, 11, 16.5, 28.8]) put('marblebench', 41.98, z, 1.8, .45, .45, 'e'); for (const z of [3, 8.5, 13.8, 19.4, 25.7, 31.6, 38.3]) put('pot', 42.06, z, .5, .5, .5, 's', { shape: 'cyl' });
// Kitchen, furnace and jar store
put('hearth', 27.9, 1.12, 4.6, .85, 1.2); put('oven', 31.52, 1.36, 1.8, 1.7, 1.6); put('worktable', 28.7, 5.6, 2.6, .85, 1.1); put('shelf', 25.45, 5.2, 3.6, 1.9, .45, 'e'); put('sink', 32.17, 4.6, 1.6, .85, .62, 'w'); put('amphorae', 32, 11.05, .9, 1, .75, 'n'); put('sacks', 25.75, 10.8, 1, .75, 1.1, 'e'); put('chopblock', 25.85, 8.4, .7, .72, .7, 's', { shape: 'cyl' });
put('bench', 27, 8.9, 1.9, .45, .38, 'e'); put('bench', 28.8, 8.9, 1.9, .45, .38, 'w'); // where the household eats
real('mortar', 25.85, .72, 8.4, .34, .19, .34, .4); real('cauldron', 27.1, .98, 1.05, .34, .42, .34, .3); real('cookpot', 28.4, .85, 1.5, .22, .26, .22, 1.2); real('cookpot', 29.1, .98, 1.2, .22, .26, .22, 2.9); real('larder', 28.2, 2.35, 5.6, .27, .95, .79, FACE.e); real('fowl', 28.1, .85, 5.45, .36, .11, .36, .4);
put('boiler', 33.75, 12, 1.4, 1.6, 1, 'n'); put('logs', 33.75, 7.95, 1.4, 1.2, .7);
put('amphorae', 7, 11.17, 4.6, 1, .62, 'n'); put('amphorae', 1.6, 11.17, 1.9, 1, .62, 'n'); put('amphorae', 13, 11.17, 3.2, 1, .62, 'n');
// Baths and changing room
put('labrum', 34.4, 2, 1.2, .9, 1.2, 's', { shape: 'cyl' }); put('marblebench', 33.2, 5, 2, .45, .45, 'e'); real('strigils', 33.2, .45, 4.4, .13, .32, .21, FACE.e); lampstand(37.4, 6.65); lampstand(33.4, 6.65);
put('marblebench', 40.97, 10.2, 3.2, .45, .45, 'w'); put('niches', 39.35, 7.82, 3.2, 1.9, .5); put('table', 35.33, 10.6, 1.3, .8, .55, 'e'); lampstand(35.35, 12.15);
// Steward's room, stores, weaving room
put('pallet', 5.98, 15.55, .9, .52, 1.9); put('table', 9.2, 14.23, 1.5, .76, .6); put('cupboard', 7.4, 14.17, 1.1, 1.8, .5); put('chest', 10.15, 16.2, .9, .55, .5, 'w');
put('shelf', 13.65, 14.17, 5.3, 2, .5); put('sacks', 11.35, 16.35, .8, .75, 1); put('chest', 12.7, 16.65, 1, .6, .5, 'n'); put('amphorae', 16.05, 15.7, 1.6, 1, .62, 'w');
put('loom', 20.5, 16.55, 1.9, 2, .55, 'n'); put('loom', 24.7, 16.55, 1.9, 2, .55, 'n'); put('shelf', 19.05, 14.95, 1.7, 1.7, .45, 'e'); put('worktable', 25.7, 14.25, 1.8, .85, .62); put('baskets', 22.6, 16.5, .8, .55, .7);
// Waiting room, doorkeeper, household sleeping room
put('bench', 4.74, 16.8, 4.2, .45, .38, 'w'); put('bench', 2.4, 14.12, 3.2, .45, .38);
put('pallet', 1.02, 27.7, .9, .52, 1.9); put('shelf', 4.76, 27.6, 1.5, 1.6, .4, 'w'); put('chest', 3.5, 28.74, .9, .5, .45, 'n');
for (const z of [37, 38.9, 40.8, 42.7]) put('pallet', 1.47, z, .85, .52, 1.9, 'w'); for (const z of [37.6, 39.6, 41.6]) put('chest', 4.72, z, .9, .5, .45, 'w'); put('shelf', 3.4, 44.25, 2.4, 1.7, .42, 'n');
// Press room: two lever presses, the treading floor, a vat, and buried jars in the yard next door
for (const z of [2.3, 6.4]) { put('pressbeam', 5.3, z, 8.2, .45, .45, 's', { y: 1.35 }); put('presspost', 1.2, z, .45, 2.9, .9); put('windlass', 9.2, z, .4, 1.35, 1.5); put('pressbed', 3.2, z, 1.9, .9, 1.9, 's', { shape: 'cyl' }); }
put('tread', 12.35, 2.1, 2.8, .8, 2.6); put('vat', 12.5, 7.7, 1.9, .75, 1.9, 's', { shape: 'cyl' }); put('baskets', 7, 4.35, .8, .9, .8);
for (let x = 17; x < 24.2; x += 2.05) for (const z of [1.9, 3.95, 6]) put('dolium', x, z, 1.2, .4, 1.2, 's', { shape: 'cyl' });
// The farm side, in world metres. A bed's rotY points its pillow end away from its own +z.
const farm = (look: string, x: number, z: number, w: number, hh: number, d: number, face: keyof typeof FACE = 's', more: Partial<Prop> & { y?: number } = {}) => put(look, x - HX, z - HZ, w, hh, d, face, more);
// Overseer's room, for Davus and Chreste
farm('pallet', 32, 34.5, .9, .52, 1.9, 'w'); farm('pallet', 30.98, 37, .9, .52, 1.9); farm('table', 30.82, 39.05, 1.3, .74, .6, 'e'); farm('chest', 34.28, 36.6, 1, .55, .5, 'w');
// Workers' rooms: two beds each, one along the side wall and one along the back; the last room is the guards', with three beds
for (let k = 0; k < 5; k++) { const x = 35 + k * 4.15; farm('pallet', x + .47, 35.05, .85, .52, 1.9); farm('pallet', x + 2.68, 34.46, .85, .52, 1.9, 'w'); farm('chest', x + 3.46, 36.6, .8, .45, .42, 'w'); }
farm('pallet', 56.22, 35.05, .85, .52, 1.9); farm('pallet', 58.43, 34.46, .85, .52, 1.9, 'w'); farm('pallet', 56.22, 37, .85, .52, 1.9); farm('chest', 59.2, 36.6, .9, .5, .45, 'w');
// Farm kitchen
farm('hearth', 60.72, 34.58, 1.5, .85, 1.1); farm('worktable', 62.76, 34.4, 1.4, .85, .75); farm('shelf', 60.11, 36.6, 1.7, 1.7, .4, 'e'); farm('millstand', 63.08, 36.75, .5, .734, .5, 's', { shape: 'cyl' });
// Porch: benches to eat on, jars and empty baskets
for (const x of [47.2, 55.47, 59.55]) farm('bench', x, 38.62, 2.4, .45, .38); farm('amphorae', 43.02, 38.72, 2, 1, .55); farm('baskets', 51.32, 38.74, 1.8, .9, .6);
// Fodder store and watchmen's lodge
farm('hay', 31.65, 43, 2.3, 1.9, 4.9); farm('pallet', 30.97, 47.6, .85, .52, 1.9); farm('pallet', 30.97, 50.4, .85, .52, 1.9); farm('table', 33.75, 47.2, 1.2, .74, .5, 'w'); farm('shelf', 32.3, 46.22, 1.6, 1.7, .4); farm('staffrack', 30.7, 52.6, 1.2, 1.6, .35, 'e');
// Ox stalls: a manger at each end, the way out in the middle
farm('manger', 32.27, 58.8, 3.4, .75, .55); farm('manger', 32.27, 69.7, 3.4, .75, .55, 'n'); for (const z of [60.1, 68.4]) farm('stallrail', 32.3, z, .12, 1.25, 1.9);
// Stable
for (const x of [38.3, 40.6, 43]) farm('stallrail', x, 75.75, .12, 1.3, 3.3); farm('manger', 41.9, 77.7, 7.1, .8, .55, 'n'); farm('hay', 32.2, 76.7, 2.8, 1.3, 2.3); farm('saddlerack', 30.86, 73.4, 2.6, 1.25, .62, 'e'); farm('feedbin', 35.4, 77.65, 1.5, .8, .6, 'n');
// Tool store and cart shed
farm('toolrack', 49.7, 77.7, 6, 1.7, .5, 'n'); farm('workbench', 46.35, 74, 2.4, .85, .75, 'e'); farm('yokes', 53.22, 74.6, 3, 1.6, .4, 'w'); farm('sacks', 52.7, 71.8, 1.2, .8, .9);
farm('wagon', 55.9, 74.9, 1.8, 1.35, 3.3); farm('logs', 62.45, 77.3, 1.9, 1.5, 1.2, 'n'); farm('baskets', 59.4, 77.5, 1.9, 1, .8, 'n');
// Farmyard
farm('haystack', 39.4, 46.2, 4.4, 3.4, 4.4, 's', { shape: 'cyl' }); farm('trough', 60.5, 63.2, 2.4, .7, .9); farm('well', 56.4, 63.4, 1.3, .85, 1.3, 's', { shape: 'cyl' }); farm('coop', 52, 69.95, 1.7, 1.1, .9, 'n'); farm('dung', 43, 69.5, 2.4, .6, 1.5, 'n'); farm('amphorae', 63.62, 48.3, 2.2, 1, .6, 'w'); farm('mountingblock', 63.55, 52.9, .9, .5, .7, 'w');
// Work and stores standing about the yard: jars being lined with pitch over a small fire, fruit drying on trestles, washing on a line, firewood, the vintage's empty baskets, a handcart, and the old bench by the lodge
farm('pitching', 39.4, 63.8, 1.4, .9, 1.4, 's', { shape: 'cyl' }); farm('pitchjars', 37.5, 65.3, 2.4, 1, .8); farm('drying', 45.2, 46, 2.2, .8, 1.1); farm('drying', 48.2, 46.3, 2.2, .8, 1.1);
for (const x of [43.7, 49.3]) farm('linepost', x, 48.6, .12, 2.15, .12); farm('washing', 46.5, 48.6, 5.6, 2.1, .5, 's', { solid: false });
farm('woodpile', 63.42, 67.4, 2.6, 1.15, .95, 'w'); farm('chopblock', 61.8, 67.6, .56, .5, .56, 's', { shape: 'cyl' }); farm('basketstack', 63.4, 50.75, 1.5, 1, .9, 'w'); farm('handcart', 50, 58.9, 1.15, .95, 2.3, 's', { rotY: .62 }); farm('bench', 34.93, 50.9, 1.7, .45, .38, 'e');
// Tools and buckets, made one by one
const tool = (model: string, x: number, y: number, z: number, size: [number, number, number], rotY = 0, lean = 0) => block('box', x, y, z, ...size, wood, { model, rotY, solid: false, ...(lean ? { lean } : {}) });
tool('quern', 63.08, .734, 36.75, [.46, .31, .46], .6); tool('packsaddle', 30.86, .83, 73.55, [.5, .67, .62], 0); tool('plough', 51.15, 0, 74.4, [.62, 1.05, 2.1], .25);
for (const [x, z, a] of [[57.42, 62.72, .7], [58.95, 63.75, 2.2], [36.65, 77.55, 1.2], [54.55, 39.2, 2.9], [30.62, 71.6, .2]]) tool('bucket', x, 0, z, [.33, .5, .31], a);
tool('axe', 61.3, 0, 76.72, [.05, .72, .24], 2.8, -.2);
block('cyl', 15, 0, 20, 12.6, .14, 12.6, '#e0cf9f', { look: 'threshfloor' }); block('box', 23.2, height(23.2, 15.4), 15.4, 1.1, .2, 1.9, dark, { look: 'sledge', rotY: .5 }); block('cyl', 6.6, height(6.6, 12.4), 12.4, 4.4, 3.4, 4.4, '#d2b568', { look: 'strawstack' });
// Aviary: nets along both sides of the court, the double ring of columns with birds between them, and the wheel that is the table
for (const z of AVIARY.nets) block('box', 91.35, 0, z, 21.3, 3.1, .3, linen, { look: 'net' });
for (const x of [80.85, 101.85]) for (const z of [8.75, 20.45]) block('box', x, 0, z, .3, 3.1, 2.5, linen, { look: 'net' });
for (let i = 0; i < AVIARY.columns; i++) { const a = (i + .5) / AVIARY.columns * Math.PI * 2, c = Math.cos(a), k = Math.sin(a), { x, z, outer, inner } = AVIARY; column(x + c * outer, z + k * outer, 3.2, .19); block('cyl', x + c * inner, 0, z + k * inner, .15, 3.2, .15, wood, { look: 'firpost' }); if (i) { const b = i / AVIARY.columns * Math.PI * 2; block('box', x + Math.cos(b) * 4.68, 0, z + Math.sin(b) * 4.68, 1.36, 3.2, 2.62, linen, { rotY: -b, look: 'birdring' }); } }
block('cyl', AVIARY.x, 0, AVIARY.z, AVIARY.pond * 2, AVIARY.table, AVIARY.pond * 2, wood, { look: 'wheeltable' }); block('cone', AVIARY.x, 3.25, AVIARY.z, 11.7, 2.5, 11.7, '#b5603c', { solid: false, look: 'dome' });
for (const x of [84.5, 88.5, 92.5, 96.5, 100.4]) for (const z of [12.85, 16.35]) block('cyl', x, 0, z, .5, .5, .5, '#b5653c', { look: 'pot' });
// Gardens: low lattice round the roses, herms by the paths, the fountain
for (const [x, z, w, d] of parterres.map(r => [r[0] + 2.25, r[1] + 2.65, r[2] - 4.5, r[3] - 5.3])) for (const [a, b, l, m] of [[x + w / 2, z, w, .05], [x + w / 2, z + d, w, .05], [x, z + d / 2, .05, d], [x + w, z + d / 2, .05, d]]) block('box', a, 0, b, l, .5, m, wood, { look: 'rosefence' });
for (const [x, z] of [[121.6, 43], [121.6, 69], [127, 43], [127, 69]]) block('box', x, 0, z, .36, 1.5, .54, stone, { model: 'herm', rotY: x < 124 ? Math.PI / 2 : -Math.PI / 2 });
block('cyl', 124.3, 0, 56, .62, .72, .62, stone, { look: 'pedestal' }); block('box', 124.3, .72, 56, .53, .95, .41, bronze, { model: 'dolphin', rotY: Math.PI, solid: false });
for (const z of [52.3, 59.7]) block('cyl', 138.7, 0, z, .8, 1.05, .8, stone, { model: 'gardenkrater' });
for (const z of [38, 46, 66, 74]) block('box', 111, 0, z, .45, .45, 1.8, stone, { look: 'gardenbench' });
beds.forEach((r, i) => block('box', r[0] + r[2] / 2, .32, r[1] + r[3] / 2, r[2] - .5, .25 + (i % 3) * .14, r[3] - .5, ['#6d8f45', '#8aa552', '#55763a'][i % 3], { solid: false, look: 'crop' }));
block('box', 87.75, 0, 88.6, 1.5, .55, 1.5, stone, { look: 'dipbasin' }); for (const [x, z] of [[86.55, 88.05], [86.5, 89.05]]) block('cyl', x, 0, z, .4, .6, .4, '#b5653c', { look: 'gardenjar' }); block('box', 94, 0, 99.55, 4.6, 1.15, .7, wood, { look: 'hives', rotY: Math.PI }); block('box', 73, 0, 78.75, 2.8, 1.7, .4, wood, { look: 'gardentools' }); block('box', 104, 0, 98.9, 1.7, .55, 1.6, '#5b452e', { look: 'compost' });
// Where the pickers set their full baskets down for the cart (the page draws the baskets)
block('box', 164.8, height(164.8, 78.3), 78.3, 2.9, .4, 1.5, '#a88a58', { look: 'rowbaskets' });
// A bench among the vines, and the shepherd's corner of the pasture: a pen, a bed under a lean-to and a log to sit on
block('box', 169.3, height(169.3, 58.25), 58.25, .4, .45, 1.7, wood, { look: 'vinebench' }); block('box', 169.3, height(169.3, 61.4), 61.4, .4, .45, 1.7, wood, { look: 'vinebench' }); block('box', 50, height(50, 91), 91, 1.9, .52, .9, linen, { look: 'foldbed' }); block('box', 53, height(53, 93.6), 93.6, 1.3, .45, .4, dark, { look: 'foldlog' });
for (const [x, z, w, d] of [[40.5, 91, 11, .12], [40.5, 99, 11, .12], [35, 95, .12, 8], [46, 92.5, .12, 3], [46, 97.6, .12, 2.8]]) block('box', x, height(x, z) - .15, z, w, 1.25, d, wood, { look: 'hurdle' });
for (const [x, z] of [[48.9, 90.4], [51.1, 90.4]]) block('box', x, height(x, z), z, .12, 1.9, .12, wood, { look: 'leantopost' }); block('box', 50, height(50, 91) + 1.95, 91, 2.6, .12, 1.7, '#b99a55', { solid: false, look: 'leantoroof' });
for (const x of [48.86, 51.14]) block('box', x, height(x, 91.74), 91.74, .1, 1.95, .1, wood, { look: 'leantopost' }); block('box', 46.25, height(46.25, 97.2), 97.2, .25, 1.2, 1.85, wood, { look: 'hurdle' }); block('cyl', 53, height(53, 95), 95, 1.1, .15, 1.1, '#6d645a', { look: 'firering' });
// Vineyard: trained rows with a cross path
for (let z = 33.5, r = 0; z < 79; z += 2.9, r++) for (const [a, b] of [[151, 167], [170.5, 188]]) for (let x = a; x < b - .5; x += 4) {
  const w = Math.min(4, b - x), y = height(x + w / 2, z); block('box', x + w / 2, y - .1, z, w, 1.75, .55, (r * 7 + Math.round(x)) % 4 ? '#6f8a3c' : '#a8893a', { look: 'vine' });
}

const trees: Tree[] = [];
const tree = (kind: Tree['kind'], x: number, z: number, hh: number) => trees.push({ kind, at: [x, z], h: hh });
const jig = (i: number, s = 1) => (Math.abs(Math.sin(i * 127.1) * 43758.5453) % 1 - .5) * s;
for (let i = 0, x = -4; x < 27; x += 6.2, i++) { tree('cypress', x, roadZ(x) - 4.8, 9 + jig(i, 3)); tree('cypress', x + 1, roadZ(x + 1) + 4.8, 9 + jig(i + 9, 3)); }
for (let i = 0, x = 113; x < 190; x += 8.2) for (let z = 4; z < 27; z += 8, i++) tree('olive', x + jig(i, 1.4), z + jig(i + 50, 1.4), 4.6 + jig(i + 7, 1.2));
for (let r = 0, z = 89; z < 112; z += 5, r++) for (let x = 114 + (r % 2) * 2.5; x < 158; x += 5) tree('fruit', x, z, 3.6 + jig(x + r * 3, 1));
for (let i = 0; i < 12; i++) tree('pine', 164 + (i % 4) * 7 + jig(i, 3), 95 + Math.floor(i / 4) * 7 + jig(i + 30, 3), 11 + jig(i + 3, 3));
tree('pine', 26, 82, 12); tree('pine', 58, 27.5, 11);
for (const [x, z] of [[114, 48.5], [134.8, 48.5], [114, 63.5], [134.8, 63.5]]) tree('bay', x, z, 2.6);
for (let x = 70; x < 102; x += 4.5) tree('bay', x, 32, 2.6);
// The small wood round the pavilion, so that light falls in only low down
for (const [x, z, hh] of [[67.7, 9, 5.6], [68.2, 13.2, 5], [67.6, 17.2, 5.4], [71.2, 21.9, 5.2], [75.6, 22.2, 5.6], [79.2, 21.6, 4.8]]) tree('bay', x, z, hh);

const movables: Movable[] = [];
const treasure = riches(HX, HZ); props.push(...treasure.props);
// The guards: two posts to practise at in the yard, a bench under the lodge wall, and what a man off duty leaves by his bed
const arms = (model: string, x: number, z: number, [w, h, d]: [number, number, number], rotY: number, lean = 0, y = 0, solid = false) => props.push({ shape: 'box', at: [x, y, z], size: [w, h, d], color: '#8a4030', model, rotY, ...(lean ? { lean } : {}), solid });
for (const [x, turn] of [[52, .2], [55, -.5]]) arms('palus', x, 49.65, [.49, 1.78, .49], turn, 0, 0, true); farm('bench', 34.93, 47.4, 1.7, .45, .38, 'e');
arms('guardshield', 59.16, 35.4, [.65, 1.2, .26], -Math.PI / 2, .16); arms('spears', 59.34, 35.9, [.25, 2.14, .03], -Math.PI / 2, .07); arms('guardhelmet', 59.18, 36.82, [.31, .3, .18], -Math.PI / 2 + .3, 0, .5);
arms('guardshield', 30.78, 51.9, [.65, 1.2, .26], Math.PI / 2, .16); arms('spears', 33.86, 49.1, [.25, 2.14, .03], -Math.PI / 2, .07);
const crate = (id: string, x: number, z: number, y = 0, s = .42, mass = 7) => movables.push({ id, name: 'Box', how: 'carry', mass, at: [x, y, z], parts: [{ at: [0, s / 2, 0], size: [s * 1.25, s, s], color: '#b98a52' }] });
crate('box-atrium', HX + 9, HZ + 18.3); crate('box-yard', 41.2, 60.6); crate('box-yard-2', 41.9, 60.9); crate('box-kitchen', HX + 32.05, HZ + 8.6, 0, .28, 3); crate('box-terrace', 114.6, 52);
const stool = (id: string, x: number, z: number, rotY = 0) => movables.push({ id, name: 'Stool', how: 'carry', mass: 4, at: [x, 0, z], ...(rotY ? { rotY } : {}), parts: [{ at: [0, .43, 0], size: [.46, .06, .36], color: wood }, ...[[-.19, -.14], [.19, -.14], [-.19, .14], [.19, .14]].map(([a, b]) => ({ at: [a, .2, b] as [number, number, number], size: [.05, .4, .05] as [number, number, number], color: dark }))] });
stool('stool-tablinum', HX + 25.4, HZ + 21.77, Math.PI); stool('stool-steward', HX + 9.2, HZ + 15.25, Math.PI); stool('stool-door', HX + 4.15, HZ + 24.55, Math.PI); stool('stool-lodge', 33.1, 51.6); stool('stool-weaving', HX + 21.6, HZ + 15.2); stool('stool-kitchen', HX + 31.4, HZ + 7.4); stool('stool-children', HX + 13.6, HZ + 29.7);
const model = (id: string, name: string, how: Movable['how'], look: string, x: number, z: number, rotY: number, mass: number, color: string, ...parts: [number, number, number, number, number, number][]) => movables.push({ id, name, how, mass, at: [HX + x, 0, HZ + z], ...(rotY ? { rotY } : {}), model: look, parts: parts.map(([a, b, c, w, hh, d]) => ({ at: [a, b, c], size: [w, hh, d], color })) });
const couch = (id: string, x: number, z: number, rotY: number) => model(id, 'Couch', 'drag', 'couch', x, z, rotY, 45, '#8e2f2a', [0, .4, 0, 2.06, .22, .92], [.93, .6, 0, .2, .17, .9], ...[[-.95, -.38], [.95, -.38], [-.95, .38], [.95, .38]].map(([a, b]) => [a, .145, b, .1, .29, .1] as [number, number, number, number, number, number]));
const chair = (id: string, look: 'wicker' | 'folding', x: number, z: number, rotY: number) => look === 'wicker' ? model(id, 'Wicker chair', 'drag', look, x, z, rotY, 9, '#a5804f', [0, .225, 0, .6, .45, .56], [0, .67, -.27, .66, .45, .14]) : model(id, 'Folding chair', 'carry', look, x, z, rotY, 5, dark, [0, .45, 0, .58, .08, .5], [-.25, .2, 0, .06, .4, .46], [.25, .2, 0, .06, .4, .46]);
couch('couch-1', 38.6, 33.3, 0); couch('couch-2', 38.6, 36.9, Math.PI); couch('couch-3', 36, 35.1, Math.PI / 2); movables.at(-1)!.model = 'couch+couchthrow'; // the place of honour
for (const [k, x, z] of [[1, 39.06, 34.06], [2, 38.14, 36.14], [3, 36.76, 34.64]]) model(`mensa-${k}`, 'Small table', 'carry', 'mensa', x, z, k * Math.PI / 2, 6, wood, [0, .627, 0, .48, .036, .48], [0, .305, 0, .34, .61, .34]);
model('table-dining', 'Table', 'drag', 'sidetable', 36, 37.25, 0, 14, wood, [0, .53, 0, .8, .06, .8], [0, .25, 0, .3, .5, .3]);
chair('chair-lady', 'wicker', 6.8, 30.3, FACE.w); chair('chair-owner', 'folding', 18.17, 30, FACE.w); chair('chair-library', 'folding', 11, 41.3, Math.PI); chair('chair-window', 'wicker', 14.5, 41.2, -2.2);
const faces = (yaw: number) => Math.PI / 2 - yaw; // which way whoever sits there looks
chair('chair-hall', 'wicker', 36.4, 40.1, faces(.97)); chair('chair-hall-2', 'folding', 35.3, 42.3, faces(.3)); chair('chair-hall-3', 'wicker', 37.7, 39.75, faces(1.33)); chair('chair-hall-4', 'wicker', 39.05, 39.95, faces(1.7)); chair('chair-hall-5', 'folding', 35.45, 41.15, faces(.63)); chair('chair-dine-1', 'wicker', 40.3, 34.1, faces(Math.PI)); chair('chair-dine-2', 'wicker', 40.3, 36.15, faces(Math.PI)); chair('chair-weaving', 'wicker', 23.4, 15.5, Math.PI);

// Real objects. The boxes are only their weight and touch, and stand in for any whose model is not made yet.
const thing = (id: string, name: string, model: string, at: [number, number, number], mass: number, color: string, ...parts: [number, number, number, number, number, number][]) => movables.push({ id, name, how: 'carry', mass, at, model, parts: parts.map(([x, y, z, w, h, d]) => ({ at: [x, y, z], size: [w, h, d], color })) });
thing('jug', 'Wine jug', 'jug', [HX + 18.55, .86, HZ + 22.35], 1.1, bronze, [0, .08, 0, .13, .16, .13], [0, .21, 0, .07, .1, .07]);
thing('basket', 'Figs and grapes', 'basket', [HX + 18.1, .86, HZ + 22.6], .9, '#a5804f', [0, .055, 0, .29, .11, .25]);
thing('loaf', 'Loaf', 'loaf', [HX + 18.5, .86, HZ + 22.75], .6, '#a8713a', [0, .045, 0, .19, .09, .19]);
thing('lamp', 'Oil lamp', 'lamp', [HX + 25.1, .79, HZ + 20.5], .5, bronze, [0, .03, 0, .09, .06, .15]);
thing('cup', 'Silver cup', 'cup', [HX + 36.24, .57, HZ + 37.42], .3, '#b9b4a8', [0, .037, 0, .1, .074, .1]); thing('grapes', 'Basket of grapes', 'grapes', [HX + 29.0, .86, HZ + 5.35], 4, '#5b3a55', [0, .13, 0, .42, .26, .42]);
const dish = (id: string, name: string, look: string, x: number, z: number, w: number, h: number) => thing(id, name, look, [HX + x, .646, HZ + z], .5, clay, [0, h / 2, 0, w, h, w]);
dish('olives', 'Dish of olives', 'olives', 39.12, 34.12, .17, .045); dish('bread', 'Bread and cheese', 'breadcheese', 38.14, 36.14, .22, .06); dish('eggs', 'Boiled eggs', 'eggs', 36.76, 34.64, .2, .065); dish('pears', 'Bowl of pears', 'pears', 36.27, 37.02, .21, .09);
// Dinner itself: fish, then the roast, then sweets where the eggs were
thing('fish', 'Grilled fish', 'fishplate', [HX + 35.9, .57, HZ + 37.32], .9, '#8e3b26', [0, .025, 0, .3, .05, .3]); thing('roast', 'Roast piglet', 'roast', [HX + 35.88, .57, HZ + 37.3], 3.2, '#b9b4a8', [0, .06, 0, .5, .12, .36]); thing('sweets', 'Honey cakes', 'sweets', [HX + 36.79, .646, HZ + 34.67], 1.2, bronze, [0, .065, 0, .28, .13, .28]);
thing('wine-hall', 'Silver wine jug', 'winejug', [HX + 36.02, .75, HZ + 44.2], .9, '#b9b4a8', [0, .08, 0, .12, .16, .12], [0, .21, 0, .07, .1, .07]);
thing('lamp-dining', 'Oil lamp', 'lamp', [HX + 32.678, 1.08, HZ + 37.011], .5, bronze, [0, .03, 0, .09, .06, .15]);
thing('horse', 'Toy horse', 'horse', [HX + 13.5, .43, HZ + 30.5], .5, wood, [0, .12, 0, .14, .23, .28]); thing('lyre', 'Lyre', 'lyre', [HX + 36.6, .75, HZ + 44.1], .9, wood, [0, .3, 0, .3, .6, .14]); thing('scrolls', 'Case of scrolls', 'scrolls', [HX + 12.5, 0, HZ + 40.3], 1.4, dark, [0, .19, 0, .27, .38, .25]);
thing('jar', 'Water jar', 'jar', [HX + 17.1, 0, HZ + 20.2], 4.5, clay, [0, .17, 0, .28, .34, .28], [0, .37, 0, .17, .06, .17]);

// What can be eaten, drunk from and lit, and what is laid for the evening
const cup = (id: string, x: number, y: number, z: number) => thing(id, 'Silver cup', 'cup', [HX + x, y, HZ + z], .3, '#b9b4a8', [0, .037, 0, .1, .074, .1]);
cup('cup-guest', 36.62, .646, 34.5); cup('cup-hall', 36.35, .75, 44.2);
thing('lamp-atrium', 'Oil lamp', 'lamp', [HX + 18.1, .86, HZ + 22.2], .5, bronze, [0, .03, 0, .09, .06, .15]); thing('lamp-library', 'Oil lamp', 'lamp', [HX + 11.4, .79, HZ + 40.45], .5, bronze, [0, .03, 0, .09, .06, .15]);
{ const eat: Record<string, [string, number]> = { basket: ['Eat a fig', 8], loaf: ['Tear off some bread', 5], grapes: ['Eat a grape', 14], olives: ['Eat an olive', 10], bread: ['Eat some cheese', 5], eggs: ['Eat an egg', 4], pears: ['Eat a pear', 4], fish: ['Eat some fish', 5], roast: ['Eat some roast pork', 9], sweets: ['Eat a honey cake', 7] }, laid: Record<string, [number, number]> = { eggs: [6, 16.6], fish: [14.5, 15.9], roast: [15.9, 18.3], sweets: [16.6, 20.8] };
  for (const m of movables) { if (m.id === 'lamp-dining') m.perched = true; if (laid[m.id]) m.laid = laid[m.id]; if (eat[m.id]) m.food = { label: eat[m.id][0], bites: eat[m.id][1] }; if (m.model === 'cup') m.cup = { r: .041, y: .062 }; if (m.model === 'lamp') m.lamp = { wick: [0, .052, .082], ...(m.id === 'lamp-dining' ? { with: 'dining' } : {}) }; } }

movables.push(...treasure.movables);

const places: Place[] = [
  { name: 'Road', at: [3, 0, 57.4], yaw: -.03 }, { name: 'Farmyard', at: [38, 0, 56], yaw: 0 }, { name: 'Workers\' rooms', at: [41.5, 0, 40.2], yaw: -.05 }, { name: 'Stable', at: [37.4, 0, 72.2], yaw: 1.05 }, { name: 'Atrium', at: [HX + 6.4, 0, HZ + 22.55], yaw: 0 }, { name: 'Inner garden', at: [HX + 30.3, 0, HZ + 22.55], yaw: 0 },
  { name: 'Dining room', at: [HX + 32, 0, HZ + 35.1], yaw: 0 }, { name: 'Kitchen', at: [HX + 28.5, 0, HZ + 9.5], yaw: -Math.PI / 2 }, { name: 'Press room', at: [HX + 13.6, 0, HZ + 4.4], yaw: Math.PI },
  { name: 'Library', at: [HX + 13.6, 0, HZ + 36.6], yaw: 2.4 }, { name: 'Terrace garden', at: [112.5, 0, 56], yaw: 0 }, { name: 'Vineyard', at: [168.8, 0, 56], yaw: Math.PI }, { name: 'Aviary garden', at: [99, 0, 15.4], yaw: Math.PI },
  { name: 'Kitchen garden', at: [102, 0, 88.7], yaw: Math.PI }, { name: 'Granary', at: [39.6, 0, 27], yaw: -1.8 }, { name: 'Olive grove', at: [146, 0, 16], yaw: .1 }, { name: 'Orchard', at: [120, 0, 97], yaw: .4 }, { name: 'Pasture and pond', at: [27, 0, 102], yaw: 2.9 },
];

// The twenty-six people of the estate and their five visitors, their days and their words
const { people, spots, scenes } = household(height, POND);

/** The rows of the vineyard, and what grows in each row of the orchard from the kitchen garden outwards. */
export const ROWS = { z: Array.from({ length: 16 }, (_, r) => 33.5 + r * 2.9), runs: [[151, 167], [170.5, 188]] as const };
export const ORCHARD = ['pear', 'pomegranate', 'quince', 'pomegranate', 'fig'] as const;
/** What the visitor may do out of doors. */
const outdoors: Task[] = [
  { id: 'cut-grapes', label: 'Cut a bunch of grapes', at: [0, 0, 0], rows: ROWS, does: { take: 'vines', what: 'grapes', kg: .4 }, long: 0 },
  ...[162.6, 165.2].map((x, i): Task => ({ id: `cut-tip-${i + 1}`, label: 'Tip your grapes in', at: [x, height(x, 77.85) + .45, 77.85], does: { give: 'rowend', what: 'grapes', kg: 20 }, long: 0 })),
  { id: 'wheel', label: 'Turn the table', at: [AVIARY.x, .72, AVIARY.z], wheel: [AVIARY.x, AVIARY.z, 2.45], does: { kg: 0 }, long: 0 },
  ...([[88, 11.1, 8.6], [95, 11.1, 8.6], [88, 18.1, 20.6], [95, 18.1, 20.6]] as const).map(([x, z, far], i): Task => ({ id: `feed-birds-${i + 1}`, label: 'Throw the songbirds some grain', at: [x, 1.25, z], toss: [x, far], hens: true, does: { kg: 0 }, long: 0 })),
  { id: 'feed-geese', label: 'Throw the geese some grain', at: [POND.x + POND.r + 1.7, height(POND.x + POND.r + 1.7, POND.z - 1.6) + .95, POND.z - 1.6], toss: [POND.x + POND.r - .1, POND.z + .4], hens: true, does: { kg: 0 }, long: 0 },
  ...trees.filter(t => t.kind === 'fruit').map((t, i): Task => { const [x, z] = t.at, fruit = ORCHARD[Math.max(0, Math.min(4, Math.round((z - 89) / 5)))]; return { id: `pick-${i + 1}`, label: `Pick a ${fruit}`, at: [x, height(x, z) + 1.55, z], fruit, does: { kg: 0 }, long: 0 }; }),
];
export const world: World = {
  id: 'roman-villa', name: 'Roman villa',
  sky: { bearingX: 225, latitude: 41.9, declination: -5, startHour: 9, day0: 1707456.965 /* 6 October: the moon, past full, comes up as the front door is barred */ },
  creatures: creatures(POND, AVIARY, trees.filter(t => t.kind === 'pine' && t.at[0] > 150).map(t => t.at), parterres),
  complexes: [villa, granary],
  terrain: {
    bounds: [-8, -2, 202, 116], height, color: terrainColor, holes: pads,
    lines: { x: pads.flatMap(p => [p[0], p[0] + p[2]]), z: pads.flatMap(p => [p[1], p[1] + p[3]]) }, ponds: [[POND.x, POND.z, POND.r * .8, POND.r * .69]],
  },
  props, trees, doors, movables, people, spots, scenes, stores, cart, tasks: [...tasks, ...outdoors], evenings, stands, watchdog, notes, sounds, beasts, hens, places, spawn: places[0],
  areas: [
    { name: 'Vineyard', rect: [148, 31, 42, 50] }, { name: 'Olive grove', rect: [110, -2, 84, 31] }, { name: 'Orchard', rect: [111, 83, 48, 31] }, { name: 'Pine wood', rect: [159, 83, 35, 31] },
    { name: 'Pasture', rect: [-8, 82, 70, 32] }, { name: 'Sown field', rect: [-8, 33, 34, 18] }, { name: 'Threshing floor', rect: [8, 13, 14, 14] }, { name: 'Road', rect: [-8, 52, 38, 11] },
  ],
  lightGrid: { rect: [29.5, 33, 81, 46], top: 8.4, cell: .5, cellY: .7 },
};
