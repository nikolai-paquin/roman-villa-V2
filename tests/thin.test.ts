import test from 'node:test'; import assert from 'node:assert/strict';
import * as THREE from 'three/webgpu';
import { Thin } from '../src/render/thin.ts';

const LAYER = 3, mat = new THREE.MeshBasicMaterial(), box = () => new THREE.BoxGeometry(.4, .4, .4);
/** Walks up to a thing from sixty metres away, and past it. */
const walk = (scene: THREE.Scene, to: THREE.Vector3, each: (d: number) => void) => { const t = new Thin(LAYER), eye = new THREE.Vector3(); let now = 0; for (let d = 60; d > -20; d -= .5) { eye.set(to.x + d, 1.7, to.z); for (let i = 0; i < 14; i++) t.update(scene, eye, now += 16); each(Math.abs(d)); } };

test('a small thing is whole close by, and out of the dear drawings only far away', () => {
  const scene = new THREE.Scene(), m = new THREE.Mesh(box(), mat); m.position.set(30, 0, 5); scene.add(m); scene.updateMatrixWorld(true); const seen = new Set<number>(); walk(scene, m.position, d => { seen.add(m.layers.mask); if (d < 8) assert.equal(m.layers.mask, 1, `hidden at ${d} m`); }); assert.ok(seen.size > 1, 'it never changes');
});
test('herds and swarms, whose shape does not say where they are, are never touched', () => {
  const scene = new THREE.Scene(), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', box().getAttribute('position')); g.setAttribute('row', new THREE.InstancedBufferAttribute(new Float32Array(4), 1)); g.instanceCount = 4; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(-300, 0, 0), .5);
  const herd = new THREE.Mesh(g, mat), swarm = new THREE.InstancedMesh(box(), mat, 8), nothing = new THREE.Mesh(box(), mat); swarm.frustumCulled = false; nothing.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 0); scene.add(herd, swarm, nothing); scene.updateMatrixWorld(true);
  walk(scene, new THREE.Vector3(30, 0, 5), d => { for (const [o, n] of [[herd, 'the herd'], [swarm, 'the swarm'], [nothing, 'an empty shape']] as const) assert.equal(o.layers.mask, 1, `${n} is hidden at ${d} m`); });
});
