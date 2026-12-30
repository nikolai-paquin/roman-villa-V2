"""Clips for the upper body only (spine_01 and up; the legs are idle's and may be swapped for walk's): carry, shoulder, lantern. 26_upper.py [name ...]"""
from poses import *; from grips import *
G = load(); I_ = np.load(os.path.join(CLIPS, "idle.npz")); LOW = [i for i, n in enumerate(s.names) if n.split("_")[0] in ("Root", "pelvis", "thigh", "calf", "foot", "ball")]
def GL(F, a, b, w=.8):
    """a glance: 0, up between a and a+w seconds, down again by b"""
    return soft(keys(F, [(0, 0), (a, 0), (a+w, 1), (b-w, 1), (b, 0)]), 2)
def over_idle(yaw=0., pitch=0., roll=0., look=(0., 0., 0.), seed=1, breaths=3):
    R, t = I_["R"], I_["t"]; F = len(R); P, _ = s.fk(R, t); b = breath(F, breaths, .1); a = lambda sd, m, hi=4: noise(F, seed*50+sd, m, 1, hi); c = dict(pel=P[:, 1], Rp=R[:, 1], Rc=eul(yaw+a(1, .8), pitch-1.1*b+a(2, .5), roll+a(3, .5)), Rh=eul(look[0]+a(4, 2.2), look[1]-.4*b+a(5, 1.2), look[2]+a(6, .8)))
    for k in "lr": i = ix["foot_"+k]; c["foot_"+k] = dict(p=P[:, i], R=R[:, i], pole=IDLE["foot_"+k]["pole"])
    return c, F, b, R, t
def carry():
    """a tray in both hands at belt height, elbows by the ribs, trunk a little back to balance it"""
    c, F, b, *_ = over_idle(1.6*GL(360, 5.2, 8.6), -1.5+.8*GL(360, 2.0, 4.2), 0., (13*GL(360, 5.2, 8.6)-3, 3+15*GL(360, 2.0, 4.2), 1.5*GL(360, 5.2, 8.6)), 71); O = chest_path(c, F, np.array([.0, -.345, 1.045]), .9)+noise(F, 711, .002, 1, 5, 3); Ro = rotvec(noise(F, 712, .9, 1, 5, 3)); po = O+mv(Ro, np.array([-.23, 0, 0])); gr, gl = G["tray"], G["tray_l"]
    c["arm_r"] = dict(hand_from(gr, Ro, po), pole=np.array([-.35, .8, -1.]), free=35, shrug=.7*b-1); c["arm_l"] = dict(hand_from(gl, Ro, po), pole=np.array([.35, .8, -1.]), free=35, shrug=.7*b-1); c["fing_r"], c["fing_l"] = gr["fing"], gl["fing"]; return c, F, True, dict(layer="upper", holds=[holding("tray", gr, second="left")])
def shoulder(at=(.232, -.005, 1.418), tilt=-5.):
    """a basket on the left shoulder, left hand high on its outer side, head and trunk leaning a little away"""
    c, F, b, *_ = over_idle(3.-2.*GL(360, 3.6, 7.4), 1., -3.5+.8*GL(360, 8.4, 10.8), (-3-15*GL(360, 3.6, 7.4), 2+7*GL(360, 8.4, 10.8), -7+2*GL(360, 3.6, 7.4)), 73); base = chest_path(c, F, np.array(at), 1.); el = .8*b; base = base+np.array([0, 0, .004])*b[:, None]; R0 = mm(mm(c["Rc"], np.tile(eul(3., 1., -3.5)[0].T, (F, 1, 1))), np.tile(axang(Y, -tilt), (F, 1, 1))); turn = axang(Z, -38.); Ro = mm(R0, np.tile(turn, (F, 1, 1))); po = base+mv(Ro, np.array([.152, 0, .235])); g = G["basket"]
    c["arm_l"] = dict(hand_from(g, Ro, po), pole=np.array([.7, -.5, -1.]), free=30, shrug=6+el); c["fing_l"] = g["fing"]+noise(F, 733, 1., 1, 4, 25).reshape(F, 5, 5)*np.array([1, 1, 1, 0, 0])
    A = take_apart(I_["R"][0], I_["t"][0])["arm_r"]; hang = chest_path(c, F, np.array([-.290, -.085, .800]), .8)+noise(F, 734, .006, 1, 3, 3); c["arm_r"] = dict(p=hang, R=mm(np.tile(hand_R("r", np.array([.05, -.28, -1.]), np.array([.95, .15, 0]))[0], (F, 1, 1)), rotvec(noise(F, 735, 3., 1, 4, 3))), pole=np.array([-.35, 1., -.2]), free=20, shrug=.8*b); c["fing_r"] = EASY+noise(F, 736, 2., 1, 4, 25).reshape(F, 5, 5)*np.array([1, 1, 1, .2, .2])
    return c, F, True, dict(layer="upper", holds=[holding("basket", g, note="rests on the left shoulder")])
def lantern():
    """a lantern hanging from the right hand, carried a little forward; the left arm hangs"""
    c, F, b, *_ = over_idle(-2.+3*GL(360, 4.0, 7.8), 1., 1.5, (18*GL(360, 4.0, 7.8)-5, 4+8*GL(360, 8.8, 11.), 0), 75); g = G["lantern"]; po = chest_path(c, F, np.array([-.285, -.205, .865]), .9); sw = noise(F, 751, 1.6, 2, 7, 3)*np.array([1, .5, .3]); Ro = mm(np.tile(axang(Z, 72.), (F, 1, 1)), rotvec(sw)); c["arm_l"] = ARM0("l"); c["arm_r"] = dict(pole=np.array([-.45, 1., -.6]), free=30)
    Rh = hand_R("r", np.array([.10, -.42, -1.]), np.array([.95, .10, .05])); lean = np.tile(Rh, (F, 1, 1)); d = nrm(mv(lean, g["R"][:, 0])); d[:, 2] *= .3; Ro = mm(frames(d, np.array([0, 0, 1.]), F), rotvec(sw)); gg = dict(g); R0 = lean[0].T@Ro.mean(0); u, _, v = np.linalg.svd(R0); gg["R"] = u@v; c["arm_r"].update(hand_from(gg, Ro, po), shrug=.8*b); c["fing_r"] = g["fing"]
    c["arm_l"] = dict(p=chest_path(c, F, np.array([.262, -.092, .818]), .8)+noise(F, 754, .006, 1, 3, 3), R=mm(np.tile(hand_R("l", np.array([-.05, -.28, -1.]), np.array([-.95, .15, 0]))[0], (F, 1, 1)), rotvec(noise(F, 755, 3., 1, 4, 3))), pole=np.array([.35, 1., -.2]), free=20, shrug=.8*b); c["fing_l"] = EASY+noise(F, 756, 2., 1, 4, 25).reshape(F, 5, 5)*np.array([1, 1, 1, .2, .2]); return c, F, True, dict(layer="upper", holds=[holding("lantern", gg)])
CL = dict(carry=carry, shoulder=shoulder, lantern=lantern)
if __name__ == "__main__":
    for n in sys.argv[1:] or list(CL):
        c, F, loop, meta = CL[n](); c["loop"] = True; R, t, D = solve(c, F); R[:, LOW] = I_["R"][:, LOW]; t = I_["t"].copy(); check(n, R, t, D, True, "", solids=()); save(n, R, t, True, **meta)
