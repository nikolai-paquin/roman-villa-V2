"""far.py: gathers the light figures (b_far.py) of each garment family into one raw file: far_<fam>.glb with one mesh node per person ("far_<id>"), one skeleton, one picture for all. Then: node tools/person/cast/pack_cast.mjs far_tunic far_dress"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from expo import *; import cast; from PIL import Image
for fam in ("tunic", "dress"):
    ids = [k for k, c in cast.CAST.items() if c["family"] == fam and os.path.exists(os.path.join(BUILD, "far_%s.npz" % k))]
    if not ids: continue
    p = Person(fam, "far_"+fam); g = p.g; C = 4 if len(ids) > 4 else max(1, len(ids)); C = 2 if len(ids) == 3 else C; Rn = -(-len(ids)//C); at = Image.new("RGB", (C*256, Rn*256)); tri = 0
    for i, k in enumerate(ids): z = np.load(os.path.join(BUILD, "far_%s.npz" % k)); at.paste(Image.fromarray(z["pic"]), ((i % C)*256, (i//C)*256))
    mt = g.material("person_far", pbrMetallicRoughness=dict(baseColorTexture=dict(index=g.image(("far_%s_color" % fam, at))), metallicFactor=0., roughnessFactor=.88), doubleSided=True)
    for i, k in enumerate(ids):
        z = np.load(os.path.join(BUILD, "far_%s.npz" % k)); v = z["v"][:, [0, 2, 1]]*[1, -1, 1]; uv = z["uv"]; uv = np.stack([((i % C)+uv[..., 0])/C, 1-((i//C)+1-uv[..., 1])/Rn], -1); W = z["W"]; d = dict(v=v, f=z["f"].tolist(), uv=[[tuple(c) for c in t] for t in uv], mat=["person_far"]*len(z["f"]), n=np.full(v.shape, np.nan), W={b: W[:, j] for j, b in enumerate(p.J.names) if W[:, j].max() > 0}, morph={}); p.mesh("far_"+k, [p.prim([d], mt)]); tri += len(z["f"])
    p.save()
