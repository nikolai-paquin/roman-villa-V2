"""Drops skin faces that lie under the tunic (keeping a margin at the openings). -> parts/head_cut.pkl, limbs_cut.pkl"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tunic, pickle; from anim import *; from partlib import *; from scipy.spatial import cKDTree
hf, tn, v, _, _ = tunic.drape(); q = v[tn["F"]]; P = np.concatenate([q.mean(1), v]); T = cKDTree(P); g = tn["grid"]; op = [i for i in range(g.shape[1]) if not tn["seam"][g[0, i, 0]] and np.linalg.norm(v[g[0, i, 0]]-v[g[1, i, 0]]) > .002]; nk = [g[sd, i, 0] for sd in (0, 1) for i in op]; neck = v[nk]; hem = v[np.r_[g[0, :, -1], g[1, :, -1]]]; print("neck z", neck[:, 2].min().round(3), neck[:, 2].max().round(3), "hem z", hem[:, 2].min().round(3), hem[:, 2].max().round(3)); NK = cKDTree(neck); sl = {}
for i, k in ((0, -1), (-1, 1)): j = int(round(tunic.ARMO/hf)); e = v[np.r_[g[0, i, :j+1], g[1, i, :j+1]]]; sl[k] = e; print("sleeve side", k, "z", e[:, 2].min().round(3), e[:, 2].max().round(3), "x", e[:, 0].min().round(3), e[:, 0].max().round(3))
JAW = 1.50 if os.environ.get("WHO", "steward") == "steward" else 1.472      # above this only the underside of a jaw looks down on the collar: it stays
def under(a, n, r=.06):      # is there cloth over this skin point: straight above it, with some slack where it lies close
    out = np.zeros(len(a), bool)
    for i, l in enumerate(T.query_ball_point(a, r)):
        if l: e = P[l]-a[i]; al = e@n[i]; out[i] = ((al > (-.004 if os.environ.get("WHO", "steward") == "steward" else -.012)) & (np.linalg.norm(e-al[:, None]*n[i], axis=1) < np.maximum(.010, .5*al))).any()
    return out
def save(d, keep, name):
    F = [f for f, k in zip(d["f"], keep) if k]; used = np.unique([i for f in F for i in f]); mp = -np.ones(len(d["v"]), int); mp[used] = np.arange(len(used)); put(name, v=d["v"][used], f=[[int(mp[i]) for i in f] for f in F], uv=[u for u, k in zip(d["uv"], keep) if k], mat=[m for m, k in zip(d["mat"], keep) if k], n=d["n"][used], c=d["c"][used], W={b: np.asarray(w)[used] for b, w in d["W"].items()}, morph={k: m[used] for k, m in d["morph"].items()})
d = get("head"); V = d["v"]; f3 = np.array([(f[0], f[1], f[2]) for f in d["f"]]); fn = np.cross(V[f3[:, 1]]-V[f3[:, 0]], V[f3[:, 2]]-V[f3[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True)+1e-12; c = V[f3].mean(1); cov = under(c, fn, .07); far = NK.query(c)[0]; save(d, ~(cov & (far > (.030 if not tunic.GB["mend_both"] else .055)) & (c[:, 2] < JAW)), "head_cut")
# the skin sheet ends on the shoulders: where the collar gapes, body faces beyond it are added, coloured from the sheet's edge
h = get("head_cut"); src = get("head"); s = S(); have = {tuple(sorted(int(src["src"][i]) for i in set(q))) for q in src["f"]}; bf = [q for q in s.faces.tolist() if tuple(sorted(set(q))) not in have]; bc = s.body[np.array(bf)].mean(1); ok = (bc[:, 2] > 1.27) & (np.abs(bc[:, 0]) < .25) & (NK.query(bc)[0] < .060); add = [q for q, k in zip(bf, ok) if k]
hv = {}; [hv.setdefault(int(i), tuple(u)) for q, uu in zip(h["f"], h["uv"]) for i, u in zip(q, uu)]; ki = np.array(list(hv)); TH = cKDTree(h["v"][ki]); low = h["v"][ki][:, 2] < 1.50; TH = cKDTree(h["v"][ki[low]]); ku = np.array([hv[i] for i in ki[low]]); u = np.unique(np.array(add, int).reshape(-1)).astype(int); n0 = len(h["v"]); mp = {int(i): n0+k for k, i in enumerate(u)}; vv = s.body[u]; uv = ku[TH.query(vv)[1]]; h["v"] = np.vstack([h["v"], vv]); h["n"] = np.vstack([h["n"], np.full((len(u), 3), np.nan)]); h["c"] = np.ones((len(h["v"]), 4)); h["f"] += [[mp[i] for i in dict.fromkeys(q)] for q in add]; h["uv"] += [[tuple(uv[mp[i]-n0]) for i in dict.fromkeys(q)] for q in add]; h["mat"] += ["skin_head"]*len(add)
for i, b in enumerate(s.names): w = s.W[u, i]; (b in h["W"] or w.max(initial=0) > 1e-4) and h["W"].update({b: np.r_[h["W"].get(b, np.zeros(n0)), w]})
h["morph"] = {k: np.vstack([m, np.zeros((len(u), 3))]) for k, m in h["morph"].items()}
fa = np.array([(q[0], q[1], q[2]) for q in h["f"]]); fnn = np.cross(h["v"][fa[:, 1]]-h["v"][fa[:, 0]], h["v"][fa[:, 2]]-h["v"][fa[:, 0]]); nn = np.zeros_like(h["v"]); [np.add.at(nn, fa[:, k], fnn) for k in range(3)]; TT = cKDTree(h["v"]); pr = TT.query_pairs(1e-6, output_type="ndarray"); m0 = nn.copy(); np.add.at(m0, pr[:, 0], nn[pr[:, 1]]); np.add.at(m0, pr[:, 1], nn[pr[:, 0]]); seam = np.unique(pr[pr[:, 1] >= n0]); h["n"][seam] = m0[seam]/np.linalg.norm(m0[seam], axis=1, keepdims=True); 
# covered skin is tucked in under the cloth, growing from the neck edge inwards, so that it cannot show through when he moves
bad = ~np.isfinite(h["n"]).all(1); nr = np.where(bad[:, None], nn/(np.linalg.norm(nn, axis=1, keepdims=True)+1e-12), h["n"]); dn = NK.query(h["v"])[0]; cv = under(h["v"], nr) & (h["v"][:, 2] < JAW); tk = .011*smooth((dn-.006)/.016)*cv
_, iv = np.unique(np.round(h["v"], 6), axis=0, return_inverse=True); iv = iv.reshape(-1); mx = np.zeros(iv.max()+1); np.maximum.at(mx, iv, tk); mn = np.zeros((iv.max()+1, 3)); np.add.at(mn, iv, nr); mn /= np.linalg.norm(mn, axis=1, keepdims=True)+1e-12; h["v"] = h["v"]-mn[iv]*mx[iv][:, None]; print("tucked", int((tk > .001).sum()), "of", len(tk)); put("head_cut", **h)
# ears: one step of smooth subdivision, so that rim and lobe are round against the light
c = np.array([h["v"][q].mean(0) for q in h["f"]]); inn = (np.abs(c[:, 0]) > .0712) & (c[:, 2] > 1.535) & (c[:, 2] < 1.645) & (c[:, 1] > -.07) & (c[:, 1] < .012); inn &= np.abs(c[:, 0]) > np.sort(np.abs(c[inn, 0]))[-170]; import hairline; inn |= (hairline.KK["hair"] == "shaved") & (c[:, 2] > 1.632); V0 = h["v"]; n0 = len(V0); rows_ = [{i: 1.} for i in range(n0)]; ef = {}
def mix(*l):
    o = {}
    for w, r_ in l:
        for i, x in r_.items(): o[i] = o.get(i, 0)+w*x
    return o
def new(r_): rows_.append(r_); return len(rows_)-1
key = lambda a, b: (min(a, b), max(a, b)); ctr, em, vf, ve, fixr = {}, {}, {}, {}, {}
for k, q in enumerate(h["f"]):
    if inn[k]: ctr[k] = new({i: 1/len(q) for i in q})
    for a, b in zip(q, q[1:]+q[:1]): ef.setdefault(key(a, b), []).append(k)
    for i in q: vf.setdefault(i, []).append(k)
for (a, b), l in ef.items():
    ve.setdefault(a, []).append((a, b)); ve.setdefault(b, []).append((a, b))
    if any(inn[k] for k in l): em[(a, b)] = new(mix((.25, {a: 1.}), (.25, {b: 1.}), (.25, rows_[ctr[l[0]]]), (.25, rows_[ctr[l[1]]])) if len(l) == 2 and inn[l[0]] and inn[l[1]] else {a: .5, b: .5})
for i, l in vf.items():
    if all(inn[k] for k in l) and all(len(ef[e]) == 2 for e in ve[i]): m = len(l); fixr[i] = mix(((m-3)/m, {i: 1.}), *[(1/m/m, rows_[ctr[k]]) for k in l], *[(2/m/m, {e[0]: .5, e[1]: .5}) for e in ve[i]])
for i, r_ in fixr.items(): rows_[i] = r_
F3, U3, M3 = [], [], []
for k, q in enumerate(h["f"]):
    u = [np.asarray(t, float) for t in h["uv"][k]]; m = len(q); md = [tuple((u[j]+u[(j+1) % m])/2) for j in range(m)]; ee = [em.get(key(q[j], q[(j+1) % m])) for j in range(m)]
    if inn[k]:
        for j in range(m): F3.append([q[j], ee[j], ctr[k], ee[j-1]]); U3.append([tuple(u[j]), md[j], tuple(np.mean(u, 0)), md[j-1]]); M3.append(h["mat"][k])
    else:
        fq, uq = [], []
        for j in range(m):
            fq.append(q[j]); uq.append(tuple(u[j]))
            if ee[j] is not None: fq.append(ee[j]); uq.append(md[j])
        r0 = next((x for x, y_ in enumerate(fq) if y_ not in q), 0); fq, uq = fq[r0:]+fq[:r0], uq[r0:]+uq[:r0]      # a fan from an edge's middle point has no flat triangles
        F3.append(fq); U3.append(uq); M3.append(h["mat"][k])
from scipy.sparse import csr_matrix; ri = np.concatenate([[i]*len(r_) for i, r_ in enumerate(rows_)]); ci = np.concatenate([list(r_) for r_ in rows_]).astype(int); X_ = csr_matrix((np.concatenate([list(r_.values()) for r_ in rows_]), (ri, ci)), shape=(len(rows_), n0)); nn_ = np.full((len(rows_), 3), np.nan); nn_[:n0] = h["n"]; nn_[list(fixr)] = np.nan
print("ear faces", int(inn.sum()), "moved mm max", (np.linalg.norm((X_@V0)[:n0]-V0, axis=1).max()*1000).round(2)); put("head_cut", v=X_@V0, f=F3, uv=U3, mat=M3, n=nn_, c=np.ones((len(rows_), 4)), W={b: X_@np.asarray(w) for b, w in h["W"].items()}, morph={k: X_@m for k, m in h["morph"].items()})
d = get("limbs"); V = np.asarray(d["v"], float)
if "cast" in SRC:      # skin folded over itself in the crook of the thumb shows as a black fleck when the hand opens: smoothed out
    _, iv = np.unique(np.round(V, 6), axis=0, return_inverse=True); iv = iv.reshape(-1); nu = iv.max()+1; U = np.zeros((nu, 3)); U[iv] = V; ft = np.array([(q[0], q[k], q[k+1]) for q in d["f"] for k in range(1, len(q)-1)]); ft = iv[ft]; ed = np.unique(np.sort(np.concatenate([ft[:, [0, 1]], ft[:, [1, 2]], ft[:, [2, 0]]]), 1), axis=0); ed = ed[ed[:, 0] != ed[:, 1]]; dg = np.bincount(ed.ravel(), minlength=nu); hd = np.zeros(nu); hd[iv] = sum(np.asarray(w) for b, w in d["W"].items() if b.split("_")[0] in ("hand", "thumb", "index", "middle", "ring", "pinky")); mem = np.zeros(nu)
    def nb(q): o = np.zeros((nu,)+q.shape[1:]); np.add.at(o, ed[:, 0], q[ed[:, 1]]); np.add.at(o, ed[:, 1], q[ed[:, 0]]); return o/np.maximum(dg, 1).reshape((-1,)+(1,)*(q.ndim-1))
    for it in range(30):
        fn = np.cross(U[ft[:, 1]]-U[ft[:, 0]], U[ft[:, 2]]-U[ft[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True)+1e-15; vn_ = np.zeros((nu, 3)); [np.add.at(vn_, ft[:, k], fn) for k in range(3)]; vn_ = nb(vn_)+vn_*.3; vn_ /= np.linalg.norm(vn_, axis=1, keepdims=True)+1e-12; bad = np.zeros(nu); [np.maximum.at(bad, ft[:, k], ((fn*vn_[ft[:, k]]).sum(1) < .05).astype(float)) for k in range(3)]; bad *= hd > .7; mem = np.maximum(mem*.9, bad); w = np.minimum(1, mem+nb(mem)*1.5)*(hd > .5); U = U+(nb(U)-U)*(.6*w)[:, None]
        if it == 0: print("folded hand skin", int(bad.sum()), end=" ")
    print("left", int(bad.sum()), "moved mm %.1f" % (np.linalg.norm(U[iv]-V, axis=1).max()*1000)); mv = np.linalg.norm(U[iv]-V, axis=1) > 1e-5; V = U[iv]; d["v"] = V; d["n"] = np.asarray(d["n"], float).copy(); d["n"][mv] = np.nan
c = np.array([V[f].mean(0) for f in d["f"]]); leg = (c[:, 2] < .72) & (np.abs(c[:, 0]) < .235); up = np.where(c[:, 0] > 0, np.interp(np.abs(c[:, 0]), [0, 1], [sl[1][:, 2].min()]*2), sl[-1][:, 2].min()); keep = np.where(leg, c[:, 2] < hem[:, 2].max()+.08, c[:, 2] < (up+.15 if (os.environ.get("WHO", "steward") == "steward" and not os.environ.get("HOUSE")) else 1.40)); f3 = np.array([(f[0], f[1], f[2]) for f in d["f"]]); fn = np.cross(V[f3[:, 1]]-V[f3[:, 0]], V[f3[:, 2]]-V[f3[:, 0]]); nl = np.zeros_like(V); [np.add.at(nl, f3[:, k], fn) for k in range(3)]; nl /= np.linalg.norm(nl, axis=1, keepdims=True)+1e-12
# thighs under the skirt and arms inside the sleeves are slimmed: nobody sees it, and it keeps them off the cloth
arm_ = V[:, 2] > .95; lowest = np.where(V[:, 0] > 0, sl[1][:, 2].min(), sl[-1][:, 2].min()); hd_ = sum(np.asarray(w) for b, w in d["W"].items() if b.split("_")[0] in ("lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")); th = (V[:, 2] < .95) & (np.abs(V[:, 0]) < .235) & (hd_ < .05 if np.ndim(hd_) else True); slim = np.where(arm_, (.013 if (os.environ.get("WHO", "steward") == "steward" and not os.environ.get("HOUSE")) else .006)*smooth((V[:, 2]-lowest+.005)/.05), np.where(th, .013*smooth((V[:, 2]-.455)/.060), 0)); d["v"] = V-nl*slim[:, None]; print("slimmed", int((slim > .001).sum())); save(d, keep, "limbs_cut")
