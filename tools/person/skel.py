"""Skeleton maths in numpy: rest matrices, FK from global rotations, linear and dual-quaternion skinning."""
import numpy as np
class Skel:
    def __init__(s, arm):
        s.names = [b.name for b in arm.data.bones]; s.ix = {n: i for i, n in enumerate(s.names)}
        s.par = [s.ix[b.parent.name] if b.parent else -1 for b in arm.data.bones]
        s.rest = np.array([np.array(b.matrix_local) for b in arm.data.bones])   # 4x4, armature space = world
        s.tail = np.array([np.array(b.tail_local) for b in arm.data.bones])
        s.inv = np.linalg.inv(s.rest)
        s.order = sorted(range(len(s.names)), key=lambda i: s.depth(i))
    def depth(s, i):
        d = 0
        while s.par[i] >= 0: i = s.par[i]; d += 1
        return d
    def head(s, n): return s.rest[s.ix[n], :3, 3]
    def fk(s, D, root_t=None):
        """D: dict name -> 3x3 global delta rotation (world space, relative to rest). Missing bones inherit the parent delta.
        Returns (B,4,4) skinning matrices (rest space -> posed)."""
        n = len(s.names); M = np.tile(np.eye(4), (n, 1, 1)); 
        for i in s.order:
            p = s.par[i]; h = s.rest[i, :3, 3]
            R = D.get(s.names[i]); 
            if R is None: R = M[p, :3, :3] if p >= 0 else np.eye(3)
            hp = (M[p, :3, :3] @ h + M[p, :3, 3]) if p >= 0 else h + (root_t if root_t is not None else 0)
            M[i, :3, :3] = R; M[i, :3, 3] = hp - R @ h
        return M
def lbs(M, W, v):
    A = np.tensordot(W, M[:, :3, :], axes=(1, 0))
    return np.einsum('nij,nj->ni', A[:, :, :3], v) + A[:, :, 3]
def m2q(R):
    from mathutils import Matrix
    return np.array([list(Matrix(r).to_quaternion()) for r in R])
def qmul(a, b):
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2], -1)
def dqs(M, W, v):
    q = m2q(M[:, :3, :3]); t = np.concatenate([np.zeros((len(M), 1)), M[:, :3, 3]], 1); d = .5*qmul(t, q)
    piv = np.argmax(W, 1); sg = np.sign(np.einsum('nk,bk->nb', q[piv], q)); sg[sg == 0] = 1
    Q = np.einsum('nb,nb,bk->nk', W, sg, q); D = np.einsum('nb,nb,bk->nk', W, sg, d)
    l = np.linalg.norm(Q, axis=1, keepdims=True); Q /= l; D /= l
    cj = Q*np.array([1, -1, -1, -1]); T = 2*qmul(D, cj)[:, 1:]
    p = np.concatenate([np.zeros((len(v), 1)), v], 1)
    return qmul(qmul(Q, p), cj)[:, 1:] + T
def axang(ax, deg):
    a = np.radians(deg); ax = np.asarray(ax, float); ax = ax/np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + np.sin(a)*K + (1-np.cos(a))*K@K
def align(a, b):
    a = a/np.linalg.norm(a); b = b/np.linalg.norm(b); c = np.cross(a, b); s = np.linalg.norm(c); d = a@b
    return np.eye(3) if s < 1e-9 else axang(c, np.degrees(np.arctan2(s, d)))
def weights(obj, sk):
    W = np.zeros((len(obj.data.vertices), len(sk.names))); m = {g.index: sk.ix.get(g.name) for g in obj.vertex_groups}
    for v in obj.data.vertices:
        for g in v.groups:
            b = m.get(g.group)
            if b is not None: W[v.index, b] = g.weight
    t = W.sum(1, keepdims=True); t[t == 0] = 1
    return W/t
