"""lay.py: the cloth above the belt is laid down anew. The first drape left it standing off the shoulders like a cushion; here it settles on a 6 mm grid as soft wool: it lies on the shoulders, falls in folds and is drawn in by the belt.
Neckline and everything from the belt down stay where they are. clothM_12.npz (kept once as clothU_12.npz) -> clothM_12.npz (the game mesh takes its points from it) and clothF_6.npz (the fine folds, for the normal picture). About 10 s."""
import sys, os, time, ctypes, subprocess, hashlib; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, tunic, partlib; from anim import *; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates, gaussian_filter1d, gaussian_filter
GB = tunic.GB; L_ = dict(bend=.011, shear=.03, squeeze=.55, full=.18, cling=.04, hug=.85, wave=.006, folds=.0125, blouse=1.22, secs=2.0, gap=.0045, up=.86, side=.80, arm=.430); L_.update(GB.get("lay", {})); L_.update({k: float(os.environ[k.upper()]) for k in L_ if k.upper() in os.environ}); TRY = int(os.environ.get("LAY_TRY", 0)); L_["hug"] *= (1, .6, .35, .2, .1)[TRY]; L_["side"] += (0, .03, .06, .09, .12)[TRY]; L_["cling"] *= (1, 1, .5, .5, 0)[TRY]
D = os.environ["PERSON_SRC"]; M, U, FN = [os.path.join(D, n) for n in ("clothM_12.npz", "clothU_12.npz", "clothF_6.npz")]
z = dict(np.load(M)); 
if "laid" not in z: np.savez(U, **z)
z = dict(np.load(U)); v12 = z["v"]; H = .006; K = 2; t12, t = tunic.build(.012), tunic.build(H); g12, g = t12["grid"], t["grid"]; nx, nz = t["nx"], t["nz"]; NV = len(t["P"]); jb = int(round(tunic.BELT_S/H)); x = np.zeros((NV, 3))
a, b = np.meshgrid(np.arange(nx+1)/K, np.arange(nz+1)/K, indexing="ij")
for sd in (0, 1): x[g[sd].ravel()] = np.stack([map_coordinates(v12[g12[sd]][..., k], [a.ravel(), b.ravel()], order=3, mode="nearest") for k in range(3)], 1)
row, col, side = [np.zeros(NV, int) for _ in range(3)]
for sd in (0, 1):
    for j in range(nz+1): row[g[sd, :, j]] = j; col[g[sd, :, j]] = np.arange(nx+1); side[g[sd, :, j]] = sd
# ---- under the belt the gathers lie flat against the strap's inner side; LOW rows below it move too, so that they come out from under it as pleats
ring = np.load(os.path.join(D, "clothB_12.npz"))["belt"]; nb_ = len(ring)//4; mid_ = (ring[:nb_]+ring[3*nb_:])/2; BC = np.array([0, mid_[:, 1].mean()]); ang = lambda p: np.arctan2(p[:, 0], -(p[:, 1]-BC[1])); so_ = np.argsort(ang(mid_)); am, rm, zm = ang(mid_)[so_], np.hypot(mid_[:, 0], mid_[:, 1]-BC[1])[so_], mid_[so_, 2]
per = lambda a, y: gaussian_filter1d(np.interp(np.linspace(-np.pi, np.pi, 361)[:-1], a, y, period=2*np.pi), 6, mode="wrap"); rm, zm = per(am, rm), per(am, zm); am = np.linspace(-np.pi, np.pi, 361)[:-1]; at = lambda a, y: np.interp(a, am, y, period=2*np.pi)
RB_ = int(np.ceil(GB["belt_w"]/2/H)); LOW = int(round(.13/H)); JL = min(jb+RB_+LOW, nz-6); loop = np.r_[g[0, :, jb], g[1, 1:-1, jb][::-1]]; th = np.unwrap(ang(x[loop])); sg_ = np.sign(th[-1]-th[0]); lin_ = sg_*2*np.pi*np.arange(len(th))/len(th); dev_ = gaussian_filter1d(th-lin_, 14, mode="wrap"); st_ = np.diff(dev_, append=dev_[:1])*sg_*len(th)/(2*np.pi); th = lin_+dev_.mean()+(dev_-dev_.mean())*min(1, .7/max(-st_.min(), 1e-6))
rowids = lambda j: np.r_[g[0, :, j], g[1, 1:-1, j][::-1]]; FA = int(round(.07/H)); old_ = x.copy()
for m in range(-RB_, RB_+1): r_ = at(th, rm)-.0022; x[rowids(jb+m)] = np.stack([np.sin(th)*r_, BC[1]-np.cos(th)*r_, at(th, zm)-m*H], 1)
for sd_ in (-1, 1):      # the cloth next to it comes along
    e_ = rowids(jb+sd_*RB_); mv = x[e_]-old_[e_]
    for k in range(1, FA): x[rowids(jb+sd_*(RB_+k))] += mv*(1-smooth(np.array(k/FA)))
# the old drape is knotted at some belts: smoothed out, more the nearer to the belt, so that no knot is left in the start
from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import splu
G_ = np.concatenate([np.stack([g[sd][:-1, :JL+1].ravel(), g[sd][1:, :JL+1].ravel()], 1) for sd in (0, 1)]+[np.stack([g[sd][:, :JL].ravel(), g[sd][:, 1:JL+1].ravel()], 1) for sd in (0, 1)]); G_ = np.unique(np.sort(G_[G_[:, 0] != G_[:, 1]], 1), axis=0); NR = np.where(row <= JL)[0]; back_ = np.full(NV, -1); back_[NR] = np.arange(len(NR)); G_ = back_[G_]; m_ = len(NR)
A_ = coo_matrix((np.ones(len(G_)), (G_[:, 0], G_[:, 1])), (m_, m_)).tocsr(); A_ = A_+A_.T; body_ = 1-smooth((np.abs(col*H-tunic.HW)-.14)/.08)*(row*H < tunic.ARMO+.02); near_ = np.exp(-((np.abs(row[NR]-jb)*H)/.075)**2)*body_[NR]; len_ = (.010*smooth(row[NR]*H/.08)+.002+.060*near_)/H; a_ = 1/len_**2; a_[(np.abs(row[NR]-jb) <= RB_) | (row[NR] == JL)] = 1e4; a_[row[NR] == 0] = 1e3
solve_ = lambda w_: splu((diags(np.asarray(A_.sum(1)).ravel()+w_)-A_).tocsc()).solve(w_[:, None]*x[NR]); taut = x.copy(); taut[NR] = solve_(np.where(a_ >= 1e3, a_, (H/.16)**2)); x[NR] = solve_(a_)
drop = np.ones(NV); need_ = np.linalg.norm(x[rowids(JL)]-x[rowids(jb+RB_)], axis=1)/((JL-jb-RB_)*H); need_ = np.clip(gaussian_filter1d(need_, 4, mode="wrap")*1.01, .5, 1.15); [drop.__setitem__(rowids(j), need_) for j in range(jb+RB_, JL+1)]
# ---- distance to the skin, and to the belt, which the cloth hangs over
s = S(); bv, bf = s.body, np.asarray(s.faces); fn = np.cross(bv[bf[:, 2]]-bv[bf[:, 0]], bv[bf[:, 3]]-bv[bf[:, 1]]); bn = np.zeros_like(bv); [np.add.at(bn, bf[:, k], fn) for k in range(4)]; bn /= np.linalg.norm(bn, axis=1, keepdims=True)+1e-12
CELL = .005; top = x[g[:, :, :JL+1].ravel()]; lo, hi = top.min(0)-.06, top.max(0)+.06; n = np.ceil((hi-lo)/CELL).astype(int)+1; q = np.stack(np.meshgrid(*[lo[k]+np.arange(n[k])*CELL for k in range(3)], indexing="ij"), -1).reshape(-1, 3)
d, i = cKDTree(bv).query(q, k=6, workers=6); w_ = 1/(d+.003)**2; w_ /= w_.sum(1, keepdims=True); hh = np.einsum("nk,nkj,nkj->n", w_, q[:, None]-bv[i], bn[i]); SD = np.where(d[:, 0] > .03, np.sign(hh)*d[:, 0], hh)
aq = ang(q); rq = np.hypot(q[:, 0], q[:, 1]-BC[1]); SD = np.minimum(SD, np.hypot(np.maximum(np.abs(rq-at(aq, rm)-.0005)-.0015, 0), np.maximum(np.abs(q[:, 2]-at(aq, zm))-GB["belt_w"]/2+.002, 0))-.0010)
SD = gaussian_filter(SD.reshape(n), 1.0).astype(np.float32); n = n.astype(np.int32)
# ---- the arm has to run through its sleeve: the ring of cloth a little in from the sleeve's end, and how often the arm's middle line goes through it
JA = int(round(tunic.ARMO/H)); ARM = {k: np.array([s.h("upperarm_"+k), s.h("lowerarm_"+k), s.h("hand_"+k)]) for k in "lr"}
def through(p):
    out = []
    cs_ = [c for c in range(3, int(round((tunic.HW-.235)/H)), 4)]
    for c_ in cs_+[nx-c for c in cs_]:
        L = np.concatenate([p[g[0, c_, :JA+1]], p[g[1, c_, :JA+1]][::-1]]); m_ = L.mean(0); k = "l" if m_[0] > 0 else "r"; A = ARM[k]; A = np.vstack([A[:1]+(A[:1]-A[1:2])*.5, A[1:], A[2:]+(A[2:]-A[1:2])*.5]); n_ = 0
        for a_, b_ in zip(A[:-1], A[1:]):
            d_ = b_-a_; e1, e2 = L-m_, np.roll(L, -1, 0)-m_; h_ = np.cross(d_, e2); det = (e1*h_).sum(1); f_ = 1/np.where(np.abs(det) < 1e-14, 1e-14, det); s0 = a_-m_; u_ = f_*(h_@s0); q0 = np.cross(s0, e1); v_ = f_*(q0@d_); t_ = f_*(e2*q0).sum(1); n_ += int((np.sign(det)*((u_ >= 0) & (v_ >= 0) & (u_+v_ <= 1) & (t_ >= 0) & (t_ < 1))).sum())
        out.append(abs(n_))
    return out
# ---- how much cloth there is above the belt: where neck and belt are close together (a high girdle) it is taken in to a little more than the way it has to go, or it would lie in a heap on the belt
SDg = np.stack(np.gradient(SD, CELL), -1); far_ = lambda p: map_coordinates(SD, ((p-lo)/CELL).T, order=1, mode="nearest")
def outward(p, m, times=30):
    for _ in range(times): gi = np.clip(np.round((p-lo)/CELL).astype(int), 0, n-1); p = p+SDg[gi[:, 0], gi[:, 1], gi[:, 2]]*(np.maximum(L_["gap"]-far_(p), 0)*.7*m)[:, None]
    return p
taut = outward(taut, (row > 0) & (row <= JL)); need = np.ones(NV)
for sd in (0, 1): Q = taut[g[sd][:, :jb+1]]; way = np.linalg.norm(np.diff(Q, axis=1), axis=2).sum(1); r_ = gaussian_filter1d(np.minimum(way*(L_["blouse"] if tunic.BELT_S > .45 else 1.07)/(jb*H), 1), 3); need[g[sd].ravel()] = np.repeat(r_, nz+1)
need = 1-(1-need)*body_; k_ = (smooth((.92-need)/.15)*(row <= jb)*body_)[:, None]; x = x*(1-k_)+taut*k_
# ---- the neck edge stood up beside the neck: over the shoulders it is laid on the skin, in the middle it stays as high as it was
nk_ = (row == 0) & (np.abs(col*H-tunic.HW) <= tunic.NECK+1e-6); stood = far_(x[nk_]); nz0 = x[nk_, 2].copy(); q_ = x[nk_]
for _ in range(60): gi = np.clip(np.round((q_-lo)/CELL).astype(int), 0, n-1); G3 = SDg[gi[:, 0], gi[:, 1], gi[:, 2]]; q_ = q_-G3/(np.linalg.norm(G3, axis=1, keepdims=True)+1e-9)*((far_(q_)-.0060)*.4)[:, None]
kn = smooth((np.abs(col[nk_]*H-tunic.HW)/tunic.NECK-.25)/.55); mv = (q_-x[nk_])*kn[:, None]; mv *= np.minimum(1, .035/(np.linalg.norm(mv, axis=1)+1e-9))[:, None]; mid0 = nz0[side[nk_] == 0].min(); q_ = x[nk_]+mv
for sd in (0, 1): m_ = side[nk_] == sd; o_ = np.argsort(col[nk_][m_]); i_ = np.where(m_)[0][o_]; q_[i_] = gaussian_filter1d(q_[i_], 1.5, axis=0, mode="nearest"); a_X = np.abs(col[nk_][i_]*H-tunic.HW)/tunic.NECK; k_ = (smooth((a_X-.25)/.2)*smooth((1.02-a_X)/.12))[:, None]; q_[i_] = q_[i_]*(1-k_)+gaussian_filter1d(q_[i_], 4.5, axis=0, mode="nearest")*k_      # no corner where the edge turns down from the shoulder
for c_ in np.unique(col[nk_]):      # where front and back were sewn together they stay so
    a_, b_ = g[0, c_, 0], g[1, c_, 0]
    if a_ != b_ and np.linalg.norm(x[a_]-x[b_]) < 1e-3: i_ = [np.where(np.where(nk_)[0] == e)[0][0] for e in (a_, b_)]; q_[i_] = q_[i_].mean(0)
x[nk_] = q_; print("neck edge stood off mm", (np.percentile(stood, [10, 50, 90])*1000).round(), "now", (np.percentile(far_(x[nk_]), [10, 50, 90])*1000).round(), "| lowest point front %.3f -> %.3f" % (mid0, x[nk_ & (side == 0), 2].min()))
# ---- what holds and what gives
x0 = x.copy(); w = np.zeros(NV); w[(row < jb-RB_) | ((row > jb+RB_) & (row < JL))] = 1; X = col*H-tunic.HW; w[(row == 0) & (np.abs(X) <= tunic.NECK+1e-6)] = 0
P2 = {}; F = t["F"][(row[t["F"]] <= JL).all(1)]; mid = np.interp(0, x0[g[0, :, 0], 0], X[g[0, :, 0]]); HW = tunic.HW      # mid: the column that lies on the middle of the body; the cloth had slid to one side
wide = lambda c: min(1, L_["arm"]/HW)*np.where(c > mid, HW/(HW-mid), HW/(HW+mid)); out = smooth((np.abs(X-mid)-.10)/.08); above = row < jb; width = 1+(wide(X)-1)*out*smooth((jb-row)*H/.10); down = smooth((row*H-.01)/.10)*smooth((jb*H-.02-row*H)/.05); width = width*(1+L_["full"]*down*smooth((.36-np.abs(X-mid)*width)/.10))      # both sleeves come out equally long; a little more width than the shoulders need makes the folds
E1 = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0); E2 = np.unique(np.sort(np.concatenate([F[:, [0, 2]], F[:, [1, 3]]]), 1), axis=0); E = np.concatenate([E1, E2]); wm = width[E].mean(1); du = np.abs(col[E[:, 0]]-col[E[:, 1]])*H*wm; dv = np.abs(row[E[:, 0]]-row[E[:, 1]])*H*(1+(L_["up"]+(L_["side"]-L_["up"])*smooth((np.abs(X-mid)[E].mean(1)-.14)/.14)-1)*smooth((row[E].min(1)*H-.06)/.08)*(row[E].max(1) <= jb))*np.where(row[E].max(1) <= jb, np.minimum(1, need[E].mean(1)/L_["up"]), 1)*np.where(row[E].min(1) >= jb+RB_, drop[E].mean(1), 1); Ln = np.hypot(du, dv)
ke = np.r_[np.full(len(E1), .9), np.full(len(E2), L_["shear"])]; soft = np.r_[np.full(len(E1), L_["squeeze"]), np.ones(len(E2))]; rg = np.random.default_rng(GB["seed"]); o = rg.permutation(len(E)); E, Ln, ke, soft = np.ascontiguousarray(E[o].astype(np.int32)), Ln[o], ke[o], soft[o]
B = []
for sd in (0, 1): G = g[sd]; B += [np.stack([G[:-2, :JL+1], G[1:-1, :JL+1], G[2:, :JL+1]], -1).reshape(-1, 3), np.stack([G[:, :JL-1], G[:, 1:JL], G[:, 2:JL+1]], -1).reshape(-1, 3)]
c = np.where(t["seam"][g[0, :, 0]])[0]; r = np.arange(int(round(tunic.ARMO/H)), JL+1); B += [np.stack([g[0, c, 1], g[0, c, 0], g[1, c, 1]], -1)]+[np.stack([g[0, b_, r], g[0, a_, r], g[1, b_, r]], -1) for a_, b_ in ((0, 1), (nx, nx-1))]
B = np.concatenate(B); B = np.ascontiguousarray(B[rg.permutation(len(B))].astype(np.int32)); dt = 1/1200.; kb = np.full(len(B), min(.10, dt*dt*9.81*L_["bend"]**3/H**4))
grp = np.ascontiguousarray(np.stack([side, col, row, t["seam"].astype(int)], 1).astype(np.int32)); cling = np.ascontiguousarray(smooth((jb*H-.05-row*H)/.10)*(L_["cling"]+(L_["hug"]-L_["cling"])*smooth((np.abs(X-mid)*width-.22)/.10)))
# ---- the solver, compiled once
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cloth.c"); so = os.path.join(BASE, "build", "cloth_%s.dylib" % hashlib.md5(open(src, "rb").read()).hexdigest()[:8])
if not os.path.exists(so): os.makedirs(os.path.dirname(so), exist_ok=True); subprocess.check_call(["clang", "-O3", "-ffast-math", "-shared", "-fPIC", "-o", so, src])
C = ctypes.CDLL(so); dp = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double)); ip = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_int)); d_ = ctypes.c_double; lo = np.ascontiguousarray(lo); vel = np.zeros_like(x)
# the first folds: a slight unevenness across the cloth, so that it does not matter how the first drape lay
u = X-mid; ph = rg.uniform(0, 6.28, 6); wave = sum(np.sin(2*np.pi*u/l+p+1.2*np.sin(row*H*3+p)) for l, p in zip((.083, .061, .104), ph))/3; g3 = np.zeros((NV, 3))
gr = SDg; x = outward(x, (w > 0)*(row <= JL))
gi = np.clip(np.round((x-lo)/CELL).astype(int), 0, n-1); g3 = gr[gi[:, 0], gi[:, 1], gi[:, 2]]; x += g3*(wave*L_["wave"]*down*(w > 0))[:, None]; x = np.ascontiguousarray(x)
def run(sec, damp, selfd): C.sim(NV, dp(x), dp(vel), dp(w), len(E), ip(E), dp(Ln), dp(ke), len(B), ip(B), dp(kb), SD.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), ip(n), dp(lo), d_(CELL), d_(L_["gap"]), d_(.45), d_(selfd), ip(grp), dp(soft), dp(cling), int(sec/dt), d_(dt), d_(9.81), d_(damp), 12)
t0 = time.time(); run(L_["secs"], .9985, H*.85); run(.25, .97, H*.85); run(.1, .80, H*.85)
if not np.isfinite(x).all(): sys.exit("the cloth flew apart")
# ---- the folds that fall from the shoulders: they run down the cloth, wander a little, begin and end at different heights and run into the gathers over the belt
def noise(lx, ls, sd_): r_ = np.random.default_rng(GB["seed"]*7+sd_); n_ = gaussian_filter(r_.normal(size=(nx+1, nz+1)), (lx/H, ls/H), mode="nearest"); return n_/n_.std()
fn_ = np.zeros_like(x); f3 = np.concatenate([t["F"][:, [0, 1, 2]], t["F"][:, [0, 2, 3]]]); c3 = np.cross(x[f3[:, 1]]-x[f3[:, 0]], x[f3[:, 2]]-x[f3[:, 0]]); [np.add.at(fn_, f3[:, k], c3) for k in range(3)]
for _ in range(4): f_ = fn_.copy(); [np.add.at(f_, E1[:, a_], fn_[E1[:, 1-a_]]) for a_ in (0, 1)]; fn_ = f_/(np.linalg.norm(f_, axis=1, keepdims=True)+1e-15)
gi = np.clip(np.round((x-lo)/CELL).astype(int), 0, n-1); fn_ *= np.where(np.einsum("ij,ij->i", fn_, gr[gi[:, 0], gi[:, 1], gi[:, 2]]) < 0, -1, 1)[:, None]; rel = np.zeros(NV); j_ = np.arange(nz+1)*H; X_ = (np.arange(nx+1)*H-HW-mid)[:, None]
for sd in (0, 1):
    u_ = X_+.012*noise(.09, .10, 3+sd)+.10*X_*smooth((j_[None]-.05)/.4); ph_ = 2*np.pi*u_/.068+1.1*noise(.05, .30, 5+sd); p_ = (.5+.5*np.sin(ph_))**1.5; big = np.clip(.62+.42*noise(.045, .11, 9+sd), .12, 1.25); env = smooth((j_[None]-.012)/.10)*smooth((jb*H-.018-j_[None])/.06)*(1-.75*smooth((np.abs(X_)-.17)/.09)); rel[g[sd].ravel()] = (p_*big*env).ravel()
flat = x.copy()      # where the cloth already lies in folds of its own none are drawn into it
for _ in range(25): f_ = flat.copy(); c_ = np.ones(NV); [(np.add.at(f_, E1[:, a_], flat[E1[:, 1-a_]]), np.add.at(c_, E1[:, a_], 1)) for a_ in (0, 1)]; flat = f_/c_[:, None]
own = np.linalg.norm(x-flat, axis=1); own = np.maximum(own, np.zeros(NV)); own2 = own.copy()
for _ in range(6): m2 = own2.copy(); [np.maximum.at(m2, E1[:, a_], own2[E1[:, 1-a_]]) for a_ in (0, 1)]; own2 = m2
free_ = 1-smooth((own2-.0035)/.004)
for _ in range(12): f_ = free_.copy(); c_ = np.ones(NV); [(np.add.at(f_, E1[:, a_], free_[E1[:, 1-a_]]), np.add.at(c_, E1[:, a_], 1)) for a_ in (0, 1)]; free_ = f_/c_
rel = np.where(t["seam"], 0, rel*free_); x += fn_*(L_["folds"]*rel)[:, None]
k_ = smooth((row-(JL-int(.07/H)))/(.07/H)); bl_ = (row > jb+RB_) & (row <= JL); x[bl_] += (old_-x)[bl_]*k_[bl_, None]      # runs over into the skirt as it was
act = w > 0; hgt = lambda p: map_coordinates(SD, ((p-lo)/CELL).T, order=1, mode="nearest")
if min(through(x)) == 0:      # a sleeve that slipped through its arm: once more, more gently
    print("sleeve lost", through(old_), through(x0), through(x), "try", TRY, flush=True)
    if TRY == 4: sys.exit("no way found to keep the arm in its sleeve")
    os.environ["LAY_TRY"] = str(TRY+1); os.execv(sys.executable, [sys.executable]+sys.argv)
v = np.zeros((len(t12["P"]), 3)); 
for sd in (0, 1): v[g12[sd].ravel()] = x[g[sd][::K, ::K].ravel()]
z["v"] = v; z["laid"] = 1; np.savez(M, **z); np.savez(FN, v=x.astype(np.float32)); l = np.linalg.norm(x[E[:, 1]]-x[E[:, 0]], axis=1)/Ln
print("arm through sleeve: old", min(through(old_)), "start", min(through(x0)), "laid", min(through(x))); print("LAID %s %.0fs | stood off the skin mm: before %s after %s | edges %s | sleeve ends %s %s" % (os.environ.get("WHO"), time.time()-t0, (np.percentile(hgt(x0)[act], [25, 50, 90])*1000).round().astype(int).tolist(), (np.percentile(hgt(x)[act], [25, 50, 90])*1000).round().astype(int).tolist(), np.percentile(l, [1, 50, 99]).round(2).tolist(), x[g[0, 0, 0]].round(3).tolist(), x[g[0, nx, 0]].round(3).tolist()))
