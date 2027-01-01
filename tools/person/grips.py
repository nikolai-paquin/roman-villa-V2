"""How each thing sits in the hand: finger bends found on the hand's real skin, and the thing's own frame in the resting hand. Results are kept in grips.npz (delete it to work them out again).
A grip is dict(k, fing (5,5), R, p): R, p = the thing's axes and origin in the rest hand, Blender axes. hand_from(grip, Ro, po) gives the hand that holds a thing standing at Ro, po."""
from motion import *
KEEP = os.path.join(SRC, "grips.npz")
def frame(z, x):
    """axes with z along the first and x near the second"""
    z = nrm(np.asarray(z, float)); x = np.asarray(x, float); x = nrm(x-z*(x@z)); return np.stack([x, np.cross(z, x), z], 1)
def hv(k, f=0., a=0., n=0.): return HB[k]["f"]*f+HB[k]["a"]*a+HB[k]["n"]*n
def rod(k, r, tilt=12., along=0., across=0., press=0., thumb=(.044, 0., .8), only=FING[1:], start=None, want=(.4, 1, 1), loose=1.):
    """a round handle in the closed fist; its long axis points out on the thumb side. tilt: how far it leans towards the fingertips there. thumb: along the handle, towards the fingertips, and round the front, in radii"""
    d = nrm(hv(k, np.sin(np.radians(tilt)), np.cos(np.radians(tilt)))); c = PALM[k]+hv(k, along, across, r-press); fg = close_on(k, sd_rod(c, d, r), only, start, thumb=c+d*thumb[0]+hv(k, thumb[1], 0, r*thumb[2]), want=want, loose=loose); return dict(k=k, fing=fg, R=frame(d, HB[k]["n"]), p=c)
def axes(kx, ky):
    """the thing's axes in the rest hand, from the directions of its own x and y as written in held.py"""
    ky = nrm(np.asarray(ky, float)); kx = np.asarray(kx, float); kx = nrm(kx-ky*(kx@ky)); return np.stack([kx, np.cross(ky, kx), ky], 1)
def into(R, p, f):
    """distance function written in the thing's own coordinates (as in held.py) -> one for points of the rest hand"""
    def g(v): q = (v-p)@R; return f(np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1))
    return g
def sbox(lo, hi, r=.002):
    lo, hi = np.array(lo, float)+r, np.array(hi, float)-r
    def f(q): d = np.maximum(lo-q, q-hi); return np.linalg.norm(np.maximum(d, 0), axis=1)+np.minimum(d.max(1), 0)-r
    return f
def sround(prof, n=40):
    """a turned thing standing on y: prof [(radius, height)...] from the foot up"""
    pr = np.array(prof, float); s_ = np.linspace(0, 1, n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; L /= L[-1]; c = np.stack([np.interp(s_, L, pr[:, 0]), np.interp(s_, L, pr[:, 1])], 1); lo, hi = pr[:, 1].min(), pr[:, 1].max()
    def f(q):
        r = np.hypot(q[:, 0], q[:, 2]); y = q[:, 1]; d = np.sqrt((r[:, None]-c[:, 0])**2+(y[:, None]-c[:, 1])**2).min(1); ins = (r < np.interp(y, pr[:, 1], pr[:, 0])) & (y > lo) & (y < hi); d = np.where((r < pr[0, 0]) & (y <= lo), lo-y, d); return np.where(ins, -d, d)
    return f
def smin(*fs): return lambda q: np.min([f(q) for f in fs], 0)
REAL = np.array([33, 28, 17])        # what the fingers are already bent by in the resting hand
def bend(*q): return tuple(np.array(q)-REAL)
SPREAD = ((-28, -18, -8), (-10, -10, -5))
def pad_of(k, ang, f):
    """middle of a fingertip's pad in a posed hand, and which way it faces"""
    h = HM[k]; v = h.pose(ang); m = h.part(f, 3); L = finger_L(k, ang); b = ix["%s_03_%s" % (f, k)]; R_ = L[ix["%s_01_%s" % (f, k)]][0]@L[ix["%s_02_%s" % (f, k)]][0]@L[b][0]; n = R_@HB[k]["n"]; al = nrm(R_@(s.tail[b]-H[b])); n = nrm(n-al*(n@al)); q = v[m]; c = q[np.argsort(-(q@n))[:6]].mean(0); return c, n, al
def pen(k, r, kx=None, web=(.034, .034, .010), index=bend(48, 42, 14), middle=bend(56, 52, 20), side=.0, back=.002):
    """held like a pen: between the pads of thumb and forefinger, resting on the web. web: where it crosses the base of the forefinger, from the middle of the palm (towards the fingertips, towards the thumb, out of the palm)"""
    ang = fingers((0, 0, 0), index, middle, bend(64, 62, 30), bend(68, 64, 32)); ang[1, 3] = 2; c, n, al = pad_of(k, ang, "index"); c = c+n*(r-.0008)+hv(k, 0, side); w = PALM[k]+hv(k, *web); d = nrm(w-c); thd = nrm(n*.75+hv(k, -.35, .15, .2)); thd = nrm(thd-d*(thd@d)); ang = close_on(k, sd_rod(c, d, r), (), ang, thumb=c+d*back+thd*r); return dict(k=k, fing=ang, R=axes(hv(k, 0, 0, 1.) if kx is None else kx, d), p=c)
def close_flat(*a, **kw): kw.pop("thumb"); g = close_on(*a, **kw); g[0] = (-30, -10, -6, 0, 0); return g
def tip(g, y): return g["p"]+g["R"][:, 2]*y            # a point on the thing's own long axis, in the rest hand
def rolled(g, deg): return dict(g, R=g["R"]@rot(Z, deg)[0])
def best_roll(c, F, k, g, Ro, po, step=15, near=None, span=180, extra=None, verbose=True):
    """a round handle may sit in the fist at any turn: the one that is kindest to the wrist"""
    fs = np.linspace(0, F-1, min(F, 16)).astype(int); pick = lambda v: {n: (pick(q) if isinstance(q, dict) else q[fs] if isinstance(q, np.ndarray) and q.ndim and len(q) == F else q) for n, q in v.items()}; cc = pick(c); cc["loop"] = False; Ro, po = fr(Ro, F, (3, 3))[fs], fr(po, F, (3,))[fs]; best = None
    o = "r" if k == "l" else "l"; oth = cc.get("arm_"+o, {}); oth = oth if "R" in oth else dict(p=np.array([.3*SG[o], -.1, .7]), R=I3)
    for a in np.arange(-span, span, step)+(near or 0):
        gg = rolled(g, a); arm = dict(cc.get("arm_"+k, {}), **hand_from(gg, Ro, po)); _, _, D = solve(dict(cc, **{"arm_"+k: arm, "arm_"+o: oth}), len(fs)); d = D["arm_"+k]; e = (np.abs(d["twist"])/60)**2+(d["flex"]/45)**2+(d["dev"]/22)**2+(np.maximum(.012-d["gap"], 0)*60)**2+(np.maximum(d["over"], 0)*100)**2; e = e.mean()+.5*e.max()+(np.ptp(d["twist"])/70)**2
        if best is None or e < best[0]: best = (e, a, d)
    e, a, d = best
    if verbose: print("   %s grip turned %d deg: twist %.0f..%.0f bend %.0f..%.0f sideways %.0f..%.0f" % (k, a, d["twist"].min(), d["twist"].max(), d["flex"].min(), d["flex"].max(), d["dev"].min(), d["dev"].max()))
    return rolled(g, a)
def holding(prop, g, bone=None, **more): return dict(hold(prop, g["k"], g["R"], g["p"], bone), **more)
AMPH = [(.017, -.044), (.0235, -.034), (.0225, -.010), (.0245, .020), (.036, .050), (.060, .092), (.083, .150), (.101, .220), (.1105, .295), (.1125, .350), (.108, .398), (.094, .438), (.072, .468), (.053, .488), (.0435, .512), (.0405, .560), (.0405, .632), (.0430, .650), (.0525, .656), (.0560, .668), (.0560, .694), (.0520, .705)]      # as in held.py
JAR = sround(AMPH, 80); JAR_AT = (.005, .16, .32, .42)
GEAR_J = os.path.join(HERE, "../../sources/person/build/gear/gear.json"); SHIELD_BAR = json.load(open(GEAR_J))["bar"] if os.path.exists(GEAR_J) else [0, .6, .02]; SPEAR_AT = 1.02      # where the spear is held, above its foot
def make_all(names=None):
    G = load() if os.path.exists(KEEP) else {}; q = {}
    def fist(k, r, **kw): return lambda: rod(k, r, **dict(dict(along=.012, loose=4.), **kw))
    q["broom"] = fist("r", .0130, tilt=16); q["broom_l"] = fist("l", .0130, tilt=16); q["staff"] = fist("r", .0150, tilt=12, along=.014); q["knife"] = fist("r", .0118, tilt=20, thumb=(.052, .002, .9)); q["hook"] = fist("r", .0128, tilt=16); q["ladle"] = fist("r", .0056, tilt=20, thumb=(.036, .004, 1.)); q["stick"] = fist("r", .0145, tilt=22)
    for k, r in (("l", .0165), ("r", .0215)):
        def scroll(k=k, r=r):
            n = hv(k, 0, 0, 1.); sx = 1 if k == "l" else -1; R = axes(n*sx, nrm(hv(k, .60, 1.))); p = PALM[k]+hv(k, .024, 0., r); sh = into(R, p, smin(lambda q: np.hypot(q[:, 0], q[:, 2])-r, sbox((0, -.1, -r-.0012) if k == "l" else (-.3, -.1, -r-.0012), (.3, .13, r-.002) if k == "l" else (0, .13, r-.002)))); fg = close_on(k, sh, FING[1:], OVER, thumb=p+hv(k, -r*.8, .036, .004), want=(.6, 1, 1), loose=1.); return dict(k=k, fing=fg, R=R, p=p)
        q["scroll" if k == "l" else "scroll_r"] = scroll
    def tablets():
        k = "l"; f, n = nrm(hv(k, .80, .60)), hv(k, 0, 0, 1.); ky = f; kx = np.cross(ky, n); R = axes(kx, ky); p = PALM[k]+hv(k, -.004, .020, .0062); s9 = np.sin(np.radians(9)); fl = lambda q: np.stack([q[:, 0], q[:, 1], q[:, 2]-np.abs(q[:, 0])*s9], 1); b = sbox((-.118, 0, -.005), (.118, .165, .10)); b2 = sbox((-.118, 0, -.10), (.118, .165, .005)); fg = close_on(k, into(R, p, lambda q: b(fl(q))), FING[1:], OVER, thumb=p+ky*.034+n*.005+kx*.004, thumb_sd=into(R, p, lambda q: b2(fl(q))), want=(0, .3, 1), first=SPREAD, loose=.3); return dict(k=k, fing=fg, R=R, p=p)
    q["tablets"] = tablets; q["stylus"] = lambda: pen("r", .0031); q["needle"] = lambda: pen("r", .0011, web=(.050, .030, .046), index=bend(46, 48, 22), middle=bend(54, 58, 26)); q["spoon"] = lambda: pen("r", .0026, kx=hv("r", .5, -.8, .2))
    BOWL = sround([(.031, 0), (.032, .007), (.050, .016), (.066, .032), (.0735, .052), (.0750, .059), (.074, .0605)]); CUP = sround([(.022, 0), (.0235, .004), (.013, .010), (.012, .014), (.027, .021), (.037, .036), (.0418, .056), (.0425, .072)])
    def bowl(): k = "l"; n = hv(k, 0, 0, 1.); R = axes(hv(k, 1.), nrm(n+hv(k, .10, .05))); p = PALM[k]+hv(k, .030, .004, .002); fg = close_on(k, into(R, p, BOWL), FING[1:], OVER, thumb=p+n*.044+hv(k, -.028, .062), want=(.2, 1, 1), loose=1., first=SPREAD); fg[4, :3] = fg[3, :3]+np.array([4, 0, 0]); return dict(k=k, fing=fg, R=R, p=p)
    def cup(): k = "l"; d = nrm(hv(k, .10, 1.)); R = axes(hv(k, 0, 0, 1.), d); p = PALM[k]+hv(k, .020, -.030, .0405); fg = close_on(k, into(R, p, CUP), FING[1:], EASY, first=((0, 10, 5), (15, 25, 15)), thumb=p+d*.048+hv(k, -.016, 0, .036), want=(.6, 1, 1), loose=2.); return dict(k=k, fing=fg, R=R, p=p)
    q["bowl"], q["cup"] = bowl, cup
    for k in "rl":
        def tray(k=k):          # palm up under the end, fingers forward and inward, thumb over the end board
            sx = 1 if k == "r" else -1; f, a, n = hv(k, 1.), hv(k, 0, 1.), hv(k, 0, 0, 1.); c, s_ = np.cos(np.radians(52)), np.sin(np.radians(52)); kx = (f*s_-a*c)*sx; R = axes(kx, n); edge = PALM[k]+hv(k, .010, .006, .001); ex = 0. if k == "r" else .46; p = edge+n*.032-kx*ex; sh = into(R, p, sbox((-.006, -.032, -.15), (.466, .12, .15))); st = into(R, p, sbox((-.006, -.032, -.15), (.466, .030, .15))); fg = close_on(k, sh, FING[1:], FLAT, first=SPREAD, thumb=edge+n*.062+a*.030+f*.006, thumb_sd=st, want=(0, .5, 1), loose=.3); return dict(k=k, fing=fg, R=R, p=p)
        q["tray" if k == "r" else "tray_l"] = tray
    q["cloth"] = lambda: dict(k="r", fing=close_flat("r", into(axes(hv("r", 1.), -hv("r", 0, 0, 1.)), PALM["r"]+hv("r", .030, 0, .0062), sbox((-.1, -.1, -.1), (.1, 0, .1))), FING[1:], FLAT, first=SPREAD, thumb=PALM["r"]+hv("r", .012, .058, 0), want=(.2, .6, 1), loose=.3), R=axes(hv("r", 1.), -hv("r", 0, 0, 1.)), p=PALM["r"]+hv("r", .030, 0, .0062))
    for k in "lr":          # an open hand lying on a table
        def flat(k=k): n = hv(k, 0, 0, 1.); sd = lambda v: (PALM[k]+n*.0066-v)@n; g = close_on(k, sd, FING[1:], FLAT, first=SPREAD, want=(0, .3, 1), loose=.3); th = [(np.abs(sd(HM[k].pose(np.vstack([[a, -10, -6, 0, 0], g[1:]]))[HM[k].part("thumb", 3)]).min()-.0008), a) for a in range(-40, 20, 2)]; g[0] = (min(th)[1], -10, -6, 0, 0); return dict(k=k, fing=g, R=I3, p=PALM[k]+n*.0066)
        q["flat_"+k] = flat
    def comb(): k = "r"; d = nrm(hv(k, .12, 1.)); n = nrm(hv(k, -.42, 0, 1.)); R = axes(n, d); p = PALM[k]+hv(k, .058, -.018, .036); fg = close_on(k, into(R, p, sbox((-.0045, 0, -.034), (.0045, .105, .034))), FING[1:4], EASY, thumb=p+d*.036+n*.0045+hv(k, -.012), want=(0, .2, 1), loose=3.); fg[4] = fg[3]+np.array([4, 4, 2, 0, 0]); return dict(k=k, fing=fg, R=R, p=p)
    q["comb"] = comb
    def lantern(): k = "r"; d = hv(k, 0, 1.); c = PALM[k]+hv(k, .030, 0, .0052); fg = close_on(k, sd_rod(c, d, .0052), FING[1:], None, thumb=c+d*.045+hv(k, .0, 0, .010), want=(.4, 1, 1), loose=4.); return dict(k=k, fing=fg, R=axes(d, -hv(k, 1.)), p=c)
    q["lantern"] = lantern
    BASK = sround([(.120, -.235), (.1258, -.2146), (.1322, -.175), (.139, -.13), (.1455, -.08), (.1505, -.03), (.153, .002), (.146, .006)])
    def basket(): k = "l"; n = hv(k, 0, 0, 1.); f = hv(k, 1.); ky = nrm(f*np.cos(.27)+hv(k, 0, 1.)*np.sin(.27)); R = axes(-n, ky); p = PALM[k]+n*.003+ky*.105; c = into(R, p+n*.152-n*.0, BASK); fg = close_on(k, c, FING[1:], OVER, first=SPREAD, want=(0, 1, 1), loose=.5); g = fg.copy(); g[0] = (-14, -10, -6, -6, 0); return dict(k=k, fing=g, R=R, p=p)
    q["basket"] = basket
    # ---- the harvest
    for k in "lr":
        def rope(k=k): d = hv(k, 0, 1.); c = PALM[k]+hv(k, .026, 0, .0056); fg = close_on(k, sd_rod(c, d, .0056), FING[1:], None, thumb=c+d*.045+hv(k, .0, 0, .010), want=(.4, 1, 1), loose=4.); return dict(k=k, fing=fg, R=frame(d, HB[k]["n"]), p=c)
        q["rope_"+k] = rope; q["shaft_"+k] = fist(k, .0158, tilt=16); q["bar_"+k] = fist(k, .0210, tilt=12); q["rail_"+k] = fist(k, .0300, tilt=6, along=.010)
        def side(k=k): n = hv(k, 0, 0, 1.); f = hv(k, 1.); ky = nrm(f*np.cos(.27)+hv(k, 0, 1.)*np.sin(.27)); R = axes(-n, ky); p = PALM[k]+n*.003+ky*.105; fg = close_on(k, into(R, p+n*.152, BASK), FING[1:], OVER, first=SPREAD, want=(0, 1, 1), loose=.5); fg[0] = (-14, -10, -6, -6, 0); return dict(k=k, fing=fg, R=R, p=p)
        if k == "r": q["basket_r"] = side
        for y in JAR_AT:       # an open or closing hand on the side of the jar, y metres above its foot; the fingers lie across its axis, thumb towards the mouth
            def on(k=k, y=y):
                r = float(np.interp(y, [b for _, b in AMPH], [a for a, _ in AMPH])); n = hv(k, 0, 0, 1.); f = hv(k, 1.); a = hv(k, 0, 1.); sl = np.arctan((np.interp(y+.03, [b for _, b in AMPH], [a for a, _ in AMPH])-np.interp(y-.03, [b for _, b in AMPH], [a for a, _ in AMPH]))/.06); ky = a*np.cos(sl)+n*np.sin(sl) if False else nrm(a*np.cos(sl)-n*np.sin(sl)*-1); R = axes(-n, ky); ko = R[:, 0]; c = PALM[k]+n*.002; p = c-ko*r-ky*y; sh = into(R, p, JAR); fg = close_on(k, sh, FING[1:], EASY if r < .06 else OVER, first=((10, 30, 10), (35, 60, 30), (-15, 0, 0)) if r < .06 else SPREAD, want=(.4, 1, 1), loose=1., thumb=(p+ky*(y+.05)-ko*0+nrm(ko*.55-f*.0-np.cross(ky, ko)*0+hv(k, -.6))*np.interp(y+.05, [b for _, b in AMPH], [a for a, _ in AMPH])) if r < .06 else None)
                if r >= .06: fg[0] = (-16, -12, -6, -8, 0)
                return dict(k=k, fing=fg, R=R, p=p)
            q["jar%02d_%s" % (round(y*100), k)] = on
        def under(k=k, y=.17):     # the palm under the lower part of the jar when it is carried crosswise, thumb towards the foot
            rr = lambda z: float(np.interp(z, [b for _, b in AMPH], [a for a, _ in AMPH])); n = hv(k, 0, 0, 1.); a = hv(k, 0, 1.); sl = np.arctan((rr(y+.03)-rr(y-.03))/.06); up = nrm(a*np.cos(sl)+n*np.sin(sl)); R = axes(-n, up); Rj = R*np.array([1, -1, -1.]); ko = R[:, 0]; p = PALM[k]+n*.002-ko*rr(y)-Rj[:, 2]*y; sh = into(Rj, p, JAR); fg = close_on(k, sh, FING[1:], OVER, first=SPREAD, want=(.4, 1, 1), loose=1.); fg[0] = (-14, -10, -6, -6, 0); return dict(k=k, fing=fg, R=Rj, p=p)
        q["under_"+k] = under
    q["goad"] = fist("r", .0115, tilt=20); q["peg"] = fist("r", .0145, tilt=14)
    def strap(): g = rod("l", .0135, tilt=14, along=.012, loose=4.); d = g["R"][:, 2]; n = g["R"][:, 0]; R = axes(-n, -d); return dict(k="l", fing=g["fing"], R=R, p=g["p"]+n*.0985+d*.548)
    q["strap"] = strap
    def grains(): k = "l"; n = hv(k, 0, 0, 1.); f = hv(k, 1.); ku = nrm(hv(k, 0, .25, 1.)); R = axes(-nrm(f+hv(k, 0, -.25)), n); e = PALM[k]+hv(k, .012, .004, .002); p = e+n*.080+R[:, 0]*.052; sh = into(R, p, smin(sround([(.118, -.080), (.128, -.066), (.142, -.045), (.158, -.020), (.170, 0), (.165, .006)]), lambda q: 9+0*q[:, 0])); sh2 = lambda v: sh(v); B_ = into(R, p-R[:, 0]*.170, sround([(.118, -.080), (.128, -.066), (.142, -.045), (.158, -.020), (.170, 0), (.165, .006)])); fg = close_on(k, B_, FING[1:], FLAT, first=SPREAD, want=(.2, 1, 1), loose=.5); fg[3], fg[4] = fg[2]+(1, 2, 1, 0, 0), fg[2]+(4, 5, 3, 0, 0); fg[0] = (-10, 0, 4, 10, 0); return dict(k=k, fing=fg, R=R, p=p)      # ring and little finger lie beside the middle one
    q["grains"] = grains
    # ---- garden and vines
    q["hookknife"] = fist("r", .0116, tilt=18)
    for k in "lr": q["long_"+k] = fist(k, .0150, tilt=17)
    for k in "lr": q["shears_"+k] = fist(k, .0112, tilt=17)
    q["sprinkler"] = fist("r", .0114, tilt=20)
    JUG = [(.040, 0), (.046, 0), (.050, .004), (.062, .020), (.083, .055), (.0960, .092), (.0985, .118), (.0940, .146), (.0800, .172), (.0580, .190), (.0400, .197)]; SB = [(.044, 0), (.062, 0), (.066, .008), (.094, .028), (.114, .056), (.124, .084), (.1255, .091), (.1215, .0935)]
    def wall(k, prof, y, turn, o=(0, 0, 0)):
        """an open hand on the outside of a turned thing (its axis is y through o), y above its foot; turn: degrees the fingers lean from straight round it (0) up towards the rim (+)"""
        rr = lambda z: float(np.interp(z, [b_ for _, b_ in prof], [a_ for a_, _ in prof])); n = hv(k, 0, 0, 1.); w = np.radians(turn); a = hv(k, -np.sin(w)*-1, np.cos(w)); sl = np.arctan((rr(y+.02)-rr(y-.02))/.04); up = nrm(a*np.cos(sl)+n*np.sin(sl)); R = axes(-n, up); ko = R[:, 0]; c0 = PALM[k]+n*.002-ko*rr(y)-up*y; p = c0-R@np.array([o[0], -o[2], o[1]]); fg = close_on(k, into(R, c0, sround(prof, 60)), FING[1:], OVER, first=SPREAD, want=(.3, 1, 1), loose=.6); fg[0] = (-14, -10, -6, -6, 0); return dict(k=k, fing=fg, R=R, p=p, c=c0)
    q["sprinkler_l"] = lambda: {n_: v_ for n_, v_ in wall("l", JUG, .040, 30).items() if n_ != "c"}
    q["seedbowl"] = lambda: {n_: v_ for n_, v_ in wall("l", SB, .046, 14).items() if n_ != "c"}
    def bunch():          # lying on the palm and the fingers, its stalk towards the fingertips
        k = "l"; n = hv(k, 0, 0, 1.); d = nrm(hv(k, 1., .62, .06)); R = axes(hv(k, 0, 1.), d); p = PALM[k]+n*.043+d*.128; bl = [(0, -.208), (.012, -.200), (.030, -.170), (.043, -.120), (.047, -.090), (.034, -.056), (.004, -.040)]; fg = close_on(k, into(R, p, sround(bl)), FING[1:], EASY, first=((0, 10, 5), (15, 25, 15)), want=(.8, 1, 1), loose=9., thumb=p-d*.115+hv(k, 0, .040, .012)); fg[4] = fg[3]+np.array([3, 2, 1, 0, 0]); return dict(k=k, fing=fg, R=R, p=p)
    q["bunch"] = bunch
    # ---- the dinner
    CP = [(.0215, 0), (.026, .0012), (.0268, .0042), (.0205, .0078), (.0140, .0105), (.0135, .0140), (.0200, .0165), (.0380, .0212), (.0520, .0300), (.0602, .0410), (.0636, .0525), (.0664, .0600), (.0646, .0626)]
    def wine(k="r", y=.0300, rr=.0525, off=(.020, -.004), turn=8.):      # the bowl lies in the fingers, the foot between ring and little finger, the thumb up its side; its own x (a handle) looks where the thumb side of the hand ends
        f, a, n = hv(k, 1.), hv(k, 0, 1.), hv(k, 0, 0, 1.); w = np.radians(turn); f, a = f*np.cos(w)-a*np.sin(w), a*np.cos(w)+f*np.sin(w); ky = nrm(n*.747+a*.667); out = nrm(-n*.667+a*.747); p = PALM[k]+hv(k, *off)+n*.0015-out*rr-ky*y; kx = nrm(out*np.cos(1.25)-f*np.sin(1.25)); R = axes(kx, ky); fg = close_on(k, into(R, p, sround(CP, 80)), FING[1:], EASY, first=((-18, -20, -10), (-6, -12, -6)), want=(.3, 1, 1), loose=3., thumb=p+nrm(out-f*.55)*.0655+ky*.050); fg[1, :3] = bend(27, 24, 11); return dict(k=k, fing=fg, R=R, p=p)
    q["wine"] = wine
    q["jug"] = fist("r", .0092, tilt=18, along=.004)
    JP = [(.0315, 0), (.0375, 0), (.0385, .0045), (.0335, .0085), (.0400, .0180), (.0545, .0380), (.0640, .0620), (.0665, .0840), (.0635, .1060), (.0550, .1270), (.0430, .1440), (.0320, .1580)]
    for y in (24, 40): q["jug_l%d" % y] = lambda y=y: {n_: v_ for n_, v_ in wall("l", JP, y/1000, 34).items() if n_ != "c"}
    def jug_u(): k = "l"; n = hv(k, 0, 0, 1.); ky = nrm(n+hv(k, .16, .05)); R = axes(hv(k, 0, 1.), ky); p = PALM[k]+hv(k, .050, .0)+n*.0015; fg = close_on(k, into(R, p, sround(JP, 60)), FING[1:], OVER, first=((-22, -14, -8), (-14, -8, -4)), want=(.6, 1, .6), loose=2.); fg[0] = (-16, -8, -4, -10, 0); return dict(k=k, fing=fg, R=R, p=p)      # the foot stands on the palm, the fingers come up round the belly
    q["jug_u"] = jug_u
    q["plectrum"] = lambda: pen("r", .0031, back=.004)
    def taper(): g = pen("r", .0032, web=(.040, .036, .022), back=-.004); d = -g["R"][:, 2]; return dict(g, R=axes(hv("r", 0, 0, 1.), d))
    q["taper"] = taper
    for k in "lr":
        def pipe(k=k, r=.0086):      # the pads of four fingers in a row on top of the pipe, the thumb under it
            from scipy.optimize import minimize
            ang = fingers((0, 0, 0), bend(22, 22, 10), bend(29, 28, 13), bend(27, 26, 12), bend(16, 16, 8)); P0 = [pad_of(k, ang, f_) for f_ in FING[1:]]; c0 = np.mean([q_[0]+q_[1]*r for q_ in P0], 0); d = nrm(hv(k, np.sin(.10), np.cos(.10))); up = nrm(np.mean([q_[1] for q_ in P0], 0)); up = nrm(up-d*(up@d)); off = lambda v: v-c0-d*((v-c0)@d)
            for i, f_ in enumerate(FING[1:], 1):
                def cost(x): a_ = ang.copy(); a_[i, 0], a_[i, 1], a_[i, 2] = x[0], x[1], x[1]*.5; c_, n_, _ = pad_of(k, a_, f_); return (off(c_+n_*(r-.0007))**2).sum()*1e5+(1-n_@up)*2+((x[0]-ang[i, 0])**2+(x[1]-ang[i, 1])**2)*1e-3
                x = minimize(cost, ang[i, :2], method="Nelder-Mead", options=dict(maxiter=400)).x; ang[i, 0], ang[i, 1], ang[i, 2] = x[0], x[1], x[1]*.5
            m = np.mean([pad_of(k, ang, f_)[0] for f_ in ("middle", "ring")], 0); p = c0+d*((m-c0)@d); i_ = pad_of(k, ang, "middle")[0]; ang = close_on(k, sd_rod(p, d, r), (), ang, thumb=p+d*((i_-p)@d+.010)+up*r); return dict(k=k, fing=ang, R=axes(np.cross(d, -up)*1., d), p=p)
        q["pipe_"+k] = pipe
    # the guards' things (cast/gear.py): origin at the butt, the pommel or the shield's lower rim
    def at_height(g, y): return dict(g, p=g["p"]-g["R"][:, 2]*y)
    q["spear"] = lambda: at_height(rod("r", .0126, tilt=14, along=.012, loose=4.), SPEAR_AT); q["vine"] = lambda: at_height(rod("r", .0135, tilt=20, along=.012, loose=4.), .20)
    def wood_sword(): g = rod("r", .0135, tilt=26, along=.012, loose=4., thumb=(.046, .004, .9)); d = g["R"][:, 2]; x = nrm(np.cross(d, g["R"][:, 0])); return at_height(dict(g, R=np.stack([x, np.cross(d, x), d], 1)), .088)      # its edge, the thing's own x, looks out over the knuckles
    q["wood_sword"] = wood_sword
    def shield(): g = rod("l", .0128, tilt=4, along=.012, loose=4.); d, n = g["R"][:, 2], g["R"][:, 0]; R = np.stack([-d, n, -np.cross(d, n)], 1); bx, by, bz = SHIELD_BAR; return dict(k="l", fing=g["fing"], R=R, p=g["p"]-R@np.array([bx, -bz, by]))      # the bar lies fore and aft in the hanging fist, the shield outside the knuckles
    q["shield"] = shield
    for n_, f_ in q.items():
        if (names and n_ in names) or (not names and n_ not in G): G[n_] = f_(); print("grip", n_, (G[n_]["fing"]+np.array([[0]*5]+[[33, 28, 17, 0, 0]]*4)).round(0).tolist())
    store(G); return G
def hand_from(g, Ro, po):
    """hand turn and the point to aim at, for a thing standing at Ro (F,3,3), po (F,3)"""
    Ro = np.asarray(Ro, float); Ro = Ro[None] if Ro.ndim == 2 else Ro; return dict(R=mm(Ro, np.tile(g["R"].T, (len(Ro), 1, 1))), p=np.asarray(po, float), pt=np.asarray(g["p"]))
def store(G): np.savez(KEEP+".part.npz", **{n+"."+q: g[q] for n, g in G.items() for q in ("k", "fing", "R", "p")}); os.replace(KEEP+".part.npz", KEEP)
def load():
    z = np.load(KEEP); G = {}
    for q in z.files: n, a = q.rsplit(".", 1); G.setdefault(n, {})[a] = str(z[q]) if a == "k" else z[q]
    return G
def picture(out, items, az=(0, 90, 180, 270), zoom=9., px=150, per=2):
    """items: (grip, [(verts, faces, colour)] in the thing's own axes) seen from the palm, sides and back; the hand hangs down, fingers at the bottom"""
    from sheet import draw, SC; cells = []
    for g, th in items:
        k = g["k"]; h = HM[k]; m = np.zeros(len(s.body), bool); m[h.idx] = True; inv = -np.ones(len(m), int); inv[h.idx] = np.arange(m.sum()); F_ = np.array([inv[list(q)] for q in s.faces if m[q].all()]); v = h.pose(g["fing"]); c = H[ix["middle_01_"+k]]; base = 90 if k == "l" else -90
        for a in az: cells.append(([(v, F_, SC, True)]+[(np.asarray(x[0])@g["R"].T+g["p"], x[1], x[2], False) for x in th], c, -base+a if False else a+(-90 if k == "l" else 90), zoom))
    draw(out, cells, len(az)*max(1, min(per, len(items))), 1.6, 1.7, px, 8, clip=True)

# ---------------------------------------------------------------- shared by the clips that hold something
def frames(kx, ky, F=None):
    """axes() per frame: directions of the thing's own x and y in the room"""
    ky = nrm(np.atleast_2d(np.asarray(ky, float))); kx = np.atleast_2d(np.asarray(kx, float)); kx, ky = np.broadcast_arrays(kx, ky); kx = nrm(kx-ky*dot(kx, ky)[:, None]); R = np.stack([kx, np.cross(ky, kx), ky], -1); return R if F is None else fr(R if len(R) > 1 else R[0], F, (3, 3)).copy()
def spot(kind, at, **k): return dict(kind=kind, at=rnd(axg(np.asarray(at, float))), **k)
def table(top, edge, depth=.70, width=1.5, kind="table", thick=.05): return dict(kind=kind, at=rnd([0, top-thick/2, edge+depth/2]), size=[width, thick, depth], top=top, edge=edge)
def on_page(Rt, pt, q):
    """points written in the tablets' own coordinates -> room"""
    q = np.asarray(q, float); return pt+mv(Rt, np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1))
def page_dir(Rt, q): q = np.asarray(q, float); return mv(Rt, np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1))
def writing(F, marks, seed, w=.004):
    """a point that writes small letters along lines, lifting between words. marks: [(start, end, (x0, y), (x1, y))...]; returns x, y and height above the page"""
    f = np.arange(F)/FPS; T = F/FPS; pts = []; r = np.random.default_rng(seed)
    for a, b, p, q in marks:
        n = max(2, int(round((b-a)/.62))); u = np.linspace(0, 1, n+1)
        for i in range(n): x0 = p[0]+(q[0]-p[0])*u[i]; x1 = p[0]+(q[0]-p[0])*(u[i+1]-.12/n); ta = a+(b-a)*u[i]; tb = a+(b-a)*(u[i+1]-.22/n); pts += [(ta, (x0, p[1], 0)), (tb, (x1, q[1], 0))]+([(tb+(b-a)*.11/n, ((x1+p[0]+(q[0]-p[0])*u[i+1])/2, p[1], .0035))] if i < n-1 else [])
    o = keys(F, pts, True, "mj"); down = np.zeros(F)
    for a, b, p, q in marks: down = np.maximum(down, mj((f-a)/.12)*mj((b-f)/.12))
    j = 2*np.pi*f; o[:, 0] += down*w*.35*np.sin(j*4.1*round(T)/T+seed); o[:, 1] += down*w*(.55*np.sin(j*5*round(T)/T)+.35*np.sin(j*3*round(T)/T+1.3)); return o, down
MOUTH = H[ix["head"]]+np.array([0, -.113, -.0325])
def run(CL, names):
    from poses import make
    for n in names or list(CL):
        c, F, loop, meta, *e = CL[n](); st = meta.pop("_still", None); R, t, D = make(n, c, F, loop, meta, *(e or [None, None, meta.pop("_step", "lr")]))
        if st:
            P, _ = s.fk(R, t)
            for k, q in zip("lr", st): d = np.linalg.norm(np.diff(P[:, ix["foot_"+k]], axis=0, append=P[:1, ix["foot_"+k]]), axis=1); ok = q & np.roll(q, -1); print("   foot %s: moves %.2f mm a picture at most while planted" % (k, d[ok].max()*1e3))
if __name__ == "__main__":
    from sheet import props; names = sys.argv[2:]; G = make_all(names); names = names or list(G); PR = props(); base = lambda n: dict(wine="cup", jug_l24="jug", jug_l40="jug", jug_u="jug").get(n, n.split("_")[0])
    picture(sys.argv[1], [(G[n], [(v, f, c) for v, f, c in PR.get(n, PR.get(base(n), []))]) for n in names], az=(0, 60, 120, 200, 280))
