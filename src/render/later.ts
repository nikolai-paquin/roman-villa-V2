import type * as THREE from 'three/webgpu';

interface Drawn { material: { isShadowPassMaterial?: boolean }; scene: unknown; camera: unknown }
interface Programs { getForRender(o: Drawn, promises?: Promise<unknown>[] | null): unknown }

/**
 * The programs that draw things, made ready in the background while somebody walks.
 * three.js makes a program in the very picture that needs it first, and that picture waits: 50 to 130 ms for each on a first visit, and a
 * piece of the house that has just come in may bring four shadows at once. Here the new thing, or its shadow, is left out of a few pictures
 * instead. Nearly everything is made ready ahead of being shown, so it is only ever a shadow or something small, like the watchdog's chain.
 * Behind the menu all is drawn at once as before, and so is whatever is drawn only once and must be whole: the sky, and every reflection.
 */
export class Later {
  private readonly coming = new Set<Promise<unknown>>();
  constructor(renderer: THREE.WebGPURenderer, scene: THREE.Scene, eye: THREE.Camera, walking: () => boolean) {
    const programs = (renderer as unknown as { _pipelines: Programs })._pipelines, own = programs.getForRender.bind(programs), asked: Promise<unknown>[] = [];
    programs.getForRender = (o, promises = null) => {
      if (promises || o.scene !== scene || !(o.material.isShadowPassMaterial || o.camera === eye) || !walking()) return own(o, promises);
      const p = own(o, asked); for (const q of asked.splice(0)) { this.coming.add(q); void q.finally(() => this.coming.delete(q)); } return p;
    };
  }
  /** All that have been asked for so far are ready. */ async all() { await Promise.allSettled([...this.coming]); }
}
