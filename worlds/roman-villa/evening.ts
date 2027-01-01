import type { PersonDef, Scene, Spot, Step, Vec3, World } from '../../src/engine/schema.ts';
import type { Kit } from './workers.ts';

/**
 * The evening: neighbours who walk over for dinner, the musicians hired for it, the lamps, and the watch. Titus dines from the ninth hour until dusk; music and wine by lamplight follow in the painted hall, and the guests are lit home at the end of the first watch.
 */
const HX = 64, HZ = 33.5, E = 0, S = Math.PI / 2, W = Math.PI, N = -Math.PI / 2;

/** Lamps of a room: from when to when they burn if nobody sees to them earlier. Rooms not listed keep a light all night. */
export const evenings: NonNullable<World['evenings']> = ([
  ['atrium', 17.4, 6.4], ['dining', 17.6, 20.9], ['hall', 17.7, 21.2], ['library', 17.5, 20.9], ['baths', 17.3, 18.9], ['changing', 17.3, 18.9], ['loggia', 17.6, 21.6], ['lightcourt', 17.5, 21.6], ['kitchen', 17.2, 21.5], ['press', 17.3, 21.2], ['wineyard', 17.4, 21.2],
  ...[1, 2, 3, 4, 5, 6].map(k => [`cell${k}`, 17.4, 20.4 + k * .13] as [string, number, number]), ['overseer', 17.4, 21.3], ['farmkitchen', 17.3, 20.9], ['porch', 17.3, 21.1], ['owner', 17.6, 21.5], ['children', 17.6, 19], ['linen', 17.5, 20], ['household', 17.4, 21.5], ['waiting', 17.4, 22.3], ['weaving', 17.4, 19.5], ['steward', 17.6, 21.4],
  ['oxen', 17.4, 20.6], ['stable', 17.4, 20.7], ['tools', 17.4, 20.8], ['carts', 17.4, 20.5], ['hay', 17.4, 20.6], ['terrace', 17.6, 21.7], ['aviary', 17.6, 20.8], ['kitchengarden', 17.6, 20.6],
] as [string, number, number][]).map(([room, a, b]) => ({ room, hours: [a, b] }));

/** Lampstands one can put out or light: where the flame is. */
export const stands: NonNullable<World['stands']> = ([
  ['atrium', 7.58, 17.75], ['atrium', 19.88, 17.75], ['atrium', 7.58, 27.35], ['atrium', 19.88, 27.35], ['dining', 31.23, 37.35], ['dining', 40.93, 37.35], ['dining', 40.93, 32.85], ['dining', 31.23, 32.85],
  ['hall', 32.73, 44.1], ['hall', 40.93, 44.1], ['hall', 34.68, 38.9], ['hall', 38.98, 38.9], ['library', 15.05, 36.6], ['library', 15.05, 44], ['library', 6.55, 44], ['baths', 37.5, 6.6], ['baths', 33.5, 6.6],
] as [string, number, number][]).map(([room, x, z]) => ({ room, at: [HX + x, 1.36, HZ + z] as Vec3 }));

export const watchdog: NonNullable<World['watchdog']> = { with: 'watchman', home: [35.75, 51.5], yaw: .35, hours: [21.12, 5.75] };

export function eveningSpots(height: (x: number, z: number) => number): Spot[] {
  const h = (id: string, x: number, z: number, yaw: number, more: Partial<Spot> = {}): Spot => ({ id, at: [HX + x, 0, HZ + z], yaw, pose: 'stand', ...more }), out = (id: string, x: number, z: number, yaw: number, more: Partial<Spot> = {}): Spot => ({ id, at: [x, x > 30 ? 0 : height(x, z), z], yaw, pose: 'stand', ...more });
  const seat = (on: string, top: number): Spot => ({ id: on, on, at: [0, 0, 0], yaw: 0, pose: 'sit', top });
  return [
    // where the road leaves the estate
    out('away-1', -6.3, 58.4, W, { away: true }), out('away-2', -6.5, 59.4, W, { away: true }), out('away-3', -6.2, 60.3, W, { away: true }), out('away-4', -5.2, 58.2, W, { away: true }), out('away-5', -5, 59.8, W, { away: true }),
    // the welcome by the pool, and the goodbye at the door
    h('greet-1', 8.2, 21.6, E), h('greet-2', 8.1, 22.9, E), h('greet-host', 9.9, 22.1, W), h('look-1', 13.4, 18.4, N), h('look-2', 15.2, 18.6, N), h('bye-1', 1.5, 22.2, E), h('bye-2', 1.7, 23.3, E), h('bye-host', 3.4, 22.3, W), h('bye-lady', 3.7, 23.4, W), h('pay', 30.6, 29.6, N), h('paid-1', 30.1, 28.1, 1.3), h('paid-2', 31.1, 27.9, 1.8),
    // dinner: the women's chairs at the open end, and where the jug goes round
    seat('chair-dine-1', .45), seat('chair-dine-2', .45), h('dine-pour', 37.6, 35.15, W), h('dine-lamp-2', 40.4, 33.3, 0),
    // the hall: chairs in a half round, and the players before the window
    seat('chair-hall-4', .45), seat('chair-hall-5', .5), h('play-1', 38.05, 43.4, -1.95), h('play-2', 39.35, 43.1, -2.3), h('hall-jug', 33.3, 40.2, E), h('hall-pour-1', 36.2, 41.75, W), h('hall-pour-2', 37.1, 41, -2.2), h('hall-pour-3', 38.5, 40.75, -1.3), h('hall-lamp-2', 34.7, 39.55, N), h('hall-leave', 34, 42.6, E),
    out('wait-1', 61.3, 58.9, W), out('wait-2', 59.6, 57.9, .5), out('wait-3', 59.4, 59.3, -.3), out('dog-1', 36.9, 52.5, -2.42),
  ];
}

export function evening({ step, block, lines }: Kit): { people: PersonDef[]; scenes: Scene[] } {
  const avoid = ['owner', 'lady', 'library', 'tablinum', 'baths', 'changing'], hired = ['tablinum', 'library', 'owner', 'lady', 'baths', 'changing', 'dining'], gone = (at: string) => step(at, 'idle', 900), house = ['owner', 'lady'];
  const play = (at: string, what: string, more: Partial<Step> = {}) => step(at, what, 84, 84, { scene: 'music', ...more }), rests = (at: string, a: number) => step(at, 'listen', a, a, { scene: 'music' });
  const people: PersonDef[] = [
    { id: 'neighbour', name: 'Fadius Rullus', role: 'Neighbour, dinner guest', free: true, guest: true, height: 1.70, pace: 1.02, rooms: [], avoid, day: [
      block(20.6, 14.15, 'At home, across the stream', gone('away-1')),
      block(14.15, 15, 'Arriving for dinner', step('greet-1', 'listen', 75, 95, { scene: 'arrival' }), step('look-1', 'idle', 30, 40), step('garden-2', 'idle', 30, 40)),
      block(15, 18, 'At dinner', step('couch-2', 'recline', 30, 40, { scene: 'dinner' }), step('couch-2', 'recline_eat', 60, 90, { scene: 'dinner' }), step('couch-2', 'recline_drink', 30, 40, { scene: 'dinner' }), step('couch-2', 'recline_talk', 50, 80, { scene: 'dinner' })),
      block(18, 20.15, 'Wine and music', step('chair-hall-4', 'sit', 70, 100, { scene: 'music' }), step('chair-hall-4', 'sit_drink', 25, 35, { scene: 'music' }), step('chair-hall-4', 'sit_talk', 40, 60, { scene: 'music' })),
      block(20.15, 20.6, 'Saying goodnight', step('bye-1', 'listen', 120, 140, { scene: 'farewell' })),
    ], lines: lines('neighbour', {
      hello: ["Another guest! Good. I was afraid it would be only us and the poetry. Fadius Rullus. We're across the stream."], again: ['Still on your feet? The food walks here, you know. You only have to lie there.'],
      talk: [['He has a lion in there. A whole lion. I bought a fishpond, and now I am a man with a fishpond.', { id: 'neighbour-talk-lion' }], "I'll save you wondering. Yes, that Rullus. Fish sauce. My father started with one cart.", "The land came up at auction, after the lists. Somebody was going to buy it. I ask myself about it, and that's what I answer.", 'He has an aviary. Did you see it? I priced one. You could feed a legion on what those thrushes eat.', "I'm putting in a fishpond. Everybody has a fishpond. I don't even like fish. I've smelled enough of it.", ["You're from Rome? What are they saying about Antony? No, don't tell me. I'd only repeat it.", { unheard: house }]],
      seat: ["That's it, lie down. Nobody in Rome ever settled anything sitting up."], way: ['After you. No? Then after me.'], touch: ["That's worth more than it looks. Everything here is."] }) },
    { id: 'neighbourwife', name: 'Cluvia', role: 'Fadius’s wife, dinner guest', free: true, guest: true, height: 1.59, pace: 1.02, rooms: [], avoid, day: [
      block(20.6, 14.15, 'At home, across the stream', gone('away-2')),
      block(14.15, 15, 'Arriving for dinner', step('greet-2', 'listen', 75, 95, { scene: 'arrival' }), step('look-2', 'idle', 40, 50), step('garden-4', 'idle', 30, 40)),
      block(15, 18, 'At dinner', step('chair-dine-2', 'sit', 50, 70, { scene: 'dinner' }), step('chair-dine-2', 'sit_eat', 50, 70, { scene: 'dinner' }), step('chair-dine-2', 'sit_drink', 25, 30, { scene: 'dinner' }), step('chair-dine-2', 'sit_talk', 40, 60, { scene: 'dinner' })),
      block(18, 20.15, 'Wine and music', step('chair-hall-3', 'sit', 80, 110, { scene: 'music' }), step('chair-hall-3', 'sit_drink', 25, 30, { scene: 'music' })),
      block(20.15, 20.6, 'Saying goodnight', step('bye-2', 'listen', 120, 140, { scene: 'farewell' })),
    ], lines: lines('neighbourwife', {
      hello: ["Oh, salve. I'm Cluvia. I'm told you came with a letter. I came with a husband."], again: ['You walk about so freely. I keep counting how many rooms you see that I never will.'],
      talk: ['I was sixteen, and he was very kind about it. He still is. It takes up a great deal of room, his kindness.', "I like coming here. Herennia says what she thinks and nobody dies of it.", ['The people who had our house left their children\'s heights marked on a door post. He wants it painted. I keep forgetting to call the painter.', { unheard: ['neighbour', 'owner'] }], "Look at the hall while the lamps are lit. The painted women seem to breathe. It's the only company in the valley my own age."],
      seat: ['Oh good. Now I am not the only one sitting still.'], way: ['Forgive me, I was looking up.'] }) },
    { id: 'lyrist', name: 'Eutychis', role: 'Lyre player, hired for the evening', free: true, guest: true, height: 1.63, pace: 1.1, rooms: [], avoid: hired, day: [
      block(20.5, 16.05, 'On the road', gone('away-4')),
      block(16.05, 17.55, 'Eating before the work', step(['kitchen-a1', 'kitchen-a2'], 'sit_eat', 110, 130, { scene: 'hired' }), step(['kitchen-a1', 'kitchen-a2'], 'sit', 90, 120, { scene: 'hired' })),
      block(17.55, 20.15, 'Playing in the painted hall', rests('play-1', 22), play('play-1', 'play_lyre'), rests('play-1', 36)),
      block(20.15, 20.5, 'Being paid', step('paid-1', 'listen', 40, 60, { scene: 'pay' }), step('front-out-2', 'idle', 30, 40)),
    ], lines: lines('lyrist', {
      hello: ["Salve. If you have a request, I know eleven sad ones and two that aren't."], again: ['Come and stand by the window. The sound is better, and so is the air.'],
      talk: ["I'm a freedwoman, yes. My teacher owned me. She sold me to myself, on terms. I play for me now, and a little still for her.", 'We walked from Lanuvium. It is always further with a lyre.', 'They stop listening after the second cup. That is when I play the good ones.', 'The strings are gut. They go flat in the damp, and so do I.'], way: ['Mind the strings, please.'] }) },
    { id: 'piper', name: 'Hyllus', role: 'Pipe player, hired for the evening', free: true, guest: true, height: 1.69, pace: 1.1, rooms: [], avoid: hired, day: [
      block(20.5, 16.05, 'On the road', gone('away-5')),
      block(16.05, 17.55, 'Eating before the work', step(['kitchen-a2', 'kitchen-a3', 'kitchen-a1'], 'sit_eat', 120, 140, { scene: 'hired' }), step(['kitchen-a2', 'kitchen-a3', 'kitchen-a1'], 'sit', 80, 110, { scene: 'hired' })),
      block(17.55, 20.15, 'Playing in the painted hall', step('play-2', 'play_pipes', 400, 400, { scene: 'music', along: 'lyrist' })),
      block(20.15, 20.5, 'Being paid', step('paid-2', 'listen', 40, 60, { scene: 'pay' }), step('wait-3', 'idle', 30, 40)),
    ], lines: lines('piper', {
      hello: ["Two pipes, one mouth, no conversation. That's the trade."], again: ['Is there more of that bread? For the lungs.'],
      talk: ['You breathe in through the nose while the cheeks do the work. It takes a year to learn and a whole life to be thanked for.', "They want us at weddings and at funerals. It's mostly the same tunes. You change the speed.", "The strap? It holds the cheeks in. It's not pretty. Nobody hires me for pretty."], way: ['Coming through. Fragile. The pipes, not me.'] }) },
    { id: 'escort', name: 'Bassus', role: 'Fadius’s bodyguard, once a gladiator', free: true, guest: true, height: 1.82, pace: 1.02, rooms: [], avoid: [...hired, 'atrium', 'hall'], day: [
      block(20.6, 14.15, 'At home, across the stream', gone('away-3')),
      block(14.15, 15, 'Seeing them to the door', step('wait-1', 'idle', 90, 120)),
      block(15, 16.6, 'Waiting at the door', step('entry-sweep', 'idle', 110, 140, { scene: 'guards' }), step('waiting-seat', 'sit', 140, 180), step('front-out-2', 'lean', 60, 80)),
      block(16.6, 17.6, 'Fed in the kitchen', step(['kitchen-b1', 'kitchen-b2'], 'sit_eat', 130, 160, { scene: 'hired' })),
      block(17.6, 20.1, 'Waiting in the yard', step('wait-2', 'idle', 120, 150, { scene: 'veterans' }), step('front-out-2', 'lean', 90, 120), step('waiting-seat', 'sit', 100, 140)),
      block(20.1, 20.6, 'Lighting them home', step('wait-1', 'idle', 90, 110, { carry: 'lantern' })),
    ], lines: lines('escort', {
      hello: ["Don't mind me. I'm furniture. I stand where I'm put, and I look heavy."], again: ['Still nobody trying to kill him. Dull work. I like it dull.'], night: ["Easy. You walk loud. That's good. It's the quiet ones."],
      talk: ['Fourteen fights. Capua, mostly. You learn to breathe, and you learn to fall down so that people like you.', "They gave me the wooden sword and I didn't know what to do with my hands. So now I carry a lantern.", "People think you'd hate it. Some days the whole town knew my name. The rest of the time I was meat with a schedule.", 'Barley and beans. Three times a day, for six years. I still dream about cheese.'], way: ['Go round. I take a while to move.'] }) },
  ];
  /** `~` before a line: a silence first. `*`: only after a piece of music. An id keeps a voice that was recorded for an earlier version. */
  type Said = [by: string, text: string, id?: string];
  const scene = (id: string, who: string[], ...said: Said[]): Scene => ({ id, who, ...(id === 'music' ? { hours: [18, 20.2] as [number, number] } : {}), lines: said.map(([by, text, was], i) => { const m = /^(~+|\*)?\s*(.*)$/s.exec(text)!, l: Scene['lines'][number] = { id: was ?? `scene-${id}-${i + 1}`, by, text: m[2] }; if (m[1] === '*') l.piece = true; else if (m[1]) l.wait = m[1].length * 14; return l; }) });
  const scenes: Scene[] = [
    scene('arrival', ['owner', 'neighbour', 'neighbourwife'], ['owner', 'Fadius. Cluvia. You walked!'], ['neighbour', "It's four hundred paces. We counted."], ['neighbourwife', 'Four hundred and twelve. He stopped counting at the stream.'], ['owner', 'Come through. My wife is still being made taller.'], ['neighbour', "That's new, that wall. What does a man pay for a wall like that?"], ['owner', 'More than for the wall behind it.']),
    scene('door', ['doorkeeper', 'steward'], ['doorkeeper', "Who's expected tonight?"], ['steward', 'The Rulli, from across the stream. And two musicians.', 'scene-door-5'], ['doorkeeper', 'The fish sauce?', 'scene-door-6'], ['steward', 'We do not say the fish sauce, Syrus.', 'scene-door-7'], ['doorkeeper', 'Everybody says the fish sauce.', 'scene-door-8']),
    scene('dinner', ['owner', 'lady', 'steward', 'neighbour', 'neighbourwife'],
      ['owner', 'Come in, come in. The middle couch is yours. Theon, wine for our guest.', 'scene-dinner-1'], ['lady', "Three parts water. It's still daylight.", 'scene-dinner-2'], ['owner', "Two parts. It's the harvest.", 'scene-dinner-3'], ['neighbour', 'Water. I crossed a whole stream of water to get here.', 'scene-dinner-13'],
      ['lady', "~You won't lie down, Cluvia? There is room.", 'scene-dinner-14'], ['neighbourwife', 'My husband has read that wives used to sit at dinner. So I sit.', 'scene-dinner-15'], ['neighbour', "It's in all the old books.", 'scene-dinner-16'], ['lady', "Then I'll sit too, and keep the old books company.", 'scene-dinner-17'],
      ['lady', '~My sister writes that bread has halved in price since the treaty.', 'scene-dinner-4'], ['owner', 'Then the city will cheer for peace until somebody offers it a war.', 'scene-dinner-5'], ['neighbour', "The war was good to some of us. I don't pretend. My land came cheap.", 'scene-dinner-18'], ['owner', 'It came from the Safinii. I used to eat there.', 'scene-dinner-19'], ['neighbour', 'Then you know how they kept the fences.', 'scene-dinner-20'], ['neighbour', "They get a quarter back, the treaty says. A quarter of what? I've planted it.", 'scene-dinner-24'], ['neighbourwife', '~The olives are lovely.', 'scene-dinner-21'],
      ['steward', '~The chicken, domine. Hilarus asks you to notice the olives.', 'scene-dinner-6'], ['owner', 'Tell him I have noticed the olives.', 'scene-dinner-7'], ['lady', "Tell him they're very good, Theon.", 'scene-dinner-8'],
      ['owner', '~~My father never lay down to dinner until the last cart was in. He sat on a bench and ate bread.', 'scene-dinner-9'], ['lady', 'Your father also never washed.', 'scene-dinner-10'], ['neighbour', 'Mine sold fish sauce off a cart. There. Now nobody has to be careful.', 'scene-dinner-22'], ['lady', 'We have thirty jars of it, Fadius. It is very good fish sauce.', 'scene-dinner-23'],
      ['owner', '~~Bene nobis. To the harvest.', 'scene-dinner-11'], ['lady', 'And to a dry week to finish it.', 'scene-dinner-12']),
    scene('hired', ['lyrist', 'piper', 'escort'], ['piper', 'Do they pay tonight, or do they pay "soon"?'], ['lyrist', 'Tonight. I asked the steward, not the master.'], ['escort', 'Clever.'], ['piper', '~What do they want to hear?'], ['lyrist', 'He wants something Greek. She wants something short.'], ['escort', 'Mine will want something he can clap to.']),
    scene('guards', ['doorkeeper', 'escort'], ['doorkeeper', "You're a size. What were you before?"], ['escort', 'Fourteen fights. I won nine.'], ['doorkeeper', 'And the other five?'], ['escort', 'They liked me. If they like you, you can lose and still walk out.'], ['doorkeeper', '~And now you stand next to a door.'], ['escort', 'So do you.'], ['doorkeeper', 'Yes. But I never had a crowd.']),
    scene('veterans', ['watchman', 'escort'], ['watchman', 'Philippi. Fourth legion.'], ['escort', 'Capua. Second on the bill.'], ['watchman', 'Did you ever hate the other fellow?'], ['escort', 'Never. We shared a cell, some of us. You?'], ['watchman', '~They were all Romans. That was the trouble.']),
    scene('music', ['owner', 'lady', 'neighbour', 'neighbourwife', 'hairdresser', 'lyrist', 'piper'],
      ['owner', 'Something from the east, Eutychis. My wife likes the sad ones.'], ['lady', 'I like the short ones.'],
      ['neighbour', '*Where do you find them? Mine plays like a gate.'], ['neighbourwife', 'He plays what you ask him for, Fadius.'], ['owner', 'They say Antony had this every evening, in Alexandria.'], ['lady', 'And every morning.'],
      ['neighbour', '*That girl with the jug. Is the hair her work? What would you take for her?'], ['lady', "~She isn't for sale."], ['neighbour', 'Come, everything is. Say eight thousand.'], ['lady', 'Then I will say it more slowly. No.'], ['owner', 'Your cup is empty, Fadius.'], ['neighbourwife', '~What a pretty lamp.'],
      ['owner', '*That one my father used to whistle. Badly, to the oxen.'], ['neighbour', 'And the oxen? Did they clap?'], ['lady', 'They were very well brought up.'],
      ['neighbourwife', '*One more, please. The first one again.']),
    scene('pay', ['steward', 'lyrist', 'piper'], ['steward', 'As agreed. There is straw in the cart shed, and bread for the morning.'], ['lyrist', 'You counted it twice.'], ['steward', 'Three times. It is not you I doubt. It is me, at this hour.'], ['piper', 'Same time after the vintage?'], ['steward', 'If there is anything left to celebrate with.']),
    scene('farewell', ['owner', 'lady', 'neighbour', 'neighbourwife'], ['neighbour', "Now you must come to us. I'm putting in a fishpond."], ['owner', 'So I hear. So does the stream.'], ['neighbourwife', 'Thank you for sitting with me.'], ['lady', 'Come in the morning next time. Without the men. We can lie down.'], ['owner', 'Vibius will light you as far as the gate.']),
    scene('price', ['cook', 'hairdresser'], ['cook', "You're as white as my flour. Sit."], ['hairdresser', 'He asked what she would take for me. I was holding the jug.'], ['cook', 'And?'], ['hairdresser', 'She said no.'], ['cook', 'Well, then.'], ['hairdresser', '~She could have said yes. It takes the same time to say.'], ['cook', '~Eat something.']),
  ];
  return { people, scenes };
}
