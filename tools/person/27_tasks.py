"""pick, dress_hair, lean, tend. 27_tasks.py [name ...]"""
from poses import *; from grips import *
G = load(); FM = np.array([1, 1, 1, .2, .2])
def stance(l=(.125, -.075, 14), r=(-.115, .035, -15)): return dict(foot_l=put_foot(*l), foot_r=put_foot(*r))
def ortho(R): u, _, v = np.linalg.svd(R); return u@v
def turned(kx, ky, kz=None):
    """thing's axes in the room from its long axis ky and the way its front kz looks"""
    ky = nrm(np.asarray(ky, float)); kz = np.asarray(kz, float); kz = nrm(kz-ky*(kz@ky)); return axes(np.cross(ky, kz), ky)
def quats(F, pts):
    """turning through given attitudes: [(second, R)]"""
    q4 = [q_from(pts[0][1][None])[0]]
    for _, M in pts[1:]: q = q_from(M[None])[0]; q4.append(q if q@q4[-1] >= 0 else -q)
    return r_from(nrm(keys(F, [(a[0], v) for a, v in zip(pts, q4)])))
# ---------------------------------------------------------------- grapes
CUP = fingers((-2, -8, -2, 0, 0), bend(28, 34, 16), bend(32, 36, 18), bend(36, 38, 18), bend(40, 40, 20)); WIDE = fingers((-16, -14, -4, 0, 0), bend(14, 20, 10), bend(16, 20, 10), bend(20, 24, 10), bend(26, 28, 14))
BASK_AT = np.array([.315, -.105, .985])            # middle of the basket's rim, standing at rest
def pick(F=390):
    """two bunches, one above the head's height and one before the chest: the left hand takes the bunch, the hook pulls through the stalk, the bunch goes down into the basket at the left hip"""
    T = 6.5; bun = [np.array([-.035, -.455, 1.535]), np.array([.085, -.465, 1.365])]; st = [0., T]; K_ = lambda pts: [(a+q[0], *q[1:]) for a in st for q in pts]
    up = keys(F, K_([(0, .15), (1.1, 1), (2.35, 1), (3.5, 0), (4.6, 0), (6.3, .12)])); low = keys(F, K_([(2.3, 0), (3.6, 1), (4.5, 1), (5.7, 0)])); hi = keys(F, [(0, 1), (3.4, 1), (6.9, 0), (10.0, 0), (12.7, 1)])
    lk = soft(np.stack([keys(F, K_([(0, -2), (.5, 2), (2.3, 2), (3.1, 32), (4.3, 34), (5.1, 4)])), keys(F, K_([(0, -8), (.5, -14), (2.3, -13), (3.1, 27), (4.3, 29), (5.1, -4)]))+4*(1-hi)*up], 1), 2)
    c, b = standing(F, 81, .42+.22*low-.10*up, 3, feet=stance((.13, -.10, 16), (-.12, .055, -16)), lean=-1+2*up*(1-hi)+4*low, croll=2.5*low-2*up*hi, cyaw=6*up+9*low, look=(lk[:, 0], lk[:, 1], 3*low), back=0.)
    # the basket hangs from a strap at the hip and goes with the pelvis
    mp = c["pel"].mean(0);
    centre = c["pel"]+mv(c["Rp"], BASK_AT-mp)
    # left hand
    P, Rk, fg = [], [], []; Ru = [hand_R("l", np.array([-.20, -.55, .85]), np.array([-.85, -.42, .1]))[0], hand_R("l", np.array([-.32, -.85, .32]), np.array([-.82, .05, .55]))[0]]; Rd = hand_R("l", np.array([.02, -.55, -.85]), np.array([-.75, -.35, .1]))[0]; Rm = hand_R("l", np.array([-.30, -.95, .10]), np.array([-.70, -.10, .30]))[0]
    for i, a in enumerate(st):
        g_ = bun[i]; off = [np.array([.034, .018, -.022]), np.array([.026, .014, -.034])][i]; P += [(a+.15, g_+np.array([.10, .16, -.24])), (a+1.05, g_+off+np.array([.02, .03, -.025])), (a+1.4, g_+off), (a+2.22, g_+off), (a+2.40, g_+off+np.array([.004, .010, -.012])), (a+3.05, np.array([.235, -.375, 1.27])), (a+3.75, np.array([.305, -.150, 1.085])), (a+4.15, np.array([.305, -.140, 1.070])), (a+4.75, np.array([.275, -.260, 1.20]))]
        Rk += [(a+.15, Rm), (a+1.05, Ru[i]), (a+2.40, Ru[i]), (a+3.1, Rm), (a+3.8, Rd), (a+4.2, Rd), (a+4.9, Rm)]; fg += [(a+.2, .3), (a+.95, 0), (a+1.42, 1), (a+3.95, 1), (a+4.2, 0), (a+5.2, .3)]
    rel = centre-centre.mean(0); path = soft(keys(F, P, True, "pc"), 1.6)+rel*low[:, None]; w = soft(keys(F, fg), 1.); c["arm_l"] = dict(p=path+noise(F, 811, .003, 1, 5, 3)*(1-low)[:, None], R=soft(quats(F, Rk), 1.2), pole=np.array([.9, .25, -.9]), free=45, shrug=.6*b); c["arm_l"]["R"] = ortho(c["arm_l"]["R"]); c["fing_l"] = WIDE*(1-w)[:, None, None]+CUP*w[:, None, None]
    # right hand with the hook
    g = G["hook"]; C = np.array([0, .165, .036]); Rr, Pr = [], []; rest_ = turned(None, (.10, -.75, .55), (.75, .1, -.4)); hang = np.array([-.245, -.300, 1.04]); 
    for i, a in enumerate(st):
        cut = bun[i]+np.array([-.004, .0, .062]); A = turned(None, (.55, -.42, .72), (.55, .62, -.30)); B = turned(None, (.62, -.28, .66), (.45, .75, -.35)); og = lambda R, x: x-R@np.array([C[0], -C[2], C[1]])
        Pr += [(a+.05, hang+np.array([.02, -.03, .05])), (a+1.15, og(A, cut+np.array([-.045, -.060, .030]))), (a+1.75, og(A, cut+np.array([-.004, -.030, .006]))), (a+2.05, og(A, cut)), (a+2.32, og(B, cut+np.array([-.045, .075, -.012]))), (a+3.4, hang), (a+5.0, hang+np.array([.01, .01, -.01]))]; Rr += [(a+.05, rest_), (a+1.2, A), (a+2.05, A), (a+2.32, B), (a+3.4, rest_), (a+5.0, rest_)]
    po = soft(keys(F, Pr, True, "pc"), 1.2); Ro = ortho(soft(mm(quats(F, Rr), rotvec(noise(F, 812, 1.5, 1, 5, 3))), 1.2)); c["arm_k"] = dict(pole=np.array([-.8, .2, -1.]), free=40); c["arm_r"] = c.pop("arm_k"); g = best_roll(c, F, "r", g, Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array([-.8, .2, -1.]), free=40, shrug=.6*b); c["fing_r"] = g["fing"]
    pb_ = H[1]+(BASK_AT-mp)+np.array([.152, 0, 0]); bask = dict(hold("basket", "l", I3, pb_, "pelvis"), hand="none", note="hangs from a strap at the left hip; rim %.2f above the floor" % BASK_AT[2])
    return c, F, True, dict(works_on=[spot("bunch of grapes", q) for q in bun], holds=[holding("hook", g), bask], moments=dict(cut=[2.15, 2.15+T], drop=[4.1, 4.1+T], note="a bunch is in the left hand from 1.4 to 4.1 s of each half"))
# ---------------------------------------------------------------- hair
SITTER = np.array([0, -.50, 0.])
def dress_hair(F=360):
    """three long strokes of the comb down the back of the head while the left hand holds the hair together below; then she lays a strand over with the left and pats it"""
    S = np.load(os.path.join(CLIPS, "sit.npz")); hd = skin(S["R"], S["t"], [0])[0][PART("head", "neck")]+SITTER; hc = np.array([0, SITTER[1]-.05]); f = np.arange(F)/FPS; st = [.2, 2.9, 5.6]; HAIR = .020; zs = np.linspace(1.10, 1.29, 20); an = np.radians(np.arange(-90, 91, 15.))      # 0 = straight back, + towards his left
    def far(a, z): d = np.array([np.sin(a), np.cos(a)]); q = hd[np.abs(hd[:, 2]-z) < .012, :2]-hc; u = q@d; v = np.abs(q@np.array([d[1], -d[0]])); return u[(v < .02) & (u > 0)].max()
    from scipy.ndimage import gaussian_filter; from scipy.interpolate import RegularGridInterpolator; tab = RegularGridInterpolator((an, zs), gaussian_filter(np.array([[far(a, z) for z in zs] for a in an]), .8), bounds_error=False, fill_value=None)
    def scalp(a, z, out=0.): a = np.radians(a)*np.ones(F); z = z*np.ones(F); r = tab(np.stack([a, z], 1))+out; return np.stack([hc[0]+np.sin(a)*r, hc[1]+np.cos(a)*r, z], 1)
    s_ = keys(F, [(a+q, v) for a in st for q, v in ((0, 0), (.55, 0), (1.75, 1), (2.0, 1), (2.6, 0))]+[(8.3, 0), (8.9, .55), (10.9, .55), (11.7, 0)]); out = keys(F, [(a+q, v) for a in st for q, v in ((0, 1), (.5, 0), (1.70, 0), (2.05, 1), (2.4, 1.25))]+[(8.2, 1), (8.9, 2.4), (10.9, 2.4), (11.9, 1)]); z = 1.280-.155*s_; tilt = 34*(1-s_)-8*s_; ang = -20+8*s_+keys(F, [(0, -7), (2.5, -7), (3.0, 7), (5.2, 7), (5.8, 0), (11.8, -7)])
    lay = keys(F, [(0, 0), (8.3, 0), (9.0, 1), (10.6, 1), (11.4, 0)]); pat = bump_at(F, 9.5, 1, .11)+bump_at(F, 9.95, 1, .11)
    c, b = standing(F, 83, .5+.10*np.sin(2*np.pi*f/F*FPS), 3, feet=stance((.12, .035, 13), (-.12, .075, -15)), lean=6+3*s_, back=.02, look=(1+4*lay, 25+3*s_, 3-6*lay+3*s_), cyaw=-3*s_, still=.8); g = G["comb"]; t_ = np.radians(tilt); yw = np.radians(24+.35*(-ang)); kz = np.stack([np.cos(t_)*np.sin(yw), -np.cos(t_)*np.cos(yw), -np.sin(t_)], 1); ky = np.tile(nrm(np.array([.80, .10, .58])), (F, 1)); ky = nrm(ky-kz*dot(ky, kz)[:, None]); kx = np.cross(ky, kz); Ro = mm(frames(kx, ky, F), rotvec(noise(F, 831, 1.2, 1, 5, 3)))
    mid = scalp(ang, z, HAIR+.030*out); po = soft(mid-kz*.030-ky*.058, 1.); c["arm_l"] = ARM0("l"); c["arm_r"] = dict(pole=np.array([-1., .1, -1.]), free=40); g = best_roll(c, F, "r", g, Ro, po, step=10, span=50); c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array([-1., .1, -1.]), free=40, shrug=.6*b); c["fing_r"] = g["fing"]
    # the hair gathered low: a tail as thick as a thumb through the left hand
    gl = G["broom_l"]; tl = scalp(9, 1.115, HAIR)+np.array([.004, .050, -.050])+np.array([0, .5, -.8])*(.010*np.cos(2*np.pi*f/F*5)*(1-lay))[:, None]; kt = nrm(np.array([-.12, -.50, .85])); Rt = frames(np.array([-1., .3, 0]), kt, F); near = dict(c, arm_l=dict(pole=np.array([1., .1, -1.]), free=40), arm_r=c["arm_r"]); gl = best_roll(near, F, "l", gl, Rt, tl); h1 = hand_from(gl, Rt, tl)
    FL = G["flat_l"]["fing"]*.55+fingers((4, 4, 4, 0, 0), bend(14, 18, 10), bend(16, 18, 10), bend(18, 20, 10), bend(22, 22, 12))*.45; on = scalp(38, 1.225, HAIR+.044+.016*pat); nl = nrm(np.array([-.72, -.68, -.10])); h2 = dict(p=on, pt=G["flat_l"]["p"], R=np.tile(hand_R("l", np.array([-.10, -.45, .85]), nl)[0], (F, 1, 1)))
    c["arm_l"] = blend_arm(c, F, "l", dict(h1, pole=np.array([1., .1, -1.]), free=40, shrug=.6*b), dict(h2, pole=np.array([1., .1, -1.]), free=40, shrug=.6*b), lay, np.array([.05, .06, 0])*(4*lay*(1-lay))[:, None]); c["fing_l"] = gl["fing"]*(1-lay)[:, None, None]+FL*lay[:, None, None]
    return c, F, True, dict(works_on=[spot("sitter", SITTER, clip="sit", turn=0, note="root of the seated person, facing the same way"), spot("back of the head", scalp(0, 1.2)[0])], holds=[holding("comb", g)])
# ---------------------------------------------------------------- leaning on a staff
def lean(F=420):
    """weight on the staff and the left leg, right knee loose; the weight shifts once, he looks along the path and back"""
    f = np.arange(F)/FPS; sh = keys(F, [(0, 0), (5.2, 0), (6.6, 1), (11.6, 1), (13.2, 0)]); lk = soft(np.stack([keys(F, [(0, -14), (2.6, -16), (3.6, 20), (6.2, 24), (7.6, 2), (10.0, 0), (11.0, -14)]), keys(F, [(0, 2), (2.6, 3), (3.6, -1), (6.2, 0), (7.6, 9), (10.0, 10), (11.0, 2)])], 1), 3)
    c, b = standing(F, 85, .80-.30*lag(sh, .15), 4, feet=stance((.10, .02, 16), (-.15, -.045, -22)), lean=7+1.5*sh, croll=3.5-1.5*sh, cyaw=-5+3*sh, look=(lk[:, 0]+3, lk[:, 1], -3), hips=(.004, .01), bend=.996); g = G["staff"]; ft = np.array([-.305, -.375, 0.]); L = 1.12; hand = chest_path(c, F, np.array([-.262, -.300, 1.12]), .55); ky = nrm(hand-ft); po = ft+ky*L; Ro = frames(np.array([-1, .3, 0]), ky, F)
    c["arm_r"] = dict(pole=np.array([-.6, .6, -1.]), free=35); c["arm_l"] = ARM0("l"); g = best_roll(c, F, "r", g, Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array([-.6, .6, -1.]), free=35, shrug=5+.6*b); c["fing_r"] = g["fing"]
    hp = chest_path(c, F, np.array([.285, -.075, .800]), .8)+noise(F, 851, .007, 1, 3, 3); c["arm_l"] = dict(p=hp, R=mm(np.tile(hand_R("l", np.array([-.05, -.28, -1.]), np.array([-.95, .15, 0]))[0], (F, 1, 1)), rotvec(noise(F, 852, 3., 1, 4, 3))), pole=np.array([.35, 1., -.2]), free=20, shrug=-1+.8*b); c["fing_l"] = EASY+noise(F, 853, 2., 1, 4, 25).reshape(F, 5, 5)*FM
    e = np.linalg.norm(po+mv(Ro, np.array([0, 0, -L]))-ft, axis=1).max(); print("   staff foot stays within %.2f mm" % (e*1e3)); return c, F, True, dict(holds=[holding("staff", g, planted=rnd(axg(ft)), also="crook")])
# ---------------------------------------------------------------- tending the fire
TOE = 50.
def tend(F=360):
    """on the right knee before a low fire, left forearm over the left thigh; pushes a stick into the embers, stirs, draws back from the heat and watches"""
    f = np.arange(F)/FPS; one = np.ones(F); go = keys(F, [(0, 0), (.6, 0), (1.7, 1), (5.6, 1), (6.8, 0), (8.0, 0), (8.9, .75), (10.2, .75), (11.4, 0)]); b = breath(F, 3, .1); a = lambda sd, m, hi=4: noise(F, 8700+sd, m, 1, hi); l1, l2 = LEN["thighr"]["l1"], LEN["thighr"]["l2"]; K0 = np.array([-.135, -.050, .066]); dn = nrm(np.array([.02, 1., .222])); An = K0+dn*l2; g_ = lag(go, .08)
    Rp = eul(5+a(1, .5), 9+4*g_+a(2, .4), 2.+a(3, .3)); hip = lambda R, p, k: p+mv(R, H[ix["thigh_"+k]]-H[1]); hx = np.stack([-.105+a(4, .003, 3), K0[1]+.055-.045*g_+a(5, .003, 3)], 1); hz = K0[2]+np.sqrt(l1**2-((hx-K0[:2])**2).sum(1)); pel = np.c_[hx, hz]-mv(Rp, H[ix["thigh_r"]]-H[1])
    Rc = eul(8-6*g_+a(6, .8), 23+16*g_-1.1*b+a(7, .5), -2+a(8, .5)); lk = soft(keys(F, [(0, 0), (6.6, 0), (7.4, 1), (8.6, 1), (9.2, 0)]), 2); Rh = eul(-2+6*lk+a(9, 1.8), 25-5*lk+a(10, .8), 3*go+a(11, .8))
    c = dict(pel=pel, Rp=Rp, Rc=Rc, Rh=Rh, loop=True, foot_r=dict(p=An, R=axang(X, 56.), pole=nrm(K0-(hip(Rp, pel, "r").mean(0)+An)/2), pole_in="world", share=.4, toe=TOE), foot_l=dict(foot(np.array([.150]), np.array([-.385]), np.array([9.])), p=np.array([.150, -.385, FOOT_Z]), R=axang(Z, 9.), pole=np.array([.16, -1., .3])))
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); R, t, _ = solve(c, F); d0 = nrm(np.array([.10, -1, 0])); sp = surf("thigh_l", .80, d0); i = ix["thigh_l"]; w0 = bone_path(R, t, "thigh_l", sp); n = mv(R[:, i], d0); al = mv(R[:, i], nrm(H[ix["calf_l"]]-H[i])); fd = nrm(np.array([-.55, -.75, -.42])); fore = nrm(np.array([-.28, -1., -.10])); Rl = mm(hand_R("l", fd, np.array([-.25, -.35, -.95])), rotvec(noise(F, 861, 2.2, 1, 5, 3))); c["arm_l"] = dict(p=w0+n*.036+np.array([-.030, -.115, .006])+al*0, pt=H[ix["hand_l"]], R=Rl, pole=np.array([1., .35, -.35]), free=25, shrug=1+.5*b); c["fing_l"] = fingers((6, 6, 8), (8, 14, 8), (12, 16, 9), (16, 18, 10), (18, 18, 10))+noise(F, 862, 2.4, 1, 4, 25).reshape(F, 5, 5)*FM
    g = G["stick"]; tipp = keys(F, [(0, (-.02, -.705, .345)), (.6, (-.02, -.700, .340)), (1.7, (.015, -.800, .215)), (2.1, (.030, -.822, .205)), (2.5, (.000, -.805, .205)), (2.95, (.045, -.818, .215)), (3.4, (.005, -.800, .200)), (3.9, (.030, -.822, .200)), (4.6, (.028, -.822, .235)), (5.5, (.020, -.825, .225)), (6.8, (-.03, -.705, .335)), (8.0, (-.03, -.700, .345)), (8.9, (-.045, -.800, .200)), (9.3, (-.055, -.822, .200)), (9.7, (-.045, -.805, .195)), (10.2, (-.050, -.818, .200)), (11.4, (-.02, -.706, .342))], True, "pc")
    base = tipp+np.stack([-.155+.02*go, .345-.01*go, .185+.045*go], 1)*1.0; ky = nrm(tipp-base); hold_y = -.03; po = tipp-ky*.40; Ro = frames(np.array([-1, -.2, .2]), ky, F); c["arm_r"] = dict(pole=np.array([-1., .3, -.6]), free=40); g = best_roll(c, F, "r", g, Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array([-1., .3, -.6]), free=40, shrug=.5*b); c["fing_r"] = g["fing"]
    return c, F, True, dict(works_on=[spot("fire", (0, -.86, .10), size=[.45, .30, .45], note="embers and flames from the floor to .4 m")], holds=[holding("stick", g)], kneels=dict(knee="right", at=rnd(axg(np.array([K0[0], K0[1], 0]))), toes="right")), None, None, ""
CL = dict(pick=pick, dress_hair=dress_hair, lean=lean, tend=tend)
if __name__ == "__main__": run(CL, sys.argv[1:])
