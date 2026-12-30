"""Step 3b. Coats and opened wings. The cock's or drake's skin is recoloured for the hen birds and the other songbirds, and doves and songbirds get a pair of wings spread for flight,
feather by feather, with their own strip of the picture. python3 -I tools/animals/coats.py goose duck peacock dove thrush
Reads <kind>_src_<i>.png (the maker's pictures) and <kind>_skin.npz; writes <kind>_0.png (and _0b, _0c), _1, _2, <kind>_wing_<near|mid|far>.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from beast import *; from rig import RIG
from PIL import Image, ImageDraw, ImageFilter; from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates; import shutil
STRIP = .2; SIZE = dict(goose=1024, duck=1024, peacock=1536, dove=1280, thrush=1024)      # the share of the picture kept for the wings
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255
def places(v, f, uv, size):
    """for every point of the picture, where on the animal it lies"""
    out = np.zeros((size, size, 3), np.float32); has = np.zeros((size, size), bool); r = np.random.default_rng(1); T = v[f]
    e1, e2 = uv[:, 1]-uv[:, 0], uv[:, 2]-uv[:, 0]; a = np.abs(e1[:, 0]*e2[:, 1]-e1[:, 1]*e2[:, 0])*size*size/2; n = np.clip((a*2).astype(int), 4, 200); i = np.repeat(np.arange(len(f)), n); b = r.random((len(i), 2)); m = b.sum(1) > 1; b[m] = 1-b[m]; w = np.c_[1-b.sum(1), b]
    q = np.einsum("nk,nkc->nc", w, uv[i]); p = np.einsum("nk,nkc->nc", w, T[i]); X = np.clip((q[:, 0]*size).astype(int), 0, size-1); Y = np.clip(((1-q[:, 1])*size).astype(int), 0, size-1); out[Y, X] = p; has[Y, X] = True
    _, ix = distance_transform_edt(~has, return_indices=True); return out[ix[0], ix[1]]
def noise(p, cell, seed):
    """soft noise in space, about -1..1"""
    r = np.random.default_rng(seed); g = r.normal(size=(24, 24, 24)); q = (p/np.asarray(cell)) % 24; return map_coordinates(g, q.reshape(-1, 3).T, order=1, mode="grid-wrap").reshape(p.shape[:-1])
def scales(p, cell, seed):
    """feathers lying like tiles: the distance to the edge of the nearest one, 0 at the edge, 1 at its shaft, and a chance number for each"""
    r = np.random.default_rng(seed); cx, cz = cell; a = p[..., 0]/cx; b = p[..., 1]/cz; row = np.floor(a); best = np.zeros(a.shape); lot = np.zeros(a.shape); t = r.random(4096)
    for d in (1, 0):      # tiles nearer the head lie over those behind
        R = row+d; c = np.floor(b-.5*(R % 2)); u = a-R; w = (b-.5*(R % 2))-c-.5; e = 1-np.hypot(w*2*.95, np.clip(-u, 0, None)/1.25); m = (e > 0) & (u < .15); best = np.where(m, e, best); lot = np.where(m, t[((R*131+c*17) % 4096).astype(int)], lot)
    return np.clip(best, 0, 1), lot
def lay(base, detail, k=1.): return np.clip(base*np.clip(1+(detail[..., None]-1)*k, .35, 1.9), 0, 1)
def grain(img, s=14):
    L = img@np.array([.3, .59, .11]); return (L+.03)/(gaussian_filter(L, s)+.03)
S01 = lambda a, b, x: sstep(a, b, x)[..., None]
def drake_to_hen(img, P):
    d = grain(img); x, y, z = P[..., 0], P[..., 1], P[..., 2]; belly = S01(.16, .10, y); hue = img.max(-1)-img.min(-1); orange = (img[..., 0] > .45) & (img[..., 0]-img[..., 2] > .28) & (y < .115); arc = np.stack([x, np.where(y > .2, np.abs(z)+(.2-y)*.0, .10-(y-.2))], -1)
    ring = (np.abs(y-.334-(x-.09)*.05) < .017) & (x > .02); d = np.where(ring, 1+.15*(d-1), d); wob = np.stack([noise(P, (.012, .012, .012), 21), noise(P, (.012, .012, .012), 22)], -1)*.0035; q2 = np.stack([x, np.arctan2(z, y-.17)*.09], -1)+wob; small = S01(.05, .09, x); e1, lot1 = scales(q2, (.021, .016), 3); e2, lot2 = scales(q2, (.012, .010), 4); e = e1*(1-small[..., 0])+e2*small[..., 0]; lot = lot1*(1-small[..., 0])+lot2*small[..., 0]
    dark, pale, mid = hexc("#5a432f"), hexc("#a98a62"), hexc("#7d6243"); rough = noise(P, (.009, .0015, .0015), 23)[..., None]; t = e[..., None]+.05*rough; c = pale*(.88+.2*lot[..., None])+(dark*(.85+.3*lot[..., None])-pale)*sstep(.18, .52, t)*.85; c = c+(mid-c)*sstep(.75, 1, t)*.6; c = c*(1+.05*rough); c = c*(1-.45*belly)+pale*1.05*.45*belly
    fine = np.clip(noise(P, (.007, .0022, .0022), 5)*.5+.5, 0, 1)[..., None]; head = S01(.315, .335, y); h = hexc("#a98a62")*(.72+.5*fine); crown = S01(.418, .432, y); stripe = S01(.0085, .003, np.abs(y-.418+(x-.10)*.10))*S01(.02, .03, x); h = h*(1-.6*np.maximum(crown, stripe)); c = c*(1-head)+h*head
    wing = S01(.0, .02, y-(.205+(x+.05)*.30))*(1-head); w = hexc("#6d543b")*(.75+.5*np.clip(noise(P, (.02, .003, .003), 9)*.5+.5, 0, 1)[..., None]); c = c*(1-.35*wing)+w*.35*wing; c = lay(c, d, .8)
    bill = S01(.132, .142, x-(y-.40)*.4)*(y > .36)[..., None]*S01(.03, .024, np.abs(z)); L = img@np.array([.3, .59, .11]); c = c*(1-bill)+lay(np.broadcast_to(hexc("#a8713a"), c.shape)*(1-.5*S01(.40, .425, y)), d)*bill
    eye = np.hypot(np.hypot(x-.125, y-.43), (np.abs(z)-.03)*.5)[..., None] < .011; blue = ((img[..., 2] > img[..., 0]*1.12) & (y < .235) & (y > .15) & (x < -.02) & (x > -.155))[..., None]; keep = (orange[..., None] | eye | blue); return np.where(keep, img*np.where(eye, .8, 1), c)
def cock_to_hen(img, P):
    k = .875; x, y, z = P[..., 0]/k, P[..., 1]/k, P[..., 2]/k; d = grain(img); brown, grey = hexc("#75624c"), hexc("#8b8071"); e, lot = scales(np.stack([x, np.arctan2(z, y-.5)*.2], -1), (.055, .05), 3); back = brown*(.8+.35*lot[..., None])*(.82+.3*np.clip(e*1.6, 0, 1)[..., None]); c = back*(.85+.25*np.clip(noise(P, (.02, .006, .006), 2)*.5+.5, 0, 1)[..., None])
    belly = S01(.52, .40, y)*(x < .25)[..., None]; c = c*(1-belly)+hexc("#c6b697")*belly; neck = S01(.58, .74, y+(x-.1)*.6)*(x > .02)[..., None]; g = hexc("#54634c")*(.75+.5*np.clip(noise(P, (.008, .008, .008), 7)*.5+.5, 0, 1)[..., None]); c = c*(1-neck)+g*neck
    up = S01(.86, .94, y); c = c*(1-up)+hexc("#8d6a4b")*up; breast = S01(.10, .22, x)*S01(.66, .58, y); c = c*(1-.7*breast)+hexc("#a79a80")*.7*breast; face = up*S01(.985, .965, y)*(x > .17)[..., None]; c = c*(1-face)+hexc("#d8cdb6")*face; train = S01(-.30, -.42, x); c = c*(1-train)+hexc("#6a5a48")*(.7+.6*np.clip(noise(P, (.05, .01, .01), 11)*.5+.5, 0, 1)[..., None])*train
    c = lay(c, d, .75); L = (img@np.array([.3, .59, .11]))[..., None]; legs = ((y < .30) & (x > -.21))[..., None]; bill = ((x > .270) & (y > .97) & (y < 1.052-(x-.27)*.3))[..., None]; eye = (np.hypot(x-.243, y-1.04) < .016)[..., None]; white = ((L[..., 0] > .55) & (y > .97))[..., None]; return np.where(legs | bill | eye | white, img*np.where(legs, [.95, .92, .88], 1), c)
def thrush_to(which):
    def f(img, P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = grain(img, 10); L = (img@np.array([.3, .59, .11]))[..., None]; legs = ((y < .050) & (x > -.045))[..., None]; beak = S01(.056, .060, x-(y-.168)*.2)*(y > .15)[..., None]; eye = np.hypot(np.hypot(x-.043, y-.1695), (np.abs(z)-.018)*.3); belly = S01(.10, .072, y+.45*np.clip(-x-.02, 0, 1)); wing = np.clip(1-np.abs((y-(.088+.62*x))/.03), 0, 1)[..., None]*S01(.008, .016, np.abs(z))*(x < .024)[..., None]
        if which == "blackbird": c = lay(np.broadcast_to(hexc("#1d1a18"), img.shape), d, .9)*(1+.25*wing); c = c*(1-beak)+lay(np.broadcast_to(hexc("#d9851e"), c.shape), d, .5)*beak; ring = S01(.0062, .0056, eye)*S01(.0040, .0046, eye); c = c*(1-ring)+hexc("#c98a20")*ring; return np.where((eye < .0043)[..., None], img*.6, np.where(legs, lay(np.broadcast_to(hexc("#4a3426"), c.shape), d), c))
        # a cock chaffinch: slate cap, rust breast, chestnut back, dark wings with two white bars
        back = hexc("#7a5138"); c = np.broadcast_to(back, img.shape).copy(); front = S01(-.004, .016, x+(.125-y)*.25); c = c*(1-front)+hexc("#a86d57")*front; c = c*(1-belly)+hexc("#cdb7a2")*belly; cap = S01(.150, .160, y-(x-.02)*.55+.004)*1.; c = c*(1-cap)+hexc("#5f7180")*cap; low = S01(-.055, -.075, x); c = c*(1-low)+hexc("#33302e")*low
        w = np.broadcast_to(hexc("#2f2a27"), img.shape)*(1+.9*np.clip(noise(P, (.012, .0016, .0016), 9), 0, 1)[..., None]); c = c*(1-wing)+w*wing; u = x-y*.35
        for at, wide in ((-.014, .0030), (-.036, .0020)): b = S01(wide*1.3, wide*.8, np.abs(u-at))*wing; c = c*(1-b)+hexc("#e6e0d3")*b
        c = lay(c, d, .7); c = c*(1-beak)+lay(np.broadcast_to(hexc("#8b8f98"), c.shape), d, .5)*beak; return np.where((eye < .0045)[..., None], img, np.where(legs, img*[.85, .72, .68], c))
    return f
COATS = dict(goose=[None], duck=[None, drake_to_hen], peacock=[None, cock_to_hen], dove=[None], thrush=[None, thrush_to("blackbird"), thrush_to("finch")])

# ---- the opened wing, seen from above: x forward, z outwards, both from the middle of the bird
def feathers(kind):
    sp = [np.array([q[0], q[2]]) for q in (RIG[kind]["armR"][1], RIG[kind]["handR"][1], RIG[kind]["tipR"][1], RIG[kind]["tipR"][2])]; big = np.linalg.norm(sp[3]-sp[0]); sh, wr, tj, end = sp; out = []; mix = lambda a, b, t: a+(b-a)*t; blunt = kind == "thrush"
    ns, np_ = (9, 9) if blunt else (11, 10)
    for i in range(ns):      # secondaries, from the body out
        t = i/(ns-1); b = mix(sh+[-.01*big, .02*big], wr+[-.07*big, -.01*big], t); a = np.radians(mix(4, 10, t)); L = big*mix(.36, .37, t); out.append(dict(base=b, tip=b+L*np.array([-np.cos(a), np.sin(a)]), wide=big*.062, kind="s", t=t))
    for j in range(np_):      # primaries, fanning out to the point of the wing
        t = j/(np_-1); b = mix(wr+[-.075*big, .0], tj+[-.02*big, .02*big], t); a = np.radians(mix(14, 66 if blunt else 71, t**.9)); L = big*(mix(.37, .47, t) if not blunt else mix(.37, .45, np.sin(t*2.2))); out.append(dict(base=b, tip=b+L*np.array([-np.cos(a), np.sin(a)]), wide=big*mix(.062, .046, t), kind="p", t=t))
    lead = [sh+[.055*big, -.02*big], mix(sh, wr, .5)+[.03*big, 0], wr+[.05*big, 0], mix(wr, tj, .5)+[.045*big, 0], tj+[.02*big, .02*big], tj+[-.05*big, .10*big]]; back = [sh+[-.20*big, -.02*big], mix(sh, wr, .5)+[-.21*big, 0], wr+[-.22*big, .03*big], mix(wr, tj, .45)+[-.19*big, .04*big], tj+[-.12*big, .03*big], tj+[-.075*big, .10*big]]
    return out, np.array(lead), np.array(back), big, sp
def outline(q, n=9):
    """half widths along a feather: narrow at the quill, full, then round at the tip"""
    d = q["tip"]-q["base"]; L = np.linalg.norm(d); d /= L; o = np.array([-d[1], d[0]]); s = np.linspace(0, 1, n)**.8; w = q["wide"]*np.minimum(1, .45+1.8*s)*np.sqrt(np.clip(1-np.clip((s-.80)/.2, 0, 1)**2, 0, 1)); return q["base"]+s[:, None]*L*d, w, o
def box(kind): F, lead, back, big, sp = feathers(kind); p = np.concatenate([np.array([q["tip"] for q in F]), lead, back]); return p.min(0)-.03*big, p.max(0)+.03*big
PAINT = dict(dove=dict(cover="#a9aeb6", s="#8f959e", p="#6c6d72", edge="#c3c6ca", tip="#46464a", under="#d3d4d6", undertip="#8c8c90", bars=True), thrush=dict(cover="#6b5236", s="#5f4a32", p="#574430", edge="#9a7a4f", tip="#3f3122", under="#b79c78", undertip="#7c6a55", bars=False),
    blackbird=dict(cover="#211d1b", s="#26211e", p="#2b2522", edge="#39322d", tip="#171412", under="#3a332e", undertip="#231e1b", bars=False), finch=dict(cover="#352f2b", s="#38312c", p="#332d29", edge="#8f8a5e", tip="#1f1b19", under="#b9b2a8", undertip="#6b655f", bars=True, white=True))
def paint(kind, look, W, H):
    """the wing from above and from below, side by side; and the height of its feathers"""
    F, lead, back, big, sp = feathers(kind); lo, hi = box(kind); q = PAINT[look]; k = 2; w, h = W//2, H; sides = []; r = np.random.default_rng(4)
    at = lambda p: [((a[1]-lo[1])/(hi[1]-lo[1])*w*k, (hi[0]-a[0])/(hi[0]-lo[0])*h*k) for a in np.atleast_2d(p)]
    for under in (False, True):
        im = Image.new("RGB", (w*k, h*k), tuple(int(c*255) for c in hexc(q["under" if under else "cover"]))); rel = Image.new("L", im.size, 128)
        def feather(fe, base, tip, edge, seed):
            nonlocal im, rel
            c, wd, o = outline(fe, 14); poly = np.concatenate([c+wd[:, None]*o, (c-wd[:, None]*o)[::-1]]); m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(at(poly), fill=255); xs = np.array(at(poly)); x0, y0 = np.maximum(xs.min(0).astype(int)-3, 0); x1, y1 = np.minimum(xs.max(0).astype(int)+4, [im.width, im.height])
            if x1 <= x0 or y1 <= y0: return
            Y, X = np.mgrid[y0:y1, x0:x1]; P2 = np.stack([hi[0]-(Y+.5)/(h*k)*(hi[0]-lo[0]), lo[1]+(X+.5)/(w*k)*(hi[1]-lo[1])], -1); d = fe["tip"]-fe["base"]; L = np.linalg.norm(d); d = d/L; n = np.array([-d[1], d[0]]); s = np.clip(((P2-fe["base"])@d)/L, 0, 1); a = ((P2-fe["base"])@n)/fe["wide"]; a = np.clip(a, -1.2, 1.2)
            barb = np.sin((s*L/big*620+np.abs(a)*9)+seed)*.03+np.interp((s*400+np.abs(a)*40+seed*37) % 256, np.arange(256), r.normal(size=256))*.045; col = hexc(base)[None, None]*(1-s[..., None]**2*.8)+hexc(tip)*s[..., None]**2*.8; ed = np.clip((np.abs(a)-.72)/.28, 0, 1)[..., None]; col = col*(1-ed*.55)+hexc(edge)*ed*.55; col = col*(1+barb[..., None])*(1-.16*(a[..., None] < 0)); shaft = np.clip(1-np.abs(a)*14, 0, 1)[..., None]; col = col*(1-.45*shaft)+hexc("#e8e2d4" if under or base < "#5" else "#2a2622")*.45*shaft
            if q["bars"] and not under and fe["kind"] == "s": u = P2[..., 0]; b = (np.exp(-((s-.72)/.075)**2))[..., None]*(1 if not q.get("white") else 0); col = col*(1-.9*b)+hexc("#26262a")*.9*b
            col = np.clip(col, 0, 1); patch = Image.fromarray((col*255).astype(np.uint8)); mm = m.crop((x0, y0, x1, y1)); im.paste(patch, (x0, y0), mm); hgt = np.clip(150-60*np.abs(a)+40*shaft[..., 0], 0, 255).astype(np.uint8); rel.paste(Image.fromarray(hgt), (x0, y0), mm)
        order = sorted(F, key=lambda f_: (f_["kind"] == "s", -f_["t"])) if not under else sorted(F, key=lambda f_: (f_["kind"] == "p", f_["t"]))
        for i, fe in enumerate(order): feather(fe, q["under"] if under else q[fe["kind"]], q["undertip"] if under else q["tip"], q["edge"] if not under else q["under"], i*1.7)
        rows = [(1.02, .30), (.72, .24), (.45, .2), (.2, .17)] if not under else [(.9, .3), (.5, .26), (.2, .2)]
        for j, (far, long) in enumerate(rows):      # coverts in rows, the lesser over the greater
            n = 20+4*j
            for i in range(n):
                t = i/(n-1)*(len(lead)-1); a_ = np.array([np.interp(t, np.arange(len(lead)), lead[:, c]) for c in (0, 1)]); b_ = np.array([np.interp(t, np.arange(len(back)), back[:, c]) for c in (0, 1)]); tip = a_+(b_-a_)*far; base = tip-(b_-a_)*(long+.25)
                bar = q["bars"] and not under and j == 1 and not q.get("white"); white = q.get("white") and not under and j in (0, 2); fe = dict(base=base, tip=tip, wide=big*(.036-.004*j), kind="c", t=t); feather(fe, "#33343a" if bar else q["under" if under else "cover"], "#e9e4d8" if white else "#2a2a2e" if bar else q["under" if under else "cover"], "#e9e4d8" if white else q["edge"] if not under else q["under"], i+j*31)
        sides.append((im.resize((w, h), Image.LANCZOS), rel.resize((w, h), Image.LANCZOS)))
    col = np.concatenate([np.asarray(s_[0]) for s_ in sides], 1); hg = np.concatenate([np.asarray(s_[1], float) for s_ in sides], 1)/255; return col, hg
def wings(kind):
    """meshes for close by, further off and far away; both wings, both faces"""
    F, lead, back, big, sp = feathers(kind); lo, hi = box(kind); names = list(RIG[kind]); y0 = RIG[kind]["armR"][1][1]; res = {}
    camber = lambda p: .05*big*np.sin(np.clip((sp[0][0]+.08*big-p[:, 0])/(.5*big), 0, 1)*np.pi)*np.clip(1.15-(p[:, 1]-sp[0][1])/big, .15, 1)
    for lod in ("near", "mid", "far"):
        V, T, lift = [], [], []
        def add(p, tri, y): o = sum(len(q) for q in V); V.append(p); T.append(np.asarray(tri)+o); lift.append(np.full(len(p), y))
        if lod == "near":
            for i, fe in enumerate(sorted(F, key=lambda f_: (f_["kind"] == "s", -f_["t"]))):
                c, wd, o = outline(fe, 6); wd[-1] = 0; p = np.concatenate([c+wd[:, None]*o, c-wd[:, None]*o]); n = len(c); t = []
                for k in range(n-1): t += [[k, k+1, n+k]] + ([[k+1, n+k+1, n+k]] if k < n-2 else [])
                add(p, t, i*.0022*big)
            m, rows = 9, 3
        else: m, rows = (9, 3) if lod == "mid" else (5, 2)
        t = np.linspace(0, len(lead)-1, m); A = np.stack([np.interp(t, np.arange(len(lead)), lead[:, c]) for c in (0, 1)], 1); B = np.stack([np.interp(t, np.arange(len(back)), back[:, c]) for c in (0, 1)], 1)
        if lod != "near":      # one sheet out to the tips of the feathers
            tips = np.array([q["tip"] for q in F]); s_ = np.linspace(0, len(tips)-1, m); B = np.stack([np.interp(s_, np.arange(len(tips)), tips[:, c]) for c in (0, 1)], 1); A[-1] = A[-1]*.5+B[-1]*.5
        g = np.concatenate([A+(B-A)*r_ for r_ in np.linspace(0, 1, rows+1)]); tri = [q for r_ in range(rows) for c in range(m-1) for q in ([r_*m+c, r_*m+c+1, (r_+1)*m+c], [r_*m+c+1, (r_+1)*m+c+1, (r_+1)*m+c])]; add(g, tri, .05*big if lod == "near" else 0)
        p, f, ly = np.concatenate(V), np.concatenate(T), np.concatenate(lift)
        if lod == "near": ly[-len(g):] = np.repeat(np.linspace(.014, .052, rows+1)[::-1]*0+.05, m)*big*np.repeat([.55, 1, .95, .75], m)
        z, x = p[:, 1], p[:, 0]; hand = sstep(sp[1][1]-.05*big, sp[1][1]+.05*big, z); tip = sstep(sp[2][1]-.06*big, sp[2][1]+.16*big, z); w3 = np.stack([(1-hand), hand*(1-tip), tip], 1); w3 /= w3.sum(1, keepdims=True); uu, vv = (z-lo[1])/(hi[1]-lo[1]), (hi[0]-x)/(hi[0]-lo[0]); q = [[], [], [], [], [], []]; o = 0; Y = y0+camber(p)+ly
        e1, e2 = p[f[:, 1]]-p[f[:, 0]], p[f[:, 2]]-p[f[:, 0]]; up = (e1[:, 1]*e2[:, 0]-e1[:, 0]*e2[:, 1]) > 0; f = np.where(up[:, None], f, f[:, ::-1])      # (x, y, z): facing up
        P3 = np.c_[x, Y, z]; N = normals(P3, f); N = N*[.5, 1, .5]; N /= np.linalg.norm(N, axis=1, keepdims=True)
        for sg, s in ((-1, "L"), (1, "R")):
            J = np.array([names.index(k+s) for k in ("arm", "hand", "tip")]+[0])
            for face in (1, -1):
                keep = np.ones(len(f), bool); g_ = f if sg*face > 0 else f[:, ::-1]; q[0].append((P3+[0, -.004*big if face < 0 else 0, 0])*[1, 1, sg]); q[1].append(N*face*[1, 1, sg]); q[2].append(np.c_[(uu*.5+(.5 if face < 0 else 0)), STRIP*(1-(vv*.97+.015))]); q[3].append(np.tile(J, (len(p), 1))); q[4].append(np.c_[w3, np.zeros(len(p))]); q[5].append(g_[keep]+o); o += len(p)
        v_, n_, u_, j_, w_, f_ = (np.concatenate(a) for a in q); np.savez(tmp(f"{kind}_wing_{lod}.npz"), v=v_, n=n_, uv=u_, J=j_, W=w_, f=f_); res[lod] = len(f_)
    print(kind, "wings: triangles", res); return
if __name__ == "__main__":
    for n in sys.argv[1:] or COATS:
        SIDE = SIZE[n]
        for i in range(3):
            if not os.path.exists(tmp(f"{n}_src_{i}.png")): shutil.copy(tmp(f"{n}_{i}.png"), tmp(f"{n}_src_{i}.png"))
        z = dict(np.load(tmp(n+"_skin.npz"))); spread = "armL" in RIG[n]; uv0 = z["uv0"] if "uv0" in z else z["uv"]; pics = [np.asarray(Image.open(tmp(f"{n}_src_{i}.png")).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS)) for i in range(3)]; P = places(z["v"], z["f"], uv0, SIDE); hs = int(SIDE*STRIP) if spread else 0
        def put(body, strip): return Image.fromarray(np.concatenate([np.asarray(Image.fromarray(body).resize((SIDE, SIDE-hs), Image.LANCZOS)), strip], 0) if hs else body)
        looks = {"dove": ["dove"], "thrush": ["thrush", "blackbird", "finch"]}.get(n, [None]*3)
        for i, make in enumerate(COATS[n]):
            img = pics[0]/255.; c = img if make is None else make(img, P); body = (np.clip(c, 0, 1)*255).astype(np.uint8); strip = None
            if hs: strip, hg = paint(n, looks[i], SIDE, hs)
            put(body, strip).save(tmp(n+"_0"+("", "b", "c")[i]+".png"))
        if hs:
            g = gaussian_filter(hg, 1.2); gy, gx = np.gradient(g); N = np.stack([-gx*7, gy*7, np.ones_like(g)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); put(pics[2], ((N*.5+.5)*255).astype(np.uint8)).save(tmp(n+"_2.png")); put(pics[1], np.broadcast_to(np.array([255, 150, 0], np.uint8), (hs, SIDE, 3)).copy()).save(tmp(n+"_1.png")); wings(n)
        else: Image.fromarray(pics[2]).save(tmp(n+"_2.png")); Image.fromarray(pics[1]).save(tmp(n+"_1.png"))
        z["uv0"] = uv0; u = uv0.copy(); u[..., 1] = 1-(1-uv0[..., 1])*(1-(STRIP if spread else 0)); z["uv"] = u; np.savez(tmp(n+"_skin.npz"), **z); print(n, "done")
