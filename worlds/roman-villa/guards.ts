/**
 * The armed men: a captain and five guards, all hired and free. Where they stand and walk, how the watches are shared out, and what they say.
 * Why such a house has them: for years after the civil wars armed gangs went about Italy openly, and travellers, free or not, were seized on the road and shut up in landowners' workhouses (Suetonius, Augustus 32; Appian, Civil Wars 5.132).
 * Practice at a post six feet high, with a wooden sword twice the true weight, the point and not the edge: Vegetius 1.11-12, who says it was the old way. The vine stick is a centurion's.
 *
 * The day: Sabidius and Helvius have the gate, the practice posts (from ten) and the walls until evening; Masgava the front door by day, the gate while the others practise, and the master's door until the second hour after midnight; Dento the gate in the afternoon and the walls all night, beside Vibius and his lantern;
 * Acco is wherever the master is. Three beds do for four men, because one is always up.
 */
import type { PersonDef, Scene, Spot, Step } from '../../src/engine/schema.ts';
import type { Kit } from './workers.ts';

const HX = 64, HZ = 33.5, E = 0, S = Math.PI / 2, W = Math.PI, N = -Math.PI / 2, side = .46;
/** Corners of the walk round the walls: the way on from each, for two men side by side. */
const WALLS: [id: string, x: number, z: number, way: number][] = [['gate', 27.4, 52.2, N], ['north', 27.6, 45.4, N], ['road', 27.8, 32.6, N], ['fence', 57.4, 30.6, E], ['birds', 100, 31.2, E], ['corner', 107.6, 27, S], ['terrace', 107.6, 57.4, S], ['far', 107.6, 86, W], ['beds', 63.4, 84.6, W]];
/** The watchman's places at night, and where the man with the spear stands beside him. */
const BESIDE: Record<string, [dx: number, dz: number]> = { 'round-1': [.95, .1], 'round-2': [.1, .95], 'round-3': [-.1, -.95], 'round-4': [-.95, .1], 'round-5': [-.95, -.1], 'round-6': [.1, -.95], 'walk-north': [1, .1], 'walk-south': [1, -.1], 'front-out': [-.2, -1], 'yard-1': [0, 1], 'gate-in': [.2, -1] };
export const NIGHT = ['round-1', 'round-2', 'round-3', 'round-4', 'walk-north', 'walk-south', 'round-5', 'round-6', 'front-out', 'yard-1', 'gate-in'];

export function guardSpots(height: (x: number, z: number) => number, others: Spot[]): Spot[] {
  const built = (x: number, z: number) => x > 64 && x < 141 && z > 33 && z < 79 || x > 30 && x < 64.5 && z > 33 && z < 79, at = (id: string, x: number, z: number, yaw: number): Spot => ({ id, at: [x, built(x, z) ? 0 : height(x, z), z], yaw, pose: 'stand' }), h = (id: string, x: number, z: number, yaw: number) => at(id, HX + x, HZ + z, yaw);
  return [
    // posts: the front door, the farm gate, and inside the house
    at('post-door-n', 62.75, 54.15, W), at('post-door-s', 63.05, 57.85, W), at('door-pace', 62, 56.05, W), at('post-gate-n', 29.2, 53.5, W), at('post-gate-s', 29.2, 58.75, W), at('gate-pace', 26, 52.7, W),
    h('post-study', 21.05, 20.4, W), h('post-silver', 16.35, 18.15, S), h('post-court', 17, 37.2, 1.2), h('post-dining', 33.1, 31.25, N), h('post-hall', 42.5, 38.6, E), h('post-master', 16.95, 26.95, N), h('post-garden-n', 42.45, 19.7, E), h('post-garden-s', 42.45, 25.4, E), at('post-vines', 163.2, 58.9, .5),
    // the yard: falling in at dawn, and the practice posts, which stand .9 m ahead
    ...[0, 1, 2, 3].map(k => at(`line-${k + 1}`, 51.4 + k * 1.15, 52.5, S)), at('line-captain', 53.1, 54.5, N), at('drill-1', 52, 50.55, N), at('drill-2', 55, 50.55, N), at('drill-captain', 53.5, 52.1, N),
    ...[46.95, 47.85].map((z, k): Spot => ({ id: `guard-seat-${k + 1}`, at: [34.95, 0, z], yaw: E, pose: 'sit', top: .45 })),
    ...([['bed-guard1', 56.22, 35.05, E], ['bed-guard2', 58.43, 34.46, S], ['bed-guard3', 56.22, 37, E], ['bed-captain', 30.97, 50.4, E]] as const).map(([id, x, z, yaw]): Spot => ({ id, at: [x, 0, z], yaw, pose: 'lie', top: .52 })),
    ...WALLS.flatMap(([id, x, z, way]) => [-1, 1].map((k): Spot => at(`walls-${id}-${k < 0 ? 'a' : 'b'}`, x - Math.sin(way) * side * k, z + Math.cos(way) * side * k, way))),
    ...NIGHT.map((id): Spot => { const s = others.find(q => q.id === id)!, [dx, dz] = BESIDE[id]; return { ...at(`beside-${id}`, s.at[0] + dx, s.at[2] + dz, s.yaw), at: [s.at[0] + dx, s.at[1] ? height(s.at[0] + dx, s.at[2] + dz) : 0, s.at[2] + dz] }; }),
  ];
}

export function guards({ step, sleep, block, lines }: Kit): { people: PersonDef[]; scenes: Scene[] } {
  const house = ['dining', 'hall', 'library', 'owner', 'lady', 'baths', 'changing'], out = ['atrium', 'tablinum', ...house], boss = ['owner', 'lady', 'captain'], porch = Array.from({ length: 9 }, (_, i) => `porch-${i + 1}`), bench = ['guard-seat-1', 'guard-seat-2'];
  const armed = { carry: 'arms' } as const, post = (at: string, a = 110, b = 160, more: Partial<Step> = {}) => step(at, 'guard', a, b, { ...armed, ...more }), look = (at: string, a = 9, b = 14) => step(at, 'idle', a, b, armed);
  const eat = () => step([...bench, ...porch], 'sit_eat', 120, 160), rest = () => step(bench, 'sit_talk', 90, 130), line = (n: number) => post(`line-${n}`, 150, 170, { scene: 'muster' });
  /** Round the walls side by side: neither goes on until both have come. */
  const walls = (half: 'a' | 'b', pair: string) => WALLS.map(([id], i) => step(`walls-${id}-${half}`, 'idle', i % 3 ? 7 : 14, i % 3 ? 7 : 14, { ...armed, pair }));
  const people: PersonDef[] = [
    { id: 'captain', name: 'Macer', role: 'Captain of the guard', free: true, height: 1.78, pace: 1.12, rooms: [], avoid: house, day: [
      block(21.6, 5.1, 'Asleep, with one ear open', sleep('bed-captain')),
      block(5.1, 6.1, 'Calling the men out', step('lodge-stand', 'idle', 20, 30), post('line-captain', 150, 170, { scene: 'muster' })),
      block(6.1, 7, 'Reporting to the master', step('captain-report', 'listen', 70, 100, { ...armed, scene: 'report' }), look('door-pace', 20, 30)),
      block(7, 10, 'Going round the posts', look('door-pace', 20, 30), look('gate-pace', 25, 35), look('post-garden-n', 25, 35), look('post-silver', 25, 35)),
      block(10, 11.3, 'Drilling the men', post('drill-captain', 150, 190, { scene: 'drill' }), look('door-pace', 14, 20)),
      block(11.3, 12, 'Bread on the bench', eat(), rest()),
      block(12, 14.1, 'Going round the posts', look('gate-pace', 25, 35), look('door-pace', 25, 35), look('post-garden-s', 25, 35), look('walls-beds-a', 20, 30)),
      block(14.1, 15.2, 'Counting the guests in', post('post-door-s', 160, 200)),
      block(15.2, 18, 'Keeping an eye on the house', post('post-silver', 90, 120), look('post-garden-s', 40, 60), look('door-pace', 30, 40), look('gate-pace', 25, 35)),
      block(18, 19.2, 'Supper', step('yard-bench', 'sit_eat', 120, 160), step('yard-bench', 'sit', 70, 100)),
      block(19.2, 20.7, 'Seeing the watch set', look('gate-pace', 40, 60), look('door-pace', 60, 80), look('post-garden-n', 40, 60)),
      block(20.7, 21.6, 'Trying the doors', look('post-silver', 30, 40), look('post-master', 14, 20), look('entry-in', 20, 30)),
    ], lines: lines('captain', {
      hello: ['Macer. I keep the guard. You are the one with the letter, so you may walk where you like. My men will still watch you do it.'], again: ['Still here. Still all your fingers. Good.', 'You again. I have counted you three times today.'], night: ['Stand in the light. Good. You walk like a thief. Work on that.'],
      talk: ['Twenty-two years. Gaul, all of it. Britain twice, which was once more than it deserved.', ['He was never a fighting man, the master. He built the roads we ran away on, and the bridge we came back over. I know which I would rather feed.', { unheard: ['owner'] }], 'Six men for a house like this. In the city you would want twenty. But in the city you would have neighbours.', 'Since the wars, half the men on that road carry a sword, and every one will tell you it is for his own protection.', 'The stick is vine wood. I have broken two of them on fools. This one I am hoping to keep.', ["Between us, it isn't the robbers I lose sleep over. It is soldiers who were promised a farm and have not been given one yet.", { unheard: ['owner', 'lady'] }]],
      touch: ['I saw that. Put it down slowly, and we will both forget it.'], way: ['Mind yourself. I walk in straight lines.'], unbar: ['Out, at this hour? Then keep to the wall, where my men can see you.'] }) },
    { id: 'guard1', name: 'Sabidius', role: 'Guard, once a legionary', free: true, height: 1.76, pace: 1.1, rooms: [], avoid: house, day: [
      block(20.7, 2.1, 'Asleep', sleep('bed-guard1')),
      block(2.1, 5.2, 'Guarding the master’s door', post('post-master', 200, 260), look('post-silver', 12, 18)),
      block(5.2, 6.1, 'Falling in', line(1)),
      block(6.1, 9, 'On guard at the farm gate', post('post-gate-n'), look('gate-pace'), post('post-gate-s'), look('gate-pace')),
      block(9, 10, 'On guard at the farm gate', post('post-gate-n', 200, 260), look('gate-pace')), // two of them, when the visitor first comes up the road
      block(10, 11.2, 'Practising at the post', step('drill-1', 'drill', 44, 66, { ...armed, scene: 'drill' }), post('drill-1', 25, 35, { scene: 'drill' })),
      block(11.2, 13, 'On guard at the farm gate', post('post-gate-n'), look('gate-pace'), post('post-gate-s'), look('gate-pace')),
      block(13, 15, 'Bread, and an hour’s sleep', eat(), step('bed-guard1', 'sleep', 260)),
      block(15, 18, 'Walking the walls with Helvius', ...walls('a', 'guard3')),
      block(18, 20.7, 'Supper, and dice', step('guard-seat-1', 'sit_eat', 120, 160), step('guard-seat-1', 'sit_talk', 150, 190, { scene: 'dice' }), step('lodge-stand', 'idle', 15, 20)),
    ], lines: lines('guard1', {
      hello: ['Salve. Nothing personal. I look at everyone like this.'], again: ['Go on through. I know your walk by now.'], night: ['Who is that? Oh. Say something next time. Anything.'],
      talk: ['The helmet weighs four pounds. By noon it weighs nine.', 'I was in the Tenth with the captain. He shouted at me then too. One gets used to a voice.', 'People ask what I am guarding. Mostly I am guarding the look of the place. A thief sees me and picks another house.', ['The pay is good and nobody shoots at me. I keep waiting for somebody to notice.', { unheard: boss }], 'That war chariot in the front hall was coming straight at us once. It looks smaller indoors.'],
      touch: ['The steward counts those. I only count the people who carry them.'], way: ['You are standing where the trouble usually stands.'] }) },
    { id: 'guard2', name: 'Acco', role: 'The master’s bodyguard, a horseman from Gaul', free: true, height: 1.8, pace: 1.14, rooms: [], avoid: ['owner', 'lady', 'baths', 'changing'], day: [
      block(21.7, 5.2, 'Asleep', sleep('bed-guard2')),
      block(5.2, 6.05, 'Falling in', line(2)),
      block(6.05, 7, 'By the front door, while the master prays', post('post-door-s', 150, 200)),
      block(7, 9, 'Watching the callers', post('post-study', 150, 200), look('post-silver')),
      block(9, 11, 'Within call of the library', post('post-court', 150, 200), look('court-1')),
      block(11, 12, 'In the vines with the master', post('post-vines', 160, 200)),
      block(12, 13.1, 'Bread in the sun', step(['walk-seat-4', 'walk-seat-1'], 'sit_eat', 120, 160), look('post-garden-s')),
      block(13.1, 14.4, 'Outside the bath', post('post-garden-n', 150, 200), look('walk-2')),
      block(14.4, 15, 'Watching the guests come in', post('post-study', 150, 190)),
      block(15, 18, 'Outside the dining room', post('post-dining', 150, 200), look('garden-5')),
      block(18, 20.15, 'Outside the hall', post('post-hall', 150, 200), look('walk-3')),
      block(20.15, 20.7, 'Seeing the guests off', post('post-study', 150, 190)),
      block(20.7, 21.7, 'A late supper', step(['kitchen-a1', 'kitchen-a2', 'kitchen-b1'], 'sit_eat', 150, 190), look('post-garden-s')),
    ], lines: lines('guard2', {
      hello: ['Acco. Where he goes, I go. Where you go, I look.'], again: ['Mm. The guest.', 'You talk with your hands. Keep doing it. I like to see them.'], night: ['I heard you from the other side of the garden. You breathe loudly.'],
      talk: ['I rode for Caesar. Four hundred of us, from Gaul. He said we were the best horsemen in the world. He said it to everybody, but to us he said it slowly.', ['Those are our shields on his wall. Not my people. The next valley. We never liked the next valley.', { unheard: ['owner'] }], ['That trumpet in the hall. When you heard ten of those come over a hill, your horse knew before you did. Now they dust it.', { unheard: ['owner', 'lady'] }], 'The moustache stays. It is in my contract. The lady asked, the captain asked. It stays.', 'In my country a rich man shows you his cattle. Here he shows you a chair. I still do not know what the chair does.', ['Do I miss it? There is a smell, when it rains on oak. It never rains like that here.', { unheard: boss }]],
      touch: ['He carried that a thousand miles. I carried it the last ten. Put it back.'], way: ['You are between him and me. Move.'], seat: ['Sit, sit. Sitting people are easy.'] }) },
    { id: 'guard3', name: 'Helvius', role: 'Guard, the youngest', free: true, height: 1.74, pace: 1.1, rooms: [], avoid: out, day: [
      block(21, 5.2, 'Asleep', sleep('bed-guard3')),
      block(5.2, 6.1, 'Falling in', line(3)),
      block(6.1, 9, 'On guard at the front door', post('post-door-n'), look('door-pace'), post('post-door-s'), look('door-pace')),
      block(9, 10, 'On guard at the farm gate', post('post-gate-s', 240, 300)),
      block(10, 11.3, 'Practising at the post', step('drill-2', 'drill', 66, 88, { ...armed, scene: 'drill' }), post('drill-2', 15, 25, { scene: 'drill' })),
      block(11.3, 12.2, 'Bread on the porch', eat(), step(porch, 'sit_talk', 90, 120)),
      block(12.2, 15, 'On guard at the farm gate', post('post-gate-s'), look('gate-pace'), post('post-gate-n'), look('gate-pace')),
      block(15, 18, 'Walking the walls with Sabidius', ...walls('b', 'guard1')),
      block(18, 21, 'Supper, and dice', step('guard-seat-2', 'sit_eat', 120, 160), step('guard-seat-2', 'sit_talk', 150, 190, { scene: 'dice' }), step('lodge-stand', 'idle', 20, 30)),
    ], lines: lines('guard3', {
      hello: ['Halt! Sorry. I am supposed to say it. You can go in.'], again: ['Halt! No. I know you.'], night: ['Who goes there? I always wanted to say that at night.'],
      talk: ['My mother has the farm past the stream. She can see me from the hill, if I stand up straight.', 'I was too young for the wars. Everyone says I was lucky. They say it as if they had something in their eye.', ['The captain says never lock your knees. Nobody told me until I had already fallen over. In front of the lady.', { unheard: ['captain'] }], 'Is it true they sell bread shaped like lions in Rome? Sabidius says so. Sabidius says a lot of things.', 'Two years, and I have caught one thief. It was a goat. It was still my thief.'],
      touch: ['Oh, please put it back. They will think it was me.'], way: ['Excuse me. Guard coming through.'] }) },
    { id: 'guard4', name: 'Dento', role: 'Guard of the night watch', free: true, height: 1.72, pace: 1.12, rooms: [], avoid: out, day: [
      block(21.3, 5.2, 'Walking the walls with Vibius', ...NIGHT.map((id, i) => step(`beside-${id}`, 'idle', i === 8 ? 40 : 18, i === 8 ? 40 : 18, { ...armed, pair: 'watchman', ...(id === 'front-out' ? { scene: 'shutter' } : {}) }))),
      block(5.2, 6.2, 'Falling in, last', line(4)),
      block(6.2, 13, 'Asleep after the night watch', sleep('bed-guard3')),
      block(13, 15, 'Oiling his mail', step('guard-seat-2', 'sit_sew', 150, 190), eat()),
      block(15, 19, 'On guard at the farm gate', post('post-gate-n'), look('gate-pace'), post('post-gate-s'), look('gate-pace')),
      block(19, 20.1, 'Supper', step('stool-lodge', 'sit_eat', 150, 190), step('lodge-stand', 'idle', 25, 35)),
      block(20.1, 21.3, 'By the front door, while the guests leave', post('post-door-s', 170, 210), look('door-pace')),
    ], lines: lines('guard4', {
      hello: ['Evening. Or morning. I work nights, I stopped asking.'], again: ['You again. Do you play dice at all?'], night: ['Hold it there. Hands. Fine. Carry on being a guest.'],
      talk: ['The nose? A door. The door was very drunk.', ['There is a fig tree by the wall that I would check for silver, if I were a dishonest man. I am only saying which tree.', { unheard: boss }], 'Real robbers never come when there is a moon. So on a night with a moon I walk slowly, and think about breakfast.', "I've been a sailor, a debt collector and a husband. This has the best hours.", ['You see the strongbox in the front hall? Four men could not lift it. We tried. I mean, we were asked to move it.', { unheard: boss }]],
      touch: ['Heavier than it looks, that. So I have heard.'], way: ['After you. No. After me.'] }) },
    { id: 'guard5', name: 'Masgava', role: 'Guard, a horseman from Numidia', free: true, height: 1.77, pace: 1.12, rooms: [], avoid: house, day: [
      block(21.3, 2.1, 'Guarding the master’s door', post('post-master', 200, 260), look('post-silver', 12, 18)),
      block(2.1, 8.2, 'Asleep', sleep('bed-guard1')),
      block(8.2, 9, 'Washing, and a crust', step('wash', 'idle', 40, 60), eat()),
      block(9, 10, 'On guard at the front door', post('post-door-n'), look('door-pace')),
      block(10, 11.2, 'On guard at the farm gate', post('post-gate-n'), look('gate-pace')), // while the others practise
      block(11.2, 12.2, 'On guard at the front door', post('post-door-n'), look('door-pace'), post('post-door-s'), look('door-pace')),
      block(12.2, 13.6, 'Bread, and mending a strap', eat(), step('guard-seat-1', 'sit_sew', 120, 160)),
      block(13.6, 18, 'On guard at the front door', post('post-door-n', 140, 190), look('door-pace')),
      block(18, 19, 'Supper in the lodge', step('stool-lodge', 'sit_eat', 150, 190), step('stool-lodge', 'sit', 90, 120), step('lodge-stand', 'idle', 20, 30)),
      block(19, 21.3, 'On guard at the garden doors', post('post-garden-n'), look('walk-2'), post('post-garden-s'), look('walk-2')),
    ], lines: lines('guard5', {
      hello: ['Peace on you, guest. The door is open. I am only here for when it is not.'], again: ['You come and go like the swallows.'], night: ['The house sleeps. Walk softly on the coloured floor. It clicks.'],
      talk: ['I rode for King Juba, at Thapsus. By evening there was no King Juba. A man needs work.', 'You have seen the bronze elephant? They made the ears too small. I told the master. He measured mine.', 'At Thapsus we had sixty-four elephants. Nobody had told the elephants whose side they were on.', 'We ride without a bridle. Here they gave me a door. A door is easier. It does not mind my singing.', ['That lion on the library floor. I have met his cousins. None of them ever lay so flat for me.', { unheard: ['owner'] }], 'In my country a man guards a well, because a well is life. Here I guard spoons. But they are very fine spoons.'],
      touch: ['Beautiful, yes. It is also counted.'], way: ['Pass on my left. The spear is on my right.'] }) },
  ];
  /** `~` before a line: a short silence first. */
  const scene = (id: string, who: string[], ...said: [string, string][]): Scene => ({ id, who, lines: said.map(([by, text], i) => ({ id: `scene-${id}-${i + 1}`, by, text: text.replace(/^~/, ''), ...(text[0] === '~' ? { wait: 2.5 } : {}) })) });
  const scenes = [
    scene('muster', ['captain', 'guard1', 'guard2', 'guard3', 'guard4'], ['captain', 'Names.'], ['guard1', 'Sabidius.'], ['guard2', 'Acco.'], ['guard3', 'Helvius, sir!'], ['guard4', 'Dento. On my way to bed.'], ['captain', 'Not until I have heard about the night.'], ['guard4', 'One fox. Vibius swore at it.'], ['captain', 'Helvius. Your chin strap.'], ['guard3', 'It pinches, sir.'], ['captain', 'It pinches so that you know it is there. Gate, door, walls. Go.']),
    scene('drill', ['captain', 'guard1', 'guard3'], ['captain', 'The point. Not the edge. The point.'], ['guard3', 'The edge looks better.'], ['captain', 'It does. Men look wonderful with the edge, right up until they fall over.'], ['guard1', 'He told me that in Gaul.'], ['captain', 'And you listened. That is why you are here to repeat it.'], ['guard3', '~How long do we go on?'], ['captain', 'Until the post gives in.']),
    scene('report', ['captain', 'owner'], ['captain', 'A quiet night, domine. One fox and one drunk.'], ['owner', 'And the silver?'], ['captain', 'Counted. Twice, by two men who do not like each other.'], ['owner', 'You are a careful man, Macer.'], ['captain', 'I was careful of your bridge as well, domine. I crossed it last.'], ['owner', '~Ten days to build it. Eighteen on the far side. Then he had me cut it down.'], ['captain', 'It was a good bridge.'], ['owner', 'It was the best thing I ever made, and there is not a plank of it left. Only the one on my table.']),
    scene('dice', ['guard1', 'guard3'], ['guard3', 'Venus! That is mine.'], ['guard1', 'You said that last time.'], ['guard3', 'It was Venus last time too.'], ['guard1', 'Whose dice are these?'], ['guard3', 'Dento lent them to me.'], ['guard1', '~Helvius. Roll them again. Slowly.'], ['guard3', 'Venus!'], ['guard1', 'Give Dento his dice back.']),
    scene('shutter', ['watchman', 'guard4'], ['guard4', 'What was that?'], ['watchman', 'The shutter.'], ['guard4', 'I know it was the shutter.'], ['watchman', 'You jumped.'], ['guard4', 'I was changing hands.'], ['watchman', 'With the spear?'], ['guard4', '~Walk on, Vibius.']),
  ];
  return { people, scenes };
}
