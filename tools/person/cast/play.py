"""Shared by the two fitting checks: clip frames of a garment family, posing, and the ray test."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]; from common import argv
import numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from expo import *; from partlib import *; import cast, garb
who = os.environ["WHO"]; fam = cast.CAST[who]["family"]; J = Joints(fam); k = J.s; Z = np.load(os.path.join(FAMDIR, fam+"_bones.npz")); clips = [n for n in argv() if n+"_R" in Z.files] or [n[:-2] for n in Z.files if n.endswith("_R")]; ix = {n: i for i, n in enumerate(J.names)}; GAP = .003
def frames(n): R, P, loop, yaw = body_clip(k, n); R = np.concatenate([R, Z[n+"_R"]], 1); P = np.concatenate([P, np.einsum('fjab,jb->fja', Z[n+"_R"], Z["H"])+Z[n+"_T"]], 1); R, P = finish(k, n, R, P, yaw, J.names); st = max(1, len(R)//20); return R[::st], P[::st]
fr = [frames(n) for n in clips]; R = np.concatenate([a for a, _ in fr]); P = np.concatenate([b for _, b in fr]); T = P-np.einsum('fjab,jb->fja', R, J.H); lab = [n for n, (a, _) in zip(clips, fr) for _ in a]; NF = len(R)
def wm(d): W = np.zeros((len(d["v"]), J.n)); [W.__setitem__((slice(None), ix[b]), W[:, ix[b]]+w) for b, w in d["W"].items()]; return W/np.maximum(W.sum(1, keepdims=True), 1e-9)
def pose(v, W, f): u = W.any(0); return np.einsum('vb,bij,vj->vi', W[:, u], R[f][u], v)+W[:, u]@T[f][u]
def tri(d): return np.array([(q[0], q[i], q[i+1]) for q in d["f"] for i in range(1, len(q)-1)])
def same(v): _, i = np.unique(np.round(v, 5), axis=0, return_inverse=True); return i.reshape(-1)
def normals(v, t, inv): n = np.zeros_like(v); fn = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]); [np.add.at(n, t[:, j], fn) for j in range(3)]; a = np.zeros((inv.max()+1, 3)); np.add.at(a, inv, n); n = a[inv]; return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-12)
def spread(x, inv): m = np.zeros(inv.max()+1); np.maximum.at(m, inv, x); return m[inv]
def smoother(t, n):
    e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0); c = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
    def f(x): o = np.zeros_like(x); np.add.at(o, e[:, 0], x[e[:, 1]]); np.add.at(o, e[:, 1], x[e[:, 0]]); return o/c
    return f
def probe(tree, p, n, rin):
    """per point: metres to pull in, and the cloth triangle concerned"""
    need = np.zeros(len(p)); ti = -np.ones(len(p), int)
    for i in range(len(p)):
        a, m = Vector(p[i]), Vector(n[i]); h = tree.ray_cast(a-m*.0004, m, .16)
        if h[0] is not None:
            if h[3] < GAP: need[i] = GAP-h[3]; ti[i] = h[2]
            continue
        h = tree.ray_cast(a, -m, rin)
        if h[0] is not None and h[1].dot(m) > .25: need[i] = h[3]+GAP; ti[i] = h[2]      # cloth facing the same way: the skin has come through it
    return need, ti
