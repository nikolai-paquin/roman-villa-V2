"""The closed fist of the guards, found as a whole: where the handle lies in the palm, all five fingers with their spread, and the thumb over the forefinger. The skin of the six men is used, not a model of it.
fist(k, sd, ...) -> ang (5,5) for finger_L, R, p: the handle's axes (z along it, out on the thumb side) and a point of its middle line in the rest hand."""
from motion import *
import json; _g = os.path.join(HERE, "../../sources/person/build/gear/gear.json"); SHIELD_BAR = json.load(open(_g))["bar"] if os.path.exists(_g) else [0, .6, .02]
from scipy.optimize import least_squares
SIX = ("captain", "guard1", "guard2", "guard3", "guard4", "guard5"); CAST = os.path.join(BASE, "cast"); REAL_BEND = np.array([33., 28., 17.])
def men(): return np.mean([np.load(os.path.join(CAST, w, "skel.npz"))["body"] for w in SIX], 0)
softmin = lambda d, t=.0006: -t*np.log(np.exp(-(d-d.min())/t).sum())+d.min()
class Hand:
    def __init__(h, k, body=None):
        m = HM[k]; h.k = k; whole = men() if body is None else body; B = HB[k]; h.B = B["B"]; fc = np.concatenate([s.faces[:, [0, 1, 2]], s.faces[:, [0, 2, 3]]]); nn = np.zeros_like(whole); q = np.cross(whole[fc[:, 1]]-whole[fc[:, 0]], whole[fc[:, 2]]-whole[fc[:, 0]]); [np.add.at(nn, fc[:, i], q) for i in range(3)]; nn = nrm(nn)[m.idx]; out = np.array([s.rest[b, :3, 2] for b in m.b]); out[0] = B["n"]
        for i, f in enumerate(FING):      # which way the soft side of every joint looks
            for j in range(3): b = 1+i*3+j; q = s.rest[m.b[b], :3, :3]; c = (m.v[m.seg == b]-H[m.b[b]]).mean(0); z = q[:, 2]; out[b] = z if z@B["n"] > 0 or f == "thumb" else -z
        if (out[3]@B["n"]) < 0: out[1:4] *= -1
        soft_ = (nn*out[m.seg]).sum(1) > -.35; h.idx = m.idx[soft_]; h.v = whole[h.idx]; h.b = m.b; h.W = m.W[soft_]; h.sg = m.seg[soft_]; h.h0 = H[ix["hand_"+k]]; h.loc = (h.v-h.h0)@h.B      # f, a, n from the wrist
        h.seg = {(f, j): np.where(h.sg == 1+FING.index(f)*3+j-1)[0] for f in FING for j in (1, 2, 3)}; palm = h.sg == 0; full = whole[m.idx]; L = h.loc; h.pulp = {}
        h.heads = np.where(palm & (L[:, 2] > .004) & (L[:, 0] > .070))[0]; h.heel = np.where(palm & (L[:, 2] > .004) & (L[:, 0] > .025) & (L[:, 0] < .070) & (L[:, 1] < -.008))[0]; h.palm = np.where(palm)[0]
        h.caps = {}
        for (f, j) in h.seg:        # every joint as a capsule in its own bone's frame
            b = ix["%s_0%d_%s" % (f, j, k)]; A = s.rest[b, :3, :3]; d = (full[m.part(f, j)]-H[b])@A; near = (d[:, 1] > -.001) | (j == 1); d = d[near]; lo, hi = np.percentile(d[:, 1], [6, 97]); c = (d.max(0)+d.min(0))/2; c[0] = np.median(d[:, 0]); r = min(np.ptp(np.percentile(d[:, 0], [4, 96])), np.ptp(np.percentile(d[:, 2], [4, 96])))/2; h.caps[f, j] = (b, H[b]+A@np.array([c[0], max(lo, 0)+(0 if j > 1 else .004), c[2]]), H[b]+A@np.array([c[0], hi-(r*.9 if j == 3 else 0), c[2]]), r)
    def pose(h, ang):
        L = finger_L(h.k, ang); R = {h.b[0]: I3}; T = {h.b[0]: np.zeros(3)}
        for b in h.b[1:]: p = s.par[b]; R[b] = R[p]@L[b][0]; pos = R[p]@H[b]+T[p]; T[b] = pos-R[b]@H[b]
        RR = np.stack([R[b] for b in h.b]); TT = np.stack([T[b] for b in h.b]); M = (h.W@RR.reshape(len(h.b), 9)).reshape(-1, 3, 3); return (M@h.v[:, :, None])[:, :, 0]+h.W@TT, R, T
    def cap(h, key, R, T): b, a, e, r = h.caps[key]; return R[b]@a+T[b], R[b]@e+T[b], r
def sd_caps(v, caps):
    o = np.full(len(v), 9.)
    for a, b, r in caps: q = b-a; o = np.minimum(o, np.linalg.norm(v-(a+np.clip((v-a)@q/(q@q), 0, 1)[:, None]*q), axis=1)-r)
    return o
LIM = np.array([[0, 92], [5, 108], [2, 58], [-16, 16], [-9, 9]], float); TLIM = np.array([[-22, 34], [-12, 52], [-10, 66], [-34, 34], [-30, 30]], float)
def unpack(x): ang = x[4:].reshape(5, 5).copy(); ang[1:, :3] -= REAL_BEND; return ang
def place(h, x): f, a, n = h.B.T; z = nrm(f*np.sin(x[2])*np.cos(x[3])+a*np.cos(x[2])*np.cos(x[3])+n*np.sin(x[3])); xx = nrm(n-z*(n@z)); return np.stack([xx, np.cross(z, xx), z], 1), PALM[h.k]+f*x[0]+n*x[1]
def fist(k, sd, r, tilt=18., start=None, fixed=None, press=.0006, thumb_on=("index", "middle"), hand=None, verbose=True, over=1., rounds=2, hard=False, couple=8.):
    """sd(q): distance of points q (handle's own axes, its long axis z, 0 = the middle of the fist) from its surface"""
    h = hand or Hand(k); sg = SG[k]; x0 = np.zeros(29); x0[:4] = (.014, r+.001, np.radians(tilt), 0.); x0[4:] = np.array([[12, 12, 34, -12, 0], [52, 62, 42, 4, 0], [58, 60, 42, 0, 0], [58, 58, 40, 0, 0], [54, 58, 40, -3, 0]], float).ravel()
    if k == "l": x0[4:].reshape(5, 5)[:, 3:] *= -1
    if start is not None: x0 = np.array(start, float)
    unit = np.r_[.002, .002, .05, .05, np.ones(25)*4.]; names = ("index", "middle", "ring", "pinky")
    if hard: x0[2] = np.radians(tilt); unit[2] = .004
    def res(u, full=False):
        x = x0+u*unit; x[2] = np.radians(tilt) if hard else x[2]; ang = unpack(x); v, R, T = h.pose(ang); Ro, po = place(h, x); q = (v-po)@Ro; d = sd(q); out = []; say = {}
        for f in names:
            e = [softmin(d[h.seg[f, j]])+press for j in (1, 2, 3)]; out += [e[0]/.0025, e[1]/.0008, e[2]/.0008]; say[f] = np.array(e)*1e3; c2, c3 = q[h.seg[f, 2]].mean(0), q[h.seg[f, 3]].mean(0); out += [min(0, c2[0]-r*.55)/.001, min(0, np.hypot(*c3[:2])-r-.0035)/.001, min(0, c3[0]-r*.45)/.0015]       # the finger goes round the far side, never behind the handle
        e = (softmin(d[h.heads])+press, softmin(d[h.heel])+press); out += [e[0]/.0008, e[1]/.0015]; say["palm"] = np.array(e)*1e3
        out.append(np.minimum(d+.0010, 0)/.0004)                                                       # no skin deeper than about a millimetre
        z = q[:, 2]; gap = []
        for a, b in zip(names[:-1], names[1:]):                                                       # neighbours lie side by side
            for j, w in ((2, 1.), (3, 1.)): g = softmin(z[h.seg[a, j]], .0008)+softmin(-z[h.seg[b, j]], .0008); gap.append(g); out.append((g-.0002)/.0016*w)
        say["between"] = np.array(gap)*1e3
        caps = [h.cap((f, j), R, T) for f in thumb_on for j in (1, 2, 3)]; t3, t2 = h.seg["thumb", 3], h.seg["thumb", 2]; A = R[ix["thumb_03_"+k]]; nn = nrm(A@s.rest[ix["thumb_03_"+k], :3, 2]); both = np.minimum(sd_caps(v[t3], caps), d[t3]); e = softmin(both); out += [e/.0008, np.minimum(both+.0006, 0)/.0005, np.minimum(sd_caps(v[t2], caps)+.0006, 0)/.0006]; say["thumb"] = e*1e3
        m2 = h.cap(("middle", 2), R, T); i2 = h.cap(("index", 2), R, T); aim = (.5*(m2[0]+m2[1])+.5*(i2[0]+i2[1]))/2; aim = .6*aim+.4*(m2[0]+m2[1])/2; pad = v[t3].mean(0); w_ = pad-aim; w_ = w_-Ro[:, 0]*0; out.append(over*w_/.012)
        tip = h.cap(("thumb", 1), R, T); ft = np.concatenate([h.seg[f, 3] for f in ("index", "middle", "ring")]); out.append(np.minimum(sd_caps(v[ft], [tip])+.002, 0)/.001)   # fingertips stay out of the ball of the thumb
        g = x[4:].reshape(5, 5); lo, hi = LIM.T; tl, th = TLIM.T; out += [(np.minimum(g[1:]-lo, 0)/3).ravel(), (np.maximum(g[1:]-hi, 0)/3).ravel(), np.minimum(g[0]-tl, 0)/3, np.maximum(g[0]-th, 0)/3]
        out += [(g[1:, 2]-.70*g[1:, 1])/couple, (g[1:, 0]-1.05*g[1:, 1])/22, (g[1:, 0]-g[1:, 0].mean())/30, (g[1:, 1]-g[1:, 1].mean())/30, g[1:, 3]/12, g[1:, 4]/8, g[0, :2]/40, [(g[0, 2]-28)/40], g[0, 3:]/30, [x[3]/.12, (x[2]-np.radians(tilt))/.06]]
        o = np.concatenate([np.atleast_1d(a) for a in out]); return (o, x, ang, Ro, po, say, d) if full else o
    u = np.zeros(29)
    for _ in range(rounds): u = least_squares(res, u, loss="soft_l1", f_scale=3., diff_step=1e-3, max_nfev=60, x_scale=1.).x
    o, x, ang, Ro, po, say, d = res(u, True)
    if verbose: print("fist", k, "cost %.1f" % (o@o), "handle f %.1f n %.1f mm, lean %.0f, %.0f" % (x[0]*1e3, x[1]*1e3, *np.degrees(x[2:4]))); print("   bends", x[4:].reshape(5, 5).round(0).tolist()); print("   ", {a: np.round(b, 1).tolist() for a, b in say.items()}, "deepest %.1f mm" % (-d.min()*1e3))
    return dict(k=k, fing=ang, R=Ro, p=po, x=x)
def mirror(x): x = np.array(x, float); x[4:].reshape(5, 5)[:, 3:] *= -1; return x
def lathe(prof, squash=(1., 1.), at=0., mid=None):
    """distance from a turned handle: [(height, radius)], `at` = the height where the fist is"""
    z_, r_ = np.array(prof, float).T
    def f(q):
        z = q[:, 2]+at; c = 0 if mid is None else mid(z); return np.linalg.norm(q[:, :2]-c, axis=1)-np.interp(z, z_, r_)
    return f
def rim(r=.0108, half=.0066):
    """the upper edge of the shield: a rolled bead on a board. x = down, y = the way the fingers point, z = along the edge"""
    return lambda q: np.minimum(np.hypot(q[:, 0], q[:, 1])-r, np.where(q[:, 0] > 0, np.abs(q[:, 1])-half, np.hypot(q[:, 0], np.maximum(np.abs(q[:, 1])-half, 0))))
def drape(k, sd, at=.094, start=None, press=.0006, verbose=True, spread=.0022, pitch=0.):
    """the hand laid over an edge: the edge runs across the palm behind the knuckles, four fingers hang over it, the thumb stays behind"""
    h = Hand(k); sg = -1 if k == "l" else 1; x0 = np.zeros(29); x0[:4] = (at-PALM[k]@h.B[:, 0]+h.h0@h.B[:, 0], .0115, .16, .06); x0[4:] = np.array([[14, 10, 12, 6, 0], [46, 34, 18, 2, 0], [50, 36, 18, 0, 0], [52, 36, 18, 0, 0], [50, 32, 16, -2, 0]], float).ravel()
    if k == "l": x0[4:].reshape(5, 5)[:, 3:] *= -1
    unit = np.r_[.002, .002, .05, .05, np.ones(25)*4.]; names = ("index", "middle", "ring", "pinky"); want = np.array([[46, 34, 17], [50, 36, 18], [52, 37, 18], [48, 33, 16]], float); f, a, n = h.B.T; base = h.loc[:, 0]; across = np.where((h.sg == 0) & (h.loc[:, 2] > 0) & (base > .060))[0]
    def res(u, full=False):
        x = x0+u*unit; ang = unpack(x); v, R, T = h.pose(ang); z = nrm(a*np.cos(x[2])+f*np.sin(x[2])); xx = nrm(n*np.cos(x[3]+np.radians(pitch))+f*np.sin(x[3]+np.radians(pitch))); xx = nrm(xx-z*(xx@z)); Ro = np.stack([xx, np.cross(z, xx), z], 1); po = PALM[k]+f*x[0]+n*x[1]; q = (v-po)@Ro; d = sd(q); out = []; say = {}
        for i, nm in enumerate(names): e = [softmin(d[h.seg[nm, j]])+press for j in (1, 2, 3)]; out += [min(0, e[0])/.0006, max(0, e[1]-.006)/.003, (e[2]-.0004)/.0012]; say[nm] = np.array(e)*1e3; y3, y2 = q[h.seg[nm, 3], 1].mean(), q[h.seg[nm, 2], 1].mean(); out += [min(0, y3-.0125)/.0008, min(0, y2-.0135)/.0008]       # every finger hangs over the front
        for c in np.array_split(across[np.argsort(h.loc[across, 1])], 4): e = softmin(d[c])+press; out.append(e/.0015); say.setdefault("palm", []).append(round(e*1e3, 1))
        out.append(np.minimum(d+.0010, 0)/.0004); w = q[:, 2]; gap = []
        for p_, r_ in zip(names[:-1], names[1:]):
            for j in (2, 3): g = softmin(w[h.seg[p_, j]], .0008)+softmin(-w[h.seg[r_, j]], .0008); gap.append(g); out.append((g-spread*(1+.5*(j-2)))/.0022)
        say["between"] = np.array(gap)*1e3; e = softmin(d[h.seg["thumb", 3]])+press; out.append(e/.0015); say["thumb"] = e*1e3; tc = q[h.seg["thumb", 3]].mean(0); out.append([max(0, tc[1]+.012)/.0015, (tc[0]-.022)/.015])
        g = x[4:].reshape(5, 5); lo, hi = TLIM.T; out += [((g[1:, :3]-want)/7).ravel(), g[1:, 3]/9, g[1:, 4]/6, np.minimum(g[0]-lo, 0)/3, np.maximum(g[0]-hi, 0)/3, (g[0]-[8, 10, 14, 0, 0])/30, [(x[2]-.16)/.05, (x[3]-.06)/.05, (x[0]-x0[0])/.004]]
        o = np.concatenate([np.atleast_1d(np.asarray(b, float)) for b in out]); return (o, x, ang, Ro, po, say, d) if full else o
    best = None; x1 = x0.copy()
    for th in ((0, 0, 0, 0, 0), (0, 0, 0, 30*sg, 0), (0, 0, 0, -30*sg, 0), (0, 0, 0, 0, 30*sg), (0, 0, 0, 0, -30*sg), (-25, 0, 0, 0, 0)) if start is None else [None]:       # where the thumb starts
        u = np.zeros(29) if th is not None else (np.array(start)-x0)/unit
        if th is not None: u[4:9] = np.array(th)/4.
        o = least_squares(res, u, loss="soft_l1", f_scale=3., diff_step=1e-3, max_nfev=14)
        if best is None or o.cost < best.cost: best = o
    u = least_squares(res, best.x, loss="soft_l1", f_scale=3., diff_step=1e-3, max_nfev=50).x; o, x, ang, Ro, po, say, d = res(u, True)
    if verbose: print("drape", k, "cost %.1f" % (o@o), "f %.1f n %.1f mm, turned %.0f, tipped %.0f" % (x[0]*1e3, x[1]*1e3, *np.degrees(x[2:4]))); print("   bends", x[4:].reshape(5, 5).round(0).tolist()); print("   ", {q: np.round(b, 1).tolist() for q, b in say.items()}, "deepest %.1f mm" % (-d.min()*1e3))
    return dict(k=k, fing=ang, R=Ro, p=po, x=x)
# ---------------------------------------------------------------- what the guards hold, as gear.py makes it
SPEAR_AT, VINE_AT, VINE_END, HILT_AT = 1.12, .183, .615, .087      # where the middle of the fist is, above the butt or the pommel
_h = np.linspace(0, .92, 34); _r = .0105+.0016*_h+sum(.0046*np.exp(-((_h-k_)/.010)**2) for k_ in (.11, .245, .40, .53, .69, .82))+.0006*np.sin(_h*61); _r[0], _r[-1] = .006, .009; VINE = list(zip(_h+.002, _r)); vine_mid = lambda z: np.array([.0065*np.sin((z-.002)*7.1)+.0035*np.sin((z-.002)*17+1), -.0055*np.sin((z-.002)*5.3+2)])
HILT = [(0, 0), (.004, .014), (.020, .0205), (.038, .0165), (.044, .0128), (.060, .0145), (.085, .0130), (.110, .0145), (.130, .0134), (.134, .034), (.148, .036), (.156, .03)]
GUARDS = ("spear", "vine", "vine_end", "wood_sword", "shield", "rim"); NEAR = os.path.join(HERE, "fist_near.json")      # the last answers, rounded: the search starts there
def grip(n):
    """one of the guards' grips as grips.py keeps it: R, p = the thing's axes and foot in the rest hand. The spear, the stick and the grip bar are round: turned() lets them sit in the same fist at any turn"""
    x = np.array(json.load(open(NEAR))[n], float); one = dict(start=x, rounds=1)
    if n == "rim": return drape("l", rim(), start=x)
    g = dict(spear=lambda: fist("r", lathe([(-1, .0121), (1, .0121)]), .0121, tilt=14, **one), vine=lambda: fist("r", lathe(VINE, at=VINE_AT), .0112, tilt=17, **one), vine_end=lambda: fist("l", lathe([(-1, .0115), (1, .0115)]), .0115, tilt=12, **one), wood_sword=lambda: fist("r", lathe(HILT, at=HILT_AT), .0135, tilt=22, hard=True, couple=18., **one), shield=lambda: fist("l", lathe([(-1, .0127), (1, .0127)]), .0127, tilt=6, **one))[n](); g.pop("x"); c, R = g["p"], g["R"]
    if n == "shield": R = np.stack([-R[:, 2], R[:, 0], -R[:, 1]], 1); bx, by, bz = SHIELD_BAR; return dict(g, R=R, p=c-R@np.array([bx, -bz, by]))      # the shield outside the knuckles, its foot where the fingers point
    if n == "wood_sword": R = R@axang(Z, 90)      # its edge, the thing's own x, looks out over the knuckles
    if n == "vine_end": R = R@np.diag([1., -1., -1.])      # the other fist, from above: its thumb points back along the stick
    m = dict(spear=(0, 0, SPEAR_AT), vine=(*vine_mid(VINE_AT), VINE_AT), vine_end=(*vine_mid(VINE_END), VINE_END), wood_sword=(0, 0, HILT_AT))[n]; return dict(g, R=R, p=c-R@np.array(m))
HELD_AT = lambda n: dict(spear=np.array([0, 0, SPEAR_AT]), vine=np.array([*vine_mid(VINE_AT), VINE_AT]), vine_end=np.array([*vine_mid(VINE_END), VINE_END]), wood_sword=np.array([0, 0, HILT_AT]), shield=np.array([SHIELD_BAR[0], -SHIELD_BAR[2], SHIELD_BAR[1]]))[n]
def slid(g, dz): return dict(g, p=g["p"]-g["R"][:, 2]*dz)      # the same fist dz further up the shaft
def turned(n, g, deg):
    """the thing turned in the closed hand round the middle line of what the hand holds"""
    c = g["p"]+g["R"]@HELD_AT(n); ax = g["R"][:, 0]*-1 if n == "shield" else g["R"][:, 2]; M = axang(ax, deg); return dict(g, R=M@g["R"], p=c+M@(g["p"]-c))
