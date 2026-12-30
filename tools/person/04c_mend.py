"""Tailoring on the settled drape: closes the outer end of the neck slit on his left shoulder, smooths the folded lip and lays the neck edge on the skin. -> clothM_<mm>.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tunic; from anim import *; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d
h, tn, v0, start, belt = tunic.drape(raw=True); s = S(); b, F = s.body, s.faces; rg = np.random.default_rng(0); g = tn["grid"]; nx, nz = tn["nx"], tn["nz"]; k = int(round(.012/h))
f = F[(b[F][:, :, 2].min(1) > 1.12) & (b[F][:, :, 2].max(1) < 1.53)]; t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); nn = np.cross(b[t[:, 1]]-b[t[:, 0]], b[t[:, 2]]-b[t[:, 0]]); a = np.linalg.norm(nn, axis=1); i = rg.choice(len(t), 500000, p=a/a.sum()); u = rg.random((500000, 2)); m = u.sum(1) > 1; u[m] = 1-u[m]; P = b[t[i, 0]]*(1-u.sum(1))[:, None]+b[t[i, 1]]*u[:, :1]+b[t[i, 2]]*u[:, 1:]; N = (nn/a[:, None])[i]; T = cKDTree(P); XY = cKDTree(P[:, :2])
def height(p): d, i = T.query(p); return ((p-P[i])*N[i]).sum(1), N[i], d
def push(p, clear=.0060): hgt, n, d = height(p); return p+n*(np.clip(clear-hgt, 0, .02)*(d < .05))[:, None]
v = v0.copy(); slit = np.array([i for i in range(nx+1) if not tn["seam"][g[0, i, 0]]]); R_ = int(round(.15/h)); fall = 1-smooth(np.arange(R_+1)/R_)
c = np.zeros(nx+1); xw = np.array([(v0[g[0, i, 0]][0]+v0[g[1, i, 0]][0])/2 for i in range(nx+1)]); both = tunic.GB["mend_both"]; xa = np.abs(xw) if both else xw; c[slit] = smooth((xa[slit]-.088)/.030)
for i in slit:
    f_, b_ = v0[g[0, i, 0]], v0[g[1, i, 0]]; mid = (f_+b_)/2; near = XY.query_ball_point(mid[:2], .006); mid[2] = P[near][:, 2].max()+.007 if near else mid[2]
    if c[i] > 0:
        for sd, p0 in ((0, f_), (1, b_)):
            d = c[i]*(mid-p0)
            for j in range(R_+1): v[g[sd, i, j]] = v0[g[sd, i, j]]+d*fall[j]
closed = [i for i in slit if c[i] > .97]; print("slit columns", len(slit), "closed", len(closed), "opening now x %.3f to %.3f" % (xw[slit[0]], xw[[i for i in slit if c[i] < .97][-1]]))
E, L = tunic.pattern_pairs(tn); reg = np.zeros(len(v), bool); lo, hi = np.searchsorted(xw, [-.25 if both else .00, .25]); soft = np.zeros(len(v))
for sd in (0, 1):
    reg[np.unique(g[sd, lo:hi, :R_+1])] = True
    for i in range(nx+1):
        for j in range(R_+1): soft[g[sd, i, j]] = max(soft[g[sd, i, j]], smooth(np.array(xa[i]/.05))*smooth(np.array((.24-xa[i])/.04))*(1-smooth(np.array((j*h-.055)/.09))))
e = reg[E].any(1); E, L = E[e], L[e]; cnt = np.maximum(np.bincount(E.ravel(), minlength=len(v)), 1); quad = tn["F"][reg[tn["F"]].any(1)]; pair = np.array([(g[0, i, 0], g[1, i, 0]) for i in closed]); ed = np.unique(np.sort(np.concatenate([quad[:, [0, 1]], quad[:, [1, 2]], quad[:, [2, 3]], quad[:, [3, 0]]]), 1), axis=0); deg = np.maximum(np.bincount(ed.ravel(), minlength=len(v)), 1)
edge0 = np.zeros(len(v), bool); edge0[np.r_[g[0, slit, 0], g[1, slit, 0]]] = True
for it in range(160*k):
    q = v[E[:, 1]]-v[E[:, 0]]; l = np.linalg.norm(q, axis=1); c_ = q*((l-L)/np.maximum(l, 1e-9)*.5)[:, None]; dv = np.zeros_like(v); np.add.at(dv, E[:, 0], c_); np.add.at(dv, E[:, 1], -c_); v = v+dv/cnt[:, None]*(1.3*reg)[:, None]
    if it % 2 == 0 and it < 150*k: lp = np.zeros_like(v); np.add.at(lp, ed[:, 0], v[ed[:, 1]]); np.add.at(lp, ed[:, 1], v[ed[:, 0]]); lp = lp/deg[:, None]-v; v = v+lp*(.5*soft*~edge0)[:, None]
    m = v[pair].mean(1); v[pair[:, 0]] = m; v[pair[:, 1]] = m
    if it % 4 == 0: q = np.where(reg)[0]; v[q] = push(v[q])
# neck edge: rest it 4 mm off the skin, easing out over 5 cm of cloth
J = int(round(.05/h)); fe = 1-smooth(np.arange(J+1)/J)
sx = np.r_[np.arange(slit[0]-4*k, slit[0]), slit]      # the fold just beyond the corner comes along
for sd in (0, 1):
    p = v[g[sd, sx, 0]]; hg, n, d = height(p); mv = -np.clip(hg-.0026, 0, .03)[:, None]*n*(d < .05)[:, None]; mv = gaussian_filter1d(mv, 1.0*k, axis=0); print("side", sd, "edge stood off mm", (hg*1000).round(0).astype(int).tolist())
    for j in range(J+1): v[g[sd, sx, j]] += mv*fe[j]
v[pair[:, 0]] = v[pair[:, 1]] = v[pair].mean(1); near = np.zeros(len(v), bool); near[np.unique(g[:, max(0, slit[0]-2):slit[-1]+3, :J+1])] = True; near |= reg; v[near] = push(v[near], .0030)
if both:      # iron the front and back of the neckline: no lip folded over on itself
    J2 = int(round(.075/h)); cols = [i for i in slit if c[i] < .97]; cols = list(range(cols[0]-1, cols[-1]+2)); ids = np.unique(g[:, cols, :J2+1]); lab_ = np.zeros(len(v)); 
    for sd in (0, 1):
        for j in range(J2+1): lab_[g[sd, cols, j]] = np.maximum(lab_[g[sd, cols, j]], 1-smooth(np.array(j/J2)))
    lab_[pair.ravel()] = 0; e2 = ed[np.isin(ed, ids).any(1)]; en = edge0[e2].all(1); 
    for it in range(60):
        lp = np.zeros_like(v); dg = np.zeros(len(v)); 
        for m_, w_ in ((en, 3.), (~en, 1.)): a, b_ = e2[m_].T; np.add.at(lp, a, v[b_]*w_); np.add.at(lp, b_, v[a]*w_); np.add.at(dg, a, w_); np.add.at(dg, b_, w_)
        ok_ = dg > 0; v[ok_] += (lp[ok_]/dg[ok_][:, None]-v[ok_])*(.45*lab_[ok_])[:, None]
        if it % 5 == 4: v[ids] = push(v[ids], .0032)
E, L = tunic.pattern_pairs(tn); r = np.linalg.norm(v[E[:, 1]]-v[E[:, 0]], axis=1)/L; r0 = np.linalg.norm(v0[E[:, 1]]-v0[E[:, 0]], axis=1)/L; print("stretch 1/50/99/max before", np.percentile(r0, [1, 50, 99, 100]).round(2), "after", np.percentile(r, [1, 50, 99, 100]).round(2), "moved max mm", (np.linalg.norm(v-v0, axis=1).max()*1000).round(1)); np.savez(os.path.join(SRC, "clothM_%g.npz" % (h*1000)), v=v)
