/* A whole day in the house, in ten parts at once: nobody stuck, nobody in someone else's seat, everybody busy. */
import { test } from 'node:test'; import assert from 'node:assert/strict'; import { execFile } from 'node:child_process'; import { promisify } from 'node:util'; import { fileURLToPath } from 'node:url';
import { world } from '../worlds/roman-villa/estate.ts';
const run = promisify(execFile), tool = fileURLToPath(new URL('../tools/day.ts', import.meta.url));
test('a whole day passes with nobody stuck and no seat double-booked', async () => {
  const parts = await Promise.all([4, 6, 8, 10, 12, 14, 16, 18, 20, 22].map(async h => { const { stdout } = await run(process.execPath, [tool, String(h), '2']); return { h, out: stdout, r: JSON.parse(stdout.split('RESULT ')[1]) as { clash: number; stood: number; slow: number; jump: number; stuck: number; skipped: number; arrived: Record<string, number> } }; }));
  if (process.env.WHY) for (const p of parts) console.log(p.h, JSON.stringify(p.r)); const total: Record<string, number> = {};
  for (const { h, r, out } of parts) { assert.equal(r.clash, 0, `two people shared a place between ${h} and ${h + 2}\n${out}`); assert.equal(r.stuck, 0, `someone was stuck between ${h} and ${h + 2}\n${out}`); assert.equal(r.stood, 0, `someone stood in the way between ${h} and ${h + 2}\n${out}`); assert.ok(r.slow <= 1, `too many slow walks between ${h} and ${h + 2}\n${out}`); assert.ok(r.jump < .06, `someone jumped ${r.jump} m between ${h} and ${h + 2}`); for (const [k, n] of Object.entries(r.arrived)) total[k] = (total[k] ?? 0) + n; }
  const guests = new Set(world.people.filter(p => p.guest).map(p => p.id)); /* who come for the evening only */ for (const [k, n] of Object.entries(total)) assert.ok(n >= (guests.has(k) ? 4 : 12), `${k} only reached ${n} places all day`);
});
