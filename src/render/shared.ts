import { renderGroup, uniform as own } from 'three/tsl';

/** A value that is the same for everything in a picture: the lamps, the daylight, the brightness of a place. It is sent once for each picture. three.js would otherwise send every one of them again with every single thing it draws. */
export const uniform = ((...a: Parameters<typeof own>) => (own as (...q: unknown[]) => { setGroup(g: unknown): unknown })(...a).setGroup(renderGroup)) as unknown as typeof own;
