"""b_act.py (called by act.py): the exported person, one clip pose per picture, with the held things and stand-ins from act.py's file"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from common import *; import subprocess, numpy as np
a = argv(); who, out, (W, H), D = a[0], a[1], map(int, a[2].split("x")), np.load(a[3]); wipe(); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, "build", "house", "test_"+who+".glb")); SC = bpy.context.scene; SC.render.fps = 30; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data: [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith("Ico"): o.hide_render = True
if os.environ.get("FLAT"):      # FLAT=1: the cloth by its surface alone, as the villa draws it where a lifted arm has turned a crushed fold round
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith("Tunic"): bpy.context.view_layer.objects.active = o; o.data.attributes.remove(o.data.attributes["custom_normal"]) if "custom_normal" in o.data.attributes else print("no own normals")
setup_render(W, H, 64, "soft"); SC.cycles.device = 'CPU'; SC.cycles.samples = int(os.environ.get("SPP", 32)); SC.cycles.transparent_max_bounces = 40; SC.cycles.max_bounces = 6; files = []
for k in range(int(D["n"])):
    l = D["l%d" % k]; e = np.r_[0, np.cumsum(l)]; fl = [D["f%d" % k][i:j].tolist() for i, j in zip(e[:-1], e[1:])]; m = bpy.data.meshes.new("T%d" % k); m.from_pydata(D["v%d" % k].tolist(), [], fl); o = bpy.data.objects.new("THING%d" % k, m); SC.collection.objects.link(o); o["shot"] = int(D["s%d" % k]); mt = bpy.data.materials.new("T%d" % k); mt.use_nodes = True; b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*[float(q)**2.2 for q in D["c%d" % k]], 1); b.inputs["Roughness"].default_value = .8; m.materials.append(mt)
for i, sh in enumerate(a[4:]):
    q = sh.split(":"); clip, sec, az, dist, ch, lh, lens = q[0], *map(float, q[1:7]); x = float(q[7]) if len(q) > 7 else 0.; y = -float(q[8]) if len(q) > 8 else 0.
    for b in arm.pose.bones: b.matrix_basis.identity()
    act = min((c for c in bpy.data.actions if c.name.startswith(clip)), key=lambda c: (c.name != clip, c.name.split(".")[0] != clip, not c.name.startswith(clip+"_Fig"), len(c.name))); arm.animation_data_create(); arm.animation_data.action = act
    if hasattr(act, "slots") and len(act.slots): arm.animation_data.action_slot = act.slots[0]
    f = sec*30; SC.frame_set(int(f), subframe=f-int(f))
    for o in bpy.data.objects:
        if o.name.startswith("THING"): o.hide_render = o["shot"] != i
    p = os.path.join(REN, "_a%d.jpg" % i); shot(p, (x, y, lh), az, dist, ch, lens, W, H); files.append(p)
n = len(files); c = min(5, n) if n not in (6, 8) else n//2
subprocess.run(["python3", "-c", "import sys; from PIL import Image; W,H,c=map(int,sys.argv[1:4]); out=sys.argv[4]; f=sys.argv[5:]; r=-(-len(f)//c); o=Image.new('RGB',(W*c,H*r)); [o.paste(Image.open(p),(W*(i%c),H*(i//c))) for i,p in enumerate(f)]; o.save(out,quality=92)", str(W), str(H), str(c), out]+files, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); [os.remove(f) for f in files]; print("SHEET", out)
