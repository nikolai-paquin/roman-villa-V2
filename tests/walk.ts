/* A long automated walk. node tests/walk.ts <visitor|stumbler|mover> <seed> <minutes> */
import { DEFAULT_QUERY_FILTER, findPath } from 'navcat';
import { idle, type Sim } from '../src/engine/sim.ts';
import { makeSim, random, world } from './setup.ts';
const [kind = 'visitor', seedArg = '1', minutesArg = '30'] = process.argv.slice(2); const minutes = +minutesArg, rnd = random(+seedArg), sim: Sim = await makeSim(), t0 = performance.now();
const goals = sim.built.flatMap(b => b.complex.rooms.filter(r => r.id !== 'stairs').map(r => { const [x, z] = b.toWorld(r.rect[0] + r.rect[2] / 2, r.rect[1] + r.rect[3] / 2); return { id: r.name + ':' + r.id, at: [x, 0, z] }; }))
  .concat(world.areas.map(a => ({ id: a.name, at: [a.rect[0] + a.rect[2] / 2, 0, a.rect[1] + a.rect[3] / 2] })), world.places.map(p => ({ id: 'place ' + p.name, at: [...p.at] })));
for (const g of goals) { const [x, z] = [g.at[0], g.at[2]]; g.at[1] = world.terrain.holes.some(h => x > h[0] && x < h[0] + h[2] && z > h[1] && z < h[1] + h[3]) ? 0 : world.terrain.height(x, z); }
const out = { floor: 0, jumps: 0, insideWall: 0, drop: 0, stuck: 0, reached: 0, doors: 0, carried: 0, dragged: 0, thrown: 0, metres: 0 }, seen = new Set<string>(), stuckAt = new Map<string, number>();
const solids = sim.built.map(b => ({ b, s: b.solids }));
const inside = () => solids.some(({ b, s }) => { const [x, z] = b.toLocal(sim.pos[0], sim.pos[2]), y = sim.groundY + 1; return s.some(q => x > q.x && x < q.x + q.w && z > q.z && z < q.z + q.d && y > q.y0 && y < q.y1); });
const input = { ...idle(), yaw: sim.yaw }; let last = [...sim.pos], order: typeof goals = [], path: number[][] = [], goal = goals[0], still = 0, best = 1e9, chore: 'none' | 'carry' | 'drag' = 'none', choreT = 0, change = 0, aim = 0, via: [number, number] | null = null, viaT = 0, tries = 0;
const next = () => { if (!order.length) order = [...goals].sort(() => rnd() - .5); goal = order.pop()!; const p = findPath(sim.nav, [...sim.pos], goal.at as [number, number, number], [2, 2, 2], DEFAULT_QUERY_FILTER); path = p.path.map(q => [...q.position]).slice(1); via = null; tries = 0; still = 0; best = 1e9; };
/** Pick any movable thing, stand beside it and take hold of it. */
const fetchItem = () => { for (let n = 0; n < 20 && !sim.held; n++) { const it = sim.items[Math.floor(rnd() * sim.items.length)], p = it.body.translation(), a = rnd() * 6.28, r = 1 + rnd() * .5; try { sim.teleport([p.x + Math.cos(a) * r, Math.max(0, p.y - .5), p.z + Math.sin(a) * r], a + Math.PI); } catch { continue; }
  if (Math.hypot(p.x - sim.pos[0], p.z - sim.pos[2]) > 1.9) continue; input.yaw = sim.yaw; last = [...sim.pos]; (sim as unknown as { grab(i: typeof it): void }).grab(it); choreT = 0; limit = 240 + rnd() * 600; next(); } };
let limit = 0; const farthest = new Map(sim.items.map(i => [i.def.id, 0])), begin = new Map(sim.items.map(i => { const p = i.body.translation(); return [i.def.id, [p.x, p.z]]; }));
const total = minutes * 3600;
for (let i = 0; i < total; i++) {
  input.use = input.throwIt = false; input.forward = input.strafe = 0; input.spin = 0;
  if (kind === 'mover') { if (!sim.held && i % 90 === 0) fetchItem(); if (sim.held && sim.held.mode !== 'place') { if (i % 200 < 40) input.spin = i % 400 < 200 ? 1 : -1; if (++choreT > limit) { if (sim.held.mode === 'carry' && rnd() < .5) { input.throwIt = true; input.pitch = .4; out.thrown++; } else { input.use = true; sim.held.mode === 'drag' ? out.dragged++ : out.carried++; } choreT = -60; } } }
  if (kind !== 'stumbler') {
    if (!path.length) next();
    const c = path[0]; if (!c) continue; const dx = c[0] - sim.pos[0], dz = c[2] - sim.pos[2], d = Math.hypot(dx, dz);
    if (d < .25) { path.shift(); best = 1e9; still = 0; if (!path.length) { out.reached++; seen.add(goal.id); if (sim.held) { input.use = true; sim.held.mode === 'carry' ? out.carried++ : out.dragged++; } } }
    else {
      if (via && (Math.hypot(via[0] - sim.pos[0], via[1] - sim.pos[2]) < .14 || --viaT < 0)) via = null;
      if (!via && !sim.held && i % 6 === 0) { const s = sim.steer(c[0], c[2]); if (s && (s[0] !== c[0] || s[1] !== c[2])) { via = s; viaT = 120; } }
      const yaw = via ? Math.atan2(via[1] - sim.pos[2], via[0] - sim.pos[0]) : Math.atan2(dz, dx); input.yaw += Math.atan2(Math.sin(yaw - input.yaw), Math.cos(yaw - input.yaw)) * .2; input.pitch = 0; if (choreT < 0 && kind === 'mover') input.pitch = .4; input.forward = Math.abs(Math.atan2(Math.sin(yaw - input.yaw), Math.cos(yaw - input.yaw))) < .8 ? 1 : 0; input.run = !sim.held && path.length > 1 && d > 4;
      for (const dr of sim.doors) if (dr.target === 0 && i % 30 === 0) for (const l of dr.leaves) { const x = l.hinge[0] + Math.cos(l.dir) * l.width / 2, z = l.hinge[1] + Math.sin(l.dir) * l.width / 2; if (Math.hypot(x - sim.pos[0], z - sim.pos[2]) < 1.5) { sim.toggle(dr); out.doors++; break; } }
      if (d < best - .02 && still < 420) { best = d; still = 0; } else if (++still === 150) { const p = findPath(sim.nav, [...sim.pos], goal.at as [number, number, number], [2, 2, 2], DEFAULT_QUERY_FILTER); path = p.path.map(q => [...q.position]).slice(1); via = null; best = 1e9; if (++tries > 3) still = 420; }
      else if (still > 150 && still < 260) input.strafe = still < 205 ? 1 : -1;
      else if (still >= 300 && path.length === 1 && d < 1.7) { path = []; out.reached++; seen.add(goal.id); if (sim.held) input.use = true; } // something is standing on the spot itself
      else if (still >= 420) { if (kind !== 'mover') out.stuck++; const k = sim.roomName(); if (process.env.WHY) console.log(k, sim.pos.map(v => +v.toFixed(2)), 'to', c.map(v => +v.toFixed(2)), 'goal', goal.id, 'held', sim.held?.item.def.id, sim.held?.lag.toFixed(2), 'doors', sim.doors.filter(q => q.def.leaves.some(l => Math.hypot(l.hinge[0] - sim.pos[0], l.hinge[1] - sim.pos[2]) < 2.2)).map(q => q.def.id + q.t.toFixed(1)).join(), 'items', sim.items.filter(q => Math.hypot(q.body.translation().x - sim.pos[0], q.body.translation().z - sim.pos[2]) < 1.8).map(q => q.def.id).join()); stuckAt.set(k, (stuckAt.get(k) ?? 0) + 1); if (sim.held) input.use = true; path = []; }
    }
    if (kind === 'visitor' && !sim.held && i % 900 === 450) for (const it of sim.items) { const p = it.body.translation(); if (Math.hypot(p.x - sim.pos[0], p.z - sim.pos[2]) < 2 && rnd() < .7) { sim.target = { kind: 'item', item: it }; (sim as unknown as { grab(i: typeof it): void }).grab(it); chore = it.def.how; choreT = 0; break; } }
    if (chore === 'drag' && sim.held && ++choreT > 480) { input.use = true; out.dragged++; chore = 'none'; }
  } else {
    if (--change < 0) { change = 10 + rnd() * 200; aim = (rnd() - .5) * (rnd() < .2 ? 12 : 3); input.pitch = -rnd() * 1.1 + .15; input.run = rnd() < .5; }
    input.yaw += aim * .012; input.forward = 1; input.strafe = Math.sin(i * .013) * .8;
    if (sim.target && !sim.held && i % 25 === 0) { input.use = true; if (sim.target.kind === 'door') out.doors++; } else if (sim.held && rnd() < .006) { if (sim.held.mode === 'carry' && rnd() < .5) { input.throwIt = true; out.thrown++; } else { input.use = true; sim.held.mode === 'drag' ? out.dragged++ : out.carried++; } }
    if (i % 2700 === 2699) { const p = goals[Math.floor(rnd() * goals.length)]; try { sim.teleport(p.at as [number, number, number], rnd() * 6.28); input.yaw = sim.yaw; last = [...sim.pos]; seen.add(p.id); } catch { /* the centre of a pond or a table */ } }
  }
  sim.step(input); if (i % 60 === 0) for (const q of sim.items) { const p = q.body.translation(), b = begin.get(q.def.id)!; farthest.set(q.def.id, Math.max(farthest.get(q.def.id)!, Math.hypot(p.x - b[0], p.z - b[1]))); }
  const m = Math.hypot(sim.pos[0] - last[0], sim.pos[2] - last[2]); out.metres += m; if (m > .16) out.jumps++;
  if (!sim.grounded) out.floor++; if (Math.abs(sim.pos[1] - last[1]) > .3) out.drop++; last = [...sim.pos]; if (i % 10 === 0 && inside()) out.insideWall++;
}
const lostItems = sim.items.filter(i => i.body.translation().y < -6).length;
console.log(JSON.stringify({ kind, seed: +seedArg, minutes, ...out, metres: Math.round(out.metres), offMap: sim.stats.offMap, itemsReset: sim.stats.itemsReset, lostItems, places: `${seen.size}/${goals.length}`, ...(kind === 'mover' ? { movedMetres: Object.fromEntries([...farthest].map(([k, v]) => [k, +v.toFixed(1)])) } : {}), stuckAt: Object.fromEntries(stuckAt), seconds: +((performance.now() - t0) / 1000).toFixed(1) }));
if (out.floor || out.insideWall || out.jumps || out.drop || lostItems || sim.stats.itemsReset || sim.stats.offMap) process.exitCode = 1;
