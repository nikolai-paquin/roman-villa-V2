/**
 * A file that does not arrive is asked for again, four times and a little later each time, before anyone hears of it. A
 * visit fetches hundreds of files, and one that failed used to end it: a second without Wi-Fi was enough.
 */
export const WAITS = [400, 1200, 3500, 8000];
/** "Not there" counts too: for a minute after the villa is put online, a host may not have every file at hand yet. */
const later = (status: number) => [404, 408, 425, 429].includes(status) || status >= 500;
/** Waits so long, or, with no connection at all, until there is one (a minute at most). */
const pause = (ms: number) => new Promise<void>(go => {
  if (globalThis.navigator?.onLine !== false) return void setTimeout(go, ms);
  const back = () => { clearTimeout(end); removeEventListener('online', back); setTimeout(go, ms); }, end = setTimeout(back, 60e3); addEventListener('online', back);
});
/** The same as `plain`, but steady, for files read from the villa's own address (`ours`). Everything else goes through as it is. */
export function steady(plain: typeof fetch, ours: (url: string) => boolean, wait: (ms: number) => Promise<void> = pause): typeof fetch {
  return async (what, how) => {
    const asked = what instanceof Request ? what : null, signal = how?.signal ?? asked?.signal;
    if ((how?.method ?? asked?.method ?? 'GET') !== 'GET' || !ours(asked?.url ?? String(what))) return plain(what, how);
    for (let n = 0; ; n++) {
      try {
        const r = await plain(what, n ? { ...how, cache: 'no-cache' } : how);
        // (read to the end here, not by the one who asked: a line can also drop half way through a file)
        if (r.ok) return new Response(r.status === 204 ? null : await r.arrayBuffer(), { status: r.status, statusText: r.statusText, headers: r.headers });
        if (!later(r.status) || n >= WAITS.length) return r;
      } catch (e) { if (signal?.aborted || n >= WAITS.length) throw e; }
      await wait(WAITS[n]);
    }
  };
}
