"""Builds a light version of an object that is made of many loose pieces (wicker, fruit, charcoal), where collapsing edges only scrambles it.
A new closed skin is laid around it, thinned out, and the colours and relief of the original are painted onto it.
Usage: zsh tools/objects/far.sh wicker [triangles] [fineness]  (it first unpacks sources/objects/<name>.glb, which Blender cannot open as it is)
Writes sources/objects/far/<name>.glb; then run intake.mjs for that object, which picks it up."""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; name = a[0]; want = int(a[1]) if len(a) > 1 else 1400; fine = float(a[2]) if len(a) > 2 else 100
S = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../sources/objects')); SIDE = 512
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); bpy.ops.import_scene.gltf(filepath=a[3] if len(a) > 3 else f'{S}/{name}.glb')
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
high = bpy.context.view_layer.objects.active; high.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# what is painted over: the bare colour, whatever the material does with it
means = []
for m in high.data.materials:
    t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output); e = t.nodes.new('ShaderNodeEmission'); src = b.inputs['Base Color']
    if src.is_linked: t.links.new(src.links[0].from_socket, e.inputs['Color'])
    else: e.inputs['Color'].default_value = src.default_value
    m['bare'] = e.name; m['whole'] = b.name; im = next((n.image for n in t.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB'), None)
    if im: p = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)[::97]; means.append(p[p[:, :3].sum(1) > .15][:, :3].mean(0))
def wire(bare):
    for m in high.data.materials:
        t = m.node_tree; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output); n = t.nodes[m['bare'] if bare else m['whole']]; t.links.new(n.outputs[0], out.inputs['Surface'])
# a closed skin: thickened until the gaps close, then drawn in again
low = high.copy(); low.data = high.data.copy(); bpy.context.collection.objects.link(low); high.select_set(False); low.select_set(True); bpy.context.view_layer.objects.active = low; low.data.materials.clear(); big = max(low.dimensions); v = big / fine
def mod(kind, **k):
    m = low.modifiers.new('m', kind)
    for q, w in k.items(): setattr(m, q, w)
    bpy.ops.object.modifier_apply(modifier=m.name)
mod('REMESH', mode='VOXEL', voxel_size=v); mod('DISPLACE', strength=v * 1.5, mid_level=0); mod('REMESH', mode='VOXEL', voxel_size=v); mod('SMOOTH', factor=.5, iterations=3); mod('DISPLACE', strength=-v * 1.3, mid_level=0); mod('REMESH', mode='VOXEL', voxel_size=v)
# loose crumbs left inside or outside go
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); parts = [o for o in bpy.context.selected_objects if o is not high]; top = max(len(o.data.polygons) for o in parts)
for o in [o for o in parts if len(o.data.polygons) < top * .02]: bpy.data.objects.remove(o)
parts = [o for o in bpy.context.selected_objects if o is not high]; bpy.context.view_layer.objects.active = parts[0]
if len(parts) > 1: bpy.ops.object.join()
low = bpy.context.view_layer.objects.active; tris = sum(len(p.vertices) - 2 for p in low.data.polygons); mod('DECIMATE', ratio=min(1, want / tris), use_collapse_triangulate=True); bpy.ops.object.shade_smooth()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.012); bpy.ops.object.mode_set(mode='OBJECT')
m = bpy.data.materials.new(name + '_far'); m.use_nodes = True; low.data.materials.append(m); t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); mean = np.mean(means, 0) if means else np.array([.5, .4, .3])
def plate(what, fill, data):
    im = bpy.data.images.new(f'{name}_{what}', SIDE, SIDE, is_data=data); im.pixels = np.tile(np.array([*fill, 1], dtype=np.float32), SIDE * SIDE); n = t.nodes.new('ShaderNodeTexImage'); n.image = im; return n
col, nor = plate('c', mean, False), plate('n', (.5, .5, 1), True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 8
bk = dict(use_selected_to_active=True, cage_extrusion=v * 3, max_ray_distance=v * 9, margin=6, use_clear=False)
high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
wire(True); t.nodes.active = col; bpy.ops.object.bake(type='EMIT', **bk); wire(False); t.nodes.active = nor; bpy.ops.object.bake(type='NORMAL', **bk)
for n in (col, nor): n.image.pack()
t.links.new(col.outputs['Color'], b.inputs['Base Color']); nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(nor.outputs['Color'], nm.inputs['Color']); t.links.new(nm.outputs['Normal'], b.inputs['Normal']); b.inputs['Roughness'].default_value = .85; b.inputs['Metallic'].default_value = 0
os.makedirs(f'{S}/far', exist_ok=True); high.select_set(False); bpy.ops.export_scene.gltf(filepath=f'{S}/far/{name}.glb', use_selection=True, export_image_format='AUTO', export_tangents=True)
print('FAR', name, len(low.data.polygons), 'triangles,', [round(q, 3) for q in low.dimensions], 'of', [round(q, 3) for q in high.dimensions])
