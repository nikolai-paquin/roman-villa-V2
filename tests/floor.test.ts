import test from 'node:test'; import assert from 'node:assert/strict';
import { makeSim } from './setup.ts'; import { DT, idle } from '../src/engine/sim.ts';

const sim = await makeSim(), R = (sim as unknown as { R: typeof import('@dimforge/rapier3d-compat') }).R;
/** Asked a little beside the seams between blocks, where a ray may slip through a gap of no width. How high the ground is at a place, or null where a visitor would fall or stop at a hole. */
const ground = (x: number, z: number) => { const h = sim.physics.castRay(new R.Ray({ x, y: 1.2, z }, { x: 0, y: -1, z: 0 }), 12, true); return h ? 1.2 - h.timeOfImpact : null; };

test('there is ground under every place of the estate', () => {
  const bare: string[] = []; for (let x = .137; x < 190; x += .25) for (let z = .137; z < 112; z += .25) if (ground(x, z) === null) bare.push(`${x},${z}`);
  assert.deepEqual(bare, []);
});
test('every doorway, arch and pair of steps can be crossed without a hole', () => {
  const bad: string[] = [];
  for (const b of sim.built) for (const { rect: [x, z, w, d], sill } of b.complex.openings) { if (sill && sill > .05) continue; const thin = w < d, cx = x + w / 2, cz = z + d / 2; for (let t = -.687; t <= .7; t += .05) { const px = cx + (thin ? t * (w + .3) : 0), pz = cz + (thin ? 0 : t * (d + .3)), y = ground(px, pz); if (y === null) { bad.push(`${px.toFixed(2)},${pz.toFixed(2)}`); break; } } }
  assert.deepEqual(bad, []);
});
test('a visitor walks up and down the terrace steps', () => {
  for (const z of [55, 56, 57]) for (const [from, to, yaw] of [[138.4, 148, 0], [149.6, 139.6, Math.PI]] as const) { sim.teleport([from, 0, z], yaw); for (let i = 0; i < 6 / DT; i++) sim.step({ ...idle(), yaw, forward: 1 }); assert.ok(yaw ? sim.pos[0] < to : sim.pos[0] > to, `from ${from} at z ${z}: stopped at ${sim.pos[0].toFixed(2)}`); }
});
