import type { AnimalAt } from '../render/animals.ts';
import type { Built } from './build.ts';
import type { Rect, Vec3, World } from './schema.ts';
import { Fold } from './sheep.ts';
import { Watch } from './watchdog.ts';
import { Aviary, Doves, Peafowl, Pond, hum, rush } from './birds.ts';
import { Land, type P2, type Walker } from './ways.ts';

/** The animals of the land beside the oxen, the mule and the hens: how many, and where each kind is at home. */
export interface CreaturesDef {
  /** `shepherd` is the id of the person the flock keeps to. `graze` are the spots where he stands in the pasture, looking at them, `gate` the gap in the hurdles with a place inside and one outside it. Hours are solar. */
  flock: { shepherd: string; sheep: number; goats: number; pasture: Rect; fold: Rect; gate: { at: P2; within: P2; before: P2; open: number; shut: number }; graze: string[]; home: number; drink: P2; shade: { tree: P2; crown: number; hours: P2 }; dog: P2 };
  /** `squeeze`: the pond is this much narrower along z than along x. */
  pond: { x: number; z: number; r: number; level: number; squeeze: number; rect: Rect; geese: number; ducks: number; rest: P2 };
  /** Varro's aviary: the ring of water with its ducks, and the perches of the songbirds in the two galleries and round the pavilion. */
  aviary: { x: number; z: number; water: { level: number; in: number; out: number; shelter: number; floor: number }; ducks: number; songbirds: number; /** Doves among the songbirds. */ doves: number; rect: Rect; galleries: { x: P2; wall: number; net: number }[]; ring: { r: P2; y: P2; rows: number; bays: number }; /** Places on the dead boughs of the two galleries and the ring: x, y, z, and which way the branch runs. */ boughs: [number, number, number, number][][] };
  peafowl: { hens: number; walks: Rect; /** Planted ground that is not walked on, by the doves neither. */ beds: Rect[]; roost: { x: number; y: number; z: number }[]; parapet: number };
  doves: { n: number; towers: { x: number; z: number[]; half: number; ledges: number[]; eaves: number }; ridge: { x: number; y: number; z: P2 }; floor: Rect; wheel: { x: number; z: number; r: number; y: number } };
  starlings: { n: number; over: Rect; hours: P2; roost: P2[] };
  far: { n: number; over: Rect; y: number };
  bees: { hives: { x: P2; y: P2; z: number }; n: number; roses: P2[] };
}
declare module './schema.ts' { interface World { /** Flock, dog, geese, ducks, peafowl, doves, songbirds, starlings and bees. */ creatures?: CreaturesDef } }

/** Something to be heard. `loud` is 0..1 at one metre's distance as this kind goes; `id` tells one animal from another, so that each can keep its own voice. The hum of the hives and the rush of the starlings come every frame with `steady`. */
export interface Sound { what: 'bleat' | 'bark' | 'honk' | 'hiss' | 'quack' | 'coo' | 'song' | 'clatter' | 'cry' | 'hum' | 'rush'; at: Vec3; loud: number; id: string; steady?: boolean }

/** What animals can know of the world: the clock, the visitor, the people and what is being thrown to them. `Sim` has it all. */
export interface Around { hours: number; days: number; pos: Vec3; /** How many times faster than a real walk the visitor goes: their walk frightens nobody, their run does. */ brisk?: number; people: readonly { def: { id: string; guest?: boolean }; pos: Vec3; gone?: boolean }[]; grain: { t: number; at: P2 }; cart: { boxes(yoked: boolean): { x: number; z: number; yaw: number; hw: number; hd: number }[] } | null; yoked: boolean }
/** A company of animals that lives in one place, wakes when the visitor could see it and otherwise costs nothing. */
export interface Group {
  readonly all: AnimalAt[]; /** Metres from the visitor to where they live. */ away(x: number, z: number): number; /** They wake when the visitor is nearer than this. */ readonly wake: number;
  /** Puts everyone where the clock has them at this hour. */ place(o: Around): void; tick(dt: number, o: Around, near: readonly Walker[]): void;
}

/** All of them together. No graphics, and the same every time for the same clock. */
export class Creatures {
  readonly def: CreaturesDef; readonly land: Land; readonly fold: Fold; readonly pond: Pond; readonly aviary: Aviary; readonly peafowl: Peafowl; readonly doves: Doves; readonly watch: Watch | null; readonly groups: Group[];
  /** For tests: everyone is awake wherever the visitor is. */ everywhere = false;
  private readonly heard: Sound[] = []; private readonly awake = new Set<Group>(); private walkers: Walker[] = []; private readonly was = new Map<string, Walker>(); private readonly rests = new Map<Group, number>(); private hours = 0;
  constructor(world: World, built: readonly Built[]) {
    const d = this.def = world.creatures!, land = this.land = new Land(world, built), say = (what: Sound['what'], at: Vec3, loud: number, id: string) => { if (this.heard.length < 40) this.heard.push({ what, at, loud, id }); };
    this.fold = new Fold(d, land, say); this.pond = new Pond(d, land, say); this.aviary = new Aviary(d, land, say); this.peafowl = new Peafowl(d, land, say); this.doves = new Doves(d, land, say); this.watch = world.watchdog ? new Watch(world, land, say) : null; this.groups = [this.fold, this.pond, this.aviary, this.peafowl, this.doves, ...this.watch ? [this.watch] : []];
  }
  /** The gap in the hurdles: 0 shut, 1 open. */
  get gate() { return this.fold.gate; }
  /** After the clock has been moved, or a visit read back: everyone who is awake goes where this hour has them. */
  jump(o: Around) { this.awake.clear(); this.was.clear(); this.heard.length = 0; this.wake(o); }
  private wake(o: Around) { for (const g of this.groups) { const d = this.everywhere ? 0 : g.away(o.pos[0], o.pos[2]); if (this.awake.has(g)) { if (d > g.wake * 1.15) this.awake.delete(g); } else if (d < g.wake) { this.awake.add(g); g.place(o); this.rests.set(g, 0); } } }
  /** One step of the world. */
  tick(o: Around, dt: number) {
    this.hours = o.hours; this.wake(o); if (!this.awake.size) return; const [vx, , vz] = o.pos, list = this.walkers; list.length = 0;
    const add = (id: string, p: Vec3, visitor: boolean) => { let w = this.was.get(id); if (!w) this.was.set(id, w = { x: p[0], y: p[1], z: p[2], v: 0, visitor, still: 9 }); const d = Math.hypot(p[0] - w.x, p[2] - w.z), v = d > 1.5 ? 0 : d / dt / (visitor ? o.brisk ?? 1 : 1); w.v += (v - w.v) * Math.min(1, dt * 6); w.still = w.v > .25 ? 0 : w.still + dt; w.x = p[0]; w.y = p[1]; w.z = p[2]; list.push(w); };
    add('', o.pos, true); for (const p of o.people) if (!p.gone) add(p.def.id, p.pos, false);
    // those farther off take bigger steps
    for (const g of this.awake) { const far = this.everywhere ? 0 : g.away(vx, vz), every = far > 45 ? 4 : far > 22 ? 2 : 1, owed = this.rests.get(g)! + dt; if (owed < dt * every - 1e-9) { this.rests.set(g, owed); continue; } this.rests.set(g, 0); g.tick(Math.min(owed, .1), o, list); }
  }
  /** How many of them there are, awake or not. */ get many() { return this.groups.reduce((n, g) => n + g.all.length, 0); }
  /** Everyone who is awake, for the picture. */
  list(to: AnimalAt[] = []) { for (const g of this.awake) for (const a of g.all) if (!a.gone) to.push(a); return to; }
  /** What there is to be heard since the last time of asking: single calls, and the steady sounds with their strength now. */
  sounds(): Sound[] { const l = this.heard.splice(0), h = this.hours, b = hum(this.def, h), s = rush(this.def, h); if (b) l.push(b); if (s) l.push(s); return l; }
}
