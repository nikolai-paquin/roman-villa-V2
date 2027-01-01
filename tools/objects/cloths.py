"""Makes the flat riches of the house from pictures: animal skins, a carpet, wall hangings, a framed painting, and the marble bases that statues stand on.
Usage: python3 tools/objects/cloths.py [name ...]   reads sources/objects/ref_<picture>.png, writes sources/objects/<name>.glb at true size (y up, front to +z). Then: node tools/objects/intake.mjs <name>
Skins thrown over furniture (leopardthrow, bearthrow, couchthrow) go on from there through drape.py."""
import json, os, struct, sys, io
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../sources/objects')); TEX = S + '/../proof/tex/'

# ---------------------------------------------------------------- writing
class Glb:
    def __init__(s): s.bin = b''; s.views = []; s.acc = []; s.images = []; s.textures = []; s.mats = []; s.prims = []
    def view(s, b, target=None):
        while len(s.bin) % 4: s.bin += b'\0'
        v = dict(buffer=0, byteOffset=len(s.bin), byteLength=len(b)); v.update({'target': target} if target else {}); s.bin += b; s.views.append(v); return len(s.views) - 1
    def array(s, a, kind, target=34962):
        a = np.ascontiguousarray(a); v = s.view(a.tobytes(), target); d = dict(bufferView=v, componentType=5125 if a.dtype == np.uint32 else 5126, count=len(a) if a.ndim > 1 else a.size, type=kind)
        if kind == 'VEC3': d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        s.acc.append(d); return len(s.acc) - 1
    def picture(s, im, fmt='JPEG'):
        b = io.BytesIO(); im.convert('RGB').save(b, fmt, **({'quality': 95} if fmt == 'JPEG' else {})); s.images.append(dict(bufferView=s.view(b.getvalue()), mimeType='image/' + fmt.lower())); s.textures.append(dict(source=len(s.images) - 1, sampler=0)); return len(s.textures) - 1
    def material(s, name, colour=None, relief=None, rough=.9, tint=(1, 1, 1), both=False):
        m = dict(name=name, doubleSided=both, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=rough, baseColorFactor=[*tint, 1]))
        if colour is not None: m['pbrMetallicRoughness']['baseColorTexture'] = dict(index=s.picture(colour))
        if relief is not None: m['normalTexture'] = dict(index=s.picture(relief, 'PNG'))
        s.mats.append(m); return len(s.mats) - 1
    def add(s, pos, nrm, uv, tri, mat): s.prims.append(dict(attributes=dict(POSITION=s.array(np.asarray(pos, np.float32), 'VEC3'), NORMAL=s.array(np.asarray(nrm, np.float32), 'VEC3'), TEXCOORD_0=s.array(np.asarray(uv, np.float32), 'VEC2')), indices=s.array(np.asarray(tri, np.uint32).ravel(), 'SCALAR', 34963), material=mat))
    def write(s, name):
        while len(s.bin) % 4: s.bin += b'\0'
        j = json.dumps(dict(asset=dict(version='2.0', generator='roman-villa cloths.py'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], meshes=[dict(primitives=s.prims)], materials=s.mats, textures=s.textures, images=s.images, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=s.acc, bufferViews=s.views, buffers=[dict(byteLength=len(s.bin))])).encode(); j += b' ' * (-len(j) % 4)
        f = f'{S}/{name}.glb'; open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.bin)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.bin), 0x4E4942) + s.bin)
        p = np.concatenate([np.array([s.acc[q['attributes']['POSITION']][k] for k in ('min', 'max')]) for q in s.prims]); print(f'{name}: {sum(s.acc[q["indices"]]["count"] for q in s.prims) // 3} triangles, {(p.max(0) - p.min(0)).round(3).tolist()} m, {os.path.getsize(f) // 1024} KB')

def normals(p, t):
    n = np.zeros_like(p); f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    for k in range(3): np.add.at(n, t[:, k], f)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def relief(im, strength, fine=1.2, broad=14):
    """A normal map from the light and dark of a picture: every hair and thread stands up a little."""
    g = np.asarray(im.convert('L'), np.float32) / 255; h = nd.gaussian_filter(g, fine) - nd.gaussian_filter(g, broad); dx = nd.sobel(h, 1) * strength; dy = nd.sobel(h, 0) * strength; n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); return Image.fromarray(((n * .5 + .5) * 255).astype(np.uint8))
def noise(x, z, size, seed):
    """Smooth hills and hollows, about 1 high, this many metres across."""
    g = np.random.default_rng(seed); f = nd.gaussian_filter(g.normal(size=(96, 96)), 1.6, mode='wrap'); f /= f.std() * 2; return nd.map_coordinates(f, [np.asarray(z) / size * 3.2 + 40, np.asarray(x) / size * 3.2 + 40], order=3, mode='wrap')

# ---------------------------------------------------------------- skins
def cutout(name, white=236):
    """The picture without its white ground: where the hide is, how far inside its edge every dot lies, and its colours carried on past the edge."""
    im = Image.open(f'{S}/ref_{name}.png').convert('RGB'); a = np.asarray(im).astype(np.int16); pale = (a.min(2) > white) & (a.max(2) - a.min(2) < 14); lab, n = nd.label(pale); edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); bg = np.isin(lab, edge[edge > 0])
    m = nd.binary_opening(~bg, iterations=2); lab, n = nd.label(m); m = lab == 1 + np.argmax(nd.sum(m, lab, range(1, n + 1))); m = nd.binary_fill_holes(m)
    inside = nd.distance_transform_edt(m); outside, at = nd.distance_transform_edt(~nd.binary_erosion(m, iterations=5), return_indices=True); c = a[at[0], at[1]].astype(np.uint8); return Image.fromarray(c), m, inside - nd.distance_transform_edt(~m)
def skin(name, long, step=.016):
    """A hide as a net of triangles cut along its own edge, lying flat: x across, z along, the head towards -z. Returns points, picture places, triangles and the depth inside the edge (metres)."""
    im, m, d = cutout(name); ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); k = long / (y1 - y0); H, W = d.shape; d = nd.gaussian_filter(d.astype(np.float32), 1.5)
    nx, nz = int((x1 - x0 + 16) * k / step) + 2, int((y1 - y0 + 16) * k / step) + 2; gx = np.linspace(x0 - 8, x1 + 8, nx); gy = np.linspace(y0 - 8, y1 + 8, nz); X, Y = np.meshgrid(gx, gy); D = nd.map_coordinates(d, [Y, X], order=1, mode='nearest')
    P = np.stack([X.ravel(), Y.ravel()], 1); V = D.ravel(); id = np.arange(nx * nz).reshape(nz, nx); a, b, c, e = id[:-1, :-1].ravel(), id[:-1, 1:].ravel(), id[1:, 1:].ravel(), id[1:, :-1].ravel(); odd = (np.add.outer(np.arange(nz - 1), np.arange(nx - 1)) % 2).ravel().astype(bool)
    T = np.concatenate([np.where(odd[:, None], np.stack([a, e, c], 1), np.stack([a, e, b], 1)), np.where(odd[:, None], np.stack([a, c, b], 1), np.stack([b, e, c], 1))]); keep = (V[T] > 0).sum(1); out = [T[keep == 3]]; pts = [P]; more = {}; n = len(P); extra = []
    def cut(i, j):
        nonlocal n; q = (min(i, j), max(i, j))
        if q not in more: t = V[i] / (V[i] - V[j]); extra.append(P[i] + (P[j] - P[i]) * t); more[q] = n; n += 1
        return more[q]
    rest = []
    for t in T[(keep > 0) & (keep < 3)]:
        poly = []
        for i, j in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if V[i] > 0: poly.append(i)
            if (V[i] > 0) != (V[j] > 0): poly.append(cut(i, j))
        rest += [(poly[0], poly[q], poly[q + 1]) for q in range(1, len(poly) - 1)]
    T = np.concatenate(out + [np.array(rest)]); P = np.concatenate([P, np.array(extra)]); used, T = np.unique(T, return_inverse=True); T = T.reshape(-1, 3); P = P[used]; depth = np.maximum(nd.map_coordinates(d, [P[:, 1], P[:, 0]], order=1), 0) * k
    return im, np.stack([(P[:, 0] - (x0 + x1) / 2) * k, np.zeros(len(P)), (P[:, 1] - (y0 + y1) / 2) * k], 1), np.stack([(P[:, 0] + .5) / W, (P[:, 1] + .5) / H], 1), T, depth
def hide(name, out, long, thick, waves, seed, strength, lay=True):
    im, p, uv, t, depth = skin(name, long); edge = 1 - np.exp(-depth / .035)
    if lay: p[:, 1] = .003 + thick * edge + waves * edge * (.5 + .5 * noise(p[:, 0], p[:, 2], .55, seed)) + waves * .9 * np.exp(-depth / .09) * np.maximum(0, noise(p[:, 0], p[:, 2], .3, seed + 9)) # and here and there the edge curls up
    g = Glb(); g.add(p, normals(p, t), uv, t, g.material(name, im, relief(im, strength), .96, both=True)); g.write(out)

# ---------------------------------------------------------------- woven things
def sheet(nx, ny): # corner numbers and two triangles to a square, row by row from the top
    i = np.arange(nx * ny).reshape(ny, nx); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); return np.concatenate([np.stack([a, d, b], 1), np.stack([b, d, c], 1)])
def carpet():
    im, m, d = cutout('carpet', 214); ys, xs = np.nonzero(m); W, H = im.size; long = 3.3; im, p, uv, t, depth = skin_from(im, m, d, long, .03); e = 1 - np.exp(-depth / .012); p[:, 1] = .002 + .009 * e + .006 * e * np.maximum(0, noise(p[:, 0], p[:, 2], .9, 4)); g = Glb(); g.add(p, normals(p, t), uv, t, g.material('carpet', im, relief(im, 2.2, .8, 6), .97)); g.write('carpet')
def skin_from(im, m, d, long, step):
    global cutout; was = cutout; cutout = lambda *_: (im, m, d)
    try: return skin('', long, step)
    finally: cutout = was
def tube(a, b, r, n=10, ends=True):
    """A round rod from a to b."""
    a, b = np.array(a, float), np.array(b, float); w = (b - a) / np.linalg.norm(b - a); u = np.cross(w, [0, 1, 0] if abs(w[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(w, u); q = np.arange(n + 1) / n * 2 * np.pi; c = np.outer(np.cos(q), u) + np.outer(np.sin(q), v); p = np.concatenate([a + c * r, b + c * r]); N = np.concatenate([c, c]); i = np.arange(n); t = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i + 1, i + n + 2, i + n + 1], 1)]); return p, N, np.zeros((len(p), 2)), t
def ball(c, r, n=10):
    th, ph = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, n + 1)); N = np.stack([np.sin(th) * np.cos(ph), np.cos(th), np.sin(th) * np.sin(ph)], 2).reshape(-1, 3); t = sheet(n, n + 1); return np.array(c) + N * r, N, np.zeros((len(N), 2)), t
def ring(c, r, thin, n=12, m=6):
    """A ring that hangs across the rod (the rod runs along x)."""
    a, b = np.meshgrid(np.arange(n + 1) / n * 2 * np.pi, np.arange(m + 1) / m * 2 * np.pi); ro = np.stack([np.zeros_like(a), np.cos(a), np.sin(a)], 2); N = ro * np.cos(b)[..., None]; N[..., 0] = np.sin(b); return (np.array(c) + ro * r + N * thin).reshape(-1, 3), N.reshape(-1, 3), np.zeros((N.size // 3, 2)), sheet(n + 1, m + 1)[:, ::-1]
def together(L):
    P, N, U, T = [], [], [], []; k = 0
    for p, n, u, t in L: P.append(p); N.append(n); U.append(u); T.append(t + k); k += len(p)
    return np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(T)
def outward(p, n, u, t): # triangles turned so that they face the way their corners say
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); flip = (f * n[t[:, 0]]).sum(1) < 0; t = t.copy(); t[flip] = t[flip][:, ::-1]; return p, n, u, t
def hanging(out='hanging', wide=1.42, high=2.28, folds=7.5, seed=3):
    """A heavy woven hanging on a bronze rod. Its folds are pinched at the rings and open out towards the floor."""
    im = Image.open(f'{S}/ref_hanging.png').convert('RGB'); W, H = im.size; nx, ny = 150, 60; u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); g = np.random.default_rng(seed); ph = nd.gaussian_filter1d(g.normal(size=400), 30); ph /= np.abs(ph).max(); wob = np.interp(u, np.linspace(0, 1, 400), ph)
    a = 2 * np.pi * (folds * u + .55 * wob + .12 * np.sin(3 * v + 9 * u) * v); deep = .014 + .03 * v ** .7 + .006 * np.sin(5 * u + 2 * v); z = .055 + deep * np.sin(a) + .012 * v * np.sin(2.2 * a + 1); x = (u - .5) * wide + .012 * np.sin(2 * a) * (.4 + .6 * v); rings = 8; sag = .02 * np.sin(np.pi * u * (rings - 1)) ** 2 * (1 - v) ** 6; y = high * (1 - v) - sag + .008 * np.sin(a * .5) * v
    p = np.stack([x, y, z], 2).reshape(-1, 3); t = sheet(nx, ny); G = Glb(); uv = np.stack([u, .004 + v * .992], 2).reshape(-1, 2); mat = G.material('hanging', im, relief(im, 1.8, .8, 6), .95, both=True); G.add(p, normals(p, t), uv, t, mat)
    top = high + .034; rod = [tube((-wide / 2 - .09, top, .055), (wide / 2 + .09, top, .055), .013, 12)]
    for s in (-1, 1): rod += [ball((s * (wide / 2 + .105), top, .055), .027), tube((s * (wide / 2 + .06), top, .055), (s * (wide / 2 + .06), top, -.005), .009), ball((s * (wide / 2 + .06), top, .004), .02)]
    for k in range(rings): rod.append(ring(((k / (rings - 1) - .5) * (wide - .03), top - .012, .055), .028, .0042))
    G.add(*outward(*together(rod)), G.material('rod', None, None, .45, (.33, .2, .075))); G.write(out)

# ---------------------------------------------------------------- painting, bases
def crop(name, frac, side=1024, at=(0, 0)):
    im = Image.open(name).convert('RGB'); s = int(min(im.size) * frac); x, y = int(at[0] * (im.size[0] - s)), int(at[1] * (im.size[1] - s)); return im.crop((x, y, x + s, y + s)).resize((side, side), Image.LANCZOS)
def moulding(w, h, prof, per):
    """A frame or a base: a profile carried round a rectangle in the plane x, z with mitred corners. prof = [(out, y)], out measured from the rectangle's edge. The picture runs along it, `per` metres to a repeat."""
    prof = np.array(prof, float); run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]); P, N, U, T = [], [], [], []; k = 0; corners = lambda o: [(-w / 2 - o, h / 2 + o), (w / 2 + o, h / 2 + o), (w / 2 + o, -h / 2 - o), (-w / 2 - o, -h / 2 - o)]
    for s in range(4):
        for j in range(len(prof) - 1):
            (o0, y0), (o1, y1) = prof[j], prof[j + 1]
            if np.hypot(o1 - o0, y1 - y0) < 1e-6: continue
            a, b = corners(o0)[s], corners(o0)[(s + 1) % 4]; c, d = corners(o1)[(s + 1) % 4], corners(o1)[s]; q = np.array([(a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y1, c[1]), (d[0], y1, d[1])]); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n); e = np.array([[0, 0, 1], [1, 0, 0], [0, 0, -1], [-1, 0, 0]][s], float); along = np.array([[1, 0, 0], [0, 0, -1], [-1, 0, 0], [0, 0, 1]][s], float); P.append(q); N.append(np.repeat(n[None], 4, 0)); U.append(np.stack([(q @ along) / per + .13 * s, np.array([run[j], run[j], run[j + 1], run[j + 1]]) / per], 1)); T.append(np.array([[0, 1, 2], [0, 2, 3]]) + k); k += 4
    return np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(T)
def arc(o, y, r, a0, a1, n=5): q = np.radians(np.linspace(a0, a1, n)); return [(o + r * np.cos(t), y + r * np.sin(t)) for t in q]
def flat(w, d, y, per, up=1): p = np.array([(-w / 2, y, d / 2), (w / 2, y, d / 2), (w / 2, y, -d / 2), (-w / 2, y, -d / 2)]); return p, np.repeat([[0., up, 0]], 4, 0), p[:, [0, 2]] / per, np.array([[0, 1, 2], [0, 2, 3]])
def base(out, w, h, d, stone, foot=.1, head=.085, lip=.045):
    """A statue's base: white marble foot and cornice, and between them a block of coloured stone with a sunk panel on every side."""
    G = Glb(); white = G.material('white', crop(TEX + 'marble_c.png', .8), None, .42); c = crop(f'{S}/ref_{stone}.png', .96); col = G.material('stone', c, None, .32); iw, id = w - 2 * lip, d - 2 * lip
    f = [(lip, 0), (lip, foot * .52), *arc(lip - .012, foot * .52, .012, 0, 90, 4), (lip * .72, foot * .52 + .012), *arc(lip * .72 - .014, foot * .52 + .026, .014, -90, 90, 6), *[(lip * .5 * (1 - np.sin(t)) + .003, foot * .52 + .04 + (foot * .48 - .04) * (1 - np.cos(t))) for t in np.linspace(0, np.pi / 2, 6)], (0, foot)]
    e = [(0, h - head), (.004, h - head + .006), *[(.004 + lip * .62 * (1 - np.cos(t)), h - head + .006 + .032 * np.sin(t)) for t in np.linspace(0, np.pi / 2, 6)], (lip * .7, h - head + .044), (lip * .95, h - head + .044), (lip, h - head + .05), (lip, h - .01), *arc(lip - .01, h - .01, .01, 0, 90, 4)]
    G.add(*together([moulding(iw, id, f, .7), moulding(iw, id, e, .7), flat(w - .02, d - .02, h, .7)]), white)
    a, b = foot, h - head; m = .05; s = .012; die = [moulding(iw, id, [(0, a), (0, a + m)], 1.1), moulding(iw, id, [(0, b - m), (0, b)], 1.1)]
    for side in range(4): # stiles, the slope into the panel, the panel
        L, D = (iw, id) if side % 2 == 0 else (id, iw); r = [0, np.pi / 2, np.pi, -np.pi / 2][side]; R = np.array([[np.cos(r), 0, np.sin(r)], [0, 1, 0], [-np.sin(r), 0, np.cos(r)]]); z = D / 2; A, B = a + m, b - m; X = L / 2
        def quad(q): q = np.array(q, float); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n); die.append((q @ R.T, np.repeat((R @ n)[None], 4, 0), np.stack([q[:, 0] / 1.1 + .31 * side + .5, -q[:, 1] / 1.1], 1), np.array([[0, 1, 2], [0, 2, 3]])))
        i = X - m; quad([(-X, A, z), (-i, A, z), (-i, B, z), (-X, B, z)]); quad([(i, A, z), (X, A, z), (X, B, z), (i, B, z)]); j = i - s; quad([(-j, A + s, z - s), (j, A + s, z - s), (j, B - s, z - s), (-j, B - s, z - s)])
        quad([(-i, A, z), (i, A, z), (j, A + s, z - s), (-j, A + s, z - s)]); quad([(i, B, z), (-i, B, z), (-j, B - s, z - s), (j, B - s, z - s)]); quad([(-i, B, z), (-i, A, z), (-j, A + s, z - s), (-j, B - s, z - s)]); quad([(i, A, z), (i, B, z), (j, B - s, z - s), (j, A + s, z - s)])
    G.add(*together(die), col); G.write(out)
def painting(out='rhine', wide=1.36, frame=.075):
    im = Image.open(f'{S}/ref_{out}.png').convert('RGB'); W, H = im.size; high = wide * H / W; G = Glb(); p, n, u, t = flat(wide + .01, high + .01, 0, 1); u = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float); up = lambda q: np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1); G.add(up(p) + [0, 0, .022], up(n), u, t, G.material('panel', im, relief(im, 1.1, 1, 9), .78))
    f = [(-.004, .02), (0, .034), *arc(.012, .034, .012, 180, 0, 7), (.026, .031), *[(.026 + .03 * np.sin(q), .031 + .014 * (1 - np.cos(q))) for q in np.linspace(0, np.pi / 2, 5)], (.06, .048), *arc(frame - .01, .038, .01, 90, 0, 4), (frame, 0)]
    p, n, u, t = moulding(wide, high, f[::-1], .5); G.add(up(p), up(n), u, t, G.material('frame', crop(TEX + 'wood_fine_c.png', .9), None, .5, (.62, .4, .2))); beads = [ball((x * 1., y * 1., .036), .0065, 5) for x, y in [*[(s, e * (high / 2 + .043)) for s in np.arange(-wide / 2 - .02, wide / 2 + .03, .032) for e in (-1, 1)], *[(e * (wide / 2 + .043), s) for s in np.arange(-high / 2 + .012, high / 2, .032) for e in (-1, 1)]]]; G.add(*outward(*together(beads)), G.material('gilt', None, None, .4, (.62, .4, .13))); G.write(out)
def flatten_lion():
    """The lion skin came domed, as if something lay under it. Here it is pressed to the floor; its head stays whole."""
    import subprocess, tempfile
    d = tempfile.mkdtemp(); f = d + '/lion.glb'; subprocess.run(['node', os.path.dirname(os.path.abspath(__file__)) + '/plain.mjs', S + '/raw_lionskin.glb', f], check=True); b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:])
    for q in j['meshes'][0]['primitives']:
        a = j['accessors'][q['attributes']['POSITION']]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 12); c = a['count']; p = np.stack([np.frombuffer(B, np.float32, 3, o + i * st) for i in range(c)]).copy() if st != 12 else np.frombuffer(B, np.float32, c * 3, o).reshape(-1, 3).copy()
        k = 2.4 / (p[:, 0].max() - p[:, 0].min()); p *= k; x, y, z = p.T; G = 90; ix = np.clip(((x - x.min()) / np.ptp(x) * (G - 1)).round().astype(int), 0, G - 1); iz = np.clip(((z - z.min()) / np.ptp(z) * (G - 1)).round().astype(int), 0, G - 1); low = np.full((G, G), np.inf); np.minimum.at(low, (iz, ix), y); hole = ~np.isfinite(low); at = nd.distance_transform_edt(hole, return_distances=False, return_indices=True); low = nd.gaussian_filter(low[at[0], at[1]], 1.2)
        under = nd.map_coordinates(low, [(z - z.min()) / np.ptp(z) * (G - 1), (x - x.min()) / np.ptp(x) * (G - 1)], order=1); y2 = np.maximum(y - under, 0); head = np.clip((x - (x.max() - .62)) / .16, 0, 1); head = head * head * (3 - 2 * head); y2 = y2 * (1 - head) * .8 + (y - y[x > x.max() - .5].min()) * head + .004; p[:, 1] = y2; a['min'] = p.min(0).tolist(); a['max'] = p.max(0).tolist(); print('lion', np.ptp(p, 0).round(3))
        for i in range(c) if st != 12 else (): B[o + i * st:o + i * st + 12] = p[i].astype(np.float32).tobytes()
        if st == 12: B[o:o + c * 12] = p.astype(np.float32).tobytes()
        t = np.frombuffer(B, {5125: np.uint32, 5123: np.uint16}[j['accessors'][q['indices']]['componentType']], j['accessors'][q['indices']]['count'], j['bufferViews'][j['accessors'][q['indices']]['bufferView']].get('byteOffset', 0) + j['accessors'][q['indices']].get('byteOffset', 0)).reshape(-1, 3).astype(np.int64); N = normals(p.astype(np.float64), t); a = j['accessors'][q['attributes']['NORMAL']]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 12)
        for i in range(c) if st != 12 else (): B[o + i * st:o + i * st + 12] = N[i].astype(np.float32).tobytes()
        if st == 12: B[o:o + c * 12] = N.astype(np.float32).tobytes()
    e = json.dumps(j).encode(); e += b' ' * (-len(e) % 4); open(S + '/lionskin.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(e) + len(B)) + struct.pack('<II', len(e), 0x4E4F534A) + e + struct.pack('<II', len(B), 0x4E4942) + B)
def lathe(prof, per, n=20, wear=None):
    """Turned about the upright, from (radius, height) pairs; `wear(angle, height)` is added to the radius."""
    a = np.arange(n + 1) / n * 2 * np.pi; P = np.array([[((r + (wear(q % (2 * np.pi), y) if wear else 0)) * np.sin(q), y, (r + (wear(q % (2 * np.pi), y) if wear else 0)) * np.cos(q)) for q in a] for r, y in prof]); m = len(prof); U = np.stack([np.tile(a / (2 * np.pi) * 2, (m, 1)), np.repeat(np.array([[y / per] for _, y in prof]), n + 1, 1)], 2)
    t = np.concatenate([[(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j), (i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j)] for i in range(m - 1) for j in range(n)]); p = P.reshape(-1, 3); N = normals(p, t); k = np.arange(m) * (n + 1); mid = N[k] + N[k + n]; mid /= np.linalg.norm(mid, axis=1)[:, None] + 1e-9; N[k] = N[k + n] = mid; return p, N, U.reshape(-1, 2), t
def palus():
    """The post recruits practise at: six Roman feet above the ground, hacked where a man's head, side and knees would be, with a straw collar bound on with rope."""
    rnd = np.random.default_rng(4); cuts = [(rnd.uniform(-1.1, 1.1) + (np.pi if rnd.random() < .16 else 0), y + rnd.normal(0, .07), rnd.uniform(.006, .02), rnd.uniform(-.5, .5)) for y in [1.5] * 9 + [1.02] * 12 + [.5] * 10]
    def wear(q, y):
        d = .004 * np.sin(3 * q + 2.2 * y) + .003 * np.sin(7 * q - 5 * y)
        for c, h, k, tilt in cuts: a = (q - c + np.pi) % (2 * np.pi) - np.pi; d -= k * np.exp(-((y - h - a * tilt * .06) / .011) ** 2) * np.exp(-(a / .5) ** 2)
        return d
    ys = np.linspace(0, 1.752, 150); G = Glb(); im = Image.open(TEX + 'oldwood_c.png').convert('RGB').transpose(Image.ROTATE_90); r, g, b = Image.open(TEX + 'oldwood_n.png').convert('RGB').transpose(Image.ROTATE_90).split() # the grain runs up the post, and the relief turns with it
    wood = G.material('wood', im.resize((1024, 1024)), Image.merge('RGB', (g.point(lambda v: 255 - v), r, b)).resize((1024, 1024)), .88, (.74, .57, .42))
    G.add(*lathe([(.092 if y < .03 else .079 - .006 * y, y) for y in ys] + [(.06, 1.772), (.03, 1.782), (0, 1.784)], .8, 36, wear), wood); straw = G.material('straw', Image.open(TEX + 'straw_c.png').convert('RGB').resize((512, 512)), None, .95)
    lump = lambda q, y: .008 * np.sin(5 * q + 9 * y) + .005 * np.sin(17 * q); collar = lathe([(.07, 1.2), (.105, 1.205), (.118, 1.24), (.112, 1.262), (.121, 1.29), (.119, 1.33), (.111, 1.352), (.114, 1.375), (.1, 1.4), (.07, 1.405)], .3, 28, lump)
    rope = [];
    for y in (1.258, 1.265, 1.35, 1.357): a = np.arange(25) / 24 * 2 * np.pi; pts = np.stack([.117 * np.sin(a), np.full(25, y) + .002 * np.sin(3 * a), .117 * np.cos(a)], 1); rope += [tube(pts[i], pts[i + 1], .0055, 6) for i in range(24)]
    G.add(*together([collar, outward(*together(rope))]), straw); G.write('palus')
def spears():
    """Three spears of ash that lean together: an iron head with a rib, a socket, and a spike at the foot."""
    G = Glb(); shaft, iron = [], []
    for x, tilt, h in ((-.11, -.03, 2.08), (0, .015, 2.14), (.12, .04, 2.05)):
        c, s = np.cos(tilt), np.sin(tilt); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T; put = lambda q: (q[0] @ R + [x, 0, 0], q[1] @ R, q[2], q[3])
        shaft.append(put(lathe([(.0115, .1), (.0135, .5), (.014, 1.1), (.0125, h - .34)], .5, 10))); iron.append(put(lathe([(0, 0), (.007, .03), (.012, .1), (.0145, .135), (.012, .14)], .5, 8))); iron.append(put(lathe([(.0145, h - .36), (.0135, h - .33), (.0095, h - .26)], .5, 8)))
        b = [(0, h - .27, .006), (.024, h - .19, .002), (.017, h - .1, .0015), (0, h, .0005)]; v = np.array([(0, h - .27, .0095), (0, h - .19, .0095), (0, h - .1, .007), (0, h, .001), (.012, h - .25, 0), (.026, h - .19, 0), (.017, h - .1, 0)])
        for sx in (1, -1):
            for sz in (1, -1):
                q = v * [sx, 1, sz]; t = np.array([(0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 3)]); f = np.concatenate([q[k] for k in t]); n = np.cross(f[1::3] - f[::3], f[2::3] - f[::3]); n /= np.linalg.norm(n, axis=1)[:, None]; n *= np.sign(n[:, 2:3] * sz + 1e-9); iron.append(put(outward(f, np.repeat(n, 3, 0), np.zeros((15, 2)), np.arange(15).reshape(-1, 3))))
    G.add(*outward(*together(shaft)), G.material('ash', Image.open(TEX + 'wood_fine_c.png').convert('RGB').resize((512, 512)), None, .6, (1, .8, .58))); G.add(*outward(*together(iron)), G.material('iron', None, None, .38, (.3, .29, .28))); G.write('spears')

MAKE = dict(leopard=lambda: hide('leopard', 'leopard', 2.05, .012, .016, 5, 2.4), bear=lambda: hide('bear', 'bear', 1.95, .024, .02, 8, 3), leopardflat=lambda: hide('leopard', 'leopardflat', 2.05, .0, .0, 5, 2.4, False), bearflat=lambda: hide('bear', 'bearflat', 1.95, 0, 0, 8, 3, False), carpet=carpet, hanging=hanging, rhine=painting,
    plinth=lambda: base('plinth', .84, .56, .74, 'giallo'), longplinth=lambda: base('longplinth', 1.56, .5, .72, 'verde'), pedestal=lambda: base('pedestal', .5, 1.02, .5, 'giallo', .12, .09, .042), lionskin=flatten_lion, palus=palus, spears=spears)
for n in sys.argv[1:] or MAKE: MAKE[n]()
