"""Poke-through check on the exported meshes: every frame of walk and both turns, idle every 6th. Reports depth in mm, frame and place for legs/skirt, arms/sleeves, shoulders/collar, hands/cloth and feet/floor."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from anim import SRC; from partlib import get; from scipy.spatial import cKDTree
z = np.load(os.path.join(SRC, "posed.npz")); JN = list(z["names"]); H = z["H"]; ix = {n: i for i, n in enumerate(JN)}
def load(n):
    d = get(n); v = d["v"]; f = np.array([(q[0], q[i], q[i+1]) for q in d["f"] for i in range(1, len(q)-1)]); W = np.zeros((len(v), len(JN)))
    for b, w in d["W"].items():
        if b in ix: W[:, ix[b]] = w
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9); used = np.zeros(len(v), bool); used[f] = True; return v, f, W, used
def pose(m, R, P): v, _, W, _ = m; T = P-np.einsum('bij,bj->bi', R, H); return np.einsum('nb,bij,nj->ni', W, R, v, optimize=True)+W@T
cl, head, limb, shoe = load("tunic"), load("head_cut"), load("limbs_lo"), load("leather_all"); nb = get("tunic")["base"]; outer = (cl[1] < nb).all(1); f = cl[1][outer]; rg = np.random.default_rng(0)
v = cl[0]; a = np.linalg.norm(np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]), axis=1); ti = np.concatenate([np.arange(len(f)), rg.choice(len(f), 90000, p=a/a.sum())]); u = rg.random((len(ti), 2)); m = u.sum(1) > 1; u[m] = 1-u[m]; b = np.stack([1-u.sum(1), u[:, 0], u[:, 1]], 1); c0 = v[f].mean(1)[ti]
def dom(m, names): return m[2][:, [ix[n] for n in JN if any(n.startswith(q) for q in names) and n in ix]].sum(1) > .5
C0 = cKDTree(c0); sleeve = (np.abs(c0[:, 0]) > .24) & (c0[:, 2] > 1.0); skirt = c0[:, 2] < .92
sets = dict(leg=(limb, dom(limb, ["thigh", "calf"]) & limb[3], skirt, +1), arm=(limb, dom(limb, ["upperarm"]) & limb[3], sleeve, +1), shoulder=(head, head[3] & (head[0][:, 2] < 1.50), ~skirt & ~sleeve, +1), hand=(limb, dom(limb, ["hand", "lowerarm", "thumb", "index", "middle", "ring", "pinky"]) & limb[3], ~sleeve & (c0[:, 2] < 1.02), -1))
for clip in ("walk", "turn_left", "turn_right", "idle"):
    Rs, Ps = z[clip+"_R"], z[clip+"_P"]; worst = {k: (0, 0, None) for k in sets}; cnt = {k: 0 for k in sets}; fr = range(0, len(Rs), 6 if clip == "idle" else 1); lowest = []
    for k in fr:
        p = pose(cl, Rs[k], Ps[k]); t = p[f]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12; q = np.einsum('ni,nij->nj', b, t[ti]); qn = n[ti]; hp = {id(limb): pose(limb, Rs[k], Ps[k]), id(head): pose(head, Rs[k], Ps[k])}; lowest.append(pose(shoe, Rs[k], Ps[k])[shoe[3]][:, 2].min())
        for name, (m, sel, region, sg) in sets.items():
            x = hp[id(m)][sel]; r = np.where(region)[0]; d, i = cKDTree(q[r]).query(x); i = r[i]; e = x-q[i]; h = (e*qn[i]).sum(1)*sg; side = np.linalg.norm(e-(e*qn[i]).sum(1)[:, None]*qn[i], axis=1); bad = (h > .001) & (h < .03) & (side < .004); cnt[name] += bool(bad.any())
            if bad.any() and h[bad].max() > worst[name][0]: j = np.where(bad)[0][h[bad].argmax()]; worst[name] = (h[j], k, x[j].round(3).tolist(), int(bad.sum()))
    print(clip, "frames", len(fr), "| lowest sole mm %.1f..%.1f" % (min(lowest)*1000, max(lowest)*1000), flush=True)
    for k_, w in worst.items(): print("   %-9s frames with >1 mm: %d, worst %.1f mm" % (k_, cnt[k_], w[0]*1000), "at frame", w[1], w[2:], flush=True)
