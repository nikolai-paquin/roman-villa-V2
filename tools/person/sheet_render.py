"""Draws the picture that sheet.py laid out (run by run.sh): one Workbench render of many small copies. args: layout.npz out.png"""
import bpy, sys, numpy as np
src, out = sys.argv[sys.argv.index("--")+1:][:2]; z = np.load(src); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for i in range(int(z["n"])):
    v, f, n, c = z["v%d" % i], z["f%d" % i], z["l%d" % i], z["c%d" % i]; me = bpy.data.meshes.new("m%d" % i); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.loops.add(len(f)); me.loops.foreach_set("vertex_index", f.astype(np.int32)); st = np.r_[0, np.cumsum(n)[:-1]]
    me.polygons.add(len(n)); me.polygons.foreach_set("loop_start", st.astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.full(len(n), bool(z["s%d" % i]))); o = bpy.data.objects.new("m%d" % i, me); o.color = (*c, 1); sc.collection.objects.link(o)
w, h = z["size"]; px = int(z["px"]); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); cam.data.type = "ORTHO"; cam.data.ortho_scale = max(w, h); cam.data.clip_end = 100; cam.location = (w/2, -30, h/2); cam.rotation_euler = (np.pi/2, 0, 0); sc.camera = cam
sc.render.engine = "BLENDER_WORKBENCH"; d = sc.display.shading; d.light = "STUDIO"; d.color_type = "OBJECT"; d.show_shadows = False; d.show_cavity = True; d.cavity_type = "BOTH"; d.curvature_ridge_factor = .6; d.curvature_valley_factor = 1.0; d.show_object_outline = True; d.object_outline_color = (.15, .15, .15); sc.display.render_aa = "8"
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.color = (.86, .85, .83); d.background_type = "WORLD" if hasattr(d, "background_type") else d.background_type; sc.view_settings.view_transform = "Standard"
sc.render.resolution_x = int(w*px); sc.render.resolution_y = int(h*px); sc.render.image_settings.file_format = "PNG"; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
