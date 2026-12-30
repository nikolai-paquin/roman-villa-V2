"""Sandals (sole, bands, ankle strap, toe thong) fitted to his feet, the belt with a plain bronze ring buckle, and the leather texture set. -> parts/sandals.pkl, belt.pkl, tex/leather_*"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from anim import *; from partlib import *; from scipy.spatial import cKDTree, ConvexHull; from scipy.ndimage import gaussian_filter, gaussian_filter1d; from PIL import Image
import tunic; GB = tunic.GB; BWD = GB["belt_w"]; KB = BWD/.027; s = S(); v0 = s.body; F = s.faces; rg = np.random.default_rng(2); SOLE = .009; N1 = len(s.names)
V = dict(belt=(.815, .985), strap=(.63, .79), edge=(.50, .60)); BED = (.02, .02, .46, .40); METAL = (.80, .25)       # atlas rows; footbed box; metal patch
def sample(m, n=160000):
    f = F[m[F].all(1)]; t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); nn = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]); a = np.linalg.norm(nn, axis=1); i = rg.choice(len(t), n, p=a/a.sum()); u = rg.random((n, 2)); k = u.sum(1) > 1; u[k] = 1-u[k]; return v[t[i, 0]]*(1-u.sum(1))[:, None]+v[t[i, 1]]*u[:, :1]+v[t[i, 2]]*u[:, 1:], (nn/a[:, None])[i]*FL
def resample_(p, n, closed=False):
    p = np.asarray(p, float); p = np.vstack([p, p[:1]]) if closed else p; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], n+1 if closed else n); q = np.stack([np.interp(t, d, p[:, k]) for k in range(3)], 1); return q[:-1] if closed else q
def ribbon(B, path, width, thick, cen, closed=False, taper=None, row="strap", per=.064, lift=.0004, shade=1.):
    """strap with rounded edges lying on a path; cen: the outward direction is away from this point (or per-point normals)"""
    n = len(path); nx = np.roll(path, -1, 0)-np.roll(path, 1, 0) if closed else np.gradient(path, axis=0); T = nx/np.linalg.norm(nx, axis=1, keepdims=True); O = np.asarray(cen) if np.ndim(cen) == 2 else path-cen; O = O-T*(O*T).sum(1, keepdims=True); O /= np.linalg.norm(O, axis=1, keepdims=True); W = np.cross(T, O); w = width*np.ones(n) if taper is None else width*taper
    prof = [(-.5, lift), (-.47, thick*.8), (-.25, thick), (.25, thick), (.47, thick*.8), (.5, lift)]; vv = [0, .05, .25, .75, .95, 1]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([path, path[:1]]) if closed else path, axis=0), axis=1))]
    m = n+1 if closed else n; P = np.concatenate([path[np.arange(m) % n]+W[np.arange(m) % n]*(a*w[np.arange(m) % n])[:, None]+O[np.arange(m) % n]*h for a, h in prof]); r0, r1 = V[row]; UV = np.concatenate([np.stack([L[:m]/per+rgoff[0], np.full(m, r0+(r1-r0)*q)], 1) for q in vv]); rgoff[0] = (rgoff[0]+.37) % 1
    fs = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(5) for j in range(m-1)]
    nn = np.cross(P[fs[2*(m-1)][1]]-P[fs[2*(m-1)][0]], P[fs[2*(m-1)][3]]-P[fs[2*(m-1)][0]]); fs = [q[::-1] for q in fs] if nn@O[0] < 0 else fs
    return P, fs, UV, np.tile([shade, shade, shade, 1], (len(P), 1))
rgoff = [0.]
def inside(poly, p):
    a, b = poly, np.roll(poly, -1, 0); c = np.zeros(len(p), bool)
    for (x0, y0), (x1, y1) in zip(a, b): c ^= ((y0 > p[:, 1]) != (y1 > p[:, 1])) & (p[:, 0] < (x1-x0)*(p[:, 1]-y0)/((y1-y0) or 1e-12)+x0)
    return c
def skinw(p, tree, W, k=6): d, i = tree.query(p, k=k); w = 1/(d+.002)**2; w /= w.sum(1, keepdims=True); q = np.einsum('nk,nkb->nb', w, W[i]); return {s.names[b]: q[:, b] for b in range(N1) if q[:, b].max() > .004}
B = Build()
for sd, FL in (("l", 1), ("r", -1)):
    v = v0*np.array([FL, 1, 1.]); m = (v[:, 0] > 0) & (v[:, 2] < .22); P, PN = sample(m); PT = cKDTree(P); near = np.where(m & (v[:, 2] < .20))[0]; TW = cKDTree(v[near]); WW = s.W[near]; under = np.where(m & (v[:, 2] < .030))[0]; TU = cKDTree(v[under]); WU = s.W[under]
    def emit(q, mat="leather", low=False):
        p, f, uv, c = q
        if not low:      # nothing of a strap may sink into the skin
            d_, i_ = PT.query(p); hgt = ((p-P[i_])*PN[i_]).sum(1); k_ = np.arange(len(p))*6//len(p); need = np.where((k_ == 0) | (k_ == 5), .0006, .0020); p = p+PN[i_]*(np.maximum(0, need-hgt)*(d_ < .012))[:, None]
        w = skinw(p, TU if low else TW, WU if low else WW, 12 if low else 6); f = [t[::-1] for t in f] if FL < 0 else f; B.add(p*np.array([FL, 1, 1.]), f, np.asarray(uv), mat, w, c=c)
    # ---- sole outline from the foot's own shadow
    lo = P[P[:, 2] < .036]; ys = np.linspace(min(.044, lo[:, 1].max()-.0045), -.200, 40); xm, xM = np.array([(lambda q: (q.min(), q.max()))(lo[np.abs(lo[:, 1]-y) < .004][:, 0]) for y in ys]).T; xm = gaussian_filter1d(xm, 1.6)-.0035; xM = gaussian_filter1d(xM, 1.6)+.0040; xM = np.maximum(xM, gaussian_filter1d(xM, 5))
    ring = np.concatenate([np.stack([xm, ys], 1), np.stack([xM, ys], 1)[::-1]]); hx = (xm[0]+xM[0])/2; tx = (xm[-1]+xM[-1])/2; heel = np.array([[hx+(xM[0]-xm[0])/2*np.cos(a)*.95, ys[0]+.0135*np.sin(a)] for a in np.linspace(0, np.pi, 9)[1:-1]]); toe = np.array([[tx-(xM[-1]-xm[-1])/2*np.cos(a)*.95-.004*np.sin(a), ys[-1]-.0150*np.sin(a)] for a in np.linspace(0, np.pi, 9)[1:-1]])
    ring = np.concatenate([np.stack([xm, ys], 1), toe, np.stack([xM, ys], 1)[::-1], heel]); r3 = resample_(np.c_[ring, np.zeros(len(ring))], 44, True)[:, :2]; r3 = np.stack([gaussian_filter1d(r3[:, k], 1.2, mode="wrap") for k in (0, 1)], 1); c0 = r3.mean(0); n = len(r3); tn = np.roll(r3, -1, 0)-np.roll(r3, 1, 0); out = np.stack([tn[:, 1], -tn[:, 0]], 1); out /= np.linalg.norm(out, axis=1, keepdims=True); out *= np.sign(((r3-c0)*out).sum(1).mean()); bx0, bx1 = r3[:, 0].min(), r3[:, 0].max(); by0, by1 = r3[:, 1].min(), r3[:, 1].max()
    bed = lambda p: np.stack([BED[0]+(p[:, 1]-by0)/(by1-by0)*(BED[2]-BED[0]), BED[1]+(p[:, 0]-bx0)/(bx1-bx0)*(BED[3]-BED[1])], 1)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([r3, r3[:1]]), axis=0), axis=1))]; ix = np.arange(n+1) % n; z3 = lambda p, z: np.c_[p, np.full(len(p), z)]; e0, e1 = V["edge"]
    p = np.concatenate([z3(r3+out*o, z)[ix] for o, z in ((-.0008, SOLE), (.0006, SOLE-.0013), (.0002, SOLE*.52), (.0009, .0014), (-.0006, 0))]); uv = np.concatenate([np.stack([L/.09, np.full(n+1, e0+(e1-e0)*q)], 1) for q in (1, .86, .5, .14, 0)]); f = [(i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j) for i in range(4) for j in range(n)]; nn = np.cross(p[f[0][1]]-p[f[0][0]], p[f[0][3]]-p[f[0][0]]); f = [q[::-1] for q in f] if nn[:2]@out[0] < 0 else f; emit((p, f, uv, np.ones((len(p), 4))), low=True)
    from scipy.spatial import Delaunay
    yy = np.linspace(by1-.016, by0+.018, 9); cl = np.array([[(lambda q: (q.min()+q.max())/2)(r3[np.abs(r3[:, 1]-y) < .012][:, 0]), y] for y in yy])
    for z, sg, o in ((SOLE, 1, -.0008), (0, -1, -.0006)):      # caps triangulated on the outline's own points, so there is no gap and the sole can bend at the ball
        rim = r3+out*o; q = np.vstack([rim, cl]); tri = Delaunay(q).simplices; tri = tri[inside(rim, q[tri].mean(1))]; p = z3(q, z); f = [tuple(int(i) for i in t_) for t_ in tri]; f = [t_ if (np.cross(p[t_[1]]-p[t_[0]], p[t_[2]]-p[t_[0]])[2]*sg > 0) else t_[::-1] for t_ in f]; sh = 1. if sg > 0 else .5; emit((p, f, bed(p), np.tile([sh, sh, sh, 1], (len(p), 1))), low=True)
    ex = lambda y, side: np.interp(y, ys[::-1], (xm if side < 0 else xM)[::-1])
    def band(y0, tilt, n=15):
        k = np.abs(P[:, 1]-(y0+tilt*P[:, 2])) < .0016; q = P[k][:, [0, 2]]; q = q[(q[:, 1] > .016) & (q[:, 1] < .102)]; h = q[ConvexHull(q).vertices]; cx = h[:, 0].mean(); cx = (h[:, 0].min()+h[:, 0].max())/2; cz = (h[:, 1].min()+h[:, 1].max())/2; a = np.arctan2(-(h[:, 0]-cx), -(h[:, 1]-cz)) % (2*np.pi); h = h[np.argsort(a)]; h = h[h[:, 1] > h[:, 1].min()+.007]; p = np.vstack([[ex(y0, -1)+.0035, .0045], h, [ex(y0, 1)-.0035, .0045]]); p3 = np.stack([p[:, 0], y0+tilt*p[:, 1], p[:, 1]], 1); p3 = resample_(p3, 60); 
        for c in (0, 1, 2): p3[1:-1, c] = gaussian_filter1d(p3[:, c], 1.8)[1:-1]
        return resample_(p3, n), np.array([cx, y0, .010])
    def on(p, off): d, i = PT.query(p); return P[i]+PN[i]*off
    b1, c1 = band(-.137, .10); emit(ribbon(B, b1, .0125, .0024, c1)); b2, c2 = band(-.086, .10); emit(ribbon(B, b2, .0125, .0025, c2))
    # ankle strap: closed loop, lower at the heel
    ps, slope = np.array([0, .046, .088]), (.126-.088)/(-.052-.046); k = np.abs(P[:, 2]-(ps[2]+slope*(P[:, 1]-ps[1]))) < .0016; q = P[k][:, :2]; h = q[ConvexHull(q).vertices]; cc = h.mean(0); h = h[np.argsort(np.arctan2(h[:, 1]-cc[1], h[:, 0]-cc[0]))]; lp = np.c_[h, ps[2]+slope*(h[:, 1]-ps[1])]; lp = resample_(lp, 80, True); lp = np.stack([gaussian_filter1d(lp[:, c], 2.5, mode="wrap") for c in range(3)], 1); lp = resample_(lp, 26, True); emit(ribbon(B, lp, .0110, .0025, np.array([cc[0], cc[1], lp[:, 2].mean()]), closed=True, lift=.0002))
    for side in (-1, 1):        # uprights from the sole to the ankle strap
        a = lp[np.argmin(np.abs(lp[:, 1]+.004)+1e3*(np.sign(lp[:, 0]-cc[0]) != side))]; yb = -.020; g = np.array([ex(yb, side)-side*.0030, yb, .0045]); pts = [g]
        for u in (.25, .45, .65, .85, 1.): z_ = .0045+(a[2]-.0045)*u; y_ = yb+(a[1]-yb)*u; q = P[(np.abs(P[:, 2]-z_) < .003) & (np.abs(P[:, 1]-y_) < .003)]; x_ = (q[:, 0].max() if side > 0 else q[:, 0].min()); pts.append(np.array([x_+side*.0006, y_, z_]))
        p3 = resample_(pts, 40); p3[1:-1] = gaussian_filter1d(p3, 2.5, axis=0)[1:-1]; emit(ribbon(B, resample_(p3, 9), .0110, .0020, np.tile([side, 0, .15], (9, 1))))
    fr = lp[np.argmin(lp[:, 1])]; tp = b2[np.argmax(b2[:, 2])]; way = resample_(np.array([[.170, -.168, .010], [.170, -.164, .024], [.170, -.153, .046], [.171, -.137, .054], [tp[0]-.002, tp[1]-.012, tp[2]], [tp[0], tp[1], tp[2]+.002], [fr[0], fr[1]-.002, fr[2]-.003]]), 40); w2 = way.copy(); w2[4:] = on(way[4:], .0016); w2[2:-1] = gaussian_filter1d(w2, 1.8, axis=0)[2:-1]; d, i = PT.query(w2); nr = PN[i].copy(); nr[:4] = [0, -.6, .8]; nr = gaussian_filter1d(nr, 3, axis=0); j = np.linspace(0, 39, 13).astype(int); emit(ribbon(B, w2[j], .0085, .0022, nr[j], taper=np.r_[.45, .6, .85, np.ones(10)]))
B.done("sandals"); BARE = tunic.GB["shoes"] == "bare"
if BARE: import partlib; os.remove(os.path.join(partlib.D, "sandals.pkl"))      # barefoot
# ---------------------------------------------------------------- belt
bz = tunic.drape()[4]; nb = len(bz)//4; mid = (bz[:nb]+bz[3*nb:])/2; W5 = lambda n: {"pelvis": np.full(n, .5), "spine_01": np.full(n, .5)}
B = Build(); FL = 1; n = 56; path = resample_(mid, n, True); an = np.arctan2(path[:, 0], -(path[:, 1]-mid[:, 1].mean())); path[:, 2] += .0012*np.sin(3*an+1)+.0008*np.sin(7*an); path = np.stack([gaussian_filter1d(path[:, c], 1.0, mode="wrap") for c in range(3)], 1); cen = np.array([0, mid[:, 1].mean(), path[:, 2].mean()]); radial = path-cen; radial[:, 2] = 0
WB = lambda p: W5(len(p))
if GB.get("calm_belt"):      # a high girdle lies on the finished cloth and moves with it
    from scipy.spatial import cKDTree; from scipy.ndimage import maximum_filter1d; tu_ = get("tunic"); q_ = np.asarray(tu_["v"], float)[:tu_["base"]]; ang = lambda v: np.arctan2(v[:, 0], -(v[:, 1]-cen[1])); r_ = lambda v: np.hypot(v[:, 0], v[:, 1]-cen[1]); aq, rq, ap, rp = ang(q_), r_(q_), ang(path), r_(path); up_ = rp.copy()
    for k_ in range(len(path)):
        d_ = np.abs((aq-ap[k_]+np.pi) % (2*np.pi)-np.pi); m_ = (d_ < .09) & (np.abs(q_[:, 2]-path[k_, 2]) < BWD*.5+.004) & (rq < rp[k_]+.022); up_[k_] = max(up_[k_], rq[m_].max(initial=0)+.0015)
    up_ = gaussian_filter1d(maximum_filter1d(up_, 3, mode="wrap"), 1.2, mode="wrap"); path[:, :2] = cen[:2]+(path[:, :2]-cen[:2])*(up_/rp)[:, None]; radial = path-cen; radial[:, 2] = 0; TT_ = cKDTree(q_); nm_ = list(tu_["W"]); WQ = np.stack([np.asarray(tu_["W"][n_])[:len(q_)] for n_ in nm_], 1)
    def WB(p): d_, i_ = TT_.query(np.asarray(p), k=30); w_ = 1/(d_+.02)**2; w_ /= w_.sum(1, keepdims=True); o_ = np.einsum("nk,nkb->nb", w_, WQ[i_]); c4 = np.sort(o_, 1)[:, -4][:, None]; o_ = np.where(o_ >= c4, o_, 0); o_ /= o_.sum(1, keepdims=True); return {n_: o_[:, b_] for b_, n_ in enumerate(nm_) if o_[:, b_].max() > 0}
p, f, uv, c = ribbon(B, path, BWD, .0036, radial, closed=True, row="belt", per=.155, lift=-.001); B.add(p, f, uv, "leather", WB(p), c=c)
at = lambda a, o: np.stack([np.interp(a, *(lambda i: (an[i], path[i, k]+o*(radial/np.linalg.norm(radial, axis=1, keepdims=True))[i, k]))(np.argsort(an))) for k in range(3)], -1)
a0 = .10; al = np.linspace(a0, a0+1.15, 13); tail = at(al, .0036); tail[:, 2] += np.linspace(0, -.004, 13); p, f, uv, c = ribbon(B, tail, .0245*KB, .0034, tail-cen*np.array([1, 1, 0])-np.array([0, 0, 1.])*tail, taper=np.r_[np.ones(10), .97, .80, .22], row="belt", per=.155); B.add(p, f, uv, "leather", WB(p), c=c)
q = at(np.array([a0+.42, a0+.4201]), .0072); d = at(np.array([a0+.42]), 0)[0]-cen; d[2] = 0; d /= np.linalg.norm(d); up = np.array([0, 0, 1.]); kp = np.array([q[0]+up*z*KB+d*(-.006 if abs(z) > .015 else 0) for z in (-.0168, -.0155, 0, .0155, .0168)]); p, f, uv, c = ribbon(B, kp, .0095, .0022, np.tile(d, (5, 1)), row="strap", shade=.8); B.add(p, f, uv, "leather", WB(p), c=c)       # keeper loop
c_ = at(np.array([a0]), .0062)[0]; d = c_-cen; d[2] = 0; d /= np.linalg.norm(d); sx = np.cross(up, d); NU, NV = 20, 7; th, ph = np.meshgrid(np.arange(NU)*2*np.pi/NU, np.arange(NV)*2*np.pi/NV, indexing="ij"); R0, r0 = .0168, .0023; rr = R0+r0*np.cos(ph); p = (c_+(rr*np.cos(th)*.92)[..., None]*sx+(rr*np.sin(th)*KB**.85)[..., None]*up+(r0*np.sin(ph)*1.0)[..., None]*d).reshape(-1, 3); f = [(i*NV+j, ((i+1) % NU)*NV+j, ((i+1) % NU)*NV+(j+1) % NV, i*NV+(j+1) % NV) for i in range(NU) for j in range(NV)]; nn = np.cross(p[f[1][1]]-p[f[1][0]], p[f[1][3]]-p[f[1][0]]); f = [t[::-1] for t in f] if nn@d < 0 else f
UVm = np.stack([METAL[0]+.08*np.cos(th.ravel()), METAL[1]+.08*np.sin(th.ravel())], 1); B.add(p, f, UVm, "leather", WB(p))
tg = np.array([c_+sx*x+d*h for x, h in ((-.0165, .0030), (-.004, .0052), (.008, .0048), (.0185, .0032))]); p, f, uv, c = ribbon(B, tg, .0036, .0022, np.tile(d, (4, 1)), taper=np.array([1, 1, .9, .6])); B.add(p, f, np.tile([METAL[0]+.02, METAL[1]], (len(p), 1)), "leather", WB(p))
B.done("belt")
# ---------------------------------------------------------------- leather textures, 1024
N = 1024; TEXD = os.path.join(SRC, "tex"); r = np.random.default_rng(11)
def nz(sx, sy, seed): q = gaussian_filter(np.random.default_rng(seed).standard_normal((N, N)), (sy, sx), mode="wrap"); return q/q.std()
grain = nz(1.6, 1.6, 1)*.5+nz(3.5, 3.5, 2)*.6; crease = -np.clip(np.abs(nz(5, 9, 3))*-1+.35, 0, 1); mott = nz(40, 30, 4); mott2 = nz(11, 9, 5); H = grain*.030+crease*.10; vv = ((np.arange(N)[::-1]+.5)/N)[:, None]*np.ones((1, N)); uu = ((np.arange(N)+.5)/N)[None]*np.ones((N, 1))
base = np.array([.115, .050, .022])*np.array(GB["leather"])*(1+.16*mott+.10*mott2+.10*grain)[..., None]; rough = .58+.05*mott2-.03*mott; metal = np.zeros((N, N)); ss = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1)); worn = np.array([.30, .165, .085])
for k, (a, b) in V.items():
    q = (vv-a)/(b-a); m = (q > -.12) & (q < 1.12); e = np.minimum(q, 1-q)
    if k != "edge":
        w = ss(.17, .02, e+.030*mott2+.018*grain)*m; base = base*(1-.62*w[..., None])+worn*.62*w[..., None]; H = H-np.where(m, ss(.10, .0, e)*.35, 0); rough = rough-.10*w; gr = np.exp(-((e-.15)/.018)**2)*m; base *= (1-.35*gr)[..., None]; H -= gr*.35
        sp = 26 if k == "belt" else 40; st = (np.abs((uu*sp) % 1-.5) < .30)*np.exp(-((e-.15)/.017)**2)*m; base = base*(1-.7*st[..., None])+np.array([.36, .26, .15])*.7*st[..., None]; H += st*.5
        if k == "belt" and GB["belt"]: m2 = (q > -.12) & (q < 1.12); base = np.where(m2[..., None], (np.array(GB["belt"])*(1+.14*mott+.10*mott2+.10*grain)[..., None])*(1-.45*w[..., None])+np.array(GB["belt"])*1.5*.45*w[..., None]*(1-.5*st[..., None])+.10*st[..., None], base)
        if k == "belt": pol = ss(.2, .45, e)*m; base *= (1+.22*pol*(1+.4*mott2))[..., None]; rough -= .12*pol
    else:
        lay = np.sin(q*2*np.pi*3); base = np.where(m[..., None], np.array([.165, .085, .043])*(1+.18*mott2+.12*lay+.12*nz(14, 1.2, 8))[..., None], base); H = np.where(m, lay*.18+nz(12, 1.2, 8)*.07, H); dirt = ss(.45, 0, q)*m; base = base*(1-.55*dirt[..., None])+np.array([.20, .155, .11])*.55*dirt[..., None]; rough = np.where(m, .74, rough)
# footbed: polished and darkened where the foot rests (print taken from the real foot)
v = v0; FL = 1; m = (v[:, 0] > 0) & (v[:, 2] < .05); P, PN = sample(m); lo = P[(P[:, 2] < .0165)]; bw, bh = int((BED[2]-BED[0])*N), int((BED[3]-BED[1])*N); ys_, xs_ = lo[:, 1], lo[:, 0]
_b = B; pr = np.histogram2d((BED[3]-BED[1])*0+(xs_-.1365)/(.239-.1365), (ys_+.2150)/(.0575+.2150), bins=(bh, bw), range=((0, 1), (0, 1)))[0]; pr = gaussian_filter((pr > 0).astype(float), 5); y0 = int((1-BED[3])*N); x0 = int(BED[0]*N); reg = np.zeros((N, N)); reg[y0:y0+bh, x0:x0+bw] = pr[::-1]; bm = (uu > BED[0]-.02) & (uu < BED[2]+.02) & (vv > BED[1]-.02) & (vv < BED[3]+.02); bedc = np.array([.20, .110, .058])*(1+.12*mott+.10*mott2+.08*grain)[..., None]; bedc = bedc*(1-.52*reg[..., None]); base = np.where(bm[..., None], bedc, base); rough = np.where(bm, .66-.18*reg, rough); H = np.where(bm, grain*.03-reg*.25, H)
mm = (np.abs(uu-METAL[0]) < .16) & (np.abs(vv-METAL[1]) < .16); base = np.where(mm[..., None], np.array([.34, .215, .105])*(1+.10*mott2)[..., None]*(1-.35*ss(.2, 1.4, mott))[..., None], base); metal = np.where(mm, .92, metal); rough = np.where(mm, .42+.08*mott2, rough); H = np.where(mm, grain*.02, H)
srgb = lambda c: np.where(np.clip(c, 0, 1) <= .0031308, np.clip(c, 0, 1)*12.92, 1.055*np.clip(c, 0, 1)**(1/2.4)-.055); gx = (np.roll(H, -1, 1)-np.roll(H, 1, 1))/2; gy = (np.roll(H, -1, 0)-np.roll(H, 1, 0))/2; nn = np.dstack([-gx*3.2, gy*3.2, np.ones((N, N))]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); sv = lambda a, f: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(os.path.join(TEXD, f))
sv(srgb(base), "leather_color.png"); sv(nn*.5+.5, "leather_normal.png"); sv(np.dstack([np.ones((N, N)), np.clip(rough, .2, .95), metal]), "leather_orm.png")
