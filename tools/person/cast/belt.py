"""belt.py: where the blouse hangs over the belt, strap, buckle and the gathers under them lie well behind it, so that nothing comes through when the person sits down. What is in sight stays as it was made. parts/belt.pkl, parts/tunic.pkl; run after extras.py, may be repeated (each part remembers in "belt_d" how far it was moved)."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, tunic; from partlib import *; from scipy.spatial import cKDTree
GB = tunic.GB; be, t = get("belt"), get("tunic"); BS = GB["BELT_S"]; was = lambda d: np.asarray(d["v"], float)-np.asarray(d.get("belt_d", 0.)); v, tf_ = was(be), was(t); base = t["base"]; tv = tf_[:base]; arc = np.full(base, 9.)
for fq, uq in zip(t["f"], t["uv"]):
    for i, x_ in zip(fq, uq):
        if i < base: arc[i] = min(arc[i], (1-x_[1])*t["vs"])
F = np.array([(q[0], q[k], q[k+1]) for q in t["f"] for k in range(1, len(q)-1) if max(q) < base and max(arc[i] for i in q) < BS-.004]); c = (v[:, :2].min(0)+v[:, :2].max(0))/2      # the cloth above the belted line only
rg = np.random.default_rng(0); b = rg.dirichlet((1, 1, 1), (len(F), 14)); S = np.einsum("fsk,fkj->fsj", b, tv[F]).reshape(-1, 3); S = S[np.abs(S[:, 2]-v[:, 2].mean()) < .10]; ang = lambda p: np.arctan2(p[:, 0]-c[0], -(p[:, 1]-c[1])); rad = lambda p: np.hypot(p[:, 0]-c[0], p[:, 1]-c[1]); aS, rS = ang(S), rad(S); T = cKDTree(np.c_[aS*.19, S[:, 2]])
def behind(p, gap, sel=None):
    """points p that the blouse hangs over -> moved in until they lie `gap` behind its outer face (the deepest of five small windows round each point; all five must be covered)"""
    aB, rB = ang(p), rad(p); new = rB.copy(); n = 0
    for i in (range(len(p)) if sel is None else np.where(sel)[0]):
        r5 = []
        for da, dz in ((0, 0), (.011, 0), (-.011, 0), (0, .009), (0, -.009)):
            k = T.query_ball_point((aB[i]*.19+da, p[i, 2]+dz), .0055); r5.append(rS[k].max() if k else 0)
        if min(r5) > 0 and r5[0] > rB[i]-.006: n += 1; new[i] = min(rB[i], min(r5)-gap)
    o = p.copy(); o[:, :2] = c+(p[:, :2]-c)*(new/np.maximum(rB, 1e-6))[:, None]; return o, n, (rB-new).max()*1000
v0 = v
if BS <= .45 and not GB.get("apron_in"):      # a high girdle: wherever a gather crosses it by a few millimetres, that stretch of the strap is laid over it
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d; aB, rB = ang(v), rad(v); NB = 160; bin_ = ((aB+np.pi)/(2*np.pi)*NB).astype(int) % NB; up = np.zeros(NB)
    for i in range(len(v)):
        q_ = T.query_ball_point((aB[i]*.19, v[i, 2]), .008); d = rS[q_].max()+.0025-rB[i] if q_ else 0; up[bin_[i]] = max(up[bin_[i]], d if d < .017 else 0)
    up = gaussian_filter1d(maximum_filter1d(up, 5, mode="wrap"), 1.6, mode="wrap"); v = v.copy(); v[:, :2] = c+(v[:, :2]-c)*((rB+np.interp(aB, (np.arange(NB)+.5)/NB*2*np.pi-np.pi, up, period=2*np.pi))/np.maximum(rB, 1e-6))[:, None]; print("girdle laid over the gathers by up to %.0f mm" % (up.max()*1000))
o, n, m = behind(v, .017); put("belt", **dict(be, v=o, belt_d=o-v0)); near = (arc > BS-.020) & (arc < BS+.10) & (np.abs(tv[:, 2]-v[:, 2].mean()) < .10); q, n2, m2 = behind(tv, .013, near); _, io = np.unique(np.round(tv, 5), axis=0, return_inverse=True); io = io.reshape(-1); cn = np.bincount(io); q = np.stack([np.bincount(io, q[:, j])/cn for j in range(3)], 1)[io]; tn = tf_.copy(); tn[:base] = q
if len(tn) > base: tn[base:] += (q-tv)[cKDTree(tv).query(tn[base:])[1]]
put("tunic", **dict(t, v=tn, belt_d=tn-tf_)); print("behind the blouse: belt", n, "of", len(v), "points, most mm %.0f; gathers %d points, most mm %.0f" % (m, n2, m2))
