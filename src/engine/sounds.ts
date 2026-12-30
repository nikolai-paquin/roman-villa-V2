import type { Rect, Vec3 } from './schema.ts';
export type Ground = 'stone' | 'gravel' | 'earth' | 'grass' | 'wood' | 'water';
type At = readonly [number, number, number];
/** What a world sounds like. The sounds themselves are recordings, by name; this says where, when and how far. `reach` is in metres, hours past 24 mean the next morning. */
export interface SoundPlan {
  floors: Record<string, Ground>; ground: { rect: Rect; on: Ground }[]; elsewhere: Ground;
  /** The sound of the air through the day, as [hour, strength] points. `home` limits it to a circle, `away` to everywhere else. */ air: { id: string; hours: [number, number][]; home?: At; away?: At }[]; airy: Record<string, number>;
  steady: { id: string; at: At; loud: number; reach: number; hours?: [number, number] }[];
  calls: { id: string; at: At | 'hens' | 'flock'; hours: [number, number]; every: [number, number]; loud: number; reach: number }[];
  work: Record<string, [id: string, loud: number, reach: number]>; beats: Record<string, [id: string, loud: number, reach: number, every: number]>;
  /** A few people talking in a room one is not in. */ company: { id: string; loud: number; reach: number; least: number };
  music: { by: string; with: string; pieces: string[]; long: number; loud: number; reach: number }; made: [string, string][];
}
declare module './schema.ts' { interface World { sounds?: SoundPlan } }

/** Strength at an hour, from points along the day. */
export function along(points: readonly (readonly [number, number])[], h: number): number {
  const last = points[points.length - 1][0], x = h < points[0][0] && h + 24 <= last ? h + 24 : h; if (x <= points[0][0] || x >= last) return x === points[0][0] ? points[0][1] : x === last ? points[points.length - 1][1] : 0;
  for (let i = 1; i < points.length; i++) if (x <= points[i][0]) { const [a, p] = points[i - 1], [b, q] = points[i]; return p + (q - p) * (x - a) / (b - a || 1); } return 0;
}
export const during = (h: number, [a, b]: readonly [number, number]) => h >= a && h < b || h + 24 >= a && h + 24 < b;
/** How loud something is at this distance: as it is near by, half at three metres or so, and nothing at the end of its reach. */
export const carry = (d: number, reach: number) => d >= reach ? 0 : 1 / (1 + Math.max(0, d - 1.2) / 2.6) * Math.min(1, (reach - d) / (reach * .35)) ;
/** What something is made of, going by what it is called. */
export const madeOf = (plan: SoundPlan, name: string) => plan.made.find(([q]) => new RegExp(q, 'i').test(name))?.[1] ?? 'wood';
/** What is underfoot. */
export function underfoot(plan: SoundPlan, floor: string | null, x: number, z: number): Ground { if (floor) return plan.floors[floor.toLowerCase()] ?? 'stone'; return plan.ground.find(({ rect: [a, b, w, d] }) => x >= a && x < a + w && z >= b && z < b + d)?.on ?? plan.elsewhere; }
