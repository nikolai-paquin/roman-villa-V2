import RAPIER from '@dimforge/rapier3d-compat';
import { DefaultLoadingManager } from 'three/webgpu';
import { world } from '../worlds/roman-villa/estate.ts';
import { buildComplex } from './engine/build.ts';
import { DT, Sim, idle, type Saved } from './engine/sim.ts';
import type { Person } from './engine/people.ts';
import { romanHour } from './engine/sun.ts';
import { View, type Quality } from './render/view.ts';
import { GROUND, mark, pins } from './render/map.ts';
import { machine, speedTest } from './speed.ts';
import { Ears } from './ears.ts';
import { Menu } from './menu.ts';
import { Loading } from './loading.ts';
import { Notes } from './notes.ts';
import { Review } from './review.ts';
import { Pauses } from './pauses.ts';
import { Sounds } from './sound.ts';
import { Touch } from './touch.ts';
import { Voices } from './voice.ts';
import { home } from './home.ts';
import { steady } from './steady.ts';
import { marked } from './marks.ts';
import marks from 'virtual:marks';

const NEW = 'The grape harvest, 39 BC';
const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const query = new URLSearchParams(location.search), canvas = $<HTMLCanvasElement>('view'), menu = $('menu'), hud = $('hud'), status = $('status'), walk = $<HTMLButtonElement>('walk'), doors = new Menu(menu), t0 = performance.now();

/** The lighter picture is used when the address asks for it, or when this computer struggled last time. */
const KEY = 'villa-lighter', saved = () => { try { return localStorage.getItem(KEY); } catch { return null; } }, asked = query.get('quality'), touchy = matchMedia('(pointer: coarse)').matches || query.has('touch'), small = Math.min(screen.width, screen.height) < 600;
const quality: Quality = asked === 'lite' || asked === 'full' || asked === 'phone' ? asked : touchy ? small ? 'phone' : 'lite' : saved() === 'yes' ? 'lite' : 'full', phone = quality === 'phone', lighter = quality !== 'full', ears = new Ears(phone);
document.documentElement.classList.toggle('touch', touchy);
/** The bar: how much is done, what is coming in, and how long it will take. */
const bar = $<HTMLProgressElement>('loaded'), rest = $('left'), box = (() => { try { return localStorage; } catch { return null; } })(), loading = new Loading(quality, box); let early: View | null = null, coming = 0;
{ const got = new Map<string, number>(), came = (folder: string) => (got.get(folder) ?? 0) / 1e6, words = walk.querySelector('.load')!, [percent, what, count] = [...words.children], put = (e: Element, t: string) => { if (e.textContent !== t) e.textContent = t; };
  const watch = typeof PerformanceObserver === 'undefined' ? null : new PerformanceObserver(l => { for (const e of l.getEntries() as PerformanceResourceTiming[]) { const f = /^\/(?:house\/)?([^/]+)/.exec(new URL(e.name).pathname.slice(home.length).replace(/^\/phone/, ''))?.[1]; if (f) got.set(f, (got.get(f) ?? 0) + (e.encodedBodySize || 0)); } }); watch?.observe({ type: 'resource', buffered: true });
  const look = () => { const parts = early?.parts(came) ?? [], all = !!early?.house && (phone ? early.near >= 1 : early.share >= 1) && !early.waiting; loading.update(performance.now() / 1000, parts, all, !document.hidden); const t = loading.text;
    if (percent.isConnected) { bar.value = loading.shown; bar.setAttribute('aria-valuetext', `${t.percent}, ${t.name} ${t.count}`); put(percent, t.percent); put(what, t.name); put(count, t.count); put(rest, t.left); } else put(rest, all || phone ? '' : `You can walk in now. Still on its way: ${t.name.toLowerCase()} ${t.count}. ${t.left}${/\.$/.test(t.left) ? '' : '.'}`);
    if (all) { put(rest, ''); clearInterval(coming); watch?.disconnect(); } }; look(); coming = window.setInterval(look, 100); }
try { sessionStorage.removeItem('villa-again'); } catch { /* (the page's own count of tries, see index.html) */ }
window.fetch = marked(steady(window.fetch.bind(window), u => new URL(u, location.href).origin === location.origin), marks, location.origin + home);
async function load() {
  if (!('gpu' in navigator) && !document.createElement('canvas').getContext('webgl2')) throw new Error('this browser cannot draw it. A recent Chrome, Edge, Safari or Firefox can');
  if (phone) { const small = new Set<string>(await fetch(home + '/phone/list.json').then(r => r.json()).catch(() => [])); DefaultLoadingManager.setURLModifier(u => small.has(u.slice(home.length)) ? `${home}/phone${u.slice(home.length)}` : u); } // pictures at half the size, a quarter of the memory
  const [nav, day, light, voices, sounds] = await Promise.all([fetch(home + '/baked/nav.json').then(r => r.json()), fetch(home + '/baked/harvest.json').then(r => r.json()), fetch(home + '/baked/sky.bin').then(r => r.arrayBuffer()), Voices.load(ears), Sounds.load(ears, world.sounds), RAPIER.init()]);
  const sim = new Sim(RAPIER, world, world.complexes.map(buildComplex), nav, day);
  const view = new View(sim, new Uint8Array(light), canvas, quality, query.has('webgl'), !query.has('blocks')); early = view; if (voices) sim.voice = voices.times; await view.start(); if (voices && view.people) view.people.mouth = voices.mouth; return { sim, view, voices, sounds };
}
const { sim, view, voices, sounds } = await load().catch(e => { clearInterval(coming); rest.textContent = ''; bar.hidden = true; walk.hidden = true; status.textContent = `The estate could not load: ${(e as Error).message}.${/cannot draw/.test((e as Error).message) ? '' : ' Reload the page to try again.'}`; throw e; });
/** The estate as it is before anyone has touched it. */
const blank = sim.save();

// ---- remembering: the visit is kept in this browser, and nowhere else
const VISIT = 'villa-visit', CHOICES = 'villa-choices', read = <T>(k: string): T | null => { try { return JSON.parse(localStorage.getItem(k) ?? 'null'); } catch { return null; } }, write = (k: string, v: unknown) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch { return false; } };
const before = query.has('fresh') ? null : read<Saved>(VISIT); let back = false, testing = false, begun = false; if (before) try { back = sim.load(before); } catch (e) { console.warn('The last visit could not be read:', e); sim.load(blank); }
const keep = () => { if (begun && !testing) write(VISIT, sim.save()); };
document.addEventListener('visibilitychange', () => { if (document.hidden) keep(); }); addEventListener('pagehide', keep);

// ---- controls
const keys = new Set<string>(), input = idle(); let hint = '', yaw = sim.yaw, pitch = 0, walking = false, mouse = 1, use = false, also = false, thrown = false, drag = false;
const MOVE: Record<string, [number, number]> = { KeyW: [1, 0], KeyS: [-1, 0], KeyD: [0, 1], KeyA: [0, -1], ArrowUp: [1, 0], ArrowDown: [-1, 0] };
const touch = touchy ? new Touch(canvas, $('stick')) : null, notes = new Notes(world.notes, $('note'), $('shelf'));
const enter = () => { view.hurry = false; ears.wake(); sounds?.ready(); begun = true; walking = true; frames = 0; since = performance.now(); doors.leave(); hud.hidden = false; canvas.focus(); if (touch) return; const p = canvas.requestPointerLock?.() as unknown as Promise<void> | undefined; p?.catch?.(() => { hint = 'Hold the mouse button and drag to look around'; setTimeout(() => (hint = ''), 6000); }); };
const leave = () => { if (!walking) return; walking = false; view.hurry = true; ears.rest(); touch?.clear(); notes.list(); keep(); $('again').hidden = false; keys.clear(); doors.pause(); hud.hidden = true; label('Keep walking'); status.textContent = `${sim.roomName()}, ${romanHour(world.sky, sim.hours).toLowerCase()}`; map(); if (document.pointerLockElement) document.exitPointerLock(); };
const label = (t: string) => { const e = walk.lastElementChild!; e.className = ''; e.textContent = t; }; walk.onclick = enter; $('pause').onclick = leave; $('ask').onclick = () => notes.key();
/** Screenshots for reviewing, on the computer the villa is built on, or where the address asks for them. */
const review = import.meta.env.DEV || query.has('review') ? new Review($('shots'), () => enter(), n => { $('shotcount').textContent = String(n); }) : null; let snap = false; $('snap').hidden = $('k-shot').hidden = !review; doors.offer('shots', !!review); $('snap').onclick = () => (snap = true);
const r2 = (v: number) => +v.toFixed(2);
const shoot = () => { walking = false; keys.clear(); touch?.clear(); ears.rest(); hud.hidden = true; const l = sim.look;
  review!.take(canvas, { place: sim.roomName(), at: [r2(sim.pos[0]), r2(sim.pos[1]), r2(sim.pos[2])], yaw: +yaw.toFixed(3), pitch: +pitch.toFixed(3), hours: +sim.hours.toFixed(3), clock: $('clock').textContent, prompt: $('prompt').textContent, captions: $('say').textContent, facing: sim.target ? sim.target.kind : '', looking: l.map(r2), field: Math.round(view.camera.fov), screen: `${innerWidth}×${innerHeight}`, quality, backend: view.backend, pictures: perf.fps, sharp: +sharp.toFixed(2), days: sim.days, stillLoading: view.house?.zones.filter(z => z.state !== 'here' && z.state !== 'missing').map(z => z.id) ?? [], people: sim.people.filter(p => !p.gone && Math.hypot(p.pos[0] - sim.pos[0], p.pos[2] - sim.pos[2]) < 25 && view.house?.sees(p.pos[0], p.pos[2])).map(p => `${p.def.name}: ${p.phase} ${p.clip} at ${p.pos.map(r2).join(', ')}`) });
  if (document.pointerLockElement) document.exitPointerLock(); };
if (touch) { touch.onLook = (dx, dy) => { if (!walking) return; const k = .0042 * mouse; yaw += dx * k; pitch = Math.max(-1.5, Math.min(1.5, pitch - dy * k)); }; touch.onTap = (x, y) => { if (walking) tap = [x, y]; }; }
let tap: [number, number] | null = null; const tapped = idle();
/** Which way a place on the screen lies, as a turn of the head. */
const toward = ([x, y]: [number, number]): [number, number] => { const c = view.camera, h = Math.tan(c.fov * Math.PI / 360), a = (x / innerWidth * 2 - 1) * h * c.aspect, b = (1 - y / innerHeight * 2) * h, sp = Math.sin(pitch), cp = Math.cos(pitch), f = cp - b * sp, u = sp + b * cp; return [yaw + Math.atan2(a, f), Math.atan2(u, Math.hypot(f, a))]; };
{ const b = $<HTMLButtonElement>('again'); let sure = 0; b.hidden = !back; b.onclick = () => { if (!sure) { b.textContent = 'Forget this visit?'; sure = window.setTimeout(() => { sure = 0; b.textContent = 'Start again'; }, 4000); return; } clearTimeout(sure); sure = 0; b.textContent = 'Start again'; b.hidden = true; begun = false; try { localStorage.removeItem(VISIT); } catch { /* private window */ } sim.load(blank); yaw = sim.yaw; pitch = 0; view.snap(); label('Walk in'); map(); status.textContent = NEW; doors.show(null); }; }
document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && walking && locked) leave(); locked = !!document.pointerLockElement; }); let locked = false;
addEventListener('keydown', e => {
  if (e.code === 'Escape') return leave(); if (!walking) return; if (e.code === 'KeyC' && review && !e.repeat && !e.metaKey && !e.ctrlKey) { e.preventDefault(); snap = true; return; }
  if (e.target instanceof HTMLInputElement) canvas.focus();
  if (e.code in MOVE || e.code.startsWith('Arrow') || e.code === 'Space') e.preventDefault();
  if (!e.repeat) { if (e.code === 'KeyE') use = true; if (e.code === 'KeyF') also = true; if (e.code === 'KeyT' && laden()) thrown = true; if (e.code === 'KeyN') notes.key(); if (e.code === 'KeyG') view.setGrid(grid = !grid); if (e.code === 'KeyP') $('perf').hidden = !$('perf').hidden; }
  keys.add(e.code);
}); let grid = false;
addEventListener('keyup', e => { keys.delete(e.code); if (e.code === 'BracketLeft' || e.code === 'BracketRight') { sim.setHours(sim.hours); sounds?.cut(); } }); addEventListener('blur', () => keys.clear());
/** Whether there is something in hand to throw or set down: a thing, a basket, or fruit. */
const laden = () => sim.held?.mode === 'carry' || !!sim.burden || !!sim.snack; let pressed = 0, pulled = 0;
// Any mouse button will do, and the T key does the same without one. Where the browser does not give up the pointer, holding the button looks around, so only a short press that stays in place counts.
canvas.addEventListener('mousedown', () => { if (!walking) return; if (!document.pointerLockElement) { drag = true; pressed = performance.now(); pulled = 0; } else if (laden()) thrown = true; }); canvas.addEventListener('contextmenu', e => e.preventDefault());
addEventListener('mouseup', () => { if (drag && walking && pulled < 8 && performance.now() - pressed < 400) { if (laden()) thrown = true; else (canvas.requestPointerLock?.() as unknown as Promise<void> | undefined)?.catch?.(() => {}); } drag = false; });
addEventListener('mousemove', e => { if (!walking || !(document.pointerLockElement || drag)) return; pulled += Math.abs(e.movementX) + Math.abs(e.movementY); yaw += e.movementX * .0021 * mouse; pitch = Math.max(-1.5, Math.min(1.5, pitch - e.movementY * .0021 * mouse)); });

// ---- menu
const goTo = (at: [number, number, number], y: number) => { try { sim.teleport(at, y); } catch { $('where').textContent = 'There is no way to stand there. Try somewhere close by.'; return false; } yaw = sim.yaw; pitch = 0; view.snap(); sounds?.cut(); return true; };
const map = () => mark($('you'), sim); map();
$('map').onclick = e => { if (walk.disabled) return; const r = $('map').getBoundingClientRect(); if (goTo([(e.clientX - r.left) / r.width * GROUND[0], 0, (e.clientY - r.top) / r.height * GROUND[1]], yaw)) enter(); };
const visit = (p: typeof world.places[number]) => { if (!walk.disabled && goTo([...p.at], p.yaw)) enter(); }; pins($('pins'), sim, visit);
$('places').append(...world.places.map(p => { const b = document.createElement('button'); b.type = 'button'; b.textContent = p.name; b.onclick = () => visit(p); return b; }));
const choices: Record<string, number> = read(CHOICES) ?? {}; let captions = true;
const tune = (id: string, value: number, show: (v: number) => string, set: (v: number) => void) => { const i = $<HTMLInputElement>(id), o = i.parentElement!.querySelector('output')!; const f = () => { o.textContent = show(+i.value); i.style.setProperty('--at', `${(+i.value - +i.min) / (+i.max - +i.min) * 100}%`); set(+i.value); }; i.value = String(Number.isFinite(choices[id]) ? choices[id] : value); i.oninput = () => { f(); choices[id] = +i.value; write(CHOICES, choices); }; f(); };
tune('pace', sim.settings.walk, v => `${v.toFixed(1)} m/s`, v => { sim.settings.walk = v; sim.settings.run = Math.max(4.2, v * 1.6); }); // (kept as `walkspeed` while it went to 3.2 at most: those old choices are let go)
tune('eye', sim.settings.eye, v => `${v.toFixed(2)} m`, v => (sim.settings.eye = v));
let wide = view.camera.fov; const lens = () => { const c = view.camera, a = innerWidth / innerHeight; c.fov = a >= 1 ? wide : Math.min(98, 2 * Math.atan(Math.tan(wide * .72 * Math.PI / 360) / Math.max(.5, a)) * 180 / Math.PI); c.updateProjectionMatrix(); }; // held upright, a phone sees as much to the sides as it can
tune('fov', wide, v => `${v}°`, v => { wide = v; lens(); });
tune('mouse', 1, v => `${v.toFixed(1)}×`, v => (mouse = v));
tune('volume', 100, v => v ? `${v}%` : 'Off', v => ears.level('voices', (v / 100) ** 1.6));
tune('sounds', 100, v => v ? `${v}%` : 'Off', v => ears.level('sounds', (v / 100) ** 1.6));
tune('music', 100, v => v ? `${v}%` : 'Off', v => ears.level('music', (v / 100) ** 1.6));
{ const c = $<HTMLInputElement>('captions'); c.checked = captions = choices.captions !== 0; c.onchange = () => { captions = c.checked; choices.captions = +captions; write(CHOICES, choices); }; const o = $<HTMLInputElement>('offer'); o.checked = notes.offer = choices.offer !== 0; o.onchange = () => { notes.offer = o.checked; choices.offer = +notes.offer; write(CHOICES, choices); }; }
const hours = $<HTMLInputElement>('hours'); hours.oninput = () => (sim.hours = +hours.value % 24); hours.onchange = () => { sim.setHours(+hours.value % 24); sounds?.cut(); hours.blur(); };
/** 1 is full sharpness. It drops when the picture gets slow and comes back when there is room again. */
const finest = phone ? .8 : 1, /** More than one dot for each point of the page is a luxury: it goes first, in small steps, as soon as the picture is not quite fluent. */ plenty = () => phone ? 1 : 1 / Math.max(1, Math.min(devicePixelRatio, quality === 'full' ? 1.5 : 1)); let sharp = finest, easy = 0, slow = 0, wait0 = 8, rose = 1e9;
const keepUp = (fps: number) => {
  if (document.hidden || !document.hasFocus()) { easy = slow = 0; return; }
  rose++; const less = (by: number, floor: number) => { easy = slow = 0; if (rose < 20) wait0 = Math.min(90, wait0 * 2); /* it had come back too soon */ sharp = Math.max(floor, sharp * by); resize(); pauses?.say('less sharp', { fps, sharp: r2(sharp), place: sim.roomName(), at: [r2(sim.pos[0]), r2(sim.pos[2])] }); };
  if (fps >= 33 && fps < 50 && sharp > plenty() + .01) { if (++slow >= 3) less(.9, plenty()); return; }
  if (fps < 33) { easy = 0; if (++slow < 2) return; slow = 0; if (sharp > .55) less(.86, .52); else if (!lighter && fps < 28) { try { localStorage.setItem(KEY, 'yes'); } catch { /* private window */ } hint = 'This computer is working hard. Reload the page for a lighter picture.'; setTimeout(() => (hint = ''), 9000); } }
  else { slow = 0; if (fps > 56 && sharp < finest && ++easy >= wait0) { easy = rose = 0; sharp = Math.min(finest, sharp / .9); resize(); } }
};
const resize = () => { view.resize(innerWidth, innerHeight, Math.min(devicePixelRatio, quality === 'full' || phone ? 1.5 : 1) * sharp); lens(); }; addEventListener('resize', resize); resize();

// ---- the loop: the world always advances in sixtieths of a second
let last = performance.now(), owed = 0, shown = '', frames = 0, since = last, cpu = 0;
const short = (n: string) => n.split(' ')[0];
/** What can be done right now, as [key, action] pairs. */
const name = (n: string) => n.toLowerCase().replace(/^lady/, 'Lady');
/** What the second key does, where it does anything. */
const other = (): [string, string][] => { const o = sim.second(); return o ? [['F', o.label]] : []; };
const prompt = (): [string, string][] => {
  if (hint) return [['', hint]]; const h = sim.held, t = sim.target;
  if (sim.wade) return sim.wade.out ? [] : [['', 'Treading the grapes'], ['E', 'Climb out']];
  if (h) return h.mode === 'drag' ? [['E', `Let go of the ${name(h.item.def.name)}`]] : h.mode === 'carry' ? [...other(), ['E', 'Put down'], ['T', 'Throw']] : [];
  if (!t && sim.snack) return [['E', `Eat the ${sim.snack.kind}`], ['T', 'Throw it away']]; if (!t) return sim.burden ? [['', sim.burden.small ? 'Tip the grapes into the baskets by the lower wall' : sim.burden.kg > 0 ? 'Tip the grapes into the treading tank in the press room' : 'Take the empty basket back to the cart'], ['T', 'Set it down']] : other();
  if (t.kind === 'door') { const d = t.door, what = name(d.def.name); if (sim.barred(d)) return sim.shutOut(d) ? sim.knocked ? [['', 'Someone is coming to the door']] : [['E', `Knock at the ${what}`]] : [['E', `Lift the bar and open the ${what}`]]; return [['E', `${d.target ? 'Close' : 'Open'} the ${what}`]]; }
  if (t.kind === 'stand') return [['E', sim.lamps.burns(t.stand.room) ? 'Put out the lamps' : 'Light the lamps']];
  if (t.kind === 'person') return t.person.asleep ? [['', `${short(t.person.def.name)} is asleep`]] : [['E', `Talk to ${short(t.person.def.name)}`], ['', t.person.what]];
  if (t.kind === 'task') return [['E', t.task.label], ...(sim.burden ? [['T', 'Set the basket down'] as [string, string]] : [])];
  if (t.item.by) return [['', `${short(t.item.by.def.name)} is sitting there`]];
  return [['E', `${t.item.def.how === 'drag' ? 'Drag' : 'Pick up'} the ${name(t.item.def.name)}`], ...other()];
};
const press = (k: string) => { if (k === 'E') use = true; else if (k === 'F') also = true; else if (k === 'T') thrown = true; };
const showPrompt = (list: [string, string][]) => $('prompt').replaceChildren(...list.map(([k, text]) => { if (touch && k) { const b = document.createElement('button'); b.type = 'button'; b.textContent = text; b.onclick = () => press(k); return b; } const s = document.createElement('span'); if (k) { const b = document.createElement('kbd'); b.textContent = k; s.append(b); } s.append(text); return s; }));
/** Who can be heard: near enough, or nearer if a wall is in the way. */
const clear = (p: Person) => !view.house || view.house.sees(p.pos[0], p.pos[2]) && view.house.sees(sim.pos[0], sim.pos[2]);
sim.onSpeech = (who, line) => voices?.say(who, line.id);
let said = ''; const caption = () => {
  const on = captions ? sim.people.filter(p => p.speech && !p.gone && Math.hypot(p.pos[0] - sim.pos[0], p.pos[2] - sim.pos[2]) < (clear(p) ? 11 : 4)).sort((a, b) => +(b.speech!.to === 'visitor') - +(a.speech!.to === 'visitor')).slice(0, 2) : [], key = on.map(p => p.speech!.line.id).join(); if (key === said) return; said = key;
  $('say').replaceChildren(...on.map(p => { const q = document.createElement('p'), b = document.createElement('b'); b.textContent = `${short(p.def.name)}, ${p.def.role.replace(/^[A-Z](?=[a-z])/, c => c.toLowerCase())}${p.def.free ? '' : ', enslaved'}`; q.append(b, p.speech!.line.text); return q; }));
};
const sees = (x: number, z: number) => !view.house || view.house.sees(x, z), dogSeen = () => { const w = sim.creatures?.watch; return w && view.herd && Math.hypot(w.dog.x - sim.pos[0], w.dog.z - sim.pos[2]) < 40 ? view.herd.barks : null; };
let kept = performance.now(), offered = '';
/** On the computer the villa is built on: which pictures came late, and why. */
const pauses = import.meta.env.DEV ? new Pauses() : null; let worked = 0, thought = 0;
const loop = () => {
  const now = performance.now(), gone = now - last, dt = Math.min(.1, gone / 1000); last = now;
  if (pauses) { if (!walking || testing || review?.open || !document.hasFocus()) pauses.rest(); pauses.see(gone, view.counts(), () => ({ work: Math.round(worked), world: Math.round(thought), place: sim.roomName(), at: [r2(sim.pos[0]), r2(sim.pos[2])], yaw: r2(yaw), hours: r2(sim.hours), sharp: r2(sharp) })); thought = 0; }
  if (walking) {
    input.forward = input.strafe = 0; for (const k of keys) { const m = MOVE[k]; if (m) { input.forward += m[0]; input.strafe += m[1]; } }
    if (keys.has('ArrowLeft')) yaw -= 1.9 * dt; if (keys.has('ArrowRight')) yaw += 1.9 * dt;
    if (keys.has('BracketRight')) sim.hours = (sim.hours + dt * 1.6) % 24; if (keys.has('BracketLeft')) sim.hours = (sim.hours - dt * 1.6 + 24) % 24;
    input.run = keys.has('ShiftLeft') || keys.has('ShiftRight'); input.spin = (keys.has('KeyR') ? 1 : 0) - (keys.has('KeyQ') ? 1 : 0); input.yaw = yaw; input.pitch = pitch; if (touch) { input.forward += touch.stick.forward; input.strafe += touch.stick.strafe; input.run ||= touch.stick.run; }
    if (tap) { const [ty, tp] = toward(tap); tap = null; Object.assign(tapped, input, { yaw: ty, pitch: tp, use: true, also: false, throwIt: false }); if (!sim.held && !sim.wade) { sim.step(tapped); owed -= DT; } }
    owed += dt; const c = performance.now(); while (owed >= DT) { owed -= DT; input.use = use; input.also = also; input.throwIt = thrown; use = also = thrown = false; sim.step(input); } thought = performance.now() - c; cpu += thought;
    caption(); ears.update(sim, sim.indoors ? .2 : .02); voices?.update(sim, clear); sounds?.update(sim, dt, sees, dogSeen()); const offer = notes.update(sim, dt); if (offered !== offer) { offered = offer; $('ask').hidden = !offer || !!notes.opened; $('ask').lastElementChild!.textContent = offer; } if (now - kept > 8000) { kept = now; keep(); }
    const list = prompt(), text = list.join(), at = sim.roomName(), h = Math.floor(sim.hours), clock = `${romanHour(world.sky, sim.hours)}, ${h}:${String(Math.floor(sim.hours % 1 * 60)).padStart(2, '0')}`;
    if (shown !== text + at + clock) { shown = text + at + clock; showPrompt(list); $('place').textContent = at; $('clock').textContent = clock; if (document.activeElement !== hours) hours.value = String(sim.hours); }
  }
  view.draw(dt); worked = performance.now() - now; frames++; if (snap) { snap = false; if (walking) shoot(); } // the picture can only be read right after it is drawn
  if (now - since > 1000) { const i = view.renderer.info.render as unknown as { drawCalls: number; triangles: number }; Object.assign(perf, { fps: Math.round(frames * 1000 / (now - since)), simMs: +(cpu / frames).toFixed(2), draws: i.drawCalls, triangles: i.triangles, backend: view.backend, sharp: +sharp.toFixed(2) }); if (walking) keepUp(perf.fps); $('perf').textContent = `${perf.fps} frames a second\n${perf.simMs} ms world, ${perf.draws} draws, ${(perf.triangles / 1e6).toFixed(2)} M triangles\n${perf.backend}`; frames = 0; cpu = 0; since = now; }
};
view.renderer.setAnimationLoop(loop);

// ---- the speed test: a full household, seventeen places, no waiting for the screen
const cell = (tag: string, text: string) => { const e = document.createElement(tag); e.textContent = text; return e; };
async function testSpeed(seconds = 3) {
  const out = $('speedout'), button = $<HTMLButtonElement>('speed'), was = { pos: [...sim.pos] as [number, number, number], yaw: sim.yaw }; button.disabled = walk.disabled = true; sharp = finest; testing = true; resize(); out.hidden = false; out.replaceChildren(cell('p', 'Bringing in ten people, thirty objects and forty trees…')); view.renderer.setAnimationLoop(null);
  try {
    await view.fill(true); /* the first visit to a place still fetches and prepares things, which is not what is being measured */ await speedTest(sim, view, t => out.replaceChildren(cell('p', `Getting ready, ${t}`)), .4); const list = await speedTest(sim, view, t => out.replaceChildren(cell('p', `Testing ${t}`)), seconds), low = Math.min(...list.map(r => r.middle)), worst = list.find(r => r.middle === low)!, table = document.createElement('table'), head = document.createElement('tr'); head.append(cell('th', 'Place'), cell('th', 'Usual'), cell('th', 'Slowest')); table.append(head, ...list.map(r => { const tr = document.createElement('tr'); tr.append(cell('td', r.place), cell('td', r.middle.toFixed(0)), cell('td', r.slow.toFixed(0))); return tr; }));
    out.replaceChildren(cell('p', `${low >= 60 ? 'Very smooth' : low >= 30 ? 'Smooth enough' : 'Too slow'} on this computer: at least ${low.toFixed(0)} pictures a second everywhere, against a goal of 30.`), table, cell('small', `Pictures a second with ten people, thirty objects and forty trees. Work per picture at the slowest place: ${worst.processor.toFixed(1)} ms for the processor${worst.chip === null ? '' : `, ${worst.chip.toFixed(1)} ms for the graphics chip`}. ${machine(view)}.`)); return list;
  } finally { await view.fill(false); goTo(was.pos, was.yaw); testing = false; button.disabled = walk.disabled = false; last = performance.now(); view.renderer.setAnimationLoop(loop); }
}
$('speed').onclick = () => void testSpeed();
const perf = { sharp: 1, fps: 0, simMs: 0, draws: 0, triangles: 0, backend: '', loadMs: Math.round(performance.now() - t0) };
if (back && sim.pos[0] > 55 && sim.pos[0] < 125 && sim.pos[2] > 25 && sim.pos[2] < 85) await view.hero?.indoors(sim.hours); // whoever left off in the house waits for its pictures
if (touch) $('where').textContent = 'Choose a place, or tap anywhere on the map to stand there.';
if (back) { yaw = sim.yaw; status.textContent = `You left off in the ${sim.roomName().toLowerCase()}, at the ${romanHour(world.sky, sim.hours).toLowerCase()}`; }
if (import.meta.env.DEV) { const v = { sim, view, voices, sounds, ears, notes, perf, enter, leave, testSpeed, look: (y: number, p = 0) => { yaw = y; pitch = p; }, goTo }; const { helpers } = await import('./dev.ts'); Object.assign(window, { villa: { ...v, ...helpers(v) } }); }
/** Everything is brought in, and drawn once, before anyone sets off: after that nothing has to be made ready on the way. Whoever has a slow connection may go in after a while, and the farthest rooms follow. */
const patience = phone ? 120 : 300; let tries = 0, seen = frames; // tenths of a second in which pictures were drawn: a page in the background waits as long as it takes
 await new Promise<void>(done => { const look = () => { const k = phone ? view.near : view.share; if (k >= 1 && !view.waiting || tries > patience) return done(); if (frames !== seen) tries++; seen = frames; setTimeout(look, 100); }; look(); });
bar.hidden = true; label(back ? 'Keep walking' : 'Walk in'); walk.disabled = $<HTMLButtonElement>('speed').disabled = false; menu.classList.add('ready');
