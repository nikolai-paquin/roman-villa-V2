import { appendFileSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, statSync, writeFileSync } from 'node:fs';
import type { IncomingMessage, ServerResponse } from 'node:http';
import { join, resolve } from 'node:path';
import type { Plugin } from 'vite';

const NAME = /^[a-z0-9][a-z0-9-]{0,90}$/, MOST = 24e6;
/** Keeps the screenshots taken while reviewing the villa in a folder of this project: a picture, and beside it where it was taken and what was said about it. Only the server on this computer does this; a published page has none of it. */
export const reviewServer = (folder = 'review'): Plugin => ({
  name: 'villa-review', apply: 'serve', config: () => ({ server: { watch: { ignored: ['**/review/**'] } } }),
  configureServer(server) {
    const dir = resolve(server.config.root, folder), gone = join(dir, 'removed');
    const list = () => existsSync(dir) ? readdirSync(dir).filter(f => f.endsWith('.json')).sort().map(f => ({ id: f.slice(0, -5), ...JSON.parse(readFileSync(join(dir, f), 'utf8')) })) : [];
    const answer = (r: ServerResponse, code: number, body: unknown) => { r.statusCode = code; r.setHeader('content-type', 'application/json'); r.end(JSON.stringify(body)); };
    const body = (q: IncomingMessage) => new Promise<Buffer>((yes, no) => { const parts: Buffer[] = []; let n = 0; q.on('data', (d: Buffer) => { n += d.length; if (n > MOST) { no(new Error('too large')); q.destroy(); } else parts.push(d); }); q.on('end', () => yes(Buffer.concat(parts))); q.on('error', no); });
    server.middlewares.use('/__review', (q, r) => void (async () => {
      const from = q.headers.origin; if (from && new URL(from).host !== q.headers.host) return answer(r, 403, { error: 'another page' });
      const id = decodeURIComponent((q.url ?? '/').split('?')[0].slice(1)).replace(/\.jpg$/, '');
      if (q.method === 'GET' && !id) return answer(r, 200, list());
      if (q.method === 'GET') { const f = join(dir, id + '.jpg'); if (!NAME.test(id) || !existsSync(f)) return answer(r, 404, { error: 'no such picture' }); r.setHeader('content-type', 'image/jpeg'); return void r.end(readFileSync(f)); }
      if (q.method === 'POST' && id === 'pauses') { const { screen, browser, text } = JSON.parse((await body(q)).toString('utf8')) as Record<string, string>, f = join(dir, 'pauses.txt'); mkdirSync(dir, { recursive: true }); if (!existsSync(f) || statSync(f).size < 4e6) appendFileSync(f, `# ${String(screen).slice(0, 40)} ${String(browser).slice(0, 120)}\n${String(text)}\n`); return answer(r, 200, {}); }
      if (q.method === 'POST') { const { picture, ...about } = JSON.parse((await body(q)).toString('utf8')) as { picture: string; place?: string }, m = /^data:image\/jpeg;base64,/.exec(picture ?? ''); if (!m) return answer(r, 400, { error: 'no picture' });
        mkdirSync(dir, { recursive: true }); const t = new Date(), two = (n: number) => String(n).padStart(2, '0'), where = String(about.place ?? 'villa').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'villa', base = `${t.getFullYear()}-${two(t.getMonth() + 1)}-${two(t.getDate())}-${two(t.getHours())}${two(t.getMinutes())}${two(t.getSeconds())}-${where}`;
        let name = base; for (let i = 2; existsSync(join(dir, name + '.jpg')); i++) name = `${base}-${i}`; writeFileSync(join(dir, name + '.jpg'), Buffer.from(picture.slice(m[0].length), 'base64')); writeFileSync(join(dir, name + '.json'), JSON.stringify(about, null, 1)); return answer(r, 200, { id: name, count: list().length }); }
      if (q.method === 'DELETE') { if (!NAME.test(id) || !existsSync(join(dir, id + '.json'))) return answer(r, 404, { error: 'no such picture' }); mkdirSync(gone, { recursive: true }); for (const e of ['.jpg', '.json']) if (existsSync(join(dir, id + e))) renameSync(join(dir, id + e), join(gone, id + e)); return answer(r, 200, { count: list().length }); }
      answer(r, 405, { error: 'not that way' });
    })().catch(e => answer(r, 500, { error: String((e as Error).message) })));
  }
});
