"""b_sim.py chain [clip ...]: the family's model garment (WHO=steward: tunic, WHO=hairdresser: dress) played through a group of clips, with seat, couch, bed and floor as solids.
Loops run at 15 pictures a second, the once-only clips at 30. -> sources/person/family/sim_<fam>_<chain>.npz: per clip <name>_v (F, game points, 3), <name>_f (clip frame of each picture), points in the order of bank.order()"""
import sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from common import *; import json, tunic, meshcache, anim, cast; from waist import *; from clothset import settings; from bank import rows_of, order
CH = dict(seat=[("sit_down", None, "SIT"), ("sit", "SIT", 0), ("sit_talk", "SIT", 0), ("sit_read", "SIT", 0), ("sit_write", "SIT", 0), ("sit_eat", "SIT", 0), ("sit_sew", "SIT", 0)], couch=[("recline", "SETTLE", "COUCH"), ("get_on", None, "to COUCH"), ("recline", "COUCH", 0), ("recline_eat", "COUCH", 0), ("recline_talk", "COUCH", 0), ("sleep", "SETTLE", "BED"), ("lie_down", "COUCH", "to BED"), ("sleep", "BED", 0)],
    talk=[(n, None, 0) for n in ("talk_a", "talk_b", "listen", "tally", "lean", "dress_hair")], work=[(n, None, 0) for n in ("sweep", "table_work", "stir", "knead", "wipe")], tend=[(n, None, 0) for n in ("pick", "carry", "shoulder", "lantern", "tend")], stand=[(n, None, 0) for n in ("idle", "turn_left", "turn_right", "walk")],
    harvest=[(n, None, 0) for n in ("tread", "climb", "heave", "tip", "load", "winch")], harvest2=[(n, None, 0) for n in ("fill", "pour", "amphora", "lead", "scoop", "fork")], hens=[(n, None, 0) for n in ("fill", "pour", "amphora", "feed", "grind")],
    garden=[(n, None, 0) for n in ("cut", "clip", "rake", "hoe", "water", "scatter", "call", "stoop", "thumbs")], vines=[(n, None, 0) for n in ("cut", "hip")],
    evening=[(n, None, 0) for n in ("serve", "light", "play_pipes", "peer")], arms=[(n, None, 0) for n in ("arms", "stick")], watch=[(n, None, 0) for n in ("guard", "command", "drill")], seat_b=[("sit_down", None, "SIT"), ("sit_drink", "SIT", 0), ("sit_clap", "SIT", 0), ("play_lyre", "SIT", 0)], couch_b=[("recline", "SETTLE", "COUCH"), ("get_on", None, "to COUCH"), ("recline_drink", "COUCH", 0)])
# (clip, state it starts from (None = hanging on the standing body), state it leaves behind). From a sitting or lying state the skirt is carried by the legs as it settled: a lap stays a lap, however long somebody sits
ch = argv()[0]; KIND = ch.split("_")[0]; ONLY = argv()[1:]; fam = cast.CAST[os.environ["WHO"]]["family"]; h = float(os.environ.get("GRID", .024)); s = anim.S(); B = len(s.names); META = json.load(open(os.path.join(BASE, "clips", "clips.json")))["clips"]; TAIL, HOLD = 10, 26; FD = os.path.join(BASE, "family"); LONG = tunic.LEN > 1.2; PID = "%s_%s" % (fam, ch)
hf, tf, vf, sf, belt = tunic.drape(raw=True); t12, sub = tunic.to12(hf, tf); tn = tunic.build(h); KG = int(round(h/.012)); m_ = np.zeros(len(tn["P"]), int); [m_.__setitem__(tn["grid"][sd].ravel(), t12["grid"][sd][::KG, ::KG][:tn["nx"]+1, :tn["nz"]+1].ravel()) for sd in (0, 1)]; V0, rest = vf[sub][m_], sf[sub][m_]; g = tn["grid"]; jb = int(round(tunic.BELT_S/h)); E, L0 = tunic.pattern_pairs(tn)
j12 = int(round(tunic.BELT_S/.012)); rw = rows_of(j12, t12["nz"]); _, pos, _ = order(t12["grid"], np.arange(t12["nx"]+1), rw); ps = np.array([(sd, i, rw[j]) for sd, i, j in pos]); a_, b_ = ps[:, 1]/KG, np.minimum(ps[:, 2]/KG, tn["nz"]); i0, j0 = np.minimum(a_.astype(int), tn["nx"]-1), np.minimum(b_.astype(int), tn["nz"]-1); fa, fb = a_-i0, b_-j0; IQ = [(g[ps[:, 0], i0+p, j0+q], ((fa if p else 1-fa)*(fb if q else 1-fb))[:, None]) for p in (0, 1) for q in (0, 1)]; game = lambda e: sum(e[i]*w for i, w in IQ)      # game points between the simulated ones
hand = s.W[:, [i for i, n_ in enumerate(s.names) if n_.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb")]].sum(1) > .5; keep = ~hand & (s.body[:, 2] > (.015 if LONG else .10)) & (s.body[:, 2] < 1.502); low_ = s.W[:, [i for i, n_ in enumerate(s.names) if n_.startswith("lowerarm")]].sum(1) > .5      # forearms push the cloth but do not drag it along; thighs and trunk hold it
WB = np.zeros(B); WB[s.ix["pelvis"]] = .5; WB[s.ix["spine_01"]] = .5; BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; box = lambda c, d: np.array([[c[0]+a*d[0]/2, c[1]+b_*d[1]/2, c[2]+e*d[2]/2] for a in (-1, 1) for b_ in (-1, 1) for e in (-1, 1)]); rowof = np.zeros(len(V0), int); [rowof.__setitem__(g[sd, :, j], j) for sd in (0, 1) for j in range(tn["nz"]+1)]
SHOT = {q.split("=")[0]: [int(x) for x in q.split("=")[1].split("/")] for q in os.environ.get("SHOT", "").split(",") if q}; STATE = {}; OUT = {}; sheet = []; LEGS = dict(climb=float(os.environ.get("LEGS", .44)))
def clip(c): z = np.load(os.path.join(BASE, "clips", c+".npz")); return z["R"], z["t"], bool(z["loop"])
def carried(v, R, t, raw=False):
    """skin weights for cloth points lying on the posed body, so that they go where the skin under them goes"""
    P, T = s.fk(R[None], t[None]); T = T[0]; b = np.einsum('nb,bij,nj->ni', s.W, R, s.body)+s.W@T; q = np.where(keep & ~low_)[0]; from mathutils.kdtree import KDTree; kd = KDTree(len(q)); [kd.insert(b[i], k) for k, i in enumerate(q)]; kd.balance(); W = np.zeros((len(v), B))
    for i, p in enumerate(v):
        for c_, k, d in kd.find_n(p, 8): W[i] += s.W[q[k]]/(d+.01)**2
    W /= W.sum(1, keepdims=True)
    if raw: return W
    k = np.clip((rowof-jb)*h/.10, 0, 1)[:, None]; return WB*(1-k)+W*k
def tube():
    """the skirt of somebody who lies down: pulled over the knees, drawn close round both legs and tucked in between them at the hem; still on the standing body, bound to thighs and shins"""
    W = carried(V0, np.tile(np.eye(3), (B, 1, 1)), np.zeros(3)); v = V0.copy(); sk = rowof >= jb; zh = max(V0[:, 2].min(), .06) if LONG else .27; hem0 = V0[sk][:, 2].min(); z = np.where(sk, GZ-(GZ-V0[:, 2])*(GZ-zh)/(GZ-hem0), V0[:, 2]); leg = s.body[(s.body[:, 2] < 1.1) & keep & ~low_]; NX = tn["nx"]; from waist import hull
    for j in range(jb, tn["nz"]+1):
        zj = float(np.median(z[np.r_[g[0, :, j], g[1, :, j]]])); q = leg[np.abs(leg[:, 2]-zj) < .022][:, :2]; hp = hull(q); c = np.array([0, (hp[:, 1].min()+hp[:, 1].max())/2]); d = hp-c; a = np.arctan2(d[:, 0], -d[:, 1]); o = np.argsort(a); a, rr = a[o], np.hypot(d[:, 0], d[:, 1])[o]; w = anim.smooth((GZ-.02-zj)/.14)
        fine = np.linspace(-np.pi, np.pi, 721); poly = np.vstack([hp, hp[:1]]); seg = np.linalg.norm(np.diff(poly, axis=0), axis=1); cs = np.r_[0, np.cumsum(seg)]; dense = np.stack([np.interp(np.linspace(0, cs[-1], 1500), cs, poly[:, k]) for k in (0, 1)], 1)-c; ad = np.arctan2(dense[:, 0], -dense[:, 1]); o = np.argsort(ad); rf = np.interp(fine, ad[o], np.hypot(dense[:, 0], dense[:, 1])[o], period=2*np.pi)
        for sd in (0, 1):
            u = np.linspace(-1, 1, NX+1); half = np.linspace(-np.pi/2, np.pi/2, 300)+(0 if sd == 0 else np.pi); rh = np.interp((half+np.pi) % (2*np.pi)-np.pi, fine, rf); px = np.stack([rh*np.sin(half), -rh*np.cos(half)], 1); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(px, axis=0), axis=1))]; L_ /= L_[-1]; e = (u+1)/2; e = e if sd == 0 else 1-e; ph = np.interp(e, L_, half); r_ = np.interp((ph+np.pi) % (2*np.pi)-np.pi, fine, rf)+.011+.010*w*(1+np.sin(np.arange(NX+1)*1.45+sd*2+zj*3)); p = np.stack([c[0]+r_*np.sin(ph), c[1]-r_*np.cos(ph)], 1)
            tuck = anim.smooth((zh+.15-zj)/.12)*np.clip(1-(np.abs(p[:, 0])/.075)**2, 0, 1)**.7; p[:, 1] = p[:, 1]*(1-tuck)+(c[1]+(-.005 if sd == 0 else .005))*tuck; ids_ = g[sd, :, j]; v[ids_, :2] = V0[ids_, :2]*(1-w)+p*w; v[ids_, 2] = z[ids_]*(1-w)+zj*w
    x = v[:, 0]; l = anim.smooth((x+.07)/.14); th = anim.smooth((GZ-.02-z)/.16); ca = anim.smooth((.53-z)/.12); S_ = WB*(1-th)[:, None]
    for sd, w in (("l", l), ("r", 1-l)): S_[:, s.ix["thigh_"+sd]] += th*(1-ca)*w; S_[:, s.ix["calf_"+sd]] += th*ca*w
    return v, np.where(sk[:, None], S_, W)
def standing(raw=False):
    """what carries each cloth point when the garment simply hangs, evened out over the cloth: chest cloth stays with the chest when an arm happens to lie against it"""
    W = carried(V0, np.tile(np.eye(3), (B, 1, 1)), np.zeros(3), raw); up = rowof < jb; dg = np.maximum(np.bincount(E.ravel(), minlength=len(V0)), 1)[:, None]
    for _ in range(8): q = np.zeros_like(W); np.add.at(q, E[:, 0], W[E[:, 1]]); np.add.at(q, E[:, 1], W[E[:, 0]]); W[up] = (W*.5+q/dg*.5)[up]
    return W
UPW = standing() if KIND == "couch" else None; hangs = lambda W: W if UPW is None else np.where((rowof < jb)[:, None], UPW, W)
GZ = tunic.GB["Z_BELT"]; HOLDUP = .45+.35*anim.smooth(np.maximum((V0[:, 2]-1.28)/.08, (np.abs(V0[:, 0])-.17)/.05))      # lying down: how firmly chest (.5) and shoulders and sleeves (.88) keep to the body; Blender takes the fourth power of it
def around(y, W, u, w, RR, TP):
    """goes from the moving cloth y over to the settled shape u, measured on the straight standing legs, so that it passes round the knees and not through them"""
    o = y.copy()
    for f in np.where(w > 0)[0]: A = np.einsum('nb,bij->nij', W, RR[f]); b_ = W@TP[f]; q = np.linalg.solve(A, (y[f]-b_)[..., None])[..., 0]; o[f] = np.einsum('nij,nj->ni', A, q*(1-w[f])+u*w[f])+b_
    return o
def run(c, start, leave):
    if start == "SETTLE": return settle(c, leave)
    to_state = leave[3:] if isinstance(leave, str) and leave.startswith("to ") else None; leave = 0 if to_state else leave
    wipe(); SC = bpy.context.scene; SC.render.fps = 30; R, t, loop = clip(c); st = 2 if loop and c not in ("walk", "tread", "load", "winch", "scoop", "fork", "cut") else 1; L = []; tmp = []; meta = META.get(c, {}); rests = meta.get("rests", []) if KIND in ("seat", "couch") or c == "climb" else []
    def add(R, t): L.append((np.asarray(R, float), np.asarray(t, float)))
    count = lambda: sum(len(x[0]) for x in L)
    def ease(R1, t1, k): a, b = L[-1][0][-1:], L[-1][1][-1:]; w = anim.smooth(np.arange(1, k+1)/(k+1)); add(anim.slerp(np.repeat(a, k, 0), np.repeat(R1[None], k, 0), w), b*(1-w[:, None])+t1*w[:, None])
    v0, R0, t0_, W0_ = (V0, np.tile(np.eye(3), (B, 1, 1)), np.zeros(3), None) if start is None else STATE[start]; solid = None; add(R0[None], t0_[None]); ease(R[0], t[0], 36 if start is None else 10)
    if start is None and rests: solid = count(); add(np.repeat(R[:1], HOLD, 0), np.repeat(t[:1], HOLD, 0))
    if start is None: add(np.repeat(R[:1], 8, 0), np.repeat(t[:1], 8, 0))
    [add(R, t) for _ in range(2 if c == "walk" else 0)]; i = np.arange(0, len(R), st); a = count(); add(R[i], t[i]); b = count(); loop and add(R[i[:TAIL]], t[i[:TAIL]]); leave and add(np.repeat(R[-1:], 24, 0), np.repeat(t[-1:], 24, 0))
    RR = np.concatenate([x[0] for x in L]); TT = np.concatenate([x[1] for x in L]); NF = len(RR); _, TP = s.fk(RR, TT); hold = start is not None and not leave
    def deform(v, W): return np.einsum('vb,fbij,vj->fvi', W, RR, v, optimize=True)+np.einsum('vb,fbi->fvi', W, TP)
    def cached(nm, d, faces): p = os.path.join(FD, "sim_%s_%s.mdd" % (PID, nm)); tmp.append(p); meshcache.write_mdd(p, d); me = bpy.data.meshes.new(nm); me.from_pydata(d[0].tolist(), [], faces); o = bpy.data.objects.new(nm, me); SC.collection.objects.link(o); meshcache.add(o, p); return o
    def collider(o, t_, fr): o.modifiers.new("col", "COLLISION"); q = o.collision; q.thickness_outer = t_; q.thickness_inner = .03; q.cloth_friction = fr; q.damping = .2; q.use_culling = True; q.use_normal = o.name in ("Body", "Arms")
    for nm, m, fric in (("Body", keep & ~low_, 5 if KIND in ("seat", "couch") or c == "tend" else 1.5), ("Arms", keep & low_, 0)): rem = -np.ones(len(m), int); rem[m] = np.arange(m.sum()); F = [list(rem[f]) for f in s.faces if m[f].all()]; v, W = s.body[m], s.W[m]; collider(cached(nm, np.concatenate([deform(v[i_:i_+2000], W[i_:i_+2000]) for i_ in range(0, len(v), 2000)], 1), F), .004, fric)
    # the floor, and whatever the body rests on: 15 mm lower than in the house, so the cloth has room between body and cushion; it slides in from behind once the legs stand clear of it
    collider(cached("Floor", np.repeat(box((0, 0, -.06-(.42 if c == "climb" else 0)), (5, 5, .1))[None], NF, 0), BOX), .004, 3); k = np.ones(NF) if solid is None else np.clip((np.arange(NF)-solid)/(HOLD-8.), 0, 1); k = k*k*(3-2*k)
    for i_, q in enumerate(rests): x, y, z_ = q["at"]; w, hh, d = q["size"]; top = q["top"]-.015; lo = -.42 if q["kind"] == "wall" else 0.02 if q["kind"] in ("seat", "couch", "bed") else rests[0]["top"]-.05; q["kind"] == "table" or collider(cached("Rest%d" % i_, box((x, -z_, (top+lo)/2), (w, d, top-lo))[None]+(np.stack([3*(1-k), 0*k, 0*k], 1) if q["kind"] == "wall" else np.stack([0*k, 1.6*(1-k), 0*k], 1))[:, None], BOX), .004, 4)
    nb = len(belt)//4; collider(cached("Belt", deform(belt, np.tile(WB, (len(belt), 1))), [(a_*nb+i_, a_*nb+(i_+1) % nb, ((a_+1) % 4)*nb+(i_+1) % nb, ((a_+1) % 4)*nb+i_) for a_ in range(4) for i_ in range(nb)]), .002, 3)
    pins = np.where(rowof >= jb)[0] if hold else np.where(np.abs(rowof-jb) <= (1 if KG == 1 else 0))[0]; me = bpy.data.meshes.new("Tunic"); me.from_pydata(v0.tolist(), [], tn["F"].tolist()); to = bpy.data.objects.new("Tunic", me); SC.collection.objects.link(to); to.shape_key_add(name="Basis"); rk = to.shape_key_add(name="rest"); rk.data.foreach_set("co", rest.astype(np.float32).ravel()); rk.value = 0
    fr = np.repeat(v0[None].astype(np.float32), NF, 0); Wc = np.tile(WB, (len(v0), 1)) if start is None else W0_
    # undo the starting pose, so that the carried points can be posed like skin
    M = np.concatenate([np.einsum('nb,bij->nij', Wc, RR[0]), (Wc@TP[0])[:, :, None]], 2); un = np.linalg.solve(M[:, :, :3], (v0-M[:, :, 3])[..., None])[..., 0]; kin = deform(un, Wc) if hold or leave else None; 
    if to_state:      # on the way to another settled state
        e2, R2, T2, Wd = STATE[to_state]; _, tp = s.fk(R2[None], T2[None]); M = np.concatenate([np.einsum('nb,bij->nij', Wd, R2), (Wd@tp[0])[:, :, None]], 2); ud = np.linalg.solve(M[:, :, :3], (e2-M[:, :, 3])[..., None])[..., 0]; there = deform(ud, Wd); an = TP[a:b, [s.ix["foot_l"], s.ix["foot_r"]], 2].min(1); up = a+int(np.argmax(an > .16))-6 if c == "get_on" else a+(b-a)//2; hw = 16 if c == "get_on" else (b-a)//2-4; w2 = anim.smooth((np.arange(NF)-up+hw)/(2*hw)); print("TO", to_state, "legs up at", up-a, "of", b-a)
        if kin is not None: mv = (rowof >= jb) | (to_state == "BED"); kin[:, mv] = around(kin[:, mv].astype(float), Wd[mv], ud[mv], w2, RR, TP)      # only the skirt goes over; the upper part comes along with the body
    bed = "BED" in (to_state, start); pins = np.arange(len(v0)) if bed else pins
    fr[:, pins] = deform(un[pins], Wc[pins]) if kin is None else kin[:, pins]; pg = to.vertex_groups.new(name="pin"); pg.add([int(i_) for i_ in pins], 1, 'REPLACE')
    if KIND == "couch" and kin is not None: up_ = np.where(rowof < jb)[0]; fr[:, up_] = kin[:, up_]; [pg.add([int(i_)], float(HOLDUP[i_]), 'REPLACE') for i_ in up_]      # lying down, shoulders and chest keep to the body
    if c in LEGS:      # climbing over a wall: he keeps his skirt down, so it goes with the thighs, held gently, and is not left behind on the edge
        z_, x_ = V0[:, 2], V0[:, 0]; th = anim.smooth((GZ-.02-z_)/.20); l_ = anim.smooth((x_+.10)/.20); WL = WB*(1-th)[:, None]; WL[:, s.ix["thigh_l"]] += th*l_; WL[:, s.ix["thigh_r"]] += th*(1-l_); sk_ = np.where(rowof > jb+1)[0]; fr[:, sk_] = deform(V0[sk_], WL[sk_]); g_ = LEGS[c]*anim.smooth((GZ-.03-z_[sk_])/.16); [pg.add([int(i_)], float(q_), 'REPLACE') for i_, q_ in zip(sk_, g_) if q_ > .02]
    if ch in ("harvest", "harvest2", "hens", "garden", "vines", "evening"): US_ = standing(ch in ("garden", "vines", "evening")); up_ = np.where((rowof < jb) & (V0[:, 2] > 1.26))[0]; fr[:, up_] = deform(V0[up_], US_[up_]); g_ = (.55 if ch not in ("garden", "vines", "evening") else .95 if c == "cut" else .80)*anim.smooth((V0[up_, 2]-1.28)/.09); [pg.add([int(i_)], float(q_), 'REPLACE') for i_, q_ in zip(up_, g_) if q_ > .02]      # and the cloth stays on his shoulders
    pm = os.path.join(FD, "sim_%s_pin.mdd" % PID); tmp.append(pm); meshcache.write_mdd(pm, fr); meshcache.add(to, pm)
    near = [int(i_) for sd in (0, 1) for j in range(jb-3//KG, jb+3//KG+1) for i_ in g[sd, :, j]]; to.vertex_groups.new(name="noself").add(near, 1, 'REPLACE'); cm = settings(to, h, selfcol=True); q = cm.settings; cm.collision_settings.vertex_group_self_collisions = "noself"; q.rest_shape_key = rk; q.vertex_group_mass = "pin"; q.pin_stiffness = 60; q.time_scale = 1.05; q.quality = 12 if KG == 1 else 9; cm.collision_settings.collision_quality = 8 if LONG else 6; cm.point_cache.frame_end = NF; SC.frame_end = NF; out = np.zeros((NF, len(ps), 3), np.float32); t0 = time.time()
    for f in range(1, NF+1):
        if bed: e = fr[f-1].astype(float)
        else: SC.frame_set(f); e = co(to.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
        out[f-1] = game(e)
    l = np.linalg.norm(e[E[:, 0]]-e[E[:, 1]], axis=1)/L0; print("SIM", ch, c, NF, "frames %.0fs" % (time.time()-t0), "z %.2f %.2f" % (e[:, 2].min(), e[:, 2].max()), "stretch 99%% %.2f max %.1f" % (np.percentile(l, 99), l.max()), "last steps mm %.1f" % (np.linalg.norm(out[-1]-out[-2], axis=1).mean()*1000), flush=True)
    if to_state and not hold: low3 = np.clip((ps[:, 2]-j12+4)/4., 0, 1)[None, :, None]; sk = low3[0, :, 0] > 0; o2 = around(out[:, sk].astype(float), game(Wd)[sk], game(ud)[sk], w2, RR, TP); out[:, sk] = out[:, sk]*(1-low3[:, sk])+o2*low3[:, sk]
    if to_state and not bed: e3 = np.where((rowof >= jb)[:, None], STATE[to_state][0], e); STATE[to_state] = (e3, RR[-1], TT[-1], np.where((rowof >= jb)[:, None], STATE[to_state][3], hangs(np.zeros((len(e), B)))))      # the settled skirt, with the upper part as this movement left it
    if leave:      # settled: the next clips start here, and the end of this one runs into it
        STATE[leave] = (e.astype(float), RR[-1], TT[-1], carried(e, RR[-1], TT[-1])); Wc = STATE[leave][3]; M = np.concatenate([np.einsum('nb,bij->nij', Wc, RR[-1]), (Wc@TP[-1])[:, :, None]], 2); un = np.linalg.solve(M[:, :, :3], (e-M[:, :, 3])[..., None])[..., 0]; n = 18; w = anim.smooth(np.arange(1, n+1)/n); d = np.einsum('vb,fbij,vj->fvi', Wc, RR[b-n:b], un, optimize=True)+np.einsum('vb,fbi->fvi', Wc, TP[b-n:b]); out[b-n:b] = [o_*(1-x)+game(y)*x for o_, y, x in zip(out[b-n:b], d, w)]
    OUT[c+"_v"] = out[a:b+(TAIL if loop else 0)]; OUT[c+"_f"] = i
    if c in SHOT:
        from scene import setup_render, shot; setup_render(420, 420, 12, "soft"); SC.cycles.device = 'CPU'; bpy.data.objects["Floor"].hide_render = True
        for f in SHOT[c]:
            f = min(a+1+f, NF); SC.frame_set(f); q = TP[f-1][s.ix["pelvis"]]; row = []
            for az in (-40, 60): p = os.path.join(FD, "shot_%s_%d_%d.jpg" % (ch, len(sheet), az)); shot(p, (q[0], q[1], q[2]-.33) if c == "climb" else (0, 0, .62), az, 2.9, .95, 50, 420, 420); row.append(p)
            sheet.append(row)
    [os.remove(p) for p in tmp]
def settle(c, name):
    """bends the hanging garment round a lying body and lets it come to rest there, held only gently: hems stay where they are on the leg"""
    wipe(); SC = bpy.context.scene; SC.render.fps = 30; R, t, _ = clip(c); NF = 70; VT, W = tube(); P, T = s.fk(R[:1], t[:1]); pose = lambda v, W: np.einsum('vb,bij,vj->vi', W, R[0], v)+W@T[0]; body = pose(s.body, s.W); v = pose(VT, W); rests = META[c]["rests"]; from mathutils.bvhtree import BVHTree; bv = BVHTree.FromPolygons(body.tolist(), s.faces[(keep & ~low_)[s.faces].all(1)].tolist()); top = [(q["at"], q["size"], q["top"]-.015) for q in rests]
    for _ in range(25):      # out of the skin, out of the cushions, and evened out
        for i, p in enumerate(v):
            q, n, _, d = bv.find_nearest(Vector(p), .12)
            if q is not None and (Vector(p)-q).dot(n) < .010: v[i] = np.array(q+n*.0102)
        for (x, y, z), (w, hh, d), tp in top: m = (np.abs(v[:, 0]-x) < w/2) & (np.abs(v[:, 1]+z) < d/2) & (v[:, 2] < tp+.007); v[m, 2] = tp+.007
        q = v[E[:, 1]]-v[E[:, 0]]; l = np.linalg.norm(q, axis=1); k = q*((l-L0)/np.maximum(l, 1e-9)*.4)[:, None]*(np.abs(l/L0-1) > .05)[:, None]; dv = np.zeros_like(v); np.add.at(dv, E[:, 0], k); np.add.at(dv, E[:, 1], -k); m = np.abs(rowof-jb) > 0; v[m] += (dv/np.bincount(E.ravel(), minlength=len(v))[:, None]*1.5)[m]
    def solid(nm, d, F, fr, col=True):
        me = bpy.data.meshes.new(nm); me.from_pydata(d.tolist(), [], F); o = bpy.data.objects.new(nm, me); SC.collection.objects.link(o)
        if col: o.modifiers.new("col", "COLLISION"); q = o.collision; q.thickness_outer = .004; q.thickness_inner = .03; q.cloth_friction = fr; q.damping = .2; q.use_culling = True; q.use_normal = nm == "Body"
        return o
    solid("Body", body, s.faces[(keep & ~low_)[s.faces].all(1)].tolist(), 5)
    for i, ((x, y, z), (w, hh, d), tp) in enumerate(top): lo = .02 if i == 0 else top[0][2]-.03; solid("Rest%d" % i, box((x, -z, (tp+lo)/2), (w, d, tp-lo)), BOX, 4)
    to = solid("Tunic", v, tn["F"].tolist(), 0, False); to.shape_key_add(name="Basis"); rk = to.shape_key_add(name="rest"); rk.data.foreach_set("co", rest.astype(np.float32).ravel()); rk.value = 0; pg = to.vertex_groups.new(name="pin"); hemw = np.clip((rowof-(rowof.max()-4))/4., 0, 1); wv = np.where(np.abs(rowof-jb) == 0, 1, np.where(rowof > jb, .45+.25*hemw, HOLDUP)); [pg.add([i], float(x), 'REPLACE') for i, x in enumerate(wv)]
    near = [int(i) for sd in (0, 1) for j in range(jb-3//KG, jb+3//KG+1) for i in g[sd, :, j]]; to.vertex_groups.new(name="noself").add(near, 1, 'REPLACE'); cm = settings(to, h, selfcol=True); q = cm.settings; cm.collision_settings.vertex_group_self_collisions = "noself"; q.rest_shape_key = rk; q.vertex_group_mass = "pin"; q.pin_stiffness = 60; q.quality = 14; cm.collision_settings.collision_quality = 8; cm.point_cache.frame_end = NF; SC.frame_end = NF; acc = 0
    for f in range(1, NF+1): SC.frame_set(f); e = co(to.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); acc = acc+e if f > NF-12 else 0
    e = acc/12
    if name == "BED": e = np.where((rowof < jb-1)[:, None], pose(V0, UPW), e)      # arms folded on the chest would trap the cloth: here the upper part simply goes along with the body
    l = np.linalg.norm(e[E[:, 0]]-e[E[:, 1]], axis=1)/L0; STATE[name] = (e, R[0], t[0], np.where((rowof >= jb)[:, None], W, hangs(W))); print("SETTLED", name, "stretch 50/99%% %.2f %.2f" % tuple(np.percentile(l, [50, 99])), "z %.2f %.2f" % (e[:, 2].min(), e[:, 2].max()), flush=True)
    if "SHOT" in os.environ:
        from scene import setup_render, shot; setup_render(420, 420, 12, "soft"); SC.cycles.device = 'CPU'; row = []
        for az in (-40, 20): p = os.path.join(FD, "shot_%s_%d_%d.jpg" % (ch, len(sheet), az)); shot(p, (0, 0, .62), az, 3.0, 1.15, 50, 420, 420); row.append(p)
        sheet.append(row)
SF = os.path.join(FD, "sim_%s.npz" % PID)
if ONLY and os.path.exists(SF): OUT.update({k: v for k, v in np.load(SF).items()})      # some clips again, the others stay
for c, start, leave in CH[ch]:
    if not ONLY or c in ONLY or start == "SETTLE" and "sit_down" not in ONLY: run(c, start, leave); [OUT.pop(c+q, 0) for q in ("_v", "_f") if ch.endswith("_b") and c in ("sit_down", "get_on")]; np.savez(SF[:-4]+".part.npz", **OUT); os.replace(SF[:-4]+".part.npz", SF)
if sheet:
    import subprocess; fl = [p for r in sheet for p in r]; subprocess.run(["python3", "-c", "import sys; from PIL import Image; f=sys.argv[2:]; n=len(f)//2; c=min(n,6); r=-(-n//c); o=Image.new('RGB',(420*c,840*r)); [o.paste(Image.open(p),(420*((i//2)%c),840*((i//2)//c)+420*(i%2))) for i,p in enumerate(f)]; o.save(sys.argv[1],quality=90)", os.path.join(FD, "shot_%s.jpg" % PID)]+fl, env={k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}); [os.remove(p) for p in fl]
