"""Seated clips on a stool. 20_sit.py [name ...]"""
from poses import *
def sit(F=360):
    look = soft(keys(F, [(0, [0, 0]), (3.3, [0, 0]), (4.3, [13, -1]), (6.6, [11, 1]), (7.7, [-2, 0])]), 2); side = keys(F, [(0, -1.2), (4.6, -1.2), (5.9, 2.4), (9.6, 2.0), (10.9, -1.2)])
    c, b = seated(F, 3, 3, 0., (look[:, 0], look[:, 1]), side=side); c["pel"] = c["pel"]+np.array([0, 0, calibrate_seat(c, F)]); R, t, _ = solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F)
    for k, fr_, inw in (("l", .62, 6.), ("r", .54, 16.)):
        slide = noise(F, 40+ord(k), .004, 1, 2)+(keys(F, [(0, 0), (5.2, 0), (6.4, -.035), (10.2, -.035), (11.3, 0)]) if k == "r" else 0); p, Rh = on_thigh(k, R, t, fr_, inw); c["arm_"+k] = dict(p=p+np.array([0, 1, 0])*slide[:, None], R=Rh, pole=np.array([.5*SG[k], .6, -1.]), free=30, shrug=.8*b-1.)
        c["fing_"+k] = OVER+fingers((4, 4, 4), (6, 4, 3), (7, 4, 3), (7, 5, 3), (6, 5, 3))+noise(F, 60+ord(k), 2.2, 1, 4, 25).reshape(F, 5, 5)*np.array([1, 1, 1, .3, .3])
    return c, F, True, dict(rests=[STOOL])
def sit_down(F=74):
    A = moved(IDLE, SIT_SHIFT); B = grab("sit"); f = np.arange(F)/FPS; e = lambda a, b: mj((f-a)/(b-a)); bump = lambda a, m, b: np.where(f < m, e(a, m), 1-e(m, b)); fs = sit()[0]
    back = .85*e(.22, 1.30)+.15*e(.75, 1.60); down = e(.38, 1.42); w = dict(all=e(.1, 1.8), pel=down, Rp=e(.5, 1.75), Rc=e(.35, 1.95), Rh=e(.2, 2.1), arm_l=e(.55, 1.72), arm_r=e(.62, 1.85), fing_l=e(.9, 1.9), fing_r=e(1., 2.05))
    c = between(A, B, F, w, {k: (EASY, fs["fing_"+k][0]) for k in "lr"}); pel = c["pel"]; pel[:, 0] = A["pel"][0]+(B["pel"][0]-A["pel"][0])*e(0, 1.2); pel[:, 1] = A["pel"][1]+(B["pel"][1]-A["pel"][1])*back; pel[:, 2] -= .006*bump(1.36, 1.5, 1.8)
    lean = bump(.12, 1.02, 2.02); c["Rp"] = mm(rot(X, 24*bump(.15, .98, 1.7)), c["Rp"]); c["Rc"] = mm(mm(rot(X, 37*lean), rot(Z, 4*bump(.2, .9, 1.7))), c["Rc"]); c["Rh"] = mm(mm(rot(Z, 9*bump(.0, .6, 1.4)), rot(X, 19*bump(.05, .85, 1.75))), c["Rh"])
    # hands: hang with the trunk, then come down on the thighs from above
    tmp = dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")); R, t, _ = solve(tmp, F); P, _ = s.fk(R, t); i3 = ix["spine_03"]
    for k, a, b in (("l", .62, 1.66), ("r", .70, 1.80)):
        q = A["arm_"+k]; loc = A["Rc"].T@(q["p"]-A["P"][i3]); hang = A["P"][i3]-A["pel"]; sw = P[:, i3]+mv(mm(rot(X, 0*f), mix(R[:, i3], np.tile(A["Rc"], (F, 1, 1)), .75)), loc)+np.array([0, -.05, 0])*bump(.2, .9, 1.7)[:, None]
        j = ix["thigh_"+k]; Pb, Rb = B["P"][j], B["R"][j]; loc2 = Rb.T@(B["arm_"+k]["p"]-Pb); th = P[:, j]+mv(R[:, j], loc2); lift = 1-e(a, b); u = e(a-.3, b); c["arm_"+k]["p"] = sw*(1-u)[:, None]+(th+mv(R[:, j], -Y)*(.10*lift)[:, None])*u[:, None]
        Ra = mm(mm(R[:, i3], np.tile(A["Rc"].T, (F, 1, 1))), np.tile(q["R"], (F, 1, 1))); c["arm_"+k]["R"] = slerp(mix(np.tile(q["R"], (F, 1, 1)), Ra, .3), np.tile(B["arm_"+k]["R"], (F, 1, 1)), e(a-.15, b)); c["arm_"+k]["pole"] = nrm(lerp(q["pole"], B["arm_"+k]["pole"], e(a-.3, b)))
    for k in "lr": c["arm_"+k]["p"] = anchor(c["arm_"+k]["p"], A["arm_"+k]["p"], B["arm_"+k]["p"])
    return c, F, False, dict(rests=[STOOL], **{"from": dict(clip="idle", picture=0, offset=rnd(axg(SIT_SHIFT)))}, to=dict(clip="sit", picture=0, offset=[0, 0, 0])), A, B
CL = dict(sit=sit, sit_down=sit_down)
if __name__ == "__main__":
    for n in sys.argv[1:] or list(CL): make(n, *CL[n]())
