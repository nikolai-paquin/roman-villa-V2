"""Stage B: gather the waist, lift it to make the blouse, close the belt over it, settle. args: h -> clothB_<h>.npz"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import tunic, meshcache, anim
from waist import *
from clothset import settings
h = float(argv()[0]); wipe(); s = anim.S(); to_ = tunic.build(h); P = to_["P"]
z0 = np.load(os.path.join(SRC, "clothA_%g.npz" % (h*1000))); v0 = z0["v"]; SC = bpy.context.scene; SC.render.fps = 24
arm_ = s.W[:, [i for i, n in enumerate(s.names) if n[-2:] in ("_l", "_r") and n.split("_")[0] in ("clavicle", "upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")]].sum(1) > .3; path = Path(s.body, s.faces[~arm_[s.faces].any(1)]); print("waist girth %.3f" % path.per)
hand = s.W[:, [i for i, n in enumerate(s.names) if n.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb")]].sum(1) > .5
keep = ~hand & (s.body[:, 2] < 1.502); rem = -np.ones(len(keep), int); rem[keep] = np.arange(keep.sum())
me = bpy.data.meshes.new("Body"); me.from_pydata(s.body[keep].tolist(), [], [list(rem[f]) for f in s.faces if keep[f].all()]); bo = bpy.data.objects.new("Body", me); SC.collection.objects.link(bo)
def collider(o, t, fr):
    o.modifiers.new("col", "COLLISION"); c = o.collision; c.thickness_outer = t; c.thickness_inner = .03; c.cloth_friction = fr; c.damping = .2; c.use_culling = True; c.use_normal = o.name == "Body"
collider(bo, .004, 1)
# --- pinned rows and their target
NC, NF = 40, 210; g = to_["grid"]; jb = int(round(tunic.BELT_S/h)); hw = max(0, int(round(.009/h))); rows = range(jb-hw, jb+hw+1); nx = to_["nx"]
pins = []; tgt = np.zeros((len(P), 3)); 
for sd in (0, 1):
    amp, tan = pleats(nx+1, h, GB["seed"]+sd); edge = np.minimum(1, np.minimum(np.arange(nx+1), nx-np.arange(nx+1))*h/.03); amp = amp*edge; tan = tan*edge
    u = np.linspace(-1, 1, nx+1); u = u+.05*np.sin(np.pi*u*2)      # slightly fuller at the front and back centre
    phi = u*np.pi/2 if sd == 0 else np.pi-u*np.pi/2
    # equal arc length rather than equal angle
    fine = np.linspace(-np.pi/2, np.pi/2, 400)+(0 if sd == 0 else np.pi); pp = path.at(fine); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]; arc /= arc[-1]
    a = (u+1)/2; a = a if sd == 0 else 1-a; per = path.per/2; phi = np.interp(a+tan/per*(1 if sd == 0 else -1), arc, fine)
    for j in rows:
        q = path.at(phi, .0045+GATHER*amp); q[:, 2] += (jb-j)*h*.95; tgt[g[sd, :, j]] = q; pins += list(g[sd, :, j])
pins = np.unique(pins); c2 = path.c
def cyl(p): d = p[:, :2]-c2; return np.arctan2(d[:, 0], -d[:, 1]), np.hypot(d[:, 0], d[:, 1]), p[:, 2]
a0, r0, h0 = cyl(v0[pins]); a1, r1, h1 = cyl(tgt[pins]); da = (a1-a0+np.pi) % (2*np.pi)-np.pi
rmin = np.interp(a0, np.r_[path.ph, np.pi], np.r_[path.r, path.r[0]])
frames = np.tile(v0, (NC+1, 1, 1))
for f in range(NC+1):
    k = anim.smooth(f/NC); a = a0+da*k; r = r0*(1-k)+r1*k; z = h0*(1-k)+h1*k
    frames[f, pins] = np.stack([r*np.sin(a)+c2[0], -r*np.cos(a)+c2[1], z], 1)
mdd = os.path.join(SRC, "pinB_%g.mdd" % (h*1000)); meshcache.write_mdd(mdd, np.concatenate([frames, np.repeat(frames[-1:], NF-NC-1, 0)]))
# --- belt collider closing in
nb = 160; ph = np.linspace(-np.pi, np.pi, nb, endpoint=False); inn = GATHER+.0045+.002
row = v0[np.abs(v0[:, 2]-Z_BELT) < .06]; ra, rr, _ = cyl(row); far = np.array([rr[np.abs((ra-p+np.pi) % (2*np.pi)-np.pi) < .12].max(initial=.2) for p in ph])+.05; far = np.maximum(far, np.convolve(np.r_[far[-4:], far, far[:4]], np.ones(9)/9, "valid"))
def ring(k):
    o = (far-np.interp(ph, path.ph, path.r))*(1-k)+inn*k; R_ = []
    for dr, dz in ((0, -BW/2), (.004, -BW/2), (.004, BW/2), (0, BW/2)): q = path.at(ph, o+dr); q[:, 2] += dz; R_.append(q)
    return np.concatenate(R_)
bf = np.array([ring(anim.smooth((f-3)/NC)) for f in range(NF)]); bm_ = os.path.join(SRC, "beltB.mdd"); meshcache.write_mdd(bm_, bf)
me = bpy.data.meshes.new("Belt"); me.from_pydata(bf[0].tolist(), [], [(a*nb+i, a*nb+(i+1) % nb, ((a+1) % 4)*nb+(i+1) % nb, ((a+1) % 4)*nb+i) for a in range(4) for i in range(nb)]); be = bpy.data.objects.new("Belt", me); SC.collection.objects.link(be); meshcache.add(be, bm_); collider(be, .002, 3)
# --- cloth
me = bpy.data.meshes.new("Tunic"); me.from_pydata(v0.tolist(), [], to_["F"].tolist()); to = bpy.data.objects.new("Tunic", me); SC.collection.objects.link(to)
rest = z0["start"]
to.shape_key_add(name="Basis"); rk = to.shape_key_add(name="rest"); rk.data.foreach_set("co", rest.astype(np.float32).ravel()); rk.value = 0
vg = to.vertex_groups.new(name="pin"); vg.add([int(i) for i in pins], 1, 'REPLACE'); meshcache.add(to, mdd)
near = [int(i) for sd in (0, 1) for j in range(max(0, jb-int(round(.03/h))), jb+int(round(.03/h))+1) for i in g[sd, :, j]]
ns = to.vertex_groups.new(name="noself"); ns.add(near, 1, 'REPLACE')
q_ = tgt[g[0, :, jb]]; print("gather path ratio %.2f" % (np.linalg.norm(np.diff(q_, axis=0), axis=1).sum()/(nx*h)))
cm = settings(to, h, selfcol='self' in argv(), sew=False)
if tunic.LEN > 1.2: cm.settings.quality = 10; cm.collision_settings.collision_quality = 6
cm.collision_settings.vertex_group_self_collisions = "noself"; cm.settings.rest_shape_key = rk; cm.settings.vertex_group_mass = "pin"; cm.settings.pin_stiffness = 60; cm.point_cache.frame_end = NF; SC.frame_end = NF
t0 = time.time(); last = 0
for f in range(1, NF+1):
    SC.frame_set(f)
    if f % 15 == 0 or f in (1, 2, 5): e = co(to.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); mv = np.linalg.norm(e-last, axis=1).mean()*1000/15 if f > 14 and f % 15 == 0 else 0; last = e; print(f, "t %.1f" % (time.time()-t0), "mm/frame %.2f" % mv, "z", e[:, 2].min().round(3), e[:, 2].max().round(3), "x", e[:, 0].min().round(3), e[:, 0].max().round(3), flush=True)
    if f > NF-24: acc = (acc+co(to.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)) if f > NF-23 else co(to.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    if f in (NF-20, NF): e2 = co(to.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); prev = e2 if f < NF else prev
e2 = acc/24   # average of the last second: removes the solver's residual shiver
E, L0 = tunic.pattern_pairs(to_); L = np.linalg.norm(e2[E[:, 0]]-e2[E[:, 1]], axis=1); print("stretch pct 1/50/95/99", np.percentile(L/L0, [1, 50, 95, 99]).round(3), "still moving mm", (np.linalg.norm(e2-prev, axis=1).mean()*1000).round(2))
np.savez(os.path.join(SRC, "clothB_%g.npz" % (h*1000)), v=e2, belt=bf[-1], start=rest)
