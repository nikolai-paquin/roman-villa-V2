import numpy as np
def smooth(pts, n=60):
    """a soft line through given points, evenly walked"""
    p = np.asarray(pts, float); t = np.linspace(0, len(p)-1, 400); P = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); i = np.minimum(t.astype(int), len(p)-2); f = (t-i)[:, None]; a, b, c, d = P[i], P[i+1], P[i+2], P[i+3]
    q = .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, s[-1], n); return np.stack([np.interp(u, s, q[:, k]) for k in range(q.shape[1])], 1)
