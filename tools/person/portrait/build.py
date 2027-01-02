"""From the laid-over mesh to a head that can move: lids with thickness that land on the ball, lips that seal, sixteen shapes, eyeballs, teeth, tongue. python3 build.py <name> [picture.png] -> sources/people/heads/<name>/head.npz"""
from lib import *; from subdiv import split, split_flat; from who import WHO
SHAPES = ['a', 'i', 'u', 'e', 'o', 's', 'press', 'tongue', 'smile', 'browUp', 'browIn', 'browDown', 'lidL', 'lidR', 'lidArc', 'squint']
LID, FOLD = 9, [0, .06, .16, .32, .52, .72, .87, .95, .99, 1., 1., .85, .5, .2, .05]
def ball_z(p, c, r): d = np.linalg.norm(p[:, :2]-c[:2], axis=1); return c[2]+np.sqrt(np.maximum(r*r-np.minimum(d, r*.985)**2, 0))-np.maximum(d-r*.985, 0)*2.
def wide(name):
    """how far the lids stand open in the drawing, over the middle of the iris, in metres"""
    m = json.load(open(HERE+'/marks.json'))[name]; at = lambda L, x: np.interp(x, *np.array(L).T); r = float(np.load(f'{WORK}/{name}/fit.npz')['iris']); return {sd: (at(m['lo'+sd.upper()], m['iris'+sd.upper()][0])-at(m['up'+sd.upper()], m['iris'+sd.upper()][0]))/m['iris'+sd.upper()][2]*r for sd in 'lr'}
def control(name):
    """the coarse mesh at rest and in every shape"""
    P = WHO[name]; K = dict(open=wide(name) if P.get('new') else None); f = np.load(f'{WORK}/{name}/fit.npz'); B = np.load(WORK+'/base.npz'); M = Mesh(); keep = f['keep']; to = np.full(M.n, -1); to[keep] = np.arange(len(keep)); X = f['X'][keep].copy(); fq = f['fq']; ball = float(f['ball']); sc = float(f['size']); mou = to[B['mouth']]; eyes = {sd: to[B['eye_'+sd]] for sd in 'lr'}; C = {sd: f['eye_'+sd] for sd in 'lr'}
    adj = [set() for _ in keep]
    for q in fq:
        for a, b in zip(q, np.roll(q, -1)):
            if a != b: adj[a].add(int(b)); adj[b].add(int(a))
    # --- the corners of the mouth: the free mesh rolls its red outwards and back there, behind the cheek. On these faces, laid over a scan, that roll came to lie in front of the cheek, inside out, and one looked through it. So no ring goes further out than the one before it
    for sd in (1, -1):
        c3 = np.sort(X[mou[3]][:, 0]*sd)[-1]
        for r in range(4, 13):
            i = mou[r]; x = X[i, 0]*sd; top, lim = x.max(), c3-.00012*(r-3); a0 = c3-.009
            if top > lim: X[i, 0] = np.where(x > a0, a0+(x-a0)*(lim-a0)/(top-a0), x)*sd
    # --- lips at rest: both rims on one line, a hair past one another
    m9 = mou[9]; cor = int(np.argmax(X[m9][:, 0])); cor2 = 38-cor; up, lo = list(range(cor2-38, cor+1)), list(range(cor, cor2+1)); lx = X[m9[np.array(up)]]; lx = lx[np.argsort(lx[:, 0])]; seam = lambda x: (np.interp(x, lx[:, 0], lx[:, 1]), np.interp(x, lx[:, 0], lx[:, 2])); cx = X[m9][:, 0].min(), X[m9][:, 0].max(); fade = lambda x: np.clip(np.minimum(x-cx[0], cx[1]-x)/.004, 0, 1)
    for row, over, back in ((9, .00012, 0.), (10, .0001, .0016)):
        for ks, sg in ((up, -1), (lo, 1)): i = mou[row][np.array(ks)]; y, z = seam(X[i, 0]); X[i, 1] = y+sg*over*fade(X[i, 0]); X[i, 2] = z-back*fade(X[i, 0])
    mid9 = X[m9].mean(0); y, z = seam(X[mou[8], 0]); sgn = np.where(np.isin(np.arange(38), np.array(up) % 38), 1., -1.); f8 = fade(X[mou[8], 0]); X[mou[8], 1] = y+sgn*np.maximum(np.abs(X[mou[8], 1]-y), .0007*f8); X[mou[8], 2] = np.maximum(np.minimum(X[mou[8], 2], X[mou[7], 2]), X[mou[9], 2]+.0002*f8)
    for j, r in enumerate(mou[11:]):      # the inside of the mouth: a little smaller than the free mesh has it, so that it never looks out of a cheek
        q = X[r]; k = .80; X[r] = np.stack([mid9[0]+(q[:, 0]-mid9[0])*k, q[:, 1]*.9+mid9[1]*.1, q[:, 2]-.003], 1)
    # --- lids: rows 0 (brow side) .. 9 (rim, front) .. 10 (rim, back) .. inside
    lidD, arc = {}, np.zeros_like(X); thick = .0013
    for sd in 'lr':
        e, c = eyes[sd], C[sd]; rim = X[e[LID]]; U, L = rim[0:15], rim[np.r_[14:28, 0]][::-1]; o = np.argsort(U[:, 0]); ux, uy = U[o, 0], U[o, 1]; o = np.argsort(L[:, 0]); lx_, ly = L[o, 0], L[o, 1]; shut = lambda x: (lambda a, b: b+(a-b)*.10)(np.interp(x, ux, uy), np.interp(x, lx_, ly)); D = np.zeros_like(X); D[:] = 0
        for k in range(28):
            upper = 0 < k < 14; lower = k > 14; p = X[e[LID, k]]; x = p[0]; t = np.array([x, shut(x)+(-.00025 if upper else .0001 if lower else 0), 0]); R = t[1]-p[1]
            for r in range(len(FOLD)): i = e[r, k]; D[i, 1] = R*FOLD[r]*(1 if upper else .8 if r < LID else 1)
        # lids lie on the ball: skin in front of it, never in it
        lift = np.interp(np.arange(20), [0, 5, 8, 9, 10, 19], [.0030, .0022, .0015, thick, .0002, .0002])
        def lay(Y):
            for r in range(3, 11): i = e[r]; z = ball_z(Y[i], c, ball+lift[r]); d = np.linalg.norm(Y[i][:, :2]-c[:2], axis=1); z = np.where(d < ball*.985, z, -9); Y[i, 2] = np.where(r >= 9, np.where(z > -8, z, Y[i, 2]), np.maximum(Y[i, 2], z))
            return Y
        if K.get('open') is not None and sd in K['open']:      # the opening as wide as in the drawing: laying the skin on the ball and the thickness of the rim eat a little of it, and at rest a lid hangs a hair lower than in a portrait
            now = np.interp(c[0], ux, uy)-np.interp(c[0], lx_, ly); X = X-D*np.clip(K['open'][sd]*1.05/now-1, -.1, .3)
            rim = X[e[LID]]; U, L = rim[0:15], rim[np.r_[14:28, 0]][::-1]; o = np.argsort(U[:, 0]); ux, uy = U[o, 0], U[o, 1]; o = np.argsort(L[:, 0]); lx_, ly = L[o, 0], L[o, 1]; D[:] = 0
            for k in range(28):
                upper = 0 < k < 14; lower = k > 14; p = X[e[LID, k]]; x = p[0]; R = shut(x)+(-.00025 if upper else .0001 if lower else 0)-p[1]
                for r in range(len(FOLD)): D[e[r, k], 1] = R*FOLD[r]*(1 if upper else .8 if r < LID else 1)
        X = lay(X); Y = lay(X+D); lidD[sd] = Y-X; H = lay(X+(Y-X)*.5); arc += np.where(np.isin(np.arange(len(X)), e[3:11])[:, None], H-(X+(Y-X)*.5), 0)
    # --- everything else from the free mesh's own expressions, made softer
    T = lambda n: M.target('expression/units/caucasian/'+n)*sc; full = {}
    def soft(d, it=2):
        for _ in range(it): d = d*.5+.5*np.stack([d[list(a)].mean(0) if a else d[i] for i, a in enumerate(adj)])
        return d
    U = {n: T('mouth-'+n) for n in ('open', 'compression', 'corner-puller', 'depression-retraction', 'elevation', 'part-later', 'protusion', 'pursing', 'retraction', 'upward-retraction', 'eversion')}; two = lambda n: T(f'eye{n[0]}-left-{n[1]}')+T(f'eye{n[0]}-right-{n[1]}'); g = P.get('talk', 1.)
    mix = lambda **k: g*sum(U[n.replace('_', '-')]*w for n, w in k.items()); Z = {}; two = (lambda f_: lambda n: f_(n)[keep])(two)
    Z['a'] = mix(open=.36, part_later=.05); Z['i'] = mix(open=.055, retraction=.45, part_later=.16); Z['u'] = mix(open=.06, pursing=.50, protusion=.09); Z['e'] = mix(open=.17, retraction=.30, part_later=.11); Z['o'] = mix(open=.25, pursing=.45, protusion=.10); Z['s'] = mix(open=.03, part_later=.18, retraction=.14); Z['tongue'] = mix(open=.09, part_later=.09); full = dict(Z); Z = {k: v[keep] for k, v in Z.items()}
    # lips pressed: the red rolls in, the skin around it follows
    d = np.zeros_like(X); ym = np.interp(X[:, 0], lx[:, 0], lx[:, 1])
    for r, w in zip(range(0, 11), (.03, .08, .15, .22, .28, .30, .26, .18, .08, 0, 0)): i = mou[r]; d[i, 1] = (ym[i]-X[i, 1])*w*fade(X[i, 0]); d[i, 2] = -.0011*np.sin(np.pi*min(1, r/9))*fade(X[i, 0])
    Z['press'] = d
    Z['smile'] = mix(corner_puller=.34, retraction=.10)[keep]/max(g, .01); cheek = np.zeros_like(X)
    for sd in 'lr': c = C[sd]; q = np.linalg.norm((X-(c+np.array([np.sign(c[0])*.004, -.026, .008])))/[.020, .014, .03], axis=1); cheek += np.exp(-q*q)[:, None]*[0, .0022, .0014]
    Z['smile'] = Z['smile']+cheek*(~np.isin(np.arange(len(X)), np.r_[eyes['l'][9:].ravel(), eyes['r'][9:].ravel(), mou[4:].ravel()]))[:, None]
    Z['browUp'] = soft(.62*two(('brows', 'up')), 2); Z['browIn'] = soft(.85*two(('brows', 'inner-up')), 2); Z['browDown'] = soft(.60*two(('brows', 'down')), 4); sq = np.zeros_like(X)
    for sd in 'lr':      # a small narrowing: the lower lid comes up, the upper down a touch
        e = eyes[sd]; 
        for r in range(11): i = e[r]; w = np.r_[np.full(15, .16), np.full(13, 1.)]; sq[i, 1] = FOLD[r]*w*np.sin(np.pi*(np.arange(28) % 14)/14)*np.r_[np.full(15, -.0012/.16*.16), np.full(13, .0016)]/np.r_[np.full(15, .16), np.full(13, 1.)]; sq[i, 2] = np.where(np.arange(28) > 14, .0005, 0)*FOLD[r]
    Z['squint'] = soft(sq, 1)*0+sq; Z['lidL'], Z['lidR'], Z['lidArc'] = lidD['l'], lidD['r'], arc
    keep_rows = {n: Z[n] for n in SHAPES}
    for n in ('browUp', 'browIn', 'browDown', 'smile'):      # what moves the brow must leave the rims of the lids where they are
        for sd in 'lr':
            for r in range(5, 20): keep_rows[n][eyes[sd][r]] *= max(0, (8-r)/4) if r < 8 else 0
    return dict(full=full, X0=f['X0'], X=X, Z=keep_rows, fq=fq, keep=keep, to=to, mou=mou, eyes=eyes, C=C, ball=ball, M=M, f=f, B=B, sc=sc, cor=cor, seam=lx, iris=float(f['iris']), chin=float(f['chin']))
def refine(V, Q, much, h, rim, far=.0026):
    """lays the finer mesh closer on the heavy model, along its own normals, in a soft way"""
    T, F = h['T'], h['F'][h['skin']]; N = N0 = normals(V, Q); E = np.unique(np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1), axis=0); from scipy.sparse import coo_matrix, diags; n = len(V); A = coo_matrix((np.ones(len(E)*2), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr(); lone = np.asarray(A.sum(1)).ravel() > 0; A = diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A
    for it in range(3):
        i = np.where(much > .01)[0]; p, t, _, d = nearest(T, F, V[i], far=far, QN=N[i], agree=.75); ok = t >= 0; o, w = np.zeros(n), np.zeros(n); w[i[ok]] = much[i[ok]]; o[i[ok]] = ((p[ok]-V[i[ok]])*N[i[ok]]).sum(1)*w[i[ok]]
        for _ in range(3 if it < 2 else 1): o, w = .5*o+.5*(A@o), .5*w+.5*(A@w)
        V = V+N*(o*np.minimum(1, much/np.maximum(w, .3)))[:, None]*.9; N = normals(V, Q)
    # where that tore a fold, and beside the line between the lips, the points settle between their neighbours
    for _ in range(3):
        bad = np.maximum(((N*N0).sum(1) < .72).astype(float)*(much > .01), rim)
        for _ in range(2): bad = np.maximum(bad, .8*(A@bad)*(rim == 0))
        for _ in range(4): V = V+(A@V-V)*(np.clip(bad, 0, 1)*lone)[:, None]*.5
        N = normals(V, Q)
    return V
def clo(path, X0, extra):
    """a thing made for the free mesh (teeth, tongue), carried over to this head, with its shapes"""
    V, T, F, FT = [], [], [], []; rows, sc = [], {}; on = False; base = Mesh() if False else None
    for l in open(path+'.obj'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append([float(q) for q in p[1:4]])
        elif p[0] == 'vt': T.append([float(q) for q in p[1:3]])
        elif p[0] == 'f': a = [q.split('/') for q in p[1:]]; a = a+[a[2]] if len(a) == 3 else a; F.append([int(q[0])-1 for q in a]); FT.append([int(q[1])-1 for q in a])
    for l in open(path+'.mhclo'):
        p = l.split()
        if p and p[0] in ('x_scale', 'y_scale', 'z_scale'): sc[p[0][0]] = (int(p[1]), int(p[2]), float(p[3]))
        elif p and p[0] == 'verts': on = True
        elif on and len(p) == 9: rows.append([float(q) for q in p])
        elif on and len(p) == 1 and p[0].isdigit(): k = int(p[0]); rows.append([k, k, k, 1, 0, 0, 0, 0, 0])
    r = np.array(rows); i = r[:, :3].astype(int); w = r[:, 3:6]; k = np.array([abs(X0[sc[a][0], j]-X0[sc[a][1], j])/sc[a][2] for j, a in enumerate('xyz')]); at = lambda D: np.einsum('nk,nkj->nj', w, D[i]); return at(X0)+r[:, 6:9]*k, np.array(T), np.array(F), np.array(FT), {n: at(d) for n, d in extra.items()}, i[:, 0]
if __name__ == '__main__':
    name = sys.argv[1]; K = control(name); X, Z, fq, eyes, mou = K['X'], K['Z'], K['fq'], K['eyes'], K['mou']; n = len(X); q = np.load(MH+'/atlas.npz'); fu, uv = q['head_uvi'], q['head_uv']
    ring = lambda k: {(int(a), int(b)) for a, b in zip(k, np.roll(k, -1))}; crease = ring(mou[9])
    for sd in 'lr': crease |= ring(eyes[sd][9]) | ring(eyes[sd][10])
    # how far down the neck goes: chosen once, for the first head, and the same faces for all others
    new = bool(WHO[name].get('new')) or '--free' in sys.argv; first = WORK+('/free/low.npy' if new else '/low.npy')      # (heads without an old body, or free of it, end at the ring that neck.py describes)
    if new and not os.path.exists(first): from neck import shared; os.makedirs(WORK+'/free', exist_ok=True); np.save(first, shared()['use'])
    if '--shared' in sys.argv or not os.path.exists(first): np.save(first, X[fq][:, :, 1].max(1) > K['chin']-.155)
    low = np.load(first); fq, fu = fq[low], fu[low]
    Q, T, _ = split(fq, n, crease); QU, TU = split_flat(fu, len(uv)); V = T@X; UV = TU@uv; D = {k: T@Z[k] for k in SHAPES}
    # how far a point is in the ring of an eye or of the mouth, for the painter and for what follows
    row = np.full((n, 3), -4.); up = np.zeros((n, 3))
    for j, a in enumerate((mou, eyes['l'], eyes['r'])):
        for r, i in enumerate(a): row[i, j] = r; up[i, j] = np.r_[[0], np.ones(13), [0], -np.ones(13)] if j else np.sign(X[i][:, 1]-np.interp(X[i][:, 0], K['seam'][:, 0], K['seam'][:, 1]))
    ROW, UP, OUT = T@row, T@up, T@np.isin(np.arange(n), np.where(K['f']['seen'])[0]).astype(float); more = {}
    if new:      # the same points on the other side of the face, how much a point belongs to an ear, how far it is to the ring at the neck, how it follows the bones
        from neck import shared, weights, BONES; from scipy.spatial import cKDTree; keep = K['keep']; M = K['M']; to = K['to']; fl = to[cKDTree(M.V[:13380]).query(M.V[keep]*[-1, 1, 1])[1]]; fl = np.where(fl < 0, np.arange(n), fl); NK = shared(); W = np.zeros((M.n, 27)); W0 = weights(M.n); W[:] = W0; W[NK['v']] = NK['W']; ear_ = np.linalg.norm(M.target('ears/r-ear-wing-incr')+M.target('ears/l-ear-wing-incr'), axis=1)[keep]; ear_ = np.clip((ear_-.0008)/.0016, 0, 1); rim = X[to[NK['rim']]]; dense = np.concatenate([rim*(1-t)+np.roll(rim, -1, 0)*t for t in np.arange(0, 1, .1)])
        head_ = np.zeros(n); head_[np.r_[mou[mou >= 0].ravel(), eyes['l'].ravel(), eyes['r'].ravel()]] = 1; Wk = W[keep]; Wk = Wk*(1-head_)[:, None]+np.eye(27)[4]*head_[:, None]; more = dict(VM=T@X[fl], EAR=T@ear_, RIM=cKDTree(dense).query(T@X)[0], W=T@Wk, wide=X, wide_f=K['fq'], neck=K['f']['neck'] if 'neck' in K['f'] else np.zeros(3), new=True)
    much = sstep(.6, 1, OUT)*sstep(8.9, 7.6, ROW[:, 0])*sstep(5.5, 3, ROW[:, 1])*sstep(5.5, 3, ROW[:, 2]); old = os.path.exists(f'{WORK}/{name}/heavy.npz')
    if old: h = np.load(f'{WORK}/{name}/heavy.npz'); hem = nearest(h['T'], h['F'][~h['skin']], V, far=.012); up_ = (V[:, 1] > float(K['chin'])+.04) & bool(WHO[name].get('covered')); much = much*np.where(hem[1] < 0, 1, np.where(up_, sstep(.0005, .004, hem[3]), sstep(.004, .011, hem[3]))); V1 = refine(V, Q, much, h, ((ROW[:, 0] > 7.2) & (ROW[:, 0] < 8.95)).astype(float)*.7); print('finer: moved by up to %.2f mm, mean %.2f' % (np.linalg.norm(V1-V, axis=1).max()*1e3, np.linalg.norm(V1-V, axis=1).mean()*1e3)); V = V1
    np.savez(f'{WORK}/{name}/head.npz', V=V, Q=Q, UV=UV, QU=QU, D=np.stack([D[k] for k in SHAPES]), X=X, fq=fq, eye_l=K['C']['l'], eye_r=K['C']['r'], ball=K['ball'], iris=K['iris'], chin=K['chin'], seam=K['seam'], sc=K['sc'], **{'lid_'+sd: eyes[sd] for sd in 'lr'}, mou=mou, ROW=ROW, UP=UP, OUT=OUT, **more)
    print(name, len(V), 'points', len(Q)*2, 'triangles')
    gap = lambda W: (lambda a, b: ((a[1]-b[1])*1e3, (W[mou[9]][:, 0].max()-W[mou[9]][:, 0].min())*1e3))(W[mou[9][0]], W[mou[9][19]]); rest = gap(X); print('opening mm (width %):', {k: (round(gap(X+Z[k])[0], 1), round(100*gap(X+Z[k])[1]/rest[1])) for k in SHAPES[:9]})
    if len(sys.argv) > 2 and sys.argv[2][0] != '-':
        from PIL import ImageDraw; F = quads(Q); mid = (0, K['chin']+.075, .05); W = 380; k = dict(mid=mid, size=.17, W=W, H=W, light=(.35, .5, .8)); ims = []
        # eyeballs to look at
        a, b = np.meshgrid(np.linspace(0, np.pi, 25), np.linspace(0, 2*np.pi, 49), indexing='ij'); s = np.stack([np.sin(a)*np.cos(b), np.cos(a), np.sin(a)*np.sin(b)], -1).reshape(-1, 3); g = np.arange(24*48).reshape(24, 48); g = (np.arange(24)[:, None]*49+np.arange(48)); SF = np.concatenate([np.stack([g, g+1, g+50], -1).reshape(-1, 3), np.stack([g, g+50, g+49], -1).reshape(-1, 3)])
        EV = np.concatenate([K['C'][sd]+s*K['ball'] for sd in 'lr']); EF = np.concatenate([SF, SF+len(s)]); n1 = len(V)
        def tile(P_, t, yaws=(0, 40), **o):
            kk = {**k, **o}; A = np.concatenate([P_, EV]); FF = np.concatenate([F, EF+n1]); N = np.concatenate([normals(P_, Q), np.concatenate([s, s])]); col = np.concatenate([np.full((n1, 3), .5), np.full((len(EV), 3), (.75, .8, .9))]); im = Image.fromarray((np.concatenate([shade(A, FF, N, col=col, yaw=y, **kk) for y in yaws], 1)*255).astype(np.uint8)); ImageDraw.Draw(im).text((4, 4), t, fill=(180, 0, 0)); return im
        w = {k_: 1. for k_ in SHAPES}; ims = [tile(V, 'rest')]+[tile(V+D[k_], k_) for k_ in SHAPES if k_ not in ('lidArc', 'lidR')]+[tile(V+.5*(D['lidL']+D['lidR'])+D['lidArc'], 'half shut'), tile(V+D['lidL']+D['lidR'], 'shut'), tile(V+.5*D['a']+.5*D['press'], 'a+press')]; eyebig = dict(mid=tuple(K['C']['l']), size=.05)
        ims += [tile(V, 'eye', **eyebig), tile(V+D['lidL']*.5+D['lidArc'], 'eye half', **eyebig), tile(V+D['lidL'], 'eye shut', **eyebig)]; lip = dict(mid=tuple(K['seam'].mean(0)+[0, 0, 0]), size=.08); ims += [tile(V+0, 'lips', **lip), tile(V+D['press'], 'lips press', **lip), tile(V+D['i'], 'lips i', **lip)]
        c = 4; r = (len(ims)+c-1)//c; o = Image.new('RGB', (2*W*c, W*r))
        for i, im in enumerate(ims): o.paste(im, (2*W*(i % c), W*(i//c)))
        o.save(sys.argv[2]); print(o.size)
