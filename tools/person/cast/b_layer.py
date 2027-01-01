"""b_layer.py: outer layers (apron, cloak, upper dress) over inner ones: wherever the inner layer would come through in some clip, the outer one is let out. Which pairs: cast.CAST[id]["layers"] = [(inner, outer, most)]"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; from play import *; from mathutils.kdtree import KDTree; import tunic
seen = set()
# "skip": points of the garment the outer layer lies under (the blouse over an apron); "pin": how far each point of the outer layer may be let out
for inner, outer, most, *tuck in cast.CAST[who].get("layers", [])+([] if who == "steward" and not os.environ.get("HOUSE") else [("limbs_cut", "wool" if tunic.GB.get("mail") else "tunic", 0, .03)]):
    for n_ in {inner, outer}-seen:      # run again: back to what it was before any layer pressed on it
        d_ = get(n_)
        if "v_pre" in d_: d_["v"] = d_.pop("v_pre"); put(n_, **d_)
    I_, O = get(inner), get(outer); I_['v'] = I_['v'] if inner in seen else I_.get('v_pre', I_['v']); O['v'] = O['v'] if outer in seen else O.get('v_pre', O['v']); I_.pop('v_pre', None) if inner not in seen else None; O.pop('v_pre', None) if outer not in seen else None; vpre = np.array(O.get('v_pre', O['v']), float); seen |= {inner, outer}; vi, wi, ti = np.asarray(I_["v"], float), wm(I_), tri(I_); bi = I_.get("base", len(vi)); ti = ti[(ti < bi).all(1)]; ni = normals(vi, ti, same(vi)); ni_all = ni; vo, wo, to = np.asarray(O["v"], float), wm(O), tri(O); io = same(vo); no = normals(vo, to, io); nb = O.get("base", len(vo)); tb = to[(to < nb).all(1)]; tl = tb.tolist(); no_ = normals(vo, tb, io); rest = BVHTree.FromPolygons(vo.tolist(), tl); hits = [(rest.ray_cast(Vector(a)-Vector(b)*.004, Vector(b), .10), Vector(b)) for a, b in zip(vi[:bi], ni[:bi])]; hid = np.array([h_[0] is not None and (outer != "mail" or h_[1].dot(b) > 0) for h_, b in hits])      # a sleeve beside the ribs faces the mail from outside: it is not under it
    m = np.where(hid)[0]; m = m[~np.asarray(I_["free"])[m]] if "free" in I_ and outer == "mail" else m; m = m[~np.asarray(O["skip"])[m]] if "skip" in O and inner == "tunic" else m; m = m[~O["hides"][m]] if "hides" in O and inner == "tunic" else m[sum(np.asarray(w)[m] for b_, w in I_["W"].items() if b_.split("_")[0] in ("hand", "thumb", "index", "middle", "ring", "pinky", "lowerarm")) < .2] if "hides" in O else m; sm = smoother(to, len(vo)); tot = np.zeros(len(vo)); v = vo.copy()
    for rep in range(5 if most > 0 else 0):
        push = np.zeros(len(vo)); worst, cnt = 0, 0
        for f in range(NF):
            tree = BVHTree.FromPolygons(pose(v, wo, f).tolist(), tl); p = pose(vi[m], wi[m], f); nn = np.einsum('vb,bij,vj->vi', wi[m], R[f], ni[m]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-12; h, k_ = probe(tree, p, nn, .035); b = h > 0; worst = max(worst, (h-GAP).max(initial=0)); cnt = max(cnt, int((h > GAP).sum())); [np.maximum.at(push, tb[k_[b], j], h[b]) for j in range(3)]
        print("LAYER", inner, "under", outer, "round", rep, "through mm %.0f points %d" % (worst*1000, cnt))
        if rep == 4 or cnt == 0: break
        for _ in range(4): push = np.maximum(push, sm(spread(push, io))*.96)
        push = sm(push); push = np.minimum(spread(push, io), most-tot)*np.asarray(O.get("pin", 1.)); tot += push; v = vo+no_*tot[:, None]
    if tuck:      # what still comes through is taken in on the inner side instead, where nobody sees it
        ii = same(vi); si = smoother(tri(I_), len(vi)); ins = np.zeros(len(vi)); vi0 = vi.copy()
        inside = np.zeros(len(vi)); inside[m] = 1; bare = sum((np.asarray(w) for b_, w in I_["W"].items() if b_.split("_")[0] in ("hand", "thumb", "index", "middle", "ring", "pinky", "lowerarm", "foot", "ball")+(("thigh", "calf") if tunic.LEN < 1.2 and outer != "wool" else ())), np.zeros(len(vi))); inside *= np.clip(1-bare/.25, 0, 1) if inner != "tunic" else 1      # hands beside the skirt are not under it
        if "grid" in O: gu, gv = O["grid"]; gi = np.arange((gu+1)*(gv+1)).reshape(gu+1, gv+1); rims = ((np.r_[gi[0], gi[-1], gi[:, 0]], .035, .05), (gi[:, -1], .008, .025))
        else: e_ = np.sort(io[np.concatenate([tb[:, [0, 1]], tb[:, [1, 2]], tb[:, [2, 0]]])], 1); u_, c_ = np.unique(e_, axis=0, return_counts=True); rims = ((np.where(np.isin(io[:nb], u_[c_ == 1]))[0], *((.004, .022) if "hides" in O or outer == "mail" else (.010, .03) if outer == "wool" else (.05, .05))),)      # the skirt beside an apron's edge may give way: it is the same cloth on both sides
        for rk, e0, e1 in rims:      # nothing near the opening, where it would be seen; the hem of a cloak hides more
            kr = KDTree(len(rk)); [kr.insert(Vector(vo[i]), a_) for a_, i in enumerate(rk)]; kr.balance(); inside = np.minimum(inside, np.clip((np.array([kr.find(Vector(p_))[2] for p_ in vi])-e0)/e1, 0, 1))
        inside = spread(inside, ii)
        for rep in range(4):
            q = np.zeros(len(vi)); cnt = 0
            for f in range(NF):
                tree = BVHTree.FromPolygons(pose(v, wo, f).tolist(), tl); p = pose(vi[m], wi[m], f); nn = np.einsum('vb,bij,vj->vi', wi[m], R[f], ni[m]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-12; h, k_ = probe(tree, p, nn, .045); q[m] = np.maximum(q[m], np.where(h > 0, h+.002, 0)); cnt = max(cnt, int((h > 0).sum()))
            print("TUCK", inner, "under", outer, "round", rep, "points", cnt)
            if cnt == 0: break
            for _ in range(3): q = np.maximum(q, si(spread(q, ii))*.93)
            ins = np.minimum(ins+spread(q, ii)*inside, tuck[0]*inside); vi = vi0-ni_all*ins[:, None]
        I_.setdefault("v_pre", vi0); I_["v"] = vi; put(inner, **I_)
        if most == 0: continue
    kd = KDTree(nb); [kd.insert(Vector(p), i) for i, p in enumerate(vo[:nb])]; kd.balance(); d = v[:nb]-vo[:nb]; out = v.copy(); out[nb:] = vo[nb:]+np.array([d[kd.find(Vector(p))[1]] for p in vo[nb:]]).reshape(-1, 3); O["v_pre"] = vpre; O["v"] = out; put(outer, **O)
for n_ in {l[1] for l in cast.CAST[who].get("layers", [])}:      # what an apron hides for good is not drawn (and cannot come through)
    O = get(n_)
    if "hides" in O:
        T_ = get("tunic"); h_ = np.asarray(O["hides"]); keep = [not all(h_[i] for i in f) for f in T_["f"]]; print("HIDDEN", len(keep)-sum(keep), "faces of the skirt under", n_)
        for k in ("f", "uv", "mat"): T_[k] = [x for x, y in zip(T_[k], keep) if y]
        put("tunic", **T_)
