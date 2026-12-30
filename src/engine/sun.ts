import type { World } from './schema.ts';
/** Sun direction (towards the sun, world axes) and height for a solar hour. The world's +x points along `bearingX`. */
export function sunAt(sky: World['sky'], hours: number) {
  const r = Math.PI / 180, H = (hours - 12) * 15 * r, lat = sky.latitude * r, dec = sky.declination * r;
  const alt = Math.asin(Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(H));
  const az = Math.atan2(-Math.sin(H) * Math.cos(dec), Math.sin(dec) * Math.cos(lat) - Math.cos(dec) * Math.cos(H) * Math.sin(lat)); // from north, clockwise
  const a = az - sky.bearingX * r, c = Math.cos(alt); return { dir: [Math.cos(a) * c, Math.sin(alt), Math.sin(a) * c] as [number, number, number], altitude: alt / r };
}
const ORD = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth'], WATCH = ['First', 'Second', 'Third', 'Fourth'];
/** Romans split daylight into twelve hours and the night into four watches. */
export function romanHour(sky: World['sky'], hours: number) {
  const h = Math.acos(-Math.tan(sky.latitude * Math.PI / 180) * Math.tan(sky.declination * Math.PI / 180)) * 12 / Math.PI, rise = 12 - h, set = 12 + h;
  if (hours >= rise && hours < set) { const n = ORD[Math.min(11, Math.floor((hours - rise) / (set - rise) * 12))]; return n[0].toUpperCase() + n.slice(1) + ' hour'; }
  return WATCH[Math.min(3, Math.floor((((hours - set) + 24) % 24) / (24 - (set - rise)) * 4))] + ' watch of the night';
}
/** Which watch of the night it is, 1 to 4, or 0 by day. */
export function watchOf(sky: World['sky'], hours: number) { const h = Math.acos(-Math.tan(sky.latitude * Math.PI / 180) * Math.tan(sky.declination * Math.PI / 180)) * 12 / Math.PI, rise = 12 - h, set = 12 + h, t = ((hours % 24) + 24) % 24; return t >= rise && t < set ? 0 : 1 + Math.min(3, Math.floor(((t - set + 24) % 24) / (24 - (set - rise)) * 4)); }
