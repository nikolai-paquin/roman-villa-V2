/** What a world folder may contain. Pure data: no three.js, no physics. Units are metres; x and z are the ground, y is up. */
export type Rect = [x: number, z: number, w: number, d: number];
export type Vec3 = [number, number, number];

/** Wall colours from the floor up: each band runs to `to` metres. The last band may use Infinity. */
export type Paint = { to: number; color: string }[];

export interface Mass { rect: Rect; top: number; paint: Paint }
export interface Room {
  id: string; name: string; rect: Rect;
  /** Ceiling height above y=0, or null when open to the sky. */
  ceil: number | null;
  floor?: number; paint: Paint; floorColor: string; ceilColor?: string;
  /** Extra rectangles that belong to the same room (corridor bends and so on). */
  also?: Rect[];
}
/** Cuts a door, arch or window through a mass. */
export interface Opening { rect: Rect; head: number; sill?: number }
export interface Wall { rect: Rect; top: number; paint: Paint }
/** Recolours or lowers part of a floor. Water patches cannot be walked on. */
export interface Patch { rect: Rect; color: string; floor?: number; water?: boolean; /** How high the water stands, if not just under the brim. */ level?: number; /** How much further on every side the water is drawn, under a floor that hides the rest. */ spread?: number }

export interface Complex {
  id: string; origin: [number, number]; rotY: number;
  /** Its rooms get their light from a few small openings: how bright that is beside the open air (as the light meters count it), and its colour. For buildings the light meters do not reach. */ dim?: { light: number; tint: Vec3 };
  masses: Mass[]; rooms: Room[]; openings: Opening[]; sky: Rect[]; walls: Wall[]; patches: Patch[]; roofs: Roof[];
}
/** A tiled roof that rises from every outside edge. `against` lists taller walls it leans on. */
export interface Roof { include: Rect[]; holes: Rect[]; against: Rect[]; eave: number; slope: number; maxRise: number; overhang: number }

export interface Door {
  id: string; name: string;
  /** Hinge position, leaf width and height. `dir` is the closed leaf's direction from the hinge, in radians (0 = +x, π/2 = +z). */
  leaves: { hinge: [number, number]; dir: number; width: number; swing: number; /** How it is made, if not of frames and panels: of boards, with its iron on the side that faces out (`plankb`: the other way round). */ make?: 'plank' | 'plankb' }[];
  height: number; open: boolean;
  /** Barred from inside at night: who looks after it, where they stand to open, which way is out, and between which hours. */ bar?: { by: string; at: [x: number, z: number, yaw: number]; out: [number, number]; hours: [number, number] };
}
export type Shape = 'box' | 'cyl' | 'cone' | 'ball';
/** A fixed plain block. `at` is the centre of its base. */
export interface Prop { shape: Shape; at: Vec3; size: Vec3; color: string; rotY?: number; solid?: boolean;
  /** What it is, for the modelled room that takes the block's place. */ look?: string;
  /** Name of a finished model that stands here instead of the block (turned by rotY). */ model?: string; /** Leans the model back this far, for things stood against something. */ lean?: number;
  /** Only there to be walked into: part of a model beside it, such as the raised head of a skin on the floor. */ unseen?: boolean }
export interface Movable { /** Name of the finished model that stands in for the parts on screen. */ model?: string;
  id: string; name: string; how: 'carry' | 'drag'; mass: number; at: Vec3; rotY?: number;
  /** Boxes relative to the centre of the object's base. */
  parts: { at: Vec3; size: Vec3; color: string }[];
  /** It burns: where its flame stands, and whether the household has it alight after dark. */ lamp?: { wick: Vec3; lit?: boolean; /** Lit and put out together with the lamps of this room. */ with?: string };
  /** Stands on something narrow, and stays put there until it is first picked up. */ perched?: boolean;
  /** Only there between these hours: brought in, and taken away, while the visitor is elsewhere. */ laid?: [number, number];
  /** What eating from it is called, and after how many bites it is gone (a dish never runs out). */ food?: { label: string; bites?: number };
  /** A cup: how far across, and how high the wine stands in it when full. */ cup?: { r: number; y: number };
}
export interface Tree { kind: 'cypress' | 'olive' | 'fruit' | 'pine' | 'bay'; at: [number, number]; h: number }
/** A place where something is done. The movement clip's own origin goes to `at`, facing `yaw` (0 = +x, towards +z). */
export interface Spot { id: string; at: Vec3; yaw: number;
  /** How the body gets into it. */ pose: 'stand' | 'sit' | 'lie' | 'climb';
  /** Height of the seat, the mattress or the floor inside above the ground. */ top?: number;
  /** It goes with the cart: `at` is then forward from the axle, up, and to the right, and `yaw` is measured from the way the cart points. */ with?: 'cart';
  /** A movable it belongs to: `at` and `yaw` are then measured from that object, whose front is +z. */ on?: string;
  /** How far the chair slides in under its table once someone sits (metres). It only works where the chair was first put. */ tuck?: number;
  /** Another object that must still stand where it was first put, such as the small table beside a couch. */ needs?: string;
  /** Beyond the edge of the estate: whoever is here has gone home, and cannot be seen. */ away?: boolean;
  /** Not for the visitor. */ own?: boolean }
/** One thing to do: where (the first free of several), which movement, and for how many real seconds. */
export interface Step { at: string | string[]; do: string; for: [number, number];
  /** Carried on the way there and while standing there. */ carry?: 'carry' | 'shoulder' | 'lantern' | 'amphora' | 'arms';
  /** A conversation that runs while its people are in place. */ scene?: string;
  /** Opens or shuts a door on arrival. */ door?: [string, boolean];
  /** Work that moves the harvest on. It is only done while there is something to do it with. */ job?: Job;
  /** Leads the cart from where it stands to this stop. */ drive?: string;
  /** Only while the cart stands at this stop. */ stop?: string;
  /** Only while a store holds more, or less, than so many kilos. */ when?: [store: string, is: 'over' | 'under', kg: number][];
  /** Only between these hours. */ hours?: [number, number];
  /** Only when nothing else on the list can be done. */ else?: boolean;
  /** Waiting one's turn with whatever is in the hands, at the nearest of the places given. */ hold?: boolean;
  /** Lights the lamps of a room, or puts them out. */ lamps?: [room: string, lit: boolean];
  /** Fills the visitor's cup, if it is near. */ pours?: boolean;
  /** Something of this kind is said on arrival. */ say?: Line['when'];
  /** Opens this door for whoever has knocked. */ open?: string;
  /** Plays only while this person plays, and listens in between. */ along?: string;
  /** Goes on together with this person, whose list has as many steps: neither leaves until both have come. */ pair?: string }
/** One piece of harvest work. Exactly one of: take something into the hands, give what the hands hold, put an empty vessel down, or turn one thing into others where it lies. */
export interface Job { take?: string; give?: string; put?: 'basket' | 'amphora'; from?: string; to?: [store: string, share: number][];
  /** Counts the emptied basket into this store. */ into?: string; /** What is taken comes in a counted basket, to be brought back to this store. */ back?: string;
  /** What it is: decides whether it goes in a basket or a jar. */ what?: string;
  /** Kilos each time, or each second for steady work without `over`. */ kg: number;
  /** From when to when, in seconds of the movement, the weight passes over. */ over?: [number, number]; /** The movement repeats after so many seconds, and moves its weight each time. */ every?: number;
  /** Not worth starting with less than this. */ least?: number }
export interface Store { id: string; /** Kilos before dawn, and the most it holds. */ start: number; cap: number }
/** A cart, its road (a closed line, corners get rounded off) and the places it stops, by the yoke. A third number says how far round the road to begin looking, from 0 to 1. */
export interface CartDef { road: [number, number][]; stops: Record<string, [x: number, z: number, after?: number]>; start: string; /** Axle to yoke, and half the distance between the wheels. */ pole: number; half: number; pace: number; /** Where its driver walks: ahead of the axle, and to the right. */ driver: [number, number] }
/** Something the visitor can lend a hand with. */
export interface Task { id: string; label: string; at: Vec3; /** `at` is measured from the cart, as for a spot. */ with?: 'cart'; stop?: string; does: Job; /** Movement of the machine for one go, in seconds. */ long: number; /** Said to nobody, only counted for the hens. */ hens?: boolean; /** Where the grain lands, if not just ahead. */ toss?: [number, number]; /** Round the rim of the turning table: its middle and how far out one takes hold. */ wheel?: [x: number, z: number, r: number]; /** Fruit picked from a tree, to eat. */ fruit?: string; /** Anywhere along these rows, wherever the visitor looks: bunches cut one by one into a small basket. */ rows?: { z: number[]; runs: readonly (readonly [number, number])[] }; /** The visitor climbs in and stands here, treading until they step out again. */ wade?: Vec3 }
export interface Block { from: number; to: number; what: string; steps: Step[]; /** Always the first thing on the list that can be done now, instead of one after another. */ first?: boolean }
export interface Line { id: string; text: string;
  /** hello: first meeting. again: later the same day. night: met in the dark. talk: when spoken to, in order. touch: the visitor picks something up. way: the visitor stands in the way. private: the visitor walks in on them. knock: opening a barred door. unbar: the visitor has lifted the bar. lamps: the visitor has put out or lit the lamps of the room. seat: the visitor sits down or lies down near them. watch: called out as each watch of the night begins. pour: filling the visitor's cup. dog: calling off the dog. */
  when: 'hello' | 'again' | 'night' | 'talk' | 'touch' | 'way' | 'private' | 'knock' | 'unbar' | 'lamps' | 'seat' | 'watch' | 'pour' | 'dog';
  /** Only between these hours. */ hours?: [number, number]; /** Only said when none of these people can hear. */ unheard?: string[] }
/** Someone who lives here, and their day. `pace` is metres a second; blocks run in order and cover all 24 hours. */
export interface PersonDef { id: string; name: string; role: string; free: boolean; /** Comes to visit and goes home again. */ guest?: boolean; height: number; pace: number; /** Rooms where they mind being walked in on. */ rooms: string[]; /** Rooms they go round rather than through. */ avoid?: string[]; day: Block[]; lines: Line[] }
export interface Scene { id: string; who: string[]; hours?: [number, number]; lines: { id: string; by: string; text: string; /** Seconds of quiet before it, so that a long evening is not talked through at one go. */ wait?: number; /** Said only once a piece of music has been played since the line before. */ piece?: boolean }[] }
export interface Place { name: string; at: Vec3; yaw: number }
export interface TerrainDef { bounds: Rect; height: (x: number, z: number) => number; color: (x: number, z: number) => string; holes: Rect[]; lines: { x: number[]; z: number[] };
  /** Open water people walk around: middle, then half its length along x and along z. */ ponds?: [x: number, z: number, rx: number, rz: number][] }

/** A beast of the farm: where it stands when it has nothing to do, and which side of the yoke it takes (-1 left, 1 right). */
export interface Beast { id: string; kind: 'ox' | 'mule'; home: [number, number]; yaw: number; yoke?: -1 | 1; scale?: number; tint?: number }
export interface World {
  id: string; name: string;
  /** Compass bearing of +x in degrees, latitude, and solar declination for the date. */
  sky: { bearingX: number; latitude: number; declination: number; startHour: number; /** Julian day number at local midnight as the first day begins, for the moon and the planets. */ day0?: number };
  /** Lamps that are lit and put out room by room: from when to when they burn if nobody sees to them earlier. */ evenings?: { room: string; hours: [number, number] }[]; /** Where one lights them: a stand, and its room. */ stands?: { at: Vec3; room: string }[];
  /** The watchdog: whom it goes round with, where it is chained by day, and its hours loose. */ watchdog?: { with: string; home: [number, number]; yaw: number; hours: [number, number] };
  /** For whoever wants to know how it is known. */ notes?: Note[];
  complexes: Complex[]; terrain: TerrainDef; props: Prop[]; trees: Tree[]; doors: Door[]; movables: Movable[]; people: PersonDef[]; spots: Spot[]; scenes: Scene[]; stores: Store[]; cart: CartDef | null; tasks: Task[]; beasts: Beast[]; /** Hens: how many, where they sleep, and the ground they keep to. */ hens: { n: number; home: [number, number]; rect: Rect } | null;
  /** Outdoor areas that have no walls of their own but should still have a name. */
  areas: { name: string; rect: Rect }[];
  places: Place[]; spawn: Place; lightGrid: { rect: Rect; top: number; cell: number; cellY: number };
}

/** What a thing here rests on. `sure`: an ancient author describes it, it has been dug up or still stands, both, the evidence is from another time or place, or it is our own guess. */
export interface Note { id: string; title: string; text: string; sure: 'written' | 'dug' | 'both' | 'later' | 'guess'; from: string; link?: string; /** Where it hangs in the world, at the height one looks. */ at?: Vec3[]; /** Or about whom it is. */ who?: string; /** From how near it shows. */ near?: number; hours?: [number, number] }
