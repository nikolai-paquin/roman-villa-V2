"""Step 3. Carries the heat weights over to the real mesh and tidies them: no leg pulls the other or the belly, the tail moves alone, hooves and horns are rigid, at most four bones a point.
python3 -I tools/animals/3_weights.py ox mule hen   -> <tmp>/<name>_skin.npz (v, f, uv, J, W, names) and a coloured picture"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pic import *; from rig import RIG, BIRDS
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix, diags
def along(p, line):
    """distance from a chain of points, and how far along it (0..1 for each piece, added up)"""
    line = np.asarray(line, float); best = np.full(len(p), 9.); at = np.zeros(len(p))
    for i in range(len(line)-1): a, d = line[i], line[i+1]-line[i]; t = np.clip(((p-a)@d)/(d@d), 0, 1); r = np.linalg.norm(p-a-t[:, None]*d, axis=1); m = r < best; best[m] = r[m]; at[m] = i+t[m]
    return best, at
def tidy(n, v, W, names):
    ix = {k: i for i, k in enumerate(names)}; R = {k: np.array(q[1]) for k, q in RIG[n].items()}; T = {k: np.array(q[2]) for k, q in RIG[n].items()}; x, y, z = v.T; W = W.copy(); soft = .03 if n != "hen" else .008
    for s, sg in (("L", -1), ("R", 1)):      # each side keeps to its own side
        m = sstep(-soft, soft, z*sg)
        for k in names:
            if k.endswith(s) and k not in ("x",): W[:, ix[k]] *= m
    def give(m, bone): W[:] = W*(1-m[:, None]); W[:, ix[bone]] += m
    if n != "hen":
        line = [R["tail1"], R["tail2"], R["tail3"], T["tail3"]]; d, at = along(v, line); r = np.interp(at, [0, .4, 1, 2, 3], [.055, .05, .05, .07, .11] if n == "ox" else [.05, .055, .055, .06, .062]); ti = [ix["tail1"], ix["tail2"], ix["tail3"]]
        on = (1-sstep(r, r*(1.35 if n == "ox" else 1.15), d))*sstep(.02, .45, at)*(1-sstep(.066, .076, np.abs(z)) if n == "mule" else 1); W[:, ti] *= sstep(0, .15, on)[:, None]; own = np.stack([1-sstep(.8, 1.2, at), sstep(.8, 1.2, at)*(1-sstep(1.8, 2.2, at)), sstep(1.8, 2.2, at)], 1); W *= (1-on)[:, None]; W[:, ti] += own*on[:, None]
        for s in "LR":
            for e in "FH":
                sg = -1 if s == "L" else 1; low = (z*sg > 0) & ((x > .3) if e == "F" else ((x < -.3) & (on < .5))); top = .085 if n == "ox" else .075; m = low*(1-sstep(top-.012, top+.018, y-(x-R["hoof"+e+s][0])*-.25)); give(m, "hoof"+e+s)
        # what hangs between the forelegs belongs to the breast, not to either leg: more so towards the middle and the front
        half = np.where(y < .8, .05+.05*sstep(.45, .8, x), .06); keep = sstep(half*.5, half*1.7, np.abs(z)); keep = np.maximum(keep, sstep(1.22, 1.3, y)); fore = [ix[k+s] for k in ("scapula", "upperF", "lowerF") for s in "LR"]; lost = (W[:, fore]*(1-keep)[:, None]).sum(1)*(x > .1); W[:, fore] *= np.where(x > .1, keep, 1)[:, None]; W[:, ix["chest"]] += lost
        h = R["head"]
        if n == "ox":      # horns are bone
            m = sstep(1.40, 1.45, y)*sstep(.13, .17, np.abs(z))*(x > 1.0); give(m, "head")
        for k in ("earL", "earR"):      # ears only from their root outwards
            a = T[k]-R[k]; u = ((v-R[k])@a)/(a@a); d_, _ = along(v, [R[k], T[k]]); W[:, ix[k]] *= sstep(-.1, .15, u)*(d_ < .11)
            m = sstep(.0, .35, u)*(1-sstep(.075, .10, d_))*((z*(-1 if k == "earL" else 1)) > .05)*(1 if n == "mule" else (y < 1.41)*1.); give(m, k)
    else:
        for s in "LR":
            sg = -1 if s == "L" else 1; give((z*sg > 0)*(1-sstep(.018, .024, y)), "foot"+s); give((z*sg > 0)*sstep(.022, .028, y)*(1-sstep(.060, .066, y)), "cannon"+s)
            for k, m in (("wing"+s, sstep(.160, .172, y)*(1-sstep(.05, .09, x))), ("thigh"+s, sstep(-.16, -.07, x)*(1-sstep(.13, .17, y)))): q = W[:, ix[k]]*(1-m); W[:, ix[k]] -= q; W[:, ix["hips"]] += q
        m = sstep(-.135, -.19, x)*sstep(.195, .215, y); give(m, "tail"); q = W[:, ix["tail"]]*(1-sstep(-.09, -.15, x)*sstep(.16, .20, y)); W[:, ix["tail"]] -= q; W[:, ix["hips"]] += q
        # comb, beak and wattles go with the skull
        give(sstep(.055, .075, x)*sstep(.318, .335, y), "head"); give(sstep(.378, .384, y), "head")
    return W
SMALL = dict(      # sheep, goat, dog: how thick the tail is from its root to its tip, how much of it is free, the height of a foot, where fleece hides the legs, how far an ear reaches
    sheep=dict(tail=[.045, .04, .034, .042, .035], free=(.55, 1.1), foot=.040, skirt=(.29, .36), ear=.045), goat=dict(tail=[.045, .035, .032, .03, .03], free=(.1, .6), foot=.040, skirt=(.36, .44), ear=.06), dog=dict(tail=[.05, .055, .07, .085, .06], free=(.7, 1.5), foot=.045, skirt=(.27, .36), ear=.06))
def tidy_small(n, v, W, names):
    q = SMALL[n]; ix = {k: i for i, k in enumerate(names)}; R = {k: np.array(a[1]) for k, a in RIG[n].items()}; T = {k: np.array(a[2]) for k, a in RIG[n].items()}; x, y, z = v.T; W = W.copy()
    for s, sg in (("L", -1), ("R", 1)):
        m = sstep(-.02, .02, z*sg)
        for k in names:
            if k.endswith(s): W[:, ix[k]] *= m
    def give(m, bone): W[:] = W*(1-m[:, None]); W[:, ix[bone]] += m
    ti = [ix["tail1"], ix["tail2"], ix["tail3"]]; d, at = along(v, [R["tail1"], R["tail2"], R["tail3"], T["tail3"]]); r = np.interp(at, [0, .5, 1, 2, 3], q["tail"]); on = (1-sstep(r, r*1.25, d))*sstep(*q["free"], at)*(1-sstep(.05, .07, np.abs(z)))
    W[:, ti] *= sstep(0, .15, on)[:, None]; own = np.stack([1-sstep(.8, 1.2, at), sstep(.8, 1.2, at)*(1-sstep(1.8, 2.2, at)), sstep(1.8, 2.2, at)], 1); W *= (1-on)[:, None]; W[:, ti] += own*on[:, None]
    # what hangs between the forelegs belongs to the breast; fleece round the elbow and the knee hangs from the trunk
    a, b = q["skirt"]; fore = [ix[k+s] for k in ("scapula", "upperF", "lowerF") for s in "LR"]; keep = np.maximum(sstep(.02, .06, np.abs(z)), sstep(b+.12, b+.2, y)); lost = (W[:, fore]*(1-keep)[:, None]).sum(1)*(x > .05); W[:, fore] *= np.where(x > .05, keep, 1)[:, None]; W[:, ix["chest"]] += lost
    for s in "LR":
        for k, up in (("lowerF", "upperF"), ("cannonF", "upperF"), ("shank", "thigh"), ("cannonH", "thigh")): m = sstep(a, b, y)*.85; c = W[:, ix[k+s]]*m; W[:, ix[k+s]] -= c; W[:, ix[up+s]] += c
        for k, up in (("upperF", "chest"), ("thigh", "hips")): m = sstep(b, b+.14, y)*.5; c = W[:, ix[k+s]]*m; W[:, ix[k+s]] -= c; W[:, ix[up]] += c
    for k in ("earL", "earR"):
        a_ = T[k]-R[k]; u = ((v-R[k])@a_)/(a_@a_); d_, _ = along(v, [R[k], T[k]]); m = sstep(.05, .4, u)*(1-sstep(q["ear"], q["ear"]*1.3, d_))*(z*(-1 if k == "earL" else 1) > .05)
        if n == "goat": m = m*(x > .435)
        W[:, ix[k]] = 0; give(m, k)
    if n == "goat": give(sstep(.838, .85, y)*(1-(np.abs(z) > .07)*(x > .44)), "head")
    return W
def hoofs(n, v, W, names):
    ix = {k: i for i, k in enumerate(names)}; top = SMALL[n]["foot"]
    for s, sg in (("L", -1), ("R", 1)):
        for e in "FH": m = (v[:, 2]*sg > 0)*((v[:, 0] > 0) if e == "F" else (v[:, 0] < 0) & (v[:, 0] > -.45 if n == "dog" else True))*(1-sstep(top-.01, top+.012, v[:, 1])); W *= (1-m)[:, None]; W[:, ix["hoof"+e+s]] += m
    return W
def inside(poly, x, y, soft):
    """1 inside a closed line seen from the side, 0 outside, soft at the edge"""
    p = np.asarray(poly, float); q = np.c_[x, y]; best = np.full(len(x), 9.); cr = np.zeros(len(x), bool)
    for i in range(len(p)):
        a, b = p[i], p[(i+1) % len(p)]; e = b-a; t = np.clip(((q-a)@e)/(e@e), 0, 1); best = np.minimum(best, np.linalg.norm(q-a-t[:, None]*e, axis=1)); hit = ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (q[:, 0] < e[0]*(q[:, 1]-a[1])/(e[1]+1e-12)+a[0]); cr ^= hit
    return sstep(-soft, soft, np.where(cr, best, -best))
NAPE = dict(goose=[(.03, .505), (.22, .40)], duck=[(.02, .292), (.15, .225)], dove=[(.006, .192), (.075, .148)], thrush=[(-.010, .139), (.045, .104)], peacock=[(.06, .605), (.19, .525)])      # behind and below this line the neck's bones have no hold
FOWL = dict(      # size: a length to measure softness by; foot, shin: heights where the foot and the bare leg end; thigh: height above which skin stays with the body; tail: from where to where it bends; beak: ahead of and above this all is skull
    goose=dict(size=.02, foot=(.035, .05), shin=(.148, .165), thigh=(.20, .29), tail=(-.27, -.36), beak=(.15, .19, .68, .70), wing=[(.05, .50), (.08, .42), (0, .365), (-.10, .32), (-.25, .315), (-.36, .338), (-.47, .345), (-.47, .37), (-.30, .43), (-.15, .49)], zin=.03),
    duck=dict(size=.012, foot=(.022, .032), shin=(.083, .094), thigh=(.115, .165), tail=(-.18, -.23), beak=(.12, .145, .372, .385), wing=[(.03, .285), (.045, .25), (-.04, .225), (-.13, .19), (-.29, .19), (-.31, .21), (-.14, .27), (-.06, .305)], zin=.014),
    dove=dict(size=.007, foot=(.012, .018), shin=(.030, .040), thigh=(.055, .085), tail=(-.12, -.16), beak=(.072, .088, .208, .216), wing=[(.035, .172), (.055, .14), (.03, .088), (-.03, .072), (-.21, .052), (-.21, .076), (-.13, .108), (-.075, .135), (-.02, .165)], zin=.012),
    thrush=dict(size=.005, foot=(.012, .016), shin=(.046, .054), thigh=(.058, .078), tail=(-.07, -.10), beak=(.045, .056, .158, .163), wing=[(.02, .128), (.028, .105), (0, .083), (-.04, .068), (-.108, .044), (-.11, .056), (-.06, .10), (-.02, .13)], zin=.007),
    peacock=dict(size=.015, foot=(.045, .06), shin=(.26, .285), thigh=(.29, .37), tail=None, beak=(.18, .20, .87, .885), wing=[(.06, .59), (.085, .47), (-.03, .355), (-.17, .27), (-.34, .215), (-.345, .27), (-.24, .50), (-.10, .61)], zin=.05))
def tidy_bird(n, v, W, names):
    q = FOWL[n]; ix = {k: i for i, k in enumerate(names)}; R = {k: np.array(a[1]) for k, a in RIG[n].items()}; T = {k: np.array(a[2]) for k, a in RIG[n].items()}; x, y, z = v.T; W = W.copy(); e = q["size"]; hips = ix["hips"]
    if n == "peacock": z = np.where((y < .06) & (x > .05) & (z < 0) & (z > -.03), .02, z)      # one toe of the right foot lies across the middle
    for s, sg in (("L", -1), ("R", 1)):
        m = sstep(-e*.6, e*.6, z*sg)
        for k in names:
            if k.endswith(s): W[:, ix[k]] *= m
    def give(m, bone): W[:] = W*(1-m[:, None]); W[:, ix[bone]] += m
    if n == "peacock":      # the train is everything behind a slanting line, shared out along its joints
        L = [R["train1"], R["train2"], R["train3"], R["train4"], T["train4"]]; k = .875; a, b = np.array([-.25, .66])*k, np.array([-.415, .26])*k; e_ = b-a; nrm = np.array([e_[1], -e_[0]])/np.linalg.norm(e_); back = (np.c_[x, y]-a)@nrm; on = sstep(-.02, .05, back)*sstep(.02, .06, y+(-x-.3)*.4+.0); on = np.where(x < -.42*k, 1, on)*(x < -.2*k); on = np.maximum(on, (1-sstep(-.235, -.205, x))*(1-sstep(.19, .23, y)));      # the loose strands under the wing too
        tr = [ix["train%d" % i] for i in (1, 2, 3, 4)]; W[:, tr] = 0
        at = np.interp(-x, [-p[0] for p in L], np.arange(5.)); own = np.stack([1-sstep(.75, 1.25, at), sstep(.75, 1.25, at)*(1-sstep(1.75, 2.25, at)), sstep(1.75, 2.25, at)*(1-sstep(2.75, 3.25, at)), sstep(2.75, 3.25, at)], 1); W *= (1-on)[:, None]; W[:, tr] += own*on[:, None]
    else:
        m = sstep(*q["tail"], x); W[:, ix["tail"]] = 0; W *= (1-m)[:, None]; W[:, ix["tail"]] += m
    for s, sg in (("L", -1), ("R", 1)):
        side = z*sg > 0; c = W[:, ix["thigh"+s]]*sstep(*q["thigh"], y); W[:, ix["thigh"+s]] -= c; W[:, hips] += c; c = W[:, ix["shank"+s]]*sstep(*q["thigh"], y); W[:, ix["shank"+s]] -= c; W[:, hips] += c
        w = inside(q["wing"], x, y, e*.8)*sstep(q["zin"], q["zin"]*1.8, z*sg*np.where(x < R["wing"+s][0]-.5*(R["wing"+s][0]-T["wing"+s][0]), 1.8, 1)); W[:, ix["wing"+s]] = 0; give(w, "wing"+s)
        low = side & (x < T["foot"+s][0]+2*e) & (x > min(R["foot"+s][0], R["cannon"+s][0])-(4 if n != "peacock" else 6)*e); give(low*(1-sstep(*q["foot"], y)), "foot"+s); give(low*(np.abs(z) > .5*abs(R["cannon"+s][2]))*sstep(*q["foot"], y)*(1-sstep(*q["shin"], y)), "cannon"+s)
    a, b = np.array(NAPE[n]); u = (b-a)/np.linalg.norm(b-a); m = sstep(-1.6*e, 2.4*e, (np.c_[x, y]-a)@np.array([-u[1], u[0]])); nk = [ix[k] for k in ("neck1", "neck2", "neck3", "head")]; c = W[:, nk]*(1-m)[:, None]; W[:, nk] -= c; W[:, hips] += c.sum(1)
    for s, sg in (("L", -1), ("R", 1)):      # and those of the legs none far before or behind them
        m = sstep(R["thigh"+s][0]-5.5*e, R["thigh"+s][0]-2*e, x)*(1-sstep(R["shank"+s][0]+3.5*e, R["shank"+s][0]+7*e, x))
        for k in ("thigh", "shank"): c = W[:, ix[k+s]]*(1-m); W[:, ix[k+s]] -= c; W[:, hips] += c
    bx0, bx1, by0, by1 = q["beak"]; give(sstep(bx0, bx1, x)*sstep(by0, by1, y), "head")
    if n == "peacock": give(sstep(1.045*.875, 1.075*.875, y), "head"); give(sstep(.99*.875, 1.02*.875, y)*(x < .125*.875)*(y > .8), "head")
    return W
LIP = dict(sheep=[(.515, .675), (.60, .645), (.617, .633), (.637, .623), (.652, .616), (.675, .612)], goat=[(.49, .70), (.565, .675), (.58, .667), (.60, .66), (.618, .648), (.645, .643)], dog=[(.47, .655), (.53, .622), (.545, .615), (.565, .608), (.595, .605), (.645, .612)], ox=[(1.14, 1.12), (1.27, .985), (1.315, .958), (1.345, .938), (1.44, .945)], mule=[(1.17, 1.27), (1.30, 1.07), (1.335, 1.026), (1.36, .995), (1.366, .965), (1.385, .925)])
def jaw(n, v, W, names):
    """the jaw takes only what hangs under the line of the mouth, more and more from its hinge to the lip"""
    h, j = names.index("head"), names.index("jaw"); p = np.c_[v[:, :2], np.zeros(len(v))]; line = np.c_[np.array(LIP[n]), np.zeros(len(LIP[n]))]; d, at = along(p, line); i = np.minimum(at.astype(int), len(line)-2); e = line[i+1]-line[i]; side = np.sign(e[:, 0]*(p-line[i])[:, 1]-e[:, 1]*(p-line[i])[:, 0]); fine = n in SMALL; soft = np.interp(at, [0, 1, 2], [.025, .010, .002] if fine else [.05, .02, .004])
    m = (1-sstep(-soft, soft*.2, d*side))*sstep(.35, 1.5, at)*(sstep(LIP[n][0][0], LIP[n][0][0]+.04, v[:, 0]) if fine else sstep(1.13, 1.2, v[:, 0])); W[:, h] += W[:, j]; W[:, j] = 0; q = W[:, h]*m; W[:, h] -= q; W[:, j] += q; return W
def limit(W, k=4):
    t = np.argsort(-W, 1)[:, :k]; w = np.take_along_axis(W, t, 1); w[w < .01] = 0; w /= w.sum(1, keepdims=True); return t, w
if __name__ == "__main__":
    jobs = []
    for n in sys.argv[1:] or [k for k in RIG if k != "watchdog"]:
        z = np.load(tmp(n+"_straight.npz")); h = np.load(tmp(n+"_heat.npz")); v, f, uv = z["v"], z["f"], z["uv"]; names = [str(q) for q in h["names"]]; sv, sf, SW = h["v"], h["f"], h["W"].astype(float); SW /= SW.sum(1, keepdims=True)+1e-12
        N, SN = normals(v, f), normals(sv, sf); d, i = cKDTree(sv).query(v, k=16); fine = n in SMALL or n in FOWL; sg = np.maximum(d[:, :1], (.005 if n in SMALL else FOWL[n]["size"]*.2) if fine else .008 if n != "hen" else .0016); w = np.exp(-(d/sg)**2/1.5)*np.clip(np.einsum('nj,nkj->nk', N, SN[i])+.35, .02, None); w /= w.sum(1, keepdims=True); W = np.einsum('nk,nkb->nb', w, SW[i])
        rule = tidy_small if n in SMALL else tidy_bird if n in FOWL else tidy; W = rule(n, v, W, names); t = W.sum(1, keepdims=True); bad = t[:, 0] < 1e-3; print(n, "points left without a bone:", bad.sum(), v[bad].min(0).round(2) if bad.any() else "", v[bad].max(0).round(2) if bad.any() else ""); W = np.where(bad[:, None], 1e-6*(np.array(names) == "hips"), W/np.maximum(t, 1e-9))
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))).tocsr(); A.data[:] = 1; A = diags(1/np.asarray(A.sum(1)).ravel())@A
        for _ in range(12 if n != "hen" else 8): W = .4*W+.6*(A@W); W /= W.sum(1, keepdims=True)      # a point follows its neighbours
        W = rule(n, v, W, names) if n in BIRDS else W; W /= W.sum(1, keepdims=True); ix = {k: q for q, k in enumerate(names)}
        if n in SMALL: W = hoofs(n, v, W, names)
        elif n not in BIRDS:      # hooves stay rigid after the smoothing
            for s, sgn in (("L", -1), ("R", 1)):
                for e_ in "FH": m = (v[:, 2]*sgn > 0)*((v[:, 0] > .3) if e_ == "F" else (v[:, 0] < -.3))*(1-sstep(.05, .075, v[:, 1])); W *= (1-m)[:, None]; W[:, ix["hoof"+e_+s]] += m
        if n not in BIRDS: W = jaw(n, v, W, names)
        full = list(RIG[n])      # the bones of the opened wings hold nothing of this skin
        if len(full) != len(names): W = np.stack([W[:, names.index(k)] if k in names else np.zeros(len(W)) for k in full], 1); names = full
        J, w4 = limit(W); np.savez(tmp(n+"_skin.npz"), v=v, f=f, uv=uv, J=J.astype(np.uint8), W=w4, names=names); print(n, "bones", len(names), "points", len(v), "lost to the limit of four: at most %.3f" % (1-np.sort(W, 1)[:, -4:].sum(1)).max())
        import colorsys; C = np.array([colorsys.hsv_to_rgb((q*.381966) % 1, .75 if q % 2 else .45, 1 if q % 3 else .7) for q in range(len(names))]); np.savez(tmp(n+"_col.npz"), v=v, f=f, col=np.einsum('nk,nkc->nc', w4, C[J]))
        big = n != "hen"
        if fine:
            c, sp = (v.min(0)+v.max(0))/2, np.ptp(v, 0).max()*1.05
            for vw in ("right", "left", "front", "back", "below", "top"): jobs.append(dict(n=n, npz=tmp(n+"_col.npz"), shade="col", out=tmp("o", f"w_{n}_{vw}.png"), view=vw, centre=[float(c[0]) if vw not in ("front", "back") else 0, float(c[1]), 0], span=float(sp), px=[640, 540]))
            continue
        for vw in ("right", "left", "front", "back", "below", "top"): jobs.append(dict(n=n, npz=tmp(n+"_col.npz"), shade="col", out=tmp("o", f"w_{n}_{vw}.png"), view=vw, centre=[.18 if big else -.05, .86 if big else .2, 0] if vw not in ("front", "back") else [0, .86 if big else .2, 0], span=2.75 if big else .46, px=[1000, 720] if big else [800, 760]))
    render(jobs)
    for n in {j["n"] for j in jobs}: sheet([draw(j, 0, text=n+" "+j["view"]) for j in jobs if j["n"] == n], 3, tmp(f"weights_{n}.png"))
