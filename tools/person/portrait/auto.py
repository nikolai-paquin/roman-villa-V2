"""First guess for the marks of a portrait sheet (front and side in one picture): lids, iris, the line between the lips, the red of the lips, from the Mac's own finder, drawn to the edges that are really in the picture.
python3 auto.py <name> … -> writes into marks.json what is not there yet (or everything that was a guess before); python3 auto.py show <out.png> <name> … -> a sheet to look at: each row one person, both eyes, mouth, and the side view with its outline."""
from lib import *; from curves import smooth; from PIL import ImageDraw; from scipy.ndimage import gaussian_filter as blur, gaussian_filter1d as blur1, label, binary_fill_holes, binary_opening, binary_dilation
DR = WORK+'/sheets'; CACHE = WORK+'/found'
def halves(name): im = Image.open(f'{DR}/{name}.png').convert('RGB'); w, h = im.size; return im.crop((0, 0, w//2, h)), im.crop((w//2, 0, w, h))
def found(name):
    """what the finder sees in both halves, kept"""
    os.makedirs(CACHE, exist_ok=True); f = f'{CACHE}/{name}.json'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(f'{DR}/{name}.png'):
        o = []
        for k, q in enumerate(halves(name)): t = f'{CACHE}/{name}-{k}.png'; q.save(t); j = json.loads(subprocess.run([WORK+'/bin/marks', t], capture_output=True, text=True).stdout); os.remove(t); o.append(j.get('parts', {}))
        json.dump(o, open(f, 'w'))
    return [{k: np.array(v) for k, v in p.items()} for p in json.load(open(f))]
def path(cost, step=1, stiff=.6):
    """the cheapest way from left to right through a picture of costs"""
    h, w = cost.shape; D = cost.copy(); B = np.zeros((h, w), int); y = np.arange(h)
    for x in range(1, w):
        best = np.full(h, 1e9)
        for d in range(-step, step+1): q = np.full(h, 1e9); a = slice(max(0, d), h+min(0, d)); b = slice(max(0, -d), h+min(0, -d)); q[a] = D[b, x-1]+stiff*abs(d); m = q < best; best[m] = q[m]; B[m, x] = y[m]-d
        D[:, x] += best
    r = np.zeros(w, int); r[-1] = np.argmin(D[:, -1])
    for x in range(w-1, 0, -1): r[x-1] = B[r[x], x]
    return r
def straight(a, ctr, along, up, L, H, n=(121, 81)):
    """a piece of the picture turned level: L wide, H high (both half sizes), along: which way is right"""
    u, v = np.meshgrid(np.linspace(-L, L, n[0]), np.linspace(-H, H, n[1])); P = ctr+u[..., None]*along+v[..., None]*up; return sample(a, P[..., 0].ravel()+.5, P[..., 1].ravel()+.5).reshape(n[1], n[0], -1), P
def near(a, p, far=1.4):
    """only the part of the picture around these points, and where it begins"""
    lo, hi = p.min(0), p.max(0); r = (hi-lo).max()*far; o = np.maximum(np.floor((lo+hi)/2-r), 0).astype(int); return a[o[1]:int((lo+hi)[1]/2+r), o[0]:int((lo+hi)[0]/2+r)], o
def calm(xs, y, L, deg=5):
    """a lid is a simple curve: what jumps out of it (a mirrored lamp, a lash) is left out"""
    m = np.abs(xs) < .9*L; X = np.stack([(xs/L)**i for i in range(deg)], 1); w = m*1.
    for _ in range(12): c = np.linalg.solve(X.T@(X*w[:, None])+np.eye(deg)*1e-3, X.T@(w*y)); w = m/(1+((y-X@c)/(.025*L))**2)
    return X@c
def eye(a, pts, pup, ip):
    """pts: the finder's six points. The upper rim is the lower edge of the dark line of the lashes, the lower one is where white or iris turn into skin"""
    c0, c1 = pts[np.argmin(pts[:, 0])], pts[np.argmax(pts[:, 0])]; mid = (c0+c1)/2; al = (c1-c0)/np.linalg.norm(c1-c0); dn = np.array([-al[1], al[0]]); L = np.linalg.norm(c1-c0)/2; H = L*.95; n = (181, 143); img, P = straight(a, mid, al, dn, L*1.12, H, n); lum = blur(img@np.array([.3, .6, .1]), 1.); k = 2*H/(n[1]-1); xs = np.linspace(-L*1.12, L*1.12, n[0]); ys = np.linspace(-H, H, n[1])
    q = (pts-mid)@np.stack([al, dn], 1); up = q[q[:, 1] < -.02*L]; lo = q[q[:, 1] > .02*L]; bow = lambda s, d: d*(1-np.clip(np.abs(s/L), 0, 1)**2.2); hu = -np.min(up[:, 1]) if len(up) else L*.35; hl = np.max(lo[:, 1]) if len(lo) else L*.25; G = np.gradient(lum, k, axis=0); g0 = np.percentile(np.abs(G), 97)+1e-6; Y = ys[:, None]
    gu = -bow(xs, hu)-.06*L; cu = 1.2*np.clip(1+G/g0, 0, 2)+((Y-gu)/(.16*L))**2; pu = blur1(ys[path(cu, 2, .25)], 3)      # skin above, dark lashes below
    warm = blur(np.log(np.clip(img[..., 0], 1e-3, 1)/np.clip(img[..., 2], 1e-3, 1)), 1.5); W = np.gradient(warm, k, axis=0); w0 = np.percentile(np.abs(W), 97)+1e-6; gl = bow(xs, hl); cl = np.clip(1-W/w0, 0, 2)+.45*np.clip(1-G/g0*np.where(np.abs(xs) < .45*L, 1, -.2), 0, 2)+((Y-gl)/(.14*L))**2; pl = blur1(ys[path(cl, 2, .25)], 3)
    pu, pl = calm(xs, pu, L), calm(xs, pl, L); pu = np.minimum(pu+.13*L, pl-.02*L); s = np.r_[-1, -.9, -.75, -.55, -.35, -.15, 0, .15, .35, .55, .75, .9, 1]*L; U, D = np.interp(s, xs, pu), np.interp(s, xs, pl); end = sstep(1, .8, np.abs(s)/L); U, D = U*end, D*end; back = lambda y: (mid+s[:, None]*al+y[:, None]*dn)
    # iris: the circle whose rim steps up most from dark to light, where the lids leave it free
    sm = blur(a@np.array([.3, .6, .1]), 1.2); best = (-9,); c = pup[0]; at = lambda p: sm[np.clip(p[..., 1], 0, sm.shape[0]-1).astype(int), np.clip(p[..., 0], 0, sm.shape[1]-1).astype(int)]; th = np.radians(np.r_[np.arange(-38, 60, 4), np.arange(120, 219, 4)]); e = np.stack([np.cos(th), np.sin(th)], 1); dx, dy = (g.ravel() for g in np.meshgrid(np.arange(-.16*L, .161*L, .7), np.arange(-.14*L, .141*L, .7))); C = c+al*dx[:, None]+dn*dy[:, None]
    lm = np.log(np.maximum(sm, .01)); fan = np.linspace(0, 2*np.pi, 48, endpoint=False); fe = np.stack([np.cos(fan), np.sin(fan)], 1)
    for r in np.arange(.088, .1001, .003)*ip:
        p1, p0 = C[:, None]+e*(r+1.6), C[:, None]+e*(r-1.6); rel = (p1-mid)@np.stack([al, dn], 1); ring = lambda q: (lambda p, z: (lambda f, v: ((v*f).sum(1), f.sum(1)))((z[..., 1] > np.interp(z[..., 0], s, U)+2) & (z[..., 1] < np.interp(z[..., 0], s, D)-2) & (np.abs(z[..., 0]) < .92*L), lm[np.clip(p[..., 1], 0, sm.shape[0]-1).astype(int), np.clip(p[..., 0], 0, sm.shape[1]-1).astype(int)]))(C[:, None]+fe*r*q, (C[:, None]+fe*r*q-mid)@np.stack([al, dn], 1)); inn, out = [ring(q) for q in (.35, .55, .72, .86)], [ring(q) for q in (1.14, 1.27, 1.4)]; tone = lambda z: sum(q[0] for q in z)/np.maximum(sum(q[1] for q in z), 1); disc = np.where(sum(q[1] for q in out) > 14, np.clip(tone(out)-tone(inn), 0, 2.), 0); free = (rel[..., 1] > np.interp(rel[..., 0], s, U)+1.5) & (rel[..., 1] < np.interp(rel[..., 0], s, D)-1.5) & (np.abs(rel[..., 0]) < L); m = free.sum(1); v = (np.clip(at(p1)-at(p0), 0, .12)*free).sum(1)/np.maximum(m, 1)+.055*disc-.10*((dx/L)**2+.5*(dy/L)**2)-.5*abs(r/ip-.094); v[m < 9] = -9; i = int(np.argmax(v))
        if v[i] > best[0]: best = (v[i], *C[i], r)
    if len(best) > 1:      # the lower lid lies at the lower rim of the iris, never across it
        q = (np.array(best[1:3])-mid)@np.stack([al, dn], 1); D = D+max(0, q[1]+.90*best[3]-np.interp(q[0], s, D))*(1-np.abs(s/L)**2.2)
    return back(U), back(D), best[1:] if len(best) > 1 else (*c, .43*L)
def mouth(a, lips, inner):
    """the dark line between the lips, and the outlines of the red"""
    c0, c1 = lips[np.argmin(lips[:, 0])], lips[np.argmax(lips[:, 0])]; mid = (c0+c1)/2; al = (c1-c0)/np.linalg.norm(c1-c0); dn = np.array([-al[1], al[0]]); L = np.linalg.norm(c1-c0)/2; H = L*.5; n = (241, 121); img, P = straight(a, mid, al, dn, L*1.1, H, n); xs, ys = np.linspace(-L*1.1, L*1.1, n[0]), np.linspace(-H, H, n[1]); lum = blur(np.log(np.clip(img@np.array([.3, .6, .1]), .004, 1)), 1.); q = (inner-mid)@np.stack([al, dn], 1); o = np.argsort(q[:, 0]); gy = np.interp(xs, np.r_[-L, q[o, 0], L], np.r_[0, q[o, 1], 0]); d = lum-blur(lum, (9, 3)); cost = 1+d/(np.percentile(np.abs(d), 98)+1e-6)+((ys[:, None]-gy)/(.13*L))**2; pm = blur1(ys[path(cost, 2, .35)], 4)
    s = np.r_[-1, -.92, -.8, -.6, -.4, -.2, 0, .2, .4, .6, .8, .92, 1]*L; S = np.interp(s, xs, pm); back = lambda s, y: mid+s[:, None]*al+y[:, None]*dn; r = (lips-mid)@np.stack([al, dn], 1); m = np.interp(r[:, 0], s, S); u, l = r[(r[:, 1] < m-.02*L)], r[(r[:, 1] > m+.02*L)]; u, l = u[np.argsort(u[:, 0])], l[np.argsort(l[:, 0])]
    red = blur(np.log(np.clip(img[..., 0], .004, 1)/np.clip(img[..., 1], .004, 1)), 1.6); R = np.gradient(red, 2*H/(n[1]-1), axis=0); r0 = np.percentile(np.abs(R), 97)+1e-6
    def edge(g, sg): y0 = np.interp(xs, np.r_[-L, g[:, 0], L], np.r_[0, g[:, 1], 0]); p = blur1(ys[path(np.clip(1-sg*R/r0, 0, 2)*.7+((ys[:, None]-y0)/(.09*L))**2, 2, .3)], 4); t = np.r_[-.93, -.8, -.6, -.4, -.2, -.08, 0, .08, .2, .4, .6, .8, .93]*L; return back(t, np.interp(t, xs, p))
    return back(s, S), edge(u, 1), edge(l, -1)
EAR = [(425, 571), (350, 660), (495, 853), (500, 710)]      # the steward's: top, rear, lobe, the little flap before the hole
def ear(name):
    """finds the ear of the steward's side view again in another one, larger or smaller and tilted a little"""
    from scipy.signal import fftconvolve; from scipy.ndimage import affine_transform
    def look(im): a = np.asarray(im.resize((im.width//4, im.height//4), Image.BOX)).astype(float)/255; l = np.log(np.maximum(a@np.array([.3, .6, .1]), .06)); return blur(l, .7)-blur(l, 9)
    T = look(halves('steward')[1]); I = look(halves(name)[1]); e = np.array(EAR)/4.; c = np.array([440, 714])/4.; best = (-9,); yy, xx = np.mgrid[-46:47, -36:37]
    for k in np.arange(.70, 1.31, .05):
        for r in np.radians(np.arange(-16, 17, 4)):
            R = np.array([[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]])/k; q = np.stack([xx, yy], -1)@R.T; w = (((q[..., 0])/22)**2+((q[..., 1])/40)**2 < 1)*1.; t = sample(T, (q[..., 0]+c[0]).ravel()+.5, (q[..., 1]+c[1]).ravel()+.5).reshape(w.shape); t = (t-(t*w).sum()/w.sum())*w; W = w[::-1, ::-1]; m = fftconvolve(I, W, 'same')/w.sum(); v = fftconvolve(I*I, W, 'same')/w.sum()-m*m; n = fftconvolve(I, t[::-1, ::-1], 'same')/w.sum()/np.sqrt(np.maximum(v, 1e-4)*(t*t).sum()/w.sum()); n[:80] = -1; n[:, :30] = -1; n[:, 190:] = -1; y, x = np.unravel_index(np.argmax(n), n.shape)
            if n[y, x] > best[0]: best = (n[y, x], x, y, k, r)
    n, x, y, k, r = best; Q = np.array([[np.cos(r), -np.sin(r)], [np.sin(r), np.cos(r)]])*k; return ((e-c)@Q.T+[x, y])*4, n
def marks(name, had={}):
    A = np.asarray(halves(name)[0]).astype(float)/255; F, _ = found(name); r = lambda p: np.round(p, 1).tolist(); o = {}
    for sd, k in (('R', 'L'), ('L', 'R')): c, z = near(A, F['eye'+k]); u, l, i = eye(c, F['eye'+k]-z, F['pupil'+k]-z, np.linalg.norm(F['pupilL'][0]-F['pupilR'][0])); o['up'+sd], o['lo'+sd], o['iris'+sd] = r(u+z), r(l+z), r(np.array(i)+[*z, 0])
    q = (o['irisR'][2]+o['irisL'][2])/2; o['irisR'][2] = o['irisL'][2] = round(q, 1); c, z = near(A, F['lips']); s, u, l = mouth(c, F['lips']-z, F['inner']-z); o['seam'], o['lipU'], o['lipD'] = r(s+z), r(u+z), r(l+z); 
    if 'ear' in had: o['ear'] = had['ear']
    else: e, sure = ear(name); o['ear'] = r(e); print('  ear found %.2f' % sure)
    return o
def garment(a, m, jaw):
    """which part of the person (m) is the grey-brown garment: joined to the lower rim, lighter than black hair"""
    s = blur(a, (2.5, 2.5, 0)); s = np.where(s <= .04045, s/12.92, ((s+.055)/1.055)**2.4); g = m & (s[..., 0] < 1.5*s[..., 2]) & (s@np.array([.3, .6, .1]) > .022) & (np.arange(a.shape[0])[:, None] > jaw); g = binary_opening(g, iterations=3); l, _ = label(g); q = np.unique(l[-6:]); return np.isin(l, q[q > 0]) & g
def solid(im):
    """which part of a half is person and not the grey behind it: that grey is a soft slope of light, fitted to the rim of the picture and then to all that lies close to it"""
    a = np.asarray(im).astype(float)/255; h, w = a.shape[:2]; k = 8; q = a[:h//k*k, :w//k*k].reshape(h//k, k, w//k, k, 3).mean((1, 3)); y, x = np.mgrid[0:h//k, 0:w//k]; X = lambda x, y: np.stack([np.ones(np.shape(x)), x, y, x*x, x*y, y*y, x*x*x, y*y*y], -1); x, y = x/(w//k)*2-1, y/(h//k)*2-1; G = X(x, y); m = (y < -.9) | ((np.abs(x) > .93) & (y < .0))
    for i in range(44): co = np.zeros((8, 3)); t = 3 if i < 14 else 8; co[:t] = np.linalg.lstsq(G[m][:, :t], q[m], rcond=None)[0]; d = np.abs(q-G@co).max(2); grow = binary_dilation(m, iterations=3) & (d < (.06 if i < 14 else .035)); m = grow | ((y < -.93) & (d < .06)); m = m if m.sum() > 400 else (y < -.9)
    yy, xx = np.mgrid[0:h, 0:w]; bg = X((xx+.5)/w*2-1, (yy+.5)/h*2-1)@co; d = np.abs(blur(a, (.8, .8, 0))-bg).max(2); m = d > .055; m = binary_fill_holes(binary_opening(m, iterations=3)); l, n = label(m); m = l == 1+np.argmax(np.bincount(l.ravel())[1:]); g = garment(a, m, h*.62); under = np.cumsum(binary_opening(g, iterations=5), axis=0) > 6; return binary_fill_holes(m | under)      # (below cloth there is only cloth, also where it is as grey as the wall)
def show(out, names, W=430):
    J = json.load(open(HERE+'/marks.json')); rows = []
    for n in names:
        a, b = halves(n); F, G = found(n); o = J[n]; cells = []
        for keys, lines, c in ((['eyeL'], ['upR', 'loR', 'irisR'], .30), (['eyeR'], ['upL', 'loL', 'irisL'], .30), (['lips'], ['seam', 'lipU', 'lipD'], .22)):
            p = np.concatenate([F[k] for k in keys]); lo, hi = p.min(0), p.max(0); m = (lo+hi)/2; r = (hi[0]-lo[0])*(.5+c); H = int(W*.62); k = W/(2*r); q = a.crop((m[0]-r, m[1]-r*.62, m[0]+r, m[1]+r*.62)).resize((W, H), Image.LANCZOS); q = Image.fromarray(((np.asarray(q)/255.)**.8*255).astype(np.uint8)); d = ImageDraw.Draw(q); f = lambda x, y: ((x-m[0]+r)*k, (y-m[1]+r*.62)*k)
            for i in range(int((m[0]-r)//20+1)*20, int(m[0]+r), 20): x = f(i, 0)[0]; d.line((x, 0, x, 5 if i % 100 else 12), fill=(255, 255, 0)); (i % 40 == 0) and d.text((x+2, 0), str(i), fill=(255, 255, 0))
            for i in range(int((m[1]-r*.62)//20+1)*20, int(m[1]+r*.62), 20): y = f(0, i)[1]; d.line((0, y, 5, y), fill=(255, 255, 0)); d.text((7, y-6), str(i), fill=(255, 255, 0))
            for l in lines:
                if l[:4] == 'iris': x, y, R = o[l]; d.ellipse((*f(x-R, y-R), *f(x+R, y+R)), outline=(255, 230, 0))
                else: d.line([f(*t) for t in smooth(o[l], 80)], fill=(0, 255, 0) if l not in ('lipU', 'lipD') else (0, 200, 255))
            d.text((W-70, H-14), n, fill=(255, 255, 255)); cells.append(q)
        s = solid(b); H = cells[0].height; hh = b.height; q = b.resize((H*b.width//hh, H)); d = ImageDraw.Draw(q); e = s ^ np.roll(s, 1, 1); y, x = np.where(e[::4]); [d.point((u*H/hh, v*4*H/hh), fill=(255, 0, 0)) for u, v in zip(x, y)]
        for k, p in G.items(): [d.point((u*H/hh, v*H/hh), fill=(0, 255, 0)) for u, v in p]
        if 'ear' in o: [d.ellipse((u*H/hh-2, v*H/hh-2, u*H/hh+2, v*H/hh+2), outline=(255, 255, 0)) for u, v in o['ear']]
        cells.append(q); row = Image.new('RGB', (sum(c.width for c in cells), H)); x = 0
        for c in cells: row.paste(c, (x, 0)); x += c.width
        rows.append(row)
    o = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows))); y = 0
    for r in rows: o.paste(r, (0, y)); y += r.height
    o.save(out); print(o.size)
if __name__ == '__main__':
    if sys.argv[1] == 'show': show(sys.argv[2], sys.argv[3:]); sys.exit()
    J = json.load(open(HERE+'/marks.json'))
    from multiprocessing import Pool
    with Pool(4) as pool: got = pool.starmap(marks, [(n, J.get(n, {})) for n in sys.argv[1:]])
    for n, new in zip(sys.argv[1:], got): old = J.get(n, {}); keep = set(old.get('own', [])); J[n] = {**{k: v for k, v in old.items() if k not in new or k in keep}, **{k: v for k, v in new.items() if k not in keep}}; print(n, 'iris', J[n]['irisR'], J[n]['irisL'])
    json.dump(J, open(HERE+'/marks.json', 'w'))
