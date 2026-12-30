"""Clips on the dining couch and the bed. 21_recline.py [name ...]"""
from poses import *
TOP = COUCH
def reclined(F, seed, breaths=3, th=68., ch=30., lean=0., look=(0., 0.), still=1., reach=0.):
    """propped on the left elbow, chest to the table, legs along the couch; curves without the right arm. ch: how far the chest leans over (0 upright, 90 flat)"""
    b = breath(F, breaths, .1); a = lambda sd, m, hi=4: noise(F, seed*50+sd, m*still, 1, hi); one = np.ones(F)
    Rp = mm(mm(rot(Y, th+a(1, .5, 3)), rot(Z, (-24+a(2, .8, 3)+reach*6)*one)), rot(X, (4+a(3, .6, 3))*one)); Rc = mm(mm(rot(Y, ch+a(4, .8, 3)-.7*b), rot(Z, (-7+a(5, 1.2, 3)+reach*13)*one)), rot(X, (9+lean+a(6, .7)-1.1*b)*one)); hy, hp = look
    Rh = mm(eul(a(7, 2.)+hy, 5+a(8, 1.1)+hp, 13+a(9, 1.)), np.tile(I3, (F, 1, 1))); c = dict(pel=np.stack([-.03+a(10, .0015, 2), .10+a(11, .0015, 2), np.full(F, .70)], 1), Rp=Rp, Rc=Rc, Rh=Rh, spine_w=(.34, .70), neck_w=.55)
    kn = a(12, .012, 2); c["foot_l"] = dict(p=np.array([-.74, .17, TOP+.063]), pole=np.array([-.1, -1, .02]), rel=eul(0, 28, 0), share=0.); c["foot_r"] = dict(p=np.array([-.775, .075, TOP+.119])+np.stack([0*kn, 0*kn, 0*kn], 1), pole=np.stack([-.1*one, -1*one, .16+kn], 1), rel=eul(0, 32, -6), share=0.); return c, b
def lift(c, F, top=TOP, zone=(-.2, .16, -.3, .3)): return rest_z(*solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F)[:2], zone, top)
def left_elbow(c, F, b, E=None):
    """left forearm along the cushion"""
    S0 = shoulder(c, "l", F, 12., 10.).mean(0); z = TOP+CUSH+.046
    if E is None: d = S0[2]-z; h = np.sqrt(max(LEN["upperarml"]["l1"]**2-d*d, 0)); u = nrm(np.array([.55, -1., 0])); E = np.r_[S0[:2]+u[:2]*h, z]; print("   shoulder", S0.round(3), "elbow", E.round(3))
    dr = nrm(np.array([-.5, -1., .0])); W = E+dr*LEN["upperarml"]["l2"]; c["arm_l"] = plant_elbow(c, "l", E, W, F, hand_R("l", np.array([-.75, -1., -.08]), np.array([-.65, .35, -.62]))); return E
def recline(F=390):
    look = soft(keys(F, [(0, [-6, 0]), (3.0, [-6, 0]), (4.0, [14, 1]), (7.2, [12, 0]), (8.4, [-14, 2]), (11.4, [-12, 1]), (12.6, [-6, 0])]), 2); c, b = reclined(F, 5, 3, look=(look[:, 0], look[:, 1])); c["pel"] = c["pel"]+np.array([0, 0, lift(c, F)]); left_elbow(c, F, b); R, t, _ = solve(dict(c, arm_r=ARM0("r")), F)
    p = surf("thigh_r", .42, np.array([-.75, -.65, 0])); i = ix["thigh_r"]; path = bone_path(R, t, "thigh_r", p); n = mv(R[:, i], nrm(np.array([-.75, -.65, 0]))); al = mv(R[:, i], nrm(H[ix["calf_r"]]-H[i])); sl = noise(F, 77, .006, 1, 2); fw = nrm(al+np.array([0, -.55, 0]))
    c["arm_r"] = dict(p=path+n*.006+al*sl[:, None], R=hand_R("r", fw, -n), pole=np.array([-.4, .5, -1.]), free=40, shrug=.8*b); c["fing_l"] = fingers((6, 6, 8), (8, 14, 8), (12, 16, 9), (16, 18, 10), (18, 18, 10))+noise(F, 81, 2.5, 1, 4, 25).reshape(F, 5, 5)*np.array([1, 1, 1, .2, .2]); c["fing_r"] = OVER+fingers((4, 4, 4), (5, 4, 3), (6, 4, 3), (7, 5, 3), (7, 5, 3))+noise(F, 82, 2., 1, 4, 25).reshape(F, 5, 5)*np.array([1, 1, 1, .2, .2])
    return c, F, True, dict(rests=couch_meta()), None, None, ""
GET_ON = np.array([.05, -.612, 0.])       # where idle's root stands before he sits down on the edge
def get_on(F=142):
    A = moved(IDLE, GET_ON); B = grab("recline"); BC = recline()[0]; f = np.arange(F)/FPS; e = lambda a, b: mj((f-a)/(b-a)); bump = lambda a, m, b: np.where(f < m, e(a, m), 1-e(m, b)); T = f[-1]; Q = lambda y, p, r: eul(y, p, r)[0]
    c = between(A, B, F, dict(all=e(0, T)), {k: (EASY, np.asarray(BC["fing_"+k])[0]) for k in "lr"})
    edge = np.array([.075, -.29, .618]); c["pel"] = np.stack([keys(F, [(0, A["pel"][0]), (.35, A["pel"][0]), (1.25, edge[0]), (1.75, .07), (2.95, -.01), (4.2, B["pel"][0]), (T, B["pel"][0])], False, "pc"), keys(F, [(0, A["pel"][1]), (.2, A["pel"][1]-.004), (1.22, edge[1]), (1.8, -.255), (2.75, -.06), (4.1, B["pel"][1]), (T, B["pel"][1])], False, "pc"), keys(F, [(0, A["pel"][2]), (.34, A["pel"][2]-.006), (1.28, edge[2]-.004), (1.6, .622), (2.3, .660), (3.1, B["pel"][2]+.014), (4.2, B["pel"][2]), (T, B["pel"][2])], False, "pc")], 1)
    c["Rp"] = soft(rkeys(F, [(0, A["Rp"]), (.25, A["Rp"]), (.85, Q(-3, 24, 2)), (1.4, Q(-2, -4, 3)), (1.9, Q(-14, -20, 14)), (2.6, Q(-26, -22, 46)), (3.5, B["Rp"]), (T, B["Rp"])]), 2.5, False)
    c["Rc"] = soft(rkeys(F, [(0, A["Rc"]), (.12, A["Rc"]), (.85, Q(4, 39, 5)), (1.45, Q(7, 14, 14)), (2.0, Q(3, 3, 25)), (2.7, Q(-4, 6, 36)), (3.7, B["Rc"]), (T, B["Rc"])]), 2.5, False)
    c["Rh"] = soft(rkeys(F, [(0, A["Rh"]), (.05, A["Rh"]), (.7, Q(28, 26, 4)), (1.4, Q(24, 18, 8)), (2.1, Q(-14, 14, 12)), (2.9, Q(-12, 9, 15)), (3.9, B["Rh"]), (T, B["Rh"])]), 2.5, False); c["Rp"], c["Rc"], c["Rh"] = (r_from(q_from(c[n])) if False else np.stack([np.linalg.svd(m)[0]@np.linalg.svd(m)[2] for m in c[n]]) for n in ("Rp", "Rc", "Rh")); c.update(spine_w=(.34, .70), neck_w=.55)
    # feet: on the floor until he sits, then up over the edge, the right one first
    off = dict(l=1.74, r=1.62); arr = dict(l=4.05, r=3.95)
    way = dict(l=[(2.24, (-.06, -.80, .40)), (2.74, (-.40, -.62, .74)), (3.3, (-.66, -.16, .69))], r=[(2.12, (-.20, -.80, .42)), (2.62, (-.50, -.62, .80)), (3.2, (-.73, -.18, .78))])
    for k in "lr":
        a, b = A["foot_"+k], B["foot_"+k]; c["foot_"+k] = dict(p=keys(F, [(0, a["p"]), (off[k], a["p"])]+way[k]+[(arr[k], b["p"]), (T, b["p"])], False, "pc"), pole=nrm(keys(F, [(0, a["pole"]), (.8, nrm(np.array([.12*SG[k], -1, .35]))), (1.6, nrm(np.array([.06*SG[k], -1, .7]))), (2.4, nrm(np.array([-.25 if k == "l" else -.12, -.75, .75]))), (3.1, nrm(np.array([-.15, -.95, .35 if k == "l" else .5]))), (3.8, b["pole"]), (T, b["pole"])], False, "pc")), rel=eul(0, 26 if k == "l" else 30, 0 if k == "l" else -5), share=.4)
        c["foot_"+k]["p"] = np.where((f <= off[k])[:, None], a["p"], soft(c["foot_"+k]["p"], 2., False)*1.); w = e(off[k]-.02, off[k]+.35)[:, None]; c["foot_"+k]["p"] = np.where((f <= off[k])[:, None], a["p"], a["p"]*(1-e(off[k], off[k]+.2))[:, None]+soft(keys(F, [(0, a["p"]), (off[k], a["p"])]+way[k]+[(arr[k], b["p"]), (T, b["p"])], False, "pc"), 2., False)*e(off[k], off[k]+.2)[:, None])
    c = raise_clear(c, F, COUCH, (-1.05, 1.05, -.46, .47)); c["foot_l"]["share"] = c["foot_r"]["share"] = .4
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); R, t, _ = solve(c, F)
    for k in "lr": nat = R[:, ix["foot_"+k]]; c["foot_"+k] = dict(p=c["foot_"+k]["p"], pole=c["foot_"+k]["pole"], share=.4, R=slerp(slerp(np.tile(A["foot_"+k]["R"], (F, 1, 1)), nat, e(off[k]-.05, off[k]+.45)), np.tile(B["foot_"+k]["R"], (F, 1, 1)), e(3.2, arr[k])))
    R, t, _ = solve(c, F); P, _ = s.fk(R, t); i3 = ix["spine_03"]
    # left hand: reaches back for the cushion, takes the weight, then the elbow comes down beside it
    a, b = A["arm_l"], B["arm_l"]; hang = P[:, i3]+mv(mix(R[:, i3], np.tile(A["Rc"], (F, 1, 1)), .7), A["Rc"].T@(a["p"]-A["P"][i3])); palmR = hand_R("l", np.array([.30, -1., -.05]), np.array([0, 0, -1.]))[0]; prop = np.array([.50, -.20, COUCH+CUSH+.006]); pw = prop-palmR@(PALM["l"]-H[ix["hand_l"]]); u = e(.55, 1.38); arc = np.array([.13, -.02, .17])*np.sin(np.pi*u**.8)[:, None]; u2 = e(1.9, 3.25)
    p1 = hang*(1-u)[:, None]+pw*u[:, None]+arc; c["arm_l"] = dict(p=anchor(p1*(1-u2)[:, None]+b["p"]*u2[:, None], a["p"], b["p"]), pt=H[ix["hand_l"]], R=rkeys(F, [(0, a["R"]), (.5, a["R"]), (1.36, palmR), (2.0, palmR), (3.2, b["R"]), (T, b["R"])]), pole=nrm(keys(F, [(0, a["pole"]), (.5, a["pole"]), (1.4, nrm(np.array([.55, .8, -.1]))), (2.2, nrm(np.array([.75, .55, -.35]))), (3.1, b["pole"]), (T, b["pole"])], False, "pc")), pole_in="world")
    # right hand: comes to the thigh as he sits, rides up with the leg and stays there
    a, b = A["arm_r"], B["arm_r"]; hang = P[:, i3]+mv(mix(R[:, i3], np.tile(A["Rc"], (F, 1, 1)), .7), A["Rc"].T@(a["p"]-A["P"][i3])); j = ix["thigh_r"]; Rb = B["R"][j]; loc = Rb.T@(b["p"]-B["P"][j]); th = P[:, j]+mv(R[:, j], loc+np.array([0, -.035, 0])*bump(1.2, 1.8, 3.4)[:, None]); u = e(.8, 1.75)
    out = mv(R[:, j], nrm(np.array([-.55, -.8, 0])))*(.07*(1-e(.9, 1.75))+.02*bump(1.8, 2.5, 3.4))[:, None]; Rth = mm(R[:, j], np.tile(Rb.T@b["R"], (F, 1, 1))); c["arm_r"] = dict(p=anchor(hang*(1-u)[:, None]+(th+out)*u[:, None], a["p"], b["p"]), pt=H[ix["hand_r"]], R=slerp(np.tile(a["R"], (F, 1, 1)), Rth, e(.7, 1.75)), pole=nrm(keys(F, [(0, a["pole"]), (.7, a["pole"]), (1.7, nrm(np.array([-.7, .6, -.5]))), (2.6, nrm(np.array([-.5, .7, .1]))), (3.6, b["pole"]), (T, b["pole"])], False, "pc")), pole_in="world")
    fl, fr0 = np.asarray(BC["fing_l"])[0], np.asarray(BC["fing_r"])[0]; c["fing_l"] = keys(F, [(0, EASY.ravel()), (.7, EASY.ravel()), (1.3, FLAT.ravel()), (2.1, FLAT.ravel()), (3.4, fl.ravel()), (T, fl.ravel())], False, "pc").reshape(F, 5, 5); c["fing_r"] = keys(F, [(0, EASY.ravel()), (.9, EASY.ravel()), (1.9, fr0.ravel()), (T, fr0.ravel())], False, "pc").reshape(F, 5, 5)
    c = clear_hands(c, F, dict(rests=couch_meta()))
    return c, F, False, dict(rests=couch_meta(), **{"from": dict(clip="idle", picture=0, offset=rnd(axg(GET_ON)))}, to=dict(clip="recline", picture=0, offset=[0, 0, 0]), planted={}, steps="feet stand still for the first %.1f s (right) and %.1f s (left)" % (off["r"], off["l"])), A, B, ""
PILLOW = .115       # how high the same cushion stands where the head presses it down
def sleep(F=420):
    """on the left side (head to +X and face to +Z allow no other), knees drawn up, left arm under the pillow, right hand on the bed before the chest"""
    b = breath(F, 3, .2); one = np.ones(F); slow = noise(F, 11, 1., 1, 2)
    c = dict(pel=np.stack([-.10+.0012*b, .13*one-.0015*b, .665*one], 1), Rp=mm(rot(Y, 88*one), mm(rot(Z, (-6-.5*b)*one), rot(X, (6+.3*b)*one))), Rc=mm(rot(Y, (87-.4*b)*one), mm(rot(Z, (-17-1.5*b)*one), rot(X, (13-1.9*b)*one))), Rh=mm(rot(Y, (84+.2*b)*one), mm(rot(Z, (-13-.35*b)*one), rot(X, (15-.5*b+.2*slow)*one))), spine_w=(.34, .7))
    c["foot_l"] = dict(p=np.array([-.71, .04, TOP+.071]), pole=np.array([-.05, -1, .0]), rel=eul(0, 30, 0), share=0.); c["foot_r"] = dict(p=np.array([-.62, .09, TOP+.114]), pole=np.array([.12, -1, .06]), rel=eul(0, 34, -4), share=0.)
    c["pel"][:, 2] += rest_z(*solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F)[:2], (-.3, .4, -.3, .4), TOP)
    c["arm_l"] = dict(p=np.array([.545, -.075, TOP+.034]), R=hand_R("l", np.array([.80, .50, .02]), np.array([.05, .12, 1.])), pole=np.array([.3, -1, -.12]), pole_in="world", shrug=6., prot=35., auto=0.)
    c["arm_r"] = dict(p=np.array([.22, -.215, TOP+.012]), R=hand_R("r", np.array([.30, -.95, .0]), np.array([.10, -.08, -1.])), pole=np.array([-1., -.35, .15])+np.array([0, 0, .03])*b[:, None], pole_in="world", shrug=-3.+.6*b, prot=20.)
    c["fing_l"] = OVER+fingers((4, 6, 6), (8, 8, 5), (9, 8, 5), (9, 9, 5), (9, 8, 5)); c["fing_r"] = OVER+fingers((6, 8, 8), (0, 4, 4), (1, 5, 4), (2, 6, 5), (3, 6, 5))+(.8*b)[:, None, None]*np.array([1, 1, 1, 0, 0])
    c = clear_hands(c, F, dict(rests=couch_meta("bed", "pillow")[:1]), loop=True)
    m = couch_meta("bed", "pillow"); m[1]["note"] = "the cushion of the couch, %.0f mm high under the head and %.0f mm elsewhere" % (PILLOW*1e3, CUSH*1e3); m[1]["pressed_top"] = round(COUCH+PILLOW, 4); return c, F, True, dict(rests=m, side="left side: with the head towards +X and the face to +Z the body can only lie on its left"), None, None, ""
def lie_down(F=129):
    A, B = grab("recline"), grab("sleep"); CA, CB = recline()[0], sleep()[0]; f = np.arange(F)/FPS; T = f[-1]; e = lambda a, b: mj((f-a)/(b-a)); bump = lambda a, m, b: np.where(f < m, e(a, m), 1-e(m, b)); K = lambda pts, kind="pc": keys(F, pts, False, kind); g = lambda q, k: np.asarray(q["fing_"+k])[0]
    c = between(A, B, F, dict(all=e(0, T), pel=e(1.2, 3.3), Rp=e(.7, 2.9), Rc=e(.75, 2.75), Rh=e(1.2, 3.0), foot_l=e(1.5, 3.7), foot_r=e(1.7, 3.9)), {k: (g(CA, k), g(CB, k)) for k in "lr"}); c.update(spine_w=(.34, .70), neck_w=lerp(.55, .5, e(.5, 3.)) if False else .55)
    c["pel"][:, 2] += .012*bump(1.3, 2.1, 3.1); c["Rc"] = mm(c["Rc"], mm(rot(Z, 17*bump(.3, 1.4, 2.7)), rot(X, 9*bump(.4, 1.4, 2.8)))); c["Rh"] = mm(c["Rh"], mm(rot(Z, 8*bump(.3, 1.2, 2.4)), rot(X, 7*bump(.2, 1.1, 2.5))))
    for k, a, m, b in (("l", 1.5, 2.4, 3.7), ("r", 1.7, 2.6, 3.9)): c["foot_"+k]["p"] = c["foot_"+k]["p"]+np.array([0, 0, .035])*bump(a, m, b)[:, None]
    c = raise_clear(c, F, COUCH, (-1.05, .33, -.47, .47)); R, t, _ = solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F); P, _ = s.fk(R, t)
    # right hand: from the thigh to the bed in front of the chest, where it takes some weight as he goes down
    a, b = A["arm_r"], B["arm_r"]; j = ix["thigh_r"]; ride = P[:, j]+mv(R[:, j], A["R"][j].T@(a["p"]-A["P"][j])); u = e(.2, 1.65); press = b["p"]+np.array([.03, -.045, .0]); u2 = e(2.7, 3.7); down = press*(1-u2)[:, None]+b["p"]*u2[:, None]
    c["arm_r"] = dict(p=anchor(ride*(1-u)[:, None]+down*u[:, None]+np.array([.02, -.05, .09])*np.sin(np.pi*u)[:, None], a["p"], b["p"]), pt=H[ix["hand_r"]], R=turn_mix(a["R"], b["R"], e(.2, 1.6)), pole=nrm(K([(0, a["pole"]), (.4, a["pole"]), (1.6, nrm(np.array([-.9, .1, .1]))), (3.2, b["pole"]), (T, b["pole"])])), pole_in="world", soft=.86+.14*e(2.9, 3.9))
    # left arm: the elbow slides forward off the cushion, the hand goes in underneath
    a, b = A["arm_l"], B["arm_l"]; S0 = shoulder(c, "l", F, 10., 22.); reach = LEN["upperarml"]["l1"]+LEN["upperarml"]["l2"]
    out = S0+nrm(np.array([.30, -.95, 0])+np.array([0, 0, 1.])*((COUCH+.05-S0[:, 2])/reach)[:, None])*(reach*.975); u, v = e(.75, 1.75), e(1.95, 3.1); Rm = hand_R("l", np.array([.2, -.97, -.05]), np.array([-.75, -.1, -.6]))[0]; Rn = hand_R("l", np.array([.30, -.95, -.0]), np.array([-.5, -.1, .85]))[0]
    c["arm_l"] = dict(p=anchor((a["p"]*(1-u)[:, None]+out*u[:, None])*(1-v)[:, None]+b["p"]*v[:, None], a["p"], b["p"]), pt=H[ix["hand_l"]], R=rkeys(F, [(0, a["R"]), (.75, a["R"]), (1.6, Rm), (2.1, Rn), (3.0, b["R"]), (T, b["R"])]), pole=nrm(K([(0, a["pole"]), (.6, a["pole"]), (1.5, nrm(np.array([.8, .1, -.6]))), (1.85, nrm(np.array([.1, 0, -1.]))), (2.2, nrm(np.array([-.75, -.3, -.2]))), (2.9, b["pole"]), (T, b["pole"])])), pole_in="world")
    c = clear_hands(c, F, dict(rests=couch_meta("bed", "pillow")[:1]))
    return c, F, False, dict(rests=couch_meta("bed", "pillow"), planted={}, **{"from": dict(clip="recline", picture=0, offset=[0, 0, 0])}, to=dict(clip="sleep", picture=0, offset=[0, 0, 0])), A, B, ""
CL = dict(recline=recline, get_on=get_on, sleep=sleep, lie_down=lie_down)
if __name__ == "__main__":
    for n in sys.argv[1:] or list(CL): make(n, *CL[n]())
