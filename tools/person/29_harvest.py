"""The grape harvest and the farmyard: tread, climb, load, heave, tip, winch, amphora, fill, pour, scoop, lead, fork, feed, grind. 29_harvest.py [name ...]
Things that change hands on the way (the basket, the jar between two hands) are not hung on a bone: the clip carries their own path through the room ("moves" in clips.json) and both hands are solved onto it."""
import importlib; from poses import *; from grips import *
UP = importlib.import_module("26_upper"); over_idle, LOW, GL = UP.over_idle, UP.LOW, UP.GL
G = load(); FM = np.array([1, 1, 1, .2, .2]); sec = lambda F: np.arange(F)/FPS; V3 = lambda *q: np.array(q, float)
def ortho(R): u, _, v = np.linalg.svd(R); return u@v
def softR(R, sig, loop=False): return ortho(soft(R, sig, loop))
def soft_ends(x, sig, loop=False): return soft(x, sig, loop)
# ---------------------------------------------------------------- bodies
def over(F, A, B, w=None, lean=0., share=.45, yaw=0., cyaw=0., roll=0., look=(0., 0., 0.), side=0., back=0., drop=0., bend=.9965, feet=None, breaths=1):
    """from pose A to pose B with something done on the way: every extra is 0 at both ends. lean is shared between hips and spine; feet stay unless given"""
    f = sec(F); T = f[-1]; w = mj(f/T) if w is None else w; q = lambda v: np.broadcast_to(np.asarray(v, float), (F,)); c = between(A, B, F, dict(all=w)); fade = mj(f/.5)*mj((T-f)/.5); a = lambda sd, m: noise(F, 9900+sd, m, 1, 4)*fade
    c["Rp"] = mm(eul(q(yaw)+a(1, .8), share*q(lean)+a(2, .5), .45*q(roll)+a(3, .5)), c["Rp"]); c["Rc"] = mm(eul(q(yaw)+q(cyaw)+a(4, .9), q(lean)+a(5, .7), q(roll)+a(6, .5)), c["Rc"]); c["Rh"] = mm(eul(q(look[0])+a(7, 1.6), q(look[1])+a(8, 1.), q(look[2])+a(9, .8)), c["Rh"])
    if feet: c.update(feet)
    xy = c["pel"][:, :2]+np.stack([q(side)+a(10, .003), q(back)+a(11, .003)], 1); z = np.minimum(c["pel"][:, 2]-q(drop), stand_z(c["Rp"], xy, c, bend, loop=False)); c["pel"] = np.c_[xy, soft(z, 1.5, False)]; c["spine_w"] = (.32, .67); return c
def body(F, seed, w=.5, feet=None, lean=0., share=.35, yaw=0., cyaw=0., roll=0., hike=-6., side=0., back=0., bend=.9965, look=(0., 0., 0.), still=1., breaths=2, base=None, sag=0.):
    """like poses.standing, with a say in how much of a stoop comes from the hips (share). base: the places the weight goes between, when the feet themselves are lifted"""
    b = breath(F, breaths, .1); a = lambda sd, m, hi=4: noise(F, seed*50+sd, m*still, 1, hi); q = lambda v: np.broadcast_to(np.asarray(v, float), (F,)); feet = feet or {n: IDLE[n] for n in ("foot_l", "foot_r")}; w = q(w)+a(1, .03, 3); base = base or feet; fl, fr_ = (fr(base["foot_"+k]["p"], F, (3,)) for k in "lr")
    xy = fr_[:, :2]*(1-w)[:, None]+fl[:, :2]*w[:, None]+np.stack([q(side)+a(2, .003, 3), -.016+q(back)+a(3, .004, 3)], 1); tilt = hike*(w-.5)+a(4, .4, 3); Rp = eul(q(yaw)+a(5, .7), 1.+share*q(lean)+a(6, .4), tilt+.4*q(roll)); Rc = eul(q(yaw)+q(cyaw)+a(7, 1.), 1.5+q(lean)-1.1*b+a(8, .4), -.5*tilt+q(roll)+a(9, .4)); Rh = eul(q(yaw)+q(look[0])+a(10, 2.), 1.5+q(look[1])-.4*b+a(11, 1.), q(look[2])+a(12, .8))
    c = dict(feet, Rp=Rp, Rc=Rc, Rh=Rh, loop=True, spine_w=(.32, .67)); c["pel"] = np.c_[xy, stand_z(Rp, xy, feet, bend)-q(sag)]; return c, b
def stance(l=(.125, -.075, 14), r=(-.115, .035, -15)): return dict(foot_l=put_foot(*l), foot_r=put_foot(*r))
# ---------------------------------------------------------------- hands: H = dict(W wrist path, R turn, fing)
def wrist_path(k, h, F, fing): R = fr(h["R"], F, (3, 3)); return dict(W=fr(h["p"], F, (3,))-mv(R, np.asarray(h["pt"])-H[ix["hand_"+k]]), R=R.copy(), fing=fr(fing, F, (5, 5)).copy())
def on(k, g, Ro, po, F, spin=0.): return wrist_path(k, hand_from(g, mm(fr(Ro, F, (3, 3)), rot(Z, spin)), po), F, g["fing"])
def still_hand(k, pose, F, fing=EASY): return dict(W=np.tile(pose["arm_"+k]["p"], (F, 1)), R=np.tile(pose["arm_"+k]["R"], (F, 1, 1)), fing=fr(fing, F, (5, 5)).copy())
def hang(c, F, k, follow=.45, d=(0, 0, 0), turn=(0, 0, 0), fing=EASY):
    """an arm that just hangs, as in idle, from wherever the shoulder is. d: shift of the hand (x outwards); turn: extra yaw, pitch, roll of the arm"""
    R, t, _ = solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F); P, _ = s.fk(R, t); i, j = ix["upperarm_"+k], ix["spine_03"]; rel = mm(R[:, j], np.tile(IDLE["Rc"].T, (F, 1, 1))); S0 = P[:, j]+mv(rel, IDLE["P"][i]-IDLE["P"][j]); w = mm(mix(np.tile(I3, (F, 1, 1)), rel, follow), eul(*[np.broadcast_to(q, (F,)) for q in turn])); a = IDLE["arm_"+k]
    return dict(W=S0+mv(w, a["p"]-IDLE["P"][i])+fr(d, F, (3,))*np.array([SG[k], 1, 1]), R=mm(w, a["R"]), fing=fr(fing, F, (5, 5)).copy())
def seq(F, k, parts, tau=0.):
    """one hand after the other: [(H,), (H, from s, to s[, detour (x, y, z)[, fingers from, to]]) ...]"""
    f = sec(F); o = {n: np.array(v, float) for n, v in parts[0][0].items()}; q = q_from(o["R"])
    for p in parts[1:]:
        h, a, b = p[:3]; w = mj((f-a)/(b-a)); off = np.asarray(p[3] if len(p) > 3 and p[3] is not None else (0, 0, 0), float); fa, fb = p[4] if len(p) > 4 else (a+.45*(b-a), b+.06); wf = mj((f-fa)/(fb-fa))
        o["W"] = o["W"]*(1-w)[:, None]+h["W"]*w[:, None]+off*(4*w*(1-w))[:, None]; o["R"] = mix(o["R"], h["R"], w); o["fing"] = o["fing"]*(1-wf)[:, None, None]+h["fing"]*wf[:, None, None]
    return o
def cross(a, b, w, wf=None, off=(0, 0, 0)):
    """between two ways of holding, by a weight per picture (0 = a); wf the same for the fingers"""
    wf = w if wf is None else wf; return dict(W=a["W"]*(1-w)[:, None]+b["W"]*w[:, None]+np.asarray(off, float)*(4*w*(1-w))[:, None], R=mix(a["R"], b["R"], w), fing=a["fing"]*(1-wf)[:, None, None]+b["fing"]*wf[:, None, None])
def give(c, k, h, pole, free=35, shrug=0., soft_=None, **more):
    c["arm_"+k] = dict(p=h["W"], pt=H[ix["hand_"+k]], R=h["R"], pole=np.asarray(pole, float), free=free, shrug=shrug, **more); c["fing_"+k] = h["fing"]
    if soft_: c["arm_"+k]["soft"] = soft_
    return c
def glide(c, F, k, g, d, n, po, pole, free=30, step=15, span=105, loop=True, near=0., keep=.15, say=True):
    """hand on a round bar that may turn in the fist as it goes: for every moment the turn that is kindest to the wrist, without haste. d: thumb side along the bar, n: where the palm looks to begin with"""
    d = nrm(fr(d, F, (3,))); n = fr(n, F, (3,)); x = nrm(n-d*dot(n, d)[:, None]); R0 = np.stack([x, np.cross(d, x), d], -1); o = "r" if k == "l" else "l"; oth = c.get("arm_"+o, ARM0(o)); A = np.arange(-span, span+.1, step)+near; C = np.zeros((F, len(A)))
    for j, a in enumerate(A):
        _, _, D = solve(dict(c, loop=loop, **{"arm_"+k: dict(hand_from(g, mm(R0, rot(Z, a)), po), pole=np.asarray(pole, float), free=free), "arm_"+o: oth}), F); q = D["arm_"+k]; C[:, j] = (q["twist"]/70)**2+np.maximum(np.abs(q["twist"])-80, 0)**2*.02+(q["flex"]/40)**2+np.maximum(np.abs(q["flex"])-50, 0)**2*.02+(q["dev"]/20)**2+np.maximum(np.abs(q["dev"])-22, 0)**2*.02+np.maximum(.012-q["gap"], 0)**2*3e3+((a-near)/90)**2*keep+np.minimum(q["over"]*200, 9)**2
    lam = .0022*(A[:, None]-A[None])**2; reps = 3 if loop else 1; CC = np.concatenate([C]*reps); V = CC[0].copy(); B_ = np.zeros((len(CC), len(A)), int)
    for f in range(1, len(CC)): q = V[None]+lam; B_[f] = q.argmin(1); V = q.min(1)+CC[f]
    j = V.argmin(); path = [j]
    for f in range(len(CC)-1, 0, -1): j = B_[f][j]; path.append(j)
    a = A[np.array(path[::-1])]; a = soft(a[F:2*F] if loop else a, 4., loop)
    if say: print("   %s rolls %.0f..%.0f round the bar" % (k, a.min(), a.max()))
    return wrist_path(k, hand_from(g, mm(R0, rot(Z, a)), po), F, g["fing"])
def held_at(R, t, k, g, f=0):
    """where a held thing is in one picture of a pose"""
    P, _ = s.fk(R[f:f+1], t[f:f+1]); i = ix["hand_"+k]; return R[f, i]@g["R"], P[0, i]+R[f, i]@(g["p"]-H[i])
def path_note(prop, Ro, po, loop, every=2, **more):
    """a thing's own way through the room for clips.json: a point every 1/15 s, from the root"""
    F = len(po); fs = list(range(0, F, every)); fs += [] if loop or fs[-1] == F-1 else [F-1]; q = np.array([quat_g(Ro[f]) for f in fs])
    for i in range(1, len(q)): q[i] *= 1 if q[i]@q[i-1] >= 0 else -1
    return dict(prop=prop, seconds=[round(f/FPS, 4) for f in fs], at=[rnd(axg(po[f])) for f in fs], quaternion=[rnd(v, 5) for v in q], **more)
# ---------------------------------------------------------------- the basket. b = middle of its floor, Ro = its own axes (x to the rim the origin sits on, z up)
RIM = V3(.152, 0, .235)
def basket_origin(Ro, b): return b+mv(Ro, RIM)
def on_side(k, Ro, b, F, phi, up=0.):
    """an open hand on its wall, phi degrees round from the origin's side"""
    R_ = mm(fr(Ro, F, (3, 3)), rot(Z, phi)); return on(k, G["basket" if k == "l" else "basket_r"], R_, b+mv(R_, RIM+fr(up, F, ())[:, None]*Z), F)
def rope_at(Ro, b, side): return b+mv(Ro, V3(0, -.165*side, .295))          # side +1: the handle at the thing's +z
SH = grab("shoulder"); _c = np.load(os.path.join(CLIPS, "shoulder.npz")); SHB = held_at(_c["R"], _c["t"], "l", G["basket"]); SHB = (SHB[0], SHB[1]-SHB[0]@RIM)      # the basket on the shoulder, first picture
yaw_of = lambda R: float(np.degrees(np.arctan2(R[1, 0], R[0, 0])))
def on_rope(c, F, k, Ro, b, side, n, pole, sign=1, loop=False, **kw): return glide(c, F, k, G["rope_"+k], mv(Ro, X)*sign, n, rope_at(Ro, b, side), pole, loop=loop, **kw)
CL = {}
def clip(f): CL[f.__name__] = f; return f
# ---------------------------------------------------------------- treading
@clip
def tread(F=132):
    """six stamps on the spot, left and right in turn; the right hand on the rail takes a little of the weight, the left arm keeps the balance"""
    f = sec(F); T = F/FPS; n = 6; st = T/n; up = .70; hi = [.285, .275, .262, .290, .272, .280]; z = dict(l=np.zeros(F), r=np.zeros(F)); r_ = np.random.default_rng(4)
    for i in range(n): u = ((f-i*st) % T)/up; k = "lr"[i % 2]; z[k] += np.where(u < 1, np.where(u < .56, mj(u/.56), 1-np.clip((u-.56)/.44, 0, 1)**1.55), 0)*hi[i]
    z = {k: soft(v, .8) for k, v in z.items()}; ph = 2*np.pi*f/(2*st); w = .5-.44*np.clip(1.35*np.sin(ph+.12), -1, 1); w = soft(w, 2)      # the left foot is up in the first half of each pair
    base = dict(foot_l=put_foot(.108, -.030, 12), foot_r=put_foot(-.108, -.015, -12)); feet = {}
    for k in "lr": q = z[k]/.28; b0 = base["foot_"+k]["p"]; feet["foot_"+k] = dict(foot(b0[0]-SG[k]*.012*q, b0[1]-.075*q, (12-2*q)*SG[k], z[k], 24*q), pole=np.stack([(.20+.12*q)*SG[k], -np.ones(F), .15+.5*q], 1), toe=14*q)
    go = keys(F, [(0, 0), (1.6, 0), (2.4, 1), (3.4, 1), (4.2, 0)]); c, b = body(F, 91, w, feet, lean=7+1.6*np.cos(2*ph), share=.4, cyaw=4.*np.sin(ph+.5), roll=-1.5+2.2*np.sin(ph+.2), hike=7., look=(-5+14*go, 14-9*go, 1.5*np.sin(ph)), bend=.982, base=base, breaths=2, back=.012)
    rail = V3(-.235, -.40, 1.10-.030); po = np.tile(rail, (F, 1)); c["arm_l"] = ARM0("l"); give(c, "r", glide(c, F, "r", G["rail_r"], X, V3(0, -.2, -1), po, (-.8, .4, -1.), near=0, span=60), (-.8, .4, -1.), 40)
    sw = np.sin(ph+.9); p = chest_path(c, F, V3(.330, -.145, .985), .9)+np.stack([.018*np.cos(ph), -.060*sw, .030*np.sin(2*ph+.6)], 1); R = mm(np.tile(hand_R("l", V3(-.15, -.80, -.42), V3(-.85, .05, -.30))[0], (F, 1, 1)), rotvec(np.stack([6*sw, 0*sw, 5*np.cos(ph)], 1)+noise(F, 911, 2., 1, 4, 3))); give(c, "l", dict(W=p-mv(R, PALM["l"]-H[ix["hand_l"]]), R=R, fing=fr(LOOSE, F, (5, 5))+noise(F, 912, 2., 1, 4, 25).reshape(F, 5, 5)*FM), (.8, .5, -1.), 30, 1.+.6*b); lands = [round((i*st+up) % T, 2) for i in range(n)]
    return c, F, True, dict(works_on=[spot("rail", (0, -.40, 1.07), size=[1.4, .06, .06], top=1.10, note="round, 6 cm thick; the right hand holds it .235 m to his right")], lands=dict(left=sorted(lands[::2]), right=sorted(lands[1::2])), _step="")
# ---------------------------------------------------------------- over the wall of the treading tank
KERB = {k: FLAT.copy() for k in "lr"}; KERB["l"][0] = (-10, 28, 0, -32, 0); KERB["r"][0] = (-10, -28, 0, 32, 0); WALL = dict(near=1.10, far=.74, top=.38, floor=-.42)
@clip
def climb(F=113):
    """from the yard into the treading tank: a step to the kerb, hands on it, half sitting on it, one leg over and then the other, down on the tank floor and two short steps to the rail"""
    f = sec(F); T = f[-1]; A, B = moved(IDLE, (0, 1.45, -.42)), IDLE; W_ = WALL; u = lambda pts: soft(keys(F, pts, False, "pc"), 1.6, False); Q = lambda y, p, r: eul(y, p, r)[0]; e = lambda a, b: mj((f-a)/(b-a)); a0, b0 = A["pel"], B["pel"]
    c = dict(loop=False, spine_w=(.34, .70), neck_w=.55); c["pel"] = anchor(u([(0, a0), (.12, a0+V3(-.004, -.012, -.004)), (.48, (-.060, 1.375, .450)), (.76, (-.055, 1.335, .480)), (1.11, (-.040, 1.090, .535)), (1.33, (-.030, .965, .490)), (1.75, (-.020, .905, .482)), (2.15, (-.022, .770, .520)), (2.57, (-.020, .420, .745)), (2.99, (.012, .165, .868)), (3.41, b0+V3(-.008, .012, -.004)), (T, b0)]), a0, b0, 4)
    tr_ = lambda P: softR(rkeys(F, P), 2.2)
    c["Rp"] = tr_([(0, A["Rp"]), (.05, A["Rp"]), (.58, Q(-40, 13, 1)), (1.11, Q(-54, 4, 5)), (1.43, Q(-56, -17, 3)), (1.83, Q(-26, -14, -3)), (2.21, Q(-13, 17, -2)), (2.61, Q(-6, 17, 1)), (3.08, Q(-2, 5, -2)), (3.53, B["Rp"]), (T, B["Rp"])])
    c["Rc"] = tr_([(0, A["Rc"]), (.05, A["Rc"]), (.52, Q(-22, 36, 4)), (1.09, Q(-40, 33, 10)), (1.45, Q(-38, 5, 10)), (1.83, Q(-20, 9, 6)), (2.21, Q(-9, 35, 3)), (2.63, Q(-3, 24, 1)), (3.08, Q(0, 8, 0)), (3.53, B["Rc"]), (T, B["Rc"])])
    c["Rh"] = tr_([(0, A["Rh"]), (.4, Q(2, 30, 2)), (1.00, Q(-24, 33, 5)), (1.53, Q(-18, 28, 4)), (2.03, Q(-4, 34, 2)), (2.58, Q(2, 28, 0)), (3.08, Q(0, 12, 0)), (3.53, B["Rh"]), (T, B["Rh"])])
    # ankles: (second, x, y, height above the ground it is over, yaw, pitch); the wall is .80 above the yard and .38 above the tank
    Z0, g0 = FOOT_Z, W_["floor"]; fa, fb = {k: A["foot_"+k] for k in "lr"}, {k: B["foot_"+k] for k in "lr"}
    way = dict(r=[(.10, None), (.46, (-.215, 1.300, g0, -46, 0)), (.72, (-.215, 1.300, g0, -46, 0)), (1.00, (-.215, 1.300, g0+.022, -46, 14)), (1.10, (-.220, 1.292, g0+.060, -47, 26)), (1.25, (-.240, 1.285, g0+.112, -48, 40)), (1.45, (-.400, 1.220, .130, -48, 36)), (1.60, (-.470, 1.140, .420, -44, 26)), (1.74, (-.425, 1.000, .515, -38, 18)), (1.88, (-.340, .840, .500, -31, 12)), (2.04, (-.250, .670, .390, -24, 8)), (2.27, (-.170, .455, .100, -17, 8)), (2.39, (-.160, .415, 0, -16, 0)), (2.83, (-.160, .415, .012, -16, 10)), (3.03, (-.140, .260, .095, -14, 24)), (3.27, None)],
        l=[(.30, None), (.48, (.070, 1.440, g0+.105, -8, 38)), (.68, (-.010, 1.440, .170, -44, 34)), (.87, (-.170, 1.300, .420, -52, 24)), (1.03, (-.280, 1.070, .505, -44, 16)), (1.30, (-.180, .800, .490, -32, 10)), (1.57, (-.060, .550, .200, -16, 14)), (1.79, (.010, .470, 0, -8, 0)), (2.35, (.010, .470, .010, -8, 8)), (2.55, (.040, .300, .095, -2, 26)), (2.79, None)])
    for k in "lr":
        a, b = fa[k], fb[k]; pts = [(0, np.r_[a["p"][:2], g0], a["R"])]
        for i, (s_, q) in enumerate(way[k]): pts.append((s_, np.r_[(a if i == 0 else b)["p"][:2], g0 if i == 0 else 0], (a if i == 0 else b)["R"]) if q is None else (s_, V3(*q[:3]), axang(Z, q[3])@axang(X, q[4])))
        pts.append((T, np.r_[b["p"][:2], 0], b["R"])); p = soft(keys(F, [(q[0], q[1]) for q in pts], False, "pc"), 1.1, False); R = softR(rkeys(F, [(q[0], q[2]) for q in pts]), 1.4); pole = nrm(soft(keys(F, [(0, a["pole"]), (.4, a["pole"]), *([(1.0, V3(-1, .10, .3)), (1.42, V3(-1, -.05, .5))] if k == "r" else [(.62, V3(-.80, -.45, .25))]), (1.05 if k == "l" else 1.63, V3(-.62 if k == "l" else -.75, -.55, .75)), (1.73 if k == "l" else 2.1, V3(-.10 if k == "l" else -.42, -1, .55)), (2.53, V3(.12*SG[k], -1, .3)), (T, b["pole"])], False, "pc"), 2, False)); c["foot_"+k] = dict(p=p+V3(0, 0, Z0), R=R, pole=pole, share=.4, toe=0.)
    # hands: both on the kerb first; the left one stays beside the hip, the right one goes to the knee and keeps the tunic down
    top = W_["top"]+.008; c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); ha = {k: still_hand(k, A, F) for k in "lr"}; hb = {k: still_hand(k, B, F) for k in "lr"}
    kerb = lambda k, x, y, fx: (lambda R_: dict(W=np.tile(V3(x, y, top)-R_@(PALM[k]-H[ix["hand_"+k]]), (F, 1)), R=np.tile(R_, (F, 1, 1)), fing=fr(KERB[k], F, (5, 5))))(hand_R(k, V3(fx, -1., -.05), V3(0, 0, -1.))[0])
    h_ = {k: hang(c, F, k, .5, (.04, -.05, .03)) for k in "lr"}; bal = hang(c, F, "r", .6, (0, 0, .05), (0, -42, 16))
    give(c, "l", seq(F, "l", [(ha["l"],), (kerb("l", .130, .960, -.25), .06, .50, (.03, .02, .05)), (kerb("l", .235, .860, .55), 1.18, 1.48, (.03, 0, .05)), (h_["l"], 1.86, 2.36, (.06, 0, .02)), (hb["l"], 2.8, T-.03)]), (.78, .6, -.5), 35); give(c, "r", seq(F, "r", [(ha["r"],), (kerb("r", -.290, 1.010, -.45), .05, .46, (-.03, .02, .05)), (bal, .98, 1.40, (-.02, -.02, .03)), (h_["r"], 2.1, 2.72, (-.02, 0, .0)), (hb["r"], 2.8, T-.03)]), (-.75, .6, -.5), 35)
    rests = [dict(kind="wall", at=[0, -.02, -.92], size=[1.8, .80, .36], top=.38)]; return c, F, False, dict(works_on=[dict(kind="tank wall", at=[0, .38, -.92], size=[1.8, .80, .36], top=.38, near=-1.10, far=-.74, floor=-.42)], rests=rests, **{"from": dict(clip="idle", picture=0, offset=[0, -.42, -1.45]), "to": dict(clip="idle", picture=0, offset=[0, 0, 0])}), A, B
# ---------------------------------------------------------------- basket: cart to shoulder, shoulder to tank, ground to cart
def basket_way(F, pts, sig=2.2, loop=False, b0=None):
    """pts: (second, floor point, (yaw, pitch, roll) or matrix)"""
    b = soft(keys(F, [(p[0], p[1]) for p in pts], loop, "pc"), sig, loop); Rk = [np.asarray(p[2]) if np.ndim(p[2]) == 2 else eul(*p[2])[0] for p in pts]; return b, softR(rkeys(F, [(p[0], r) for p, r in zip(pts, Rk)], loop), sig, loop)
@clip
def heave(F=85):
    """takes the full basket off the cart between both hands, draws it to the chest with a dip of the knees, and swings it up on the left shoulder; the left hand stays on its outer side"""
    f = sec(F); T = f[-1]; A, B = IDLE, SH; Re, be = SHB; e = lambda a, b: mj((f-a)/(b-a)); u = lambda pts: keys(F, pts, False, "pc"); c0 = V3(0, -.60, .95)
    b, Ro = basket_way(F, [(0, c0, (0, 0, 0)), (.66, c0, (0, 0, 0)), (1.02, (.010, -.470, 1.065), (-3, -5, 0)), (1.42, (.060, -.350, 1.205), (-13, -4, 1)), (1.78, (.130, -.215, 1.375), (-24, -3, 1)), (2.12, be+V3(-.004, -.075, .040), (yaw_of(Re)+4, -1, 0)), (2.42, be, Re), (T, be, Re)], 2.)
    c = over(F, A, B, e(1.2, 2.5), lean=u([(0, 0), (.55, 25), (.85, 20), (1.35, 3), (1.75, -4), (2.2, -1.5), (T, 0)]), share=.5, back=u([(0, 0), (.55, .035), (.9, .02), (1.5, -.03), (2.2, -.004), (T, 0)]), side=u([(0, 0), (.6, .03), (1.5, .03), (2.2, .01), (T, 0)]), drop=u([(0, 0), (.55, .045), (.80, .045), (1.12, .008), (1.42, .048), (1.85, .004), (T, 0)]), cyaw=u([(0, 0), (.7, 0), (1.5, 5), (2.1, 4), (T, 0)]), roll=u([(0, 0), (1.3, 0), (1.9, -3), (T, 0)]), look=(u([(0, 0), (.4, 2), (1.3, 6), (1.9, 8), (2.5, 2), (T, 0)]), u([(0, 0), (.35, 26), (.9, 24), (1.5, 6), (2.1, -2), (T, 0)]), u([(0, 0), (1.5, 0), (2.0, -3), (T, 0)])))
    po = basket_origin(Ro, b); phi = u([(0, -178), (.9, -178), (1.9, -84), (T, -82)]); low = u([(0, -.045), (.9, -.045), (1.9, 0), (T, 0)]); hr = on_side("r", Ro, b, F, phi, u([(0, -.045), (.9, -.045), (1.9, -.02), (T, -.02)])); hl = on_side("l", Ro, b, F, u([(0, 0), (T, 0)]), low)
    give(c, "l", seq(F, "l", [(still_hand("l", A, F),), (hl, .08, .54, (.07, -.03, .02))]), (.8, .2, -1.), 35, u([(0, 0), (1.5, 2), (2.2, 7), (T, 6)])); give(c, "r", seq(F, "r", [(still_hand("r", A, F),), (hr, .06, .52, (-.07, -.03, .02)), (still_hand("r", B, F), 2.28, T-.01, (-.09, -.13, 0), (2.24, 2.42))]), (-.8, .2, -1.), 40)
    return c, F, False, dict(moves=[path_note("basket", Ro, po, False)], taken=.62, works_on=[spot("cart bed", c0, top=.95, note="middle of the basket's floor")], **{"from": dict(clip="idle", picture=0, offset=[0, 0, 0]), "to": dict(clip="shoulder", picture=0, offset=[0, 0, 0])}), A, B
@clip
def tip(F=121):
    """down from the shoulder, rim on the edge, over, three shakes, and back up empty"""
    f = sec(F); T = f[-1]; A = B = SH; Re, be = SHB; e = lambda a, b: mj((f-a)/(b-a)); u = lambda pts: keys(F, pts, False, "pc"); E = V3(0, -.42, .80)
    def rest(tilt, out=0., up=.148, h=.165): t_ = np.radians(tilt); ax = V3(0, -np.sin(t_), np.cos(t_)); n = V3(0, -np.cos(t_), -np.sin(t_))*-1; n = n if n[2] > 0 else -n; return E+V3(.02, 0, 0)+n*up-ax*(h-out)
    b, Ro = basket_way(F, [(0, be, Re), (.42, be, Re), (.72, be+V3(-.015, -.115, .020), (yaw_of(Re)+10, 4, 0)), (1.12, (.055, -.375, 1.155), (-8, 26, 0)), (1.46, rest(80, -.02)+V3(0, .01, .03), (0, 80, 0)), (1.76, rest(112), (0, 112, 0)), (2.62, rest(116, .01), (0, 116, 0)), (2.92, rest(74, -.03)+V3(0, .015, .06), (0, 70, 0)), (3.22, (.075, -.33, 1.23), (-18, 16, 0)), (3.52, be+V3(-.004, -.085, .035), (yaw_of(Re)+4, 1, 0)), (3.80, be, Re), (T, be, Re)], 1.8)
    j = sum(bump_at(F, t0, 1, .045, False) for t0 in (1.98, 2.22, 2.46)); jj = np.gradient(j)*FPS*.045; Ro = mm(rot(X, 5.*jj), Ro); b = b+np.stack([0*j, -.010*jj, .016*j], 1)
    on_ = e(.45, 1.45)*(1-e(2.75, 3.65)); c = over(F, A, B, lean=17*on_+2*j*on_, share=.5, back=.035*on_, side=.028*on_, drop=.020*on_+.030*bump_at(F, .50, 1, .10, False)+.035*bump_at(F, 3.02, 1, .14, False), roll=3.2*on_, cyaw=-3*on_, look=(u([(0, 0), (.4, 2), (1.2, 3), (2.6, 3), (3.4, 6), (T, 0)]), u([(0, 0), (.3, 5), (1.2, 29), (2.6, 30), (3.3, 5), (T, 0)]), 5*on_))
    po = basket_origin(Ro, b); phi = u([(0, -78), (.6, -78), (1.40, -176), (2.75, -176), (3.42, -82), (T, -82)]); hr = on_side("r", Ro, b, F, phi, u([(0, -.02), (.7, -.02), (1.4, 0), (2.8, 0), (3.4, -.02), (T, -.02)])); hl = on_side("l", Ro, b, F, u([(0, 0), (.7, 0), (1.4, 4), (2.7, 4), (3.4, 0), (T, 0)]))
    give(c, "l", seq(F, "l", [(hl,)]), (.8, .2, -1.), 35, u([(0, 6), (1.2, 2), (2.8, 2), (3.6, 6), (T, 6)])); give(c, "r", seq(F, "r", [(still_hand("r", A, F),), (hr, .06, .50, (-.10, -.10, 0)), (still_hand("r", B, F), 3.45, T-.02, (-.09, -.13, 0), (3.4, 3.6))]), (-.8, .2, -1.), 40)
    return c, F, False, dict(moves=[path_note("basket", Ro, po, False, then="basket_empty")], turn=2.0, works_on=[spot("edge", E, top=.80, note="nearest edge of the tank; the grapes fall to about .75 m ahead")], falls=[1.62, 2.55], **{"from": dict(clip="shoulder", picture=0, offset=[0, 0, 0]), "to": dict(clip="shoulder", picture=0, offset=[0, 0, 0])}), A, B
@clip
def load(F=150):
    """a full basket from the ground, up along the legs and on to the cart bed; then he straightens and turns back to the next one"""
    f = sec(F); u = lambda pts: keys(F, pts, True, "pc"); g0, c0 = V3(-.31, -.36, 0), V3(0, -.60, .95); gy = -93-42
    down = u([(0, .55), (.55, 1), (1.05, 1), (1.75, .42), (2.30, .06), (3.2, .10), (3.75, 0), (4.35, .06), (4.9, .48)]); fwd = u([(0, 0), (1.9, 0), (2.75, 1), (3.15, 1), (3.8, 0), (4.8, 0)])
    feet = stance((.140, -.075, 6), (-.150, .035, -40)); dn = down**.8; c, b = body(F, 93, .47+.02*down-.03*fwd, feet, lean=u([(0, 45), (.55, 60), (1.0, 59), (1.6, 36), (2.2, 6), (2.7, 14), (3.15, 17), (3.8, 0), (4.3, 6), (4.85, 36)]), share=.55, side=.060*down+.010*fwd, back=.135*down-.015*fwd, yaw=-26*dn, bend=.9965-.35*down**1.1-.012*bump_at(F, 2.45, 1, .18), cyaw=-16*dn+u([(0, -3), (.7, 0), (1.6, 0), (2.6, 2), (3.3, 1), (4.0, -6), (4.7, -5)]), look=(-38*dn+u([(0, -7), (.8, -2), (2.0, 0), (3.2, 2), (3.8, 2), (4.3, -22), (4.8, -11)]), u([(0, 47), (.6, 50), (1.6, 36), (2.4, 20), (3.1, 32), (3.7, 6), (4.25, 26), (4.8, 45)]), 0), still=.7, breaths=2)
    b_, Ro = basket_way(F, [(0, g0, (gy, 0, 0)), (1.06, g0, (gy, 0, 0)), (1.64, (-.215, -.330, .415), (gy+14, -5, 0)), (2.10, (-.055, -.300, .760), (-98, -7, 0)), (2.30, (-.03, -.325, .930), (-95, -5, 0)), (2.56, (.0, -.455, 1.000), (-90, -3, 0)), (2.94, c0+V3(0, .006, .014), (-90, 0, 0)), (3.08, c0, (-90, 0, 0)), (F/FPS-.001, c0, (-90, 0, 0))], 1.8, False)
    po = basket_origin(Ro, b_); vb = b_.copy(); back_ = mj((f-3.35)/1.2)[:, None]; vb = vb*(1-back_)+g0*back_; vR = mix(Ro, np.tile(eul(gy)[0], (F, 1, 1)), back_[:, 0]); off = u([(0, .62), (.40, .12), (.72, 0), (3.12, 0), (3.72, 1), (4.45, 1)]); open_ = u([(.55, 1), (.88, 0), (3.02, 0), (3.22, 1), (4.8, 1)]); hi = u([(0, 0), (1.7, 0), (2.4, 1), (3.1, 1), (3.6, 0), (4.8, 0)])[:, None]
    for k in "lr":
        g = SG[k]; pole = V3(.75*g, .55, -.8)*(1-hi)+V3(1.*g, .25, .10)*hi; h = on_rope(c, F, k, vR, vb, -g, mv(rot(Z, dn*-42), V3(-g, 0, .3)), pole, loop=True)
        give(c, k, cross(h, hang(c, F, k, .5, (.03, -.02, .02)), off, open_, V3(.06*g, .02, .05)), pole, 35, -2*down+3*hi[:, 0])
    return c, F, True, dict(moves=[path_note("basket", Ro, po, True)], turn=3.1, works_on=[spot("cart bed", c0, top=.95, note="middle of the basket's floor; the bed's edge no nearer than .42"), spot("next basket", g0)], note="after turn the basket stands on the cart; at the end of the loop the next one is on the ground")
# ---------------------------------------------------------------- the wine jar: always on its left handle in the left hand. a = its axis from the foot to the mouth; S = the point of the axis .32 above the foot
AT, MOUTH = .32, .705; JX = (10., 45., -62.)          # yaw, tilt (0 = upright, 90 = level, mouth forward) and spin on the shoulder
def smooth_choice(C, A, lam=.0022, loop=False, sig=4.):
    """the cheapest smooth way through a table of costs (picture, choice)"""
    reps = 3 if loop else 1; CC = np.concatenate([C]*reps); L_ = lam*(A[:, None]-A[None])**2; V = CC[0].copy(); B_ = np.zeros((len(CC), len(A)), int); F = len(C)
    for f in range(1, len(CC)): q = V[None]+L_; B_[f] = q.argmin(1); V = q.min(1)+CC[f]
    j = V.argmin(); path = [j]
    for f in range(len(CC)-1, 0, -1): j = B_[f][j]; path.append(j)
    a = A[np.array(path[::-1])]; return soft(a[F:2*F] if loop else a, sig, loop)
def pain(q): return (q["twist"]/70)**2+np.maximum(np.abs(q["twist"])-80, 0)**2*.02+(q["flex"]/40)**2+np.maximum(np.abs(q["flex"])-50, 0)**2*.02+(q["dev"]/20)**2+np.maximum(np.abs(q["dev"])-22, 0)**2*.02+np.maximum(.012-q["gap"], 0)**2*3e3+np.minimum(q["over"]*200, 9)**2
def jar_way(c, F, pts, pole, shrug, start=None, near=None, sig=2.2, span=(-150, 60)):
    """pts: (second, S or ("mouth", point) or ("chest", S as if the trunk still stood as in the first picture), yaw, tilt). The jar's turn about its own axis is left to the comfort of the left wrist. start: the jar's own (S, R) at both ends"""
    ax = lambda y, t_: eul(y, t_)[0][:, 2]; R, t, _ = solve(dict(c, loop=False, arm_l=ARM0("l"), arm_r=ARM0("r")), F); Pb, _ = s.fk(R, t); i3 = ix["spine_03"]
    def spot_(q):
        if not isinstance(q[1][0], str): return np.asarray(q[1], float)
        if q[1][0] == "mouth": return np.asarray(q[1][1], float)-(MOUTH-AT)*ax(q[2], q[3])
        k = min(F-1, round(q[0]*FPS)); return Pb[k, i3]+R[k, i3]@R[0, i3].T@(np.asarray(q[1][1], float)-Pb[0, i3])
    P = [(q[0], spot_(q)) for q in pts]; S_ = soft(keys(F, P, False, "pc"), sig, False); yw = soft(keys(F, [(q[0], q[2]) for q in pts], False, "pc"), sig, False); tl = soft(keys(F, [(q[0], q[3]) for q in pts], False, "pc"), sig, False); R0 = eul(yw, tl); A = np.arange(span[0], span[1]+1, 15.); C = np.zeros((F, len(A)))
    for j, a in enumerate(A):
        Ro = mm(R0, np.tile(axang(Z, a), (F, 1, 1))); _, _, D = solve(dict(c, loop=False, arm_l=dict(hand_from(G["strap"], Ro, S_-AT*Ro[:, :, 2]), pole=pole, free=35, shrug=shrug), arm_r=ARM0("r")), F); C[:, j] = pain(D["arm_l"])
    s0 = JX[2]; C[[0, -1]] += ((A-s0)/6)**2; a = smooth_choice(C, A, .003, False, 5.); fade = 1-mj(sec(F)/.6)*mj((sec(F)[-1]-sec(F))/.6); a = a*(1-fade)+s0*fade; print("   jar spins %.0f..%.0f" % (a.min(), a.max())); Ro = mm(R0, rot(Z, a))
    if start is not None:       # exactly the jar of the first picture at both ends
        w = 1-mj(sec(F)/.7)*mj((sec(F)[-1]-sec(F))/.7); Ro = mix(Ro, np.tile(start[1], (F, 1, 1)), w); S_ = S_*(1-w)[:, None]+start[0]*w[:, None]
    return Ro, S_-AT*Ro[:, :, 2]
def amphora():
    """the jar lies on the left shoulder, mouth forward and up, the left hand on its outer handle; head and trunk lean a little away; the right arm hangs"""
    c, F, b, *_ = over_idle(3.-2.*GL(360, 3.2, 7.0), 0.5, -4.5+.8*GL(360, 8.0, 10.6), (-4-13*GL(360, 3.2, 7.0), 2+6*GL(360, 8.0, 10.6), -8+2*GL(360, 3.2, 7.0)), 77); base = chest_path(c, F, V3(.192, -.012, 1.555), 1.)+V3(0, 0, .004)*b[:, None]; Ro = mm(mm(c["Rc"], np.tile(eul(3., .5, -4.5)[0].T, (F, 1, 1))), np.tile(eul(JX[0], JX[1])[0]@axang(Z, JX[2]), (F, 1, 1))); po = base-AT*Ro[:, :, 2]; g = G["strap"]
    c["arm_l"] = dict(hand_from(g, Ro, po), pole=V3(.7, -.5, -1.), free=30, shrug=8+.8*b); c["fing_l"] = g["fing"]; hr = hang(c, F, "r", .8, (.02, 0, 0)); give(c, "r", dict(W=hr["W"]+noise(F, 774, .006, 1, 3, 3), R=mm(hr["R"], rotvec(noise(F, 775, 3., 1, 4, 3))), fing=hr["fing"]+noise(F, 776, 2., 1, 4, 25).reshape(F, 5, 5)*FM), (-.35, 1., -.2), 20, .8*b)
    return c, F, True, dict(layer="upper", holds=[holding("amphora", g, note="lies on the left shoulder, left hand on its outer handle")])
CL["amphora"] = amphora
def jar_base():
    A = grab("amphora"); q = np.load(os.path.join(CLIPS, "amphora.npz")); Ro, po = held_at(q["R"], q["t"], "l", G["strap"]); return A, po+AT*Ro[:, 2], Ro
BODY_ = np.where(PART("head", "neck", "spine", "clavicle", "pelvis", "thigh"))[0][::4]; _mask = np.zeros(len(s.body), bool); _mask[BODY_] = True
def make_room(c, F, Ro, po, pole, shr, hold_=None, rounds=9, gap=.007, far=.030):
    """moves the jar out of the body's way and back into the left arm's reach, a little at a time and without haste. hold_: 1 where its place matters more"""
    p0 = po.copy(); po = po.copy(); keep = np.zeros(F) if hold_ is None else hold_; f = np.arange(F)/F; fade = mj(f/.08)*mj((1-f)/.08)
    for i in range(rounds):
        R, t, D = solve(dict(c, loop=False, arm_l=dict(hand_from(G["strap"], Ro, po), pole=pole, free=35, shrug=shr), arm_r=ARM0("r")), F); P, _ = s.fk(R, t); a = D["arm_l"]; at = P[:, ix["hand_l"]]+mv(R[:, ix["hand_l"]], a["pt"]-H[ix["hand_l"]]); pull = at-a["target"]; v = skin(R, t, None, _mask); x = np.einsum("fvi,fij->fvj", v-po[:, None], Ro); sd = JAR(axg(x.reshape(-1, 3))).reshape(x.shape[:2]); j = sd.argmin(1); d = np.maximum(gap-sd[np.arange(F), j], 0); q = x[np.arange(F), j]; out = -nrm(np.c_[q[:, :2], .0*q[:, 2]]+1e-9); dr = mv(Ro, out); dr[:, 1] = np.minimum(dr[:, 1], 0); push = nrm(dr+V3(0, -.35, 0))*d[:, None]
        if i in (0, rounds-1): print("   jar: %.0f mm into the body at %d, %.0f mm out of reach at %d" % (max(0, (gap-sd.min()))*1e3, sd.min(1).argmin(), np.linalg.norm(pull, axis=1).max()*1e3, np.linalg.norm(pull, axis=1).argmax()))
        if i == rounds-1: break
        go = po-p0+soft(push*1.5+pull*1.1, 2.5, False)*(fade*(1-.7*keep))[:, None]; ln = np.linalg.norm(go, axis=1); po = p0+go*(np.tanh(ln/far)*far/np.maximum(ln, 1e-6))[:, None]
    return po
def right_on_jar(c, F, Ro, po, pole=(-.7, .3, -.9), look=V3(.1, -.75, .65)):
    """the right palm under the lower part of the jar, thumb towards its foot. look: where the palm looks"""
    return glide(c, F, "r", G["under_r"], Ro[:, :, 2], -look, po, pole, 30, loop=False, span=60, keep=.5)
def lend_right(c, F, hr, A, w, on_, pole=(-.7, .3, -.9), out=(-.06, -.16, -.02)):
    """the right arm from its hanging place (w = 0) to the jar (w = 1) and back, the short way round. on_: the seconds between which it really follows the jar"""
    i_ = np.clip(np.arange(F), round(on_[0]*FPS), round(on_[1]*FPS)); hr = {n: v[i_] for n, v in hr.items()}; a = dict(p=A["arm_r"]["p"], pt=H[ix["hand_r"]], R=np.tile(A["arm_r"]["R"], (F, 1, 1)), pole=V3(-.35, 1., -.2)); b = dict(p=hr["W"], pt=H[ix["hand_r"]], R=hr["R"], pole=np.asarray(pole, float), free=30); c["arm_r"] = blend_arm(c, F, "r", a, b, w, np.asarray(out, float)*(4*w*(1-w))[:, None]); wf = np.clip(w*1.6-.6, 0, 1)[:, None, None]; c["fing_r"] = fr(EASY, F, (5, 5))*(1-wf)+hr["fing"]*wf; return c
JAR_ENDS = {"from": dict(clip="amphora", picture=0, offset=[0, 0, 0]), "to": dict(clip="amphora", picture=0, offset=[0, 0, 0])}
@clip
def fill(F=150):
    """down from the shoulder, mouth first into the juice, a moment while it runs in, out again heavy and back up"""
    f = sec(F); T = f[-1]; A, S0, R0 = jar_base(); e = lambda a, b: mj((f-a)/(b-a)); u = lambda pts: keys(F, pts, False, "pc"); aw = e(.25, .70)*(1-e(.85, 1.25))+e(3.0, 3.32)*(1-e(3.5, 3.9)); st = u([(0, 0), (.80, .03), (1.55, 1), (2.35, 1.03), (2.75, .72), (3.15, .12), (3.45, 0), (T, 0)])
    c = over(F, A, A, lean=70*st-7*aw, share=.58, back=.020*st, side=.030*st, drop=.090*st+.030*bump_at(F, 3.75, 1, .16, False), cyaw=-3*st, yaw=0*st, roll=1*st-8*aw, look=(8*st-14*aw, 56*st-4*aw, 7*st-12*aw)); pole = V3(.7, -.5, -1.)*(1-st)[:, None]+V3(.9, .25, -.4)*st[:, None]; shr = 8*(1-np.clip(st, 0, 1))
    Ro, po = jar_way(c, F, [(0, S0, JX[0], JX[1]), (.30, S0+V3(-.002, -.006, .004), JX[0], JX[1]), (.50, (.195, -.160, 1.625), 12, 56), (.74, ("chest", (.205, -.300, 1.470)), 38, 76), (1.00, ("chest", (.130, -.390, 1.210)), 60, 84), (1.30, (.060, -.590, .930), 68, 97), (1.62, ("mouth", (.310, -.780, .540)), 72, 112), (1.90, ("mouth", (.310, -.790, .490)), 72, 110), (2.30, ("mouth", (.310, -.785, .490)), 72, 103), (2.70, (.040, -.610, .900), 70, 86), (3.08, ("chest", (.100, -.395, 1.190)), 64, 78), (3.36, ("chest", (.205, -.300, 1.490)), 40, 70), (3.64, (.196, -.120, 1.635), 12, 52), (3.93, (.192, -.045, 1.600), 11, 46), (4.22, S0, JX[0], JX[1]), (T, S0, JX[0], JX[1])], pole, shr, (S0, R0))
    po = make_room(c, F, Ro, po, pole, shr, u([(0, 0), (1.3, 0), (1.6, 1), (2.4, 1), (2.7, 0), (T, 0)])); give(c, "l", on("l", G["strap"], Ro, po, F), pole, 35, shr); s1 = np.clip(st, 0, 1)[:, None]; hr = right_on_jar(c, F, Ro, po, look=V3(.15, -.15, 1.)*(1-s1)+V3(.1, -.80, .60)*s1); lend_right(c, F, hr, A, e(.24, .84)*(1-e(3.26, 4.3)), (.84, 3.26))
    return c, F, False, dict(holds=[holding("amphora", G["strap"])], turn=[1.55, 2.45], works_on=[spot("vat", (0, -.40, .75), top=.75, juice=.55, note="nearest point of the rim; the jar goes in crosswise .70 m ahead, mouth to his left; the vat should be at least 1.1 m across")], **JAR_ENDS), A, A
@clip
def pour(F=186):
    """down from the shoulder, the mouth over the buried jar, tipped little by little until it is empty, and back up"""
    f = sec(F); T = f[-1]; A, S0, R0 = jar_base(); e = lambda a, b: mj((f-a)/(b-a)); u = lambda pts: keys(F, pts, False, "pc"); aw = e(.25, .70)*(1-e(.85, 1.25))+e(4.62, 4.94)*(1-e(5.12, 5.5)); st = u([(0, 0), (.80, .03), (1.65, 1), (3.95, 1.03), (4.35, .74), (4.75, .12), (5.05, 0), (T, 0)]); M_ = V3(.03, -.50, .475)
    c = over(F, A, A, lean=52*st-7*aw, share=.52, back=.110*st, side=-.045*st, drop=.120*st+.022*bump_at(F, 4.95, 1, .16, False), cyaw=-13*st, yaw=-6*st, roll=0*st-8*aw, look=(8*st-14*aw, 48*st-4*aw, 6*st-12*aw)); pole = V3(.7, -.5, -1.)*(1-st)[:, None]+V3(.9, .25, -.4)*st[:, None]; shr = 8*(1-np.clip(st, 0, 1))
    Ro, po = jar_way(c, F, [(0, S0, JX[0], JX[1]), (.30, S0+V3(-.002, -.006, .004), JX[0], JX[1]), (.50, (.195, -.160, 1.625), 12, 56), (.74, ("chest", (.205, -.300, 1.470)), 38, 76), (1.00, ("chest", (.130, -.390, 1.210)), 60, 84), (1.38, ("chest", (.000, -.420, 1.030)), 66, 93), (1.74, ("mouth", M_+V3(0, .01, .03)), 62, 104), (2.05, ("mouth", M_), 62, 111), (3.0, ("mouth", M_), 64, 124), (3.75, ("mouth", M_), 60, 139), (3.98, ("mouth", M_+V3(0, 0, .015)), 60, 134), (4.35, ("chest", (-.010, -.420, 1.030)), 66, 92), (4.70, ("chest", (.090, -.395, 1.180)), 64, 78), (4.98, ("chest", (.205, -.300, 1.490)), 40, 70), (5.26, (.196, -.120, 1.635), 12, 52), (5.55, (.192, -.045, 1.600), 11, 46), (5.82, S0, JX[0], JX[1]), (T, S0, JX[0], JX[1])], pole, shr, (S0, R0))
    po = make_room(c, F, Ro, po, pole, shr, u([(0, 0), (1.6, 0), (1.9, 1), (3.95, 1), (4.2, 0), (T, 0)])); give(c, "l", on("l", G["strap"], Ro, po, F), pole, 35, shr); s1 = np.clip(st, 0, 1)[:, None]; hr = right_on_jar(c, F, Ro, po, look=V3(.15, -.15, 1.)*(1-s1)+V3(.1, -.80, .60)*s1); lend_right(c, F, hr, A, e(.24, .84)*(1-e(4.88, 5.92)), (.84, 4.88))
    mouth = po+MOUTH*Ro[:, :, 2]; return c, F, False, dict(holds=[holding("amphora", G["strap"])], turn=[2.0, 4.0], works_on=[spot("buried jar", (0, -.50, .40), top=.40, note="middle of its mouth")], pours_from=dict(at=rnd(axg(mouth[90])), note="the amphora's lip in the middle of the pouring; it stays there within a centimetre or two"), **JAR_ENDS), A, A
# ---------------------------------------------------------------- the windlass of the press
DRUM = V3(0, -.72, .75)
def bar_at(th, r): a = np.radians(th); return DRUM+np.stack([0*a, np.sin(a), np.cos(a)], 1)*r
@clip
def winch(F=90):
    """both hands high on the next bar, down with it through a quarter turn, at the end with his weight over it and the elbows out, let go, up again. The hips stay back: the bar that has come down points at him"""
    f = sec(F); a, b = .30, 1.62; u = lambda pts: keys(F, pts, True, "pc"); A0 = 10.; th = np.where(f < a, A0, A0+90*mj((f-a)/(b-a))); up = mj((f-1.74)/.98); th = np.where(f > 1.74, A0+90-90*up, th); d = (bar_at(th, 1.)-bar_at(th, 0.)); off = bump_at(F, 2.20, 1., .21)
    feet = stance((.150, -.150, 12), (-.150, .230, -24)); c, br = body(F, 95, u([(0, .60), (.5, .48), (1.5, .42), (2.2, .50), (2.8, .60)]), feet, lean=u([(0, 31), (.32, 28), (.85, 29), (1.30, 42), (1.62, 51), (1.80, 50), (2.35, 32), (2.80, 31)]), share=.55, back=u([(0, .10), (.32, .105), (.95, .150), (1.62, .205), (1.85, .195), (2.4, .12), (2.8, .10)]), sag=u([(0, .02), (.3, .025), (1.0, .055), (1.62, .100), (1.85, .095), (2.4, .03), (2.8, .02)]), cyaw=u([(0, -5), (1.0, 0), (1.7, 2), (2.6, -5)]), look=(0, u([(0, -6), (.5, 4), (1.6, 22), (1.9, 20), (2.4, -2), (2.8, -8)]), 0), still=.7, breaths=1, bend=.990)
    w = np.clip(bump_at(F, 2.23, 1.35, .27), 0, 1); c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r")
    for k, r in (("l", .420), ("r", .545)):
        g = SG[k]; po = bar_at(th, r)+off[:, None]*V3(.045*g, .085, .02); pole = V3(1.*g, .30, -.35); h = glide(c, F, k, G["bar_"+k], d, np.stack([0*th, np.cos(np.radians(th)), -np.sin(np.radians(th))], 1), po, pole, near=0, span=45, keep=.3); h["fing"] = h["fing"]*(1-w)[:, None, None]+fr(LOOSE, F, (5, 5))*w[:, None, None]; give(c, k, h, pole, 35, 1.5*br+5*mj((40-th)/22))
    return c, F, True, dict(pull=[a, b], works_on=[dict(kind="windlass", at=rnd(axg(DRUM)), bars=4, bar=.60, plane=0., start=10, turn=90, note="a bar 10 degrees from upright, leaning towards him, is gripped; from pull[0] to pull[1] it goes down towards him to 100 degrees, along s*s*s*(10-15*s+6*s*s); the drum then stands still and the next bar is where the first one was. The bars lie in the plane x = 0, 4 cm thick; hands at .42 (left) and .545 m (right) from the axis")])
def lie(prop, floor, yaw=0.):
    """a basket standing in the room, by the middle of its floor"""
    Ro = axang(Z, yaw); return dict(prop=prop, at=rnd(axg(np.asarray(floor, float)+Ro@RIM)), quaternion=quat_g(Ro))
# ---------------------------------------------------------------- long tools: the lower (right) hand holds them, the left hand runs along the shaft
def tool_way(F, pts, sig=2.2, loop=True):
    """pts: (second, right hand, from the hand towards the blade, where the hollow side looks[, turn about the shaft])"""
    M = []
    for q in pts: b = nrm(V3(*q[2])); h = V3(*q[3]); h = nrm(h-b*(h@b)); R = np.stack([np.cross(-h, -b), -h, -b], 1); M.append(R@axang(Z, q[4]) if len(q) > 4 else R)
    return softR(rkeys(F, [(q[0], m) for q, m in zip(pts, M)], loop), sig, loop), soft(keys(F, [(q[0], V3(*q[1])) for q in pts], loop, "pc"), sig, loop)
def two_hands(c, F, Ro, po, far, poles=((.75, .5, -.8), (-.75, .5, -.8)), shr=(0., 0.)):
    """right hand fixed on the shaft, left hand far metres above it"""
    u = Ro[:, :, 2]; c["arm_l"] = ARM0("l"); c["arm_r"] = dict(pole=V3(*poles[1]), free=40); gr = best_roll(c, F, "r", G["shaft_r"], Ro, po); c["arm_r"].update(hand_from(gr, Ro, po), shrug=shr[1]); c["fing_r"] = gr["fing"]; pl = po+u*fr(far, F, ())[:, None]
    best = None
    for s_ in (1, -1):
        for n in (V3(0, 0, -1), V3(-1, 0, 0), V3(0, 0, 1), V3(0, 1, 0)):
            h = glide(c, F, "l", G["shaft_l"], u*s_, n, pl, V3(*poles[0]), span=60, keep=.05, say=False); _, _, D = solve(dict(c, loop=True, arm_l=dict(p=h["W"], pt=H[ix["hand_l"]], R=h["R"], pole=V3(*poles[0]), free=40)), F); q = pain(D["arm_l"]).mean()+.6*pain(D["arm_l"]).max()
            if best is None or q < best[0]: best = (q, h, s_, n)
    print("   left hand: thumb %s the blade, comfort %.1f" % ("away from" if best[2] > 0 else "towards", best[0])); give(c, "l", best[1], V3(*poles[0]), 40, shr[0]); return gr
@clip
def scoop(F=105):
    """a wooden shovel over the edge of the tank, under the skins, up, round to the right and turned over above the basket"""
    f = sec(F); u = lambda pts: keys(F, pts, True, "pc"); up = (0, -.35, .94); D = V3(-.62, -.10, 0)
    Ro, po = tool_way(F, [(0, (.06, -.41, 1.06), (-.40, -.74, -.48), up), (.50, (.08, -.47, .975), (-.36, -.70, -.62), up), (.92, (.06, -.53, .940), (-.35, -.84, -.42), up), (1.32, (.05, -.42, 1.055), (-.47, -.87, -.16), up), (1.82, (-.18, -.34, 1.01), (-.86, -.45, -.24), (-.2, -.1, .97)), (2.22, (-.26, -.27, .885), (-.68, .30, -.68), (-.55, .1, .8)), (2.46, (-.26, -.265, .895), (-.68, .30, -.66), (-.55, .1, .8), 112), (2.64, (-.26, -.265, .880), (-.68, .30, -.67), (-.55, .1, .8), 118), (3.02, (-.14, -.33, 1.02), (-.80, -.48, -.34), (-.3, -.2, .93), 20)], 2.)
    go = u([(0, 0), (1.25, 0), (2.15, 1), (2.6, 1), (3.4, .02)]); inn = u([(0, .35), (.55, .9), (.95, 1), (1.5, .15), (2.2, 0), (3.0, 0)]); feet = stance((.135, -.110, 10), (-.140, .060, -34))
    c, br = body(F, 97, .52+.08*inn-.24*go, feet, lean=5+25*inn+24*go, share=.5, yaw=-20*go, cyaw=-22*go+3*inn, back=.03*inn+.07*go, sag=.022*inn+.065*go, look=(-12*go, 14+18*inn+22*go, 0), still=.7, breaths=1, bend=.992); gr = two_hands(c, F, Ro, po, u([(0, .44), (.9, .46), (1.8, .40), (2.4, .38), (3.0, .41)]))
    return c, F, True, dict(holds=[holding("shovel", gr, second="left"), holding("shovel_pulp", gr, when=[.92, 2.46])], lies=[lie("basket_pulp", D, 65.)], turn=[.92, 2.46], works_on=[spot("edge", (0, -.42, .80), top=.80, note="the skins lie .55 to .70 high, .75 to 1.15 m ahead")])
@clip
def fork(F=120):
    """hay from low on the right on two prongs, up and across to the manger in front, turned out and shaken off"""
    f = sec(F); u = lambda pts: keys(F, pts, True, "pc"); up = (0, -.2, .98)
    Ro, po = tool_way(F, [(0, (-.30, -.40, .755), (-.42, -.28, -.86), (-.5, -.3, .8)), (.44, (-.335, -.42, .670), (-.38, -.24, -.89), (-.5, -.4, .75)), (.84, (-.235, -.40, .755), (-.78, -.42, -.46), (-.3, -.3, .9)), (1.42, (-.08, -.42, .955), (-.72, -.67, -.18), up), (1.98, (.05, -.47, 1.045), (-.43, -.90, -.05), up), (2.30, (.05, -.52, 1.040), (-.38, -.88, -.28), up, 70), (2.50, (.05, -.51, 1.015), (-.38, -.86, -.34), up, 118), (2.66, (.05, -.49, 1.045), (-.39, -.88, -.27), up, 112), (3.10, (.0, -.40, 1.030), (-.52, -.80, -.28), up, 24), (3.55, (-.17, -.41, .880), (-.62, -.46, -.63), (-.3, -.2, .93))], 2.)
    low = u([(0, .78), (.46, 1), (.84, .92), (1.45, .35), (1.95, 0), (2.9, 0), (3.5, .45)]); fw = u([(0, 0), (1.4, .2), (2.1, 1), (2.65, 1), (3.2, 0)]); feet = stance((.140, -.120, 8), (-.145, .070, -36))
    c, br = body(F, 99, .44-.14*low+.22*fw, feet, lean=6+41*low+9*fw, share=.52, yaw=-20*low, cyaw=-18*low, back=.105*low-.01*fw, sag=.120*low+.006, look=(-8*low, 12+26*low+8*fw, 0), still=.7, breaths=1, bend=.992); gr = two_hands(c, F, Ro, po, u([(0, .38), (.8, .40), (1.6, .42), (2.2, .42), (3.0, .41)]))
    return c, F, True, dict(holds=[holding("fork", gr, second="left"), holding("fork_hay", gr, when=[.66, 2.48])], turn=[.66, 2.48], works_on=[spot("manger", (0, -.56, .80), top=.80, note="nearest edge; the hay falls about 1 m ahead"), spot("hay", (-.68, -.60, 0), note="the heap he takes it from, at least .25 m high")])
def lead():
    """an ox goad over the right shoulder, held in front of the chest; the left arm is left to idle or walk"""
    c, F, b, *_ = over_idle(-1.5+2.5*GL(360, 4.6, 8.2), 1.5, 1., (16*GL(360, 4.6, 8.2)-2, 3+4*GL(360, 9.0, 11.2), 0), 79); d = nrm(V3(.045, .60, .72)); po = chest_path(c, F, V3(-.185, -.235, 1.185), 1.); Ro = mm(mm(c["Rc"], np.tile(c["Rc"][0].T, (F, 1, 1))), mm(frames(V3(1, 0, 0), d, F), rotvec(noise(F, 791, .5, 1, 4, 3)))); c["arm_l"] = ARM0("l"); hl = hang(c, F, "l", .8); give(c, "l", hl, (.35, 1., -.2), 20, .8*b); c["arm_r"] = dict(pole=V3(-.6, .5, -1.), free=35); gr = best_roll(c, F, "r", G["goad"], Ro, po); c["arm_r"].update(hand_from(gr, Ro, po), shrug=1+.8*b); c["fing_r"] = gr["fing"]
    return c, F, True, dict(layer="upper", holds=[holding("goad", gr, note="lies on the right shoulder")], without=["left arm"])
CL["lead"] = lead
# ---------------------------------------------------------------- the hens and the hand mill
FULL_H = fingers((-2, -8, -2, 0, 0), bend(34, 40, 18), bend(38, 42, 20), bend(42, 44, 20), bend(46, 46, 22)); SPILL = fingers((-16, -14, -4, 0, 0), bend(8, 14, 8), bend(8, 14, 8), bend(10, 16, 8), bend(14, 18, 10))
def hand_curve(F, pts, loop=True, sig=1.8):
    """pts: (second, palm at, fingers towards, palm looks[, fingers])"""
    R = softR(rkeys(F, [(q[0], hand_R("r", V3(*q[2]), V3(*q[3]))[0]) for q in pts], loop), sig, loop); return R, soft(keys(F, [(q[0], V3(*q[1])) for q in pts], loop, "pc"), sig, loop)
@clip
def feed(F=150):
    """the shallow basket on the left hand and against the left hip; a handful out of it and away in a low arc, twice, not quite alike"""
    f = sec(F); u = lambda pts: keys(F, pts, True, "pc"); cast_ = [(1.22, 1.72), (3.72, 4.22)]; out = u([(0, .35), (.42, 0), (.80, 0), (1.18, .7), (1.60, 1), (2.05, .75), (2.62, .1), (2.92, 0), (3.30, 0), (3.68, .7), (4.10, 1), (4.55, .8)]); far_ = u([(0, 0), (1.6, 0), (2.9, 1), (4.1, 1), (4.9, 0)])
    c, b = body(F, 101, .58-.16*out, stance((.130, -.050, 16), (-.125, .020, -18)), lean=5+4*out, share=.35, cyaw=9-19*out-5*far_*out, roll=-1.5+1.5*out, look=(8-22*out-10*far_*out, 24+2*out, 0), still=.8, breaths=2, bend=.990)
    bc = V3(.235, -.315, 1.055); phi = 58.; Rb = mm(mm(c["Rc"], np.tile(c["Rc"].mean(0).T, (F, 1, 1))), np.tile(axang(Z, phi), (F, 1, 1))); Rb = softR(np.stack([axang(Z, phi)@axang(X, a) for a in 1.2*np.sin(2*np.pi*f/5)]), 1., True); po = bc+c["pel"]-c["pel"].mean(0)+mv(Rb, V3(.170, 0, 0)); g = G["grains"]
    c["arm_r"] = ARM0("r"); c["arm_l"] = ARM0("l"); give(c, "l", on("l", g, Rb, po, F), (.75, .9, -.7), 35, .8*b)
    K_ = []
    for a, e in ((0., 0.), (2.5, 1.)): K_ += [(a+.02, (-.12, -.40, 1.13), (.35, -.80, -.45), (.45, .05, -.9)), (a+.40, (.115, -.345, 1.085), (.40, -.42, -.82), (.62, .30, -.6)), (a+.62, (.150, -.335, 1.052), (.30, -.62, -.72), (.45, .62, -.4)), (a+.84, (.125, -.365, 1.095), (.12, -.95, -.10), (.15, .10, .98)), (a+1.18, (-.13, -.445, 1.045), (.05, -.97, -.22), (.40, -.10, .90)), (a+1.45+.02*e, (-.335-.02*e, -.455, .930), (-.36, -.80, -.48), (.25, -.62, .74)), (a+1.72, (-.485+.03*e, -.330-.04*e, .930+.02*e), (-.74, -.50, -.45), (.10, -.74, .66)), (a+2.05, (-.455, -.250, .985), (-.62, -.52, -.58), (.45, -.70, .10))]
    R, p = hand_curve(F, K_); w = u([q for a in (0, 2.5) for q in ((a+.10, .15), (a+.42, .10), (a+.70, 1), (a+1.20, 1), (a+1.48, 0), (a+1.95, 0))])
    c["arm_r"] = dict(p=p, R=R, pole=V3(-.75, .7, -.7), free=40, shrug=.8*b+2*out); c["fing_r"] = SPILL*(1-w)[:, None, None]+FULL_H*w[:, None, None]
    return c, F, True, dict(holds=[holding("grains", g, note="stands on the left hand, against the hip")], moments=dict(cast=[list(q) for q in cast_], note="grain leaves the right hand"))
MILL = V3(0, -.40, .92)
@clip
def grind(F=360):
    """six turns of the hand mill, two seconds each; once the left hand takes a pinch of grain from the bowl beside it and lets it run into the eye of the stone"""
    f = sec(F); T = 2.; th = np.radians(-90)-2*np.pi*f/T; u = lambda pts: keys(F, pts, True, "pc"); s_, c_ = np.sin(th), np.cos(th); peg = MILL+np.stack([.16*c_, .16*s_, 0*f+.062], 1); fd = u([(0, 0), (3.6, 0), (4.6, 1), (7.4, 1), (8.4, 0)])
    c, b = body(F, 103, .52+.05*c_, stance((.125, -.055, 14), (-.135, .070, -20)), lean=21-6*s_, share=.42, cyaw=9-7*s_+2*c_, roll=-1+1.2*c_, look=(-2+4*fd, 27+3*fd, 0), still=.7, breaths=4, bend=.988, back=.004+.012*s_)
    c["arm_l"] = ARM0("l"); hl = hang(c, F, "l", .8); pole = V3(-.85, .7, -.55); gr = glide(c, F, "r", G["peg"], np.tile(Z, (F, 1)), V3(.8, -.5, 0), peg, pole, near=0, span=75, keep=.25); give(c, "r", gr, pole, 40, 1.2*b)
    bowl = V3(.300, -.345, .975); eye = MILL+V3(.012, .010, .115); K_ = [(3.55, None, None, None), (4.55, bowl+V3(0, .01, .075), (-.10, -.55, -.83), (-.55, .10, -.55)), (4.95, bowl+V3(0, 0, .030), (-.10, -.50, -.86), (-.55, .10, -.55)), (5.25, bowl+V3(0, 0, .034), (-.10, -.50, -.86), (-.55, .10, -.55)), (5.75, (bowl+eye)/2+V3(.02, .01, .13), (-.40, -.65, -.62), (-.35, .15, -.75)), (6.30, eye+V3(0, 0, .055), (-.55, -.45, -.70), (-.45, .30, -.70)), (7.10, eye+V3(.004, 0, .050), (-.55, -.45, -.70), (-.45, .30, -.70)), (7.55, eye+V3(.10, .07, .10), (-.30, -.60, -.70), (-.50, .20, -.70))]
    K_ = K_[1:]; pinch = fingers((10, 8, 0, -8, -8), bend(56, 40, 16), bend(60, 42, 16), bend(66, 50, 22), bend(70, 54, 26)); from grips import pad_of; a, _, _ = pad_of("l", pinch, "index"); b_, n_, _ = pad_of("l", pinch, "middle"); pt = (a+b_)/2+n_*.006; pinch = close_on("l", lambda v: np.linalg.norm(v-pt, axis=1)-.0065, (), pinch, thumb=pt+n_*.0065)
    open_ = fingers((-4, 0, -4, 0, 0), bend(40, 32, 12), bend(44, 34, 12), bend(52, 42, 18), bend(58, 46, 22)); R = softR(rkeys(F, [(q[0], hand_R("l", V3(*q[2]), V3(*q[3]))[0]) for q in K_], True), 1.8, True); p = soft(keys(F, [(q[0], V3(*q[1])) for q in K_], True, "pc"), 1.8, True); w = u([(0, 0), (4.75, 0), (5.10, 1), (6.30, 1), (6.60, .75), (7.0, .72), (7.30, .1), (7.9, 0)]); fg = open_*(1-w)[:, None, None]+pinch*w[:, None, None]
    hf = dict(W=p-mv(R, pt-H[ix["hand_l"]]), R=R, fing=fg); give(c, "l", cross(hl, hf, fd, wf=fd), V3(.45, .6, -1.), 35, 1.*b+2*fd)
    return c, F, True, dict(works_on=[dict(kind="hand mill", at=rnd(axg(MILL)), top=.92, peg=.16, seconds=T, start=-90, note="seen from above the peg goes round clockwise, one turn in 2 s; at second 0 it stands on the far side from her. In game axes: x = .16*cos(a), z = .40 - .16*sin(a), a = -90 degrees - 180 degrees * second. The hand holds the peg .03 to .10 above the top"), spot("grain bowl", bowl, note="its rim .975 high; no wider than .16")], moments=dict(take=[4.95, 5.25], feed=[6.3, 7.1]))
def finish_all(names):
    for n in names or list(CL): run(CL, [n]) if CL[n].__name__ not in LAYER else layer(n)
LAYER = ("amphora", "lead")
def layer(n):
    c, F, loop, meta = CL[n](); c["loop"] = True; R, t, D = solve(c, F); R[:, LOW] = I_["R"][:, LOW]; t = I_["t"].copy(); check(n, R, t, D, True, "", solids=()); save(n, R, t, True, **meta)
I_ = UP.I_
if __name__ == "__main__": finish_all(sys.argv[1:])
