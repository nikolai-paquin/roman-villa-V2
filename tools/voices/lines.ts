/* Writes every spoken line, grouped the way they were recorded: one take for each person and one for each conversation. */
import { writeFileSync } from 'node:fs'; import { world } from '../../worlds/roman-villa/estate.ts';
const all: Record<string, { id: string; text: string; who: string; when: string }[]> = {};
for (const p of world.people) all['p_' + p.id] = p.lines.map(l => ({ id: l.id, text: l.text, who: p.id, when: l.when })); for (const s of world.scenes) all['s_' + s.id] = s.lines.map(l => ({ id: l.id, text: l.text, who: l.by, when: 'scene' }));
writeFileSync(new URL('../../sources/voices/lines.json', import.meta.url), JSON.stringify(all, null, 1)); console.log(Object.values(all).flat().length, 'lines');
