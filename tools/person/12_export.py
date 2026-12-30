"""Assemble sources/person/build/person.glb (or person_far.glb with arg far) and person.json. Plain python; pack.mjs then compresses."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from anim import *; from partlib import get, D as PD; from gltf import *
FAR = "far" in sys.argv; s = S(); OUT = os.path.join(SRC, "build"); PUB = os.path.join(HERE, "../../sources/proof/person_stage2"); T = lambda n: os.path.join(SRC, "tex", n+".png"); cb = np.load(os.path.join(SRC, "clothbones.npz")); CN = [str(n) for n in cb["names"]]; JN = [str(n) for n in s.names]+CN; NJ = len(JN); H = np.concatenate([s.H, cb["H"]]); H[0] = 0; par = np.r_[s.par, np.full(len(CN), s.ix["pelvis"])]; g = G()
# ---- joints: rest rotation is identity everywhere, so every bone's own axes are the model's (+X his left, +Y up, +Z forward)
for i, n in enumerate(JN): p = par[i]; g.j["nodes"].append(dict(name=n, translation=[float(x) for x in ax(H[i]-(H[p] if p >= 0 else 0))]))
for i in range(NJ): ch = [j for j in range(NJ) if par[j] == i]; ch and g.j["nodes"][i].update(children=ch)
ibm = np.tile(np.eye(4), (NJ, 1, 1)); ibm[:, :3, 3] = -ax(H); g.j["skins"] = [dict(joints=list(range(NJ)), skeleton=0, inverseBindMatrices=g.acc(ibm.transpose(0, 2, 1).reshape(-1, 16), "MAT4"), name="steward")]
stats = {}
def vnormal(v, f3): q = np.cross(v[f3[:, 1]]-v[f3[:, 0]], v[f3[:, 2]]-v[f3[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f3[:, k], q) for k in range(3)]; return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-12)
def prim(parts, mat, names, material, uvf=None):
    P, N, UV, J, W, IDX = [[] for _ in range(6)]; k = 0; MP = [[] for _ in names]; MN = [[] for _ in names]
    for d in parts:
        v = np.asarray(d["v"], float); f3, uv3 = [], []
        for q, u, m in zip(d["f"], d["uv"], d["mat"]):
            if mat is not None and m not in mat: continue
            for i in range(1, len(q)-1): f3.append((q[0], q[i], q[i+1])); uv3.append((u[0], u[i], u[i+1]))
        if not f3: continue
        allf = np.array([(q[0], q[i], q[i+1]) for q in d["f"] for i in range(1, len(q)-1)]); vn = vnormal(v, allf); fin = np.isfinite(d["n"]); n = np.where(fin, d["n"], vn); f3 = np.array(f3); uv3 = np.array(uv3, float); uv3 = uv3 if uvf is None else uvf(d, uv3); w = np.zeros((len(v), NJ))
        for b, x in d["W"].items(): w[:, JN.index(b)] += x
        t = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, t, 1); tw /= tw.sum(1, keepdims=True); t[tw < 1e-3] = 0; key = np.concatenate([f3.reshape(-1, 1), np.round(uv3.reshape(-1, 2)*65536)], 1); u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = f3.reshape(-1)[first]; inv = inv.reshape(-1)
        P.append(v[vi]); N.append(n[vi]); UV.append(uv3.reshape(-1, 2)[first]); J.append(t[vi]); W.append(tw[vi]); IDX.append(inv+k); k += len(vi)
        for a, nm in enumerate(names): dv = (d["morph"] or {}).get(nm); dv = np.zeros_like(v) if dv is None else dv; MP[a].append(dv[vi]); MN[a].append(np.where(fin, 0, vnormal(v+dv, allf)-vn)[vi])
    cat = np.concatenate; P, N, UV, J, W, IDX = map(cat, (P, N, UV, J, W, IDX)); q = np.round(W*255).astype(int); q[:, 0] += 255-q.sum(1); UV = np.stack([UV[:, 0], 1-UV[:, 1]], 1); V_ = 34962
    a = dict(POSITION=g.acc(ax(P), "VEC3", mm=True, target=V_), NORMAL=g.acc(ax(N), "VEC3", target=V_), TEXCOORD_0=g.acc(UV, "VEC2", target=V_), JOINTS_0=g.acc(J, "VEC4", np.uint8, V_), WEIGHTS_0=g.acc(q, "VEC4", np.uint8, V_, norm=True)); d = dict(attributes=a, indices=g.acc(IDX, "SCALAR", np.uint16 if k < 65536 else np.uint32, 34963), material=material)
    if names: d["targets"] = [dict(POSITION=g.acc(ax(cat(MP[i])), "VEC3", mm=True, target=V_), NORMAL=g.acc(ax(cat(MN[i])), "VEC3", target=V_)) for i in range(len(names))]
    mn = g.j["materials"][material]["name"]; stats[mn] = stats.get(mn, 0)+len(IDX)//3; return d
def mesh(name, prims, morphs=()):
    m = dict(name=name, primitives=prims)
    if morphs: m["extras"] = dict(targetNames=list(morphs)); m["weights"] = [0]*len(morphs)
    g.j["meshes"].append(m); g.j["nodes"].append(dict(name=name, mesh=len(g.j["meshes"])-1, skin=0)); return len(g.j["nodes"])-1
tex = lambda i, **k: dict(index=i, **k); has = lambda n: os.path.exists(T(n)); part = lambda *n: get(next(q for q in n if os.path.exists(os.path.join(PD, q+".pkl"))))
def orm(name, n=1024):      # occlusion, roughness, metal
    r = Image.open(T(name+"_rough")).convert("L").resize((n, n), Image.LANCZOS); a = np.asarray(Image.open(T(name+"_ao")).convert("L").resize((n, n), Image.LANCZOS)).astype(float)/255 if has(name+"_ao") else np.ones((n, n)); lo = .35 if "limbs" in name else .15; return (name+"_orm", Image.merge("RGB", (Image.fromarray(((lo+(1-lo)*a)*255).astype(np.uint8)), r, Image.new("L", (n, n), 0))))
MORPH = ["blink", "brow", "mouth"]; roots = [0]; pbr = lambda c, o=None, metal=0., rough=.5: dict(baseColorTexture=tex(c), metallicFactor=metal, roughnessFactor=1. if o is not None else rough, **({} if o is None else dict(metallicRoughnessTexture=tex(o))))
if not FAR:
    I = g.image; o1, o2 = I(orm("skin_head")), I(orm("skin_limbs")); mh = g.material("skin_head", pbrMetallicRoughness=pbr(I(T("skin_head_color")), o1), normalTexture=tex(I(T("skin_head_normal"))), occlusionTexture=tex(o1)); ml = g.material("skin_limbs", pbrMetallicRoughness=pbr(I(T("skin_limbs_color")), o2), normalTexture=tex(I(T("skin_limbs_normal"))), occlusionTexture=tex(o2))
    er = Image.open(T("eyes_rough")).convert("L").resize((512, 512), Image.LANCZOS); me = g.material("eyes", pbrMetallicRoughness=pbr(I(T("eyes_color")), I(("eyes_orm", Image.merge("RGB", (Image.new("L", er.size, 255), er, Image.new("L", er.size, 0)))))))
    ms = g.material("eye_shadow", pbrMetallicRoughness=pbr(I(T("eye_shadow")), rough=1.), alphaMode="BLEND"); hm = g.material("hair", pbrMetallicRoughness=pbr(I(T("hair_color")), rough=.52), alphaMode="MASK", alphaCutoff=.33, doubleSided=True)
    go = I(T("tunic_orm"), (1024, 680)); mc = g.material("cloth", pbrMetallicRoughness=pbr(I(T("tunic_color")), go), normalTexture=tex(I(T("tunic_normal"))), occlusionTexture=tex(go), doubleSided=True, extensions=dict(KHR_materials_sheen=dict(sheenColorFactor=[.10, .088, .066], sheenRoughnessFactor=.55)))
    lo = I(T("leather_orm"), (512, 512)); mle = g.material("leather", pbrMetallicRoughness=pbr(I(T("leather_color")), lo, 1.), normalTexture=tex(I(T("leather_normal"), (512, 512)))); fd = get("face_detail")
    roots += [mesh("Face", [prim([part("head_cut", "head")], None, MORPH, mh), prim([fd], ["eyes"], MORPH, me), prim([fd], ["eye_shadow"], MORPH, ms), prim([fd], ["hair"], MORPH, hm)], MORPH), mesh("Eyeballs", [prim([get("eyeballs")], None, [], me)]), mesh("Hair", [prim([get("hair")], None, [], hm)]), mesh("Limbs", [prim([part("limbs_lo", "limbs")], None, [], ml)]), mesh("Tunic", [prim([get("tunic")], None, [], mc)]), mesh("Leather", [prim([get("belt"), get("sandals")], None, [], mle)])]
else:      # one 1024 set: head, limbs, cloth, hair and leather share a sheet
    BOX = dict(skin_head=(0, 0, 512, 512), skin_limbs=(512, 0, 384, 384), eyes=(896, 0, 128, 128), leather=(896, 128, 128, 128), hair=(896, 256, 128, 128), cloth=(0, 512, 768, 512)); A = {k: Image.new("RGB", (1024, 1024), c) for k, c in dict(color=(150, 120, 95), normal=(128, 128, 255), orm=(255, 200, 0)).items()}; res = lambda im, b: im.convert("RGB").resize((b[2], b[3]), Image.LANCZOS)
    for n, b in BOX.items():
        k = "tunic" if n == "cloth" else n
        if n == "hair":
            r_ = np.random.default_rng(1); q = r_.normal(0, 1, (b[3], b[2])); q = (q+np.roll(q, 1, 0)+np.roll(q, 2, 0)+np.roll(q, 3, 0))/2; q = np.clip(np.array([66, 57, 50])+q[..., None]*np.array([17, 16, 15]), 0, 255).astype(np.uint8); A["color"].paste(Image.fromarray(q), b[:2]); A["orm"].paste(Image.new("RGB", (b[2], b[3]), (235, 175, 0)), b[:2]); continue
        A["color"].paste(res(Image.open(T(k+"_color")), b), b[:2]); has(k+"_normal") and A["normal"].paste(res(Image.open(T(k+"_normal")), b), b[:2]); o = orm(n)[1] if n.startswith("skin") else Image.open(T(k+"_orm")) if has(k+"_orm") else Image.new("RGB", (8, 8), (255, 40, 0)); A["orm"].paste(res(o, b), b[:2])
    def uvf(d, uv3):
        o = np.zeros_like(uv3)
        for i, m in enumerate([m for q, m in zip(d["f"], d["mat"]) for _ in range(len(q)-2)]): x, y, w, h = BOX[m]; u = uv3[i]; u = u-np.array([np.floor(u[:, 0].mean()), 0]) if m == "leather" else u; u = np.clip(u, .004, .996); o[i] = np.stack([(x+u[:, 0]*w)/1024, 1-(y+(1-u[:, 1])*h)/1024], 1)
        return o
    oi = g.image(("far_orm", A["orm"].resize((512, 512), Image.LANCZOS))); m = g.material("person_far", pbrMetallicRoughness=pbr(g.image(("far_color", A["color"])), oi, 1.), normalTexture=tex(g.image(("far_normal", A["normal"]))), occlusionTexture=tex(oi), doubleSided=True); [A[k].save(T("far_"+k)) for k in A]
    roots += [mesh("Person_far", [prim([get(n+"_far") for n in ("head", "eyeballs", "hair", "limbs", "tunic", "leather")], None, [], m, uvf)])]
g.j["nodes"].append(dict(name="Steward", children=roots)); g.j["scenes"][0]["nodes"] = [len(g.j["nodes"])-1]
# ---- clips. The villa's simulation turns the root itself (smoothstep over the clip), so that same yaw is taken out here and planted feet stay put in the room
info = {}; STEP = dict(idle=4 if FAR else 2, walk=1, turn_left=1, turn_right=1); post = {}
for n in ("idle", "walk", "turn_left", "turn_right"):
    c = np.load(os.path.join(SRC, "clips", n+".npz")); R, t = c["R"].copy(), c["t"]; loop = bool(c["loop"]); P, _ = s.fk(R, t); P[:, 0] = 0; R[:, 0] = np.eye(3); cR, cT = cb[n+"_R"], cb[n+"_T"]; R = np.concatenate([R, cR], 1); P = np.concatenate([P, np.einsum('fjab,jb->fja', cR, cb["H"])+cT], 1); F = len(R)
    if "yaw" in c.files and np.abs(c["yaw"]).max() > 1: U = np.stack([axang((0, 0, 1), -y) for y in c["yaw"]]); R[:, 1:] = np.einsum('fij,fbjk->fbik', U, R[:, 1:]); P = np.einsum('fij,fbj->fbi', U, P)
    if n != "idle":      # forearms swing a few degrees wider than recorded, so that the hands pass outside the skirt; the turns start and end as in idle
        amt = float(os.environ.get("WIDE", 7))*(np.ones(F) if n == "walk" else np.sin(np.pi*np.arange(F)/(F-1))**.6); d_ = -R[:, JN.index("pelvis")][:, :, 1]; hd = np.degrees(np.arctan2(d_[:, 0], -d_[:, 1]))
        for sd, sg in (("l", -1), ("r", 1)):
            e = JN.index("lowerarm_"+sd); sub = [e]
            for i in range(e+1, len(s.names)): par[i] in sub and sub.append(i)
            Q_ = np.stack([axang((0, 0, 1), h_)@axang((0, 1, 0), sg*a_)@axang((0, 0, 1), -h_) for h_, a_ in zip(hd, amt)]); el = P[:, e].copy(); R[:, sub] = np.einsum('fij,fbjk->fbik', Q_, R[:, sub]); P[:, sub] = np.einsum('fij,fbj->fbi', Q_, P[:, sub]-el[:, None])+el[:, None]
    post[n] = (R, P); ks = np.arange(0, F, STEP[n]); ks = np.r_[ks, F] % F if loop else ks; tm = np.arange(len(ks))*STEP[n]/30.; ta = g.acc(tm[:, None], "SCALAR", mm=True); ch, sa = [], []
    def track(node, path, a, typ): sa.append(dict(input=ta, output=g.acc(a, typ), interpolation="LINEAR")); ch.append(dict(sampler=len(sa)-1, target=dict(node=node, path=path)))
    for i in range(1, NJ):
        p = par[i]; Rp = R[ks, p]; q = q_from(axR(np.einsum('fji,fjk->fik', Rp, R[ks, i])))
        for f in range(1, len(q)): q[f] *= np.sign(q[f]@q[f-1]) or 1
        track(i, "rotation", np.roll(q, -1, 1), "VEC4"); T_ = np.einsum('fji,fj->fi', Rp, P[ks, i]-P[ks, p])
        if JN[i] == "pelvis" or i >= len(s.names): track(i, "translation", ax(T_), "VEC3")
        else: assert np.abs(T_-(H[i]-H[p])).max() < 2e-3, (n, JN[i], np.abs(T_-(H[i]-H[p])).max())
    g.j["animations"].append(dict(name=n, channels=ch, samplers=sa)); info[n] = dict(seconds=round(float(tm[-1]), 4), loop=loop)
fn = "person_far.glb" if FAR else "person.glb"; g.save(os.path.join(OUT, fn)); print(fn, "raw %.1f MB" % (os.path.getsize(os.path.join(OUT, fn))/1e6), "tris", sum(stats.values()), stats, "joints", NJ, info)
if not FAR:
    np.savez(os.path.join(SRC, "posed.npz"), names=JN, H=H, **{n+"_"+k: v for n in post for k, v in zip("RP", post[n])})
    json.dump(dict(walkSpeed=round(float(np.load(os.path.join(SRC, "clips/walk.npz"))["speed"]), 4), bones=dict(hips="pelvis", spine="spine_03", neck="neck_01", head="head", leftEye="eye_l", rightEye="eye_r"), morphs=dict(blink="blink", brow="brow", mouth="mouth"), clips=info, height=1.71, eyeAxis=[0, 0, 1], eyeHeight=round(float(s.h("eye_l")[2]), 4), eyeLimitsDegrees=dict(side=32, up=18, down=20), axes="every bone rests unrotated: +X his left, +Y up, +Z forward", turn="the clip keeps the root still and faces +Z throughout; turn the root by 90 degrees with t*t*(3-2*t) over the clip and planted feet do not slide", cloth=dict(weave="/proof/person/weave.ktx2", note="tiling wool detail: rg = normal xy, b = tone (mean 0.62); sample at uv * [55.0, 36.56]")), open(os.path.join(PUB, "person.json"), "w"), indent=1)
