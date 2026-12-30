/* Refuses a world that is not fit to open: a missing seat, a room nobody can reach, a line nobody recorded, a download that is too big. Run: node tools/check-world.ts [built folder] */
import { existsSync, readFileSync, readdirSync } from 'node:fs'; import { fileURLToPath } from 'node:url';
import { problems, type Kit } from '../src/engine/checker.ts'; import { makeSim, world } from '../tests/setup.ts'; import { total, weigh } from './weigh.mjs';
const at = (p: string) => fileURLToPath(new URL('../' + p, import.meta.url)), json = (p: string) => existsSync(at(p)) ? JSON.parse(readFileSync(at(p), 'utf8')) : null, glbs = (p: string) => existsSync(at(p)) ? readdirSync(at(p)).filter(f => f.endsWith('.glb')).map(f => f.slice(0, -4)) : [];
/** What has been made so far, as the page will find it. */
export function kit(folder?: string): Kit {
  const people = json('public/house/people/people.json'), held = json('public/house/held/room.json'), voices = json('public/house/voices/voices.json');
  return { clips: people ? Object.fromEntries(Object.entries(people.people as Record<string, { family: string }>).map(([id, p]) => [id, people.families[p.family].clips])) : undefined, voices: voices ? Object.keys(voices) : undefined, models: [...glbs('public/proof/objects'), ...glbs('public/house/objects'), ...(held?.parts ?? []).map((p: { name: string }) => p.name.split('__')[0].replace('loose_', ''))], first: total(weigh(folder ?? at('public'))), limit: 50 };
}
if (process.argv[1] === fileURLToPath(import.meta.url)) { const list = problems(world, await makeSim(), kit(process.argv[2])); for (const l of list) console.log(l); console.log(list.length ? `${list.length} problems: this world may not open yet.` : 'This world may open.'); process.exit(list.length ? 1 : 0); }
