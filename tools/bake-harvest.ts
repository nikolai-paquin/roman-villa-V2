/** Lives through one ordinary day without pictures and writes down how full every store is and where the cart stands, half hour by half hour. The page uses it when the clock is moved by hand. node tools/bake-harvest.ts [--dry] [to hour] */
import { createHash } from 'node:crypto'; import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'; import { makeSim } from '../tests/setup.ts'; import { DT, idle } from '../src/engine/sim.ts'; import type { DayRecord } from '../src/engine/harvest.ts';
const root = new URL('../', import.meta.url), out = new URL('public/baked/harvest.json', root), hash = createHash('sha256'); for (const d of ['src/engine/', 'worlds/roman-villa/']) for (const f of readdirSync(new URL(d, root)).sort()) hash.update(readFileSync(new URL(d + f, root))); hash.update(readFileSync(new URL('public/baked/nav.json', root))); const made = hash.digest('hex').slice(0, 16);
if (process.argv.includes('--if-changed') && existsSync(out) && JSON.parse(readFileSync(out, 'utf8')).made === made) { console.log('The harvest day is up to date.'); process.exit(0); }
const dry = process.argv.includes('--dry'), to = +(process.argv.find(a => /^\d+$/.test(a)) ?? 18.5), sim = await makeSim(), from = 5; // nobody works at the harvest before five or after half past six, so the first and last marks stand for the rest
 
sim.harvest.record = null; sim.teleport([20, 0, 24], 0); sim.setHours(from);
const marks: DayRecord['marks'] = [], per = 1800 / sim.clock / DT, n = Math.round((to - from) * 3600 / sim.clock / DT) - 2, whole = () => sim.harvest.total([...sim.people.map(p => p.hands), sim.burden]), first = whole(), t0 = performance.now(); let trips = 0, goal = '', worst = 0;
for (let i = 0; i <= n; i++) {
  if (i % per === 0) { const kg = sim.stock(); marks.push({ h: i / per / 2, kg, cart: sim.cart!.save() }); if (dry) console.log((from + i / per / 2).toFixed(1).padStart(5), Object.entries(kg).filter(([k]) => k !== 'vines').map(([k, v]) => `${k} ${Math.round(v)}`).join('  '), '|', sim.cart!.goal ? '→' + sim.cart!.goal : sim.cart!.at); }
  if (sim.cart!.goal !== goal) { goal = sim.cart!.goal; if (goal) trips++; if (!dry) { /* only counted */ } else if (goal) { console.log(`      ${sim.hours.toFixed(2)} ${sim.driver?.def.id} sets off for ${goal}`); } else console.log(`      ${sim.hours.toFixed(2)} the cart is at ${sim.cart!.at}`); }
  sim.step(idle()); worst = Math.max(worst, Math.abs(whole() - first));
}
console.log(`${((performance.now() - t0) / 1000).toFixed(0)} s; ${trips} drives; weight off by ${worst.toFixed(6)} kg at worst`); for (const p of sim.people.slice(-6)) console.log(p.def.id.padEnd(10), JSON.stringify(p.stats));
if (!dry) writeFileSync(out, JSON.stringify({ made, from, marks } satisfies DayRecord));
