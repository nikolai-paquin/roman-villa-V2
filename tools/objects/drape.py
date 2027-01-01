"""Lets a flat hide fall over a piece of furniture, so that it lies there in real folds. Run through drape.sh.
Usage: Blender -b --factory-startup -P tools/objects/drape.py -- <flat.glb> <shapes.json> <furniture> <out.glb> x z turn [scale]   x, z: where its middle hangs over the furniture (metres); turn: degrees"""
import bpy, json, math, sys
import numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; flat, shapes, what, out = A[:4]; X, Z, turn = map(float, A[4:7]); size = float(A[7]) if len(A) > 7 else 1.
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
q = json.load(open(shapes))[what]; p = np.array(q['p']).reshape(-1, 3); top = p[:, 1].max(); me = bpy.data.meshes.new('under'); me.from_pydata([(x, -z, y) for x, y, z in p], [], np.array(q['i']).reshape(-1, 3).tolist()); me.update(); u = bpy.data.objects.new('under', me); bpy.context.collection.objects.link(u)
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); floor = bpy.context.object
for o in (u, floor): o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .008; o.collision.cloth_friction = 40; o.collision.damping = .6
bpy.ops.import_scene.gltf(filepath=flat); c = next(o for o in bpy.context.selected_objects if o.type == 'MESH'); c.parent = None; c.scale = (size,) * 3; c.rotation_mode = 'XYZ'; c.rotation_euler = (math.radians(90) if False else c.rotation_euler[0], 0, 0); bpy.context.view_layer.objects.active = c; bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
v = np.empty(len(c.data.vertices) * 3); c.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); a = math.radians(turn); x, y = v[:, 0].copy(), v[:, 1].copy(); v[:, 0] = x * math.cos(a) - y * math.sin(a) + X; v[:, 1] = x * math.sin(a) + y * math.cos(a) - Z; v[:, 2] = top + .03 + .004 * np.sin(v[:, 0] * 9) * np.cos(v[:, 1] * 7); c.data.vertices.foreach_set('co', v.ravel()); c.data.update()
# a coarse net does the falling (fine triangles crumple), and carries the hide with it
STEP = .034; lo = v.min(0) - STEP; ij = np.floor((v[:, :2] - lo[:2]) / STEP).astype(int); fr = (v[:, :2] - lo[:2]) / STEP - ij; nx, ny = ij.max(0) + 2; used = np.zeros((nx, ny), bool)
for a_, b_ in ((0, 0), (1, 0), (0, 1), (1, 1)): used[ij[:, 0] + a_, ij[:, 1] + b_] = True
cell = np.zeros((nx, ny), bool); cell[ij[:, 0], ij[:, 1]] = True; num = np.full((nx, ny), -1); num[used] = np.arange(used.sum()); I, J = np.nonzero(used); r = np.random.default_rng(2); P = np.stack([lo[0] + I * STEP, lo[1] + J * STEP, top + .02 + r.uniform(0, .004, len(I))], 1); CI, CJ = np.nonzero(cell)
nm = bpy.data.meshes.new('net'); nm.from_pydata(P.tolist(), [], np.stack([num[CI, CJ], num[CI + 1, CJ], num[CI + 1, CJ + 1], num[CI, CJ + 1]], 1).tolist()); nm.update(); net = bpy.data.objects.new('net', nm); bpy.context.collection.objects.link(net); bpy.context.view_layer.objects.active = net
m = net.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = 8; s.mass = .012; s.tension_stiffness = s.compression_stiffness = 40; s.shear_stiffness = 12; s.bending_stiffness = 1.4; s.tension_damping = s.compression_damping = 12; s.shear_damping = 8; s.bending_damping = 1; s.air_damping = 1.5; k = m.collision_settings; k.collision_quality = 3; k.distance_min = .008; k.use_self_collision = False; k.friction = 25; FR = 70; m.point_cache.frame_end = FR
sc = bpy.context.scene; sc.frame_end = FR
for f in range(1, FR + 1): sc.frame_set(f)
e = net.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); w = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', w); w = w.reshape(-1, 3); w += (0, 0, .004); a_, b_ = fr[:, :1], fr[:, 1:]; n = lambda i, j: w[num[ij[:, 0] + i, ij[:, 1] + j]]
z = n(0, 0) * (1 - a_) * (1 - b_) + n(1, 0) * a_ * (1 - b_) + n(0, 1) * (1 - a_) * b_ + n(1, 1) * a_ * b_; c.data.vertices.foreach_set('co', z.ravel()); c.data.update(); print('DRAPE', what, 'falls to', z[:, 2].min().round(3), 'of', round(top, 3), 'spans', np.ptp(z, 0).round(3)); bpy.context.view_layer.objects.active = c; bpy.ops.object.select_all(action='DESELECT'); c.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth()
bpy.ops.object.select_all(action='DESELECT'); c.select_set(True); bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=95)
