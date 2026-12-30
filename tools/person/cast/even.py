"""even.py: evens out the garment's bone weights above the belt where neighbouring points would be torn apart in some clip (under the arms, where a fold of the sleeve lies against a fold of the body): no spikes, no single long triangles. The garment at rest does not move. parts/tunic.pkl; run after belt.py, may be repeated (the first weights are kept in "W0")."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, tunic, cast; from partlib import *; from expo import *
GB = tunic.GB; who = os.environ["WHO"]
if not GB.get("even", True): t = get("tunic"); put("tunic", **dict({a: b for a, b in t.items() if a != "W0"}, W=t.get("W0", t["W"]))); print("even=False: first weights kept"); sys.exit()
fam = cast.CAST[who]["family"]; J = Joints(fam); k = J.s; Z = np.load(os.path.join(FAMDIR, fam+"_bones.npz")); ix = {n: i for i, n in enumerate(J.names)}; names = {n[:-2] for n in Z.files if n.endswith("_R")}
CL = [(c, s) for c, s in (("walk", 1.), ("sit", 1.), ("sit_talk", 1.), ("idle", 1.), ("carry", .8), ("knead", .7), ("winch", .6), ("lift", .6), ("amphora", .6), ("pick", .5)) if c in names]
def frames(n): R, P, loop, yaw = body_clip(k, n); R = np.concatenate([R, Z[n+"_R"]], 1); P = np.concatenate([P, np.einsum('fjab,jb->fja', Z[n+"_R"], Z["H"])+Z[n+"_T"]], 1); R, P = finish(k, n, R, P, yaw, J.names); st = max(1, len(R)//6); R, P = R[::st], P[::st]; return R, P-np.einsum('fjab,jb->fja', R, J.H)
fr = [(s, *frames(c)) for c, s in CL]; t = get("tunic"); base = t["base"]; v = np.asarray(t["v"], float); W0 = t.get("W0", t["W"]); W = np.zeros((len(v), J.n)); [W.__setitem__((slice(None), ix[b]), W[:, ix[b]]+np.asarray(w)) for b, w in W0.items()]; W /= np.maximum(W.sum(1, keepdims=True), 1e-9); arc = np.full(base, 9.)
for fq, uq in zip(t["f"], t["uv"]):
    for i, x_ in zip(fq, uq):
        if i < base: arc[i] = min(arc[i], (1-x_[1])*t["vs"])
_, io = np.unique(np.round(v[:base], 4), axis=0, return_inverse=True); io = io.reshape(-1); n = io.max()+1; cn = np.bincount(io); g = np.stack([np.bincount(io, v[:base, j]) for j in range(3)], 1)/cn[:, None]; G0 = np.zeros((n, J.n)); np.add.at(G0, io, W[:base]); G0 /= cn[:, None]; free = np.full(n, 9.); np.minimum.at(free, io, arc); free = np.clip((GB["BELT_S"]-.012-free)/.03, 0, 1)
e = np.array([(io[a], io[b]) for f in t["f"] if max(f) < base for a, b in zip(f, list(f[1:])+[f[0]])]); e = np.unique(np.sort(e, 1), axis=0); e = e[e[:, 0] != e[:, 1]]; l0 = np.linalg.norm(g[e[:, 0]]-g[e[:, 1]], axis=1); deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
def mean(x): o = np.zeros_like(x); np.add.at(o, e[:, 0], x[e[:, 1]]); np.add.at(o, e[:, 1], x[e[:, 0]]); return o/(deg if x.ndim == 1 else deg[:, None])
def torn(G):      # for every edge the most it is pulled out in any clip, less what cloth bears (m)
    u = G.any(0); x = np.zeros(len(e)); raw = np.zeros(len(e))
    for s, R, T in fr:
        for f in range(len(R)): p = np.einsum('vb,bij,vj->vi', G[:, u], R[f][u], g)+G[:, u]@T[f][u]; d = np.linalg.norm(p[e[:, 0]]-p[e[:, 1]], axis=1)-l0; raw = np.maximum(raw, d) if s == 1. else raw; x = np.maximum(x, s*(d-np.maximum(.010, .6*l0)))
    return x, raw
G = G0.copy(); ed = free[e].min(1) > 0
for rep in range(9):
    x, raw = torn(G); x = x*ed; print("round", rep, "edges pulled over 3 cm in quiet clips", int((raw*ed > .03).sum()), "most mm %.0f" % ((raw*ed).max()*1000), "| in work, less allowance, most mm %.0f" % (x.max()*1000)) if rep in (0, 8) else None
    if rep == 8: break
    a = np.zeros(n); y = np.clip(x/.035, 0, 1); np.maximum.at(a, e[:, 0], y); np.maximum.at(a, e[:, 1], y)
    for _ in range(3): b = np.zeros(n); np.maximum.at(b, e[:, 0], a[e[:, 1]]); np.maximum.at(b, e[:, 1], a[e[:, 0]]); a = np.maximum(a, b*.8)
    a = mean(a)*free
    for _ in range(4): G = G+.6*a[:, None]*(mean(G)-G)
W1 = W.copy(); W1[:base] = G[io]
if len(v) > base: from scipy.spatial import cKDTree; W1[base:] = W1[:base][cKDTree(v[:base]).query(v[base:])[1]]
W1 /= W1.sum(1, keepdims=True); put("tunic", **dict(t, W0=W0, W={b: W1[:, i].astype(np.float32) for b, i in ix.items() if W1[:, i].max() > 1e-4}))
