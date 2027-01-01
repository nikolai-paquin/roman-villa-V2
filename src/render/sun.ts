import * as THREE from 'three/webgpu';
import { SunLightNode } from 'three/addons/lights/SunLightNode.js';
import { SunShadowNode } from 'three/addons/lights/SunShadowNode.js';
import { If, float, mix, normalWorld, positionGeometry, positionView, reference, renderGroup, shadowPositionWorld, smoothstep, uniform, vec4 } from 'three/tsl';

/* eslint-disable @typescript-eslint/no-explicit-any */
type N = any;

/** The values of one band of the sun's shadow, asked for afresh with every picture. Kept outside the class on purpose: a callback made next to a `builder` keeps that builder alive. */
const band = (shadow: N, i: number): { turn: N; span: N } => ({ turn: (uniform as N)('mat4').setGroup(renderGroup).onRenderUpdate(() => shadow.getMatrix(i)), span: (uniform as N)('vec4').setGroup(renderGroup).onRenderUpdate(() => shadow._cascadeData[i]) });

/**
 * three.js r188's sun shadow, with one fault put right. The original makes its two values anew for every surface, inside a function
 * that also holds the workshop in which the surface's program was put together (the "node builder"), so none of those workshops, up to a
 * megabyte each, was ever thrown away. Here all surfaces share one pair of values for each band. The picture is the same.
 */
export class LeanShadow extends (SunShadowNode as N) {
  static get type() { return 'LeanShadow'; }
  private bands: { turn: N; span: N }[] | null = null;
  _setupCascades(builder: N, filterFn: N) {
    builder.observer.hasNode = true; const self = this as N, { shadow, shadowMap } = self, count = shadow.getViewportCount(), bands = this.bands ??= Array.from({ length: count }, (_, i) => band(shadow, i));
    const strength = (reference as N)('intensity', 'float', shadow).setGroup(renderGroup), lift = (reference as N)('normalBias', 'float', shadow).setGroup(renderGroup);
    const at = (vec4 as N)((shadowPositionWorld as N).add((normalWorld as N).mul(lift)), 1).toVar(), deep = (positionView as N).z.negate().toVar(), lit = (float as N)(1).toVar('shadowValue');
    for (let i = count - 1; i >= 0; i--) { const { turn, span } = bands[i]; If(deep.greaterThanEqual(span.x).and(deep.lessThan(span.y)), () => {
      const shadowCoord = self.setupShadowCoord(builder, turn.mul(at)), here = self.setupShadowFilter(builder, { filterFn, shadowTexture: shadowMap.texture, depthTexture: shadowMap.depthTexture, shadowCoord, shadow: self._filterShadow, depthLayer: self.depthLayer });
      lit.assign((mix as N)(here, lit, (smoothstep as N)(span.z, span.y, deep))); }); }
    return (mix as N)(1, lit, strength);
  }

  // ---- when each band is drawn anew
  /** What a band was last drawn for: its middle as the sun sees it, how wide it is, the sun's place, and when. */
  private readonly had: { x: number; y: number; z: number; r: number; sun: THREE.Vector3; at: number; turn: THREE.Matrix4; frustum: THREE.Frustum; eye: THREE.OrthographicCamera }[] = []; private step = 0; private wipe: { scene: THREE.Scene; eye: THREE.Camera } | null = null;
  /** Makes one tile of the picture empty again. WebGPU can only empty a whole picture at once, so a sheet at the far end is drawn over the tile. */
  private clear(renderer: N) {
    if (!this.wipe) { const m = new THREE.NodeMaterial() as N, q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m), scene = new THREE.Scene(); m.vertexNode = (vec4 as N)((positionGeometry as N).xy, renderer.reversedDepthBuffer ? 0 : 1, 1); m.colorNode = (vec4 as N)(0, 0, 0, 1); m.isShadowPassMaterial = true; m.depthFunc = THREE.AlwaysDepth; m.side = THREE.DoubleSide; m.fog = m.lights = false; m.blending = THREE.NoBlending; q.frustumCulled = false; scene.add(q); this.wipe = { scene, eye: new THREE.OrthographicCamera() }; }
    const f = renderer.getRenderObjectFunction(); renderer.setRenderObjectFunction(null); renderer.render(this.wipe.scene, this.wipe.eye); renderer.setRenderObjectFunction(f);
  }
  /** three.js draws both bands for every picture. Here each is drawn a little wider than it need be, and stays good while the view stays within it: the near one, where people walk, is drawn every second picture, the far one, where only walls and trees cast, twice a second or when the view has turned or walked out of it. */
  renderShadow(frame: N) {
    const self = this as N, { shadow, shadowMap, light } = self, { renderer, scene, camera } = frame, n = shadow.getViewportCount() as number, old = this.had, now = performance.now(), all = shadow.needsUpdate || old.length < n || !LeanShadow.sparing; this.step++;
    shadow.updateMatrices(light, camera); const w = shadow.mapSize.width, h = shadow.mapSize.height, size = shadow.getFrameExtents(), W = w * size.x, H = h * size.y, fresh = shadowMap.width !== W || shadowMap.height !== H; shadowMap.setSize(W, H); self._atlasSize.set(W, H);
    const sun = new THREE.Vector3().setFromMatrixPosition(light.matrixWorld).normalize(), draw: number[] = [];
    for (let i = 0; i < n; i++) {
      const eye = shadow.getCamera(i) as THREE.OrthographicCamera, tight = eye.right, spare = tight * (i ? .1 : .055), b = old[i], c = b ? eye.position.clone().applyMatrix4(b.eye.matrixWorldInverse) : null; // where the new middle lies in the old picture
      const good = !!b && !all && !fresh && b.sun.dot(sun) > 1 - (i ? 4e-6 : 1.5e-6) && Math.hypot(c!.x, c!.y) + tight <= b.r + .01 && Math.abs(c!.z) < 40, due = i ? now - b?.at > 480 && draw.length === 0 : this.step % 2 === 0;
      if (good && !due) { const sees = eye.layers.mask; eye.copy(b.eye, false); eye.layers.mask = sees; (eye as N)._reversedDepth = (b.eye as N)._reversedDepth; eye.coordinateSystem = b.eye.coordinateSystem; shadow.getMatrix(i).copy(b.turn); shadow.getFrustum(i).copy(b.frustum); continue; }
      const R = tight + spare, grain = 2 * R / (w * shadow.getViewport(i).z), q = eye.quaternion, x = new THREE.Vector3(1, 0, 0).applyQuaternion(q), y = new THREE.Vector3(0, 1, 0).applyQuaternion(q), px = eye.position.dot(x), py = eye.position.dot(y); eye.position.addScaledVector(x, Math.round(px / grain) * grain - px).addScaledVector(y, Math.round(py / grain) * grain - py); // on its own grid again, or edges would crawl
      eye.left = eye.bottom = -R; eye.right = eye.top = R; eye.far += 40; eye.updateProjectionMatrix(); eye.updateMatrixWorld(); shadow._updateMatrix(eye, shadow.getMatrix(i), shadow.getFrustum(i), shadow.getViewport(i)); draw.push(i);
      const keep = b ?? (old[i] = { x: 0, y: 0, z: 0, r: 0, sun: new THREE.Vector3(), at: 0, turn: new THREE.Matrix4(), frustum: new THREE.Frustum(), eye: new THREE.OrthographicCamera() }); keep.r = R; keep.sun.copy(sun); keep.at = now; keep.turn.copy(shadow.getMatrix(i)); keep.frustum.copy(shadow.getFrustum(i)); keep.eye.copy(eye, false); keep.eye.coordinateSystem = eye.coordinateSystem; (keep.eye as N)._reversedDepth = (eye as N)._reversedDepth; keep.eye.matrixWorldInverse.copy(eye.matrixWorldInverse);
    }
    LeanShadow.drawn = draw.length; if (!draw.length) return; const was = scene.name; scene.name = `Shadow Map / ${light.name || 'ID ' + light.id}`; renderer.autoClear = false; if (draw.length === n) renderer.clear();
    for (const i of draw) { const v = shadow.getViewport(i); shadowMap.viewport.set(w * v.x, shadowMap.height - h * (v.y + v.w), w * v.z, h * v.w); if (draw.length < n) this.clear(renderer); renderer.render(scene, shadow.getCamera(i)); }
    scene.name = was;
  }
  /** Off, every band is drawn for every picture, for comparing. */ static sparing = true; static drawn = 0;
}

/** The sun, casting its shadow through the version above. */
export class LeanSunNode extends (SunLightNode as N) {
  static get type() { return 'LeanSunNode'; }
  setupShadowNode() { return new (LeanShadow as N)((this as N).light as THREE.Light); }
}
