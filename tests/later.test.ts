import test from 'node:test';
import assert from 'node:assert/strict';
import { Later } from '../src/render/later.ts';

/** A stand-in for three.js: remembers whether a program was made at once or in the background. */
function stand(walking: () => boolean) {
  const made: string[] = [], done: (() => void)[] = [], scene = {}, eye = {};
  const _pipelines = { getForRender(o: { name: string }, promises: Promise<unknown>[] | null = null) { made.push(`${o.name} ${promises ? 'behind' : 'at once'}`); promises?.push(new Promise<void>(r => done.push(r))); return o.name; } };
  const later = new Later({ _pipelines } as never, scene as never, eye as never, walking);
  return { made, done, later, draw: (name: string, { shadow = false, from = eye, of = scene, promises = null as Promise<unknown>[] | null } = {}) => _pipelines.getForRender({ name, material: { isShadowPassMaterial: shadow }, scene: of, camera: from } as never, promises) };
}

test('on a walk nothing new holds up the picture', () => {
  const s = stand(() => true); assert.equal(s.draw('chain'), 'chain'); s.draw('shadow', { shadow: true, from: {} });
  assert.deepEqual(s.made, ['chain behind', 'shadow behind']);
});
test('behind the menu everything is drawn at once, so a walk begins complete', () => {
  const s = stand(() => false); s.draw('chain'); s.draw('shadow', { shadow: true, from: {} }); assert.deepEqual(s.made, ['chain at once', 'shadow at once']);
});
test('what is drawn only once must be whole: reflections, the sky, the sheet that empties a shadow', () => {
  const s = stand(() => true); s.draw('reflection', { from: {} }); s.draw('sky', { from: {}, of: {} }); s.draw('sheet', { shadow: true, from: {}, of: {} });
  assert.deepEqual(s.made, ['reflection at once', 'sky at once', 'sheet at once']);
});
test('whoever asks ahead gets the promises as before', () => {
  const s = stand(() => true), mine: Promise<unknown>[] = []; s.draw('room', { promises: mine }); assert.equal(mine.length, 1);
});
test('a new piece is shown once its programs are ready', async () => {
  const s = stand(() => true); s.draw('a'); s.draw('b'); let ready = false; const all = s.later.all().then(() => (ready = true));
  await new Promise(r => setTimeout(r, 5)); assert.equal(ready, false); for (const f of s.done) f(); await all; assert.equal(ready, true); await s.later.all();
});
