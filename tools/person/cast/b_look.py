"""Looks at the exported person with a clip playing. b_look.py <id> <out.jpg> WxH shot [shot ...]    all shots go on one sheet, 4 to a row
shot = light:clip:seconds:azimuth:distance:camera height:look-at height:lens[:morph=v]      light: day | sun | lamp    azimuth 0 = front, 90 = his left"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from common import *; import time
a = argv(); who, out, (W, H) = a[0], a[1], map(int, a[2].split("x")); wipe(); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, "build", "house", "test_"+who+".glb")); SC = bpy.context.scene; SC.render.fps = 30; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data: [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith("Ico"): o.hide_render = True
def lamp_rig():
    setup_render(W, H, 64, "soft"); w = SC.world.node_tree.nodes; bg = next(n for n in w if n.type == 'BACKGROUND'); [SC.world.node_tree.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value = (.030, .040, .070, 1); bg.inputs[1].default_value = .35; bpy.data.objects["RIG_sun"].data.energy = 0
    for i, (x, y, z, e) in enumerate(((-.85, -1.05, 1.45, 26), (1.7, -.35, 1.15, 14))): L = bpy.data.lights.new("RIG_lamp%d" % i, 'POINT'); L.energy = e; L.color = (1, .56, .22); L.shadow_soft_size = .02; o = bpy.data.objects.new("RIG_lamp%d" % i, L); o.location = (x, y, z); SC.collection.objects.link(o)
def pose(clip, sec):
    for b in arm.pose.bones: b.matrix_basis.identity()      # a joint without a track in this clip stands at rest
    act = min((x for x in bpy.data.actions if x.name.startswith(clip)), key=lambda x: (x.name != clip, x.name.split(".")[0] != clip, not x.name.startswith(clip+"_Fig"), len(x.name))); arm.animation_data_create(); arm.animation_data.action = act
    if hasattr(act, "slots") and len(act.slots): arm.animation_data.action_slot = act.slots[0]
    f = sec*30; SC.frame_set(int(f), subframe=f-int(f))
import json; META = json.load(open(os.path.join(BASE, "clips", "clips.json")))["clips"]
def furniture(clip):      # what the clip sits, lies or works on, as plain blocks
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("REST")]
    for q in META.get(clip, {}).get("rests", []): (x, y, z), (w, h, d) = q["at"], q["size"]; lo = 0 if q["kind"] in ("seat", "hearth") else y-h/2; bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -z, (q["top"]+lo)/2)); o = bpy.context.object; o.name = "REST"; o.scale = (w, d, q["top"]-lo); m = bpy.data.materials.get("REST") or bpy.data.materials.new("REST"); m.diffuse_color = (.3, .2, .12, 1); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.20, .12, .07, 1); o.data.materials.append(m)
last = None; files = []; t0 = time.time()
for k, sh in enumerate(a[3:]):
    q = sh.split(":"); light, clip, sec, az, dist, ch, lh, lens = q[:8]; [o.data.shape_keys.key_blocks.__getitem__(m.split("=")[0]).__setattr__("value", float(m.split("=")[1])) for m in q[8:] for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys]
    if light != last: lamp_rig() if light == "lamp" else setup_render(W, H, 64, "soft" if light == "day" else "hard"); last = light; SC.cycles.device = 'GPU' if os.environ.get("GPU") else 'CPU'; SC.cycles.samples = int(os.environ.get("SPP", 40)); SC.cycles.transparent_max_bounces = 40; SC.cycles.max_bounces = 6; SC.view_settings.exposure = 1.1 if light == "lamp" else 0
    pose(clip, float(sec)); furniture(clip); f = os.path.join(REN, "_%d.jpg" % k); shot(f, (0, -.05 if float(dist) < 1.2 else 0, float(lh)), float(az), float(dist), float(ch), float(lens), W, H); files.append(f)
import subprocess; n = len(files); c = min(4, n) if n != 6 else 3
subprocess.run(["python3", "-c", "import sys; from PIL import Image; f=sys.argv[4:]; W,H,c=map(int,sys.argv[1:4]); r=-(-len(f)//c); o=Image.new('RGB',(W*c,H*r)); [o.paste(Image.open(p),(W*(i%c),H*(i//c))) for i,p in enumerate(f)]; o.save(f[0].replace('_0.jpg','_sheet.jpg'),quality=93)", str(W), str(H), str(c)]+files, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); os.replace(os.path.join(REN, "_sheet.jpg"), os.path.join(REN, out)); [os.remove(f) for f in files]; print("SHEET", os.path.join(REN, out), "%.0fs" % (time.time()-t0))
