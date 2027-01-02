"""Shared by all steps that make a head: opening bodies, the free MakeHuman mesh with its shapes, drawing without Blender. Plain python with numpy and scipy, as the Mac brings them.
Everything is in metres, y up, the face looks along +z, x runs to their left hand: place.py turns it into the villa's z up."""
import ctypes, gzip, json, os, struct, subprocess, io, sys
import numpy as np; np.seterr(all="ignore")
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..')); PEOPLE = MH = os.path.join(ROOT, 'sources/person'); WORK = os.environ.get('HEADS') or os.path.join(PEOPLE, 'portrait')
MPFB = os.path.join(PEOPLE, 'blender-home/extensions/user_default/mpfb/data')
os.makedirs(os.path.join(WORK, 'bin'), exist_ok=True)
def _c():
    so, src = os.path.join(WORK, 'bin/ras.so'), os.path.join(HERE, 'ras.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src): subprocess.check_call(['clang', '-O3', '-ffast-math', '-shared', '-o', so, src])
    return ctypes.CDLL(so)
C_ = _c(); _p = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t))
def raster(P, F, W, H, own=False):
    """P: (n,3) pixels and nearness; -> triangle per pixel (-1 none), its corners' shares, depth"""
    P = np.ascontiguousarray(P, np.float64); F = np.ascontiguousarray(F, np.int32); t = np.empty((H, W), np.int32); b = np.zeros((H, W, 3), np.float32); d = np.empty((H, W), np.float64)
    C_.ras(_p(P, ctypes.c_double), _p(F, ctypes.c_int), len(F), W, H, int(own), _p(t, ctypes.c_int), _p(b, ctypes.c_float), _p(d, ctypes.c_double)); return t, b, d
def fnormals(V, F): n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-20)
def normals(V, F, weld=None):
    """smooth normals; faces may have three or four corners"""
    n = np.zeros_like(V); f = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]) if F.shape[1] == 3 else np.cross(V[F[:, 2]]-V[F[:, 0]], V[F[:, 3]]-V[F[:, 1]])
    for k in range(F.shape[1]): np.add.at(n, F[:, k], f)
    return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-20)
def nearest(V, F, Q, far=.05, QN=None, agree=.2, cell=.006):
    """for each point the nearest one of a surface whose side agrees -> point, triangle, shares, distance"""
    V = np.ascontiguousarray(V, np.float64); F = np.ascontiguousarray(F, np.int32); Q = np.ascontiguousarray(Q, np.float64); n = len(Q); FN = np.ascontiguousarray(fnormals(V, F)); t = np.empty(n, np.int32); b = np.zeros((n, 3)); d = np.empty(n); qn = None if QN is None else np.ascontiguousarray(QN, np.float64)
    C_.near_(_p(V, ctypes.c_double), _p(F, ctypes.c_int), ctypes.c_int(len(F)), _p(FN, ctypes.c_double), _p(Q, ctypes.c_double), (_p(qn, ctypes.c_double) if qn is not None else None), ctypes.c_int(n), ctypes.c_double(cell), ctypes.c_double(far), ctypes.c_double(agree), _p(t, ctypes.c_int), _p(b, ctypes.c_double), _p(d, ctypes.c_double))
    P = np.einsum('nk,nkj->nj', b, V[F[np.maximum(t, 0)]]); P[t < 0] = np.nan; return P, t, b, d
def glb(path):
    """a plain glb with one mesh -> points, uv, triangles, picture"""
    d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20+n]); o = 20+n+8; T = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}
    def get(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = K[a['type']]; t = np.dtype(T[a['componentType']]); s = v.get('byteStride') or w*t.itemsize; at = o+v.get('byteOffset', 0)+a.get('byteOffset', 0); raw = np.frombuffer(d, np.uint8, count=(a['count']-1)*s+w*t.itemsize, offset=at)
        return np.lib.stride_tricks.as_strided(np.frombuffer(raw.tobytes(), t), (a['count'], w), (s, t.itemsize)).copy()
    p = j['meshes'][0]['primitives'][0]; im = j['images'][0]; v = j['bufferViews'][im['bufferView']]; pic = Image.open(io.BytesIO(d[o+v.get('byteOffset', 0):o+v.get('byteOffset', 0)+v['byteLength']])).convert('RGB')
    return get(p['attributes']['POSITION']).astype(np.float64), get(p['attributes']['TEXCOORD_0']).astype(np.float64), get(p['indices']).reshape(-1, 3).astype(np.int64), np.asarray(pic)
# ---- colours
def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c/12.92, ((np.maximum(c, 0)+.055)/1.055)**2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)
def sstep(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def sample(im, x, y, order=1):
    """a picture at pixel places (x right, y down, whole numbers are pixel middles + .5)"""
    from scipy.ndimage import map_coordinates
    im = np.asarray(im, np.float32); c = np.stack([y-.5, x-.5]); return np.stack([map_coordinates(im[..., k], c, order=order, mode='nearest') for k in range(im.shape[2])], -1) if im.ndim == 3 else map_coordinates(im, c, order=order, mode='nearest')
def png(path, a): Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(path)
# ---- the free mesh
class Mesh:
    """MakeHuman's own mesh: 13380 points of skin, then the helpers for eyes, teeth and tongue"""
    def __init__(s):
        V, T, F, FT, G = [], [], [], [], []; g = None
        for l in open(os.path.join(MPFB, '3dobjs/base.obj')):
            p = l.split()
            if not p: continue
            if p[0] == 'v': V.append([float(q) for q in p[1:4]])
            elif p[0] == 'vt': T.append([float(q) for q in p[1:3]])
            elif p[0] == 'g': g = p[1]
            elif p[0] == 'f': a = [q.split('/') for q in p[1:]]; a = a+[a[2]] if len(a) == 3 else a; F.append([int(q[0])-1 for q in a]); FT.append([int(q[1])-1 for q in a]); G.append(g)
        s.V = np.array(V)*.1; s.T = np.array(T); s.F = np.array(F); s.FT = np.array(FT); s.G = np.array(G); s.n = len(s.V)
    def group(s, name): return np.unique(s.F[s.G == name])
    def target(s, rel):
        """how far a shape moves each point, metres"""
        d = np.zeros((s.n, 3))
        with gzip.open(os.path.join(MPFB, 'targets', rel+'.target.gz'), 'rt') as f:
            for l in f:
                if l[0] == '#' or not l.strip(): continue
                a = l.split(); i = int(a[0]); 
                if i < s.n: d[i] = [float(q)*.1 for q in a[1:4]]
        return d
def quads(F): return np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
def view(V, yaw=0., pitch=0., mid=(0, 1.5, 0), size=.3, W=900, H=900):
    """turns the world so that one looks from `yaw` degrees to their left, straight on -> pixels and nearness; `size` metres fill the width"""
    a, b = np.radians(yaw), np.radians(pitch); p = V-np.asarray(mid); x = p[:, 0]*np.cos(a)-p[:, 2]*np.sin(a); z = p[:, 0]*np.sin(a)+p[:, 2]*np.cos(a); y = p[:, 1]*np.cos(b)-z*np.sin(b); z = z*np.cos(b)+p[:, 1]*np.sin(b); k = W/size; return np.stack([W/2+x*k, H/2-y*k, z], 1)
def shade(V, F, N, col=None, uv=None, pic=None, fuv=None, bg=.75, light=(.35, .55, .75), **k):
    """a quick picture: soft light on plain clay or on a picture"""
    W, H = k.get('W', 900), k.get('H', 900); P = view(V, **k); t, b, _ = raster(P, F, W, H); m = t >= 0; f = F[t[m]]; w = b[m]; n = np.einsum('nk,nkj->nj', w, N[f]); a = np.radians(k.get('yaw', 0)); L = np.array(light)/np.linalg.norm(light); L = np.array([L[0]*np.cos(a)+L[2]*np.sin(a), L[1], -L[0]*np.sin(a)+L[2]*np.cos(a)]); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12; l = .35+.75*np.clip(n@L, 0, 1)
    if pic is not None: g = (fuv if fuv is not None else F)[t[m]]; q = np.einsum('nk,nkj->nj', w, uv[g]); c = lin(sample(pic, q[:, 0]*pic.shape[1], q[:, 1]*pic.shape[0])/255.)
    elif col is not None: c = np.einsum('nk,nkj->nj', w, col[f])
    else: c = np.full((m.sum(), 3), .55)
    o = np.full((H, W, 3), bg, np.float32); o[m] = srgb(c*l[:, None]); return o
def packed(name, small=False):
    """the packed body of a person as the page loads it: places and how much is cloth, picture places, bones, shares, corners of the nearest level"""
    out = f'{WORK}/{name}-{"s" if small else "b"}-{os.getpid()}.bin'; subprocess.check_call(['node', '--no-warnings', HERE+'/body.mjs', f'{ROOT}/public/real/{"small/" if small else ""}people-{name}.pack', out]); raw = open(out, 'rb').read(); os.remove(out); n, *fc = np.frombuffer(raw, np.uint32, 4); o = 16; P = np.frombuffer(raw, np.float32, n*4, o).reshape(n, 4).astype(float); o += n*16; UV = np.frombuffer(raw, np.float32, n*2, o).reshape(n, 2); o += n*8; bone = np.frombuffer(raw, np.uint8, n*4, o).reshape(n, 4); o += n*4; much = np.frombuffer(raw, np.uint8, n*4, o).reshape(n, 4)/255.; o += n*4; return P, UV, bone, much, np.frombuffer(raw, np.uint32, sum(fc), o)[:fc[0]].reshape(-1, 3).astype(int)
def warped(name, of, V):
    """points of a borrowed body where they lie on the one who borrows it"""
    f = f'{WORK}/{name}-warp-{os.getpid()}'; np.asarray(V, np.float32).tofile(f+'.in'); subprocess.check_call(['node', '--no-warnings', HERE+'/warp.mjs', name, f'{ROOT}/public/real/people-{of}.pack', f+'.in', f+'.out']); o = np.fromfile(f+'.out', np.float32).reshape(-1, 3).astype(float); os.remove(f+'.in'); os.remove(f+'.out'); return o
