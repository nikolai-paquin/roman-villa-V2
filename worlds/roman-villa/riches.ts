import type { Movable, Prop } from '../../src/engine/schema.ts';

/** What the owner brought home. He built Caesar's bridges and siege works in Gaul, crossed to Britain with him and ended in Egypt and Africa, and his share of it all stands about the house: a chariot and war trumpets from the north,
 *  statues and bronzes from the Greek cities, sphinxes and obelisks from Egypt, skins and ivory from Africa. House metres; `x`, `z` count from the house's north-west corner. */
export function riches(HX: number, HZ: number): { props: Prop[]; movables: Movable[] } {
  const props: Prop[] = [], movables: Movable[] = [], S = 0, E = Math.PI / 2, N = Math.PI, W = -Math.PI / 2;
  const put = (model: string, x: number, z: number, [w, h, d]: [number, number, number], rotY = 0, y = 0, solid = false) => props.push({ shape: 'box', at: [HX + x, y, HZ + z], size: [w, h, d], color: '#8a7350', model, rotY, solid });
  /** Something one walks into that has no picture of its own, such as the raised head of a skin. */
  const bump = (x: number, z: number, w: number, h: number, d: number) => props.push({ shape: 'box', at: [HX + x, 0, HZ + z], size: [w, h, d], color: '#8a7350', solid: true, unseen: true });
  const PLINTH: [number, number, number] = [.84, .56, .74], LONG: [number, number, number] = [1.56, .5, .72], PEDESTAL: [number, number, number] = [.5, 1.02, .5];
  /** A statue on its base. The base turns with it. */
  const statue = (model: string, x: number, z: number, size: [number, number, number], rotY: number, base: 'plinth' | 'longplinth' | 'pedestal' = 'plinth') => {
    const b = base === 'plinth' ? PLINTH : base === 'pedestal' ? PEDESTAL : LONG; put(base, x, z, b, base === 'longplinth' ? rotY + E : rotY, 0, true); put(model, x, z, size, rotY, b[1]); };
  const thing = (id: string, name: string, model: string, x: number, y: number, z: number, rotY: number, mass: number, color: string, ...parts: [number, number, number, number, number, number][]) => movables.push({ id, name, how: 'carry', mass, at: [HX + x, y, HZ + z], ...(rotY ? { rotY } : {}), model, parts: parts.map(([a, b, c, w, h, d]) => ({ at: [a, b, c], size: [w, h, d], color })) });
  const hanging = (x: number, z: number, rotY: number, y = .32) => put('hanging', x, z, [1.68, 2.35, .13], rotY, y), shield = (x: number, z: number, rotY: number, y = 1.15) => put('gaulshield', x, z, [.5, 1.15, .12], rotY, y), CARPET: [number, number, number] = [2.17, .016, 3.3], OVER = .012; // laid over a plainer rug

  // Atrium: whoever comes in sees the captured arms and the war god on either side of the study, and the strongbox where every client must pass it
  put('trophy', 21.3, 18.6, [1.45, 2.25, .51], W, 0, true); statue('mars', 21.35, 25.87, [.86, 1.95, .75], W);
  put('tripod', 5.95, 20.33, [.64, .92, .68], E, 0, true); put('tripod', 5.95, 24.77, [.64, .92, .68], E, 0, true);
  put('strongbox', 13.35, 17.73, [1.1, .7, .62], S, 0, true); put('bisellium', 11.6, 17.95, [1.3, .65, .71], S, 0, true); hanging(11.6, 17.46, S, .75); statue('victory', 9.8, 17.85, [.62, 1.25, .56], S, 'pedestal');
  put('chariot', 11.3, 26.35, [1.86, 1.09, 3.3], E, 0, true); shield(9.6, 27.6, N, 1.35); hanging(11.6, 27.64, N, .75); shield(13.6, 27.6, N, 1.35);
  put('attic', 6.05, 19.25, [.4, .62, .36], E, .75); put('spices', 6.1, 26.2, [.56, .19, .56], E, .75);
  shield(4.1, 20.1, S); shield(4.1, 25, N, 1.35);
  // Study: the engineer's own bridge over the Rhine, as a model and as a painting, and one of the war elephants he faced in Africa
  put('carpet', 25.4, 21.1, CARPET, E); put('citrus', 23.1, 19.2, [1.08, .76, 1.08], 0, 0, true); put('bridge', 23.1, 19.2, [1.15, .19, .3], .25, .76); put('spoils', 28.25, 19.15, [.8, .77, .6], W, 0, true);
  put('throne', 25.4, 25.55, [.8, 1.15, .75], N, 0, true); put('rhine', 25.4, 25.99, [1.51, 1.06, .05], N, 1.75); put('leopard', 25.35, 24.15, [1.33, .03, 2.05], N + .2); put('armour', 23.42, 25.55, [.84, 1.95, .72], N - .35, 0, true); put('pedestal', 27.35, 25.65, PEDESTAL, N, 0, true); thing('helmet-gaul', 'Gallic helmet', 'gaulhelmet', 27.35, 1.03, 25.65, N, 1.9, '#8a7350', [0, .14, 0, .24, .28, .28], [0, .36, 0, .1, .18, .1]);
  // Inner garden: two sphinxes look down the axis towards the study
  for (const z of [21.2, 23.9]) statue('sphinx', 32.62, z, [.41, .62, 1.25], W, 'longplinth'); statue('muse', 29.95, 13.75, [.74, 1.8, .63], .7); statue('victory', 40.65, 31.4, [.62, 1.25, .56], W - .5, 'pedestal'); put('gardenkrater', 29.95, 31.35, [.8, 1.05, .8], .4, 0, true); put('gardenkrater', 40.6, 13.65, [.8, 1.05, .8], 0, 0, true);
  // Library: a lion from Africa on the floor
  put('lionskin', 11.3, 37.75, [1.84, .38, 2.4], E); bump(12.3, 37.75, .42, .34, .5); put('carpet', 11, 40.65, CARPET, E); put('attic', 8.6, 44.2, [.4, .62, .36], N, .5); thing('elephant', 'Bronze elephant', 'elephant', 26, .79, 20.55, W + .3, 3.4, '#6d5a34', [0, .17, 0, .19, .34, .46]); thing('cat', 'Bronze cat', 'cat', 10.3, .77, 39.75, .3, 1.3, '#5d5a3c', [0, .15, 0, .12, .3, .2]);
  // Bedrooms: furs on the beds, a bear on the floor, silk and purple still in the bale
  put('bearthrow', 22.02, 29.8, [1.87, .45, 1.41], W, 0); put('bear', 19.75, 29.75, [1.72, .045, 1.95], E + .15); put('leopardthrow', 9.75, 31, [1.32, .45, 1.72], W, 0); put('carpet', 7.85, 30.35, CARPET, S, OVER); put('cloths', 8.3, 32.84, [.93, .65, .55], N, .6);
  // Dining room and painted hall
  put('carpet', 38.05, 35.1, CARPET, S); put('incense', 31.15, 35.42, [.38, 1.45, .38], E, 0, true); thing('silver', 'Silver from Alexandria', 'silver', 33.74, .86, 37.42, N, 4.2, '#b9b4a8', [0, .05, 0, .58, .1, .44], [0, .15, 0, .3, .16, .24]); put('spices', 34.67, 37.42, [.56, .19, .56], N, .85);
  put('carpet', 37.3, 41.95, CARPET, E, OVER); hanging(34.55, 44.44, N, .62); hanging(38.95, 44.44, N, .62); put('carnyx', 32.75, 43.1, [.31, 1.95, .59], E, 0, true);
  // Terrace walk: elephant ivory on either side of the hall's door, more statues where the walk ends
  put('tusks', 42.1, 39.5, [1.01, 1.7, .58], E, 0, true); put('tusks', 42.1, 43.55, [1.01, 1.7, .58], E, 0, true); statue('muse', 42.2, 1.35, [.74, 1.8, .63], .6);
  // Terrace garden: lions over the stairs, obelisks either side of the fountain, a king of Egypt and a bronze horse closing the long paths
  for (const z of [20.05, 24.95]) statue('marblelion', 75.1, z, [.48, 1.04, 1.5], E, 'longplinth'); for (const z of [18.7, 26.3]) put('obelisk', 57.2, z, [.5, 2.6, .5], 0, 0, true);
  statue('pharaoh', 60.3, 2.2, [.49, 1.75, .7], S); statue('bronzehorse', 60.3, 42.7, [.57, 1.35, 1.28], E, 'longplinth');
  // Fresh from the ships at Ostia, waiting in the yard to be carried in
  put('cargo', -.9, 10.3, [1.32, .99, 1.5], W, 0, true);
  return { props, movables };
}
