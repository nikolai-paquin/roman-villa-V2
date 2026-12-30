import type * as THREE from 'three/webgpu';
import { SunLightNode } from 'three/addons/lights/SunLightNode.js';
import { SunShadowNode } from 'three/addons/lights/SunShadowNode.js';
import { If, float, mix, normalWorld, positionView, reference, renderGroup, shadowPositionWorld, smoothstep, uniform, vec4 } from 'three/tsl';

/* eslint-disable @typescript-eslint/no-explicit-any */
type N = any;

/** The values of one band of the sun's shadow, asked for afresh with every picture. Kept outside the class on purpose: a callback made next to a `builder` keeps that builder alive. */
const band = (shadow: N, i: number): { turn: N; span: N } => ({ turn: (uniform as N)('mat4').setGroup(renderGroup).onRenderUpdate(() => shadow.getMatrix(i)), span: (uniform as N)('vec4').setGroup(renderGroup).onRenderUpdate(() => shadow._cascadeData[i]) });

/**
 * three.js r188's sun shadow, with one fault put right. The original makes its two values anew for every surface, inside a function
 * that also holds the workshop in which the surface's program was put together (the "node builder"), so none of those workshops, up to a
 * megabyte each, was ever thrown away. Here all surfaces share one pair of values for each band. The picture is the same.
 */
class LeanShadow extends (SunShadowNode as N) {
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
}

/** The sun, casting its shadow through the version above. */
export class LeanSunNode extends (SunLightNode as N) {
  static get type() { return 'LeanSunNode'; }
  setupShadowNode() { return new (LeanShadow as N)((this as N).light as THREE.Light); }
}
