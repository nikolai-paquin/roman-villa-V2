"""reduce.py <part> <target triangles> <out part> [zmin=.. zmax=..]: collapse decimation that keeps uvs, weights and colours; shading normals come from the full mesh."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *; from mathutils.kdtree import KDTree; from mathutils.bvhtree import BVHTree
a = argv(); src, n, dst = a[0], int(a[1]), a[2]; wipe(); d = pickle.load(open(os.path.join(PARTS, src+".pkl"), "rb")); d["morph"] = {}; keepf = None
if len(a) > 3:      # face filter: a python expression on the face centre x,y,z that says which faces stay
    v = d["v"]; c = np.array([v[q].mean(0) for q in d["f"]]); x, y, z = c.T; k = eval(a[3], dict(np=np, x=x, y=y, z=z)); idx = np.where(k)[0]; d["f"] = [d["f"][i] for i in idx]; d["uv"] = [d["uv"][i] for i in idx]; d["mat"] = [d["mat"][i] for i in idx]
    used = np.unique([i for q in d["f"] for i in q]); mp = -np.ones(len(v), int); mp[used] = np.arange(len(used)); d["f"] = [[int(mp[i]) for i in q] for q in d["f"]]; d["v"] = v[used]; d["n"] = d["n"][used]; d["c"] = d["c"][used]; d["W"] = {b: np.asarray(w)[used] for b, w in d["W"].items()}
f3 = [[q[0], q[i], q[i+1]] for q in d["f"] for i in range(1, len(q)-1)]; V = np.asarray(d["v"]); fa = np.array(f3); fn = np.cross(V[fa[:, 1]]-V[fa[:, 0]], V[fa[:, 2]]-V[fa[:, 0]]); vn = np.zeros_like(V); [np.add.at(vn, fa[:, k], fn) for k in range(3)]; vn = np.where(np.isfinite(d["n"]), d["n"], vn); vn /= np.linalg.norm(vn, axis=1, keepdims=True)+1e-12; bvh = BVHTree.FromPolygons(V.tolist(), f3)
d["n"] = np.full((len(V), 3), np.nan); pickle.dump(d, open(os.path.join(PARTS, "_tmp.pkl"), "wb")); o = build("_tmp"); os.remove(os.path.join(PARTS, "_tmp.pkl")); bpy.context.view_layer.objects.active = o
if n < len(f3): m = o.modifiers.new("d", "DECIMATE"); m.ratio = n/len(f3); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")
me = o.data; v2 = co(me); uv = me.uv_layers[0].data; F = [list(p.vertices) for p in me.polygons]; UV = [[tuple(uv[l].uv) for l in p.loop_indices] for p in me.polygons]; mats = [m.name for m in me.materials]; M = [mats[p.material_index] for p in me.polygons]; ca = np.empty(len(v2)*4, np.float32); me.color_attributes[0].data.foreach_get("color", ca)
N = np.zeros((len(v2), 3))
for i, p in enumerate(v2):
    q, _, t, _ = bvh.find_nearest(Vector(p)); A, B, C = V[f3[t]]; e1, e2, w = B-A, C-A, np.array(q)-A; d11, d12, d22, dw1, dw2 = e1@e1, e1@e2, e2@e2, w@e1, w@e2; den = d11*d22-d12*d12+1e-20; b = (d22*dw1-d12*dw2)/den; c = (d11*dw2-d12*dw1)/den; N[i] = vn[f3[t][0]]*(1-b-c)+vn[f3[t][1]]*b+vn[f3[t][2]]*c
N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12; W = {g.name: np.zeros(len(v2)) for g in o.vertex_groups}; nm = [g.name for g in o.vertex_groups]
for i, vx in enumerate(me.vertices):
    for g in vx.groups: W[nm[g.group]][i] = g.weight
pickle.dump(dict(v=v2, f=F, uv=UV, mat=M, n=N, c=ca.reshape(-1, 4).astype(float), W=W, morph={}), open(os.path.join(PARTS, dst+".pkl"), "wb")); print("REDUCED", src, len(f3), "->", dst, len(F), "verts", len(v2))
