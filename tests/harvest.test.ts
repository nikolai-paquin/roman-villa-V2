/* The vintage: grapes go from cart to press to jar, nothing is lost on the way, and a visitor can lend a hand. */
import { test } from 'node:test'; import assert from 'node:assert/strict';
import { DT, idle, type Saved, type Sim } from '../src/engine/sim.ts'; import { makeSim } from './setup.ts';
const weight = (s: Sim) => s.harvest.total([...s.people.map(p => p.hands), s.burden]), task = (s: Sim, id: string) => s.world.tasks.find(t => t.id === id)!, run = (s: Sim, seconds: number, each?: () => void) => { for (let i = 0; i < seconds / DT; i++) { s.step(idle()); each?.(); } };
const juice = (s: Sim) => s.harvest.get('jar-1') + s.harvest.get('jar-2');
test('the press room turns grapes into juice and juice goes into the jars, to the gram', async () => {
  const s = await makeSim(); s.setHours(8.6); const all = weight(s), jars = juice(s), h = s.harvest; let worst = 0, trodden = false, pressed = false, poured = 0, tipped = 0;
  run(s, 420, () => { worst = Math.max(worst, Math.abs(weight(s) - all)); trodden ||= (h.flow.get('pulp') ?? 0) > .02; pressed ||= (h.flow.get('cake-1') ?? 0) + (h.flow.get('cake-2') ?? 0) > .05; if ((h.flow.get('tank') ?? 0) > 5) tipped++; poured = juice(s) - jars; });
  assert.ok(worst < 1e-6, `${worst} kg went missing`); assert.ok(tipped > 5, 'nobody tipped grapes into the tank'); assert.ok(trodden, 'nobody trod the grapes'); assert.ok(pressed, 'nobody worked a press'); assert.ok(poured > 25, `only ${poured} kg of juice reached the jars`);
});
test('the ox cart goes to the vines and stands where people can load it', async () => {
  const s = await makeSim(); s.setHours(5.9); const c = s.cart!; assert.equal(c.at, 'press'); let left = false, far = 0, last = [...c.yoke], jump = 0;
  const there = () => (c.at as string) === 'vines'; for (let i = 0; i < 420 / DT && !(left && there()); i++) { s.step(idle()); left ||= c.moving; jump = Math.max(jump, Math.hypot(c.yoke[0] - last[0], c.yoke[1] - last[1])); last = [...c.yoke]; far = Math.max(far, c.walked); }
  assert.ok(left, 'the cart never set off'); assert.ok(there(), 'it never reached the vines'); assert.ok(far > 150, `it only went ${far} m`); assert.ok(jump < .03, `it jumped ${jump} m`); const before = s.harvest.get('cart'); run(s, 60); assert.ok(s.harvest.get('cart') > before, 'nobody loaded it');
});
test('the cart waits for a visitor who stands in its way', async () => {
  const s = await makeSim(); s.setHours(6.2); const c = s.cart!; for (let i = 0; i < 300 / DT && c.walked < 30; i++) s.step(idle()); assert.ok(c.walked >= 30, 'the cart never got going'); const [x, z] = c.point(c.s + 4.2); s.teleport([x, 0, z], 0); run(s, 12); const at = c.s; run(s, 5); assert.ok(c.s - at < .02, 'it walked on'); assert.ok(Math.hypot(c.yoke[0] - s.pos[0], c.yoke[1] - s.pos[2]) > 1, 'it ran into the visitor'); s.teleport([72.55, 0, 60], 0); run(s, 12); assert.ok(c.s - at > 2, 'it never went on');
});
test('a visitor can carry a basket from the cart to the tank, and pull a press', async () => {
  const s = await makeSim(); s.setHours(9); for (let i = 0; i < 300 / DT && !(s.cart!.at === 'press' && s.helps(task(s, 'help-basket'))); i++) s.step(idle());
  const all = weight(s), tank = s.harvest.get('tank'); s.help(task(s, 'help-basket')); assert.equal(s.burden?.kg, 20); assert.ok(Math.abs(weight(s) - all) < 1e-6); assert.equal(s.helps(task(s, 'help-basket')), false, 'one basket is enough'); s.help(task(s, 'help-tip')); assert.equal(s.burden?.kg, 0); assert.ok(Math.abs(s.harvest.get('tank') - tank - 20) < 1e-6); s.help(task(s, 'help-back')); assert.equal(s.burden, null); assert.ok(Math.abs(weight(s) - all) < 1e-6);
  s.harvest.amount.set('bed-1', 40); s.harvest.amount.set('cake-1', 0); s.harvest.amount.set('vat', 100); const vat = s.harvest.get('vat'); s.help(task(s, 'help-winch-1')); assert.ok(s.turns.size === 1); run(s, 2); assert.ok(s.harvest.get('cake-1') > .3, 'the press did nothing'); assert.ok(s.harvest.get('vat') > vat - 27, 'no juice came'); assert.equal(s.turns.size, 0);
});
test('saving in the middle of the harvest loses no grapes and leaves the cart on its road', async () => {
  const a = await makeSim(); a.setHours(8.3); for (let i = 0; i < 300 / DT && !(a.cart!.at === 'press' && a.helps(task(a, 'help-basket'))); i++) a.step(idle()); a.help(task(a, 'help-basket')); assert.ok(a.burden); const all = weight(a), kept = JSON.parse(JSON.stringify(a.save())) as Saved, b = await makeSim(); assert.ok(b.load(kept));
  assert.ok(Math.abs(weight(b) - all) < .1, `${weight(b) - all} kg changed in saving`); assert.equal(b.burden, null); assert.equal(b.cart!.at, a.cart!.at); assert.ok(Math.abs(b.cart!.s - a.cart!.s) < .01); assert.ok(Math.abs(b.harvest.get('jar-1') - a.harvest.get('jar-1')) < .1); assert.ok(a.load({ ...kept, harvest: { tank: NaN, vat: 1e9, nonsense: 4 }, cart: { s: NaN, goal: 'moon' } } as unknown as Saved)); assert.ok(a.harvest.get('vat') <= 620); assert.equal(a.cart!.at, 'press'); run(a, 5); assert.ok(Number.isFinite(weight(a)));
});
test('the clock moved by hand shows the levels an ordinary day has, and night starts the harvest again', async () => {
  const s = await makeSim(); s.setHours(6); const early = juice(s); s.setHours(17); const late = juice(s); assert.ok(late > early + 200, `jars ${early} kg at dawn and ${late} kg in the evening`); s.setHours(2.98); run(s, 20); assert.ok(Math.abs(juice(s) - s.world.stores.filter(q => q.id.startsWith('jar')).reduce((n, q) => n + q.start, 0)) < 1e-6);
});

test('the oxen are under the yoke by day and in their stalls at night, and never change places while someone looks', async () => {
  const s = await makeSim(), stalls = () => s.herd().filter(h => h.b.yoke).every(h => !h.led && h.at[0] === h.b.home[0] && h.at[1] === h.b.home[1]);
  s.setHours(3); assert.ok(!s.yoked && stalls(), 'at night they stand in their stalls'); s.setHours(9); assert.ok(s.yoked && !stalls(), 'in the morning they are at the cart');
  const [l, r] = s.herd().filter(h => h.b.yoke).sort((a, b) => a.b.yoke! - b.b.yoke!), gap = Math.hypot(l.at[0] - r.at[0], l.at[1] - r.at[1]); assert.ok(gap > .95 && gap < 1.2, `side by side under one yoke, ${gap.toFixed(2)} m apart`);
  s.setHours(5.88); s.teleport([33, 0, 64.5], -Math.PI / 2); s.yaw = -Math.PI / 2; for (let i = 0; i < 40 / DT; i++) s.step({ ...idle(), yaw: -Math.PI / 2 }); assert.ok(s.hours > 5.95 && !s.yoked, 'they stay while the visitor watches the stalls');
  s.teleport([90, 0, 60], 0); for (let i = 0; i < 3 / DT; i++) s.step(idle()); assert.ok(s.yoked, 'they are yoked once nobody looks');
});

test('a visitor can climb into the tank, tread the grapes and step out again', async () => {
  const s = await makeSim(); s.setHours(9); const t = task(s, 'help-tread-2'); s.teleport([t.at[0], 0, t.at[2] + .7], -Math.PI / 2); s.harvest.amount.set('tank', 60); s.harvest.amount.set('vat', 20); s.harvest.amount.set('pulp', 0); const all = weight(s), feet = [...s.pos], low = s.eye[1];
  s.help(t); assert.ok(s.wade, 'they did not climb in'); run(s, 6); assert.ok(s.eye[1] > low + .2 && Math.hypot(s.eye[0] - t.wade![0], s.eye[2] - t.wade![2]) < .05, 'their eyes are not in the tank'); assert.ok(Math.abs(weight(s) - all) < 1e-6);
  const before = s.harvest.get('pulp'); for (let i = 0; i < 3 / DT; i++) s.step(idle()); assert.ok(s.harvest.get('pulp') !== before || s.harvest.get('tank') < 60, 'treading did nothing');
  for (let i = 0; i < 2 / DT; i++) s.step({ ...idle(), forward: i < 10 ? 1 : 0 }); assert.equal(s.wade, null, 'walking did not step out'); assert.ok(Math.hypot(s.pos[0] - feet[0], s.pos[2] - feet[2]) < .4, 'they came out somewhere else');
});
test('whoever meets the ox cart in the gateway steps out of its road', async () => {
  const sim = await makeSim(); sim.setHours(12); const c = sim.cart!, who = sim.people.find(p => p.def.id === 'watchman')!; let s = 0; while (Math.hypot(c.point(s)[0] - 31.2, c.point(s)[1] - 55.4) > .3) s += .05;
  c.put(s, 'press'); sim.driver = sim.people.find(p => p.def.id === 'carter')!; who.gone = false; [who.pos[0], who.pos[1], who.pos[2]] = [c.yoke[0] + 1.3, 0, c.yoke[1] - .8]; assert.equal(sim.aside(who), null, 'the cart is not waiting for anybody yet'); c.waiting = 2;
  const end = sim.aside(who)?.at(-1); assert.ok(end, 'nowhere to step aside'); for (let d = 0; d < 9; d += .25) { const [x, z] = c.point(c.s + d); assert.ok(Math.hypot(end[0] - x, end[2] - z) > 1.4, `still in the road ${d} m on`); }
});
