"""Teeth (front, lightened) from the fitted MakeHuman asset -> mhparts.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
load("rest.blend"); mpfb(); o = bpy.data.objects["Teeth"]; bpy.context.view_layer.objects.active = o
for m in list(o.modifiers): o.modifiers.remove(m)
c = co(o); print("teeth y", c[:, 1].min(), c[:, 1].max())
import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.y > -.112], context='VERTS'); b.to_mesh(o.data); b.free()
d = o.modifiers.new("d", "DECIMATE"); d.ratio = .16
e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; f = []; uv = []; u = e.uv_layers.active.data
for p in e.polygons:
    L = list(p.loop_indices); V = list(p.vertices)
    for k in range(1, len(V)-1): f.append((V[0], V[k], V[k+1])); uv.append([tuple(u[L[j]].uv) for j in (0, k, k+1)])
np.savez(os.path.join(SRC, "mhparts.npz"), tv=co(e), tf=np.array(f), tuv=np.array(uv), k=bpy.data.objects["Human"].data["k"] if "k" in bpy.data.objects["Human"].data else 0); print("TEETH", len(f))
