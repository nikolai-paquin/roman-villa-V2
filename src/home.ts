/** Where the villa's files lie: nothing at the root of a site, or a folder of it, such as "/roman-villa-V2" on GitHub Pages. */
export const home = (import.meta.env?.BASE_URL ?? '/').replace(/\/$/, '');
