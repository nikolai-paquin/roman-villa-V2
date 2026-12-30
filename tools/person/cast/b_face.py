"""b_face.py out.jpg view...: the head parts of one person before anything else is made. view = light:az:dist:lens[:morph=v]   light day|sun|lamp"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from scene import *; import subprocess; a = argv(); wipe(); SC = bpy.context.scene; SZ = 640
names = [n for n in ("head", "eyeballs", "face_detail", "hair", "hairdo", "scarf", "extras") if os.path.exists(os.path.join(PARTS, n+".pkl"))]; obs = [build(n) for n in names]; fl = []
for k, v in enumerate(a[1:]):
    q = v.split(":"); li, az, di, le = q[0], float(q[1]), float(q[2]), float(q[3])
    for o in obs:
        if o.data.shape_keys:
            for b in o.data.shape_keys.key_blocks: b.value = 0
            for m in q[4:]: n, x = m.split("="); o.data.shape_keys.key_blocks[n].value = float(x)
    setup_render(SZ, SZ, 48, "hard" if li == "sun" else "soft"); SC.cycles.device = 'GPU' if os.environ.get("GPU") else 'CPU'; SC.cycles.max_bounces = 6; SC.cycles.transparent_max_bounces = 40; bpy.data.objects["RIG_floor"].hide_render = True; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith("LAMP")]
    if li == "lamp":
        w = SC.world.node_tree.nodes; bg = next(n for n in w if n.type == 'BACKGROUND'); [SC.world.node_tree.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value = (.03, .04, .07, 1); bg.inputs[1].default_value = .35; bpy.data.objects["RIG_sun"].data.energy = 0; SC.view_settings.exposure = 1.1
        for i, (x, y, z, e) in enumerate(((-.85, -1.05, 1.45, 26), (1.7, -.35, 1.15, 14))): L = bpy.data.lights.new("LAMP%d" % i, 'POINT'); L.energy = e; L.color = (1, .56, .22); L.shadow_soft_size = .02; o = bpy.data.objects.new("LAMP%d" % i, L); o.location = (x, y, z); SC.collection.objects.link(o)
    else: SC.view_settings.exposure = 0
    f = os.path.join(REN, "_f%d.jpg" % k); shot(f, (0, -.045, 1.585), az, di, 1.60, le, SZ, SZ); fl.append(f)
subprocess.run(["python3", "-c", "import sys; from PIL import Image; f=sys.argv[2:]; o=Image.new('RGB',(640*len(f),640)); [o.paste(Image.open(p),(640*i,0)) for i,p in enumerate(f)]; o.save(sys.argv[1],quality=93)", os.path.join(REN, a[0])]+fl, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); [os.remove(f) for f in fl]; print("SHEET", os.path.join(REN, a[0]))
