"""Stage A: tunic dropped over him with arms out; arms come down; free hang. args: h  -> clothA_<h>.npz"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import tunic, meshcache, anim
from skel import axang, align
h = float(argv()[0]); wipe(); s = anim.S(); tn = tunic.build(h); P, side = tn["P"], tn["side"]; print("verts", len(P), "faces", len(tn["F"]))
SC = bpy.context.scene; SC.render.fps = 24
# body collider: arms out (T) for 12 frames, then down over 40, then rest
def pose(k):   # k = 1 arms out, 0 rest
    R = np.tile(np.eye(3), (len(s.names), 1, 1))
    for sd, x in (("l", 1), ("r", -1)):
        A = axang((0, 1, 0), -x*72*k); f = s.dir("lowerarm_"+sd, "hand_"+sd); u = s.dir("upperarm_"+sd, "lowerarm_"+sd); B = A@axang(np.cross(f, u), 14*k)
        C = axang((0, 1, 0), -x*12*k)
        for i, n in enumerate(s.names):
            if n[-2:] == "_"+sd and n.split("_")[0] in ("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb"): R[i] = A if n.startswith("upper") else B
        R[s.ix["clavicle_"+sd]] = C
    _, T = s.fk(R[None], np.zeros((1, 3))); M = np.concatenate([R, T[0][:, :, None]], 2)
    A = np.tensordot(s.W, M, axes=(1, 0)); return np.einsum('nij,nj->ni', A[:, :, :3], s.body)+A[:, :, 3]
NF = 130; fr = []
for f in range(NF): k = 1-anim.smooth((f-14)/46); fr.append(pose(k))
fr = np.array(fr)
hand = s.W[:, [i for i, n in enumerate(s.names) if n.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb")]].sum(1) > .5
keep = ~hand & (s.body[:, 2] < 1.502); rem = -np.ones(len(keep), int); rem[keep] = np.arange(keep.sum()); Fb = [list(rem[f]) for f in s.faces if keep[f].all()]
fr = fr[:, keep]; mdd = os.path.join(SRC, "bodyA.mdd"); meshcache.write_mdd(mdd, fr, 24)
me = bpy.data.meshes.new("Body"); me.from_pydata(fr[0].tolist(), [], Fb); bo = bpy.data.objects.new("Body", me); SC.collection.objects.link(bo)
meshcache.add(bo, mdd); c = bo.modifiers.new("col", "COLLISION"); bo.collision.thickness_outer = .004; bo.collision.thickness_inner = .05; bo.collision.cloth_friction = 2; bo.collision.damping = .3; bo.collision.use_culling = True; bo.collision.use_normal = True
from mathutils.bvhtree import BVHTree
bvh = BVHTree.FromPolygons(fr[0].tolist(), Fb)
def push(v, gap=.009):
    out = v.copy()
    for i, p in enumerate(v):
        q, n, _, dd = bvh.find_nearest(p, .2)
        if q is None: continue
        sd = (Vector(p)-q).dot(n)
        if sd < gap: out[i] = np.array(q+n*gap)
    return out
start, pc = tunic.start_shape(tn, 600, push); print("still inside:", int((np.linalg.norm(push(start, .002)-start, axis=1) > 1e-6).sum())); print("start edge length ratio 1/50/99", pc)
me = bpy.data.meshes.new("Tunic"); me.from_pydata(start.tolist(), [], tn["F"].tolist()); to = bpy.data.objects.new("Tunic", me); SC.collection.objects.link(to)
from clothset import settings
cm = settings(to, h, selfcol='self' in argv(), sew=False)
if tunic.LEN > 1.2: cm.settings.quality = 14; cm.collision_settings.collision_quality = 10      # a long skirt is heavy enough to drag the shoulders through the body at the usual accuracy
cm.point_cache.frame_start = 1; cm.point_cache.frame_end = NF; SC.frame_end = NF
t0 = time.time(); last = 0; dg = bpy.context.evaluated_depsgraph_get
for f in range(1, NF+1):
    SC.frame_set(f)
    if f % 10 == 0 or f in (1, 2, 5): e = co(to.evaluated_get(dg()).data); mv = np.linalg.norm(e-last, axis=1).mean()*100; last = e; print(f, "mm/frame %.2f" % mv, "t %.1f" % (time.time()-t0), "z", e[:, 2].min().round(3), e[:, 2].max().round(3), "x", e[:, 0].min().round(3), e[:, 0].max().round(3), flush=True)
e = co(to.evaluated_get(dg()).data); np.savez(os.path.join(SRC, "clothA_%g.npz" % (h*1000)), v=e, start=start)
E, L0 = tunic.pattern_pairs(tn); L = np.linalg.norm(e[E[:, 0]]-e[E[:, 1]], axis=1); print("stretch pct 1/50/95/99", np.percentile(L/L0, [1, 50, 95, 99]).round(3))
