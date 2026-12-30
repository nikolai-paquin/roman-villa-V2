/**
 * The six who bring in the vintage: their places, their days and their words. The work lists come from harvest.ts.
 * Sources: Cato on the farm staff, the vilica's duties and selling off the old; Varro and Columella on oxen, hens and treading; Settefinestre for the rooms.
 */
import type { Block, Line, PersonDef, Scene, Spot, Step } from '../../src/engine/schema.ts';
import { inGranary, list, work } from './harvest.ts';

const HX = 64, HZ = 33.5, E = 0, S = Math.PI / 2, W = Math.PI, N = -Math.PI / 2;
export interface Kit { step: (at: string | string[], what: string, a: number, b?: number, more?: Partial<Step>) => Step; sleep: (at: string | string[]) => Step; block: (from: number, to: number, what: string, ...steps: Step[]) => Block; lines: (id: string, all: Partial<Record<Line['when'], (string | [string, Partial<Line>])[]>>) => Line[] }

export function workerSpots(height: (x: number, z: number) => number): Spot[] {
  const at = (id: string, x: number, z: number, yaw: number, y = 0): Spot => ({ id, at: [x, y, z], yaw, pose: 'stand' });
  return [
    ...[46.45, 47.2, 47.95, 54.72, 55.47, 56.22, 58.8, 59.55, 60.3].map((x, k): Spot => ({ id: `porch-${k + 1}`, at: [x, 0, 38.64], yaw: S, pose: 'sit', top: .45 })),
    at('yard-3', 53.4, 55.4, E), at('yard-4', 52.8, 56.4, E), at('yard-5', 54.2, 58.8, -.35), at('yard-6', 53.2, 58, -.2),
    at('hay-fork', 42.2, 46.2, W), at('dung-fork', 43, 68.1, S), at('stable-fork', 32.8, 74.9, S), at('hens', 51.4, 66.3, S), at('coop', 52, 68.8, S), at('well', 56.4, 62.3, S),
    at('farm-hearth', 60.68, 35.46, N), at('farm-table', 62.76, 35.2, N), at('mill', 62.68, 36.75, E), at('farm-shelf', 57.6, 34.95, N), at('porch-end', 57.6, 39.4, S),
    { ...at('kitchen-end', HX + 26.95, HZ + 5.6, E) }, at('rowend', 166.9, 78.7, 2.7, height(166.9, 78.7)), at('wash', 59.7, 62.3, S), at('drying-1', 45.2, 45.1, S), at('drying-2', 48.2, 45.4, S), at('washing', 46.6, 49.4, N), at('washing-2', 48.2, 49.4, N), at('sweep-1', 60.6, 56.2, W), at('sweep-2', 58.8, 51.6, 2.5), at('pitch-1', 40.55, 63.7, W), at('pitch-2', 39.5, 62.55, S), at('store-1', ...inGranary(3.3, 3.9), S, .1), at('store-2', ...inGranary(-2.6, 2.3), S, .1), at('store-3', ...inGranary(7.2, 3.2), S, .1), at('wash-2', 61.4, 62.3, S),
  ];
}

export function workers({ step, sleep, block, lines }: Kit): { people: PersonDef[]; scenes: Scene[] } {
  const free = ['owner', 'lady'], boss = ['owner', 'lady', 'overseer', 'steward'], avoid = ['atrium', 'tablinum', 'dining', 'hall', 'library', 'owner', 'lady', 'baths', 'changing'], pass = { else: true } as const;
  const porch = Array.from({ length: 9 }, (_, i) => `porch-${i + 1}`), supper = (a: number, b: number) => step(porch, 'sit_eat', a, b, { scene: 'porch' }), bread = () => step(porch, 'sit_eat', 130, 170, { scene: 'bread' });
  const w = work, two = [w.tipGrapes, w.basketBack], treading = [...two, { ...w.tread, scene: 'treading' }, w.basketDown, { ...w.basketOff, when: [['tank', 'under', 40]] as Step['when'] }, w.wait];
  const people: PersonDef[] = [
    { id: 'carter', name: 'Ampliatus', role: 'Carter', free: false, height: 1.69, pace: 1.1, rooms: [], avoid, day: [
      block(20.6, 5, 'Asleep', sleep('bed-cell2')),
      block(5, 6.2, 'Feeding the oxen', step('hay-fork', 'fork', 70, 90), step('oxen-1', 'idle', 50, 70), step('yard-trough', 'idle', 30, 40)),
      list(6.2, 17.2, 'Bringing in the grapes', ...two, w.onToPress, w.onToVines, w.toPress, w.toPressLate, w.toVines, w.loadCart, w.basketOff, w.basketDown, w.wait, step(porch, 'sit_eat', 110, 150, { ...pass, hours: [11, 13], stop: 'press' }), step('cart-side', 'idle', 25, 40, pass), step('yard-trough', 'idle', 25, 40, { ...pass, stop: 'press' })),
      block(17.2, 18.3, 'Unyoking the oxen', step('oxen-1', 'idle', 60, 80), step('hay-fork', 'fork', 50, 70), step('stable-1', 'idle', 30, 40)),
      block(18.3, 20.6, 'Supper on the porch', supper(180, 230), step(porch, 'sit_talk', 90, 130, { scene: 'porch' }), step('oxen-1', 'idle', 30, 40, { carry: 'lantern' })),
    ], lines: lines('carter', {
      hello: ["Mind the back feet. They don't kick, they lean. Leaning is worse."], again: ['Still on foot? You could have had a ride.'], night: ["I'm only looking in on them. They sleep better."],
      talk: ["That one's Celer. It means swift. That one's Tardus. Slow. It's a joke. They're both slow.", ["The overseer says faster. You tell an ox faster. I'll watch.", { unheard: ['overseer'] }], 'Three times a day to the vines and back. I have walked to Athens by now, without ever leaving the farm.', ["When an ox gets old they sell him for the hide. I try not to think about it. I'm forty-seven.", { unheard: boss }], 'You never hit them on the face. A beast that has been hit remembers your hand. So does everyone.'],
      way: ['Whoa, whoa! In front of a loaded cart, friend? Really?'] }) },
    { id: 'treader1', name: 'Felix', role: 'Grape treader', free: false, height: 1.70, pace: 1.2, rooms: [], avoid, day: [
      block(20.8, 5.4, 'Asleep', sleep('bed-cell3')),
      block(5.4, 6, 'Waking, and washing his feet', step('wash', 'idle', 50, 70)),
      block(6, 6.6, 'Hearing the day’s work', step(['yard-3', 'yard-4'], 'listen', 90, 120)),
      list(6.6, 11, 'Treading the grapes', ...treading, step(['press-rest-2', 'press-rest-1'], 'idle', 25, 40, pass)), block(11, 12, 'Bread on the porch', bread(), step(porch, 'sit', 90, 120)),
      list(12, 16.8, 'Treading the grapes', ...treading, step(['press-rest-2', 'press-rest-1'], 'idle', 25, 40, pass)),
      block(16.8, 18.2, 'Washing off the juice', step('wash', 'idle', 90, 120), step('hens', 'idle', 30, 40), step('yard-3', 'idle', 30, 40)),
      block(18.2, 20.8, 'Supper on the porch', supper(160, 200), step(porch, 'sit_talk', 120, 160, { scene: 'porch' })),
    ], lines: lines('treader1', {
      hello: ["Salve! Don't shake my hand. It sticks."], again: ['Come to have a go? Your feet are too clean.'], night: ['I heard the owl again. Dama says it means nothing. He said it very quickly.'],
      talk: ['Felix. It means lucky. The dealer thought it would raise the price.', "You keep moving or your feet go numb. That's all there is to it. That, and don't slip.", "There's a girl at the lower mill. She waved. It might have been a fly.", ["If I save what the guests give me, I could buy myself in, oh, thirty years. Dama did the sum.", { unheard: boss }], "Stay out of the vat room once the juice starts working. The air goes bad down there. A man at Rufus's farm just lay down and didn't get up."],
      way: ['Careful, careful! Full basket!'] }) },
    { id: 'treader2', name: 'Dama', role: 'Grape treader', free: false, height: 1.73, pace: 1.12, rooms: [], avoid, day: [
      block(20.6, 5.3, 'Asleep', sleep('bed-cell3b')),
      block(5.3, 6, 'Waking, and washing his feet', step('wash-2', 'idle', 50, 70)),
      block(6, 6.6, 'Hearing the day’s work', step(['yard-4', 'yard-3'], 'listen', 90, 120)),
      list(6.6, 11, 'Treading the grapes', ...treading, step(['press-rest-1', 'press-rest-2'], 'idle', 25, 40, pass)), block(11, 12, 'Bread on the porch', bread(), step(porch, 'sit', 90, 120)),
      list(12, 16.8, 'Treading the grapes', ...treading, step(['press-rest-1', 'press-rest-2'], 'idle', 25, 40, pass)),
      block(16.8, 18.2, 'Washing off the juice', step('wash-2', 'idle', 90, 120), step('porch-end', 'lean', 60, 90)),
      block(18.2, 20.6, 'Supper on the porch', supper(160, 200), step(porch, 'sit', 120, 160, { scene: 'porch' })),
    ], lines: lines('treader2', {
      hello: ['Peace to you. Watch the step. It is slippery where we walk.'], again: ["You came back to watch other people's feet. This is a strange country."], night: ['I count the stars. They are the same ones. That is a kindness, or a joke.'],
      talk: ['My father had vines, near Apamea. We trod them ourselves, with drums. Here they hold a rope and think about Rome.', ['They call me Dama because the clerk could not spell my name. Ask me what it is. No. Not here.', { unheard: boss }], 'Two sacks of grain my uncle owed. That is all. You would be surprised how small the reason is.', 'The pulp goes under the beam, then water on the skins, and that is our wine. We get the third washing of everything.', 'Felix sings. I put up with it. If he stopped I would worry.'],
      way: ['After you. No? Then after me.'] }) },
    { id: 'presser1', name: 'Stichus', role: 'Press hand', free: false, height: 1.78, pace: 1.18, rooms: [], avoid, day: [
      block(20.8, 5.2, 'Asleep', sleep('bed-cell4')),
      block(5.2, 6, 'Waking', step('wash', 'idle', 30, 40), step('dung-fork', 'fork', 60, 80)),
      block(6, 6.4, 'Hearing the day’s work', step(['yard-5', 'yard-6'], 'listen', 80, 100)),
      list(6.4, 11.2, 'Carrying and pressing', ...two, w.skins, w.fillBed1, w.fillBed2, w.pour1, w.pour2, w.basketOff, w.clear1, w.clear2, w.press1, w.press2, w.finish1, w.finish2, w.scoop, w.fill, w.basketDown, w.jarDown, w.wait, step('press-rest-1', 'idle', 25, 40, pass)),
      block(11.2, 12.2, 'Bread on the porch', bread(), step(porch, 'sit', 90, 120)),
      list(12.2, 17.3, 'Carrying and pressing', ...two, w.skins, w.fillBed1, w.fillBed2, w.pour1, w.pour2, w.basketOff, w.clear1, w.clear2, w.press1, w.press2, w.finish1, w.finish2, w.scoop, w.fill, w.basketDown, w.jarDown, w.wait, step('press-rest-1', 'idle', 25, 40, pass)),
      block(17.3, 18.2, 'Mucking out the stable', step('stable-fork', 'fork', 60, 80), step('dung-fork', 'fork', 50, 70), step('wash', 'idle', 40, 60)),
      block(18.2, 20.8, 'Supper on the porch', supper(170, 210), step(porch, 'sit_talk', 130, 170, { scene: 'porch' })),
    ], lines: lines('presser1', {
      hello: ["Stichus. Yes, like the one in the play. No, I don't do the voices."], again: ['If you\'re only going to stand there, stand there holding something.'], night: ["Can't sleep. My arms are still pulling."],
      talk: ["You see that beam? Oak. Older than the master. It has pressed three generations and it's never said thank you.", ["The end room still has a ring in the wall. The old master used it. Nobody has since. Nobody's taken it out, either.", { unheard: boss }], 'Four men used to do this. Then there were three. Now there are two of us and a Greek with opinions.', "I ran once. I was sixteen. I got as far as the river, and I couldn't swim. Funny, isn't it? You can laugh.", 'First juice is the sweet one. That goes to the master. What we squeeze out after goes to market. What we squeeze out after that goes to us.'],
      touch: ["Go on, pull it! It won't bite. It's only wood and spite."], way: ['Coming through! Wet hands, heavy jar!'] }) },
    { id: 'presser2', name: 'Pamphilus', role: 'Wine maker', free: false, height: 1.66, pace: 1.02, rooms: [], avoid, day: [
      block(20.4, 5, 'Asleep', sleep('bed-cell4b')),
      block(5, 6, 'Smelling the jars', step('jars-1', 'idle', 50, 70), step('jars-2', 'tally', 50, 70)),
      block(6, 6.4, 'Hearing the day’s work', step(['yard-6', 'yard-5'], 'listen', 80, 100)),
      list(6.4, 11.4, 'Making the wine', w.tipGrapes, w.basketBack, w.pour1, w.pour2, w.skins, w.fillBed2, w.fillBed1, w.fill, w.jarDown, w.press2, w.press1, w.finish2, w.finish1, w.clear2, w.clear1, w.scoop, w.basketOff, w.basketDown, w.wait, step('press-vat', 'idle', 25, 35, pass), step('jars-1', 'tally', 40, 50, pass)),
      block(11.4, 12.4, 'Bread on the porch', bread(), step(porch, 'sit', 90, 120)),
      list(12.4, 17.2, 'Making the wine', w.tipGrapes, w.basketBack, w.pour1, w.pour2, w.skins, w.fillBed2, w.fillBed1, w.fill, w.jarDown, w.press2, w.press1, w.finish2, w.finish1, w.clear2, w.clear1, w.scoop, w.basketOff, w.basketDown, w.wait, step('press-vat', 'idle', 25, 35, pass), step('jars-1', 'tally', 40, 50, pass)),
      block(17.2, 18.3, 'Listening to the jars', step('pitch-1', 'stir', 60, 80), step('jars-1', 'idle', 60, 80), step('jars-2', 'tally', 60, 80), step('wash-2', 'idle', 40, 50)),
      block(18.3, 20.4, 'Supper on the porch', supper(150, 190), step(porch, 'sit', 150, 190, { scene: 'porch' })),
    ], lines: lines('presser2', {
      hello: ['Good day. Please do not breathe on the jars. I am serious.'], again: ['Ah. Did you wish to learn something, or only to look?'], night: ['Put your ear here. You hear it? Like rain on leaves. That is the wine being born.'],
      talk: ['On Delos I kept the books for a wine merchant. I had a chair. I think about the chair.', 'A little sea water. A little pitch. Romans say it is the soil. It is me.', ["Cato's book says to sell off old oxen, old tools and old slaves. The master owns a copy. I have dusted it.", { unheard: boss }], 'We bury them to the neck, so the sun cannot reach them. It is a good way to keep a thing. I would not mind it myself in August.', 'Stichus is strong and has no nose. I have a nose and no knees. Together we are one good man.'],
      touch: ['Slowly. Slowly! You are pressing grapes, not a confession.'], way: ['If you would be so kind. This is not light, and I am not young.'] }) },
    { id: 'vilica', name: 'Chreste', role: 'Keeper of the farm stores', free: false, height: 1.60, pace: 1.12, rooms: [], avoid, day: [
      block(20.9, 4.8, 'Asleep', sleep('bed-vilica')),
      block(4.8, 6.3, 'Waking the hearth', step('farm-hearth', 'tend', 60, 80), step('mill', 'grind', 90, 120), step('farm-table', 'knead', 60, 80)),
      block(6.3, 8, 'Seeing to the hens', step('hens', 'feed', 50, 70), step('coop', 'idle', 30, 40), step('well', 'idle', 25, 35), step('farm-shelf', 'tally', 50, 70)),
      block(8, 9, 'Taking eggs to the house', step('coop', 'idle', 14, 20, { carry: 'carry' }), step('kitchen-end', 'idle', 90, 120, { scene: 'eggs', carry: 'carry' }), step('corridor', 'idle', 15, 20)),
      block(9, 11, 'Flour, figs and washing', step('drying-1', 'table_work', 70, 90), step('mill', 'grind', 90, 120), step('washing', 'table_work', 60, 80), step('hens', 'feed', 50, 70), step('farm-table', 'knead', 70, 90), step('drying-2', 'table_work', 70, 90), step('farm-hearth', 'stir', 40, 60)),
      block(11, 12.3, 'Giving out the bread', step('farm-table', 'table_work', 40, 50), step(porch, 'sit_eat', 150, 190, { scene: 'bread' }), step('porch-end', 'idle', 30, 40)),
      block(12.3, 14.5, 'Counting the stores', step('drying-2', 'table_work', 70, 90), step('drying-1', 'table_work', 60, 80), step('washing', 'hip', 20, 30), step('store-1', 'tally', 80, 110), step('store-3', 'sweep', 60, 80), step('farm-shelf', 'tally', 50, 70), step('well', 'idle', 25, 35), step('farm-table', 'idle', 14, 20, { carry: 'amphora' })),
      block(14.5, 16.2, 'In the kitchen garden', step('herbs-1', 'pick', 80, 110), step('herbs-2', 'pick', 80, 110), step('hens', 'feed', 50, 70)),
      block(16.2, 18, 'Cooking the farm’s supper', step('farm-hearth', 'stir', 70, 100), step('farm-table', 'table_work', 60, 90), step('farm-hearth', 'stir', 60, 80), step('porch-end', 'idle', 20, 30, { carry: 'carry' })),
      block(18, 20.9, 'Supper on the porch', supper(190, 240), step(porch, 'sit_sew', 120, 150, { scene: 'porch' }), step('farm-hearth', 'tend', 40, 60)),
    ], lines: lines('vilica', {
      hello: ["Oh! You'll want the front door, love. This is the side where things get done."], again: ['Back again? You must like the smell.'], night: ['Hush now. The first dream is the best one, and they have all earned it.'],
      talk: ["Eleven eggs, and one hen on her honour. Somebody's sulking.", 'I sweep the hearth before I sleep and hang a garland on it at the new moon. The old way. The house stands on it, whatever they say up at the front.', "Four pounds of bread each, and more when they're treading. That's the book's number. The book never saw Stichus eat.", ['Davus and I share a room and the keys. They call it a marriage. Nobody asked either of us. It turned out better than most.', { unheard: ['owner', 'lady', 'overseer', 'steward'] }], ['A new tunic every second year, and I must have the old one back for patches. I always say I lost count.', { unheard: boss }]],
      touch: ['Throw it wide, or the big one gets it all. Story of the world, that.'], way: ['Mind yourself, love. Hot pot.'] }) },
  ];
  const scene = (id: string, who: string[], ...said: [string, string][]): Scene => ({ id, who, lines: said.map(([by, text], i) => ({ id: `scene-${id}-${i + 1}`, by, text })) });
  const scenes: Scene[] = [
    scene('treading', ['treader1', 'treader2'], ['treader1', 'Left. Left. No, the other left.'], ['treader2', 'I have been treading grapes since before you had feet.'], ['treader1', 'How many baskets is that?'], ['treader2', 'Thirty-one. And one wasp.'], ['treader1', 'You counted the wasp?'], ['treader2', 'It counted me.']),
    scene('bread', ['treader1', 'treader2', 'presser1', 'vilica'], ['vilica', 'Hands first. I can see them from here. Purple to the elbow.'], ['presser1', "It's the fashion, Chreste. Ask anybody in Rome."], ['treader1', 'Is there cheese?'], ['vilica', 'There was cheese. Then Stichus came past.'], ['presser1', 'That is a slander.'], ['treader2', "It's on your chin."]),
    scene('porch', ['carter', 'treader1', 'presser2', 'vilica'], ['treader1', 'Is it true they have fish up there tonight? From the sea?'], ['carter', 'I carried it in. It looked surprised.'], ['presser2', 'On Delos we ate fish every day. We complained about it.'], ['vilica', 'Well, tonight you have beans. You may complain about those.'], ['treader1', 'They were laughing. I could hear it from the yard.'], ['carter', 'Let them. The oxen are fed and nobody is hurt. That is a good day.'], ['presser2', 'That is a low wall to call a good day.'], ['carter', "It's the one I can reach."]),
    scene('eggs', ['cook', 'vilica'], ['vilica', 'Eleven. Before you ask, eleven is what there was.'], ['cook', 'I have a dinner for six and she brings me eleven eggs.'], ['vilica', 'Then have a word with the hens. They respect a man who shouts.'], ['cook', 'Is that thyme? You brought me thyme?'], ['vilica', 'It fell in the basket.'], ['cook', 'Chreste, you are the only honest thief on this estate.']),
  ];
  return { people, scenes };
}
