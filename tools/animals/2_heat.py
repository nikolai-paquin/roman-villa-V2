"""Step 2, in Blender. Pours the mesh into a closed skin without folds, and lets heat from every bone spread over it. -> <tmp>/<name>_heat.npz
blender -b --python tools/animals/2_heat.py -- ox mule hen"""
import bpy, sys, os, numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from rig import RIG, BIRDS
S = os.environ.get("ANIMALS_TMP", "/tmp/villa/animals"); VOX = dict(ox=.011, mule=.010, hen=.0022, sheep=.006, goat=.006, dog=.0065, goose=.0045, duck=.0028, peacock=.0075, dove=.0018, thrush=.0012); TIMES = dict(hen=10, goose=4, duck=8, peacock=3, dove=14, thrush=20, sheep=2, goat=2, dog=2)
for n in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); z = np.load(f"{S}/{n}_straight.npz"); k = TIMES.get(n, 1)      # heat works in absolute distances: a hen is weighed ten times her size
    me = bpy.data.meshes.new("m"); me.from_pydata((z["v"]*k).tolist(), [], z["f"].tolist()); me.update(); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    me.remesh_voxel_size = VOX[n]*k; bpy.ops.object.voxel_remesh(); me = o.data
    # only the outer skin: pockets inside would keep the heat from passing
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen = set(); best = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); isl = []
        while st:
            q = st.pop(); isl.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen: seen.add(w.index); st.append(w)
        if len(isl) > len(best): best = isl
    keep = {v.index for v in best}; bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS"); bm.to_mesh(me); bm.free(); me.update()
    m = o.modifiers.new("s", "SMOOTH"); m.factor = .5; m.iterations = 4; bpy.ops.object.modifier_apply(modifier="s")
    ar = bpy.data.objects.new("a", bpy.data.armatures.new("a")); bpy.context.scene.collection.objects.link(ar); bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode="EDIT")
    rig = {b: q for b, q in RIG[n].items() if b[:3] not in ("arm", "han", "tip")}      # the opened wings are made separately
    for b, (p, h, t) in rig.items(): e = ar.data.edit_bones.new(b); e.head = Vector(h)*k; e.tail = Vector(t)*k; e.parent = ar.data.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); ar.select_set(True); bpy.context.view_layer.objects.active = ar; r = bpy.ops.object.parent_set(type="ARMATURE_AUTO"); names = list(rig); me = o.data
    W = np.zeros((len(me.vertices), len(names)), np.float32); g = {q.index: names.index(q.name) for q in o.vertex_groups}
    for v in me.vertices:
        for q in v.groups: W[v.index, g[q.group]] = q.weight
    v = np.zeros(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", v); me.calc_loop_triangles(); f = np.zeros(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get("vertices", f); print(n, r, "stand-in", len(W), "points, unweighted", int((W.sum(1) < .01).sum()))
    np.savez(f"{S}/{n}_heat.npz", v=v.reshape(-1, 3)/k, f=f.reshape(-1, 3), W=W, names=names)
