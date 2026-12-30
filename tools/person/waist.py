"""Waist slice, belt path and the gathered ring under the belt."""
import numpy as np
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast"))
import garb; GB = garb.get()
def hull(p):
    p = p[np.lexsort((p[:, 1], p[:, 0]))]
    def half(q):
        o = []
        for a in q:
            while len(o) > 1 and (o[-1][0]-o[-2][0])*(a[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(a[0]-o[-2][0]) <= 0: o.pop()
            o.append(a)
        return o
    return np.array(half(p)[:-1]+half(p[::-1])[:-1])
Z_BELT = GB["Z_BELT"]; TILT = GB["TILT"]; BW = GB["belt_w"]; BT = .0032      # belt height, lower at the front by TILT, belt width and leather thickness
GATHER = GB["gather"]
def slice_body(body, faces, z, tilt=TILT, xmax=.21):
    """convex outline of the torso cut by a slightly tilted plane"""
    d = body[:, 2]-(z+tilt*(body[:, 1]/.12)); E = np.unique(np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 3]], faces[:, [3, 0]]]), 1), axis=0)
    e = E[(d[E[:, 0]] > 0) != (d[E[:, 1]] > 0)]; w = d[e[:, 0]]/(d[e[:, 0]]-d[e[:, 1]]); p = body[e[:, 0]]*(1-w[:, None])+body[e[:, 1]]*w[:, None]
    p = p[np.abs(p[:, 0]) < xmax]; h = hull(p[:, :2])
    return h
class Path:
    """closed smooth curve, param by angle phi: 0 = front (-Y), + towards his left (+X)"""
    def __init__(s, body, faces, z=Z_BELT, off=0.0):
        h = slice_body(body, faces, z); s.c = np.array([0, (h[:, 1].min()+h[:, 1].max())/2]); q = h-s.c; ph = np.linspace(-np.pi, np.pi, 721)[:-1]
        d = np.stack([np.sin(ph), -np.cos(ph)], 1); nxt = np.roll(q, -1, 0); r = np.zeros(len(ph))
        for i, u in enumerate(d):     # ray vs hull edges
            e = nxt-q; den = u[0]*e[:, 1]-u[1]*e[:, 0]; den[np.abs(den) < 1e-12] = 1e-12
            t = (q[:, 0]*e[:, 1]-q[:, 1]*e[:, 0])/den; m = (q[:, 0]*u[1]-q[:, 1]*u[0])/den; ok = (t > 0) & (m >= -1e-9) & (m <= 1+1e-9); r[i] = t[ok].max()
        k = np.exp(-.5*(np.arange(-30, 31)/9)**2); k /= k.sum(); r = np.convolve(np.r_[r[-30:], r, r[:30]], k, "valid"); s.ph = ph; s.r = r+off; s.z = z
        p = d*s.r[:, None]; s.per = np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1).sum()
    def at(s, phi, off=0):
        phi = (np.asarray(phi)+np.pi) % (2*np.pi)-np.pi; r = np.interp(phi, np.r_[s.ph, np.pi], np.r_[s.r, s.r[0]])+off
        x = r*np.sin(phi)+s.c[0]; y = -r*np.cos(phi)+s.c[1]; return np.stack([x, y, s.z+TILT*(y/.12)], -1)
def pleats(n, h, seed=4):
    """radial offset (0..1) and tangential shift for a run of n columns with irregular knife-ish pleats"""
    rg = np.random.default_rng(seed); x = np.arange(n)*h; b = [0]
    while b[-1] < x[-1]+.09: b.append(b[-1]+rg.uniform(.044, .078))
    ph = np.interp(x, b, np.arange(len(b))); amp = np.interp(ph, np.arange(len(b)), rg.uniform(.6, 1, len(b))); w = ph % 1
    return amp*(.5-.5*np.cos(2*np.pi*w)), .013*amp*np.sin(2*np.pi*w)
