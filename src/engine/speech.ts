/** How a mouth forms a line. tools/voices/lips.py has laid the sounds of every line along its recording; here they become shapes of the mouth for any moment. */
export const MOUTHS = ['a', 'i', 'u', 'e', 'o', 's', 'press', 'tongue'] as const;
/** The kinds of sound: five vowels, the n of `sing`, lips together (m b p), lips narrow (f v w), teeth together (s z sh ch j), tongue behind the teeth (t d n r l th), sounds made further back (k g h y), a held stop, silence. */
export const KINDS = ['a', 'i', 'u', 'e', 'o', 'N', 'M', 'F', 'S', 'T', 'K', 'Q', '_'] as const; export type Kind = typeof KINDS[number];
export interface Sound { kind: Kind; from: number; to: number; /** How loud, from 0 to 1. */ loud: number }
interface Key { from: number; to: number; w: Float32Array }
export interface Track { id: string; long: number; sounds: Sound[]; keys: Key[]; /** How much weight lies on this moment, from 0 to 1. */ stress: (t: number) => number }
const V: Record<string, Partial<Record<typeof MOUTHS[number], number>>> = { a: { a: 1 }, i: { i: 1 }, u: { u: 1 }, e: { e: 1 }, o: { o: 1 } }, soft = (t: number) => { const q = Math.max(0, Math.min(1, t)); return q * q * (3 - 2 * q); };
/** The eyes hear before the ears believe: a mouth is ahead of its sound. Seconds by which each shape stands before the sound begins. */ const AHEAD = { vowel: .035, lips: .018, other: .025 };
const pose = (...parts: [Partial<Record<typeof MOUTHS[number], number>>, number][]) => { const w = new Float32Array(8); for (const [p, k] of parts) for (const [n, v] of Object.entries(p)) w[MOUTHS.indexOf(n as typeof MOUTHS[number])] += v * k; return w; };
export function track(id: string, sounds: Sound[]): Track {
  const keys: Key[] = [], n = sounds.length, near = (i: number, by: number) => { for (let k = i + by; k >= 0 && k < n; k += by) { if (sounds[k].kind === '_') return null; if (V[sounds[k].kind]) return sounds[k]; } return null; }, size = (s: Sound | null) => s ? .55 + .55 * s.loud : .5;
  sounds.forEach((s, i) => {
    const next = near(i, 1), prev = near(i, -1), v = V[next?.kind ?? prev?.kind ?? 'u'], around = (k: number): [Partial<Record<typeof MOUTHS[number], number>>, number][] => next || prev ? [[v, k * size(next ?? prev)]] : []; const lips = s.kind === 'M'; let w: Float32Array | null = null, ahead = AHEAD.other, end = .02;
    if (V[s.kind]) { /* a short vowel between two others is not said with the whole mouth */ const full = Math.min(1, .72 + (s.to - s.from) * 3); w = pose([V[s.kind], size(s) * full]); ahead = AHEAD.vowel; end = .045; }
    else if (s.kind === 'M') { w = pose([{ press: 1 }, 1]); ahead = AHEAD.lips; end = .012; } else if (s.kind === 'F') w = pose([{ u: 1 }, .55], ...around(.22)); else if (s.kind === 'S') w = pose([{ s: 1 }, .72], ...around(.24)); else if (s.kind === 'T') w = pose([{ tongue: 1 }, .55], ...around(.42)); else if (s.kind === 'N') { const m = sounds[i + 1]?.kind === 'M'; w = m ? pose([{ press: 1 }, .9]) : pose([{ tongue: 1 }, .3], ...around(.16)); ahead = m ? .02 : .025; }
    else if (s.kind === 'Q') w = sounds[i + 1]?.kind === 'M' ? pose([{ press: 1 }, 1]) : sounds[i + 1]?.kind === 'S' ? pose([{ s: 1 }, .7], ...around(.15)) : pose(...around(.4)); else if (s.kind === '_') { w = new Float32Array(8); if (s.to - s.from > .12 && i < n - 1) w[1] = .10; ahead = -.05; end = .07; }
    if (!w) return; /* k, g, h and y take the shape of what follows */ let from = s.from - ahead, to = s.to - end; if (s.kind === '_') { from = s.from + Math.min(.16, (s.to - s.from) * .45); to = Math.max(from, s.to - .10); } if (to < from + .008) { const c = (from + to) / 2; from = c - .004; to = c + .004; } const last = keys.at(-1); if (last && from < last.to + .03) { /* two shapes want the same moment: shut lips have the right of way, otherwise they meet half way */ if (lips) last.to = Math.max(last.from, from - .032); else if (last.w[6] > .8) from = last.to + .03; else { const c = (from + last.to) / 2; last.to = Math.max(last.from, c - .014); from = Math.max(last.to + .024, c + .012); } to = Math.max(to, from); } keys.push({ from, to, w });
  });
  // the weight of a line lies where it is loudest and on the first beat after a rest
  const beats = sounds.map((s, i) => ({ s, i })).filter(({ s, i }) => V[s.kind] && s.loud > .62 && (near(i, -1)?.loud ?? 0) <= s.loud && (near(i, 1)?.loud ?? 0) < s.loud).map(({ s }) => ({ t: (s.from + s.to) / 2, k: (s.loud - .5) * 2 })), kept: typeof beats = []; for (const b of beats) if (!kept.length || b.t - kept.at(-1)!.t > .55) kept.push(b); else if (b.k > kept.at(-1)!.k) kept[kept.length - 1] = b;
  return { id, long: sounds.at(-1)?.to ?? 0, sounds, keys, stress: t => { let v = 0; for (const b of kept) v = Math.max(v, b.k * Math.exp(-(((t - b.t + .06) / (t < b.t ? .11 : .24)) ** 2))); return v; } };
}
/** The shape of the mouth at one moment, `t` seconds into the recording. */
export function mouthAt(T: Track, t: number, out: Float32Array) {
  const K = T.keys; out.fill(0); if (!K.length) return; let i = 0; while (i < K.length && K[i].to < t) i++; const b = K[i], a = K[i - 1]; if (b && t >= b.from) { out.set(b.w); return; } const from = a ? a.to : (b?.from ?? 0) - .16, to = b ? b.from : (a?.to ?? 0) + .22, k = soft((t - from) / Math.max(.001, to - from)); for (let q = 0; q < 8; q++) out[q] = (a ? a.w[q] : 0) * (1 - k) + (b ? b.w[q] : 0) * k;
  // lips that open after m, b and p do so quickly, and lips on their way to them stay apart till late
  if (out[6] > 0 && out[6] < 1) { const v = out[6] ** 1.6; for (let q = 0; q < 8; q++) if (q !== 6) out[q] *= 1; out[6] = v; }
}
const LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
/** A line as voices.json has it: two letters for each sound, what it is and how loud (in four steps), then how long it lasts in fiftieths of a second. */
export function openTrack(id: string, text: string): Track {
  const s: Sound[] = []; let t = 0; for (let i = 0; i + 1 < text.length; i += 2) { const q = LETTERS.indexOf(text[i]), long = LETTERS.indexOf(text[i + 1]), kind = KINDS[q >> 2], loud = kind === '_' ? 0 : ((q & 3) + .7) / 4, last = s.at(-1); if (last?.kind === kind && last.to - last.from > 1.2) last.to = (t + long) / 50; else s.push({ kind, from: t / 50, to: (t + long) / 50, loud }); t += long; } return track(id, s);
}
