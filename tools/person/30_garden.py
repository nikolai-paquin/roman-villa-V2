"""Garden, birds and vines: cut, clip, rake, hoe, water, scatter, call, and three ways of standing about: stoop, thumbs, hip. 30_garden.py [name ...]"""
import importlib; from poses import *; from grips import *
HV = importlib.import_module("29_harvest"); sec, V3, softR, ortho, over, body, stance, on, still_hand, hang, seq, cross, give, glide, held_at, path_note, two_hands, hand_curve = (getattr(HV, n) for n in "sec V3 softR ortho over body stance on still_hand hang seq cross give glide held_at path_note two_hands hand_curve".split()); FULL_H, SPILL, FM = HV.FULL_H, HV.SPILL, HV.FM; G = load()
CL = {}
def clip(f): CL[f.__name__.rstrip("_")] = f; return f
def tool(ky, kz):
    """a thing's axes in the room from its long axis y and the way its hollow side z looks"""
    ky = nrm(np.asarray(ky, float)); kz = np.asarray(kz, float); kz = nrm(kz-ky*dot(kz, ky)[..., None]); kx = np.cross(ky, kz); return np.stack([kx, -kz, ky], -1)
def way(F, pts, sig=1.5, loop=True):
    """pts: (second, origin, long axis y, hollow side z)"""
    return softR(rkeys(F, [(q[0], tool(q[2], q[3])) for q in pts], loop), sig, loop), soft(keys(F, [(q[0], V3(*q[1])) for q in pts], loop, "pc"), sig, loop)
def at_(R, po, q):
    """a point written in the held thing's own coordinates -> room"""
    x, y, z = q; return po+mv(R, V3(x, -z, y))
def ground(k, F, tip, hand, off):
    """a long tool whose working edge stands exactly at tip, its shaft running up towards hand; off: the edge in the tool's own coordinates (y, z). The head lies level and looks back at the person"""
    ky = nrm(hand-tip)
    for _ in range(6): kx = nrm(np.cross(np.tile(Z, (F, 1)), ky)); kz = np.cross(kx, ky); ky = nrm(hand+kz*off[1]-tip)
    kx = nrm(np.cross(np.tile(Z, (F, 1)), ky)); kz = np.cross(kx, ky); return np.stack([kx, -kz, ky], -1), tip-ky*off[0]-kz*off[1]
def two(c, F, Ro, po, far, poles=((.8, .4, -.8), (-.95, .1, -.7)), shr=(0., 0.)):
    """both hands on a long shaft: the right one at its origin with the thumb towards the head of the tool, as one holds a rake; the left one far metres above it, whichever way round is kinder"""
    T_ = np.diag([1., -1, -1]); u = Ro[:, :, 2]; c["arm_l"] = ARM0("l"); c["arm_r"] = dict(pole=V3(*poles[1]), free=45); gr = best_roll(c, F, "r", dict(G["long_r"], R=G["long_r"]["R"]@T_), Ro, po); c["arm_r"].update(hand_from(gr, Ro, po), shrug=shr[1]); c["fing_r"] = gr["fing"]; pl = po+u*fr(far, F, ())[:, None]; best = None
    for t_ in (I3, T_):
        o = dict(c, arm_l=dict(pole=V3(*poles[0]), free=45)); g = best_roll(o, F, "l", dict(G["long_l"], R=G["long_l"]["R"]@t_), Ro, pl, verbose=False); h = dict(hand_from(g, Ro, pl), pole=V3(*poles[0]), free=45, shrug=shr[0]); _, _, D = solve(dict(c, loop=True, arm_l=h), F); d = D["arm_l"]; e = (np.abs(d["twist"])/70)**2+(d["flex"]/45)**2+(d["dev"]/25)**2+(np.maximum(d["over"], 0)*100)**2+(np.maximum(.012-d["gap"], 0)*60)**2; e = e.mean()+.5*e.max()
        if best is None or e < best[0]: best = (e, h, g, t_[1, 1])
    print("   left hand: thumb %s the head, comfort %.2f" % ("away from" if best[3] > 0 else "towards", best[0])); c["arm_l"] = best[1]; c["fing_l"] = best[2]["fing"]; return gr
# ---------------------------------------------------------------- the vines
BASKET = V3(.335, -.285, 0)
@clip
def cut(F=156):
    """left hand under a bunch, lifts it a little; the right hooks the small knife round the stalk and draws it towards himself; both let the bunch down into the basket on the ground at his left"""
    f = sec(F); u = lambda pts: keys(F, pts, True, "pc"); stalk = V3(.005, -.475, 1.325); T = F/FPS
    down = u([(0, .30), (.42, .02), (2.02, 0), (2.62, .42), (3.22, .97), (3.62, 1), (4.25, .72)]); dn = down**.9; rch = u([(0, 0), (.9, 1), (1.85, 1), (2.4, 0)])
    feet = stance((.112, .000, 20), (-.130, .070, -14)); c, b = body(F, 131, .50+.16*down-.02*rch, feet, lean=5+4*rch+58*down, share=.55, yaw=20*dn, cyaw=16*dn-4*rch, side=.030*down, back=.125*down-.012*rch, bend=.9965-.36*down**1.1, look=(20*dn-2*rch, 3-3*rch+16*np.sin(np.pi*np.clip(down, 0, 1))+30*down, -3*rch), still=.7, breaths=2)
    # the bunch: hanging, lifted, sinking on to the palm once it is free, laid down between both hands
    lay = nrm(V3(-.15, -.94, -.22)); q0 = BASKET+lay*.115; N1, N2, N3 = V3(-.42, .86, .22), V3(-.45, .60, .62), V3(-.94, .14, .12)
    Bu = [(0, (.290, -.340, .895), (-.25, -.85, .30), (-.75, .35, .5)), (.42, (.110, -.395, 1.205), (-.10, -.25, .95), N1), (.80, stalk, (-.02, -.05, 1), N1), (1.15, stalk+V3(0, .012, .034), (-.04, -.16, .98), N1), (1.72, stalk+V3(0, .014, .036), (-.04, -.18, .98), N1), (2.05, (.050, -.415, 1.285), (-.10, -.50, .85), N2), (2.52, (.165, -.420, .985), (-.15, -.90, .40), (-.70, .35, .62)), (2.98, q0+V3(-.030, -.01, .455), lay+V3(0, 0, .16), N3), (3.30, q0+V3(0, 0, .322), lay, N3), (3.44, q0+V3(0, 0, .308), lay, N3), (3.70, q0+V3(.040, .01, .330), lay, (-.96, .05, .05)), (4.05, q0+V3(.060, .03, .440), lay+V3(0, 0, .15), (-.92, .15, .2)), (4.60, (.345, -.310, .725), (-.25, -.90, .10), (-.85, .25, .35))]
    kb = lambda ky, n: (ky, np.cross(np.cross(V3(*n), V3(*ky)), V3(*ky)))      # the bunch's x runs towards the thumb: n x y
    Rb, pb = way(F, [(q[0], q[1], *kb(q[2], q[3])) for q in Bu], 1.6); hl = on("l", G["bunch"], Rb, pb, F); w = u([(0, .15), (.45, .05), (.62, 0), (.90, 1), (3.36, 1), (3.60, 0), (4.2, .1)]); OP = fingers((-20, -14, -4, 0, 0), bend(12, 18, 8), bend(12, 18, 8), bend(16, 20, 10), bend(20, 24, 12)); hl["fing"] = OP*(1-w)[:, None, None]+G["bunch"]["fing"]*w[:, None, None]
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); give(c, "l", hl, (.8, .45, -.9), 45, .6*b+2*rch)
    # the knife comes past the stalk on the near side, its claw reaches round it and is drawn to his right
    og = lambda R, x: x-R@V3(0, -.021, .100); A, B = tool((.90, -.12, .42), (.12, -.97, -.02)), tool((.86, .14, .48), (-.10, -.98, .10)); cp = stalk+V3(0, .013, .034); cy = lambda R: (R[:, 2], -R[:, 1]); mid = at_(Rb, pb, (0, -.110, 0))
    low = lambda a, s_, a2=None: (a, tuple(mid[int((a2 or a)*FPS)]+V3(*s_)), (-.10, -.88, -.46), (.80, -.35, .45)); rest = lambda a, p: (a, p, (.30, -.75, .58), (.40, -.50, -.75))
    Kn = [low(3.02, (-.086, .020, .012)), low(3.42, (-.084, .022, .022)), (3.76, tuple(mid[int(3.42*FPS)]+V3(-.120, .040, .120)), (.05, -.90, -.20), (.75, -.35, -.10)), rest(4.45, (-.040, -.370, .800)), rest(.15, (-.170, -.350, 1.080)), (.98, og(A, cp+V3(.030, .055, -.012)), *cy(A)), (1.28, og(A, cp+V3(.012, .012, -.002)), *cy(A)), (1.46, og(A, cp), *cy(A)), (1.68, og(B, cp+V3(-.110, .050, .010)), *cy(B)), (2.10, (-.165, -.330, 1.130), (.40, -.70, .50), (.40, -.60, -.60)), low(2.56, (-.100, .035, .0))]
    Rk, pk = way(F, sorted(Kn), 1.4); pole = V3(-.95, .15, -.8); c["arm_r"] = dict(pole=pole, free=45); g = best_roll(c, F, "r", G["hookknife"], Rk, pk); c["arm_r"] = dict(hand_from(g, Rk, pk), pole=pole, free=45, shrug=.6*b+1.5*rch); c["fing_r"] = g["fing"]
    return c, F, True, dict(works_on=[dict(kind="vine row", at=rnd(axg(V3(0, -.45, 0))), top=1.75, low=.55, note="front of the foliage"), spot("stalk", stalk, note="the bunch hangs below it, .19 m long")], holds=[holding("hookknife", g), holding("bunch", G["bunch"], when=[.80, 3.44], note="hangs on the vine until second .80")], lies=[HV.lie("basket", BASKET, 90.)], turn=[.80, 3.44], moments=dict(cut=[1.55], lands=[3.44], note="the bunch comes free at cut and lies on the others in the basket at lands"))
# ---------------------------------------------------------------- the hedge
@clip
def clip_(F=270):
    """eight snips along the top edge of the hedge from his right to his left, then he lowers the shears, bends and looks along the edge, and goes back to where he began"""
    f = sec(F); u = lambda pts: keys(F, pts, True, "pc"); n, st, t0 = 8, .56, .10; shut = [t0+i*st+.30 for i in range(n)]
    go = u([(0, 0)]+[q for i in range(n) for q in ((t0+i*st+.36, i/(n-1)), (t0+(i+1)*st+.04, min(i+1, n-1)/(n-1)))]+[(4.9, 1), (6.9, 1), (8.55, 0)]); look_ = u([(0, 0), (4.75, 0), (5.45, 1), (6.55, 1), (7.25, 0)]); x = -.235+.45*go; W_ = soft(go, 5)
    ph = keys(F, [(0, 10.)]+[q for a in shut for q in ((a-.19, 10.5), (a, -.6), (a+.05, -.6))]+[(shut[-1]+.35, 4.), (5.2, 2.5), (7.2, 2.5), (8.3, 9.)], True)
    snip = sum(bump_at(F, a, 1, .06) for a in shut); c, b = body(F, 133, .36+.30*W_, stance((.165, -.030, 15), (-.165, .045, -17)), lean=20+9*look_-1.*snip, share=.42, yaw=-6+11*W_, cyaw=-3+13*W_-6*look_, roll=-2+4*W_-9*look_, side=.018*(2*W_-1), back=.012, look=(-10+21*W_-34*look_, 16+6*look_, -11*look_), still=.7, breaths=3, bend=.990)
    bd = np.stack([.10+.16*W_, -.93-.0*f, -.40+.10*look_], 1); bd = nrm(bd); tip_ = np.stack([x+.045, -.625+.045*look_-.012*np.sin(go*9), .775+.075*look_+.018*bump_at(F, 8.0, 1, .5)+.006*(1-snip)], 1)+noise(F, 1331, .004, 2, 7, 3); C = tip_-bd*.335; kx = nrm(np.cross(np.cross(bd, X)*-1, bd)*-1); kx = kx*np.sign(kx[:, :1]); nn = np.cross(kx, bd); kx = nrm(kx+nn*(-.10)); nn = np.cross(kx, bd); hinge = C-bd*.165; half = {}
    for k, sg in (("r", 1), ("l", -1)):
        a = np.radians(ph)*sg; ky = bd*np.cos(a)[:, None]-kx*np.sin(a)[:, None]; k2 = kx*np.cos(a)[:, None]+bd*np.sin(a)[:, None]; half[k] = (np.stack([k2, np.cross(ky, k2), ky], -1), hinge+ky*.165-k2*.036*sg)
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); gr = {}
    for k in "rl":
        Ro, po = half[k]; pole = V3(SG[k]*.85, .55, -.75); c["arm_"+k] = dict(pole=pole, free=45); gr[k] = best_roll(c, F, k, G["shears_"+k], Ro, po, near=0 if k == "r" else 180, span=75, step=15); c["arm_"+k] = dict(hand_from(gr[k], Ro, po), pole=pole, free=45, shrug=.6*b); c["fing_"+k] = gr[k]["fing"]
    return c, F, True, dict(works_on=[dict(kind="hedge", at=rnd(axg(V3(0, -.42, 0))), top=.75, note="nearest side of the hedge; he cuts along the top from .28 m to his right to .26 m to his left, .2 m in from the edge")], holds=[holding("shears_r", gr["r"]), holding("shears_l", gr["l"], note="the two halves meet at the bow; each hand carries its own")], moments=dict(snip=[round(a, 2) for a in shut], at=[rnd(axg(tip_[int(a*FPS)])) for a in shut], note="blades closed; leaves fall from the points at"))
# ---------------------------------------------------------------- rake and hoe
def strokes(F, pts, sig=1.4): return soft(keys(F, [(q[0], V3(*q[1])) for q in pts], True, "pc"), sig, True)
@clip
def rake(F=204):
    """three long strokes over the gravel, side by side: out over the ground, teeth down, back towards himself with the weight going to the rear foot"""
    f = sec(F); st = F/FPS/3; T_, w = [], []
    for i, (xf, xn) in enumerate(((-.20, -.13), (.05, 0), (-.07, -.06))): a = i*st; T_ += [(a+.06, (xf, -1.565, .025)), (a+.22, (xf, -1.565, 0)), (a+1.42, (xn, -1.085, 0)), (a+1.64, (xn, -1.075, .050)), (a+2.0, ((xf+xn)/2, -1.35, .085))]; w += [(a+.06, 0), (a+.25, 0), (a+1.45, 1), (a+1.64, 1), (a+2.18, .05)]
    tip_ = strokes(F, T_, 1.6); tip_[:, 2] = np.where(tip_[:, 2] < .004, 0, tip_[:, 2]); q = soft(keys(F, w, True, "pc"), 2.); sx = soft(tip_[:, 0]+.07, 4)
    hand = np.stack([.005+.060*q+.25*sx, -.785+.290*q+.10*sx, .905+.060*q], 1); Ro, po = ground("r", F, tip_, hand, (-1.128, .051))
    c, b = body(F, 135, .12+.60*q, stance((.125, .165, 40), (-.100, -.245, 2)), lean=25-16*q, share=.52, yaw=11+9*q+8*sx, cyaw=6+14*q+10*sx, back=-.030+.042*q, roll=-1+2*q, look=(-24-4*q+14*sx, 12+9*q, 0), still=.7, breaths=3, bend=.985); gr = two(c, F, Ro, po, .320, shr=(.8*b, .8*b))
    return c, F, True, dict(works_on=[spot("gravel", (-.07, -1.33, 0), size=[.70, .0, .55], note="combed by the strokes")], holds=[holding("rake", gr, second="left")], moments=dict(pull=[[round(i*st+.20, 2), round(i*st+1.42, 2)] for i in range(3)], note="teeth in the gravel, moving towards him from 1.57 to 1.09 m ahead"))
@clip
def hoe(F=180):
    """four short strokes between the plants, each a hand's breadth further to his left, then he eases his back and starts again"""
    f = sec(F); st = 1.24; T_, w = [], []
    for i, x in enumerate((-.22, -.11, 0, .11)): a = i*st; T_ += [(a+.02, (x, -1.065+[0, .01, .03, .06][i], .455-.03*(i == 0))), (a+.31, (x, -1.050+[0, .01, .03, .06][i], .285)), (a+.74, (x*.96+.01, -.875, .290)), (a+.88, (x*.96+.01, -.875, .345))]; w += [(a+.02, 0), (a+.31, 1), (a+.74, .6), (a+1.0, .2)]
    T_ += [(5.35, (.02, -1.015, .405))]; w += [(5.4, .0)]; tip_ = strokes(F, T_, 1.1); q = soft(keys(F, w, True, "pc"), 1.5); sx = soft(tip_[:, 0]+.02, 6); ease = keys(F, [(0, .1), (.3, 0), (4.6, 0), (5.3, 1), (5.6, .8)], True, "pc"); drag = np.clip((tip_[:, 1]+1.055)/.18, 0, 1)
    hand = np.stack([.000+.52*sx, -.605-.035*(1-q)+.045*drag+.10*sx, .925+.070*(1-q)+.035*drag+.10*sx], 1); Ro, po = ground("r", F, tip_, hand, (-.7925, .152))
    c, b = body(F, 137, .42+.6*sx, stance((.145, .115, 38), (-.115, -.170, 0)), lean=13+3*q-7*ease, share=.48, yaw=16+22*sx, cyaw=17+26*sx+4*drag, back=.030, roll=4*sx, look=(-22+8*sx, 20-5*ease, 0), still=.7, breaths=3, bend=.984); gr = two(c, F, Ro, po, .290, shr=(.8*b, .8*b))
    return c, F, True, dict(works_on=[dict(kind="bed", at=rnd(axg(V3(0, -.38, 0))), top=.28, note="nearest edge; the blade works from 1.05 to .88 m ahead, from .22 m to his right to .11 m to his left")], holds=[holding("hoe", gr, second="left")], moments=dict(strike=[round(i*st+.31, 2) for i in range(4)], at=[rnd(axg(tip_[int(round((i*st+.31)*FPS))])) for i in range(4)], note="the blade goes into the soil"))
# ---------------------------------------------------------------- the sprinkling jar
@clip
def water(F=186):
    """the jar at the hip, right hand on its handle and the left under its belly: tips it over the bed, lets the water run in a slow sweep from his right to his left, rights it and swings back"""
    f = sec(F); u = lambda pts: keys(F, pts, True, "pc"); tp = u([(0, 0), (.45, 2), (1.25, 1), (3.95, 1), (4.75, 0)]); tp = np.clip(u([(0, 0), (.40, 0), (1.25, 1), (3.95, 1), (4.80, 0)]), 0, 1); sw = u([(0, 0), (1.15, 0), (4.05, 1), (4.9, .85), (6.0, .02)]); s_ = 2*sw-1; out = u([(0, 0), (.3, .05), (1.2, 1), (4.05, 1), (4.95, .1), (5.4, 0)])
    pit = 4+60*tp+2.*np.sin(2*np.pi*f*1.0*6/(F/FPS)/1.0)*tp*.6; yaw = 14+12*s_*out+6*(1-out); R = eul(yaw, pit, -3+3*tp); Cb = np.stack([-.045+.150*s_*(.35+.65*out)+.02*out, -.375-.035*out, 1.085-.025*out], 1)+noise(F, 1391, .004, 1, 5, 3); foot_ = Cb-mv(R, V3(0, 0, .110)); po = Cb-mv(R, V3(0, -.139, -.018))
    c, b = body(F, 139, .50+.20*s_*(.4+.6*out), stance((.150, -.070, 16), (-.145, .055, -20)), lean=5+10*out, share=.42, yaw=2+5*s_, cyaw=2+9*s_, roll=2.*s_, back=.012+.012*out, look=(5*s_+4, 20+8*out, 0), still=.8, breaths=2, bend=.990)
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); g = G["sprinkler"]; pole = V3(-1., .35, -.35); hr = on("r", rolled(g, 180.), R, po, F); best = None
    c["arm_r"] = dict(pole=pole, free=50); g = best_roll(c, F, "r", g, R, po, near=180, span=60); c["arm_r"] = dict(hand_from(g, R, po), pole=pole, free=50, shrug=.8*b+3*tp); c["fing_r"] = g["fing"]
    pain_ = []
    for phi in range(-110, 31, 10):
        h = on("l", G["sprinkler_l"], mm(R, rot(Z, phi)), foot_, F); _, _, D = solve(dict(c, loop=True, arm_l=dict(p=h["W"], pt=H[ix["hand_l"]], R=h["R"], pole=V3(.9, .4, -.9), free=45)), F); d = D["arm_l"]; pain_.append(((np.abs(d["twist"])/70)**2+(d["flex"]/45)**2+(d["dev"]/22)**2+(np.maximum(d["over"], 0)*100)**2+(np.maximum(.012-d["gap"], 0)*60)**2, phi, h))
    e = [q.mean()+.5*q.max() for q, _, _ in pain_]; j = int(np.argmin(e)); print("   left hand %d degrees round the jar, comfort %.2f" % (pain_[j][1], e[j])); give(c, "l", pain_[j][2], (.9, .4, -.9), 45, .8*b)
    sys.path[:0] = [os.path.join(HERE, "../house"), os.path.join(HERE, "../proof")]; import held; r0, n0 = held.ROSE; rose = at_(R, po, V3(*r0)+V3(0, -.128, .139)); d_ = mv(R, V3(n0[0], -n0[2], n0[1])); run_ = [1.05, 4.20]; fs = [int(round(a*FPS)) for a in np.arange(run_[0], run_[1]+.01, .35)]; m = [int(run_[0]*FPS), int(run_[1]*FPS)]
    return c, F, True, dict(works_on=[dict(kind="bed", at=rnd(axg(V3(0, -.42, 0))), top=.28, note="nearest edge")], holds=[holding("sprinkler", g, second="left")], pours_from=dict(at=rnd(axg(rose[m[0]:m[1]].mean(0))), towards=rnd(axg(nrm(d_[m[0]:m[1]].mean(0)))), path=[[round(k/FPS, 2)]+rnd(axg(rose[k]))+rnd(axg(d_[k])) for k in fs], note="middle of the pierced face, .06 m across; path: second, place, the way it looks"), moments=dict(water=run_, note="water comes out between these seconds"))
# ---------------------------------------------------------------- grain for the birds
@clip
def scatter(F=156):
    """a bowl of grain in the crook of the left arm; a handful out of it and away in a wide flat throw from the left hip to the right, twice"""
    f = sec(F); u = lambda pts: keys(F, pts, True, "pc"); P2 = 2.6; two = lambda q: [(a+t, v) for a in (0, P2) for t, v in q]; out = u(two([(0, .40), (.46, 0), (.86, 0), (1.22, .6), (1.62, 1), (2.10, .85)])); far_ = u([(0, 0), (1.6, 0), (3.0, 1), (4.2, 1), (5.0, 0)]); cast_ = [[round(a+1.26, 2), round(a+1.68, 2)] for a in (0, P2)]
    c, b = body(F, 141, .60-.24*out, stance((.140, -.085, 14), (-.130, .050, -22)), lean=4+5*out-5*bump_at(F, 1.05, 1, .16)-5*bump_at(F, 1.05+P2, 1, .16), share=.35, yaw=1-5*out, cyaw=12-27*out-6*far_*out, roll=-2+4*out, look=(6-24*out-10*far_*out, 20-7*out, 0), still=.8, breaths=2, bend=.988)
    ct = chest_path(c, F, V3(.120, -.330, 1.020), .85); ko = nrm(V3(.52, -.85, 0)); Rb = np.stack([axang(X, 5)@np.stack([ko, np.cross(Z, ko), Z], 1)@axang(X, a) for a in 1.5*np.sin(2*np.pi*f/P2)]); Rb = mm(mix(np.tile(I3, (F, 1, 1)), mm(c["Rc"], np.tile(c["Rc"].mean(0).T, (F, 1, 1))), .6), Rb); Rb = ortho(Rb)
    c["arm_r"], c["arm_l"] = ARM0("r"), ARM0("l"); give(c, "l", on("l", G["seedbowl"], Rb, ct, F), (.85, .75, -.7), 35, .8*b+1.); m0 = ct.mean(0); K_ = []; rel = ct-m0
    for a, e in ((0., 0.), (P2, 1.)): K_ += [(a+.02, (-.10, -.455, 1.17), (.35, -.80, -.45), (.45, .05, -.9)), (a+.42, m0+V3(-.012, -.030, .118), (.50, -.30, -.82), (.62, .30, -.6)), (a+.66, m0+V3(.010, -.012, .092), (.52, -.36, -.74), (.55, .55, -.35)), (a+.90, m0+V3(-.030, -.060, .150), (.45, -.80, -.10), (.10, .15, .98)), (a+1.20, (-.055, -.480, 1.110), (.25, -.96, -.05), (-.05, -.10, .98)), (a+1.46, (-.300-.02*e, -.535, 1.120+.03*e), (-.32, -.92, .10), (-.35, -.35, .86)), (a+1.70, (-.520+.03*e, -.400-.05*e, 1.150+.04*e), (-.78, -.60, .10), (-.10, -.45, .88)), (a+2.05, (-.480, -.300, 1.090), (-.74, -.58, -.32), (.15, -.70, .65))]
    R, p = hand_curve(F, K_); near = u(two([(.05, 0), (.36, 1), (.90, 1), (1.2, 0)])); p = p+rel*near[:, None]; w = u(two([(.10, .15), (.42, .10), (.72, 1), (1.24, 1), (1.50, 0), (2.0, 0)]))
    c["arm_r"] = dict(p=p, R=R, pole=V3(-.75, .6, -.8), free=40, shrug=.8*b+2*out); c["fing_r"] = SPILL*(1-w)[:, None, None]+FULL_H*w[:, None, None]
    return c, F, True, dict(holds=[holding("seedbowl", G["seedbowl"], note="in the crook of the left arm")], moments=dict(cast=cast_, note="grain leaves the right hand, flying ahead and to his right"))
# ---------------------------------------------------------------- the shepherd calls
@clip
def call(F=222):
    """from lean: two fingers of the left hand to the mouth, a long whistle, and while that hand drops the staff comes up and its foot points ahead; then it goes back to its place"""
    f = sec(F); T = f[-1]; A = grab("lean"); u = lambda pts: keys(F, pts, False, "pc"); meta = json.load(open(os.path.join(CLIPS, "clips.json")))["clips"]["lean"]["holds"][0]; q = np.array(meta["quaternion"]); Rq = CG.T@r_from(np.r_[q[3], q[:3]][None])[0]@CG; i = ix["hand_r"]; g = dict(k="r", fing=G["staff"]["fing"], R=Rq, p=H[i]+CG.T@np.array(meta["position"])); R0, p0 = held_at(A["R"][None], A["t"][None], "r", g)
    point = nrm(V3(.02, .965, .26)); ax_ = np.cross(R0[:, 2], point); an_ = np.degrees(np.arccos(R0[:, 2]@point)); lift = lambda q_: rot(ax_, an_*q_)[0]@R0; up = u([(0, 0), (2.75, 0), (3.55, 1), (4.95, 1), (5.95, 0), (T, 0)]); wh = u([(0, 0), (.25, 0), (1.05, 1), (2.70, 1), (3.45, 0), (T, 0)]); air = u([(0, 0), (.45, 0), (1.15, 1), (1.35, .9), (2.55, -.25), (3.0, 0), (T, 0)])
    c = over(F, A, A, np.zeros(F), lean=-5*up-3.5*air+1.5*wh, share=.25, yaw=0, cyaw=-3*wh-5*up, roll=1.5*up, side=.010*up, look=(4*wh-2*up, -4*wh-5*up, 2*wh), breaths=2)
    nod = 3.*bump_at(F, 4.05, 1, .10, False)-3.*bump_at(F, 4.40, 1, .10, False); K_ = [(0, p0, R0), (2.72, p0, R0), (3.10, p0+V3(.010, -.055, .085), lift(.30)), (3.62, V3(-.300, -.400, 1.345), lift(1.)), (4.90, V3(-.300, -.402, 1.345), lift(1.)), (5.45, p0+V3(.012, -.070, .110), lift(.25)), (6.05, p0+V3(0, 0, .012), R0), (6.25, p0, R0), (T, p0, R0)]
    Ro = softR(rkeys(F, [(k[0], k[2]) for k in K_]), 2.2); po = soft(keys(F, [(k[0], k[1]) for k in K_], False, "pc"), 1.8, False); st_ = (up > .02)[:, None]; Ro = mm(rot(X, -nod*1.4), Ro); foot0 = p0-R0[:, 2]*1.12
    keep = ((f < 2.60) | (f > 6.30)); Ro = np.where(keep[:, None, None], R0, Ro); po = np.where(keep[:, None], p0, po); ft = po-Ro[:, :, 2]*1.12; low = np.minimum(ft[:, 2]-foot0[2], 0); po = po-np.outer(soft(low, 1.5, False), Z)
    c["arm_r"] = dict(hand_from(g, Ro, po), pole=nrm(lerp(A["arm_r"]["pole"], V3(-.62, .25, -.75), up)), pole_in="world", free=0); c["fing_r"] = g["fing"]
    # two fingers to the lips
    W2 = fingers((8, 24, 10, -10, 0), bend(6, 14, 8), bend(8, 14, 8), bend(72, 78, 30), bend(76, 80, 34)); a, _, _ = pad_of("l", W2, "index"); b_, n_, al = pad_of("l", W2, "middle"); pt = (a+b_)/2+al*.004+n_*.004; hd = ix["head"]; tmp = dict(c, arm_l=ARM0("l")); Rr, tt, _ = solve(tmp, F); P, _ = s.fk(Rr, tt); mouth = P[:, hd]+mv(Rr[:, hd], MOUTH+V3(.004, -.008, -.015)-H[hd]); turn_ = mm(Rr[:, hd], np.tile(A["Rh"].T, (F, 1, 1)))
    at_mouth = lambda f_, n1, off: (lambda RL: dict(W=mouth+mv(turn_, V3(*off))-mv(RL, pt-H[ix["hand_l"]]), R=RL, fing=fr(W2, F, (5, 5)).copy()))(mm(turn_, np.tile(hand_R("l", V3(*f_), V3(*n1))[0], (F, 1, 1)))); h0 = still_hand("l", A, F, EASY); near = at_mouth((-.55, .15, .82), (-.30, .90, -.30), (.055, -.150, -.110)); lips = at_mouth((-.66, .62, .42), (-.10, .48, -.87), (0, 0, 0)); PL = V3(.80, .15, -.75)
    give(c, "l", seq(F, "l", [(h0,), (near, .15, .85, (.06, -.05, 0), (.25, .75)), (lips, .62, 1.18), (near, 2.62, 3.05), (h0, 2.85, 3.70, (.06, -.05, 0), (3.0, 3.6))]), A["arm_l"]["pole"], 0, 0.); c["arm_l"]["pole"] = nrm(lerp(A["arm_l"]["pole"], PL, wh)); c["arm_l"]["pole_in"] = "world"
    return c, F, False, dict(holds=[dict(meta, planted=None) if False else {k: v for k, v in meta.items() if k != "planted"}], moments=dict(whistle=[1.30, 2.50], points=[3.62, 4.90], towards=rnd(axg(-nrm(V3(*point)))), foot=rnd(axg(ft[int(4.2*FPS)])), note="the foot of the staff points where towards says; it stands on the ground again from 6.25"), **{"from": dict(clip="lean", picture=0, offset=[0, 0, 0]), "to": dict(clip="lean", picture=0, offset=[0, 0, 0])}), A, A
# ---------------------------------------------------------------- three ways of standing about
def at_body(c, F, k, at, f_, n_, fing, w="Rp"):
    """a palm that lies on the trunk and goes with it; at, f_, n_ as on somebody who stands straight at the origin"""
    R0 = c[w]; piv = H[ix["pelvis"]] if w == "Rp" else H[ix["spine_03"]]; base = c["pel"] if w == "Rp" else chest_at(c, F); return wrist_path(k, dict(R=mm(R0, np.tile(hand_R(k, V3(*f_), V3(*n_))[0], (F, 1, 1))), p=base+mv(R0, V3(*at)-piv), pt=HV.palm_pt(k) if hasattr(HV, "palm_pt") else H[ix["hand_"+k]]+(HB[k]["B"]@V3(.085, 0, .012))), F, fing)
wrist_path = HV.wrist_path
@clip
def stoop(F=330):
    """an old back: bent a little, the right hand on the small of the back, knees not quite straight; once he straightens with a breath, looks along the work, and sinks again"""
    f = sec(F); up = keys(F, [(0, 0), (4.6, 0), (6.0, 1), (7.4, .9), (9.0, 0)], True, "pc"); lk = keys(F, [(0, 0), (1.4, 0), (2.6, 1), (4.2, .8), (5.6, -.6), (7.2, -.9), (8.8, 0)], True, "pc"); c, b = body(F, 151, .62-.18*up, stance((.120, -.060, 18), (-.125, .035, -20)), lean=19-13*up, share=.50, yaw=-2, cyaw=-4+5*lk, roll=1.5-2*up, back=.012-.010*up, bend=.985+.005*up, look=(12*lk, 4-12*up, 2*lk), breaths=3)
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); FL = fingers((-6, 8, 4, -4, 0), bend(10, 14, 6), bend(8, 14, 6), bend(10, 16, 8), bend(14, 18, 8)); give(c, "r", at_body(c, F, "r", (-.030, .128, 1.035), (.80, .10, -.58), (0, -1, 0), FL), (-.85, .55, -.15), 35, .5*b); give(c, "l", hang(c, F, "l", .35, (.01, -.02, 0)), (.5, .9, -.5), 20); return c, F, True, {}
@clip
def thumbs(F=330):
    """at his ease: thumbs in the belt, chest open, the weight going from one leg to the other, a look round and a nod"""
    f = sec(F); w = keys(F, [(0, .16), (3.6, .18), (5.2, .84), (9.2, .82), (10.6, .2)], True, "pc"); lk = keys(F, [(0, 0), (1.6, .2), (2.8, 1), (4.4, .9), (6.0, -.2), (7.2, -.9), (8.8, -.7), (10.4, 0)], True, "pc"); nod = bump_at(F, 3.4, 1, .16)+.7*bump_at(F, 3.85, 1, .14); c, b = body(F, 153, w, stance((.150, -.050, 22), (-.150, -.005, -24)), lean=-3, share=.2, yaw=3*lk, cyaw=4*lk, roll=1.5*(1-2*w), look=(20*lk, 1+5*nod, 3*lk), breaths=3)
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); TH = fingers((-10, 26, 8, 24, 10), bend(26, 34, 18), bend(30, 36, 18), bend(34, 38, 20), bend(38, 40, 20))
    for k in "lr": x = SG[k]; give(c, k, at_body(c, F, k, (.118*x, -.146, 1.010), (-.42*x, -.10, -.90), (.10*x, 1, .05), TH), (.95*x, .55, -.25), 30, .5*b)
    return c, F, True, {}
@clip
def hip(F=330):
    """all the weight on the right leg, the back of the right hand on the hip, the other arm loose; she looks down the row, wipes nothing, waits"""
    f = sec(F); lk = keys(F, [(0, 0), (1.8, .1), (3.0, 1), (5.4, .8), (6.8, -.3), (8.6, -.6), (10.2, 0)], True, "pc"); w = .13+.05*lk; c, b = body(F, 157, w, stance((.165, -.110, 30), (-.095, .030, -12)), lean=-1, share=.2, yaw=-5, cyaw=6+4*lk, roll=2.5, hike=-9, look=(-3+17*lk, 3-2*lk, -3+2*lk), breaths=3)
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); FI = fingers((4, 22, 14, 6, 0), bend(52, 58, 28), bend(58, 60, 30), bend(62, 60, 30), bend(66, 58, 28)); give(c, "r", at_body(c, F, "r", (-.188, .020, 1.010), (.25, .70, -.62), (-.95, .20, -.10), FI), (-.75, .65, .10), 35, .5*b); give(c, "l", hang(c, F, "l", .4, (.02, -.01, 0)), (.5, .9, -.5), 20); return c, F, True, {}
if __name__ == "__main__": run(CL, sys.argv[1:])
