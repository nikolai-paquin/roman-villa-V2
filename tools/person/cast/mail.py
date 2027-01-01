"""mail.py: a shirt of iron rings over the finished tunic (garb.py: mail=True), with the doubled shoulders, their leather edge and the bronze clasp, a soldier's belt with bronze plates over it, and for the captain the straps that carry his medals.
The shirt is laid as a sheet in polar coordinates round the trunk: how far out the body and the skirt beneath it reach in every direction, spanned over hollows as a heavy shirt spans them, drawn in by the belt. Then openings are cut into it.
What the wool does under it nobody sees: it is taken away there, and near the openings it is pressed in under the edge. Every point moves with the tunic (below the belt) or the skin (above it), so the layers stay in their order.
Runs after even.py. -> parts/mail.pkl (material "mail"), parts/harness.pkl (material "leather"), parts/shell.pkl (all of it together, for a cloak to lie on), parts/tunic.pkl, tex/mail_color.png, tex/mail_orm.png, mail.json (where medals hang). May be repeated."""
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, tunic; from anim import *; from partlib import *; from waist import hull; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter, gaussian_filter1d; from PIL import Image
GB = tunic.GB
if "pictures" in sys.argv:      # only the shirt's pictures again; no part is touched
    import partlib; put = partlib.put = lambda *a, **k: None
s = S(); b, F = s.body, s.faces; ss = lambda a, c, x: np.clip((x-a)/(c-a), 0, 1)**2*(3-2*np.clip((x-a)/(c-a), 0, 1)); TEXD = os.path.join(SRC, "tex"); rg = np.random.default_rng(GB["seed"]+9); nm = [str(n) for n in s.names]
fam = lambda *a: s.W[:, [i for i, n in enumerate(nm) if n.split("_")[0] in a]].sum(1); arm = fam("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb"); head = fam("head")
tu = get("tunic")
if "whole" in tu: tu.pop("v_pre", None); tu.update(tu.pop("whole"))      # run again: the tunic as it was before any mail
nb = tu["base"]; tv = np.asarray(tu["v"], float); whole = {k: tu[k] for k in ("v", "f", "uv", "mat")}
ZB, HEM, TILE, UVM = GB.get("mail_belt", 1.005), GB.get("mail_hem", .672), .0288, 1.70; sh = {sd: s.h("upperarm_"+sd) for sd in "lr"}; ZP = 1.215; q = b[(np.abs(b[:, 2]-1.20) < .02) & (arm < .1)]; CY = (q[:, 1].min()+q[:, 1].max())/2; RR = .185
# ------------------------------------------------------------------ polar coordinates: below ZP level rings, above it a dome
def polar(p): d = p-np.array([0, CY, 0]); rh = np.hypot(d[:, 0], d[:, 1]); up = np.maximum(d[:, 2]-ZP, 0); return np.arctan2(d[:, 0], -d[:, 1]), np.where(d[:, 2] < ZP, d[:, 2]-ZP, np.arctan2(up, rh)*RR), np.hypot(rh, up)
def place(th, t, R): f = np.maximum(t, 0)/RR; return np.stack([np.sin(th)*np.cos(f)*R, CY-np.cos(th)*np.cos(f)*R, ZP+np.where(t < 0, t, np.sin(f)*R)], -1)
NA = 88; TH = (np.arange(NA)-NA/2)*2*np.pi/NA; low = np.linspace(HEM-ZP, 0, 27); hi = np.linspace(0, 1.50*RR, 15)[1:]; TT = np.r_[low, hi]; NT = len(TT); TG, SG = np.meshgrid(TH, TT)      # (NT, NA)
def dense(m, n=260000): f = F[m[F].all(1)]; t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); a = np.linalg.norm(np.cross(b[t[:, 1]]-b[t[:, 0]], b[t[:, 2]]-b[t[:, 0]]), axis=1); i = rg.choice(len(t), n, p=a/a.sum()); u = rg.random((n, 2)); k = u.sum(1) > 1; u[k] = 1-u[k]; return b[t[i, 0]]*(1-u.sum(1))[:, None]+b[t[i, 1]]*u[:, :1]+b[t[i, 2]]*u[:, 1:]
def reach(p, how=lambda x: x.max(), wa=1.2, wt=.014):
    """how far out the points reach round every knot of the sheet; empty places filled from their neighbours"""
    a, t, R = polar(p); T = cKDTree(np.c_[a*.18, t]); T2 = [T]+[cKDTree(np.c_[(a+o)*.18, t]) for o in (2*np.pi, -2*np.pi)]; out = np.full(TG.shape, np.nan); L = [q_.query_ball_point(np.c_[TG.ravel()*.18, SG.ravel()], wt*wa) for q_ in T2]
    for k in range(TG.size):
        i = sum((l[k] for l in L), [])
        if len(i) > 3: out.flat[k] = how(R[i])
    w = np.isfinite(out).astype(float); v = np.where(w > 0, out, 0.); 
    for sg in (1.2, 2.5, 5, 10, 20): f = gaussian_filter(v, sg, mode=("nearest", "wrap")); g = gaussian_filter(w, sg, mode=("nearest", "wrap")); m = np.isnan(out) & (g > .02); out[m] = (f/np.maximum(g, 1e-9))[m]
    return np.where(np.isnan(out), np.nanmean(out), out), w > 0
thr = fam("neck")+head; trunk = (arm < .5) & (thr < .5) & (b[:, 2] > HEM-.05) & (b[:, 2] < 1.53); R0, _ = reach(dense(trunk))
def spanned(R, k):      # a heavy shirt spans hollows: towards the outline of each ring
    out = R.copy()
    for j in range(NT): c = np.cos(max(TT[j], 0)/RR); xy = np.c_[np.sin(TH), -np.cos(TH)]*(R[j]*c)[:, None]; h = hull(xy); h = np.vstack([h, h[:1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1))]; q = np.stack([np.interp(np.linspace(0, d[-1], 1200), d, h[:, i]) for i in (0, 1)], 1); a = np.arctan2(q[:, 0], -q[:, 1]); o = np.argsort(a); r = np.interp(TH, a[o], np.hypot(q[:, 0], q[:, 1])[o], period=2*np.pi)/c; out[j] = R[j]*(1-k[j])+np.maximum(r, R[j])*k[j]
    return out
zz = np.where(TT < 0, ZP+TT, 9.); kz = np.where(zz < .96, 1., np.where(zz < 9, .8, .55)); R = spanned(gaussian_filter(R0, (.8, .8), mode=("nearest", "wrap")), kz)
a_t, t_t, r_t = polar(tv[:nb]); slv = np.asarray(sum((np.asarray(w)[:nb] for k, w in tu["W"].items() if k.split("_")[0] in ("upperarm", "lowerarm")), np.zeros(nb))) > .25; sk = tv[:nb][(tv[:nb, 2] < .97) & ~slv]; Rs, _ = reach(sk, lambda x: np.percentile(x, 55), 3.2); Rs = gaussian_filter(Rs, (1.5, 4), mode=("nearest", "wrap"))
drop = np.clip((ZB-zz)/(ZB-HEM), 0, 1)[:, None]; lay = .0165+.007*drop**.7; R = R+lay; wS = ss(ZB-.02, ZB-.16, zz)[:, None]; R = np.maximum(R, R*(1-wS)+(Rs*.985)*wS); R = gaussian_filter(R, (1.0, 1.4), mode=("nearest", "wrap"))
jb = np.exp(-((zz-ZB)/.030)**2)[:, None]; over = (ss(ZB+.012, ZB+.045, zz)*ss(ZB+.150, ZB+.055, zz))[:, None]; zn = rg.uniform(0, 7, 6)
def wave(th, n, k, seed): r = np.random.default_rng(seed); return sum(r.uniform(.4, 1)*np.cos(m*th+r.uniform(0, 6.28)) for m in range(max(1, n-k), n+k+1))/np.sqrt(k+.5)*.62
lean = .35*(zz-ZB)[:, None]; fold = wave(TG+lean, 15, 4, GB["seed"]); fold2 = wave(TG-.6*lean, 22, 5, GB["seed"]+1); R = R-.0045*jb+over*(.0105+.0032*fold2)+(.0024*fold2*ss(ZB+.30, ZB+.03, zz)[:, None]*ss(ZB, ZB+.02, zz)[:, None])+(.0085*fold*drop**1.1+.0025*fold2*np.minimum(1, drop*6)*(1-drop))
# shoulders: the doubling lies over the top of the arm as well
cap = (thr < .5) & (b[:, 2] > 1.33) & (b[:, 2] < 1.53) & (np.abs(b[:, 0]) < .262) & (fam("lowerarm", "hand") < .1); Rc, okc = reach(dense(cap)); Rc = np.maximum(gaussian_filter(Rc, (.7, .7), mode=("nearest", "wrap"))+.0175, R); wc = ss(.045, .085, SG); RD = gaussian_filter(R*(1-wc)+np.maximum(R, Rc)*wc, (.8, 1.1), mode=("nearest", "wrap"))
R = R*(1-wc)+np.minimum(R, RD)*wc
base, top_ = place(TG, SG, R), place(TG, SG, RD+.0058)
# ------------------------------------------------------------------ openings: scalar fields on the sheet, positive where the shirt is
yn = b[(np.abs(b[:, 2]-1.475) < .012) & (np.abs(b[:, 0]) < .06)][:, 1].mean()
def neck(P): return np.sqrt((P[..., 0]/.092)**2+((P[..., 1]-yn)/np.where(P[..., 1] < yn, .092, .070))**2)-1+np.clip((1.37-P[..., 2])/.04, 0, 9)
def armh(P):
    out = np.full(P.shape[:-1], 9.)
    for sd, sg in (("l", 1), ("r", -1)): c = sh[sd]; e = np.sqrt(((P[..., 1]-c[1]-.004)/.072)**2+((P[..., 2]-c[2]+.050)/.092)**2)-1; out = np.minimum(out, np.where(P[..., 0]*sg > .10, e, 9.))
    return out
def yoke(P):
    """the doubling: broad across the back and the shoulders, two flaps down the chest"""
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; front = ss(CY+.035, CY-.030, y); xo = .118-.10*np.clip(1.40-z, 0, .3)*.15; flap = np.minimum(np.minimum((x-.021)/.02, (xo-x)/.02), (z-1.262)/.02); shd = (lambda q, w: -.45*np.log(np.exp(-q/.45)+np.exp(-w/.45)))((z-1.404)/.02, (.206-x)/.02);      # ends on the shoulder, with a round corner
    f_ = np.maximum(flap, np.minimum(shd, (x-.021)/.02)); r_ = np.minimum((z-1.300)/.02, np.maximum((.150-x)/.02, (z-1.392)/.02)); return f_*front+r_*(1-front)
def grid_mesh(P, first=0):
    q = []
    for j in range(first, NT-1):
        for i in range(NA): i1 = (i+1) % NA; q += [((j, i), (j, i1), (j+1, i1)), ((j, i), (j+1, i1), (j+1, i))]
    return q
def clip(tris, val):
    """cuts a triangle mesh along val = 0; corners stay on the sheet as (row, column) numbers so that everything else can be worked out from them. Returns points (row, column), faces, and the cut edges in order of the faces"""
    pts, idx, out, rim = [], {}, [], []
    def pt(rc):
        k = (round(rc[0], 5), round(rc[1] % NA, 5))
        if k not in idx: idx[k] = len(pts); pts.append((rc[0], rc[1] % NA))
        return idx[k]
    for t in tris:
        t = [(float(j), float(i)) for j, i in t]; c1 = max(i for _, i in t); t = [(j, i+NA if c1-i > NA/2 else i) for j, i in t]; v = [val(*p) for p in t]
        if max(v) <= 0: continue
        poly, cut = [], []
        for k in range(3):
            p, w, p1, w1 = t[k], v[k], t[(k+1) % 3], v[(k+1) % 3]
            if w > 0: poly.append(p)
            if (w > 0) != (w1 > 0): u = np.clip(w/(w-w1), .06, .94); c = (p[0]+(p1[0]-p[0])*u, p[1]+(p1[1]-p[1])*u); poly.append(c); cut.append((c, w > 0))
        ids = [pt(p) for p in poly]
        for k in range(1, len(ids)-1):
            if len({ids[0], ids[k], ids[k+1]}) == 3: out.append((ids[0], ids[k], ids[k+1]))
        if len(cut) == 2: a, c = (cut[0][0], cut[1][0]) if cut[0][1] else (cut[1][0], cut[0][0]); rim.append((pt(a), pt(c)))
    return np.array(pts), out, rim
def bil(G):
    G = np.asarray(G); 
    def f(j, i): j = np.clip(j, 0, NT-1.0001); j0 = np.floor(j).astype(int); i0 = np.floor(i).astype(int); u, w = j-j0, i-i0; u, w = (u[..., None], w[..., None]) if G.ndim == 3 else (u, w); return (G[j0, i0 % NA]*(1-w)+G[j0, (i0+1) % NA]*w)*(1-u)+(G[j0+1, i0 % NA]*(1-w)+G[j0+1, (i0+1) % NA]*w)*u
    return f
nk_b, ar_b, yk = neck(base), armh(base), np.minimum(yoke(top_), neck(top_)/.35); hide = ss(.9, 1.6, gaussian_filter(np.clip(yoke(base), -2, 3), (.6, .6), mode=("nearest", "wrap")))      # base sheet well under the doubling is left out
fb = bil(np.minimum(np.minimum(nk_b/.35, ar_b/.35), np.where(hide > .5, -1., 1.)*np.abs(hide-.5)*4)); fy = bil(yk); one = lambda f: (lambda j, i: float(f(np.array(j), np.array(i))))
Pb, Fb, rimb = clip(grid_mesh(base), one(fb)); jy = int(np.argmax(TT > .02)); Py, Fy, rimy = clip(grid_mesh(top_, jy), one(fy)); at = lambda G, p: bil(G)(p[:, 0], p[:, 1])
# ------------------------------------------------------------------ weights: the skin above the belt, the skirt's own joints below it
wn = nm+[k for k in tu["W"] if k not in nm]; T_ = cKDTree(tv[:nb][~slv]); WT = np.stack([np.asarray(tu["W"][k])[:nb][~slv] if k in tu["W"] else np.zeros((~slv).sum()) for k in wn], 1); sm_ = (head < .2) & (fam("lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb", "foot", "ball", "calf") < .05); T_b = cKDTree(b[sm_]); WB = np.concatenate([s.W[sm_], np.zeros((sm_.sum(), len(wn)-len(nm)))], 1)
def near(T, W, p, k): d, i = T.query(p, k=k); w = 1/(d+.006)**2; w /= w.sum(1, keepdims=True); return np.einsum('nk,nkj->nj', w, W[i])
def weigh(P):
    p = P.reshape(-1, 3); A, B_ = near(T_b, WB, p, 14).reshape(NT, NA, -1), near(T_, WT, p, 14).reshape(NT, NA, -1); k = ss(ZB+.035, ZB-.045, zz)[:, None, None]; W = A*(1-k)+B_*k; W = np.stack([gaussian_filter(W[..., j], (1.1, 1.3), mode=("nearest", "wrap")) for j in range(W.shape[2])], -1); return W/W.sum(-1, keepdims=True)
Wb, Wy = weigh(base), weigh(top_); wd = lambda W: {k: W[:, j] for j, k in enumerate(wn) if W[:, j].max() > .004}
# ------------------------------------------------------------------ pictures' coordinates, in metres / UVM: the shirt left, the doubling right
rowlen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=2).mean(1))]; CIRC = np.linalg.norm(np.roll(base, -1, 1)-base, axis=2).sum(1)[5:30].mean(); assert CIRC < 1.22*UVM
def uv_b(p): return np.stack([.006+p[:, 1]/NA*CIRC/UVM, .006+np.interp(p[:, 0], np.arange(NT), rowlen)/UVM], 1)
ridge = [(x, max(((top_[..., 2][np.abs(np.abs(top_[..., 0])-x) < .012]).max() if (np.abs(np.abs(top_[..., 0])-x) < .012).any() else 1.4), 1.3)) for x in np.linspace(0, .25, 26)]; rx = np.array(ridge); rl = np.r_[0, np.cumsum(np.hypot(np.diff(rx[:, 0]), np.diff(rx[:, 1])))]
U0 = .006+CIRC/UVM+.20; 
def uv_y(p, P): x, y, z = P[:, 0], P[:, 1]-CY, P[:, 2]; zr = np.interp(np.abs(x), rx[:, 0], rx[:, 1]); d = np.maximum(zr-z, 0)+np.abs(y)*.55; return np.stack([U0+np.sign(x)*np.interp(np.abs(x), rx[:, 0], rl)*.62/UVM, .24+np.where(y < 0, -1, 1)*d/UVM], 1)
B = Build(); H = Build()
def sheet(P, p, f, uv, W, rim, inner, deep):
    f = np.array(f); n = np.zeros_like(P); q = np.cross(P[f[:, 1]]-P[f[:, 0]], P[f[:, 2]]-P[f[:, 0]]); [np.add.at(n, f[:, k], q) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12; out = ((P-np.array([0, CY, 1.1]))*n).sum(1).mean() > 0; f = f if out else f[:, ::-1]; n = n if out else -n
    wrap = uv[f][:, :, 0].max(1)-uv[f][:, :, 0].min(1) > .4 if inner else np.zeros(len(f), bool); uvl = [[tuple(u) for u in uv[q_]] for q_ in f]
    for k in np.where(wrap)[0]: uvl[k] = [(u+(CIRC/UVM if u < .3 else 0), w) for u, w in uvl[k]]
    B.add(P, [tuple(int(i) for i in q_) for q_ in f], uvl, "mail", wd(W), n=n)
    r = [(a, c) for a, c in rim]; ids = sorted({i for e in r for i in e}); mp = {i: k for k, i in enumerate(ids)}; e = P[ids]; ni = n[ids]; m = len(ids); V = np.concatenate([e, e-ni*deep]); fr = []; uvr = []
    for a, c in r:
        a, c = (a, c) if out else (c, a); q_ = (mp[a], mp[c], mp[c]+m, mp[a]+m); fr.append(q_); u0, u1 = uv[a], uv[c]; u1 = u1 if abs(u1[0]-u0[0]) < .4 else u0; uvr.append([tuple(u0), tuple(u1), (u1[0], u1[1]+.003), (u0[0], u0[1]+.003)])
    if fr: B.add(V, fr, uvr, "mail", wd(np.concatenate([W[ids]]*2)))
    return n
P1 = at(base, Pb); n1 = sheet(P1, Pb, Fb, uv_b(Pb), at(Wb, Pb), rimb, True, .0045)
hemr = [i for i in range(len(Pb)) if Pb[i, 0] < 1e-6]; hemr = sorted(hemr, key=lambda i: Pb[i, 1]); m = len(hemr); hv = P1[hemr]; hn = n1[hemr]*np.array([1, 1, 0]); hu = uv_b(Pb[hemr]); hf = [(i, (i+1) % m, (i+1) % m+m, i+m) for i in range(m)]; B.add(np.concatenate([hv, hv-hn*.005+np.array([0, 0, .001])]), [q[::-1] for q in hf], [[(hu[i][0], hu[i][1])]*4 for i in range(m)], "mail", wd(np.concatenate([at(Wb, Pb[hemr])]*2)))
P2 = at(top_, Py); n2 = sheet(P2, Py, Fy, uv_y(Py, P2), at(Wy, Py), rimy, False, .0062)
# ------------------------------------------------------------------ leather: the edge of the doubling, belt, plates, clasp
IRON = (.55, .25); uvI = lambda n: np.stack([IRON[0]+.045*rg.uniform(-1, 1, n), IRON[1]+.15*rg.uniform(-1, 1, n)], 1); T1 = cKDTree(np.concatenate([P1, P2])); W1 = np.concatenate([at(Wb, Pb), at(Wy, Py)]); stick = lambda p, k=6: wd(near(T1, W1, p, k))
def ribbon(path, normal, width, thick, uvf, closed=False):
    n = len(path); T = (np.roll(path, -1, 0)-np.roll(path, 1, 0)) if closed else np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)+1e-12; O = normal-T*(normal*T).sum(1, keepdims=True); O /= np.linalg.norm(O, axis=1, keepdims=True); W = np.cross(T, O); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; prof = [(-.5, -.0012, 0), (-.45, thick, .07), (.45, thick, .93), (.5, -.0012, 1)]
    V = np.concatenate([path+W*(a*width)+O*h for a, h, _ in prof]); m = n if closed else n-1; tot = L[-1]+np.linalg.norm(path[0]-path[-1]); f, uv = [], []
    for i in range(3):
        for j in range(m): j1 = (j+1) % n; l0, l1 = L[j], (tot if closed and j1 == 0 else L[j1]); f.append((i*n+j, i*n+j1, (i+1)*n+j1, (i+1)*n+j)); uv.append([uvf(l0, prof[i][2]), uvf(l1, prof[i][2]), uvf(l1, prof[i+1][2]), uvf(l0, prof[i+1][2])])
    q = f[n if n < len(f) else 0]; nn = np.cross(V[q[1]]-V[q[0]], V[q[3]]-V[q[0]]); 
    if nn@O[q[0] % n] < 0: f, uv = [x[::-1] for x in f], [x[::-1] for x in uv]
    return V, f, uv
strap = lambda L, a: (L/.40, .63+.16*a); plain = lambda L, a: (L/.40, .66+.10*a)
def loops(rim):
    nx = {}; [nx.setdefault(a, []).append(c) for a, c in rim]; left = set(nx); out = []; first = sorted(left-{c for v in nx.values() for c in v})
    while left:
        i = first.pop() if first else min(left); left.discard(i); l = [i]
        while True:
            c = [k for k in nx.get(l[-1], []) if k in left]
            if not c: break
            left.discard(c[0]); l.append(c[0])
        out.append(l)
    return out
def resample(p, n, closed): p = np.vstack([p, p[:1]]) if closed else p; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], n+1 if closed else n); q = np.stack([np.interp(t, d, p[:, k]) for k in range(3)], 1); return q[:-1] if closed else q
T2 = cKDTree(P2); sheetn = lambda p, k=5: (lambda w: w/np.linalg.norm(w, axis=1, keepdims=True))(n2[T2.query(p, k=k)[1]].mean(1))
ls = sorted(loops(rimy), key=len, reverse=True); print("doubling edges", [len(l) for l in ls][:6])
for l in ls:
    p = P2[l]; per = np.linalg.norm(np.diff(p, axis=0), axis=1).sum(); 
    if per < .15: continue
    cl = np.linalg.norm(p[0]-p[-1]) < .03; k = max(12, int(per/.017)); p = resample(p, k, cl); p = np.stack([gaussian_filter1d(p[:, j], .8, mode="wrap" if cl else "nearest") for j in range(3)], 1); n_ = sheetn(p); V, f, uv = ribbon(p+n_*.0009, n_, .0095, .0021, plain, cl); H.add(V, f, uv, "leather", stick(V))
zb = lambda th: ZB+.004*np.cos(th)-.002; Rf = bil(np.maximum(R, 0)); NBL = 72
def out_at(th, z, lift=0.): th = np.asarray(th, float); z = np.asarray(z, float)+0*th; j = np.interp(z-ZP, TT, np.arange(NT)); r = Rf(j, (th/(2*np.pi)*NA+NA/2) % NA); return np.stack([np.sin(th)*(r+lift), CY-np.cos(th)*(r+lift), z], -1)
th = np.linspace(-np.pi, np.pi, NBL, endpoint=False); BW = .046; mx = lambda th, lift: np.maximum.reduce([np.hypot(*(out_at(th, zb(th)+o, lift)-np.array([0, CY, 0]))[:, :2].T) for o in (-.021, -.011, 0, .011, .021)]); rb = gaussian_filter1d(mx(th, .0022), 1.6, mode="wrap"); belt = lambda t, lift=0., dz=0.: np.stack([np.sin(t)*(np.interp(t, th, rb, period=2*np.pi)+lift), CY-np.cos(t)*(np.interp(t, th, rb, period=2*np.pi)+lift), zb(t)+dz], -1); radial = lambda t: np.stack([np.sin(t), -np.cos(t), 0*t], -1)
V, f, uv = ribbon(belt(th), radial(th), BW, .0028, strap, True); H.add(V, f, uv, "leather", stick(V, 10))
def slab(c, X, Y, N_, w, h, kind="boss"):
    """a cast plate: bevelled border, sunk field, a boss in the middle; X along the belt, Y up, N_ outward"""
    V, f = [], []; q = lambda x, y, z: V.append(c+X*x+Y*y+N_*z) or len(V)-1; rect = lambda a, d, z: [q(-a, -d, z), q(a, -d, z), q(a, d, z), q(-a, d, z)]; r = [rect(w/2, h/2, -.001), rect(w/2, h/2, .0024), rect(w/2-.0022, h/2-.0022, .0036), rect(w/2-.0048, h/2-.0048, .0036), rect(w/2-.0062, h/2-.0062, .0018)]
    for a, d in zip(r, r[1:]): f += [(a[k], a[(k+1) % 4], d[(k+1) % 4], d[k]) for k in range(4)]
    f.append(tuple(r[-1])); K = 12; rad = min(w, h)/2-.0085; g = [[q(rad*u*np.cos(2*np.pi*k/K), rad*u*np.sin(2*np.pi*k/K), z) for k in range(K)] for u, z in ((1., .0015), (.95, .0034), (.72, .0036), (.62, .0022), (.42, .0044))]; t = q(0, 0, .0062)
    for a, d in zip(g, g[1:]): f += [(a[k], a[(k+1) % K], d[(k+1) % K], d[k]) for k in range(K)]
    f += [(g[-1][k], g[-1][(k+1) % K], t) for k in range(K)]; V = np.array(V); X_, Y_ = np.meshgrid(range(1), range(1)); return V, f
np_ = 15
for k in range(np_):
    t = -np.pi+(k+.5)*2*np.pi/np_
    if abs(t) < .16: continue
    c = belt(np.array([t]), .0026)[0]; d = belt(np.array([t-.07, t+.07])); X = d[1]-d[0]; X /= np.linalg.norm(X); Y = np.array([0, 0, 1.]); N_ = np.cross(X, Y); Y = np.cross(N_, X); V, f = slab(c, X, Y, N_, .040, .050); fl = np.cross(V[f[0][1]]-V[f[0][0]], V[f[0][3]]-V[f[0][0]])@(V[list(f[0])].mean(0)-c) < 0; H.add(V, [q[::-1] for q in f] if fl else f, uvI(len(V)), "leather", {a: np.full(len(V), x.mean()) for a, x in stick(V, 10).items()})
def tubes(path, r, K=6):
    path = np.asarray(path, float); n = len(path); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.array([0, -1., .2]); V = []; r = np.broadcast_to(r, n)
    for p, t, q in zip(path, T, r): a = a-t*(a@t); a /= np.linalg.norm(a); c = np.cross(t, a); V += [p+(a*np.cos(x)+c*np.sin(x))*q for x in 2*np.pi*np.arange(K)/K]
    V = np.array(V+[path[0], path[-1]]); f = [(i*K+k, i*K+(k+1) % K, (i+1)*K+(k+1) % K, (i+1)*K+k) for i in range(n-1) for k in range(K)]; f = f if np.cross(V[f[0][1]]-V[f[0][0]], V[f[0][3]]-V[f[0][0]])@(V[f[0][0]]-path[0]) > 0 else [q[::-1] for q in f]; e = len(V); return V, f+[(k, (k+1) % K, e-2)[::1 if False else -1] for k in range(K)]+[((n-1)*K+k, (n-1)*K+(k+1) % K, e-1) for k in range(K)]
# buckle in front: a ring, its tongue, and the strap's end hanging a hand's breadth
c0 = belt(np.array([0.]), .004)[0]; a_ = np.linspace(0, 2*np.pi, 17); V, f = tubes(np.stack([c0[0]+.027*np.cos(a_)*np.where(np.cos(a_) > 0, 1, .72), np.full(17, c0[1]-.0030), c0[2]+.029*np.sin(a_)], 1), .0033); H.add(V, f, uvI(len(V)), "leather", stick(V, 10)); V, f = tubes([c0+np.array([-.020, -.0035, 0]), c0+np.array([0, -.0065, .0004]), c0+np.array([.029, -.0060, 0])], [.0028, .0026, .0014]); H.add(V, f, uvI(len(V)), "leather", stick(V, 10))
pe = np.array([[c0[0]+.018+.001*k, 0, c0[2]-.014-.0125*k] for k in range(10)]); pe[:, 1] = [out_at(np.arctan2(p[0], .13), p[2], .0045)[1]-(.0015 if k > 1 else .003) for k, p in enumerate(pe)]; pe[:, 1] = gaussian_filter1d(np.minimum(pe[:, 1], np.minimum.accumulate(pe[:, 1])*.35+pe[:, 1]*.65), 1.); V, f, uv = ribbon(pe, np.tile([0., -1, .05], (10, 1)), .020, .0020, plain); H.add(V, f, uv, "leather", stick(V, 12)); V, f = slab(pe[-1]+np.array([0, -.0022, .004]), np.array([1., 0, 0]), np.array([0, 0, 1.]), np.array([0, -1., 0]), .021, .024); H.add(V, f if np.cross(V[f[0][1]]-V[f[0][0]], V[f[0][3]]-V[f[0][0]])[2] < 0 else [q[::-1] for q in f], uvI(len(V)), "leather", {a: np.full(len(V), x.mean()) for a, x in stick(V, 12).items()})
# clasp: two hooks like an S lying on its side, held by a stud in the middle, one end in each flap
zc = 1.318; yf = lambda x, z, o=.0: P2[np.argsort(np.hypot(P2[:, 0]-x, P2[:, 2]-z)+9*(P2[:, 1] > CY))[:6]][:, 1].min()-o
yc = min(yf(.034, zc), yf(-.034, zc), out_at(np.array([0.]), zc)[0, 1])-.0035
for sg in (1, -1):
    t = np.linspace(0, 1, 15); x = sg*(.004+.041*t); z = zc+sg*(.0085*np.sin(t*np.pi*1.55))*(1+.3*t); y = np.array([min(yc, yf(a, c, .0028)) for a, c in zip(x, z)]); V, f = tubes(np.stack([x, gaussian_filter1d(y, 1.), z], 1), .0030+.0010*np.sin(np.pi*t)); H.add(V, f, uvI(len(V)), "leather", {a: np.full(len(V), w.mean()) for a, w in stick(V, 12).items()})
def dome(c, N_, r, h, K=14): u = np.cross(N_, [0, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(N_, u); g = [(1., 0.), (1., .35), (.8, .55), (.5, .9)]; V = np.array([c+(u*np.cos(x)+w*np.sin(x))*r*a+N_*h*z for a, z in g for x in 2*np.pi*np.arange(K)/K]+[c+N_*h]); f = [(i*K+k, i*K+(k+1) % K, (i+1)*K+(k+1) % K, (i+1)*K+k) for i in range(3) for k in range(K)]+[(3*K+k, 3*K+(k+1) % K, 4*K) for k in range(K)]; return V, f if np.cross(V[f[0][1]]-V[f[0][0]], V[f[0][3]]-V[f[0][0]])@(V[0]-c) > 0 else [q[::-1] for q in f]
for c, r in ((np.array([0, yc-.001, zc]), .0105),)+tuple((np.array([sg*.046, yf(sg*.046, zc+sg*.004, .002), zc-sg*.0085]), .0060) for sg in (1, -1)): V, f = dome(c, np.array([0, -1., 0]), r, r*.55); H.add(V, f, uvI(len(V)), "leather", {a: np.full(len(V), w.mean()) for a, w in stick(V, 12).items()})
note = {}
if GB.get("medals"):      # straps for the captain's medals, over everything else on his chest and back
    env = np.maximum(R, np.where(bil(np.clip(yk, -3, 3))(SG*0+np.arange(NT)[:, None], np.arange(NA)[None]+0*SG) > -.6, RD+.0085, 0)); env = gaussian_filter(env, (1.1, 1.1), mode=("nearest", "wrap")); fe = bil(env); H0 = s.h("spine_03")
    def on(x, z, lift):      # the point of the chest at x, z (front) by a few steps of search along the sheet
        a, t = np.arctan2(x, .12), z-ZP
        for _ in range(12): r = fe(np.array(np.interp(t, TT, np.arange(NT))), np.array((a/(2*np.pi)*NA+NA/2) % NA)); p = place(np.array(a), np.array(t), r+lift); a += (x-p[0])/.12*.8; t += (z-p[2])*.8
        return p
    X3, Z3 = (-.088, 0, .088), (1.318, 1.226, 1.134); node = {(i, j): on(x, z, .0030) for i, x in enumerate(X3) for j, z in enumerate(Z3)}; lines = [[(x, z) for z in np.linspace(1.47 if x else 1.318, 1.120, 20 if x else 12)] for x in X3]+[[(x, z) for x in np.linspace(-.150, .150, 18)] for z in Z3]
    for l in lines: p = np.array([on(x, z, .0016) for x, z in l]); p = np.stack([gaussian_filter1d(p[:, k], .8, mode="nearest") for k in range(3)], 1); e = p-np.array([0, CY, 1.10]); e[:, 2] *= .3; V, f, uv = ribbon(p, e, .0135, .0021, plain); H.add(V, f, uv, "leather", stick(V, 8))
    med = []
    for (i, j), p in node.items():
        if j == 0 and GB.get("cloak"): continue      # the upper row lies under the cloak
        e = .014; dx, dz = on(X3[i]+e, Z3[j], .003)-on(X3[i]-e, Z3[j], .003), on(X3[i], Z3[j]+e, .003)-on(X3[i], Z3[j]-e, .003); n_ = np.cross(dx, dz); n_ /= np.linalg.norm(n_); n_ *= -np.sign(n_[1]); w = near(T1, W1, p[None], 12)[0]; med.append(dict(at=(p+n_*.0022).tolist(), n=n_.tolist(), kind="lion" if (i, j) in ((1, 0), (0, 2), (2, 2)) else "medusa", w={wn[k]: round(float(w[k]), 3) for k in np.argsort(-w)[:3]}))
    note["medals"] = med
H.done("harness"); B.done("mail")
# ------------------------------------------------------------------ the wool beneath: gone where it cannot be seen, pressed in under the edges
a, t, r = polar(tv); j = np.interp(t, TT, np.arange(NT)); i = (a/(2*np.pi)*NA+NA/2) % NA; Rm = bil(np.maximum(R, np.where(bil(yk)(np.arange(NT)[:, None]+0*SG, np.arange(NA)[None]+0*SG) > 0, RD, 0)))(j, i); z = tv[:, 2]; Pm = place(a, np.clip(t, HEM-ZP, None), Rm); ah, nh, yh = armh(Pm), neck(Pm), np.minimum(yoke(Pm), 1.); armw = np.zeros(len(tv)); armw[:nb] = sum((np.asarray(w)[:nb] for k, w in tu["W"].items() if k.split("_")[0] in ("upperarm", "lowerarm")), np.zeros(nb))
below = np.clip(HEM-z, 0, None); lim = Rm-.0062+.38*np.clip(below-.004, 0, None); cover = ((ah > 0) | (yh > 0)) & (nh > -.35); far_ = np.clip(armw*1.0-.0, 0, 1); sidey = (np.abs(tv[:, 0]) > .150) & (z < 1.40) & (z > ZB+.05); press = np.where(cover | (below > 0), np.minimum(r, lim), r); press = np.where(below > .10, r, press); outsl = sidey & (r > Rm+.004) & (armw > .35); press = np.where(outsl, r, press)      # the sleeve beside the ribs hangs outside the shirt
_, io = np.unique(np.round(tv, 5), axis=0, return_inverse=True); io = io.reshape(-1); e_ = np.array([(io[a_], io[b_]) for q in tu["f"] for a_, b_ in zip(q, q[1:]+q[:1])]); e_ = np.concatenate([e_, e_[:, ::-1]]); M_ = io.max()+1; dg = np.maximum(np.bincount(e_[:, 0], minlength=M_), 1); hang = np.zeros(M_); np.maximum.at(hang, io, outsl.astype(float))
for _ in range(7): hang = .35*hang+.65*np.bincount(e_[:, 0], weights=hang[e_[:, 1]], minlength=M_)/dg
hang = ss(.12, .72, hang)[io]; need = np.where((cover | (below > 0)) & (below <= .10), np.maximum(r-lim, 0), 0); dr = need*(1-hang); mxd = np.zeros(io.max()+1); np.maximum.at(mxd, io, dr); dr = mxd[io]; f_ = np.maximum(t, 0)/RR; dir_ = np.stack([np.sin(a)*np.cos(f_), -np.cos(a)*np.cos(f_), np.where(t < 0, 0, np.sin(f_))], 1); nv = tv-dir_*dr[:, None]
deep = cover & (hang < .02) & (z > HEM+.045) & (nh > .32) & ((ah > .42) | (yh > .9)) & (r-dr < Rm+.001); keep = [not all(deep[k] for k in q) for q in tu["f"]]; print("WOOL under the shirt: faces dropped %d of %d, pressed %d points, at most mm %.0f" % (len(keep)-sum(keep), len(keep), int((dr > .0005).sum()), dr.max()*1000))
tu["whole"] = whole; tu["v"] = nv; [tu.__setitem__(k, [x for x, y in zip(tu[k], keep) if y]) for k in ("f", "uv", "mat")]; put("tunic", **tu)
# ------------------------------------------------------------------ one shell of everything, for the cloak
ml = get("mail"); hq = get("harness"); km = len(ml["v"]); ml = dict(v=np.concatenate([ml["v"], hq["v"]]), f=[list(q) for q in ml["f"]]+[[x+km for x in q] for q in hq["f"]], W={k: np.r_[ml["W"].get(k, np.zeros(km)), hq["W"].get(k, np.zeros(len(hq["v"])))] for k in set(ml["W"]) | set(hq["W"])}); vt = nv[:nb]; k0 = len(vt); fs = [list(q) for q in tu["f"] if max(q) < nb]+[[x+k0 for x in q] for q in ml["f"]]; Ws = {k: np.r_[np.asarray(tu["W"].get(k, np.zeros(len(tv))))[:nb], ml["W"].get(k, np.zeros(len(ml["v"])))] for k in set(tu["W"]) | set(ml["W"])}; used = np.zeros(k0+len(ml["v"]), bool); used[np.unique(np.concatenate([np.array(q) for q in fs]))] = True; rm = -np.ones(len(used), int); rm[used] = np.arange(used.sum()); va = np.concatenate([vt, ml["v"]])[used]; put("shell", v=va, f=[[int(rm[x]) for x in q] for q in fs], uv=[[(0., 0.)]*len(q) for q in fs], mat=["mail"]*len(fs), n=np.full((len(va), 3), np.nan), c=np.ones((len(va), 4)), W={k: w[used] for k, w in Ws.items()}, morph={}, base=len(va), vs=tu["vs"], us=tu["us"])
"pictures" in sys.argv or json.dump(note, open(os.path.join(SRC, "mail.json"), "w"))
# ------------------------------------------------------------------ pictures: colour (oil, rust where sweat sits, polish on the high places), occlusion / roughness / metal. The rings themselves are a small repeating picture (rings.py)
N = 512; pic = lambda sg, sd: (lambda q: q/q.std())(gaussian_filter(np.random.default_rng(sd).standard_normal((N, N)), sg, mode="wrap")); yy, xx = np.mgrid[0:N, 0:N]; u, v = (xx+.5)/N, 1-(yy+.5)/N; n1_, n2_, n3_ = pic(22, 1+GB["seed"]), pic(7, 2+GB["seed"]), pic(2, 3+GB["seed"]); jv = np.interp((v-.006)*UVM, rowlen, np.arange(NT)); iv = ((u-.006)*UVM/CIRC*NA) % NA; left = u < .006+CIRC/UVM+.01; zt = np.interp(jv, np.arange(NT), np.where(TT < 0, ZP+TT, 1.3))
Rsm = gaussian_filter(R, (4, 4), mode=("nearest", "wrap")); hol = np.tanh((R-Rsm)/.011); cre = np.where(left, bil(hol)(jv, iv), 0.); edge = np.where(left, np.exp(-np.abs(bil(np.clip(yk, -4, 4))(jv, iv))/.55)*(bil(np.clip(yk, -4, 4))(jv, iv) < .3), 0.); beltd = np.where(left, np.exp(-((zt-ZB)/.036)**2), 0.); rust = np.clip(.45*n2_+.20*n1_+.35*n3_-1.0+.25*np.where(left, ss(ZB+.02, HEM, zt), 0), 0, 1)*GB.get("mail_rust", .32)
col = np.array(GB.get("mail_c", (.400, .385, .360)))*(1+.09*n1_+.07*n2_+.05*n3_)[..., None]; col = col*(1+.12*np.clip(cre, 0, 1)-.12*np.clip(-cre, 0, 1))[..., None]; col = col*(1-rust[..., None])+np.array([.155, .070, .032])*rust[..., None]; ao = gaussian_filter(np.clip(1-.16*np.clip(-cre, 0, 1)-.36*edge-.24*beltd, .6, 1), 1.5); rough = np.clip(.36+.04*n2_+.30*rust+.06*np.clip(-cre, 0, 1), .2, .9); srgb = lambda c: np.where(np.clip(c, 0, 1) <= .0031308, np.clip(c, 0, 1)*12.92, 1.055*np.clip(c, 0, 1)**(1/2.4)-.055); sv = lambda a, f: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(os.path.join(TEXD, f)); sv(srgb(col), "mail_color.png"); sv(np.dstack([ao, rough, 1-.6*rust]), "mail_orm.png"); print("MAIL round %.2f m, hem %.3f, belt %.3f" % (CIRC, HEM, ZB))
