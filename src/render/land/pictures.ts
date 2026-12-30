import * as THREE from 'three/webgpu';
import { once } from '../ktx.ts';
import type { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
/** Several pictures of one size bound together as one, because a surface may only hold sixteen. */
export async function stack(loader: KTX2Loader, urls: string[], sharp = 8): Promise<THREE.CompressedArrayTexture> {
  const all = await Promise.all(urls.map(u => loader.loadAsync(u))) as THREE.CompressedTexture[], a = all[0], maps = a.mipmaps!.map((m, l) => { const parts = all.map(t => t.mipmaps![l].data as unknown as Uint8Array), out = new Uint8Array(parts.reduce((n, p) => n + p.byteLength, 0)); let o = 0; for (const p of parts) { out.set(new Uint8Array(p.buffer, p.byteOffset, p.byteLength), o); o += p.byteLength; } return { data: out, width: m.width, height: m.height }; });
  const t = new (THREE.CompressedArrayTexture as unknown as new (...a: unknown[]) => THREE.CompressedArrayTexture)(maps, a.image.width, a.image.height, all.length, a.format, a.type); t.colorSpace = a.colorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = sharp; t.needsUpdate = true; all.forEach(q => q.dispose()); return once(t);
}
export async function single(loader: KTX2Loader, url: string, sharp = 4) { const t = await loader.loadAsync(url); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = sharp; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
