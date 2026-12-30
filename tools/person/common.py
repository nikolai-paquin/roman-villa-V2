"""Shared helpers for the steward build. Every script is run by tools/person/run.sh inside an isolated Blender."""
import bpy, os, sys, math, gzip
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BASE = os.path.join(ROOT, "sources", "person"); SRC = os.environ.get("PERSON_SRC") or BASE
OUT = os.path.join(ROOT, "public", "proof", "person")
MH = os.path.join(SRC, "mh")
TEX = os.path.join(SRC, "tex")
REN = os.path.join(SRC, "renders")
BVH = os.path.join(ROOT, "sources", "cmu-mocap")
for d in (SRC, OUT, TEX, REN): os.makedirs(d, exist_ok=True)

def argv():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

def mpfb():
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True, persistent=False)
    from bl_ext.user_default.mpfb import services
    return services

MPFB_DATA = os.path.join(BASE, "blender-home", "extensions", "user_default", "mpfb", "data")

def read_target(rel):
    """MakeHuman target -> (idx, delta in Blender axes, metres at scale 0.1)"""
    p = os.path.join(MPFB_DATA, "targets", rel + ".target.gz")
    idx, d = [], []
    with gzip.open(p, "rt") as f:
        for l in f:
            if l.startswith("#") or not l.strip(): continue
            a = l.split()
            idx.append(int(a[0])); x, y, z = map(float, a[1:4]); d.append((x*.1, -z*.1, y*.1))
    return np.array(idx, int), np.array(d, float).reshape(-1, 3)

def wipe():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def save(name):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SRC, name), compress=True)

def load(name):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(SRC, name))

def co(obj_or_mesh):
    me = obj_or_mesh.data if hasattr(obj_or_mesh, "data") else obj_or_mesh
    a = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)

def set_co(me, a):
    me.vertices.foreach_set("co", np.asarray(a, dtype=np.float32).ravel()); me.update()

def gpu():
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = (d.type == 'METAL')
    s.cycles.device = 'GPU'

def setup_render(w=1000, h=1400, samples=96, light="soft"):
    s = bpy.context.scene; gpu()
    s.cycles.samples = samples; s.cycles.transparent_max_bounces = 96; s.cycles.max_bounces = 10; s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
    for o in [o for o in s.objects if o.name.startswith("RIG_")]: bpy.data.objects.remove(o, do_unlink=True)
    wld = bpy.data.worlds.new("RIG_world"); s.world = wld; wld.use_nodes = True
    nt = wld.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    ramp = nt.nodes.new("ShaderNodeValToRGB"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -1; mp.inputs[2].default_value = 1
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position = 0.45; e[0].color = (.20, .16, .12, 1); e[1].position = 1; e[1].color = (.36, .52, .85, 1)
    m = ramp.color_ramp.elements.new(0.52); m.color = (.80, .80, .78, 1)
    sun = bpy.data.lights.new("RIG_sun", 'SUN'); so = bpy.data.objects.new("RIG_sun", sun); s.collection.objects.link(so)
    if light == "soft":
        bg.inputs[1].default_value = 0.9; sun.energy = 1.7; sun.angle = math.radians(35); sun.color = (1, .95, .88)
        so.rotation_euler = Euler((math.radians(48), 0, math.radians(38)))
    else:
        bg.inputs[1].default_value = 0.38; sun.energy = 5.2; sun.angle = math.radians(.55); sun.color = (1, .93, .82)
        so.rotation_euler = Euler((math.radians(42), 0, math.radians(-52)))
    if "RIG_floor" not in bpy.data.objects:
        me = bpy.data.meshes.new("RIG_floor"); r = 6
        me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)])
        fo = bpy.data.objects.new("RIG_floor", me); s.collection.objects.link(fo)
        mt = bpy.data.materials.new("RIG_floor"); mt.use_nodes = True
        b = mt.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.42, .38, .33, 1); b.inputs["Roughness"].default_value = .9
        me.materials.append(mt)

def shot(path, target, az, dist=2.0, height=None, lens=50, w=None, h=None, crop=None):
    """az in degrees: 0 = in front of him (he faces -Y in Blender), 90 = his left side."""
    s = bpy.context.scene
    if w: s.render.resolution_x = w
    if h: s.render.resolution_y = h
    cam = bpy.data.objects.get("RIG_cam")
    if not cam:
        cam = bpy.data.objects.new("RIG_cam", bpy.data.cameras.new("RIG_cam")); s.collection.objects.link(cam)
    s.camera = cam; cam.data.lens = lens; cam.data.sensor_width = 36; cam.data.sensor_fit = 'AUTO'; cam.data.clip_start = .02
    a = math.radians(az); t = Vector(target)
    p = Vector((t.x + dist*math.sin(a), t.y - dist*math.cos(a), height if height is not None else t.z))
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()
    s.render.filepath = path if os.path.isabs(path) else os.path.join(REN, path)
    bpy.ops.render.render(write_still=True)
