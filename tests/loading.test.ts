import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Loading, inWords, type Part } from '../src/loading.ts';

/** A visit that goes at an even pace: rooms and plants side by side, done after `long` seconds. Gives back what the bar said each tenth of a second. */
function visit(long: number, box: Pick<Storage, 'getItem' | 'setItem'> | null = null, hiddenFrom = 1e9) {
  const l = new Loading('full', box), said: { t: number; shown: number; left: string; name: string; count: string; percent: string }[] = [];
  for (let t = .1; t < long + 1; t += .1) { const k = Math.min(1, t / long), parts: Part[] = [{ name: 'Rooms', done: Math.floor(53 * k), total: 53, share: k, weight: 60 }, { name: 'Trees and plants', done: Math.floor(3521 * Math.min(1, k * 4)), total: 3521, share: Math.min(1, k * 4), weight: 10 }]; l.update(t, parts, k >= 1, t < hiddenFrom); said.push({ t, shown: l.shown, ...l.text }); if (k >= 1) break; }
  return said;
}
const store = () => { const m = new Map<string, string>(); return { getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => void m.set(k, v) }; };
const seconds = (s: string) => /few/.test(s) ? 5 : /a minute/.test(s) ? 60 : +(/(\d+) minutes/.exec(s)?.[1] ?? 0) * 60 || +(/(\d+) seconds/.exec(s)?.[1] ?? NaN);

test('the bar only ever moves forward, stays short of the end until everything is in, and then is full', () => {
  for (const long of [9, 32, 140]) { const said = visit(long); for (let i = 1; i < said.length; i++) assert.ok(said[i].shown >= said[i - 1].shown); assert.ok(said.at(-2)!.shown < 1); assert.equal(said.at(-1)!.percent, '100%'); }
});
test('the time left is close to the truth from a third of the way on, for fast and slow visits', () => {
  for (const long of [9, 32, 75, 140]) for (const q of visit(long)) { if (q.t < long * .34 || q.t > long * .93) continue; const real = long - q.t, told = seconds(q.left); assert.ok(Math.abs(told - real) < Math.max(10, real * .5), `${long} s, at ${q.t.toFixed(0)}: said "${q.left}", really ${real.toFixed(0)}`); }
});
test('the second visit knows how long the first one took', () => {
  const box = store(); visit(20, box); visit(20, box); const again = visit(20, box), half = again.find(q => q.shown >= .5)!; assert.ok(Math.abs(half.t - 10) < 1.6, `half way after ${half.t.toFixed(1)} of 20 s`); assert.ok(Math.abs(seconds(again[12].left) - 19) < 5, again[12].left);
});
test('a visit that lay in the background is not taken as a measure', () => { const box = store(); visit(20, box, 5); assert.equal(box.getItem('villa-loading-full'), null); });
test('nonsense kept in the browser does no harm', () => { for (const v of ['', '{', '{"t":[1,2]}', '{"t":"x"}', 'null', JSON.stringify({ t: Array.from({ length: 21 }, (_, i) => -i) })]) { const said = visit(12, { getItem: () => v, setItem: () => {} }); assert.equal(said.at(-1)!.percent, '100%'); assert.ok(said.every(q => !/NaN|Infinity|-/.test(q.left + q.percent))); } });
test('every kind is named with its number, and a standstill is explained', () => {
  const said = visit(30); assert.ok(said.some(q => q.name === 'Trees and plants' && /^[\d,]+ \/ 3,521$/.test(q.count))); assert.ok(said.some(q => q.name === 'Rooms' && / \/ 53$/.test(q.count)));
  const l = new Loading('full'), stuck: Part[] = [{ name: 'Rooms', done: 4, total: 53, share: .1, weight: 1 }]; for (let t = .1; t < 14; t += .1) l.update(t, stuck, false); assert.match(l.text.left, /Still working/);
});
test('time in plain words', () => { assert.deepEqual([3, 7, 9, 12.4, 23, 51, 55, 95, 130, 300].map(inWords), ['A few seconds left', 'A few seconds left', 'About 10 seconds left', 'About 10 seconds left', 'About 25 seconds left', 'About 50 seconds left', 'About a minute left', 'About a minute left', 'About 2 minutes left', 'About 5 minutes left']); });
