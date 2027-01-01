"""Head skin, eyeballs, lids' wet line and shadow, lashes, brows, teeth and hair cards. Plain python. -> parts/*.pkl, tex/eyes_*, tex/hair_*"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from anim import *; from eyes import *; import hairline as hl; KK = hl.KK; from partlib import *; from scipy.spatial import cKDTree; from PIL import Image, ImageDraw, ImageFilter
s = S(); z = np.load(os.path.join(SRC, "atlas.npz")); mh = np.load(os.path.join(SRC, "mhparts.npz")); k = float(mh["k"]) or .976; body = s.body; rg = np.random.default_rng(5); TEXD = os.path.join(SRC, "tex")
A = adjacency(s.faces, len(body)); sstep_ = hl.sstep
def smooth_ears(v, it=8):
    v = v.copy(); m = np.where((np.abs(v[:, 0]) > .069) & (v[:, 2] > 1.535) & (v[:, 2] < 1.65) & (v[:, 1] > -.07) & (v[:, 1] < .01))[0]; w = sstep_(.069, .075, np.abs(v[m, 0]))[:, None]; nb = [list(A[i]) for i in m]
    for k in range(it):
        for lam in (.55, -.35): L = np.array([v[n].mean(0) for n in nb])-v[m]; v[m] += lam*w*L
    return v
b0 = body; body = smooth_ears(body); print('ears moved mm', round(np.linalg.norm(body-b0, axis=1).max()*1000, 2)); s.body = body
fn = np.cross(body[s.faces[:, 2]]-body[s.faces[:, 0]], body[s.faces[:, 3]]-body[s.faces[:, 1]]); VN = np.zeros_like(body)
for q in range(4): np.add.at(VN, s.faces[:, q], fn)
VN /= np.linalg.norm(VN, axis=1, keepdims=True)+1e-12
E = lambda n: target("expression/units/caucasian/"+n, k)
slit = E('eye-left-slit')+E('eye-right-slit'); SL = KK["slit"]; body += SL*slit; print('slit mm', (slit[:, 2].min()*1000).round(1), (slit[:, 2].max()*1000).round(1)); blink = .97*(E("eye-left-closure")+E("eye-right-closure")); brow = .55*(E("eyebrows-left-up")+E("eyebrows-right-up")); mouth = .30*E("mouth-open"); MORPH = dict(blink=blink, brow=brow, mouth=mouth); NAMES = list(MORPH)
def skinpart(name, sheet, morph):
    f = z[sheet+"_v"]; uvi = z[sheet+"_uvi"]; uv = z[sheet+"_uv"]; u, inv = np.unique(f, return_inverse=True); inv = inv.reshape(f.shape); F, UV = [], []
    for a, b in zip(inv, uvi):
        q = [a[0], a[1], a[2]]+([a[3]] if a[3] != a[2] else []); F.append([int(i) for i in q]); UV.append([tuple(uv[i]) for i in b[:len(q)]])
    put(name, v=body[u], f=F, uv=UV, mat=["skin_"+sheet]*len(F), n=np.full((len(u), 3), np.nan), c=np.ones((len(u), 4)), W={n: s.W[u, i].astype(float) for i, n in enumerate(s.names) if s.W[u, i].max() > 1e-4}, morph={k_: d[u] for k_, d in morph.items()}, src=u, sf=z[sheet+"_f"])
skinpart("head", "head", MORPH); skinpart("limbs", "limbs", {})
# ---------------------------------------------------------------- eyes atlas (1024): eyeball 0..640 px, teeth top right, wet and caruncle patches
SZ = 1024; atlas = np.zeros((SZ, SZ, 3)); PX = 640; RB = .0151; MM = PX/(2*RB*1000*1.02)
yy, xx = np.mgrid[0:PX, 0:PX]; X, Y = (xx+.5-PX/2)/MM, (PX/2-yy-.5)/MM; rho = np.hypot(X, Y); th = np.arctan2(Y, X)
def nz(shape, sc, seed): r = np.random.default_rng(seed); g = r.standard_normal((int(shape[0]/sc)+3, int(shape[1]/sc)+3)); im = Image.fromarray(g.astype(np.float32)).resize((shape[1], shape[0]), Image.BICUBIC); return np.asarray(im)
sstep = hl.sstep; RI = 5.9; RP = 1.75; scl = np.ones((PX, PX, 3))*np.array(KK["sclera"]); scl *= (1+.03*nz((PX, PX), 40, 1)+.02*nz((PX, PX), 9, 2))[..., None]
scl *= (1-.38*sstep(6.0, 12.0, np.abs(X))-.32*sstep(1.5, 6.5, Y)-.10*sstep(-3, -7, Y))[..., None]; pink = sstep(6.5, 11.5, np.abs(X))*.75; scl = scl*(1-pink[..., None])+scl*np.array([1.04, .76, .68])*pink[..., None]
vim = Image.new("L", (PX*2, PX*2), 0); d = ImageDraw.Draw(vim)          # veins creep in from both corners
for i in range(90):
    side = 1 if i % 2 else -1; p = np.array([PX+side*rg.uniform(270, 420)*1.35, PX+rg.uniform(-210, 210)]); a = np.pi*(side > 0)+rg.normal(0, .35); wd = rg.uniform(1, 2.6)
    for _ in range(int(rg.uniform(20, 60))):
        a += rg.normal(0, .28); q = p+7*np.array([np.cos(a), np.sin(a)]); 
        if np.hypot(*(q-PX))/2/MM < RI+1.3: break
        d.line([tuple(p), tuple(q)], fill=int(70+70*wd/2.6), width=int(wd+.5)); p = q
ve = np.asarray(vim.filter(ImageFilter.GaussianBlur(1.2)).resize((PX, PX), Image.LANCZOS))/255.; scl = scl*(1-.62*ve[..., None])+np.array([.36, .10, .065])*.62*ve[..., None]
# iris: brown with hazel ring, radial fibres, dark limbus
ang = (th/(2*np.pi)*720).astype(int) % 720; fib = np.random.default_rng(3).standard_normal((720, 40)); ker = np.exp(-.5*(np.arange(-3, 4)/1.1)**2); ker /= ker.sum()
fib = np.apply_along_axis(lambda c: np.convolve(np.r_[c[-3:], c, c[:3]], ker, "valid"), 0, fib); rt = np.clip((rho-RP)/(RI-RP), 0, .999); fv = fib[ang, (rt*6+ (np.sin(ang*.35)*.5)).astype(int) % 40]
iris = np.array(KK["iris"])*(1+.6*fv)[..., None]; col_ring = np.exp(-((rt-.22)/.16)**2); iris = iris+np.array(KK["iris2"])*(col_ring*(1+.5*fv))[..., None]; iris *= (1-.80*sstep(.74, 1.0, rt)-.55*sstep(.10, 0, rt))[..., None]; iris *= (1+.55*sstep(2, -5, Y)-.25*sstep(0, 5, Y))[..., None]     # lower part catches light through the cornea
pup = sstep(RP+.12, RP-.12, rho); iris = iris*(1-pup[..., None])+.0022*pup[..., None]; lim = sstep(RI+.45, RI-.45, rho); eye = scl*(1-lim[..., None])+np.clip(iris, 0, 1)*lim[..., None]
halo = np.exp(-((rho-RI-.2)/.8)**2)*(1-lim)*.25; eye *= (1-halo)[..., None]; atlas[SZ-PX:, :PX] = eye[::1]
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); srgb = lambda c: np.where(np.clip(c, 0, 1) <= .0031308, np.clip(c, 0, 1)*12.92, 1.055*np.clip(c, 0, 1)**(1/2.4)-.055)
t = Image.open(os.path.join(SRC, "mh/teeth/teeth_base/teeth.png")).convert("RGB").resize((384, 384), Image.LANCZOS); tc = lin(np.asarray(t)/255.); tc = np.maximum(tc, .30*tc.max(axis=(0, 1)))*np.array([.62, .53, .40]); atlas[:384, 640:] = tc
atlas[400:500, 660:760] = np.array([.62, .40, .33]); atlas[400:500, 780:880] = np.array([.46, .17, .13])   # wet lid margin, caruncle
rough = np.full((SZ, SZ), .30); r_ = np.where(rho < RI+.6, .04, .10+.05*np.clip(nz((PX, PX), 24, 7), -1, 1)); rough[SZ-PX:, :PX] = r_; rough[400:500, 660:880] = .08
Image.fromarray((srgb(atlas)*255+.5).astype(np.uint8)).save(os.path.join(TEXD, "eyes_color.png")); Image.fromarray((np.clip(rough, 0, 1)*255+.5).astype(np.uint8)).save(os.path.join(TEXD, "eyes_rough.png"))
P2 = lambda px, py: np.array([px/SZ, 1-py/SZ]); WET = P2(710, 450); CAR = P2(830, 450)
def bulge(r): return .00085*np.sqrt(np.clip(1-(r/.0066)**2, 0, 1))*(r < .0066)
def opening(c, sg, n=15, h=.0001):
    f = s.faces[np.linalg.norm(body[s.faces].mean(1)-c, axis=1) < .034]; tr = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); gx = c[0]+np.arange(-240, 241)*h; gz = c[2]+np.arange(-160, 161)*h; Y = np.full((len(gz), len(gx)), 9.); D = np.zeros((len(gz), len(gx), 3))
    for t_ in tr:
        p = body[t_]; 
        if p[:, 1].min() > -.10: continue
        i0, i1 = np.searchsorted(gx, [p[:, 0].min(), p[:, 0].max()]); j0, j1 = np.searchsorted(gz, [p[:, 2].min(), p[:, 2].max()]); 
        if i0 == i1 or j0 == j1: continue
        X_, Z_ = np.meshgrid(gx[i0:i1], gz[j0:j1]); e1, e2 = p[1]-p[0], p[2]-p[0]; det = e1[0]*e2[2]-e1[2]*e2[0]
        if abs(det) < 1e-14: continue
        u = ((X_-p[0, 0])*e2[2]-(Z_-p[0, 2])*e2[0])/det; v = ((Z_-p[0, 2])*e1[0]-(X_-p[0, 0])*e1[2])/det; yy_ = p[0, 1]+u*e1[1]+v*e2[1]; sub = Y[j0:j1, i0:i1]; m = (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (yy_ < sub); sub[m] = yy_[m]; w = np.stack([1-u-v, u, v], -1)
        D[j0:j1, i0:i1][m] = (w@blink[t_])[m]
    from scipy.ndimage import label, gaussian_filter1d
    X_, Z_ = np.meshgrid(gx, gz); r2 = (X_-c[0])**2+(Z_-c[2])**2; by = np.minimum(c[1]-np.sqrt(np.maximum(RB**2-r2, 0)), c[1]-.0045); lb, _ = label(Y > by); m = lb == lb[150, 240+int(sg*10)]; cols = np.where(m.any(0))[0]; cols = cols[::sg]; tp = np.array([np.where(m[:, i])[0].max() for i in cols]).astype(float); bt = np.array([np.where(m[:, i])[0].min() for i in cols]).astype(float); tp = gaussian_filter1d(tp, 5); bt = gaussian_filter1d(bt, 5); mid = (tp[0]+bt[0])/2; tp[0] = bt[0] = mid; mid = (tp[-1]+bt[-1])/2; tp[-1] = bt[-1] = mid
    q = (len(cols)-1)*(.5-.5*np.cos(np.linspace(.12, np.pi-.12, n))); q = (q-q[0])/(q[-1]-q[0])*(len(cols)-1); ix = np.interp(q, np.arange(len(cols)), cols); out = []
    for e, o in ((tp, 1), (bt, -1)):
        jz = np.interp(q, np.arange(len(cols)), e); g = lambda k_, F_: np.stack([F_[np.clip(np.round(jz+o*k_).astype(int), 0, len(gz)-1), np.round(ix).astype(int)]], 0)[0]; x_ = gx[0]+ix*h; zz_ = gz[0]+jz*h; yo = np.min([g(k_, Y) for k_ in (3, 5, 8)], 0); yi = np.minimum(c[1]-np.sqrt(np.maximum(RB**2-(x_-c[0])**2-(zz_-c[2])**2, 0)), c[1]-.004); dm = np.stack([g(k_, D) for k_ in (3, 5, 8)], 0); dm = dm[np.argmax(np.linalg.norm(dm, axis=2), 0), np.arange(n)]; dm = gaussian_filter1d(dm, .8, axis=0)
        yo = np.where(yo > -.10, yi, yo); yo = gaussian_filter1d(yo, .7); out += [np.stack([x_, yi, zz_], 1), np.stack([x_, yo, zz_+o*.0004], 1), dm]
    w_ = len(cols)*h*1000; k_ = n//2; print(sd, "opening %.1f x %.1f mm" % (w_, (tp-bt).max()*h*1000), "upper lid drops mm", (-out[2][:, 2]*1000).round(1).tolist(), "lid thickness mm", ((out[0]-out[1])[:, 1]*1000).round(1).tolist()); return out
B = Build(); FD = Build(); FD_h = FD
rings_mm = np.array([0, 1.0, 1.75, 2.8, 3.9, 4.9, 5.6, 6.1, 6.6, 7.6, 9.2, 11, 12.8, 14.2, 15.05])/1000; SEG = 24
for sd in "lr":
    c = s.h("eye_"+sd); V = [c+np.array([0, -(RB+bulge(0)), 0])]; U = [np.array([PX/2/SZ, (PX/2)/SZ])]; F = []
    for i, r in enumerate(rings_mm[1:]):
        for j in range(SEG): a = 2*np.pi*(j+.5*(i % 2))/SEG; V.append(c+np.array([r*np.cos(a), -(np.sqrt(max(RB**2-r*r, 0))+bulge(r)), r*np.sin(a)])); U.append(np.array([(PX/2+r*1000*MM*np.cos(a))/SZ, (PX/2+r*1000*MM*np.sin(a))/SZ]))
    for j in range(SEG): F.append((0, 1+j, 1+(j+1) % SEG))
    for i in range(len(rings_mm)-2):
        a0, b0 = 1+i*SEG, 1+(i+1)*SEG
        for j in range(SEG):
            j1 = (j+1) % SEG
            if i % 2 == 0: F += [(a0+j, b0+j, a0+j1), (a0+j1, b0+j, b0+j1)] if False else [(a0+j, b0+j, b0+j1), (a0+j, b0+j1, a0+j1)]
            else: F += [(a0+j, b0+j, a0+j1), (b0+j, b0+j1, a0+j1)]
    B.add(V, F, np.array(U), "eyes", "eye_"+sd)
    # ---- the visible opening, traced from the front on a 0.1 mm grid: rows of points along the upper and lower lid edge, inner corner to outer
    sg = 1 if sd == "l" else -1; upi, upo, udm, loi, loo, ldm = opening(c, sg)
    def on_ball(p, lift):
        d = p-c; r = np.hypot(d[:, 0], d[:, 2]); r2 = np.minimum(r, RB*.985); f = r2/np.maximum(r, 1e-9); y = -np.sqrt(np.maximum((RB+lift)**2-r2**2, 0))-bulge(r2)*.55; return np.stack([c[0]+d[:, 0]*f, c[1]+y, c[2]+d[:, 2]*f], 1)
    # ---- shadow the lids cast on the ball: thin strip, alpha fades towards the pupil
    for pe, dm, dist, uu in ((upi, udm, (0, .0009, .0022, .0044), .25), (loi, ldm, (0, .0006, .0013, .0024), .75)):
        n = len(pe); rows = []; toward = np.stack([np.zeros(n), np.zeros(n), (1.0 if uu > .5 else -1.0)*np.ones(n)], 1); tt = np.linspace(0, 1, n); lat = np.sin(np.pi*tt)
        toward[:, 0] = sg*(np.cos(np.pi*tt))*.75; toward /= np.linalg.norm(toward, axis=1, keepdims=True)
        for dd in dist: rows.append(on_ball(pe+toward*dd*(.35+.65*lat)[:, None]-toward*.0004, .00030))
        V = np.concatenate(rows); UV = np.concatenate([np.stack([np.full(n, uu), np.full(n, 1-(i+.02)/3.04)], 1) for i in range(4)]); F = [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(3) for j in range(n-1)]
        nn = np.cross(V[F[4][1]]-V[F[4][0]], V[F[4][3]]-V[F[4][0]]); F = [q[::-1] for q in F] if nn[1] > 0 else F
        mb = np.concatenate([on_ball(rw+dm, .00030)-rw for rw in rows]); FD.add(V, F, UV, "eye_shadow", "head", morph=dict(blink=mb))
    # ---- tear line on the lower lid, and the pink corner
    n = len(loi); e = loo*np.array([1, .35, 1])+loi*np.array([0, .65, 0])-np.array([0, 0, 0]); ball = on_ball(e+np.array([0, 0, .00062]), .00006); a = e+np.array([0, -.00025, .00004]); mid = (a+ball)/2+np.array([0, .00010, -.00010]); V = np.concatenate([a, mid, ball]); F = [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(2) for j in range(n-1)]
    nn = np.cross(V[F[4][1]]-V[F[4][0]], V[F[4][3]]-V[F[4][0]]); F = [q[::-1] for q in F] if nn[1] > 0 else F; FD.add(V, F, np.tile(WET, (len(V), 1)), "eyes", "head", morph=dict(blink=np.concatenate([ldm]*3)))
    o = loi[0]+np.array([sg*.0016, .0004, 0]); V = [o+np.array([0, -.0011, 0])]; F = []
    for i, (r, y) in enumerate(((.55, -.0008), (1.0, .0002))):
        for j in range(10): a = 2*np.pi*j/10; V.append(o+np.array([.0021*r*np.cos(a), y, .0013*r*np.sin(a)]))
    F = [(0, 1+j, 1+(j+1) % 10) for j in range(10)]+[(1+j, 11+j, 11+(j+1) % 10, 1+(j+1) % 10) for j in range(10)]; FD.add(V, F, np.tile(CAR, (len(V), 1)), "eyes", "head", morph=dict(blink=np.zeros((len(V), 3))))
    # ---- lashes: two short strips
    for p, dm, L, upd, (v0, v1), ku in ((upo, udm, .0062*min(KK["lash"], 1.4), 1, (.045, .165), 1), (loo, ldm, .0032*min(KK["lash"], 1.2), -1, (.175, .245), 0)):
        n = len(p); tt = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; tt /= tt[-1]; ln = L*(.35+.65*np.sin(np.pi*np.clip(tt*.9+.1, 0, 1))**.7); out = np.stack([sg*(tt-.38)*.75, -np.ones(n), np.zeros(n)], 1); out /= np.linalg.norm(out, axis=1, keepdims=True); zz = np.array([0, 0, 1.])
        r0 = p+np.array([0, .0003, 0]); r1 = r0+(out*.62-zz*.10*upd)*ln[:, None] if upd > 0 else r0+(out*.55-zz*.35)*ln[:, None]; r2 = r0+(out*.92+zz*.34)*ln[:, None] if upd > 0 else r0+(out*.78-zz*.75)*ln[:, None]
        V = np.concatenate([r0, r1, r2]); UV = np.concatenate([np.stack([.02+.96*tt, np.full(n, v0+(v1-v0)*h)], 1) for h in (0, .5, 1)]); F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(2) for j in range(n-1)]
        tip = np.array([0, 0, -1.])*ln[:, None]*(.75 if ku else 0); FD.add(V, F, UV, "hair", "head", n=np.tile([0, -.8, .6], (len(V), 1)), morph=dict(blink=np.concatenate([dm, dm+tip*.45, dm+tip])))
# ---------------------------------------------------------------- brows
skull = cKDTree(body); hv = np.unique(z["head_v"]); hv = hv[body[hv][:, 2] > 1.45]; hf = z["head_v"]; SN = VN
def dense(mask_z=1.5, n=260000):
    f = hf[(body[hf][:, :, 2].mean(1) > mask_z)]; t3 = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); a = np.linalg.norm(np.cross(body[t3[:, 1]]-body[t3[:, 0]], body[t3[:, 2]]-body[t3[:, 0]]), axis=1); i = rg.choice(len(t3), n, p=a/a.sum()); u = rg.random((n, 2)); m = u.sum(1) > 1; u[m] = 1-u[m]; b = np.stack([1-u.sum(1), u[:, 0], u[:, 1]], 1)
    p = np.einsum('nk,nkj->nj', b, body[t3[i]]); nn = np.einsum('nk,nkj->nj', b, VN[t3[i]]); return p, nn/np.linalg.norm(nn, axis=1, keepdims=True), a.sum()/2, t3[i], b
DP, DN, area_, DT, DB = dense(); TR = cKDTree(DP); keep_out = DN[:, 1] < 2
def browmask(x, zz):
    ax = np.abs(x); mid = np.interp(ax, [.010, .018, .030, .042, .052], np.array([1.6135, 1.6165, 1.6195, 1.6190, 1.6120])+KK["brow_dz"]); w = np.interp(ax, [.008, .013, .024, .040, .054], [.0008, .0030, .0034, .0022, .0008])*KK["brow_w"]; return np.exp(-((zz-mid)/w)**2)*sstep(.0075, .012, ax)*sstep(.0555, .049, ax)*(1-np.clip(hl.scar(np.stack([x, 0*x-.1, zz], 1), .0052)*1.6, 0, 1))
bm = browmask(DP[:, 0], DP[:, 2])*(DP[:, 1] < -.09); ci = rg.choice(len(DP), int(230*min(1.2, KK["brow_w"]**.7)), replace=False, p=bm/bm.sum()); Dm = np.einsum('nk,nkj->nj', DB, brow[DT])
for i in ci:
    p, n = DP[i], DN[i]; sg = np.sign(p[0]); ax = abs(p[0]); lift = np.interp(ax, [.010, .020, .035, .052], [1.6, .65, .22, -.35])+rg.normal(0, .16); d = np.array([sg, .35, lift]); d -= n*(d@n); d /= np.linalg.norm(d); sdv = np.cross(n, d); L = rg.uniform(.0070, .0098)*np.interp(ax, [.010, .02, .05], [.75, 1, .8]); w = rg.uniform(.0024, .0036)*min(1, KK["brow_w"]**.5); L *= min(1.15, KK["brow_w"]**.4); o = p-d*L*.3
    pts = []; 
    for hgt, tt in ((.0002, 0), (.0011, .5), (.0007, 1)):
        q = o+d*L*tt; q = q-n*((q-DP[TR.query(q)[1]])@n)+n*hgt
        for e in (-.5, .5): pts.append(q+sdv*w*e)
    tile = rg.integers(0, 4); u0 = .02+tile*.12; UV = np.array([(u0+.11*(j % 2), .275+.095*(j//2)/2) for j in range(6)]); g = rg.uniform(.75, 1.25)*(2.2 if rg.random() < .12 else 1)
    FD.add(pts, [(0, 2, 3, 1), (2, 4, 5, 3)], UV, "hair", "head", n=np.tile(n, (6, 1)), morph=dict(brow=np.tile(Dm[i]+n*.0007*min(1, np.linalg.norm(Dm[i])/.002), (6, 1))))
# ---------------------------------------------------------------- teeth: upper fixed, lower follows the jaw
tv = mh["tv"]; tf = mh["tf"]; tuv = mh["tuv"]; jaw = np.where((np.linalg.norm(mouth, axis=1) > 1e-4) & (body[:, 2] < 1.53) & (body[:, 1] < -.10))[0]; low = tv[:, 2] < np.median(tv[:, 2]); md = np.zeros_like(tv); dd, ii = cKDTree(body[jaw]).query(tv, k=12); md[low] = (mouth[jaw][ii].mean(1))[low]
FD.add(tv+np.array([0, .0022, 0]), tf.tolist(), [[(.625+u*.375, .625+v*.375) for u, v in q] for q in tuv], "eyes", "head", morph=dict(mouth=md))
if KK["beard"]:      # grown beard: short cards on the jaw, chin, cheeks and lip, moving with the mouth
    q = KK["beard"]; r = np.random.default_rng(17); bd = hl.beard(DP, 0)*(DP[:, 1] < -.02); w = np.clip(bd-.12, 0, 1); cand = r.choice(len(DP), min(q["n"]*12, int((w > 0).sum())), replace=False, p=w/w.sum()); rad = np.sqrt((w > 0).sum()/len(DP)*area_/q["n"])*.60; T = cKDTree(DP[cand]); alive = np.ones(len(cand), bool); pick = []; Mm = np.einsum('nk,nkj->nj', DB, mouth[DT])
    for a in range(len(cand)):
        if alive[a]: pick.append(cand[a]); alive[T.query_ball_point(DP[cand[a]], rad)] = False
        if len(pick) >= q["n"]: break
    for i in pick:
        p, n, z_ = DP[i], DN[i], DP[i, 2]; mou = np.exp(-(abs(p[0])/.026)**2)*sstep(1.538, 1.545, z_); ch = np.exp(-(p[0]/.030)**2)*sstep(1.530, 1.510, z_); L = r.uniform(*q["len"])*(.42+.58*sstep(.12, .6, bd[i]))*(1-.45*mou)*(1+.55*ch*(q["len"][1] > .016)); d = np.array([np.sign(p[0])*(.10+.9*mou), -.30-.35*ch, -1.]); d -= n*(d@n)*(.85 if q["len"][1] > .016 else 1); d /= np.linalg.norm(d); a = r.normal(0, .18+.55*q["curl"]*(q["len"][1] < .02)+.12*q["curl"]); sv = np.cross(n, d); d = d*np.cos(a)+sv*np.sin(a); sv = np.cross(n, d); hm = q["h"]*r.uniform(.6, 1.2)*(.45+.55*sstep(.15, .7, bd[i]))*(1-.4*mou); w_ = q["w"]*r.uniform(.8, 1.25); pts, nrm = [], []; tw = r.normal(0, .5)
        for tt, hh in ((0, -.0004), (.5, hm*.8), (1, hm*(1.05-.55*q["curl"]*(q["len"][1] < .02)))):
            o_ = p+d*L*tt+n*hh+(np.array([0, -.15, -1.])*L*.25*tt*tt if q["len"][1] > .016 else 0)
            for e in (-.5, .5): pts.append(o_+sv*w_*e*(1 if tt < .9 else .45)+n*tw*e*w_*tt); nv = n+sv*e*.5+d*.1; nrm.append(nv/np.linalg.norm(nv))
        gy = np.clip(q["grey"]+r.normal(0, .12)+(.25*ch if .1 < q["grey"] < .9 else 0), 0, 1); tile = 2+int(np.clip(np.floor(gy*3.6), 0, 3))+(4 if r.random() < .5 else 0); u0 = .004+tile*.0995+r.uniform(0, .039); UV = np.array([(u0+.056*(j % 2), .39+.60*(j//2)/2) for j in range(6)]); FD.add(pts, [(0, 2, 3, 1), (2, 4, 5, 3)], UV, "hair", "head", n=nrm, morph=dict(mouth=np.tile(Mm[i], (6, 1))))
    print("beard cards", len(pick))
if KK.get("moust"):      # a long moustache in the manner of the Gauls: from the middle of the lip outward, then hanging past the corners of the mouth
    q = KK["moust"]; r = np.random.default_rng(29); Mm = np.einsum('nk,nkj->nj', DB, mouth[DT]); m_ = (np.abs(DP[:, 0]) < .031) & (DP[:, 1] < -.10) & (DP[:, 2] > 1.5445+.10*np.abs(DP[:, 0])*0) & (DP[:, 2] < 1.5585-.20*np.maximum(np.abs(DP[:, 0])-.012, 0)); cand = r.choice(np.where(m_)[0], min(q["n"]*14, int(m_.sum())), replace=False); a_ = m_.sum()/len(DP)*area_; rad = np.sqrt(a_/q["n"])*.62; T = cKDTree(DP[cand]); alive = np.ones(len(cand), bool); pick = []
    for a in range(len(cand)):
        if alive[a]: pick.append(cand[a]); alive[T.query_ball_point(DP[cand[a]], rad)] = False
        if len(pick) >= q["n"]: break
    for i in pick:
        p, n = DP[i], DN[i]; sg = np.sign(p[0]) or 1.; ax_ = abs(p[0]); L = r.uniform(*q["len"])*(.62+.38*sstep(.002, .020, ax_)); a = r.normal(0, .12); hm = q["h"]*r.uniform(.5, 1.15); pts, nrm = [], []; w_ = q["w"]*r.uniform(.8, 1.2); o_ = p-n*.0004; d = np.array([sg*(.95-.45*sstep(.012, .028, ax_)), -.10, -.42+a-.55*sstep(.012, .028, ax_)]); d -= n*(d@n)*.9; d /= np.linalg.norm(d); N_ = 4
        for k_ in range(N_):
            u = k_/(N_-1); ins = (DP[TR.query(o_)[1]]); nn = DN[TR.query(o_)[1]]; hh = (o_-ins)@nn; want = hm*(1.15*np.sin(np.pi*min(u*.9+.12, 1))+.25)+(.0010 if u > 0 else -.0004); o_ = o_+nn*(want-hh)*(1 if k_ else 0); sv = np.cross(nn, d); sv /= np.linalg.norm(sv)
            for e in (-.5, .5): pts.append(o_+sv*w_*e*(1.1 if u < .7 else .55)); nv = nn+sv*e*.6; nrm.append(nv/np.linalg.norm(nv))
            d = d+np.array([-sg*.16, -.05, -.62])*(.55+.45*u); d /= np.linalg.norm(d); o_ = o_+d*L/(N_-1)
        tile = 2+r.integers(0, 3)+(4 if r.random() < .5 else 0); u0 = .004+tile*.0995+r.uniform(0, .039); UV = np.array([(u0+.056*(j % 2), .39+.60*(j//2)/(N_-1)) for j in range(2*N_)]); FD.add(pts, [(2*j, 2*j+2, 2*j+3, 2*j+1) for j in range(N_-1)], UV, "hair", "head", n=nrm, morph=dict(mouth=np.tile(Mm[i], (2*N_, 1))*np.repeat(np.linspace(1, .55, N_), 2)[:, None]))
    print("moustache cards", len(pick))
B.done("eyeballs"); FD.done("face_detail", NAMES)
# ---------------------------------------------------------------- hair cards
H = Build(); ed = hl.edge(DP); az = np.abs(hl.azimuth(DP)); ear = (np.abs(DP[:, 0]) > .0705) & (DP[:, 2] < 1.617) & (DP[:, 1] > -.062) & (DP[:, 1] < -.022); ok = (ed > .0008) & ~ear & (DP[:, 2] > 1.53); FL = hl.flow(DP, DN)
def cards(n, rng_len, width, hmax, lo, hi, seed, bias=None):
    r = np.random.default_rng(seed); w = ok*(ed > lo)*(ed < hi)*(1.0 if hi < 1 else .22+.78*sstep(lo, lo+.013, ed)); w = w if bias is None else w*bias; pick = []; cand = r.choice(len(DP), min(n*14, int((w > 0).sum())), replace=False, p=w/w.sum()); rad = np.sqrt((w > 0).sum()/len(DP)*area_/n)*.62; T = cKDTree(DP[cand]); alive = np.ones(len(cand), bool)      # poisson-disc spacing
    for a in range(len(cand)):
        if alive[a]: pick.append(cand[a]); alive[T.query_ball_point(DP[cand[a]], rad)] = False
        if len(pick) >= n: break
    for i in pick:
        p, nn, d = DP[i], DN[i], FL[i]; zz = p[2]; top = sstep(1.640, 1.685, zz); nape = sstep(1.60, 1.55, zz)*sstep(0, .03, p[1]); sideb = sstep(1.625, 1.60, zz)*(p[1] < -.03); L = r.uniform(*rng_len)*(.52+.48*top)*(1-.35*nape)*(1-.50*sideb); L *= (.55+.45*sstep(.0, .012, ed[i]))*KK["length"]; a = r.normal(0, .20+.75*KK["curl"]); sv = np.cross(nn, d); d = d*np.cos(a)+sv*np.sin(a); sv = np.cross(nn, d); W_ = width*r.uniform(.8, 1.2)*(.8+.2*top); hm = hmax*KK["volume"]*(.42+.58*top)*(1-.52*top)*(1-.3*nape)*r.uniform(.65, 1.2)*(.4+.6*sstep(0, .012, ed[i]))
        pts, nrm = [], []; q = p-d*L*.10; tw = r.normal(0, .22)
        for tt, hh in ((0, -.0004), (.5, hm), (1, hm*(.62-.30*top)*(1-.5*KK["curl"]))):
            j = TR.query(q)[1]; pn = DN[j]; base = DP[j]; dd_ = d-pn*(d@pn); dd_ /= np.linalg.norm(dd_); s2 = np.cross(pn, dd_); w2 = W_*(1 if tt < .9 else .36); b_ = base+pn*hh
            for e in (-.5, .5): pts.append(b_+s2*w2*e+pn*(tw*(1-.6*top)*e*w2*(.3+tt))); nv = pn*1.0+s2*e*.45+dd_*.10; nrm.append(nv/np.linalg.norm(nv))
            q = base+dd_*L*.5; d = dd_
        tile = -1; fl = r.random() < .5; 
        gy = np.clip(  KK["gy"][0]+KK["gy"][1]*sstep(1.672, 1.605, zz)*sstep(150, 95, az[i])+KK["gy"][2]*sstep(1.66, 1.58, zz)+.05*r.normal(), 0, 1); tone = r.uniform(.88, 1.12); dep = .80+.35*np.clip(hm/hmax, 0, 1.2); edge_ = hi < 1 or ed[i] < .009; tile = (0 if r.random() > gy*1.6 else 1) if edge_ else 2+int(np.clip(np.floor(gy*5.2+r.uniform(-.5, .5)), 0, 3))*1+(4 if r.random() < .5 else 0); u0 = .004+tile*.0995; u0, u1 = (u0, u0+.095) if edge_ and hi < 1 else (lambda o: (u0+o, u0+o+.056))(r.uniform(0, .039)); u0, u1 = (u1, u0) if fl else (u0, u1); UV = np.array([(u0 if j % 2 == 0 else u1, .39+.60*(j//2)/2) for j in range(6)]); cc = np.array([.250, .170, .110])*tone*dep*(1-gy)+np.array([.66, .62, .56])*tone*gy*.80; cc = np.r_[np.clip(cc, 0, 1), 1]
        H.add(pts, [(0, 2, 3, 1), (2, 4, 5, 3)], UV, "hair", "head", n=nrm, c=np.ones((6, 4)))
    return len(pick)
KC = KK["cards"]; thin = None if not KK["thin"] else 1-KK["thin"]*sstep(1.660, 1.690, DP[:, 2])*sstep(.075, .03, DP[:, 1]); tn_ = 1 if thin is None else thin
if KK["hair"] == "short": print("cards", cards(int(1250*KC), (.019, .028), .0064, .0028, .003, 9, 1, thin), cards(int(1500*KC), (.021, .032), .0060, .0050, .004, 9, 2, thin), cards(int(740*KC), (.018, .030), .0050, .0072, .008, 9, 3, (1+2*sstep(1.66, 1.69, DP[:, 2]))*tn_), cards(int(1000*KC), (.008, .017), .0060, .0024, .0008, .0085, 4)); H.done("hair")
# ---------------------------------------------------------------- hair sheet 2048, drawn at 3x, strands 0.05-0.09 mm wide. Ten tiles: 0-1 sparse for the hairline (dark, grey), 2-5 and 6-9 dense from dark brown to grey
Q = 3; N = 2048; cov = Image.new("L", (N*Q, N*Q), 0); tint = Image.new("RGB", (N*Q, N*Q), 0); dc, dt = ImageDraw.Draw(cov), ImageDraw.Draw(tint); r = np.random.default_rng(9); to8 = lambda c: tuple(int(v) for v in np.clip(srgb(np.asarray(c)), 0, 1)*255); DK, GR = np.array(KK["dk"]), np.array(KK["gr"])
def strand(P, w0, w1, col, soft=1.):
    n = len(P)-1
    for a in range(n): u = a/n; w = max(1, int(round((w0+(w1-w0)*u**1.5)*Q))); q = [tuple(P[a]*Q), tuple(P[a+1]*Q)]; dc.line(q, fill=int(255*(1-(1-soft)*u)), width=w); dt.line(q, fill=to8(np.asarray(col)*(.88+.20*u)), width=w)
for tile in range(10):
    x0 = (.004+tile*.0995)*N; w = .095*N; sp = tile < 2; n = 26 if sp else 74; cl = r.uniform(.08, .92, 7)*w; grey = (.10, .75)[tile] if sp else (.10, .24, .46, .74)[(tile-2) % 4]
    for q in range(n):
        a = r.uniform(.03, .97)*w; tc = cl[np.argmin(np.abs(cl-a+r.normal(0, w*.08, 7)))]; st = r.beta(1.1, 2.2)*.42; L = min(1, max(st+.3, r.uniform(.45, 1.0) if sp or q % 3 == 0 else r.uniform(.50, 1.0))); tt = np.linspace(st, L, 18); tq = (tt-st)/(L-st); xs = np.clip(x0+a+(tc-a)*r.uniform(0, .42)*tq**1.4+r.normal(0, w*.05)*tq+r.normal(0, w*.045)*np.sin(np.pi*tq)+KK["curl"]*w*.13*np.sin(tq*7.5+tile+1.3*np.floor(a/w*3))*tq**.5, x0+3, x0+w-3); col = GR*r.uniform(.6, 1.15) if r.random() < grey else DK*r.uniform(.7, 1.5); strand(np.stack([xs, (1-(.39+.60*tt))*N], 1), r.uniform(1.5, 2.3)*(.85 if sp else 1), .45, col, .42)
for q in range(110):      # upper lashes
    a = (q+.5)/110; x = (.02+.96*a+r.normal(0, .003))*N; L = r.uniform(.6, 1.0); tt = np.linspace(0, 1, 8); cx = (round(a*17)/17-a)*N*.45; strand(np.stack([x+cx*tt**1.5+(a-.4)*28*tt, (1-(.045+.12*L*tt))*N], 1), 3.6, .7, DK*.5)
for q in range(56):
    a = (q+.5)/56; x = (.02+.96*a+r.normal(0, .005))*N; L = r.uniform(.45, 1.0); tt = np.linspace(0, 1, 6); strand(np.stack([x+(a-.4)*32*tt+r.normal(0, 10)*tt, (1-(.175+.07*L*tt))*N], 1), 2.2, .6, DK*.7, .6)
for tile in range(4):       # brow tufts
    x0 = (.02+tile*.12)*N; w = .11*N
    for q in range(9): a = r.uniform(.06, .94)*w; st = r.uniform(0, .38); L = r.uniform(.62, 1); tt = np.linspace(st, L, 12); tq = (tt-st)/(L-st); strand(np.stack([x0+np.clip(a+(w*.5-a)*.25*tq+r.normal(0, w*.07)*tq**2, 3, w-3), (1-(.275+.095*tt))*N], 1), 2.6, .5, GR*.6 if r.random() < .14 else DK*r.uniform(1.0, 1.7), .5)
a = np.asarray(cov.resize((N, N), Image.LANCZOS)).astype(float)/255; ti = np.asarray(tint.resize((N, N), Image.BOX)).astype(float)/255; from scipy.ndimage import distance_transform_edt
c1 = np.asarray(cov.resize((N, N), Image.BOX)).astype(float)[..., None]/255; full = np.asarray(cov) > 0; cnt = np.asarray(Image.fromarray((full*255).astype(np.uint8)).resize((N, N), Image.BOX)).astype(float)[..., None]/255; tv_ = np.where(cnt > .05, ti/np.maximum(cnt, .05), 0); i = distance_transform_edt(cnt[..., 0] < .3, return_distances=False, return_indices=True); tv_ = tv_[i[0], i[1]]; av = tv_[a > .6].mean(0); k_ = np.clip(a*1.5, 0, 1)[..., None]; tv_ = tv_*k_+av*(1-k_); im = np.dstack([np.clip(tv_, 0, 1), np.clip(a*1.2, 0, 1)]); Image.fromarray((im*255+.5).astype(np.uint8)).save(os.path.join(TEXD, "hair_color.png"))
# eye shadow gradient 64x64 rgba: u .25 upper lid, .75 lower lid
g = np.linspace(1, 0, 64)[:, None]; u = np.linspace(0, 1, 64)[None]; al = np.where(u < .5, .80, .42)*(g**1.7); al = al[::1]; sh = np.zeros((64, 64, 4)); sh[..., :3] = np.array([.16, .075, .055]); sh[..., 3] = al; Image.fromarray((sh*255+.5).astype(np.uint8)).save(os.path.join(TEXD, "eye_shadow.png"))
