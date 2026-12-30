"""Step 3c. The villa's own watchdog, made out of the shepherd's dog: a short black-brown coat, a heavier head, neck and breast, a mouth that opens, eyes with light in them, and a broad collar with two rows of blunt iron studs and an iron ring.
python3 -I tools/animals/watchdog.py          Reads dog_skin.npz and dog_0..2.png; writes watchdog_skin.npz, watchdog_wing_<near|mid|far>.npz (mouth and collar), watchdog_0..2.png and ring.json (where the ring hangs, for rig.py)
python3 -I tools/animals/watchdog.py eyes     puts light into the shepherd's dog's own eyes: dog_src_0.png -> dog_0.png
Everything up to `build` is measured in the shepherd's dog, everything after it in the watchdog."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from beast import *; from rig import RIG, build
from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter, distance_transform_edt; from scipy.sparse import coo_matrix, diags; from scipy.sparse.csgraph import dijkstra; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree; from coats import hexc, noise
Image.MAX_IMAGE_PIXELS = None; SIDE, HIGH = 2048, 328; STRIP = HIGH/SIDE      # the lowest part of the picture is kept for the collar, the mouth and the eyes
# where things lie in that part: left, top, wide, high, in points of the picture
BAND, FARBAND = (0, 0, 2048, 124), (0, 132, 1300, 60); EYE = {-1: (1660, 132, 188, 188), 1: (1856, 132, 188, 188)}; IRON, SUEDE, GUM, TONGUE, TOOTH, GORGE = (0, 200, 240, 120), (250, 200, 240, 120), (500, 200, 240, 120), (750, 200, 240, 120), (1000, 200, 140, 120), (1150, 200, 140, 120)
def edges(f): e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); return np.unique(np.sort(e, 1), axis=0)
def near_to(n, e, w=None): w = np.ones(len(e)) if w is None else w; return coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()
def mean_of(A): return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A

# ---- the short coat: locks and feathering sink into the body, face and paws stay as they are
def shorn(v, f, W, names):
    """gives the points and the weights, for what was the tail's flag now moves with the tail"""
    A = mean_of(near_to(len(v), edges(f))); x, y, z = v.T; ix = {k: i for i, k in enumerate(names)}
    m = 1-sstep(.475, .515, x)*sstep(.575, .60, y); ear = W[:, ix["earL"]]+W[:, ix["earR"]]; m = m*(1-.8*ear)*sstep(.05, .12, y); m = np.clip(m, 0, 1)[:, None]
    for _ in range(4): m = A@m
    # the tail first: its hair hung like a sail from the tail's bones down to the thighs; every rib of that sail is drawn in to a round, tapering tail
    ti = [ix["tail1"], ix["tail2"], ix["tail3"]]; tail = W[:, ti].sum(1); L = np.array([RIG["dog"][k][1] for k in ("tail1", "tail2", "tail3")]+[RIG["dog"]["tail3"][2]]); T = np.linspace(.4, 3, 131); bone = np.stack([np.interp(T, range(4), L[:, k]) for k in (0, 1)], 1); hem = np.stack([np.interp(T, [.4, 1, 2, 3], q) for q in ([-.30, -.335, -.44, -.53], [.36, .28, .165, .115])], 1); d = hem-bone; far, rib, best = np.zeros(len(v)), np.zeros(len(v)), np.full(len(v), 9.)
    for i, t in enumerate(T): u = ((v[:, :2]-bone[i])@d[i])/(d[i]@d[i]); r = np.linalg.norm(v[:, :2]-bone[i]-np.clip(u, -.5, 1.05)[:, None]*d[i], axis=1); q = r < best; best[q] = r[q]; far[q] = t; rib[q] = u[q]
    sail = (1-sstep(.050, .066, np.abs(z)))*(1-sstep(-.34, -.31, x))*(y < .50)*sstep(.85, 1.35, far); on = np.c_[np.interp(far, T, bone[:, 0]), np.interp(far, T, bone[:, 1]), np.zeros(len(v))]; run = np.gradient(bone, axis=0); run /= np.linalg.norm(run, axis=1, keepdims=True); ahead = np.c_[np.interp(far, T, -run[:, 1]), np.interp(far, T, run[:, 0]), np.zeros(len(v))]; a_ = (rib-.12)*.07; b_ = z*1.; r = np.hypot(a_, b_)+1e-6; R = np.interp(far, [0, 1, 2, 2.75, 3], [.040, .030, .021, .013, .007]); new = on+ahead*(a_/r*R)[:, None]+np.array([0, 0, 1.])*(b_/r*R)[:, None]; v = v+(new-v)*sail[:, None]
    W = W*(1-sail)[:, None]; W[:, ti] += np.stack([1-sstep(.8, 1.2, far), sstep(.8, 1.2, far)*(1-sstep(1.8, 2.2, far)), sstep(1.8, 2.2, far)], 1)*sail[:, None]; tail = W[:, ti].sum(1); m = np.maximum(m, np.minimum(tail, 1)[:, None])
    # smoothed until the locks are gone, then as full again as it was, but evenly
    s = v
    for _ in range(46): s = s+.6*m*(A@s-s)
    loose = m*(sstep(.17, .24, x)*(1-sstep(.42, .47, x))*sstep(.30, .36, y)*(1-sstep(.60, .66, y)))[:, None]
    seam = (1-sstep(-.36, -.31, x))*sstep(.17, .22, y)*(1-sstep(.44, .52, y))*(1-.6*sail)
    for _ in range(3): seam = A@seam
    loose = np.maximum(loose, np.clip(seam*1.3, 0, 1)[:, None])
    for _ in range(40): s = s+.6*loose*(A@s-s)
    n = normals(s, f); d = np.einsum("nk,nk->n", v-s, n)[:, None]
    for _ in range(70): d = .3*d+.7*(A@d)
    d = d*(1-.8*np.clip(seam*1.3, 0, 1))[:, None]
    coat = m[:, 0]*sstep(.10, .30, y)*(1-np.minimum(tail*2, 1)); q = s+n*(d-.004*coat[:, None]); q = v+(q-v)*np.clip(m*1.5, 0, 1)
    for _ in range(6): q = q+.5*m*(A@q-q)
    return q, W

# ---- the mouth: the skin is cut open along the groove between the lips
def lips(v, f):
    """the points of the groove from the right corner round the front to the left one"""
    N = normals(v, f); e = edges(f); M = mean_of(near_to(len(v), e))@v-v; H = np.einsum("nk,nk->n", M, N)
    def deep(p, r): m = np.flatnonzero(np.linalg.norm(v-p, axis=1) < r); return m[H[m].argmax()]
    pts = [deep(np.array(p), r) for p, r in (([.512, .617, .05], .014), ([.545, .612, .045], .014), ([.605, .625, 0], .012), ([.545, .612, -.045], .014), ([.512, .617, -.05], .014))]; c = np.clip(1-H/.0008, .05, 3); G = near_to(len(v), e, np.linalg.norm(v[e[:, 0]]-v[e[:, 1]], axis=1)*(c[e[:, 0]]+c[e[:, 1]])/2); path = []
    for a, b in zip(pts[:-1], pts[1:]):
        _, pr = dijkstra(G, indices=a, return_predecessors=True); q = [b]
        while q[-1] != a: q.append(pr[q[-1]])
        path += q[::-1][:-1]
    return np.array(path+[pts[-1]])
def slit(v, f, W, names, path):
    """two edges where there was one skin; the lower goes with the jaw"""
    on = {int(p): i for i, p in enumerate(path)}; steps = {(int(a), int(b)) for a, b in zip(path[:-1], path[1:])}; side = {}; by = {}
    for t, tri in enumerate(f):
        if any(int(q) in on for q in tri): by[t] = [int(q) for q in tri]
    spokes = {}
    for t, (a, b, c) in by.items():
        for p, q in ((a, b), (b, c), (c, a)):
            if (p, q) in steps: side[t] = 0
            elif (q, p) in steps: side[t] = 1
            elif p in on or q in on: spokes.setdefault((min(p, q), max(p, q)), []).append(t)
    todo = list(side)
    while todo:
        t = todo.pop(); a, b, c = by[t]
        for p, q in ((a, b), (b, c), (c, a)):
            for u in spokes.get((min(p, q), max(p, q)), []):
                # round an end of the slit both sides meet: only points inside it count
                if u not in side and any(0 < on.get(k, 0) < len(path)-1 for k in (p, q)): side[u] = side[t]; todo.append(u)
    ys = [np.mean([v[by[t]].mean(0)[1] for t in side if side[t] == s]) for s in (0, 1)]; low = int(ys[1] < ys[0]); inner = path[1:-1]; new = {int(p): len(v)+i for i, p in enumerate(inner)}; f = f.copy()
    for t, s in side.items():
        if s == low: f[t] = [new.get(int(q), int(q)) for q in f[t]]
    v2 = np.r_[v, v[inner]]; W2 = np.r_[W, W[inner]]; lowpath = np.array([path[0], *[new[int(p)] for p in inner], path[-1]])
    # how far each point goes with the jaw: all of what lies below the slit, nothing above it, and an even passage behind the corners
    e = edges(f); A = near_to(len(v2), e); x, y, z = v2.T; ahead = x > .538; from scipy.sparse.csgraph import connected_components
    k = np.flatnonzero(ahead); _, lab = connected_components(A[k][:, k], directed=False); lab_of = np.full(len(v2), -1); lab_of[k] = lab; L = lab_of == np.bincount(lab_of[lowpath][lab_of[lowpath] >= 0]).argmax(); print("jaw:", L.sum(), "points; rest ahead", (ahead & ~L).sum())
    fixed = np.where(L, 1., np.where(ahead | (x < .468) | (y > .668) | (y < .572), 0., np.nan)); free = np.isnan(fixed); M = mean_of(A); I = np.flatnonzero(free); K = np.flatnonzero(~free); q = np.nan_to_num(fixed); q[I] = spsolve((diags(np.ones(len(I)))-M[I][:, I]).tocsc(), M[I][:, K]@q[K]); h, j = names.index("head"), names.index("jaw"); t = W2[:, h]+W2[:, j]; W2[:, h] = t*(1-q); W2[:, j] = t*q; v2[:, 1] -= q*np.clip(np.interp(x, [.52, .55, .595, .612], [.619, .609, .610, .621])-y, 0, .03)*1.25*sstep(.49, .55, x)      # a deeper chin
    return v2, f, W2, lowpath

class Bits:
    """collects small parts: points, normals, places in the picture, bones and triangles"""
    def __init__(s): s.v, s.n, s.uv, s.J, s.W, s.f, s.o = [], [], [], [], [], [], 0
    def add(s, p, tri, at, bones, n=None):
        """at: (u, v) of every point in the picture's own points; bones: {number: share} for all, or (J, W)"""
        p = np.asarray(p, float); tri = np.asarray(tri, int); n = normals(p, tri) if n is None else n
        if isinstance(bones, dict): J = np.tile((list(bones)+[0]*4)[:4], (len(p), 1)); w = np.tile((list(bones.values())+[0.]*4)[:4], (len(p), 1))
        else: J, w = bones
        s.v.append(p); s.n.append(n); s.uv.append(np.asarray(at, float)); s.J.append(J); s.W.append(w); s.f.append(tri+s.o); s.o += len(p)
    def save(s, name):
        uv = np.concatenate(s.uv); uv = np.c_[uv[:, 0]/SIDE, (HIGH-uv[:, 1])/SIDE]; f = np.concatenate(s.f); np.savez(tmp(name), v=np.concatenate(s.v), n=np.concatenate(s.n), uv=uv, J=np.concatenate(s.J), W=np.concatenate(s.W), f=f); return len(f)
def spot(b, u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return np.stack([b[0]+4+u*(b[2]-8), b[1]+4+v*(b[3]-8)], -1).reshape(-1, 2)
def grid(p, flip=False):
    """a sheet of rows x columns x 3 -> points and triangles"""
    r, c = p.shape[:2]; i = np.arange(r*c).reshape(r, c); a, b, d, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); t = np.r_[np.c_[a, b, d], np.c_[b, e, d]]; return p.reshape(-1, 3), t[:, ::-1] if flip else t
def even(p, n): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, k]) for k in range(3)], 1)

def gullet(B, up, lo, names, lod):
    """gums, palate, tongue and teeth, still in the shepherd's dog's measure; `build` is laid over them afterwards"""
    h, j = {names.index("head"): 1.}, {names.index("jaw"): 1.}; n = 25 if lod == "near" else 11; U, D = even(gaussian_loop(up), n), even(gaussian_loop(lo), n); put = lambda p, t, at, b: B.add(warp(p), t, at, b)
    def sheet(P, rows, flip, box, b):      # rows: (share of the way to the middle line, up)
        S = np.stack([np.stack([P[:, 0]-.010*k*sstep(.56, .61, P[:, 0]), P[:, 1]+dy, P[:, 2]*(1-k)], 1) for k, dy in rows]); p, t = grid(S, flip); u = np.tile(np.linspace(0, 1, n), len(rows)); w = np.repeat(np.linspace(0, 1, len(rows)), n); put(p, t, spot(box, u, w), b)
    sheet(U, [(.02, .0030), (.22, .0045), (.45, .0105), (1, .0145)], False, GUM, h); sheet(D, [(.02, -.0030), (.20, -.0005), (.40, -.0055), (1, -.0065)], True, GUM, j)
    back = np.array([[[.512, .641, z], [.504, .625, z], [.510, .605, z]] for z in (-.037, 0, .037)]).transpose(1, 0, 2); p, t = grid(back, True); put(p, t, spot(GORGE, np.full(len(p), .5), .5), h)
    if lod == "mid": return
    s = np.linspace(0, 1, 8); c = np.linspace(-1, 1, 7); X = .508+s*.088; w = .0165*np.sqrt(np.clip(1-np.clip((s-.72)/.30, 0, 1)**2, 0, 1)); top = .6100+.0045*np.sin(s*2.6); S = np.stack([np.stack([np.full(7, X[i]), top[i]-.0055*np.abs(c)**2.5-.0025*np.exp(-(c/.16)**2)-.004*(s[i] > .97), c*w[i]], 1) for i in range(8)]); p, t = grid(S, False); put(p, t, spot(TONGUE, np.tile((c+1)/2, 8), np.repeat(s, 7)), j)
    def tooth(root, tip, wide, b, sides=5, bend=0.):
        root, tip = np.array(root), np.array(tip); d = tip-root; a = np.cross(d, [0, 0, 1.]); a /= np.linalg.norm(a); c_ = np.cross(d, a); c_ /= np.linalg.norm(c_); th = np.arange(sides)/sides*2*np.pi; ring = lambda k, r: root+d*k+r*(np.cos(th)[:, None]*a+np.sin(th)[:, None]*c_)*wide+np.array([-bend*k*k, 0, 0]); p = np.r_[ring(0, 1), ring(.55, .72), [tip+[-bend, 0, 0]]]; i = np.arange(sides); k = (i+1) % sides; t = np.r_[np.c_[i, k, i+sides], np.c_[k, k+sides, i+sides], np.c_[i+sides, k+sides, np.full(sides, 2*sides)]]
        q = normals(p, t); t = t if (q[:sides]*(p[:sides]-root)).sum() > 0 else t[:, ::-1]; put(p, t, spot(TOOTH, .5, np.r_[np.zeros(sides), np.full(sides, .5), 1]), b)
    def where(P, x, sg): m = P[P[:, 2]*sg > 0]; m = m[np.argsort(m[:, 0])]; return np.array([x, np.interp(x, m[:, 0], m[:, 1]), np.interp(x, m[:, 0], m[:, 2])])
    for sg in (-1, 1):
        a = where(U, .5915, sg); tooth(a+[-.002, .004, -sg*.005], a+[-.001, -.0095, -sg*.0045], .0030, h, bend=.0022); a = where(D, .5975, sg); tooth(a+[-.003, -.003, -sg*.005], a+[0, .0120, -sg*.0025], .0028, j, bend=.0022)
        for k, (x, r) in enumerate(((.577, .0020), (.567, .0024), (.556, .0028), (.544, .0031))): a = where(U, x, sg); tooth(a+[0, .004, -sg*.0045], a+[-.0007, -.0035-.0004*k, -sg*.0045], r, h, 4); a = where(D, x+.004, sg); tooth(a+[0, -.003, -sg*.0055], a+[-.0007, .0045+.0005*k, -sg*.005], r, j, 4)
        for k in (.35, 1.05, 1.8): z = sg*k*.0042; a = np.array([np.interp(abs(z), np.sort(np.abs(U[n//2:, 2])), U[n//2:, 0][np.argsort(np.abs(U[n//2:, 2]))]), 0, z]); y = np.interp(abs(z), [0, .013], [U[n//2, 1], .616]); tooth([a[0]-.005, y+.003, z], [a[0]-.0045, y-.0035, z], .0017, h, 4); tooth([a[0]-.0085, y-.003, z*.85], [a[0]-.0078, y+.0038, z*.85], .0014, j, 4)
def gaussian_loop(p, k=6):
    p = p.copy()
    for _ in range(k): p[1:-1] = .5*p[1:-1]+.25*(p[:-2]+p[2:])
    return p
def warp(p): return np.array(build(np.asarray(p, float)))

# ---- the collar
class Collar:
    WIDE, THICK, SEG = .050, .0052, 96
    def __init__(s, v):
        a, b = warp([[.293, .700, 0], [.432, .522, 0]]); s.c = (a+b)/2; s.d = (b-a)/np.linalg.norm(b-a); s.n = np.array([-s.d[1], s.d[0], 0])      # d: from nape to throat; n: along the neck, to the head
        q = v-s.c; h, r = q@s.n, np.hypot(q@s.d, q[:, 2]); ph = np.arctan2(q[:, 2], q@s.d); s.ph = np.arange(s.SEG)/s.SEG*2*np.pi; rows = np.array([-.8, 0, .8])*s.WIDE/2; R = np.zeros((3, s.SEG)); near = (np.abs(h) < s.WIDE) & (r < .20); h, r, ph = h[near], r[near], ph[near]
        for i, k in enumerate(rows):
            for j, p in enumerate(s.ph): m = (np.abs(np.angle(np.exp(1j*(ph-p)))) < .09) & (np.abs(h-k) < .011); R[i, j] = np.quantile(r[m], .9) if m.sum() > 2 else np.nan
        x = np.arange(s.SEG)
        for i in range(3): g = np.isnan(R[i]); R[i, g] = np.interp(x[g], x[~g], R[i, ~g], period=s.SEG)
        R = np.stack([hull(R[i], s.ph) for i in range(3)]); k = np.fft.rfft(R, axis=1); k[:, 9:] = 0; R = np.fft.irfft(k, s.SEG, axis=1); mid = R.mean(0); lean = np.clip((R[2]-R[0])/(rows[2]-rows[0]), -.55, .55); k = np.fft.rfft(lean); k[4:] = 0; s.lean = np.fft.irfft(k, s.SEG); s.mid = mid+.001
        print("collar: middle", s.c.round(3), "radius %.3f to %.3f m, round %.2f m" % (s.mid.min(), s.mid.max(), s.round()))
    def r(s, p, h): x = np.asarray(p)/(2*np.pi)*s.SEG; g = np.arange(s.SEG); return np.interp(x, g, s.mid, period=s.SEG)+h*np.interp(x, g, s.lean, period=s.SEG)
    def at(s, p, h, up=0.): p, h, up = np.broadcast_arrays(np.asarray(p, float), np.asarray(h, float), np.asarray(up, float)); q = s.r(p, h)+up; return s.c+(q*np.cos(p))[..., None]*s.d+(q*np.sin(p))[..., None]*np.array([0, 0, 1.])+h[..., None]*s.n
    def round(s): p = s.at(s.ph, 0); return float(np.linalg.norm(p-np.roll(p, 1, 0), axis=1).sum())
    def press(s, v):
        """hair and skin give way under the leather"""
        q = v-s.c; h, a, z = q@s.n, q@s.d, q[:, 2]; r = np.hypot(a, z); ph = np.arctan2(z, a) % (2*np.pi); lim = s.r(ph, np.clip(h, -s.WIDE/2, s.WIDE/2))-.0025; over = (1-sstep(s.WIDE/2+.001, s.WIDE/2+.022, np.abs(h)))*(r < .22); new = np.where(r > lim, lim, r); k = 1+(new/np.maximum(r, 1e-6)-1)*over; return s.c+(a*k)[:, None]*s.d+(z*k)[:, None]*np.array([0, 0, 1.])+h[:, None]*s.n
    def lap(s, p): return .0032*sstep(2.05, 2.09, p)*(1-sstep(2.49, 2.53, p))      # one end lies over the other
def hull(r, ph):
    """leather spans the hollows"""
    from scipy.spatial import ConvexHull; p = np.c_[r*np.cos(ph), r*np.sin(ph)]; q = p[ConvexHull(p).vertices]; a, b = q, np.roll(q, -1, 0); out = []
    for t in ph:
        d = np.array([np.cos(t), np.sin(t)]); e = b-a; den = d[0]*e[:, 1]-d[1]*e[:, 0]; k = (a[:, 0]*e[:, 1]-a[:, 1]*e[:, 0])/np.where(np.abs(den) < 1e-12, 1e-12, den); u = (d[0]*a[:, 1]-d[1]*a[:, 0])/np.where(np.abs(den) < 1e-12, 1e-12, -den); m = (k > 0) & (u >= -1e-6) & (u <= 1+1e-6); out.append(k[m].max())
    return np.array(out)
def buckle(B, C, names, lod):
    neck, ring = {names.index("neck2"): 1.}, {names.index("ring"): 1.}; w, th = C.WIDE/2, C.THICK; seg = dict(near=72, mid=26, far=12)[lod]; p = np.linspace(0, 2*np.pi, seg+1)
    prof = [(-w-.003, -.0012, 0), (-w, .0016, .04), (-w+.0012, th*.8, .07), (-w+.004, th, .12), (0, th+.0006, .5), (w-.004, th, .88), (w-.0012, th*.8, .93), (w, .0016, .96), (w+.003, -.0012, 1)] if lod == "near" else [(-w-.002, -.001, 0), (-w+.001, th, .08), (w-.001, th, .92), (w+.002, -.001, 1)]
    S = np.stack([C.at(p, h, u+C.lap(p)*(u > .002)) for h, u, _ in prof]); q, t = grid(S, False); N = normals(q, t); mid = q-C.c; t = t if np.einsum("nk,nk->n", N, mid).mean() > 0 else t[:, ::-1]; N = normals(q, t); n_ = N.reshape(len(prof), seg+1, 3); n_[:, 0] = n_[:, -1] = n_[:, 0]+n_[:, -1]; n_ /= np.linalg.norm(n_, axis=2, keepdims=True); box = BAND if lod == "near" else FARBAND
    B.add(q, t, np.stack([np.tile(box[0]+p/(2*np.pi)*box[2], len(prof)), np.repeat([box[1]+3+v_*(box[3]-6) for *_, v_ in prof], seg+1)], 1), neck, n_.reshape(-1, 3))
    if lod == "far": return
    if lod == "near":
        for ph, h in studs():
            o = C.at(ph, h, th+C.lap(ph)); e = 1e-3; tu = C.at(ph+e, h)-C.at(ph-e, h); tu /= np.linalg.norm(tu); tv = C.at(ph, h+e)-C.at(ph, h-e); tv /= np.linalg.norm(tv); up = np.cross(tu, tv); up *= np.sign(up@(o-C.c)); m = 8; a = np.arange(m)/m*2*np.pi+ph*7; ring_ = lambda r, k: o+r*(np.cos(a)[:, None]*tu+np.sin(a)[:, None]*tv)+up*k
            P = np.r_[ring_(.0070, -.0006), ring_(.0066, .0022), ring_(.0036, .0066), [o+up*.0078]]; i = np.arange(m); k = (i+1) % m; T = np.concatenate([np.r_[np.c_[i+m*z, k+m*z, i+m*(z+1)], np.c_[k+m*z, k+m*(z+1), i+m*(z+1)]] for z in (0, 1)]+[np.c_[i+2*m, k+2*m, np.full(m, 3*m)]]); nn = normals(P, T); T = T if nn[-1]@up > 0 else T[:, ::-1]; r = np.r_[np.full(m, .46), np.full(m, .34), np.full(m, .12), 0]; aa = np.r_[a, a, a, 0]; s = (ph*3.7+h*40) % 1*.5+.25; B.add(P, T, spot(IRON, s+.22*r*np.cos(aa), .5+r*np.sin(aa)), neck)
    # an iron staple through the leather, and the ring in it
    foot = C.at(0, 0, th); out, side = C.d, np.array([0, 0, 1.]); m = (9, 6) if lod == "near" else (5, 3)
    def tube(P, r, b, closed, sides):
        P = np.asarray(P); T = np.roll(P, -1, 0)-np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); ref = np.cross(P[1]-P[0], P[-2 if closed else -1]-P[0]); ref /= np.linalg.norm(ref); X = np.cross(T, ref); a = np.arange(sides+1)/sides*2*np.pi; S = P[:, None]+r*(np.cos(a)[None, :, None]*X[:, None]+np.sin(a)[None, :, None]*ref); N = (S-P[:, None])/r
        if closed: S = np.r_[S, S[:1]]; N = np.r_[N, N[:1]]
        q, t = grid(S); g = normals(q, t); t = t if (g*N.reshape(-1, 3)).sum() > 0 else t[:, ::-1]; u = np.repeat(np.linspace(0, 1, len(S)), sides+1); w_ = np.tile(np.linspace(0, 1, sides+1), len(S)); B.add(q, t, spot(IRON, u, w_), b, N.reshape(-1, 3))
    a = np.linspace(0, np.pi, m[0]); tube([foot-out*.002+C.n*(.0075*np.cos(t))+out*.0125*np.sin(t) for t in a], .0021, neck, False, m[1])
    if lod == "near":
        g = np.linspace(-1, 1, 5); S = np.stack([foot+C.n*(x*.0125)+side*(y*.0105)+out*(.0016 if abs(x) < 1 and abs(y) < 1 else -.0008) for x in g for y in g]).reshape(5, 5, 3); q, t = grid(S); nn = normals(q, t); t = t if nn[12]@out > 0 else t[:, ::-1]; B.add(q, t, spot(IRON, np.tile((g+1)/2, 5), np.repeat((g+1)/2, 5)), neck)
    top = hook(C); big, thin = RING; a = np.arange(18 if lod == "near" else 9)/(18 if lod == "near" else 9)*2*np.pi; tube([top+[0, -big+big*np.cos(t), big*np.sin(t)] for t in a], thin, ring, True, m[1])
RING = (.0175, .0030)
def hook(C): return C.at(0, 0, C.THICK)+C.d*.0068
def studs():
    out = []; n = 27
    for r, h in enumerate((-.0128, .0128)):
        for i in range(n):
            p = (i+.5*r+.5)/n*2*np.pi; d = abs(np.angle(np.exp(1j*p)))
            if d > .12: out.append((p, h))
    return out

# ---- pictures
def spread_over(size, uv, f, vals):
    """values of the corners carried into the picture: list of (corner values f x 3 x k)"""
    r = np.random.default_rng(1); e1, e2 = uv[:, 1]-uv[:, 0], uv[:, 2]-uv[:, 0]; a = np.abs(e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0])*size[0]*size[1]/2; n = np.clip((a*2.5).astype(int), 6, 4000); i = np.repeat(np.arange(len(f)), n); b = r.random((len(i), 2)); m = b.sum(1) > 1; b[m] = 1-b[m]; w = np.c_[1-b.sum(1), b]; q = np.einsum("nk,nkc->nc", w, uv[i]); X = np.clip((q[:, 0]*size[0]).astype(int), 0, size[0]-1); Y = np.clip(((1-q[:, 1])*size[1]).astype(int), 0, size[1]-1); has = np.zeros(size[::-1], bool); has[Y, X] = True; _, ix = distance_transform_edt(~has, return_indices=True); res = []
    for val in vals: p = np.einsum("nk,nkc->nc", w, val[i]); o = np.zeros((*size[::-1], p.shape[1]), np.float32); o[Y, X] = p; res.append(o[ix[0], ix[1]])
    return res, distance_transform_edt(~has) < 9
S01 = lambda a, b, x: sstep(a, b, x)[..., None]
def look(img, P, N, fine):
    """the coat. img: the maker's picture, P: the place on the shepherd's dog, N: which way the skin faces there"""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; L = img@np.array([.3, .59, .11]); g = np.clip((L+.05)/(gaussian_filter(L, fine)+.05), .55, 1.6)[..., None]; leather = S01(.16, .26, (img[..., 0]-img[..., 2])/(L+.05)*.5)*(np.abs((x-.29)*.772+(y-.70)*.636) < .05)[..., None]; g = g*(1-leather)+leather
    n1, n2 = noise(P, (.09, .07, .07), 31)[..., None], noise(P, (.022, .012, .012), 32)[..., None]; streak = noise(P, (.010, .0022, .0022), 33)[..., None]; streak = np.where((y < .33)[..., None], noise(P, (.0022, .010, .0022), 34)[..., None], streak)
    c = hexc("#2b211a")*(1+.10*n1+.07*n2)
    flank = S01(.62, .36, y)*S01(.32, .05, np.abs(x+.05)); c = c*(1-.55*flank)+hexc("#3b2b1f")*.55*flank; low = S01(.24, .09, y); c = c*(1-.65*low)+hexc("#513a27")*.65*low
    chest = S01(.36, .43, x+.25*(.5-y))*S01(.56, .50, y)*S01(.11, .05, np.abs(z)); under = S01(-.25, -.7, N[..., 1])*S01(.45, .36, y)*(y > .2)[..., None]; pale = np.maximum(chest, .55*under)*(1+.12*n2); c = c*(1-.8*pale)+hexc("#5f4631")*.8*pale
    muzzle = S01(.548, .585, x)*S01(.69, .655, y-(x-.55)*.1); cheek = S01(.515, .55, x)*S01(.665, .63, y); mz = np.maximum(muzzle, .7*cheek)*(1+.1*n2); c = c*(1-.85*mz)+hexc("#57412e")*.85*mz; brow = (np.exp(-((x-.545)/.011)**2-((y-.757)/.008)**2-((np.abs(z)-.036)/.014)**2))[..., None]; c = c*(1-.55*brow)+hexc("#5c432d")*.55*brow
    lip = S01(.0062, .0018, LIPS.query(P.reshape(-1, 3), distance_upper_bound=.02)[0].reshape(x.shape)); c = c*(1-.8*lip)+hexc("#17110f")*.8*lip
    c = c*(1+(g-1)*.85)*(1+.085*streak); nose = S01(.612, .622, x+.25*(y-.655))*S01(.628, .638, y); c = c*(1-nose)+img*.62*nose; pad = (S01(-.55, -.8, N[..., 1])*S01(.035, .02, y)); c = c*(1-pad)+hexc("#241d1a")*g*pad; return np.clip(c, 0, 1)
EYES = {}; LIPS = None
def eye_paint(c, P, sg, dark):
    """a brown eye looking out of the head, with the sky in it. P: places on the shepherd's dog"""
    o, n, fwd, up = EYES[sg]; q = P-o; a, b = q@fwd, q@up; near = np.abs(q@n) < .02; lid = np.hypot((a+.0005)/.0125, (b-.0003+.0045*(a/.0125)**2*0)/.0066); r = np.hypot(a, b); inside = S01(1.05, .93, lid)*near[..., None]; rim = S01(1.42, 1.08, lid)*(1-inside)*near[..., None]
    c = c*(1-dark*rim)+hexc("#120d0b")*dark*rim; white = hexc("#40302a"); ang = np.arctan2(b, a); ray = .5+.5*np.sin(ang*23+np.sin(ang*7)*2); iris = hexc("#7a431a")*(.72+.35*ray[..., None])*(1.12-.55*S01(.0028, .0066, r))+hexc("#b06a26")*.26*(S01(.0062, .0035, r)*S01(.0005, -.0045, b)); eye = white*(1-S01(.0078, .0068, r))+iris*S01(.0078, .0068, r); eye = eye*(1-.8*S01(.0010, 0, np.abs(r-.0070))); eye = eye*(1-S01(.0034, .0028, r))+hexc("#0a0706")*S01(.0034, .0028, r); eye = eye*(1-.45*S01(.0015, .0058, b))
    g1 = S01(1.12, .72, np.hypot((a-.0021)/.0026, (b-.0024)/.0021)); g2 = S01(1.1, .3, np.hypot((a+.0030)/.0024, (b+.0026)/.0013))*.42; eye = eye*(1-g1)+np.array([1., .93, .80])*g1; eye = eye*(1-g2)+hexc("#c79a63")*g2; return c*(1-inside)+eye*inside
def find_eyes(v, f):
    N = normals(v, f)
    for sg in (-1, 1):
        o = np.array([.5395, .7245, sg*.0530]); m = np.linalg.norm(v-o, axis=1) < .013; n = N[m].mean(0); n /= np.linalg.norm(n); i = np.argmin(np.linalg.norm(v-o, axis=1)); o = v[i]*0+o+n*((v[m]-o)@n).mean(); fwd = np.cross([0, 1., 0], n)*1.; fwd /= np.linalg.norm(fwd); fwd *= np.sign(fwd[0]) or 1; up = np.cross(n, fwd); up *= np.sign(up[1]); EYES[sg] = (o, n, fwd, up)
def picture(i): return np.asarray(Image.open(tmp(f"dog_{i}.png" if i else ("dog_src_0.png" if os.path.exists(tmp("dog_src_0.png")) else "dog_0.png"))).convert("RGB"))
def leather(w, h, r, marks):
    """tanned ox hide, blackened by grease and wear, with a stitched edge; marks: studs painted on, for far away"""
    X, Y = np.meshgrid(np.arange(w), np.arange(h)); u, t = X/w, (Y+.5)/h; g = lambda s: gaussian_filter(r.normal(size=(h, w)), s, mode="wrap"); k = lambda a: a/(np.abs(a).max()+1e-9); big, mid, fine = k(g((h*.18, h*.5))), k(g(h*.03)), k(g(.7)); c = hexc("#4a2c1a")*(1+.30*big+.20*mid+.22*fine)[..., None]; e = np.minimum(t, 1-t); wear = np.exp(-((e-.115)/.028)**2)*(.6+.8*np.clip(mid+.3, 0, 1)); c = c*(1-.4*wear[..., None])+hexc("#8a6040")*.4*wear[..., None]; edge = sstep(.055, .035, e)[..., None]; c = c*(1-edge)+hexc("#9a7a58")*(1+.25*fine[..., None])*edge
    st = (np.abs(e-.155) < .016) & ((u*150) % 1 < .55); c = np.where(st[..., None], hexc("#b59a72")*(1+.2*fine[..., None]), c); crack = np.clip(1-np.abs(k(g((h*.02, h*.10))))*14, 0, 1)*(big > .1); c = c*(1-.35*crack[..., None])
    for ph, y in studs():      # dirt round every stud
        d = np.hypot(((u*2*np.pi-ph+np.pi) % (2*np.pi)-np.pi)/(2*np.pi)*ROUND, (t-.5)*COLLAR_ALL-y); s = sstep(.0125, .0065, d)[..., None]; c = c*(1-.55*s)
        if marks: s = sstep(.0085, .0065, d)[..., None]; hi = sstep(.006, .001, np.hypot(((u*2*np.pi-ph+np.pi) % (2*np.pi)-np.pi)/(2*np.pi)*ROUND, (t-.5)*COLLAR_ALL-y-.0022))[..., None]; c = c*(1-s)+(hexc("#4c4742")+hexc("#5a5650")*hi)*s
    return np.clip(c, 0, 1)
def strip(body):
    """the lowest part of the three pictures: colour, roughness, relief"""
    r = np.random.default_rng(8); C = np.tile(hexc("#2b211a"), (HIGH, SIDE, 1)); R = np.full((HIGH, SIDE), .7); Hh = np.zeros((HIGH, SIDE))
    def fill(b, c, rough, hgt=None): x, y, w, h = b; C[y:y+h, x:x+w] = c; R[y:y+h, x:x+w] = rough; Hh[y:y+h, x:x+w] = 0 if hgt is None else hgt
    g = lambda w, h, s: (lambda a: a/np.abs(a).max())(gaussian_filter(r.normal(size=(h, w)), s))
    for b, marks in ((BAND, False), (FARBAND, True)): c = leather(b[2], b[3], r, marks); L = c@np.array([.3, .59, .11]); fill(b, c, .62-.12*gaussian_filter(r.normal(size=(b[3], b[2])), 6)*5, gaussian_filter(L, 1)*5)
    w, h = IRON[2:]; a, b_, c_ = g(w, h, 14), g(w, h, 3), g(w, h, .8); rust = np.clip(a*1.6+b_*.7-.1, 0, 1)[..., None]; c = hexc("#55504b")*(1+.28*b_+.18*c_)[..., None]; c = c*(1-.6*rust)+hexc("#5d3823")*(1+.3*c_[..., None])*.6*rust; fill(IRON, c, .46+.30*rust[..., 0], b_*.8+c_*.4)
    fill(SUEDE, hexc("#9a7a58")*(1+.2*g(*SUEDE[2:], 1))[..., None], .85); V = np.linspace(0, 1, GUM[3])[:, None, None]; fill(GUM, (hexc("#2c1717")*(1-V)+hexc("#8c4a45")*V*(1-V)*2.2+hexc("#6d3431")*V*V)*(1+.10*g(*GUM[2:], 4))[..., None], .38)
    U = np.abs(np.linspace(-1, 1, TONGUE[2]))[None, :, None]; fill(TONGUE, hexc("#a85a55")*(1-.25*U**2-.30*np.exp(-(U/.07)**2))*(1+.10*g(*TONGUE[2:], 1.5))[..., None], .36); V = np.linspace(0, 1, TOOTH[3])[:, None, None]; fill(TOOTH, (hexc("#b7a177")*(1-V)+hexc("#e6dcc4")*V)*(1+.05*g(*TOOTH[2:], 3))[..., None], .35); fill(GORGE, hexc("#160a0a")[None, None], .6)
    for sg in EYE: c, rough, rel = body[sg]; x, y, w, h = EYE[sg]; C[y:y+h, x:x+w] = c; R[y:y+h, x:x+w] = rough; Hh[y:y+h, x:x+w] = rel
    gy, gx = np.gradient(Hh); N = np.stack([-gx*.9, gy*.9, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); return np.clip(C, 0, 1), np.clip(R, 0, 1), N
def main():
    global ROUND, COLLAR_ALL, LIPS
    z = np.load(tmp("dog_skin.npz")); names = [str(q) for q in z["names"]]; v, f, uv = z["v"], z["f"], z["uv"]; W = np.zeros((len(v), len(names))); np.put_along_axis(W, z["J"].astype(int), z["W"], 1); find_eyes(v, f); path = lips(v, f); q = v[path]; LIPS = cKDTree(np.concatenate([q[:-1]+(q[1:]-q[:-1])*k for k in np.linspace(0, 1, 6)])); v1, W = shorn(v, f, W, names); v2, f, W, low = slit(v1, f, W, names, path); old = np.r_[v, v[path[1:-1]]]; full = names+["ring"]
    # the eyes get a piece of the picture to themselves
    uv = uv.copy(); src = uv.copy(); isle = {}
    for sg in EYE:
        o, n, fwd, up = EYES[sg]; q = old-o; m = (np.linalg.norm(q, axis=1) < .0205) & (normals(old, f)@n > .15); t = m[f].all(1); a = np.stack([q@fwd*sg, q@up], 1)/.044; x, y, w, h = EYE[sg]; uv[t] = np.stack([(x+(a[f[t]][..., 0]+.5)*w)/SIDE, (HIGH-y-(.5-a[f[t]][..., 1])*h)/SIDE], -1); isle[sg] = t; print("eye", sg, o.round(4), "faces", n.round(2), t.sum(), "triangles")
    rest = ~(isle[1] | isle[-1]); uv[rest, :, 1] = STRIP+uv[rest, :, 1]*(1-STRIP)
    v3 = warp(v2); C = Collar(v3); v3 = C.press(v3); ROUND = C.round(); COLLAR_ALL = C.WIDE+.006
    # the shepherd's dog never sits up: for that the skin of the trunk has to be shared out more evenly between the bones
    A = mean_of(near_to(len(v3), edges(f))); x, y = v3[:, 0], v3[:, 1]; even_ = (sstep(.22, .30, y)*(1-sstep(.30, .40, x))*sstep(-.47, -.40, x))[:, None]*.8
    fore = [names.index(k+s) for k in ("scapula", "upperF", "lowerF", "cannonF") for s in "LR"]; keep = np.where(y > .23, sstep(.03, .16, x), 1); lost = (W[:, fore]*(1-keep)[:, None]).sum(1); W[:, fore] *= keep[:, None]; back = sstep(-.05, .12, x); W[:, names.index("spine2")] += lost*(1-back); W[:, names.index("chest")] += lost*back
    for _ in range(60): W = W+even_*(A@W-W)
    # the skin under the collar moves in one piece with it
    h = np.abs((v3-C.c)@C.n); on = (1-sstep(C.WIDE/2+.004, C.WIDE/2+.040, h))*(np.linalg.norm(v3-C.c, axis=1) < .2); k = names.index("neck2"); W *= (1-on)[:, None]; W[:, k] += on; A = mean_of(near_to(len(v3), edges(f))); soft = ((h > C.WIDE/2+.004) & (h < C.WIDE/2+.06) & (np.linalg.norm(v3-C.c, axis=1) < .22) & (v3[:, 0] < warp([[.50, .6, 0]])[0, 0]))[:, None]
    for _ in range(10): W = np.where(soft, .5*W+.5*(A@W), W)
    from importlib import util; spec = util.spec_from_file_location("w3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "3_weights.py")); m3 = util.module_from_spec(spec); spec.loader.exec_module(m3); J, w4 = m3.limit(W/W.sum(1, keepdims=True)); np.savez(tmp("watchdog_skin.npz"), v=v3, f=f, uv=uv, J=J.astype(np.uint8), W=w4, names=full)
    for lod in ("near", "mid", "far"):
        B = Bits()
        if lod != "far": gullet(B, v2[path], v2[low], full, lod)
        buckle(B, C, full, lod); print(lod, "collar and mouth:", B.save(f"watchdog_wing_{lod}.npz"), "triangles")
    top = hook(C); json.dump(dict(ring=[round(float(q), 4) for q in top], hang=round(2*RING[0]-RING[1], 4)), open(tmp("ring.json"), "w")); q = v3[(np.abs(v3[:, 0]-RIG["watchdog"]["scapulaR"][1][0]) < .02) & (np.abs(v3[:, 2]) < .02)]; print("ring hangs from", top.round(4), "| height at the withers %.3f m, at the head %.3f m, long %.2f m" % (q[:, 1].max(), v3[:, 1].max(), np.ptp(v3[:, 0])))
    if "shape" in sys.argv: return
    big = SIDE; pics = [picture(i) for i in range(3)]; img = np.asarray(Image.fromarray(pics[0]).resize((big, big), Image.LANCZOS))/255.; rough = np.asarray(Image.fromarray(pics[1]).resize((big, big), Image.LANCZOS))[..., 1]/255.; nor = np.asarray(Image.fromarray(pics[2]).resize((big, big), Image.LANCZOS))/127.5-1
    ON = normals(v2, f); (P, N), _ = spread_over((big, big), src, f, [old[f], ON[f]]); c = look(img, P, N, 9); body = {}
    for sg in EYE:
        c = c if sg not in EYES else c; t = isle[sg]; x, y, w, h = EYE[sg]; loc = np.stack([(uv[t][..., 0]*SIDE-x)/w, 1-((HIGH-uv[t][..., 1]*SIDE)-y)/h], -1); (p_, n_, s_), _ = spread_over((w, h), loc, f[t], [old[f[t]], ON[f[t]], src[t]]); H4 = pics[0].shape[0]; X, Y = np.clip((s_[..., 0]*H4).astype(int), 0, H4-1), np.clip(((1-s_[..., 1])*H4).astype(int), 0, H4-1); im = gaussian_filter(pics[0][Y, X]/255., (.6, .6, 0)); base = look(im, p_, n_, 12); e = eye_paint(base, p_, sg, .85); o, nn, fwd, up = EYES[sg]; q = p_-o; wet = sstep(1.1, .95, np.hypot(q@fwd/.0125, q@up/.0066)); body[sg] = (e, .72-.60*wet, np.zeros((h, w)))
    s, rs, ns = strip(body); hb = SIDE-HIGH; small = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).resize((SIDE, hb), Image.LANCZOS)); x, y = P[..., 0], P[..., 1]; nose = sstep(.612, .622, x+.25*(y-.655))*sstep(.628, .638, y); R = np.clip(.60+.10*(rough-.85)+.05*noise(P, (.02, .012, .012), 41), .4, .9)*(1-nose)+.42*nose
    Image.fromarray(np.concatenate([small(c), (s*255).astype(np.uint8)])).save(tmp("watchdog_0.png")); R3 = lambda a: np.stack([np.ones_like(a), a, np.zeros_like(a)], -1); Image.fromarray(np.concatenate([small(R3(R)), (R3(rs)*255).astype(np.uint8)])).save(tmp("watchdog_1.png"))
    face = sstep(.50, .53, x)*sstep(.58, .61, y); k = (.30+.55*face)[..., None]; q = noise(P, (.0045, .0016, .0016), 51); nor = np.stack([nor[..., 0]*k[..., 0]+.05*q, nor[..., 1]*k[..., 0]+.05*noise(P, (.0045, .0016, .0016), 52), np.maximum(nor[..., 2], .3)], -1); nor /= np.linalg.norm(nor, axis=-1, keepdims=True); Image.fromarray(np.concatenate([small(nor*.5+.5), ((ns*.5+.5)*255).astype(np.uint8)])).save(tmp("watchdog_2.png")); print("pictures done")
def eyes():
    import shutil
    if not os.path.exists(tmp("dog_src_0.png")): shutil.copy(tmp("dog_0.png"), tmp("dog_src_0.png"))
    z = np.load(tmp("dog_skin.npz")); v, f, uv = z["v"], z["f"], z["uv"]; find_eyes(v, f); img = np.asarray(Image.open(tmp("dog_src_0.png")).convert("RGB")).copy(); n = img.shape[0]
    for sg in (-1, 1):
        o = EYES[sg][0]; t = (np.linalg.norm(v-o, axis=1) < .03)[f].all(1) & ((normals(v, f)@EYES[sg][1])[f] > .1).all(1); u = uv[t]; a, b = u.reshape(-1, 2).min(0), u.reshape(-1, 2).max(0); x0, x1, y0, y1 = int(a[0]*n)-2, int(b[0]*n)+3, int((1-b[1])*n)-2, int((1-a[1])*n)+3; loc = np.stack([(u[..., 0]*n-x0)/(x1-x0), 1-((1-u[..., 1])*n-y0)/(y1-y0)], -1); (P,), on = spread_over((x1-x0, y1-y0), loc, f[t], [v[f[t]]]); c = img[y0:y1, x0:x1]/255.; e = eye_paint(c, P, sg, .55); e = np.where(on[..., None], e, c); img[y0:y1, x0:x1] = (np.clip(e, 0, 1)*255).astype(np.uint8); print("eye", sg, o.round(4), x1-x0, "x", y1-y0)
    Image.fromarray(img).save(tmp("dog_0.png"))
if __name__ == "__main__": eyes() if "eyes" in sys.argv else main()
