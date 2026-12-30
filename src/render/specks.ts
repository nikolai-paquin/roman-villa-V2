import * as THREE from 'three/webgpu';
import { Fn, attribute, float, mix, normalLocal, positionGeometry, positionWorld, step, varying, vec3 } from 'three/tsl';
import type { CreaturesDef } from '../engine/creatures.ts';
import type { Vec3 } from '../engine/schema.ts';
import { SPECK, SPECKS, specks } from '../engine/birds.ts';
import { shade, type AnimalLight } from './animals.ts';

type N = any; // eslint-disable-line @typescript-eslint/no-explicit-any

/** What is in the air too far or too small for a body of its own: the starlings at dusk, crows and swallows over the fields, bees at the hives and the roses. All in one mesh. */
export class Specks {
  readonly mesh: THREE.Mesh; private readonly def: CreaturesDef; private readonly data: THREE.InstancedInterleavedBuffer; private readonly geometry: THREE.InstancedBufferGeometry;
  constructor(def: CreaturesDef, light: AnimalLight) {
    this.def = def; const g = this.geometry = new THREE.InstancedBufferGeometry(), at: number[] = [], id: number[] = [], up: number[] = [], add = (...p: Vec3[]) => { const o = at.length / 3; for (const q of p) { at.push(...q); up.push(0, 1, 0); } for (let i = 1; i < p.length - 1; i++) id.push(o, o + i, o + i + 1); };
    // span 1 from tip to tip: a slim body, a short tail, and two wings of two triangles each
    add([.33, 0, 0], [.1, .045, 0], [-.3, .012, 0], [.08, -.055, 0]); add([.33, 0, 0], [.1, 0, .05], [-.32, 0, .035], [-.32, 0, -.035], [.1, 0, -.05]); for (const s of [-1, 1]) add([.14, 0, s * .03], [.12, 0, s * .24], [-.06, 0, s * .5], [-.06, 0, s * .22], [-.08, 0, s * .03]);
    g.setAttribute('position', new THREE.Float32BufferAttribute(at, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(up, 3)); g.setIndex(id); this.data = new THREE.InstancedInterleavedBuffer(new Float32Array(SPECKS * SPECK), SPECK, 1); this.data.setUsage(THREE.DynamicDrawUsage); g.setAttribute('spot', new THREE.InterleavedBufferAttribute(this.data, 4, 0)); g.setAttribute('way', new THREE.InterleavedBufferAttribute(this.data, 4, 4)); g.instanceCount = 0;
    const m = new THREE.MeshStandardNodeMaterial({ roughness: .8, metalness: 0, side: THREE.DoubleSide }), spot = (attribute as N)('spot', 'vec4') as N, way = (attribute as N)('way', 'vec4') as N, kind = way.w as N, bee = (step as N)(2.5, kind) as N, swallow = (step as N)(1.5, kind).mul((float as N)(1).sub(bee)) as N;
    m.positionNode = (Fn as N)(() => {
      const p = (positionGeometry as N).toVar(), out = p.z.abs() as N, beat = way.y.mul(Math.PI * 2).sin() as N, lift = beat.mul(.95).add(.12).mul((float as N)(1).sub(bee)) as N; p.x.assign(p.x.sub(out.mul(out).mul(swallow).mul(.7)).mul(bee.mul(.5).add(1))); // a swallow's wings are swept back
      const y = p.y.mul(bee.mul(3.2).add(1)).add(out.mul(lift.sin())) as N, z = p.z.mul((mix as N)(lift.cos(), .55, bee)) as N, cp = way.z.cos() as N, sp = way.z.sin() as N, cy = way.x.cos() as N, sy = way.x.sin() as N, f = p.x.mul(cp).sub(y.mul(sp)) as N, h = p.x.mul(sp).add(y.mul(cp)) as N;
      (normalLocal as N).assign((vec3 as N)(0, 1, 0)); return (vec3 as N)(f.mul(cy).sub(z.mul(sy)), h, f.mul(sy).add(z.mul(cy))).mul(spot.w).add(spot.xyz);
    })();
    const tint = (varying as N)((mix as N)((mix as N)((vec3 as N)(.022, .021, .024), (vec3 as N)(.02, .028, .05), swallow), (vec3 as N)(.23, .12, .035), bee)); m.colorNode = tint; m.name = 'specks'; light.movable(m, .15, .3); m.lightMapNode = (m.lightMapNode as N).mul(shade.land(positionWorld)); this.mesh = new THREE.Mesh(g, m); this.mesh.name = 'specks'; this.mesh.frustumCulled = false; this.mesh.visible = false; this.mesh.matrixAutoUpdate = false; this.mesh.layers.set(1);
  }
  private readonly eye: Vec3 = [0, 0, 0];
  update(hours: number, eye: THREE.Vector3) { this.eye[0] = eye.x; this.eye[1] = eye.y; this.eye[2] = eye.z; const n = specks(this.def, hours, this.eye, this.data.array as Float32Array); this.mesh.visible = n > 0; this.geometry.instanceCount = n; if (n) this.data.needsUpdate = true; }
}
