"""Leaf pictures for the land. Cuts the sprigs out of sources/land/sheets/*.png, builds side branches from them, and lays everything on three sheets.
python3 -I tools/land/atlas.py [trees garden low]  -> sources/land/atlas/{trees,garden,low}.png and atlas.json (where each picture lies, its true size in metres, and tight outlines for cards of 1, 2 and 3 bands)"""
import sys, site, os, json, math; sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
R = os.path.dirname(os.path.abspath(__file__)) + '/../../sources/land/'; os.makedirs(R + 'atlas', exist_ok=True); rng = np.random.default_rng(39)
sheets = {}
def cut(sheet, q, px=900):
    """One quarter of a sheet, trimmed to the plant, stalk at the bottom."""
    if sheet not in sheets: sheets[sheet] = Image.open(f'{R}sheets/{sheet}.png').convert('RGBA')
    a = sheets[sheet]; w, h = a.size[0] // 2, a.size[1] // 2; b = a.crop((q % 2 * w, q // 2 * h, q % 2 * w + w, q // 2 * h + h)); al = np.asarray(b)[..., 3].astype(float) / 255
    lab, n = ndimage.label(al > .12)
    if n > 1: s = ndimage.sum(al, lab, range(1, n + 1)); keep = np.isin(lab, [i + 1 for i in range(n) if s[i] > s.max() * .01]); al = al * keep
    ys, xs = np.where(al > .15); c = np.asarray(b).copy(); c[..., 3] = np.clip((al - .06) / .88, 0, 1) * 255; b = Image.fromarray(c).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); k = px / max(b.size)
    return b.resize((max(1, round(b.size[0] * k)), max(1, round(b.size[1] * k))), Image.LANCZOS) if k < 1 else b
def stalk(im):
    a = np.asarray(im)[..., 3]; r = a[int(a.shape[0] * .97):]; xs = np.where(r.max(0) > 90)[0]; return (float(xs.mean()) if len(xs) else im.size[0] / 2, im.size[1] - 2)
def shade(im, k, warm=0):
    a = np.asarray(im).astype(np.float32); a[..., :3] *= k; a[..., 0] *= 1 + warm; a[..., 2] *= 1 - warm; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def lay(canvas, im, at, deg, scale, k=1, flip=False, warm=0):
    """Puts a sprig with its stalk end at a point, leaning deg clockwise from upright, over what is there, with a soft shadow below it."""
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((max(2, round(im.size[0] * scale)), max(2, round(im.size[1] * scale))), Image.LANCZOS); sx, sy = stalk(im); d = int(math.hypot(*im.size) * 1.1) + 4; b = Image.new('RGBA', (2 * d, 2 * d)); b.alpha_composite(im, (round(d - sx), round(d - sy))); b = shade(b.rotate(-deg, Image.BICUBIC, center=(d, d)), k, warm)
    L = Image.new('RGBA', canvas.size); p = (round(at[0] - d), round(at[1] - d)); L.paste(b, p); m = np.asarray(L)[..., 3].astype(np.float32) / 255; m = ndimage.gaussian_filter(np.roll(m, (6, 5), (0, 1)), 5) * .5; c = np.asarray(canvas).astype(np.float32); c[..., :3] *= (1 - m)[..., None]; canvas.paste(Image.fromarray(c.astype(np.uint8))); canvas.alpha_composite(L)
def branch(sprigs, px, n, size, spread=(62, 18), stem=(92, 74, 52), bend=.12, seed=0, tip=1, colours=None, dark=.62, leafy=.12):
    """A side branch: a curved stem with sprigs on both sides, the lower and farther ones darker."""
    g = np.random.default_rng(seed); W, H = px; c = Image.new('RGBA', (W * 2, H * 2)); W2, H2 = W * 2, H * 2; b = g.uniform(-1, 1) * bend; pt = lambda t: (W2 * (.5 + b * math.sin(t * 2.6) * .8), H2 * (.985 - t * .64)); order = []
    from PIL import ImageDraw
    for i in range(n): t = leafy + (1 - leafy) * (i + .5) / n; order.append((t, -1 if i % 2 else 1))
    for layer in range(2):
        for t, s in order:
            lean = s * (spread[0] + (spread[1] - spread[0]) * t + g.uniform(-13, 13)) * (1 if layer else .62); im = sprigs[g.integers(len(sprigs))] if colours is None else sprigs[g.choice(len(sprigs), p=colours)]
            lay(c, im, pt(t), lean, size * H2 / im.size[1] * (1.12 - .34 * t) * g.uniform(.84, 1.14), dark + (1 - dark) * (layer * .75 + .25 * g.random()), g.random() < .5, g.uniform(-.03, .05))
        if layer == 0:
            d = ImageDraw.Draw(c); P = [pt(t / 24) for t in range(25)]
            for i in range(24): d.line([P[i], P[i + 1]], fill=stem + (255,), width=max(2, round(H2 * .013 * (1.15 - i / 24))))
    for k in range(tip): lay(c, sprigs[g.integers(len(sprigs))], pt(1), (k - (tip - 1) / 2) * 38 + g.uniform(-9, 9), size * H2 / sprigs[0].size[1] * .92, 1, g.random() < .5)
    a = np.asarray(c)[..., 3]; ys, xs = np.where(a > 40); return c.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def four(s, q=range(4), px=900): return [cut(s, i, px) for i in q]
olive, cyp, pine, pom, pear, bay, box = four('olive'), four('cypress'), four('pine'), four('pomegranate'), four('pear'), four('bay', (0, 1)), four('bay', (2, 3)); vine = four('vine'); rose = four('rose'); herbs = four('herbs'); grass = four('grass', px=1400); wild = four('wild'); leaf = four('vegleaf'); tall = four('vegtall'); figs = four('figacanthus', px=1300); fruit = four('fruit')
green = lambda im, a, b, c: Image.fromarray(np.clip(np.asarray(im).astype(np.float32) * (a, b, c, 1), 0, 255).astype(np.uint8))
pear = [green(i, .82, 1.02, .82) for i in pear]; olive = [shade(i, 1.06) for i in olive]
def thicket(sprigs, px, n, size, seed):
    """A solid tile of leaves, dark behind and light in front: the inside of a clipped hedge."""
    g = np.random.default_rng(seed); m = px // 4; c = Image.new('RGBA', (px + 2 * m, px + 2 * m), (14, 20, 9, 255))
    for i in range(n): lay(c, sprigs[g.integers(len(sprigs))], (g.uniform(0, px + 2 * m), g.uniform(m * .6, px + 2.6 * m)), g.uniform(-75, 75), size * px / sprigs[0].size[1] * g.uniform(.8, 1.15), .38 + .62 * (i / n) ** 1.1, g.random() < .5, g.uniform(-.03, .05))
    c = c.crop((m, m, m + px, m + px)); a = np.asarray(c).copy(); a[..., 3] = 255; return Image.fromarray(a)
# The trees' own pictures are built in true metres: every leaf keeps its real size, whether the picture is one spray for close by or a whole mass of leaves for farther off.
def bank(sprigs, tall, ppm, warm=.05, seed=0):
    """Each sprig at its true size, turned to sixteen leans, seen more or less from its end, in a few tones: ready to be laid down by the hundred."""
    g = np.random.default_rng(seed); out = []
    for im in sprigs:
        for q in range(16):
            k = tall * ppm / im.size[1] * g.uniform(.86, 1.12); v = im.transpose(Image.FLIP_LEFT_RIGHT) if q % 2 else im; v = v.resize((max(3, round(v.size[0] * k * g.uniform(.62, 1))), max(3, round(v.size[1] * k * (1 if q % 4 else g.uniform(.6, .85))))), Image.LANCZOS); t = g.uniform(-warm, warm); a = np.asarray(v).astype(np.float32); a[..., :3] *= g.uniform(.9, 1.1) * np.array([1 + t, 1, 1 - t], np.float32); out.append(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    return out
def press(c, im, at, deg, k):
    """Lays one sprig with its stalk end at a point, leaning deg clockwise from upright, dimmed to k; what lies under it falls into its shade."""
    sx, sy = stalk(im); d = int(math.hypot(*im.size)) + 9; b = Image.new('RGBA', (2 * d, 2 * d)); b.paste(im, (round(d - sx), round(d - sy))); b = np.asarray(b.rotate(-deg, Image.BICUBIC, center=(d, d))).astype(np.float32) / 255; x, y = round(at[0]) - d, round(at[1]) - d; H, W_ = c.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + 2 * d), min(H, y + 2 * d)
    if x1 <= x0 or y1 <= y0: return
    b = b[y0 - y:y1 - y, x0 - x:x1 - x]; w = c[y0:y1, x0:x1]; m = ndimage.gaussian_filter(np.roll(b[..., 3], (5, 3), (0, 1)), 4) * .42; w[..., :3] *= (1 - m)[..., None]; al = b[..., 3:]; w[..., :3] = w[..., :3] * (1 - al) + b[..., :3] * k * al; w[..., 3:] = np.maximum(w[..., 3:], al)
def twig(c, P, w0, w1, stem, k=1):
    """A bare stem along points, thinner towards its end, lighter along its middle."""
    from PIL import ImageDraw
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); n = len(P) - 1
    for f, q in ((1, .72), (.55, 1.12)):
        for i in range(n): d.line([tuple(P[i]), tuple(P[i + 1])], fill=tuple(int(min(255, v * k * q)) for v in stem) + (255,), width=max(1, round((w0 + (w1 - w0) * i / n) * f)))
    c[:] = np.asarray(im).astype(np.float32) / 255
def trim(c): a = c[..., 3]; ys, xs = np.where(a > .16); return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def spray(sprigs, tall, long, arms, reach, ppm=1300, stem=(92, 74, 52), seed=0, dark=.6, open=(68, 30), each=(2, 3), curl=.16, tip=2, thick=.011):
    """The end of a branch, long metres of it: a bent stem, side twigs that fork off left and right, a few sprigs on each, sky between them. Returns the picture and its height in metres."""
    g = np.random.default_rng(seed); B = bank(sprigs, tall, ppm, seed=seed); N = int((long + reach * 1.4 + tall * 2) * ppm * 1.25); c = np.zeros((N, N, 4), np.float32); b = g.choice([-1, 1]) * curl * g.uniform(.6, 1.2); pt = lambda t: np.array([N / 2 + b * long * ppm * math.sin(t * 2.4), N * .97 - t * long * ppm]); A = []
    for i in range(arms): t = .16 + .8 * (i + g.uniform(.1, .7)) / arms; s = 1 if (i + seed) % 2 else -1; deg = s * (open[0] + (open[1] - open[0]) * t + g.uniform(-12, 12)); l = reach * (1.08 - .62 * t) * g.uniform(.6, 1.15); A.append((g.random(), t, deg, l))
    A.sort(); lay_ = []
    for z, t, deg, l in A:
        r = math.radians(deg); o = pt(t); bow = g.uniform(-.25, .35) * np.sign(deg); P = [o + np.array([math.sin(r - bow * q), -math.cos(r - bow * q)]) * l * ppm * q for q in np.linspace(0, 1, 7)]; lay_.append((z, P, math.degrees(r - bow)))
    main = [pt(q) for q in np.linspace(0, 1, 20)]
    for z, P, deg in lay_[:len(lay_) // 2]: sprigs_on(c, g, B, P, deg, z, dark, each, ppm, thick, stem)
    twig(c, main, thick * ppm, thick * ppm * .4, stem)
    for z, P, deg in lay_[len(lay_) // 2:]: sprigs_on(c, g, B, P, deg, z, dark, each, ppm, thick, stem)
    for k in range(tip): press(c, B[g.integers(len(B))], pt(1 - .06 * k), (k - (tip - 1) / 2) * 44 + g.uniform(-12, 12), 1)
    im = trim(c); return im, im.size[1] / ppm
def sprigs_on(c, g, B, P, deg, z, dark, each, ppm, thick, stem):
    twig(c, P, thick * ppm * .5, thick * ppm * .25, stem, dark + (1 - dark) * z); n = g.integers(each[0], each[1] + 1)
    for j in range(n): q = (j + .55) / n; k = P[min(6, round(q * 6))]; press(c, B[g.integers(len(B))], k, deg + (0 if j == n - 1 else (-1) ** j * g.uniform(28, 58)) + g.uniform(-10, 10), (dark + (1 - dark) * (z * .7 + .3 * q)) * g.uniform(.94, 1.06))
def mass(sprigs, tall, wide, high, n, ppm=520, stem=(92, 74, 52), seed=0, dark=.42, fan=96, gaps=.34, up=0):
    """A whole bough seen from some way off: leaves of true size by the hundred, dark and deep behind, bright at the outside, ragged at the edge and with holes in it. up leans all sprigs towards upright."""
    g = np.random.default_rng(seed); B = bank(sprigs, tall, ppm, seed=seed); N = int((max(wide, high) + tall * 2.4) * ppm * 1.1); c = np.zeros((N, N, 4), np.float32); o = np.array([N / 2, N * .93]); W2 = wide / 2 * ppm; H2 = high * ppm; hole = ndimage.gaussian_filter(g.standard_normal((N, N)), ppm * tall * .42, mode='wrap'); hole = np.argsort(np.argsort(hole[::8, ::8].ravel())).reshape(hole[::8, ::8].shape) / hole[::8, ::8].size; S = []
    lump = [(g.uniform(-1, 1) * 1.25, g.uniform(.55, 1)) for _ in range(7)]
    for i in range(n * 3):
        a = g.uniform(-1, 1) * math.radians(fan); rho = g.random() ** .56 * min(1, .74 + .3 * max(0, max(1 - abs(a - x) / .38 for x, _ in lump))); p = o + np.array([math.sin(a) * W2, -(math.cos(a) * .5 + .5) * H2]) * rho + g.normal(0, .02 * ppm, 2); y, x = int(np.clip(p[1], 0, N - 1)) // 8, int(np.clip(p[0], 0, N - 1)) // 8
        if hole[min(y, hole.shape[0] - 1), min(x, hole.shape[1] - 1)] < gaps * (.4 + .8 * rho): continue
        S.append((g.random() * .75 + .25 * rho, p, a, rho))
        if len(S) >= n: break
    S.sort(key=lambda q: q[0]); m = len(S)
    for i in range(9): a = math.radians(fan) * (i / 8 * 2 - 1) * .8 + g.uniform(-.1, .1); l = g.uniform(.4, .62); e = o + np.array([math.sin(a) * W2, -(math.cos(a) * .5 + .5) * H2]) * l; twig(c, [o + (e - o) * q + np.array([math.sin(q * 3 + i) * .012 * ppm, 0]) for q in np.linspace(0, 1, 8)], .012 * ppm, .004 * ppm, stem, .7)
    for i, (z, p, a, rho) in enumerate(S): f = (i + .5) / m; press(c, B[g.integers(len(B))], p, math.degrees(a) * .8 * (1 - up) + g.uniform(-34, 34), (dark + (1 - dark) * f ** .8) * (.8 + .2 * rho))
    im = trim(c); return im, im.size[1] / ppm
def litter(wide, n, ppm=900, seed=0, extra=()):
    """Dead needles lying on the ground by twos as they fall, seen from above, with a few chips of bark: thick in the middle over the dark crumb of older ones, single ones at the rim."""
    from PIL import ImageDraw
    g = np.random.default_rng(seed); N = int(wide * ppm * 1.3); c = np.zeros((N, N, 4), np.float32); y, x = np.mgrid[:N, :N] / N - .5; cloud = sum(np.asarray(Image.fromarray(g.random((k, k)).astype(np.float32)).resize((N, N), Image.BICUBIC)) * w for k, w in ((9, .45), (28, .33), (110, .22))); far = np.hypot(x, y) * 2.6; duff = np.clip((cloud - .2 - far * .62) * 14, 0, 1); grit = np.asarray(Image.fromarray(g.random((N // 5, N // 5)).astype(np.float32)).resize((N, N), Image.BICUBIC)); c[..., :3] = np.array([92, 68, 48]) / 255 * (.62 + .7 * grit * cloud * 1.6)[..., None]; c[..., 3] = duff; im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); tones = np.array([(150, 112, 78), (122, 90, 64), (174, 138, 98), (98, 74, 56), (138, 118, 92)])
    for i in range(n):
        r = abs(g.normal(0, .43)); a = g.uniform(0, 6.2832); r *= .75 + .3 * math.sin(a * 3 + seed) + .18 * math.sin(a * 5); x, y = N / 2 + math.cos(a) * r * wide / 2 * ppm, N / 2 + math.sin(a) * r * wide / 2 * ppm; t = g.uniform(0, 6.2832); f = i / n
        for s in (-1, 1): l = g.uniform(.08, .13) * ppm; q = t + s * g.uniform(.05, .2); P = [(x + math.cos(q + s * u * .16) * l * u, y + math.sin(q + s * u * .16) * l * u) for u in (0, .35, .7, 1)]; d.line(P, fill=tuple(int(v) for v in tones[g.integers(5)] * (.5 + .55 * f) * g.uniform(.85, 1.1)) + (255,), width=max(2, round(.0032 * ppm)))
        if i % 60 == 0: w, h = g.uniform(.008, .02, 2) * ppm; d.ellipse((x - w, y - h, x + w, y + h), fill=tuple(int(v * .7) for v in tones[g.integers(5)]) + (255,))
    im = trim(np.asarray(im).astype(np.float32) / 255); return im, im.size[1] / ppm
def tuft(photo, seed, n=74, px=900):
    """A shoot of the stone pine as one sees it from below: the photograph as its dark heart, and round it needles a little stouter than in life, light and dark by turns, so that they do not melt into a blot at ten paces."""
    from PIL import ImageDraw
    g = np.random.default_rng(seed); S = 2; N = px * S; im = Image.new('RGBA', (N, N)); k = .66 * N / photo.size[1]; p = shade(photo.resize((round(photo.size[0] * k), round(photo.size[1] * k)), Image.LANCZOS), .55); sx, sy = stalk(p); im.alpha_composite(p, (round(N / 2 - sx), round(N * .98 - sy))); d = ImageDraw.Draw(im); lo, hi = np.array([58, 84, 38], float), np.array([140, 164, 90], float)
    for i in range(n):
        f = i / n; u = g.random() ** .8; o = np.array([N / 2, N * (.9 - .34 * u)]); a = math.radians((112 - 88 * u) * g.uniform(-1, 1)); l = N * g.uniform(.38, .54) * (1 - .12 * u); b = g.uniform(-.3, .3) + .25 * math.sin(a) * -1; w = N * g.uniform(.0085, .0125); P = [o + l * t * np.array([math.sin(a + b * t), -math.cos(a + b * t)]) for t in (0, .3, .6, 1)]; W = [w * .8, w, w * .8, w * .12]; L_, R_ = [], []
        for j in range(4): e = P[min(3, j + 1)] - P[max(0, j - 1)]; e = np.array([-e[1], e[0]]) / (np.hypot(*e) + 1e-6) * W[j]; L_.append(tuple(P[j] + e)); R_.append(tuple(P[j] - e))
        c = lo + (hi - lo) * np.clip((.15 + .85 * f) * g.uniform(.55, 1.1), 0, 1); d.polygon(L_ + R_[::-1], fill=tuple(int(v) for v in c) + (255,))
    b = im.resize((px, px), Image.LANCZOS); al = np.asarray(b)[..., 3]; ys, xs = np.where(al > 30); return b.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
def fallen(wide, n, tones, long=.055, ppm=700, seed=0):
    """Leaves that have come down, lying scattered in the grass: each a small blade with a midrib, some curled up."""
    from PIL import ImageDraw
    g = np.random.default_rng(seed); N = int(wide * ppm * 1.2); im = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(im); tones = np.array(tones, float)
    for i in range(n):
        r = min(.98, abs(g.normal(0, .5))); a = g.uniform(0, 6.2832); o = N / 2 + np.array([math.cos(a), math.sin(a)]) * r * wide / 2 * ppm; t = g.uniform(0, 6.2832); l = long * g.uniform(.7, 1.15) * ppm; w = l * g.uniform(.16, .34); e = np.array([math.cos(t), math.sin(t)]); q = np.array([-e[1], e[0]]); c = tones[g.integers(len(tones))] * g.uniform(.7, 1.08); T = np.linspace(0, 1, 9); prof = np.sin(T ** .8 * math.pi) ** .8
        for s in (1, -1): d.polygon([tuple(o + e * l * v + q * s * w * p_) for v, p_ in zip(T, prof)] + [tuple(o + e * l * v) for v in T[::-1]], fill=tuple(int(min(255, v * (1.08 if s > 0 else .84))) for v in c) + (255,))
        d.line([tuple(o - e * l * .25), tuple(o + e * l * .95)], fill=tuple(int(v * .62) for v in c) + (255,), width=2)
    im = trim(np.asarray(im).astype(np.float32) / 255); return im, im.size[1] / ppm
def leaves(names, tall, long, n, ppm, seed, stem=(120, 110, 92)):
    """Large single leaves on long stalks round the end of a stout twig, as on a fig."""
    g = np.random.default_rng(seed); B = bank(names, tall, ppm, seed=seed); N = int((long + tall * 2.6) * ppm); c = np.zeros((N, N, 4), np.float32); pt = lambda t: np.array([N / 2 + math.sin(t * 2) * .05 * ppm, N * .96 - t * long * ppm]); S = [(.25 + .75 * (i + .5) / n, (-1) ** i) for i in range(n)]
    for i, (t, s) in enumerate(S[::2] + [(-1, 0)] + S[1::2] + [(1, 0)]):
        if t < 0: twig(c, [pt(q) for q in np.linspace(0, 1, 12)], .016 * ppm, .009 * ppm, stem); continue
        press(c, B[g.integers(len(B))], pt(t), s * (86 - 50 * t) + g.uniform(-16, 16), .66 + .34 * i / n)
    im = trim(c); return im, im.size[1] / ppm
# name: picture, longest side in the sheet (pixels), true height in metres
W = sys.argv[1:] or ['trees', 'garden', 'low']
def big(p, px): return (p[0], px, p[1])
if 'trees' in W: # bay, cypress and pine came out darker than their neighbours in the studio
    oliveleaf = [olive[0], olive[1], olive[3], olive[0], olive[2]]; soft = [green(i, 1.12, 1.03, .9) for i in pom]; ripe = [green(i, 1.25, 1.02, .85) for i in pear[:1]] + pear; bay, cyp, pine = ([Image.fromarray(np.dstack([np.clip(np.asarray(i)[..., :3].astype(np.float32) * k, 0, 255).astype(np.uint8), np.asarray(i)[..., 3]])) for i in s] for s, k in ((bay, 1.2), (cyp, 1.2), (pine, 1.14))); pine = [tuft(p, i) for i, p in enumerate(pine)]; twigwood = (104, 92, 78)
T = 'trees' in W and dict(
  wallbay=(thicket(bay, 420, 150, .34, 31), 320, .72), wallcyp=(thicket(cyp, 420, 330, .26, 34), 250, .75),
  olive0=big(spray(oliveleaf, .15, .36, 7, .2, seed=1, stem=twigwood, curl=.2), 580), olive1=big(spray(oliveleaf, .15, .4, 8, .19, seed=2, stem=twigwood, curl=.24), 580), olive2=big(spray(oliveleaf, .145, .3, 6, .22, seed=3, stem=twigwood, curl=.12, open=(80, 36)), 560), oliveM0=big(mass(oliveleaf, .15, 1.15, .95, 185, seed=21, stem=twigwood, gaps=0.2), 440), oliveM1=big(mass(oliveleaf, .15, 1.0, 1.05, 175, seed=22, stem=twigwood, gaps=0.24), 430),
  cypress0=big(spray(cyp, .2, .5, 11, .12, seed=4, open=(38, 14), each=(1, 2), curl=.05, tip=1, dark=.55), 540), cypress1=big(spray(cyp, .19, .42, 9, .14, seed=5, open=(44, 16), each=(1, 2), curl=.09, tip=2, dark=.55), 500), cypressM0=big(mass(cyp, .2, .62, 1.3, 150, seed=23, up=.55, fan=70, gaps=0.12), 480), cypressM1=big(mass(cyp, .2, .7, 1.15, 150, seed=24, up=.5, fan=76, gaps=0.14), 450),
  pine0=big(spray(pine, .145, .36, 11, .19, seed=6, open=(74, 40), each=(1, 2), curl=.14, dark=.55, thick=.014), 420), pine1=big(spray(pine, .14, .44, 14, .19, seed=7, open=(80, 34), each=(1, 2), curl=.1, dark=.55, thick=.014), 440), pine2=big(spray(pine, .15, .23, 8, .17, seed=8, open=(70, 40), each=(1, 1), curl=.1, dark=.6, thick=.014), 340), pineM0=big(mass(pine, .135, 1.5, .95, 360, seed=25, up=.5, gaps=0.1, dark=.36), 480), pineM1=big(mass(pine, .135, 1.3, 1.05, 340, seed=26, up=.5, gaps=0.12, dark=.36), 470),
  litter=big(litter(1.2, 2600, seed=9), 440), fallen=big(fallen(1.5, 210, [(196, 150, 60), (170, 118, 52), (132, 92, 54), (150, 140, 62), (110, 116, 52), (188, 128, 48)], seed=19), 420),
  pom0=big(spray(soft, .16, .3, 6, .2, seed=10, curl=.2), 460), pom1=big(spray(pom, .16, .34, 7, .18, seed=11, curl=.22), 460), pomM=big(mass(pom + soft, .16, 1.0, .9, 160, seed=27, gaps=0.2), 390),
  pear0=big(spray(pear, .17, .3, 6, .19, seed=12), 540), pear1=big(spray(ripe, .165, .34, 7, .18, seed=13, curl=.2), 540), pearM=big(mass(pear, .17, 1.05, .95, 170, seed=44, gaps=0.08), 400),
  bay0=big(spray(bay, .17, .32, 7, .17, seed=14, dark=.66), 530), bay1=big(spray(bay, .165, .36, 8, .16, seed=15, curl=.2, dark=.66), 530), bay2=big(spray(bay, .17, .22, 5, .16, seed=16, open=(76, 36), dark=.66), 460), bayM0=big(mass(bay, .17, 1.05, .95, 165, seed=41, dark=.5, gaps=0.14), 410), bayM1=big(mass(bay, .17, .95, 1.05, 165, seed=30, dark=.5, gaps=0.22), 410),
  fig0=big(leaves([figs[0], figs[0], green(figs[0], 1.1, 1.05, .8)], .2, .26, 9, 1100, 31), 470), fig1=big(leaves([figs[0], figs[0], figs[1], figs[0]], .2, .3, 9, 1100, 32), 470), figM=big(mass([figs[0], figs[0], figs[0], figs[1]], .2, 1.1, .95, 110, seed=33, gaps=0.16), 390),
  f_pom=(fruit[0], 190, .095), f_quince=(fruit[1], 190, .1), f_pear=(fruit[2], 190, .11), f_fig=(fruit[3], 150, .06),
  sward0=(grass[0], 300, .62), sward2=(grass[2], 300, .42), sward3=(grass[3], 260, .17)) # the tufts at the foot of a tree, on its own sheet so that they cost no drawing of their own
G = 'garden' in W and dict(
  wallbox=(thicket(box, 420, 210, .3, 32), 405, .34),
  vine0=(vine[0], 400, .17), vine1=(vine[1], 400, .165), vine2=(vine[2], 400, .15), vine3=(vine[3], 400, .15), cane0=(branch(vine, (460, 640), 9, .27, spread=(75, 35), stem=(120, 86, 52), seed=13, tip=1, colours=[.55, .27, .09, .09]), 640, .86), cane1=(branch(vine, (460, 640), 10, .25, spread=(75, 35), stem=(120, 86, 52), seed=14, tip=2, colours=[.5, .3, .08, .12]), 640, .9),
  box0=(branch(box, (440, 470), 11, .36, spread=(60, 25), seed=15, tip=3, leafy=.02), 500, .26), box1=(branch(box, (440, 470), 12, .35, spread=(60, 25), seed=16, tip=3, leafy=.02), 500, .26),
  rose0=(rose[0], 420, .34), rose1=(rose[1], 420, .34), bloom=(rose[2], 300, .085), bud=(rose[3], 300, .13), acan0=(figs[2], 560, .62), acan1=(figs[3], 560, .58), myrtle=(herbs[0], 380, .2), rosemary=(herbs[1], 380, .2), ivy=(herbs[2], 400, .3), sage=(herbs[3], 360, .18), myrtle1=(branch([herbs[0]], (300, 420), 9, .38, seed=17, tip=2), 440, .36))
L = 'low' in W and dict(grass0=(grass[0], 640, .62), grass1=(grass[1], 640, .6), grass2=(grass[2], 620, .42), grass3=(grass[3], 620, .17), cabbage=(leaf[0], 380, .3), chard=(leaf[1], 380, .36), lettuce=(leaf[2], 360, .24), cardoon=(leaf[3], 460, .75), leek=(tall[0], 420, .5), mint=(tall[1], 380, .34), parsley=(tall[2], 380, .28), onion=(tall[3], 380, .36), cyclamen=(wild[0], 380, .14), thistle=(wild[1], 420, .85), fennel=(wild[2], 480, 1.25), crocus=(wild[3], 360, .13))
def bands(mask, n):
    """Half open outline: for n+1 heights from the bottom the left and right edge (0..1), such that straight lines between them hold the whole picture."""
    h, w = mask.shape; lo = np.full(h, np.inf); hi = np.full(h, -np.inf); rows = np.where(mask.any(1))[0]
    for y in rows: xs = np.where(mask[y])[0]; lo[y], hi[y] = xs[0], xs[-1] + 1
    t = 1 - (np.arange(h) + .5) / h; k = np.arange(n + 1) / n; ok = np.isfinite(lo); L_ = np.interp(k, t[ok][::-1], lo[ok][::-1]); H_ = np.interp(k, t[ok][::-1], hi[ok][::-1])
    for _ in range(400):
        l, r = np.interp(t, k, L_), np.interp(t, k, H_); bl, br = np.where(ok, l - lo, -9), np.where(ok, hi - r, -9); i, j = bl.argmax(), br.argmax()
        if bl[i] <= .5 and br[j] <= .5: break
        for b, q, e, s in ((bl[i], i, L_, -1), (br[j], j, H_, 1)):
            if b > .5: a = min(n - 1, int(t[q] * n)); f = t[q] * n - a; e[a] += s * b * (1 - f) * .6 + s * .2 * (f < .5); e[a + 1] += s * b * f * .6 + s * .2 * (f >= .5)
    return [[round(float(max(0, a) / w), 4), round(float(min(w, b) / w), 4)] for a, b in zip(L_, H_)]
def fill(rgba):
    """Carries leaf colour out into the see-through part, so edges never show black."""
    a = rgba[..., 3] > 110; i = ndimage.distance_transform_edt(~a, return_distances=False, return_indices=True); rgba[..., :3] = rgba[..., :3][i[0], i[1]]; return rgba
out = json.load(open(R + 'atlas/atlas.json')) if len(W) < 3 else {}; pad = 10; SIZE = dict(trees=(4096, 2048), garden=(2048, 2048), low=(2048, 2048)) # wide, high
for name, S in (('trees', T), ('garden', G), ('low', L)):
    if not S: continue
    items = []
    for k, (im, px, m) in S.items(): s = px / max(im.size); im = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS); items.append((k, im, m))
    items.sort(key=lambda q: (q[0].startswith('wall'), -q[1].size[1])); N, high = SIZE[name]; sheet = Image.new('RGBA', (N, high)); used = 0; g = np.random.default_rng(1); best = None
    for go in range(1 if name != 'trees' else 160): # lowest free place along the skyline; the crowded sheet is tried in several orders
        order = items if not go else sorted(items, key=lambda q: -q[1].size[1] * g.uniform(.75, 1.25)); sky = np.zeros(N, int); laid = []
        for k, im, m in order: w, h = im.size[0] + pad * 2, im.size[1] + pad * 2; tops = np.array([sky[i:i + w].max() for i in range(0, N - w + 1, 16 if go else 4)]); x = int(tops.argmin()) * (16 if go else 4); y = int(tops[x // (16 if go else 4)]); sky[x:x + w] = y + h; laid.append((k, im, m, x, y))
        if best is None or sky.max() < best[0]: best = (int(sky.max()), laid)
        if best[0] <= high: break
    assert best[0] <= high, (name, 'does not fit', best[0])
    for k, im, m, x, y in best[1]:
        w, h = im.size[0] + pad * 2, im.size[1] + pad * 2; sheet.paste(im, (x + pad, y + pad)); a = np.asarray(im)[..., 3] > 60; sx, _ = stalk(im); used += w * h
        out[k] = dict(sheet=name, at=[(x + pad) / N, (y + pad) / high, im.size[0] / N, im.size[1] / high], w=round(m * im.size[0] / im.size[1], 4), h=m, stalk=round(sx / im.size[0], 3), full=round(float(a.mean()), 3), bands={n: bands(a, n) for n in (1, 2, 3)})
    c = fill(np.asarray(sheet).copy()); Image.fromarray(c).save(f'{R}atlas/{name}.png'); print(name, len(items), 'pictures', f'{used / N / high:.0%} used', 'tallest', best[0])
json.dump(out, open(R + 'atlas/atlas.json', 'w'), indent=0)
