/**
 * The ten people of the house and fields (the six of the vintage are in workers.ts, the four of the gardens and vines in gardeners.ts, the six armed men in guards.ts, and the guests of the evening in evening.ts): where things are done, everyone's day, and what they say. Early October, 39 BC.
 * House places use the same measurements as estate.ts: `h` adds the house corner. Yaw 0 looks from the road towards the vineyard, S looks right.
 */
import type { Block, Line, PersonDef, Scene, Spot, Step } from '../../src/engine/schema.ts';
import { spots as harvestSpots, work } from './harvest.ts';
import { workers, workerSpots } from './workers.ts';
import { gardeners, gardenSpots } from './gardeners.ts';
import { evening, eveningSpots } from './evening.ts';
import { guards, guardSpots, NIGHT } from './guards.ts';

const HX = 64, HZ = 33.5, E = 0, S = Math.PI / 2, W = Math.PI, N = -Math.PI / 2;
export function household(height: (x: number, z: number) => number, POND: { x: number; z: number; r: number }): { people: PersonDef[]; spots: Spot[]; scenes: Scene[] } {
  const spots: Spot[] = [], add = (s: Spot) => { spots.push(s); };
  const h = (id: string, x: number, z: number, yaw: number) => add({ id, at: [HX + x, 0, HZ + z], yaw, pose: 'stand' }), out = (id: string, x: number, z: number, yaw: number) => add({ id, at: [x, x > 64 && x < 141 && z > 33 && z < 79 || x > 30 && x < 64.5 && z > 33 && z < 79 ? 0 : height(x, z), z], yaw, pose: 'stand' });
  const sit = (id: string, x: number, z: number, yaw: number, top = .45, y = 0) => add({ id, at: [x, y, z], yaw, pose: 'sit', top }), bed = (id: string, x: number, z: number, yaw: number, y = 0) => add({ id, at: [x, y, z], yaw, pose: 'lie', top: .52 });
  const seat = (on: string, top: number, more: Partial<Spot> = {}) => add({ id: on, on, at: [0, 0, 0], yaw: 0, pose: 'sit', top, ...more });
  // Seats that can be moved, and the couches of the dining room
  seat('stool-tablinum', .46, { tuck: .4 }); seat('stool-steward', .46, { tuck: .4 }); seat('stool-door', .46); seat('stool-weaving', .46); seat('stool-kitchen', .46); seat('stool-lodge', .46); add({ id: 'yard-bench', at: [34.95, 0, 50.9], yaw: E, pose: 'sit', top: .45 });
  seat('chair-lady', .45, { tuck: .3 }); seat('chair-owner', .5, { tuck: .42 }); seat('chair-library', .5, { tuck: .43 }); seat('chair-window', .45); seat('chair-hall', .45); seat('chair-hall-2', .5); seat('chair-hall-3', .45); seat('chair-weaving', .45);
  for (const k of [1, 2, 3]) add({ id: `couch-${k}`, on: `couch-${k}`, at: [0, 0, 0], yaw: 0, pose: 'lie', top: .52, needs: `mensa-${k}` });
  add({ id: 'behind-lady', on: 'chair-lady', at: [0, 0, -.5], yaw: 0, pose: 'stand' });
  // Beds
  bed('bed-owner', HX + 22.02, HZ + 29.8, W); bed('bed-lady', HX + 9.75, HZ + 31, W); bed('bed-steward', HX + 5.98, HZ + 15.55, E); bed('bed-door', HX + 1.02, HZ + 27.7, E);
  [37, 38.9, 40.8, 42.7].forEach((z, k) => bed(`pallet-${k + 1}`, HX + 1.47, HZ + z, N)); bed('bed-overseer', 32, 34.5, S); bed('bed-vilica', 30.98, 37, E); for (let k = 0; k < 5; k++) { const x = 35 + k * 4.15; bed(`bed-cell${k + 1}`, x + .47, 35.05, E); bed(`bed-cell${k + 1}b`, x + 2.68, 34.46, S); } bed('bed-lodge', 30.97, 47.6, E); bed('bed-fold', 50, 91, S, height(50, 91));
  // Benches
  for (const [k, z] of [6, 11, 16.5, 28.8].entries()) sit(`walk-seat-${k + 1}`, HX + 41.98, HZ + z, E); sit('court-seat-1', HX + 26.45, HZ + 39.5, W); sit('court-seat-2', HX + 26.45, HZ + 40.6, W);
  sit('bath-seat', HX + 33.2, HZ + 5.45, E); sit('changing-seat', HX + 40.97, HZ + 10.2, W); [8.25, 8.9, 9.55].forEach((z, k) => { sit(`kitchen-a${k + 1}`, HX + 27, HZ + z, E); sit(`kitchen-b${k + 1}`, HX + 28.8, HZ + z, W); });
  sit('waiting-seat', HX + 4.74, HZ + 16.6, W); [57.9, 58.6].forEach((z, k) => sit(`vine-seat-${k + 1}`, 169.3, z, W, .45, height(169.3, z))); sit('fold-seat', 53, 93.6, S, .45, height(53, 93.6));
  // Entry, atrium, study
  h('entry', 1.6, 23.9, W); h('entry-in', 3.6, 21.4, E); h('entry-sweep', 2.6, 22.4, E); h('atrium-by-table', 18.6, 25.1, W); h('atrium-1', 8.6, 19.2, S); h('atrium-2', 13.4, 26, N); h('atrium-3', 20, 19.6, W); h('atrium-pool', 9.9, 22.5, E); out('gods', 62.75, 59.7, E);
  h('desk-side', 27, 19.7, 2.6); h('study-1', 24.2, 23.6, E); h('study-2', 27.4, 23, W);
  // Inner garden and the terrace walk
  h('garden-1', 30.4, 19.7, E); h('garden-2', 35.2, 14.4, S); h('garden-3', 40.1, 24.2, W); h('garden-4', 35.2, 30.6, N); h('garden-5', 30.5, 28.2, -.6); h('garden-6', 40, 16.8, 2.6); h('garden-sweep-1', 31, 23, S); h('garden-sweep-2', 36.6, 14.6, E);
  h('walk-1', 44.6, 5, E); h('walk-2', 44.6, 20, E); h('walk-3', 44.6, 38, E); h('walk-north', 43.6, 2.2, S); h('walk-south', 43.6, 42.6, N);
  // Library, court, dining side
  h('books-1', 6.55, 39, W); h('books-2', 13.2, 36.65, N); h('books-3', 7.6, 36.65, N); h('library-stand', 12.9, 41.6, -2.6); h('court-1', 20.2, 38.4, 1); h('court-2', 22.6, 41.6, -2.4);
  h('dine-silver', 34.2, 36.89, S); h('dine-wait', 34, 34.6, E); h('dine-serve', 40.3, 35.1, W); h('dine-lamp', 32, 33.6, N); h('serving-table', 29.3, 43.43, S); h('serving-shelf', 28.45, 40.9, W); h('serving-in', 30.3, 41.6, E); h('hall-1', 35, 43.1, S); h('hall-2', 39.4, 39.9, 2.2); h('hall-lamp', 33.4, 40, W);
  // Bedrooms and stores
  h('lady-stand', 8.2, 29.6, S); h('lady-chest', 8.3, 32.1, S); h('owner-stand', 19.6, 29.7, W); h('children-1', 13.6, 29.4, S); h('linen-shelf', 27.65, 30.8, E); h('linen-table', 26.7, 29.13, N); h('wardrobe', 1.75, 31.2, W); h('stores-1', 13, 15.05, N); h('stores-2', 14.9, 15.3, .3); h('steward-stand', 8.4, 15.9, E); h('weaving-1', 24.6, 14.9, W); h('corridor', 24, 12.7, W);
  // Kitchen, furnace and baths
  h('chop', 28.2, 6.45, N); h('knead', 29.4, 6.45, N); h('pot', 28.34, 2.02, N); h('sink', 31.5, 4.6, E); h('oven', 31.3, 2.75, N); h('kitchen-shelf', 26.15, 5.2, W); h('kitchen-store', 31, 10.2, S); h('furnace', 33.75, 10.75, S); h('bath-1', 37, 4.2, 2.8); h('bath-2', 36.6, 6, W); h('changing-1', 38.4, 10.4, E); h('changing-2', 36.4, 10.6, W);
  // Press room and wine yard
  h('press-baskets', 7.95, 5.25, -2.42); h('press-tread', 11.2, 5.75, -1.3); h('press-vat', 13.7, 8.55, -2.45); h('press-lever', 6, 4.4, N); h('jars-1', 18, 7.4, N); h('jars-2', 22.1, 7.4, N);
  // Farmyard
  out('yard-1', 57.4, 57.6, W); out('yard-2', 54.6, 57.2, E); out('yard-cart', 46.3, 63.6, W); out('yard-trough', 60.5, 64.05, N); out('yard-door', 61.8, 42.4, E); out('tools-1', 49.7, 76.55, S); out('stable-1', 41.9, 72.6, S); out('oxen-1', 33, 63.4, W); out('gate-in', 36.4, 57.6, W); out('gate-out', 28.4, 57.8, W); out('lodge-stand', 33.2, 49.4, W); out('front-out', 62.4, 58.6, W); out('front-out-2', 61.2, 53.4, 2.6);
  // Gardens, vines and pasture
  out('terrace-1', 116, 56, E); out('terrace-2', 124.3, 60.4, N); out('terrace-3', 136, 56, E); out('terrace-4', 124.3, 50.6, S); out('herbs-1', 78.4, 88.7, S); out('herbs-2', 90.2, 88.7, N); out('kg-door', 103.4, 88.6, W);
  [[153, 51.6], [157.5, 51.6], [162.4, 51.6], [154.6, 54.5], [159.6, 54.5], [164.2, 54.5], [174, 51.6], [179, 54.5]].forEach(([x, z], k) => out(`vine-${k + 1}`, x, z, N)); out('vine-owner', 165.4, 57.9, .3); out('vine-boss', 166.9, 58.4, W + .3); out('vine-walk-1', 168.7, 50, N); out('vine-walk-2', 168.7, 64, S); out('steps', 149.4, 56, E);
  out('graze-1', 30, 98, 2.4); out('graze-2', 22, 103, 1.2); out('graze-3', 38, 104, 3.4); out('fold-gate', 47.2, 95.6, W);
  out('round-1', 27.6, 44, N); out('round-2', 57, 30.4, W); out('round-3', 100, 31.4, E); out('round-4', 107.6, 26, S); out('round-5', 107.6, 86, S); out('round-6', 63, 84, W);

  spots.push(...harvestSpots, ...workerSpots(height), ...gardenSpots(height, POND), ...eveningSpots(height)); spots.push(...guardSpots(height, spots)); out('captain-report', 61.7, 60.6, -.35);
  const step = (at: string | string[], what: string, a: number, b = a * 1.4, more: Partial<Step> = {}): Step => ({ at, do: what, for: [a, b], ...more });
  const sleep = (at: string | string[]) => step(at, 'sleep', 600);
  const block = (from: number, to: number, what: string, ...steps: Step[]): Block => ({ from, to, what, steps });
  const lines = (id: string, all: Partial<Record<Line['when'], (string | [string, Partial<Line>])[]>>): Line[] => Object.entries(all).flatMap(([when, list]) => list!.map((l, i) => ({ id: `${id}-${when}-${list!.slice(0, i + 1).filter(q => !Array.isArray(q) || !q[1].id).length}`, when: when as Line['when'], text: Array.isArray(l) ? l[0] : l, ...(Array.isArray(l) ? l[1] : {}) }))); // a line put in later brings its own id, so that the recordings of the others keep theirs
  const free = ['owner', 'lady'], hands = ['atrium', 'tablinum', 'dining', 'hall', 'library', 'owner', 'lady', 'baths', 'changing'];

  const people: PersonDef[] = [
    { id: 'owner', name: 'Titus Arrenius Capito', role: 'Owner of the estate', free: true, height: 1.74, pace: 1.08, rooms: ['owner'], day: [
      block(21.45, 6, 'Asleep', sleep('bed-owner')),
      block(6, 7, 'Greeting the household gods', step('owner-stand', 'idle', 18), step('gods', 'listen', 70, 100, { scene: 'report' }), step('atrium-pool', 'idle', 25), step('garden-1', 'idle', 30)),
      block(7, 9, 'Receiving callers and tenants', step('stool-tablinum', 'sit_talk', 90, 130, { scene: 'callers' }), step('stool-tablinum', 'sit_write', 80, 120, { scene: 'callers' }), step('atrium-by-table', 'idle', 25)),
      block(9, 11, 'Reading and letters', step('books-1', 'idle', 18), step('chair-library', 'sit_read', 100, 140, { scene: 'library' }), step('chair-library', 'sit_write', 90, 130, { scene: 'library' }), step('books-2', 'idle', 20)),
      block(11, 12, 'Looking over the vines', step('vine-owner', 'idle', 110, 140, { scene: 'vines' }), step('vine-walk-2', 'idle', 30)),
      block(12, 13, 'Lunch, then rest', step(['walk-seat-2', 'walk-seat-3'], 'sit_eat', 70, 90), step('bed-owner', 'sleep', 200)),
      block(13, 14.4, 'Exercise and the bath', step('walk-1', 'idle', 8), step('walk-3', 'idle', 8), step('walk-1', 'idle', 8), step('walk-3', 'idle', 10), step('changing-seat', 'sit', 40), step('bath-seat', 'sit', 150, 200), step('changing-seat', 'sit', 40)),
      block(14.4, 15, 'Welcoming his neighbours', step('greet-host', 'listen', 90, 110, { scene: 'arrival' }), step('garden-1', 'idle', 30, 40)),
      block(15, 18, 'At dinner', step('couch-1', 'recline', 25, 40, { scene: 'dinner' }), step('couch-1', 'recline_eat', 60, 90, { scene: 'dinner' }), step('couch-1', 'recline_drink', 30, 40, { scene: 'dinner' }), step('couch-1', 'recline_talk', 50, 80, { scene: 'dinner' })),
      block(18, 20.15, 'Wine and music with his guests', step('chair-hall-2', 'sit', 80, 120, { scene: 'music' }), step('chair-hall-2', 'sit_drink', 25, 35, { scene: 'music' }), step('chair-hall-2', 'sit_talk', 40, 60, { scene: 'music' })),
      block(20.15, 20.62, 'Saying goodnight to his guests', step('bye-host', 'listen', 120, 140, { scene: 'farewell' })),
      block(20.62, 21.12, 'Talking, now the guests have gone', step('chair-hall-2', 'sit', 200, 260, { scene: 'evening' })),
      block(21.12, 21.45, 'Getting ready for bed', step('chair-owner', 'sit_read', 100), step('owner-stand', 'idle', 25)),
    ], lines: lines('owner', {
      hello: ['Salve. You brought the letter from Rufus? Good. Stay for the harvest. My steward will see to you.'],
      again: ['Ah, my guest. Walk where you like. Only leave the papers on my desk alone.', 'Still on your feet? Sit somewhere. We have more chairs than people.'], night: ['You should be asleep. So should I.'], seat: ['Good. I never know what to say to a person who is standing up.'], lamps: ['Leave me one. I am not a bat.'],
      talk: ['A year ago I would not have opened that gate to a stranger. Now Caesar and Antony are brothers again, and young Pompey lets the grain ships through. We shall see how long it lasts.', "They took land from better men than me, to pay the soldiers. I kept mine. I don't ask too loudly why.", ['I built his bridges, and his roads, and the towers for his sieges. Caesar had the ideas. I had to find the nails.', { id: 'owner-talk-nails' }], ['All of this was a gift, or a fair price, or spoils. After a few years one forgets which.', { id: 'owner-talk-spoils' }], ['They say Cicero gave half a million for a table of that wood. I gave less. I also gave my wife a different number.', { id: 'owner-talk-table', unheard: ['lady'] }], 'My grandfather had four acres and one ox. He ploughed where the fishpond is.', ['Dinner is at the ninth hour. We are plain people here. Three courses.', { hours: [7, 15] }], 'The jars in the wine yard are buried to the neck. The earth keeps them cool. Davus says it will be a good year. Davus never says that.', 'Those columns in the atrium are only paint. I paid the painter more than real ones would have cost.', 'A man who reads only his accounts is a shopkeeper. A man who never reads them is a beggar.', 'If you write to your friends in Rome, say nothing about the silver.'],
      touch: ['You may hold it. You may not drop it.', 'That was my father\'s. Put it back where it stood.'], way: ['Would you let me by?'], private: ['The library is open to you. My bedroom is not.'] }) },
    { id: 'lady', name: 'Herennia', role: 'Lady of the house', free: true, height: 1.62, pace: 1.02, rooms: ['lady'], day: [
      block(21.9, 6, 'Asleep', sleep('bed-lady')),
      block(6, 7, 'Having her hair dressed', step('chair-lady', 'sit', 300, 400, { scene: 'hair' })),
      block(7, 9, 'Checking the stores and accounts', step('stores-2', 'tally', 80, 110), step('linen-shelf', 'tally', 60, 90), step('chair-lady', 'sit_read', 90, 120), step('kitchen-store', 'tally', 40, 60)),
      block(9, 11, 'Wool-work and letters', step('chair-weaving', 'sit_sew', 130, 180, { scene: 'wool' }), step('chair-weaving', 'sit_read', 80, 110, { scene: 'wool' })),
      block(11, 12, 'In the garden', step('garden-4', 'idle', 30), step('garden-2', 'idle', 30), step('terrace-1', 'idle', 40), step('walk-seat-4', 'sit', 60)),
      block(12, 13, 'Resting', step('walk-seat-4', 'sit_eat', 60, 80), step('bed-lady', 'sleep', 200)),
      block(13, 14.4, 'The bath', step('changing-seat', 'sit', 40), step('bath-seat', 'sit', 200, 240), step('bath-1', 'idle', 20)),
      block(14.4, 15, 'Dressing for dinner', step('chair-lady', 'sit', 90), step('lady-stand', 'idle', 20)),
      block(15, 18, 'At dinner', step('chair-dine-1', 'sit', 40, 60, { scene: 'dinner' }), step('chair-dine-1', 'sit_eat', 50, 70, { scene: 'dinner' }), step('chair-dine-1', 'sit_drink', 25, 30, { scene: 'dinner' }), step('chair-dine-1', 'sit_talk', 50, 70, { scene: 'dinner' })),
      block(18, 20.15, 'Wine and music with her guests', step('chair-hall', 'sit', 80, 120, { scene: 'music' }), step('chair-hall', 'sit_drink', 25, 30, { scene: 'music' })),
      block(20.15, 20.62, 'Saying goodnight to her guests', step('bye-lady', 'listen', 120, 140, { scene: 'farewell' })),
      block(20.62, 21.12, 'Talking, now the guests have gone', step('chair-hall', 'sit', 200, 260, { scene: 'evening' })),
      block(21.12, 21.9, 'Having her hair undone', step('chair-lady', 'sit', 300, 400, { scene: 'unpin' })),
    ], lines: lines('lady', {
      hello: ["Salve. You must be tired of the road. There is water in the atrium, and someone will find you a chair."], again: ['You are still wandering. Good. Most guests only see the dining room.', 'Has anyone fed you? Then go and stand near the kitchen and look sad.'], night: ["The lamps are low on purpose. Oil isn't cheap."], seat: ["That's better. You were making the chairs nervous."], lamps: ['Leave one burning. I like to see who I am talking to.'],
      talk: ['My husband runs the vines. I run everything the vines pay for.', ['He came home from Gaul with eleven carts. I had asked for a necklace.', { id: 'lady-talk-carts' }], ['The lion in the library sheds. Nobody tells you that about lions.', { id: 'lady-talk-lion' }], 'I keep the keys to the stores. Forty jars of oil, thirty of fish sauce, and I know the level in every one.', "The children are with my sister until the grapes are in. It's far too quiet. I don't recommend it.", "In the bad year we buried the silver under a fig tree. Two of my cousins were on the lists. We don't bury it any more, but I remember which tree.", "My mother said a house where nobody spins has something to hide. My mother had a great deal to say.", 'Calliste does my hair. She has better hands than anyone in Rome, and she knows it.', 'The painter wanted to put himself in a corner of the children\'s room. I let him paint a goose instead.'],
      touch: ['Carefully, please. I have to write down everything that breaks.', "If you like it, say so. I'll tell you what it cost."], way: ['Excuse me. I have a house to see to.'], private: ['Guests usually wait to be asked in here.'] }) },
    { id: 'steward', name: 'Theon', role: 'House steward', free: false, height: 1.71, pace: 1.14, rooms: [], day: [
      block(21, 5, 'Asleep', sleep('bed-steward')),
      block(5, 7, 'Opening the house and sweeping', step('atrium-1', 'sweep', 60, 80), step('atrium-3', 'sweep', 50, 70), step('garden-sweep-1', 'sweep', 60, 80), step('garden-sweep-2', 'sweep', 50, 70), step('atrium-2', 'sweep', 50, 70)),
      block(7, 9, 'Announcing callers', step('desk-side', 'listen', 80, 110, { scene: 'callers' }), step('entry-in', 'listen', 30), step('atrium-by-table', 'idle', 30)),
      block(9, 11, 'Checking the lamps and silver', step('library-stand', 'listen', 70, 90, { scene: 'library' }), step('dine-silver', 'wipe', 70, 90), step('stores-1', 'tally', 60, 80), step('hall-lamp', 'idle', 20)),
      block(11, 13, 'Lunch, then the quiet hours', step('stool-steward', 'sit_eat', 80, 100), step('stool-steward', 'sit_write', 130, 170), step('atrium-by-table', 'idle', 25), step('garden-1', 'idle', 30)),
      block(13, 15, 'Getting the bath and dinner ready', step('serving-table', 'idle', 15), step('dine-wait', 'idle', 15, 20, { carry: 'carry' }), step('dine-silver', 'wipe', 60, 80), step('entry-in', 'listen', 45, 60, { scene: 'door' }), step('changing-2', 'idle', 20)),
      block(15, 17.35, 'Running the dinner', step('dine-wait', 'listen', 90, 120, { scene: 'dinner' }), step('dine-pour', 'serve', 8, 9, { scene: 'dinner', pours: true }), step('dine-wait', 'listen', 80, 110, { scene: 'dinner' }), step('serving-table', 'idle', 12), step('dine-serve', 'idle', 25, 35, { carry: 'carry', scene: 'dinner' })),
      block(17.35, 18, 'Lighting the lamps', step('dine-lamp', 'light', 7, 8, { lamps: ['dining', true] }), step('dine-lamp-2', 'light', 7, 8), step('hall-lamp', 'light', 7, 8, { lamps: ['hall', true] }), step('hall-lamp-2', 'light', 7, 8), step('atrium-by-table', 'light', 7, 8, { lamps: ['atrium', true] }), step('dine-wait', 'listen', 60, 80, { scene: 'dinner' })),
      block(18, 20.15, 'Counting the silver', step('dine-silver', 'wipe', 70, 100), step('serving-shelf', 'tally', 60, 80), step('hall-jug', 'listen', 60, 80), step('serving-table', 'idle', 12), step('atrium-by-table', 'idle', 20)),
      block(20.15, 20.5, 'Paying the musicians', step('pay', 'listen', 80, 100, { scene: 'pay' })),
      block(20.5, 21, 'Last round of the house', step('dine-lamp', 'idle', 8, 10, { carry: 'lantern', lamps: ['dining', false] }), step('garden-1', 'idle', 10, 14, { carry: 'lantern' }), step('walk-2', 'idle', 10, 14, { carry: 'lantern' }), step('atrium-2', 'idle', 10, 14, { carry: 'lantern' }), step('entry-in', 'idle', 10, 14, { carry: 'lantern' })),
    ], lines: lines('steward', {
      hello: ["Salve. We were told to expect you. I'm Theon. I look after the house. Come in, come in. Mind the pool."], again: ["Is there anything you need? If I'm not in the atrium, follow the sound of somebody being corrected.", 'I hope they are looking after you. If not, that would be me.'], night: ["Careful on the step. I've put out the lamps on that side."], seat: ['The middle couch. You remembered.'], lamps: ['As you like. Oil costs money, but so do broken shins.'], pour: ['This is the good one. He won\'t miss it before spring.', 'Water with it? The mistress will ask me.'],
      talk: [['Somebody has to dust the trumpet in the hall. It has the mouth of a boar, and spiders like it.', { id: 'steward-talk-trumpet', hours: [6, 20] }], ['The master sees callers in his study until the third hour. After that he belongs to his books.', { hours: [6, 11] }], ["Dinner begins at the ninth hour. You'll have the middle couch. It's the place of honour, so try to look surprised.", { hours: [9, 18] }], 'I was born in Smyrna. I could read Homer before I could shave. It raised my price considerably.', "I've counted the silver every night for eleven years. It has never once been short. If it were, nobody would ask the silver.", ["I have almost saved enough to buy myself. Almost is a long word. My price goes up whenever I do the work well.", { unheard: free }], "The children's room is empty until the harvest is done. I dust the toy horse anyway.", ["You may ask me anything. What I may answer depends on who is in the room.", { unheard: free }]],
      touch: ["I'll put that back when you've finished. I always do.", 'Please, enjoy it. I only ask that it ends the day where it began.'], way: ['Forgive me. May I pass?'] }) },
    { id: 'hairdresser', name: 'Calliste', role: 'Hairdresser', free: false, height: 1.60, pace: 1.15, rooms: [], day: [
      block(21.9, 5, 'Asleep', sleep('pallet-2')),
      block(5, 6, 'Heating water', step('furnace', 'tend', 110, 140), step('kitchen-shelf', 'idle', 15), step('changing-2', 'idle', 15, 20, { carry: 'carry' })),
      block(6, 7, 'Dressing the lady’s hair', step('behind-lady', 'dress_hair', 300, 400, { scene: 'hair' })),
      block(7, 9, 'Mending and hanging out the linen', step('court-seat-1', 'sit_sew', 130, 170), step('linen-table', 'idle', 25), step('washing-2', 'table_work', 80, 100), step('washing-2', 'hip', 20, 30), step('wardrobe', 'idle', 20)),
      block(9, 11, 'Wool-work', step('stool-weaving', 'sit_sew', 160, 220, { scene: 'wool' }), step('weaving-1', 'idle', 25, 35)),
      block(11, 13, 'Lunch with friends', step('kitchen-a1', 'sit_eat', 90, 110, { scene: 'lunch' }), step('kitchen-a1', 'sit_talk', 90, 120, { scene: 'lunch' }), step('court-2', 'idle', 40), step('court-seat-2', 'sit', 90, 120)),
      block(13, 15, 'Helping at the bath', step('linen-shelf', 'idle', 12), step('changing-1', 'idle', 60, 80, { carry: 'carry' }), step('bath-2', 'listen', 70, 90), step('furnace', 'tend', 60, 80), step('changing-2', 'idle', 30)),
      block(15, 18, 'Helping to serve', step('serving-table', 'idle', 14), step('dine-serve', 'idle', 25, 35, { carry: 'carry' }), step('serving-in', 'idle', 30), step('serving-shelf', 'idle', 20)),
      block(18, 20.15, 'Pouring the wine', step('hall-jug', 'listen', 45, 60, { scene: 'music' }), step('hall-pour-1', 'serve', 8, 9, { scene: 'music', pours: true }), step('hall-pour-2', 'serve', 8, 9, { scene: 'music', pours: true }), step('hall-pour-3', 'serve', 8, 9, { scene: 'music', pours: true })),
      block(20.15, 21.12, 'Supper, late', step('kitchen-a1', 'sit_eat', 200, 240, { scene: 'price' })),
      block(21.12, 21.9, 'Undoing the lady’s hair', step('behind-lady', 'dress_hair', 300, 400, { scene: 'unpin' })),
    ], lines: lines('hairdresser', {
      hello: ["Oh. Salve. If you're looking for the master, he's wherever there's a good chair."], again: ['You again. You walk more than the mules do.', "Still here? You'll be given a broom if you're not careful."], night: ["I'm allowed to be up. I'm fetching water."], lamps: ['Shall I light it again? No? Then we will both be in the dark.'], pour: ['Say when.', 'Water with it?'],
      talk: ['It takes an hour. A roll at the front, a knot behind, forty pins. If one shows, we begin again.', 'I heat the bath water before it is light. The furnace room is the warmest place in the house. I don\'t tell the others.', ["She has never struck me. I'm supposed to say I'm lucky. I suppose I am.", { unheard: free }], "Litugena is teaching me to swear in Gaulish. I can't tell you which words.", 'I was born in this house. My mother did hair too. She has a proper stone behind the orchard. The mistress paid for it.', ['They say I might be freed, one day. People say one day as if it were a place you could walk to.', { unheard: free }], ['He asked what she would take for me, as you\'d ask about a chair. She said no. I keep hearing how easily she could have said something else.', { hours: [20.2, 24], unheard: [...free, 'neighbour', 'neighbourwife'] }]],
      touch: ["You can pick it up. I can't, except to clean it.", 'Put it back a finger to the left. She notices.'], way: ["Sorry, let me through. She's waiting."] }) },
    { id: 'cook', name: 'Hilarus', role: 'Cook', free: false, height: 1.68, pace: 1.02, rooms: [], avoid: hands, day: [
      block(21.2, 5, 'Asleep', sleep('pallet-1')),
      block(5, 7, 'Baking the bread', step('pot', 'stir', 40, 60), step('knead', 'knead', 110, 150), step('oven', 'idle', 20), step('knead', 'knead', 80, 110)),
      block(7, 9, 'Porridge, eggs and garden deliveries', step('pot', 'stir', 70, 90), step('chop', 'table_work', 80, 110, { scene: 'eggs' }), step('herbs-1', 'idle', 25), step('kitchen-shelf', 'idle', 15, 20, { carry: 'shoulder' }), step('sink', 'wipe', 40, 60)),
      block(9, 11, 'Sauces, chicken and fish', step('chop', 'table_work', 100, 130), step('pot', 'stir', 80, 110), step('knead', 'knead', 60, 80), step('kitchen-store', 'idle', 15)),
      block(11, 12, 'Giving out lunch', step('pot', 'stir', 50, 60), step('kitchen-b1', 'sit_talk', 120, 150, { scene: 'lunch' })),
      block(12, 13, 'Resting', step('stool-kitchen', 'sit', 280, 320)),
      block(13, 15, 'Cooking the dinner', step('pot', 'stir', 80, 110), step('chop', 'table_work', 90, 120), step('oven', 'idle', 20), step('knead', 'knead', 50, 70)),
      block(15, 18, 'Sending out the courses', step('chop', 'table_work', 70, 100), step('pot', 'stir', 60, 90), step('kitchen-shelf', 'idle', 12), step('serving-table', 'idle', 10, 14, { carry: 'carry' })),
      block(18, 20.15, 'Feeding the household, then scrubbing', step('pot', 'stir', 40, 50), step(['kitchen-b1', 'kitchen-b2'], 'sit_eat', 130, 160, { scene: 'supper' }), step('sink', 'wipe', 90, 120), step('chop', 'idle', 20)),
      block(20.15, 21.2, 'Scrubbing the last pots', step('kitchen-b1', 'sit', 140, 160, { scene: 'price' }), step('sink', 'wipe', 70, 90), step('chop', 'idle', 20)),
    ], lines: lines('cook', {
      hello: ["In or out! You're letting the heat go. Oh. A guest. Then in, in, and taste this."], again: ["Hungry again? Good. I don't trust a thin guest.", 'You came back. It was the smell, admit it.'], night: ["The fire's banked. There's bread under the cloth. You didn't hear it from me."],
      talk: [['Six guards. They eat like twelve, and they guard my bread very closely.', { id: 'cook-talk-guards' }], "Fish sauce, honey, pepper, a little old wine. That isn't cooking. That's where cooking starts.", ["Tonight there's chicken with olives, lentils with chestnuts, and pears in wine. If the pears don't sulk.", { hours: [5, 18] }], "Pepper comes from India. Think of that. It has seen more of the world than I have, and I put it on a chicken.", 'That fire was burning the day I came here. I have never let it go out. Twenty-one years. We have grown old together.', ["A guest once wanted me whipped for a burnt sauce. The master asked how many. I still taste it every time I make that sauce.", { unheard: free }], 'Syrus steals my bread. I bake him a small one now, so he needn\'t bother.', "My name means cheerful. They named me before they'd met me."],
      touch: ["Eat it, don't carry it about!", 'Hands! Did you wash them?'], way: ['Behind you! Hot!'] }) },
    { id: 'overseer', name: 'Davus', role: 'Farm overseer', free: false, height: 1.72, pace: 1.2, rooms: [], avoid: hands, day: [
      block(21, 5, 'Asleep', sleep('bed-overseer')),
      block(5, 6, 'First up, counting tools', step('tools-1', 'tally', 70, 90), step('oxen-1', 'idle', 30)),
      block(6, 7, 'Setting the day’s work', step('yard-1', 'talk_b', 90, 120, { scene: 'squad' }), step('yard-door', 'idle', 25)),
      block(7, 11, 'Working in the rows', step(['vine-4', 'vine-5'], 'pick', 90, 130, { job: work.cut([]).job }), step('vine-walk-1', 'tally', 50, 70), step(['vine-7', 'vine-8'], 'pick', 80, 120, { job: work.cut([]).job }), step('steps', 'idle', 25)),
      block(11, 12, 'Reporting to the master', step('vine-boss', 'idle', 140, 170, { scene: 'vines' }), step('vine-seat-2', 'sit_eat', 60, 80)),
      block(12, 16, 'Going round the stores and the press', step('pitch-2', 'tally', 60, 80), step('press-vat', 'idle', 40, 60), step('press-lever', 'tally', 50, 70), step('jars-1', 'tally', 50, 70), step('store-2', 'tally', 70, 90), step('yard-door', 'idle', 25), step('press-tread', 'idle', 35, 50)),
      block(16, 18, 'Counting tools and baskets', step('tools-1', 'tally', 80, 110), step('press-baskets', 'tally', 50, 70), step('yard-2', 'idle', 30)),
      block(18, 20, 'Supper, then the gates and animals', step(['kitchen-b3', 'kitchen-b2'], 'sit_eat', 110, 130, { scene: 'supper' }), step('stable-1', 'idle', 40), step('oxen-1', 'idle', 40), step('gate-in', 'idle', 30)),
      block(20, 21, 'Last to bed', step('yard-1', 'idle', 30, 40, { carry: 'lantern' }), step('press-vat', 'idle', 30, 40, { carry: 'lantern' })),
    ], lines: lines('overseer', {
      hello: ["You're the guest. Keep to the paths. The rows are for work."], again: ['Still here. So is the work.'], night: ["I count the tools at dusk and the people after. You're not on my list."],
      talk: ["Nine days to bring it in, if the rain holds off. The rain doesn't ask me.", ['The small black ones make the wine. The big ones are for show, like senators.', { unheard: free }], 'I was a field hand on this land. Now I hold the keys. Same land, same sun. Heavier belt.', ['The master asks if all is well, and I say yes. Then I go and make it true.', { unheard: free }], ['If a man runs, they ask me why. If the wine sours, they ask me why. Nobody asks me why when it goes right.', { unheard: free }], 'Tonight the juice goes into the buried jars. By spring it is wine. Or vinegar. Both sell.', ['See that cloud over the hill? No? Good. Keep not seeing it.', { hours: [6, 17] }]],
      touch: ["That's counted. Put it back."], way: ['Stand aside. Load coming through.'] }) },
    { id: 'picker', name: 'Litugena', role: 'Grape picker', free: false, height: 1.66, pace: 1.18, rooms: [], avoid: hands, day: [
      block(20, 5, 'Asleep', sleep('bed-cell1')),
      block(5, 6, 'Waking', step('bed-cell1', 'sleep', 100), step('yard-trough', 'idle', 40)),
      block(6, 7, 'Off to the vines', step('yard-2', 'listen', 90, 120, { scene: 'squad' }), step('steps', 'idle', 15, 20, { carry: 'shoulder' })),
      block(7, 11, 'Cutting grapes', step(['vine-1', 'vine-2', 'vine-3'], 'pick', 130, 170, { job: work.cut([]).job }), step('rowend', 'idle', 8, 12, { carry: 'shoulder' })),
      block(11, 12, 'Bread in the shade', step('vine-seat-1', 'sit_eat', 120, 150), step('vine-seat-1', 'sit', 90, 120)),
      block(12, 16, 'Cutting the lower rows', step(['vine-1', 'vine-2', 'vine-3', 'vine-5', 'vine-6'], 'pick', 150, 190, { job: work.cut([]).job }), step('rowend', 'idle', 8, 12, { carry: 'shoulder' })),
      block(16, 18, 'Last baskets, then washing', step('press-baskets', 'idle', 20, 28, { carry: 'shoulder' }), step('yard-trough', 'idle', 60, 80), step('yard-5', 'idle', 30, 45)),
      block(18, 20, 'Supper, talk and mending', step(['kitchen-a2', 'kitchen-a3'], 'sit_eat', 120, 140, { scene: 'supper' }), step(['kitchen-a2', 'kitchen-a3'], 'sit_sew', 140, 180)),
    ], lines: lines('picker', {
      hello: ["You're not from the house. You look at things."], again: ['You again. Want a basket? No? Thought not.'], night: ['Shh. The others are asleep.'],
      talk: ["My hands are purple until the new year. Calliste says it's the latest fashion.", 'I come from beyond the mountains. Caesar came through. There were eleven of us before that.', 'My name means born at the feast. My mother gave it to me. It is the only thing of hers I still have.', "The wasps are the worst. They're drunk by noon. So would I be.", 'You cut here, above the leaf. Cut there, and Davus makes a noise like a goose.', ['I know which way home is. North, until the rivers run the other way. I only ever say it quietly.', { unheard: ['owner', 'lady', 'overseer', 'steward'] }], "We tread the grapes in the afternoon. It's cold, it's sticky, and it's the only time anyone sings."],
      touch: ["Take it. I won't tell."], way: ['Mind! This is heavier than you are.'] }) },
    { id: 'shepherd', name: 'Bithus', role: 'Shepherd', free: false, height: 1.67, pace: 1.0, rooms: [], avoid: hands, day: [
      block(21, 5, 'Asleep by the fold', sleep('bed-fold')),
      block(5, 6, 'At the fold', step('fold-gate', 'lean', 120, 150)),
      block(6, 11, 'Out with the flock', step('graze-1', 'lean', 160, 220), step('graze-2', 'lean', 160, 220), step('graze-3', 'lean', 140, 200)),
      block(11, 12, 'Bread and cheese in the field', step('fold-seat', 'sit_eat', 150, 200), step('fold-seat', 'sit', 100, 130)),
      block(12, 16, 'Shade and water', step('fold-seat', 'sit', 160, 220), step('graze-1', 'lean', 120, 160)),
      block(16, 18, 'Bringing the flock in', step('graze-3', 'lean', 120, 160), step('fold-gate', 'lean', 120, 160)),
      block(18, 20, 'Shared supper', step(['kitchen-b2', 'kitchen-b3', 'kitchen-a3'], 'sit_eat', 230, 280, { scene: 'supper' }), step('yard-2', 'idle', 30)),
      block(20, 21, 'By the fold', step('fold-seat', 'sit', 240, 300)),
    ], lines: lines('shepherd', {
      hello: ['Hm. You walk like someone with nowhere to be. Sit, then.'], again: ["The sheep remember you. They didn't think much of you the first time either."], night: ["Listen. Hear that? Nothing. That's the best sound there is."],
      talk: ['Sixty years, I think. Nobody wrote it down.', 'I fought against Rome once, for about as long as it takes to eat an egg.', 'Sheep are not stupid. They know exactly who has the salt.', "They offered me a room. A room doesn't smell of weather.", ['I was young when Spartacus went through the south. A Thracian, like me. I stayed with the sheep. I still think about it.', { unheard: ['owner', 'lady', 'overseer', 'steward'] }], 'Rain in two days. My knee says so, and my knee has never been wrong about rain or mules.'],
      touch: ['Leave that. It belongs to someone.'], way: ["You're standing where I'm going."] }) },
    { id: 'doorkeeper', name: 'Syrus', role: 'Doorkeeper', free: false, height: 1.76, pace: 1.08, rooms: [], day: [
      block(22.3, 4.5, 'Asleep behind the door', sleep('bed-door')),
      block(4.5, 6, 'On watch at the door', step('stool-door', 'sit', 200, 260), step('entry', 'idle', 25, 35)),
      block(6, 7, 'Opening the front door', step('entry-in', 'idle', 20, 25, { door: ['front', true] }), step('entry-sweep', 'sweep', 80, 110), step('front-out', 'idle', 40)),
      block(7, 9, 'Letting in callers', step('entry', 'listen', 90, 120), step('front-out', 'idle', 50, 70), step('waiting-seat', 'sit', 30, 45)),
      block(9, 12, 'Minding the door', step('sweep-1', 'sweep', 80, 110), step('stool-door', 'sit', 130, 170), step('sweep-2', 'sweep', 80, 110), step('front-out-2', 'idle', 30, 50), step('entry', 'idle', 40, 60)),
      block(12, 13, 'Dozing', step('bed-door', 'sleep', 280)),
      block(13, 14.2, 'Waiting for the dinner guests', step('entry', 'idle', 70, 90, { scene: 'door' }), step('front-out', 'idle', 40, 60), step('stool-door', 'sit', 80, 110)),
      block(14.2, 15, 'Letting the guests in', step('front-out', 'idle', 110, 140), step('entry', 'idle', 60, 80)),
      block(15, 18, 'Minding the door', step('entry', 'idle', 110, 140, { scene: 'guards' }), step('stool-door', 'sit', 150, 200), step('entry', 'idle', 40, 60)),
      block(18, 20, 'Supper in the kitchen', step(['kitchen-b2', 'kitchen-b3', 'kitchen-a3'], 'sit_eat', 150, 190, { scene: 'supper' }), step('stool-door', 'sit', 100, 130), step('entry', 'idle', 40, 60)),
      block(20, 20.78, 'Letting the guests out', step('front-out', 'idle', 230, 240)),
      block(20.78, 21.15, 'Barring the door', step('entry', 'idle', 90, 110, { door: ['front', false], scene: 'gate' })),
      block(21.15, 22.3, 'On watch at the door', step('stool-door', 'sit', 240, 300), step('entry-in', 'idle', 25, 35)),
    ], lines: lines('doorkeeper', {
      hello: ['Stop there. Name? Ah, the guest with the letter. In you go. Right foot first. It is luckier.'], again: ['In, out, in, out. I should charge.', 'The guest again. Wipe your feet, I swept that.'], night: ["Who's there? Oh. You. Don't do that."], knock: ["Who is it? Wait. Wait. Oh, the guest. Quick, you're letting the night in.", 'Do you know what hour it is? Nor do I. That is what makes it late.'], unbar: ['Going out? In this? I will have to bar it behind you. Knock when you are sorry.'],
      talk: ['A doorkeeper sees faces and feet. Feet tell you more.', ['Six armed men on this estate, and they still need me to open the door.', { id: 'doorkeeper-talk-guards' }], "Green tunic, red belt. The mistress chose it. She says I look like a parrot. I've never seen a parrot.", ["My father was chained to the door he kept. In some houses they still do it. Here they only chain the dog. That's progress, the master says.", { unheard: free }], ["The third caller this morning wanted a loan. The fourth wanted the third one's money.", { hours: [9, 16] }], 'I can tell a man who is owed money by his knock. Softly. The worst ones are always polite.', ["I know everyone who comes in. I know everyone who goes out. I've never been past the milestone myself.", { unheard: free }]],
      touch: ['That leaves this house with a note from Theon, or it stays.'], way: ['Nobody stands in a doorway but me.'] }) },
    { id: 'watchman', name: 'Vibius', role: 'Night watchman', free: true, height: 1.75, pace: 1.12, rooms: [], avoid: hands, day: [
      block(21.32, 5.7, 'Walking the walls with Dento', ...NIGHT.map((id, i) => step(id, 'idle', i === 8 ? 40 : 18, i === 8 ? 40 : 18, { carry: 'lantern', pair: 'guard4', ...(id === 'front-out' ? { scene: 'shutter' } : {}) }))),
      block(5.7, 6.1, 'Chaining up the dog', step('dog-1', 'stoop', 6, 7, { carry: 'lantern' }), step('gate-in', 'idle', 60, 80, { carry: 'lantern' })),
      block(6.1, 12, 'Asleep after the night watch', sleep('bed-lodge')),
      block(12, 16, 'Walking the boundary and mending gear', step('yard-bench', 'sit_sew', 150, 190), step('round-1', 'lean', 40, 60), step('round-2', 'lean', 40, 60), step('yard-bench', 'sit_eat', 70, 90)),
      block(16, 18, 'At the farm gate', step('gate-out', 'lean', 160, 220), step('gate-in', 'lean', 90, 130)),
      block(18, 20.1, 'Lighting the lantern', step('wait-3', 'idle', 110, 140, { carry: 'lantern', scene: 'veterans' }), step('yard-1', 'idle', 30, 40, { carry: 'lantern' }), step('round-1', 'idle', 25, 35, { carry: 'lantern' }), step('gate-out', 'idle', 30, 40, { carry: 'lantern' })),
      block(20.1, 20.62, 'Waiting to light the guests home', step('yard-1', 'idle', 160, 170, { carry: 'lantern' })),
      block(20.62, 20.8, 'Lighting the guests to the gate', step('gate-out', 'idle', 60, 70, { carry: 'lantern' })),
      block(20.8, 21.14, 'A word at the door', step('entry-in', 'idle', 90, 110, { carry: 'lantern', scene: 'gate' })),
      block(21.14, 21.32, 'Letting the dog off the chain', step('dog-1', 'stoop', 6, 7, { carry: 'lantern' }), step('gate-in', 'idle', 20, 30, { carry: 'lantern' })),
    ], lines: lines('watchman', {
      hello: ["Vibius. I walk the walls. If you hear something at night, it's me. If you hear two things, shout."], again: ["All quiet. That's what they pay me for."], night: ['Hold still, let me see your face. All right. Go on.'], dog: ['Ferox! Leave it. That is the guest.', 'He does that to everyone. He did it to the moon last week.'], watch: ['First watch! All quiet.', 'Second watch! All quiet, but for the owls.', 'Third watch! All quiet.', 'Fourth watch! Nearly morning.'],
      talk: ["Eight years a soldier. Philippi. I was on the side that won. It didn't look like winning.", 'They gave my centurion a farm. It had a family on it. I took the money instead.', ["They pay me, see. The others here don't get paid. We don't talk about it. It's there, though, like a stone in a boot.", { unheard: free }], "Nights, you learn a house by its noises. That's the shutter. That's the cat. That's nobody.", "My wife's in the village. I sleep when she's awake. We're very happy.", "Thieves come for the wine, not the silver. You can't drink a lampstand."],
      touch: ["I'd put that down before Syrus sees you."], way: ['Step aside, friend.'] }) },
  ];

  const scene = (id: string, who: string[], ...said: [string, string][]): Scene => ({ id, who, lines: said.map(([by, text], i) => ({ id: `scene-${id}-${i + 1}`, by, text })) });
  const scenes: Scene[] = [
    scene('hair', ['lady', 'hairdresser'], ['lady', 'Tighter at the front. I have the accounts today. I want to look severe.'], ['hairdresser', 'You always look severe, domina.'], ['lady', 'Careful.'], ['hairdresser', "That's the pin, domina. Hold still."], ['lady', 'Did the girl from Gaul sleep? I heard she had been crying.'], ['hairdresser', "She slept. It was her mother's feast day."], ['lady', "Give her the blue shawl. The old one. And don't say it came from me."]),
    scene('unpin', ['lady', 'hairdresser'], ['lady', 'Gently. My head aches.'], ['hairdresser', 'Thirty-eight. Thirty-nine. There is one pin missing, domina.'], ['lady', 'It will be in the couch. It is always in the couch.'], ['hairdresser', 'Shall I leave the lamp?'], ['lady', "Leave it. And go to bed, Calliste. You've been up since before the birds."]),
    scene('callers', ['steward', 'owner'], ['steward', "Domine, the tenant from the lower mill. He hopes you'll be patient about the rent."], ['owner', 'Again? What is it this time?'], ['steward', 'His mule.'], ['owner', 'It was his mule in the spring.'], ['steward', 'A different mule, domine.'], ['owner', 'He may have until December. And Theon. Count his mules.']),
    scene('library', ['owner', 'steward'], ['owner', 'Where is the Theophrastus? The one on plants.'], ['steward', 'Second case, third shelf, domine. Behind the poet you said you never read.'], ['owner', "I don't read him. I look at him sometimes."], ['steward', 'Of course, domine.'], ['owner', 'And write to Rufus. Tell him his guest has arrived in one piece.']),
    scene('wool', ['lady', 'hairdresser'], ['hairdresser', 'Is it true that Octavia is going to Athens with Antony, domina?'], ['lady', 'So my sister writes. With the new baby and forty chests.'], ['hairdresser', 'Is she happy, do you think?'], ['lady', "She is useful. It isn't the same, but it can look very like it."], ['hairdresser', 'Your thread has broken, domina.'], ['lady', 'So it has.']),
    scene('squad', ['overseer', 'picker'], ['overseer', "Same rows as yesterday, then down to the lower ones. Cover your heads. I don't want anyone falling over."], ['picker', 'And water?'], ['overseer', "And water. I'm not a monster."], ['picker', 'Nobody said monster.'], ['overseer', 'Somebody said it. I have good ears.']),
    scene('vines', ['owner', 'overseer'], ['overseer', 'The upper rows are in, domine. We start on the lower ones after the noon rest.'], ['owner', 'Are they sweet?'], ['overseer', 'Sweet enough to bring every wasp in Latium.'], ['owner', 'How many jars?'], ['overseer', 'Sixty. If nobody falls asleep in the vat.'], ['owner', 'Has that happened?'], ['overseer', 'Not this year.']),
    scene('lunch', ['cook', 'hairdresser'], ['cook', "Eat. You're so thin the wind will carry you off, and then who'll carry my water?"], ['hairdresser', 'You said that yesterday.'], ['cook', "And yesterday you didn't eat."], ['hairdresser', "What's in this?"], ['cook', "Love. And yesterday's lentils."]),
    scene('evening', ['owner', 'lady'], ['lady', 'Will it hold, this peace?'], ['owner', 'It has held since the summer.'], ['lady', "That isn't what I asked."], ['owner', "No. I don't think it will."], ['lady', 'Then let us bring the children home while it does.']),
    scene('gate', ['doorkeeper', 'watchman'], ['doorkeeper', 'Anything out there?'], ['watchman', 'Foxes. A drunk. The same drunk as yesterday.'], ['doorkeeper', 'Did he sing?'], ['watchman', 'He has learned a second verse.'], ['doorkeeper', "Then I'm barring the door."]),
    scene('supper', ['cook', 'doorkeeper', 'shepherd', 'picker', 'overseer', 'hairdresser'], ['cook', "Sit, sit. There's enough. I measured it twice."], ['doorkeeper', 'What did they have up there?'], ['cook', "Chicken. You're having what the chicken would have eaten."], ['shepherd', "I've eaten worse and been glad of it."], ['picker', 'Tell the one about the wolf, Bithus.'], ['shepherd', "There was a wolf. It's dead. That's the one about the wolf."], ['doorkeeper', 'He tells it better every year.'], ['overseer', 'Early start tomorrow. Same as today.'], ['picker', "It's always the same as today."]),
  ];
  const kit = { step, sleep, block, lines }, farm = workers(kit), land = gardeners(kit), party = evening(kit), arms = guards(kit);
  return { people: [...people, ...farm.people, ...land.people, ...party.people, ...arms.people], spots, scenes: [...scenes, ...farm.scenes, ...land.scenes, ...party.scenes, ...arms.scenes] };
}
