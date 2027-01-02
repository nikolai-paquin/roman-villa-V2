"""Everything of a face that is not skin, out of the same numbers as the skin: eyeballs, the line of water on the lower lid, lashes, the shadow the lids throw, teeth, tongue; and the picture that eyes, teeth and wet places share (1024 points, tex/eyes_color.png).
Places are the portrait's own (metres, y up, the face along +z); join.py turns them into the villa's."""
from lib import *; from build import SHAPES, clo, ball_z; from paint import noise, blur; from PIL import ImageDraw, ImageFilter
SHEET = 1024; IRIS_PX = 312; EYE_AT = (320, 704); TEETH = (648, 8, 368); WET, CAR, TONGUE = (710, 450), (830, 450), (945, 460)      # places in the picture, in points from the top left
SK, EL, ER, WETP, LASH, MOUTH, SHADOW = 0, 1, 2, 3, 4, 5, 6      # what a point belongs to
px = lambda x, y: np.stack([np.asarray(x, float)/SHEET, np.asarray(y, float)/SHEET], -1)
RINGS = np.array([0, .30, .55, .78, .95, 1.06, 1.2, 1.45, 1.8, 2.15]); SEG = 24
def eyeball(c, r, ri):
    """the front of the ball, with the bulge over the iris; ri: half the width of the iris"""
    V, N, U, F = [], [], [], []; R = np.minimum(RINGS*ri, r*.99); R[-1] = r*.97; bul = lambda q: .00006*np.sqrt(np.clip(1-(q/(ri*1.1))**2, 0, 1))
    V.append([0, 0, r+bul(0)]); U.append(EYE_AT)
    for i, q in enumerate(R[1:]):
        a = 2*np.pi*(np.arange(SEG)+.5*(i % 2))/SEG; V += list(np.stack([q*np.cos(a), q*np.sin(a), np.full(SEG, np.sqrt(max(r*r-q*q, 0))+bul(q))], 1)); U += list(np.stack([EYE_AT[0]+q/r*IRIS_PX*np.cos(a), EYE_AT[1]-q/r*IRIS_PX*np.sin(a)], 1))
    for j in range(SEG): F.append((0, 1+j, 1+(j+1) % SEG))
    for i in range(len(R)-2):
        a, b = 1+i*SEG, 1+(i+1)*SEG
        for j in range(SEG): k = (j+1) % SEG; F += [(a+j, b+j, b+k), (a+j, b+k, a+k)] if i % 2 else [(a+j, b+j, a+k), (b+j, b+k, a+k)]
    V = np.array(V); N = V/np.linalg.norm(V, axis=1, keepdims=True); U = np.array(U, float); return V+c, N, px(U[:, 0], U[:, 1]), np.array(F)
WIDTH = dict(u=(8.4, 6.5, 7.5, 6.9, 6.7, 9.8), l=(5.3, 5.8, 6.7, 6.9, 7.0, 10.)); TALL = dict(u=(9.8, 8.7, 9.6, 8.2, 7.6, 7.0), l=(8.4, 8.6, 9.6, 8.4, 7.8, 7.2)); GUM = 5.; ROOM = 46.      # millimetres; one half of the row is drawn, the other is its mirror
def arch(x0, y0, z0, upper, k):
    """one row of teeth with its gum; y0: the height of the cutting edge"""
    w, h = (WIDTH['u'], TALL['u']) if upper else (WIDTH['l'], TALL['l']); wide, deep = (27.5, 40.) if upper else (25., 37.); t = np.linspace(0, np.pi/2, 400); cx, cz = wide*np.sin(t)**.92, -deep*(1-np.cos(t)**1.15); L = np.r_[0, np.cumsum(np.hypot(np.diff(cx), np.diff(cz)))]; V, N, U, F, A = [], [], [], [], []; sg = 1 if upper else -1
    for side in (1, -1):
        at = 0.; cols = []
        for i, (a, b) in enumerate(zip(w, h)):
            for q in (0., .12, .38, .62, .88, 1.):
                if q == 0 and i: continue
                s = at+a*q; x, z = np.interp(s, L, cx), np.interp(s, L, cz); e = 1e-2; tx, tz = np.interp(s+e, L, cx)-np.interp(s-e, L, cx), np.interp(s+e, L, cz)-np.interp(s-e, L, cz); l = np.hypot(tx, tz)+1e-9; nx, nz = -tz/l, tx/l; bulge = (.75*np.sin(np.pi*q)**.5-.35); tooth = [0., .25, .1, .35, .35, .2][i]+(.75 if q in (0., 1.) else 0)*(1 if i > 1 else .5)
                for y, out in ((tooth, -.5), (tooth+.9, .05), (b*.45, .35), (b*.92, .1), (b+GUM*.4, .45), (b+GUM, -.3)):
                    o_ = out+bulge*(1 if y < b else .3); V.append([side*(x+nx*o_), sg*y, z+nz*o_]); n = np.array([side*(nx+(q-.5)*(-.9)*tx/l*-1*(y < b)), sg*(-.35 if y < 1 else .1), nz+(q-.5)*.9*tz/l*(y < b)]); N.append(n/np.linalg.norm(n)); U.append([TEETH[0]+s/ROOM*TEETH[2], TEETH[1]+(0 if upper else TEETH[2]/2)+(.5+y)/16.*TEETH[2]/2*.96]); A.append(np.interp(s, [0, 12, 26, 42], [1., .85, .40, .12]))
                cols.append(len(V)-6)
            at += a
        for a, b in zip(cols, cols[1:]):
            for r in range(5): f = [(a+r, b+r, b+r+1), (a+r, b+r+1, a+r+1)]; F += f if (side > 0) == upper else [q[::-1] for q in f]
    return np.array(V)*1e-3*k+[x0, y0, z0], np.array(N), px(np.array(U)[:, 0], np.array(U)[:, 1]), np.array(F), np.array(A)
class Pile:
    def __init__(s): s.V, s.N, s.U, s.F, s.K, s.D, s.A, s.n = [], [], [], [], [], [], [], 0
    def add(s, V, N, U, F, kind, D=None, ao=1.):
        """D: how far each shape moves each point: name -> (n, 3)"""
        m = len(V); d = np.zeros((len(SHAPES), m, 3))
        for k, v in (D or {}).items(): d[SHAPES.index(k)] = v
        s.V.append(V); s.N.append(N); s.U.append(U); s.F.append(np.asarray(F)+s.n); s.K.append(np.full(m, kind)); s.D.append(d); s.A.append(np.broadcast_to(np.asarray(ao, float), (m,))); s.n += m
    def done(s): return tuple(np.concatenate(a, 1 if a is s.D else 0) for a in (s.V, s.N, s.U, s.F, s.K, s.D, s.A))
def lid_rows(g, sd):
    """rim of the lids of one eye, front and back edge, from the inner corner outwards: upper then lower, with their shapes"""
    e = g['lid_'+sd]; X, D = g['V'], g['D']; up, lo = np.arange(0, 15), np.r_[0, np.arange(27, 13, -1)]; return [(X[e[r][k]], D[:, e[r][k]]) for r in (9, 10) for k in (up, lo)]      # the coarse points come first among the fine ones, so their numbers still hold
def extras(g, K, P):
    o = Pile(); r, ri = float(g['ball']), float(g['iris'])
    for sd, kind in (('l', EL), ('r', ER)): V, N, U, F = eyeball(g['eye_'+sd], r, ri); o.add(V, N, U, F, kind)
    lids = SHAPES.index('lidL'), SHAPES.index('lidR'), SHAPES.index('lidArc'), SHAPES.index('squint')
    for sd, sg in (('l', 1), ('r', -1)):
        (fu, Du), (fl, Dl), (bu, _), (bl, Db) = lid_rows(g, sd); c = g['eye_'+sd]; n = len(fl)
        # the line of water that stands between the lower lid and the ball
        def wet(front, back): a = front*.25+back*.75; ball = back.copy(); ball[:, 1] += .00075; ball[:, 2] = ball_z(ball, c, r+.00006); mid = (a+ball)/2+[0, -.0001, .00012]; return np.concatenate([a, mid, ball])
        V = wet(fl, bl); D = {SHAPES[i]: wet(fl+Dl[i], bl+Db[i])-V for i in lids if i != lids[2]}; D['lidArc'] = np.tile(Dl[lids[2]], (3, 1)); F = np.array([(i*n+j, i*n+j+1, (i+1)*n+j+1) for i in range(2) for j in range(n-1)]+[(i*n+j, (i+1)*n+j+1, (i+1)*n+j) for i in range(2) for j in range(n-1)]); F = F if sg > 0 else F[:, ::-1]; N = np.tile([0, .55, .83], (len(V), 1)); o.add(V, N, np.tile(px(*WET), (len(V), 1)), F, WETP, D)
        # lashes: a strip that stands off the edge of each lid, its hairs drawn by the graphics card
        for f, D_, L, uv0, upper in ((fu, Du, .0060*P.get('lash', 1.), 0., True), (fl, Dl, .0026*P.get('lash', 1.), .5, False)):
            t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; t /= t[-1]; ln = L*(.30+.70*np.sin(np.pi*np.clip(t*.85+.12, 0, 1))**.8); side = np.stack([sg*(t-.36)*.9, np.zeros(n), np.zeros(n)], 1); fw = np.array([0, 0, 1.]); u_ = np.array([0, 1., 0]); root = f+fw*.00008+u_*(.0001 if upper else -.0002)
            def strip(root, shut):
                a, b = (np.array([-.42, -.40]), np.array([-.62-.5*shut, -.30-.9*shut])) if upper else (np.array([-.55, -.5]), np.array([-.95, -.9])); q1 = root+(side*.45+fw*.62+u_*a[0])*ln[:, None]; q2 = root+(side*1.0+fw*1.08+u_*b[0])*ln[:, None]; return np.concatenate([root, q1, q2])
            V = strip(root, 0.); D = {SHAPES[i]: np.tile(D_[i], (3, 1)) for i in lids}
            if upper: k = SHAPES[lids[0] if sg > 0 else lids[1]]; D[k] = strip(root+D_[SHAPES.index(k)], .55)-V
            F = np.array([(i*n+j, i*n+j+1, (i+1)*n+j+1) for i in range(2) for j in range(n-1)]+[(i*n+j, (i+1)*n+j+1, (i+1)*n+j) for i in range(2) for j in range(n-1)]); F = F if (sg > 0) != upper else F[:, ::-1]; N = np.tile([0, .25, .97], (len(V), 1)); U = np.concatenate([np.stack([t, np.full(n, uv0+.5*h)], 1) for h in (0, .5, .98)]); o.add(V, N, U, F, LASH, D)
    for sd, sg in (('l', 1), ('r', -1)):      # the little pink flesh in the inner corner
        a = g['V'][g['lid_'+sd][10][0]]; c = a+np.array([sg*.0022, .0002, -.0004]); th, ph = np.meshgrid(np.linspace(0, np.pi, 6), np.arange(8)*np.pi/4, indexing='ij'); n = np.stack([np.sin(th)*np.cos(ph), np.cos(th), np.sin(th)*np.sin(ph)], -1).reshape(-1, 3); F = np.array([q for i in range(5) for j in range(8) for q in ((i*8+j, i*8+(j+1) % 8, i*8+8+j), (i*8+(j+1) % 8, i*8+8+(j+1) % 8, i*8+8+j))]); o.add(c+n*[.0031, .0015, .0016], n, np.tile(px(*CAR), (len(n), 1)), F, WETP)
    # teeth: a row above and one below along an arch, wide enough to go on into the dark. How far the lower jaw turns with each shape is read off the free mesh's own teeth
    f = K['f']; X0 = K['X0']; full = K['full']; seam = g['seam']; mid = seam[np.argmin(np.abs(seam[:, 0]-seam[:, 0].mean()))]; V, T, F, FT, D, i0 = clo(MH+'/mh/teeth/teeth_base/teeth_base', X0, full); low = i0 < 15060; lipz = min(g['V'][g['mou'][r, 0]][2] for r in (9, 10)); sh = np.array([mid[0], mid[1], lipz])-[V[:, 0].mean(), V[~low & (np.abs(V[:, 0]-mid[0]) < .006)][:, 1].min(), V[:, 2].max()]
    pivot = np.array([0, mid[1]+.055, mid[2]-.095]); a = (V[low]-pivot)[:, 1:]; ang = {k: float(np.sum(-a[:, 1]*d[low][:, 1]+a[:, 0]*d[low][:, 2])/np.sum(a**2)) for k, d in D.items()}; turn = lambda V: {k: np.stack([np.zeros(len(V)), -(V-pivot)[:, 2]*q, (V-pivot)[:, 1]*q], 1) for k, q in ang.items()}; first = o.n
    for upper in (True, False):
        V, N, U, F, ao = arch(mid[0], mid[1]-(.0016 if upper else .0030), lipz-P.get('teeth_in', .0056)-(0 if upper else .0020), upper, P.get('teeth', .97)); ao = ao*(1-.86*sstep(.0105, .0215, np.abs(V[:, 0]-mid[0])))*(1 if upper else .8); Dt = {} if upper else turn(V)
        for k, q in (('s', .0021), ('i', .0014), ('e', .0004), ('press', .0010)):      # hissing, the rows meet
            if not upper: Dt[k] = Dt.get(k, 0)+np.tile([0, q, 0], (len(V), 1))
        o.add(V, N, U, F, MOUTH, Dt, ao)
    teeth = (first, first)
    V, T, F, FT, D, _ = clo(MH+'/mh/tongue/tongue01/tongue01', X0, {}); V = V+sh+[0, -.0098, -.0095]; Fl, corner = quads(F), quads(FT); tip = sstep(V[:, 2].max()-.030, V[:, 2].max(), V[:, 2]); D3 = turn(V)
    for k, up, fw in (('tongue', .0078, .0030), ('i', .0035, .001), ('e', .0028, .001), ('s', .0030, .0), ('u', .0018, -.002), ('o', -.0010, -.004), ('a', -.0030, -.002)): D3[k] = D3[k]+np.stack([np.zeros(len(V)), tip*up-{'a': .0045, 'o': .0040, 'e': .0015}.get(k, 0), tip*fw], 1)
    o.add(V, normals(V, Fl), np.tile(px(*TONGUE), (len(V), 1))+(V[:, [0, 2]]-V[:, [0, 2]].mean(0))*[1, -1]*.5, Fl, MOUTH, D3, sstep(V[:, 2].max()-.042, V[:, 2].max()-.002, V[:, 2])**1.5*.80+.03); o.tongue = float(V[:, 2].max()-V[:, 2].mean()); return o
def eye(P, r, ri):
    """the ball from the front: white with veins at its corners, a brown iris with its fibres, the pupil"""
    n = IRIS_PX*2+12; Q = 2; y, x = np.mgrid[0:n*Q, 0:n*Q]; k = IRIS_PX*Q/r; X, Y = (x+.5-n*Q/2)/k*1e3, (n*Q/2-y-.5)/k*1e3; rho, th = np.hypot(X, Y), np.arctan2(Y, X); R = ri*1e3; rg = np.random.default_rng(5); m = n*Q; nz = lambda s, q: noise(m, s, q)
    white = np.array(P.get('white', (.50, .445, .385)))*(1+.04*nz(26, 1)+.02*nz(6, 2))[..., None]; pink = sstep(R*1.05, R*1.9, np.abs(X))*.8; white = white*(1-pink[..., None])+white*np.array([1.02, .74, .66])*pink[..., None]
    vim = Image.new('L', (m, m), 0); d = ImageDraw.Draw(vim)
    for i in range(70):
        side = 1 if i % 2 else -1; p = np.array([m/2+side*rg.uniform(1.5, 2.2)*R/1e3*k, m/2+rg.uniform(-1, 1)*R/1e3*k]); a = np.pi*(side > 0)+rg.normal(0, .35); wd = rg.uniform(1, 2.2)
        for _ in range(int(rg.uniform(18, 50))):
            a += rg.normal(0, .28); q = p+5*np.array([np.cos(a), np.sin(a)])
            if np.hypot(*(q-m/2))/k*1e3 < R*1.22: break
            d.line([tuple(p), tuple(q)], fill=int(50+60*wd/2.2), width=int(wd+.5)); p = q
    ve = np.asarray(vim.filter(ImageFilter.GaussianBlur(1.3)))/255.*P.get('veins', .7); white = white*(1-.6*ve[..., None])+np.array([.34, .09, .06])*.6*ve[..., None]
    fib = np.random.default_rng(3).standard_normal((540, 24)); fib = blur(fib, (1.2, .8), mode='wrap')*2.4; rp = R*.30; rt = np.clip((rho-rp)/(R-rp), 0, .999); a = (th/(2*np.pi)*540) % 540; from scipy.ndimage import map_coordinates; fv = map_coordinates(fib, [a, rt*22], order=1, mode='grid-wrap'); iris = np.array(P.get('iris', (.021, .0100, .0052)))*(1+.55*fv)[..., None]; iris = iris+np.array(P.get('iris2', (.018, .0085, .0042)))*(np.exp(-((rt-.25)/.2)**2)*(1+.5*fv))[..., None]; iris *= (1-.80*sstep(.70, 1., rt))[..., None]*(1+.55*sstep(R*.3, -R*.8, Y)-.3*sstep(0, R*.8, Y))[..., None]
    pup = sstep(rp+.10, rp-.10, rho); iris = iris*(1-pup[..., None])+.0016*pup[..., None]; lim = sstep(R+.32, R-.42, rho)
    if P.get('arcus'): g_ = np.exp(-((rt-.90)/.085)**2)*P['arcus']*(.75+.25*np.sin(th)**2); iris = iris*(1-g_[..., None])+np.array([.17, .18, .185])*g_[..., None]      # the pale ring that old people have round the iris
    if P.get('blind'): milk = np.array([.172, .150, .122])*(1+.05*fv*.4+.10*nz(30, 7))[..., None]*(1-.30*sstep(.55, 1., rt)-.16*np.exp(-(rt/.35)**2))[..., None]; iris = iris*.9+milk*.80; lim = sstep(R+.8, R-1.9, rho)*.92      # clouded: no pupil any more, the rim lost in the white
    o = white*(1-lim[..., None])+np.clip(iris, 0, 1)*lim[..., None]; o *= (1-np.exp(-((rho-R-.15)/.7)**2)*(1-lim)*.22)[..., None]; return o.reshape(n, Q, n, Q, 3).mean((1, 3))
def teeth(P):
    n = TEETH[2]; Q = 3; W, H = n*Q, n//2*Q; o = np.zeros((H*2, W, 3)); col = np.array(P.get('enamel', (.56, .465, .35))); gum = np.array([.36, .125, .105])
    for j, k in enumerate('ul'):
        x, y = np.meshgrid((np.arange(W)+.5)/W*ROOM, ((np.arange(H)+.5)/H/.96*16.)-.5); c = np.ones((H, W, 3))*gum*(1+.05*noise(W, 9, 7)[:H])[..., None]; at = 0.
        for i, (w, h) in enumerate(zip(WIDTH[k], TALL[k])):
            q = (x-at)/w; inside = (q >= 0) & (q < 1); s = np.abs(q-.5)*2; line = h*(1-.16*s**2.2); body = sstep(line+.18, line-.18, y)*inside; r = np.random.default_rng(i+j*9); t = col*(1+r.normal(0, .035))*np.stack([1+0*y, 1-.06*y/h, 1-.13*y/h], -1); t = t*(1-.20*sstep(1.6, 0, y))[..., None]+np.array([.02, .025, .03])*sstep(1.6, 0, y)[..., None]; t *= (1-.10*s**4)[..., None]; c = c*(1-body[..., None])+t*body[..., None]; gap = np.exp(-((1-s)*w/2/.26)**2)*inside*sstep(line+.8, line-.5, y); c *= (1-.72*gap)[..., None]; at += w
        o[H*j:H*(j+1)] = c
    return o.reshape(n//2*2, Q, n, Q, 3).mean((1, 3))
