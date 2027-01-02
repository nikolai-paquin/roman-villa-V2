"""Lays the shared mesh over somebody who never had a body: only a portrait sheet, front and side in one picture. First MakeHuman's own face shapes (three hundred of them: nose, jaw, cheeks, lids, ears, age, fat) are mixed until marks, outlines and ears agree in both views; then the mesh is bent softly for the last millimetres.
The place 0, 0, 0 is the joint of the head (bone 4). python3 new.py <name> [picture.png] -> sources/people/heads/<name>/fit.npz, with the two cameras in it: `flat`, `side` and their inverses are what paint.py looks colours up with."""
import os, time; os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "3"); from lib import *; from curves import smooth; from who import WHO; from auto import halves, found, solid, garment; from scipy.sparse import coo_matrix, csr_matrix, diags; from scipy.sparse.linalg import splu; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as blur, binary_dilation
FAR = 1.7      # how far away the camera stood, metres; long lenses still see the nose larger than the ears
SURE = 60.      # the side views are never quite from the side: how far they are turned is read off the picture (near pupil to far eye, against the distance of the pupils in front) and stands in marks.json as `turn`; how firmly that is believed
EARS = dict(r=(5413, 5419, 5743, 5709)); IPD = ((0, .042), (1, .046), (6, .0515), (8, .0535), (10, .0555), (13, .0585), (16, .0608), (20, .0625), (99, .0625))      # how far the pupils are apart by age
FOLDERS = ('head', 'nose', 'mouth', 'chin', 'cheek', 'eyes', 'ears', 'neck', 'forehead', 'eyebrows'); NOT = ('head-trans', 'neck-trans', 'head-angle')
def basis(M, sex):
    """every shape of the free mesh that changes a head: how far it moves each point"""
    f = f'{WORK}/basis-{sex}.npz'
    if not os.path.exists(f):
        N, T, top = [], [], []; add = lambda n, d, t=1.: (N.append(n), T.append(d.astype(np.float32)), top.append(t))
        for d in FOLDERS:
            for q in sorted(os.listdir(f'{MPFB}/targets/{d}')):
                if q.endswith('.target.gz') and not q.startswith(NOT): add(d+'/'+q[:-10], M.target(d+'/'+q[:-10]))
        t = lambda a: M.target('macrodetails/'+a)
        for a in ('young', 'old'):
            for x in ('maxweight', 'minweight'): add(f'{x}-{a}', t(f'universal-{sex}-{a}-averagemuscle-{x}')-t(f'universal-{sex}-{a}-averagemuscle-averageweight'), .9)
        for r in ('african', 'asian'): add(r, t(f'{r}-{sex}-young')-t(f'caucasian-{sex}-young'), .6 if r == 'african' else .3)
        np.savez(f, N=N, T=np.stack(T), top=top)
    z = np.load(f); T = z['T'].astype(float); return list(z['N']), T-T[:, M.group('joint-head')].mean(1)[:, None], z['top'].astype(float)      # weight and origin also make the whole person taller: taken out, the joint of the head stays where it is
def boxed(Q, c, lo, hi):
    """the best x between lo and hi for ½x·Q·x − c·x: solves for all that are free, holds those that hit an end, until nothing changes"""
    x = np.clip(np.zeros(len(c)), lo, hi); val = lambda x: .5*x@Q@x-c@x
    for _ in range(60):
        g = Q@x-c; held = ((x <= lo+1e-12) & (g > 0)) | ((x >= hi-1e-12) & (g < 0)); fr = ~held
        if np.abs(g[fr]).max(initial=0) < 1e-6*np.abs(c).max(): break
        d = np.zeros(len(c)); d[fr] = -np.linalg.solve(Q[np.ix_(fr, fr)], g[fr]); t, v0 = 1., val(x)
        while t > 1e-4 and val(np.clip(x+t*d, lo, hi)) > v0-1e-12: t *= .5
        x = np.clip(x+t*d, lo, hi)
    return x
def outline(mask, colour=None, ref=None):
    """the edge of a picture of yes and no: places, which way is out"""
    m = blur(mask.astype(float), 1.6); gy, gx = np.gradient(m); e = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1)); e[:2] = e[-3:] = False; e[:, :2] = e[:, -2:] = False; y, x = np.where(e); n = -np.stack([gx[y, x], gy[y, x]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9; return np.stack([x+.5, y+.5], 1), n
class Cam:
    """one of the two views: turns points into flat places (metres in the plane through the joint) and these into picture points"""
    def __init__(s, yaw, mid, scale, off=(0, 0)): s.yaw, s.mid, s.s, s.off = yaw, np.array(mid, float), scale, np.array(off, float)
    def axes(s): a = np.radians(s.yaw); return np.array([np.cos(a), 0, -np.sin(a)]), np.array([np.sin(a), 0, np.cos(a)])      # what runs to the right in the picture, and what towards the camera
    def deep(s, P): return 1-(P@s.axes()[1])/FAR
    def flat(s, P): return np.stack([P@s.axes()[0]+s.off[0], P[:, 1]+s.off[1]], 1)/s.deep(P)[:, None]
    def px(s, P): return s.mid+s.flat(P)/s.s*[1, -1]
    def back(s, p, deep): return (np.asarray(p, float)[:, :2]-s.mid)*[s.s, -s.s]*np.asarray(deep).reshape(-1, 1)-s.off      # picture points at a known nearness -> right and up, metres
def rim(X, tri, cam, W, H, skip=None):
    """the outline of the mesh as this camera sees it: which triangle, shares, place, which way is out"""
    P = np.c_[cam.px(X), -cam.deep(X)]; k = .5; t, b, _ = raster(P*[k, k, 1], tri, int(W*k), int(H*k)); q, n = outline(t >= 0); i = q.astype(int); return tri[t[i[:, 1], i[:, 0]]], b[i[:, 1], i[:, 0]].astype(float), q/k, n
def tone(a):
    """what a place of the portrait is: skin 1, hair or stubble 0, cloth -1 (softened)"""
    s = np.stack([blur(a[..., k], 3) for k in range(3)], -1); r = s[..., 0]/np.maximum(s[..., 2], .004); l = s@np.array([.3, .6, .1]); return s, r, l
if __name__ == '__main__':
    name = sys.argv[1]; P = WHO[name]; out = f'{WORK}/{name}'; os.makedirs(out, exist_ok=True); own = {k: (np.array(v, float) if k != 'own' else v) for k, v in json.load(open(HERE+'/marks.json'))[name].items()}; A, Bp = halves(name); W, H = A.size; F, G = found(name); a_, b_ = (lin(np.asarray(q).astype(float)/255) for q in (A, Bp)); sa, sb = solid(A), solid(Bp)
    # --- the shared mesh by sex and age
    B = np.load(WORK+'/base.npz'); M = Mesh(); sex, age, yrs = P['sex'], P.get('age', .3), P['years']; V = B[f'S_{sex}_young']*(1-age)+B[f'S_{sex}_old']*age
    if P.get('child'): V = B[f'S_{sex}_young']*(1-P['child'])+B[f'S_{sex}_child']*P['child']
    N, T, top = basis(M, sex); joint = V[M.group('joint-head')].mean(0); V = V-joint; q = np.load(MH+'/atlas.npz'); FQ = q['head_v']; keep = np.unique(FQ); mou, eyes = B['mouth'], {sd: B['eye_'+sd] for sd in 'lr'}; n = len(keep); to = np.full(M.n, -1); to[keep] = np.arange(n); fq = to[FQ]; tri = quads(fq); ball_v = {sd: M.group(f'helper-{sd}-eye') for sd in 'lr'}
    flip = cKDTree(M.V[:13380]).query(M.V[:13380]*[-1, 1, 1])[1]      # the same point on the other side
    # two free changes more: the size of the whole head, and how far it is bowed
    T = np.concatenate([T, [V*.1, np.cross([1, 0, 0], V)*.1*sstep(-.16, -.03, V[:, 1])[:, None]]]); N += ['size', 'bow']; lo, hi, soft = np.zeros(len(N)), np.r_[top*1.15, 2.5, 2.2], np.r_[np.full(len(top), P.get('own', .42)), 2., 1.2]; hi[[i for i, q in enumerate(N) if q.startswith('maxweight')]] *= P.get('fat', 1.); lo[-2:] = -2.0, -1.8; soft[-2:] = 1.1, .8; hi[[i for i, q in enumerate(N) if (q.endswith('-old') and yrs < 38) or (q.endswith('-young') and yrs > 62)]] = 1e-6      # (what the years do to a face is not lent to a child)
    w = np.zeros(len(N)); Vw = lambda w: V+np.tensordot(w, T, 1)
    # --- the two cameras: size from the distance of the pupils and the iris, which grow as little as anything in people
    ip = np.linalg.norm(own['irisL'][:2]-own['irisR'][:2]); s = np.interp(yrs, *zip(*IPD))*P.get('big', 1.)*(1. if sex == 'male' else .985)/ip/(1-.095/FAR); s2 = .0119/2/own['irisL'][2]/(1-.095/FAR); s = s**.8*s2**.2; eyel = (own['irisL'][1]+own['irisR'][1])/2; C0 = Cam(0, (W/2, eyel), s); turned = float(own.get('turn', 16.))-90; C1 = Cam(turned, (W/2, eyel), s); print('one picture point is %.3f mm; by the iris alone %.3f' % (s*1e3, s2*1e3))
    cv = lambda i: np.einsum('k,kj->j', B[f'{sex}_contour_b'][i], V[B[f'{sex}_contour_v'][i]]); ct = F['contour']; tall = (np.mean([V[ball_v[sd]].mean(0)[1] for sd in 'lr'])-cv(8)[1])/((ct[8, 1]-eyel)*s*(1-.09/FAR)); broad = np.linalg.norm(cv(3)-cv(-4))/(np.linalg.norm(ct[3]-ct[-4])*s*(1-.03/FAR)); fit = 1/np.sqrt(tall*broad); V = V*np.clip(fit, .75, 1.2); print('the shared mesh made %.2f as large to begin with' % fit)      # (now `size` only has the rest to do)
    X = Vw(w)[keep]; e_ = np.mean([Vw(w)[ball_v[sd]].mean(0) for sd in 'lr'], 0); C0.off = np.array([0, -e_[1]]); near = own['ear'].mean(0); C1.off = C1.back(near[None], [1.])[0]+0; ev = to[np.array(EARS['r'])]; ax = C1.axes()[0]; C1.off = (C1.back(near[None], [C1.deep(X[ev]).mean()])[0]+C1.off)-np.array([(X[ev]@ax).mean(), X[ev][:, 1].mean()])
    # --- what in the portraits counts as outline: of the front the neck, the ears and, on a shaved head, the skull; of the side everything from the hairline down to the collar, on a shaved head the skull too
    shaved = P.get('shaved', False); jaw = F['contour'][:, 1].max()
    CL = []      # the garment, front and side: what of the shoulders looks out of it has to go in
    def edges(m, a, side):
        p, nn = outline(m); s_, r, l = tone(a); i = np.clip((p-nn*9).astype(int), 0, [W-1, H-1]); r, l = r[i[:, 1], i[:, 0]], l[i[:, 1], i[:, 0]]; skin, cloth = r > 1.75, (p[:, 1] > jaw-.10*(jaw-eyel)) & (r < 1.55); y = p[:, 1]; ear = own['ear']; low = p[cloth][:, 1].min() if cloth.any() and not side else H; ok = ~cloth & (y < H*.86)
        if side: fr = p[:, 0] > ear[3, 0]+40; coll = p[cloth & fr][:, 1].min() if (cloth & fr).any() else H; bk = p[cloth & ~fr][:, 1].min() if (cloth & ~fr).any() else H; ok &= np.where(fr, y < coll-14, y < bk-14); ok &= (fr & (skin | (y > eyel))) | bool(shaved)
        else: cs = [p[cloth & (p[:, 0]*sg > W/2*sg)][:, 1].min() if (cloth & (p[:, 0]*sg > W/2*sg)).any() else H for sg in (-1, 1)]; ok &= y < np.where(p[:, 0] < W/2, *cs)-14; ok &= (skin & (y > eyel-40)) | bool(shaved)
        i = np.clip((p-nn*7).astype(int), 0, [W-1, H-1]); real = binary_dilation(garment(np.asarray(A if not side else Bp).astype(float)/255, m, jaw-.10*(jaw-eyel)), iterations=4)[i[:, 1], i[:, 0]]; CL.append((p[real], nn[real])); return p[ok], nn[ok], (p[~ok & (y < own['ear'][0, 1]-30)], nn[~ok & (y < own['ear'][0, 1]-30)])
    E0, E1 = edges(sa, a_, 0), edges(sb, b_, 1)
    if P.get('loose'):      # red hair beside a face has the hue of skin: there the line of the jaw as Apple's face finder draws it stands in for the outline
        ct = F['contour']; t_ = np.linspace(1, 15, 400); q_ = np.stack([np.interp(t_, np.arange(len(ct)), ct[:, k]) for k in (0, 1)], 1); d_ = np.gradient(q_, axis=0); n_ = np.stack([d_[:, 1], -d_[:, 0]], 1); n_ /= np.linalg.norm(n_, axis=1, keepdims=True); n_ *= np.sign(((q_-ct.mean(0))*n_).sum(1, keepdims=True)); E0 = (q_, n_, E0[2])
    print('outline points: front', len(E0[0]), 'side', len(E1[0]))
    MK = [(k, F[k], wt) for k, wt in (('nose', 1.), ('crest', .8), ('browL', .35), ('browR', .35), ('lips', .8), ('contour', .9 if P.get('loose') else .35))]; mk = lambda k: (to[B[f'{sex}_{k}_v']], B[f'{sex}_{k}_b'])
    rims = []      # lids: the points of the rows of the rim and where they belong, by share of the way
    for sd, SD in (('r', 'R'), ('l', 'L')):
        ud, ld = own['up'+SD], own['lo'+SD]; ud, ld = (ud[::-1], ld[::-1]) if sd == 'r' else (ud, ld); e = to[eyes[sd]]
        for (a, b), line, sg in (((0, 14), ud, 1), ((14, 28), ld[::-1], -1)): rims.append((sd, e, np.arange(a, b+1) % 28, smooth(line, 200), sg))
    cor = int(np.argmax(V[mou[9]][:, 0])); cor2 = int(np.argmin(V[mou[9]][:, 0])); A1, A2 = min(cor, cor2), max(cor, cor2)
    share = lambda i, X: (lambda l: l/l[-1])(np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[i][:, :2], axis=0), axis=1))]); at = lambda c, q: np.stack([np.interp(q, np.linspace(0, 1, len(c)), c[:, j]) for j in range(2)], 1)
    def lipline(row, line, a, b, X): i = to[mou[row]][np.arange(a, b+1) % 38]; c = smooth(line, 200); c = c if (X[i[0], 0] < X[i[-1], 0]) == (c[0, 0] < c[-1, 0]) else c[::-1]; return i, at(c, share(i, X))
    def meet(cam, E, X, far, both=False):
        """where the outline of the mesh should go: to the nearest outline of the portrait that looks the same way"""
        v, b, q, nn = rim(X, tri, cam, W, H); t = cKDTree(E[0]); o = []
        d, j = t.query(q, k=24, distance_upper_bound=far/cam.s); ok = np.isfinite(d); j = np.where(ok, j, 0); agree = np.einsum('nkj,nj->nk', E[1][j], nn); sc = np.where(ok & (agree > .55), d+(1-agree)*18, 1e9); k = sc.argmin(1); r = np.arange(len(q)); good = sc[r, k] < 1e8; return v[good], b[good], E[0][j[r, k]][good], E[1][j[r, k]][good]
    def rows(X, far, cs, inside=True):
        """everything that both pictures ask for, as (points, shares, camera, place in the picture, direction or none, weight)"""
        o = []; ROBE.clear(); one = lambda i: (np.repeat(np.asarray(i)[:, None], 3, 1), np.tile([1., 0, 0], (len(i), 1)))
        for k, p, wt in MK: v, b = mk(k); o.append((v, b, C0, p, None, wt*(.6 if k != 'contour' else 1.)))
        for sd, e, k, line, sg in rims: i = e[9][k]; o.append((*one(i), C0, at(line, share(i, X)), None, .6))
        for a, b in ((A2-38, A1), (A1, A2)): i, p = lipline(9, own['seam'], a, b, X); o.append((*one(i), C0, p, None, .7))
        i, p = lipline(3, own['lipU'], A2-37, A1-1, X); o.append((*one(i), C0, p, None, .4)); i, p = lipline(3, own['lipD'], A1+1, A2-1, X); o.append((*one(i), C0, p, None, .4))
        v, b, p, nn = meet(C0, E0, X, far); o.append((v, b, C0, p, nn, .5*cs*300/max(len(p), 100)))
        v, b, p, nn = meet(C1, E1, X, far); o.append((v, b, C1, p, nn, .9*cs*300/max(len(p), 100)))
        for c_, sd_, (cp, cn) in (((C0, sa, CL[0]), (C1, sb, CL[1])) if inside else ()):
            if len(cp) < 20: continue
            v, b, q, nn = rim(X, tri, c_, W, H); i = np.clip(q.astype(int), 0, [W-1, H-1]); Y = np.einsum('nk,nkj->nj', b, X[v]); o_ = ~sd_[i[:, 1], i[:, 0]] & (np.abs(Y[:, 0]) < .15) & (Y[:, 1] < -.05); d, j = cKDTree(cp).query(q); o_ &= (d < .08/c_.s) & (cKDTree((E0 if c_ is C0 else E1)[0]).query(q)[0] > d)
            if o_.sum() > 3: PUSH.append(int(o_.sum())); ROBE.append(len(o)); o.append((v[o_], b[o_], c_, cp[j[o_]]-cn[j[o_]]*(.006/c_.s), cn[j[o_]], .5*cs*300/max(o_.sum(), 100)))
        if not shaved and len(E1[2][0]) > 50:      # under hair the skull lies about twelve millimetres deeper than the outline
            for c_, E_ in ((C0, E0), (C1, E1)): h = (E_[2][0]-E_[2][1]*(P.get('hair', .012)/c_.s), E_[2][1]); v, b, p, nn = meet(c_, h, X, far*1.5); up = p[:, 1] < own['ear'][0, 1]-60; o.append((v[up], b[up], c_, p[up], nn[up], P.get('pull', .22)*cs*300/max(up.sum(), 100)))
        o.append((*one(ev), C1, own['ear'], None, 2.5)); g_ = G['eyeL']; ek = to[eyes['r'][9]]; oc = ek[np.argmin(X[ek][:, 0])]; o.append((*one([oc]), C1, g_[[np.argmin(g_[:, 0])]], None, 2.)); lk = to[mou[9]]; lc = lk[np.argmin(X[lk][:, 0])]; g_ = G['lips']; o.append((*one([lc]), C1, g_[[np.argmin(g_[:, 0])]], None, 1.5)); return o
    # --- first the mixture
    PUSH, ROBE = [], []; robe = np.array([q.startswith('neck/') for q in N]+[False]*6)      # (the garment may lengthen and narrow the neck and nothing else: broad shoulders, which are cut off below the ring anyway, had bent and shrunk whole faces to get under the cloth)
    SHORT = [N.index('neck/'+q) for q in ('neck-scale-vert-decr', 'measure-neck-height-decr')]; LONG = [N.index('neck/'+q) for q in ('neck-scale-vert-incr', 'measure-neck-height-incr')]
    hi[LONG] = P.get('long', (.8, .6));
    for q, m_ in P.get('less', {}).items(): i_ = [i for i, v in enumerate(N) if v.split('/')[-1] == q]; assert i_, q; hi[i_] = np.minimum(hi[i_], m_)      # (who.py may hold single shapes back, for instance temples that had grown into the hair)
    k_ = len(N); Tk = T[:, keep]
    for it in range(12):
        X = Vw(w)[keep]; far = [.020, .018, .015, .012, .010, .009, .008, .007, .006, .005, .005, .005][it]; AA, hh = [], []
        for r_, (v, b, cam, p, nn, wt) in enumerate(rows(X, far, min(1, .3+.1*it))):
            ax, _ = cam.axes(); Y = np.einsum('nk,nkj->nj', b, X[v]); f = cam.deep(Y); g = (p-cam.mid)*[cam.s, -cam.s]*f[:, None]; TT = np.einsum('mk,tmkj->tmj', b, Tk[:, v]); m = len(p); R = np.zeros((2, m, k_+6)); R[0, :, :k_] = (TT@ax).T; R[1, :, :k_] = TT[..., 1].T; h = np.stack([g[:, 0]-Y@ax+w@(TT@ax), g[:, 1]-Y[:, 1]+w@TT[..., 1]]); c1 = cam is C1; R[0, :, k_+2*c1] = 1; R[1, :, k_+1+2*c1] = 1
            if c1: a = np.radians(cam.yaw); R[0, :, k_+4] = -g[:, 0]*.1; R[1, :, k_+4] = -g[:, 1]*.1; R[0, :, k_+5] = (-np.sin(a)*Y[:, 0]-np.cos(a)*Y[:, 2])*np.radians(10)
            if r_ in ROBE: u0 = np.r_[w, C0.off, C1.off, 0, 0]; h = h-R@np.where(robe, 0, u0); R = R*robe
            q = np.sqrt(wt)*1e3/1.2      # an error of 1.2 mm weighs as much as one shape half used
            if nn is None: AA += [R[0]*q, R[1]*q]; hh += [h[0]*q, h[1]*q]
            else: AA.append((R[0]*nn[:, :1]-R[1]*nn[:, 1:])*q); hh.append((h[0]*nn[:, 0]-h[1]*nn[:, 1])*q)
        AA, hh = np.concatenate(AA), np.concatenate(hh); d = np.r_[1/soft*np.sqrt(P.get('calm', 6. if yrs > 17 else 14.)*(1+3*max(0, 1-it/5))), .01, .01, .01, .01, 3, SURE]; z0 = np.zeros(k_+6); z0[-1] = (turned-C1.yaw)/10; u = boxed(AA.T@AA+np.diag(d*d), AA.T@hh+d*d*z0, np.r_[lo, [-1]*4, -.8, -1], np.r_[hi, [1]*4, .8, 1]); w = u[:k_]; pushed = max(PUSH, default=0) > 25; PUSH.clear(); lo[LONG] = np.maximum(lo[LONG], w[LONG]*.92) if pushed and it > 1 else lo[LONG]; hi[SHORT] = 1e-6 if pushed else hi[SHORT];      # (a neck that had to grow for the shoulders to fit into the garment stays so, or it would spring back at once)
        C0.off, C1.off = u[k_:k_+2], u[k_+2:k_+4]; C1.s = np.clip(C1.s*(1+.1*u[k_+4]), .94*C0.s, 1.06*C0.s); C1.yaw = np.clip(C1.yaw+10*u[k_+5], -92, -50)
        if it in (0, 11): z = np.concatenate([np.linalg.norm(cam.px(np.einsum('nk,nkj->nj', b, Vw(w)[keep][v]))-p, axis=1)*cam.s if nn is None else np.abs(((cam.px(np.einsum('nk,nkj->nj', b, Vw(w)[keep][v]))-p)*nn).sum(1))*cam.s for v, b, cam, p, nn, wt in rows(Vw(w)[keep], far, 1)]); print('  mix %2d: off by %.2f mm in the middle, worst tenth %.2f; side camera %.1f degrees, %.3f as large' % (it, np.median(z)*1e3, np.percentile(z, 90)*1e3, 90+C1.yaw, C1.s/C0.s))
    print('  most used:', ', '.join('%s %.2f' % (N[i].split('/')[-1], w[i]) for i in np.argsort(-np.abs(w))[:14])); X0 = Vw(w); X = X0[keep].copy(); size = 1+.1*w[-2]
    # --- eyeballs: as large as with all others, their front where the free mesh has it
    r0 = {sd: np.ptp(X0[ball_v[sd]][:, 2])/2 for sd in 'lr'}; zf = np.mean([X0[ball_v[sd]][:, 2].max() for sd in 'lr'])+P.get('eye_out', 0.); ball = P.get('ball', .0138); mids = {sd: C0.back(own['iris'+sd.upper()][None], [1-zf/FAR])[0] for sd in 'lr'}; eye = {sd: np.array([*mids[sd], zf-ball]) for sd in 'lr'}; iris = np.mean([own['iris'+q][2] for q in 'LR'])*s*(1-zf/FAR); print('iris %.1f mm wide, eyeballs %.1f mm apart, their front at z %.4f' % (iris*2e3, (mids['l'][0]-mids['r'][0])*1e3, zf))
    def on_ball(p, sd, lift): d = np.linalg.norm(p-eye[sd][:2], axis=1); r = ball+lift; e = np.minimum(d, r*.93); return eye[sd][2]+np.sqrt(r*r-e*e)-(d-e)*.35
    # --- then bent for the rest: what both views ask for, and otherwise as little change as possible from point to point
    E = np.unique(np.sort(np.concatenate([fq[:, [0, 1]], fq[:, [1, 2]], fq[:, [2, 3]], fq[:, [3, 0]], fq[:, [0, 2]], fq[:, [1, 3]]]), 1), axis=0); E = E[E[:, 0] != E[:, 1]]; m_ = len(E); L0 = np.linalg.norm(X[E[:, 0]]-X[E[:, 1]], axis=1); GR = csr_matrix((np.r_[np.ones(m_), -np.ones(m_)], (np.r_[np.arange(m_), np.arange(m_)], np.r_[E[:, 0], E[:, 1]])), (m_, n)); g_ = np.clip(.006/np.maximum(L0, 5e-4), .3, 6); adj = abs(GR).T@abs(GR); adj.setdiag(0); adj.eliminate_zeros(); deg = np.asarray((adj > 0).sum(1)).ravel(); Lp = diags(np.ones(n))-diags(1/np.maximum(deg, 1))@(adj > 0).astype(float); Xk = X0[keep]
    for a1, a2, far, mw in [(20, 60, .010, 1), (6, 25, .008, 1), (2, 10, .007, .8), (1., 6, .006, .7), (.6, 4, .005, .6), (.4, 3, .005, .5)]:
        cnt, r0_, c0, v0, rhs = 0, [], [], [], []
        def add(v, b, d, h, wt):      # d·(b·X[v]) = h
            global cnt; m = len(v); q = np.sqrt(np.broadcast_to(wt, m)); c = (v[:, :, None]*3+np.arange(3)); r0_.append(np.repeat(np.arange(m), 9)+cnt); c0.append(c.reshape(m, 9).ravel()); v0.append((q[:, None, None]*b[:, :, None]*d[:, None, :]).reshape(m, 9).ravel()); rhs.append(q*(h-np.einsum('nk,nkj,nj->n', b, Xk[v], d))); cnt += m
        up = np.array([0, 1., 0]); one = lambda i: (np.repeat(np.asarray(i)[:, None], 3, 1), np.tile([1., 0, 0], (len(i), 1)))
        for v, b, cam, p, nn, wt in rows(X, far, 1, False):
            if nn is None and cam is C0 and len(p) not in (4, 1) and wt in (.6, .7, .4): continue      # lids and lips follow below, exactly
            Y = np.einsum('nk,nkj->nj', b, X[v]); g = cam.back(p, cam.deep(Y)); ax = cam.axes()[0]; m = len(p)
            for mirror in ((False, True) if cam is C1 else (False,)):
                vv = to[flip[keep[v]]] if mirror else v; x_ = ax*[-1, 1, 1] if mirror else ax
                if (vv < 0).any(): continue
                if nn is None: add(vv, b, np.tile(x_, (m, 1)), g[:, 0], wt*mw); add(vv, b, np.tile(up, (m, 1)), g[:, 1], wt*mw)
                else: add(vv, b, nn[:, :1]*x_-nn[:, 1:]*up, nn[:, 0]*g[:, 0]-nn[:, 1]*g[:, 1], wt)
        ex = np.eye(3)
        def pull(i, p, wt): [add(*one(i), np.tile(ex[k], (len(i), 1)), p[:, k], wt[k]) for k in range(3) if wt[k] > 0]
        for sd, e, k, line, sg in rims:
            for row, lift, inw in ((9, .0013, 0.), (10, .0002, .0004)): i = e[row][k]; q = share(i, X); p = C0.back(at(line, q), C0.deep(X[i])); p[:, 1] -= sg*inw*np.sin(np.pi*q); pull(i, np.c_[p, on_ball(p, sd, lift)], (6, 6, 6))
        for row, dz, wz in ((9, 0., 0.), (10, -.0013, .8)):
            for a, b in ((A2-38, A1), (A1, A2)): i, p = lipline(row, own['seam'], a, b, X); p = C0.back(p, C0.deep(X[i])); pull(i, np.c_[p, X[to[mou[9]][np.arange(a, b+1) % 38]][:, 2]+dz], (5, 5, wz))
        for line, a, b in ((own['lipU'], A2-37, A1-1), (own['lipD'], A1+1, A2-1)): i, p = lipline(3, line, a, b, X); pull(i, np.c_[C0.back(p, C0.deep(X[i])), X[i][:, 2]], (3, 3, 0))
        A_ = coo_matrix((np.concatenate(v0), (np.concatenate(r0_), np.concatenate(c0))), (cnt, 3*n)).tocsr(); h = np.concatenate(rhs); K_ = coo_matrix(GR.T@diags(g_*a1)@GR+(Lp.T@Lp)*a2); K = coo_matrix((np.tile(K_.data, 3), (np.concatenate([K_.row*3+k for k in range(3)]), np.concatenate([K_.col*3+k for k in range(3)]))), (3*n, 3*n)).tocsc(); u = splu((A_.T@A_).tocsc()+K+diags(np.full(3*n, 1e-6)).tocsc()).solve(A_.T@h).reshape(-1, 3); X = Xk+u
    z = np.abs(A_@u.ravel()-h); print('  bent by up to %.1f mm, %.2f in the middle; left over in the middle %.2f mm' % (np.linalg.norm(u, axis=1).max()*1e3, np.median(np.linalg.norm(u, axis=1))*1e3, np.median(z)*1e3))
    # --- which points one can see from outside
    seen = np.zeros(n); mid = np.array([0, .04, .02])
    for y, p in [(y, p) for p in (-50, -25, 0, 25, 55) for y in range(0, 360, 30)]: t2, _, _ = raster(view(X, yaw=y, pitch=p, mid=mid, size=.42, W=1000, H=1000), tri, 1000, 1000); v, c = np.unique(tri[t2[t2 >= 0]], return_counts=True); seen[v[c > 5]] += 1
    out_ = seen >= 4; out_[to[mou[8:][mou[8:] >= 0]]] = False
    for sd in 'lr': out_[to[eyes[sd][10:]]] = False
    chin = float(C0.back(F['contour'][[8]], C0.deep(X[to[B[f'{sex}_contour_v'][[8]]]].mean(1)))[0, 1]); full = X0.copy(); full[keep] = X; J = lambda g: X0[M.group(g)].mean(0); print('  chin %.1f cm below the joint, crown %.1f above; the neck joint at' % (-chin*100, X[:, 1].max()*100), J('joint-neck').round(4))
    np.savez(out+'/fit.npz', X=full, X0=X0, keep=keep, fq=fq, seen=out_, eye_l=eye['l'], eye_r=eye['r'], ball=ball, iris=iris, chin=chin, mid=np.array([0, chin+.09, 0]), size=size, ms=np.zeros(3), mt=np.zeros(3), new=True, cam0=np.r_[C0.yaw, C0.mid, C0.s, C0.off], cam1=np.r_[C1.yaw, C1.mid, C1.s, C1.off], s=C0.s, ma=np.zeros(2), md=C0.mid*[1, -1], neck=J('joint-neck'), mix=w, names=N)
    if len(sys.argv) > 2:      # both views beside the clay head, and the outline of the mesh on the portraits
        from PIL import ImageDraw; NN = normals(X, fq); ims = []; k = .5
        for cam, im in ((C0, A), (C1, Bp)):
            PP = np.c_[cam.px(X), -cam.deep(X)]*[k, k, 1]; t, b, _ = raster(PP, tri, int(W*k), int(H*k)); m = t >= 0; nn = np.einsum('nk,nkj->nj', b[m], NN[tri[t[m]]]); nn /= np.linalg.norm(nn, axis=1, keepdims=True); a = np.radians(cam.yaw-35); L = np.array([np.sin(a)*.8, .5, np.cos(a)*.8]); o = np.full((int(H*k), int(W*k), 3), .5); o[m] = srgb(.55*(.2+.85*np.clip(nn@L/np.linalg.norm(L), 0, 1)))[:, None]; q = im.resize((int(W*k), int(H*k)), Image.LANCZOS); d = ImageDraw.Draw(q); e, _ = outline(m); [d.point(tuple(z), fill=(0, 255, 0)) for z in e]
            for E_, c_ in ((E0 if cam is C0 else E1, (255, 60, 255)), (CL[0 if cam is C0 else 1], (60, 160, 255))): [d.ellipse((z[0]*k-1, z[1]*k-1, z[0]*k+1, z[1]*k+1), fill=c_) for z in E_[0][::4]]
            for v_ in ([ev] if cam is C1 else [to[mou[9]], to[mou[3]], to[eyes['l'][9]], to[eyes['r'][9]]]): [d.point(tuple(z*k), fill=(255, 0, 0)) for z in cam.px(X[v_])]
            ims += [np.asarray(q)/255., o]
        png(sys.argv[2], np.concatenate([i[:int(H*k*.86)] for i in ims], 1))
