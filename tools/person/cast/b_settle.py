"""b_settle.py [clip ...]: plays the clips and asks of every hidden skin point whether cloth still lies in front of it (a ray along the skin normal). Where not, the hidden skin is slimmed first (nobody sees it);
what is left is taken out of the cloth, which is let out there. Corrects parts limbs_cut, head_cut and tunic in place."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; from play import *; import tunic
LAID = os.path.exists(os.path.join(os.environ.get("PERSON_SRC") or "", "clothF_6.npz"))      # cloth laid down anew by lay.py: it stays where it lies above the belt, the skin under it gives way
tu = get("tunic"); Wt = wm(tu); base = tu.get("base", len(tu["v"])); v0 = np.asarray(tu["v"], float).copy(); tt = tri(tu); tt = tt[(tt < base).all(1)]; hem = v0[:base][:, 2].min(); ZB = garb.get(who)["Z_BELT"]; vc = v0.copy(); L = []; tl = tt.tolist(); rest = BVHTree.FromPolygons(v0.tolist(), tl)
for name, cap in (("limbs_cut", .024), ("head_cut", .020 if LAID else .012)):
    d = get(name); v = np.asarray(d["v"], float); W = wm(d); t = tri(d); inv = same(v); n = normals(v, t, inv); fam_ = lambda *a: W[:, [i for b, i in ix.items() if b.split("_")[0] in a]].sum(1); hand = fam_("lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb") > .6; hid = np.array([rest.ray_cast(Vector(a)-Vector(b)*.004, Vector(b), .16 if tunic.LEN < 1.2 else .30)[0] is not None for a, b in zip(v, n)]) & ~hand; hid &= v[:, 2] < 1.47
    if name == "limbs_cut": hid &= (v[:, 2] > hem+.004) | (fam_("thigh", "calf", "foot", "ball") < .5)
    knee = (fam_("thigh", "calf") > .5) & (v[:, 2] > hem-.13) & ~hid if name == "limbs_cut" and tunic.LEN < 1.2 and who != "steward" else np.zeros(len(v), bool)      # bare when standing; with the knee bent it comes under the skirt and must not press through
    L.append(dict(name=name, d=d, v=v, W=W, t=t, inv=inv, n=n, m=np.where(hid | knee)[0], knee=knee, cap=cap, need=np.zeros(len(v))))
def play(collect):
    out = {}; push = np.zeros(base); lost = 0
    for f in range(NF):
        tree = BVHTree.FromPolygons(pose(vc, Wt, f).tolist(), tl)
        for q in L:
            m = q["m"]; p = pose(q["v"][m], q["W"][m], f); nn = np.einsum('vb,bij,vj->vi', q["W"][m], R[f], q["n"][m]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-12; h, ti = probe(tree, p, nn, .04); q["need"][m] = np.maximum(q["need"][m], h) if collect else q["need"][m]; bad = h > GAP; k_ = (lab[f], q["name"]); a = out.get(k_, (0, 0)); out[k_] = (max(a[0], round(float((h[bad]-GAP).max(initial=0))*1000)), max(a[1], int(bad.sum())))
            if bad.any() and not collect: [np.maximum.at(push, tt[ti[bad], j], h[bad]) for j in range(3)]
    return out, push
o, _ = play(True); print("BEFORE  worst mm, points at once:", {k_[0]+"/"+k_[1][:4]: v for k_, v in o.items()})
for q in L:
    q["need"][q["knee"]] = 0; sm = smoother(q["t"], len(q["v"])); cap_ = q["cap"]*(np.where(q["v"][:, 2] > .95, np.interp(q["v"][:, 2], [1.14, 1.27], [.9, 1.5] if LAID else [.5, 1.15]), 1) if q["name"] == "limbs_cut" and (who != "steward" or os.environ.get("HOUSE")) else 1); s_ = np.minimum(q["need"]*1.05, cap_); hidf = np.zeros(len(s_)); hidf[q["m"]] = 1; hidf[q["knee"]] = 0
    for _ in range(4): s_ = np.maximum(s_, sm(spread(s_, q["inv"]))*.96)
    s_ = sm(s_); s_ *= np.where(hidf > 0, 1, .3)
    if q["name"] == "limbs_cut": s_ *= np.where(q["v"][:, 2] < .95, np.interp(q["v"][:, 2], [hem-.03, hem+.03], [0, 1]), 1)
    s_ = spread(np.minimum(s_, cap_), q["inv"]); q["v"] = q["v"]-q["n"]*s_[:, None]; q["d"]["v"] = q["v"]; put(q["name"], **q["d"]); print(q["name"], "slimmed", int((s_ > .001).sum()), "points, most %.0f mm" % (s_.max()*1000))
best = (1e9, vc.copy(), np.zeros(base)); ci = same(v0[:base]); cn = normals(v0[:base], tt, ci); cs = smoother(tt, base); tot = np.zeros(base)
for rep in range(4):
    o, push = play(False); print("ROUND", rep, {k_[0]+"/"+k_[1][:4]: v for k_, v in o.items() if v[1]})
    sc = sum(v[1]*(.4 if k_[0] in ("lie_down", "get_on", "sleep") else 1) for k_, v in o.items())      # letting the cloth out must help on the whole, or it is taken back
    if sc < best[0]: best = (sc, vc.copy(), tot.copy())
    if rep == 3 or push.max() == 0 or sc > best[0]*1.25: break
    for _ in range(5): push = np.maximum(push, cs(spread(push, ci))*.95)
    push = cs(cs(push)); push = np.minimum(spread(push, ci), np.maximum((.028 if who == "steward" and not os.environ.get("HOUSE") else np.where(v0[:base][:, 2] > ZB, float(os.environ.get("LETOUT", .004 if LAID else .014)), .028))-tot, 0)); tot += push; vc[:base] += cn*push[:, None]
_, vc, tot = best; print("KEPT score %.0f" % best[0]); from mathutils.kdtree import KDTree; kd = KDTree(base); [kd.insert(Vector(p), i) for i, p in enumerate(v0[:base])]; kd.balance(); dv = vc[:base]-v0[:base]; vc[base:] = v0[base:]+dv[[kd.find(Vector(p))[1] for p in v0[base:]]] if base < len(v0) else vc[base:]; tu["v"] = vc; put("tunic", **tu); print("cloth let out at", int((tot > .001).sum()), "points, most %.0f mm" % (tot.max()*1000))
