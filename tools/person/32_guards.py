"""The guards: arms (upper body only: spear upright in the right hand, shield on the left arm), stick (upper body only: the captain's vine stick), guard, command (the captain at a post), drill. 32_guards.py [name ...]
What they hold is in cast/gear.py; the drawing code gives the captain stick for arms and command for guard (people.json, own)."""
import importlib; from poses import *; from grips import *; from fist import turned, slid, HELD_AT, SPEAR_AT, VINE_AT, VINE_END, HILT_AT; U = importlib.import_module("26_upper"); over_idle, GL, LOW, I_ = U.over_idle, U.GL, U.LOW, U.I_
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
def ease(c, F, k, n, g, Ro, po, mail=.03, poles=None, step=12, span=180, near=0, say=True, slack=(9., 6.)):
    """what the hand holds stays where it is; the hand is turned round it and the elbow moved until the wrist is nearly straight all through the clip -> grip, elbow direction (chest axes)"""
    fs = np.linspace(0, F-1, min(F, 9)).astype(int); m = len(fs); sg = SG[k]; poles = poles if poles is not None else [np.array([sg*o, q, -1.]) for o in (-.25, .1, .45, .9, 1.5) for q in (.15, .6, 1.1, 1.8)]; degs = np.arange(-span, span+.1, step)+near; Ro, po = fr(Ro, F, (3, 3))[fs], fr(po, F, (3,))[fs]; pick = lambda v: {q: (pick(w) if isinstance(w, dict) else w[fs] if isinstance(w, np.ndarray) and w.ndim and len(w) == F else w) for q, w in v.items()}; cc = pick(c); cc["loop"] = False; o = "r" if k == "l" else "l"
    if "R" not in cc.get("arm_"+o, {}): cc["arm_"+o] = ARM0(o)
    many = lambda v, r: {q: (many(w, r) if isinstance(w, dict) else np.tile(w, (r,)+(1,)*(w.ndim-1)) if isinstance(w, np.ndarray) and w.ndim and len(w) == m else w) for q, w in v.items()}; cases = [(d, p) for d in degs for p in poles]; best = None
    for i in range(0, len(cases), 240):
        part = cases[i:i+240]; hs = [hand_from(turned(n, g, d), Ro, po) for d, _ in part]; arm = dict(R=np.concatenate([h["R"] for h in hs]), p=np.concatenate([h["p"] for h in hs]), pt=hs[0]["pt"]*0+H[ix["hand_"+k]], pole=np.repeat(np.array([p for _, p in part]), m, 0), shrug=c["arm_"+k].get("shrug", 0.) if isinstance(c.get("arm_"+k, {}).get("shrug", 0.), float) else 0.)
        arm["p"] = np.concatenate([h["p"]+mv(h["R"], H[ix["hand_"+k]]-h["pt"]) for h in hs]); q = many(cc, len(part)); q["arm_"+k] = arm; D = solve(q, m*len(part))[2]["arm_"+k]; tw = (D["twist"]+180) % 360-180; e = (np.maximum(np.abs(D["flex"])-slack[0], 0)/7)**2+(np.maximum(np.abs(D["dev"])-slack[1], 0)/4.5)**2+(D["flex"]/40)**2+(D["dev"]/30)**2+(tw/42)**2+(np.maximum(mail-D["gap"], 0)*70)**2+(D["over"]*100)**2; e = e.reshape(len(part), m); w = np.array([np.linalg.norm(nrm(p)-nrm(np.array([sg*.3, .5, -1.])))*.5 for _, p in part]); e = e.mean(1)+.6*e.max(1)+w; j = int(e.argmin())
        if best is None or e[j] < best[0]: s_ = slice(j*m, j*m+m); best = (e[j], part[j], {q_: (float(np.min(D[q_][s_] if q_ != "twist" else tw[s_])), float(np.max(D[q_][s_] if q_ != "twist" else tw[s_]))) for q_ in ("twist", "flex", "dev", "gap", "elbow")})
    _, (d, p), h = best
    if say: print("   %s %s turned %d, elbow towards %s: cost %.2f, twist %.0f..%.0f bend %.0f..%.0f side %.0f..%.0f elbow %.0f..%.0f room %.0f mm" % (k, n, d, np.round(p, 1).tolist(), best[0], *h["twist"], *h["flex"], *h["dev"], *h["elbow"], h["gap"][0]*1e3))
    return turned(n, g, d), np.array(p), best[0]
def hold_arm(c, F, k, n, g, Ro, po, seed, shrug=0., **kw):
    c["arm_"+k] = dict(shrug=shrug); g, pole, _ = ease(c, F, k, n, g, Ro, po, **kw); c["arm_"+k] = dict(hand_from(g, Ro, po), pole=pole, shrug=shrug); c["fing_"+k] = fing(g, F, seed); return g
def loose_arm(c, F, k, p, pole, twist=0., flex=4., dev=2., shrug=0., pt=None):
    """a bare hand at a place, its wrist as good as straight: the hand follows the forearm"""
    q = H[ix["hand_"+k]] if pt is None else pt; a = dict(p=p, pt=q, R=np.tile(I3, (F, 1, 1)), pole=np.array(pole, float), shrug=shrug); f0 = LEN["upperarm"+k]["f0"]; B = HB[k]
    for _ in range(4):
        D = solve(dict(c, **{"arm_"+k: a, "arm_"+("r" if k == "l" else "l"): ARM0("r" if k == "l" else "l") if "R" not in c.get("arm_"+("r" if k == "l" else "l"), {}) else c["arm_"+("r" if k == "l" else "l")]}), F); R, t, _ = D; P, _ = s.fk(R, t); S0, E, W = (P[:, ix[n_+"_"+k]] for n_ in ("upperarm", "lowerarm", "hand")); u = nrm(W-S0); n0 = nrm((E-S0)-u*dot(E-S0, u)[:, None]); _, Rl, _, _ = two_bone("upperarm"+k, S0, W, n0); Rw = mm(rot(B["a"], flex*(1 if k == "r" else -1)), rot(B["n"], dev*(1 if k == "r" else -1))); a = dict(a, R=mm(mm(Rl, np.tile(Rw, (F, 1, 1)) if Rw.ndim == 2 else np.tile(Rw[0], (F, 1, 1))), rot(f0, twist*np.ones(F))))
    return a
SIDE = np.array([-1., .25, 0])
def spear_arm(c, F, b, hand, up, seed, at):
    """the spear by a point of its shaft and the way it stands; at = how high on the shaft the fist is"""
    g = slid(G["spear"], at-SPEAR_AT); ky = nrm(np.asarray(up, float)); Ro = mm(frames(SIDE, ky, F), rotvec(noise(F, seed, .4, 1, 4, 3))); po = hand-Ro[:, :, 2]*at; return hold_arm(c, F, "r", "spear", g, Ro, po, seed+1, shrug=.7*b)
def shield_arm(c, F, b, at, R, seed, shrug=-1., **kw):
    """the shield by the middle of its grip bar"""
    g = G["shield"]; bx, by, bz = SHIELD_BAR; Ro = mm(fr(R, F, (3, 3)), rotvec(noise(F, seed, .7, 1, 4, 3))); po = at-mv(Ro, np.array([bx, -bz, by])); return hold_arm(c, F, "l", "shield", g, Ro, po, seed+1, shrug=shrug+.7*b, **kw)
# ---------------------------------------------------------------- on the round
CARRY_AT, POST_AT = 1.12, 1.235
def arms():
    """spear upright before the right shoulder, shield at the left side by its bar; he looks about a little"""
    c, F, b, *_ = over_idle(-1.5+2.5*GL(360, 4.2, 8.2), .5, .6, (15*GL(360, 4.2, 8.2)-4-10*GL(360, 9.0, 11.4), 2, 0), 321); hr = chest_path(c, F, np.array([-.300, -.310, 1.235]), .9); g = spear_arm(c, F, b, hr, (-.030, .050, 1.), 3210, CARRY_AT); hl = chest_path(c, F, np.array([.366, -.105, .872]), .85); s_ = shield_arm(c, F, b, hl, shield_at(92., 0., 0.), 3215, span=30, step=6)
    return c, F, True, dict(layer="upper", holds=[holding("spear", g), holding("shield", s_)])
def stick():
    """the vine stick in the right hand, pointing ahead; the left hand at the pommel side of his belt"""
    c, F, b, *_ = over_idle(1.5-3*GL(360, 3.4, 7.0), -.5, -.5, (-16*GL(360, 3.4, 7.0)+5+13*GL(360, 8.6, 11.2), 1, 0), 322); hr = chest_path(c, F, np.array([-.352, -.150, .850]), .9)+noise(F, 3221, .004, 1, 4, 3); g = G["vine"]; ky = nrm(np.array([.21, -1., .02])); Ro = mm(frames(np.array([-1., 0, 0]), ky, F), rotvec(noise(F, 3222, 1.6, 1, 5, 3))); po = hr-mv(Ro, HELD_AT("vine")); g = hold_arm(c, F, "r", "vine", g, Ro, po, 3223, shrug=.7*b)
    c["arm_l"] = loose_arm(c, F, "l", chest_path(c, F, np.array([.258, -.150, .902]), .85)+noise(F, 3224, .005, 1, 3, 3), (.45, 1., -.3), twist=-12., flex=8., dev=3., shrug=.7*b); c["fing_l"] = EASY*.55+fingers((8, 10, 8), bend(44, 44, 24), bend(50, 50, 27), bend(54, 54, 29), bend(56, 54, 28))*.45+noise(F, 3226, 2., 1, 4, 25).reshape(F, 5, 5)*FM
    return c, F, True, dict(layer="upper", holds=[holding("vine", g)])
# ---------------------------------------------------------------- at a post
def stance(l, r): return dict(foot_l=put_foot(*l), foot_r=put_foot(*r))
SHIELD_G = np.array([.455, -.330, 0.]); RIM = np.array([-.030, -.0662, 1.1874])      # where the shield stands; the middle of its rolled edge a little to the right of the top
def guard(F=600):
    """20 s at a post: spear foot on the ground, the left hand on the rim of the shield that stands beside him; the weight goes over once and back, he looks left, ahead, right"""
    sh = keys(F, [(0, 0), (6.4, 0), (8.2, 1), (15.6, 1), (17.6, 0)]); lk = soft(np.stack([keys(F, [(0, 2), (2.6, 3), (3.7, 34), (6.3, 36), (7.6, 4), (10.6, 2), (11.7, -36), (14.2, -38), (15.4, -5), (18.6, 2)]), keys(F, [(0, 1), (3.7, -1), (6.3, 1), (7.6, 2), (11.7, 0), (14.2, 1), (15.4, 3)])], 1), 3)
    c, b = standing(F, 323, .60-.28*lag(sh, .12), 5, feet=stance((.130, -.050, 17), (-.135, .010, -20)), lean=-1.2, croll=.8-1.6*sh, cyaw=.10*lk[:, 0], look=(.86*lk[:, 0], lk[:, 1], 0), hips=(0, 0), bend=.9975)
    ft = np.array([-.368, -.355, 0.]); top = chest_path(c, F, np.array([-.346, -.325, POST_AT]), .10); ky = nrm(top-ft); g = slid(G["spear"], POST_AT-SPEAR_AT); Ro = frames(SIDE, ky, F); po = np.tile(ft, (F, 1)); g = hold_arm(c, F, "r", "spear", g, Ro, po, 3231, shrug=.6*b)
    Rs = shield_at(GUARD_YAW, 5.); q = G["rim"]; Ro = np.stack([-Rs[:, 2], -Rs[:, 1], -Rs[:, 0]], 1); po = SHIELD_G+Rs@RIM; best = None
    fs = np.linspace(0, F-1, 10).astype(int); few = {n_: ({m_: (w[fs] if isinstance(w, np.ndarray) and w.ndim and len(w) == F else w) for m_, w in v.items()} if isinstance(v, dict) else v[fs] if isinstance(v, np.ndarray) and v.ndim and len(v) == F else v) for n_, v in c.items()}
    for turn in range(-30, 31, 5):       # which way over the edge the hand lies
        for o_ in (.1, .4, .7, 1., 1.4, 2., 3.):
            for k_ in (.1, .5, .9, 1.6):
                T = axang(Rs[:, 2], turn)@Ro; a = dict(hand_from(q, np.tile(T, (len(fs), 1, 1)), np.tile(po, (len(fs), 1))), pole=np.array([o_, k_, -1.]), shrug=.6); D = solve(dict(few, loop=False, arm_l=a), len(fs))[2]["arm_l"]; tw, fl, dv = (D["twist"]+180) % 360-180, D["flex"], D["dev"]; e = ((tw/42)**2+(np.maximum(np.abs(fl)-9, 0)/7)**2+(np.maximum(np.abs(dv)-6, 0)/4.5)**2+(fl/40)**2+(np.maximum(.03-D["gap"], 0)*70)**2).max()+(turn/30)**2*.4+o_*.15+k_*.1
                if best is None or e < best[0]: best = (e, turn, o_, k_, np.abs(tw).max(), np.abs(fl).max(), np.abs(dv).max())
    print("   l rim turned %d, elbow %.1f %.1f: cost %.2f twist %.0f bend %.0f side %.0f" % (best[1], best[2], best[3], best[0], *best[4:])); T = axang(Rs[:, 2], best[1])@Ro; c["arm_l"] = dict(hand_from(q, np.tile(T, (F, 1, 1)), np.tile(po, (F, 1))), pole=np.array([best[2], best[3], -1.]), shrug=.4+.6*b); c["fing_l"] = fing(q, F, 3233)
    return c, F, True, dict(holds=[holding("spear", g, planted=rnd(axg(ft)))], lies=[dict(prop="shield", on="floor", at=rnd(axg(SHIELD_G)), quaternion=quat_g(Rs))])
GUARD_YAW = 24.
def command(F=540):
    """the captain at a post: feet apart, the stick across his thighs in both fists; he looks along the yard and twice lets it drop back against his thighs"""
    tap = bump_at(F, 9.3, 1, .16)+bump_at(F, 10.25, .7, .16); lk = soft(np.stack([keys(F, [(0, -4), (2.0, -6), (3.2, -38), (5.6, -40), (7.0, 0), (11.4, 2), (12.6, 32), (15.0, 34), (16.6, -4)]), keys(F, [(0, 1), (3.2, 0), (7.0, 4), (9.0, 9), (10.6, 8), (12.6, 0), (15.0, 1)])], 1), 3); c, b = standing(F, 324, .5+.12*np.sin(2*np.pi*np.arange(F)/F), 5, feet=stance((.165, -.030, 20), (-.165, .015, -21)), lean=-1.6, croll=0., cyaw=.10*lk[:, 0], look=(.86*lk[:, 0], lk[:, 1], 0), bend=.9965)
    mid = chest_path(c, F, np.array([0., -.268, .925]), .8)+np.array([0, -.010, .030])*tap[:, None]; ky = nrm(np.array([1., -.02, .03])); Ro = mm(frames(np.array([0, .3, 1.]), ky, F), rotvec(noise(F, 3242, .5, 1, 4, 3))); po = mid-mv(Ro, (HELD_AT("vine")+HELD_AT("vine_end"))/2); g = hold_arm(c, F, "r", "vine", G["vine"], Ro, po, 3241, shrug=.6*b); hold_arm(c, F, "l", "vine_end", G["vine_end"], Ro, po, 3244, shrug=.6*b)
    return c, F, True, dict(holds=[holding("vine", g)])
# ---------------------------------------------------------------- at the practice post
YAW_S = 1.; POST = np.array([0, -.90, 0.]); LONG = .620
def follow(c, F, k, hands, mail=.03, step=5, poles=None, pace=34.):
    """a hand that moves: hands(fs) gives for some pictures every way it may hold on, (n, ways, 3, 3) turns and (n, 3) wrists per way; ways and elbows are chosen together for the whole clip, so that the wrist stays nearly straight and nothing flips. -> way per picture sampled, elbow directions, cost"""
    sg = SG[k]; poles = poles or [np.array([sg*o, q, d]) for o in (-.15, .3, .9, 1.8, 3.2) for q in (.1, .8, 1.7) for d in (-1., -.2)]; np_ = len(poles); fs = np.arange(0, F, step); m = len(fs); Rh, W = hands(fs); nw = Rh.shape[1]; n = nw*np_; costs = np.zeros((m, n)); info = np.zeros((m, n, 3)); PA = np.array([nrm(p) for p in poles])
    for i, f in enumerate(fs):
        many = {q: ({a: (np.repeat(w[f:f+1], n, 0) if isinstance(w, np.ndarray) and w.ndim and len(w) == F else w) for a, w in v.items()} if isinstance(v, dict) else np.repeat(v[f:f+1], n, 0) if isinstance(v, np.ndarray) and v.ndim and len(v) == F else v) for q, v in c.items()}
        D = solve(dict(many, loop=False, **{"arm_"+k: dict(R=np.repeat(Rh[i], np_, 0), p=np.repeat(W[i], np_, 0), pt=H[ix["hand_"+k]], pole=np.tile(np.array(poles), (nw, 1)))}), n)[2]["arm_"+k]; tw = (D["twist"]+180) % 360-180; info[i] = np.stack([tw, D["flex"], D["dev"]], 1)
        costs[i] = (np.maximum(np.abs(D["flex"])-10, 0)/6)**2+(np.maximum(np.abs(D["dev"])-7, 0)/4)**2+(D["flex"]/40)**2+(D["dev"]/30)**2+(tw/55)**2+(np.maximum(np.abs(tw)-70, 0)/12)**2+(np.maximum(mail-D["gap"], 0)*60)**2+(D["over"]*120)**2
    pd = (np.degrees(np.arccos(np.clip(PA@PA.T, -1, 1)))/pace)**2*.5; best = None; links = []
    for i in range(m): A = np.einsum("aji,bjk->abik", Rh[i-1], Rh[i]); links.append((np.degrees(np.arccos(np.clip((np.trace(A, axis1=2, axis2=3)-1)/2, -1, 1)))/pace)**2)
    tie = [(l[:, None, :, None]+pd[None, :, None, :]).reshape(n, n) for l in links]
    for st in np.argsort(costs[0])[:10]:
        V = np.full(n, 1e9); V[st] = costs[0][st]; back = []
        for i in range(1, m): L = tie[i]+V[:, None]; back.append(L.argmin(0)); V = L.min(0)+costs[i]
        V = V+tie[0][:, st]; j = int(V.argmin())
        if best is None or V[j] < best[0]:
            path = [j]
            for b_ in back[::-1]: path.append(int(b_[path[-1]]))
            best = (V[j], path[::-1])
    w = np.array([info[i, j] for i, j in enumerate(best[1])]); print("   %s path cost %.1f: twist %.0f..%.0f bend %.0f..%.0f side %.0f..%.0f" % (k, best[0], w[:, 0].min(), w[:, 0].max(), w[:, 1].min(), w[:, 1].max(), w[:, 2].min(), w[:, 2].max())); return fs, [j//np_ for j in best[1]], [poles[j % np_] for j in best[1]], best[0]
def drill(F=330):
    """11 s at a post .9 m ahead: a thrust from below past the shield, a cut from above, a low thrust, then back behind the shield to breathe"""
    f = np.arange(F)/FPS; H1, H2, H3 = .95, 2.75, 4.45; drive = keys(F, [(0, .1), (H1-.38, 0), (H1, 1), (H1+.16, 1), (H1+.62, .05), (H2-.42, 0), (H2, .72), (H2+.15, .72), (H2+.70, .05), (H3-.40, 0), (H3, 1), (H3+.17, 1), (H3+.70, 0), (6.6, -.25), (9.6, -.25), (10.6, .1)]); rest_ = keys(F, [(0, 0), (H3+.9, 0), (6.5, 1), (9.4, 1), (10.5, 0)]); low = keys(F, [(0, 0), (H3-.6, 0), (H3, 1), (H3+.2, 1), (H3+1.0, 0)]); wind = keys(F, [(0, 0), (H2-.95, 0), (H2-.36, 1), (H2, -.6), (H2+.2, -.6), (H2+.8, 0)])
    br = np.sin(2*np.pi*7*np.arange(F)/F); c, b = standing(F, 325, .50+.24*drive-.05*rest_, 7, feet=stance((.105, -.110, 6), (-.135, .345, -48)), lean=5+9*drive+7*low+2*rest_-1.2*br*rest_, yaw=-24+13*drive, cyaw=-8+27*drive-20*wind, croll=2*wind, look=(23-31*drive*.8+14*wind+keys(F, [(0, 0), (6.8, 0), (7.6, 16), (8.6, 18), (9.6, 0)]), 2-6*drive*.4+7*low+6*rest_*.4, 0), bend=.955-.012*low, still=1.3)
    v = lambda *q: np.array(q, float); near = lambda x, z: POST+v(x, .080, z); reach = LONG-HILT_AT
    ready, up0 = v(-.300, -.100, 1.060), nrm(v(.08, -.80, .55)); aim1, aim3 = nrm(v(.26, -1., .36)), nrm(v(.24, -1., .04)); h1, h3 = near(.005, 1.245)-aim1*reach, near(.015, .865)-aim3*reach; cut = nrm(v(.20, -.62, .74)); h2 = near(-.005, 1.640)-cut*.585; down = nrm(v(.15, -.95, -.10))
    K_ = [(0, ready, up0), (H1-.36, ready+v(.005, .060, -.020), nrm(up0*.35+aim1*.65)), (H1, h1, aim1), (H1+.12, h1, aim1), (H1+.60, ready, up0), (H2-.80, ready+v(-.02, .03, .22), nrm(v(.16, -.35, .92))), (H2-.34, v(-.330, .020, 1.470), nrm(v(.22, .30, .93))), (H2, h2, cut), (H2+.12, h2+v(.003, 0, -.005), cut), (H2+.62, ready+v(-.01, 0, .04), up0), (H3-.38, ready+v(0, .070, -.060), nrm(up0*.25+aim3*.75)), (H3, h3, aim3), (H3+.13, h3, aim3), (H3+.72, ready, up0), (6.5, v(-.340, .000, .815), down), (9.4, v(-.340, .000, .819), down), (10.5, ready, up0)]
    c["arm_l"], c["arm_r"] = ARM0("l"), ARM0("r"); g = G["wood_sword"]; hp = soft(keys(F, [(k_[0], k_[1]) for k_ in K_], True, "pc"), .8)+np.stack([0*f, 0*f, .007*br*rest_], 1); way = nrm(soft(keys(F, [(k_[0], k_[2]) for k_ in K_], True, "pc"), .8)); R0 = frames(np.array([1., .02, .1]), way, F); rolls = np.arange(0, 360, 12)
    def hands(fs): Ro = np.einsum("fij,ajk->faik", R0[fs], np.stack([axang(Z, a) for a in rolls])); Rh = Ro@g["R"].T; return Rh, hp[fs][:, None]-Ro[:, :, :, 2]*HILT_AT+np.einsum("faij,j->fai", Rh, H[ix["hand_r"]]-g["p"])
    fs, way_, el, _ = follow(c, F, "r", hands); ts = fs/FPS; un = np.degrees(np.unwrap(np.radians(rolls[way_].astype(float)))); un = soft(keys(F, list(zip(ts, un)), True, "pc"), 3.); pole = soft(keys(F, [(a, nrm(p)) for a, p in zip(ts, el)], True, "pc"), 4.); Ro = mm(R0, rot(Z, un)); c["arm_r"] = dict(hand_from(g, Ro, hp-Ro[:, :, 2]*HILT_AT), pole=pole); c["fing_r"] = fing(g, F, 3251)
    sy = soft(keys(F, [(0, 14), (H1-.1, 22), (H1+.2, 22), (H1+.7, 14), (H2-.36, 8), (H2, 20), (H2+.7, 14), (H3-.12, 22), (H3+.2, 22), (H3+.8, 16), (6.6, 26), (9.4, 27), (10.5, 14)]), 2); bar = keys(F, [(0, (.225, -.370, 1.060)), (H1-.12, (.305, -.515, 1.015)), (H1+.2, (.305, -.515, 1.015)), (H1+.7, (.225, -.370, 1.060)), (H2-.36, (.215, -.370, 1.090)), (H2, (.280, -.450, 1.045)), (H2+.7, (.225, -.370, 1.060)), (H3-.14, (.300, -.500, .955)), (H3+.24, (.300, -.500, .955)), (H3+.8, (.235, -.370, 1.040)), (6.6, (.290, -.290, .970)), (9.4, (.295, -.285, .972)), (10.5, (.225, -.370, 1.060))], True, "pc"); Rs = mm(rot(Z, sy), rot(X, -3.+0*f)); bar = soft(bar, 1.)+np.stack([0*f, 0*f, .006*br*rest_], 1)
    bx, by, bz = SHIELD_BAR; pl = bar-mv(Rs, np.array([bx, -bz, by])); best = None
    for turn in (-76, -70, -64):
        q = turned("shield", G["shield"], turn); hf = lambda fs, q=q: ((Rs[fs]@q["R"].T)[:, None], (pl[fs]+np.einsum("fij,j->fi", Rs[fs]@q["R"].T, H[ix["hand_l"]]-q["p"]))[:, None]); a_ = follow(c, F, "l", hf)
        if best is None or a_[3] < best[0]: best = (a_[3], q, a_[2], turn)
    gs = best[1]; print("   shield turned", best[3]); pl_ = soft(keys(F, [(a, nrm(p)) for a, p in zip(ts, best[2])], True, "pc"), 4.)
    for _ in range(4):       # the shield swings with the forearm instead of bending the wrist
        D = solve(dict(c, arm_l=dict(hand_from(gs, Rs, pl), pole=pl_)), F)[2]["arm_l"]; over_ = np.sign(D["dev"])*np.maximum(np.abs(D["dev"])-5, 0); sy = soft(sy+YAW_S*over_, 3.); Rs = mm(rot(Z, sy), rot(X, -3.+0*f)); pl = bar-mv(Rs, np.array([bx, -bz, by])); print("   shield yaw %.0f..%.0f, sideways %.0f..%.0f" % (sy.min(), sy.max(), D["dev"].min(), D["dev"].max()), np.round(D["dev"][::30]).astype(int), np.round(D["flex"][::30]).astype(int), np.round(sy[::30]).astype(int))
    c["arm_l"] = dict(hand_from(gs, Rs, pl), pole=pl_); c["fing_l"] = fing(gs, F, 3255)
    return c, F, True, dict(works_on=[spot("post", POST, top=1.75, note="a post as thick as a thigh or less, r .075")], holds=[holding("wood_sword", g), holding("shield", gs)], moments=dict(hit=[H1, H2, H3], note="the sword is on the post at these seconds"))
UP_, FULL = dict(arms=arms, stick=stick), dict(guard=guard, command=command, drill=drill)
if __name__ == "__main__":
    for n in sys.argv[1:] or list(UP_)+list(FULL):
        if n in UP_: c, F, loop, meta = UP_[n](); c["loop"] = True; R, t, D = solve(c, F); R[:, LOW] = I_["R"][:, LOW]; t = I_["t"].copy(); check(n, R, t, D, True, "", solids=()); save(n, R, t, True, **meta)
        else: run(FULL, [n])
