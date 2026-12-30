import * as THREE from 'three/webgpu';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { ease } from './ease.ts';
import { home } from '../home.ts';

const NOTHING = new Uint8Array(0);
/** Once the graphics chip has a picture, the page's own copy of it is let go. Without this every picture is kept twice. */
export function once<T extends THREE.Texture>(t: T): T {
  t.onUpdate = () => { t.onUpdate = null; t.mipmaps = (t.mipmaps ?? []).map(m => ({ ...(m as object), data: NOTHING })) as never; }; return t; // a new list: a copy of the picture made earlier still needs the old one
}
let one: KTX2Loader | null = null;
/** The one unpacker of compressed pictures. Each has its own workers, and each worker its own memory, so everybody shares it. */
export function pictures(renderer: THREE.WebGPURenderer): KTX2Loader {
  if (one) return one; const k = new KTX2Loader().setTranscoderPath(home + '/basis/').setWorkerLimit(ease.phone ? 2 : 4); k.detectSupport(renderer as never);
  const load = k.load.bind(k); k.load = ((url: string, done?: (t: THREE.CompressedTexture) => void, ...rest: []) => load(url, t => done?.(once(t as never)), ...rest)) as never; return one = k;
}
