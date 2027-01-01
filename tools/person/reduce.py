"""reduce.py <part> <target triangles> <out part> [filter] [hands=N]: collapse decimation that keeps uvs, weights and colours; shading normals come from the full mesh.
hands=N: N triangles for each hand, wrist included, and the target number for all the rest; the soles of the feet, which stand on leather, go first."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *; from mathutils.kdtree import KDTree; from mathutils.bvhtree import BVHTree
a = argv(); hands = next((int(q[6:]) for q in a if q.startswith("hands=")), 0); a = [q for q in a if not q.startswith("hands=")]; src, n, dst = a[0], int(a[1]), a[2]; wipe(); nrm_z = lambda q: (lambda c: c[2]/(np.linalg.norm(c)+1e-12))(np.cross(q[2]-q[0], (q[3] if len(q) > 3 else q[1])-q[1] if len(q) > 3 else q[2]-q[1])); d = pickle.load(open(os.path.join(PARTS, src+".pkl"), "rb")); d["morph"] = {}; keepf = None
if hands: v = d["v"]; cz = np.array([v[q].mean(0)[2] for q in d["f"]]); nz = np.array([nrm_z(v[q]) for q in d["f"]]); foot = sum((np.asarray(w) for b, w in d["W"].items() if b.split("_")[0] in ("foot", "ball")), np.zeros(len(v))); sole = (nz < -.80) & (cz < .030) & np.array([foot[q].min() > .5 for q in d["f"]]); print("SOLES", int(sole.sum())); a.append("~sole")
if len(a) > 3:      # face filter: a python expression on the face centre x,y,z that says which faces stay
    v = d["v"]; c = np.array([v[q].mean(0) for q in d["f"]]); x, y, z = c.T; k = eval(a[3], dict(np=np, x=x, y=y, z=z, sole=sole if hands else None)); idx = np.where(k)[0]; d["f"] = [d["f"][i] for i in idx]; d["uv"] = [d["uv"][i] for i in idx]; d["mat"] = [d["mat"][i] for i in idx]
    used = np.unique([i for q in d["f"] for i in q]); mp = -np.ones(len(v), int); mp[used] = np.arange(len(used)); d["f"] = [[int(mp[i]) for i in q] for q in d["f"]]; d["v"] = v[used]; d["n"] = d["n"][used]; d["c"] = d["c"][used]; d["W"] = {b: np.asarray(w)[used] for b, w in d["W"].items()}
f3 = [[q[0], q[i], q[i+1]] for q in d["f"] for i in range(1, len(q)-1)]; V = np.asarray(d["v"]); fa = np.array(f3); fn = np.cross(V[fa[:, 1]]-V[fa[:, 0]], V[fa[:, 2]]-V[fa[:, 0]]); vn = np.zeros_like(V); [np.add.at(vn, fa[:, k], fn) for k in range(3)]; vn = np.where(np.isfinite(d["n"]), d["n"], vn); vn /= np.linalg.norm(vn, axis=1, keepdims=True)+1e-12; bvh = BVHTree.FromPolygons(V.tolist(), f3)
d["n"] = np.full((len(V), 3), np.nan); pickle.dump(d, open(os.path.join(PARTS, "_tmp.pkl"), "wb")); o = build("_tmp"); os.remove(os.path.join(PARTS, "_tmp.pkl")); bpy.context.view_layer.objects.active = o
if hands:
    names = {g.index: g.name for g in o.vertex_groups}; part = lambda b: b.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb"); w_ = np.zeros(len(o.data.vertices)); xyz = co(o.data)
    for i, vx in enumerate(o.data.vertices): w_[i] = sum(g.weight for g in vx.groups if part(names[g.group]))
    keep = w_ > .12; full = int(sum(all(keep[i] for i in p.vertices)*(len(p.vertices)-2) for p in o.data.polygons)); gk, gr = o.vertex_groups.new(name="_keep"), o.vertex_groups.new(name="_rest"); gk.add(np.where(keep)[0].tolist(), 1., "REPLACE"); gr.add(np.where(~keep)[0].tolist(), 1., "REPLACE"); tris = lambda: sum(len(p.vertices)-2 for p in o.data.polygons)
    for grp, goal in (("_keep", full+n), ("_rest", 2*hands+n)):        # first everything but the hands, then the hands alone
        m = o.modifiers.new("d", "DECIMATE"); m.vertex_group = grp; m.invert_vertex_group = True; m.vertex_group_factor = 1000.; m.ratio = min(1., goal/tris()); m.use_collapse_triangulate = True; m.use_symmetry = False; bpy.ops.object.modifier_apply(modifier="d"); print("HANDS", grp, "goal", goal, "now", tris())
    for g in ("_keep", "_rest"): o.vertex_groups.remove(o.vertex_groups[g])
elif n < len(f3): m = o.modifiers.new("d", "DECIMATE"); m.ratio = n/len(f3); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")
me = o.data; v2 = co(me); uv = me.uv_layers[0].data; F = [list(p.vertices) for p in me.polygons]; UV = [[tuple(uv[l].uv) for l in p.loop_indices] for p in me.polygons]; mats = [m.name for m in me.materials]; M = [mats[p.material_index] for p in me.polygons]; ca = np.empty(len(v2)*4, np.float32); me.color_attributes[0].data.foreach_get("color", ca)
N = np.zeros((len(v2), 3))
for i, p in enumerate(v2):
    q, _, t, _ = bvh.find_nearest(Vector(p)); A, B, C = V[f3[t]]; e1, e2, w = B-A, C-A, np.array(q)-A; d11, d12, d22, dw1, dw2 = e1@e1, e1@e2, e2@e2, w@e1, w@e2; den = d11*d22-d12*d12+1e-20; b = (d22*dw1-d12*dw2)/den; c = (d11*dw2-d12*dw1)/den; N[i] = vn[f3[t][0]]*(1-b-c)+vn[f3[t][1]]*b+vn[f3[t][2]]*c
N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12; W = {g.name: np.zeros(len(v2)) for g in o.vertex_groups}; nm = [g.name for g in o.vertex_groups]
for i, vx in enumerate(me.vertices):
    for g in vx.groups: W[nm[g.group]][i] = g.weight
pickle.dump(dict(v=v2, f=F, uv=UV, mat=M, n=N, c=ca.reshape(-1, 4).astype(float), W=W, morph={}), open(os.path.join(PARTS, dst+".pkl"), "wb")); print("REDUCED", src, len(f3), "->", dst, len(F), "verts", len(v2))
