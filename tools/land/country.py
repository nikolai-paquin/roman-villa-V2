"""The country round the estate, seen but never walked: farmed plain, wooded hills, three ranges of mountains inland, and the sea to the south-west.
First `node tools/land/relief.mjs` (the hills) and `node tools/land/far.mjs` (portraits of trees), then python3 -I tools/land/country.py, then `node tools/land/lay.mjs` (the net) and `node tools/land/pack.mjs country`.
Writes sources/land/lay.bin (heights for the net), public/land/countrythings.bin and country.json (trees, farms, tombs, an aqueduct) and sources/land/pack/country0_{c,n}.png.
The picture is drawn as seen from the villa: across it runs the direction, all the way round; down it the distance beyond the wall, close steps first and wide ones last. So a field at the wall and a mountain ten kilometres off are equally sharp to the eye.
World x runs south-west, z north-west; one unit is a metre. The villa stands 78 m above the sea."""
import sys, site, os, json, math; sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image
from scipy import ndimage
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.abspath(__file__)) + '/../../'; CX, CZ, SEA, HW, HD = 93., 56., -78., 99.8, 56.8 # the middle of the estate, and how far its wall lies from there
FAR, NEAR0, MID = 14000., 60., 3500.; PI2 = 2 * math.pi
row = lambda d: np.log((1 + d / NEAR0) * (1 + (d / MID) ** 2)); SPAN = float(row(FAR)); deep = lambda d: SPAN / (1 / (d + NEAR0) + 2 * d / (MID ** 2 + d ** 2)) # how far down the picture a distance lies (0 to SPAN), and the metres from top to bottom at the steepness it has there: the slopes of the mountains get more than their share, or they would be drawn out into streaks
ss = lambda a, b, v: (lambda k: k * k * (3 - 2 * k))(np.clip((v - a) / (b - a), 0, 1)); mix = lambda a, b, k: a + (b - a) * k; C3 = lambda *c: np.array(c)
def hsh(*k):
    h = np.full(np.broadcast(*[np.asarray(q) for q in k]).shape, 2166136261, np.uint32)
    for q in k: h = (h ^ np.asarray(q).astype(np.int64).astype(np.uint32)) * np.uint32(16777619); h ^= h >> np.uint32(13); h = h * np.uint32(1274126177); h ^= h >> np.uint32(16)
    return h.astype(np.float64) / 4294967295
def noise(x, y, s=0):
    i, j = np.floor(x), np.floor(y); f, g = x - i, y - j; u, v = f * f * f * (f * (f * 6 - 15) + 10), g * g * g * (g * (g * 6 - 15) + 10); a, b, c, d = hsh(i, j, s), hsh(i + 1, j, s), hsh(i, j + 1, s), hsh(i + 1, j + 1, s); return mix(mix(a, b, u), mix(c, d, u), v)
def fbm(x, y, n=5, s=0):
    t = 0
    for k in range(n): t = t + noise(x, y, s + k) * .5 ** (k + 1); x, y = (x * .8 - y * .6) * 2.03 + 17.3, (x * .6 + y * .8) * 2.03 - 9.1
    return t / (1 - .5 ** n)
# ---- the lie of the land, in metres above the villa's floor
N = 1024; raw = np.fromfile(R + 'sources/land/relief.bin', '<f4'); big, drain0, fine, drain1 = raw[:4 * N * N].reshape(4, N, N); rim = raw[4 * N * N:]
def lay(F, c, order=3):
    G = ndimage.spline_filter(F, 3) if order == 3 else F; return lambda X, Z: ndimage.map_coordinates(G, [np.atleast_1d(Z / c + N / 2 - .5), np.atleast_1d(X / c + N / 2 - .5)], order=order, mode='nearest', prefilter=False)
bigH, fineH = lay(big.astype(np.float64), 28.), lay(fine.astype(np.float64), 7.)
def beyond(X, Z): r = np.hypot(X, Z) + 1e-9; m = np.maximum(np.abs(X) / HW, np.abs(Z) / HD) + 1e-9; return r * (1 - 1 / m) # metres past the wall, along the line from the middle
def height(x, z):
    X, Z = np.atleast_1d(x - CX), np.atleast_1d(z - CZ); d = beyond(X, Z); k = ss(2900, 3400, np.maximum(np.abs(X), np.abs(Z))); h = np.where(k > 0, bigH(X, Z), 0) * k + np.where(k < 1, fineH(X, Z), 0) * (1 - k)
    low = ss(14, 5, h + 1.2) * ss(-60, -20, h); h = h + ss(30, 620, d) * 14 * np.clip(.55 - X / 520, 0, 1) + low * ss(12, 90, d) * (1.5 * (fbm(X / 170, Z / 170, 3, 140) - .5) + .5 * (fbm(X / 31, Z / 31, 2, 141) - .5)) # the plain rises a little towards the hills, so that its fields are seen one behind the other
    e = np.interp((np.arctan2(Z, X) / PI2 % 1) * 4096, np.arange(4097), np.append(rim, rim[0])); return mix(e, h, ss(0, 130, d))
def tilt(x, z, e): return (height(x + e, z) - height(x - e, z)) / (2 * e), (height(x, z + e) - height(x, z - e)) / (2 * e)
hollow = [lay(((ndimage.gaussian_filter(F, s) - F) / (s * c)).astype(np.float64), c, 1) for F, c, s in ((big, 28., 5), (fine, 7., 7))] # above nought in valleys, below on crests
def sunk(x, z): X, Z = x - CX, z - CZ; return np.where(np.maximum(np.abs(X), np.abs(Z)) > 3300, hollow[0](X, Z), hollow[1](X, Z))
# ---- who works which piece of it: a surveyor's grid, turned a little from the villa; on the hills the lines give way to the ground
A = .23; P = 176.
def fields(x, z):
    X, Z = x - CX, z - CZ; far = ss(350, 1300, np.hypot(X, Z)); bend = 14 * (fbm(X / 260, Z / 260, 2, 70) - .5) + far * 190 * (fbm(X / 610, Z / 610, 3, 71) - .5); bend2 = far * 190 * (fbm(X / 570 + 9, Z / 570, 3, 72) - .5); u, v = X * math.cos(A) + Z * math.sin(A) + bend, -X * math.sin(A) + Z * math.cos(A) + bend + bend2; i, j = np.floor(u / P), np.floor(v / P); fu, fv = u / P - i, v / P - j
    way = hsh(i, j, 1) < .5; a, b = np.where(way, fu, fv), np.where(way, fv, fu); cut = .34 + .3 * hsh(i, j, 2); k = (a > cut).astype(int); a2 = np.where(k, (a - cut) / (1 - cut), a / cut); wa = np.where(k, 1 - cut, cut) * P; cut2 = .3 + .4 * hsh(i, j, 3 + k); two = hsh(i, j, 7 + k) < .72; m = ((b > cut2) & two).astype(int); lo, hi = np.where(m, cut2, 0), np.where(two & (m == 0), cut2, 1); b2 = (b - lo) / (hi - lo); wb = (hi - lo) * P
    ea, eb = np.minimum(a2, 1 - a2) * wa, np.minimum(b2, 1 - b2) * wb; edge = np.minimum(ea, eb); main = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) * P; r = hsh(i, j, 20 + k * 2 + m); turned = way ^ (hsh(i, j, 40 + k) < .3); along = np.where(turned, u, v); return dict(r=r, edge=edge, main=main, along=along, across=np.where(turned, v, u), tone=hsh(i, j, 60 + k * 2 + m), u=u, v=v, side=np.where((ea < eb) == way, 1, 0), rows=np.where(turned, 1, 0), mid=np.hypot((i + .5) * P, (j + .5) * P), west=(i + .5) * P * math.cos(A) - (j + .5) * P * math.sin(A)) # side 1: the nearest border runs along v
def road(x, z): # the lane from the gate to the highway, and the highway itself
    lane = np.where((x < -6) & (x > -640), np.abs(z - 62 - 26 * np.sin((x + 8) / 210) * ss(0, 120, -8 - x)), 1e4); q = (x + 640) * math.cos(.35) + (z - 60) * math.sin(.35); return lane, np.abs(q + 30 * np.sin(z / 420))
def brook(x, z): return np.abs(x + 318 + 58 * np.sin(z / 150 + .8) + 22 * np.sin(z / 47)) * .86 + 1e3 * (ss(900, 1000, np.abs(z - 100))) # a stream through the plain, lined with poplars and willows
def tuft(x, z, g): # a crowding of crowns `g` metres wide; the width goes up in doublings, or the pattern would be drawn out into streaks
    q = np.log2(g / 7.); a = np.floor(q); w = 7. * 2 ** a; return mix(fbm(x / w, z / w, 2, 104), fbm(x / w / 2, z / w / 2, 2, 104), ss(0, 1, q - a))
KIND = ['stubble', 'plough', 'vines', 'olives', 'pasture', 'fallow']
def use(x, z, slope, h, dip, f):
    d = np.hypot(x - CX, z - CZ); n = fbm(x / 330, z / 330, 4, 80); hill = ss(30, 75, h); wood = ss(.2, .33, slope * (1 - .35 * (h < 60)) + .34 * (n - .5) + .5 * np.clip(dip, 0, .3)) * ss(260, 520, d); wood = np.maximum(wood, ss(.58, .63, fbm(x / 420, z / 420, 4, 81)) * ss(420, 700, d)); wood = np.maximum(wood, ss(120, 210, h + 160 * (n - .5))); wood = np.maximum(wood, ss(9, 5, brook(x, z)))
    r = f['r']; k = np.searchsorted([.25, .42, .58, .76, .9], r); k = np.where(h > 26, np.searchsorted([.12, .2, .42, .74, .92], r), k); k = np.where((k == 3) & (f['mid'] < 235) & (f['west'] < -40), np.where(f['tone'] < .5, 0, 2), k); return wood, k # no olives close by on the side of the hills: they would hide them
def paint(x, z, px):
    e = np.maximum(px * 1.3, 5); h = height(x, z); sx, sz = tilt(x, z, e); slope = np.hypot(sx, sz); dip = sunk(x, z); f = fields(x, z); wood, k = use(x, z, slope, h, dip, f); edge, main, along, tone, u, v = [f[q] for q in ('edge', 'main', 'along', 'tone', 'u', 'v')]; coarse = 2 ** np.ceil(np.log2(np.maximum(px / 4.5, 1))); f1, f2, f3 = mix(fbm(x / 60, z / 60, 3, 100), fbm(x / 190, z / 190, 3, 100), ss(12, 24, px)), fbm(x / 9 / coarse, z / 9 / coarse, 2, 101), fbm(x / 420, z / 420, 3, 102); G = lambda q: q[..., None]
    col = np.array([[.655, .53, .30], [.38, .285, .195], [.43, .345, .20], [.47, .41, .235], [.40, .415, .19], [.505, .455, .26]])[k] * G(.84 + .3 * tone); col = mix(col, C3(.36, .39, .165), G(ss(.48, .74, f1) * np.array([.35, .3, .45, .6, .6, .6])[k])); col = mix(col, C3(.60, .50, .31), G(ss(.5, .3, f1) * np.array([.2, .1, .2, .3, .45, .35])[k]))
    show = lambda per: ss(per * .55, per * .2, px); ripple = lambda per, w=.5: (np.sin(along * PI2 / per) * .5 + .5)
    col = np.where(G(k == 1), col * G(1 + show(3) * .34 * (ripple(3) - .5) + .1 * (ripple(17) - .5)), col); col = np.where(G(k == 0), col * G(1 + show(2.1) * .2 * (ripple(2.1) - .5) + .12 * (ripple(11) - .5)), col); vine = ss(.42, .66, ripple(3.1)); col = np.where(G(k == 2), mix(col, C3(.36, .36, .13) * G(.8 + .5 * f2), G(mix(.45, vine * .85, show(3.1)))), col); col = np.where(G(k == 3), mix(col, C3(.29, .315, .19), G(ss(330, 900, np.hypot(x - CX, z - CZ)) * .42)), col)
    col = col * G((.8 + .4 * f2) * (.86 + .28 * f3))
    hedge = (1 - ss(1.3, 3.2, edge + 2.6 * (f2 - .5) - .6 * px)) * ss(.4, .5, fbm(u / 38, v / 38, 2, 103)); col = mix(col, C3(.20, .225, .10) * G(.7 + .6 * f2), G(hedge * .85)); bank = ss(1.5, 3, edge) * ss(6, 3.5, edge); col = mix(col, C3(.45, .43, .23), G(bank * .5 * ss(5, 1, px)))
    # woods and brush: crowns of many greens, some already turned; higher up thinner, then pale limestone
    grain = np.maximum(7., px * 2.6); clump = tuft(x, z, grain); kindred = fbm(x / 75, z / 75, 3, 106); green = mix(C3(.12, .155, .07), C3(.255, .275, .125), G(ss(.3, .7, clump * .75 + kindred * .25))); turned = ss(.52, .66, fbm(x / 160, z / 160, 4, 107) + .12 * ss(300, 700, h)); green = mix(green, C3(.42, .315, .13) * G(.7 + .6 * clump), G(turned * .62)); woods = green
    high = ss(330, 640, h + 260 * (f1 - .5) - 420 * dip); woods = mix(woods, C3(.36, .36, .235) * G(.78 + .44 * clump), G(high * .75)); band = fbm(h / 90 + f3 * 5, f1 * 3, 2, 109); rock = np.clip(ss(.66, 1.02, slope + .8 * (fbm(x / 230, z / 230, 3, 108) - .5) - 1.6 * dip) * ss(120, 520, h) + ss(950, 1500, h - 900 * dip) * .7, 0, 1); woods = mix(woods, C3(.53, .50, .435) * G(.66 + .5 * band), G(rock * .72)); woods = woods * G(1 - .5 * ss(0, .3, dip) + .22 * ss(0, -.25, dip)) # gullies dark with trees and shade, spurs pale
    woods = mix(woods, C3(.29, .30, .235) * G(.82 + .36 * f3), G(.6 * ss(4300, 8000, np.hypot(x - CX, z - CZ)))); glade = ss(.5, .62, fbm(x / 95, z / 95, 3, 105)) * (1 - ss(.25, .45, slope)) * .8; w = np.maximum(wood * (1 - glade), ss(9, 5, brook(x, z))); col = mix(col, woods, G(w))
    lane, via = road(x, z); t = np.maximum(1 - ss(1.4, 2.8, lane - .3 * px), np.maximum(1 - ss(2.6, 4.4, via - .4 * px), (1 - ss(1, 2.4, main - .25 * px)) * (hsh(np.floor(u / P), np.floor(v / P), 9) < .55) * (1 - wood) * .75)); col = mix(col, C3(.64, .555, .415) * G(.88 + .24 * f2), G(t * .85)); col = mix(col, C3(.12, .15, .12), G(ss(1.9, .9, brook(x, z))))
    col = mix(col, C3(.70, .62, .47), G(ss(SEA + 5, SEA + 2, h))); col = mix(col, C3(.09, .15, .15), G(ss(SEA + .3, SEA - 3, h))); return dict(col=col, h=h, sx=sx, sz=sz, slope=slope, wood=w, clump=clump, dip=dip, k=k, lump=np.maximum(w * (1 - high * .7) * (1 - rock), hedge * .6), rock=rock, grain=grain)
# ---- what stands up
NAMES = list(json.load(open(R + 'public/land/countrytrees.json')).keys()); ID = {n: i for i, n in enumerate(NAMES)}; g = np.random.default_rng(39); things = [] # x, z, which portrait, size, the way a row runs (or -1), shade
inside = lambda x, z, m: beyond(x - CX, z - CZ) < m
def clear(x, z, m=5): l, v = road(x, z); return np.minimum(l, v) > m
def thin(x, z, gap, order=None): # keeps no two nearer than `gap`
    cell = {}; keep = []; gap = np.broadcast_to(gap, np.shape(x))
    for i in (range(len(x)) if order is None else order):
        s = gap[i]; a, b = int(x[i] // 40), int(z[i] // 40)
        if any((x[i] - x[q]) ** 2 + (z[i] - z[q]) ** 2 < max(s, gap[q]) ** 2 for p in (-1, 0, 1) for r in (-1, 0, 1) for q in cell.get((a + p, b + r), ())): continue
        cell.setdefault((a, b), []).append(i); keep.append(i)
    return np.array(keep, int)
def scatter(n, d0, d1, power=1.): a = g.random(n) * PI2; r = d0 + (d1 - d0) * g.random(n) ** power; rim_ = 1 / np.maximum(np.abs(np.cos(a)) / HW, np.abs(np.sin(a)) / HD); q = rim_ + r; return CX + np.cos(a) * q, CZ + np.sin(a) * q
def put(x, z, names, size, way=None, pick=None):
    x = np.atleast_1d(x); n = len(x); q = g.integers(0, len(names), n) if pick is None else pick; ids = np.array([ID[m] for m in names])[q]; s = np.broadcast_to(size, n) if not callable(size) else size(n)
    for i in range(n): things.append((x[i], z[i], ids[i], s[i], -1 if way is None else float(np.broadcast_to(way, n)[i]) % math.pi, g.random()))
def look(x, z, e=8.): h = height(x, z); sx, sz = tilt(x, z, e); s = np.hypot(sx, sz); f = fields(x, z); dip = sunk(x, z); w, k = use(x, z, s, h, dip, f); return h, s, f, dip, w, k
U, V = -A, math.pi / 2 - A # the two ways the borders run (angle in the plane x, z)
# far.mjs drew hedges 26 m long, vines 12.6 m, woods 60 m, groups 48 m. Near things singly, far things in groups
x, z = scatter(160000, 6, 1500, 1.35); h, s, f, dip, w, k = look(x, z); d = beyond(x - CX, z - CZ); lined = fbm(f['u'] / 38, f['v'] / 38, 2, 103); on = (f['edge'] < 1.4) & (lined > .43) & (w < .45) & clear(x, z) & (h > SEA + 5) & (dip > -.2); way = np.where(f['side'] == 1, V, U)
i = np.where(on & (d > 62) & (d < 230))[0]; i = i[thin(x[i], z[i], np.where(lined[i] > .56, 2.2, 5.))]; q = i[g.random(len(i)) < .9]; put(x[q], z[q], ['bush0', 'bush1', 'bush2', 'bush3', 'bush0', 'bush1'], lambda n: .45 + .75 * g.random(n) ** 1.6)
i = np.where(on & (d > 190))[0]; i = i[thin(x[i], z[i], 21.)]; put(x[i], z[i], ['hedge0', 'hedge1'], lambda n: .8 + .45 * g.random(n), way[i])
i = np.where((f['edge'] < 3) & (w < .45) & clear(x, z, 6) & (h > SEA + 5) & (d > 62) & (fbm(x / 120, z / 120, 2, 120) > .52))[0]; i = i[thin(x[i], z[i], 8 + 26 * g.random(len(i)) ** 2)]; put(x[i], z[i], ['oak0', 'oak1', 'oak2', 'oak3', 'poplar1', 'oak1', 'oak0'], lambda n: .5 + .55 * g.random(n))
# olive yards and vineyards
def yard(su, sv, reach): a, b = np.meshgrid(np.arange(-reach, reach, su), np.arange(-reach, reach, sv)); return CX + a.ravel() * math.cos(A) - b.ravel() * math.sin(A), CZ + a.ravel() * math.sin(A) + b.ravel() * math.cos(A)
x, z = yard(8.2, 8.2, 760); x += g.uniform(-.7, .7, len(x)); z += g.uniform(-.7, .7, len(x)); i = ~inside(x, z, 60); x, z = x[i], z[i]; h, s, f, dip, w, k = look(x, z); i = np.where((k == 3) & (f['edge'] > 4) & (w < .35) & clear(x, z) & (g.random(len(x)) < .94) & (np.hypot(x - CX, z - CZ) < 700))[0]; put(x[i], z[i], ['olive0', 'olive1', 'olive2'], lambda n: .85 + .35 * g.random(n))
x, z = yard(41, 15, 2900); i = ~inside(x, z, 600); x, z = x[i] + g.uniform(-4, 4, i.sum()), z[i]; h, s, f, dip, w, k = look(x, z); i = np.where((k == 3) & (f['edge'] > 9) & (w < .35) & clear(x, z) & (np.hypot(x - CX, z - CZ) > 700) & (h > SEA + 6))[0]; put(x[i], z[i], ['grove0'], lambda n: .95 + .3 * g.random(n))
for turn, way_ in ((1, V), (0, U)): # rows run along v where turn is 1
    x, z = yard(*((6.2, 12.3) if turn else (12.3, 6.2)), 620); i = ~inside(x, z, 40); x, z = x[i], z[i]; h, s, f, dip, w, k = look(x, z); i = np.where((k == 2) & (f['rows'] == turn) & (f['edge'] > 5) & (w < .35) & clear(x, z) & (g.random(len(x)) < .97))[0]; put(x[i], z[i], ['vines0', 'vines1', 'vines0'], 1.02, way_)
# woods: single trees where one can count them, whole pieces of wood further away
x, z = scatter(90000, 60, 1100, 1.2); h, s, f, dip, w, k = look(x, z); d = beyond(x - CX, z - CZ); i = np.where((w > .55) & clear(x, z, 7) & (h > SEA + 4) & (brook(x, z) > 9) & (d < 900))[0]; i = i[thin(x[i], z[i], 7 + d[i] / 60)]; put(x[i], z[i], ['oak0', 'oak1', 'oak2', 'oak3', 'oak1', 'oak0', 'pine2'], lambda n: .55 + .5 * g.random(n))
x, z = scatter(200000, 800, 4300, .95); h, s, f, dip, w, k = look(x, z, 14.); d = beyond(x - CX, z - CZ); i = np.where((w > .5) & clear(x, z, 12) & (h > SEA + 5) & (h < 420))[0]; i = i[thin(x[i], z[i], 17 + d[i] / 85)][:3400]; put(x[i], z[i], ['wood0', 'copse0', 'wood0', 'copse1', 'wood0', 'copse2'], lambda n: .8 + .45 * g.random(n))
# the brook with its poplars; clumps of umbrella pines on the rises; a few loners in the pastures
q = np.arange(-790, 990, 5.5); x = -318 - 58 * np.sin(q / 150 + .8) - 22 * np.sin(q / 47) + g.uniform(-7, 7, len(q)); i = (fbm(q / 90, q * 0, 2, 130) > .4) & clear(x, q, 6); put(x[i], q[i], ['poplar0', 'oak1', 'poplar1', 'oak3', 'bush0', 'poplar0', 'bush1'], lambda n: .55 + .5 * g.random(n))
x, z = scatter(9000, 70, 2600, 1.1); h, s, f, dip, w, k = look(x, z, 14.); d = beyond(x - CX, z - CZ); i = np.where((dip < np.where(d > 500, -.02, .05)) & clear(x, z, 9) & (h > SEA + 6) & (h < 200) & (fbm(x / 210, z / 210, 2, 131) > .57))[0]; i = i[thin(x[i], z[i], 38 + d[i] / 14)]
for a, b, e in zip(x[i], z[i], d[i]):
    if e > 900:
        if height(a, b)[0] < 24: put([a], [b], [['pines0', 'copse0', 'copse1', 'pines0', 'copse2'][g.integers(5)]], .8 + .35 * g.random()) # on a far crest their crowns would seem to float
    else: n = g.integers(2, 7); xs, zs = a + g.normal(0, 13, n), b + g.normal(0, 9, n); c = clear(xs, zs, 6) & ~inside(xs, zs, 62); put(xs[c], zs[c], ['pine0', 'pine1', 'pine2'], lambda n: .72 + .4 * g.random(n))
x, z = scatter(2500, 75, 1200); h, s, f, dip, w, k = look(x, z); i = np.where((k >= 4) & (f['edge'] > 14) & (w < .3) & clear(x, z, 9) & (h > SEA + 5))[0]; i = i[thin(x[i], z[i], 70.)]; put(x[i], z[i], ['oak0', 'oak2', 'pine1', 'oak1'], lambda n: .7 + .4 * g.random(n))
for x in np.arange(-75, -628, -12.5): m = 62 + 26 * math.sin((x + 8) / 210) * float(ss(0, 120, -8 - x)); keep = g.random(2) < .93; put(np.array([x, x])[keep] + g.uniform(-1, 1), np.array([m - 5.2, m + 5.2])[keep], ['cypress0', 'cypress1'], lambda n: .8 + .3 * g.random(n))
# tombs along the highway, each with a pair of cypresses or a pine; farms on the open land
via = lambda z: -640 - ((z - 60) * math.sin(.35) + 30 * math.sin(z / 420)) / math.cos(.35); tombs, farms = [], []
for j, z in enumerate(np.arange(-560, 700, 58)): z += g.uniform(-14, 14); side = 1 if g.random() < .7 else -1; x = via(z) + side * g.uniform(9, 13); tombs.append([x, z, .35 - math.pi / 2, int([0, 1, 2, 0, 3, 1][j % 6]), g.uniform(.8, 1.3), float(height(x, z)[0])]); put([x + side * 5 + g.uniform(-3, 3)], [z + g.uniform(5, 9)], ['cypress0', 'pine1', 'cypress1', 'oak1'], .7 + .4 * g.random())
g2 = np.random.default_rng(12)
while len(farms) < 18:
    a, q = g2.random() * PI2, 300 + 1700 * g2.random() ** 1.2; x, z = CX + math.cos(a) * q, CZ + math.sin(a) * q; h, s, f, dip, w, k = look(np.array([x]), np.array([z]), 12.)
    if s[0] < .16 and h[0] > SEA + 8 and w[0] < .4 and clear(np.array([x]), np.array([z]), 16)[0] and brook(x, z) > 25 and all(math.hypot(x - p[0], z - p[1]) > 230 for p in farms): t = A + g2.integers(4) * math.pi / 2; e = .8 + .5 * g2.random(); farms.append([x, z, t, e, float(h[0])]); put(x + np.cos(t) * 15 * np.array([-1, 1, 1.4]) * e, z + np.sin(t) * 15 * np.array([-1, 1, 1.4]) * e + g2.uniform(-6, 6, 3), ['cypress0', 'pine0', 'oak0', 'cypress1', 'oak2'], lambda n: .75 + .35 * g2.random(n))
# grass and weeds just over the wall
x, z = scatter(60000, .8, 46, 1.5); h, s, f, dip, w, k = look(x, z); d = beyond(x - CX, z - CZ); foot = d < 2.2; wild = (f['edge'] < 3) | foot; i = np.where(clear(x, z, 2.4) & (g.random(len(x)) < np.where(wild, .5, np.array([.36, .02, .14, .3, .34, .4])[k]) * ss(.25, .6, fbm(x / 5, z / 5, 2, 150)) * np.where(foot, 1, ss(50, 20, d))))[0]; i = i[thin(x[i], z[i], .75)]; pick = np.where(wild[i], g.integers(1, 5, len(i)), np.where(k[i] == 0, 2, np.where(g.random(len(i)) < .1, 4, g.integers(0, 2, len(i))))); put(x[i], z[i], ['tuft0', 'tuft1', 'stub0', 'weed0', 'weed1'], lambda n: .7 + .6 * g.random(n), None, pick); print('tufts', len(i))
T = np.array(things); hs = height(T[:, 0], T[:, 1]); tops = hs + np.array([json.load(open(R + 'public/land/countrytrees.json'))[n]['h'] * .85 for n in NAMES])[T[:, 2].astype(int)] * T[:, 3]
dv, lift = beyond(T[:, 0] - CX, T[:, 1] - CZ), tops / (beyond(T[:, 0] - CX, T[:, 1] - CZ) + 60); lane_ = road(T[:, 0], T[:, 1])[0] < 7; g5 = np.random.default_rng(4); drop = (dv < 420) & (lift > .045) & ~lane_ & (g5.random(len(T)) < np.where(T[:, 0] < 40, .74, .5)); T, hs, tops = T[~drop], hs[~drop], tops[~drop] # the near trees stand apart, so that fields and hills are seen between them
a, q = np.arctan2(T[:, 1] - 56, T[:, 0] - 141), np.hypot(T[:, 1] - 56, T[:, 0] - 141); g3 = np.random.default_rng(8); hide = (np.abs(a - .16) < .72) & (tops > 1.7 - q * (79.7 / 2050) * 1.02) & (g3.random(len(T)) < np.where(fbm(T[:, 0] / 90, T[:, 1] / 90, 2, 160) > .6, .25, .97)) & (hs < 20); T, hs = T[~hide], hs[~hide] # the household keeps its view of the sea open
for q in farms: near_ = np.hypot(T[:, 0] - q[0], T[:, 1] - q[1]) < 11 * q[3]; T, hs = T[~near_], hs[~near_]
print('things', len(T), {n: int((T[:, 2] == i).sum()) for n, i in ID.items()})
# what stands so near that it needs a body: olives, cypresses, pines and vines within sixty metres of the wall
x, z = yard(8.2, 8.2, 200); x += g.uniform(-.7, .7, len(x)); z += g.uniform(-.7, .7, len(x)); d = beyond(x - CX, z - CZ); h, s, f, dip, w, k = look(x, z); i = (k == 3) & (f['edge'] > 4) & (d > 7) & (d < 60) & clear(x, z); close = [(a, b, 0, .85 + .35 * g.random()) for a, b in zip(x[i], z[i])]
for x in np.arange(-22, -75, -12.5): close += [(x + g.uniform(-1, 1), 62 + 26 * math.sin((x + 8) / 210) * float(ss(0, 120, -8 - x)) + e * 5.2, 2, .85 + .3 * g.random()) for e in (-1, 1)]
x, z = scatter(500, 17, 60); f = fields(x, z); i = np.where((f['edge'] < 5) & clear(x, z, 7))[0]; i = i[thin(x[i], z[i], 44.)]; close += [(x[q], z[q], 1 if j % 4 == 0 and beyond(x[q] - CX, z[q] - CZ) > 34 else [0, 3, 3][j % 3], .8 + .35 * g.random()) for j, q in enumerate(i)]
x, z = scatter(26000, 3.5, 62); h, s, f, dip, w, k = look(x, z); lined = fbm(f['u'] / 38, f['v'] / 38, 2, 103); i = np.where((f['edge'] < 1.5) & (lined > .4) & clear(x, z, 4))[0]; i = i[thin(x[i], z[i], np.where(lined[i] > .55, 1.7, 3.6))]; close += [(x[q], z[q], 6 + g.integers(0, 5), .55 + .75 * g.random() ** 1.5) for q in i]
gx, gz = yard(.36, .36, 250); d = beyond(gx - CX, gz - CZ); on = (d > 5) & (d < 41); gx, gz, d = gx[on], gz[on], d[on]; f = fields(gx, gz); k = np.searchsorted([.25, .42, .58, .76, .9], f['r']); at = lambda q, per: np.abs(((q / per) % 1) - .5) * per < .18; i = np.where((k == 2) & (f['edge'] > 2.6) & clear(gx, gz, 4) & at(f['along'], 3.1) & at(f['across'], 2.05))[0]; i = i[np.argsort(d[i])][:2600]; close += [(gx[q], gz[q], 5 if f['rows'][q] else 4, g.uniform(.9, 1.1)) for q in i]
C = np.array(close); a, q = np.arctan2(C[:, 1] - 56, C[:, 0] - 141), np.hypot(C[:, 1] - 56, C[:, 0] - 141); C = C[~((np.abs(a - .16) < .72) & (C[:, 2] < 4) & (g3.random(len(C)) < .8))]; ch = height(C[:, 0], C[:, 1]); print('close', len(C), np.bincount(C[:, 2].astype(int)))
# ---- an aqueduct where it can be seen best: across a hollow, broadside to the villa, before the hills
ring = np.arange(1200) * 6. + 1; best = None
for _ in range(1500):
    a = g2.uniform(2.1, 4.3); q = g2.uniform(620, 1250); mx, mz = CX + math.cos(a) * q, CZ + math.sin(a) * q; t = a + math.pi / 2 + g2.uniform(-.5, .5); s = np.arange(-380, 381, 20.); x, z = mx + np.cos(t) * s, mz + np.sin(t) * s; h = height(x, z); level = np.percentile(h, 62) + 9; gap = level - h; ok = (gap > 5) & (gap < 21); m = len(s) // 2; lo = hi = m
    while lo > 0 and ok[lo - 1]: lo -= 1
    while hi < len(s) - 1 and ok[hi + 1]: hi += 1
    if hi - lo < 14: continue
    seen = 0
    for i in range(lo, hi + 1, 3): e = np.hypot(x[i] - 30, z[i] - 60); p = np.linspace(.3, .97, 14); seen += (height(30 + (x[i] - 30) * p, 60 + (z[i] - 60) * p) < 3 + (level - 3 - 3) * p).all()
    score = seen * 60 / q * 800
    if best is None or score > best[0]: best = (score, x[lo], z[lo], x[hi], z[hi], level, a)
print('aqueduct', best); s = np.arange(0, math.hypot(best[3] - best[1], best[4] - best[2]), 7.2); t = math.atan2(best[4] - best[2], best[3] - best[1]); arches = dict(x=best[1], z=best[2], turn=t, level=float(best[5]), step=7.2, feet=[round(float(q), 2) for q in height(best[1] + np.cos(t) * s, best[2] + np.sin(t) * s)])
dq = np.abs(-(T[:, 0] - best[1]) * math.sin(t) + (T[:, 1] - best[2]) * math.cos(t)); keep = dq > np.where(T[:, 3] > .3, 9, 0); T, hs = T[keep], hs[keep]
# ---- the net's heights: 2048 directions, close steps first
W = 2048; out = [-.7]
while out[-1] < FAR: q = out[-1]; out.append(q + max(1.6, min(.045 * (q + 26), 13 + .0055 * q)))
D = np.array(out); th = np.arange(W) / W * PI2; rim_ = 1 / np.maximum(np.abs(np.cos(th)) / HW, np.abs(np.sin(th)) / HD); rr = rim_[None] + D[:, None]; Y = np.zeros((len(D), W), np.float32)
with ThreadPoolExecutor(10) as ex: list(ex.map(lambda j: Y.__setitem__(j, height(CX + np.cos(th) * rr[j], CZ + np.sin(th) * rr[j])), range(len(D))))
open(R + 'sources/land/lay.bin', 'wb').write(np.array([len(D), W], '<f4').tobytes() + D.astype('<f4').tobytes() + Y.astype('<f4').tobytes()); print('net', Y.shape, Y.min(), Y.max())
# ---- the picture
WAYS = np.concatenate([np.linspace(0, 200, 4000, endpoint=False), np.geomspace(200, FAR * 1.01, 8000)]); STEPS = row(WAYS)
def sheet(w, hh):
    col = np.zeros((hh, w, 3), np.float32); nor = np.zeros((hh, w, 3), np.float32); th = (np.arange(w) + .5) / w * PI2; rim_ = 1 / np.maximum(np.abs(np.cos(th)) / HW, np.abs(np.sin(th)) / HD); B = 16
    def band(j0):
        v = (np.arange(j0, j0 + B) + .5) / hh; d = np.interp(v * SPAN, STEPS, WAYS); r = rim_[None] + d[:, None]; X, Z = CX + np.cos(th)[None] * r, CZ + np.sin(th)[None] * r; pa = r * PI2 / w; pd = deep(d)[:, None] / hh; px = np.maximum(np.sqrt(pa * pd), pd * .62 * ss(300, 2500, d)[:, None]); q = paint(X.ravel(), Z.ravel(), px.ravel()); S = X.shape; col[j0:j0 + B] = q['col'].reshape(*S, 3)
        g_ = q['grain'] * .5; lump = lambda x, z: tuft(x, z, q['grain']); x, z = X.ravel(), Z.ravel(); bx, bz = lump(x + g_, z) - lump(x - g_, z), lump(x, z + g_) - lump(x, z - g_); amp = q['lump'] * 1.15 + q['rock'] * .5; up = 1 + .5 * ss(120, 500, q['h']) * ss(7000, 4500, np.hypot(x - CX, z - CZ)); nx, nz = q['sx'] * up + bx * amp, q['sz'] * up + bz * amp; l = np.sqrt(nx ** 2 + nz ** 2 + 1); open_ = np.clip(1 - np.clip(q['dip'], 0, 1) * 1.9, .3, 1) * (1 - .55 * q['lump'] * ss(.55, .3, q['clump'])); nor[j0:j0 + B] = np.stack([-nx / l * .5 + .5, -nz / l * .5 + .5, open_], -1).reshape(*S, 3)
    with ThreadPoolExecutor(10) as ex: list(ex.map(band, range(0, hh, B)))
    # the shade under what stands there
    for (x, z, kk, s, *_), fat in zip(T, np.full(len(T), 1.)):
        n = NAMES[int(kk)]
        if n[:4] in ('tuft', 'stub', 'weed', 'vine'): continue
        X, Z = x - CX, z - CZ; d = float(beyond(np.array([X]), np.array([Z]))[0]); r = math.hypot(X, Z); wide = dict(oak=5.5, pine=4.2, oliv=2.7, cypr=1.3, popl=2.2, bush=1.5).get(n[:4], dict(oak=5.5).get(n[:3], 10.)) * s; wide = 13 * s if n[:4] in ('cops', 'wood', 'pine') and n[-2] == 's' or n[:4] in ('cops', 'wood') else wide
        i, j = (math.atan2(Z, X) / PI2 % 1) * w, float(row(max(d, 0))) / SPAN * hh; ri, rj = max(1., wide / (r * PI2 / w)), max(.8, wide * .55 / (deep(max(d, 0)) / hh)); a0, a1, b0, b1 = int(i - ri * 1.5), int(i + ri * 1.5) + 2, max(0, int(j - rj * 1.5)), min(hh, int(j + rj * 1.5) + 2)
        if b1 <= b0: continue
        yy, xx = np.mgrid[b0:b1, a0:a1]; col[b0:b1, xx[0] % w] *= (1 - .5 * ss(1.4, .4, np.hypot((xx - i) / ri, (yy - j) / rj)))[..., None]
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(R + 'sources/land/pack/country0_c.png'); Image.fromarray((np.clip(nor, 0, 1) * 255).astype(np.uint8)).resize((w // 2, hh // 2), Image.BOX).save(R + 'sources/land/pack/country0_n.png')
def pack(T, hs, seed): r = np.random.default_rng(seed); n = len(T); return b''.join([np.round((T[:, 0] + 8192) * 4).astype('<u2').tobytes(), np.round((T[:, 1] + 8192) * 4).astype('<u2').tobytes(), np.round((hs + 100) * 20).astype('<u2').tobytes(), T[:, 2].astype(np.uint8).tobytes(), np.clip(T[:, 3] * 100, 1, 255).astype(np.uint8).tobytes()] + ([np.where(T[:, 4] < 0, 255, np.clip(T[:, 4] / math.pi * 250, 0, 250)).astype(np.uint8).tobytes(), (T[:, 5] * 255).astype(np.uint8).tobytes()] if T.shape[1] > 4 else []))
T_ = np.argsort(np.hypot(T[:, 0] - CX, T[:, 1] - CZ)); T, hs = T[T_], hs[T_]; open(R + 'public/land/countrythings.bin', 'wb').write(pack(T, hs, 1) + pack(C, ch, 2)); rnd = lambda l: [[round(float(q), 2) for q in f] for f in l]
json.dump(dict(middle=[CX, CZ], half=[HW, HD], near=NEAR0, far=MID, span=SPAN, sea=SEA, turn=A, things=len(T), close=len(C), farms=rnd(farms), tombs=rnd(tombs), arches=arches), open(R + 'public/land/country.json', 'w')); sheet(8192, 1536); print('done')
