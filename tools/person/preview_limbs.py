import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import bmesh
load("rest.blend"); mpfb()
bm = bpy.data.objects["Human"]
for m in list(bm.modifiers): bm.modifiers.remove(m)
b = bmesh.new(); b.from_mesh(bm.data); 
vg = {g.name: g.index for g in bm.vertex_groups}; dl = b.verts.layers.deform.active
keep = [vg[n] for n in vg if any(n.startswith(p) for p in ("lowerarm_", "hand_", "index_", "middle_", "ring_", "pinky_", "thumb_", "calf_", "foot_", "ball_", "head", "neck_01"))]
kill = [v for v in b.verts if v.index >= 13380 or sum(v[dl].get(k, 0) for k in keep) < .35]
bmesh.ops.delete(b, geom=kill, context='VERTS'); b.to_mesh(bm.data); b.free()
sm = bm.modifiers.new("s", "SUBSURF"); sm.levels = sm.render_levels = 1
m = bpy.data.materials.new("skin"); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; t = m.node_tree.nodes.new("ShaderNodeTexImage")
t.image = bpy.data.images.load(os.path.join(MH, "skins/old_asian_male/old_lightskinned_male_diffuse2.png")); m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
bm.data.materials.clear(); bm.data.materials.append(m)
for q in bm.data.polygons: q.material_index = 0; q.use_smooth = True
for o in ("Tongue", "Teeth", "Eyebrows", "Eyelashes"): bpy.data.objects[o].hide_render = True
setup_render(700, 700, 48, "soft")
h = (.27, -.09, .78)
shot("limb_hand0.jpg", h, 0, .8, lens=70); shot("limb_hand90.jpg", h, 90, .8, lens=70); shot("limb_hand40.jpg", h, 40, .8, lens=70); shot("limb_hand-90.jpg", h, -80, .8, lens=70)
shot("limb_all0.jpg", (0, 0, .85), 0, 3.4); shot("limb_all60.jpg", (0, 0, .85), 60, 3.4); shot("limb_feet.jpg", (0, -.06, .06), 35, .9, height=.6, lens=70); shot("limb_all90.jpg", (0, 0, .85), 90, 3.4)
