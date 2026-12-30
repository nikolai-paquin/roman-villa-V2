"""The dinner party and the night: sit_drink, recline_drink, sit_clap, serve, play_lyre, play_pipes, light, peer. 31_dinner.py [name ...]"""
import importlib; from poses import *; from grips import *
GD = importlib.import_module("30_garden"); HV = GD.HV; SH_ = importlib.import_module("24_sit_hands"); CH = importlib.import_module("25_couch_hands"); RC = CH.RC; G = load(); FM = HV.FM
sec, V3, softR, ortho, over, body, stance, on, still_hand, hang, seq, cross, give, glide, held_at, path_note = (getattr(HV, n) for n in "sec V3 softR ortho over body stance on still_hand hang seq cross give glide held_at path_note".split())
sys.path[:0] = [os.path.join(HERE, "../house"), os.path.join(HERE, "../proof")]; import held
bl = lambda q: V3(q[0], -q[2], q[1])          # a point as in held.py -> the thing's own Blender axes
ARM_MAX = .480; CL = {}; TRY = bool(os.environ.get("TRY"))
def clip(f): CL[f.__name__] = f; return f
def limbs(q): return (q["twist"]/70)**2+np.maximum(np.abs(q["twist"])-80, 0)**2*.02+(q["flex"]/40)**2+np.maximum(np.abs(q["flex"])-50, 0)**2*.02+(q["dev"]/20)**2+np.maximum(np.abs(q["dev"])-22, 0)**2*.02+np.maximum(.012-q["gap"], 0)**2*3e3+np.minimum(q["over"]*200, 9)**2
# ---------------------------------------------------------------- the cup
RIM_R, RIM_Z = .0655, .0612
def cup_way(F, rest, lips, w, tip_, mid, turn=0., pit=0.):
    """the cup's foot from its resting place to the lips: rest, lips (F,3), w 0..1, tip_: degrees it is tipped towards him, mid: extra way between. turn: where he looks (his mouth is that way round), pit: lean of the whole cup sideways"""
    Rt = mm(mm(rot(Z, turn), rot(X, -np.asarray(tip_, float))), rot(Y, pit)); near = V3(0, RIM_R, RIM_Z); at = lips-mv(Rt, near); return Rt, rest*(1-w)[:, None]+at*w[:, None]+mid
_g = G["wine"]; _o = nrm(-HB["r"]["n"]*.667+HB["r"]["a"]*.747); OUT0 = float(np.degrees(np.arctan2(*(_g["R"].T@_o)[[1, 0]])))      # which way round the cup the hand sits, in the cup's own axes
def cup_hand(c, F, Rt, po, side, pole, free=35, shrug=0., k="r"):
    """right hand under and round the bowl. side: which way from the cup's middle the hand lies, degrees in the room (180 = to his right, 270 = ahead of the cup)"""
    side = np.broadcast_to(np.asarray(side, float), (F,)); y0 = np.degrees(np.arctan2(Rt[:, 1, 0], Rt[:, 0, 0])); Ro = mm(Rt, rot(Z, side-y0-OUT0)); h = on(k, _g, Ro, po, F); give(c, k, h, pole, free, shrug); return Ro
def cup_sides(c, F, Rt, po, fs, poles, sides=range(120, 271, 15)):
    """trying it out: how much each way of holding hurts"""
    for f in fs:
        for p in poles: o = []; [(cup_hand(cc := dict(c), F, Rt, po, a, V3(*p)), o.append((a, solve(dict(cc, loop=True), F)[2]["arm_r"]))) for a in sides]; print("   ", f, p, " ".join("%d:%.0f(%.0f %.0f %.0f|%.0f)" % (a, min(limbs(d)[f], 99), d["twist"][f], d["flex"][f], d["dev"][f], d["gap"][f]*1e3) for a, d in o))
@clip
def sit_drink(F=270):
    """the cup stands on the right thigh with the hand round it; once it is lifted, he drinks two swallows and lets it down again"""
    f = sec(F); u = lambda pts, kind="pc": keys(F, pts, True, kind); w = soft(u([(0, 0), (2.55, 0), (3.95, 1), (5.45, 1), (6.95, 0)], "mj"), 1.5); tp = soft(u([(0, 0), (3.2, 2), (3.95, 12), (4.45, 34), (4.9, 40), (5.25, 34), (5.7, 6), (6.4, 0)]), 2); lk = soft(u([(0, 7), (1.4, 12), (2.6, 4), (3.6, 0), (5.4, 0), (6.6, -13), (8.0, -11)], "mj"), 2)
    c, b = SH_.seat(F, 161, 3, 3.5-3.*w, (lk, 3+3.*bump_at(F, 3.2, 1, .45)-(.22*tp-2)*w), .4, .8); c = SH_.resting(c, F, "l", b, .60, 8.); R, t, _ = solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F); mouth = bone_path(R, t, "head", MOUTH); hd = mm(R[:, ix["head"]], np.tile(I3, (F, 1, 1))); fw = mv(hd, -Y); lips = mouth+fw*.003+V3(0, 0, -.006)
    th = bone_path(R, t, "thigh_r", surf("thigh_r", .62, -Y, .0)); rest = th+V3(.010, -.012, .036); yaw = np.degrees(np.arctan2(fw[:, 0], -fw[:, 1])); Rt, po = cup_way(F, rest, lips, w, tp, V3(.015, -.105, .02)*(4*w*(1-w))[:, None], yaw*w, -2*(1-w))
    c["arm_r"] = ARM0("r"); TRY and cup_sides(c, F, Rt, po, (0, 95, 120, 140), ((-.85, .25, -.9), (-.9, -.1, -.5))); cup_hand(c, F, Rt, po, 180-14*w, nrm(lerp(V3(-.85, .25, -.9), V3(-.95, .02, -.62), w)), shrug=.8*b+2.5*w); return c, F, True, dict(rests=[STOOL], holds=[holding("cup", G["wine"])], moments=dict(lift=2.6, drink=[4.05, 5.35], down=6.9))
@clip
def sit_clap(F=90):
    """polite applause: the fingers of the right hand on the left palm, eight times, not all alike"""
    f = sec(F); T = F/FPS; n = 8; per = T/n; hit = [(.26+i*per) % T for i in range(n)]; size = [1., .86, .95, .80, 1.04, .84, .97, .78]; ph = ((f[:, None]-np.array(hit)[None]+per/2) % T)-per/2; i_ = np.abs(ph).argmin(1); x = ph[np.arange(F), i_]/per; op = np.where(x < 0, np.abs(2*x)**1.7, 1-(1-np.clip(2*x, 0, 1))**2.2)*np.array(size)[i_]; op = soft(op, .55); sw = np.sin(2*np.pi*f/T)
    c, b = SH_.seat(F, 163, 1, 4.5+.6*sw, (6+3*sw, 1+1.2*(1-op)), 0., .7); nod = -.6*(1-op); c["Rh"] = mm(c["Rh"], eul(0, nod, 0)); M = chest_path(c, F, V3(.045, -.335, .905), .9)+np.stack([.004*sw, 0*sw, .006*np.cos(2*np.pi*f/T)], 1)
    n_l = nrm(V3(-.72, .10, .68)); f_l = nrm(V3(-.32, -.90, .30)); Rl = mm(np.tile(hand_R("l", f_l, n_l)[0], (F, 1, 1)), rot(V3(0, 1, 0), 0*op)); nl = nrm(n_l-f_l*(n_l@f_l)); f_r = nrm(V3(.64, -.66, .30)); Rr0 = hand_R("r", f_r, -nl)[0]; ax_ = nrm(np.cross(nl, V3(0, 0, 1.))); 
    Rr = mm(rot(V3(0, 1, 0), 9*op), np.tile(Rr0, (F, 1, 1))); Lp = HB["l"]["B"]@V3(.022, .004, .0005); Rp_ = HB["r"]["B"]@V3(.034, .002, .0005); pl = M-nl*.004*op[:, None]; pr = M+nl*(.0015+.092*op)[:, None]+V3(-.010, 0, .034)*op[:, None]
    FL_ = fingers((-6, -4, -4), bend(9, 9, 6), bend(10, 10, 6), bend(11, 11, 7), bend(13, 13, 8)); FR_ = fingers((-4, -4, -4), bend(6, 8, 5), bend(7, 9, 5), bend(8, 9, 6), bend(10, 11, 7)); c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); mk = lambda k, R_, p, q, fg: dict(W=p-mv(R_, PALM[k]+q-H[ix["hand_"+k]]), R=R_, fing=fg)
    give(c, "l", mk("l", Rl, pl, Lp, fr(FL_, F, (5, 5))+2*op[:, None, None]*FM), (.75, .3, -1.), 30, .8*b); give(c, "r", mk("r", Rr, pr, Rp_, fr(FR_, F, (5, 5))+4*op[:, None, None]*FM), (-.8, .3, -1.), 30, .8*b); return c, F, True, dict(rests=[STOOL], moments=dict(clap=[round(q, 2) for q in sorted(hit)]))
@clip
def recline_drink(F=270):
    """the cup rests on the upper thigh; it is raised to the company at eye height, comes back to the lips, and goes down again"""
    f = sec(F); u = lambda pts, kind="pc": keys(F, pts, True, kind); up = soft(u([(0, 0), (1.5, 0), (2.75, 1), (3.75, 1), (4.75, 0)], "mj"), 1.5); w = soft(u([(0, 0), (3.7, 0), (4.85, 1), (6.05, 1), (7.5, 0)], "mj"), 1.5); tp = soft(u([(0, 0), (3.9, 0), (4.8, 10), (5.25, 32), (5.6, 38), (5.9, 32), (6.35, 6), (7.0, 0)]), 2); lk = soft(u([(0, [-8, 2]), (1.2, [-4, 2]), (2.5, [8, -2]), (3.7, [6, -2]), (4.6, [0, 2]), (6.0, [0, -3]), (7.2, [14, 1]), (8.3, [4, 2])], "mj"), 2)
    c, b = CH.lying(F, 165, (lk[:, 0], lk[:, 1]), .3*up, 1.5*up-1.*w); RC.left_elbow(c, F, b, np.array([.48, -.139, .726])); c["fing_l"] = CH.HANG+noise(F, 166, 2.5, 1, 4, 25).reshape(F, 5, 5)*FM; R, t, _ = solve(dict(c, arm_r=ARM0("r")), F); mouth = bone_path(R, t, "head", MOUTH); H_ = R[:, ix["head"]]; fw = mv(H_, -Y); yaw = np.degrees(np.arctan2(fw[:, 0], -fw[:, 1])); lips = mouth+fw*.003+mv(H_, V3(0, 0, -.006)); roll_ = 6.*w
    th = bone_path(R, t, "thigh_r", surf("thigh_r", .46, nrm(V3(-.95, -.30, 0)))); print("   thigh", th[0].round(3)); rest = th+V3(.165, -.245, .030); Rt, po = cup_way(F, rest, lips, w, tp, V3(-.02, -.05, .0)*(4*w*(1-w))[:, None], yaw*w, roll_); toast = V3(.075, -.365, 1.150); po = po+(toast-rest)*up[:, None]+V3(-.03, -.09, -.04)*(4*up*(1-up)*(f < 3.2))[:, None]
    c["arm_r"] = ARM0("r"); TRY and cup_sides(c, F, Rt, po, (0, 60, 95, 160), ((-.7, .30, -.8), (-.7, .9, .1)), range(60, 196, 15)); cup_hand(c, F, Rt, po, 150+54*up+32*w, V3(-.7, .30, -.8), free=45, shrug=.8*b+3*w+4*up); return c, F, True, dict(rests=couch_meta(), holds=[holding("cup", G["wine"])], moments=dict(toast=[2.75, 3.75], drink=[4.9, 6.0])), None, None, ""
# ---------------------------------------------------------------- serving wine
@clip
def serve(F=210):
    """jug in the right hand, the left under it; bends a little, lets the wine run into the cup, turns the lip up with a small twist, straightens and waits"""
    f = sec(F); u = lambda pts, kind="pc": keys(F, pts, True, kind); st = soft(u([(0, 0), (.35, 0), (1.85, 1), (4.25, 1), (6.0, 0)], "mj"), 1.5); tl = soft(u([(0, 7), (.5, 7), (1.35, 36), (1.95, 64), (3.2, 72), (4.05, 79), (4.60, 60), (5.25, 34), (6.0, 7)]), 1.5); LIP = bl(held.JUG_LIP)
    c, b = body(F, 171, .46+.08*st, stance((.130, -.045, 14), (-.125, .045, -16)), lean=3+27*st, share=.45, sag=.066*st, yaw=-5*st, cyaw=-9*st, back=.040*st, roll=-.5*st, look=(11*st-2, 5+18*st, 0), still=.7, breaths=2, bend=.990)
    Ro = eul(-4*(1-st)+7*bump_at(F, 4.40, 1, .16), tl, 0*st); lip = V3(0, -.500, .765); held_ = chest_path(c, F, V3(-.030, -.285, 1.075), 1.); MID = bl(held.JUG_O)+V3(0, 0, .10); w = soft(u([(0, 0), (.45, 0), (1.95, 1), (4.25, 1), (5.75, 0)], "mj"), 1.5)[:, None]; m1 = lip+mv(Ro, MID-LIP); po = (held_+mv(eul(-4, 7, 0), MID))*(1-w)+m1*w-mv(Ro, MID)
    pole, pl = V3(-1., .35, -.45), V3(.8, .5, -.9); po0 = po; nudge = np.zeros((F, 3)); ang = -60+7*st
    def left(cc): return on("l", G["jug_u"], mm(Ro, rot(Z, ang)), po+mv(Ro, bl(held.JUG_O)), F)
    for it in range(7):       # where the left arm would have to be longer than it is, the jug comes a little to him
        po = po0+nudge; c["arm_r"] = ARM0("r"); give(c, "l", left(c), pl, 30, .8*b+4*st); R, t, D = solve(dict(c, loop=True), F); P, _ = s.fk(R, t); d = D["arm_l"]; i = ix["hand_l"]; at = P[:, i]+mv(R[:, i], d["pt"]-H[i]); el = P[:, ix["upperarm_l"]]-c["arm_l"]["p"]; far = np.linalg.norm(el, axis=1)
        TRY and print("   round", it, "miss", (np.linalg.norm(at-d["target"], axis=1).max()*1e3).round(1), "elbow", d["elbow"].min().round(0)); nudge = nudge+soft(nrm(el)*np.maximum(far-ARM_MAX, 0)[:, None], 3.)*1.2
    print("   the jug comes nearer by up to %.0f mm, while the wine runs %.0f mm" % (np.linalg.norm(nudge, axis=1).max()*1e3, np.linalg.norm(nudge[58:128], axis=1).max()*1e3))
    g = G["jug"]; c["arm_r"] = dict(pole=pole, free=45); g = best_roll(c, F, "r", g, Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=pole, free=45, shrug=.8*b+2*st); c["fing_r"] = g["fing"]
    p = at_lip(Ro, po, LIP); d = mv(Ro, nrm(V3(0, -.55, .35))); run_ = [1.95, 4.25]; fs = [int(round(a*FPS)) for a in np.arange(run_[0], run_[1]+.01, .23)]; m = slice(int(run_[0]*FPS), int(run_[1]*FPS))
    return c, F, True, dict(works_on=[spot("cup", (0, -.50, .70), top=.70, note="middle of its rim")], holds=[holding("jug", g, second="left")], pours_from=dict(at=rnd(axg(p[m].mean(0))), towards=[0, -1, 0], path=[[round(k/FPS, 2)]+rnd(axg(p[k])) for k in fs], note="the lip of the jug; path: second, place"), moments=dict(pour=run_, note="wine leaves the lip between these seconds"))
def at_lip(R, po, L): return po+mv(R, L)
# ---------------------------------------------------------------- the music
def beats(F, at, sig, amp=1.):
    """a short push at each of these seconds, going round with the loop"""
    f = sec(F); T = F/FPS; o = np.zeros(F); at = np.asarray(at, float); amp = np.broadcast_to(amp, at.shape)
    for a, m in zip(at, amp): d = (f-a+T/2) % T-T/2; o += m*np.exp(-.5*(d/sig)**2)
    return o
def tapping(F, x, y, yaw, up):
    """a foot whose heel stays on the ground while the toes beat time; up: degrees"""
    q = foot(x, y, yaw, 0., -up); heel = V3(0, .045, .009-FOOT_Z); d = mv(mm(rot(Z, np.full(F, float(yaw))), rot(X, -up)), heel)-mv(rot(Z, np.full(F, float(yaw))), heel); return dict(q, p=q["p"]-d)
@clip
def play_pipes(F=240):
    """the double pipes: a drone in the left hand, the tune in the right, the toes of the right foot beating time; he breathes with the shoulders"""
    f = sec(F); T = F/FPS; w_ = 2*np.pi/T; bt = np.arange(0, T, .5); br = [1.95, 5.95]; suck = beats(F, br, .16); sw = np.sin(w_*f+.4); s2 = np.sin(2*w_*f+1.1); tap = soft(np.maximum(0, np.sin(2*np.pi*(f/.5-.32)))**.8*13., 1.); dip = beats(F, bt+.03, .07)
    c, b = body(F, 181, .74+.03*sw, stance((.105, -.030, 14), (-.130, -.075, -18)), lean=1.-3.2*suck+1.0*s2, share=.3, yaw=2*sw, cyaw=3.5*sw, roll=1.6*sw, hike=-5, look=(2+3*sw, 2.-1.5*suck+1.4*dip+1.2*s2, 1.5*sw), still=.6, breaths=2, bend=.9945-.002*dip); c["foot_r"] = tapping(F, -.130, -.075, -18., tap)
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); R, t, _ = solve(c, F); H_ = R[:, ix["head"]]; mouth = bone_path(R, t, "head", MOUTH+V3(0, .002, -.004)); down = 38.; wide = 12.; tunes = dict(r=(191, [(0, 1, 0, 1), (1, 1, 0, 1), (0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 1), (0, 1, 0, 0), (1, 0, 1, 1), (0, 0, 1, 1)]), l=(193, [(0, 0, 0, 1), (0, 1, 0, 1), (0, 0, 0, 0), (0, 0, 1, 1)])); Rs, ps = {}, {}
    for k in "lr":
        x = SG[k]; a, d_ = np.radians(wide*x), np.radians(down); u = nrm(V3(np.sin(a)*np.cos(d_), -np.cos(a)*np.cos(d_), -np.sin(d_))); n = nrm(Z-u*(Z@u)); Y_ = -n; R0 = np.stack([np.cross(Y_, -u), Y_, -u], 1); Ro = mm(H_, np.tile(R0, (F, 1, 1))); po = mouth+mv(H_, V3(.0065*x, 0, 0))+mv(Ro, V3(0, 0, -(held.PIPE[0]-.006))); Rs[k], ps[k] = Ro, po; g = G["pipe_"+k]; pole = V3(.85*x, .25, -.75)
        g = best_roll(c, F, k, g, Ro, po, step=5, span=20) if TRY else g; seed, notes = tunes[k]; rng = np.random.default_rng(seed); step = .25 if k == "r" else .5; N = int(T/step); seq_ = [notes[rng.integers(len(notes))] for _ in range(N)]; idx = (f/step).astype(int) % N; lift = soft(np.array(seq_, float)[idx], 1.1); fg = fr(g["fing"], F, (5, 5)).copy(); fg[:, 1:, 0] -= 15*lift*np.array([1, .95, .9, .85]); fg[:, 1:, 1] -= 7*lift
        c["arm_"+k] = dict(hand_from(g, Ro, po), pole=pole, free=30, shrug=2.6*b+5*suck, prot=0.); c["fing_"+k] = fg
    return c, F, True, dict(holds=[holding("pipe_"+k, G["pipe_"+k], second=None) if False else holding("pipe_"+k, G["pipe_"+k]) for k in "rl"], moments=dict(beats=[round(q, 2) for q in bt], breaths=br, note="the toes come down on every beat; at breaths he draws air, the sound stops for a moment"))
STOOL46 = dict(STOOL, at=[0, .4375, 0], top=.46)
@clip
def play_lyre(F=240):
    """the lyre stands on the left thigh, turned half to the player's right, the left hand behind the strings and through the red strap; the right strikes outwards with the plectrum, then picks single strings"""
    f = sec(F); T = F/FPS; w_ = 2*np.pi/T; u = lambda pts, kind="pc": keys(F, pts, True, kind); sw = np.sin(w_*f-.5); s2 = np.sin(2*w_*f+.6); up_ = u([(0, 0), (4.5, 0), (5.4, 1), (6.6, 1), (7.6, 0)], "mj"); hit = np.array([.40, .80, 1.20, 2.05, 2.45, 2.85, 3.50, 7.25]); power = np.array([1., -.6, .85, 1.1, -.6, .9, .75, .8]); pick = np.array([4.20, 4.55, 4.90, 5.45, 5.80, 6.15, 6.50]); which = [1, 3, 4, 2, 5, 3, 4]
    c, b = seated(F, 183, 2, 4.5+1.2*s2, (13+4*sw-13*up_, 11+1.8*s2-15*up_), .6, 1.8*sw); c["Rc"] = mm(rot(Z, 4+3.*sw), c["Rc"]); c["pel"] = c["pel"]+V3(0, 0, calibrate_seat(c, F, top=.46)); R, t, _ = solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F)
    base = bone_path(R, t, "thigh_l", surf("thigh_l", .60, -Y, .0)); base = base+V3(.036, -.012, .016); d = mm(c["Rc"], np.tile(c["Rc"].mean(0).T, (F, 1, 1))); up = nrm(mix(np.tile(I3, (F, 1, 1)), ortho(d), .75)@nrm(V3(.155, .055, 1.))); Ro = frames(np.tile(rot(Z, -42.)[0]@X, (F, 1)), up); print("   lyre foot", base[0].round(3), "top", (base+Ro[:, :, 2]*.61)[0].round(3)); at = lambda q: base+mv(Ro, np.asarray(q, float))
    # right hand: strokes across all strings, back in a bow; then single strings
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); y = .222; zs = held.lyre_string(3, y)[2]; P_ = []
    ev = sorted([(a, "hit", p) for a, p in zip(hit, power)]+[(a, "pick", i) for a, i in zip(pick, which)])
    for a, kind, p in ev:
        if kind == "hit": q = np.sign(p); m = abs(p); P_ += [(a-.16, (-q*(.064+.012*m), y+.010*q, zs+.024)), (a-.055, (-q*.056, y+.004*q, zs+.002)), (a, (0, y, zs-.0005)), (a+.055, (q*.056, y-.004*q, zs+.002)), (a+.15, (q*(.070+.014*m), y-.010*q, zs+.028))]
        else: x = held.lyre_string(p, y)[0]; P_ += [(a-.10, (x-.010, y+.004, zs+.012)), (a, (x, y, zs-.0005)), (a+.09, (x+.011, y-.002, zs+.011))]
    P_ = [(q[0] % T, q[1]) for q in P_]; P_.sort(key=lambda q: q[0]); tp = soft(keys(F, [(q[0], np.array(q[1])) for q in P_], True, "pc"), .7); acr = tp[:, 0]
    tipw = at(np.zeros(3))+mv(Ro, np.stack([tp[:, 0], -tp[:, 2], tp[:, 1]], 1)); ax_ = nrm(V3(-.52, -.66, -.34)); Rq = frames(np.tile(X, (F, 1)), mv(Ro, mv(rot(Z, -soft(acr, 2.5)*130), np.tile(ax_, (F, 1))))); po = tipw+Rq[:, :, 2]*.046
    pole = V3(-.85, .25, -.80); c["arm_r"] = dict(pole=pole, free=35); g = best_roll(c, F, "r", G["plectrum"], Rq, po); c["arm_r"] = dict(hand_from(g, Rq, po), pole=pole, free=35, shrug=.8*b); c["fing_r"] = g["fing"]
    # left hand: behind the strings, fingers up, the pads on the strings
    FN = fingers((-10, 2, 6, -4, 0), bend(34, 30, 14), bend(36, 32, 15), bend(38, 32, 15), bend(40, 32, 15)); rng = np.random.default_rng(7); fg = fr(FN, F, (5, 5)).copy()
    for j in range(4): ts = np.sort(np.r_[rng.uniform(0, T, 5), np.array(pick)[[(j+q) % 7 for q in (0, 3)]]]); q = beats(F, ts, .075); r = beats(F, np.asarray(hit)[[(j*2+q_) % 8 for q_ in (0, 2, 5)]]+.03, .16); fg[:, 1+j, 0] += 9*q-10*r; fg[:, 1+j, 1] += 8*q-6*r
    c3, n3, a3 = pad_of("l", FN, "middle"); c4, _, _ = pad_of("l", FN, "ring"); pt = (c3+c4)/2; ys = float(os.environ.get('YS', .45)); goal = at(V3(-.004, -(held.lyre_string(3, ys)[2]-.004), ys)); pl = V3(.95, float(os.environ.get('PY', .35)), float(os.environ.get('PZ', -.75)))
    def left(tw, fl, ro): n = V3(-np.sin(np.radians(ro)), -np.cos(np.radians(ro)), 0); fd = mv(rot(n, -tw), Z)[0]; fd = mv(rot(np.cross(n, Z), fl), fd)[0]; Rl = mm(Ro, np.tile(hand_R("l", fd, nrm(n-fd*(n@fd)))[0], (F, 1, 1))); return dict(W=goal-mv(Rl, pt-H[ix["hand_l"]]), R=Rl, fing=fg)
    best = None
    for tw in range(-15, 31, 15):
        for fl in range(-30, 16, 15):
            for ro in range(-30, 61, 15):
                h = left(tw, fl, ro); q = [0, 60, 120, 180]; few = {n: ({m: (v[q] if isinstance(v, np.ndarray) and v.ndim and len(v) == F else v) for m, v in x.items()} if isinstance(x, dict) else x[q] if isinstance(x, np.ndarray) and x.ndim and len(x) == F else x) for n, x in dict(c, loop=False).items()}; few.pop("fing_l", 0); few.pop("fing_r", 0); D = solve(give(few, "l", dict(W=h["W"][q], R=h["R"][q], fing=EASY), pl, 35), 4)[2]["arm_l"]; e = limbs(D).mean()+(tw/40)**2+(fl/40)**2+(ro/60)**2
                if best is None or e < best[0]: best = (e, tw, fl, ro, D["twist"][0], D["flex"][0], D["dev"][0])
    print("   left hand: comfort %.2f, leaning %d, tipped %d, turned %d; twist %.0f bend %.0f sideways %.0f" % best); h = left(*best[1:4]); W = h["W"]; give(c, "l", h, pl, 35, .8*b)
    P, _ = s.fk(R, t); hd = P[:, ix["head"]]; hv_ = skin(R, t, np.array([0, 33, 180])); hm = s.body[:, 2] > 1.50 if hasattr(s, "body") else None; arm_ = [(x, yy, z) for x in (-.142, -.120, -.112, -.129) for yy, z in ((.365, .0165), (.485, .0135), (.555, .012), (.608, .0085))]
    for j, f0 in enumerate((0, 33, 180)): q = base[f0]+(Ro[f0]@np.array([[x, -z, yy] for x, yy, z in arm_]).T).T; dd = np.linalg.norm(hv_[j][hm][:, None]-q[None], axis=2); print("   lyre to head %d: %.0f mm" % (f0, dd.min()*1e3), end="")
    print()
    loc = lambda q: mv(tr(Ro), q-base); wr = loc(W); print("   left wrist in the lyre's axes", wr[0].round(3), "fingertips behind the strings at y %.3f" % ys)
    way = path_note("lyre", Ro, base, True); way["seconds"].append(round(T, 4)); way["at"].append(way["at"][0]); way["quaternion"].append(way["quaternion"][0])      # the last point is the first again, so nothing stops at the seam
    return c, F, True, dict(rests=[STOOL46], holds=[holding("plectrum", g)], moves=[way], moments=dict(strokes=[round(float(q), 2) for q in hit], picks=[round(float(q), 2) for q in pick], looks_up=[5.4, 6.6], note="strokes: over all seven strings with the plectrum; picks: one string"))
# ---------------------------------------------------------------- the lamps
TIP = V3(0, 0, held.TAPER); WICK = V3(0, -.420, 1.410)
@clip
def light(F=150):
    """a burning taper to the wick of a lamp on its stand, the left hand round the flame; it catches, he lets it grow, takes both hands back"""
    f = sec(F); u = lambda pts, kind="pc": keys(F, pts, True, kind); w = soft(u([(0, 0), (.35, 0), (1.55, 1), (2.75, 1), (3.35, .55), (4.35, 0)], "mj"), 1.4); wl = soft(u([(0, 0), (.45, 0), (1.45, 1), (3.35, 1), (4.45, 0)], "mj"), 1.4)
    c, b = body(F, 173, .50+.10*w, stance((.125, -.070, 14), (-.120, .040, -16)), lean=1+2*w, share=.4, yaw=1, cyaw=5*w, back=.030*w, look=(2-2*w, 3+0*w-2*bump_at(F, 3.4, 1, .4), 3*w), still=.7, breaths=1, bend=.994)
    home = chest_path(c, F, V3(-.045, -.375, 1.270), .8); touch = V3(-.002, .004, .005)+WICK+np.stack([.0025*np.sin(2*np.pi*f*1.6), 0*f, .0015*np.sin(2*np.pi*f*2.2)], 1); tipw = home*(1-w)[:, None]+touch*w[:, None]+V3(-.01, .02, .035)*(4*w*(1-w))[:, None]; d0, d1 = nrm(V3(.22, -.40, .85)), nrm(V3(.30, -.62, .66)); dr = nrm(d0*(1-w)[:, None]+d1*w[:, None]); Ro = frames(np.tile(V3(1, 0, 0), (F, 1)), dr); po = tipw-mv(Ro, TIP)
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); pole = V3(-.75, .35, -.9); c["arm_r"] = dict(pole=pole, free=45); g = best_roll(c, F, "r", G["taper"], Ro, po); c["arm_r"] = dict(hand_from(g, Ro, po), pole=pole, free=45, shrug=.8*b+3*w); c["fing_r"] = g["fing"]
    CUPPED = fingers((-6, 4, 6, 4, 0), bend(20, 22, 12), bend(22, 24, 13), bend(24, 26, 14), bend(28, 28, 15)); R0, R1 = hand_R("l", V3(-.34, -.80, .50), V3(-.90, .38, -.10))[0], hand_R("l", V3(-.34, -.66, .66), V3(-.90, .28, -.14))[0]; Rl = mix(np.tile(R0, (F, 1, 1)), np.tile(R1, (F, 1, 1)), wl); pt = PALM["l"]+HB["l"]["B"]@V3(.045, 0, .0)
    flame = tipw+V3(0, 0, .012); keep = V3(.066, .014, .000); lamp_ = WICK+V3(.074, .012, .004); p = (flame+keep)*(1-wl)[:, None]+lamp_*wl[:, None]; p = soft(p, 2.); give(c, "l", dict(W=p-mv(Rl, pt-H[ix["hand_l"]]), R=Rl, fing=fr(CUPPED, F, (5, 5))+noise(F, 174, 1.5, 1, 3, 25).reshape(F, 5, 5)*FM), (.60, .35, -1.), 25, .8*b+3*wl)
    return c, F, True, dict(works_on=[dict(kind="lamp", at=rnd(axg(WICK)), top=1.41, note="the wick")], holds=[holding("taper", g)], moments=dict(touches=1.60, catches=2.15, leaves=2.80, tip=rnd([0, held.TAPER, 0]), note="tip: the end of the taper's wick in the taper's own axes, where its flame sits"))
@clip
def peer(F=151):
    """from lantern: up with it to the height of the shoulder, away from the eyes; he leans over beside the light to see who is there, holds that, lets it sink"""
    f = sec(F); T = f[-1]; A = grab("lantern"); u = lambda pts: keys(F, pts, False, "mj"); w = soft(u([(0, 0), (.20, 0), (1.45, 1), (3.50, 1), (4.75, 0), (T, 0)]), 1.5, False); ln = soft(u([(0, 0), (.75, 0), (1.75, 1), (3.35, 1), (4.45, 0), (T, 0)]), 1.5, False); sv = np.sin(2*np.pi*(f-1.6)/1.5)*mj((f-1.6)/.5)*mj((3.5-f)/.5)
    c = over(F, A, A, np.zeros(F), lean=9*ln, share=.35, yaw=1*w, cyaw=5*w+5*ln, roll=5.5*ln, look=(1*ln+3*sv, 3*w+5*ln, 9*ln), side=.012*ln, breaths=2); meta = json.load(open(os.path.join(CLIPS, "clips.json")))["clips"]["lantern"]["holds"][0]; q = np.array(meta["quaternion"]); Rq = CG.T@r_from(np.r_[q[3], q[:3]][None])[0]@CG; i = ix["hand_r"]; g = dict(k="r", fing=G["lantern"]["fing"], R=Rq, p=H[i]+CG.T@np.array(meta["position"])); R0, p0 = held_at(A["R"][None], A["t"][None], "r", g)
    hi = V3(-.225, -.425, 1.545); po = p0*(1-w)[:, None]+hi*w[:, None]+V3(-.02, -.10, -.03)*(4*w*(1-w))[:, None]+V3(.004, .006, .004)*sv[:, None]; acc = soft(np.gradient(np.gradient(po, axis=0), axis=0)*FPS**2, 2., False); sway = soft(np.clip(acc/9.8, -.12, .12), 3., False)*np.degrees(1.)*mj(f/.4)[:, None]*mj((T-f)/.4)[:, None]; ring = 1.6*np.sin(2*np.pi*1.15*(f-1.45))*np.exp(-np.maximum(f-1.45, 0)*1.1)*mj((f-1.3)/.3)
    up0 = R0[:, 2]; upw = nrm(up0*(1-w)[:, None]+Z*w[:, None]); kx = nrm(R0[:, 0]*(1-w)[:, None]+nrm(V3(R0[0, 0], R0[1, 0], 0)+V3(.10, 0, 0)*np.sign(R0[0, 0]))*w[:, None]); Ro = mm(rotvec(np.stack([-sway[:, 1]+ring, sway[:, 0], 0*f], 1)), frames(kx, upw)); Ro = mm(Ro, np.tile((frames(kx, upw)[0].T@R0), (F, 1, 1)))
    pole = V3(-.75, .35, -.75); best = None
    for a in range(-100, 101, 10):      # how far the bar has rolled in the hooked fingers at the top
        ax_ = X; gg = dict(g, R=mm(np.tile(g["R"], (F, 1, 1)), rot(ax_, a*w))); h = dict(W=None, R=mm(Ro, tr(gg["R"])));  h["W"] = po-mv(h["R"], g["p"]-H[i]); _, _, D = solve(dict(c, loop=False, arm_r=dict(p=h["W"], pt=H[i], R=h["R"], pole=pole, free=30)), F); e = limbs(D["arm_r"])[45:105].mean()+(a/200)**2
        if best is None or e < best[0]: best = (e, a, h)
    print("   the bar rolls %d degrees in the hand, comfort %.2f" % (best[1], best[0])); h = best[2]; h["fing"] = fr(g["fing"], F, (5, 5)).copy(); give(c, "r", h, A["arm_r"]["pole"], 0, 5*w); c["arm_r"]["pole"] = nrm(lerp(A["arm_r"]["pole"], V3(-.62, .20, -.78), w)); c["arm_r"]["pole_in"] = "world"
    hl = hang(c, F, "l", .5, np.stack([.03*ln, .02*ln, 0*ln], 1)); give(c, "l", cross(still_hand("l", A, F, EASY), hl, np.clip(ln*1.2, 0, 1)), A["arm_l"]["pole"], 0, 0.); c["arm_l"]["pole_in"] = "world"; fl = po+mv(Ro, V3(0, 0, -.290))
    return c, F, False, dict(moves=[path_note("lantern", Ro, po, False)], moments=dict(looks=[1.55, 3.45], flame=rnd(axg(fl[75])), note="flame: where the light hangs while he looks; the lantern follows a path of its own (moves) because its bar rolls in the hand"), **{"from": dict(clip="lantern", picture=0, offset=[0, 0, 0]), "to": dict(clip="lantern", picture=0, offset=[0, 0, 0])}), A, A
if __name__ == "__main__": run(CL, sys.argv[1:])
