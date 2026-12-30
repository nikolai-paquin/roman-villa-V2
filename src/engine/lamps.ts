import { within } from './ways.ts';
import type { World } from './schema.ts';

/** Which rooms have their lamps burning. The household lights them as it gets dark and puts them out at bedtime; whoever sees to one earlier, or puts one out, has it their own way until the hour comes round again. */
export class Lamps {
  readonly lit = new Map<string, boolean>(); private readonly due = new Map<string, boolean>(); private readonly rooms: NonNullable<World['evenings']>; /** Counts every change, so that whoever draws them can tell. */ changes = 0;
  constructor(world: World, hours: number) { this.rooms = world.evenings ?? []; this.reset(hours); }
  private at(r: Lamps['rooms'][number], h: number) { return within(h, r.hours[0], r.hours[1]); }
  reset(hours: number) { this.changes++; for (const r of this.rooms) { const d = this.at(r, hours); this.due.set(r.room, d); this.lit.set(r.room, d); } }
  tick(hours: number) { for (const r of this.rooms) { const d = this.at(r, hours); if (d !== this.due.get(r.room)) { this.due.set(r.room, d); this.set(r.room, d); } } }
  set(room: string, on: boolean) { if (this.lit.has(room) && this.lit.get(room) !== on) { this.lit.set(room, on); this.changes++; } }
  /** Rooms nobody keeps a list of burn all night. */
  burns(room: string) { return this.lit.get(room) ?? true; }
  /** Dark enough for lamps to be worth touching. */
  static dusk(hours: number) { return within(hours, 16.9, 6.6); }
  save() { return Object.fromEntries([...this.lit].filter(([k, v]) => v !== this.due.get(k))); }
  load(hours: number, was?: Record<string, boolean>) { this.reset(hours); if (was) for (const [k, v] of Object.entries(was)) this.set(k, !!v); }
}
