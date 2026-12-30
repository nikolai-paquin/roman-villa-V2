import * as THREE from 'three/webgpu';

/** What people.json says about one movement clip. */
export interface ClipNote { seconds: number; loop: boolean; layer?: 'full' | 'upper'; holds?: Hold[]; lies?: { prop: string; at: [number, number, number]; quaternion: [number, number, number, number] }[]; /** The movement it grows out of and the one it ends in. */ from?: { clip: string }; to?: { clip: string }; /** Things that follow the hands on a path of their own, as seen from the feet. */ moves?: Path[]; turn?: number | [number, number]; falls?: [number, number]; pours_from?: { at: [number, number, number] }; moments?: { /** Seconds between which something runs out of the jug. */ pour?: [number, number] } }
export interface Path { prop: string; seconds: number[]; at: [number, number, number][]; quaternion: [number, number, number, number][]; /** What it is once it has been emptied. */ then?: string }
export interface Hold { prop: string; bone: string; position: [number, number, number]; quaternion: [number, number, number, number]; /** Seconds of the clip between which it is there: the hay on the fork. */ when?: [number, number] }
interface Table { frames: number; seconds: number; q: Int16Array; t: Float32Array; turns: Uint8Array; moves: Uint8Array }
const RATE = 30, S = 32767;

/** The movement clips of one family of clothes, read straight from tables: a body asks for a clip at a time and gets every joint. */
export class Motion {
  readonly joints: string[]; private readonly clips = new Map<string, THREE.AnimationClip>(); private readonly tables = new Map<string, Table>();
  constructor(joints: string[], clips: THREE.AnimationClip[]) { this.joints = joints; for (const c of clips) this.clips.set(c.name, c); }
  has(name: string) { return this.clips.has(name); }
  seconds(name: string) { return this.clips.get(name)?.duration ?? 1; }
  /** Even pictures at thirty a second, made the first time a clip is wanted. */
  private table(name: string): Table | null {
    const had = this.tables.get(name); if (had) return had; const c = this.clips.get(name); if (!c) return null; const J = this.joints.length, frames = Math.max(2, Math.round(c.duration * RATE) + 1), q = new Int16Array(frames * J * 4), t = new Float32Array(frames * J * 3), turns = new Uint8Array(J), moves = new Uint8Array(J);
    for (const k of c.tracks) { const cut = k.name.lastIndexOf('.'), j = this.joints.indexOf(k.name.slice(0, cut)), what = k.name.slice(cut + 1); if (j < 0 || what !== 'quaternion' && what !== 'position') continue; const at = (k as unknown as { createInterpolant(r?: unknown): THREE.Interpolant }).createInterpolant(); (what === 'position' ? moves : turns)[j] = 1; for (let f = 0; f < frames; f++) { const v = at.evaluate(Math.min(c.duration, f / RATE)) as ArrayLike<number>; if (what === 'position') for (let i = 0; i < 3; i++) t[(f * J + j) * 3 + i] = v[i]; else for (let i = 0; i < 4; i++) q[(f * J + j) * 4 + i] = v[i] * S; } }
    const made = { frames, seconds: c.duration, q, t, turns, moves }; this.tables.set(name, made); return made;
  }
  /** Writes the clip at `time` into a pose, or mixes it in by `k`. Joints the clip leaves alone keep what the pose had. */
  read(name: string, time: number, loop: boolean, into: Pose, k = 1) {
    const c = this.table(name); if (!c) return false; const J = this.joints.length, s = c.seconds, at = (loop ? (time % s + s) % s : Math.min(s, Math.max(0, time))) * RATE, a = Math.min(c.frames - 1, Math.floor(at)), b = Math.min(c.frames - 1, a + 1), f = at - a;
    for (let j = 0; j < J; j++) {
      if (c.turns[j]) { const p = (a * J + j) * 4, r = (b * J + j) * 4, o = j * 4, Q = c.q; const sg = Q[p] * Q[r] + Q[p + 1] * Q[r + 1] + Q[p + 2] * Q[r + 2] + Q[p + 3] * Q[r + 3] < 0 ? -1 : 1; let x = Q[p] + (Q[r] * sg - Q[p]) * f, y = Q[p + 1] + (Q[r + 1] * sg - Q[p + 1]) * f, z = Q[p + 2] + (Q[r + 2] * sg - Q[p + 2]) * f, w = Q[p + 3] + (Q[r + 3] * sg - Q[p + 3]) * f; let l = 1 / Math.hypot(x, y, z, w); x *= l; y *= l; z *= l; w *= l;
        if (k < 1) { const q = into.q, d = q[o] * x + q[o + 1] * y + q[o + 2] * z + q[o + 3] * w < 0 ? -k : k, n = 1 - k; x = q[o] * n + x * d; y = q[o + 1] * n + y * d; z = q[o + 2] * n + z * d; w = q[o + 3] * n + w * d; l = 1 / Math.hypot(x, y, z, w); x *= l; y *= l; z *= l; w *= l; } into.q[o] = x; into.q[o + 1] = y; into.q[o + 2] = z; into.q[o + 3] = w; }
      if (c.moves[j]) for (let i = 0; i < 3; i++) { const p = c.t[(a * J + j) * 3 + i], v = p + (c.t[(b * J + j) * 3 + i] - p) * f, o = j * 3 + i; into.t[o] += (v - into.t[o]) * k; }
    }
    return true;
  }
}
/** Every joint's turn and place. */
export class Pose {
  readonly q: Float32Array; readonly t: Float32Array;
  constructor(joints: number) { this.q = new Float32Array(joints * 4); this.t = new Float32Array(joints * 3); }
  copy(p: Pose) { this.q.set(p.q); this.t.set(p.t); }
}
