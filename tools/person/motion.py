"""Motion kit for the ten people (plain python + numpy + scipy). Clips are written as in anim.py: global delta rotations per bone and the root translation,
Blender axes (faces -Y, +X his left, Z up). A clip is a set of curves (pelvis, chest, head, hands, elbows, feet, fingers) that solve() turns into bones.
Angles are degrees. eul(yaw, pitch, roll): yaw + turns to his left, pitch + leans forward, roll + leans to his left."""
import numpy as np, os, sys, json, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *
warnings.filterwarnings("ignore", category=RuntimeWarning)
CLIPS = os.path.join(SRC, "clips"); TMP = "/tmp/villa/motion"; FPS = 30
os.makedirs(TMP, exist_ok=True)
s = S(); ix = s.ix; H = s.H; NB = len(s.names); X, Y, Z = np.eye(3); I3 = np.eye(3)
FING = ("thumb", "index", "middle", "ring", "pinky"); SG = dict(l=1, r=-1)
# ---------------------------------------------------------------- vector helpers (everything is per frame: (F,3) or (F,3,3))
nrm = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
dot = lambda a, b: (a*b).sum(-1)
mv = lambda R, v: np.einsum('...ij,...j->...i', R, v)
mm = lambda A, B: np.einsum('...ij,...jk->...ik', A, B)
tr = lambda R: np.swapaxes(R, -1, -2)
def rot(axis, deg):
    """rotation about a fixed axis by an angle per frame"""
    a = np.radians(np.atleast_1d(np.asarray(deg, float))); u = nrm(np.asarray(axis, float)); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    return I3+np.sin(a)[:, None, None]*K+(1-np.cos(a))[:, None, None]*(K@K)
def eul(yaw=0., pitch=0., roll=0.):
    n = max(np.size(yaw), np.size(pitch), np.size(roll)); b = lambda q: np.broadcast_to(np.atleast_1d(np.asarray(q, float)), (n,))
    return mm(mm(rot(Z, b(yaw)), rot(X, b(pitch))), rot(Y, b(roll)))
def basis(a, h):
    """frames with first column a and second column h made square to a"""
    a = nrm(a); h = nrm(h-a*dot(h, a)[..., None]); return np.stack([a, h, np.cross(a, h)], -1)
def rotvec(v):
    """rotation vectors in degrees -> matrices"""
    v = np.radians(np.asarray(v, float)); th = np.linalg.norm(v, axis=-1, keepdims=True); half = th/2; k = np.where(th < 1e-9, .5, np.sin(half)/np.maximum(th, 1e-12)); return r_from(np.concatenate([np.cos(half), v*k], -1))
def angle(R): return np.degrees(np.arccos(np.clip((np.trace(R, axis1=-2, axis2=-1)-1)/2, -1, 1)))
def fr(a, F, shape):
    a = np.asarray(a, float); return np.broadcast_to(a if a.ndim > len(shape) else a[None], (F,)+shape)
def mix(A, B, w): A, B = np.broadcast_arrays(A, B); return slerp(A, B, np.broadcast_to(np.asarray(w, float), (len(A),)))
# ---------------------------------------------------------------- curves
mj = lambda u: (lambda u: u*u*u*(10+u*(-15+6*u)))(np.clip(u, 0, 1))
def keys(F, pts, loop=True, kind="mj"):
    """pts: [(second, value), ...]. mj: every key is a stop, with smooth acceleration between. cs: one flowing curve through the keys. pc: flowing without overshoot."""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    tt = np.array([p[0] for p in pts], float)*FPS; v = np.array([np.atleast_1d(np.asarray(p[1], float)) for p in pts]); f = np.arange(F, dtype=float)
    if loop:
        if kind == "cs": o = CubicSpline(np.r_[tt, tt[0]+F], np.vstack([v, v[:1]]), bc_type="periodic")(tt[0]+np.mod(f-tt[0], F)); return o[:, 0] if o.shape[1] == 1 else o
        n = len(tt); tt = np.r_[tt-F, tt, tt+F]; v = np.vstack([v, v, v])
    elif kind == "cs": o = CubicSpline(tt, v, bc_type="clamped")(np.clip(f, tt[0], tt[-1])); return o[:, 0] if o.shape[1] == 1 else o
    if kind == "pc": o = PchipInterpolator(tt, v)(np.clip(f, tt[0], tt[-1])); return o[:, 0] if o.shape[1] == 1 else o
    i = np.clip(np.searchsorted(tt, f, "right")-1, 0, len(tt)-2); u = mj((f-tt[i])/np.maximum(tt[i+1]-tt[i], 1e-9))[:, None]; o = v[i]*(1-u)+v[i+1]*u; return o[:, 0] if o.shape[1] == 1 else o
def rkeys(F, pts, loop=False, kind="pc"):
    """keys() for rotations: [(second, 3x3), ...]"""
    q = q_from(np.stack([np.asarray(p[1], float).reshape(3, 3) for p in pts]))
    for i in range(1, len(q)): q[i] *= 1 if q[i]@q[i-1] >= 0 else -1
    return r_from(keys(F, [(p[0], v) for p, v in zip(pts, q)], loop, kind))
def noise(F, seed, amp, lo=1, hi=5, dim=None):
    """smooth wandering that repeats exactly after F frames; amp is roughly the largest swing"""
    r = np.random.default_rng(seed); f = np.arange(F)/F; d = dim or 1; o = np.zeros((F, d)); k = np.arange(lo, hi+1); w = (k/lo)**-.8
    for j in range(d): o[:, j] = sum(w[i]*np.sin(2*np.pi*(k[i]*f+r.random())) for i in range(len(k)))
    o *= amp/(1.5*np.sqrt((w**2).sum())); return o[:, 0] if dim is None else o
def breath(F, n, off=0.):
    """n breaths per loop, 0 (out) to 1 (in): quicker in than out, with a short rest at the end"""
    u = np.mod(n*np.arange(F)/F+off, 1.); return np.where(u < .4, mj(u/.4), 1-mj((u-.4)/.5))
def lag(x, tau, loop=True):
    """follow-through: the curve as a soft, critically damped follower would trace it; tau in seconds"""
    x = np.asarray(x, float); a = np.concatenate([x, x, x]) if loop else np.concatenate([np.repeat(x[:1], 60, 0), x]); w = 1/max(tau*FPS*.5, 1e-6); y = np.zeros_like(a); y[0] = p = a[0]; q = np.zeros_like(p, float); sub = 4
    for i in range(1, len(a)):
        for _ in range(sub): acc = w*w*(a[i]-p)-2*w*q; q = q+acc/sub; p = p+q/sub
        y[i] = p
    return y[2*len(x):] if loop else y[60:]
def soft(x, sig, loop=True):
    n = int(np.ceil(sig*3)); k = np.exp(-.5*(np.arange(-n, n+1)/sig)**2); k /= k.sum(); x = np.asarray(x, float); a = x.reshape(len(x), -1); p = np.concatenate([a[-n:], a, a[:n]]) if loop else np.concatenate([np.repeat(a[:1], n, 0), a, np.repeat(a[-1:], n, 0)])
    if loop and n > len(a): raise ValueError("loop too short to smooth")
    y = np.stack([np.convolve(p[:, j], k, "valid") for j in range(a.shape[1])], 1)
    if not loop: f = np.arange(len(a)); w = (mj(f/n)*mj((len(a)-1-f)/n))[:, None]; y = a*(1-w)+y*w      # the ends stay exactly where they were
    return y.reshape(x.shape)
# ---------------------------------------------------------------- hands: f along the fingers, a across the palm towards the forefinger, n out of the palm
HB, PALM = {}, {}
for k in "lr":
    kn = [H[ix["%s_01_%s" % (f, k)]] for f in FING[1:]]; f0 = nrm(np.mean(kn, 0)-H[ix["hand_"+k]]); a0 = kn[0]-kn[3]; a0 = nrm(a0-f0*(a0@f0)); n0 = np.cross(a0, f0)*-1 if k == "l" else np.cross(a0, f0); HB[k] = dict(f=f0, a=a0, n=n0, B=np.stack([f0, a0, n0], 1))
    near = (s.W[:, [ix["hand_"+k]]+[ix["%s_01_%s" % (f, k)] for f in FING[1:]]].sum(1) > .5); q = s.body[near]; c = H[ix["hand_"+k]]+(np.mean(kn, 0)-H[ix["hand_"+k]])*.72; d = q-c; r = np.linalg.norm(d-np.outer(d@n0, n0), axis=1); PALM[k] = c+n0*np.percentile((d@n0)[r < .02], 95)
def hand_R(k, f, n):
    """hand turned so that the fingers point along f and the palm faces n (world directions, per frame or fixed)"""
    f = nrm(np.atleast_2d(np.asarray(f, float))); n = np.atleast_2d(np.asarray(n, float)); f, n = np.broadcast_arrays(f, n); n = nrm(n-f*dot(n, f)[:, None]); a = np.cross(n, f) if k == "l" else np.cross(f, n)
    return mm(np.stack([f, a, n], -1), HB[k]["B"].T)
def finger_L(k, ang):
    """ang (F,5,5): per finger three bends, sideways, roll -> rest-space rotations for the 15 finger bones"""
    ang = np.asarray(ang, float); ang = ang[None] if ang.ndim == 2 else ang; out = {}
    for i, f in enumerate(FING):
        for j in range(3):
            b = ix["%s_0%d_%s" % (f, j+1, k)]; A = s.rest[b, :3, :3]; L = rot(A[:, 0], ang[:, i, j])
            if j == 0: side = A[:, 2] if f == "thumb" else HB[k]["n"]; L = mm(mm(rot(side, ang[:, i, 3]), rot(A[:, 1], ang[:, i, 4])), L)
            out[b] = L
    return out
def fingers(thumb=(0, 0, 0, 0, 0), index=(0, 0, 0), middle=(0, 0, 0), ring=(0, 0, 0), pinky=(0, 0, 0)): return np.array([list(q)+[0]*(5-len(q)) for q in (thumb, index, middle, ring, pinky)], float)
EASY = fingers((0, 0, 0), (-10, -8, -4), (-6, -6, -3), (-2, -4, -2), (2, -2, -2)); FLAT = fingers((-12, -8, -6), (-31, -24, -14), (-31, -24, -15), (-31, -23, -14), (-28, -20, -8)); OVER = fingers((-8, -6, -4), (-24, -16, -6), (-22, -16, -6), (-20, -15, -5), (-17, -12, -4))
# ---------------------------------------------------------------- closing the fingers on a shape, using the hand's real skin
class HandMesh:
    def __init__(h, k):
        b = [ix["hand_"+k]]+[ix["%s_0%d_%s" % (f, j, k)] for f in FING for j in (1, 2, 3)]; m = s.W[:, b].sum(1) > .6; h.k = k; h.b = b; h.v = s.body[m]; h.W = s.W[m][:, b]; h.W /= h.W.sum(1, keepdims=True); h.seg = h.W.argmax(1); h.idx = np.where(m)[0]
    def pose(h, ang):
        L = finger_L(h.k, ang); R = {h.b[0]: I3}; T = {h.b[0]: np.zeros(3)}
        for b in h.b[1:]: p = s.par[b]; R[b] = R[p]@L[b][0]; pos = R[p]@H[b]+T[p]; T[b] = pos-R[b]@H[b]
        RR = np.stack([R[b] for b in h.b]); TT = np.stack([T[b] for b in h.b]); return np.einsum('vb,bij,vj->vi', h.W, RR, h.v)+h.W@TT
    def part(h, f, j): return h.seg == 1+FING.index(f)*3+j-1
HM = {k: HandMesh(k) for k in "lr"}
def sd_rod(c, axis, r, lo=-9, hi=9):
    axis = nrm(np.asarray(axis, float)); c = np.asarray(c, float)
    def f(p): d = p-c; z = d@axis; q = np.linalg.norm(d-np.outer(z, axis), axis=1)-r; e = np.maximum(lo-z, z-hi); return np.where(e > 0, np.hypot(np.maximum(q, 0), e), np.maximum(q, e))
    return f
def thumb_pad(k):
    h = HM[k]; m = np.where(h.part("thumb", 3))[0]; v = h.v[m]; A = s.rest[ix["thumb_03_"+k], :3, :3]; o = H[ix["thumb_03_"+k]]; d = (v-o)@A; tip = d[:, 1].max()
    q = (d[:, 1] > tip*.35) & (d[:, 1] < tip*.85); w = (v-o)@(HB[k]["n"]); sel = m[q][np.argsort(-w[q])[:8]]; return sel
def close_on(k, sd, only=FING[1:], start=None, gap=.0006, thumb=None, want=(1., 1., 1.), loose=1., first=((10, 30, 10), (35, 60, 30), (-15, 0, 0)), thumb_lim=((-30, 40), (-35, 50), (-25, 60), (-35, 35), (-35, 35)), thumb_sd=None):
    """bends the fingers round a shape (sd: distance from its surface) so that every joint's skin lies on it without sinking in, then lays the thumb pad near a wished point of the rest hand.
    want: how much each of the three finger parts should touch; loose: how strongly the bends keep to a natural curl"""
    from scipy.optimize import minimize
    h = HM[k]; ang = np.array(EASY if start is None else start, float).copy(); n0 = HB[k]["n"]; lim = ((-32, 62), (-26, 74), (-16, 52))
    for f in only:
        i = FING.index(f); segs = [h.part(f, j) for j in (1, 2, 3)]; al = segs[0] | segs[1] | segs[2]
        def cost(q):
            a = ang.copy(); a[i, :3] = q; v = h.pose(a); d = [sd(v[m]) for m in segs]; pen = np.minimum(np.concatenate(d)-gap, 0); pal = np.minimum((v[segs[2]]-PALM[k])@n0-.0, 0); o = sum(max(0, l-x)**2+max(0, x-u)**2 for x, (l, u) in zip(q, lim)); c = (q[0]+33, q[1]+28, q[2]+17); nat = (c[2]-.55*c[1])**2+.25*(c[1]-1.25*c[0])**2
            return sum(w*max(0, x.min()-gap)**2 for w, x in zip(want, d))*3e4+(pen**2).sum()*2.5e4+(pal**2).sum()*2e4+o*.02+nat*1.2e-5*loose
        best = min((minimize(cost, np.array(q0, float), method="Nelder-Mead", options=dict(maxiter=260, xatol=.2, fatol=1e-7)) for q0 in first), key=lambda o: o.fun); ang[i, :3] = best.x
    if thumb is not None:
        pad = thumb_pad(k); m = np.logical_or.reduce([h.part("thumb", q) for q in (2, 3)]); th = np.asarray(thumb, float); L = finger_L(k, ang); caps = []; sdt = thumb_sd or sd
        for f in ("index", "middle"):
            R_, P_ = I3, None
            for j in (1, 2, 3): b = ix["%s_0%d_%s" % (f, j, k)]; P_ = H[b] if j == 1 else P_+R_@(H[b]-H[ix["%s_0%d_%s" % (f, j-1, k)]]); R_ = R_@L[b][0]; caps.append((P_, P_+R_@(s.tail[b]-H[b])))
        def cap(v): return np.min([np.linalg.norm(v-(a+np.clip(((v-a)@(b-a))/((b-a)@(b-a)), 0, 1)[:, None]*(b-a)), axis=1) for a, b in caps], 0)-.0088
        def cost(q):
            a = ang.copy(); a[0] = q; v = h.pose(a); d = sdt(v[m]); pd = v[pad].mean(0); o = sum(max(0, l-x)**2+max(0, x-u)**2 for x, (l, u) in zip(q, thumb_lim)); return max(0, sdt(v[pad]).min()-gap)**2*2e4+((pd-th)**2).sum()*4e3+(np.minimum(d-gap, 0)**2).sum()*2e4+(np.minimum(cap(v[m]), 0)**2).sum()*1e4+o*.02+(np.asarray(q)**2).sum()*4e-6
        best = min((minimize(cost, np.array(q0, float), method="Nelder-Mead", options=dict(maxiter=700, xatol=.2, fatol=1e-7)) for q0 in ((0, 0, 0, 0, 0), (15, 15, 15, 10, 10), (15, 10, 20, -15, -10), (-10, 20, 30, 15, -15))), key=lambda o: o.fun); ang[0] = best.x
    return ang
# ---------------------------------------------------------------- limbs
LEN = {}
for k in "lr":
    for a, b, c in (("upperarm", "lowerarm", "hand"), ("thigh", "calf", "foot")):
        A, B_, C = (H[ix[n+"_"+k]] for n in (a, b, c)); u0, f0 = nrm(B_-A), nrm(C-B_); h0 = nrm(np.cross(u0, f0)) if a == "upperarm" else X; LEN[a+k] = dict(l1=np.linalg.norm(B_-A), l2=np.linalg.norm(C-B_), U0=basis(u0, h0), F0=basis(f0, h0), f0=f0, off=C-B_, up=B_-A)
def two_bone(limb, S0, W, pole):
    """S0 shoulder or hip, W wrist or ankle, pole: which way the elbow or knee points -> R upper, R lower without twist, overreach, joint"""
    L = LEN[limb]; v = W-S0; d = np.linalg.norm(v, axis=1); dm = np.clip(d, abs(L["l1"]-L["l2"])+.02, (L["l1"]+L["l2"])*.9985); u = nrm(v); n = nrm(pole-u*dot(pole, u)[:, None]); ca = (L["l1"]**2+dm**2-L["l2"]**2)/(2*L["l1"]*dm); sa = np.sqrt(np.maximum(0, 1-ca*ca)); E = S0+(u*ca[:, None]+n*sa[:, None])*L["l1"]; W1 = S0+u*dm[:, None]; h = np.cross(n, u)
    return mm(basis(E-S0, h), L["U0"].T), mm(basis(W1-E, h), L["F0"].T), np.abs(d-dm), E
def twist_of(Rel, f0):
    q = q_from(Rel); a = np.degrees(2*np.arctan2(q[:, 1:]@f0, q[:, 0])); return (a+180) % 360-180
def wrist(k, Rl0, Rh):
    """turn of the hand against the straight forearm: twist, bend towards the palm (+), sideways towards the thumb (+)"""
    f0 = LEN["upperarm"+k]["f0"]; Rel = mm(tr(Rl0), Rh); tw = twist_of(Rel, f0); Sw = mm(Rel, rot(f0, -tw)); d = mv(Sw, HB[k]["f"]); B0 = HB[k]; base = B0["f"]; return tw, np.degrees(np.arcsin(np.clip(d@B0["n"], -1, 1))-np.arcsin(np.clip(base@B0["n"], -1, 1))), np.degrees(np.arcsin(np.clip(d@B0["a"], -1, 1)))
def torso_gap(Rc, C0, p, r):
    q = mv(tr(Rc), p-C0); e = np.sqrt((q[..., 0]/.178)**2+(q[..., 1]/.128)**2); g = (e-1)*.15-r; return np.where(q[..., 2] > .19, 1., g)
def solve(c, F):
    """curves -> R (F,B,3,3), t (F,3), diagnostics"""
    R = np.tile(I3, (F, NB, 1, 1)); P = np.zeros((F, NB, 3)); D = {}
    pel = fr(c["pel"], F, (3,)); Rp = fr(c["Rp"], F, (3, 3)); Rc = fr(c["Rc"], F, (3, 3)); Rh = fr(c["Rh"], F, (3, 3)); P[:, 0] = H[0]+pel-H[1]; P[:, 1] = pel
    def put(n, Rn, pos=None):
        i = ix[n]; p = s.par[i]; R[:, i] = Rn; P[:, i] = P[:, p]+mv(R[:, p], H[i]-H[p])
    R[:, 1] = Rp; w1, w2 = c.get("spine_w", (.30, .65)); put("spine_01", mix(Rp, Rc, w1)); put("spine_02", mix(Rp, Rc, w2)); put("spine_03", Rc); put("neck_01", mix(Rc, Rh, c.get("neck_w", .5))); put("head", Rh); put("eye_l", Rh); put("eye_r", Rh)
    chest0 = P[:, ix["spine_03"]]
    for k in "lr":
        sg = SG[k]; a = c["arm_"+k]; el, pr = fr(a.get("shrug", 0.), F, ()).copy(), fr(a.get("prot", 0.), F, ()).copy()
        def place(el, pr, lift=0.):
            put("clavicle_"+k, mm(mm(Rc, rot(Y, -sg*el)), rot(Z, -sg*pr))); i = ix["upperarm_"+k]; P[:, i] = P[:, s.par[i]]+mv(R[:, s.par[i]], H[i]-H[s.par[i]]); return P[:, i]
        Rhn = fr(a["R"], F, (3, 3)); pt = np.asarray(a.get("pt", PALM[k]), float); tgt = fr(a["p"], F, (3,)); W = tgt-mv(Rhn, pt-H[ix["hand_"+k]]); pole = fr(a.get("pole", np.array([.35*sg, .45, -1.])), F, (3,)); pole = mv(Rc, pole) if a.get("pole_in", "chest") == "chest" else pole
        for it in range(3):        # the shoulder blade follows the arm: about a third of what it lifts beyond 30 degrees, and forward with the reach
            S0 = place(el, pr); u = nrm(W-S0); swing = 0.
            if it == 2: break
            Ru, _, _, _ = two_bone("upperarm"+k, S0, W, pole); ud = mv(tr(Rc), mv(Ru, nrm(LEN["upperarm"+k]["up"]))); e = np.degrees(np.arccos(np.clip(-ud[:, 2], -1, 1))); g = a.get("auto", 1.); el = fr(a.get("shrug", 0.), F, ())+g*.27*np.maximum(0, e-32); far = np.clip((np.linalg.norm(W-S0, axis=1)-.40)/.08, 0, 1); pr = fr(a.get("prot", 0.), F, ())+g*(13*np.clip(-ud[:, 1], -.4, 1)+7*far*np.clip(-ud[:, 1], 0, 1))
        S0 = P[:, ix["upperarm_"+k]]; lp = c.get("loop", True)
        if "soft" in a:            # eases off before the arm would lock straight
            L = LEN["upperarm"+k]; full = L["l1"]+L["l2"]; lo_, hi_ = np.minimum(fr(a["soft"], F, ()), .9984)*full, np.maximum(.985, fr(a["soft"], F, ()))*full; d_ = np.linalg.norm(W-S0, axis=1); dn = np.where(d_ > lo_, lo_+(hi_-lo_)*(1-np.exp(-(d_-lo_)/np.maximum(hi_-lo_, 1e-6))), d_); shift = nrm(W-S0)*(dn-d_)[:, None]; W = W+shift; tgt = tgt+shift
        if a.get("free", 0):       # look for the most comfortable elbow within +-free degrees of the wish, smooth over time
            fre = a["free"]; G = np.arange(-fre, fre+.1, 5.); u = nrm(W-S0); n0 = nrm(pole-u*dot(pole, u)[:, None]); m0 = np.cross(u, n0); C = np.zeros((F, len(G)))
            for j, g in enumerate(G):
                n = n0*np.cos(np.radians(g))+m0*np.sin(np.radians(g)); Ru, Rl, _, E = two_bone("upperarm"+k, S0, W, n); tw, fl, dv = wrist(k, Rl, Rhn); q = np.minimum(torso_gap(Rc, chest0, E, .045), torso_gap(Rc, chest0, (E+W)/2, .035)); C[:, j] = (g/70)**2*a.get("keep", .5)+(tw/65)**2+np.maximum(np.abs(tw)-75, 0)**2*.01+(fl/45)**2+np.maximum(np.abs(fl)-55, 0)**2*.01+(dv/20)**2+np.maximum(np.abs(dv)-22, 0)**2*.01+np.maximum(.012-q, 0)**2*4e4
            lam = .02*(G[:, None]-G[None])**2; reps = 3 if lp else 1; CC = np.concatenate([C]*reps); V = CC[0].copy(); B_ = np.zeros((len(CC), len(G)), int)
            for f in range(1, len(CC)): q = V[None]+lam; B_[f] = q.argmin(1); V = q.min(1)+CC[f]
            j = V.argmin(); path = [j]
            for f in range(len(CC)-1, 0, -1): j = B_[f][j]; path.append(j)
            g = G[np.array(path[::-1])]; g = g[F:2*F] if lp else g; g = soft(g, a.get("smooth", 5.), lp); pole = n0*np.cos(np.radians(g))[:, None]+m0*np.sin(np.radians(g))[:, None]
        Ru, Rl0, over, E = two_bone("upperarm"+k, S0, W, pole); tw, fl, dv = wrist(k, Rl0, Rhn); tw = np.degrees(np.unwrap(np.radians(tw))); Rl = mm(Rl0, rot(LEN["upperarm"+k]["f0"], tw*a.get("share", .6)))
        R[:, ix["upperarm_"+k]] = Ru; put("lowerarm_"+k, Rl); put("hand_"+k, Rhn); D["arm_"+k] = dict(over=over, twist=tw, flex=fl, dev=dv, gap=np.minimum(torso_gap(Rc, chest0, E, .045), torso_gap(Rc, chest0, (E+W)/2, .035)), target=tgt, pt=pt, elbow=np.degrees(np.arccos(np.clip(dot(nrm(E-S0), nrm(W-E)), -1, 1))))
        LF = finger_L(k, fr(c.get("fing_"+k, EASY), F, (5, 5)))
        for b, L in LF.items(): p = s.par[b]; R[:, b] = mm(R[:, p], L); P[:, b] = P[:, p]+mv(R[:, p], H[b]-H[p])
        # leg
        g = c["foot_"+k]; Rf = fr(g.get("R", I3), F, (3, 3)); an = fr(g["p"], F, (3,)); i = ix["thigh_"+k]; P[:, i] = P[:, 1]+mv(Rp, H[i]-H[1]); Rt, Rk, over, E = two_bone("thigh"+k, P[:, i], an, fr(g["pole"], F, (3,))); Rf = mm(Rk, fr(g["rel"], F, (3, 3))) if "rel" in g else Rf; f0 = LEN["thigh"+k]["f0"]; tw = twist_of(mm(tr(Rk), Rf), f0); Rk = mm(Rk, rot(f0, np.clip(tw, -60, 60)*g.get("share", .4))); R[:, i] = Rt; put("calf_"+k, Rk); put("foot_"+k, Rf); put("ball_"+k, mm(Rf, rot(X, -fr(g.get("toe", 0.), F, ()))))
        D["leg_"+k] = dict(over=over, target=an, knee=np.degrees(np.arccos(np.clip(dot(nrm(E-P[:, i]), nrm(an-E)), -1, 1))), twist=tw)
    return R, pel-H[1], D
FOOT_Z = H[ix["foot_l"]][2]
def foot(x, y, yaw=0., z=0., pitch=0., knee=None, share=.4, toe=0.):
    """ankle over (x, y), foot turned out by yaw (+ to his left); z lifts the ankle; pitch + points the toes down"""
    F = max(np.size(q) for q in (x, y, yaw, z, pitch)); b = lambda q: np.broadcast_to(np.atleast_1d(np.asarray(q, float)), (F,)); yw = b(yaw); a = np.radians(yw)
    return dict(p=np.stack([b(x), b(y), FOOT_Z+b(z)], 1), R=mm(rot(Z, yw), rot(X, b(pitch))), pole=np.stack([np.sin(a*.85), -np.cos(a*.85), np.full(F, .15)], 1) if knee is None else np.asarray(knee, float), share=share, toe=toe)
def skin(R, t, frames=None, mask=None):
    """posed skin for some frames"""
    fs = np.arange(len(R)) if frames is None else np.atleast_1d(frames); _, T = s.fk(R[fs], t[fs]); W = s.W if mask is None else s.W[mask]; v = s.body if mask is None else s.body[mask]; return np.einsum('vb,fbij,vj->fvi', W, R[fs], v, optimize=True)+np.einsum('vb,fbi->fvi', W, T)
PART = lambda *n: s.W[:, [i for i, m in enumerate(s.names) if any(m.startswith(q) for q in n)]].sum(1) > .5
def take_apart(R, t):
    """one pose as the curves solve() uses"""
    P, _ = s.fk(R[None], t[None]); P = P[0]; o = dict(pel=P[1], Rp=R[1], Rc=R[ix["spine_03"]], Rh=R[ix["head"]], R=R, t=t, P=P)
    for k in "lr":
        S0, E, W = (P[ix[n+"_"+k]] for n in ("upperarm", "lowerarm", "hand")); u = nrm(W-S0); n = (E-S0); n = nrm(n-u*(n@u)); o["arm_"+k] = dict(p=W, pt=H[ix["hand_"+k]], R=R[ix["hand_"+k]], pole=n)
        S0, E, W = (P[ix[n+"_"+k]] for n in ("thigh", "calf", "foot")); u = nrm(W-S0); n = (E-S0); n = nrm(n-u*(n@u)); o["foot_"+k] = dict(p=W, R=R[ix["foot_"+k]], pole=n)
    return o
def grab(name, f=0): c = np.load(os.path.join(CLIPS, name+".npz")); return take_apart(c["R"][f], c["t"][f])
def local(R):
    """global deltas -> rotations against the parent bone"""
    L = R.copy()
    for i in range(1, NB): L[:, i] = mm(tr(R[:, s.par[i]]), R[:, i])
    return L
def unlocal(L):
    R = L.copy()
    for i in s.order:
        if s.par[i] >= 0: R[:, i] = mm(R[:, s.par[i]], L[:, i])
    return R
def settle(R, t, limb, k, W):
    """moves a wrist or ankle onto a path W with the least change to the limb; the hand or foot keeps its turn in the room"""
    names = ("thigh", "calf", "foot") if limb == "thigh" else ("upperarm", "lowerarm", "hand"); a, b, c = (ix[n+"_"+k] for n in names); L = local(R); P, _ = s.fk(R, t); g = LEN[limb+k]; S0, E = P[:, a], P[:, b]
    v = W-S0; d = np.linalg.norm(v, axis=1); dm = np.minimum(d, (g["l1"]+g["l2"])*.9995); u = nrm(v); n = E-S0; n = nrm(n-u*dot(n, u)[:, None]); ca = np.clip((g["l1"]**2+dm**2-g["l2"]**2)/(2*g["l1"]*dm), -1, 1); E1 = S0+(u*ca[:, None]+n*np.sqrt(1-ca*ca)[:, None])*g["l1"]; W1 = S0+u*dm[:, None]
    R = R.copy(); keep = R[:, c].copy(); R[:, a] = mm(np.stack([align(x, y) for x, y in zip(E-S0, E1-S0)]), R[:, a]); cur = mv(R[:, b], g["off"]); R[:, b] = mm(np.stack([align(x, y) for x, y in zip(cur, W1-E1)]), R[:, b]); R[:, c] = keep
    for i in s.order:       # everything further out keeps its own bend
        p = s.par[i]
        if p >= 0 and i not in (a, b, c):
            q = p
            while q >= 0 and q != c: q = s.par[q]
            if q == c: R[:, i] = mm(R[:, p], L[:, i])
    return R
def pin_ends(R, t, start=None, end=None, n=14, feet=None, hands=None):
    """makes the first and last picture exactly the given poses (R, t); the small difference fades over n pictures; feet and hands (side -> ankle or wrist path) are then put back on their places"""
    F = len(R); L = local(R); t = t.copy(); L0 = L.copy(); t0 = t.copy()
    for ends, e, w in ((start, 0, 1-mj(np.arange(F)/n)), (end, F-1, 1-mj((F-1-np.arange(F))/n))):
        if ends is None: continue
        L1 = local(ends[0][None])[0]
        for i in range(NB): d = tr(L0[e, i])@L1[i]; L[:, i] = mm(L[:, i], slerp(np.tile(I3, (F, 1, 1)), np.tile(d, (F, 1, 1)), w))
        t += w[:, None]*(ends[1]-t0[e])
    R = unlocal(L)
    for limb, paths in (("thigh", feet or {}), ("upperarm", hands or {})):
        for k, path in paths.items(): R = settle(R, t, limb, k, path)
    return R, t
# ---------------------------------------------------------------- files
axg = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1); CG = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def quat_g(R): q = q_from((CG@R@CG.T)[None])[0]; q = q if q[0] >= 0 else -q; return [round(float(v), 5) for v in (q[1], q[2], q[3], q[0])]
rnd = lambda v, n=4: [round(float(q), n) for q in np.ravel(v)]
def hold(prop, k, Rg, pg, bone=None):
    """prop frame -> grip note for clips.json, in the game's axes. Rg, pg: the thing's own axes and origin in the rest hand"""
    b = bone or "hand_"+k; return dict(prop=prop, hand=dict(l="left", r="right").get(k, k), bone=b, position=rnd(axg(np.asarray(pg, float)-H[ix[b]])), quaternion=quat_g(np.asarray(Rg, float)))
def save(name, R, t, loop, **meta):
    F = len(R); p = os.path.join(CLIPS, name+".npz"); q = os.path.join(CLIPS, ".%s.part.npz" % name); np.savez(q, R=np.asarray(R, float), t=np.asarray(t, float), fps=FPS, speed=0., loop=bool(loop), yaw=np.zeros(F)); os.replace(q, p)
    j = os.path.join(CLIPS, "clips.json"); d = json.load(open(j)) if os.path.exists(j) else dict(note="", clips={}); d["note"] = NOTE; d["clips"][name] = dict(loop=bool(loop), seconds=round((F if loop else F-1)/FPS, 4), frames=F, layer=meta.pop("layer", "full"), **meta); q = j+".part"; json.dump(d, open(q, "w"), indent=1); os.replace(q, j)
NOTE = "Axes as in the game: +X the person's left, +Y up, +Z forward, metres, measured from the root for the 1.71 m skeleton; multiply by the person's scale. rests: boxes the body rests on, at = centre of the box, size = full width, height, depth, top = height of its upper face. holds: the thing's own origin and axes placed in the hand bone (every bone rests unrotated, so bone axes are the model's axes at rest): thing = bone * translate(position) * rotate(quaternion xyzw). planted: ankle position over the ground and turn-out in degrees of feet that never move. from / to: which clip the first / last picture equals, and how far that clip's root is shifted. works_on: where the hands expect the work to be (pot, dough, bunch, fire, morsels, the seated person). lies: a thing from held.py that lies still in the room while the clip plays, placed from the root. moments: seconds at which something is taken, cut, dropped or bitten. second: the other hand is solved onto the thing too, attach it to the bone named and it stays in both. planted inside holds: the point of the thing that stays still on the ground. also: another thing the same grip fits. layer upper: use spine_01 and everything above it, keeping those bones' turns in the model's own axes, over idle or walk."
# ---------------------------------------------------------------- checks
def check(name, R, t, D, loop, planted="lr", quiet=False, solids=()):
    F = len(R); P, _ = s.fk(R, t); out = []; say = lambda *a: out.append(" ".join(str(q) for q in a))
    if loop: st = np.linalg.norm(np.diff(P, axis=0), axis=2).max(1); j = np.linalg.norm(P[0]-P[-1], axis=1).max(); a = np.linalg.norm((P[1]-P[0])-(P[0]-P[-1]), axis=1).max(); say("loop: join step %.1f mm, largest step inside %.1f mm, speed change at join %.2f mm/pic (inside max %.2f)" % (j*1e3, st.max()*1e3, a*1e3, np.linalg.norm(np.diff(P, 2, axis=0), axis=2).max()*1e3))
    else: say("largest step %.1f mm" % (np.linalg.norm(np.diff(P, axis=0), axis=2).max()*1e3))
    rel = local(R); w = angle(mm(tr(rel[:-1]), rel[1:])); i = np.unravel_index(w.argmax(), w.shape); say("fastest joint %s %.1f deg/pic at %d" % (s.names[i[1]], w.max(), i[0]))
    for k in "lr":
        a = D["arm_"+k]; at = P[:, ix["hand_"+k]]+mv(R[:, ix["hand_"+k]], a["pt"]-H[ix["hand_"+k]]); say("arm %s: miss %.1f mm, twist %.0f..%.0f, wrist bend %.0f..%.0f, sideways %.0f..%.0f, elbow %.0f..%.0f, room to torso %.0f mm" % (k, np.linalg.norm(at-a["target"], axis=1).max()*1e3, a["twist"].min(), a["twist"].max(), a["flex"].min(), a["flex"].max(), a["dev"].min(), a["dev"].max(), a["elbow"].min(), a["elbow"].max(), a["gap"].min()*1e3))
        l = D["leg_"+k]; q = P[:, ix["foot_"+k]]; say("leg %s: miss %.1f mm, knee %.0f..%.0f%s" % (k, np.linalg.norm(q-l["target"], axis=1).max()*1e3, l["knee"].min(), l["knee"].max(), ", ankle drift %.2f mm" % (np.linalg.norm(q-q[:1], axis=1).max()*1e3) if k in planted else ""))
    fs = np.linspace(0, F-1, 24 if loop else 40).astype(int); v = skin(R, t, fs); vl, vr = v[:, HM["l"].idx], v[:, HM["r"].idx]; g = [np.linalg.norm(vl[i, :, None]-vr[i, None], axis=2).min() if np.linalg.norm(vl[i].mean(0)-vr[i].mean(0)) < .3 else 9 for i in range(len(fs))]; min(g) < .03 and say("hands come within %.1f mm of each other at %d" % (min(g)*1e3, fs[int(np.argmin(g))]))
    say("lowest skin %.1f mm (sole rests at 9)" % (v[:, :, 2].min()*1e3))
    for nm, lo, hi, parts in solids:
        m = PART(*parts) if parts else np.ones(len(s.body), bool); lo, hi = np.array(lo), np.array(hi); q = v[:, m]; ins = np.minimum(q-lo, hi-q).min(2); say("  %s: deepest skin inside %.1f mm at %d" % (nm, max(0, ins.max())*1e3, fs[ins.max(1).argmax()]), "" if ins.max() <= 0 else "by "+", ".join(sorted({s.names[int(s.W[np.where(m)[0][i]].argmax())] for i in np.unique(np.where(ins > max(.002, ins.max()*.6))[1])})[:6]))
    if not quiet: print("== %s  %d pictures %.2f s" % (name, F, F/FPS)); print("\n".join("   "+q for q in out))
    return out
