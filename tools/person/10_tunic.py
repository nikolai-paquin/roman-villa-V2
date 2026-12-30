"""Game tunic: rows and columns picked from the sewing pattern, 25 cloth bones and <=4 weights fitted to the simulation (SSDR). Plain python.
-> parts/tunic.pkl, clothbones.npz (rest positions, per-clip global rotations and translations)"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tunic; from anim import *; from partlib import *; from scipy.optimize import nnls; from scipy.spatial import cKDTree
s = S(); hf, t6, v6, _, _ = tunic.drape(raw=True); vM = tunic.drape()[2]; t12 = tunic.build(.012); KF = int(round(.012/hf)); US, VS = 1.76, 1.17
jb = int(round(tunic.BELT_S/.012)); NX, NZ = t12["nx"], t12["nz"]; k = float(os.environ.get("COARSE", 1))
rows = [0, 1, 4, 8, 12, 16, 20, 24, 28]+list(range(32, jb-12, 4))+[jb-12, jb-9, jb-7, jb-5, jb-4, jb-3, jb-2, jb-1, jb+1, jb+3, jb+6]+list(range(jb+11, NZ-3, 5))+[NZ-2, NZ]; rows = sorted(set(rows)); cols = np.arange(0, NX+1)
if k > 1: rows = [0, 6, 14, 24, 34, jb-6, jb-3, jb, jb+3]+[jb+13, jb+25, NZ-10, NZ]; cols = np.arange(0, NX+1, 4)
# ---- vertices (12 mm grid ids -> compact)
g = t12["grid"]; ids = {}; F = []; UV = []; pos = []
def vid(sd, i, j):
    q = g[sd, cols[i], rows[j]]
    if q not in ids: ids[q] = len(ids); pos.append((sd, cols[i], rows[j]))
    return ids[q]
uvp = lambda sd, i, j: ((cols[i]*.012+.010+(0 if sd == 0 else .874))/US, 1-(rows[j]*.012+.009)/VS)
for sd in (0, 1):
    for j in range(len(rows)-1):
        for i in range(len(cols)-1):
            q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; q = q[::-1] if sd else q; F.append([vid(sd, *a) for a in q]); UV.append([uvp(sd, *a) for a in q])
g12 = np.array(list(ids)); sub = np.array([t6["grid"][sd, i*KF, j*KF] for sd, i, j in pos]); rest = v6[sub]; NV = len(rest); print("game verts", NV, "quads", len(F), "rows", len(rows))
def vnormals(v, f): q = np.cross(v[f[:, 2]]-v[f[:, 0]], v[f[:, 3]]-v[f[:, 1]]); n = np.zeros_like(v); [np.add.at(n, f[:, a], q) for a in range(4)]; return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-12)
n6 = vnormals(v6, t6["F"]); nrm = n6[sub]
# ---- training poses
def clipd(n): c = np.load(os.path.join(SRC, "clips", n+".npz")); return c["R"], c["t"]
W1 = np.load(os.path.join(SRC, "sim_walk.npz")); S1 = np.load(os.path.join(SRC, "sim_stand.npz")); sp = lambda z, n: z["spans"][list(z["names"]).index(n)]
cl = {}; a, b = sp(W1, "walk"); L = b-a; w = smooth((np.arange(L)-(L-14))/14.)[:, None, None]; cl["walk"] = (W1["v"][a:b]*(1-w)+W1["v"][a-L:a]*w)[:, g12]
a, b = sp(S1, "idle"); ta, tb = sp(S1, "idle_tail"); y = S1["v"][a:b][:, g12].astype(float).copy(); w = smooth(np.arange(20)/20.)[:, None, None]; y[:20] = S1["v"][ta:tb][:, g12]*(1-w)+y[:20]*w; cl["idle"] = y
a, b = sp(S1, "turn_left"); cl["turn_left"] = S1["v"][a:b][:, g12].astype(float); a, b = sp(S1, "turn_right"); cl["turn_right"] = S1["v"][a:b][:, g12].astype(float)@axang((0, 0, 1), 90)       # undo the 90 degree start
from scipy.ndimage import gaussian_filter1d
for n in cl: cl[n] = gaussian_filter1d(cl[n], 1.0, axis=0, mode="wrap" if n in ("walk", "idle") else "nearest")
pick = dict(walk=np.arange(39), idle=np.arange(0, 360, 12), turn_left=np.arange(0, 54, 2), turn_right=np.arange(0, 54, 2)); NAMES = list(pick); X = [rest[None]]; SK = [(np.tile(np.eye(3), (1, len(s.names), 1, 1)), np.zeros((1, 3)))]
for n in NAMES: R_, t_ = clipd(n); X.append(cl[n][pick[n]]); SK.append((R_[pick[n]], t_[pick[n]]))
X = np.concatenate(X); SR = np.concatenate([q[0] for q in SK]); ST = np.concatenate([q[1] for q in SK]); FR = len(X); fw = np.ones(FR); fw[0] = 6
FIX = ["pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"]; _, TT = s.fk(SR, ST); RB = [SR[:, s.ix[n]] for n in FIX]; TB = [TT[:, s.ix[n]] for n in FIX]
# ---- initial clusters for the free bones
P2 = np.array([((cols_ if sd == 0 else 2*NX-cols_), r_) for sd, cols_, r_ in pos], float); seeds = []; xs = P2[:, 0]*.012; zs = P2[:, 1]*.012; per = 2*NX*.012
for r_, off in ((.80, .0), (1.08, .5)): seeds += [(per*(i+off)/8, r_) for i in range(8)]
seeds += [(.03, .09), (.06, .26), (.432*2-.03, .09), (.432*2-.06, .26)]; seeds += [(.22, .42), (.432, .40), (.644, .42), (.432*2+.25, .42), (.432*2+.614, .42)]; seeds = np.array(seeds)
d = np.stack([np.hypot(np.minimum(np.abs(xs-a), per-np.abs(xs-a)), zs-b) for a, b in seeds], 1); d[:, 16] = np.minimum(d[:, 16], np.hypot(xs+per-per, 9)); lab = d.argmin(1); K = len(seeds); cen = np.array([rest[lab == j].mean(0) for j in range(K)]); print("free bones", K, "cluster sizes", np.bincount(lab))
def procrustes(v, x, w):  # v (N,3) rest, x (F,N,3), w (N,)
    w = w/w.sum(); cv = w@v; cx = np.einsum('n,fnj->fj', w, x); H = np.einsum('n,ni,fnj->fij', w, v-cv, x-cx[:, None]); U, _, Vt = np.linalg.svd(H); D = np.sign(np.linalg.det(np.einsum('fji,fkj->fik', Vt, U))); M = np.tile(np.eye(3), (len(x), 1, 1)); M[:, 2, 2] = D; R = np.einsum('fji,fjk,flk->fil', Vt, M, U); return R, cx-np.einsum('fij,j->fi', R, cv)
for j in range(K): m = (lab == j).astype(float); r_, t_ = procrustes(rest, X, m+1e-9); RB.append(r_); TB.append(t_)
NB = len(FIX)+K; bc = np.concatenate([[s.h(n) for n in FIX], cen]); A6 = [set() for _ in range(NV)]
for q in F:
    for a, b in zip(q, q[1:]+q[:1]): A6[a].add(b); A6[b].add(a)
def pred(): return np.stack([np.einsum('fij,nj->fni', RB[j], rest)+TB[j][:, None] for j in range(NB)], 2)      # F,N,B,3
def solve_w(C, reg=None, prev=None):
    W = np.zeros((NV, NB)); err = np.zeros(NV); fwq = np.sqrt(fw)[:, None]
    for i in range(NV):
        A = (C[:, i]*fwq[:, :, None]).transpose(0, 2, 1).reshape(-1, NB); b = (X[:, i]*fwq).ravel(); e = np.linalg.norm(A-b[:, None], axis=0); cand = np.argsort(e)[:9]
        if prev is not None: cand = np.unique(np.r_[cand, np.where(prev[i] > 0)[0]])
        Aa = np.vstack([A[:, cand]-b[:, None], np.full((1, len(cand)), 30.)]); bb = np.zeros(len(Aa)); bb[-1] = 30.
        if prev is not None and reg: m = np.sqrt(reg); Aa = np.vstack([Aa, m*np.eye(len(cand))]); bb = np.r_[bb, m*prev[i][cand]]
        w, _ = nnls(Aa.T@Aa+1e-9*np.eye(len(cand)), Aa.T@bb) if False else nnls(Aa, bb)
        if (w > 0).sum() > 4: c2 = np.argsort(-w)[:4]; w2, _ = nnls(Aa[:, c2], bb); w = np.zeros(len(cand)); w[c2] = w2
        W[i, cand] = w/w.sum()
    return W
def nb_mean(W): return np.array([W[list(a)].mean(0) for a in A6])
def report(W, C, tag): e = np.linalg.norm(np.einsum('fnbj,nb->fnj', C, W, optimize=True)-X, axis=2)*1000; print(tag, "rms %.1f mean %.1f p95 %.1f max %.1f | rest %.2f walk %.1f idle %.1f" % (np.sqrt((e**2).mean()), e.mean(), np.percentile(e, 95), e.max(), e[0].mean(), e[1:40].mean(), e[40:70].mean()), flush=True); return e
t0 = time.time(); W = None; IT = 7
for it in range(IT):
    C = pred(); W = solve_w(C, reg=.02 if W is None else .05*FR*.01, prev=None if W is None else nb_mean(W)); e = report(W, C, "it %d %.0fs" % (it, time.time()-t0))
    if it == IT-1: break
    Y = np.einsum('fnbj,nb->fnj', C, W, optimize=True)
    for j in range(len(FIX), NB):
        w = W[:, j]; m = w > .02
        if m.sum() < 8: print("bone", j, "starved", m.sum()); continue
        r = X[:, m]-Y[:, m]+C[:, m, j]*w[m][None, :, None]; tgt = r/w[m][None, :, None]; R_, t_ = procrustes(rest[m], tgt, w[m]**2); R_[0] = np.eye(3); t_[0] = 0
        new = np.einsum('fij,nj->fni', R_, rest)+t_[:, None]; Y += (new-C[:, :, j])*w[None, :, None]; C[:, :, j] = new; RB[j], TB[j] = R_, t_
# ---- final transforms for every frame of every clip, weights fixed
W[W < .01] = 0; W /= W.sum(1, keepdims=True); out = {}
for n in NAMES:
    R_, t_ = clipd(n); _, Tq = s.fk(R_, t_); x = cl[n]; nf = len(x); pk = pick[n]; o0 = 1+sum(len(pick[m]) for m in NAMES[:NAMES.index(n)]); Rj = [R_[:, s.ix[q]] for q in FIX]; Tj = [Tq[:, s.ix[q]] for q in FIX]; near = np.clip(np.searchsorted(pk, np.arange(nf)), 0, len(pk)-1); 
    for j in range(len(FIX), NB): Rj.append(RB[j][o0+near].copy()); Tj.append(TB[j][o0+near].copy())
    Cj = np.stack([np.einsum('fij,nj->fni', Rj[j], rest)+Tj[j][:, None] for j in range(NB)], 2); Y = np.einsum('fnbj,nb->fnj', Cj, W, optimize=True)
    for rep in range(4):
        for j in range(len(FIX), NB):
            w = W[:, j]; m = w > .02
            if m.sum() < 8: continue
            r = x[:, m]-Y[:, m]+Cj[:, m, j]*w[m][None, :, None]; Rn, tn = procrustes(rest[m], r/w[m][None, :, None], w[m]**2); new = np.einsum('fij,nj->fni', Rn, rest)+tn[:, None]; Y += (new-Cj[:, :, j])*w[None, :, None]; Cj[:, :, j] = new; Rj[j], Tj[j] = Rn, tn
    e = np.linalg.norm(Y-x, axis=2)*1000; print("clip", n, "error mm mean %.1f p95 %.1f max %.1f" % (e.mean(), np.percentile(e, 95), e.max()), "frame step max mm %.0f" % (np.linalg.norm(np.diff(Y, axis=0), axis=2).max()*1000)); out[n+"_R"] = np.stack(Rj[len(FIX):], 1); out[n+"_T"] = np.stack(Tj[len(FIX):], 1); out[n+"_Y"] = Y.astype(np.float32)
CN = ["cloth_%02d" % (j+1) for j in range(K)]; hw = W[:, len(FIX):]; H = np.array([(hw[:, j]@rest)/max(hw[:, j].sum(), 1e-9) for j in range(K)]); np.savez(os.path.join(SRC, "clothbones%s.npz" % ("_far" if k > 1 else "")), names=CN, H=H, **out)
rest = vM[sub]; n6 = vnormals(vM, t6["F"]); w_, inv_ = np.unique(np.round(vM, 6), axis=0, return_inverse=True); q_ = np.zeros((len(w_), 3)); np.add.at(q_, inv_.reshape(-1), n6); n6 = q_[inv_.reshape(-1)]; n6 /= np.linalg.norm(n6, axis=1, keepdims=True)+1e-12; nrm = n6[sub]      # the mended shape is what gets skinned
# ---- the closed part of the neck slit becomes one seam: shared vertices, shared weights; weights eased where the cloth was moved
wat = {p: i for i, p in enumerate(pos)}; weld = {}
for (sd, i, j), a in wat.items():
    if sd == 1 and j == 0 and (0, i, 0) in wat and np.linalg.norm(rest[a]-rest[wat[(0, i, 0)]]) < 1e-3: weld[a] = wat[(0, i, 0)]
F = [[weld.get(a, a) for a in q] for q in F]; moved = np.linalg.norm(rest-v6[sub], axis=1); ease = np.clip(moved/.006, 0, 1); A7 = [set() for _ in range(NV)]
for q in F:
    for a, b in zip(q, q[1:]+q[:1]): A7[a].add(b); A7[b].add(a)
for a, b in weld.items(): W[b] = (W[a]+W[b])/2
for _ in range(12): Wm = np.array([W[list(a)].mean(0) if a else W[i] for i, a in enumerate(A7)]); W = W+(Wm-W)*(.6*ease)[:, None]
# cloth lying on the shoulders is carried by them: there it takes the skin's own weights
top = s.body[:, 2] > 1.25; TB_ = cKDTree(s.body[top]); dS, iS = TB_.query(rest, k=6); wS = 1/(dS+.004)**2; wS /= wS.sum(1, keepdims=True); full = s.W[top][:, :]; bw = np.einsum('nk,nkb->nb', wS, full[iS]); WB = np.zeros_like(W)
for i, b in enumerate(s.names):
    to = b if b in FIX else ("spine_03" if b in ("neck_01", "head") else "upperarm_l" if b.endswith("_l") and "arm" in b else "upperarm_r" if b.endswith("_r") and "arm" in b else None)
    if to: WB[:, FIX.index(to)] += bw[:, i]
sb = WB.sum(1, keepdims=True); WB = np.where(sb > .3, WB/np.maximum(sb, 1e-9), W); lie = smooth((.050-dS[:, 0])/.022)*smooth((rest[:, 2]-1.33)/.06)*smooth((.215-np.abs(rest[:, 0]))/.05); 
for _ in range(3): lie = np.array([(lie[i]+np.mean([lie[c_] for c_ in a]))/2 if a else lie[i] for i, a in enumerate(A7)])
W = W+(WB-W)*lie[:, None]; print("carried by the shoulders", int((lie > .5).sum()))
cut4 = np.sort(W, axis=1)[:, -4][:, None]; W = np.where(W >= cut4, W, 0); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
for a, b in weld.items(): W[a] = W[b]
print("welded", len(weld), "eased", int((ease > .5).sum()), "max influences", int((W > 0).sum(1).max()))
# ---- cloth thickness at hem, sleeves and neck: fold the edge back inside
cnt = {}
for fi, q in enumerate(F):
    for a in range(4): cnt.setdefault((min(q[a], q[(a+1) % 4]), max(q[a], q[(a+1) % 4])), []).append((fi, a))
V = [p for p in rest]; WN = [w for w in W]; NN = [n for n in nrm]; inner = {}; F2 = [list(q) for q in F]; UV2 = [list(q) for q in UV]; TH = .0022
def dup(i, off):
    if (i, off) not in inner: inner[(i, off)] = len(V); V.append(rest[i]-nrm[i]*off); WN.append(W[i]); NN.append(-nrm[i])
    return inner[(i, off)]
def edge_v(i):    # rounded edge vertex, normal pointing out of the cloth end
    if (i, "e") not in inner: inner[(i, "e")] = len(V); V.append(rest[i]-nrm[i]*TH*.5); WN.append(W[i]); NN.append(nrm[i]*0+np.nan)
    return inner[(i, "e")]
if k == 1:
    for (a, b), l in cnt.items():
        if len(l) != 1: continue
        fi, c = l[0]; q = F[fi]; uq = UV[fi]; i0, i1, i2, i3 = q[c], q[(c+1) % 4], q[(c+2) % 4], q[(c+3) % 4]; u0, u1, u2, u3 = uq[c], uq[(c+1) % 4], uq[(c+2) % 4], uq[(c+3) % 4]; d0, d1, d2, d3 = dup(i0, TH), dup(i1, TH), dup(i2, TH*.8), dup(i3, TH*.8); F2 += [[i1, i0, d0, d1], [d1, d0, d3, d2]]; UV2 += [[u1, u0, u0, u1], [u1, u0, u3, u2]]
NM = [n for n in FIX]+CN; WN = np.array(WN); put("tunic%s" % ("_far" if k > 1 else ""), v=np.array(V), f=F2, uv=UV2, mat=["cloth"]*len(F2), n=np.array(NN), c=np.ones((len(V), 4)), W={n: WN[:, i] for i, n in enumerate(NM) if WN[:, i].max() > 0}, morph={}, us=US, vs=VS, base=NV)
