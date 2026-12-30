import { ease } from './ease.ts';
import * as THREE from 'three/webgpu';
import { Fn, attribute, float, int, ivec2, mix, normalLocal, normalMap, positionGeometry, positionWorld, texture, textureLoad, uv, varying, vec2, vec3, vec4 } from 'three/tsl';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { pictures } from './ktx.ts';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { home } from '../home.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any
export type AnimalKind = 'ox' | 'mule' | 'hen' | 'sheep' | 'goat' | 'dog' | 'goose' | 'duck' | 'peacock' | 'dove' | 'thrush';
/** Every kind that can be drawn. The villa's watchdog stands apart because the birds' file takes all of AnimalKind that is not a farm beast for a bird. */
export type AnyKind = AnimalKind | 'watchdog';
/** What an animal is about. The four-footed: stand, eat (from a manger), graze, drink, lie, sleep, rest. Birds: stand, peck, preen, rest, dabble (head under water), alert (neck up), hiss, sing, coo, fly, glide, land. */
export type Act = 'stand' | 'eat' | 'peck' | 'rest' | 'graze' | 'drink' | 'lie' | 'sleep' | 'preen' | 'dabble' | 'alert' | 'hiss' | 'sing' | 'coo' | 'fly' | 'glide' | 'land' | /** Dogs only: barking in threes and fours, sitting and looking about, growling with the head low. */ 'bark' | 'sit' | 'growl';
export interface AnimalAt {
  id: string; kind: AnyKind; x: number; y: number; z: number; yaw: number; /** Tilt of the ground under it, nose up. */ pitch?: number; /** Metres walked so far: drives the legs. */ walked: number; speed: number; act: Act; /** Seconds, for idle movement. */ t: number;
  /** Where to look, relative to the body, -1..1 rad, to the right when positive. */ look?: number; scale?: number; /** Brightness of the coat against its photograph; left out, each has its own. */ tint?: number; /** Not to be seen just now. */ gone?: boolean;
  /** Which of its kind's coats it wears: a duck or a drake, a peacock or a peahen, a thrush, a blackbird or a finch. */ coat?: number; /** Swimming: y is then the height of the water. */ afloat?: boolean; /** Leaning into a turn while flying, right side down. */ bank?: number; /** How gladly a dog wags its tail, 0..1. */ wag?: number; /** How the ground lies at the end of a peacock's train: metres above its feet. */ behind?: number;
}
export type P3 = [number, number, number];
export interface AnimalFile { file: string; height: number; /** How many coats its picture holds, one under the other. */ coats?: number; /** It has wings to open. */ spread?: number; /** It wears a collar and has a mouth to open: how much of the picture is theirs. */ gear?: number; joints: [string, number, number, number, number][]; marks: Record<string, P3> }
/** What animals need of the world's light: `Hero` has it. */
export interface AnimalLight { movable<T extends THREE.MeshStandardNodeMaterial>(m: T, shine?: number, even?: number, reach?: number): T }

export const { sin, cos, tan, atan2, acos, sqrt, abs, min, max, exp, floor, PI, hypot } = Math, TAU = PI * 2;
export const clamp = (v: number, a: number, b: number) => v < a ? a : v > b ? b : v, smooth = (t: number) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); }, step = (a: number, b: number, v: number) => smooth((v - a) / (b - a)), lerp = (a: number, b: number, t: number) => a + (b - a) * t, frac = (v: number) => v - floor(v), wrap = (a: number) => a - TAU * Math.round(a / TAU);
/** Up to 1 at `top` and down again, both ends soft. */
export const hump = (u: number, top: number) => u <= 0 || u >= 1 ? 0 : u < top ? smooth(u / top) : smooth((1 - u) / (1 - top));
export const seedOf = (id: string) => { let h = 2166136261; for (let i = 0; i < id.length; i++) h = Math.imul(h ^ id.charCodeAt(i), 16777619); h ^= h >>> 15; h = Math.imul(h, 2246822519); return (h ^ h >>> 13) >>> 0; };
/** A fixed chance number, 0..1, for the k-th time something happens to this animal. */
export const chance = (seed: number, k: number, salt = 0) => { let h = seed ^ Math.imul(k + 0x9e37, 0x85ebca6b) ^ Math.imul(salt + 0x517c, 0xc2b2ae35); h = Math.imul(h ^ h >>> 16, 0x7feb352d); h = Math.imul(h ^ h >>> 15, 0x297a2d39); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
/** Slow wandering between -1 and 1. */
export const drift = (seed: number, t: number, period: number, salt: number) => { const a = chance(seed, 0, salt) * TAU, w = TAU / period; return .6 * sin(t * w + a) + .4 * sin(t * w * 1.73 + a * 3.1); };
/** Something that happens now and then: 0..1 through it, or -1 while it does not. */
export const now = (seed: number, t: number, every: number, odds: number, long: number, salt: number) => { const u = t / every + chance(seed, 0, salt), k = floor(u); if (chance(seed, k, salt + 1) > odds) return -1; const at = ((u - k) * every - chance(seed, k, salt + 2) * (every - long)) / long; return at >= 0 && at < 1 ? at : -1; };

/** Two bones reaching from a joint to a point. The bones may turn about the animal's crosswise axis, and the whole limb may lean sideways. */
export const reach = { lean: 0, a: 0, b: 0, /** how much too far away the point is */ short: 0 };
export function solve(ax: number, ay: number, az: number, bx: number, by: number, bz: number, x: number, y: number, z: number, bend = 0) {
  const A = hypot(ax, ay), B = hypot(bx, by), dz = az + bz, far = (A + B) * .9985, L0 = sqrt(max(1e-8, x * x + y * y + z * z - dz * dz)), L = clamp(L0, abs(A - B) + 1e-4, far), way = bend || (ax * by - ay * bx > 0 ? 1 : -1), th = -acos(clamp(x / max(L, abs(x) + 1e-6), -1, 1));
  const a = th - way * acos(clamp((A * A + L * L - B * B) / (2 * A * L), -1, 1)), b = atan2(L * sin(th) - A * sin(a), L * cos(th) - A * cos(a)); reach.a = wrap(a - atan2(ay, ax)); reach.b = wrap(b - atan2(by, bx)); reach.lean = wrap(atan2(z, y) - atan2(dz, L * sin(th))); reach.short = max(0, L0 - far);
}

/** A foot remembers where in the world it stands, so that it cannot slide. */
export class Foot {
  x = 0; z = 0; yaw = 0; /** Progress of the step it is taking, or -1 while it stands. */ u = -1; private fx = 0; private fz = 0; private fyaw = 0; private left = .4; private ax = 0; private az = 0; far = 0; /** The phase at which it comes down. */ lands = 0; /** How far short of it the leg falls while it stands. */ strain = 0; /** Walked this much of a stride when it last left the ground. */ went = -9;
  /** On the page: where it is relative to the body, how high the toe is, and how much the body rests on it. */ lx = 0; lz = 0; lyaw = 0; up = 0;
  put(x: number, z: number, yaw: number) { this.x = x; this.z = z; this.yaw = yaw; this.u = -1; }
  lift(left: number, went: number) { this.fx = this.x; this.fz = this.z; this.fyaw = this.yaw; this.u = 0; this.left = max(.08, left); this.lands = went + left; this.went = went; this.ax = NaN; }
  /** Moves on by a share of a stride, or by time when hardly walking, towards the place where it will come down. */
  swing(stride: number, time: number, x: number, z: number, yaw: number, dt: number) {
    // a change of mind, such as stopping, turns the foot aside gently
    const w = this.ax === this.ax ? 1 - exp(-dt * 9) : 1; if (w === 1) this.ax = this.az = 0; x = this.ax += (x - this.ax) * w; z = this.az += (z - this.az) * w; this.u += stride / this.left + time; const e = smooth(this.u), k = min(1, this.u); this.far = hypot(x - this.fx, z - this.fz); this.x = lerp(this.fx, x, e); this.z = lerp(this.fz, z, e); this.yaw = this.fyaw + wrap(yaw - this.fyaw) * e; this.up = k; if (this.u >= 1) this.put(x, z, yaw);
  }
}

/** One animal's bones. Every bone rests unturned, so a bone's turn is simply how far it is from the standing model. */
export abstract class Body {
  readonly n: number; readonly out: Float32Array; readonly seed: number; protected readonly file: AnimalFile; protected readonly H: Float64Array; protected readonly Q: Float64Array; protected readonly P: Float64Array; protected readonly up: Int16Array; protected readonly wide: Float64Array; /** Size of what a bone carries along its own three axes; 0 hides it. */ protected readonly grow: Float64Array; private readonly by = new Map<string, number>();
  protected fresh = true; protected was = 0; protected px = 0; protected pz = 0; protected phase: number; protected scale = 1; protected go = 0; protected look = 0; readonly tint: P3; readonly size: number;
  constructor(id: string, file: AnimalFile) {
    this.file = file; this.seed = seedOf(id); const J = file.joints, n = this.n = J.length; this.out = new Float32Array(n * 12); this.H = new Float64Array(n * 3); this.Q = new Float64Array(n * 4); this.P = new Float64Array(n * 3); this.up = new Int16Array(n); this.wide = new Float64Array(n).fill(1); this.grow = new Float64Array(n * 3).fill(1);
    J.forEach(([name, up, x, y, z], i) => { this.by.set(name, i); this.up[i] = up; this.H.set([x, y, z], i * 3); this.Q[i * 4 + 3] = 1; }); this.phase = chance(this.seed, 1); this.size = 1; this.tint = [1, 1, 1];
  }
  protected j(name: string) { const i = this.by.get(name); if (i === undefined) throw new Error(`No joint "${name}"`); return i; }
  /** Turns a bone as seen from the body: right (+), nose up (+), leaning right side down (+). */
  protected turn(j: number, right: number, up: number, lean: number) { const a = -right / 2, b = up / 2, c = lean / 2, sa = sin(a), ca = cos(a), sb = sin(b), cb = cos(b), sc = sin(c), cc = cos(c), Q = this.Q, o = j * 4; Q[o] = ca * cb * sc + sa * sb * cc; Q[o + 1] = sa * cb * cc + ca * sb * sc; Q[o + 2] = ca * sb * cc - sa * cb * sc; Q[o + 3] = ca * cb * cc - sa * sb * sc; }
  /** Turns a bone within a leaning limb. */
  protected limb(j: number, lean: number, up: number) { const s = sin(lean / 2), c = cos(lean / 2), t = sin(up / 2), k = cos(up / 2), Q = this.Q, o = j * 4; Q[o] = s * k; Q[o + 1] = -s * t; Q[o + 2] = c * t; Q[o + 3] = c * k; }
  /** Turns a bone relative to the one it hangs on. */
  protected add(j: number, right: number, up: number, lean: number) { const Q = this.Q, p = this.up[j] * 4, o = j * 4, ax = Q[p], ay = Q[p + 1], az = Q[p + 2], aw = Q[p + 3]; this.turn(j, right, up, lean); const bx = Q[o], by = Q[o + 1], bz = Q[o + 2], bw = Q[o + 3]; Q[o] = aw * bx + ax * bw + ay * bz - az * by; Q[o + 1] = aw * by - ax * bz + ay * bw + az * bx; Q[o + 2] = aw * bz + ax * by - ay * bx + az * bw; Q[o + 3] = aw * bw - ax * bx - ay * by - az * bz; }
  protected readonly v: P3 = [0, 0, 0];
  /** Where a spot of the standing model is now, carried by a bone. */
  protected carry(j: number, x: number, y: number, z: number) { const Q = this.Q, H = this.H, P = this.P, o = j * 4, h = j * 3, qx = Q[o], qy = Q[o + 1], qz = Q[o + 2], qw = Q[o + 3]; x -= H[h]; y -= H[h + 1]; z -= H[h + 2]; const tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x), v = this.v; v[0] = P[h] + x + qw * tx + qy * tz - qz * ty; v[1] = P[h + 1] + y + qw * ty + qz * tx - qx * tz; v[2] = P[h + 2] + z + qw * tz + qx * ty - qy * tx; return v; }
  /** Hangs a bone on the one above it. */
  protected hang(j: number) { const h = j * 3, H = this.H, v = this.carry(this.up[j], H[h], H[h + 1], H[h + 2]); this.P[h] = v[0]; this.P[h + 1] = v[1]; this.P[h + 2] = v[2]; }
  protected at(j: number, x: number, y: number, z: number) { const h = j * 3; this.P[h] = x; this.P[h + 1] = y; this.P[h + 2] = z; }
  private readonly place3 = new Float64Array(12);
  /** Into the world, for the graphics chip: three rows for each bone. */
  protected write(a: AnimalAt) {
    const s = this.scale, cy = cos(a.yaw), sy = sin(a.yaw), cp = cos(a.pitch ?? 0), sp = sin(a.pitch ?? 0), M = this.place3, { Q, P, H, out, wide, grow } = this; M[0] = cy * cp * s; M[1] = -cy * sp * s; M[2] = -sy * s; M[3] = a.x; M[4] = sp * s; M[5] = cp * s; M[6] = 0; M[7] = a.y; M[8] = sy * cp * s; M[9] = -sy * sp * s; M[10] = cy * s; M[11] = a.z; if (a.bank) { const cb = cos(a.bank), sb = sin(a.bank); for (let r = 0; r < 12; r += 4) { const u = M[r + 1], v = M[r + 2]; M[r + 1] = u * cb + v * sb; M[r + 2] = v * cb - u * sb; } }
    for (let j = 0; j < this.n; j++) {
      const o = j * 4, h = j * 3, x = Q[o], y = Q[o + 1], z = Q[o + 2], w = Q[o + 3], gx = grow[h], k = wide[j] * grow[h + 2], l = (wide[j] + 1) / 2 * grow[h + 1], m00 = (1 - 2 * (y * y + z * z)) * gx, m01 = 2 * (x * y - w * z) * l, m02 = 2 * (x * z + w * y) * k, m10 = 2 * (x * y + w * z) * gx, m11 = (1 - 2 * (x * x + z * z)) * l, m12 = 2 * (y * z - w * x) * k, m20 = 2 * (x * z - w * y) * gx, m21 = 2 * (y * z + w * x) * l, m22 = (1 - 2 * (x * x + y * y)) * k, hx = H[h], hy = H[h + 1], hz = H[h + 2];
      const tx = P[h] - m00 * hx - m01 * hy - m02 * hz, ty = P[h + 1] - m10 * hx - m11 * hy - m12 * hz, tz = P[h + 2] - m20 * hx - m21 * hy - m22 * hz;
      for (let r = 0; r < 3; r++) { const a0 = M[r * 4], a1 = M[r * 4 + 1], a2 = M[r * 4 + 2], q = j * 12 + r * 4; out[q] = a0 * m00 + a1 * m10 + a2 * m20; out[q + 1] = a0 * m01 + a1 * m11 + a2 * m21; out[q + 2] = a0 * m02 + a1 * m12 + a2 * m22; out[q + 3] = a0 * tx + a1 * ty + a2 * tz + M[r * 4 + 3]; }
    }
  }
  /** Seen again after a while, or put somewhere else: nothing to go on from. */
  forget() { this.fresh = true; }
  abstract pose(a: AnimalAt, dt: number): void;
  /** Where a spot of the standing model is in the world now. */
  protected world(a: AnimalAt, v: P3, to: THREE.Vector3) { const s = this.scale, cy = cos(a.yaw), sy = sin(a.yaw), cp = cos(a.pitch ?? 0), sp = sin(a.pitch ?? 0), f = v[0] * cp - v[1] * sp; return to.set(a.x + s * (cy * f - sy * v[2]), a.y + s * (v[0] * sp + v[1] * cp), a.z + s * (sy * f + cy * v[2])); }
  /** Brings a foot's place in the world into the body's own measure. */
  protected seen(f: Foot, a: AnimalAt) { const c = cos(a.yaw), n = sin(a.yaw), dx = (f.x - a.x) / this.scale, dz = (f.z - a.z) / this.scale; f.lx = (dx * c + dz * n) / cos(a.pitch ?? 0); f.lz = -dx * n + dz * c; f.lyaw = wrap(f.yaw - a.yaw); }
  protected steps(feet: Foot[], home: (i: number) => P3, a: AnimalAt, dt: number, g: { stride: number; duty: number; off: number[]; slack: number; pace: number; most: number }) {
    const s = this.scale, c = cos(a.yaw), n = sin(a.yaw), moved = this.fresh ? 0 : clamp(abs(a.walked - this.was), 0, 1), gone = this.fresh || hypot(a.x - this.px, a.z - this.pz) > .5 + moved * 1.5; this.was = a.walked; this.px = a.x; this.pz = a.z;
    const S = g.stride * lerp(.55, 1, this.go), D = moved / (S * s), going = a.speed > .04 || moved > dt * .04; this.phase += D; const wx = (x: number, z: number) => a.x + (x * c - z * n) * s, wz = (x: number, z: number) => a.z + (x * n + z * c) * s;
    let busy = 0, worst = -1, need = 0; for (const f of feet) if (f.u >= 0) busy++;
    for (let i = 0; i < feet.length; i++) {
      const f = feet[i], [hx, , hz] = home(i), p = frac(this.phase + g.off[i]), swing = 1 - g.duty, along = (q: number) => (q < g.duty ? g.duty / 2 - q : g.duty * ((q - g.duty) / swing - .5)) * S;
      if (gone) { const x = hx + (going ? along(p) : 0); f.put(wx(x, hz), wz(x, hz), a.yaw); }
      else {
        this.seen(f, a); const ex = f.lx - hx, ez = f.lz - hz;
        if (f.u < 0) {
          if (going) { if (p >= g.duty && p < g.duty + swing * .6 && this.phase - f.went > .4) f.lift(1 - p, this.phase); else if (ex < -g.duty / 2 * S * 1.04 - .02 * g.stride || abs(ez) > g.slack * 2.2 || f.strain > .001) f.lift(p > g.duty * .5 ? max(1 - p, swing * .7) : swing, this.phase); }
          else { const e = max(abs(ex), abs(ez) * 1.4) + abs(f.lyaw) * g.slack * 1.6; if (e > g.slack && e > need) { need = e; worst = i; } }
        }
        if (f.u >= 0) { const q = frac(f.lands + g.off[i] + 1e-6), x = going ? hx + ((q < g.duty ? g.duty / 2 - q : g.duty / 2) + max(0, f.lands - this.phase)) * S : hx; f.swing(D, going && D > 0 ? 0 : dt / g.pace, wx(x, hz), wz(x, hz), a.yaw, dt); if (f.u < 0) f.up = 0; }
      }
    }
    if (worst >= 0 && busy < g.most) feet[worst].lift(1, this.phase); for (const f of feet) { this.seen(f, a); if (f.u < 0) f.up = 0; }
  }
}

interface Gait { stride: number; duty: number; lift: number; knee: number; toe: number; give: number; crouch: number; bob: number; sway: number; roll: number; yaw: number; nod: number; walkNeck: P3; restNeck: P3; pace: number; breath: number; earUp: boolean; blade: number;
  /** Size against an ox, the speed at which it walks out fully, how far a foot may stand from where it belongs, and a full step's length for lifting. */ u: number; quick: number; slack: number; full: number;
  /** From which speed to which it breaks into a trot, and the trot's stride and share of time on the ground. */ trot?: [number, number, number, number]; /** Brings its food up again. */ cud: boolean; tail: 'switch' | 'short' | 'brush';
  /** Eating off the ground: where the mouth goes, how far the breast sinks and tips for it, how much the neck gives, and how long one spell with the head down lasts. */ crop?: { x: number; y: number; sink: number; tip: number; long: number; every: number };
  /** Lying: how far the trunk comes down, how the bones of a fore and a hind leg are turned then (upper, middle, lower, pastern, foot, sideways), which end goes down first, how long it takes, and the neck while resting and asleep. */ fold?: { drop: number; fore: number[]; hind: number[]; foreFirst: boolean; time: number; neck: P3; asleep: P3; aside: number; /** Dogs: how much deeper the hind end lies, how far the breast tips forward in sleep, and how the tail is laid down. */ rump?: number; doze?: number; curl?: P3 };
  /** Sitting: where the hips go, how the hips, the two parts of the back and the breast stand up, how the shoulder blade gives, how a hind leg folds, how much further back the forefeet stand, the neck, and how long it takes. */
  sit?: { x: number; y: number; back: [number, number, number, number]; blade: number; hind: number[]; step: number; neck: P3; time: number }; /** How far a dog opens its mouth to bark. */ gape?: number }
type Four = 'ox' | 'mule' | 'sheep' | 'goat' | 'dog' | 'watchdog';
const DOG: Gait = { stride: .95, duty: .62, lift: .04, knee: .8, toe: .7, give: .12, crouch: .008, bob: .007, sway: .008, roll: .03, yaw: .04, nod: .02, walkNeck: [-.14, -.12, .04], restNeck: [-.14, -.16, -.1], pace: .28, breath: 2.2, earUp: false, blade: .32, u: .47, quick: .6, slack: .045, full: .34, trot: [1.35, 1.95, 1.45, .43], cud: false, tail: 'brush',
    crop: { x: .60, y: .02, sink: .05, tip: .12, long: 1.08, every: 1e6 }, fold: { drop: .265, fore: [.30, 1.38, 1.36, .6, .04, .05], hind: [.70, -.20, 1.28, .8, .05, .26], foreFirst: false, time: 1.9, neck: [.05, .06, -.05], asleep: [0, 0, 0], aside: 0 },
    sit: { x: -.06, y: -.315, back: [.62, .80, .70, .48], blade: -.50, hind: [1.19, -.09, 1.15, .30, .02, .24], step: .16, neck: [.32, .20, -.02], time: 1.1 }, gape: .2 };
const GAIT: Record<Four, Gait> = {
  ox: { stride: 1.5, duty: .64, lift: .055, knee: .95, toe: .8, give: .12, crouch: .012, bob: .009, sway: .016, roll: .035, yaw: .035, nod: .022, walkNeck: [-.03, -.10, -.12], restNeck: [-.20, -.34, -.42], pace: .55, breath: 3.9, earUp: false, blade: .34, u: 1, quick: .55, slack: .085, full: .55, cud: true, tail: 'switch' },
  mule: { stride: 1.6, duty: .62, lift: .065, knee: 1.05, toe: .9, give: .2, crouch: .012, bob: .012, sway: .013, roll: .04, yaw: .04, nod: .035, walkNeck: [-.10, -.12, -.02], restNeck: [-.42, -.46, -.34], pace: .5, breath: 4.6, earUp: true, blade: .32, u: 1, quick: .55, slack: .085, full: .55, cud: false, tail: 'switch' },
  sheep: { stride: .72, duty: .64, lift: .032, knee: .95, toe: .75, give: .14, crouch: .006, bob: .005, sway: .007, roll: .03, yaw: .035, nod: .03, walkNeck: [.02, .02, -.04], restNeck: [-.10, -.14, -.2], pace: .32, breath: 2.6, earUp: false, blade: .3, u: .46, quick: .4, slack: .042, full: .26, trot: [.95, 1.5, 1.05, .46], cud: true, tail: 'short',
    crop: { x: .50, y: .012, sink: .075, tip: .24, long: 1.27, every: 27 }, fold: { drop: .292, fore: [-.16, 1.42, -1.42, -1.5, -1.6, .10], hind: [.78, -.42, 1.34, .85, .35, .16], foreFirst: true, time: 2.6, neck: [.10, .10, -.06], asleep: [-.34, -.30, -.28], aside: .35 } },
  goat: { stride: .82, duty: .62, lift: .036, knee: 1, toe: .8, give: .16, crouch: .006, bob: .006, sway: .007, roll: .03, yaw: .035, nod: .035, walkNeck: [.02, .03, -.02], restNeck: [-.10, -.14, -.2], pace: .3, breath: 2.9, earUp: true, blade: .3, u: .48, quick: .45, slack: .042, full: .3, trot: [1.05, 1.6, 1.15, .45], cud: true, tail: 'short',
    crop: { x: .49, y: .012, sink: .085, tip: .27, long: 1.28, every: 21 }, fold: { drop: .315, fore: [-.16, 1.42, -1.42, -1.5, -1.6, .10], hind: [.78, -.42, 1.34, .85, .35, .16], foreFirst: true, time: 2.4, neck: [.08, .10, -.06], asleep: [-.34, -.30, -.28], aside: .4 } },
  dog: DOG,
  // heavier on its feet, its head carried lower, and a mouth that really opens
  watchdog: { ...DOG, crop: { x: .56, y: .035, sink: .105, tip: .26, long: 1.15, every: 1e6 }, fold: { ...DOG.fold!, drop: .222, rump: .052, doze: .05, curl: [.22, .37, .75] }, roll: .038, sway: .010, nod: .028, quick: .65, walkNeck: [-.18, -.16, .06], gape: .5 },
};
/** A dog's neck and head as it stands and barks, what each bark adds, and as it growls. */
const BARK: P3 = [.10, .10, .02], JERK: P3 = [.15, .18, .25], GROWL: P3 = [-.50, -.34, -.02], NONE = [0, 0, 0, 0], CURL: P3 = [.22, .42, .62];
/** left hind, left fore, right hind, right fore: a walk always has one foot coming down after the other. */
const LEGS = ['HL', 'FL', 'HR', 'FR'] as const, BEAT = [0, .75, .5, .25], /** At a trot the feet come down two by two across the body. */ PAIR = [0, .5, .5, 0];

/** An ox, a mule, a sheep, a goat or a dog. */
export class Beast extends Body {
  /** Goes up by one at the moment of every bark, just as the mouth opens. */ barks = 0; private since = 9; private cue = .25; private left = 0; private seat = 0; private rage = 0; private snarl = 0; private gaze = 0; private readonly ringed: number; private readonly dog: boolean;
  private readonly g: Gait; private readonly feet = LEGS.map(() => new Foot()); private readonly homes: P3[]; private readonly toes: P3[]; private readonly L: { top: number; leg: number[]; fore: boolean; side: number }[]; private readonly J: Record<'hips' | 'spine1' | 'spine2' | 'chest' | 'neck1' | 'neck2' | 'head' | 'jaw' | 'earL' | 'earR' | 'tail1' | 'tail2' | 'tail3', number>; private eat = 0; private low = 0; private readonly dine: [P3, P3]; private chew = 0; private fast = 0; private readonly beat = [...BEAT]; private down = 0; private crop = 0; private sip = 0; private nap = 0; private wag = 0; /** How far the fore and the hind end have come down. */ private readonly sunk: [number, number] = [0, 0]; private long = 1; private readonly plate: P3[] = [];
  constructor(id: string, file: AnimalFile, kind: Four) {
    super(id, file); const dog = this.dog = kind === 'dog' || kind === 'watchdog', g = this.g = GAIT[kind], m = file.marks; this.ringed = file.joints.findIndex(q => q[0] === 'ring'); const r = (k: number) => chance(this.seed, k, 90); this.J = Object.fromEntries(['hips', 'spine1', 'spine2', 'chest', 'neck1', 'neck2', 'head', 'jaw', 'earL', 'earR', 'tail1', 'tail2', 'tail3'].map(k => [k, this.j(k)])) as typeof this.J; void g;
    (this as { size: number }).size = kind === 'watchdog' ? 1 : g.u < 1 && !dog ? .92 + .14 * r(1) : .975 + .05 * r(1); const b = kind === 'sheep' ? 1.02 + .28 * r(2) : kind === 'dog' ? 1.12 : kind === 'watchdog' ? 1 : .9 + .2 * r(2), w = kind === 'sheep' ? -.02 - .05 * r(3) : kind === 'watchdog' ? 0 : (r(3) - .5) * .07; this.tint.splice(0, 3, b * (1 + w), b, b * (1 - w * 1.3));
    this.L = LEGS.map(k => { const fore = k[0] === 'F', s = k[1]; return { fore, side: s === 'L' ? -1 : 1, top: this.j(fore ? 'scapula' + s : 'hips'), leg: (fore ? ['upperF', 'lowerF', 'cannonF', 'pasternF', 'hoofF'] : ['thigh', 'shank', 'cannonH', 'pasternH', 'hoofH']).map(q => this.j(q + s)) }; });
    this.toes = LEGS.map(k => m['toe' + k]); this.homes = LEGS.map((k, i) => { const o = LEGS.indexOf((k[0] + (k[1] === 'L' ? 'R' : 'L')) as typeof k), a = this.toes[i], c = this.toes[o]; return [(a[0] * .35 + c[0] * .65 + a[0] * .3) / 1.3, 0, (abs(a[2]) + abs(c[2])) / 2 * Math.sign(a[2])]; });
    const manger = m.chest[0] + .55, c = g.crop, f = g.fold; this.dine = c ? [[0, 0, 0], [0, 0, 0]] : [this.stoop(manger + .07, .70), this.stoop(manger + .06, .95)];
    if (c && f) { // mouth to the grass, to the water, and a dog's chin on its paws
      const H = this.H, J = this.J, at = (sink: number, tip: number, all = 0): [number, number] => { const hx = H[J.hips * 3], run = H[J.chest * 3] + .12 - hx, t = -sink / run, q = t - tip, ax = H[J.chest * 3] - hx, ay = H[J.chest * 3 + 1] - H[J.hips * 3 + 1], bx = H[J.neck1 * 3] - H[J.chest * 3], by = H[J.neck1 * 3 + 1] - H[J.chest * 3 + 1]; return [hx + ax * cos(t) - ay * sin(t) + bx * cos(q) - by * sin(q), H[J.hips * 3 + 1] - all + ax * sin(t) + ay * cos(t) + bx * sin(q) + by * cos(q)]; };
      this.plate.push(this.stoop(c.x, c.y, at(c.sink, c.tip), c.long, kind === 'watchdog'), this.stoop(c.x + .03, c.y - .05, at(c.sink * 1.3, c.tip * 1.2), c.long, kind === 'watchdog'), dog ? this.stoop(kind === 'dog' ? .62 : .60, kind === 'dog' ? .075 : .072, at(-(f.rump ?? 0), f.doze ?? .15, f.drop + (f.rump ?? 0)), 1.2, kind !== 'dog') : f.asleep);
    }
  }
  /** The turns of neck and head that bring the mouth to a place in front. */
  private stoop(x: number, y: number, base?: [number, number], long = 1, straight = false): P3 {
    const { neck1, neck2, head } = this.J, h = (j: number) => [this.H[j * 3], this.H[j * 3 + 1]], [nx, ny] = h(neck1), [ox, oy] = h(neck2), [qx, qy] = h(head), [ax, ay] = base ?? [nx, ny], bx = ax + (ox - nx) * long, by = ay + (oy - ny) * long, cx = bx + (qx - ox) * long, cy = by + (qy - oy) * long, [mx, my] = this.file.marks.mouth, rx = mx - qx, ry = my - qy; let best: P3 = [0, 0, 0], cost = 1e9;
    for (let t = base ? -1.35 : -1.1; t < .3; t += .02) { let px = x - rx * cos(t) + ry * sin(t), py = y - rx * sin(t) - ry * cos(t), over = 0; if (straight) { const far = .998 * (hypot(bx - ax, by - ay) + hypot(cx - bx, cy - by)), l = hypot(px - ax, py - ay), q = min(1, far / l); over = max(0, l - far); px = ax + (px - ax) * q; py = ay + (py - ay) * q; } solve(bx - ax, by - ay, 0, cx - bx, cy - by, 0, px - ax, py - ay, 0, 1); if (py > ay) { /* solve() reaches downwards; mirror it for a raised head */ solve(bx - ax, -(by - ay), 0, cx - bx, -(cy - by), 0, px - ax, -(py - ay), 0, -1); reach.a *= -1; reach.b *= -1; } const c = (reach.short + over) * 40 + abs(reach.a) * .5 + abs(reach.b - reach.a) + abs(t - reach.b) * .9 + abs(t + .3) * .3; if (c < cost) { cost = c; best = [reach.a, reach.b, t]; } }
    return best;
  }
  pose(a: AnimalAt, dt: number) {
    const { g, J, H, P, feet, seed } = this, t = a.t, s = this.scale = (a.scale ?? 1) * this.size, ease = (r: number) => this.fresh ? 1 : 1 - exp(-dt * r), going = a.speed > .04;
    this.go += (clamp(a.speed / g.quick, 0, 1) - this.go) * ease(4); const go = this.go; this.look += (clamp(a.look ?? 0, -1, 1) - this.look) * ease(2.2); this.eat += ((a.act === 'eat' && !going && this.ringed < 0 ? 1 : 0) - this.eat) * ease(1.6); this.low += ((a.act === 'rest' && !going ? 1 : 0) - this.low) * ease(1);
    const U = g.u, fd = g.fold, cr = g.crop, trot = g.trot; if (trot) { this.fast += (step(trot[0], trot[1], a.speed) - this.fast) * ease(5); for (let i = 0; i < 4; i++) this.beat[i] = lerp(BEAT[i], PAIR[i], this.fast); } const fast = this.fast, beat = this.beat, stride = trot ? lerp(g.stride, trot[2], fast) : g.stride, duty = trot ? lerp(g.duty, trot[3], fast) : g.duty;
    if (fd) { const lie = (a.act === 'lie' || a.act === 'sleep') && !going; this.down = this.fresh ? +lie : clamp(this.down + (lie ? dt : -dt) / fd.time, 0, 1); const one = smooth(this.down / .62), two = smooth((this.down - .34) / .66); this.sunk[0] = fd.foreFirst ? one : two; this.sunk[1] = fd.foreFirst ? two : one; this.nap += ((a.act === 'sleep' && this.down > .9 ? 1 : 0) - this.nap) * ease(.9); }
    const S = g.sit, seated = !!S && a.act === 'sit' && !going, st = S ? smooth(this.seat = this.fresh ? +seated : clamp(this.seat + (seated ? dt : -dt) / S.time, 0, 1)) : 0; let kick = 0, gr = 0, bk = 0, gape = 0;
    if (this.dog) {
      // a bark: the head flies forward and up and the mouth opens, three or four times, then a breath
      const ready = a.act === 'bark' && !going && this.down < .1 && this.seat < .1; this.since += dt; if (!ready) { this.cue = .25; this.left = 0; } else for (this.cue -= dt; this.cue <= 0;) { const k = ++this.barks; if (this.left <= 0) this.left = 3 + +(chance(seed, k, 80) < .45); this.since = -this.cue; this.cue += --this.left > 0 ? .55 * (.95 + .1 * chance(seed, k, 81)) : 1.15 + 1.3 * chance(seed, k, 82); }
      const n = this.since; kick = n < .075 ? smooth(n / .075) : exp(-(((n - .075) / .13) ** 2)) - (ready && this.cue < .1 ? .16 * smooth(1 - this.cue / .1) : 0); gape = n < .05 ? smooth(n / .05) : 1 - step(.13, .27, n); this.rage += (+ready - this.rage) * ease(6); this.snarl += (+(a.act === 'growl' && !going) - this.snarl) * ease(3.2); bk = this.rage; gr = smooth(this.snarl);
      const look = t / 3.1 + chance(seed, 2, 83), q = floor(look), at = chance(seed, q, 84) < .8 ? 1.7 * (chance(seed, q, 85) - .5) : 0; this.gaze += ((seated ? at : 0) - this.gaze) * ease(3.4);
    }
    if (cr) { this.crop += ((a.act === 'graze' || a.act === 'drink' || a.act === 'eat' && this.ringed >= 0) && a.speed < .5 ? 1 - this.crop : -this.crop) * ease(2.6); this.sip += ((a.act === 'drink' ? 1 : 0) - this.sip) * ease(3); } const [sf, sh] = this.sunk, idle = (1 - go) * (1 - .85 * max(gr, bk));
    const fall = tan(a.pitch ?? 0); this.steps(feet, i => { const h = this.homes[i], k = floor(t / 37 + chance(seed, i, 40)); this.home[0] = h[0] - (i & 1 ? .06 * U : 0) * go - .9 * U * fall + (chance(seed, k, 41 + i) - .5) * .11 * U * idle + (i & 1 ? .05 * smooth(this.crop) - (seated ? S!.step : 0) : 0); this.home[2] = h[2]; return this.home; }, a, dt, { stride, duty, off: beat, slack: g.slack, pace: g.pace, most: 1 }); this.fresh = false;
    // the trunk: rises over each pair of legs in turn, sways to the side that carries, and the hip of the swinging leg drops
    const f = this.phase, d = duty / 2, hind = (k: number) => cos(TAU * k * (f + beat[0] - d)), fore = (k: number) => cos(TAU * k * (f + beat[1] - d)), eats = smooth(this.crop) * (1 - this.lifted(t)), shift = drift(seed, t, 17, 1) * idle, breath = sin(TAU * t / g.breath + seed % 7) * (1 + go * .4), sag = go * g.crouch * (1 + fast), bounce = 1 + 1.6 * fast, drop = fd ? fd.drop : 0, yh = -sag + go * g.bob * bounce * hind(2) - (drop + (fd?.rump ?? 0)) * sh, yf = -sag + go * g.bob * bounce * fore(2) - drop * sf - .035 * gr + .012 * bk * kick - (cr ? cr.sink * eats * (1 + .3 * this.sip) : 0), hx = H[J.hips * 3], run = H[J.chest * 3] + (U < 1 ? .12 : .25) - hx, zh = -go * g.sway * hind(1) * (1 - fast * .7) + .02 * U * shift, zf = -go * g.sway * fore(1) * (1 - fast * .7) + .012 * U * shift, tip = cr ? cr.tip * eats * (1 + .2 * this.sip) + (g.tail === 'brush' ? fd?.doze ?? .15 : .04) * sf * this.nap : 0, tilt = (yf - yh) / run, veer = (zf - zh) / run;
    const lame = this.hip(a, idle * (1 - st)), roll = go * g.roll * hind(1) + .014 * shift + lame[0] * .035 * lame[1], swingY = -go * g.yaw * (1 - fast * .7) * cos(TAU * (f + beat[0])), foreY = go * g.yaw * .6 * (1 - fast * .7) * cos(TAU * (f + beat[1])), rollF = go * g.roll * .55 * fore(1) + .006 * shift;
    const up = S ? S.back : NONE; this.turn(J.hips, veer - swingY, tilt + up[0] * st, roll); this.at(J.hips, hx + (S ? S.x * st : 0) + .022 * bk * (kick - .25), H[J.hips * 3 + 1] + yh + (S ? S.y * st : 0) - .008 * U * lame[1], zh); this.turn(J.spine1, veer - swingY * .4, tilt + up[1] * st, roll * .75 + rollF * .1); this.turn(J.spine2, veer + foreY * .3, tilt - tip * .6 + up[2] * st, roll * .35 + rollF * .5); this.turn(J.chest, veer + foreY, tilt - tip + up[3] * st + .035 * bk * kick, rollF); this.hang(J.spine1); this.hang(J.spine2); this.hang(J.chest); this.wide[J.spine1] = 1 + .013 * breath; this.wide[J.spine2] = 1 + .009 * breath;
    for (let i = 0; i < 4; i++) this.leg(i, lame, duty);
    // neck and head
    const nod = go * g.nod * (1 - fast * .5) * cos(2 * TAU * (f + beat[1] - .1)), e = smooth(this.eat), low = smooth(this.low), cycle = frac(t / 11.5 + chance(seed, 2)), lift = step(.60, .68, cycle) * (1 - step(.93, .99, cycle)), nibble = (1 - lift) * (.035 * sin(t * 2.1 + seed % 5) + .03 * drift(seed, t, 3.1, 7)), L = clamp(this.look + this.gaze, -1, 1) * (1 - .55 * low) * (1 - .8 * eats) * (1 - this.nap) + (fd ? fd.aside * this.nap * (seed & 1 ? 1 : -1) : 0), wag = idle * (.05 * drift(seed, t, 13, 3) + .03 * drift(seed, t, 5.3, 4)) + e * (1 - lift) * .16 * drift(seed, t, 6.1, 8), lazy = idle * .035 * drift(seed, t, 11, 5) + .006 * breath;
    const [dn, high] = this.dine, side = [.28, .62, 1], js = [J.neck1, J.neck2, J.head]; for (let k = 0; k < 3; k++) { const free = g.walkNeck[k] * go + g.restNeck[k] * low + nod * (k + 1) / 2 + lazy * (k + 1) / 2, meal = lerp(dn[k], high[k], lift) + nibble * (k + 1) / 2;
      let up3 = lerp(free, meal, e) + tilt * (1 - k * .4) * (1 - (sf + sh) / 2), side3 = 0; if (cr && fd) { const dig = lerp(this.plate[0][k], this.plate[1][k], this.sip) + (1 - this.sip) * (.05 * sin(t * 3.4 + seed % 5) * (k === 2 ? 1 : .15)) + this.sip * .02 * sin(t * 2.2), laid = lerp(fd.neck[k], this.plate[2][k], smooth(this.nap)) + .012 * breath; up3 = lerp(lerp(up3, laid + lazy * (1 - this.nap), min(sf, sh)), dig, eats); side3 = eats * (1 - this.sip) * (.22 * sin(t * .43 + seed % 7) + .07 * sin(t * 1.3 + seed % 3)) * side[k]; }
      if (this.dog) up3 += (S ? S.neck[k] * st : 0) + BARK[k] * bk + JERK[k] * bk * kick + GROWL[k] * gr + (gr > .01 ? .004 * gr * sin(t * 61 + k) : 0);
      this.turn(js[k], veer + foreY * (.6 - .3 * k) + (L * (1 - e * .6) + wag * (1 - eats)) * side[k] + side3, up3, rollF * (1 - k * .5) - (L * .10 + wag * .2) * side[k] * (1 - e)); this.hang(js[k]); if (cr && k && eats + this.nap + gr + bk > .001) this.longer(js[k], 1 + (cr.long - 1) * eats + (g.tail === 'brush' ? .2 * smooth(this.nap) + .07 * gr + .10 * bk * max(0, kick) : 0)); }
    // chewing: at the manger, and between meals an ox brings up its food and chews it again
    const cud = g.cud && !going && this.nap < .5 && frac(t / 71 + chance(seed, 5)) < .55 ? frac(t / 9.7) < .84 ? .8 : 0 : 0, want = max(e * (cycle < .06 || cycle > .97 ? .4 : 1), cud * (1 - e), this.crop * (1 - this.sip * .7) * .8); this.chew += (want - this.chew) * ease(5); const c = t * TAU * (g.earUp ? 1.45 : 1.15) * (U < 1 ? 1.35 : 1); this.add(J.jaw, this.chew * .075 * cos(c), -this.chew * (.055 + .06 * sin(c)) - (g.gape ?? 0) * (gape * bk + gr * (.16 + .02 * sin(t * 53))), 0); this.hang(J.jaw);
    // the iron ring hangs straight down whatever the neck does, swings a little, and lies back when the throat is near the ground
    if (this.ringed >= 0) { const r = this.ringed; this.turn(r, veer + L * .5, 0, 0); this.hang(r); const y = P[r * 3 + 1]; this.turn(r, veer + L * .5, (y < .042 ? -acos(clamp((y - .005) / .037, 0, 1)) : 0) + .16 * go * sin(2 * TAU * f) + .3 * bk * kick, .04 * drift(seed, t, 3.7, 86) * idle); }
    for (const [j, sg, salt] of [[J.earL, -1, 11], [J.earR, 1, 21]] as const) { const q = now(seed, t, 3.2, .42, .42, salt), flick = q < 0 ? 0 : sin(q * PI * 3) * (1 - q), turnTo = .22 * drift(seed, t, 7, salt + 5) + (sg * L > 0 ? .1 : 0); if (g.earUp) this.add(j, sg * (turnTo + flick * .5), .10 * drift(seed, t, 9, salt + 6) - low * .35 - .1 * go + flick * .22, sg * (.08 + low * .22 + abs(flick) * .25)); else this.add(j, sg * (turnTo * .8 - .1 + flick * .5 - .25 * gr + .12 * bk), flick * .15 - .22 * gr + .08 * bk * kick, sg * (.12 + low * .16 - flick * .5)); this.hang(j); }
    // the tail hangs, sways with the walk, and now and then lashes at the flies
    if (g.tail !== 'switch') this.brush(a, dt, go, f, idle, st, bk, gr); else { const lash = now(seed, t, 8, .55, 2.6, 31), w = lash < 0 ? 0 : sin(lash * PI), beat = lash < 0 ? 0 : lash * TAU * 2.2, sideways = (lag: number) => w * sin(beat - lag) * (chance(seed, floor(t / 8), 33) > .5 ? 1 : -1) + .16 * go * sin(TAU * f - lag) + .05 * idle * drift(seed, t, 6, 35), droop = g.earUp ? 0 : .10; this.add(J.tail1, 0, droop * .5 + .02 * go, .30 * sideways(0) - roll * .5 + (g.earUp ? 0 : .02)); this.hang(J.tail1); this.add(J.tail2, 0, droop, .42 * sideways(.7) - (g.earUp ? 0 : -.08)); this.hang(J.tail2); this.add(J.tail3, w * .3 * sin(beat - 1.2), droop * 1.1, .5 * sideways(1.35) - (g.earUp ? 0 : -.09)); this.hang(J.tail3); }
    void s; void P; this.write(a);
  }
  /** Between mouthfuls it raises its head for a while and chews. */
  private lifted(t: number) { const c = this.g.crop; if (!c) return 0; const q = frac(t / c.every + chance(this.seed, 3)); return (1 - this.sip) * step(.84, .88, q) * (1 - step(.955, .99, q)); }
  /** Lets a joint stand further off from the one before it: a neck gives. */
  private longer(j: number, k: number) { const h = j * 3, p = this.up[j] * 3, P = this.P; for (let i = 0; i < 3; i++) P[h + i] = P[p + i] + (P[h + i] - P[p + i]) * k; }
  /** The tail of a sheep or a goat, which hangs and flicks, and that of a dog, which wags. */
  private brush(a: AnimalAt, dt: number, go: number, f: number, idle: number, st = 0, bk = 0, gr = 0) {
    const { J, seed, g } = this, t = a.t, flick = now(seed, t, 5.5, .5, .9, 31), w = flick < 0 ? 0 : sin(flick * PI) * sin(flick * TAU * 3.5), sf = this.sunk[1]; this.wag += (clamp(a.wag ?? 0, 0, 1) - this.wag) * (this.fresh ? 1 : 1 - exp(-dt * 3)); const m = this.wag;
    const lay = step(0, .55, sf), [c1, c2, c3] = g.fold?.curl ?? CURL; if (g.tail === 'brush') { const beat = sin(t * TAU * (1.5 + 1.1 * m)), s = m * .5 * beat + .06 * go * sin(TAU * f) + .03 * idle * drift(seed, t, 6, 35), raise = (-.30 * m - .12 * go * (1 - .5 * m) - .12 * this.fast - .32 * bk - .16 * gr) * (1 - sf); this.add(J.tail1, s * .35, raise * .35 - c1 * lay - .35 * st, s * .25); this.hang(J.tail1); this.add(J.tail2, s * .7, raise - c2 * lay - 1.65 * st, s * .4); this.hang(J.tail2); const l = m * .5 * sin(t * TAU * (1.5 + 1.1 * m) - .9); this.add(J.tail3, l * .8 + sf * .4 * (seed & 2 ? 1 : -1), raise * .7 - c3 * lay + .18 * st, l * .3); this.hang(J.tail3); }
    else { const goat = g.earUp, s = w * .55 + .10 * go * sin(TAU * f), up = goat ? .1 * idle * drift(seed, t, 9, 36) - .25 * this.fast + (flick < 0 ? 0 : -.35 * sin(flick * PI)) : 0; this.add(J.tail1, goat ? s : 0, up + .12 * sf * (goat ? 0 : 1), goat ? 0 : s * .4); this.hang(J.tail1); this.add(J.tail2, goat ? s * .8 : 0, up * .6 - .30 * sf * (goat ? 0 : 1), goat ? 0 : s * .6); this.hang(J.tail2); this.add(J.tail3, goat ? s * .6 : 0, goat ? 0 : -1.15 * sf, goat ? 0 : s * .6); this.hang(J.tail3); }
  }
  private readonly home: P3 = [0, 0, 0]; private readonly easy: [number, number] = [1, 0];
  /** Every so often one hind foot is eased and stands on its tip: which side, and how much. */
  private hip(a: AnimalAt, idle: number): [number, number] { const every = this.g.earUp ? 26 : 41, u = a.t / every + chance(this.seed, 0, 50), k = floor(u), q = u - k, on = chance(this.seed, k, 51) < (this.g.earUp ? .8 : .5) ? step(.08, .13, q) * (1 - step(.88, .93, q)) : 0; this.easy[0] = chance(this.seed, k, 52) < .5 ? -1 : 1; this.easy[1] = on * step(.9, 1, idle); return this.easy; }
  private leg(i: number, easy: [number, number], duty: number) {
    const { g, H, P } = this, l = this.L[i], f = this.feet[i], [j1, j2, j3, j4, j5] = l.leg, toe = this.toes[i], h = (j: number, k: number) => H[j * 3 + k], u = f.u < 0 ? 0 : f.up, big = clamp(f.far / this.scale / g.full, .3, 1), p = frac(this.phase + this.beat[i]), load = f.u < 0 && p < duty ? this.go * sin(PI * p / duty) : 0, lain = smooth((this.sunk[l.fore ? 0 : 1] - .28) / .72), S = g.sit, sat = S ? smooth(this.seat) : 0, w = l.fore ? lain : 1 - (1 - lain) * (1 - sat);
    const tired = l.fore || l.side !== easy[0] ? 0 : easy[1]; let pitch = u > 0 ? big * (-g.toe * (l.fore ? 1 : .85) * hump(u, .3) + .12 * hump(clamp((u - .6) / .4, 0, 1), .6)) : 0; pitch -= tired * .62; const up = u > 0 ? g.lift * big * hump(u, l.fore ? .45 : .5) : 0, kappa = l.fore ? -g.knee * big * hump(u, .42) : 0, yaw = clamp(f.lyaw, -.4, .4);
    if (l.fore) { this.hang(l.top); } else this.hang(j1);
    // from the tip of the hoof up to the fetlock, then the long bones between that and the body. A leg stretched to its end lifts its heel.
    const tx = toe[0] - h(j5, 0), ty = toe[1] - h(j5, 1), tz = toe[2] - h(j5, 2), cy = cos(yaw), sy = sin(yaw), wx = h(j5, 0) - h(j4, 0), wy = h(j5, 1) - h(j4, 1), wz = h(j5, 2) - h(j4, 2); let fx = 0, fy = 0, fz = 0, cx = 0, hy = 0, cz = 0, sink = 0, blade = 0, sx = 0, sY = 0, sz = 0;
    for (let k = 0; k < 8; k++) {
      const c = cos(pitch), n = sin(pitch), ox = tx * c - ty * n; hy = up - (tx * n + ty * c); cx = f.lx - ox * cy + tz * sy; cz = f.lz - ox * sy - tz * cy; sink = load * g.give + pitch * (u > 0 ? .8 : .55); const c2 = cos(sink), n2 = sin(sink), px = wx * c2 - wy * n2; fx = cx - px * cy + wz * sy * .5; fy = hy - (wx * n2 + wy * c2); fz = cz - px * sy * .5 - wz;
      if (l.fore) { const tj = l.top, lean = atan2(fx - P[tj * 3], P[tj * 3 + 1] - fy) - atan2(h(j4, 0) - h(tj, 0), h(tj, 1) - h(j4, 1)); blade = g.blade * lean * (1 - w) + (S ? S.blade * sat * (1 - lain) : 0); const o = this.J.chest; this.Q.copyWithin(tj * 4, o * 4, o * 4 + 4); this.add(tj, 0, blade, 0); const v = this.carry(tj, h(j1, 0), h(j1, 1), h(j1, 2)); sx = v[0]; sY = v[1]; sz = v[2]; const q = cos(kappa), r = sin(kappa), bx = h(j4, 0) - h(j3, 0), by = h(j4, 1) - h(j3, 1); solve(h(j2, 0) - h(j1, 0), h(j2, 1) - h(j1, 1), h(j2, 2) - h(j1, 2), h(j3, 0) - h(j2, 0) + bx * q - by * r, h(j3, 1) - h(j2, 1) + bx * r + by * q, h(j4, 2) - h(j2, 2), fx - sx, fy - sY, fz - sz); }
      else { sx = P[j1 * 3]; sY = P[j1 * 3 + 1]; sz = P[j1 * 3 + 2]; solve(h(j2, 0) - h(j1, 0) + h(j4, 0) - h(j3, 0), h(j2, 1) - h(j1, 1) + h(j4, 1) - h(j3, 1), h(j2, 2) - h(j1, 2) + h(j4, 2) - h(j3, 2), h(j3, 0) - h(j2, 0), h(j3, 1) - h(j2, 1), h(j3, 2) - h(j2, 2), fx - sx, fy - sY, fz - sz); }
      if (reach.short < 1e-4 || k === 7 || pitch < -1.1) break; pitch -= min(.5, reach.short * 9 / g.u);
    }
    f.strain = u > 0 || this.down > 0 ? 0 : reach.short; const { lean, a, b } = reach;
    if (w > 0) { // folding under the body: from here on the bones say where the foot is
      const F = l.fore ? g.fold!.fore : g.fold!.hind, part = l.fore || !S ? 0 : sat * (1 - lain) / w, G = (k: number) => part ? F[k] + (S!.hind[k] - F[k]) * part : F[k], m = lean * (1 - w) - l.side * G(5) * w, q = (from: number, k: number) => from + (G(k) - from) * w; let A = q(a, 0), B = q(b, 1); const C = q(l.fore ? b + kappa : a, 2);
      if (part) { // sitting down and getting up, the hind paws keep to the ground: bend the leg until they do
        const E = q(pitch, 4), K = q(sink, 3), want = up - (tx * sin(E) + ty * cos(E)) - (wx * sin(K) + wy * cos(K)); let y = NaN, x = 0; for (let k = 0; k < 3; k++) { this.limb(j1, m, A); this.limb(j2, m * (1 - .3 * w), B); this.hang(j2); this.limb(j3, m * (1 - .7 * w), C); this.hang(j3); const v = this.carry(j3, h(j4, 0), h(j4, 1), h(j4, 2)), miss = (want - v[1]) * min(1, sat * 5) * (1 - lain); if (y !== y) { x = v[0]; y = v[1]; } y += miss;
          const n = C - A, r = cos(n), o = sin(n), bx = h(j4, 0) - h(j3, 0), by = h(j4, 1) - h(j3, 1); solve(h(j2, 0) - h(j1, 0) + bx * r - by * o, h(j2, 1) - h(j1, 1) + bx * o + by * r, 0, h(j3, 0) - h(j2, 0), h(j3, 1) - h(j2, 1), 0, x - sx, y - sY, 0); A = reach.a; B = reach.b; }
      }
      this.limb(j1, m, A); if (l.fore) this.at(j1, sx, sY, sz); this.limb(j2, m * (1 - .3 * w), B); this.hang(j2); this.limb(j3, m * (1 - .7 * w), C); this.hang(j3); this.limb(j4, 0, q(sink, 3)); this.hang(j4); this.limb(j5, 0, q(pitch, 4)); this.hang(j5); return;
    }
    this.limb(j1, lean, a); this.limb(j2, lean, b); this.limb(j3, lean, l.fore ? b + kappa : a); if (l.fore) this.at(j1, sx, sY, sz); this.hang(j2); this.hang(j3);
    // a hoof in the air need not get all the way there: it goes as far as the bones do
    if (u > 0) { const v = this.carry(j3, h(j4, 0), h(j4, 1), h(j4, 2)); cx += v[0] - fx; hy += v[1] - fy; cz += v[2] - fz; fx = v[0]; fy = v[1]; fz = v[2]; } this.at(j4, fx, fy, fz); this.turn(j4, yaw * .5, sink, 0); this.at(j5, cx, hy, cz); this.turn(j5, yaw, pitch, 0);
  }
  /** Where the yoke lies on the neck at this moment. */
  /** Where a chain's first link goes through the ring of its collar at this moment. */
  ring(a: AnimalAt, to: THREE.Vector3) { const y = this.file.marks.ring; return this.world(a, this.carry(this.ringed, y[0], y[1], y[2]), to); }
  get collared() { return this.ringed >= 0; }
  neck(a: AnimalAt, to: THREE.Vector3) { const y = this.file.marks.yoke; return this.world(a, this.carry(this.J.neck1, y[0], y[1], y[2]), to); }
}

/** A hen: two steps to a stride, a head that stays where it is while the body walks on under it, and a great deal of pecking. */
export class Hen extends Body {
  private readonly feet = [new Foot(), new Foot()]; private readonly J: Record<'hips' | 'tail' | 'neck1' | 'neck2' | 'neck3' | 'head' | 'wingL' | 'wingR', number>; private readonly legs: number[][]; private gaze = 0; private nodd = 0; private bow = 0; private readonly home: P3 = [0, 0, 0]; private fast = 0;
  constructor(id: string, file: AnimalFile) {
    super(id, file); const r = (k: number) => chance(this.seed, k, 90); this.J = Object.fromEntries(['hips', 'tail', 'neck1', 'neck2', 'neck3', 'head', 'wingL', 'wingR'].map(k => [k, this.j(k)])) as typeof this.J; this.legs = ['L', 'R'].map(s => ['thigh', 'shank', 'cannon', 'foot'].map(k => this.j(k + s)));
    (this as { size: number }).size = .9 + .16 * r(1); const pale = r(2), b = pale > .8 ? 1.45 : pale < .3 ? .55 + .2 * r(4) : .85 + .3 * r(4), w = (r(3) - .5) * .16; this.tint.splice(0, 3, b * (1 + w), b * (pale > .8 ? 1.12 : 1), b * (pale > .8 ? 1.2 : 1 - w));
  }
  pose(a: AnimalAt, dt: number) {
    const { J, H, P, feet, seed } = this, t = a.t, ease = (r: number) => this.fresh ? 1 : 1 - exp(-dt * r), h = (j: number, k: number) => H[j * 3 + k]; this.scale = (a.scale ?? 1) * this.size; const going = a.speed > .03;
    this.go += (clamp(a.speed / .25, 0, 1) - this.go) * ease(9); this.fast += (step(.7, 1.7, a.speed) - this.fast) * ease(6); const go = this.go, fast = this.fast, idle = 1 - go, stride = .28 * lerp(1, 1.65, fast), duty = lerp(.62, .34, fast), at = lerp(.052, .036, go);
    this.steps(feet, i => { this.home[0] = .046 + .008 * go - .14 * tan(a.pitch ?? 0); this.home[2] = i ? at : -at; return this.home; }, a, dt, { stride, duty, off: [0, .5], slack: .02, pace: .2, most: 1 }); this.fresh = false;
    // what it is about: a few quick pecks, a scratch at the ground, a look round
    const pecking = (a.act === 'peck' || a.act === 'eat') && !going, every = 5.2, u = t / every + chance(seed, 0, 60), k = floor(u), q = (u - k) * every, luck = chance(seed, k, 61), n = 3 + floor(chance(seed, k, 62) * 4), rate = .40 + .1 * chance(seed, k, 63), from = luck < .3 ? 1.75 : .15, bout = q - from, end = min(n * rate, every - from - .7), scratching = pecking && luck < .3 && q > .1 && q < 1.6 ? (q - .1) / 1.5 : -1; const inBout = pecking && bout > 0 && bout < end;
    this.bow += ((inBout ? 1 : scratching >= 0 ? .42 : pecking ? .22 : 0) - this.bow) * ease(8); const bow = this.bow, jab = inBout ? sin(PI * min(1, frac(bout / rate) / .55)) ** 2 * (frac(bout / rate) < .55 ? 1 : 0) : 0; this.nodd += (jab - this.nodd) * ease(38);
    // quick turns of the head, still between them
    const g0 = t / 1.15 + chance(seed, 1, 64), gk = floor(g0), aim = a.look ?? 0, glance = pecking && inBout ? 0 : going ? .25 * (chance(seed, gk, 65) - .5) : 1.7 * (chance(seed, gk, 65) - .5) * (chance(seed, gk, 66) < .75 ? 1 : 0); this.gaze += (clamp(glance + aim, -1.2, 1.2) - this.gaze) * ease(16); const cock = going || inBout ? 0 : .35 * (chance(seed, gk, 67) - .5);
    // body
    const f = this.phase, carry = cos(TAU * (f - duty / 2)), rest = a.act === 'rest' ? idle : 0, breath = sin(t * 2.6 + seed % 5), tip = -.70 * bow - .10 * go - .16 * fast - .02 * breath * idle, hipY = h(J.hips, 1) - .008 * go - .006 * fast + .003 * go * cos(2 * TAU * (f - duty / 2)) + .010 * bow - .035 * rest, hipX = h(J.hips, 0) - .012 * bow, hipZ = -.010 * go * carry * (1 - fast * .6), roll = .05 * go * carry, yaw = .06 * go * sin(TAU * f) + .04 * this.gaze * idle;
    this.turn(J.hips, yaw, tip, roll); this.at(J.hips, hipX, hipY, hipZ); this.wide[J.hips] = 1 + .012 * breath;
    for (const i of [0, 1]) this.leg(i, scratching, (chance(seed, k, 68) < .5 ? 0 : 1) === i, go);
    // neck and head: the head's place is held in the world, not on the body
    const stepAt = frac(2 * f + .08), hold = .62, thrust = stepAt < hold ? .5 - stepAt / hold : -.5 + smooth((stepAt - hold) / (1 - hold)), ride = hold * stride / 2 * thrust * go * (1 - fast * .85), dip = clamp(this.nodd, 0, 1), low = max(bow * .35, 0); let hx = h(J.head, 0) + ride - .004 * go - .012 * rest + .02 * fast, hy = h(J.head, 1) - .010 * go - .02 * fast - .055 * rest + .002 * breath * idle; hx = lerp(hx, .112, low * 2.1 > 1 ? 1 : low * 2.1); hy = lerp(hy, .205, min(1, low * 2.1)); if (scratching >= 0) hy = lerp(hy, .16, .3); hx = lerp(hx, .125, dip); hy = lerp(hy, .058, dip);
    const nose = -.25 * bow - .85 * dip, hz = hipZ * .3 + .012 * this.gaze * (1 - dip); this.hang(J.neck1); const o = J.neck1 * 3, dx = hx - P[o], dy = hy - P[o + 1], dz = hz - P[o + 2], n1 = [h(J.neck2, 0) - h(J.neck1, 0), h(J.neck2, 1) - h(J.neck1, 1)], n2 = [h(J.neck3, 0) - h(J.neck2, 0), h(J.neck3, 1) - h(J.neck2, 1)], n3 = [h(J.head, 0) - h(J.neck3, 0), h(J.head, 1) - h(J.neck3, 1)];
    // the bones are few and the real neck is long and folded: it stretches when it must. Worked out on its side, because solve() reaches downwards.
    const A = hypot(n1[0] + n2[0] / 2, n1[1] + n2[1] / 2) + hypot(n2[0] / 2 + n3[0], n2[1] / 2 + n3[1]), D = hypot(dx, dy, dz), long = max(1, D / (A * .985)), back = atan2(dy, dx) + PI / 2, rx = 0, ry = -hypot(dx, dy) / long; const spin = (v: number[]) => [v[0] * cos(-back) - v[1] * sin(-back), v[0] * sin(-back) + v[1] * cos(-back)], [ax, ay] = spin([n1[0] + n2[0] / 2, n1[1] + n2[1] / 2]), [bx, by] = spin([n2[0] / 2 + n3[0], n2[1] / 2 + n3[1]]); solve(ax, ay, 0, bx, by, 0, rx, ry, 0, dy > -.02 ? -1 : 1); const ta = reach.a, tb = reach.b, G = this.gaze, tj = (j: number, up: number, twist: number) => this.turn(j, G * twist + (dz / max(.05, D)) * .5, up, 0);
    tj(J.neck1, ta, .12); tj(J.neck2, (ta + tb) / 2, .35); tj(J.neck3, tb, .7); let x = P[o], y = P[o + 1]; const c = (v: number[], th: number) => [(v[0] * cos(th) - v[1] * sin(th)) * long, (v[0] * sin(th) + v[1] * cos(th)) * long]; let e = c(n1, ta); x += e[0]; y += e[1]; this.at(J.neck2, x, y, P[o + 2] + dz * .33); e = c(n2, (ta + tb) / 2); x += e[0]; y += e[1]; this.at(J.neck3, x, y, P[o + 2] + dz * .66); this.at(J.head, hx, hy, hz); this.turn(J.head, G, nose, cock);
    // tail and wings
    const flick = now(seed, t, 6, .5, .5, 71); this.add(J.tail, .08 * (flick < 0 ? 0 : sin(flick * TAU * 2)) - yaw * .5, .10 * bow - .06 * go + .12 * rest + .04 * drift(seed, t, 5, 72), -roll * .5); this.hang(J.tail); const ruffle = now(seed, t, 13, .4, .9, 73), flap = (ruffle < 0 ? 0 : sin(ruffle * PI) * (.06 + .04 * sin(ruffle * 40)) * idle) + fast * (.14 + .05 * sin(TAU * 2 * f));
    this.add(J.wingL, -flap * .7, .02 * go, flap * .7); this.add(J.wingR, flap * .7, .02 * go, -flap * .7); this.hang(J.wingL); this.hang(J.wingR); this.write(a);
  }
  private leg(i: number, scratching: number, mine: boolean, go: number) {
    const { H, P } = this, [j1, j2, j3, j4] = this.legs[i], f = this.feet[i], toe = this.file.marks[i ? 'toeR' : 'toeL'], h = (j: number, k: number) => H[j * 3 + k], u = f.u < 0 ? 0 : f.up, big = clamp(f.far / .12, .35, 1.2); let lx = f.lx, up = u > 0 ? .014 * big * hump(u, .45) : 0, pitch = u > 0 ? big * (-.62 * hump(u, .32) + .22 * hump(clamp((u - .6) / .4, 0, 1), .6)) : 0;
    if (scratching >= 0 && mine) { const env = step(0, .12, scratching) * (1 - step(.88, 1, scratching)), r = frac(scratching * 3.999), out = r < .4 ? smooth(r / .4) : 1 - smooth((r - .4) / .45); lx += env * lerp(-.045, .035, out); up += env * (r < .4 ? .022 * sin(PI * r / .4) : .001); pitch -= env * (.25 + .5 * (1 - out)) * (r < .85 ? 1 : .6); }
    this.hang(j1); const yaw = clamp(f.lyaw, -.5, .5), cy = cos(yaw), sy = sin(yaw), tx = toe[0] - h(j4, 0), ty = toe[1] - h(j4, 1); let fx = 0, fy = 0, fz = 0;
    for (let k = 0; k < 5; k++) { const c = cos(pitch), n = sin(pitch), ox = tx * c - ty * n; fx = lx - ox * cy; fy = up + .003 - (tx * n + ty * c); fz = f.lz - ox * sy; const lean = clamp(atan2(fx - P[j1 * 3], P[j1 * 3 + 1] - fy) - .17, -.6, .6); this.turn(j1, 0, lean * .42 + (u > 0 ? .5 * big * hump(u, .45) : 0), 0); this.hang(j2); const o = j2 * 3; solve(h(j3, 0) - h(j2, 0), h(j3, 1) - h(j2, 1), h(j3, 2) - h(j2, 2), h(j4, 0) - h(j3, 0), h(j4, 1) - h(j3, 1), h(j4, 2) - h(j3, 2), fx - P[o], fy - P[o + 1], fz - P[o + 2]); if (reach.short < 1e-4 || k === 4) break; pitch -= min(.5, reach.short * 9); }
    const { lean, a, b } = reach; this.limb(j2, lean, a); this.limb(j3, lean, b); this.hang(j3); if (u > 0) { const v = this.carry(j3, h(j4, 0), h(j4, 1), h(j4, 2)); fx = v[0]; fy = v[1]; fz = v[2]; } this.at(j4, fx, fy, fz); this.turn(j4, yaw, pitch, 0); void go;
  }
}
export const bodyOf = (kind: AnyKind, id: string, file: AnimalFile): Body => MAKERS[kind]?.(id, file) ?? (kind === 'hen' ? new Hen(id, file) : new Beast(id, file, kind as Four));
/** Bodies made elsewhere: the other birds put themselves in here (birds.ts). */
export const MAKERS: Partial<Record<AnyKind, (id: string, file: AnimalFile) => Body>> = {};

/** How a kind is drawn: how far away its middle and its light version take over, how many there can be, how many at most in full detail, and how its coat takes the light. `wide` is how far it reaches from its middle, `up` how far above its back. */
interface Look { far: [number, number]; most: number; best?: number; shine: number; rough: number; wide: number; up?: number }
const DRAWN: Record<AnyKind, Look> = { ox: { far: [18, 18], most: 6, shine: .3, rough: 1.1, wide: 1.9 }, mule: { far: [18, 18], most: 4, shine: .35, rough: 1, wide: 1.9 }, hen: { far: [10, 10], most: 24, shine: .35, rough: 1, wide: .45 },
  sheep: { far: [6.5, 26], most: 12, best: 4, shine: .2, rough: 1.1, wide: .85 }, goat: { far: [7, 28], most: 2, shine: .3, rough: 1, wide: .85 }, dog: { far: [8, 30], most: 1, shine: .3, rough: 1, wide: .9 }, watchdog: { far: [8, 30], most: 2, shine: .4, rough: 1, wide: .95 }, goose: { far: [6, 20], most: 5, shine: .3, rough: 1, wide: .7 }, duck: { far: [4.5, 14], most: 9, best: 5, shine: .35, rough: 1, wide: .45 }, peacock: { far: [11, 11], most: 3, shine: .5, rough: 1, wide: 1.7 }, dove: { far: [4, 11], most: 64, best: 6, shine: .35, rough: 1, wide: .5, up: .35 }, thrush: { far: [3.4, 8], most: 140, best: 10, shine: .35, rough: 1, wide: .35, up: .2 } };
/** Birds' shadows are too fine to see from the middle version on, others' from the light one on. */
const SMALL = new Set<AnyKind>(['dove', 'thrush', 'duck']);
interface Drawn { kind: AnyKind; file: AnimalFile; most: number; wide: number; bones: Float32Array; map: THREE.DataTexture; meshes: THREE.Mesh[]; list: Living[]; box: THREE.Box3; /** Which end of the rows each version fills from. */ back: boolean[] }
interface Living { body: Body; seen: number; level: number; at: AnimalAt; away: number; owed: number }

/** How much of the open sky each spot of the land sees, 0..1, multiplied into the daylight on every animal and speck. Replace it before the animals load; it gets the place in the world as a TSL vec3 and gives back a float. */
export const shade = { land: (_at: N): N => float(1) as N };
export class Animals {
  readonly group = new THREE.Group(); readonly files: Record<AnyKind, AnimalFile>;
  /** Where a yoke rests on an ox's neck, metres forward of the middle of its feet and above the ground, for an ox of ordinary size as it walks. For one ox at this moment, ask `neck()`. */
  readonly anchor: { forward: number; height: number };
  private readonly kinds: Record<AnyKind, Drawn>; private readonly living = new Map<string, Living>(); private turn = 0;

  /** `light` is the world's `Hero`: animals get the light of the place they stand in from the same baked meters as everything else that moves. */
  static async load(renderer: THREE.WebGPURenderer, light: AnimalLight, base = home + '/house/animals/'): Promise<Animals> {
    const loader = new GLTFLoader().setKTX2Loader(pictures(renderer)).setMeshoptDecoder(MeshoptDecoder), files = await fetch(base + 'animals.json').then(r => { if (!r.ok) throw new Error('animals.json is missing'); return r.json() as Promise<Record<AnyKind, AnimalFile>>; });
    const made = await Promise.all((Object.keys(DRAWN) as AnyKind[]).filter(kind => files[kind]).map(async kind => [kind, Animals.dress(kind, files[kind], (await loader.loadAsync(base + files[kind].file)).scene, light)] as const)); return new Animals(files, Object.fromEntries(made) as Record<AnyKind, Drawn>);
  }
  private constructor(files: Record<AnyKind, AnimalFile>, kinds: Record<AnyKind, Drawn>) {
    this.files = files; this.kinds = kinds; this.group.name = 'animals'; for (const d of Object.values(kinds)) this.group.add(...d.meshes); this.group.traverse(o => { o.layers.set(1); o.matrixAutoUpdate = false; });
    const b = new Beast('yoke', files.ox, 'ox'), a: AnimalAt = { id: 'yoke', kind: 'ox', x: 0, y: 0, z: 0, yaw: 0, walked: 0, speed: .8, act: 'stand', t: 0, scale: 1 / b.size }, v = new THREE.Vector3(); let x = 0, y = 0; for (let i = 0; i < 240; i++) { a.x = a.walked += .8 / 30; a.t += 1 / 30; b.pose(a, 1 / 30); if (i >= 120) { b.neck(a, v); x += (v.x - a.x) / 120; y += v.y / 120; } } this.anchor = { forward: Math.round(x * 1000) / 1000, height: Math.round(y * 1000) / 1000 };
  }

  private static dress(kind: AnyKind, file: AnimalFile, scene: THREE.Object3D, light: AnimalLight): Drawn {
    const { shine, rough } = DRAWN[kind], most = ease.phone ? min(40, DRAWN[kind].most) : DRAWN[kind].most, n = file.joints.length, wide = n * 3 + 1, bones = new Float32Array(wide * most * 4), map = new THREE.DataTexture(bones, wide, most, THREE.RGBAFormat, THREE.FloatType); map.needsUpdate = true; for (let i = 0; i < most; i++) { for (let j = 0; j < n; j++) for (let r = 0; r < 3; r++) bones[(i * wide + j * 3 + r) * 4 + r] = 1; bones.fill(1, (i * wide + wide - 1) * 4, (i * wide + wide) * 4); }
    const pick = (name: string) => { let m: THREE.SkinnedMesh | null = null; scene.traverse(o => { if (!m && o.name === name) o.traverse(c => { if ((c as THREE.Mesh).isMesh) m = c as THREE.SkinnedMesh; }); }); return m as THREE.SkinnedMesh | null; }, near = pick('near'), mid = pick('mid'), far = pick('far'); if (!near || !far) throw new Error(`${file.file} is not complete`); const was = near.material as THREE.MeshStandardMaterial, coats = file.coats ?? 1;
    const m = new THREE.MeshStandardNodeMaterial(); m.name = 'animal_' + kind; const row = int((attribute as N)('row', 'float')), at = (x: N) => (textureLoad as N)(map, (ivec2 as N)(x, row)), tint = (varying as N)((vec4 as N)(at(int(wide - 1)))), own = coats > 1 ? (vec2 as N)((uv() as N).x, (uv() as N).y.add(tint.a).div(coats)) : uv();
    m.positionNode = (Fn as N)(() => { const j = (attribute as N)('skinIndex', 'uvec4'), w = (attribute as N)('skinWeight', 'vec4'), line = (r: number) => (['x', 'y', 'z', 'w'] as const).map(c => at(int(j[c]).mul(3).add(r)).mul(w[c])).reduce((a: N, b: N) => a.add(b)).toVar() as N, a = line(0), b = line(1), c = line(2), p = (vec4 as N)(positionGeometry, 1), q = (attribute as N)('normal', 'vec3'); (normalLocal as N).assign((vec3 as N)(a.xyz.dot(q), b.xyz.dot(q), c.xyz.dot(q)).normalize()); return (vec3 as N)(a.dot(p), b.dot(p), c.dot(p)); })();
    m.colorNode = (texture(was.map!, own) as N).rgb.mul(tint.rgb); m.metalness = 0; m.roughnessNode = (texture(was.roughnessMap!, uv()) as N).g.mul(rough).clamp(.35, 1); m.normalNode = (normalMap as N)(texture(was.normalMap!, uv()), (vec2 as N)(was.normalScale.x, was.normalScale.y)); for (const t of [was.map!, was.normalMap!]) t.anisotropy = 4; light.movable(m, shine, .3); m.lightMapNode = (m.lightMapNode as N).mul(shade.land(positionWorld)); if (file.spread) m.side = THREE.DoubleSide;
    const rows = new Float32Array(most).map((_, i) => i), make = (s: THREE.SkinnedMesh, order: Float32Array) => {
      // from the packed whole numbers back to metres: the first bone's inverse holds how
      const from = s.geometry, g = new THREE.InstancedBufferGeometry(), I = s.skeleton.boneInverses[0].clone(), [, , x, y, z] = file.joints[0]; I.premultiply(new THREE.Matrix4().makeTranslation(x, y, z)); const p = from.getAttribute('position'), P = new Float32Array(p.count * 3), v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) v.fromBufferAttribute(p as THREE.BufferAttribute, i).applyMatrix4(I).toArray(P, i * 3);
      g.setIndex(from.getIndex()); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); for (const k of ['normal', 'uv', 'skinIndex', 'skinWeight']) g.setAttribute(k, from.getAttribute(k)); g.setAttribute('row', new THREE.InstancedBufferAttribute(order, 1)); g.instanceCount = 1; g.boundingSphere = new THREE.Sphere(); const o = new THREE.Mesh(g, m); o.name = `${kind}_${s.name}`; o.castShadow = o.receiveShadow = true; return o;
    };
    const meshes = [make(near, rows.slice()), make(mid ?? far, rows.slice()), ...(mid ? [make(far, rows.slice())] : [])]; if (SMALL.has(kind)) meshes.forEach((o, i) => { if (i) o.castShadow = false; }); return { kind, file, most, wide, bones, map, meshes, list: [], box: new THREE.Box3(), back: meshes.map(() => false) };
  }

  /** Moves everything to where it is now. `eye` is where the picture is seen from. */
  place(list: readonly AnimalAt[], dt: number, eye: THREE.Vector3) {
    const all = this.kinds, turn = ++this.turn; for (const k in all) all[k as AnyKind].list.length = 0;
    for (const a of list) {
      const d = all[a.kind]; if (a.gone || !d || d.list.length >= d.most) continue; let l = this.living.get(a.id); if (!l) this.living.set(a.id, l = { body: bodyOf(a.kind, a.id, d.file), seen: turn - 1, level: 0, at: a, away: 0, owed: 0 }); const fresh = l.seen !== turn - 1; if (fresh) { l.body.forget(); l.owed = 0; } l.seen = turn; l.at = a;
      l.away = hypot(a.x - eye.x, a.y + d.file.height / 2 - eye.y, a.z - eye.z); l.owed += dt; if (fresh || l.away < 30 || (turn + d.list.length) % 2) { l.body.pose(a, l.owed); l.owed = 0; } const far = ease.phone ? DRAWN[a.kind].far.map(v => v * .5) : DRAWN[a.kind].far, top = d.meshes.length - 1, k = (i: number) => far[i] * (l!.level > i ? .93 : 1); l.level = min(top, l.away > k(1) ? 2 : l.away > k(0) ? 1 : 0); d.list.push(l);
    }
    for (const k in all) {
      const d = all[k as AnyKind], n = d.list.length; for (const m of d.meshes) m.visible = false; if (!n) continue; const { best = 99, wide, up = .25 } = DRAWN[d.kind];
      // at most two versions of a kind at a time: the one the nearest needs, and the next lighter one for all the rest
      let first = 9, full = 0; for (const l of d.list) { if (l.level < first) first = l.level; if (!l.level) full++; } if (full > best) { const by = d.list.filter(l => !l.level).sort((p, q) => p.away - q.away); for (let i = best; i < by.length; i++) by[i].level = min(1, d.meshes.length - 1); } let a = 0, b = 0;
      for (const l of d.list) { const w = l.level <= first ? 0 : 1, row = w ? d.most - 1 - b++ : a++, o = row * d.wide * 4, at = l.at; d.bones.set(l.body.out, o); const tint = l.body.tint, q = o + (d.wide - 1) * 4; for (let i = 0; i < 3; i++) d.bones[q + i] = at.tint === undefined ? tint[i] : tint[i] / tint[1] * at.tint; d.bones[q + 3] = at.coat ?? 0; }
      d.map.needsUpdate = true;
      for (const w of [0, 1]) { const count = w ? b : a; if (!count) continue; const v = min(first + w, d.meshes.length - 1), m = d.meshes[v], g = m.geometry as THREE.InstancedBufferGeometry, box = d.box.makeEmpty(); if (d.back[v] !== !!w) { d.back[v] = !!w; const r = g.getAttribute('row') as THREE.InstancedBufferAttribute; for (let i = 0; i < d.most; i++) r.array[i] = w ? d.most - 1 - i : i; r.needsUpdate = true; } m.visible = true; g.instanceCount = count;
        for (const l of d.list) if ((l.level <= first ? 0 : 1) === w) { const p = l.at, s = (p.scale ?? 1) * l.body.size, r = wide * s; box.min.x = min(box.min.x, p.x - r); box.max.x = max(box.max.x, p.x + r); box.min.z = min(box.min.z, p.z - r); box.max.z = max(box.max.z, p.z + r); box.min.y = min(box.min.y, p.y - .4 * s); box.max.y = max(box.max.y, p.y + (d.file.height + up) * s); } box.getBoundingSphere(g.boundingSphere!); }
    }
    if (turn % 600 === 0) for (const [id, l] of this.living) if (turn - l.seen > 3600) this.living.delete(id);
  }
  /** Where a chain hangs on the watchdog's collar now, in the world: the lowest point inside the iron ring; null if it is not about. */
  ring(id: string, to: THREE.Vector3): THREE.Vector3 | null { const l = this.living.get(id); return l && l.seen === this.turn && l.body instanceof Beast && l.body.collared ? l.body.ring(l.at, to) : null; }
  /** How often this dog has barked since it was first seen: it goes up by one at the moment of each bark. */
  barks(id: string): number { const b = this.living.get(id)?.body; return b instanceof Beast ? b.barks : 0; }
  /** Where the yoke rests on this ox's (or mule's) neck now, in the world; null if it is not about. */
  neck(id: string, to: THREE.Vector3): THREE.Vector3 | null { const l = this.living.get(id); return l && l.seen === this.turn && l.body instanceof Beast ? l.body.neck(l.at, to) : null; }
}
