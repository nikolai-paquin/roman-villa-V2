/**
 * The four who came with the gardens and the land: gardener, bird keeper and two more grape pickers. Their places, their days and their words.
 * Sources: Varro on his aviary, on thrushes for the table and on what bird dung is worth (On Farming 1.38, 3.2-5), and on the trailing vines of Asia that foxes help to pick (1.8); Cicero to his brother on a gardener's ivy;
 * Virgil on the roses of Paestum that flower twice; Pliny on clipped box. Couples among the enslaved had no marriage in law, and their children belonged to the owner.
 */
import type { PersonDef, Scene, Spot, Step } from '../../src/engine/schema.ts';
import { work } from './harvest.ts';
import type { Kit } from './workers.ts';

const E = 0, S = Math.PI / 2, W = Math.PI, N = -Math.PI / 2;

export function gardenSpots(height: (x: number, z: number) => number, pond: { x: number; z: number; r: number }): Spot[] {
  const at = (id: string, x: number, z: number, yaw: number, y = 0): Spot => ({ id, at: [x, y, z], yaw, pose: 'stand' }), land = (id: string, x: number, z: number, yaw: number) => at(id, x, z, yaw, height(x, z));
  return [
    // box hedges of the terrace, .75 m high, clipped from the lawn beside the cross walk
    at('clip-1', 121.2, 46.2, W), at('clip-2', 127.6, 45.5, E), at('clip-3', 121.2, 66.2, W), at('clip-4', 127.6, 66.4, E), at('hedge-look', 124.3, 47.5, .5),
    at('rake-1', 124.3, 41, N), at('rake-2', 116.5, 56, E), at('rake-3', 124.3, 70.5, S), at('rake-4', 133.5, 56, W),
    // beds of the kitchen garden, .3 m high
    at('hoe-1', 71.55, 84, W), at('hoe-2', 75.45, 93.5, W), at('hoe-3', 79.35, 95, W), at('water-1', 83.27, 84, W), at('water-2', 87.17, 93.6, W), at('water-3', 91.07, 84.4, W), at('dip', 87.8, 89.9, N),
    // the netted court, the doves of the terrace and the geese
    at('aviary-1', 97.5, 14.6, W), at('aviary-2', 88.5, 13.1, N), at('aviary-3', 92, 16.1, S), at('aviary-4', 82.4, 14.6, W), at('doves-1', 135.6, 52.2, .5), at('doves-2', 136, 60.4, -.4), at('doves-talk', 134.4, 53.4, .1),
    land('geese', pond.x + pond.r + 3.2, pond.z - 3.4, 2.6),
    // more rows for more hands
    ...([[154, 60.3], [159.5, 60.3], [163.5, 63.2], [156, 63.2], [161, 66.1], [174, 60.3], [180, 63.2]] as const).map(([x, z], k) => land(`vine-${k + 9}`, x, z, N)), land('row-talk', 168.7, 61.6, W),
    ...[61, 61.75].map((z, k): Spot => ({ id: `row-seat-${k + 1}`, at: [169.3, height(169.3, z), z], yaw: W, pose: 'sit', top: .45 })),
  ];
}

export function gardeners({ step, sleep, block, lines }: Kit): { people: PersonDef[]; scenes: Scene[] } {
  const boss = ['owner', 'lady', 'overseer', 'steward'], avoid = ['atrium', 'tablinum', 'dining', 'hall', 'library', 'owner', 'lady', 'baths', 'changing'];
  const porch = Array.from({ length: 9 }, (_, i) => `porch-${i + 1}`), supper = (a: number, b: number) => step(porch, 'sit_eat', a, b, { scene: 'porch' }), bread = () => step(porch, 'sit_eat', 130, 170, { scene: 'bread' });
  const job = work.cut([]).job, cut = (at: string[], more: Partial<Step> = {}) => step(at, 'cut', 120, 160, { job, ...more }), away = () => step('rowend', 'idle', 8, 12, { carry: 'shoulder' });
  const people: PersonDef[] = [
    { id: 'gardener', name: 'Nicia', role: 'Gardener', free: false, height: 1.72, pace: .98, rooms: [], avoid, day: [
      block(20.3, 5, 'Asleep', sleep('bed-cell5')),
      block(5, 6, 'Waking, and looking at the sky', step('wash', 'idle', 50, 70), step('porch-end', 'stoop', 50, 70)),
      block(6, 8, 'Watering while it is cool', step('dip', 'idle', 12, 18), step('water-1', 'water', 60, 80), step('water-2', 'water', 60, 80), step('dip', 'stoop', 14, 20), step('water-3', 'water', 60, 80)),
      block(8, 11, 'Clipping the box hedges', step('clip-1', 'clip', 90, 120), step('hedge-look', 'stoop', 25, 35), step('clip-2', 'clip', 90, 120), step('doves-talk', 'idle', 80, 100, { scene: 'dung', hours: [9, 10.6] }), step('clip-4', 'clip', 90, 120), step('clip-3', 'clip', 90, 120)),
      block(11, 12.2, 'Bread on the porch', bread(), step(porch, 'sit', 80, 110)),
      block(12.2, 15, 'Raking the terrace', step('rake-2', 'rake', 90, 120), step('rake-1', 'rake', 90, 120), step('hedge-look', 'thumbs', 25, 35), step('rake-3', 'rake', 90, 120), step('rake-4', 'rake', 90, 120)),
      block(15, 17.6, 'Hoeing the kitchen beds', step('hoe-1', 'hoe', 80, 110), step('hoe-2', 'hoe', 80, 110), step('dip', 'stoop', 20, 30), step('hoe-3', 'hoe', 80, 110), step('water-1', 'water', 50, 70)),
      block(17.6, 20.3, 'Supper on the porch', step('wash', 'idle', 40, 60), supper(170, 210), step(porch, 'sit_talk', 130, 170, { scene: 'porch' })),
    ], lines: lines('gardener', {
      hello: ['Salve. Keep to the gravel, if you would. The edges are older than you are, and they bruise.'], again: ['Back again? Good. Roses like an audience.'], night: ['At night I come out for the myrtle. Nobody can give orders to a smell.'],
      talk: ['Everything here wants to be a tree. I spend my life telling the box hedge no.', ["They say Cicero once praised a gardener's ivy, in a letter to his brother. He did not put down the man's name. Only the ivy.", { unheard: ['owner', 'lady'] }], 'These roses come from Paestum. They flower twice, in spring and again now. At my age one respects that.', 'Bay from the terrace goes on heads. Bay from the kitchen garden goes in the soup. It is the same tree. It depends who picks you.', ['Nobody ever asked what I would plant, if it were mine. Quinces. I would plant quinces, and sit under them.', { unheard: boss }]],
      touch: ['Hold the blades away from you. They are sharper than I am.'], way: ['One step to the left, please. You are standing on the thyme.'] }) },
    { id: 'birdkeeper', name: 'Thallusa', role: 'Keeper of the birds', free: false, height: 1.63, pace: 1.1, rooms: [], avoid, day: [
      block(20.6, 4.9, 'Asleep', sleep('bed-cell1b')),
      block(4.9, 6.2, 'Letting out the doves', step('doves-1', 'feed', 60, 80), step('doves-2', 'feed', 60, 80), step('doves-1', 'hip', 30, 40)),
      block(6.2, 8.8, 'Feeding the aviary', step('aviary-1', 'feed', 60, 80), step('aviary-2', 'feed', 60, 80), step('aviary-3', 'tally', 50, 70), step('aviary-4', 'hip', 30, 40), step('aviary-2', 'sweep', 60, 80)),
      block(8.8, 10.6, 'Corn for the doves', step('doves-1', 'feed', 60, 80, { scene: 'dung' }), step('doves-1', 'idle', 30, 40, { scene: 'dung' }), step('doves-2', 'feed', 50, 70)),
      block(10.6, 12.3, 'Bread on the porch', bread(), step(porch, 'sit', 60, 90)),
      block(12.3, 14, 'Down to the geese', step('geese', 'feed', 90, 120), step('geese', 'hip', 60, 90)),
      block(14, 17.2, 'In the aviary', step('aviary-3', 'feed', 60, 80), step('aviary-1', 'tally', 50, 70), step('aviary-4', 'sweep', 70, 100), step('aviary-2', 'hip', 40, 60), step('aviary-1', 'feed', 50, 70)),
      block(17.2, 18.4, 'Shutting in the doves', step('doves-2', 'hip', 40, 60), step('doves-1', 'tally', 50, 70)),
      block(18.4, 20.6, 'Supper on the porch', supper(150, 190), step(porch, 'sit_sew', 110, 150, { scene: 'porch' }), step('aviary-1', 'idle', 40, 50, { carry: 'lantern' })),
    ], lines: lines('birdkeeper', {
      hello: ['Softly, please. They will settle in a moment. So will you.'], again: ['They know your step now. You frighten them less than the steward does.'], night: ['Shh. They sleep on one leg. I tried it. You fall over.'],
      talk: ['The master saw one like this at Casinum, and came home with the measurements written on his sleeve. He told nobody the price.', 'The round table turns, so nobody has to reach. A boy walked behind it all summer. The blackbirds believe it is all for them.', 'That hand under the roof shows the wind. So a guest may know the weather without the trouble of going out in it.', "The thrushes in the dark house are not singers. They are for dinner parties. Those ones I don't give names.", ['People ask if they would fly away, if I left the net open. Some would. Some never learned what the sky is for.', { unheard: boss }], 'In my country, at Dodona, the doves tell the future. Mine tell me they are hungry. Most days it is the same thing.'],
      touch: ["One small handful. They'd eat until they burst, and then I am the one who comes up short."], way: ["Behind you. No, don't jump! You'll have the whole flock up."] }) },
    { id: 'picker2', name: 'Quintio', role: 'Grape picker', free: false, height: 1.75, pace: 1.22, rooms: [], avoid, day: [
      block(20.8, 5.4, 'Asleep', sleep('bed-cell2b')),
      block(5.4, 6.2, 'Waking, slowly', step('wash-2', 'idle', 40, 60), step('yard-trough', 'idle', 30, 40)),
      block(6.2, 7, 'Off to the vines', step(['yard-3', 'yard-4', 'yard-5'], 'listen', 60, 80), step('steps', 'idle', 10, 15, { carry: 'shoulder' })),
      block(7, 11.2, 'Cutting grapes', cut(['vine-9', 'vine-10'], { scene: 'rows' }), away(), cut(['vine-11', 'vine-12']), away(), cut(['vine-14', 'vine-15'])),
      block(11.2, 12.2, 'Bread by the vines', step(['row-seat-1', 'row-seat-2'], 'sit_eat', 120, 150), step(['row-seat-1', 'row-seat-2'], 'sit', 80, 110)),
      block(12.2, 16.4, 'Cutting the lower rows', cut(['vine-13', 'vine-11']), away(), cut(['vine-9', 'vine-10'], { scene: 'rows' }), away(), cut(['vine-15', 'vine-14'])),
      block(16.4, 18, 'Last baskets, then washing', step('press-baskets', 'idle', 18, 25, { carry: 'shoulder' }), step('wash-2', 'idle', 60, 80), step('hens', 'idle', 30, 40)),
      block(18, 20.8, 'Supper on the porch', supper(180, 220), step(porch, 'sit_talk', 150, 190, { scene: 'porch' })),
    ], lines: lines('picker2', {
      hello: ["Salve! If you've come to help, there's a hook. If you've come to eat, join the line behind me."], again: ["You again! Careful, or Davus will put you on his list."], night: ["Hear that? Foxes, in the lower rows. They only take the ripe ones. Better pickers than me."],
      talk: ["One for the basket. One for the basket. One for Quintio. Davus can count, but he can't count what isn't there.", "I was born on this farm. My whole life goes as far as that wall. It's a good wall, mind you.", 'The secret? Cut with the wrist, talk with the mouth, and never stop either.', "Litugena picks twice what I do and says nothing. I say twice what she does. Somebody should weigh the pair of us together.", ['They sold my brother to a man in Capua. I was nine. I still look up whenever that gate opens.', { unheard: boss }]],
      touch: ["Not the green ones! You'll pull a face, and it'll stay like that."], way: ['Basket coming through! Big one! Mind your lovely clothes!'] }) },
    { id: 'picker3', name: 'Ammia', role: 'Grape picker', free: false, height: 1.62, pace: 1.08, rooms: [], avoid, day: [
      block(20.5, 5, 'Asleep', sleep('bed-cell5b')),
      block(5, 6.2, 'Waking, and carrying water', step('well', 'idle', 25, 35), step('farm-table', 'knead', 70, 90), step('wash', 'idle', 30, 40)),
      block(6.2, 7, 'Off to the vines', step(['yard-4', 'yard-5', 'yard-6'], 'listen', 60, 80), step('steps', 'idle', 10, 15, { carry: 'shoulder' })),
      block(7, 11.2, 'Cutting grapes', cut(['vine-10', 'vine-9'], { scene: 'rows' }), away(), cut(['vine-12', 'vine-13']), step('row-talk', 'hip', 25, 35), away(), cut(['vine-13', 'vine-12'])),
      block(11.2, 12.2, 'Bread by the vines', step(['row-seat-2', 'row-seat-1'], 'sit_eat', 120, 150), step(['row-seat-2', 'row-seat-1'], 'sit', 80, 110)),
      block(12.2, 16.2, 'Cutting the lower rows', cut(['vine-12', 'vine-13']), away(), cut(['vine-10', 'vine-9'], { scene: 'rows' }), step('row-talk', 'hip', 25, 35), away(), cut(['vine-14', 'vine-15'])),
      block(16.2, 18, 'Washing, and helping with supper', step('wash', 'idle', 60, 80), step('farm-table', 'table_work', 70, 100), step('porch-end', 'hip', 30, 40)),
      block(18, 20.5, 'Supper on the porch', supper(160, 200), step(porch, 'sit_sew', 150, 190, { scene: 'porch' })),
    ], lines: lines('picker3', {
      hello: ['Good day to you. The row is narrow, and I am not.'], again: ['If you mean to follow us about, carry something.'], night: ['My feet have gone to bed already. The rest of me is on its way.'],
      talk: ['In my country the vines lie down on the ground, and the foxes do half the picking. Here they stand in rows, like soldiers. Nobody asks the vines.', 'Nicia and I share a room and a blanket. He talks to his hedges more than to me. He says the hedges listen.', 'When the last cart goes up we hang garlands on the oxen. Even Davus smiles. He does it quickly, so that nobody gets used to it.', ['I have a girl in a house at Nola. They let me keep her until she was six. I send raisins. They tell me she likes them.', { unheard: boss }], 'Look at the sky, over the sea. That is rain. But it is tomorrow\'s.'],
      touch: ['Gently. One bruised grape sours the basket. One bruised picker, the same.'], way: ['Through, please. My back will not wait for manners.'] }) },
  ];
  const scene = (id: string, who: string[], ...said: [string, string][]): Scene => ({ id, who, lines: said.map(([by, text], i) => ({ id: `scene-${id}-${i + 1}`, by, text })) });
  const scenes: Scene[] = [
    scene('rows', ['picker2', 'picker3'], ['picker2', 'Race you to the end of the row, Ammia.'], ['picker3', "I am forty-one. I have been to the end of the row."], ['picker2', 'And? What was there?'], ['picker3', 'Another row.'], ['picker2', 'You should write comedies.'], ['picker3', 'I should sit down. Cut your grapes.']),
    scene('dung', ['gardener', 'birdkeeper'], ['gardener', 'Your doves have been sitting on my laurels again.'], ['birdkeeper', 'And what did they leave you?'], ['gardener', 'The best dung in Italy. I would never say a word against them.'], ['birdkeeper', 'Then you will carry it down yourself this time.'], ['gardener', 'My back, Thallusa.'], ['birdkeeper', 'The doves have wings, and I have a basket. You have a back. We all manage.']),
  ];
  return { people, scenes };
}
