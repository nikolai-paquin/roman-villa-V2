"""The guards: arms (upper body only: spear upright in the right hand, shield on the left arm), stick (upper body only: the captain's vine stick), guard, command (the captain at a post), drill. 32_guards.py [name ...]
What they hold is in cast/gear.py; the drawing code gives the captain stick for arms and command for guard (people.json, own)."""
import importlib; from poses import *; from grips import *; U = importlib.import_module("26_upper"); over_idle, GL, LOW, I_ = U.over_idle, U.GL, U.LOW, U.I_
G = load(); FM = np.array([1, 1, 1, .2, .2])
def ortho(R): u, _, v = np.linalg.svd(R); return u@v
def quats(F, pts, loop=True):
    q4 = [q_from(pts[0][1][None])[0]]
    for _, M in pts[1:]: q = q_from(M[None])[0]; q4.append(q if q@q4[-1] >= 0 else -q)
    return r_from(nrm(keys(F, [(a[0], v) for a, v in zip(pts, q4)], loop)))
def fing(g, F, seed): return g["fing"]+noise(F, seed, .8, 1, 4, 25).reshape(F, 5, 5)*np.array([1, 1, 1, 0, 0])
def shield_at(yaw, lean=0., roll=0.):
    """turn of the shield in the room: yaw 0 = its face looks ahead, 90 = to his left; lean + = the top towards him"""
    return axang(Z, yaw)@axang(X, -lean)@axang(Y, roll)
def spear_arm(c, F, b, hand, up, seed, pole=(-.55, .7, -1.), stiff=.8):
    """the spear by a point of its shaft and the way it stands"""
    g = G["spear"]; ky = nrm(np.asarray(up, float)); Ro = mm(frames(np.array([-1., .25, 0]), ky, F), rotvec(noise(F, seed, .5*stiff, 1, 4, 3))); po = hand-Ro[:, :, 2]*SPEAR_AT; c["arm_r"] = dict(pole=np.array(pole), free=35); c.setdefault("arm_l", ARM0("l")); g = best_roll(c, F, "r", g, Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array(pole), free=35, shrug=.7*b); c["fing_r"] = fing(g, F, seed+1); return g
def shield_arm(c, F, b, at, R, seed, pole=(.8, .7, -.8), shrug=-1.):
    """the shield by the middle of its grip bar"""
    g = G["shield"]; bx, by, bz = SHIELD_BAR; Ro = mm(fr(R, F, (3, 3)), rotvec(noise(F, seed, .7, 1, 4, 3))); po = at-mv(Ro, np.array([bx, -bz, by])); c["arm_l"] = dict(hand_from(g, Ro, po), pole=np.array(pole), free=35, shrug=shrug+.7*b); c["fing_l"] = fing(g, F, seed+1); return g
# ---------------------------------------------------------------- on the round
def arms():
    """spear upright before the right shoulder, shield at the left side by its bar; he looks about a little"""
    c, F, b, *_ = over_idle(-1.5+2.5*GL(360, 4.2, 8.2), .5, .6, (15*GL(360, 4.2, 8.2)-4-10*GL(360, 9.0, 11.4), 2, 0), 321); hr = chest_path(c, F, np.array([-.262, -.262, 1.150]), .9); g = spear_arm(c, F, b, hr, (-.030, .050, 1.), 3210); hl = chest_path(c, F, np.array([.366, -.105, .872]), .85); s_ = shield_arm(c, F, b, hl, shield_at(92., 0., 0.), 3215)
    return c, F, True, dict(layer="upper", holds=[holding("spear", g), holding("shield", s_)])
def stick():
    """the vine stick low in the right hand, pointing ahead and down; the left hand on the pommel side of his belt"""
    c, F, b, *_ = over_idle(1.5-3*GL(360, 3.4, 7.0), -.5, -.5, (-16*GL(360, 3.4, 7.0)+5+13*GL(360, 8.6, 11.2), 1, 0), 322); hr = chest_path(c, F, np.array([-.292, -.150, .860]), .9)+noise(F, 3221, .004, 1, 4, 3); g = G["vine"]; ky = nrm(np.array([.10, -1., -.42])); Ro = mm(frames(np.array([-1., 0, 0]), ky, F), rotvec(noise(F, 3222, 1.6, 1, 5, 3))); po = hr-Ro[:, :, 2]*.20; c["arm_l"] = ARM0("l"); c["arm_r"] = dict(pole=np.array([-.6, 1., -.7]), free=35); g = best_roll(c, F, "r", g, Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array([-.6, 1., -.7]), free=35, shrug=.7*b); c["fing_r"] = fing(g, F, 3223)
    c["arm_l"] = dict(p=chest_path(c, F, np.array([.268, -.110, .826]), .85)+noise(F, 3224, .005, 1, 3, 3), R=mm(np.tile(hand_R("l", np.array([-.10, -.36, -1.]), np.array([-.95, .18, 0]))[0], (F, 1, 1)), rotvec(noise(F, 3225, 2.5, 1, 4, 3))), pole=np.array([.45, 1., -.3]), free=20, shrug=.7*b); c["fing_l"] = EASY*.6+fingers((10, 12, 10), bend(46, 48, 24), bend(50, 52, 26), bend(54, 54, 26), bend(56, 54, 26))*.4+noise(F, 3226, 2., 1, 4, 25).reshape(F, 5, 5)*FM
    return c, F, True, dict(layer="upper", holds=[holding("vine", g)])
# ---------------------------------------------------------------- at a post
def stance(l, r): return dict(foot_l=put_foot(*l), foot_r=put_foot(*r))
SHIELD_G = np.array([.470, -.350, 0.])
def guard(F=600):
    """20 s at a post: spear foot on the ground, the left hand on the rim of the shield that stands beside him; the weight goes over once and back, he looks left, ahead, right"""
    sh = keys(F, [(0, 0), (6.4, 0), (8.2, 1), (15.6, 1), (17.6, 0)]); lk = soft(np.stack([keys(F, [(0, 2), (2.6, 3), (3.7, 34), (6.3, 36), (7.6, 4), (10.6, 2), (11.7, -36), (14.2, -38), (15.4, -5), (18.6, 2)]), keys(F, [(0, 1), (3.7, -1), (6.3, 1), (7.6, 2), (11.7, 0), (14.2, 1), (15.4, 3)])], 1), 3)
    c, b = standing(F, 323, .60-.28*lag(sh, .12), 5, feet=stance((.130, -.050, 17), (-.135, .010, -20)), lean=-1.2, croll=.8-1.6*sh, cyaw=.10*lk[:, 0], look=(.86*lk[:, 0], lk[:, 1], 0), hips=(0, 0), bend=.9975)
    ft = np.array([-.352, -.330, 0.]); top = chest_path(c, F, np.array([-.330, -.285, SPEAR_AT]), .10); ky = nrm(top-ft); hand = ft+ky*SPEAR_AT; g = G["spear"]; Ro = frames(np.array([-1., .25, 0]), ky, F); po = np.tile(ft, (F, 1)); c["arm_l"] = ARM0("l"); c["arm_r"] = dict(pole=np.array([-.8, .7, -.8]), free=35); g = best_roll(c, F, "r", g, Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array([-.8, .7, -.8]), free=35, shrug=.6*b); c["fing_r"] = fing(g, F, 3231)
    Rs = shield_at(24., 5.); rim = SHIELD_G+Rs@np.array([-.035, -.014, 1.2]); on = np.tile(rim, (F, 1))+np.array([-.004, .010, .0165]); d = Rs@np.array([-.18, -1., 0]); Rl = hand_R("l", d+np.array([0, 0, -.42]), np.array([d[0]*-.36, d[1]*-.36, -1.]))[0]; c["arm_l"] = dict(p=on, pt=PALM["l"], R=np.tile(Rl, (F, 1, 1)), pole=np.array([.55, .9, -1.4]), free=35, shrug=.4+.6*b); c["fing_l"] = fingers((8, 20, 14, 0, 0), bend(52, 40, 22), bend(56, 42, 24), bend(58, 42, 24), bend(58, 42, 22))+noise(F, 3233, 1.0, 1, 3, 25).reshape(F, 5, 5)*FM*.6
    return c, F, True, dict(holds=[holding("spear", g, planted=rnd(axg(ft)))], lies=[dict(prop="shield", on="floor", at=rnd(axg(SHIELD_G)), quaternion=quat_g(Rs))])
def command(F=540):
    """the captain at a post: feet apart, the stick across his thighs in both hands; he looks along the yard, lets the end tap into his left palm twice"""
    tap = bump_at(F, 9.3, 1, .13)+bump_at(F, 10.15, .8, .13); lk = soft(np.stack([keys(F, [(0, -4), (2.0, -6), (3.2, -38), (5.6, -40), (7.0, 0), (11.4, 2), (12.6, 32), (15.0, 34), (16.6, -4)]), keys(F, [(0, 1), (3.2, 0), (7.0, 4), (9.0, 9), (10.6, 8), (12.6, 0), (15.0, 1)])], 1), 3); c, b = standing(F, 324, .5+.12*np.sin(2*np.pi*np.arange(F)/F), 5, feet=stance((.165, -.030, 20), (-.165, .015, -21)), lean=-1.6, croll=0., cyaw=.10*lk[:, 0], look=(.86*lk[:, 0], lk[:, 1], 0), bend=.9965)
    A, B_ = np.array([-.185, -.262, .950]), np.array([.135, -.262, .985]); a = chest_path(c, F, A, .8); e = chest_path(c, F, B_, .8)+np.array([-.01, -.015, .085])*tap[:, None]; ky = nrm(e-a); g = G["vine"]; Ro = frames(np.array([0, .3, 1.]), ky, F); po = a-ky*.20; c["arm_l"] = ARM0("l"); c["arm_r"] = dict(pole=np.array([-1., .9, -.7]), free=35); g = best_roll(c, F, "r", g, Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array([-1., .9, -.7]), free=35, shrug=.6*b); c["fing_r"] = fing(g, F, 3241)
    p = chest_path(c, F, B_+np.array([0, 0, -.006]), .8); Rl = hand_R("l", np.array([-.55, -.62, .02]), np.array([.10, .12, 1.]))[0]; c["arm_l"] = dict(p=p+np.array([0, -.004, -.0145]), pt=PALM["l"], R=mm(np.tile(Rl, (F, 1, 1)), rotvec(noise(F, 3243, .8, 1, 4, 3))), pole=np.array([1., .9, -.7]), free=35, shrug=.6*b); w = (1-.45*np.clip(tap*1.4, 0, 1))[:, None, None]; c["fing_l"] = fingers((10, 26, 20, 0, 0), bend(40, 52, 30), bend(44, 54, 30), bend(46, 54, 30), bend(46, 52, 28))*w+LOOSE*(1-w)+noise(F, 3244, 1.2, 1, 3, 25).reshape(F, 5, 5)*FM*.6
    return c, F, True, dict(holds=[holding("vine", g)])
# ---------------------------------------------------------------- at the practice post
POST = np.array([0, -.90, 0.]); LONG = .620
def comfy(c, i, k, g, h, d, before=None, pole=None, step=15):
    """the easiest turn of a thing round its own long axis at one moment: the hand at h, the thing along d"""
    at = lambda x: np.asarray(x)[i][None] if np.ndim(x) and len(x) > 25 else x; one = {q: {a: at(x) for a, x in v.items()} if isinstance(v, dict) else at(v) for q, v in c.items()}; best = (1e9, None, None); R0 = frames(np.array([1., .02, .1]), d, 1)[0]
    for a in range(0, 360, step):
        R = (R0@rot(Z, a)[0])[None]; q = dict(one, loop=False, **{"arm_"+k: dict(hand_from(g, R, h[None]-R[:, :, 2]*.088), pole=pole)}); D = solve(q, 1)[2]["arm_"+k]; tw, fl, dv = (float(D[n][0]) for n in ("twist", "flex", "dev")); cost = (tw/65)**2+(fl/42)**2+(dv/24)**2+.02*max(abs(dv)-24, 0)**2+.004*max(abs(tw)-80, 0)**2+(0 if before is None else (float(angle(before.T@R[0]))/75)**2*.6)
        if cost < best[0]: best = (cost, R[0], (tw, fl, dv))
    return best[1], best[2]
def drill(F=330):
    """11 s at a post .9 m ahead: a thrust past the shield, a cut from above, a low thrust, then back behind the shield to breathe"""
    f = np.arange(F)/FPS; H1, H2, H3 = .95, 2.75, 4.45; drive = keys(F, [(0, .1), (H1-.38, 0), (H1, 1), (H1+.16, 1), (H1+.62, .05), (H2-.42, 0), (H2, .72), (H2+.15, .72), (H2+.70, .05), (H3-.40, 0), (H3, 1), (H3+.17, 1), (H3+.70, 0), (6.6, -.25), (9.6, -.25), (10.6, .1)]); rest_ = keys(F, [(0, 0), (H3+.9, 0), (6.5, 1), (9.4, 1), (10.5, 0)]); low = keys(F, [(0, 0), (H3-.6, 0), (H3, 1), (H3+.2, 1), (H3+1.0, 0)]); wind = keys(F, [(0, 0), (H2-.95, 0), (H2-.36, 1), (H2, -.6), (H2+.2, -.6), (H2+.8, 0)])
    br = np.sin(2*np.pi*7*np.arange(F)/F); c, b = standing(F, 325, .50+.24*drive-.05*rest_, 7, feet=stance((.105, -.110, 6), (-.135, .345, -48)), lean=5+9*drive+7*low+2*rest_-1.2*br*rest_, yaw=-24+13*drive, cyaw=-8+27*drive-20*wind, croll=2*wind, look=(23-31*drive*.8+14*wind+keys(F, [(0, 0), (6.8, 0), (7.6, 16), (8.6, 18), (9.6, 0)]), 2-6*drive*.4+7*low+6*rest_*.4, 0), bend=.955-.012*low, still=1.3)
    v = lambda *q: np.array(q, float); rest_h = v(-.300, -.040, 1.050); reach = LONG-.088; tip1, tip3 = POST+v(.0, .088, 1.215), POST+v(.015, .088, .820); aim1, aim3 = nrm(v(.24, -1., .02)), nrm(v(.20, -1., -.20)); h1, h3 = tip1-aim1*reach, tip3-aim3*reach; aim0 = nrm(v(.06, -.76, .62)); cut = nrm(v(.50, -.84, .22)); h2 = POST+v(-.060, .050, 1.500)-cut*.40; down = nrm(v(.16, -.75, -.60)); g = G["wood_sword"]
    K_ = [(0, rest_h, aim0), (H1-.36, rest_h+v(.01, .05, .05), nrm(aim0*.45+aim1*.55)), (H1, h1, aim1), (H1+.12, h1, aim1), (H1+.60, rest_h, aim0), (H2-.80, rest_h+v(-.03, .05, .25), nrm(v(.20, -.25, .95))), (H2-.34, v(-.335, .130, 1.540), nrm(v(.25, .45, .90))), (H2, h2, cut), (H2+.12, h2+v(.004, 0, -.005), cut), (H2+.62, rest_h+v(-.02, 0, .05), aim0), (H3-.38, rest_h+v(0, .06, -.03), nrm(aim0*.4+aim3*.6)), (H3, h3, aim3), (H3+.13, h3, aim3), (H3+.72, rest_h, aim0), (6.5, v(-.305, .010, .915), down), (9.4, v(-.305, .010, .920), down), (10.5, rest_h, aim0)]
    pole = v(-1., .6, -.9); c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); Rk, last = [], None
    for t_, h_, d_ in K_: M, how = comfy(c, int(round(t_*FPS)) % F, "r", g, h_, d_, last, pole); M = Rk[0][1] if d_ is aim0 and Rk else M; last = M; Rk.append((t_, M)); print("   sword %.2f s: twist %.0f bend %.0f sideways %.0f" % (t_, *how))
    hp = soft(keys(F, [(a, h_) for a, h_, _ in K_], True, "pc"), .8)+np.stack([0*f, 0*f, .007*br*rest_], 1); Ro = ortho(soft(quats(F, Rk), .8)); c["arm_r"] = dict(hand_from(g, Ro, hp-Ro[:, :, 2]*.088), pole=pole, free=45); c["fing_r"] = fing(g, F, 3251)
    sy = soft(keys(F, [(0, 34), (H1-.1, 44), (H1+.2, 44), (H1+.7, 34), (H2-.36, 26), (H2, 40), (H2+.7, 34), (H3-.12, 42), (H3+.2, 42), (H3+.8, 36), (6.6, 58), (9.4, 60), (10.5, 34)]), 2); bar = keys(F, [(0, (.215, -.315, 1.060)), (H1-.12, (.300, -.465, 1.050)), (H1+.2, (.300, -.465, 1.050)), (H1+.7, (.215, -.315, 1.060)), (H2-.36, (.205, -.335, 1.090)), (H2, (.265, -.410, 1.070)), (H2+.7, (.215, -.315, 1.060)), (H3-.14, (.310, -.480, .985)), (H3+.24, (.310, -.480, .985)), (H3+.8, (.225, -.315, 1.040)), (6.6, (.290, -.150, .920)), (9.4, (.295, -.145, .922)), (10.5, (.215, -.315, 1.060))], True, "pc"); Rs = mm(rot(Z, sy), rot(X, -3.+0*f)); bar = soft(bar, 1.)+np.stack([0*f, 0*f, .006*br*rest_], 1)
    gs = G["shield"]; bx, by, bz = SHIELD_BAR; c["arm_l"] = dict(hand_from(gs, Rs, bar-mv(Rs, np.array([bx, -bz, by]))), pole=np.array([.5, .8, -1.5]), free=45, soft=.985); c["fing_l"] = fing(gs, F, 3255)
    return c, F, True, dict(works_on=[spot("post", POST, top=1.75, note="a post as thick as a thigh or less, r .075")], holds=[holding("wood_sword", g), holding("shield", gs)], moments=dict(hit=[H1, H2, H3], note="the sword is on the post at these seconds"))
UP_, FULL = dict(arms=arms, stick=stick), dict(guard=guard, command=command, drill=drill)
if __name__ == "__main__":
    for n in sys.argv[1:] or list(UP_)+list(FULL):
        if n in UP_: c, F, loop, meta = UP_[n](); c["loop"] = True; R, t, D = solve(c, F); R[:, LOW] = I_["R"][:, LOW]; t = I_["t"].copy(); check(n, R, t, D, True, "", solids=()); save(n, R, t, True, **meta)
        else: run(FULL, [n])
