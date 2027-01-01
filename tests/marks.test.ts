/* After an update nobody may see old pieces: every file is asked for under a mark that changes when the file does. */
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
import { marked } from '../src/marks.ts'; import { marksOf } from '../tools/marks.ts';
const asks = (root: string) => { const seen: string[] = []; const get = marked((async (w: unknown) => { seen.push(w instanceof Request ? `${w.headers.get('accept') ?? ''} ${w.url}`.trim() : String(w)); return new Response('x'); }) as typeof fetch, { '/house/yard': { 'room.bin': 'aB3_x9' } }, root); return { seen, get }; };

test('a file that is known goes out with its mark, however it is asked for', async () => {
  const { seen, get } = asks('http://villa.test'); await get('http://villa.test/house/yard/room.bin'); await get(new Request('http://villa.test/house/yard/room.bin', { headers: { accept: 'a/b' } }));
  assert.deepEqual(seen, ['http://villa.test/house/yard/room.bin?v=aB3_x9', 'a/b http://villa.test/house/yard/room.bin?v=aB3_x9']);
});
test('it also works in a folder of a larger site, and leaves everything else alone', async () => {
  const { seen, get } = asks('http://villa.test/demo'); const same = ['http://villa.test/house/yard/room.bin', 'http://villa.test/demo/house/yard/other.bin', 'http://villa.test/demo/house/yard/room.bin?x', 'http://elsewhere.test/demo/house/yard/room.bin'];
  await get('http://villa.test/demo/house/yard/room.bin'); for (const u of same) await get(u); assert.deepEqual(seen, ['http://villa.test/demo/house/yard/room.bin?v=aB3_x9', ...same]);
});
test('a mark changes with the file and with nothing else', () => {
  const d = mkdtempSync(join(tmpdir(), 'marks-')); mkdirSync(join(d, 'house/yard'), { recursive: true }); const put = (f: string, t: string) => writeFileSync(join(d, 'house', f), t);
  put('yard/room.bin', 'wall'); put('list.json', '[]'); const a = marksOf(d); put('yard/room.bin', 'door'); const b = marksOf(d); put('yard/room.bin', 'wall'); const c = marksOf(d); rmSync(d, { recursive: true });
  assert.notEqual(a['/house/yard']['room.bin'], b['/house/yard']['room.bin']); assert.equal(a['/house']['list.json'], b['/house']['list.json']); assert.deepEqual(a, c);
});
