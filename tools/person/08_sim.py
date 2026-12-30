"""Tunic in motion on the 12 mm grid. arg walk | stand. Starts from the settled 6 mm drape. -> sim_<name>.npz (v: F,V,3 float32; frames of each clip)"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import tunic, meshcache, anim; from waist import *; from clothset import settings; from skel import lbs
name = argv()[0]; h = .012; wipe(); s = anim.S(); SC = bpy.context.scene; SC.render.fps = 30
hf, tf, vf, sf, belt = tunic.drape(raw=True); tn, sub = tunic.to12(hf, tf); v0 = vf[sub]; rest = sf[sub]; print('drape', hf)
clip = lambda n: (lambda c: (c["R"], c["t"]))(np.load(os.path.join(SRC, "clips", n+".npz"))); B = len(s.names); I = np.tile(np.eye(3), (1, B, 1, 1)); Z3 = np.zeros((1, 3)); PRE = 45
def lead(R, t, n=PRE): w = anim.smooth(np.arange(n)/n); return anim.slerp(np.repeat(I, n, 0), np.repeat(R[:1], n, 0), w), t[:1]*w[:, None]
if name == "walk":
    R, t = clip("walk"); a, b = lead(R, t); NCY = 4; RR = np.concatenate([a]+[R]*NCY); TT = np.concatenate([b]+[t]*NCY); span = dict(walk=[PRE+len(R)*(NCY-1), PRE+len(R)*NCY])
else:
    R, t = clip("idle"); a, b = lead(R, t); L = [(a, b)]; n = PRE; span = {}
    def add(R_, t_, nm=None):
        global n
        if nm: span[nm] = [n, n+len(R_)]
        L.append((R_, t_)); n += len(R_)
    add(np.repeat(R[:1], 20, 0), np.repeat(t[:1], 20, 0)); add(R, t, "idle"); add(R[:20], t[:20], "idle_tail"); l1, l2 = clip("turn_left"); r1, r2 = clip("turn_right"); Q = anim.axang((0, 0, 1), 90)
    hold = lambda R_, t_, k, rot=None: (np.repeat(R_[-1:], k, 0), np.repeat(t_[-1:], k, 0))
    # from the short tail back to the first idle frame, turn left, wait, turn right (starting rotated), wait
    w = anim.smooth(np.arange(12)/12.); add(anim.slerp(np.repeat(R[19:20], 12, 0), np.repeat(R[:1], 12, 0), w), t[19:20]*(1-w[:, None])+t[:1]*w[:, None]); add(l1, l2, "turn_left"); add(*hold(l1, l2, 25))
    q1, q2 = np.einsum('ij,fbjk->fbik', Q, r1), r2.copy(); H0 = s.H[0]; q2 = (r2+H0)@Q.T-H0; add(q1, q2, "turn_right"); add(*hold(q1, q2, 25)); RR = np.concatenate([x[0] for x in L]); TT = np.concatenate([x[1] for x in L])
NF = len(RR); print("frames", NF, span)
def deform(v, W): P, T = s.fk(RR, TT); return np.stack([lbs(v, W, RR[f], T[f]) for f in range(NF)]) if False else np.einsum('vb,fbij,vj->fvi', W, RR, v, optimize=True)+np.einsum('vb,fbi->fvi', W, T)
hand = s.W[:, [i for i, n_ in enumerate(s.names) if n_.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb")]].sum(1) > .5; low = s.body[:, 2] < (.20 if tunic.LEN < 1.2 else .015)
keep = ~hand & ~low & (s.body[:, 2] < 1.502); rem = -np.ones(len(keep), int); rem[keep] = np.arange(keep.sum()); F = [list(rem[f]) for f in s.faces if keep[f].all()]
def cached(nm, v, W, faces):
    p = os.path.join(SRC, "sim_%s_%s.mdd" % (name, nm)); d = np.concatenate([deform(v[i:i+2000], W[i:i+2000]) for i in range(0, len(v), 2000)], 1); meshcache.write_mdd(p, d); me = bpy.data.meshes.new(nm); me.from_pydata(d[0].tolist(), [], faces); o = bpy.data.objects.new(nm, me); SC.collection.objects.link(o); meshcache.add(o, p); return o, d
def collider(o, t_, fr): o.modifiers.new("col", "COLLISION"); c = o.collision; c.thickness_outer = t_; c.thickness_inner = .03; c.cloth_friction = fr; c.damping = .2; c.use_culling = True; c.use_normal = o.name == "Body"
bo, _ = cached("Body", s.body[keep], s.W[keep], F); collider(bo, .004, 1)
WB = np.zeros(B); WB[s.ix["pelvis"]] = .5; WB[s.ix["spine_01"]] = .5; nb = len(belt)//4
be, _ = cached("Belt", belt, np.tile(WB, (len(belt), 1)), [(a*nb+i, a*nb+(i+1) % nb, ((a+1) % 4)*nb+(i+1) % nb, ((a+1) % 4)*nb+i) for a in range(4) for i in range(nb)]); collider(be, .002, 3)
g = tn["grid"]; jb = int(round(tunic.BELT_S/h)); pins = np.unique(np.concatenate([g[sd, :, j] for sd in (0, 1) for j in range(jb-1, jb+2)]))
me = bpy.data.meshes.new("Tunic"); me.from_pydata(v0.tolist(), [], tn["F"].tolist()); to = bpy.data.objects.new("Tunic", me); SC.collection.objects.link(to); to.shape_key_add(name="Basis"); rk = to.shape_key_add(name="rest"); rk.data.foreach_set("co", rest.astype(np.float32).ravel()); rk.value = 0
to.vertex_groups.new(name="pin").add([int(i) for i in pins], 1, 'REPLACE'); fr = np.repeat(v0[None], NF, 0); fr[:, pins] = deform(v0[pins], np.tile(WB, (len(pins), 1))); pm = os.path.join(SRC, "sim_%s_pin.mdd" % name); meshcache.write_mdd(pm, fr); meshcache.add(to, pm)
near = [int(i) for sd in (0, 1) for j in range(jb-3, jb+4) for i in g[sd, :, j]]; to.vertex_groups.new(name="noself").add(near, 1, 'REPLACE')
cm = settings(to, h, selfcol=True); st = cm.settings; cm.collision_settings.vertex_group_self_collisions = "noself"; st.rest_shape_key = rk; st.vertex_group_mass = "pin"; st.pin_stiffness = 60; st.time_scale = 1.05; st.quality = 12; cm.point_cache.frame_end = NF; SC.frame_end = NF
out = np.zeros((NF, len(v0), 3), np.float32); t0 = time.time()
for f in range(1, NF+1):
    SC.frame_set(f); out[f-1] = co(to.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    if f % 20 == 0: e = out[f-1]; print(f, "t %.0f" % (time.time()-t0), "z", e[:, 2].min().round(3), e[:, 2].max().round(3), "mm/frame %.1f" % (np.linalg.norm(out[f-1]-out[f-2], axis=1).mean()*1000), flush=True)
np.savez(os.path.join(SRC, "sim_%s.npz" % name), v=out, R=RR, t=TT, names=list(span), spans=np.array(list(span.values()))); [os.remove(os.path.join(SRC, "sim_%s_%s.mdd" % (name, k))) for k in ("Body", "Belt", "pin")]
