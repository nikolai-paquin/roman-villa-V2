"""unfold.py: folds of the skirt that double back on themselves read as black gashes near the hem; they are opened sideways, more the further they are from the belt. clothM_12.npz (first copy kept as clothR_12.npz) -> clothM_12.npz"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, tunic; D = os.environ["PERSON_SRC"]; M, K = os.path.join(D, "clothM_12.npz"), os.path.join(D, "clothR_12.npz")
if not os.path.exists(K) or os.path.getmtime(os.path.join(D, "clothB_12.npz")) > os.path.getmtime(K): os.path.exists(K) and os.remove(K); np.savez(K, v=np.load(M)["v"])
v = np.load(K)["v"].copy(); v0 = v.copy(); t = tunic.build(.012); g = t["grid"]; nx, nz = t["nx"], t["nz"]; jb = int(round(tunic.BELT_S/.012)); n = 0
for j in range(jb+7, nz+1):
    loop = [g[0, i, j] for i in range(nx+1)]+[g[1, i, j] for i in range(nx-1, 0, -1)]; q = v[loop].copy(); k = min(1, (j-jb-6)*.012/.16)
    for it in range(60):
        d = np.roll(q, -1, 0)-np.roll(q, 1, 0); r = q-np.array([0, q[:, 1].mean(), 0]); r[:, 2] = 0; r /= np.linalg.norm(r, axis=1, keepdims=True)+1e-9; tg = np.stack([-r[:, 1], r[:, 0]], 1); s = (d[:, :2]*tg).sum(1)/(np.linalg.norm(d[:, :2], axis=1)+1e-9); s = s*np.sign(np.median(s)); bad = (s < .30).astype(float); n += int(bad.sum()) if it == 0 else 0
        if not bad.any(): break
        w = np.clip(bad+.7*np.roll(bad, 1)+.7*np.roll(bad, -1)+.35*np.roll(bad, 2)+.35*np.roll(bad, -2), 0, 1)[:, None]*.5*k; q += w*((np.roll(q, 1, 0)+np.roll(q, -1, 0))/2-q)
    v[loop] = q
for i in (0, nx): v[g[1, i, jb+7:]] = v[g[0, i, jb+7:]]      # side seams stay closed
# the left sleeve came to rest standing out like a wing on everybody: it takes the hang of the right one, mirrored, and both keep off the skin so that no dark patches are baked
ss = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1)); sgn = 1 if v[g[0, nx, 0], 0] > 0 else -1; wing = v[g[0]][:, :jb].copy();
hang = [v0[g[:, i, :int(tunic.ARMO/.012)].ravel()][:, 2].mean() for i in (0, nx)]; good = int(np.argmin(hang)); src = v.copy(); took = np.zeros(len(v))      # the sleeve whose edge hangs lower is the better one
for s_ in (0, 1):
    for i in range(nx+1):
        e = (i/nx-.5)*2*(1 if good == 0 else -1); w = ss(.42, .64, e)
        if w > 0:
            for j in range(jb): k = float(os.environ.get('HANG', .8))*w*ss(.03, .12, (jb-j)*.012); q = src[g[s_, nx-i, j]]*np.array([-1, 1, 1.]); v[g[s_, i, j]] = v[g[s_, i, j]]*(1-k)+q*k; took[g[s_, i, j]] = k
from anim import S; from scipy.spatial import cKDTree; b_ = S(); fq = np.asarray(b_.faces); bv = b_.body; fn = np.cross(bv[fq[:, 2]]-bv[fq[:, 0]], bv[fq[:, 3]]-bv[fq[:, 1]]); bn = np.zeros_like(bv); [np.add.at(bn, fq[:, k], fn) for k in range(4)]; bn /= np.linalg.norm(bn, axis=1, keepdims=True)+1e-12; T = cKDTree(bv); np_ = 0
from scipy.ndimage import gaussian_filter, maximum_filter
for _ in range(14):
    d, i = T.query(v, k=6); wt = 1/(d+.004)**2; wt /= wt.sum(1, keepdims=True); nm = np.einsum("nk,nkj->nj", wt, bn[i]); h_ = np.einsum("nkj,nkj->nk", v[:, None]-bv[i], bn[i]); need = np.where((d[:, 0] < .03) & (v[:, 2] > 1.02), np.clip(.0065-(h_*wt).sum(1), 0, .012), 0); np_ = max(np_, int((need > 0).sum())); dv = np.zeros_like(v); ct = np.zeros(len(v))
    for s_ in (0, 1): q = need[g[s_]]; q = np.maximum(gaussian_filter(maximum_filter(q, 3), 1.4), 0); np.add.at(dv, g[s_].ravel(), nm[g[s_].ravel()]*q.ravel()[:, None]); np.add.at(ct, g[s_].ravel(), 1)
    v += dv/np.maximum(ct, 1)[:, None]
d, i = T.query(v); print("under the skin still", int(((np.einsum("nj,nj->n", v-bv[i], bn[i]) < .001) & (d < .03) & (v[:, 2] > 1.02)).sum()), end=" "); print("sleeve taken from side", good, "hang", np.round(hang, 3), "points lifted off the skin", np_)
np.savez(M, v=v, took=took); print("UNFOLD points", n, "moved mm mean %.1f max %.0f" % (np.linalg.norm(v-v0, axis=1)[np.linalg.norm(v-v0, axis=1) > 0].mean()*1000, np.linalg.norm(v-v0, axis=1).max()*1000))
