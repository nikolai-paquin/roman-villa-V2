"""Tunic pattern: two flat rectangles joined at the shoulders (except a neck slit) and at the sides (except arm openings).
Grid spacing `h`; every coarser grid is a subset of the finer one."""
import numpy as np
import os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast"))
import garb; GB = garb.get()
HW, LEN, NECK, ARMO = GB["HW"], GB["LEN"], GB["NECK"], GB["ARMO"]     # half width, length, half neck slit, arm opening down from the shoulder
BELT_S = GB["BELT_S"]                                      # distance from shoulder seam to the belted line along the cloth
def build(h, sewn=True):
    nx = int(round(2*HW/h)); nz = int(round(LEN/h)); idx = {}; P = []; side = []; seam = []
    def vid(s, i, j):
        x = -HW+i*h
        shared = (j == 0 and abs(x) >= NECK-1e-6) or ((i == 0 or i == nx) and j*h >= ARMO-1e-6)
        k = (0 if shared and sewn else s, i, j)
        if k not in idx: idx[k] = len(P); P.append((x, j*h)); side.append(0 if shared and sewn else (1 if s == 0 else -1)); seam.append(shared)
        return idx[k]
    F = []; UV = []
    for s in (0, 1):
        for j in range(nz):
            for i in range(nx):
                q = [vid(s, i, j), vid(s, i, j+1), vid(s, i+1, j+1), vid(s, i+1, j)]     # s=0 front (normal -Y), s=1 back
                t = [(-HW+a*h, b*h) for a, b in ((i, j), (i, j+1), (i+1, j+1), (i+1, j))]
                if s: q = q[::-1]; t = t[::-1]
                F.append(q); UV.append([(x+(0 if s == 0 else 2*HW+.1), z) for x, z in t])
    grid = np.full((2, nx+1, nz+1), -1, int)
    for s in (0, 1):
        for i in range(nx+1):
            for j in range(nz+1): grid[s, i, j] = vid(s, i, j)
    return dict(P=np.array(P), side=np.array(side), F=np.array(F), UV=np.array(UV), grid=grid, h=h, nx=nx, nz=nz, seam=np.array(seam))

def sew_edges(tn):
    g = tn["grid"]; E = [(g[0, i, j], g[1, i, j]) for i in range(tn["nx"]+1) for j in range(tn["nz"]+1) if tn["seam"][g[0, i, j]]]
    return E
def weld(tn_open, tn_sewn, v):
    """positions of the open pattern -> positions of the sewn mesh (seam vertices averaged)"""
    out = np.zeros((len(tn_sewn["P"]), 3)); n = np.zeros(len(out))
    for s in (0, 1): np.add.at(out, tn_sewn["grid"][s].ravel(), v[tn_open["grid"][s].ravel()]); np.add.at(n, tn_sewn["grid"][s].ravel(), 1)
    return out/n[:, None]
def unweld(tn_open, tn_sewn, v):
    o = np.zeros((len(tn_open["P"]), 3))
    for s in (0, 1): o[tn_open["grid"][s].ravel()] = v[tn_sewn["grid"][s].ravel()]
    return o
def pattern_pairs(tn):
    """all structural and diagonal neighbour pairs with their flat pattern lengths"""
    h = tn["h"]; A = {}
    for q in tn["F"]:
        for a, b, l in ((0, 1, h), (1, 2, h), (2, 3, h), (3, 0, h), (0, 2, h*2**.5), (1, 3, h*2**.5)):
            k = (min(q[a], q[b]), max(q[a], q[b])); A[k] = l
    return np.array(list(A)), np.array(list(A.values()))
def start_shape(tn, it=1500, push=None):
    """closed garment around the body, arms through the openings, then relaxed so every edge has its pattern length"""
    sm = lambda x: np.clip(x, 0, 1)**2*(3-2*np.clip(x, 0, 1)); P, side = tn["P"], tn["side"].astype(float); X, Z = P[:, 0], P[:, 1]; r = .078; TOP = 1.512; ang = np.minimum(Z/r, np.pi/2); low = sm((Z-.20)/.20)
    dt = r*np.sin(ang); zt = np.where(Z < r*np.pi/2, TOP-r*(1-np.cos(ang)), TOP-r-(Z-r*np.pi/2)); nk = np.abs(X) < NECK-1e-6
    dt = np.where(nk, np.maximum(dt, .115*np.sqrt(np.maximum(0, 1-(X/NECK)**2))), dt); B_ = .158; lo, hi = .2, HW
    th = np.linspace(-np.pi/2, np.pi/2, 2001)
    for _ in range(40):      # half ellipse with the panel's width as arc length
        A_ = (lo+hi)/2; ex, ey = A_*np.sin(th), B_*np.cos(th); arc = np.r_[0, np.cumsum(np.hypot(np.diff(ex), np.diff(ey)))]
        if arc[-1] > 2*HW: hi = A_
        else: lo = A_
    u = (X+HW)/(2*HW); arc = arc/arc[-1]; xe, de = np.interp(u, arc, ex), np.interp(u, arc, ey); x = X*(1-low)+xe*low; d = dt*(1-low)+de*low
    near = sm((np.abs(X)-HW+.10)/.10)*sm((Z-.16)/(ARMO-.16)); d = d*(1-near*(1-low)*.9); scoop = np.sqrt(np.maximum(0, 1-(X/NECK)**2))*np.exp(-(Z/.10)**2); v = np.stack([x, -.012-side*d, zt-.055*scoop*(side > 0)-.02*scoop*(side < 0)], 1)
    E, L = pattern_pairs(tn); n = np.bincount(E.ravel(), minlength=len(v)).astype(float)
    for k in range(it):
        q = v[E[:, 1]]-v[E[:, 0]]; l = np.linalg.norm(q, axis=1); c = q*((l-L)/np.maximum(l, 1e-9)*.5)[:, None]; dv = np.zeros_like(v); np.add.at(dv, E[:, 0], c); np.add.at(dv, E[:, 1], -c); v = v+dv/n[:, None]*1.8
        if push is not None and k % 12 == 0 and k < it-60: v = push(v)
    l = np.linalg.norm(v[E[:, 1]]-v[E[:, 0]], axis=1)/L; return v, np.percentile(l, [1, 50, 99]).round(3)

def drape(raw=False):
    """the finest settled drape there is: (h, pattern, positions, relaxed start shape, belt ring)"""
    import os
    d = os.environ.get("PERSON_SRC") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "sources", "person")
    for h in (.006, .012):
        p = os.path.join(d, "clothB_%g.npz" % (h*1000))
        if os.path.exists(p): z = np.load(p); q = p.replace("clothB", "clothM"); v = z["v"] if raw or not os.path.exists(q) else np.load(q)["v"]; return h, build(h), v, z["start"], z["belt"]
def fine():
    """the cloth with its folds on the 6 mm grid as cast/lay.py left it, for pictures baked from it; without one the drape itself"""
    import os; p = os.path.join(os.environ.get("PERSON_SRC") or "", "clothF_6.npz"); return (.006, build(.006), np.load(p)["v"].astype(float)) if os.path.exists(p) else drape()[:3]
def to12(h, tn):
    """vertex numbers of the 12 mm grid inside a finer one"""
    t12 = build(.012); k = int(round(.012/h)); sub = np.zeros(len(t12["P"]), int)
    for sd in (0, 1): sub[t12["grid"][sd].ravel()] = tn["grid"][sd][::k, ::k].ravel()
    return t12, sub
