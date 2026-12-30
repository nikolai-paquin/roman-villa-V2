import assert from 'node:assert/strict';
import { test } from 'node:test';
import { WAITS, steady } from '../src/steady.ts';

/** A line that gives these answers one after the other, the last one for ever: a status, 'cut' (no answer) or 'half' (stops within the file). */
function line(...answers: (number | 'cut' | 'half')[]) {
  const seen: (RequestInit | undefined)[] = [], waited: number[] = [];
  const plain = (async (_: unknown, how?: RequestInit) => {
    const a = answers[Math.min(seen.length, answers.length - 1)]; seen.push(how); if (a === 'cut') throw new TypeError('Failed to fetch');
    if (a === 'half') return new Response(new ReadableStream({ start(c) { c.enqueue(new Uint8Array([1, 2])); }, pull(c) { c.error(new TypeError('network error')); } }));
    return new Response(a === 200 ? 'grapes' : 'no', { status: a, headers: { 'content-type': 'application/json' } });
  }) as typeof fetch;
  return { seen, waited, get: steady(plain, u => !u.startsWith('https://elsewhere/'), async ms => void waited.push(ms)) };
}
test('a file that arrives is asked for once and comes through whole', async () => {
  const l = line(200), r = await l.get('/land/a.bin'); assert.equal(await r.text(), 'grapes'); assert.equal(r.headers.get('content-type'), 'application/json'); assert.equal(l.seen.length, 1); assert.deepEqual(l.waited, []);
});
test('no answer, a busy host, a file not there yet and a line that drops half way are all tried again', async () => {
  const l = line('cut', 503, 404, 'half', 200), r = await l.get(new Request('http://villa.test/land/a.bin')); assert.equal(await r.text(), 'grapes'); assert.deepEqual(l.waited, WAITS); assert.equal(l.seen[0]?.cache, undefined); assert.equal(l.seen[1]?.cache, 'no-cache');
});
test('it gives up in the end, and says what was wrong', async () => {
  const cut = line('cut'); await assert.rejects(cut.get('/a'), /Failed to fetch/); assert.equal(cut.seen.length, WAITS.length + 1);
  const gone = line(404), r = await gone.get('/a'); assert.equal(r.status, 404); assert.equal(gone.seen.length, WAITS.length + 1);
});
test('it leaves alone what it should: a refusal, a message sent, another address, a request called off', async () => {
  const no = line(403); assert.equal((await no.get('/a')).status, 403); assert.equal(no.seen.length, 1);
  const sent = line('cut'); await assert.rejects(sent.get('/a', { method: 'POST' })); assert.equal(sent.seen.length, 1);
  const other = line('cut'); await assert.rejects(other.get('https://elsewhere/a')); assert.equal(other.seen.length, 1);
  const off = new AbortController(), l = line('cut'); off.abort(); await assert.rejects(l.get('/a', { signal: off.signal })); assert.equal(l.seen.length, 1);
});
