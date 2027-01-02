"""export.py <id>: parts + textures of one person -> sources/person/build/house/<id>.glb (no clips). PERSON_SRC must point at that person's folder (go.sh does it)."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from expo import *; from partlib import get, D as PD; import cast
who = sys.argv[1]; me_ = cast.CAST[who]; T = lambda n: os.path.join(SRC, "tex", n+".png"); has = lambda n: os.path.exists(T(n)); part = lambda *n: get(next(q for q in n if os.path.exists(os.path.join(PD, q+".pkl"))))
p = Person(me_["family"], who); g = p.g; I = g.image; op = lambda n, size=None: Image.open(T(n)) if size is None else Image.open(T(n)).resize(size, Image.LANCZOS)
tex = lambda i, **k: dict(index=i, **k); pbr = lambda c, o=None, metal=0., rough=.5: dict(baseColorTexture=tex(c), metallicFactor=metal, roughnessFactor=1. if o is not None else rough, **({} if o is None else dict(metallicRoughnessTexture=tex(o))))
def orm(name, n=1024): r = op(name+"_rough", (n, n)).convert("L"); a = np.asarray(op(name+"_ao", (n, n)).convert("L")).astype(float)/255 if has(name+"_ao") else np.ones((n, n)); lo = .55 if "limbs" in name else .15; return (name+"_orm", Image.merge("RGB", (Image.fromarray(((lo+(1-lo)*a)*255).astype(np.uint8)), r, Image.new("L", (n, n), 0))))
MORPH = list(part("head_cut", "head")["morph"]); mats = {}      # a head made from a portrait has more movements than the older ones
for sk in ("skin_head", "skin_limbs"): o = I(orm(sk)); mats[sk] = g.material(sk, pbrMetallicRoughness=pbr(I((sk+"_color", op(sk+"_color"))), o), normalTexture=tex(I((sk+"_normal", op(sk+"_normal")))), occlusionTexture=tex(o))
er = op("eyes_rough", (256, 256)).convert("L"); mats["eyes"] = g.material("eyes", pbrMetallicRoughness=pbr(I(("eyes_color", op("eyes_color"))), I(("eyes_orm", Image.merge("RGB", (Image.new("L", er.size, 255), er, Image.new("L", er.size, 0)))))))
mats["eye_shadow"] = g.material("eye_shadow", pbrMetallicRoughness=pbr(I(("eye_shadow", op("eye_shadow"))), rough=1.), alphaMode="BLEND"); mats["hair"] = g.material("hair", pbrMetallicRoughness=pbr(I(("hair_color", op("hair_color"))), rough=.52), alphaMode="MASK", alphaCutoff=.33, doubleSided=True)
def clothmat(name, sheen=(.10, .088, .066)):
    src = "tunic" if name == "cloth" and has("tunic_color") else name; o = I((name+"_orm", op(src+"_orm"))); mats[name] = g.material(name, pbrMetallicRoughness=pbr(I((name+"_color", op(src+"_color"))), o), normalTexture=tex(I((name+"_normal", op(src+"_normal")))), occlusionTexture=tex(o), doubleSided=True, extensions=dict(KHR_materials_sheen=dict(sheenColorFactor=list(sheen), sheenRoughnessFactor=.55)))
if has("mail_color"): o = I(("mail_orm", op("mail_orm"))); mats["mail"] = g.material("mail", pbrMetallicRoughness=pbr(I(("mail_color", op("mail_color"))), o, 1.), occlusionTexture=tex(o), doubleSided=True)
o = I(("leather_orm", op("leather_orm"))); mats["leather"] = g.material("leather", pbrMetallicRoughness=pbr(I(("leather_color", op("leather_color"))), o, 1.), normalTexture=tex(I(("leather_normal", op("leather_normal")))))
if has("silver_color"): o = I(("silver_orm", op("silver_orm"))); mats["silver"] = g.material("silver", pbrMetallicRoughness=pbr(I(("silver_color", op("silver_color"))), o, 1.), normalTexture=tex(I(("silver_normal", op("silver_normal")))), occlusionTexture=tex(o))
if has("hairdo_color"): o = I(orm("hairdo", 512)); mats["hairdo"] = g.material("hairdo", pbrMetallicRoughness=pbr(I(("hairdo_color", op("hairdo_color"))), o), normalTexture=tex(I(("hairdo_normal", op("hairdo_normal")))), occlusionTexture=tex(o), doubleSided=True)
fd = get("face_detail"); hair = get("hair") if os.path.exists(os.path.join(PD, "hair.pkl")) else None
if hair is not None and me_.get("hair_keep", 1) < 1:      # whole cards are dropped at random, two quads each
    r = np.random.default_rng(3); n = len(hair["f"])//2; k = np.repeat(r.random(n) < me_["hair_keep"], 2); hair = dict(hair, f=[f for f, q in zip(hair["f"], k) if q], uv=[f for f, q in zip(hair["uv"], k) if q], mat=[f for f, q in zip(hair["mat"], k) if q])
face = [p.prim([part("head_cut", "head")], mats["skin_head"], MORPH)]+[p.prim([fd], mats[m], MORPH, mat=[m]) for m in ("eyes", "eye_shadow", "hair") if m in fd["mat"]]; p.mesh("Face", face, MORPH); p.mesh("Eyeballs", [p.prim([get("eyeballs")], mats["eyes"])])
if hair is not None: p.mesh("Hair", [p.prim([hair], mats["hair"])])
limbs = part("limbs_house", "limbs_lo", "limbs_cut"); under = None
if who != "steward" or os.environ.get("HOUSE"):      # skin well inside the garment is dressed like it: where an arm or knee does press through a fold, cloth shows and not skin
    from scipy.spatial import cKDTree
    wool = any("wool" in q for _, q, _ in me_.get("wear", [])); tu = get("wool" if wool else "tunic"); nb = tu.get("base", len(tu["v"])); tv = np.asarray(tu.get("v_pre", tu["v"]), float)[:nb]; lv = np.asarray(limbs["v"], float); tf = [q for q in tu["f"] if max(q) < nb]; tuv = np.zeros((nb, 2)); [tuv.__setitem__(i, u) for q, w in zip(tu["f"], tu["uv"]) for i, u in zip(q, w) if i < nb]
    _, io = np.unique(np.round(tv, 5), axis=0, return_inverse=True); io = io.reshape(-1); e = np.sort(io[np.array([(a, b) for q in tf for a, b in zip(q, q[1:]+q[:1])])], 1); u_, c_ = np.unique(e, axis=0, return_counts=True); TT = cKDTree(tv)
    wt = lambda *a: sum((np.asarray(w) for b, w in limbs["W"].items() if b.split("_")[0] in a), np.zeros(len(lv))); leg, upper, fore = wt("thigh", "calf"), wt("upperarm", "clavicle", "spine"), wt("lowerarm", "hand"); hide = np.zeros(len(limbs["f"]), bool); cu = np.zeros((len(limbs["f"]), 2)); rv = tv[np.isin(io, u_[c_ == 1])]
    cuff = {s: np.percentile(rv[(rv[:, 0]*s > .19) & (rv[:, 2] > .95) & (rv[:, 2] < 1.36)][:, 2], 85) for s in (-1, 1)}; skirt = np.percentile(rv[rv[:, 2] < .85][:, 2], 90)      # upper edge of each sleeve's opening, and of the hem
    if wool: cuff, skirt = {k: v-.025 for k, v in tu["cuff"].items()}, tu["skirt"]
    for i, q in enumerate(limbs["f"]):
        x = lv[q]; c = x.mean(0)
        ok = c[2] > cuff[1 if c[0] > 0 else -1]+.07 if upper[q].min() > .5 else c[2] > skirt+.02 if leg[q].min() > .5 else False
        if ok: hide[i] = True; cu[i] = tuv[TT.query(c)[1]]
    sel = lambda k: dict(limbs, f=[q for q, z in zip(limbs["f"], k) if z], uv=[q for q, z in zip(limbs["uv"], k) if z], mat=[q for q, z in zip(limbs["mat"], k) if z]); under = sel(hide); under["uv"] = [[tuple(c+np.array(o)*.0015) for o in ((0, 0), (1, 0), (0, 1), (1, 1), (0, 0))[:len(q)]] for q, c in zip(under["f"], cu[hide])]; under["mat"] = ["cloth"]*len(under["f"]); limbs = sel(~hide); print("UNDER", int(hide.sum()), "of", len(hide), "limb faces dressed")
p.mesh("Limbs", [p.prim([limbs], mats["skin_limbs"])])
for name, parts, m in me_.get("wear", [("Tunic", ["tunic"], "cloth"), ("Leather", ["belt", "sandals"], "leather")]):
    if m not in mats: clothmat(m)
    p.mesh(name, [p.prim([get(q) for q in parts]+([under] if under and m == "cloth" else []), mats[m])])
p.save(sys.argv[2:] or ["idle", "walk"]); json.dump(me_.get("sizes", {}), open(os.path.join(BUILD, who+".sizes.json"), "w"))
