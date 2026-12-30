for (let i = 0; i < 300 && villa.view.share < 1; i++) await new Promise(r => setTimeout(r, 100)); await new Promise(r => setTimeout(r, 1500));
const v = villa.view, sim = villa.sim, H = 700; villa.enter(); villa.hide(); sim.setHours(9.6); sim.step = () => {}; document.getElementById('hud').style.opacity = 0;
Object.defineProperty(sim, 'eye', { get: () => [95, H, 56], configurable: true }); Object.defineProperty(sim, 'look', { get: () => [0, -1, 0], configurable: true }); v.camera.up.set(0, 0, -1); v.scene.fogNode = null;
const all = new Set(v.house.zones.flatMap(z => [...z.rooms]).concat(['entry', 'atrium', 'tablinum', 'peristyle', 'loggia', 'lightcourt', 'hall', 'terrace', 'stairs'])); v.house.look = () => new Set(all); v.house.inSlice = () => true; v.house.sees = () => true;
v.land.flora.level = () => 1; v.land.flora.hidden = () => false; v.land.flora.jump?.();
const c = v.camera, zoom = 25, tan = 56 / H * zoom; c.fov = 2 * Math.atan(tan) * 180 / Math.PI; c.zoom = zoom; c.aspect = 190 / 112;
window.__cut = 30; window.__exp = .6; const pr = v.pipeline.render.bind(v.pipeline); v.pipeline.render = () => { v.renderer.toneMappingExposure = window.__exp; v.look.white.value.set(1, 1, 1); pr(); };
const sh = v.sun.shadow; sh.camera.far = 760; window.__set = async (cut, exp) => { c.near = H - cut; c.far = H + 30; c.updateProjectionMatrix(); window.__exp = exp; await villa.beat(5); }; await window.__set(30, .6);
return JSON.stringify({ fov: c.fov, exp: v.adapted, rooms: all.size });
