"""Renders the exported file itself. look_glb.py person|person_far <light> shot [shot ...]
shot = name:clip:seconds:azimuth:distance:height:lens:WxH[:samples]   camera looks level at `height`; name "walkstrip" makes 8 frames"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
a = argv(); wipe(); bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, "build", a[0]+".glb")); setup_render(800, 1200, 96, a[1]); SC = bpy.context.scene; SC.render.fps = 30; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); print("ACTIONS", [x.name for x in bpy.data.actions])
if arm.animation_data: [arm.animation_data.nla_tracks.remove(t) for t in list(arm.animation_data.nla_tracks)]
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith("Ico"): o.hide_render = True
def pose(clip, sec):
    act = next(x for x in bpy.data.actions if x.name.split(".")[0] == clip or x.name.startswith(clip+"_") or x.name == clip); arm.animation_data_create(); arm.animation_data.action = act
    if hasattr(act, "slots") and len(act.slots): arm.animation_data.action_slot = act.slots[0]
    f = sec*30*(SC.render.fps/30); SC.frame_set(int(f), subframe=f-int(f))
if "sss" in a[1:2][0]: pass
for sh in a[2:]:
    q = sh.split(":"); nm, clip, sec, az, dist, h, lens, wh = q[:8]; w, hh = map(int, wh.split("x")); SC.cycles.samples = int(q[8]) if len(q) > 8 else 96
    for m in [m.split("=") for m in q[9:]]:
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.data.shape_keys and m[0] in o.data.shape_keys.key_blocks: o.data.shape_keys.key_blocks[m[0]].value = float(m[1])
    if nm == "walkstrip":
        for i in range(8): pose(clip, 1.3*i/8); shot("strip_%d.jpg" % i, (0, 0, .86), float(az), float(dist), float(h), float(lens), w, hh)
    else: pose(clip, float(sec)); shot("p_%s_%s.jpg" % (nm, a[1]), (0, 0 if float(dist) > 1.2 else -.05, .88 if float(dist) > 1.8 else 1.40 if nm.startswith('neck') else float(h)), float(az), float(dist), float(h), float(lens), w, hh)
