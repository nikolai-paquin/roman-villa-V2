import type { Saved } from './engine/sim.ts';
import type { Place } from './engine/schema.ts';
import type { Quality, View } from './render/view.ts';
import { places } from '../worlds/roman-villa/places.ts';
import { notes as written } from '../worlds/roman-villa/notes.ts';
import { USUAL } from './engine/usual.ts';
import { mark, pins, GROUND } from './render/map.ts';
import { home } from './home.ts';
import { Loading } from './loading.ts';
import { Menu } from './menu.ts';
import { Notes } from './notes.ts';

/*
 * The front of the house: the main screen with its map, settings, controls and notes, whole and working from the first second.
 * It comes as a small program of its own. The estate (src/main.ts, with everything that draws and moves it) is only sent for once the menu
 * has its letters and its map, so nothing in here may ask for any of that. tests/front.test.ts watches over it.
 */
export const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
export const query = new URLSearchParams(location.search), menu = $('menu'), status = $('status'), walk = $<HTMLButtonElement>('walk'), doors = new Menu(menu);

// ---- what this browser remembers
export const VISIT = 'villa-visit', read = <T>(k: string): T | null => { try { return JSON.parse(localStorage.getItem(k) ?? 'null'); } catch { return null; } }, write = (k: string, v: unknown) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } };
/** The last visit, if there was one and nobody asks for a new one. */
export const before = query.has('fresh') ? null : read<Saved>(VISIT);

/** The lighter picture is used when the address asks for it, or when this computer struggled last time. */
export const KEY = 'villa-lighter', touchy = matchMedia('(pointer: coarse)').matches || query.has('touch'); const saved = () => { try { return localStorage.getItem(KEY); } catch { return null; } }, asked = query.get('quality'), small = Math.min(screen.width, screen.height) < 600;
export const quality: Quality = asked === 'lite' || asked === 'full' || asked === 'phone' ? asked : touchy ? small ? 'phone' : 'lite' : saved() === 'yes' ? 'lite' : 'full', phone = quality === 'phone';
document.documentElement.classList.toggle('touch', touchy);

// ---- the bar: how much is done, what is coming in, and how long it will take
const bar = $<HTMLProgressElement>('loaded'), rest = $('left'), box = (() => { try { return localStorage; } catch { return null; } })(), loading = new Loading(quality, box); let early: View | null = null, coming = 0;
/** From here on the bar counts what this view brings in. */
export const watching = (view: View) => { early = view; };
{ const got = new Map<string, number>(), came = (folder: string) => (got.get(folder) ?? 0) / 1e6, words = walk.querySelector('.load')!, [percent, what, count] = [...words.children], put = (e: Element, t: string) => { if (e.textContent !== t) e.textContent = t; };
  const watch = typeof PerformanceObserver === 'undefined' ? null : new PerformanceObserver(l => { for (const e of l.getEntries() as PerformanceResourceTiming[]) { const f = /^\/(?:house\/)?([^/]+)/.exec(new URL(e.name).pathname.slice(home.length).replace(/^\/phone/, ''))?.[1]; if (f) got.set(f, (got.get(f) ?? 0) + (e.encodedBodySize || 0)); } }); watch?.observe({ type: 'resource', buffered: true });
  const look = () => { const parts = early?.parts(came) ?? [], all = !!early?.house && (phone ? early.near >= 1 : early.share >= 1) && !early.waiting; loading.update(performance.now() / 1000, parts, all, !document.hidden); const t = loading.text;
    if (percent.isConnected) { bar.value = loading.shown; bar.setAttribute('aria-valuetext', `${t.percent}, ${t.name} ${t.count}`); put(percent, t.percent); put(what, t.name); put(count, t.count); put(rest, t.left); } else put(rest, all || phone ? '' : `You can walk in now. Still on its way: ${t.name.toLowerCase()} ${t.count}. ${t.left}${/\.$/.test(t.left) ? '' : '.'}`);
    if (all) { put(rest, ''); clearInterval(coming); watch?.disconnect(); } }; look(); coming = window.setInterval(look, 100); }
/** It cannot load: the page says why instead of counting on. */
export const failed = (why: string) => { clearInterval(coming); rest.textContent = ''; bar.hidden = true; walk.hidden = true; status.textContent = why; };

// ---- the map
const WHERE = `Choose a place, or ${touchy ? 'tap' : 'click'} anywhere on the map to stand there.`, where = $('where');
/** What a place on the map does. Until the estate is open it is only where the walk will begin; src/main.ts puts its own two here. */
export const map: { chosen: Place | null; begin: (p: Place) => void; visit: ((p: Place) => void) | null; stand: ((x: number, z: number) => void) | null } = { chosen: null, begin: () => {}, visit: null, stand: null };
const choose = (p: Place) => { if (map.visit) return map.visit(p); map.chosen = p; here(p.at, p.yaw); for (const b of document.querySelectorAll<HTMLElement>('#pins button,#places button')) b.setAttribute('aria-pressed', String(b.textContent === p.name)); where.textContent = `Your walk will start here: ${p.name}.`; map.begin(p); };
/** Where the visitor stands, and which way they look. */
export const here = (at: readonly number[], yaw: number) => mark($('you'), at, yaw);
/** The estate is there: from now on the map takes one to any place at once. */
export const open = (visit: (p: Place) => void, stand: (x: number, z: number) => void) => { bar.hidden = true; map.visit = visit; map.stand = stand; for (const b of document.querySelectorAll('#pins button,#places button')) b.removeAttribute('aria-pressed'); if (!map.chosen) where.textContent = WHERE; };
/** (after a walk the choice made before it is no longer news) */
export const told = () => { where.textContent = WHERE; };
pins($('pins'), places, choose); $('places').append(...places.map(p => { const b = document.createElement('button'); b.type = 'button'; b.textContent = p.name; b.onclick = () => choose(p); return b; }));
$('map').onclick = e => { const r = $('map').getBoundingClientRect(), x = (e.clientX - r.left) / r.width * GROUND[0], z = (e.clientY - r.top) / r.height * GROUND[1]; if (map.stand) return map.stand(x, z); const far = (p: Place) => Math.hypot(p.at[0] - x, p.at[2] - z); choose(places.reduce((a, b) => far(b) < far(a) ? b : a)); };
const left = before?.v === 1 && before.pos?.every(Number.isFinite) ? before : null; here(left?.pos ?? places[0].at, left ? +left.yaw || 0 : places[0].yaw);
where.textContent = left ? 'You will start where you left off, unless you choose another place.' : 'Choose where your walk starts. The villa opens there once it has loaded.';

/** Whoever has been here before sees at once that they can begin anew, though only the estate can do it. */
{ const b = $<HTMLButtonElement>('again'); b.hidden = !left; b.disabled = true; }

// ---- settings: each has a value from the start, and whoever needs it is told at once and whenever it changes
const CHOICES = 'villa-choices', choices: Record<string, number> = read(CHOICES) ?? {}, heard = new Map<string, (v: number) => void>(), level = (v: number) => v ? `${v}%` : 'Off', times = (v: number) => `${v.toFixed(1)}×`;
const dials: [id: string, usual: number, show: (v: number) => string][] = [['pace', USUAL.walk, v => `${v.toFixed(1)} m/s`] /* (kept as `walkspeed` while it went to 3.2 at most: those old choices are let go) */, ['eye', USUAL.eye, v => `${v.toFixed(2)} m`], ['fov', USUAL.view, v => `${v}°`], ['mouse', 1, times], ['volume', 100, level], ['sounds', 100, level], ['music', 100, level]];
for (const [id, usual, show] of dials) { const i = $<HTMLInputElement>(id), o = i.parentElement!.querySelector('output')!, f = () => { o.textContent = show(+i.value); i.style.setProperty('--at', `${(+i.value - +i.min) / (+i.max - +i.min) * 100}%`); heard.get(id)?.(+i.value); }; i.value = String(Number.isFinite(choices[id]) ? choices[id] : usual); i.oninput = () => { f(); choices[id] = +i.value; write(CHOICES, choices); }; f(); }
export const tune = (id: string, set: (v: number) => void) => { heard.set(id, set); set(+$<HTMLInputElement>(id).value); };
/** What people say is written on the screen. */ export let captions = choices.captions !== 0;
export const notes = new Notes(written, $('note'), $('shelf')); notes.offer = choices.offer !== 0;
{ const c = $<HTMLInputElement>('captions'), o = $<HTMLInputElement>('offer'); c.checked = captions; c.onchange = () => { captions = c.checked; choices.captions = +captions; write(CHOICES, choices); }; o.checked = notes.offer; o.onchange = () => { notes.offer = o.checked; choices.offer = +notes.offer; write(CHOICES, choices); }; }

// ---- and then the estate, once the menu has its letters and its map (or after a few seconds without them)
const picture = $('map').querySelector('img')!, ready = Promise.allSettled([document.fonts.ready, ...['400 20px Marcellus', '400 17px "Alegreya Sans"', '500 17px "Alegreya Sans"', '700 17px "Alegreya Sans"'].map(f => document.fonts.load(f)), picture.complete ? null : new Promise(r => { picture.onload = picture.onerror = r; })]);
let came = false; /** The estate's own program is here and running. */ export const arrived = () => { came = true; };
void Promise.race([ready, new Promise(r => setTimeout(r, 4000))]).then(() => import('./main.ts')).catch(e => { if (came) throw e; /* (it has said so itself) */ (window as unknown as { villaAgain(url?: string): void }).villaAgain(/https?:\S+/.exec(String((e as Error)?.message))?.[0]); });
