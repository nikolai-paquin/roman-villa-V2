"""Writes a person (no clips) or a clip file (no meshes) as raw glTF; pack_cast.mjs compresses them. Same joints, names and rest pose for everybody."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, json
from anim import *
try: from gltf import *
except ImportError: pass      # inside Blender only the joint maths is needed

FAMDIR = os.path.join(BASE, "family"); BUILD = os.path.join(BASE, "build", "house"); os.makedirs(BUILD, exist_ok=True); os.makedirs(FAMDIR, exist_ok=True)
def family(fam):
    """cloth bones of a garment family: names, rest positions, parents"""
    p = os.path.join(FAMDIR, fam+"_bones.npz"); z = np.load(p); return [str(n) for n in z["names"]], z["H"]
class Joints:
    def __init__(s, fam):
        s.s = k = S("skel.npz") if os.path.exists(os.path.join(SRC, "skel.npz")) else None; cn, ch = family(fam); s.body = [str(n) for n in k.names]; s.names = s.body+cn; s.n = len(s.names); s.H = np.concatenate([k.H, ch]); s.H[0] = 0; s.par = np.r_[k.par, np.full(len(cn), k.ix["pelvis"])].astype(int); s.nb = len(k.names)
    def nodes(s, g):
        for i, n in enumerate(s.names): p = s.par[i]; g.j["nodes"].append(dict(name=n, translation=[round(float(x), 6) for x in ax(s.H[i]-(s.H[p] if p >= 0 else 0))]))
        for i in range(s.n): ch = [j for j in range(s.n) if s.par[j] == i]; ch and g.j["nodes"][i].update(children=ch)
def vnormal(v, f3): q = np.cross(v[f3[:, 1]]-v[f3[:, 0]], v[f3[:, 2]]-v[f3[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f3[:, k], q) for k in range(3)]; return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-12)
class Person:
    def __init__(s, fam, name):
        s.g = G(); s.J = Joints(fam); s.J.nodes(s.g); H = s.J.H; ibm = np.tile(np.eye(4), (s.J.n, 1, 1)); ibm[:, :3, 3] = -ax(H); s.g.j["skins"] = [dict(joints=list(range(s.J.n)), skeleton=0, inverseBindMatrices=s.g.acc(ibm.transpose(0, 2, 1).reshape(-1, 16), "MAT4"), name=name)]; s.stats = {}; s.roots = [0]; s.name = name; s.fam = fam
    def prim(s, parts, material, names=(), mat=None, uvf=None):
        g = s.g; P, N, UV, J, W, IDX = [[] for _ in range(6)]; k = 0; MP = [[] for _ in names]; MN = [[] for _ in names]; ix = {n: i for i, n in enumerate(s.J.names)}
        for d in parts:
            v = np.asarray(d["v"], float); f3, uv3 = [], []
            for q, u, m in zip(d["f"], d["uv"], d["mat"]):
                if mat is not None and m not in mat: continue
                for i in range(1, len(q)-1): f3.append((q[0], q[i], q[i+1])); uv3.append((u[0], u[i], u[i+1]))
            if not f3: continue
            allf = np.array([(q[0], q[i], q[i+1]) for q in d["f"] for i in range(1, len(q)-1)]); vn = vnormal(v, allf); fin = np.isfinite(d["n"]); n = np.where(fin, d["n"], vn); f3 = np.array(f3); uv3 = np.array(uv3, float); uv3 = uv3 if uvf is None else uvf(d, uv3); w = np.zeros((len(v), s.J.n))
            for b, x in d["W"].items(): w[:, ix[b]] += x
            t = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, t, 1); tw /= np.maximum(tw.sum(1, keepdims=True), 1e-9); t[tw < 1e-3] = 0; key = np.concatenate([f3.reshape(-1, 1), np.round(uv3.reshape(-1, 2)*65536)], 1); u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = f3.reshape(-1)[first]; inv = inv.reshape(-1)
            P.append(v[vi]); N.append(n[vi]); UV.append(uv3.reshape(-1, 2)[first]); J.append(t[vi]); W.append(tw[vi]); IDX.append(inv+k); k += len(vi)
            for a, nm in enumerate(names): dv = (d["morph"] or {}).get(nm); dv = np.zeros_like(v) if dv is None else dv; MP[a].append(dv[vi]); MN[a].append((d["turn"][nm] if nm in d.get("turn", {}) else np.where(fin, 0, vnormal(v+dv, allf)-vn))[vi])      # turn: how given normals move with it
        cat = np.concatenate; P, N, UV, J, W, IDX = map(cat, (P, N, UV, J, W, IDX)); q = np.round(W*255).astype(int); q[:, 0] += 255-q.sum(1); UV = np.stack([UV[:, 0], 1-UV[:, 1]], 1); V_ = 34962; assert np.isfinite(P).all() and np.isfinite(N).all(), "holes in "+str(material)
        a = dict(POSITION=g.acc(ax(P), "VEC3", mm=True, target=V_), NORMAL=g.acc(ax(N), "VEC3", target=V_), TEXCOORD_0=g.acc(UV, "VEC2", target=V_), JOINTS_0=g.acc(J, "VEC4", np.uint8, V_), WEIGHTS_0=g.acc(q, "VEC4", np.uint8, V_, norm=True)); d = dict(attributes=a, indices=g.acc(IDX, "SCALAR", np.uint16 if k < 65536 else np.uint32, 34963), material=material)
        if names: d["targets"] = [dict(POSITION=g.acc(ax(cat(MP[i])), "VEC3", mm=True, target=V_), NORMAL=g.acc(ax(cat(MN[i])), "VEC3", target=V_)) for i in range(len(names))]
        mn = g.j["materials"][material]["name"]; s.stats[mn] = s.stats.get(mn, 0)+len(IDX)//3; return d
    def mesh(s, name, prims, morphs=()):
        g = s.g; m = dict(name=name, primitives=[p for p in prims if p])
        if morphs: m["extras"] = dict(targetNames=list(morphs)); m["weights"] = [0]*len(morphs)
        g.j["meshes"].append(m); g.j["nodes"].append(dict(name=name, mesh=len(g.j["meshes"])-1, skin=0)); s.roots.append(len(g.j["nodes"])-1)
    def save(s, clips=None):
        """clips: also writes test_<id>.glb with those clips inside, for the render checks"""
        g = s.g; g.j["nodes"].append(dict(name="Figure", children=s.roots)); g.j["scenes"][0]["nodes"] = [len(g.j["nodes"])-1]; f = os.path.join(BUILD, s.name+".glb"); g.save(f); print(s.name, "raw %.1f MB" % (os.path.getsize(f)/1e6), "tris", sum(s.stats.values()), s.stats, "joints", s.J.n)
        if clips: import copy; g.j["buffers"] = [{}]; g.j.setdefault("animations", []); add_clips(g, s.J, s.fam, clips); g.save(os.path.join(BUILD, "test_"+s.name+".glb"))
WIDE = 7.
def body_clip(k, n):
    """global rotations and joint positions of a clip with the simulation's own yaw taken out of the turns: (R, P, loop)"""
    c = np.load(os.path.join(BASE, "clips", n+".npz")); R, t = c["R"].copy(), c["t"]; P, _ = k.fk(R, t); return R, P, bool(c["loop"]), (c["yaw"] if "yaw" in c.files else np.zeros(len(R)))
def finish(k, n, R, P, yaw, names):
    """the same last touches the steward's own export makes: root still, yaw out, forearms a little wider in walk and turns"""
    par = k.par; P[:, 0] = 0; R[:, 0] = np.eye(3); F = len(R)
    if np.abs(yaw).max() > 1: U = np.stack([axang((0, 0, 1), -y) for y in yaw]); R[:, 1:] = np.einsum('fij,fbjk->fbik', U, R[:, 1:]); P = np.einsum('fij,fbj->fbi', U, P)
    if n in ("walk", "turn_left", "turn_right"):
        amt = WIDE*(np.ones(F) if n == "walk" else np.sin(np.pi*np.arange(F)/(F-1))**.6); d_ = -R[:, k.ix["pelvis"]][:, :, 1]; hd = np.degrees(np.arctan2(d_[:, 0], -d_[:, 1]))
        for sd, sg in (("l", -1), ("r", 1)):
            e = k.ix["lowerarm_"+sd]; sub = [e]
            for i in range(e+1, len(k.names)): par[i] in sub and sub.append(i)
            Q_ = np.stack([axang((0, 0, 1), h_)@axang((0, 1, 0), sg*a_)@axang((0, 0, 1), -h_) for h_, a_ in zip(hd, amt)]); el = P[:, e].copy(); R[:, sub] = np.einsum('fij,fbjk->fbik', Q_, R[:, sub]); P[:, sub] = np.einsum('fij,fbj->fbi', Q_, P[:, sub]-el[:, None])+el[:, None]
    return R, P
def write_clips(fam, clips):
    """clips_<fam>.glb: joints only, every clip with body and cloth tracks; constant tracks dropped, slow ones thinned"""
    g = G(); J = Joints(fam); J.nodes(g); g.j["nodes"].append(dict(name="Figure", children=[0])); g.j["scenes"][0]["nodes"] = [len(g.j["nodes"])-1]; info, kept = add_clips(g, J, fam, clips)
    f = os.path.join(BUILD, "clips_%s.glb" % fam); g.save(f); json.dump(info, open(os.path.join(BUILD, "clips_%s.json" % fam), "w")); print("clips", fam, "raw %.2f MB" % (os.path.getsize(f)/1e6), "tracks kept", kept, {k: v["seconds"] for k, v in info.items()}); return info
def add_clips(g, J, fam, clips):
    z = np.load(os.path.join(FAMDIR, fam+"_bones.npz")); info = {}; kept = [0, 0]
    for n in clips:
        R, P, loop, yaw = body_clip(J.s, n); cR, cT = z[n+"_R"], z[n+"_T"]; assert len(cR) == len(R), (n, len(cR), len(R)); R = np.concatenate([R, cR], 1); P = np.concatenate([P, np.einsum('fjab,jb->fja', cR, z["H"])+cT], 1); R, P = finish(J.s, n, R, P, yaw, J.names); F = len(R); ks = np.arange(F); ks = np.r_[ks, F] % F if loop else ks; tm = np.arange(len(ks))/30.; tas = {}; ch, sa = [], []
        def track(node, path, a, typ, step):
            i = np.arange(0, len(tm), step); i = i if i[-1] == len(tm)-1 else np.r_[i, len(tm)-1]
            if step not in tas: tas[step] = g.acc(tm[i][:, None], "SCALAR", mm=True)
            sa.append(dict(input=tas[step], output=g.acc(a[i], typ), interpolation="LINEAR")); ch.append(dict(sampler=len(sa)-1, target=dict(node=node, path=path)))
        def worst(a, step, rot):      # how far linear interpolation between kept keys strays: radians or metres
            i = np.arange(0, len(tm), step); i = i if i[-1] == len(tm)-1 else np.r_[i, len(tm)-1]; b = np.stack([np.interp(tm, tm[i], a[i, c]) for c in range(a.shape[1])], 1); b = b/np.linalg.norm(b, axis=1, keepdims=True) if rot else b; d = np.linalg.norm(a-b, axis=1).max(); return 2*d if rot else d
        up = json.load(open(os.path.join(BASE, "clips", "clips.json")))["clips"].get(n, {}); less = {J.names[i] for i in range(J.n) if (i < J.nb and J.names[i].endswith("_l") and J.names[i].split("_")[0] in ("clavicle", "upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")) or (i >= J.nb and J.H[i][2] >= 1.04 and J.H[i][0] > .17)} if "left arm" in up.get("without", []) else set(); up = up.get("layer") == "upper"; low = {"pelvis"} | {b for b in J.names if b.split("_")[0] in ("thigh", "calf", "foot", "ball")} | {J.names[i] for i in range(J.nb, J.n) if J.H[i][2] < 1.04}      # an upper-body clip leaves hips, legs and skirt to the clip under it
        for i in range(1, J.n):
            if up and J.names[i] in low or J.names[i] in less: continue
            p = J.par[i]; q = q_from(axR(np.einsum('fji,fjk->fik', R[ks, p], R[ks, i])))
            for f in range(1, len(q)): q[f] *= np.sign(q[f]@q[f-1]) or 1
            q = np.roll(q, -1, 1); T_ = ax(np.einsum('fji,fj->fi', R[ks, p], P[ks, i]-P[ks, p])); rest = ax(J.H[i]-J.H[p]); kept[1] += 1
            if np.abs(np.abs(q[:, 3])-1).max() > 1e-7: step = next(k for k in (6, 4, 3, 2, 1) if k == 1 or worst(q, k, True) < .0035); track(i, "rotation", q, "VEC4", step); kept[0] += 1
            if J.names[i] == "pelvis" or i >= J.nb: step = next(k for k in (6, 4, 3, 2, 1) if k == 1 or worst(T_, k, False) < .0008); track(i, "translation", T_, "VEC3", step)
            else: assert np.abs(T_-rest).max() < 2e-3, (n, J.names[i], np.abs(T_-rest).max())
        g.j["animations"].append(dict(name=n, channels=ch, samplers=sa)); info[n] = dict(seconds=round(float(tm[-1]), 4), loop=loop)
    return info, kept
