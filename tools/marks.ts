import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import type { Plugin } from 'vite';
import type { Marks } from '../src/marks.ts';

const ID = 'virtual:marks';
/** The folders whose files the page asks for by name. Programs and styles carry their mark in their name already. */
const FOLDERS = ['baked', 'basis', 'house', 'land', 'phone', 'proof'];
/** One mark for every file in these folders, made from what is in it. */
export function marksOf(dir: string, folders = FOLDERS): Marks {
  const out: Marks = {}, walk = (d: string) => { for (const e of readdirSync(join(dir, d), { withFileTypes: true })) if (e.isDirectory()) walk(`${d}/${e.name}`); else if (!e.name.startsWith('.')) (out['/' + d] ??= {})[e.name] = createHash('sha256').update(readFileSync(join(dir, d, e.name))).digest('base64url').slice(0, 6); };
  for (const f of folders) if (existsSync(join(dir, f))) walk(f); return out;
}
/** Hands the marks to the page (src/marks.ts). Only in the finished build: the server used while working sends every file fresh. */
export const marks = (): Plugin => { let dir = '', built = false; return { name: 'villa-marks', configResolved(c) { dir = c.publicDir; built = c.command === 'build'; }, resolveId: id => id === ID ? '\0' + ID : undefined, load: id => id === '\0' + ID ? `export default JSON.parse(${JSON.stringify(JSON.stringify(built ? marksOf(dir) : {}))})` : undefined }; };
