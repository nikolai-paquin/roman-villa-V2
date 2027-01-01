import test from 'node:test'; import assert from 'node:assert/strict'; import * as THREE from 'three/webgpu';
import { Veil, dots, squares, thinned } from '../src/render/veil.ts'; import { Horizon } from '../src/engine/sight.ts'; import { makeSim } from './setup.ts';

const faces = (g: THREE.BufferGeometry) => g.index!.count / 3, mesh = (x: number, y: number, z: number, s = 1) => { const m = new THREE.Mesh(new THREE.BoxGeometry(s, s, s)); m.position.set(x, y, z); m.updateMatrixWorld(true); return m; };
test('a large shape cut into squares keeps every face, once', () => {
  const g = new THREE.PlaneGeometry(60, 40, 60, 40); g.rotateX(-Math.PI / 2); const cut = squares(g, 9, 30); assert.ok(cut.length > 8); assert.equal(cut.reduce((n, q) => n + faces(q), 0), faces(g));
  for (const q of cut) { const s = q.boundingBox!.getSize(new THREE.Vector3()); if (faces(q) > 200) assert.ok(s.x < 12 && s.z < 12, `a piece of ${s.x} by ${s.z}`); }
});
test('a lighter bush keeps its dark heart as it is and enlarges only leaves', () => {
  const at: number[] = [], ix: number[] = []; const quad = (x: number, y: number, z: number, r: number) => { const n = at.length / 3; at.push(x - r, y, z, x + r, y, z, x, y + r, z); ix.push(n, n + 1, n + 2); }; quad(0, 0, 0, 3); for (let i = 0; i < 90; i++) quad(Math.cos(i) * 2, i / 50, Math.sin(i) * 2, .05);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(at, 3)); g.setIndex(ix); const f = thinned(g, 3, 2), width = (t: number) => { const i = f.index!, p = f.attributes.position; return Math.abs(p.getX(i.getX(t * 3)) - p.getX(i.getX(t * 3 + 1))); }, all = Array.from({ length: faces(f) }, (_, t) => width(t));
  assert.ok(faces(f) >= 30 && faces(f) <= 32, `${faces(f)} faces`); assert.ok(Math.abs(Math.max(...all) - 6) < 1e-4); assert.ok(Math.abs(Math.min(...all) - .2) < 1e-4);
});
test('what stands behind the house is left out, and what can be seen or soon could be is not', async () => {
  const sim = await makeSim(), built = sim.built.find(b => b.complex.id === 'villa')!, veil = new Veil(new Horizon(built)), far = mesh(125, .5, 45), near = mesh(30, .5, 62), close = mesh(23, .5, 55); // the garden behind the house, the yard before it
  assert.ok(dots(far).length >= 18); const eye = new THREE.Vector3(20, 1.6, 50); for (const o of [far, near, close]) assert.equal(veil.hidden(o), false, 'not yet known: drawn'); for (let i = 0; i < 20; i++) veil.step(eye, 50);
  assert.equal(veil.hidden(far), true); assert.equal(veil.hidden(close), false); eye.set(122, 1.6, 45); for (let i = 0; i < 20; i++) veil.step(eye, 50); /* each step stops when its time is up, which a busy computer may use for something else */ assert.equal(veil.hidden(far), false, 'seen from the garden itself');
});
