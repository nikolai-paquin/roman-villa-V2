"""preview a tunic state over the limbs that will stay visible. args: npz h tag [clip frame]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import tunic, anim, bmesh
A = argv(); h = float(A[1]); tag = A[2]; views = A[3].split(",") if len(A) > 3 else ["0", "40", "180"]; light = A[4] if len(A) > 4 else "soft"
wipe(); s = anim.S(); tn = tunic.build(h); z = np.load(os.path.join(SRC, A[0])); v = z["v"]
def mesh(n, v, f, col, r=.8, sub=0):
    me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], [list(map(int, q)) for q in f]); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = col+(1,); p.inputs["Roughness"].default_value = r; me.materials.append(m)
    for q in me.polygons: q.use_smooth = True
    if sub: k = o.modifiers.new("s", "SUBSURF"); k.levels = k.render_levels = sub
    return o
ok = lambda n: n.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb", "lowerarm", "calf", "foot", "ball", "neck", "head")
vis = s.W[:, [i for i, n in enumerate(s.names) if ok(n)]].sum(1) > .3
rem = -np.ones(len(vis), int); rem[vis] = np.arange(vis.sum()); mesh("limbs", s.body[vis], [rem[f] for f in s.faces if vis[f].all()], (.45, .27, .18), .5, 1)
mesh("tunic", v, tn["F"], (.62, .55, .43), .9, 1 if h > .008 else 0)
if 'belt' in z:
    n = len(z['belt'])//4; mesh('belt', z['belt'], [(a*n+i, a*n+(i+1) % n, ((a+1) % 4)*n+(i+1) % n, ((a+1) % 4)*n+i) for a in range(4) for i in range(n)], (.09, .035, .015), .5)
setup_render(620, 900, 40, light)
for a in views: shot(f"cloth_{tag}_{a}.jpg", (0, 0, .88), float(a), 3.6, height=1.3, lens=62)
