"""far_one.py prep|post <id>: a light copy of the finished person (sources/person/build/house/<id>.glb) for the distance: about 2,600 triangles, one 256 x 256 picture, same joints.
prep takes the figure apart (far_a.npz), b_far.py (Blender) thins and unwraps it (far_b.npz), post paints the picture -> build/house/far_<id>.npz. Then python3 cast/far.py"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import json, struct, io, numpy as np; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt
mode, who = sys.argv[1:3]; B = os.path.join(HERE, "../../../sources/person/build/house"); raw = open(os.path.join(B, who+".glb"), "rb").read(); n = struct.unpack("<I", raw[12:16])[0]; J = json.loads(raw[20:20+n]); BIN = raw[20+n+8:]
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def acc(i): a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); q = np.frombuffer(BIN, CT[a["componentType"]], a["count"]*NC[a["type"]], o).reshape(a["count"], -1); return q.astype(float)/255 if a.get("normalized") else q
def image(i): im = J["images"][J["textures"][i]["source"]]; v = J["bufferViews"][im["bufferView"]]; return np.asarray(Image.open(io.BytesIO(BIN[v.get("byteOffset", 0):v.get("byteOffset", 0)+v["byteLength"]])).convert("RGBA")).astype(float)/255
BUD = dict(skin_head=460, skin_limbs=620, cloth=860, mail=620, leather=240, hairdo=330, linen=260, mantle=560); lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); rg = np.random.default_rng(1); SP, SC_, SN, SM, keep = [], [], [], [], []; nj = len(J["skins"][0]["joints"])
for m in J["meshes"]:
    for p in m["primitives"]:
        mt = J["materials"][p["material"]]; nm = mt["name"]
        if nm == "eye_shadow": continue
        a = p["attributes"]; P, UV, IX = acc(a["POSITION"]).astype(float), acc(a["TEXCOORD_0"]).astype(float), acc(p["indices"]).reshape(-1, 3).astype(int); im = image(mt["pbrMetallicRoughness"]["baseColorTexture"]["index"]); jo, we = acc(a["JOINTS_0"]).astype(int), acc(a["WEIGHTS_0"]); q = np.cross(P[IX[:, 1]]-P[IX[:, 0]], P[IX[:, 2]]-P[IX[:, 0]]); ar = np.linalg.norm(q, axis=1); k = 60000 if nm in ("skin_head", "cloth", "skin_limbs") else 25000; i = rg.choice(len(IX), k, p=ar/ar.sum()); u = rg.random((k, 2)); f = u.sum(1) > 1; u[f] = 1-u[f]; b = np.c_[1-u.sum(1), u]; pt = np.einsum('nk,nkj->nj', b, P[IX[i]]); t = np.einsum('nk,nkj->nj', b, UV[IX[i]]); h, w = im.shape[:2]; c = im[((t[:, 1] % 1)*h).astype(int).clip(0, h-1), ((t[:, 0] % 1)*w).astype(int).clip(0, w-1)]; ok = c[:, 3] > .4 if nm == "hair" else np.ones(k, bool)
        SP.append(pt[ok]); SC_.append(lin(c[ok, :3])*dict(mail=.36, silver=.6).get(nm, 1)); SN.append((q/np.maximum(ar, 1e-12)[:, None])[i][ok]); SM += [nm]*int(ok.sum())      # iron does not shine from afar, there it is grey
        if nm in BUD: keep.append((nm, P, IX, jo, we))
SP, SC_, SN, SM = np.concatenate(SP), np.concatenate(SC_), np.concatenate(SN), np.array(SM); by = {}
for nm, P, IX, jo, we in keep: by.setdefault(nm, []).append((P, IX, jo, we))
if mode == "prep":
    out = dict(names=list(by))
    for nm, l in by.items():
        P = np.concatenate([a[0] for a in l]); o_ = np.cumsum([0]+[len(a[0]) for a in l]); IX = np.concatenate([a[1]+o for a, o in zip(l, o_)]); W = np.zeros((len(P), nj)); jo, we = np.concatenate([a[2] for a in l]), np.concatenate([a[3] for a in l]); [np.add.at(W, (np.arange(len(P)), jo[:, k]), we[:, k]) for k in range(4)]
        u_, first, inv = np.unique(np.round(P, 4), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); T = inv[IX]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; out.update({nm+"_v": P[first], nm+"_t": T, nm+"_w": W[first], nm+"_n": BUD[nm]})
    np.savez(os.path.join(B, "far_a%s.npz" % os.environ.get("FAR", "")), **out); sys.exit()
A, Z = np.load(os.path.join(B, "far_a%s.npz" % os.environ.get("FAR", ""))), np.load(os.path.join(B, "far_b%s.npz" % os.environ.get("FAR", ""))); V, F, uv, MS = Z["v"], Z["f"], Z["uv"], Z["m"]; W = np.zeros((len(V), nj))
for nm in by:
    m = Z["vm"] == nm; dd, ii = cKDTree(A[nm+"_v"]).query(V[m], k=3); w = 1/(dd+.001); w /= w.sum(1, keepdims=True); W[m] = np.einsum('nk,nkj->nj', w, A[nm+"_w"][ii])
c4 = np.sort(W, 1)[:, -4][:, None]; W = np.where(W >= c4, W, 0); W /= W.sum(1, keepdims=True)
N = 256; pic = np.zeros((N, N, 3)); hit = np.zeros((N, N), bool); trees = {m: (cKDTree(SP[np.isin(SM, a)]), np.isin(SM, a)) for m, a in dict(skin_head=("skin_head", "hair", "eyes"), skin_limbs=("skin_limbs",), cloth=("cloth",), leather=("leather",), mail=("mail", "silver"), hairdo=("hairdo", "hair"), linen=("linen",), mantle=("mantle",)).items() if np.isin(SM, a).any()}
for f, q, m in zip(F, uv, MS):
    x = q[:, 0]*N, (1-q[:, 1])*N; x0, x1, y0, y1 = int(np.floor(x[0].min()-1.5)), int(np.ceil(x[0].max()+1.5)), int(np.floor(x[1].min()-1.5)), int(np.ceil(x[1].max()+1.5)); gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, N)), np.arange(max(y0, 0), min(y1, N))); d = (x[1][1]-x[1][2])*(x[0][0]-x[0][2])+(x[0][2]-x[0][1])*(x[1][0]-x[1][2])
    if abs(d) < 1e-9: continue
    a = ((x[1][1]-x[1][2])*(gx+.5-x[0][2])+(x[0][2]-x[0][1])*(gy+.5-x[1][2]))/d; b = ((x[1][2]-x[1][0])*(gx+.5-x[0][2])+(x[0][0]-x[0][2])*(gy+.5-x[1][2]))/d; c = 1-a-b; tol = 1.2/max(1., np.sqrt(abs(d))); ins = np.minimum(np.minimum(a, b), c); ok = (ins > -tol) & ((ins >= 0) | ~hit[gy, gx])
    if not ok.any(): continue
    bc = np.clip(np.stack([a, b, c], -1)[ok], 0, 1); bc /= bc.sum(1, keepdims=True); p = bc@V[f]; T_, mk = trees[m]; _, i = T_.query(p, k=10); pic[gy[ok], gx[ok]] = SC_[mk][i].mean(1); hit[gy[ok], gx[ok]] |= ins[ok] >= 0
filled = pic.sum(2) > 0; _, ind = distance_transform_edt(~filled, return_indices=True); pic = pic[ind[0], ind[1]]; srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 0, 1)**(1/2.4)-.055)
np.savez(os.path.join(B, "far_%s.npz" % who), v=V, f=F, uv=uv, W=W, pic=(np.clip(srgb(pic), 0, 1)*255+.5).astype(np.uint8)); Image.fromarray((np.clip(srgb(pic), 0, 1)*255+.5).astype(np.uint8)).save(os.path.join(B, "far_%s.png" % who)); print("FAR", who, "triangles", len(F), "points", len(V))
