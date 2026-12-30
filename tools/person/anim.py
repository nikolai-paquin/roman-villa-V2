"""Shared animation maths (no bpy). Clips are stored as global delta rotations per bone + root translation, Blender axes (faces -Y, Z up)."""
import numpy as np, os
from skel import axang, align
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "sources", "person"); SRC = os.environ.get("PERSON_SRC") or BASE
class S:
    def __init__(s, f="skel.npz"):
        z = np.load(os.path.join(BASE if os.environ.get("CANON") else SRC, f)); s.names = list(z["names"]); s.ix = {n: i for i, n in enumerate(s.names)}; s.par = z["par"]; s.rest = z["rest"]; s.tail = z["tail"]
        s.W = z["W"]; s.body = z["body"]; s.faces = z["faces"]
        def dep(i):
            d = 0
            while s.par[i] >= 0: i = s.par[i]; d += 1
            return d
        s.order = sorted(range(len(s.names)), key=dep); s.H = s.rest[:, :3, 3]
    def h(s, n): return s.H[s.ix[n]]
    def dir(s, a, b): v = s.h(b)-s.h(a); return v/np.linalg.norm(v)
    def fk(s, R, t):
        """R (F,B,3,3) global deltas, t (F,3) root translation -> (F,B,3) posed joint positions, (F,B,3) translations"""
        F = len(R); P = np.zeros((F, len(s.names), 3))
        for i in s.order:
            p = s.par[i]
            P[:, i] = s.H[i]+t if p < 0 else P[:, p]+np.einsum('fij,j->fi', R[:, p], s.H[i]-s.H[p])
        return P, P-np.einsum('fbij,bj->fbi', R, s.H)
    def point(s, R, P, bone, p):
        i = s.ix[bone]; return P[:, i]+np.einsum('fij,j->fi', R[:, i], np.asarray(p)-s.H[i])
def q_from(R):
    """(...,3,3) -> quaternions wxyz"""
    R = np.asarray(R); m = R.reshape(-1, 3, 3); q = np.zeros((len(m), 4)); t = np.einsum('nii->n', m)
    a = np.stack([t, m[:, 0, 0], m[:, 1, 1], m[:, 2, 2]], 1).argmax(1)
    for k in range(4):
        i = np.where(a == k)[0]; M = m[i]
        if k == 0: r = np.sqrt(1+t[i]); q[i] = np.stack([r/2, (M[:, 2, 1]-M[:, 1, 2])/(2*r), (M[:, 0, 2]-M[:, 2, 0])/(2*r), (M[:, 1, 0]-M[:, 0, 1])/(2*r)], 1)
        else:
            x = k-1; y = (x+1) % 3; z = (x+2) % 3; r = np.sqrt(np.maximum(1+M[:, x, x]-M[:, y, y]-M[:, z, z], 1e-12)); o = np.zeros((len(i), 4))
            o[:, 0] = (M[:, z, y]-M[:, y, z])/(2*r); o[:, 1+x] = r/2; o[:, 1+y] = (M[:, y, x]+M[:, x, y])/(2*r); o[:, 1+z] = (M[:, z, x]+M[:, x, z])/(2*r); q[i] = o
    return q.reshape(R.shape[:-2]+(4,))
def r_from(q):
    q = q/np.linalg.norm(q, axis=-1, keepdims=True); w, x, y, z = np.moveaxis(q, -1, 0)
    return np.stack([1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y), 2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x), 2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)], -1).reshape(q.shape[:-1]+(3, 3))
def slerp(Ra, Rb, w):
    a = q_from(Ra); b = q_from(Rb); d = (a*b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); w = np.asarray(w, float)
    w = w.reshape(w.shape+(1,)*(a.ndim-w.ndim)); return r_from(a*(1-w)+b*w)
def smooth(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def resample(R, t, times):
    i = np.clip(np.floor(times).astype(int), 0, len(R)-2); w = times-i
    return slerp(R[i], R[i+1], w), t[i]*(1-w[:, None])+t[i+1]*w[:, None]
def leg_ik(s, R, t, side, target, foot_R, pole=None):
    """Two-bone IK for one frame, returns new R for thigh and calf. target: ankle position."""
    a, b, c = s.ix["thigh_"+side], s.ix["calf_"+side], s.ix["foot_"+side]; P, _ = s.fk(R[None], t[None]); P = P[0]
    h = P[a]; l1 = np.linalg.norm(s.H[b]-s.H[a]); l2 = np.linalg.norm(s.H[c]-s.H[b]); v = target-h; d = np.linalg.norm(v); dm = min(d, (l1+l2)*.9985); u = v/d
    k = P[b]-h if pole is None else pole; n = k-u*(k@u); n /= np.linalg.norm(n); ca = (l1*l1+dm*dm-l2*l2)/(2*l1*dm); knee = h+u*l1*ca+n*l1*np.sqrt(max(0, 1-ca*ca))
    R = R.copy(); R1 = align(P[b]-h, knee-h)@R[a]; R[a] = R1; an = h+u*dm; cur = R[b]@(s.H[c]-s.H[b]); R[b] = align(R1@R[b].T@cur if False else cur, an-knee)@R[b]; R[c] = foot_R
    return R, max(0, d-(l1+l2)*.9985)
