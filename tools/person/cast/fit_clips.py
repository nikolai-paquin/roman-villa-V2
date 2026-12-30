"""fit_clips.py [refit] clip...: simulated cloth (family/sim_<fam>_*.npz) -> tracks of the family's cloth bones, kept outside the skin. WHO is the family's model person.
Weights come from the family's table; with refit they are solved again over all clips together (then run bank.py and dress everybody again). -> family/<fam>_bones.npz gets <clip>_R, <clip>_T"""
import sys, os, time, glob; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
os.environ.setdefault("OMP_NUM_THREADS", "2"); os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "2"); import numpy as np, tunic, json; from anim import *; from partlib import *; from bank import rows_of, order; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d; import cast
args = sys.argv[1:]; REFIT = "refit" in args; fam = cast.CAST[os.environ["WHO"]]["family"]; FD = os.path.join(BASE, "family"); s = S(); k = s; BF = os.path.join(FD, fam+"_bones.npz"); NEW = not os.path.exists(BF); PER = 4*tunic.HW; b0, l0 = tunic.BELT_S, tunic.LEN-tunic.BELT_S; TAIL = 10
SEED = [(PER*(i+o)/8, b0+l0*z) for z, o in ((.24, 0), (.56, .5), (.90, 0)) for i in range(8)]+[(.03, .09), (.06, .25), (PER/2-.03, .09), (PER/2-.06, .25), (PER*.127, b0*.73), (PER/4, b0*.70), (PER*.373, b0*.73), (PER*.645, b0*.73), (PER*.855, b0*.73)]      # a new family starts with these: three rings of eight in the skirt, sleeves, chest and back
Z = dict(names=["cloth_%02d" % (i+1) for i in range(len(SEED))], H=np.zeros((len(SEED), 3))) if NEW else dict(np.load(BF, allow_pickle=False)); CN = [str(x) for x in Z["names"]]; H = Z["H"]
hf, tf, vf, _, _ = tunic.drape(raw=True); t12, sub = tunic.to12(hf, tf); jb = int(round(tunic.BELT_S/.012)); rw = rows_of(jb, t12["nz"]); ids, pos, F = order(t12["grid"], np.arange(t12["nx"]+1), rw); gid = np.array(list(ids)); rest = vf[sub][gid]; N = len(gid); WF = os.path.join(FD, fam+"_weights.npz"); ti = np.array(pos); tab = None if NEW else dict(np.load(WF))
names = [str(n) for n in s.names]+CN; ix = {n: i for i, n in enumerate(names)}; W = np.zeros((N, len(names))); 
if NEW: xs = np.where(ti[:, 0] == 0, ti[:, 1]*.012, PER-ti[:, 1]*.012); zs = rw[ti[:, 2]]*.012; W[np.arange(N), len(s.names)+np.stack([np.hypot(np.minimum(np.abs(xs-a), PER-np.abs(xs-a)), zs-b) for a, b in SEED], 1).argmin(1)] = 1
else: [W.__setitem__((slice(None), ix[str(b)]), tab["W"][ti[:, 0], ti[:, 1], ti[:, 2], a]) for a, b in enumerate(tab["names"])]
W /= W.sum(1, keepdims=True); nb = len(s.names); cb = np.arange(nb, len(names)); UB = np.where(W[:, :nb].any(0))[0]
sims = {}
for f in glob.glob(os.path.join(FD, "sim_%s_*.npz" % fam)):
    z = np.load(f)
    for n in z.files:
        if n.endswith("_v"): sims[n[:-2]] = (z[n], z[n[:-2]+"_f"])
want = [a for a in args if a not in ("refit", "first")] or sorted(sims)
def procr(v, x, w, prior=None, q=None):
    """best rigid motion of the points v onto x; where the points say little (a flat or folded patch) the prior rotation decides"""
    if q is None: w = w/w.sum(); cv = w@v; cx = np.einsum('n,fnj->fj', w, x); A = np.einsum('n,ni,fnj->fij', w, v-cv, x-cx[:, None])
    else:      # q: points that count more in some pictures
        w = w*q; w = w/w.sum(1, keepdims=True); cv = w@v; cx = np.einsum('fn,fnj->fj', w, x); A = np.einsum('fni,fnj->fij', w[:, :, None]*(v[None]-cv[:, None]), x-cx[:, None])
    if prior is not None: A = A+.10*(w@((v-(cv if q is None else cv.mean(0)))**2).sum(1)*np.ones(len(x)))[:, None, None]*np.swapaxes(prior, 1, 2)
    U, _, Vt = np.linalg.svd(A); D = np.sign(np.linalg.det(np.einsum('fji,fkj->fik', Vt, U))); M = np.tile(np.eye(3), (len(x), 1, 1)); M[:, 2, 2] = D; R = np.einsum('fji,fjk,flk->fil', Vt, M, U); return R, cx-np.einsum('fij,fj->fi', R, np.broadcast_to(cv, cx.shape))
# the skin the cloth has to stay outside of
skin = ~(s.W[:, [i for i, n in enumerate(s.names) if n.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb", "lowerarm", "foot", "ball")]].sum(1) > .5) & (s.body[:, 2] < 1.47); sv = np.where(skin)[0]; bf = s.faces[skin[s.faces].all(1)]; hem = rest[:, 2].min()
def skinpts(R, P):
    T = P-np.einsum('bij,bj->bi', R, s.H); return np.einsum('nb,bij,nj->ni', s.W, R, s.body)+s.W@T
def outward(Y, B, gap):
    """how far each cloth point must move to lie gap outside the skin"""
    n = np.zeros_like(B); q = np.cross(B[bf[:, 2]]-B[bf[:, 0]], B[bf[:, 3]]-B[bf[:, 1]]); [np.add.at(n, bf[:, a], q) for a in range(4)]; n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12; d, i = cKDTree(B[sv]).query(Y, k=4, distance_upper_bound=.09); ok = np.isfinite(d[:, 0]); out = np.zeros_like(Y); i = np.where(np.isfinite(d), i, 0); w = np.where(np.isfinite(d), 1/(d+.003)**2, 0); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); nn = np.einsum('nk,nkj->nj', w, n[sv][i]); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-12; h = np.einsum('nk,nkj,nj->n', w, Y[:, None]-B[sv][i], nn); m = ok & (h < gap) & (h > -.07); out[m] = nn[m]*(gap[m]-h[m])[:, None]; return out, h, m
ROUNDS = 7; low = rest[:, 2] < tunic.GB["Z_BELT"]-.02; GAP = np.where(low, .009, .004)
LAP = {}; HANDP = np.where(s.W[:, [i for i, n in enumerate(s.names) if n.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb")]].sum(1) > .5)[0]
def load(n):
    v, fr = sims[n]; c = np.load(os.path.join(BASE, "clips", n+".npz")); L = len(fr); y = v[:L].astype(float).copy(); loop = bool(c["loop"])
    if loop and len(v) >= L+TAIL: w = smooth(np.arange(TAIL)/TAIL)[:, None, None]; y[:TAIL] = v[L:L+TAIL]*(1-w)+y[:TAIL]*w
    y = gaussian_filter1d(y, 1.0, axis=0, mode="wrap" if loop else "nearest"); R, t = c["R"][fr], c["t"][fr]; P, _ = s.fk(R, t)
    if n == "climb":      # with the knees up and apart the front of the skirt is stretched from thigh to thigh, it never hangs open between them
        ib = {b: list(map(str, s.names)).index(b) for b in ("thigh_l", "thigh_r", "calf_l", "calf_r")}; zb = tunic.GB["Z_BELT"]; u = np.clip((zb-rest[:, 2])/(zb-hem), 0, 1); side = np.clip((rest[:, 0]/.150+1)/2, 0, 1); mw = smooth((.215-np.abs(rest[:, 0]))/.08)*smooth((u-.10)/.22)*smooth(-rest[:, 1]/.03)
        fr_ = {b: np.einsum('fij,j->fi', R[:, ib[b]], np.array([0, -1., 0])) for b in ("thigh_l", "thigh_r")}; flex = np.stack([np.degrees(np.arccos(np.clip(-(lambda d: d/np.linalg.norm(d, axis=1, keepdims=True))(P[:, ib["calf_"+q]]-P[:, ib["thigh_"+q]])[:, 2], -1, 1))) for q in "lr"], 1).max(1); up = gaussian_filter1d(smooth((flex-28)/30), 2., mode="nearest")
        def edge(q):      # along the top of the thigh, and what is longer than the thigh falls over the knee
            a, d = P[:, ib["thigh_"+q]], P[:, ib["calf_"+q]]-P[:, ib["thigh_"+q]]; Lt = np.linalg.norm(d, axis=1).mean(); go = zb-rest[:, 2]-(zb-s.H[ib["thigh_"+q], 2]); al = np.clip(go/Lt, 0, 1); hang = np.maximum(go-Lt, 0); k = np.clip(hang/.05, 0, 1); return a[:, None]+d[:, None]*(al+.13*k)[None, :, None]+fr_["thigh_"+q][:, None]*((.108-.030*al)*(1-.55*k))[None, :, None]-np.array([0, 0, 1.])*hang[None, :, None]
        tgt = edge("r")*(1-side)[None, :, None]+edge("l")*side[None, :, None]; gap = np.clip((np.linalg.norm(P[:, ib["calf_l"]]-P[:, ib["calf_r"]], axis=1)-.16)/.18, 0, 1); tgt[..., 2] -= .165*gap[:, None]*(np.sin(np.pi*side)**.8*smooth((u-.12)/.45))[None]; w_ = (mw[None]*up[:, None])[..., None]; y = y*(1-w_)+tgt*w_
    if n.startswith("sit"):      # hands lie on the lap, never under it (the simulated cloth does not know them)
        T = P-np.einsum('fbij,bj->fbi', R, s.H); hb = s.body[HANDP]; hw = s.W[HANDP]; LAP[n] = np.zeros(y.shape[:2])
        for f in range(len(y)):
            q = np.einsum('nb,bij,nj->ni', hw, R[f], hb)+hw@T[f]; d, i = cKDTree(q[:, :2]).query(y[f][:, :2], k=16, distance_upper_bound=.045); ok = np.isfinite(d); zz = np.where(ok, np.r_[q[:, 2], 9.][np.where(ok, i, len(q))], 9.).min(1)-.010; fall = smooth((.045-np.where(ok[:, 0], d[:, 0], .045))/.022); m = low & (y[f][:, 2] > zz) & (y[f][:, 2] < zz+.13); y[f][m, 2] += ((zz-y[f][:, 2])*fall)[m]; LAP[n][f] = fall*(low & (np.abs(y[f][:, 2]-zz) < .05))
        y = gaussian_filter1d(y, .8, axis=0, mode="wrap" if loop else "nearest")
    return y, R, P, loop, fr, len(c["R"])
def calm(R, wrap, sig=2.5): q = gaussian_filter1d(R, sig, axis=0, mode="wrap" if wrap else "nearest"); U, _, Vt = np.linalg.svd(q); D = np.sign(np.linalg.det(U@Vt)); U[:, :, 2] *= D[:, None]; return U@Vt
def solve(x, R, P, it=8, start=None, wrap=None, q=None):
    """wrap: True for a loop, False for a clip played once, None when the pictures are not a sequence"""
    T = P-np.einsum('fbij,bj->fbi', R, s.H); fix = sum(W[:, b][None, :, None]*(np.einsum('fij,nj->fni', R[:, b], rest)+T[:, b][:, None]) for b in UB); use = [j for j in cb if (W[:, j] > .02).sum() >= 8]; cR, cT = {}, {}
    for j in cb:
        if start: cR[j], cT[j] = start[0][:, j-nb].copy(), start[1][:, j-nb].copy()
        else: cR[j], cT[j] = procr(rest, x, W[:, j]**2+1e-9)
    C = {j: np.einsum('fij,nj->fni', cR[j], rest)+cT[j][:, None] for j in cb}; Y = fix+sum(W[:, j][None, :, None]*C[j] for j in cb)
    seq = lambda M: M if wrap is None else calm(M, wrap)
    for _ in range(it):
        for j in use:
            pr = seq(cR[j]); w = W[:, j]; m = w > .02; r = x[:, m]-Y[:, m]+C[j][:, m]*w[m][None, :, None]; cR[j], cT[j] = procr(rest[m], r/w[m][None, :, None], w[m]**2, pr, None if q is None else q[:, m]); new = np.einsum('fij,nj->fni', cR[j], rest)+cT[j][:, None]; Y += (new-C[j])*w[None, :, None]; C[j] = new
    return np.stack([cR[j] for j in cb], 1), np.stack([cT[j] for j in cb], 1), Y
FIXB = ["pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "thigh_l", "thigh_r"]+(["calf_l", "calf_r"] if tunic.LEN > 1.2 else [])
def lying():
    """cloth lying on the shoulders is carried by them: how much, and the skin's own weights there"""
    top = s.body[:, 2] > 1.25; d, i = cKDTree(s.body[top]).query(rest, k=6); w = 1/(d+.004)**2; w /= w.sum(1, keepdims=True); bw = np.einsum("nk,nkb->nb", w, s.W[top][i]); o = np.zeros_like(W)
    for a, b in enumerate(s.names):
        to = b if b in FIXB[:8] else "spine_03" if b in ("neck_01", "head") else "upperarm"+b[-2:] if "arm" in b else None
        if to: o[:, ix[to]] += bw[:, a]
    q = o.sum(1, keepdims=True); return np.where(q > .3, o/np.maximum(q, 1e-9), W), smooth((.050-d[:, 0])/.022)*smooth((rest[:, 2]-1.33)/.06)*smooth((.215-np.abs(rest[:, 0]))/.05)*(q[:, 0] > .3)
def old_sims():
    """walk, idle and turns from 08_sim.py, cross-faded and turned as 10_tunic.py does it: name -> (points, clip frames)"""
    if not os.path.exists(os.path.join(SRC, "sim_stand.npz")): return {}
    A, B_ = np.load(os.path.join(SRC, "sim_walk.npz")), np.load(os.path.join(SRC, "sim_stand.npz")); sp = lambda z, n: z["spans"][list(z["names"]).index(n)]; o = {}; a, b = sp(A, "walk"); L = b-a; w = smooth((np.arange(L)-(L-14))/14.)[:, None, None]; o["walk"] = (A["v"][a:b]*(1-w)+A["v"][a-L:a]*w)[:, gid]
    V = B_["v"][:, gid]; a, b = sp(B_, "idle"); o["idle"] = V[a:b].astype(float); a, b = sp(B_, "turn_left"); o["turn_left"] = V[a:b].astype(float); a, b = sp(B_, "turn_right"); o["turn_right"] = V[a:b].astype(float)@axang((0, 0, 1), 90); return {n: gaussian_filter1d(v, 1., axis=0, mode="wrap" if n in ("walk", "idle") else "nearest") for n, v in o.items()}
def refit(rounds=6):
    """the family's weights once more, over all clips together: the body bones may now carry cloth too, thighs included (a lap is carried by the thighs)"""
    from scipy.optimize import nnls; global W, UB; X, RR, PP, fw = [rest[None]], [np.tile(np.eye(3), (1, nb, 1, 1))], [s.H[None]], [6.]
    for n, v in old_sims().items(): c = np.load(os.path.join(BASE, "clips", n+".npz")); i = np.arange(0, len(v), dict(walk=1, idle=12).get(n, 3)); X.append(v[i]); RR.append(c["R"][i]); PP.append(s.fk(c["R"][i], c["t"][i])[0]); fw += [1.6 if n == "walk" else .8]*len(i)
    for n in sorted(sims): x, R, P, loop, fr, L = load(n); m = 9 if loop and n != "walk" else 16; i = np.linspace(0, len(x)-1, m).astype(int); B = [skinpts(R[f], P[f]) for f in i]; y = np.stack([a+outward(a, b, GAP)[0] for a, b in zip(x[i], B)]); X.append(y); RR.append(R[i]); PP.append(P[i]); fw += [dict(walk=1.6*39/9).get(n, .8)]*m
    X, RR, PP, fw = np.concatenate(X), np.concatenate(RR), np.concatenate(PP), np.array(fw); fq = np.sqrt(fw)[:, None]; T = PP-np.einsum('fbij,bj->fbi', RR, s.H); FC = {ix[b]: np.einsum('fij,nj->fni', RR[:, ix[b]], rest)+T[:, ix[b]][:, None] for b in FIXB}; A6 = [set() for _ in range(N)]; W0 = W.copy(); print("REFIT frames", len(X), flush=True); st = None
    for q in F:
        for a, b in zip(q, q[1:]+q[:1]): A6[a].add(b); A6[b].add(a)
    mean = lambda w: np.array([w[list(a)].mean(0) if a else w[i] for i, a in enumerate(A6)]); cand_b = np.array([ix[b] for b in FIXB]+list(cb)); keepold = np.maximum(smooth((rest[:, 2]-1.31)/.07)*smooth((.215-np.abs(rest[:, 0]))/.05), 0)
    if NEW: W0, keepold = lying(); rounds += 3
    for r in range(rounds):
        cR, cT, Y = solve(X, RR, PP, 5, st); st = (cR, cT); e = np.linalg.norm(Y-X, axis=2)*1000; print("REFIT round", r, "mean %.1f p95 %.1f | rest %.1f walk %.1f | new clips %.1f" % (e.mean(), np.percentile(e, 95), e[0].mean(), e[1:40].mean(), e[106:].mean()), flush=True)
        if r == rounds-1: break
        C = np.stack([FC[j] if j in FC else np.einsum('fij,nj->fni', cR[:, j-nb], rest)+cT[:, j-nb][:, None] for j in cand_b], 2); Wm = mean(W)[:, cand_b]; Wn = np.zeros_like(W); mr = np.sqrt(.05*len(X)*.01)
        for i in range(N):
            A = (C[:, i]*fq[:, :, None]).transpose(0, 2, 1).reshape(-1, len(cand_b)); b = (X[:, i]*fq).ravel(); er = np.linalg.norm(A-b[:, None], axis=0); cd = np.unique(np.r_[np.argsort(er)[:9], np.where(Wm[i] > .02)[0]]); Aa = np.vstack([A[:, cd]-b[:, None], np.full((1, len(cd)), 30.), mr*np.eye(len(cd))]); bb = np.r_[np.zeros(len(A)), 30., mr*Wm[i][cd]]; w, _ = nnls(Aa, bb)
            if (w > 0).sum() > 4: c2 = np.argsort(-w)[:4]; w2, _ = nnls(Aa[:, c2], bb); w = np.zeros(len(cd)); w[c2] = w2
            Wn[i, cand_b[cd]] = w/w.sum()
        W = Wn*(1-keepold[:, None])+W0*keepold[:, None]; c4 = np.sort(W, 1)[:, -4][:, None]; W = np.where(W >= c4, W, 0); W[W < .01] = 0; W /= W.sum(1, keepdims=True); UB = np.where(W[:, :nb].any(0))[0]
    nm = [n for i, n in enumerate(names) if W[:, i].any() or n in CN]; Tn = np.zeros((2, t12["nx"]+1, len(rw), len(nm))); at = {tuple(p): i for i, p in enumerate(pos)}; g = t12["grid"]
    for sd in (0, 1):
        for i in range(t12["nx"]+1):
            for j in range(len(rw)): Tn[sd, i, j] = W[ids[g[sd, i, rw[j]]]][[ix[n] for n in nm]]
    if NEW: H[:] = np.array([(W[:, j]@rest)/max(W[:, j].sum(), 1e-9) for j in cb]); Z["H"] = H; Z["names"] = np.array(CN); print("NEW BONES", len(CN), H.round(2).tolist())
    np.savez(WF+".part.npz", **dict(tab or dict(x=np.arange(t12["nx"]+1)*.012/(2*tunic.HW), z=rw*.012, belt=tunic.BELT_S, length=tunic.LEN), W=Tn, names=nm, rowz=np.array([rest[(ti[:, 2] == j) & (np.abs(ti[:, 1]/t12['nx']-.5) < .25)][:, 2].mean() for j in range(len(rw))]))); os.replace(WF+".part.npz", WF); print("REFIT table", Tn.shape, "carried by thighs", int((W[:, [ix["thigh_l"], ix["thigh_r"]]].sum(1) > .3).sum()))
    first()
def first():
    for n, v in old_sims().items():      # the first clips get tracks that belong to the new weights
        c = np.load(os.path.join(BASE, "clips", n+".npz")); P = s.fk(c["R"], c["t"])[0]; cR, cT, Y = solve(v, c["R"], P, 8, None, n in ("walk", "idle")); Z[n+"_R"], Z[n+"_T"] = cR, cT; e = np.linalg.norm(Y-v, axis=2)*1000; print("FIT %-12s %3d f  error mm mean %.1f p95 %.1f max %.0f" % (n, len(v), e.mean(), np.percentile(e, 95), e.max()), flush=True)
def one(n):
    t0 = time.time(); x, R, P, loop, fr, L = load(n); lap = LAP.get(n); cR, cT, Y = solve(x, R, P, wrap=loop, q=None if lap is None else 1+10*lap); e0 = np.linalg.norm(Y-x, axis=2)*1000; Bs = [skinpts(R[f], P[f]) for f in range(len(R))]; tot = np.zeros_like(x); rep = []
    near = [np.array(l) for l in cKDTree(rest).query_ball_point(rest, .045)]; from scipy.sparse import csr_matrix; SP = csr_matrix((np.ones(sum(map(len, near))), (np.repeat(np.arange(N), [len(l) for l in near]), np.concatenate(near))), shape=(N, N)); SP = SP.multiply(1/np.asarray(SP.sum(1))).tocsr(); wm = 'wrap' if loop else 'nearest'; deep = np.zeros(x.shape[:2])
    for r in range(ROUNDS+1):
        o = [outward(Y[f], Bs[f], GAP if lap is None else GAP-.024*lap[f]) for f in range(len(x))]; push = np.stack([q[0] for q in o]); rep.append((int(max((q[2] & (q[1] < 0)).sum() for q in o)), round(float(max(-(q[1][q[2]]).min(initial=0) for q in o))*1000)))
        if r == ROUNDS: break
        
        for f in range(len(x)): spread = SP@push[f]; l_ = np.linalg.norm(push[f], axis=1); push[f] = np.where((np.linalg.norm(spread, axis=1) > l_)[:, None], spread, push[f]); deep[f] = np.maximum(deep[f], np.linalg.norm(push[f], axis=1))
        tot = gaussian_filter1d(tot+push*1.2, .8, axis=0, mode=wm); q = 1+14*np.clip(gaussian_filter1d(deep, 1.0, axis=0, mode=wm)/.012, 0, 1); q = q if lap is None else np.maximum(q, 1+14*lap); cR, cT, Y = solve(x+tot, R, P, 4, (cR, cT), loop, q)
    # back to every picture of the clip, and a last touch of smoothing
    F_ = np.arange(L); 
    def every(a, rot):
        a = np.concatenate([a, a[:1]]) if loop else a; f_ = np.r_[fr, L] if loop else fr; i = np.clip(np.searchsorted(f_, F_, side="right")-1, 0, len(f_)-2); u = ((F_-f_[i])/(f_[i+1]-f_[i])); return slerp(a[i], a[i+1], u) if rot else a[i]*(1-u[:, None, None])+a[i+1]*u[:, None, None]
    pc = np.einsum('fjab,jb->fja', cR, H)+cT; pc = gaussian_filter1d(every(pc, False), 1.2, axis=0, mode="wrap" if loop else "nearest"); Rq = every(cR, True) if fr[1]-fr[0] > 1 else cR; Rm = gaussian_filter1d(Rq, 1.2, axis=0, mode="wrap" if loop else "nearest"); U, _, Vt = np.linalg.svd(Rm); Rq = U@Vt; out_ = (Rq, pc-np.einsum('fjab,jb->fja', Rq, H)); st = np.degrees(np.arccos(np.clip((np.einsum('fjab,fjab->fj', Rq[1:], Rq[:-1])-1)/2, -1, 1))).max()
    print("FIT %-12s %3d f  error mm mean %.1f p95 %.1f max %.0f | after keeping out: mean %.1f | inside skin points/mm per round %s | fastest bone %.0f deg/frame %.0fs" % (n, L, e0.mean(), np.percentile(e0, 95), e0.max(), (np.linalg.norm(Y-x, axis=2)*1000).mean(), rep, st, time.time()-t0), flush=True)
    return n, out_
if __name__ == "__main__":
    if REFIT: refit()
    elif "first" in args: first()
    def save(): np.savez(BF+".part.npz", **Z); os.replace(BF+".part.npz", BF)
    save(); import multiprocessing as mp
    with mp.get_context("fork").Pool(int(os.environ.get("JOBS", 5))) as pool:
        for n, (a, b) in pool.imap_unordered(one, want, 1): Z[n+"_R"], Z[n+"_T"] = a, b
    save()
