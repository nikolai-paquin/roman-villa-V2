import * as THREE from 'three/webgpu';

interface Entry { o: THREE.Mesh; /** The layers it belongs on. */ full: number; /** Its size, and where its middle is. */ r: number; mid: THREE.Vector3; thin: boolean; gone: boolean; /** Ironwork and the like, on something else. */ trim: boolean }
/** Spares small things in the distance the two dearer drawings: the one that looks for shade in corners and the one for the sun's shadow. A stool forty strides away is a few dots across, and neither would show. They stay in the picture itself, until they are no more than a speck. */
export class Thin {
  private readonly list: Entry[] = []; private readonly known = new WeakSet<THREE.Object3D>(); private at = 0; private last = -1e9; private readonly p = new THREE.Vector3(); private readonly was = new THREE.Vector3(1e9, 0, 0);
  private readonly layer: number; constructor(layer: number) { this.layer = 1 << layer; }
  /** Takes in whatever has come into the world since. */
  private gather(scene: THREE.Scene) {
    scene.traverse(o => {
      const m = o as THREE.SkinnedMesh & THREE.InstancedMesh; if (!m.isMesh || this.known.has(o) || o.layers.mask !== 1 && o.layers.mask !== 2) return; this.known.add(o); if (!m.geometry.attributes.position || (m.geometry as THREE.InstancedBufferGeometry).isInstancedBufferGeometry || !m.frustumCulled) return; // herds and swarms are drawn from bones and lists of their own: where their shape lies says nothing about where they are
      if (m.isSkinnedMesh) { this.list.push({ o: m, full: o.layers.mask, r: .9, mid: new THREE.Vector3(), thin: false, gone: false, trim: false }); return; }
      const s = m.isInstancedMesh ? (m.boundingSphere ?? (m.computeBoundingSphere(), m.boundingSphere)) : (m.geometry.boundingSphere ?? (m.geometry.computeBoundingSphere(), m.geometry.boundingSphere)); if (!s || !(s.radius > 0 && s.radius < 3)) return; // walls and floors stay as they are
      this.list.push({ o: m, full: o.layers.mask, r: s.radius * m.matrixWorld.getMaxScaleOnAxis() || s.radius, mid: s.center.clone(), thin: false, gone: false, trim: !!o.userData.trim });
    });
  }
  update(scene: THREE.Scene, eye: THREE.Vector3, now: number) {
    if (now - this.last > 5000) { this.last = now; this.gather(scene); } const all = eye.distanceTo(this.was) > 3, n = all ? this.list.length : Math.ceil(this.list.length / 12); this.was.copy(eye);
    for (let i = 0; i < n && this.list.length; i++) {
      const e = this.list[this.at = (this.at + 1) % this.list.length], { o } = e, mask = o.layers.mask; if (mask === this.layer) { e.thin = true; e.gone = false; } else if (mask === e.full) e.thin = e.gone = false; else if (!(e.gone && !mask)) continue; // put away or being made ready
      const s = o as THREE.SkinnedMesh; if (s.isSkinnedMesh) this.p.setFromMatrixPosition(s.skeleton.bones[0].matrixWorld); else this.p.copy(e.mid).applyMatrix4(o.matrixWorld);
      const d = this.p.distanceTo(eye), far = d > Math.max(10, e.r * 40) * (e.thin ? .92 : 1), gone = d > (e.trim ? 16 : Math.max(12, e.r * 330)) * (e.gone ? .92 : 1); e.thin = far; e.gone = gone; o.layers.mask = gone ? 0 : far ? this.layer : e.full;
    }
  }
  /** For a picture taken from somewhere else everything is itself again. Gives back how to undo that. */
  lift(): () => void { const up = this.list.filter(e => e.thin && e.o.layers.mask === this.layer); for (const e of up) e.o.layers.mask = e.full; return () => { for (const e of up) e.o.layers.mask = this.layer; }; }
}
