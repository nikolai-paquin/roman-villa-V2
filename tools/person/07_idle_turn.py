"""Idle (12 s loop, weight on his right leg) and two stepping turns, posed by hand rules and solved with leg IK. -> clips/idle.npz, turn_left.npz, turn_right.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
s = S(); FPS = 30; ix = s.ix; X, Y, Z = np.eye(3); I = np.eye(3); LEG = np.linalg.norm(s.h("calf_l")-s.h("thigh_l"))+np.linalg.norm(s.h("foot_l")-s.h("calf_l"))
FOOT = dict(l=(np.array([.118, -.050]), 19.), r=(np.array([-.082, .012]), 9.)); ZA = s.h("foot_l")[2]; W0 = .22     # ankle position, turn-out in degrees; share of weight on the left leg
rot2 = lambda a, p: axang(Z, a)[:2, :2]@p
def frame(p):
    """p: dict of named values -> R (B,3,3), t (3,), overreach"""
    R = np.tile(I, (len(s.names), 1, 1)); g = lambda k, d=0.: p.get(k, d); ya = p["yaw"]
    Rp = axang(Z, ya+g("pelvis_yaw"))@axang(Y, g("tilt"))@axang(X, g("pelvis_pitch")); Rc = axang(Z, p["chest_yaw"])@axang(Y, g("chest_tilt"))@axang(X, g("chest_pitch")); Rh = axang(Z, p["head_yaw"])@axang(Y, g("head_tilt"))@axang(X, g("head_pitch"))
    R[ix["pelvis"]] = Rp; mid = lambda a, b, w: slerp(a[None], b[None], np.array([w]))[0]
    R[ix["spine_01"]] = mid(Rp, Rc, .30); R[ix["spine_02"]] = mid(Rp, Rc, .65); R[ix["spine_03"]] = Rc; R[ix["neck_01"]] = mid(Rc, Rh, .5); R[ix["head"]] = Rh; R[ix["eye_l"]] = R[ix["eye_r"]] = Rh
    for k, sg in (("l", 1), ("r", -1)):
        R[ix["clavicle_"+k]] = Rc@axang(Y, -sg*g("shrug")); A = axang(Z, p["arm_yaw"])
        R[ix["upperarm_"+k]] = Ru = A@axang(Y, -sg*g("abduct_"+k))@axang(X, g("swing_"+k)); R[ix["lowerarm_"+k]] = Rl = Ru@axang(X, g("elbow_"+k))@axang(Z, -sg*g("twist_"+k)); R[ix["hand_"+k]] = Rhn = Rl@axang(X, g("wrist_"+k)); ax = Rhn@np.array([0, 1., 0])
        for f in ("index", "middle", "ring", "pinky", "thumb"):
            c = g("curl_"+k)*(.4 if f == "thumb" else 1)*{"index": .8, "pinky": 1.2}.get(f, 1); q = Rhn
            for j in (1, 2, 3): q = axang(ax, sg*c)@q; R[ix["%s_0%d_%s" % (f, j, k)]] = q
    fr = {k: np.r_[p["foot_"+k][0], ZA+p["foot_"+k][2]] for k in "lr"}; fy = {k: p["foot_"+k][1] for k in "lr"}; w = p["w"]; xy = fr["r"][:2]*(1-w)+fr["l"][:2]*w+rot2(ya, np.array([0, -.016]))+np.array([g("dx"), g("dy")])
    t = np.r_[xy-s.h("pelvis")[:2]+np.array([0, 0]), 0.]; t[:2] = xy-s.h("pelvis")[:2]; P, _ = s.fk(R[None], t[None]); z_ok = []
    for k in "lr":
        h = P[0, ix["thigh_"+k]]; an = fr[k]; r = LEG*(.9975 if k == p["stance"] else .9985); d2 = r*r-np.sum((h[:2]-an[:2])**2); z_ok.append(an[2]+np.sqrt(max(d2, 0))-h[2])
    t[2] = min(z_ok) if g("z", None) is None else g("z"); 
    for k in "lr":
        yw = axang(Z, .55*fy[k]*(1 if k == "l" else -1) if False else fy[k]*.6+(ya+g("pelvis_yaw"))*.4); R[ix["thigh_"+k]] = yw; R[ix["calf_"+k]] = yw; pt = p["foot_"+k][3]; Rf = axang(Z, fy[k])@axang(X, pt)
        an = fr[k]; R, o = leg_ik(s, R, t, k, an, Rf, pole=axang(Z, fy[k]*.7+ya*.3)@np.array([0, -1., .02])); R[ix["ball_"+k]] = axang(Z, fy[k])@axang(X, min(pt, 0)*0) if pt > 0 else Rf
    return R, t
def make(name, ps, loop):
    zs = None; R = []; T = []
    for p in ps: a, b = frame(p); R.append(a); T.append(b)
    z = np.array(T)[:, 2]; n = len(z); k = np.exp(-.5*(np.arange(-6, 7)/2.5)**2); k /= k.sum(); pad = np.r_[z[-6:], z, z[:6]] if loop else np.r_[np.full(6, z[0]), z, np.full(6, z[-1])]; mn = np.array([pad[i:i+13].min() for i in range(n)]); pad = np.r_[mn[-6:], mn, mn[:6]] if loop else np.r_[np.full(6, mn[0]), mn, np.full(6, mn[-1])]; zz = np.convolve(pad, k, "valid"); zz = np.minimum(zz, z)
    R, T = map(np.array, zip(*[frame({**p, "z": q}) for p, q in zip(ps, zz)])); P, _ = s.fk(R, T); kn = {k: np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f', (R[:, ix["thigh_"+k]]@(s.h("calf_"+k)-s.h("thigh_"+k))), R[:, ix["calf_"+k]]@(s.h("foot_"+k)-s.h("calf_"+k)))/np.linalg.norm(s.h("calf_"+k)-s.h("thigh_"+k))/np.linalg.norm(s.h("foot_"+k)-s.h("calf_"+k)), -1, 1))) for k in "lr"}
    er = max(np.abs(P[:, ix["foot_"+k]]-np.array([np.r_[p["foot_"+k][0], ZA+p["foot_"+k][2]] for p in ps])).max() for k in "lr"); print(name, "frames", n, "ankle error mm %.2f" % (er*1000), "knee l", kn["l"].min().round(), kn["l"].max().round(), "r", kn["r"].min().round(), kn["r"].max().round(), "pelvis z", T[:, 2].min().round(4), T[:, 2].max().round(4), "loop err", np.abs(P[0]-P[-1]).max().round(4))
    np.savez(os.path.join(SRC, "clips", name+".npz"), R=R, t=T, fps=FPS, speed=0., loop=loop, yaw=np.array([p["yaw"] for p in ps]))
N = 360; ph = lambda k, o=0.: np.sin(2*np.pi*(k*np.arange(N)/N+o))
def sway(seed, amp): r = np.random.default_rng(seed); o = r.random(4); w = np.array([1, .7, .45, .28]); return amp*sum(w[i]*ph(i+1, o[i]) for i in range(4))/1.6
br = ph(3, -.25); br = .5+.5*br; br = br**1.25         # three slow breaths
hy = sway(5, 3.2); hy += 5*np.exp(-.5*((np.arange(N)-215)/34.)**2)       # one slow look a little to his left
def base_pose(i, z=0):
    a = lambda s_, m: sway(s_, m)[i]
    return dict(yaw=0., w=W0+a(1, .035), dx=a(2, .003), dy=a(3, .004), tilt=3.4+a(4, .5), pelvis_yaw=-4.+a(6, .6), pelvis_pitch=1.0, chest_yaw=1.0+a(7, .9), chest_tilt=-1.6+a(8, .35), chest_pitch=1.5-1.1*br[i]+a(9, .3), head_yaw=-1.+hy[i], head_tilt=1.0+a(10, .7), head_pitch=1.2-.4*br[i]+a(11, .9), shrug=.2+1.3*br[i], arm_yaw=0.+a(12, .8),
        abduct_l=2.0+.4*br[i]+a(13, .3), abduct_r=1.2+.4*br[i]+a(14, .3), swing_l=1.5+a(15, .7), swing_r=-1.5+a(16, .7), elbow_l=-3+a(17, .9), elbow_r=-6+a(18, .9), twist_l=5., twist_r=3., wrist_l=2.+a(19, 1.), wrist_r=0.+a(20, 1.), curl_l=1.+a(21, 1.6), curl_r=3.+a(22, 1.6),
        foot_l=(FOOT["l"][0], FOOT["l"][1], 0., 0.), foot_r=(FOOT["r"][0], -FOOT["r"][1], 0., 0.), stance="r")
make("idle", [base_pose(i) for i in range(N)], True)
def turn(sgn, F=54):
    ps = []; b0 = base_pose(0); a, b = ("l", "r") if sgn > 0 else ("r", "l"); steps = [(a, 5, 19, 0, 58), (b, 21, 36, 0, 90), (a, 38, 50, 58, 90)]
    if sgn < 0: steps = [(a, 7, 21, 0, 58), (b, 23, 37, 0, 90), (a, 39, 51, 58, 90)]
    wkey = {"l": .10, "r": .90}      # share on the left while that foot is in the air
    fr_ = [0, steps[0][1], steps[0][2]-3, steps[1][1], steps[1][2]-3, steps[2][1], steps[2][2]-2, F-1]; wv = [b0["w"], wkey[a], wkey[a], wkey[b], wkey[b], wkey[a], wkey[a]*.7+b0["w"]*.3, b0["w"]]
    def ease(f, a_, b_): return smooth(np.array((f-a_)/(b_-a_)))
    from numpy import interp
    ws = interp(np.arange(F), fr_, wv); k = np.exp(-.5*(np.arange(-5, 6)/2.2)**2); k /= k.sum(); q = np.convolve(np.r_[np.full(5, ws[0]), ws, np.full(5, ws[-1])], k, "valid"); e = smooth(np.arange(F)/6.)*smooth((F-1-np.arange(F))/6.); ws = q*e+np.where(np.arange(F) < F/2, ws[0], ws[-1])*(1-e)
    for f in range(F):
        p = dict(b0); body = 90*float(smooth(np.array(f/(F-1)))); p["yaw"] = sgn*body; p["chest_yaw"] = sgn*90*ease(f, 3, 42)+b0["chest_yaw"]; p["head_yaw"] = sgn*90*ease(f, 0, 34)+b0["head_yaw"]; p["arm_yaw"] = sgn*90*ease(f, 5, 47)+b0["arm_yaw"]; p["w"] = ws[f]; p["dx"], p["dy"] = rot2(p["yaw"], np.array([b0["dx"], b0["dy"]])); arc = np.sin(np.pi*np.clip((f-3)/(F-6), 0, 1)); p["swing_l"] += 6*np.sin(2*np.pi*f/F)*arc; p["swing_r"] -= 6*np.sin(2*np.pi*f/F)*arc; p["tilt"] = b0["tilt"]*(1-arc*.7); p["pelvis_pitch"] = 1+arc*1.
        for k_ in "lr":
            y = 0.; lift = 0.; pt = 0.
            for (kk, f0, f1, y0, y1) in steps:
                if kk != k_: continue
                if f >= f1: y = y1
                elif f > f0:
                    u = (f-f0)/(f1-f0); y = y0+(y1-y0)*float(smooth(np.array(np.clip((u-.12)/.76, 0, 1)))); lift = .042*np.sin(np.pi*u)**1.3; pt = 13*np.sin(np.pi*min(1, u/.7))**2*(u < .7)
            y0 = b0["foot_"+k_][1]; p["foot_"+k_] = (rot2(sgn*y, b0["foot_"+k_][0]), y0+sgn*y, lift+.0004*0+max(0, pt)*.0011, pt)
        p["stance"] = "l" if ws[f] > .5 else "r"; ps.append(p)
    return ps
make("turn_left", turn(1), False); make("turn_right", turn(-1), False)
i = np.load(os.path.join(SRC, "clips/idle.npz")); 
for n, a in (("turn_left", 90), ("turn_right", -90)):
    c = np.load(os.path.join(SRC, "clips", n+".npz")); Pc, _ = s.fk(c["R"], c["t"]); Pi, _ = s.fk(i["R"][:1], i["t"][:1]); print(n, "start gap mm", (np.abs(Pc[0]-Pi[0]).max()*1000).round(2), "end gap mm", (np.abs(Pc[-1]-Pi[0]@axang(Z, a).T).max()*1000).round(2))
