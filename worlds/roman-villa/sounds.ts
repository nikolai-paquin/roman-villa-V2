import type { SoundPlan } from '../../src/engine/sounds.ts';

const HEARTH = [90.9, .9, 38.6] as const;
/** What is to be heard on the estate, where and when. The animals call for themselves, and people's work sounds where they are at it. Hours are the villa's own. */
export const sounds: SoundPlan = {
  // ---- what lies underfoot. The first that fits counts; rooms go by their floors.
  floors: { '#e6dfd0': 'stone', '#b9775a': 'stone', '#cfc3a8': 'stone', '#dccca2': 'gravel', '#8a9c50': 'gravel', '#c2a676': 'earth' },
  ground: [
    { rect: [110, 30, 34, 50], on: 'gravel' }, { rect: [148, 30, 44, 52], on: 'earth' }, { rect: [-10, 53, 45, 8], on: 'gravel' }, { rect: [30, 29, 35, 50], on: 'earth' }, { rect: [8, 13, 14, 14], on: 'earth' }, { rect: [-8, 33, 34, 18], on: 'earth' },
  ], elsewhere: 'grass',
  // ---- the air: how much of each, by the hour
  air: [
    { id: 'air-dawn', hours: [[4.6, 0], [5.4, 1], [7.4, 1], [8.6, 0]] },
    { id: 'air-day', hours: [[7, 0], [8.4, 1], [17, 1], [18.2, 0]], home: [100, 56, 70] },
    { id: 'air-land', hours: [[7, 0], [8.4, 1], [17, 1], [18.2, 0]], away: [100, 56, 70] },
    { id: 'air-night', hours: [[17.6, 0], [18.9, 1], [28.4, 1], [29.4, 0]] },
    { id: 'air-wind', hours: [[0, .35], [12, .55], [15, .7], [20, .4], [24, .35]] },
  ],
  /** Rooms that stand open to the sky or the garden, so that the air comes in. */
  airy: { peristyle: .8, loggia: .95, atrium: .45, tablinum: .4, porch: .95, carts: .9, stable: .7, oxen: .7, tools: .8, hay: .7, gate: .95, press: .4, stairs: 1, hall: .4 },
  // ---- what never stops
  steady: [
    { id: 'fountain', at: [124.3, 1, 56], loud: .8, reach: 26 }, { id: 'trickle', at: [77.7, .2, 56], loud: .4, reach: 11 }, { id: 'trickle', at: [99.3, .4, 56], loud: .45, reach: 13 },
    { id: 'hearth', at: HEARTH, loud: .55, reach: 11, hours: [4.6, 21.5] }, { id: 'hearth', at: [60.7, .8, 34.6], loud: .4, reach: 9, hours: [4.6, 20.8] }, { id: 'furnace', at: [97.4, .8, 42], loud: .75, reach: 12, hours: [5, 17.5] },
    { id: 'flies-stable', at: [38, 1.2, 75], loud: .4, reach: 11, hours: [7, 18] }, { id: 'flies-stable', at: [32.2, 1.2, 64], loud: .35, reach: 9, hours: [7, 18] },
    { id: 'must', at: [84, .4, 39], loud: .3, reach: 9 },
  ],
  // ---- now and then
  calls: [
    { id: 'cock', at: [50, 1, 68], hours: [4.3, 7], every: [14, 40], loud: .9, reach: 90 }, { id: 'cock', at: [50, 1, 68], hours: [7, 15], every: [90, 260], loud: .7, reach: 70 },
    { id: 'hen', at: 'hens', hours: [6.2, 17.8], every: [4, 14], loud: .4, reach: 22 }, { id: 'ox', at: [32.2, 1.2, 64], hours: [5, 20], every: [50, 150], loud: .7, reach: 45 }, { id: 'mule', at: [39.4, 1.5, 76], hours: [5, 20], every: [70, 200], loud: .6, reach: 40 },
    { id: 'owl', at: [164, 9, 92], hours: [19, 28.6], every: [18, 60], loud: .8, reach: 130 }, { id: 'owl', at: [128, 6, 14], hours: [20, 28], every: [40, 120], loud: .7, reach: 110 }, { id: 'sheepbell', at: 'flock', hours: [0, 24], every: [3, 12], loud: .35, reach: 34 }, { id: 'goat', at: 'flock', hours: [6, 18.5], every: [25, 80], loud: .5, reach: 45 },
    { id: 'creak', at: [82, 3, 64], hours: [20, 29], every: [40, 130], loud: .3, reach: 16 }, { id: 'creak', at: [71, 3, 40], hours: [6, 17], every: [30, 90], loud: .35, reach: 14 },
  ],
  // ---- work: by movement, wherever someone is at it
  work: {
    sweep: ['sweep', .5, 13], rake: ['rake', .5, 15], hoe: ['hoe', .55, 16], clip: ['shears', .4, 11], stir: ['stir', .35, 8], knead: ['knead', .5, 11], table_work: ['chop', .55, 12], grind: ['mill', .6, 13], wipe: ['brush', .3, 7], winch: ['press', .8, 18], tread: ['tread', .6, 13], fill: ['must', .5, 10], feed: ['feed-birds', .4, 9], sit_write: ['stylus', .22, 4], tally: ['stylus', .16, 3.5], recline_eat: ['eating', .4, 9], sit_eat: ['eating', .35, 9], fork: ['rake', .3, 10], tend: ['hearth', .3, 7],
  },
  /** Single sounds in time with a movement: which, how loud, how far, and the seconds between. */
  beats: { cut: ['pick', .35, 8, 2.4], pick: ['pick', .25, 6, 3], tip: ['grapes', .8, 18, 5], stow: ['drop-pot', .4, 10, 5], load: ['drop-soft', .5, 12, 5], dress_hair: ['cloth', .15, 4, 5], pour: ['pour', .5, 8, 5], water: ['splash', .3, 9, 4] },
  company: { id: 'murmur', loud: .5, reach: 26, least: 3 },
  music: { by: 'lyrist', with: 'piper', pieces: ['music-1', 'music-2', 'music-3'], long: 84, loud: .85, reach: 60 },
  // ---- things: what they are made of, by name
  made: [['basket|bread|loaf|cushion|grapes|pear|egg|olive|cloak|tunic|sack|scroll|toy', 'soft'], ['lamp|cup|silver|bronze|pan|knife|ladle|mirror|bucket|iron', 'metal'], ['jar|jug|pot|bowl|dish|plate|amphora|crock|vase|tile', 'pot'], ['.', 'wood']],
};
