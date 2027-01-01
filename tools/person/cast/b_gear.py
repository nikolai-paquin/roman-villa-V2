"""b_gear.py helmet crested: thins a finished helmet (build/gear/<name>_hi.npz from gear.py shape), lays it out afresh and paints colour, polish and relief of the full model onto it -> <name>_lo.npz and <name>_{color,orm,normal}.png"""
import bpy, sys, os, numpy as np; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../sources/person/build/gear"); WANT = dict(helmet=(2100, 4300), crested=(2600, 4600)); SIZE = 1024
def mesh(n, v, f, uv=None):
    me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], f.tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    if uv is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv[f].reshape(-1).astype(np.float32))
    o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o
def only(*o): bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[-1]
for n in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; z = np.load(os.path.join(D, n+"_hi.npz")); I = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); hi = mesh("hi", I(z["v"]), z["f"], z["uv"]); lo = mesh("lo", I(z["v"]), z["f"]); only(hi); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode="OBJECT")
    only(lo); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode="OBJECT"); P = np.empty(len(lo.data.vertices)*3, np.float32); lo.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); hair = (P[:, 2] > 1.775) | (P[:, 1] > .175) if n == "helmet" else P[:, 2] > 1.742
    for part, want in ((hair, WANT[n][0]), (~hair, WANT[n][1])):      # the bowl keeps more than the hair, for a round outline
        me = lo.data; tag = me.attributes.get("tag"); vs = np.array([tag.data[i].value for i in range(len(me.vertices))]) if tag else hair.astype(np.int32)
        if not tag: me.attributes.new("tag", "INT", "POINT").data.foreach_set("value", vs)
        sel = vs == int(part is hair); nf = sum(1 for p in me.polygons if all(sel[i] for i in p.vertices)); me.vertices.foreach_set("select", sel); me.edges.foreach_set("select", [bool(sel[e.vertices[0]] and sel[e.vertices[1]]) for e in me.edges]); me.polygons.foreach_set("select", [bool(all(sel[i] for i in p.vertices)) for p in me.polygons]); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_mode(type="VERT"); bpy.ops.mesh.decimate(ratio=want/max(nf, 1)); bpy.ops.object.mode_set(mode="OBJECT")
    me = lo.data; me.attributes.remove(me.attributes["tag"]); print("thinned", len(me.polygons)); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=np.radians(62), island_margin=.004, area_weight=.3); bpy.ops.object.mode_set(mode="OBJECT")
    soft = lambda c: (c.z > 1.775 or c.y > .175) if n == "helmet" else c.z > 1.742; dark = [all(soft(me.vertices[i].co) for i in p.vertices) for p in me.polygons]; ul = me.uv_layers.active.data      # horsehair needs far less of the picture than the bronze
    for p, d in zip(me.polygons, dark):
        if d:
            for q in p.loop_indices: ul[q].uv = ul[q].uv*.34
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT") if bpy.context.area and bpy.context.area.type == "IMAGE_EDITOR" else None; bpy.ops.uv.pack_islands(margin=.003); bpy.ops.object.mode_set(mode="OBJECT")
    mt = bpy.data.materials.new("hi"); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; bs = N["Principled BSDF"]; tx = {}
    for k in ("color", "orm", "normal"): t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(D, "%s_hi_%s.png" % (n, k))); t.image.colorspace_settings.name = "Non-Color"; tx[k] = t
    nm = N.new("ShaderNodeNormalMap"); L.new(tx["normal"].outputs[0], nm.inputs[1]); L.new(nm.outputs[0], bs.inputs["Normal"]); em = N.new("ShaderNodeEmission"); hi.data.materials.append(mt); out = N["Material Output"]
    lm = bpy.data.materials.new("lo"); lm.use_nodes = True; t = lm.node_tree.nodes.new("ShaderNodeTexImage"); lm.node_tree.nodes.active = t; lo.data.materials.append(lm); sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 4; b = sc.render.bake; b.use_selected_to_active = True; b.cage_extrusion = .004; b.max_ray_distance = .012; b.margin = 8; only(hi, lo)
    for k in ("color", "orm", "normal"):
        im = bpy.data.images.new(k, SIZE, SIZE); im.colorspace_settings.name = "Non-Color"; t.image = im
        if k == "normal": L.new(bs.outputs[0], out.inputs[0]); bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
        else: L.new(tx[k].outputs[0], em.inputs[0]); L.new(em.outputs[0], out.inputs[0]); bpy.ops.object.bake(type="EMIT")
        im.filepath_raw = os.path.join(D, "%s_%s.png" % (n, k)); im.file_format = "PNG"; im.save()
    me = lo.data; me.calc_loop_triangles(); tr = np.array([t.loops[:] for t in me.loop_triangles]); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); uv = np.empty(len(me.loops)*2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); key, inv = np.unique(np.c_[lv, np.round(uv*8192).astype(int)], axis=0, return_inverse=True); inv = inv.reshape(-1); first = np.zeros(len(key), int); first[inv] = np.arange(len(inv)); v = co[lv[first]]; np.savez(os.path.join(D, n+"_lo.npz"), v=np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), f=inv[tr], uv=np.c_[uv[first][:, 0], 1-uv[first][:, 1]]); print("BAKED", n, len(tr), "points", len(key))
