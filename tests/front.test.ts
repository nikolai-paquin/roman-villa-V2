import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { places } from '../worlds/roman-villa/places.ts';
import { GROUND } from '../src/render/map.ts';
import { world } from './setup.ts';

const ROOT = join(import.meta.dirname, '..');
/** Every file that comes along with this one. What is only a type, or sent for later with import(), does not. */
function along(file: string, seen = new Set<string>()) {
  if (seen.has(file)) return seen; seen.add(file);
  for (const [, types, from] of readFileSync(join(ROOT, file), 'utf8').matchAll(/^(?:import|export)\s+(type\s)?(?:[^'";]*?\sfrom\s+)?'([^']+)'/gm)) { if (types) continue; if (from.startsWith('.')) along(join(dirname(file), from), seen); else seen.add(from); }
  return seen;
}

test('the menu comes without the estate: nothing that draws it, moves it or builds it', () => {
  const all = [...along('src/front.ts')], heavy = all.filter(f => !f.startsWith('src/') && !/^worlds\/roman-villa\/(places|notes)\.ts$/.test(f) || /^src\/(main|engine\/sim|render\/view)\.ts$/.test(f));
  assert.deepEqual(heavy, []); const kB = all.reduce((n, f) => n + readFileSync(join(ROOT, f)).length, 0) / 1000; assert.ok(kB < 90, `the menu's program is made from ${kB.toFixed(0)} kB`);
  assert.ok([...along('src/main.ts')].includes('three/webgpu'), 'this test can see what comes along');
});
test('the page asks for the menu, its letters and the map first, and for nothing of the estate', () => {
  const page = readFileSync(join(ROOT, 'index.html'), 'utf8'), scripts = [...page.matchAll(/<script[^>]*src="([^"]+)"/g)].map(m => m[1]); assert.deepEqual(scripts, ['/src/front.ts']);
  const letters = [...readFileSync(join(ROOT, 'src/style.css'), 'utf8').matchAll(/url\((\/fonts\/[^)]+)\)/g)].map(m => m[1]); assert.ok(letters.length >= 4); for (const f of letters) assert.ok(page.includes(`<link rel="preload" href="${f}"`), f);
  const map = /<div id="map"><img[^>]*>/.exec(page)![0]; assert.ok(!map.includes('lazy')); for (const [, f] of map.matchAll(/(\/title\/[\w-]+\.webp)/g)) assert.ok(existsSync(join(ROOT, 'public', f)), f);
});
test('the map shows the places of the estate itself, all of them on the picture', () => {
  assert.equal(world.places, places); assert.equal(world.spawn, places[0]); for (const p of places) assert.ok(p.at[0] > 0 && p.at[0] < GROUND[0] && p.at[2] > 0 && p.at[2] < GROUND[1], p.name);
});
