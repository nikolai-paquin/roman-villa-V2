import type { Place } from '../engine/schema.ts';
/** The ground the map picture shows, in metres. */
export const GROUND = [190, 112] as const;
/** Which side of its dot a name goes, where names would otherwise run into each other. */
const SIDE: Record<string, 'up' | 'left' | 'right'> = { Atrium: 'left', 'Inner garden': 'up', 'Dining room': 'right', Kitchen: 'up', Road: 'right', 'Press room': 'left', 'Terrace garden': 'right', 'Kitchen garden': 'left' };
/** Puts the names on the picture of the estate. Each is a button that takes you there. */
export function pins(box: HTMLElement, places: Place[], go: (p: Place) => void) {
  box.replaceChildren(...places.map(p => { const b = document.createElement('button'); b.type = 'button'; b.className = SIDE[p.name] ?? ''; b.style.left = `${p.at[0] / GROUND[0] * 100}%`; b.style.top = `${p.at[2] / GROUND[1] * 100}%`; const s = document.createElement('span'); s.textContent = p.name; b.append(s); b.onclick = e => { e.stopPropagation(); go(p); }; return b; }));
}
/** Where the visitor stands, and which way they look. */
export function mark(you: HTMLElement, at: readonly number[], yaw: number) { you.style.left = `${at[0] / GROUND[0] * 100}%`; you.style.top = `${at[2] / GROUND[1] * 100}%`; you.style.rotate = `${yaw * 180 / Math.PI}deg`; }
