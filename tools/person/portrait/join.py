"""join.py <id>: puts the head made from a portrait on that person's own body. Shoulders, clothes and joints stay as they are; the head, its eyes, lashes, teeth, brows, hair and beard are new, and whatever lies on the head (rolled hair, a scarf, ear-rings) moves along.
Starts from what the older recipe left, kept once in sources/person/cast/<id>/before/, so it can be run again and again. Afterwards: bake the shade, export, pack (head.sh does all of it)."""
import os, sys, shutil, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); T_ = os.path.dirname(HERE); ROOT_ = os.path.abspath(os.path.join(HERE, '../../..')); who = sys.argv[1]; CASTD = os.path.join(ROOT_, 'sources/person/cast', who); os.environ.update(WHO=who, PERSON_SRC=CASTD); sys.path[:0] = [HERE, T_, os.path.join(T_, 'cast')]
from lib import *; from build import control, SHAPES; from subdiv import split, split_flat; import face as fc; from who import WHO
import hairline as hl; from partlib import put, Build; import cast as casting
from scipy.spatial import cKDTree; from scipy.interpolate import RBFInterpolator; from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import splu
KK = hl.KK; P_ = WHO[who]; PARTS, TEX, OLD = (os.path.join(CASTD, q) for q in ('parts', 'tex', 'before'))
MOVES = ['blink', 'squint', 'browUp', 'browIn', 'browDown', 'a', 'i', 'u', 'o', 'press', 'smile']      # what the page can do with a face (src/render/people.ts)
LIPS = ['browUp', 'browIn', 'browDown', 'a', 'i', 'u', 'o', 'press', 'smile']      # those that move hair on the face
# ---- what there was before
WORN = ['hairdo', 'hair', 'scarf', 'tie', 'plait', 'jewel', 'linen', 'cloak', 'harness']
if not os.path.exists(OLD+'/skel.npz'):
    os.makedirs(OLD, exist_ok=True)
    for q in ['head', 'head_cut', 'face_detail', 'eyeballs']+WORN:
        if os.path.exists(f'{PARTS}/{q}.pkl'): shutil.copy2(f'{PARTS}/{q}.pkl', f'{OLD}/{q}.pkl')
    for q in ('skin_head_color', 'skin_head_normal', 'skin_head_rough', 'skin_limbs_color', 'eyes_color', 'eyes_rough', 'hair_color', 'hairdo_color'):
        if os.path.exists(f'{TEX}/{q}.png'): shutil.copy2(f'{TEX}/{q}.png', f'{OLD}/{q}.png')
    shutil.copy2(CASTD+'/skel.npz', OLD+'/skel.npz')
old = lambda n: pickle.load(open(f'{OLD}/{n}.pkl', 'rb'))
def bodies_():
    z = dict(np.load(OLD+'/skel.npz', allow_pickle=False)); c = np.load(os.path.join(ROOT_, 'sources/person/skel.npz')); return z, c
Z0, CAN = bodies_(); names = [str(n) for n in Z0['names']]; ix = {n: i for i, n in enumerate(names)}; b0, W, rest = Z0['body'].astype(float), Z0['W'].astype(float), Z0['rest'].copy(); canon = CAN['body'].astype(float); A = np.load(MH+'/atlas.npz')
toV = lambda a: np.stack([np.asarray(a)[..., 0], -np.asarray(a)[..., 2], np.asarray(a)[..., 1]], -1)
# ---- the portrait's head, in place: as large as it was measured, eyes at the height the joints expect
K = control(who); keep, fq, fu, uv, eyes, mou, C = K['keep'], K['fq'], A['head_uvi'], A['head_uv'], K['eyes'], K['mou'], K['C']; n = len(keep); eye0 = (CAN['rest'][ix['eye_l'], :3, 3]+CAN['rest'][ix['eye_r'], :3, 3])/2; off = eye0-(toV(C['l'])+toV(C['r']))/2; X = toV(K['X'])+off; bk, Wh, ck = b0[keep], W[keep, ix['head']], canon[keep]
E = np.unique(np.sort(np.concatenate([fq[:, [0, 1]], fq[:, [1, 2]], fq[:, [2, 3]], fq[:, [3, 0]]]), 1), axis=0); E = E[E[:, 0] != E[:, 1]]; L_ = 1/np.maximum(np.linalg.norm(ck[E[:, 0]]-ck[E[:, 1]], axis=1), 2e-4); Ad = coo_matrix((np.r_[L_, L_], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); deg = np.asarray(Ad.sum(1)).ravel(); Lp = (diags(deg)-Ad).tocsr(); ave = lambda d: (Ad@d)/np.maximum(deg, 1e-9)[:, None]
d = X-bk; ear = np.linalg.norm(K['M'].target('ears/r-ear-wing-incr')+K['M'].target('ears/l-ear-wing-incr'), axis=1)[keep]; ear = np.clip((ear-.0008)/.0016, 0, 1); back = P_.get('skull', .7)*hl.sstep(-.050, .015, ck[:, 1])*hl.sstep(1.545, 1.59, ck[:, 2])*(1-ear)      # the back of the skull lies hidden under the hair in both pictures: there the body's own says more
for _ in range(12): back = .5*back+.5*ave(back[:, None])[:, 0]*(1-ear)
deep = np.minimum(d[:, 1], 0) if False else d[:, 1]; d = d*(1-back[:, None])
hi, lo = Wh > .90, Wh < .03; free = np.where(~hi & ~lo)[0]; fix = np.where(hi | lo)[0]; d[lo] = 0; M2 = (Lp@diags(1/np.maximum(deg, 1e-9))@Lp).tocsr(); d[free] = splu(M2[free][:, free].tocsc()).solve(-(M2[free][:, fix]@d[fix])); V0 = bk+d
crease = set()
for r in [mou[9]]+[eyes[sd][q] for sd in 'lr' for q in (9, 10)]: crease |= {(int(a), int(b)) for a, b in zip(r, np.roll(r, -1))}
Q, T, _ = split(fq, n, crease); QU, TU = split_flat(fu, len(uv)); UV = TU@uv; w_up = hl.sstep(.35, .92, Wh)[:, None]; lim = T@V0; V = lim+T@((V0-lim[:n])*(1-w_up)); V[:n] = V0+(lim[:n]-V0)*w_up; N = normals(V, Q); nf = len(fq)
Zs = {k: K['Z'][k] for k in SHAPES}; still = hl.sstep(.05, .6, Wh)[:, None]; mv = lambda k: T@(toV(Zs['lidL']+Zs['lidR'] if k == 'blink' else Zs[k])*still); D = {k: mv(k) for k in MOVES}; WT = np.asarray(T@W[keep]); ROW = np.full((n, 3), -4.)
for j, a in enumerate((mou, eyes['l'], eyes['r'])):
    for r, i in enumerate(a): ROW[i, j] = r
Rf = T@ROW; EAR = T@ear; canf = T@ck; print('%-12s head moved: %.1f mm in the middle, %.1f at most; neck between %d points' % (who, np.median(np.linalg.norm(d[hi], axis=1))*1e3, np.linalg.norm(d, axis=1).max()*1e3, len(free)))
body = b0.copy(); body[keep] = V[:n]
for sd in 'lr': h = toV(C[sd])+off; i = ix['eye_'+sd]; Z0['tail'][i] = Z0['tail'][i]+h-rest[i, :3, 3]; rest[i, :3, 3] = h
ball = float(K['ball']); np.savez(CASTD+'/skel.npz', **{**Z0, 'rest': rest, 'body': body.astype(Z0['body'].dtype), 'eye_r': ball})
# ---- which faces are drawn twice as fine: lids, lips, nose, ears
fw = Wh[fq].min(1); H = fw > .45; c = V[fq].mean(1); near = ROW[fq].max(1); nose = (np.abs(c[:, 0]) < .024) & (c[:, 1] < eye0[1]+.010) & (c[:, 2] > eye0[2]-.066) & (c[:, 2] < eye0[2]+.012); fine = H & (((near.max(1) >= 0) & (near.max(1) < 12.5)) | nose | (ear[fq].max(1) > .35)); eyehole = near[:, 1:].max(1) > 13.5; H &= ~eyehole; fine &= ~eyehole
if P_.get('shaved') or KK['bald']: fine |= H & (c[:, 2] > eye0[2]+.05)
mids = np.stack([Q[:nf, 1], Q[nf:2*nf, 2], Q[2*nf:3*nf, 3], Q[3*nf:, 0]], 1); midu = np.stack([QU[:nf, 1], QU[nf:2*nf, 2], QU[2*nf:3*nf, 3], QU[3*nf:, 0]], 1); used = np.zeros(len(V), bool); used[mids[fine]] = True; F, U = [], []
for i in np.where(H)[0]:
    if fine[i]:
        for k in range(4): a, b = Q[i+k*nf], QU[i+k*nf]; p = [j for j in range(4) if a[j] != a[j-1]]; F.append([int(a[j]) for j in p]); U.append([tuple(UV[b[j]]) for j in p])
        continue
    f, u = [], []
    for k in range(4):
        if k and fq[i, k] == fq[i, k-1]: continue
        f.append(int(fq[i, k])); u.append(tuple(uv[fu[i, k]]))
        if used[mids[i, k]] and fq[i, k] != fq[i, (k+1) % 4]: f.append(int(mids[i, k])); u.append(tuple(UV[midu[i, k]]))
    r0 = next((x for x, y in enumerate(f) if y >= n), 0); F.append(f[r0:]+f[:r0]); U.append(u[r0:]+u[:r0])      # a fan from the middle of an edge has no flat triangles
# ---- the collar: what was cut and tucked in under the clothes stays, moved by what the neck moved
pre, cut = old('head'), old('head_cut'); key = lambda u: tuple(np.round(np.asarray(u, float), 5).ravel()); at = {key(u): i for i, u in enumerate(pre['uv'])}; src = np.full(len(cut['v']), -1); cw = np.asarray(cut['W'].get('head', np.zeros(len(cut['v'])))); kept = []
for j, (f, u) in enumerate(zip(cut['f'], cut['uv'])):
    i = at.get(key(u))
    if i is not None:
        for a, b in zip(f, pre['f'][i]): src[a] = np.searchsorted(keep, pre['src'][b]) if False else b
    if (cw[f].min() > .45 if i is None else fw[i] > .45): continue
    kept.append(j)
psrc = np.asarray(pre['src']); tk = np.full(13380, -1); tk[keep] = np.arange(n); csrc = np.where(src >= 0, tk[psrc[np.maximum(src, 0)]], -1)
um, first = np.unique(np.round(b0[keep], 6), axis=0, return_index=True); DM = RBFInterpolator(b0[keep][first], (V[:n]-b0[keep])[first], neighbors=40, kernel='linear'); TB = cKDTree(b0[keep])
def along(x, far=.10, near_=.03): x = np.asarray(x, float); dd = TB.query(x)[0]; return DM(x)*hl.sstep(far, near_, dd)[:, None]
kv = np.unique([i for j in kept for i in cut['f'][j]]); to = np.full(len(cut['v']), -1); to[kv] = np.arange(len(kv)); pv = np.asarray(pre['v'], float); cv = np.asarray(cut['v'], float)[kv]; cs = csrc[kv]; ok = cs >= 0; nv = cv.copy(); nv[ok] += V[:n][cs[ok]]-pv[src[kv][ok]]; nv[~ok] += along(cv[~ok]); mine = np.full(len(V), -1); mine[cs[ok]] = np.where(ok)[0]
hv = np.unique([i for f in F for i in f]); new = hv[mine[hv] < 0]; m0 = len(kv); mine[new] = m0+np.arange(len(new)); m = m0+len(new); HV = np.concatenate([nv, V[new]]); HN = np.full((m, 3), np.nan); HN[:m0] = np.asarray(cut['n'], float)[kv]; sure = WT[:, ix['head']] > .9; HN[mine[hv[sure[hv]]]] = N[hv[sure[hv]]]
HW = {b: np.r_[np.asarray(cut['W'].get(b, np.zeros(len(cut['v']))))[kv], WT[new, ix[b]]] for b in set(cut['W']) | {names[i] for i in np.where(WT[hv].max(0) > 1e-4)[0]}}; HM = {}
for k in MOVES: a = np.zeros((m, 3)); a[:m0][ok] = D[k][cs[ok]]; a[m0:] = D[k][new]; HM[k] = np.where(np.abs(a).max(1, keepdims=True) > 2e-5, a, 0)
HT = {}      # how the surface turns with each movement
for k in MOVES: a = np.zeros((m, 3)); q = normals(V+D[k], Q)-N; q *= WT[:, ix['head']][:, None] > .9; a[mine[hv]] = q[hv]; HT[k] = np.where(np.abs(a).max(1, keepdims=True) > 4e-3, a, 0)
HF = [[int(to[i]) for i in cut['f'][j]] for j in kept]+[[int(mine[i]) for i in f] for f in F]; HU = [cut['uv'][j] for j in kept]+U; put('head_cut', v=HV, f=HF, uv=HU, mat=['skin_head']*len(HF), n=HN, c=np.ones((m, 4)), W=HW, morph=HM, turn=HT)
put('head', v=V[:n], f=pre['f'], uv=pre['uv'], mat=pre['mat'], n=np.full((n, 3), np.nan), c=np.ones((n, 4)), W={b: W[keep, ix[b]] for b in names if W[keep, ix[b]].max() > 1e-4}, morph={k: D[k][:n] for k in MOVES}, src=keep, sf=pre['sf'])
# ---- eyes, lashes, teeth
Vp = T@K['X']; g = dict(V=Vp, D=np.stack([T@Zs[k] for k in SHAPES]), lid_l=eyes['l'], lid_r=eyes['r'], mou=mou, ball=ball, iris=float(K['iris']), eye_l=C['l'], eye_r=C['r'], seam=K['seam']); L = dict(P_, lash=min(KK['lash'], 1.3)*(1. if P_['sex'] == 'female' else .85)); pile = fc.extras(g, K, L); ev, en, eu, ef, ek, ed_, _ = pile.done(); ei = {k: i for i, k in enumerate(SHAPES)}; em = {k: toV(ed_[ei['lidL']]+ed_[ei['lidR']] if k == 'blink' else ed_[ei[k]]) for k in MOVES}; ev, en = toV(ev)+off, toV(en); eu = np.stack([eu[:, 0], 1-eu[:, 1]], 1)
def piece(B, kinds, mat, bone, uvs, give_n=True, only=True):
    m = np.isin(ek, kinds) & only; t = np.cumsum(m)-1; f = ef[m[ef].all(1)]; B.add(ev[m], [tuple(int(t[i]) for i in q) for q in f], uvs[m], mat, bone, n=en[m] if give_n else None, morph={k: a[m] for k, a in em.items() if np.abs(a[m]).max() > 1e-6} if bone == 'head' else None)
B = Build(); piece(B, [fc.EL], 'eyes', 'eye_l', eu); piece(B, [fc.ER], 'eyes', 'eye_r', eu); B.done('eyeballs'); FD = Build(); piece(FD, [fc.WETP, fc.MOUTH], 'eyes', 'head', eu); raw = pile.done()[2]; low_ = raw[:, 1] >= .499; piece(FD, [fc.LASH], 'hair', 'head', np.stack([.02+.96*raw[:, 0], .045+.12*raw[:, 1]/.5], 1), only=~low_)
SOLID = .380      # a strip of the hair picture without gaps, from the darkest to the greyest hair: for hairs that are modelled one by one (painted further down)
for sg in (1, -1):      # the lower lashes are so fine that a strip of them would show as a row of beads: hair by hair
    ix = np.where((ek == fc.LASH) & low_ & (ev[:, 0]*sg > 0))[0].reshape(3, -1); rl = np.random.default_rng(41+sg); tt_ = np.sort(rl.uniform(.12, .88, 34)); at = lambda a, r_: np.stack([np.interp(tt_, raw[ix[0], 0], a[ix[r_]][:, k_]) for k_ in range(3)], 1); b_, e_ = at(ev, 0), at(ev, 2); e_ = b_+(e_-b_)*rl.uniform(.6, 1.15, (34, 1)); x_ = np.array([.00011, 0, 0]); tri3 = lambda a, b, c: np.stack([a, b, c], 1).reshape(-1, 3); FD.add(tri3(b_-x_, b_+x_, e_), [(3*k_, 3*k_+1, 3*k_+2) for k_ in range(34)], np.tile([.04, SOLID], (102, 1)), 'hair', 'head', n=np.tile([0, -.97, .25], (102, 1)), morph={k: tri3(at(a, 0), at(a, 0), at(a, 2)) for k, a in em.items() if np.abs(a[ix]).max() > 1e-6})
def on_ball(p, c, lift): q = p-c; r = np.hypot(q[:, 0], q[:, 1]); r2 = np.minimum(r, ball*.985); f = r2/np.maximum(r, 1e-9); return np.stack([c[0]+q[:, 0]*f, c[1]+q[:, 1]*f, c[2]+np.sqrt(np.maximum((ball+lift)**2-r2**2, 0))], 1)
for sd, sg in (('l', 1), ('r', -1)):      # the shadow the lids throw on the ball: a thin strip, strongest under the lashes
    (_, _), (_, _), (bu, Du), (bl, Dl) = fc.lid_rows(g, sd); c_ = C[sd]
    for pe, dm, dist, uu in ((bu, Du, (0, .0009, .0022, .0044), .25), (bl, Dl, (0, .0006, .0013, .0024), .75)):
        q = len(pe); tt = np.linspace(0, 1, q); lat = np.sin(np.pi*tt); tw = np.stack([sg*np.cos(np.pi*tt)*.75, np.full(q, 1. if uu > .5 else -1.), np.zeros(q)], 1); tw /= np.linalg.norm(tw, axis=1, keepdims=True); rows = [on_ball(pe+tw*dd*(.35+.65*lat)[:, None]-tw*.0004, c_, .0002) for dd in dist]; SV = np.concatenate(rows); SU = np.concatenate([np.stack([np.full(q, uu), np.full(q, 1-(i+.02)/3.04)], 1) for i in range(4)]); SF = [(i*q+j, (i+1)*q+j, (i+1)*q+j+1, i*q+j+1) for i in range(3) for j in range(q-1)]; nn = np.cross(SV[SF[4][1]]-SV[SF[4][0]], SV[SF[4][3]]-SV[SF[4][0]]); SF = [f[::-1] for f in SF] if nn[2] < 0 else SF
        sm = {k: np.concatenate([on_ball(rw+a, c_, .0002)-rw for rw in rows]) for k, a in (('blink', dm[ei['lidL']]+dm[ei['lidR']]), ('squint', dm[ei['squint']]))}; FD.add(toV(SV)+off, SF, SU, 'eye_shadow', 'head', morph={k: toV(a) for k, a in sm.items()})
LK = dict(P_, iris=KK['iris'], iris2=KK['iris2'], white=KK['sclera'], veins=.35 if P_['years'] < 30 else .6); atlas = np.zeros((1024, 1024, 3)); atlas[:] = (.24, .07, .062); e_ = fc.eye(LK, ball, float(K['iris'])); q = len(e_); x0, y0 = fc.EYE_AT[0]-q//2, fc.EYE_AT[1]-q//2; atlas[y0:y0+q, max(0, x0):x0+q] = e_[:, max(0, -x0):]; tt = fc.teeth(P_)*.58; hh, ww = tt.shape[:2]; s_ = (np.arange(ww)+.5)/ww*fc.ROOM
for j, (wide, deep_, k_) in enumerate(((27.5, 40., 1.), (25., 37., .8))): t_ = np.linspace(0, np.pi/2, 400); cx, cz = wide*np.sin(t_)**.92, -deep_*(1-np.cos(t_)**1.15); LL = np.r_[0, np.cumsum(np.hypot(np.diff(cx), np.diff(cz)))]; xs = np.interp(s_, LL, cx)*.97; tt[hh//2*j:hh//2*(j+1)] *= (np.interp(s_, [0, 12, 26, 42], [1., .85, .40, .12])*(1-.86*sstep(10.5, 21.5, xs))*k_)[None, :, None]
atlas[fc.TEETH[1]:fc.TEETH[1]+hh, fc.TEETH[0]:fc.TEETH[0]+ww] = tt*np.where(np.arange(hh) < hh//2, 1, .62)[:, None, None]; rough = np.full((1024, 1024), .80); yy, xx = np.mgrid[0:1024, 0:1024]; rough[y0:y0+q, max(0, x0):x0+q] = .09; rough[np.hypot(xx-fc.EYE_AT[0], yy-fc.EYE_AT[1]) < fc.IRIS_PX*float(K['iris'])/ball*1.08] = .04
for (px_, py), col in ((fc.WET, (.27, .135, .11)), (fc.CAR, (.40, .14, .10))): atlas[py-48:py+48, px_-48:px_+48] = col; rough[py-48:py+48, px_-48:px_+48] = .20
px_, py = fc.TONGUE; dz = -(np.arange(-60, 60)+.5)/1024/.5; atlas[py-60:py+60, px_-60:px_+60] = np.array([.24, .070, .062])*(sstep(pile.tongue-.042, pile.tongue-.002, dz)**1.5*.8+.03)[:, None, None]; png(TEX+'/eyes_color.png', srgb(atlas)); png(TEX+'/eyes_rough.png', rough)
# ---- points all over the head for everything that grows
rg = np.random.default_rng(5); t3, u3 = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), np.concatenate([QU[:, [0, 1, 2]], QU[:, [0, 2, 3]]]); m3 = (canf[t3][:, :, 2].mean(1) > 1.45) & (Rf[t3].max((1, 2)) < 8.5); t3, u3 = t3[m3], u3[m3]; a = np.linalg.norm(np.cross(V[t3[:, 1]]-V[t3[:, 0]], V[t3[:, 2]]-V[t3[:, 0]]), axis=1); area = a.sum()/2; i = rg.choice(len(t3), 260000, p=a/a.sum()); u = rg.random((len(i), 2)); q = u.sum(1) > 1; u[q] = 1-u[q]; DB = np.stack([1-u.sum(1), u[:, 0], u[:, 1]], 1); DT, DU = t3[i], u3[i]; on = lambda a_: np.einsum('nk,nkj->nj', DB, a_[DT]); DP, DN, DC = on(V), on(N), on(canf); DN /= np.linalg.norm(DN, axis=1, keepdims=True); CN = on(normals(canf, Q)); CN /= np.linalg.norm(CN, axis=1, keepdims=True)+1e-9; DE = np.einsum('nk,nk->n', DB, EAR[DT]); tex = np.einsum('nk,nkj->nj', DB, UV[DU]); TR = cKDTree(DP)
skin = np.load(f'{WORK}/{who}/skin.npy', mmap_mode='r'); SN = skin.shape[0]; pick_ = lambda im: np.asarray(im)[np.clip(((1-tex[:, 1])*SN).astype(int), 0, SN-1), np.clip((tex[:, 0]*SN).astype(int), 0, SN-1)]; HR = pick_(np.load(f'{WORK}/{who}/hairy.npy'))/255.; COL = np.asarray(pick_(skin[..., :3]), float); LU = COL@[.3, .6, .1]; Dm = {k: on(D[k]) for k in LIPS}
tone = json.load(open(f'{WORK}/{who}/skin.json')); hcol = lin(np.array(tone['hair'])); hcol = np.array({'guard2': (.072, .038, .019), 'neighbourwife': (.150, .080, .044), 'picker': (.170, .070, .032), 'guard3': (.105, .040, .016)}.get(who, hcol))      # (fair hair: what the pictures show of it lies mostly in shadow)
# brows: where the painted ones are dark
ax = np.abs(DP[:, 0]); up = DP[:, 2]-eye0[2]; fr = (DP[:, 1] < eye0[1]+.035) & (up > .006) & (up < .036) & (ax > .007) & (ax < .062); base = np.zeros(len(DP)); bi = np.where(fr)[0]; TF = cKDTree(DP[bi]); base[bi] = [np.percentile(LU[bi[j]], 75) for j in TF.query_ball_point(DP[bi], .009, workers=2)] if len(bi) else 0; dark = np.zeros(len(DP)); dark[bi] = np.clip((base[bi]-LU[bi])/np.maximum(base[bi], .01)-.14, 0, .5); j = TF.query(DP[bi], k=24)[1]; dark[bi] = dark[bi][j].mean(1); dark *= np.exp(-((up-np.average(up[bi], weights=dark[bi]+1e-9))/.0085)**2) if len(bi) else 1; bw = np.clip(dark-.05, 0, .35)*(1-np.clip(hl.scar(DC, .0052)*1.6, 0, 1))
if bw.sum() > 0:
    nb = int(170*min(1.2, KK['brow_w']**.7)*(1. if P_['sex'] == 'male' else .6)); ci = rg.choice(len(DP), min(nb, int((bw > 0).sum())), replace=False, p=bw/bw.sum())
    for i in ci:
        p, nn = DP[i], DN[i]; sg = np.sign(p[0]); a_ = ax[i]*.915; lift = np.interp(a_, [.010, .020, .035, .052], [1.6, .65, .22, -.35])+rg.normal(0, .16); dr = np.array([sg, .35, lift]); dr -= nn*(dr@nn); dr /= np.linalg.norm(dr); sv = np.cross(nn, dr); Lb = rg.uniform(.0062, .0088)*np.interp(a_, [.010, .02, .05], [.75, 1, .8]); wb = rg.uniform(.0022, .0032)*min(1, KK['brow_w']**.5); Lb *= min(1.15, KK['brow_w']**.4); o = p-dr*Lb*.3; pts = []
        for hg, t_ in ((.0001, 0), (.0008, .5), (.0005, 1)):
            q = o+dr*Lb*t_; q = q-nn*((q-DP[TR.query(q)[1]])@nn)+nn*hg
            for e in (-.5, .5): pts.append(q+sv*wb*e)
        u0 = .02+rg.integers(0, 4)*.12; FD.add(pts, [(0, 2, 3, 1), (2, 4, 5, 3)], np.array([(u0+.11*(j % 2), .275+.095*(j//2)/2) for j in range(6)]), 'hair', 'head', n=np.tile(nn, (6, 1)), morph={k: np.tile(Dm[k][i], (6, 1)) for k in ('browUp', 'browIn', 'browDown')})
    print('  brow cards', len(ci), 'over the eye by %.1f mm' % (np.average(up, weights=bw)*1e3))
def spread(cand, rad, most):
    TT = cKDTree(DP[cand]); alive = np.ones(len(cand), bool); o = []
    for a_ in range(len(cand)):
        if alive[a_]: o.append(cand[a_]); alive[TT.query_ball_point(DP[cand[a_]], rad)] = False
        if len(o) >= most: break
    return o
mouthy = lambda i, k=1.: {s: np.outer(np.broadcast_to(k, (len(k) if np.ndim(k) else 6,)), Dm[s][i]) for s in LIPS[3:]}
def hairs(to, i, dr, Lb, h, wd, gy, morph=None, bend=None):
    """single hairs, each a sliver that ends in a point: where they stand, which way, how long, how far they rise, how wide at the root, how grey. bend: how far they turn aside half way"""
    p, nn = DP[i], DN[i]; col = lambda a: np.broadcast_to(a, len(i)).astype(float)[:, None]; dr = dr-nn*(dr*nn).sum(1, keepdims=True); dr /= np.linalg.norm(dr, axis=1, keepdims=True)+1e-9; sv = np.cross(nn, dr); Lb, h, wd = col(Lb), col(h), col(wd); nt = nn+dr*.15; rows = [p-nn*.0004-sv*wd*.5, p-nn*.0004+sv*wd*.5]; ns = [nt-sv*.45, nt+sv*.45]
    if bend is None: rows += [p+dr*Lb+nn*h]; ns += [nt+nn*.3]; fs = [(0, 2, 1)]
    else: b = col(bend); d2 = dr*np.cos(b)+sv*np.sin(b); mid = p+dr*Lb*.5+nn*h; s2 = np.cross(nn, d2); rows += [mid-s2*wd*.42, mid+s2*wd*.42, mid+d2*Lb*.5-nn*h*.35]; ns += [nt-s2*.45, nt+s2*.45, nt]; fs = [(0, 2, 3, 1), (2, 4, 3)]
    k = len(rows); v = np.stack(rows, 1).reshape(-1, 3); n_ = np.stack(ns, 1).reshape(-1, 3); n_ /= np.linalg.norm(n_, axis=1, keepdims=True); uv = np.stack([np.repeat(np.clip(gy, 0, 1)*.94+.03, k), np.full(len(v), SOLID)], 1)
    to.add(v, [tuple(q+j*k for q in t) for j in range(len(i)) for t in fs], uv, 'hair', 'head', n=n_, c=np.ones((len(v), 4)), morph=None if morph is None else {m: np.repeat(Dm[m][i], k, 0) for m in morph}); return len(i)
if KK['beard'] and KK['beard']['len'][1] <= .011: print('  stubble: painted, as the portrait has it')      # hairs of its own on top would look like splinters
elif KK['beard'] and KK['beard']['len'][1] <= .016:      # a short beard: fine single hairs stand over the painted one
    q = KK['beard']; r = np.random.default_rng(17); bd = hl.beard(DC, 0)*(DC[:, 1] < -.02); w = np.clip(bd-.10, 0, .6); i = r.choice(len(DP), min(int(q['n']*4), int((w > 0).sum())), replace=False, p=w/w.sum()); xx_, z_ = DC[i, 0], DC[i, 2]; mo = np.exp(-(np.abs(xx_)/.026)**2)*hl.sstep(1.538, 1.545, z_); ch = np.exp(-(xx_/.030)**2)*hl.sstep(1.530, 1.510, z_)
    dr = np.stack([np.sign(xx_)*(.10+.9*mo), -.30-.35*ch, -np.ones(len(i))], 1)+r.normal(0, .18+.35*q['curl'], (len(i), 3)); Lb = r.uniform(*q['len'], len(i))*.42*(.45+.55*hl.sstep(.12, .6, bd[i]))*(1-.4*mo); print('  beard hairs', hairs(FD, i, dr, Lb, Lb*r.uniform(.15, .45, len(i)), r.uniform(.00025, .0004, len(i)), q['grey']+r.normal(0, .16, len(i))+(.2*ch if .1 < q['grey'] < .9 else 0), LIPS[3:]))
elif KK['beard']:      # a long beard: cards on jaw, chin, cheeks and lip; they move with the mouth
    q = dict(KK['beard']); r = np.random.default_rng(17); wild = True; bd = hl.beard(DC, 0)*(DC[:, 1] < -.02); w = np.clip(bd-.12, 0, 1); cand = r.choice(len(DP), min(q['n']*12, int((w > 0).sum())), replace=False, p=w/w.sum()); pk = spread(cand, np.sqrt((w > 0).sum()/len(DP)*area/q['n'])*.60, q['n'])
    for i in pk:
        p, nn, z_ = DP[i], DN[i], DC[i, 2]; xx_ = DC[i, 0]; mo = np.exp(-(abs(xx_)/.026)**2)*hl.sstep(1.538, 1.545, z_); ch = np.exp(-(xx_/.030)**2)*hl.sstep(1.530, 1.510, z_); Lb = r.uniform(*q['len'])*(.42+.58*hl.sstep(.12, .6, bd[i]))*(1-.45*mo)*(1+.55*ch*wild); dr = np.array([np.sign(xx_)*(.10+.9*mo), -.30-.35*ch, -1.]); dr -= nn*(dr@nn)*(.85 if wild else 1); dr /= np.linalg.norm(dr); a_ = r.normal(0, .18+.55*q['curl']*(q['len'][1] < .02)+.12*q['curl']); sv = np.cross(nn, dr); dr = dr*np.cos(a_)+sv*np.sin(a_); sv = np.cross(nn, dr); hm = q['h']*r.uniform(.6, 1.2)*(.45+.55*hl.sstep(.15, .7, bd[i]))*(1-.4*mo); w_ = q['w']*r.uniform(.8, 1.25); pts, nrm = [], []; tw = r.normal(0, .5)
        for t_, h_ in ((0, -.0004), (.5, hm*.8), (1, hm*(1.05-.55*q['curl']*(q['len'][1] < .02)))):
            o_ = p+dr*Lb*t_+nn*h_+(np.array([0, -.15, -1.])*Lb*.25*t_*t_ if wild else 0)
            for e in (-.5, .5): pts.append(o_+sv*w_*e*(1 if t_ < .9 else .45)+nn*tw*e*w_*t_); nv_ = nn+sv*e*.5+dr*.1; nrm.append(nv_/np.linalg.norm(nv_))
        gy = np.clip(q['grey']+r.normal(0, .12)+(.25*ch if .1 < q['grey'] < .9 else 0), 0, 1); tile = 2+int(np.clip(np.floor(gy*3.6), 0, 3))+(4 if r.random() < .5 else 0); u0 = .004+tile*.0995+r.uniform(0, .039); FD.add(pts, [(0, 2, 3, 1), (2, 4, 5, 3)], np.array([(u0+.056*(j % 2), .39+.60*(j//2)/2) for j in range(6)]), 'hair', 'head', n=nrm, morph=mouthy(i))
    print('  beard cards', len(pk))
if KK.get('moust'):      # a long moustache in the manner of the Gauls: from the middle of the lip outward, then hanging past the corners of the mouth
    q = dict(KK['moust']); q.update(n=int(q['n']*3.2), h=q['h']*.45, w=.0008, len=(q['len'][0]*.5, q['len'][1]*.62)); r = np.random.default_rng(29); cx_ = np.abs(DC[:, 0]); m_ = (cx_ < .027) & (DC[:, 1] < -.10) & (DC[:, 2] > 1.5445) & (DC[:, 2] < 1.5562-.20*np.maximum(cx_-.012, 0)) & (Rf[DT].max((1, 2)) < 2.5); cand = r.choice(np.where(m_)[0], min(q['n']*14, int(m_.sum())), replace=False); pk = spread(cand, np.sqrt(m_.sum()/len(DP)*area/q['n'])*.62, q['n'])
    for i in pk:
        p, nn = DP[i], DN[i]; sg = np.sign(p[0]) or 1.; x_ = cx_[i]; Lb = r.uniform(*q['len'])*(.62+.38*hl.sstep(.002, .020, x_)); a_ = r.normal(0, .12); hm = q['h']*r.uniform(.5, 1.15); pts, nrm = [], []; w_ = q['w']*r.uniform(.8, 1.2); o_ = p-nn*.0004; dr = np.array([sg*(.95-.45*hl.sstep(.012, .028, x_)), -.10, -.42+a_-.55*hl.sstep(.012, .028, x_)]); dr -= nn*(dr@nn)*.9; dr /= np.linalg.norm(dr); N_ = 4
        for k_ in range(N_):
            u_ = k_/(N_-1); jj = TR.query(o_)[1]; ins, n2 = DP[jj], DN[jj]; h_ = (o_-ins)@n2; want = hm*(1.15*np.sin(np.pi*min(u_*.9+.12, 1))+.25)+(.0010 if u_ > 0 else -.0004); o_ = o_+n2*(want-h_)*(1 if k_ else 0); sv = np.cross(n2, dr); sv /= np.linalg.norm(sv)
            for e in (-.5, .5): pts.append(o_+sv*w_*e*(1.1 if u_ < .7 else .55)); nv_ = n2+sv*e*.6; nrm.append(nv_/np.linalg.norm(nv_))
            dr = dr+np.array([-sg*.16, -.05, -.62])*(.55+.45*u_); dr /= np.linalg.norm(dr); o_ = o_+dr*Lb/(N_-1)
        u0 = np.clip(r.normal(.24, .18), .03, .97); FD.add(pts, [(2*j, 2*j+2, 2*j+3, 2*j+1) for j in range(N_-1)], np.array([(u0, SOLID)]*(2*N_)), 'hair', 'head', n=nrm, morph=mouthy(i, np.repeat(np.linspace(1, .55, N_), 2)))
    print('  moustache hairs', len(pk))
FD.done('face_detail', MOVES)
# ---- short hair: where the portrait has it, thinner towards its edge. How far a point lies inside the hair is measured to the nearest bare one
if KK['hair'] == 'short':
    isin = HR > .5; ed = np.zeros(len(DP)); ed[isin] = cKDTree(DP[~isin]).query(DP[isin])[0]; ed[~isin] = -1; zz, az = DC[:, 2], np.abs(hl.azimuth(DC)); ok = (ed > .0008) & (DE < .25) & (zz > 1.53) & ~((np.abs(DC[:, 0]) > .0705) & (zz < 1.617) & (DC[:, 1] > -.062) & (DC[:, 1] < -.022)); FL = hl.flow(DC.copy(), CN); FL -= DN*(FL*DN).sum(1, keepdims=True); FL /= np.linalg.norm(FL, axis=1, keepdims=True)+1e-9; HB = Build(); thin = None if not KK['thin'] else 1-KK['thin']*hl.sstep(1.660, 1.690, zz)*hl.sstep(.075, .03, DC[:, 1])
    KC = KK['cards']*min(1.15, max(.5, isin.mean()/.42)); tn = 1 if thin is None else thin; curly = KK['curl'] > .65
    # single hairs over the painted ones, for all these portraits show cropped hair. Wider pieces would look like scales or spikes
    r = np.random.default_rng(5); w = ok*(.25+.75*hl.sstep(.0008, .012, ed))*tn; i = r.choice(len(DP), min(int((6000 if curly else 9000)*KC), int((w > 0).sum())), replace=False, p=w/w.sum()); z_ = zz[i]; gy = KK['gy'][0]+KK['gy'][1]*hl.sstep(1.672, 1.605, z_)*hl.sstep(150, 95, az[i])+KK['gy'][2]*hl.sstep(1.66, 1.58, z_)+r.normal(0, .13, len(i)); small = (.45+.55*hl.sstep(0, .014, ed[i]))*(1-.35*hl.sstep(1.60, 1.55, z_)); Lb = (r.uniform(.008, .0125, len(i)) if curly else r.uniform(.0095, .0155, len(i))*np.clip(KK['length'], .62, 1.15))*small
    dr = FL[i]+r.normal(0, .75 if curly else .20, (len(i), 3)); print('  single hairs', hairs(HB, i, dr, Lb, Lb*(r.uniform(.10, .30, len(i)) if curly else r.uniform(.05, .20, len(i))), r.uniform(.0006, .0010, len(i)), gy, bend=r.normal(0, 1.2, len(i)) if curly else None))
    HB.done('hair')
# ---- what lies on the head or close to it goes along
for p in WORN:
    if p == 'hair' and KK['hair'] == 'short' or not os.path.exists(f'{OLD}/{p}.pkl'): continue
    q = old(p); v = np.asarray(q['v'], float); by = along(v, .14, .05)
    if np.linalg.norm(by, axis=1).max() > 2e-4 or p in ('hairdo', 'hair'): q['v'] = v+by; put(p, **q); print('   went along: %s, %.1f mm' % (p, np.linalg.norm(by, axis=1).max()*1e3))
# ---- pictures: the painted skin, going over into the older one under the clothes; arms and legs in the same colour
from neck import shared
NK = shared(); tov = K['to']; rim = K['X'][tov[NK['rim']]]; dense = np.concatenate([rim*(1-t)+np.roll(rim, -1, 0)*t for t in np.arange(0, 1, .1)]); low = np.load(WORK+'/free/low.npy'); inside = np.zeros(n, bool); inside[fq[low]] = True; edge_f = np.zeros(n, bool); edge_f[fq[~low]] = True; far = cKDTree(dense).query(K['X'])[0]; wv = np.where(inside & ~edge_f, sstep(.003, .024, far), 0.); wf = T@wv; S = 2048; tq, uq = quads(Q), quads(QU); t, bb, _ = raster(np.stack([UV[:, 0]*S, (1-UV[:, 1])*S, np.zeros(len(UV))], 1), uq, S, S); w = (bb*wf[tq[np.maximum(t, 0)]]).sum(2)*(t >= 0)
from scipy.ndimage import distance_transform_edt
j = distance_transform_edt(t < 0, return_distances=False, return_indices=True); w = w[j[0], j[1]][..., None]; im = lambda p: np.asarray(Image.open(p).convert('RGB').resize((S, S), Image.LANCZOS) if Image.open(p).size != (S, S) else Image.open(p).convert('RGB')).astype(float)/255; oc, on_ = lin(im(OLD+'/skin_head_color.png')), im(OLD+'/skin_head_normal.png')
band = (T@((Wh > .02) & (Wh < .5) & (far < .03)).astype(float)); wb = (bb*band[tq[np.maximum(t, 0)]]).sum(2)*(t >= 0) > .5; was = np.median(oc[wb], 0); chest = lin(np.array(tone['chest'])); ratio = np.clip(chest/was, .18, 2.6); print('  skin under the collar x', ratio.round(2), 'face', np.round(lin(np.array(tone['skin'])), 3), 'chest', chest.round(3)); nc = np.asarray(skin[..., :3], float)*w+oc*ratio*(1-w); nc[..., 0] = np.maximum(nc[..., 0], nc[..., 1]*1.07); nc[..., 2] = np.minimum(nc[..., 2], nc[..., 1]*.90)      # grey hair is grey, never blue
png(TEX+'/skin_head_color.png', srgb(nc)); own = toV(np.asarray(skin[..., 3:], float))      # the portrait's slopes are told in the head's own directions; the villa wants them as seen from the surface
E1, E2 = V[tq[:, 1]]-V[tq[:, 0]], V[tq[:, 2]]-V[tq[:, 0]]; u1, u2 = UV[uq[:, 1]]-UV[uq[:, 0]], UV[uq[:, 2]]-UV[uq[:, 0]]; det = u1[:, 0]*u2[:, 1]-u2[:, 0]*u1[:, 1]; Ut, Vt = ((E1*b_[:, None]-E2*a_[:, None])*np.sign(det)[:, None] for a_, b_ in ((u1[:, 1], u2[:, 1]), (-u1[:, 0], -u2[:, 0]))); ti = np.maximum(t, 0); n0 = np.einsum('hwk,hwkj->hwj', bb, N[tq[ti]]); n0 /= np.linalg.norm(n0, axis=2, keepdims=True)+1e-9; ax_ = lambda a: (lambda g_: g_/(np.linalg.norm(g_, axis=2, keepdims=True)+1e-12))(a[ti]-n0*(a[ti]*n0).sum(2, keepdims=True)); flat = np.stack([(own*ax_(Ut)).sum(2), (own*ax_(Vt)).sum(2), np.maximum((own*n0).sum(2), .25)], 2)[j[0], j[1]]; flat[..., :2] = np.clip(flat[..., :2], -.8, .8)
q = flat*w+(on_*2-1)*(1-w); q /= np.linalg.norm(q, axis=2, keepdims=True)+1e-9; png(TEX+'/skin_head_normal.png', q*.5+.5); ro_ = im(OLD+'/skin_head_rough.png')+.07; hr_ = np.asarray(Image.fromarray(np.load(f'{WORK}/{who}/hairy.npy')).resize((S, S), Image.LANCZOS)).astype(float)[..., None]/255; png(TEX+'/skin_head_rough.png', np.clip(ro_*(1-hr_)+.86*hr_, 0, 1))      # cropped hair does not shine like skin
lc = lin(np.asarray(Image.open(OLD+'/skin_limbs_color.png').convert('RGB')).astype(float)/255); png(TEX+'/skin_limbs_color.png', srgb(lc*ratio))
# hair takes the portrait's colour
for p in ('hair_color', 'hairdo_color'):
    if not os.path.exists(f'{OLD}/{p}.png'): continue
    a = np.asarray(Image.open(f'{OLD}/{p}.png')).astype(float)/255; c_ = lin(a[..., :3]); m_ = a[..., 3] > .6 if a.shape[2] > 3 else np.ones(c_.shape[:2], bool)
    if p == 'hair_color': yy = np.arange(len(c_))[:, None]/len(c_); m_ = m_ & (yy < .60)
    mid = np.median(c_[m_], 0)
    if p == 'hair_color': y0, y1 = (int(round((1-SOLID+q)*len(c_))) for q in (-.007, .007)); lum_ = c_@np.array([.2126, .7152, .0722]); lo_, hi_ = (c_[m_ & (np.abs(lum_-np.percentile(lum_[m_], e)) < .01)].mean(0) for e in (12, 92)); g_ = np.linspace(0, 1, c_.shape[1])[None, :, None]; c_[y0:y1] = lo_*(1-g_)+hi_*g_; a[y0:y1, :, 3] = 1
    kk = np.clip(np.array([max(hcol[0], hcol[1]*1.08), hcol[1], min(hcol[2], hcol[1]*.88)])*P_.get('hairlift', 1.15)/np.maximum(mid, 1e-3), .08, 3.); print('  ', p, 'x', kk.round(2)); a[..., :3] = srgb(c_*kk); Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(f'{TEX}/{p}.png')
print('JOINED', who, 'head', len(HF), 'faces', sum(len(f)-2 for f in HF), 'triangles')
