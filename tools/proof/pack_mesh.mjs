// Shared: turns triangle soup (13 numbers a corner: place 3, facing 3, picture 2, light map 2, tint 3) into a compact, compressed part.
import { MeshoptEncoder } from 'meshoptimizer';
await MeshoptEncoder.ready;
export class Pack {
  parts = []; blobs = []; at = 0; tris = 0; verts = 0;
  push(b) { const o = this.at; this.blobs.push(b); this.at += b.length; const p = (4 - this.at % 4) % 4; if (p) { this.blobs.push(new Uint8Array(p)); this.at += p; } return [o, b.length]; }
  add(name, V, extra = {}) {
    const n = V.length / 13, lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < n; i++) for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], V[i * 13 + a]); hi[a] = Math.max(hi[a], V[i * 13 + a]); }
    const span = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) || 1, stride = 32, buf = new ArrayBuffer(n * stride), u16 = new Uint16Array(buf), i16 = new Int16Array(buf), f32 = new Float32Array(buf), u8 = new Uint8Array(buf);
    for (let i = 0; i < n; i++) { const s = i * 13, h = i * 16; for (let a = 0; a < 3; a++) { u16[h + a] = Math.round((V[s + a] - lo[a]) / span * 65535); i16[h + 4 + a] = Math.round(V[s + 3 + a] * 1023) * 32; } f32[i * 8 + 4] = Math.round(V[s + 6] * 4096) / 4096; f32[i * 8 + 5] = Math.round(V[s + 7] * 4096) / 4096; u16[h + 12] = Math.round(Math.min(1, Math.max(0, V[s + 8])) * 65535); u16[h + 13] = Math.round(Math.min(1, Math.max(0, V[s + 9])) * 65535); for (let a = 0; a < 3; a++) u8[i * 32 + 28 + a] = Math.round(Math.min(1, Math.sqrt(Math.max(0, V[s + 10 + a]) / 1.6)) * 255); }
    const map = new Map(), index = new Uint32Array(n), dv = new BigUint64Array(buf), uniq = []; for (let i = 0; i < n; i++) { const o = i * 4, id = `${dv[o]},${dv[o + 1]},${dv[o + 2]},${dv[o + 3]}`; let v = map.get(id); if (v === undefined) { v = uniq.length; uniq.push(i); map.set(id, v); } index[i] = v; }
    const good = []; for (let i = 0; i < n; i += 3) if (index[i] !== index[i + 1] && index[i + 1] !== index[i + 2] && index[i] !== index[i + 2]) good.push(index[i], index[i + 1], index[i + 2]);
    const idx = new Uint32Array(good), [remap, count] = MeshoptEncoder.reorderMesh(idx, true, true), out = new Uint8Array(count * stride); uniq.forEach((src, v) => { if (remap[v] !== 0xffffffff) out.set(u8.subarray(src * 32, src * 32 + 32), remap[v] * 32); });
    this.parts.push({ name, vertices: count, indices: idx.length, lo, span, v: this.push(MeshoptEncoder.encodeVertexBuffer(out, count, stride)), i: this.push(MeshoptEncoder.encodeIndexBuffer(new Uint8Array(idx.buffer), idx.length, 4)), ...extra }); this.tris += idx.length / 3; this.verts += count;
  }
  get bytes() { return Buffer.concat(this.blobs); }
}
