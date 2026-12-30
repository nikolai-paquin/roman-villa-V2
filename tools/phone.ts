/* Makes the smaller pictures for phones: the same files without their largest version, a quarter of the memory. `node tools/phone.ts`, after any picture or model has changed. Writes public/phone/ and its list. */
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
const ROOT = new URL('../public/', import.meta.url).pathname.replaceAll('%20', ' '), OUT = join(ROOT, 'phone'), SKIP = new Set(['phone', 'basis', 'fonts', 'baked']), LEAST = 400;

/** A KTX2 file without its largest level, or null if it is small already. */
export function lighter(b: Buffer): Buffer | null {
  const w = b.readUInt32LE(20), h = b.readUInt32LE(24), layers = Math.max(1, b.readUInt32LE(32)), faces = b.readUInt32LE(36), n = b.readUInt32LE(40), scheme = b.readUInt32LE(44); if (Math.max(w, h) < LEAST || n < 3 || w % 8 || h % 8) return null;
  const levels = Array.from({ length: n }, (_, i) => ({ at: Number(b.readBigUInt64LE(80 + i * 24)), long: Number(b.readBigUInt64LE(88 + i * 24)), plain: Number(b.readBigUInt64LE(96 + i * 24)) })).slice(1);
  const dfd = b.subarray(b.readUInt32LE(48), b.readUInt32LE(48) + b.readUInt32LE(52)), kvd = b.subarray(b.readUInt32LE(56), b.readUInt32LE(56) + b.readUInt32LE(60)), sg = Number(b.readBigUInt64LE(64)); let sgd = b.subarray(sg, sg + Number(b.readBigUInt64LE(72)));
  if (scheme === 1) sgd = Buffer.concat([sgd.subarray(0, 20), sgd.subarray(20 + 20 * layers * faces)]); // one note for every picture; those of the largest level come first
  const head = Buffer.from(b.subarray(0, 80)); head.writeUInt32LE(w / 2, 20); head.writeUInt32LE(h / 2, 24); head.writeUInt32LE(n - 1, 40); const parts: Buffer[] = []; let at = 80 + levels.length * 24;
  const put = (d: Buffer, to: number) => { const pad = (to - at % to) % to; if (pad) { parts.push(Buffer.alloc(pad)); at += pad; } const o = at; parts.push(d); at += d.length; return o; };
  head.writeUInt32LE(put(dfd, 4), 48); if (kvd.length) head.writeUInt32LE(put(kvd, 4), 56); head.writeBigUInt64LE(BigInt(sgd.length ? put(sgd, 8) : 0), 64); head.writeBigUInt64LE(BigInt(sgd.length), 72);
  const index = Buffer.alloc(levels.length * 24); for (let i = levels.length - 1; i >= 0; i--) { const l = levels[i], o = put(b.subarray(l.at, l.at + l.long), scheme ? 1 : 16); index.writeBigUInt64LE(BigInt(o), i * 24); index.writeBigUInt64LE(BigInt(l.long), i * 24 + 8); index.writeBigUInt64LE(BigInt(l.plain), i * 24 + 16); }
  return Buffer.concat([head, index, ...parts]);
}
/** A model with all its pictures made lighter, or null if none could be. */
export function lighterModel(b: Buffer): Buffer | null {
  const long = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + long).toString()), bin = b.subarray(28 + long, 28 + long + b.readUInt32LE(20 + long)), swap = new Map<number, Buffer>();
  for (const i of j.images ?? []) { if (i.mimeType !== 'image/ktx2') continue; const v = j.bufferViews[i.bufferView], d = lighter(Buffer.from(bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength))); if (d) swap.set(i.bufferView, d); } if (!swap.size) return null;
  const parts: Buffer[] = []; let at = 0; const put = (d: Buffer) => { const pad = (8 - at % 8) % 8; if (pad) { parts.push(Buffer.alloc(pad)); at += pad; } const o = at; parts.push(d); at += d.length; return o; };
  j.bufferViews.forEach((v: { buffer: number; byteOffset?: number; byteLength: number; extensions?: Record<string, { buffer: number; byteOffset?: number; byteLength: number }> }, i: number) => { const x = v.extensions?.EXT_meshopt_compression ?? v.extensions?.KHR_meshopt_compression; if (x) { if (x.buffer !== 0) throw new Error('an unusual model'); x.byteOffset = put(bin.subarray(x.byteOffset ?? 0, (x.byteOffset ?? 0) + x.byteLength)); return; } if (v.buffer !== 0) return; const d = swap.get(i) ?? bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength); v.byteOffset = put(Buffer.from(d)); v.byteLength = d.length; });
  put(Buffer.alloc(0)); const all = Buffer.concat(parts), body = Buffer.concat([all, Buffer.alloc((4 - all.length % 4) % 4)]); j.buffers[0].byteLength = body.length; let text = Buffer.from(JSON.stringify(j)); text = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 32)]);
  const out = Buffer.alloc(12 + 8 + text.length + 8 + body.length); out.write('glTF', 0, 'latin1'); out.writeUInt32LE(2, 4); out.writeUInt32LE(out.length, 8); out.writeUInt32LE(text.length, 12); out.write('JSON', 16, 'latin1'); text.copy(out, 20); out.writeUInt32LE(body.length, 20 + text.length); out.writeUInt32LE(0x004e4942, 24 + text.length); body.copy(out, 28 + text.length); return out;
}
if (import.meta.main) {
  const list: string[] = []; let was = 0, is = 0; const keep = new Set<string>();
  const walk = (d: string) => { for (const e of readdirSync(d, { withFileTypes: true })) { const p = join(d, e.name); if (e.isDirectory()) { if (d !== ROOT || !SKIP.has(e.name)) walk(p); continue; } if (!/\.(ktx2|glb)$/.test(e.name)) continue; const name = relative(ROOT, p), to = join(OUT, name); let size: number;
    if (existsSync(to) && statSync(to).mtimeMs > statSync(p).mtimeMs) size = statSync(to).size; else { const b = readFileSync(p), l = name.endsWith('.glb') ? lighterModel(b) : lighter(b); if (!l) continue; mkdirSync(dirname(to), { recursive: true }); writeFileSync(to, l); size = l.length; } was += statSync(p).size; is += size; list.push('/' + name); keep.add(to); } };
  walk(ROOT); const tidy = (d: string) => { if (existsSync(d)) for (const e of readdirSync(d, { withFileTypes: true })) { const p = join(d, e.name); if (e.isDirectory()) tidy(p); else if (e.name !== 'list.json' && !keep.has(p)) rmSync(p); } }; tidy(OUT); // what has no original any more
  writeFileSync(join(OUT, 'list.json'), JSON.stringify(list.sort())); console.log(`${list.length} files for phones: ${(is / 1e6).toFixed(0)} MB in place of ${(was / 1e6).toFixed(0)} MB`);
}
