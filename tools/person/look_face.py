"""look_face.py tag views [light] [morph=value ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
a = argv(); wipe(); obs = [build(n) for n in ("head", "eyeballs", "face_detail", "hair")]; light = "soft"
for x in a[2:]:
    if "=" in x:
        k, v = x.split("=")
        for o in obs:
            if o.data.shape_keys and k in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[k].value = float(v)
    else: light = x
setup_render(900, 1100, 128, light)
for v in a[1].split(","):
    if v == "eye": shot("look_%s_eye.jpg" % a[0], (.0, -.14, 1.602), 8, .55, 1.602, 85, 1400, 600)
    else: shot("look_%s_%s.jpg" % (a[0], v), (0, -.06, 1.585), float(v), .95, 1.60, 85, 900, 1100)
