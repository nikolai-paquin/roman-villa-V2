import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import test from 'node:test';
import { MOUTHS, mouthAt, openTrack, type Track } from '../src/engine/speech.ts';
const notes = JSON.parse(readFileSync(new URL('../public/house/voices/voices.json', import.meta.url), 'utf8')) as Record<string, { s: number; l: string }>, tracks = new Map(Object.entries(notes).map(([id, n]) => [id, openTrack(id, n.l ?? '')])), W = new Float32Array(MOUTHS.length);
/** Millimetres between the lips for each shape, as measured on the first head. */ const GAP = [13.1, 5, 4, 7.9, 10.6, 4.7, 0, 4.8], gap = (t: Track, s: number) => { mouthAt(t, s, W); return W.reduce((n, v, i) => n + v * GAP[i], 0); };
test('every line has the movements of its lips, and they last as long as the recording', () => { assert.ok(tracks.size > 500); for (const [id, t] of tracks) { assert.ok(t.sounds.length > 2, id); assert.ok(Math.abs(t.long - notes[id].s) < .12, `${id}: ${t.long.toFixed(2)} s against ${notes[id].s} s`); } });
test('the lips are shut wherever m, b or p is heard, and are never late', () => {
  let n = 0, worst = 0, held = 0; const late: string[] = []; for (const [id, t] of tracks) for (const s of t.sounds) { if (s.kind !== 'M') continue; n++; let shut = 9; for (let q = s.from - .06; q < s.to + .06; q += .0025) if (gap(t, q) < .6) { shut = q - s.from; break; } if (shut > .05) late.push(`${id} at ${s.from.toFixed(2)} s`); else worst = Math.max(worst, shut); let on = 0, all = 0; for (let q = s.from; q < s.to; q += .0025) { all++; if (gap(t, q) < .6) on++; } held += on / all; }
  assert.ok(n > 1000, `${n} sounds with shut lips`); assert.ok(late.length < n * .01, `late by more than 50 ms: ${late.length} of ${n}: ${late.slice(0, 5)}`); assert.ok(held / n > .7, `shut for ${(held / n * 100).toFixed(0)}% of the sound`); console.log(`  ${n} times the lips meet; shut for ${(held / n * 100).toFixed(0)}% of the sound`);
});
test('each vowel has its shape soon after its sound begins, and the mouth rests in silence', () => {
  let n = 0, late = 0; for (const [, t] of tracks) for (const s of t.sounds) { const v = 'aiueo'.indexOf(s.kind); if (v >= 0 && s.to - s.from > .07) { n++; let most = 0; for (let q = s.from - .06; q <= s.from + .05; q += .005) { mouthAt(t, q, W); most = Math.max(most, W[v]); } if (most < .4) late++; } } assert.ok(late / n < .05, `${late} of ${n} vowels come late`);
  for (const [id, t] of tracks) { assert.ok(gap(t, -1) < .1, id); assert.ok(gap(t, t.long + 1) < .1, id); }
});
