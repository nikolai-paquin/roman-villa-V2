import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
A = argv(); tag = A[0] if A else "a"; views = A[1].split(",") if len(A) > 1 else ["0", "35", "90"]; clay = "clay" in A
load("base.blend"); mpfb()
bm = bpy.data.objects["Human"]
for m in list(bm.modifiers): bm.modifiers.remove(m)
b = bmesh.new(); b.from_mesh(bm.data)
b.verts.ensure_lookup_table()
kill = [v for v in b.verts if v.index >= 13380 or v.co.z < 1.40 or abs(v.co.x) > .17]
bmesh.ops.delete(b, geom=kill, context='VERTS'); b.to_mesh(bm.data); b.free()
sm = bm.modifiers.new("s", "SUBSURF"); sm.levels = sm.render_levels = 2
def mat(name, img=None, col=(.6, .5, .45, 1), rough=.5, sss=0, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; p = n.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = col; p.inputs["Roughness"].default_value = rough
    if img:
        t = n.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); n.links.new(t.outputs[0], p.inputs["Base Color"])
        if alpha: n.links.new(t.outputs[1], p.inputs["Alpha"])
    p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (.0036, .0014, .0008); p.inputs["Subsurface Scale"].default_value = 1
    return m
def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0; p.use_smooth = True
sk = mat("skin", None if clay else os.path.join(MH, "skins/old_asian_male/old_lightskinned_male_diffuse2.png"), sss=0 if clay else 1)
assign(bm, sk)
import glob
eye = [f for f in glob.glob(os.path.join(MH, "eyes/materials/*.png")) if "brown" in f]
print(eye)
assign(bpy.data.objects["Eyes"], mat("eye", eye[0], rough=.08, alpha=True))
assign(bpy.data.objects["Teeth"], mat("teeth", os.path.join(MH, "teeth/teeth_base/teeth.png"), rough=.3))
assign(bpy.data.objects["Eyelashes"], mat("lash", os.path.join(MH, "eyelashes/eyelashes02/eyelashes02.png"), alpha=True))
assign(bpy.data.objects["Eyebrows"], mat("brow", os.path.join(MH, "eyebrows/eyebrow001/eyebrow001.png"), alpha=True))
bpy.data.objects["Tongue"].hide_render = True
setup_render(800, 1000, 64, "soft")
bpy.data.objects["RIG_floor"].hide_render = True
for v in views: shot(f"face_{tag}_{v}.jpg", (0, -.02, 1.575), float(v), 1.1, lens=100 if "wide" not in A else 50)
