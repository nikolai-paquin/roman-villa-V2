"""warp.py: parts painted and built on the steward's head and limbs are carried onto this person's own body. Every body has the same skin mesh, so point n of one is point n of the other;
in between, the map is interpolated. parts/{head,limbs,face_detail,hair,...}.pkl (canonical, kept as c_*.pkl) -> same names, fitted."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, shutil; from anim import *; from partlib import *; from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree
def bodies_():
    p = S(); os.environ["CANON"] = "1"; c = S(); del os.environ["CANON"]; return c, p
class Map:
    """smooth map of space around the canonical skin -> around this person's skin (exact on the skin points)"""
    def __init__(s, zlo=1.40, sel=None):
        c, p = bodies_(); m = np.where((c.body[:, 2] > zlo) & (np.abs(c.body[:, 0]) < .13))[0] if sel is None else np.where(sel(c))[0]; q, u = np.unique(np.round(c.body[m], 6), axis=0, return_index=True); s.a = c.body[m][u]; s.b = p.body[m][u]; s.c, s.p = c, p; s.f = RBFInterpolator(s.a, s.b-s.a, neighbors=40, kernel="linear"); s.z = np.load(os.path.join(SRC, "skel.npz")); s.eye = float(s.z["eye_r"])/.0151 if "eye_r" in s.z.files else 1.
    def __call__(s, x): x = np.asarray(x, float); return x+s.f(x)
    def smooth_skin(s): return s.p.body
def carry(d, M, fine=True):
    """a part with morphs and, where given, normals"""
    v = np.asarray(d["v"], float); v2 = M(v); o = dict(d, v=v2); o["morph"] = {k: np.where(np.abs(m).max(1, keepdims=True) > 1e-7, M(v+m)-v2, 0) for k, m in (d["morph"] or {}).items()}; n = np.asarray(d["n"], float); ok = np.isfinite(n).all(1)
    if ok.any(): e = .002; n2 = M(v[ok]+n[ok]*e)-v2[ok]; n = n.copy(); n[ok] = n2/(np.linalg.norm(n2, axis=1, keepdims=True)+1e-12); o["n"] = n
    return o
def canon(name): f, c = os.path.join(D, name+".pkl"), os.path.join(D, "c_"+name+".pkl"); return c
if __name__ == "__main__":
    M = Map(); L = Map(sel=lambda c: c.body[:, 2] < 1.40)
    def out(n, d): pickle_ = {k: v for k, v in d.items()}; put(n, **pickle_)
    for n in ["head", "face_detail"]+[n for n in ("hair", "hairdo", "scarf") if os.path.exists(canon(n))]: out(n, carry(get("c_"+n), M))
    d = get("c_limbs"); c, p = M.c, M.p; src = np.asarray(d["src"]); out("limbs", dict(d, v=p.body[src]))
    d = get("c_eyeballs"); v = np.asarray(d["v"]).copy()
    for sd in "lr": m = np.asarray(d["W"]["eye_"+sd]) > .5; h = M.p.h("eye_"+sd); v[m] = h+(v[m]-h)*M.eye
    out("eyeballs", dict(d, v=v))
    # closed lids must cover the ball: lift whatever of a closed lid still lies inside it
    h = get("head"); w = h["v"]+h["morph"]["blink"]; r = .0151*M.eye; n_ = 0
    for sd in "lr": e = w-M.p.h("eye_"+sd); l = np.linalg.norm(e, axis=1); near = (l < r+.00055) & (e[:, 1] < -.004) & (np.abs(h["morph"]["blink"]).max(1) > 2e-4); w[near] = M.p.h("eye_"+sd)+e[near]/l[near][:, None]*(r+.00055); n_ += near.sum()
    h["morph"]["blink"] = w-h["v"]; put("head", **h); print("lid points lifted onto the ball", n_)
