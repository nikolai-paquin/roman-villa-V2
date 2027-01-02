import { USUAL } from './usual.ts';
import type RapierNS from '@dimforge/rapier3d-compat';
import { DEFAULT_QUERY_FILTER, createFindNearestPolyResult, findNearestPoly, findPath, moveAlongSurface, raycast, type NavMesh } from 'navcat';
import type { Door, Movable, Rect, Scene, Spot, Task, Vec3, World } from './schema.ts';
import type { Built } from './build.ts';
import { boundary, buildTerrain } from './terrain.ts';
import { AGENT, groundAt, trunkRadius } from './nav.ts';
import { Person, wrap } from './people.ts';
import { Cart, Harvest, type CartSaved, type DayRecord, type Hands } from './harvest.ts';
import { Creatures } from './creatures.ts';
import { Lamps } from './lamps.ts';
import { watchOf } from './sun.ts';
import { within } from './ways.ts';

export const DT = 1 / 60;
/** When one day's harvest gives way to the next. */
export const NIGHT = 3;
const STATIC = 1, DOOR = 2, ITEM = 4, PLAYER = 8;
const group = (is: number, hits: number) => (is << 16) | hits;
/** Doors open away from whoever pushes them: folded back against the wall on their own side, or square through its thickness. */
const leafAngle = (l: Leaf, t: number, way: 1 | -1) => l.dir + l.swing * way * (way > 0 ? l.wide : 88 * Math.PI / 180) * t;
const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

export interface Input { forward: number; strafe: number; run: boolean; yaw: number; pitch: number; use: boolean; throwIt: boolean; spin: number; /** The second key: sit, drink, eat, light. */ also?: boolean }
export const idle = (): Input => ({ forward: 0, strafe: 0, run: false, yaw: 0, pitch: 0, use: false, throwIt: false, spin: 0 });
export interface Leaf { body: RapierNS.RigidBody; hinge: [number, number]; dir: number; width: number; swing: number; make?: Door['leaves'][0]['make']; /** How far it folds back before touching something. */ wide: number }
export interface DoorState { def: Door; leaves: Leaf[]; t: number; target: number; way: 1 | -1; /** How it is left when nobody is using it, and how long it has been clear. */ rest: 0 | 1; clear: number }
export interface Item { def: Movable; body: RapierNS.RigidBody; half: Vec3; colliders: number[]; /** Who is sitting on it. */ by: Person | null; /** A lamp that burns. */ lit: boolean; /** How full a cup is, and how full it is being poured. */ wine: number; full: number; /** How often something has been bitten. */ bites: number; /** Whether the lamps of the room it belongs to are burning. */ room?: boolean }
/** A real walk, in metres a second. */
const STROLL = 1.9;
/** Stands for the visitor wherever a place or a chair must know who has it. */
export const VISITOR = { def: { id: '', name: 'You' }, remark: () => false } as unknown as Person;
export type Stand = NonNullable<World['stands']>[number];
/** Something heard once: a knock, a door, wine being poured. */
export interface Noise { what: 'knock' | 'bar' | 'open' | 'shut' | 'pour' | 'sip' | 'bite' | 'light' | 'snuff' | 'clap' | 'sit' | 'grab' | 'drop'; at: Vec3; loud: number; id?: string }
export type Target = { kind: 'door'; door: DoorState } | { kind: 'item'; item: Item } | { kind: 'person'; person: Person } | { kind: 'task'; task: Task } | { kind: 'stand'; stand: Stand } | null;
interface Talk { def: Scene; here: Person[]; i: number; /** The line before which it has already been quiet. */ rest?: number; /** Has a piece been played since the last line, and for how long there has been none. */ heard?: boolean; dry?: number; /** For how long the next speaker has been missing. */ late?: number; gap: number; hold: number; done: number; now: Person | null }
/** What is remembered between visits. */
export interface Saved { v: 1; hours: number; days: number; pos: Vec3; yaw: number; doors: Record<string, [number, number]>; items: Record<string, number[]>; people: Record<string, { met: number; said: string[] }>; scenes: Record<string, [number, number]>; harvest?: Record<string, number>; cart?: CartSaved; lamps?: Record<string, boolean>; /** Movable lamps the other way from how the household has them, wine left in cups, and what has been eaten from. */ lit?: string[]; wine?: Record<string, number>; eaten?: Record<string, number>; friend?: boolean }
interface Obb { x: number; z: number; yaw: number; hw: number; hd: number; owner: unknown }

/** The whole world without graphics. Runs the same in the browser and in Node. */
export class Sim {
  readonly pos: Vec3; yaw: number; pitch = 0; node: number; vel: [number, number] = [0, 0]; groundY = 0; grounded = true;
  readonly doors: DoorState[] = []; readonly items: Item[] = []; readonly people: Person[] = [];
  held: { item: Item; mode: 'carry' | 'drag' | 'place'; rel: [number, number]; relYaw: number; frame: number; lag: number; time: number; put: Vec3; spin: number } | null = null;
  target: Target = null; hours: number; clock = 12; ticks = 0; days = 0; quiet = 0;
  readonly spots = new Map<string, Spot>(); readonly booked = new Map<string, Person>(); readonly scenes = new Map<string, Talk>(); /** Seconds each recorded line lasts. */ voice: Record<string, number> | null = null; /** Tells the screen and the loudspeaker that someone has spoken. */ onSpeech: ((who: Person, line: { id: string; text: string }) => void) | null = null; /** Metres a second, and the height of the eyes. */ settings = { walk: USUAL.walk, run: USUAL.run, eye: USUAL.eye };
  /** How many times faster than people really walk the visitor goes: what was made for a real walk (loads, footsteps, the fright of animals) is measured by it. */ get brisk() { return Math.max(1, this.settings.walk / STROLL); }
  /** Counters the tests read. */
  stats = { lostGround: 0, itemsReset: 0, offMap: 0 };
  readonly physics: RapierNS.World; readonly world: World; readonly built: Built[]; readonly nav: NavMesh;
  /** Grapes, pulp and juice by weight, the ox cart, and whoever leads it. */
  readonly harvest: Harvest; readonly cart: Cart | null; driver: Person | null = null; /** What the visitor has taken on to carry. */ burden: Hands | null = null; /** Goes at the windlass the visitor has given and still to be turned, by task. */ readonly turns = new Map<string, number>(); /** Seconds the hens still have grain to peck at, and where it lies. */ grain = { t: 0, at: [0, 0] as [number, number] }; /** The table in the aviary that turns like a wheel: how far round and how fast. */ readonly wheel = { a: 0, v: 0 }; /** Fruit in the visitor's hand: how often bitten, seconds since the last bite and since it was picked. */ snack: { kind: string; bites: number; t: number; age: number } | null = null; /** Bunches just cut, for the picture. */ readonly cuts: Vec3[] = [];
  /** Lamps, room by room. */ readonly lamps: Lamps; /** What was heard since the last time of asking. */ private readonly heard: Noise[] = []; /** The visitor's own seat: `k` runs from standing (0) to settled (1). */ seat: { spot: Spot; at: Vec3; yaw: number; high: number; k: number; out: boolean; item: Item | null } | null = null; /** A bench one is looking at. */ bench: Spot | null = null; /** A sip or a bite under way. */ gulp: { item: Item; t: number; drink: boolean } | null = null; /** Someone has knocked and waits. */ knocked: { door: DoorState; t: number } | null = null;
  /** Flock, dog and birds, if the world has any. */ readonly creatures: Creatures | null;
  private readonly R: typeof RapierNS; private readonly body: RapierNS.RigidBody; private readonly byCollider = new Map<number, Target>();

  constructor(R: typeof RapierNS, world: World, built: Built[], nav: NavMesh, day: DayRecord | null = null) {
    this.R = R; this.world = world; this.built = built; this.nav = nav; this.hours = world.sky.startHour; this.harvest = new Harvest(world); this.cart = world.cart ? new Cart(world.cart, (x, z) => groundAt(world, x, z)) : null; if (day) { this.harvest.record = day; this.cart?.load(this.harvest.at(this.hours)); } this.yoked = this.wanted; this.lamps = new Lamps(world, this.hours);
    this.physics = new R.World({ x: 0, y: -9.81, z: 0 }); this.physics.timestep = DT;
    this.pos = [...world.spawn.at]; this.yaw = world.spawn.yaw; this.node = 0;
    this.addStatics(); this.physics.step(); world.doors.forEach(d => this.addDoor(d)); world.movables.forEach(m => this.addItem(m));
    this.body = this.physics.createRigidBody(R.RigidBodyDesc.kinematicPositionBased().setTranslation(0, .9, 0));
    this.physics.createCollider(R.ColliderDesc.capsule(.58, .24).setCollisionGroups(group(PLAYER, ITEM)), this.body);
    this.teleport(world.spawn.at, world.spawn.yaw); this.physics.step(); for (const q of world.spots) this.spots.set(q.id, q); for (const q of world.scenes) this.scenes.set(q.id, { def: q, here: [], i: 0, gap: 0, hold: 0, done: -99, now: null });
    world.people.forEach((p, i) => this.people.push(new Person(p, this, i + 1))); this.creatures = world.creatures ? new Creatures(world, built) : null;
  }

  private addStatics() {
    const { R, physics, world } = this; const g = group(STATIC, ITEM);
    const cuboid = (x: number, y0: number, z: number, w: number, h: number, d: number, rot = 0) =>
      physics.createCollider(R.ColliderDesc.cuboid(w / 2, h / 2, d / 2).setTranslation(x, y0 + h / 2, z).setRotation({ x: 0, y: Math.sin(rot / 2), z: 0, w: Math.cos(rot / 2) }).setCollisionGroups(g).setFriction(.8));
    for (const b of this.built) for (const s of b.solids) { const [x, z] = b.toWorld(s.x + s.w / 2, s.z + s.d / 2); cuboid(x, s.y0, z, s.w, s.y1 - s.y0, s.d, b.complex.rotY); }
    for (const p of world.props) if (p.solid) { if (p.shape === 'box') cuboid(p.at[0], p.at[1], p.at[2], p.size[0], p.size[1], p.size[2], p.rotY); else
      physics.createCollider(R.ColliderDesc.cylinder(p.size[1] / 2, p.size[0] / 2).setTranslation(p.at[0], p.at[1] + p.size[1] / 2, p.at[2]).setCollisionGroups(g).setFriction(.8)); }
    for (const t of world.trees) physics.createCollider(R.ColliderDesc.cylinder(1.5, trunkRadius(t.kind)).setTranslation(t.at[0], groundAt(world, t.at[0], t.at[1]) + 1, t.at[1]).setCollisionGroups(g));
    for (const b of boundary(world.terrain)) cuboid(b.x, b.y - .6, b.z, b.w, 1.5, b.d);
    const t = buildTerrain(world.terrain); physics.createCollider(R.ColliderDesc.trimesh(new Float32Array(t.positions), new Uint32Array(t.indices)).setCollisionGroups(g).setFriction(.9));
  }
  private addDoor(def: Door) {
    const { R, physics } = this; const s: DoorState = { def, leaves: [], t: def.open ? 1 : 0, target: def.open ? 1 : 0, way: 1, rest: def.open ? 1 : 0, clear: 0 };
    for (const l of def.leaves) {
      let wide = 172; const room = (deg: number) => { const a = l.dir + l.swing * deg * Math.PI / 180; return !physics.intersectionWithShape({ x: l.hinge[0] + Math.cos(a) * l.width / 2, y: def.height / 2 + .1, z: l.hinge[1] + Math.sin(a) * l.width / 2 }, yRot(-a), new R.Cuboid(l.width / 2 - .02, def.height / 2 - .1, .028), undefined, group(0xffff, STATIC)); };
      for (let deg = 30; deg <= 172; deg += 2) if (!room(deg)) { wide = deg - 4; break; }
      const leaf = { hinge: l.hinge, dir: l.dir, width: l.width, swing: l.swing, make: l.make, wide: wide * Math.PI / 180 } as Leaf, a = leafAngle(leaf, s.t, 1);
      const body = physics.createRigidBody(R.RigidBodyDesc.kinematicPositionBased().setTranslation(l.hinge[0], 0, l.hinge[1]).setRotation(yRot(-a)));
      const c = physics.createCollider(R.ColliderDesc.cuboid(l.width / 2, def.height / 2, .03).setTranslation(l.width / 2, def.height / 2 + .01, 0).setCollisionGroups(group(DOOR, ITEM)), body);
      leaf.body = body; s.leaves.push(leaf); this.byCollider.set(c.handle, { kind: 'door', door: s });
    }
    this.doors.push(s);
  }
  private addItem(def: Movable) {
    const { R, physics } = this; const y = def.at[1] + groundAt(this.world, def.at[0], def.at[2]);
    const d = (def.perched ? R.RigidBodyDesc.fixed() : R.RigidBodyDesc.dynamic()).setTranslation(def.at[0], y + .01, def.at[2]).setRotation(yRot(def.rotY ?? 0)).setCcdEnabled(true).setLinearDamping(def.how === 'drag' ? 2 : .2).setAngularDamping(def.how === 'drag' ? 4 : .6);
    if (def.how === 'drag') d.enabledRotations(false, true, false);
    const body = physics.createRigidBody(d); const vol = def.parts.reduce((s, p) => s + p.size[0] * p.size[1] * p.size[2], 0);
    let hx = 0, hz = 0, top = 0; const item: Item = { def, body, half: [0, 0, 0], colliders: [], by: null, lit: !!def.lamp?.lit, wine: def.cup ? 1 : 0, full: 0, bites: 0 };
    for (const p of def.parts) {
      const c = physics.createCollider(R.ColliderDesc.cuboid(p.size[0] / 2, p.size[1] / 2, p.size[2] / 2).setTranslation(...p.at).setMass(def.mass * p.size[0] * p.size[1] * p.size[2] / vol).setFriction(def.how === 'drag' ? .7 : .6).setRestitution(.05).setCollisionGroups(group(ITEM, STATIC | DOOR | ITEM | PLAYER)), body);
      item.colliders.push(c.handle); this.byCollider.set(c.handle, { kind: 'item', item }); hx = Math.max(hx, Math.abs(p.at[0]) + p.size[0] / 2); hz = Math.max(hz, Math.abs(p.at[2]) + p.size[2] / 2); top = Math.max(top, p.at[1] + p.size[1] / 2);
    }
    item.half = [hx, top / 2, hz]; this.items.push(item);
  }

  teleport(at: Vec3, yaw: number) {
    const y = groundAt(this.world, at[0], at[2]); const r = findNearestPoly(createFindNearestPolyResult(), this.nav, [at[0], y, at[2]], [1.5, 1.5, 1.5], DEFAULT_QUERY_FILTER);
    if (!r.success) throw new Error(`No walkable ground at ${at}`);
    this.release(); this.wade = null; this.standUp(); this.node = r.nodeRef; this.pos[0] = r.position[0]; this.pos[1] = r.position[1]; this.pos[2] = r.position[2]; this.yaw = yaw; this.pitch = 0; this.vel = [0, 0];
    this.body.setTranslation({ x: this.pos[0], y: this.pos[1] + .9, z: this.pos[2] }, true); this.groundY = this.pos[1];
  }
  /** Treading grapes: the visitor's eyes are in the tank while their body keeps its place beside it. `k` runs from outside (0) to inside (1). */
  wade: { task: Task; k: number; t: number; out: boolean } | null = null;
  private tread(input: Input) {
    const w = this.wade!; w.t += DT; w.k = clamp(w.k + (w.out ? -DT : DT) / 1.1, 0, 1); if (w.k > .95 && !w.out) { const j = w.task.does; this.harvest.turn(j.from!, j.to!, j.kg * DT); if (input.forward || input.strafe) w.out = true; } if (w.out && w.k <= 0) this.wade = null;
  }
  get eye(): Vec3 {
    const w = this.wade, h = this.groundY + this.settings.eye, ease = (v: number) => { const c = clamp(v, 0, 1); return c * c * (3 - 2 * c); }; if (this.seat) { const s = this.seat, k = ease(s.k), over = ease(s.k * 1.25); return [this.pos[0] + (s.at[0] - this.pos[0]) * over, h + (s.at[1] + s.high - h) * k, this.pos[2] + (s.at[2] - this.pos[2]) * over]; } if (!w) return [this.pos[0], h, this.pos[2]];
    const a = w.task.wade!, up = ease(w.k * 1.7), over = ease((w.k - .25) / .75), beat = w.t * Math.PI / .74, on = ease((w.k - .8) / .2), top = this.groundY + a[1] + this.settings.eye;
    return [this.pos[0] + (a[0] - this.pos[0]) * over + Math.sin(beat) * .022 * on, h + (top - h) * up + .22 * Math.sin(Math.PI * clamp(w.k, 0, 1)) - .035 * Math.abs(Math.sin(beat)) * on, this.pos[2] + (a[2] - this.pos[2]) * over];
  }
  get look(): Vec3 { const c = Math.cos(this.pitch); return [Math.cos(this.yaw) * c, Math.sin(this.pitch), Math.sin(this.yaw) * c]; }
  /** Id of the room the visitor stands in, or '' out of doors. */
  roomId(): string { for (const b of this.built) { const id = b.roomAt(this.pos[0], this.pos[2], this.groundY + 1); if (id) return id; } return ''; }
  /** Id of the room at a place, or '' out of doors and within walls. */
  roomAt(x: number, z: number): string { for (const b of this.built) { const id = b.roomAt(x, z); if (id) return id; } return ''; }
  /** Under a ceiling. */
  get indoors() { const id = this.roomId(); return !!id && this.world.complexes.some(c => c.rooms.some(r => r.id === id && r.ceil !== null)); }
  private readonly known = new Map<string, Rect[]>();
  /** The floor areas of some rooms. */
  rects(ids: string[]) { return ids.flatMap(id => { let r = this.known.get(id); if (!r) this.known.set(id, r = this.world.complexes.filter(c => !c.rotY).flatMap(c => c.rooms.filter(q => q.id === id).flatMap(q => [q.rect, ...(q.also ?? [])]))); return r; }); }
  private lastName = 'Estate';
  roomName(): string {
    for (const b of this.built) { const id = b.roomAt(this.pos[0], this.pos[2], this.groundY + 1); if (id === '') return this.lastName; if (id) return this.lastName = b.complex.rooms.find(r => r.id === id)!.name; }
    return this.lastName = this.world.areas.find(a => { const [x, z, w, d] = a.rect; return this.pos[0] > x && this.pos[0] < x + w && this.pos[2] > z && this.pos[2] < z + d; })?.name ?? 'Estate';
  }

  step(input: Input) {
    this.ticks++; this.hours += DT * this.clock / 3600; if (this.hours >= 24) { this.hours -= 24; this.days++; } this.quiet -= DT; this.yaw = input.yaw; this.pitch = clamp(input.pitch, -1.5, 1.5);
    this.night(); this.lamps.tick(this.hours); this.moveDoors(); this.moveCart(); this.stable(); if (this.wade) this.tread(input); if (this.seat) this.settle(input); this.movePlayer(this.wade || this.seat ? { ...input, forward: 0, strafe: 0 } : input); for (const p of this.people) p.tick(this, DT); this.creatures?.tick(this, DT); this.lend(); this.harvest.tick(DT); this.converse(); this.attend();
    if (input.also) this.second()?.run(); else if (input.use) this.use(); else if (input.throwIt) { if (this.burden) this.layDown(); else if (this.snack) this.snack = null; else this.throwHeld(); }
    this.moveHeld(input);
    this.body.setNextKinematicTranslation({ x: this.pos[0], y: this.groundY + .9, z: this.pos[2] });
    this.physics.step();
    for (const i of this.items) { const p = i.body.translation(); if (p.y < -9 || !Number.isFinite(p.y)) { this.stats.itemsReset++; if (this.held?.item === i) this.release(); i.body.setTranslation({ x: i.def.at[0], y: i.def.at[1] + .05, z: i.def.at[2] }, true); i.body.setLinvel({ x: 0, y: 0, z: 0 }, true); } }
    if (this.ticks % 3 === 0) this.findTarget();
  }

  // ---- the harvest
  /** Before dawn the stores are as they were the day before: the harvest goes on for nine days, all much alike. */
  private night() { const h = this.hours, was = h - DT * this.clock / 3600; if (was < NIGHT && h >= NIGHT) { this.harvest.reset(); this.cart?.put(this.cart.def.start); this.burden = null; for (const p of this.people) if (p.hands) p.hands = null; for (const i of this.items) { i.bites = 0; if (i.def.cup) i.wine = 1; } }
    // the watch is called out as it changes
    const sky = this.world.sky, now = watchOf(sky, h); if (now !== watchOf(sky, was) && now > 0) { const w = this.world.watchdog && this.people.find(p => p.def.id === this.world.watchdog!.with); if (w && !w.asleep && !w.speech) { const said = w.def.lines.filter(l => l.when === 'watch'); if (said.length) w.say(this, said[(now - 1) % said.length], w); } } }
  /** Are the oxen at the cart? They change places only while nobody is looking. */ yoked = false;
  private get wanted() { const c = this.cart; return !!c && (c.at !== c.def.start || this.hours >= 5.9 && this.hours < 17.75); }
  /** Out of the visitor's sight: far off, or behind them. */ unseen(x: number, z: number, far = 70) { const dx = x - this.pos[0], dz = z - this.pos[2], d = Math.hypot(dx, dz); return d > far || d > 7 && (dx * Math.cos(this.yaw) + dz * Math.sin(this.yaw)) / d < .3; }
  private stable() { if (this.ticks % 60 || this.wanted === this.yoked) return; const c = this.cart!; if (this.unseen(...c.yoke) && this.world.beasts.every(b => !b.yoke || this.unseen(...b.home))) this.yoked = !this.yoked; }
  /** Where each beast stands just now. */
  herd() { const c = this.cart; return this.world.beasts.map(b => { if (!b.yoke || !this.yoked || !c) return { b, at: b.home, yaw: b.yaw, led: false }; const yaw = c.yaw + wrap(c.heading - c.yaw) * .75, k = .72 * (b.scale ?? 1), s = b.yoke * .54; return { b, at: [c.yoke[0] - Math.cos(yaw) * k - Math.sin(yaw) * s, c.yoke[1] - Math.sin(yaw) * k + Math.cos(yaw) * s] as [number, number], yaw, led: true }; }); }
  private moveCart() { const c = this.cart; if (c && this.ticks % 60 === 0 && c.at === c.def.start && this.harvest.cap.has('empties') && ![...this.people.map(p => p.hands), this.burden].some(w => w?.back)) this.harvest.amount.set('empties', this.harvest.cap.get('empties')! - Math.ceil(this.harvest.get('cart') / 20 - 1e-6)); /* no basket is ever lost */ if (!c?.goal) return; if (!this.driver) { c.v = 0; return; } const d = this.driver; c.tick(DT, [this.pos, ...this.people.filter(p => p !== d).map(p => p.pos)]); }
  setOff(who: Person, stop: string) { this.driver = who; if (this.cart && this.cart.goal !== stop) this.cart.go(stop); }
  /** Where a task is at this moment, or null while it cannot be done. */
  taskAt(t: Task): Vec3 | null {
    if (t.wheel) { const [x, z, r] = t.wheel, dx = this.pos[0] - x, dz = this.pos[2] - z, d = Math.hypot(dx, dz) || 1; return [x + dx / d * r, t.at[1], z + dz / d * r]; }
    if (t.rows) { const [ex, ey, ez] = this.eye, [dx, dy, dz] = this.look, k = t.rows.z.reduce((b, z) => Math.abs(z - ez - dz) < Math.abs(b - ez - dz) ? z : b), far = Math.abs(dz) > .12 ? (k - ez) / dz : -1, x = far > 0 && far < 2.6 ? ex + dx * far : ex + dx * .8; if (Math.abs(k - ez) > 1.9 || !t.rows.runs.some(([a, b]) => x > a && x < b)) return null; const g = groundAt(this.world, x, k); return [x, clamp(far > 0 && far < 2.6 ? ey + dy * far : ey, g + .55, g + 1.35), k]; }
    if (t.with) { const c = this.cart; if (!c || c.goal || t.stop && c.at !== t.stop) return null; const [x, z] = c.place(t.at[0], t.at[2]); return [x, groundAt(this.world, x, z) + t.at[1], z]; } return t.at; }
  /** Can the visitor help here now? */
  helps(t: Task) { const j = t.does, h = this.harvest; if (t.wheel) return !this.burden && !this.held && this.wheel.v < 1.1; if (t.fruit) return !this.burden && !this.held && !this.snack; if (t.rows) return !this.held && !this.snack && (!this.burden || !!this.burden.small && this.burden.kg < 7.8) && h.get(j.take!) >= j.kg; if (t.hens) return !this.burden && this.grain.t < 4; if (t.wade) return !this.burden && !this.wade && !this.held && h.get(j.from!) >= 6; if (j.take) return !this.burden && h.get(j.take) >= j.kg * .6; if (j.give) return !!this.burden && this.burden.kg > 0 && this.burden.what === j.what && h.room(j.give) >= this.burden.kg; if (j.put) return !!this.burden && this.burden.kg < .01 && this.burden.vessel === j.put; return !this.burden && h.get(j.from!) > 1 && (this.turns.get(t.id) ?? 0) < t.long * .5; }
  help(t: Task) {
    const j = t.does, h = this.harvest; if (!this.helps(t)) return; if (t.wheel) { this.wheel.v += .75; return; } if (t.fruit) { this.snack = { kind: t.fruit, bites: 0, t: 9, age: 0 }; return; }
    if (t.rows) { const at = this.taskAt(t); if (at) this.cuts.push(at); this.burden ??= { vessel: 'basket', what: j.what!, kg: 0, small: true }; this.burden.kg += h.take(j.take!, j.kg); return; } if (t.hens) { this.grain = { t: 45, at: t.toss ?? [this.pos[0] + Math.cos(this.yaw) * 1.6, this.pos[2] + Math.sin(this.yaw) * 1.6] }; return; }
    if (t.wade) { this.wade = { task: t, k: 0, t: 0, out: false }; return; }
    if (j.take) this.burden = { vessel: 'basket', what: j.what!, kg: h.take(j.take, j.kg), back: j.back }; else if (j.give) { this.burden!.kg -= h.give(j.give, this.burden!.kg); if (this.burden!.kg < 1e-6) { this.burden!.kg = 0; if (this.burden!.small) this.burden = null; } } else if (j.put) { if (j.into) h.give(j.into, 1); this.burden = null; } else this.turns.set(t.id, (this.turns.get(t.id) ?? 0) + t.long);
  }
  /** What the visitor has set going runs its course: a pull at the windlass presses as it turns. */
  private lend() { this.wheel.a = (this.wheel.a + this.wheel.v * DT) % (Math.PI * 2); this.wheel.v *= Math.exp(-DT * .32); if (this.wheel.v < .006) this.wheel.v = 0; if (this.snack) { this.snack.t += DT; this.snack.age += DT; if (this.snack.bites > 3 && this.snack.t > .85) this.snack = null; } this.grain.t = Math.max(0, this.grain.t - DT); for (const [id, left] of this.turns) { const t = this.world.tasks.find(q => q.id === id)!, m = Math.min(left, DT); this.harvest.turn(t.does.from!, t.does.to!, t.does.kg * m); if (left - m <= 0) this.turns.delete(id); else this.turns.set(id, left - m); } }
  /** Gives back what the visitor carries: grapes to where they came from, the basket to the cart. */
  layDown() { const l = this.burden; if (!l) return; this.burden = null; if (l.small) { this.harvest.give('rowend', l.kg); return; } if (l.kg > 0 && !this.harvest.give('cart', l.kg)) this.harvest.give('tank', l.kg); this.harvest.give('empties', 1); }

  // ---- walking
  private obstacles(who: { pos: Vec3; groundY: number } = this, reach = 2.6): Obb[] {
    const out: Obb[] = [], [px, , pz] = who.pos, me = who instanceof Person ? who : null, slip = !!me && me.squeeze > 0; // edging past someone of the household, never through furniture or the visitor
    for (const p of slip ? [this] : [this, ...this.people]) if (p !== who && !(p instanceof Person ? p.gone : this.seat && this.seat.k > .4) && Math.hypot(p.pos[0] - px, p.pos[2] - pz) < 2.6) {
      if (me && p instanceof Person) { // two of the household passing: each keeps to the right, and shoulders turn
        const dx = p.pos[0] - px, dz = p.pos[2] - pz, l = Math.hypot(dx, dz) || 1, meet = p.phase === 'walk' && Math.cos(p.yaw - me.yaw) < -.3 ? .16 : 0; out.push({ x: p.pos[0] + dz / l * meet, z: p.pos[2] - dx / l * meet, yaw: p.yaw, hw: .09, hd: .15, owner: p });
      } else out.push({ x: p.pos[0], z: p.pos[2], yaw: p.yaw, hw: .13, hd: .2, owner: p }); }
    if (!slip) for (const d of this.doors) for (const l of d.leaves) { if (Math.hypot(l.hinge[0] - px, l.hinge[1] - pz) > l.width + 1) continue; out.push(this.leafObb(d, l, d.t)); }
    if (this.cart && me !== this.driver) for (const b of this.cart.boxes(this.yoked)) if (Math.hypot(b.x - px, b.z - pz) < reach + 2) out.push({ ...b, owner: this.cart });
    const pen = this.world.creatures?.flock.gate; if (pen && who === this && this.creatures && this.creatures.gate < .6 && Math.hypot(pen.at[0] - px, pen.at[1] - pz) < reach + 1) out.push({ x: pen.at[0], z: pen.at[1], yaw: 0, hw: .1, hd: 1.1, owner: pen });
    for (const b of this.world.beasts) if (!(b.yoke && this.yoked) && Math.hypot(b.home[0] - px, b.home[1] - pz) < reach + 1.5) out.push({ x: b.home[0], z: b.home[1], yaw: b.yaw, hw: 1.12, hd: .34, owner: b });
    const dog = this.creatures?.watch; if (dog && !dog.loose && me && me.def.id !== this.world.watchdog!.with && Math.hypot(dog.dog.x - px, dog.dog.z - pz) < reach) out.push({ x: dog.dog.x, z: dog.dog.z, yaw: dog.dog.yaw, hw: .42, hd: .16, owner: dog }); // nobody steps over the dog on its chain
    for (const i of this.items) { if (this.held?.item === i || who === this && this.seat?.item === i) continue; const p = i.body.translation(); if (Math.hypot(p.x - px, p.z - pz) > reach || p.y > who.groundY + 1.6 || p.y + i.half[1] * 2 < who.groundY + .24) continue; const thin = me?.spot?.on === i.def.id ? .3 : 0; out.push({ x: p.x, z: p.z, yaw: bodyYaw(i.body), hw: Math.max(.02, i.half[0] - thin), hd: Math.max(.02, i.half[2] - thin), owner: i }); }
    return out;
  }
  /** Where to head next to reach (x, z) while going round open doors, people and moved furniture. Null when something blocks every way. */
  steer(x: number, z: number): [number, number] | null { return this.detour([[x, z]], this)?.at ?? null; }
  /** The shortest way round whatever stands nearby to any of the coming corners of a path. `skip` counts corners that can be left out. */
  detour(goals: [number, number][], who: { pos: Vec3; groundY: number; node: number }): { at: [number, number]; skip: number } | null {
    const [px, y, pz] = who.pos, near = this.obstacles(who).map(o => { // starting right beside something must not count as being in its way
      const c = Math.cos(o.yaw), s = Math.sin(o.yaw), u = Math.abs((px - o.x) * c + (pz - o.z) * s), v = Math.abs(-(px - o.x) * s + (pz - o.z) * c), a = o.hw + .27 - u, b = o.hd + .27 - v; if (a <= 0 || b <= 0) return o; return a < b ? { ...o, hw: Math.max(-.19, o.hw - a) } : { ...o, hd: Math.max(-.19, o.hd - b) }; });
    const crosses = (o: Obb, ax: number, az: number, bx: number, bz: number, grow: number) => { const c = Math.cos(o.yaw), s = Math.sin(o.yaw), L = (u: number, v: number) => [(u - o.x) * c + (v - o.z) * s, -(u - o.x) * s + (v - o.z) * c];
      const a = L(ax, az), b = L(bx, bz); let t0 = 0, t1 = 1; for (const [p, q, h] of [[a[0], b[0], o.hw + grow], [a[1], b[1], o.hd + grow]]) { const d = q - p; if (Math.abs(d) < 1e-6) { if (Math.abs(p) > h) return false; continue; } const u = (-h - p) / d, v = (h - p) / d; t0 = Math.max(t0, Math.min(u, v)); t1 = Math.min(t1, Math.max(u, v)); } return t0 < t1; };
    const [gx, gz] = goals[0]; if (!near.some(o => crosses(o, px, pz, gx, gz, .2))) return { at: goals[0], skip: 0 };
    interface Spot { x: number; z: number; node: number; cost: number; from: Spot | null; done: boolean; goal: number }
    const spot = (x: number, z: number, goal: number): Spot | null => { const r = findNearestPoly(createFindNearestPolyResult(), this.nav, [x, y, z], [.12, .6, .12], DEFAULT_QUERY_FILTER); return r.success && Math.hypot(r.position[0] - x, r.position[2] - z) < .04 && !near.some(o => this.clear(o, x, z, AGENT.radius - .05)) ? { x, z, node: r.nodeRef, cost: 1e9, from: null, done: false, goal } : null; };
    const start: Spot = { x: px, z: pz, node: who.node, cost: 0, from: null, done: false, goal: -1 }, all = [start];
    goals.forEach(([x, z], i) => { const s = spot(x, z, i); if (s) all.push(s); });
    for (const o of near) for (const e of [.33, .6]) for (const [u, v] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { const a = u * (o.hw + e), b = v * (o.hd + e), c = Math.cos(o.yaw), s = Math.sin(o.yaw), t = spot(o.x + a * c - b * s, o.z + a * s + b * c, -1); if (t) all.push(t); }
    for (;;) {
      let q: Spot | null = null; for (const s of all) if (!s.done && s.cost < (q?.cost ?? 1e9)) q = s; if (!q) return null; q.done = true;
      if (q.goal >= 0) { let first = q; while (first.from !== start) first = first.from!; return { at: [first.x, first.z], skip: first === q ? q.goal : 0 }; }
      for (const s of all) { if (s.done) continue; const d = Math.hypot(s.x - q.x, s.z - q.z), w = q.cost + Math.max(d, .05) + (s.goal > 0 ? 0 : s.goal === 0 && goals.length > 1 ? Math.hypot(goals[1][0] - s.x, goals[1][1] - s.z) : 0); if (w >= s.cost || near.some(o => crosses(o, q.x, q.z, s.x, s.z, .16) && !(q === start && this.clear(o, px, pz)))) continue;
        if (raycast(this.nav, q.node, [q.x, y, q.z], [s.x, y, s.z], DEFAULT_QUERY_FILTER).t < 1) continue; s.cost = w; s.from = q; }
    }
  }
  /** A careful way through moved furniture and people when the simple one round their corners fails: a small grid about the walker, searched cell by cell. */
  around(who: { pos: Vec3; groundY: number; node: number }, path: Vec3[]): { way: Vec3[]; skip: number } | null {
    const cell = .15, half = 24, wide = half * 2 + 1, near = this.obstacles(who, 4.6), [px, y, pz] = who.pos, span = half * cell - .1, ok = new Int8Array(wide * wide);
    const free = (x: number, z: number, h = y) => { if (near.some(o => this.clear(o, x, z, .235))) return false; const r = findNearestPoly(createFindNearestPolyResult(), this.nav, [x, h, z], [.06, .7, .06], DEFAULT_QUERY_FILTER); return r.success && Math.hypot(r.position[0] - x, r.position[2] - z) < .05; };
    let goal: [number, number] | null = null, skip = 0, ax = px, az = pz; for (let i = 0; i < path.length && !(goal && skip < i - 1); i++) { const [bx, , bz] = path[i]; if (Math.max(Math.abs(bx - px), Math.abs(bz - pz)) <= span) { if (free(bx, bz) || i === path.length - 1) { goal = [bx, bz]; skip = i + 1; } } else { for (let k = 10; k > 0; k--) { const x = ax + (bx - ax) * k / 10, z = az + (bz - az) * k / 10; if (Math.max(Math.abs(x - px), Math.abs(z - pz)) <= span && Math.hypot(x - px, z - pz) > 1 && free(x, z)) { goal = [x, z]; skip = i; break; } } break; } ax = bx; az = bz; } if (!goal) return null;
    const at = (i: number, j: number) => j * wide + i, X = (i: number) => px + (i - half) * cell, Z = (j: number) => pz + (j - half) * cell, pass = (i: number, j: number) => { const k = at(i, j); if (!ok[k]) ok[k] = Math.hypot(X(i) - px, Z(j) - pz) < .2 || Math.hypot(X(i) - goal![0], Z(j) - goal![1]) < .12 || free(X(i), Z(j)) ? 1 : 2; return ok[k] === 1; };
    const gi = clamp(Math.round((goal[0] - px) / cell) + half, 0, wide - 1), gj = clamp(Math.round((goal[1] - pz) / cell) + half, 0, wide - 1), cost = new Float32Array(wide * wide).fill(1e9), from = new Int32Array(wide * wide).fill(-1), open: [number, number, number][] = [[0, half, half]]; cost[at(half, half)] = 0; let found = false;
    while (open.length) { let b = 0; for (let k = 1; k < open.length; k++) if (open[k][0] < open[b][0]) b = k; const [, i, j] = open.splice(b, 1)[0], c = cost[at(i, j)]; if (i === gi && j === gj) { found = true; break; }
      for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) { const u = i + di, v = j + dj; if (!di && !dj || u < 0 || v < 0 || u >= wide || v >= wide) continue; const w = c + Math.hypot(di, dj); if (w >= cost[at(u, v)] || !pass(u, v) || di && dj && !(pass(i + di, j) && pass(i, j + dj))) continue; cost[at(u, v)] = w; from[at(u, v)] = at(i, j); open.push([w + Math.hypot(u - gi, v - gj), u, v]); } }
    if (!found) return null; const cells: [number, number][] = [goal]; for (let k = from[at(gi, gj)]; k >= 0 && k !== at(half, half); k = from[k]) cells.unshift([X(k % wide), Z(Math.floor(k / wide))]);
    const sees = (a: [number, number], b: [number, number]) => { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .08); for (let k = 1; k < n; k++) { const x = a[0] + (b[0] - a[0]) * k / n, z = a[1] + (b[1] - a[1]) * k / n; if (Math.hypot(x - px, z - pz) > .2 && !free(x, z)) return false; } return true; };
    const way: [number, number][] = []; let a: [number, number] = [px, pz]; for (let k = 0; k < cells.length;) { let far = k; for (let m = cells.length - 1; m > k; m--) if (sees(a, cells[m])) { far = m; break; } way.push(a = cells[far]); k = far + 1; } return { way: way.map(([x, z]) => [x, y, z] as Vec3), skip };
  }
  /** For somebody the ox cart has stopped for: a way out of its road, to a place where it can pass. Between gateposts there is no room for both. */
  aside(who: Person): Vec3[] | null {
    const c = this.cart; if (!c?.goal || !this.driver || who === this.driver || c.waiting < .8) return null; const [on, off] = c.from(who.pos[0], who.pos[2]); if (on < .2 || on > 5.2 || Math.abs(off) > 1.4) return null;
    const near = this.obstacles(who, 6); let best: Vec3[] | null = null, least = 1e9;
    for (const f of [0, .8, 1.6, 2.6, 3.8, 5.2, 7]) for (const side of [1.65, -2.2]) { // the carter walks on the left
      const at = c.beside(on + f, side); if (!at || near.some(o => this.clear(o, at[0], at[1])) || this.people.some(p => p !== who && !p.gone && Math.hypot(p.pos[0] - at[0], p.pos[2] - at[1]) < .7)) continue;
      const r = findNearestPoly(createFindNearestPolyResult(), this.nav, [at[0], who.pos[1], at[1]], [.1, .7, .1], DEFAULT_QUERY_FILTER); if (!r.success || Math.hypot(r.position[0] - at[0], r.position[2] - at[1]) > .05) continue;
      const way = findPath(this.nav, [...who.pos], r.position, [1.2, 1.5, 1.2], DEFAULT_QUERY_FILTER).path.map(q => [...q.position] as Vec3).slice(1), end = way.at(-1); if (!end || Math.hypot(end[0] - at[0], end[2] - at[1]) > .15) continue;
      const long = way.reduce((n, q, i) => n + Math.hypot(q[0] - (i ? way[i - 1] : who.pos)[0], q[2] - (i ? way[i - 1] : who.pos)[2]), 0); if (long < least && long < 12) { least = long; best = way; }
    }
    return best;
  }
  /** Has the cart gone by? */
  passed(who: Person) { const c = this.cart; return !c?.goal || c.past(who.pos[0], who.pos[2]); }
  /** Pushes a step to (x, z) out of anything it would touch. */
  keepClear(who: { pos: Vec3; groundY: number }, x: number, z: number): [number, number] { const near = this.obstacles(who), x0 = who.pos[0], z0 = who.pos[2]; for (let i = 0; i < 3; i++) for (const o of near) { const p = this.clear(o, x, z); if (p) { x += p[0]; z += p[1]; } } const m = Math.hypot(x - x0, z - z0), cap = .03; return m > cap ? [x0 + (x - x0) * cap / m, z0 + (z - z0) * cap / m] : [x, z]; }
  /** True when no wall stands between two people's eyes. */
  clearView(a: Vec3, b: Vec3) { const dx = b[0] - a[0], dz = b[2] - a[2], d = Math.hypot(dx, dz) || 1; return !this.physics.castRay(new this.R.Ray({ x: a[0], y: a[1] + 1.55, z: a[2] }, { x: dx / d, y: 0, z: dz / d }), d, true, undefined, group(0xffff, STATIC | DOOR)); }
  /** How far one can look level from a point before a wall, up to `max` metres. */
  open(x: number, y: number, z: number, dx: number, dz: number, max: number) { const l = Math.hypot(dx, dz) || 1, h = this.physics.castRay(new this.R.Ray({ x, y, z }, { x: dx / l, y: 0, z: dz / l }), max, true, undefined, group(0xffff, STATIC)); return h ? h.timeOfImpact : max; }
  floorAt(p: Vec3) { const h = this.physics.castRay(new this.R.Ray({ x: p[0], y: p[1] + .7, z: p[2] }, { x: 0, y: -1, z: 0 }), 1.6, true, undefined, group(0xffff, STATIC)); return h ? p[1] + .7 - h.timeOfImpact : null; }
  private leafObb(d: DoorState, l: Leaf, t: number): Obb { const a = leafAngle(l, t, d.way); return { x: l.hinge[0] + Math.cos(a) * l.width / 2, z: l.hinge[1] + Math.sin(a) * l.width / 2, yaw: a, hw: l.width / 2, hd: .035, owner: d }; }
  /** How far a circle at (x, z) must move to clear a box, or null. */
  private clear(o: Obb, x: number, z: number, r = AGENT.radius - .03): [number, number, number] | null {
    const c = Math.cos(o.yaw), s = Math.sin(o.yaw), dx = x - o.x, dz = z - o.z, lx = dx * c + dz * s, lz = -dx * s + dz * c;
    const qx = clamp(lx, -o.hw, o.hw), qz = clamp(lz, -o.hd, o.hd); let nx = lx - qx, nz = lz - qz, d = Math.hypot(nx, nz), depth: number;
    if (d > r) return null;
    if (d > 1e-5) { depth = r - d; nx /= d; nz /= d; } else { const ex = o.hw - Math.abs(lx), ez = o.hd - Math.abs(lz); if (ex < ez) { nx = Math.sign(lx) || 1; nz = 0; depth = ex + r; } else { nx = 0; nz = Math.sign(lz) || 1; depth = ez + r; } }
    return [(nx * c - nz * s) * depth, (nx * s + nz * c) * depth, depth];
  }
  private movePlayer(input: Input) {
    const c = Math.cos(this.yaw), s = Math.sin(this.yaw), len = Math.hypot(input.forward, input.strafe) || 1, k = Math.min(1, Math.hypot(input.forward, input.strafe)) / len;
    let speed = input.run ? this.settings.run : this.settings.walk; if (this.held) speed = this.held.mode === 'drag' ? Math.min(speed, 1.1) : Math.min(speed, 2.4 * this.brisk); if (this.burden) speed = Math.min(speed, (this.burden.small ? 2.4 : this.burden.kg > 0 ? 1.45 : STROLL) * this.brisk);
    let tx = (c * input.forward - s * input.strafe) * k * speed, tz = (s * input.forward + c * input.strafe) * k * speed;
    if (this.held?.mode === 'drag') { // a stuck couch holds you back
      const h = this.held, p = h.item.body.translation(), g = this.dragGoal(h), ex = g[0] - p.x, ez = g[1] - p.z, lag = Math.hypot(ex, ez); h.lag = lag;
      if (lag > .08) { const nx = ex / lag, nz = ez / lag, into = tx * nx + tz * nz; if (into > 0) { const cut = into * clamp((lag - .08) / .22, 0, 1); tx -= nx * cut; tz -= nz * cut; } }
    }
    const a = 1 - Math.exp(-14 * DT); this.vel[0] += (tx - this.vel[0]) * a; this.vel[1] += (tz - this.vel[1]) * a;
    const near = this.obstacles(); let x = this.pos[0] + this.vel[0] * DT, z = this.pos[2] + this.vel[1] * DT;
    for (let i = 0; i < 3; i++) for (const o of near) { const p = this.clear(o, x, z); if (p) { x += p[0]; z += p[1]; } }
    { const mx = x - this.pos[0], mz = z - this.pos[2], m = Math.hypot(mx, mz), cap = Math.max(.045, Math.hypot(...this.vel) * DT); if (m > cap) { x = this.pos[0] + mx * cap / m; z = this.pos[2] + mz * cap / m; } } // ease out of overlaps, never pop
    const r = moveAlongSurface(this.nav, this.node, [...this.pos], [x, this.pos[1], z], DEFAULT_QUERY_FILTER);
    if (!r.success) this.stats.offMap++;
    else {
      const depth = (ax: number, az: number) => near.reduce((m, o) => Math.max(m, this.clear(o, ax, az)?.[2] ?? 0), 0);
      const d1 = depth(r.position[0], r.position[2]);
      if (d1 < .02 || d1 <= depth(this.pos[0], this.pos[2]) + 1e-4) { this.vel[0] = (r.position[0] - this.pos[0]) / DT * .5 + this.vel[0] * .5; this.vel[1] = (r.position[2] - this.pos[2]) / DT * .5 + this.vel[1] * .5; const v = Math.hypot(...this.vel), most = Math.max(6, this.settings.run); if (v > most) { this.vel[0] *= most / v; this.vel[1] *= most / v; }
        this.pos[0] = r.position[0]; this.pos[1] = r.position[1]; this.pos[2] = r.position[2]; this.node = r.nodeRef; } else this.vel = [0, 0];
    }
    const hit = this.physics.castRay(new this.R.Ray({ x: this.pos[0], y: this.pos[1] + .7, z: this.pos[2] }, { x: 0, y: -1, z: 0 }), 1.6, true, undefined, group(0xffff, STATIC));
    this.grounded = !!hit; if (!hit) this.stats.lostGround++; const y = hit ? this.pos[1] + .7 - hit.timeOfImpact : this.pos[1];
    this.groundY += (y - this.groundY) * (1 - Math.exp(-16 * DT));
  }

  // ---- doors
  private moveDoors() {
    for (const d of this.doors) {
      if (d.target !== d.rest) { const [x, z] = this.doorMiddle(d); d.clear = d.clear < 0 ? d.clear + DT : [this, ...this.people].some(p => Math.hypot(p.pos[0] - x, p.pos[2] - z) < 1.35) ? 0 : d.clear + DT; if (d.clear > 1.1) { d.target = d.rest; d.clear = 0; this.noise('shut', [x, 1, z], d.leaves.length > 1 ? 1 : .6, d.def.id); } } // whoever opened it has gone through
      if (d.t === d.target) continue;
      const v = Math.sign(d.target - d.t) * DT / .9, t = v > 0 ? Math.min(d.target, d.t + v) : Math.max(d.target, d.t + v);
      const hits = (at: number) => d.leaves.reduce((m, l) => Math.max(m, this.clear(this.leafObb(d, l, at), this.pos[0], this.pos[2])?.[2] ?? 0), 0);
      const now = hits(t); if (now > .01 && now > hits(d.t)) continue; // wait for whoever is in the way
      d.t = t;
      for (const l of d.leaves) l.body.setNextKinematicRotation(yRot(-leafAngle(l, t, d.way)));
    }
  }
  /** Clears away what has been eaten up or is only laid at certain hours, and brings it back. What has a time comes and goes while nobody looks, or `now` when the clock has been moved. */
  private lay(now: boolean) {
    for (const i of this.items) {
      const n = i.def.food?.bites, w = i.def.laid, l = i.def.lamp?.with; if (l) { const on = this.lamps.burns(l); if (on !== i.room) { i.room = on; if (this.held?.item !== i) i.lit = on; } } if (!n && !w) continue; const eaten = !!n && i.bites >= n, there = i.body.isEnabled(); let gone = eaten;
      if (w && !eaten) { gone = !within(this.hours, ...w); if (gone === there && !now) { const p = i.body.translation(), at = there ? [p.x, p.z] : [i.def.at[0], i.def.at[2]], d = Math.hypot(at[0] - this.pos[0], at[1] - this.pos[2]); if (this.held?.item === i || d < 9 && (d < 3 || this.roomAt(at[0], at[1]) === this.roomId()) && ((at[0] - this.pos[0]) * Math.cos(this.yaw) + (at[1] - this.pos[2]) * Math.sin(this.yaw)) / d > .3 && !this.people.some(p => p.phase === 'at' && p.work === 'serve' && Math.hypot(p.pos[0] - at[0], p.pos[2] - at[1]) < 1.7)) continue; } }
      if (gone !== there) continue; if (gone && this.held?.item === i) this.release(); i.body.setEnabled(!gone); if (!gone) { i.body.setTranslation({ x: i.def.at[0], y: i.def.at[1] + groundAt(this.world, i.def.at[0], i.def.at[2]) + .02, z: i.def.at[2] }, true); i.body.setRotation(yRot(i.def.rotY ?? 0), true); i.body.setLinvel({ x: 0, y: 0, z: 0 }, true); i.body.setAngvel({ x: 0, y: 0, z: 0 }, true); }
    }
  }
  /** Puts the leaves of a door where it says they are, at once. */
  private hang(d: DoorState) { for (const l of d.leaves) { const q = yRot(-leafAngle(l, d.t, d.way)); l.body.setRotation(q, true); l.body.setNextKinematicRotation(q); } }
  private doorMiddle(d: DoorState): [number, number] { let x = 0, z = 0; for (const l of d.leaves) { x += l.hinge[0] + Math.cos(l.dir) * l.width / 2; z += l.hinge[1] + Math.sin(l.dir) * l.width / 2; } return [x / d.leaves.length, z / d.leaves.length]; }
  private swing(d: DoorState, open: 0 | 1, from: Vec3) {
    if (d.target !== open) { const [x, z] = this.doorMiddle(d); this.noise(open ? 'open' : 'shut', [x, 1, z], d.leaves.length > 1 ? 1 : .6, d.def.id); } d.target = open; d.clear = 0; if (!open || d.t > 0) return;
    const l = d.leaves[0], side = Math.cos(l.dir) * (from[2] - l.hinge[1]) - Math.sin(l.dir) * (from[0] - l.hinge[0]); d.way = side * l.swing > 0 ? -1 : 1;
  }
  /** Is this door barred for the night? */
  barred(d: DoorState) { const b = d.def.bar; return !!b && !d.rest && !d.target && within(this.hours, ...b.hours); }
  /** Is the visitor on the wrong side of it? */
  shutOut(d: DoorState) { const b = d.def.bar!, [x, z] = this.doorMiddle(d); return (this.pos[0] - x) * b.out[0] + (this.pos[2] - z) * b.out[1] > 0; }
  /** Knocking brings whoever keeps the door, awake or not. */
  private knock(d: DoorState) { const [x, z] = this.doorMiddle(d); this.noise('knock', [x, 1.4, z], 1); if (this.knocked) return; this.knocked = { door: d, t: 0 }; const b = d.def.bar!; this.people.find(p => p.def.id === b.by)?.come({ at: () => ({ x: b.at[0], z: b.at[1], yaw: b.at[2] }), step: { at: '', do: 'idle', for: [8, 10], carry: 'lantern', open: d.def.id, say: 'knock' } }); }
  /** Lets somebody in: the door stands open for a while and is then shut again. */
  admit(id: string, by: Person) { const d = this.doors.find(q => q.def.id === id)!, [x, z] = this.doorMiddle(d); this.noise('bar', [x, 1.2, z], 1); this.swing(d, 1, by.pos); d.clear = -5; this.knocked = null; }
  toggle(d: DoorState) { if (this.barred(d)) { if (this.shutOut(d)) { this.knock(d); return; } const [x, z] = this.doorMiddle(d); this.noise('bar', [x, 1.2, z], 1); this.swing(d, 1, this.pos); d.clear = -3; const k = this.people.find(p => p.def.id === d.def.bar!.by); if (k && Math.hypot(k.pos[0] - x, k.pos[2] - z) < 9) k.remark(this, 'unbar', 30); return; } this.swing(d, d.target ? 0 : 1, this.pos); d.rest = d.target as 0 | 1; }
  setDoor(id: string, open: boolean, by: Person) { const d = this.doors.find(q => q.def.id === id)!; d.rest = open ? 1 : 0; this.swing(d, d.rest, by.pos); }
  /** Someone coming up to a shut door opens it. True while they must wait for it. */
  doorway(who: Person, ahead: [number, number][]): boolean {
    for (const d of this.doors) {
      if (d.t > .82 && d.target) continue; const [mx, mz] = this.doorMiddle(d); if (Math.hypot(mx - who.pos[0], mz - who.pos[2]) > 2.6) continue;
      let ax = who.pos[0], az = who.pos[2], run = 0; for (const [bx, bz] of ahead) {
        const len = Math.hypot(bx - ax, bz - az); for (const l of d.leaves) { const ex = Math.cos(l.dir) * l.width, ez = Math.sin(l.dir) * l.width, k = (bx - ax) * ez - (bz - az) * ex; if (Math.abs(k) < 1e-6) continue;
          const t = ((l.hinge[0] - ax) * ez - (l.hinge[1] - az) * ex) / k, u = ((l.hinge[0] - ax) * (bz - az) - (l.hinge[1] - az) * (bx - ax)) / k; if (t < 0 || t > 1 || u < -.12 || u > 1.12) continue; const at = run + t * len; if (at < 1.5 && !d.target) this.swing(d, 1, who.pos); if (at < .78) return true; }
        run += len; ax = bx; az = bz; if (run > 1.6) break; }
    }
    return false;
  }

  // ---- places to sit, lie and work
  /** Where a spot is right now, or null while it cannot be used. */
  spotAt(s: Spot): { at: Vec3; yaw: number } | null {
    if (s.with) { const c = this.cart; if (!c || c.goal && !(this.driver && this.booked.get(s.id) === this.driver) && s.at[0] < c.def.pole - 1) return null; const [x, z] = c.place(s.at[0], s.at[2]); return { at: [x, groundAt(this.world, x, z) + s.at[1], z], yaw: wrap(c.yaw + s.yaw) }; } if (!s.on) return { at: s.at, yaw: s.yaw };
    const i = this.items.find(q => q.def.id === s.on)!; if (i.by && s.pose !== 'stand' || !this.stands(i)) return null; let x: number, z: number, y: number, yaw: number;
    if (s.tuck) { if (!i.by && !this.atHome(i, .13)) return null; [x, , z] = i.def.at; y = groundAt(this.world, x, z); yaw = Math.PI / 2 - (i.def.rotY ?? 0); } else { const p = i.body.translation(); x = p.x; y = p.y; z = p.z; yaw = Math.PI / 2 + bodyYaw(i.body); }
    const c = Math.cos(yaw), n = Math.sin(yaw), [a, , b] = s.at; return { at: [x + n * a + c * b, y, z - c * a + n * b], yaw: wrap(yaw + s.yaw) };
  }
  private atHome(i: Item, far: number) { const p = i.body.translation(); return this.held?.item !== i && Math.hypot(p.x - i.def.at[0], p.z - i.def.at[2]) < far && Math.abs(p.y - i.def.at[1] - groundAt(this.world, i.def.at[0], i.def.at[2])) < .1 && Math.abs(wrap(bodyYaw(i.body) + (i.def.rotY ?? 0))) < .25; }
  inPlace(id: string) { const i = this.items.find(q => q.def.id === id); return !i || this.atHome(i, .15); }
  /** Upright on the floor and in nobody's hands. */
  stands(i: Item) { if (this.held?.item === i) return false; const p = i.body.translation(), q = i.body.rotation(); return 1 - 2 * (q.x * q.x + q.z * q.z) > .985 && Math.abs(p.y - groundAt(this.world, p.x, p.z)) < .12; }
  take(i: Item, by: Person) { i.by = by; i.body.setBodyType(this.R.RigidBodyType.KinematicPositionBased, true); }
  free(i: Item) { i.by = null; i.body.setBodyType(this.R.RigidBodyType.Dynamic, true); i.body.setLinvel({ x: 0, y: 0, z: 0 }, true); i.body.setAngvel({ x: 0, y: 0, z: 0 }, true); }
  /** Back where it was first put: for a chair whose sitter is lifted off it, when the clock is moved by hand. */
  home(i: Item) { const p = i.body.translation(); i.body.setTranslation({ x: i.def.at[0], y: p.y, z: i.def.at[2] }, true); }
  /** Slides a chair with someone on it, measured from where it was first put. */
  shift(i: Item, [dx, dz]: [number, number]) { const p = i.body.translation(), x = i.def.at[0] + dx, z = i.def.at[2] + dz, l = Math.hypot(x - p.x, z - p.z), k = l > .02 ? .02 / l : 1; i.body.setNextKinematicTranslation({ x: p.x + (x - p.x) * k, y: p.y, z: p.z + (z - p.z) * k }); }

  // ---- sitting, eating, drinking, lamps
  noise(what: Noise['what'], at: Vec3, loud: number, id?: string) { if (this.heard.length < 40) this.heard.push({ what, at: [...at], loud, id }); }
  noises() { return this.heard.splice(0); }
  private near(p: { x: number; y: number; z: number }): Vec3 { return [p.x, p.y, p.z]; }
  /** Takes a free place that someone of the house could also use. */
  sitDown(spot: Spot) {
    if (this.seat || this.wade || this.burden || this.booked.has(spot.id)) return; const w = this.spotAt(spot); if (!w) return; const f = [Math.cos(w.yaw), Math.sin(w.yaw)], lie = spot.pose === 'lie', item = spot.on ? this.items.find(i => i.def.id === spot.on)! : null, a = lie ? .46 : 0, b = lie ? .06 : .1;
    this.release(); this.seat = { spot, at: [w.at[0] + f[1] * a + f[0] * b, w.at[1], w.at[2] - f[0] * a + f[1] * b], yaw: w.yaw, high: (spot.top ?? .45) + (lie ? .47 : .72), k: 0, out: false, item }; this.booked.set(spot.id, VISITOR); if (item) this.take(item, VISITOR); this.noise('sit', this.seat.at, lie ? 1 : .6);
    let host: Person | null = null, d0 = 5; for (const p of this.people) { const d = Math.hypot(p.pos[0] - this.pos[0], p.pos[2] - this.pos[2]); if (d < d0 && p.notice > .4) { d0 = d; host = p; } } host?.remark(this, 'seat', 200);
  }
  private settle(input: Input) { const s = this.seat!; if (input.forward || input.strafe) s.out = true; s.k = clamp(s.k + (s.out ? -DT : DT) / (s.spot.pose === 'lie' ? 1.5 : 1.05), 0, 1); if (s.out && s.k <= 0) this.standUp(); }
  /** Gives the seat back at once. */
  private standUp() { const s = this.seat; if (!s) return; this.seat = null; this.booked.delete(s.spot.id); if (s.item) this.free(s.item); }
  /** A seat that goes with a chair or a couch, if nobody has it. */
  seatOn(i: Item) { if (i.by) return null; for (const s of this.spots.values()) if (s.on === i.def.id && s.pose !== 'stand' && !this.booked.has(s.id) && this.stands(i)) return s; return null; }
  /** Fills the visitor's cup, wherever it stands within reach of the jug, and any others there. */
  pour(by: Person) { let any = false; for (const i of this.items) { if (!i.def.cup) continue; const p = i.body.translation(); if (Math.hypot(p.x - by.pos[0], p.z - by.pos[2]) > 1.9) continue; if (i.wine < .7) { i.full = 1; any = true; if (Math.hypot(p.x - this.pos[0], p.z - this.pos[2]) < 2.2) by.remark(this, 'pour', 90); } } this.noise('pour', [by.pos[0], by.groundY + 1, by.pos[2]], any ? 1 : .8); }
  /** Whoever has been listening claps when a piece is over. */
  applaud(who: Person) { if (this.step0(who) !== 'play_lyre') return; for (const p of this.people) if (p.phase === 'at' && p.step?.scene === who.step?.scene && !p.step?.do.startsWith('play_') && p.low) { p.react = { clip: 'sit_clap', left: 3 + (p.def.id.length % 4) * .5 }; this.noise('clap', p.pos, 1, p.def.id); } }
  private step0(p: Person) { return p.step?.do ?? ''; }
  /** Is this one playing just now? */
  plays(id: string) { const p = this.people.find(q => q.def.id === id); return !!p && p.phase === 'at' && p.work.startsWith('play_'); }
  /** What the second key would do now, if anything. */
  second(): { label: string; run: () => void } | null {
    if (this.wade || this.gulp) return null; const h = this.held, t = this.target, use = (i: Item): { label: string; run: () => void } | null => { const d = i.def; if (d.lamp) return { label: i.lit ? 'Put out the lamp' : 'Light the lamp', run: () => { i.lit = !i.lit; this.noise(i.lit ? 'light' : 'snuff', this.near(i.body.translation()), 1); } }; if (d.food) return i.bites >= (d.food.bites ?? 1e9) ? null : { label: d.food.label, run: () => { this.gulp = { item: i, t: 0, drink: false }; } }; if (d.cup && i.wine > .04) return { label: 'Drink', run: () => { if (this.held?.item !== i) this.grab(i); this.gulp = { item: i, t: 0, drink: true }; } }; return null; };
    if (h) return h.mode === 'carry' ? use(h.item) : null;
    if (t?.kind === 'item') { const u = use(t.item); if (u) return u; const s = this.seat ? null : this.seatOn(t.item); if (s && !this.burden) return { label: s.pose === 'lie' ? 'Lie down' : 'Sit down', run: () => this.sitDown(s) }; }
    if (this.seat) return this.seat.out ? null : { label: 'Get up', run: () => { this.seat!.out = true; } };
    const b = this.bench; return !t && b && !this.burden && !this.snack ? { label: 'Sit down', run: () => this.sitDown(b) } : null;
  }
  /** What runs on by itself: a sip, wine rising in a cup, a keeper on the way to the door, a dog that wants to know. */
  private attend() {
    const g = this.gulp; if (g) { const was = g.t; g.t += DT; if (was < .55 && g.t >= .55) { this.noise(g.drink ? 'sip' : 'bite', this.eye, 1); if (g.drink) g.item.wine = Math.max(0, g.item.wine - .2); else g.item.bites++; if (!g.drink && g.item.bites >= (g.item.def.food?.bites ?? 1e9) && this.held?.item === g.item) this.release(); } if (g.t > 1.25) this.gulp = null; }
    for (const i of this.items) if (i.full > 0) { i.wine = Math.min(1, i.wine + DT / 2.2); if (i.wine >= 1) i.full = 0; }
    const k = this.knocked; if (k && (k.t += DT) > 32) { this.knocked = null; const w = this.people.find(p => p.def.id === k.door.def.bar!.by); if (w) this.admit(k.door.def.id, w); }
    // what has been eaten is gone until the next day
    if (!(this.ticks % 6)) this.lay(false);
    const dog = this.creatures?.watch; if (dog && !(this.ticks % 30)) for (const i of this.items) { const f = i.def.food; if (!f || !f.bites || i.bites >= f.bites || this.held?.item === i) continue; const p = i.body.translation(); if (Math.hypot(p.x - dog.dog.x, p.z - dog.dog.z) < (dog.loose ? 1.6 : 1.2) && p.y < dog.dog.y + .7) { i.bites = f.bites; dog.feed(); break; } }
    const def = this.world.watchdog; if (dog?.alarm && def) { const m = this.people.find(p => p.def.id === def.with); dog.alarm = false; m?.come({ at: () => { const e = this.pos, dx = m.pos[0] - e[0], dz = m.pos[2] - e[2], d = Math.hypot(dx, dz); if (d > 30) return null; const k = Math.min(d, 2) / (d || 1); return { x: e[0] + dx * k, z: e[2] + dz * k, yaw: Math.atan2(-dz, -dx) }; }, step: { at: '', do: 'peer', for: [5, 6], carry: 'lantern', say: 'dog' } }); }
  }

  // ---- talk
  get dark() { return this.hours > 18.6 || this.hours < 5.6; }
  spoke(who: Person, line: { id: string; text: string }) { if (who.speech?.to === 'visitor') this.quiet = who.speech.long + 1.5; this.onSpeech?.(who, line); }
  join(id: string, p: Person) { const t = this.scenes.get(id)!; if (!t.here.includes(p)) t.here.push(p); }
  part(id: string, p: Person) { const t = this.scenes.get(id)!, i = t.here.indexOf(p); if (i >= 0) t.here.splice(i, 1); if (t.now === p) t.now = null; }
  private scene(p: Person) { for (const t of this.scenes.values()) if (t.here.includes(p)) return t; return null; }
  /** In the middle of a conversation with someone other than the visitor. */
  talking(p: Person) { const t = this.scene(p); return !!t && !!t.now && t.hold <= 0; }
  /** Whom they are looking at in a conversation. */
  partner(p: Person): Person | null { const t = this.scene(p); if (!t || t.here.length < 2) return null; if (t.now && t.now !== p) return t.now; const others = t.here.filter(q => q !== p); if (t.now === p) return others[Math.floor(t.i / 2) % others.length]; return (this.ticks / 60 / 7 + p.def.id.length * .37) % 1 < .55 ? others[Math.floor(this.ticks / 60 / 21) % others.length] : null; }
  /** The visitor breaks in: the others wait. */
  hush(p: Person) { const t = this.scene(p); if (t) { t.hold = 9; if (t.now && t.now !== p) t.now.speech = null; t.now = null; } }
  /** Conversations start when the visitor is near enough to hear them, run line by line, and are not repeated the same day. */
  private converse() {
    const day = this.days * 24 + this.hours; for (const t of this.scenes.values()) {
      t.here = t.here.filter(p => p.phase === 'at' && p.step?.scene === t.def.id); if (t.now && !t.here.includes(t.now)) t.now = null; if (t.hold > 0) { t.hold -= DT; continue; } if (t.here.length < 2) { t.now = null; continue; }
      if (t.now?.speech) continue; if (t.now) { t.now = null; t.gap = .45 + (t.i % 3) * .25; } if ((t.gap -= DT) > 0 || this.quiet > 0) continue; if (t.i >= t.def.lines.length) { if (day - t.done > 14) t.i = 0; else continue; }
      if (t.def.hours && (this.hours < t.def.hours[0] || this.hours >= t.def.hours[1])) continue; if (t.here.some(p => p.work.startsWith('play_'))) { t.heard = true; t.dry = 0; t.gap = 1.6; continue; } const line = t.def.lines[t.i]; if (line.piece && !t.heard && (t.dry = (t.dry ?? 0) + DT) < 130) continue; if (line.wait && t.rest !== t.i) { t.rest = t.i; t.gap = line.wait; continue; } const by = t.here.find(p => p.def.id === line.by); if (!t.here.some(p => Math.hypot(p.pos[0] - this.pos[0], p.pos[2] - this.pos[2]) < 8.5) || by && (by.asleep || by.speech)) continue;
      if (!by && this.people.find(p => p.def.id === line.by)?.block.steps.some(s => s.scene === t.def.id) && (t.late = (t.late ?? 0) + DT) < 40) continue; t.late = 0; // whoever is on the way is waited for
      t.heard = false; t.dry = 0; t.i++; if (t.i >= t.def.lines.length) t.done = day; if (!by) continue; by.say(this, line, t.here.find(p => p !== by)!); t.now = by;
    }
  }

  // ---- remembering
  /** The stores as they would be if everyone put down what they carry. */
  stock() { const h = new Map(this.harvest.amount); for (const w of [...this.people.map(p => p.hands), this.burden]) if (w && w.kg > 0) { const to = 'small' in w && w.small ? 'rowend' : { grapes: 'tank', pulp: 'pulp', must: 'vat' }[w.what] ?? 'lora'; h.set(to, (h.get(to) ?? 0) + w.kg); } if (h.has('empties')) h.set('empties', this.harvest.cap.get('empties')! - Math.floor((h.get('cart') ?? 0) / 20)); return Object.fromEntries([...h].map(([k, v]) => [k, Math.round(v * 1e3) / 1e3])); }
  save(): Saved {
    const near = (v: number) => Math.round(v * 1e4) / 1e4, items: Saved['items'] = {}; for (const i of this.items) { if (i.by) continue; const p = i.body.translation(), q = i.body.rotation(); if (Math.hypot(p.x - i.def.at[0], p.z - i.def.at[2]) > .03 || Math.abs(wrap(bodyYaw(i.body) + (i.def.rotY ?? 0))) > .05 || Math.abs(p.y - i.def.at[1] - groundAt(this.world, i.def.at[0], i.def.at[2])) > .06) items[i.def.id] = [p.x, p.y, p.z, q.x, q.y, q.z, q.w].map(near); }
    return { v: 1, hours: near(this.hours), days: this.days, pos: this.pos.map(near) as Vec3, yaw: near(this.yaw), doors: Object.fromEntries(this.doors.filter(d => d.rest !== (d.def.open ? 1 : 0)).map(d => [d.def.id, [d.rest, d.way]])), items, people: Object.fromEntries(this.people.map(p => [p.def.id, { met: near(p.met), said: [...p.said] }])), harvest: this.stock(), cart: this.cart?.save(), scenes: Object.fromEntries([...this.scenes].map(([k, t]) => [k, [t.i, near(t.done)]])), lamps: this.lamps.save(), lit: this.items.filter(i => i.lit !== !!i.def.lamp?.lit).map(i => i.def.id), wine: Object.fromEntries(this.items.filter(i => i.def.cup && i.wine < .99).map(i => [i.def.id, near(i.wine)])), eaten: Object.fromEntries(this.items.filter(i => i.bites).map(i => [i.def.id, i.bites])), friend: this.creatures?.watch?.friend };
  }
  /** Puts everything back as it was left. Anything it does not recognise is passed over. */
  load(s: Saved) {
    if (s?.v !== 1) return false; this.release(); this.standUp(); this.burden = null; this.snack = null; this.wade = null; this.gulp = null; this.knocked = null; this.turns.clear(); this.hours = clamp(+s.hours || 0, 0, 23.999); this.days = s.days | 0; this.dayAt(this.hours); this.lamps.load(this.hours, s.lamps); for (const i of this.items) { i.lit = !!i.def.lamp?.lit !== !!s.lit?.includes(i.def.id); i.wine = i.def.cup ? clamp(+(s.wine?.[i.def.id] ?? 1), 0, 1) : 0; i.full = 0; i.bites = (s.eaten?.[i.def.id] ?? 0) | 0; } if (s.harvest) for (const [k, v] of Object.entries(s.harvest)) if (this.harvest.amount.has(k) && Number.isFinite(v)) this.harvest.amount.set(k, clamp(v, 0, this.harvest.cap.get(k)!)); if (s.cart) this.cart?.load(s.cart); this.yoked = this.wanted;
    for (const d of this.doors) { const w = s.doors?.[d.def.id]; d.rest = (w ? w[0] ? 1 : 0 : d.def.open ? 1 : 0); d.target = d.t = d.rest; d.way = w && w[1] < 0 ? -1 : 1; this.hang(d); }
    for (const p of this.people) { const w = s.people?.[p.def.id]; p.met = w ? +w.met : -99; p.said = new Set(w?.said ?? []); } for (const [k, t] of this.scenes) { const w = s.scenes?.[k]; t.i = w ? Math.min(w[0] | 0, t.def.lines.length) : 0; t.done = w ? +w[1] : -99; }
    for (const p of this.people) p.rest(this); for (const i of this.items) { const w = s.items?.[i.def.id], ok = w?.length === 7 && w.every(Number.isFinite), y = groundAt(this.world, i.def.at[0], i.def.at[2]); if (i.def.perched) i.body.setBodyType(!ok || Math.hypot(w[0] - i.def.at[0], w[2] - i.def.at[2]) < .02 && Math.abs(w[1] - i.def.at[1] - y) < .03 ? this.R.RigidBodyType.Fixed : this.R.RigidBodyType.Dynamic, true); i.body.setTranslation(ok ? { x: w[0], y: w[1], z: w[2] } : { x: i.def.at[0], y: i.def.at[1] + y + .01, z: i.def.at[2] }, true); i.body.setRotation(ok ? { x: w[3], y: w[4], z: w[5], w: w[6] } : yRot(i.def.rotY ?? 0), true); i.body.setLinvel({ x: 0, y: 0, z: 0 }, true); i.body.setAngvel({ x: 0, y: 0, z: 0 }, true); }
    try { this.teleport(s.pos, s.yaw); } catch { this.teleport(this.world.spawn.at, this.world.spawn.yaw); } for (const p of this.people) p.jump(this); this.creatures?.jump(this); if (this.creatures?.watch) this.creatures.watch.friend = !!s.friend; return true;
  }
  /** Moves the clock and puts everyone where that hour finds them. */
  setHours(h: number) { this.hours = h; for (const d of this.doors) if (d.def.bar) { d.rest = d.target = d.t = within(h, ...d.def.bar.hours) ? 0 : 1; this.hang(d); } this.standUp(); this.burden = null; this.wade = null; this.gulp = null; this.knocked = null; this.lamps.reset(h); this.turns.clear(); this.dayAt(h); this.lay(true); for (const p of this.people) p.rest(this); for (const p of this.people) p.jump(this); this.creatures?.jump(this); }

  /** The stores and the cart as an ordinary day has them at this hour. */
  private dayAt(h: number) { this.driver = null; const c = this.harvest.at(h); this.cart?.load(c); this.yoked = this.wanted; }

  // ---- hands
  private findTarget() {
    if (this.held || this.wade) { this.target = null; return; }
    const { R } = this, [ex, ey, ez] = this.eye, [dx, dy, dz] = this.look, all = group(0xffff, STATIC | DOOR | ITEM), o = { x: ex, y: ey, z: ez }, d = { x: dx, y: dy, z: dz };
    let hit = this.physics.castRay(new R.Ray(o, d), 2.4, true, undefined, all); let t = hit ? this.byCollider.get(hit.collider.handle) ?? null : null;
    if (!t) { const reach = hit ? hit.timeOfImpact : 2.4, near = this.physics.castShape(o, { x: 0, y: 0, z: 0, w: 1 }, d, new R.Ball(.16), 0, reach, false, undefined, group(0xffff, DOOR | ITEM)); t = near ? this.byCollider.get(near.collider.handle) ?? null : null; }
    // people: whoever is nearest the middle of the view, if nothing stands before them
    let best = .34; for (const p of this.people) { if (p.gone) continue; const px = p.pos[0] - ex, pz = p.pos[2] - ez, far = Math.hypot(px, pz); if (far > 3.2) continue; const lie = !!p.low, y0 = p.groundY + (lie ? .4 : .5), y1 = p.groundY + (p.low === 'lie' ? .95 : lie ? 1.25 : 1.65), along = Math.max(.2, px * dx + pz * dz + (clamp(ey, y0, y1) - ey) * dy); const gy = clamp(ey + dy * along, y0, y1), off = Math.hypot(ex + dx * along - p.pos[0], ey + dy * along - gy, ez + dz * along - p.pos[2]); if (off > best || t && hit && hit.timeOfImpact < along - .5 || !this.clearView(this.pos, p.pos)) continue; best = off; t = { kind: 'person', person: p }; }
    // work one can lend a hand with: nearest the middle of the view, within reach
    { let near = .42; for (const q of this.world.tasks) { if (!this.helps(q)) continue; const a = this.taskAt(q); if (!a) continue; const vx = a[0] - ex, vy = a[1] - ey, vz = a[2] - ez, far = Math.hypot(vx, vz); if (far > 2.5) continue; const along = Math.max(.2, vx * dx + vy * dy + vz * dz), off = Math.hypot(ex + dx * along - a[0], ey + dy * along - a[1], ez + dz * along - a[2]); if (off < near) { near = off; if (this.burden || !t || t.kind !== 'person') t = { kind: 'task', task: q }; } } if (this.burden && t?.kind !== 'task') t = null; }
    const along = (a: Vec3, reach: number) => { const vx = a[0] - ex, vy = a[1] - ey, vz = a[2] - ez; if (Math.hypot(vx, vz) > reach) return 9; const k = Math.max(.2, vx * dx + vy * dy + vz * dz); return Math.hypot(ex + dx * k - a[0], ey + dy * k - a[1], ez + dz * k - a[2]); };
    if (!this.burden && (!t || t.kind === 'door') && Lamps.dusk(this.hours)) { let near = .3; for (const q of this.world.stands ?? []) { const o = along(q.at, 2.1); if (o < near) { near = o; t = { kind: 'stand', stand: q }; } } }
    if (t?.kind === 'item' && t.item === this.seat?.item) t = null; this.bench = null; if (!t && !this.seat) { let near = .5; for (const q of this.spots.values()) if (q.pose === 'sit' && !q.on && !q.with && !q.own && !q.away && !this.booked.has(q.id)) { const o = along([q.at[0], q.at[1] + (q.top ?? .45), q.at[2]], 2.2); if (o < near) { near = o; this.bench = q; } } }
    this.target = t;
  }
  use() {
    if (this.wade) { this.wade.out = true; return; }
    if (this.held) { if (this.held.mode === 'carry') this.putDown(); else this.release(); return; }
    this.findTarget(); const t = this.target; if (!t) { const s = this.snack; if (s && s.t > .8 && s.bites < 4) { s.bites++; s.t = 0; } return; }
    if (t.kind === 'stand') { const on = !this.lamps.burns(t.stand.room); this.lamps.set(t.stand.room, on); this.noise(on ? 'light' : 'snuff', t.stand.at, 1); let who: Person | null = null, near = 9; for (const p of this.people) { const d = Math.hypot(p.pos[0] - this.pos[0], p.pos[2] - this.pos[2]); if (d < near && !p.asleep && !p.gone && this.clearView(this.pos, p.pos)) { near = d; who = p; } } who?.remark(this, 'lamps', 40); } else if (t.kind === 'task') this.help(t.task); else if (t.kind === 'door') this.toggle(t.door); else if (t.kind === 'person') t.person.answer(this); else this.grab(t.item);
  }
  private grab(item: Item) {
    if (item.by) { item.by.remark(this, 'touch', 8); return; } let watcher: Person | null = null, near = 6; for (const p of this.people) { const d = Math.hypot(p.pos[0] - this.pos[0], p.pos[2] - this.pos[2]); if (d < near && p.notice > .5) { near = d; watcher = p; } } watcher?.remark(this, 'touch', 75);
    const p = item.body.translation(), c = Math.cos(this.yaw), s = Math.sin(this.yaw), dx = p.x - this.pos[0], dz = p.z - this.pos[2];
    if (item.def.perched) item.body.setBodyType(this.R.RigidBodyType.Dynamic, true);
    this.held = { item, mode: item.def.how, rel: [dx * c + dz * s, -dx * s + dz * c], relYaw: wrap(bodyYaw(item.body) - this.yaw), frame: this.yaw, lag: 0, time: 0, put: [0, 0, 0], spin: 0 };
    this.noise('grab', this.near(p), Math.min(1, item.def.mass / 8), item.def.id); if (item.def.how === 'carry') { this.hits(item, STATIC | DOOR | ITEM); item.body.setGravityScale(0, true); this.held.relYaw = 0; } this.target = null;
  }
  private hits(item: Item, mask: number) { for (const h of item.colliders) this.physics.getCollider(h).setCollisionGroups(group(ITEM, mask)); }
  private putDown() {
    const h = this.held!, R = this.R, [ex, ey, ez] = this.eye, [dx, dy, dz] = this.look;
    const hit = this.physics.castRayAndGetNormal(new R.Ray({ x: ex, y: ey, z: ez }, { x: dx, y: dy, z: dz }), 2.1, true, undefined, group(0xffff, STATIC | ITEM), undefined, h.item.body);
    if (hit && hit.normal.y > .7) { // lift it over the edge and set it down level, if there is room
      const t = hit.timeOfImpact, s = h.item.half, put: Vec3 = [ex + dx * t, ey + dy * t + .012, ez + dz * t], q = yRot(-(this.yaw + Math.PI / 2 + h.spin));
      const full = this.physics.intersectionWithShape({ x: put[0], y: put[1] + s[1] + .02, z: put[2] }, q, new R.Cuboid(s[0] * .94, s[1] * .94, s[2] * .94), undefined, group(0xffff, STATIC | DOOR | ITEM), undefined, h.item.body);
      if (!full) { h.mode = 'place'; h.time = 0; h.put = put; this.hits(h.item, 0); return; }
    }
    this.release();
  }
  throwHeld() { const h = this.held; if (!h || h.mode !== 'carry') return; const l = this.look; this.release(); h.item.body.setLinvel({ x: l[0] * 6.5, y: l[1] * 6.5 + 1.4, z: l[2] * 6.5 }, true); }
  release() {
    const h = this.held; if (!h) return; this.held = null; h.item.body.setGravityScale(1, true);
    const v = h.item.body.linvel(), k = h.mode === 'drag' ? 0 : .4; h.item.body.setLinvel({ x: v.x * k, y: Math.min(0, v.y), z: v.z * k }, true); h.item.body.setAngvel({ x: 0, y: 0, z: 0 }, true); this.hits(h.item, STATIC | DOOR | ITEM | PLAYER);
  }
  private dragGoal(h: NonNullable<Sim['held']>): [number, number] { const c = Math.cos(h.frame), s = Math.sin(h.frame); return [this.pos[0] + h.rel[0] * c - h.rel[1] * s, this.pos[2] + h.rel[0] * s + h.rel[1] * c]; }
  private moveHeld(input: Input) {
    const h = this.held; if (!h) return; const b = h.item.body, p = b.translation(); h.time += DT; h.spin += input.spin * DT * 2.4; b.wakeUp();
    if (h.mode === 'drag') {
      if (h.lag < .35) h.frame += clamp(wrap(this.yaw - h.frame), -1.3 * DT, 1.3 * DT);
      const g = this.dragGoal(h), ex = g[0] - p.x, ez = g[1] - p.z, l = Math.hypot(ex, ez), v = Math.min(l * 9, 1.8) / (l || 1), y = b.linvel().y;
      b.setLinvel({ x: ex * v, y: Math.min(y, .2), z: ez * v }, true); b.setAngvel({ x: 0, y: clamp(-wrap(h.frame + h.relYaw + h.spin - bodyYaw(b)) * 7, -1.8, 1.8), z: 0 }, true);
      if (l > 1.3) this.release(); return;
    }
    const half = h.item.half[1], [ex, ey, ez] = this.eye, [dx, dy, dz] = this.look; let goal: Vec3;
    if (h.mode === 'place') goal = [h.put[0], h.put[1] + Math.min(.3, Math.hypot(h.put[0] - p.x, h.put[2] - p.z) * .9), h.put[2]];
    else { const flat = Math.hypot(dx, dz) || 1, reach = .62 + Math.max(h.item.half[0], h.item.half[2]); const ry = clamp(dy, -.55, .5); const g = this.gulp?.item === h.item ? Math.sin(Math.PI * clamp(this.gulp.t / 1.15, 0, 1)) ** .8 : 0, side = h.item.def.lamp ? .2 : h.item.def.cup || h.item.def.food ? .12 * (1 - g) : 0; /* small things in the right hand */ goal = [ex + dx / flat * (reach - (reach - .3) * g) - dz / flat * side, Math.max(ey - .42 + ry * .9 - half + (.3 - ry * .5) * g, this.groundY + .12), ez + dz / flat * (reach - (reach - .3) * g) + dx / flat * side]; }
    const e = [goal[0] - p.x, goal[1] - p.y, goal[2] - p.z], l = Math.hypot(...e), v = Math.min(l * 14, 7) / (l || 1), along = h.mode === 'carry' ? 1 - 1 / this.brisk : 0; b.setLinvel({ x: e[0] * v + this.vel[0] * along, y: e[1] * v, z: e[2] * v + this.vel[1] * along }, true); // in a fast walk it trails the hand no more than in a real one
    const q = b.rotation(), want = yRot(-(this.yaw + Math.PI / 2 + h.spin) + (h.item.def.lamp ? Math.PI : 0)); /* a lamp by its handle, flame away */ const d = qmul(want, { x: -q.x, y: -q.y, z: -q.z, w: q.w }), sg = d.w < 0 ? -1 : 1; b.setAngvel({ x: d.x * sg * 18, y: d.y * sg * 18, z: d.z * sg * 18 }, true);
    if (h.mode === 'place' ? l < .03 || h.time > .7 : l > 1.5 && h.time > .8) { b.setLinvel({ x: 0, y: 0, z: 0 }, true); this.release(); }
  }
}
const yRot = (a: number) => ({ x: 0, y: Math.sin(a / 2), z: 0, w: Math.cos(a / 2) });
const qmul = (a: Q, b: Q): Q => ({ w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z, x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w });
interface Q { x: number; y: number; z: number; w: number }
/** Heading of a body, measured the same way as the player's yaw (from +x towards +z). */
export const bodyYaw = (b: RapierNS.RigidBody) => { const q = b.rotation(); return -Math.atan2(2 * (q.w * q.y + q.x * q.z), 1 - 2 * (q.y * q.y + q.z * q.z)); };
