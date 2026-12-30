"""Blender side of the pictures: draws meshes flat on from a list of views. blender -b --python look.py -- jobs.json
jobs = [{npz, image, out, view, centre:[x,y,z], span:metres across, px:[w,h], ground:bool, shade:"tex"|"clay"}]; the npz holds v, f, uv (per corner)."""
import bpy, sys, json, numpy as np
from mathutils import Matrix
jobs = json.load(open(sys.argv[sys.argv.index("--")+1])); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "TEXTURE"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_shadows = False; sc.display.render_aa = "8"; sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); cam.data.type = "ORTHO"; cam.data.clip_end = 100; sc.collection.objects.link(cam); sc.camera = cam; mats = {}; last = [None, None]
AX = dict(right=([1, 0, 0], [0, 1, 0]), left=([-1, 0, 0], [0, 1, 0]), top=([1, 0, 0], [0, 0, -1]), front=([0, 0, -1], [0, 1, 0]), back=([0, 0, 1], [0, 1, 0]), below=([1, 0, 0], [0, 0, 1]))
def mesh(npz, image):
    if last[0] == (npz, image): return
    if last[1]: bpy.data.objects.remove(last[1], do_unlink=True)
    z = np.load(npz); v, f = z["v"], z["f"]; me = bpy.data.meshes.new("m"); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(f), 3, np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    if "uv" in z.files: me.uv_layers.new(name="uv").data.foreach_set("uv", z["uv"].astype(np.float32).ravel())
    if "col" in z.files: a = me.color_attributes.new("col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[z["col"], np.ones(len(v))].astype(np.float32).ravel()); me.color_attributes.active_color = a
    me.update(); me.validate(); o = bpy.data.objects.new("m", me); sc.collection.objects.link(o)
    if image:
        if image not in mats:
            m = mats[image] = bpy.data.materials.new("t"); m.use_nodes = True; n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(image); m.node_tree.nodes.active = n; m.node_tree.links.new(n.outputs[0], m.node_tree.nodes["Principled BSDF"].inputs[0])
        me.materials.append(mats[image])
    last[0], last[1] = (npz, image), o
for j in jobs:
    mesh(j["npz"], j.get("image")); w, h = j["px"]; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sh.color_type = "VERTEX" if j.get("shade") == "col" else "TEXTURE" if j.get("image") and j.get("shade", "tex") == "tex" else "SINGLE"
    if "turn" in j:      # free view: degrees round the upright from the right side, degrees up
        a, e = np.radians(j["turn"]), np.radians(j.get("up", 0)); d = np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)]); r = np.array([np.cos(a), 0, -np.sin(a)]); u = np.cross(d, r)
    else: r, u = (np.array(q, float) for q in AX[j["view"]]); d = np.cross(r, u)
    c = np.array(j["centre"], float)+d*20; cam.data.ortho_scale = j["span"]*(1 if w >= h else h/w); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, d, c; cam.matrix_world = Matrix(M.tolist()); sc.render.filepath = j["out"]; bpy.ops.render.render(write_still=True)
