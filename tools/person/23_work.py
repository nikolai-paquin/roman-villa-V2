"""Work done standing: sweep, table_work, stir, tally, knead, wipe, pick, dress_hair, lean, tend. 23_work.py [name ...]"""
from poses import *; from grips import *
G = load()
def stance(l=(.125, -.075, 14), r=(-.115, .035, -15)): return dict(foot_l=put_foot(*l), foot_r=put_foot(*r))
# ---------------------------------------------------------------- sweeping
def sweep(F=330):
    """strokes from his right to his left in front of him; after four of them a small step to the left, later back again"""
    f = np.arange(F)/FPS; T = F/FPS; n = 9; per = T/n; fl, sl = stepping(F, .14, -.10, 14, [(3.75, 4.35, .27, -.13, 16), (9.55, 10.2, .14, -.10, 14)]); fr_, sr = stepping(F, -.13, .06, -16, [(4.95, 5.5, -.02, .03, -14), (8.35, 8.95, -.13, .06, -16)]); feet = dict(foot_l=fl, foot_r=fr_); shift = keys(F, [(0, 0), (3.9, 0), (5.2, 1), (8.4, 1), (9.9, 0)])*.12
    H_ = []                     # where the twigs are: a quick pull along the floor, then back through the air
    rng = np.random.default_rng(4)
    for i in range(n): a = i*per; j = rng.uniform(-1, 1, 3); st, en = np.array([-.50+.03*j[0], -.60-.04*(i % 3)+.02*j[1], .004]), np.array([-.10+.03*j[2], -.86-.02*(i % 3), .004]); H_ += [(a, st), (a+per*.50, en), (a+per*.75, (st+en)/2+np.array([0, .02, .045]))]
    head = keys(F, H_, True, "pc"); head[:, 2] = np.maximum(head[:, 2], .004); head = soft(head, 1.2); head[:, 0] += shift; ph = 2*np.pi*(f/per); w = .5+.24*np.sin(ph-.9-1.2)+.0*f; sway = np.sin(ph-2.0)
    x0 = shift; q_ = -np.cos(ph-.45); body, b = standing(F, 61, .5, 4, feet=feet, yaw=3+3*q_, lean=23+2.*np.sin(ph-1.2), cyaw=5+10*q_, croll=-5+1.5*sway, hips=(.0, .03), look=(-14+7*q_, 25+2*np.sin(ph), 0), still=.7, bend=.985)
    lead = np.array([.48+.15*q_]).T; P_l, P_r = fl["p"], fr_["p"]; xy = P_r[:, :2]*(1-lead)+P_l[:, :2]*lead+np.array([-.01, .045]); xy = soft(xy, 4); body["pel"] = np.c_[xy, stand_z(body["Rp"], xy, feet, .985)]
    top = np.stack([.035+x0+.075*q_, -.335-.02*q_, 1.165-.015*q_], 1)+noise(F, 5, .006, 1, 5, 3); u = nrm(top-head); po = head+u*1.07; Ro = frames(np.stack([u[:, 1]*0+.55, np.full(F, .83), 0*f], 1), u); c = dict(body)
    c["arm_l"] = dict(pole=np.array([.6, .35, -1.]), free=35); c["arm_r"] = dict(pole=np.array([-.6, .45, -1.]), free=35); gr = best_roll(c, F, "r", G["broom"], Ro, po); c["arm_r"].update(hand_from(gr, Ro, po)); gl = best_roll(c, F, "l", G["broom_l"], Ro, po+u*.32); c["arm_l"].update(hand_from(gl, Ro, po+u*.32)); c["fing_r"], c["fing_l"] = gr["fing"], gl["fing"]
    return c, F, True, dict(holds=[holding("broom", gr, second="left")], steps=dict(left=moves_note(sl), right=moves_note(sr)), _still=(sl, sr), _step="")
def moves_note(st):
    """seconds during which a foot is off the ground"""
    q = np.where(~st)[0]; o = []
    for i in q: o[-1].__setitem__(1, i) if o and i == o[-1][1]+1 else o.append([i, i])
    return [[round(a/FPS, 2), round((b_+1)/FPS, 2)] for a, b_ in o]
# ---------------------------------------------------------------- kitchen table: chopping
def table_work(F=300):
    """right hand chops with a rocking blade, left hand feeds and creeps back; then the blade pushes the pieces aside"""
    f = np.arange(F)/FPS; top = .85; board = .020; z0 = top+board; feet = stance((.13, -.07, 12), (-.12, .03, -14)); n = 11; t0, t1 = .5, 6.6; per = (t1-t0)/n; on = keys(F, [(0, 0), (.3, 0), (.55, 1), (6.55, 1), (6.9, 0)]); ph = 2*np.pi*(f-t0)/per; cut = np.where((f >= t0) & (f < t1), .5-.5*np.cos(ph), 0.); cut = soft(cut, .8); walk = np.clip((f-t0)/(t1-t0), 0, 1)
    c, b = standing(F, 63, .5+.05*np.sin(2*np.pi*f/5), 3, feet=feet, lean=20+.5*cut, back=.075, cyaw=-3+keys(F, [(0, 0), (6.6, 0), (7.4, 6), (8.4, 4), (9.3, 0)]), look=(-3+keys(F, [(0, 0), (6.8, 0), (7.6, 7), (8.6, 3), (9.4, 0)]), 34, 1), still=.8, bend=.992)
    # the heel of the blade lifts, the point stays near the board; x of the cut creeps to his left hand
    ex = .030+.075*walk; ex = keys(F, [(0, .030), (t0, .030), (6.6, .105), (7.05, .10), (8.0, -.10), (8.5, -.10), (9.4, .030)]) if False else np.where(f < t1, .030+.075*walk, keys(F, [(0, .105), (t1, .105), (7.0, .135), (7.95, -.075), (8.35, -.080), (9.35, .030), (9.99, .030)], False)); ex = soft(ex, 2.)
    lift = np.where(f < t1, 0, keys(F, [(0, 0), (t1, 0), (6.95, .050), (7.25, .012), (8.05, .012), (8.4, .045), (9.3, .030), (9.99, .0)], False)); lift = soft(lift, 2.); scrape = soft(keys(F, [(0, 0), (6.7, 0), (7.15, 1), (8.1, 1), (8.8, 0), (9.9, 0)]), 2.)
    tilt = 15*cut*on+3; d = nrm(np.stack([.48+.12*scrape, -1+.25*scrape, -np.sin(np.radians(tilt))], 1)); up = np.array([0, 0, 1.]); side = np.cross(d, up); side = nrm(side); ed = nrm(np.cross(d, side)); ed = np.where((ed[:, 2:] < 0), ed, -ed); lean_ = np.radians(28*scrape)[:, None]; ed = nrm(ed*np.cos(lean_)+side*np.sin(lean_)*1.)
    pt = np.stack([ex+.045, np.full(F, -.545)+.020*cut*on, np.full(F, z0+.003)+lift], 1); po = pt-d*.20-ed*.030; Ro = frames(np.cross(d, ed), d); c["arm_r"] = dict(hand_from(G["knife"], Ro, po), pole=np.array([-.6, .4, -1.]), free=40); c["fing_r"] = G["knife"]["fing"]
    # left hand: claw of fingertips on the food, thumb behind
    claw = fingers((10, 14, 18, 6, 0), bend(52, 60, 24), bend(48, 62, 24), bend(50, 60, 24), bend(56, 52, 22)); hx = ex+.020; hx = np.where(f < t1, hx, keys(F, [(0, .125), (t1, .125), (7.0, .20), (8.0, .215), (8.7, .20), (9.45, .055), (9.99, .055)], False)); hx = soft(hx, 2.5); hz = soft(np.where(f < t1, 0, keys(F, [(0, 0), (t1, 0), (6.95, .035), (7.4, .012), (8.6, .012), (9.0, .04), (9.5, 0), (9.99, 0)], False)), 2.5); step_ = .003*np.sin(ph*.5)*on
    tipz = z0+.046; pl = np.stack([hx+.030+step_, np.full(F, -.452)-.004*np.sin(ph*.5)*on, np.full(F, tipz)+hz], 1); ptl = np.mean([pad_of("l", claw, q)[0] for q in ("index", "middle", "ring")], 0); c["arm_l"] = dict(p=pl, pt=ptl, R=hand_R("l", np.array([-.80, -.42, -.42]), np.array([-.35, -.15, -1.])), pole=np.array([1.1, .4, -.8]), free=40); c["fing_l"] = claw
    return c, F, True, dict(rests=[table(top, .30)], works_on=[spot("chopping board", (.05, -.49, top), size=[.42, board, .28]), spot("what is being cut", (.10, -.45, z0), size=[.20, .045, .06])], holds=[holding("knife", G["knife"])])
# ---------------------------------------------------------------- the pot
def stir(F=300):
    """round and round, the hand near the top of the ladle, then once the ladle comes up and pours back"""
    f = np.arange(F)/FPS; top = .85; pot = np.array([-.06, -.52]); base, rim = top+.02, top+.215; feet = stance((.12, -.09, 10), (-.13, .02, -18)); go = np.interp(f, [0, 6.6, 7.0, 9.4, 10], [0, 5.0, 5.12, 5.5, 6.0]); a = -2*np.pi*soft(go-6*f/10, 6)-2*np.pi*6*f/10+.6; r = .062+.010*np.sin(a*.5); up = keys(F, [(0, 0), (6.7, 0), (7.5, 1), (8.4, 1), (9.2, 0)]); pour = keys(F, [(0, 0), (7.45, 0), (8.0, 1), (8.3, 1), (8.75, 0)])
    c, b = standing(F, 65, .55+.05*np.sin(a), 3, feet=feet, lean=16+1.0*np.sin(a), back=.035, cyaw=-3+1.5*np.cos(a), croll=5, look=(-8, 29-4*up, 2), still=.8)
    cupc = np.stack([pot[0]+r*(1-up*.6)*np.cos(a), pot[1]+r*(1-up*.6)*np.sin(a), base+.012+.012*np.sin(a*2+1)*(1-up)+.215*up], 1); topp = np.stack([-.155+.022*np.cos(a), -.395+.018*np.sin(a), 1.285+.10*up], 1); u = nrm(topp-cupc); po = cupc+u*.395; po = cupc+u*.395
    kz = np.array([-.75, -.65, 0.]); kx = np.cross(u, kz); th = np.radians(48*pour)[:, None]; u2 = nrm(u*np.cos(th)+nrm(np.cross(kx, u))*np.sin(th)*0+np.cross(nrm(kx), u)*0); Ro = frames(kx, u2); Ro = mm(Ro, rot(Z, 62*pour)); c["arm_l"] = ARM0("l"); c["arm_r"] = dict(pole=np.array([-.7, .3, -1.]), free=40); g = best_roll(c, F, "r", G["ladle"], Ro, po); c["arm_r"].update(hand_from(g, Ro, po)); c["fing_r"] = g["fing"]
    c["arm_l"] = dict(pt=G["flat_l"]["p"], p=np.array([.235, -.325, top+.001]), R=hand_R("l", np.array([.10, -1, 0]), np.array([0, 0, -1.])), pole=np.array([.8, .5, -1.]), free=80, shrug=1.5+.8*b); c["fing_l"] = G["flat_l"]["fing"]
    return c, F, True, dict(rests=[table(top, .30, kind="hearth", thick=.85)], works_on=[spot("pot", (*pot, top), size=[.30, .215, .30], rim=round(rim, 3), opening=.24)], holds=[holding("ladle", g)])
# ---------------------------------------------------------------- counting
def tally(F=300):
    """looks up to count, down to write; writes three short lines"""
    f = np.arange(F)/FPS; w = keys(F, [(0, .28), (4.8, .28), (6.4, .66), (8.8, .66), (9.9, .28)]); look = [(0, 0), (.35, 0), (.85, 1), (2.2, 1), (2.7, 0), (5.6, 0), (6.1, 1), (6.9, 1), (7.35, 0)]; lu = keys(F, look); ly = keys(F, [(0, -20), (.85, -20), (1.35, -26), (1.6, -12), (2.0, -14), (5.6, 14), (6.1, 16), (6.45, 22), (6.9, 20), (9.5, -20)])
    c, b = standing(F, 67, w, 3, lean=2.5, look=(3*(1-lu)+ly*lu, 33*(1-lu)+3*lu+bump_at(F, 1.15, 3, .1)+bump_at(F, 1.45, 3, .1)+bump_at(F, 1.75, 3, .1)+bump_at(F, 6.3, 3, .12)+bump_at(F, 6.6, 3, .1), 2), cyaw=.25*ly*lu)
    th = np.radians(36); up = np.array([.12, -np.cos(th), np.sin(th)]); kx = np.array([-1, -.12, 0]); O = chest_path(c, F, np.array([.050, -.35, 1.125]), .8)+noise(F, 9, .003, 1, 4, 3); Rt = mm(frames(kx, up, F), rotvec(noise(F, 10, 1.2, 1, 4, 3))); g = G["tablets"]; c["arm_l"] = dict(hand_from(g, Rt, O), pole=np.array([.5, .3, -1.]), free=35, shrug=.6*b); c["fing_l"] = g["fing"]
    m, down = writing(F, [(2.75, 5.35, (.030, .118), (.098, .118)), (7.45, 8.6, (.030, .104), (.098, .104)), (8.85, 9.75, (.030, .090), (.070, .090))], 3); up_ = keys(F, [(0, 1), (2.1, 1), (2.65, 0), (5.45, 0), (5.9, 1), (6.95, 1), (7.35, 0), (9.8, 0)]); lift = np.where(True, up_, 0)*.035
    slope = np.sin(np.radians(9)); pg = np.stack([m[:, 0]+.012*up_, m[:, 1]-.010*up_, .0032+m[:, 2]+slope*m[:, 0]+lift], 1); q = on_page(Rt, O, pg); gs = G["stylus"]; fd = page_dir(Rt, np.array([-.62, .50, -.60])); nd = page_dir(Rt, np.array([-.70, -.55, -.35])); c["arm_r"] = dict(p=q, pt=tip(gs, -.034), R=mm(hand_R("r", fd, nd), rotvec(noise(F, 11, 1.5, 2, 9, 3))), pole=np.array([-.6, .4, -1.]), free=40, shrug=.6*b); c["fing_r"] = gs["fing"]+noise(F, 12, 2.2, 6, 24, 25).reshape(F, 5, 5)*np.array([[1, 1, 1, 0, 0]]*3+[[0]*5]*2)*down[:, None, None]
    return c, F, True, dict(holds=[holding("tablets", g), holding("stylus", gs)])
# ---------------------------------------------------------------- dough
def knead(F=270):
    """the heels of both hands push the dough away with the weight of the body, the fingers fold it back; every third time it is turned"""
    f = np.arange(F)/FPS; top = .85; n = 6; per = F/FPS/n; u = f/per; ph = u % 1; i = np.floor(u).astype(int) % n; feet = stance((.13, -.10, 10), (-.13, .07, -16)); push = keys(F, [(k*per+a*per, v) for k in range(n) for a, v in ((0, 0), (.12, .10), (.48, 1), (.58, 1))]); press = keys(F, [(k*per+a*per, v) for k in range(n) for a, v in ((0, 0), (.16, .35), (.36, 1), (.56, .8), (.72, 0))]); fold = keys(F, [(k*per+a*per, v) for k in range(n) for a, v in ((0, .55), (.14, 0), (.56, 0), (.78, 1), (.93, .75))])
    turn = keys(F, [(k*per+a*per, v) for k in (2, 5) for a, v in ((.60, 0), (.80, 1), (.98, 0))]); c, b = standing(F, 69, .5, 3, feet=feet, lean=21+10*lag(push, .06), back=.060-.040*lag(push, .06), cyaw=2*np.sin(2*np.pi*f/F*FPS*2), look=(3*np.sin(2*np.pi*f/F*FPS), 33-4*push, 1), still=.7, bend=.985); c["arm_l"] = ARM0("l"); gl = {k: G["flat_"+k] for k in "lr"}
    for k in "lr":
        sg = SG[k]; amp = 1. if k == "r" else .92; lagk = soft(push, 1.) if k == "r" else lag(push, .06); y = -.365-.105*amp*lagk+.012*fold; x = sg*(.052+.022*lagk-.020*fold)+turn*(.045 if k == "l" else -.012); z = top+.056-.026*press+.034*fold+.012*np.sin(np.pi*np.clip((ph-.58)/.42, 0, 1))+turn*.012; pit = -8-10*press+34*fold; fv = np.stack([-.10*sg*np.ones(F)+.05*sg*fold-.10*sg*turn, -np.cos(np.radians(pit)), -np.sin(np.radians(pit))], 1); nv = np.stack([-.10*sg-.42*sg*fold, np.sin(np.radians(pit))*1., -np.cos(np.radians(pit))], 1)
        c["arm_"+k] = dict(p=np.stack([x, y, z], 1), pt=H[ix["hand_"+k]]*.35+PALM[k]*.65, R=soft(hand_R(k, fv, nv), 1.), pole=np.array([.75*sg, .4, -1.]), free=35, shrug=1.5*press); curl = np.clip(.18+.12*press+.72*fold, 0, 1)[:, None, None]; c["fing_"+k] = gl[k]["fing"]*(1-curl)+fingers((14, 12, 14, 6, 0), bend(58, 54, 28), bend(62, 58, 30), bend(66, 58, 30), bend(66, 54, 28))*curl
    for k in "lr": u_, _, v_ = np.linalg.svd(c["arm_"+k]["R"]); c["arm_"+k]["R"] = u_@v_
    return c, F, True, dict(rests=[table(top, .30)], works_on=[spot("dough", (0, -.47, top), size=[.26, .06, .24])])
# ---------------------------------------------------------------- wiping
def wipe(F=300):
    """long overlapping strokes with a folded cloth, a few small rubs on one spot, a look along the surface"""
    f = np.arange(F)/FPS; top = 1.0; feet = stance((.14, -.08, 12), (-.13, .03, -14)); P = [(0, -.42, -.44), (.9, -.02, -.47), (1.75, -.40, -.50), (2.65, .02, -.52), (3.55, -.36, -.56), (4.5, -.02, -.56), (5.2, -.10, -.50), (5.5, -.16, -.47), (5.8, -.09, -.46), (6.1, -.15, -.49), (6.4, -.08, -.50), (6.75, -.14, -.46), (7.6, -.34, -.50), (8.5, -.04, -.43), (9.3, -.38, -.40)]; xy = keys(F, [(a, (x, y)) for a, x, y in P], True, "cs"); v = np.gradient(xy, axis=0)*30; rub = keys(F, [(0, 0), (5.0, 0), (5.4, 1), (6.7, 1), (7.3, 0)])
    c, b = standing(F, 71, soft(.42+.55*(xy[:, 0]+.18), 3), 3, feet=feet, lean=15+30*(-xy[:, 1]-.44)+10*np.clip(xy[:, 0]+.15, 0, 1), back=.03, cyaw=18*(xy[:, 0]+.16), croll=-4*rub, look=(soft(20*(xy[:, 0]+.10), 4), 24-10*(-xy[:, 1]-.48)*4*.3, 2), still=.8); g = G["cloth"]; ang = np.degrees(np.arctan2(0, 1))-18+60*(xy[:, 0]+.18)*.5+soft(v[:, 0], 3)*5; kx = np.stack([np.sin(np.radians(ang)), -np.cos(np.radians(ang)), 0*f], 1); Ro = frames(kx, np.array([0, 0, 1.]), F); po = np.c_[xy, np.full(F, top+.0135)]; c["arm_r"] = dict(hand_from(g, Ro, po), pole=np.array([-.9, .4, -.8]), free=40, shrug=.8*b+2*rub); c["fing_r"] = g["fing"]+noise(F, 712, 1.2, 1, 5, 25).reshape(F, 5, 5)*np.array([1, 0, 0, 0, 0])
    c["arm_l"] = dict(p=np.array([.27, -.385, top+.0045]), pt=G["flat_l"]["p"], R=hand_R("l", np.array([-.35, -1, 0]), np.array([0, 0, -1.])), pole=np.array([.9, .4, -.8]), free=45, shrug=.8*b+1); c["fing_l"] = G["flat_l"]["fing"]
    return c, F, True, dict(rests=[table(top, .30, kind="surface")], holds=[holding("cloth", g)])
CL = dict(sweep=sweep, table_work=table_work, stir=stir, tally=tally, knead=knead, wipe=wipe)
if __name__ == "__main__": run(CL, sys.argv[1:])
