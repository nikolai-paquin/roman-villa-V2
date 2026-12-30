"""Cantilever test: a strip clamped at one end. Prints droop angle at 4.4 cm overhang and hanging stretch, for several stiffness values."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def strip(h, L, W, vertical, **kw):
    wipe(); SC = bpy.context.scene; nx = round(W/h); ny = round((L+.02)/h); V = []; F = []
    for j in range(ny+1):
        for i in range(nx+1): V.append((i*h, 0, -j*h) if vertical else (i*h, j*h-.02, 0))
    for j in range(ny):
        for i in range(nx): a = j*(nx+1)+i; F.append((a, a+1, a+nx+2, a+nx+1))
    me = bpy.data.meshes.new("s"); me.from_pydata(V, [], F); o = bpy.data.objects.new("s", me); SC.collection.objects.link(o)
    g = o.vertex_groups.new(name="pin"); V = np.array(V); g.add([i for i, v in enumerate(V) if (v[2] > -.02 if vertical else v[1] < h*.1)], 1, 'REPLACE')
    m = o.modifiers.new("c", "CLOTH"); s = m.settings; s.vertex_group_mass = "pin"; s.pin_stiffness = 50; s.quality = kw.get("q", 10); s.mass = kw['m']*(h/.012)**2; s.air_damping = 0; s.bending_model = 'ANGULAR'
    s.tension_stiffness = s.compression_stiffness = kw["t"]; s.shear_stiffness = kw['t']*.1; s.bending_stiffness = kw["b"]; s.bending_damping = kw.get('bd',0); s.tension_damping = s.compression_damping = s.shear_damping = kw.get('d', 0)
    m.collision_settings.use_collision = False; m.collision_settings.use_self_collision = False; m.point_cache.frame_end = 90
    for f in range(1, 91): SC.frame_set(f)
    e = co(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    if vertical: return (e[:, 2].min()-(-.02))/(-(L))
    tip = e[-(nx+1):].mean(0); base = np.array([0, 0, 0]); return math.degrees(math.atan2(-tip[2], tip[1]))
for h, m, t, b in ((.012, .3, 20, 1), (.012, .3, 20, 5), (.012, .3, 20, 15), (.012, .3, 20, 40), (.006, .3, 12, 1), (.006, .3, 12, 5), (.006, .3, 12, 15), (.006, .3, 12, 40)):
        d, bd, q = 3, .1, 8
        print("h", h, "m@12mm", m, "tens", t, "bend", b, "droop deg %.1f" % strip(h, .048, .048, False, m=m, t=t, b=b, d=d, bd=bd, q=q), "stretch %.3f" % strip(h, 1.0, .048, True, m=m, t=t, b=b, d=d, bd=bd, q=q), flush=True)
