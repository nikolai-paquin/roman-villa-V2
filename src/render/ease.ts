import { Object3D } from 'three/webgpu';

/** A hidden thing need not work out where all its parts are. It does so again as soon as it is shown. */
export function idleWhenHidden<T extends Object3D>(o: T): T { o.updateMatrixWorld = function (this: Object3D, force?: boolean) { if (this.visible) Object3D.prototype.updateMatrixWorld.call(this, force); }; return o; }

/** What a phone is spared, and what a strong computer is given on top. Set once, before anything loads. */
export const ease = { phone: false, /** Full detail of things reaches further. */ rich: false, /** People are drawn in full up to so many metres away. */ people: 18, /** How much further than usual a room keeps its own fine shadows. */ shade: 1 };
