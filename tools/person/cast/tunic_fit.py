"""tunic_fit.py: this person's draped garment as game mesh; cloth weights come from the family's table by pattern position. -> parts/tunic.pkl"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, tunic; from waist import GB; from anim import *; from partlib import *; from bank import rows_of, order; from scipy.interpolate import RegularGridInterpolator; import cast
fam = cast.CAST[os.environ["WHO"]]["family"]; h, t, v, _, _ = tunic.drape(); jb = int(round(tunic.BELT_S/h)); rows = rows_of(jb, t["nz"]); cols = np.arange(t["nx"]+1); g = t["grid"]; ids, pos, F = order(g, cols, rows); US, VS = 4*tunic.HW+.032, tunic.LEN+.018; OFF = 2*tunic.HW+.010; NV = len(pos)
uvp = lambda sd, i, j: ((cols[i]*h+.010+(0 if sd == 0 else OFF))/US, 1-(rows[j]*h+.009)/VS); UV = []
for sd in (0, 1):
    for j in range(len(rows)-1):
        for i in range(len(cols)-1): q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; q = q[::-1] if sd else q; UV.append([uvp(sd, *a) for a in q])
sub = np.array([g[sd, cols[i], rows[j]] for sd, i, j in pos]); rest = v[sub]
f = t["F"]; q = np.cross(v[f[:, 2]]-v[f[:, 0]], v[f[:, 3]]-v[f[:, 1]]); n = np.zeros_like(v); [np.add.at(n, f[:, a], q) for a in range(4)]; w_, inv = np.unique(np.round(v, 6), axis=0, return_inverse=True); a_ = np.zeros((len(w_), 3)); np.add.at(a_, inv.reshape(-1), n); n = a_[inv.reshape(-1)]; n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12; nrm = n[sub]
b = np.load(os.path.join(BASE, "family", fam+"_weights.npz")); NM = [str(x) for x in b["names"]]; zs = np.array([rows[j]*h for _, _, j in pos]); xs = np.array([cols[i]*h/(2*tunic.HW) for _, i, _ in pos]); zb = float(b["belt"]); zl = float(b["length"]); zq = np.where(zs <= tunic.BELT_S, zs/tunic.BELT_S*zb, zb+(zs-tunic.BELT_S)/(tunic.LEN-tunic.BELT_S)*(zl-zb)); W = np.zeros((NV, len(NM)))
if GB.get("by_height"):      # belted under the bust: what counts is how high a point hangs, not where the belt sits
    mid = np.array([.25 < x < .75 for x in xs]); down = lambda q: np.minimum.accumulate(q); mine = down(np.array([rest[mid & (np.array([p[2] for p in pos]) == j)][:, 2].mean() for j in range(len(rows))])); hers = down(b["rowz"]); zq = np.interp(-mine[[p[2] for p in pos]], -hers, b["z"]); up = zs < tunic.ARMO; zq = np.where(up, zs, zq); k = np.clip((zs-tunic.ARMO)/.08, 0, 1); zq = zs*(1-k)+zq*k
for sd in (0, 1): m = np.array([p[0] == sd for p in pos]); W[m] = RegularGridInterpolator((b["x"], b["z"]), b["W"][sd], bounds_error=False, fill_value=None)(np.stack([xs[m], np.clip(zq[m], 0, zl)], 1))
# side seams and shoulder seams belong to both panels: take the mean of both tables there
seam = np.array([t["seam"][k] for k in sub]); o = np.where(seam)[0]; W[o] = (W[o]+RegularGridInterpolator((b["x"], b["z"]), b["W"][1], bounds_error=False, fill_value=None)(np.stack([xs[o], np.clip(zq[o], 0, zl)], 1)))/2
MF = os.path.join(os.environ.get("PERSON_SRC") or BASE, "clothM_12.npz"); tk = np.load(MF) if os.path.exists(MF) else {}
if "laid" in tk:      # laid down anew (lay.py): above the belt the cloth goes with the skin nearest to it, softly shared between arm and body, so it stays as close as it was laid
    from scipy.spatial import cKDTree; s_ = S(); up_ = np.array([n.split("_")[0] in ("pelvis", "spine", "clavicle", "neck", "upperarm", "lowerarm") for n in s_.names]); near = np.where((s_.W[:, up_].sum(1) > .8) & (s_.body[:, 2] > .90) & (s_.body[:, 2] < 1.475))[0]; d, i = cKDTree(s_.body[near]).query(rest, k=32); w = 1/(d+float(os.environ.get("SOFT", .025)))**2; w /= w.sum(1, keepdims=True); A = np.einsum("nk,nkb->nb", w, s_.W[near][i]); A[:, ~up_] = 0; A /= A.sum(1, keepdims=True); k = smooth((tunic.BELT_S-.010-zs)/.060); W *= (1-k)[:, None]
    for b_, n_ in enumerate(map(str, s_.names)):
        if (A[:, b_]*k).max() < .02: continue
        if n_ not in NM: NM.append(n_); W = np.c_[W, np.zeros(len(W))]
        W[:, NM.index(n_)] += A[:, b_]*k
    if not GB.get("calm_belt"):      # what the strap holds moves as the strap does
        kb_ = smooth((GB["belt_w"]/2+.030-np.abs(zs-tunic.BELT_S))/.024); W *= (1-kb_)[:, None]; W[:, NM.index("pelvis")] += .5*kb_; W[:, NM.index("spine_01")] += .5*kb_
    W /= W.sum(1, keepdims=True)
elif "took" in tk:      # the sleeve that was hung anew (unfold.py) goes half with the arm in it, so that the elbow stays inside
    from scipy.spatial import cKDTree; k = np.minimum(tk["took"][sub]/.8, 1)*float(os.environ.get("WITHARM", .97)); s_ = S(); arm = np.array([n.split("_")[0] in ("upperarm", "lowerarm", "clavicle", "spine") for n in s_.names]); near = np.where((s_.body[:, 0]*np.sign(np.median(rest[k > .3][:, 0])) > .10) & (s_.W[:, arm].sum(1) > .9))[0]; d, i = cKDTree(s_.body[near]).query(rest, k=24); w = 1/(d+.03)**2; w /= w.sum(1, keepdims=True); A = np.einsum("nk,nkb->nb", w, s_.W[near][i]); W *= (1-k)[:, None]
    for b_, n_ in enumerate(map(str, s_.names)):
        if (A[:, b_]*k).max() < .02: continue
        if n_ not in NM: NM.append(n_); W = np.c_[W, np.zeros(len(W))]
        W[:, NM.index(n_)] += A[:, b_]*k
    W /= W.sum(1, keepdims=True)
wat = {p: i for i, p in enumerate(pos)}; weld = {}
for (sd, i, j), a in wat.items():
    if sd == 1 and j == 0 and (0, i, 0) in wat and np.linalg.norm(rest[a]-rest[wat[(0, i, 0)]]) < 1e-3: weld[a] = wat[(0, i, 0)]
F = [[weld.get(a, a) for a in q] for q in F]
for a, c in weld.items(): W[c] = (W[a]+W[c])/2
W = np.clip(W, 0, None); c4 = np.sort(W, axis=1)[:, -4][:, None]; W = np.where(W >= c4, W, 0); W[W < .01] = 0; W /= W.sum(1, keepdims=True)
for a, c in weld.items(): W[a] = W[c]
if GB.get("calm_belt") and "laid" not in tk:      # a high girdle over fine wool: the little overhang lies in soft folds, not in crumples
    ed = np.unique(np.sort(np.array([(q[a], q[(a+1) % 4]) for q in F for a in range(4)]), 1), axis=0); dg = np.maximum(np.bincount(ed.ravel(), minlength=NV), 1); zb_ = GB["Z_BELT"]; kz = smooth((rest[:, 2]-zb_+.050)/.03)*smooth((zb_+.095-rest[:, 2])/.05)*smooth((.215-np.abs(rest[:, 0]))/.05)
    def nb(x): o = np.zeros_like(x); np.add.at(o, ed[:, 0], x[ed[:, 1]]); np.add.at(o, ed[:, 1], x[ed[:, 0]]); return o/dg[:, None]
    for _ in range(int(GB["calm_belt"])): rest = rest+(nb(rest)-rest)*(.6*kz)[:, None]; W = W+(nb(W)-W)*(.5*kz)[:, None]
    for a, c in weld.items(): rest[a] = rest[c]; W[a] = W[c]
    c4 = np.sort(W, axis=1)[:, -4][:, None]; W = np.where(W >= c4, W, 0); W /= W.sum(1, keepdims=True); fn = np.cross(rest[[q[2] for q in F]]-rest[[q[0] for q in F]], rest[[q[3] for q in F]]-rest[[q[1] for q in F]]); n2 = np.zeros((NV, 3)); [np.add.at(n2, [q[a] for q in F], fn) for a in range(4)]; n2 /= np.linalg.norm(n2, axis=1, keepdims=True)+1e-12; m = kz > .01; nrm = nrm.copy(); nrm[m] = n2[m]
    for a, c in weld.items(): nrm[a] = nrm[c]
cnt = {}
for fi, q in enumerate(F):
    for a in range(4): cnt.setdefault((min(q[a], q[(a+1) % 4]), max(q[a], q[(a+1) % 4])), []).append((fi, a))
V = [p for p in rest]; WN = [w for w in W]; NN = [x for x in nrm]; inner = {}; F2 = [list(q) for q in F]; UV2 = [list(q) for q in UV]; TH = .0022
def dup(i, off):
    if (i, off) not in inner: inner[(i, off)] = len(V); V.append(rest[i]-nrm[i]*off); WN.append(W[i]); NN.append(-nrm[i])
    return inner[(i, off)]
for (a, c), l in cnt.items():
    if len(l) != 1: continue
    fi, k = l[0]; q = F[fi]; uq = UV[fi]; i0, i1, i2, i3 = [q[(k+m) % 4] for m in range(4)]; u0, u1, u2, u3 = [uq[(k+m) % 4] for m in range(4)]; d0, d1, d2, d3 = dup(i0, TH), dup(i1, TH), dup(i2, TH*.8), dup(i3, TH*.8); F2 += [[i1, i0, d0, d1], [d1, d0, d3, d2]]; UV2 += [[u1, u0, u0, u1], [u1, u0, u3, u2]]
WN = np.array(WN); put("tunic", v=np.array(V), f=F2, uv=UV2, mat=["cloth"]*len(F2), n=np.array(NN), c=np.ones((len(V), 4)), W={n_: WN[:, i] for i, n_ in enumerate(NM) if WN[:, i].max() > 0}, morph={}, us=US, vs=VS, base=NV); print("welded", len(weld), "hem z %.3f..%.3f" % (rest[zs > tunic.LEN-.001][:, 2].min(), rest[zs > tunic.LEN-.001][:, 2].max()))
