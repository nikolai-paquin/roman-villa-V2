/** What each file of the villa holds, folder by folder, in six letters that change only when the file does. */
export type Marks = Record<string, Record<string, string>>;
/**
 * Asks for every file with its mark behind the name (`room.bin?v=k3Xa9Q`). Browsers keep files for days, and after an
 * update a visitor could get the new house with an old wall across its door. Under a new mark the old copy no longer
 * counts, and whatever has stayed the same is still at hand and need not come again.
 */
export function marked(plain: typeof fetch, marks: Marks, root: string): typeof fetch {
  const named = (url: string) => {
    if (!url.startsWith(root + '/') || /[?#]/.test(url)) return url;
    const cut = url.lastIndexOf('/'), m = marks[url.slice(root.length, cut)]?.[url.slice(cut + 1)]; return m ? `${url}?v=${m}` : url;
  };
  return (what, how) => {
    const asked = what instanceof Request ? what : null, url = new URL(asked?.url ?? String(what), globalThis.location?.href).href, to = named(url);
    return to === url ? plain(what, how) : plain(asked ? new Request(to, asked) : to, how);
  };
}
