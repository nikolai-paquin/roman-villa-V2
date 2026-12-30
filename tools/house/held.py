"""The things people hold, modelled with tools/proof/kit.py. build(loose) makes them all; loose(name) hands back an empty Kit, as in tools/proof/room.py.
Metres, y up, and every origin is where the hand grips. Long things stand along y with their upper or outer end at +y. Which hand holds what, and how it is turned, is in
sources/person/clips/clips.json ("holds": thing = hand bone * translate(position) * rotate(quaternion)).

broom      right (lower) hand at the origin, left hand .32 m above; twigs end at y -1.07, stick ends at y .41
scroll     x along the lines of writing, y up the page, z to the reader; origin in the left roll, right roll at x .30
tablets    a hinged pair standing open like a book, same axes; origin at the foot of the hinge
stylus     point at y -.034                 needle     point at y -.012, thread behind it
knife      blade towards +y, edge towards +z   hook  the same: pruning hook, the hollow of the curve towards +z
ladle      cup at y -.36, open towards +y      spoon cup at y -.105, open towards +z
tray       origin in the right-hand end board; the tray runs to x .46 (his left), upright, z forward
bowl, cup, beaker  standing upright on the origin; the cup's two handles along x
cloth      wiping cloth, the palm lies on top of it at the origin     mending   the cloth on the lap, origin where the left hand pinches it
comb       held by one short side, teeth along z       lantern   hangs from the origin
staff, crook  foot at y -1.12                 basket   origin on the rim at his left, the basket hangs from there towards -x
stick      a piece of firewood, held near its lower end; the end for the fire is at y .40
The harvest:
basket, basket_empty, basket_pulp   one basket three times: full of grapes, empty, full of trodden skins; it stands on a floor at y -.235
amphora    a two-handled wine jar .75 m tall, origin in the pointed foot, mouth at y .705; the handles stand in the plane of x
shovel     right (lower) hand at the origin, left hand .52 above; the blade ends at y -.66 and is hollow towards +z     shovel_pulp   what lies on it
fork       the same hands; two prongs, tips at y -.66, top end y .56, bent up towards +z     fork_hay   the hay on it
goad       ox goad, 1.7 m: butt at y -.38, point at y 1.32
grains     shallow basket with grain, origin on the rim at his left, .34 across, floor at y -.080
The dinner:
jug        bronze, .24 m, origin in the hand on the handle; its foot at y -.150, z .100, the wine leaves the lip at JUG_LIP
lyre       origin under the shell, strings towards +z, x to the player's left, .62 high     plectrum  tip at y -.046
pipe_r, pipe_l  a pair of tibiae, reed at y .176, foot at y -.244, holes towards +z     taper  wick at y .158"""
import math
from kit import V, S, K, N, X, D, SCALE
def tube(g, mat, pts, rad, seg=8, tint=(1, 1, 1), caps=True, squash=1., wide=None, tints=None):
    """a round bar along a line of points; rad: one radius or one per point. squash: thickness across 'wide'"""
    n = len(pts); rad = [rad]*n if not isinstance(rad, (list, tuple)) else rad; su, sv = SCALE.get(mat, (1, 1)); T = [N(S(pts[min(i+1, n-1)], pts[max(i-1, 0)])) for i in range(n)]; a = wide or min(((1, 0, 0), (0, 1, 0), (0, 0, 1)), key=lambda e: abs(D(e, T[0]))); A = []
    for t in T: a = N(S(a, K(t, D(a, t)))); A.append(a)
    L = [0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1]+math.dist(p, q))
    per = 2*math.pi*max(rad); rep = max(per/su, .06); u0, v0 = g.rng.random(), g.rng.random(); ch = g.chart('D', per, L[-1])
    def P(i, j): t = j/seg*2*math.pi; b = X(T[i], A[i]); return V(pts[i], V(K(A[i], math.cos(t)*rad[i]), K(b, math.sin(t)*rad[i]*squash)))
    for i in range(n-1):
        for j in range(seg):
            q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; p = [P(*e) for e in q]; keep = [m for m in range(4) if math.dist(p[m], p[m-1]) > 1e-6]
            if len(keep) < 3: continue
            c = K(V(pts[i], pts[i+1]), .5); m = K(V(V(p[0], p[1]), V(p[2], p[3])), .25); d = V(S(m, c), K(T[i], 1e-4*(rad[i]-rad[i+1]))); g.poly('D', mat, [p[m] for m in keep], [(u0+q[m][1]/seg*rep, v0+L[q[m][0]]/sv) for m in keep], [(ch, q[m][1]/seg*per, L[q[m][0]]) for m in keep], tints[i] if tints else tint, d, True, True)
    if caps:
        for i, sg in ((0, -1), (n-1, 1)):
            if rad[i] > 2e-4: g.poly('D', mat, [P(i, j) for j in range(seg)], [(u0+math.cos(j/seg*6.2832)*rad[i]/su, v0+math.sin(j/seg*6.2832)*rad[i]/sv) for j in range(seg)], [(ch, 0, 0)]*seg, tint, K(T[i], sg), True, False)
def sheet(g, mat, G, thick, tint=(1, 1, 1), uv=None, shade=None, rim=True):
    """a cloth or a leaf of papyrus: G[i][j] points; thickness to both sides, edges closed. shade(i, j) -> factor"""
    m, n = len(G), len(G[0]); su, sv = SCALE.get(mat, (1, 1)); u0, v0 = g.rng.random(), g.rng.random(); W = [0]; H_ = [0]; mi, mj = m//2, n//2
    for i in range(1, m): W.append(W[-1]+math.dist(G[i][mj], G[i-1][mj]))
    for j in range(1, n): H_.append(H_[-1]+math.dist(G[mi][j], G[mi][j-1]))
    def nn(i, j): a = S(G[min(i+1, m-1)][j], G[max(i-1, 0)][j]); b = S(G[i][min(j+1, n-1)], G[i][max(j-1, 0)]); return N(X(a, b))
    NN = [[nn(i, j) for j in range(n)] for i in range(m)]; ch = g.chart('D', W[-1], H_[-1]); sh = shade or (lambda i, j: 1.); col = lambda i, j: tuple(v*sh(i, j) for v in tint); P = lambda i, j, s: V(G[i][j], K(NN[i][j], s*thick/2)); U = lambda i, j: (u0+W[i]/su, v0+H_[j]/sv)
    for s in (1, -1):
        for i in range(m-1):
            for j in range(n-1): q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; g.poly('D', mat, [P(*e, s) for e in q], [U(*e) for e in q], [(ch, W[e[0]], H_[e[1]]) for e in q], [col(*e) for e in q], K(NN[i][j], s), True, True)
    if not rim: return
    ring = [(i, 0) for i in range(m)]+[(m-1, j) for j in range(1, n)]+[(i, n-1) for i in range(m-2, -1, -1)]+[(0, j) for j in range(n-2, 0, -1)]; c = K(V(V(G[0][0], G[-1][-1]), V(G[0][-1], G[-1][0])), .25)
    for a, b in zip(ring, ring[1:]+ring[:1]): p = [P(*a, 1), P(*b, 1), P(*b, -1), P(*a, -1)]; mid = K(V(G[a[0]][a[1]], G[b[0]][b[1]]), .5); g.poly('D', mat, p, [U(*a), U(*b), U(*b), U(*a)], [(ch, 0, 0)]*4, col(*a), S(mid, c), True, False)
def turned(g, mat, prof, seg=20, tint=(1, 1, 1), at=(0, 0, 0), fn=None, rfun=None): g.lathe('D', mat, prof, (0, 0, 0), seg, tint, rfun, axis=fn or (lambda p: V(p, at)))
WOOD = (.72, .55, .40); DARK = (.46, .33, .25); BOX = (1.12, .95, .70); IRON = (.55, .62, .74); BRONZE = (1.05, 1., .92); PAPYRUS = (1.02, .90, .66); WAX = (.20, .14, .12); INK = (.10, .085, .08); WICKER = (.86, .68, .46); CLAY = (1., .92, .86)
def pole(g, y0, y1, r0, r1, seed, tint, bend=.004, n=9, seg=10, knots=True):
    """a peeled, not quite straight stick"""
    import random; q = random.Random(seed); a, b, c, d = (q.uniform(0, 6.28) for _ in range(4)); P, Rr = [], []
    for i in range(n+1): u = i/n; y = y0+(y1-y0)*u; w = bend*min(1, abs(y)/.25); P.append((w*math.sin(a+u*5.), y, w*math.sin(b+u*4.2))); Rr.append((r0+(r1-r0)*u)*(1+(.035*math.sin(c+u*17) if knots and abs(y) > .09 else 0)))
    P = [(P[0][0], P[0][1]-.004, P[0][2])]+P+[(P[-1][0], P[-1][1]+.005, P[-1][2])]; Rr = [Rr[0]*.72]+Rr+[Rr[-1]*.62]; tube(g, 'wood_fine', P, Rr, seg, tint); return P
def broom(g):
    pole(g, -.71, .41, .0135, .0125, 3, (.80, .62, .44)); q = g.rng
    for i in range(44):         # the twigs: bound round the stick, spreading and flattened by use
        a = i*2.39996; ring = math.sqrt((i+.5)/44); r0 = .013+.012*ring; u = (math.cos(a), math.sin(a)); w = .105*ring+q.uniform(-.012, .012); d = .045*ring+q.uniform(-.006, .006); y = -1.06+q.uniform(-.012, .05)*(1.2-ring); k = q.uniform(-.012, .012); t = g.vary((.60, .43, .29), .22); base = -.64+q.uniform(0, .035); tube(g, 'wood_fine', [(u[0]*r0, base, u[1]*r0), (u[0]*(r0+.002), -.74, u[1]*(r0+.002)), (u[0]*w*.45+k, -.89, u[1]*d*.6+.006), (u[0]*w, y, u[1]*d-.004)], [.0026, .0032, .0026, .0011], 4, t, False)
    for y, r in ((-.675, .0275), (-.702, .029), (-.732, .030)): turned(g, 'linen', [(r-.004, -.007), (r, -.005), (r+.0018, 0), (r, .005), (r-.004, .007)], 16, (.78, .62, .42), (0, y, 0))
def scroll(g):
    """papyrus held open between two rolls on rods with small turned knobs"""
    W, y0, y1, rl, rr = .30, -.10, .135, .0165, .0215
    def spiral(cx, r, sg, tint):
        prof = [(r*.30, y0+.001), (r*.55, y0), (r*.93, y0), (r, y0+.0015), (r, y1-.0015), (r*.93, y1), (r*.55, y1), (r*.30, y1-.001)]; g.lathe('D', 'linen', prof, (cx, 0, 0), 16, tint, lambda t, i: 1+.02*math.sin(t+1.)+.012*math.sin(3*t))
        for h in (0, 1):        # the edges of the turns, seen on the ends
            y = y1+.0002 if h else y0-.0002; s = 1 if h else -1
            for q in (.45, .62, .80): turned(g, 'linen', [(r*q-.0004, 0), (r*q+.0004, 0)], 11, tuple(v*.62 for v in tint), fn=lambda p, y=y, s=s: (cx+p[0], y+s*p[1], p[2]))
        for s in (1, -1): turned(g, 'wood_fine', [(r*.30, 0), (r*.30, .010), (.0072, .012), (.0082, .017), (.0070, .023), (.0035, .027), (0, .0275)], 10, DARK, fn=lambda p, s=s: (cx+p[0], (y1 if s > 0 else y0)+s*(p[1]-.002), p[2]))
    spiral(0, rl, 1, PAPYRUS); spiral(W, rr, -1, g.vary(PAPYRUS, .02)); n = 16; G = []
    z = lambda u: -(rl if u < .5 else rr)*(1-0)*1.+0.
    def at(u, v):               # leaves each roll on its far side and bellies a little between them
        x = u*W; back = -rl*(1-u)-rr*u; sag = -.010*math.sin(math.pi*u); return (x, v, back+sag+.0012*math.sin(9*u+v*22))
    for i in range(n+1): G.append([at(i/n, y0+(y1-y0)*j/4) for j in range(5)])
    sheet(g, 'linen', G, .0009, PAPYRUS, shade=lambda i, j: .97+.05*math.sin(i*1.7+j)); q = g.rng
    for c in range(3):          # three columns of writing
        a, b = .10+c*.275, .10+c*.275+.225; lines = 21
        for l in range(lines):
            v = y1-.028-l*.0088; u = a; end = b-q.uniform(0, .02) if l < lines-1 or c < 2 else a+.1
            while u < end-.012:
                w = min(q.uniform(.03, .075), end-u); p = [V(at(e, f), (0, 0, .0011)) for e, f in ((u, v-.0011), (u+w, v-.0011), (u+w, v+.0011), (u, v+.0011))]; g.poly('D', 'linen', p, [(0, 0), (.1, 0), (.1, .01), (0, .01)], [(0, 0, 0)]*4, INK, (0, 0, 1), True, False); u += w+q.uniform(.006, .011)
def tablets(g):
    """two boards of beech with sunk fields of dark wax, laced together; stands open at about 160 degrees"""
    w, h, t, m = .118, .165, .010, .014; T = (.70, .47, .32)
    for s in (-1, 1):
        a = math.radians(9.)*s; ca, sa = math.cos(a), math.sin(a); fn = lambda p, ca=ca, sa=sa: (p[0]*ca, p[1], p[2]+p[0]*sa); x0, x1 = (.0015, w) if s > 0 else (-w, -.0015)
        g.box('D', 'wood_fine', (x0, 0, -t/2), (x1, h, t/2-.0028), .0015, T, 1, turn=fn)
        for lo, hi, al in (((x0, 0), (x1, m), 0), ((x0, h-m), (x1, h), 0), ((x0, m), (x0+m, h-m), 1), ((x1-m, m), (x1, h-m), 1)): g.box('D', 'wood_fine', (lo[0], lo[1], t/2-.0045), (hi[0], hi[1], t/2), .0012, g.vary(T, .05), al, turn=fn)
        g.box('D', 'cocciopesto', (x0+m-.001, m-.001, t/2-.005), (x1-m+.001, h-m+.001, t/2-.0018), .0003, WAX, 1, turn=fn); q = g.rng
        for l in range(9 if s < 0 else 5):      # scratched lines show the pale wood through the wax
            y = h-m-.016-l*.0135; x = x0+m+.007
            while x < x1-m-.012: ln = min(q.uniform(.008, .024), x1-m-.006-x); z = t/2-.0016; g.poly('D', 'wood_fine', [fn(p) for p in ((x, y-.0006, z), (x+ln, y-.0002, z), (x+ln, y+.0009, z), (x, y+.0006, z))], [(0, 0), (.02, 0), (.02, .002), (0, .002)], [(0, 0, 0)]*4, (.52, .36, .25), (0, 0, 1), True, False); x += ln+q.uniform(.003, .007)
    for y in (.040, .125):
        for dy in (-.004, .004): tube(g, 'linen', [(-.010, y+dy, .0042), (-.004, y+dy*.6, .0060), (.004, y-dy*.6, .0060), (.010, y-dy, .0042), (.011, y-dy, -.006), (0, y, -.0072), (-.011, y+dy, -.006), (-.010, y+dy, .0042)], .0011, 5, (.62, .42, .26), False)
def stylus(g): turned(g, 'bronze', [(0, -.034), (.0010, -.031), (.0026, -.020), (.0031, -.006), (.0030, .022), (.0036, .024), (.0036, .027), (.0028, .029), (.0024, .070), (.0026, .078)], 10, BRONZE); g.slab('D', 'bronze', [(-.0025, .076), (.0025, .076), (.0062, .092), (.0066, .101), (-.0066, .101), (-.0062, .092)], (0, 0, -.0011), (1, 0, 0), (0, 1, 0), .0022, BRONZE, .0006)
def knife(g):
    """an iron kitchen knife: broad blade, straight back, riveted wooden grip"""
    tube(g, 'wood_fine', [(0, y, z) for y, z in ((-.062, .004), (-.058, .004), (-.045, .002), (-.012, 0), (.030, 0), (.052, 0), (.056, 0))], [.007, .0115, .0125, .0110, .0112, .0100, .0085], 12, DARK, squash=1.32, wide=(1, 0, 0))
    turned(g, 'bronze', [(.0085, 0), (.0118, .001), (.0122, .004), (.0118, .007), (.0085, .008)], 14, BRONZE, fn=lambda p: (p[0], .050+p[1], p[2]*1.28)); back = [(.056, -.012), (.10, -.013), (.16, -.012), (.205, -.007), (.232, .004)]; edge = [(.064, .032), (.10, .035), (.15, .034), (.20, .024), (.232, .005)]; m = len(back)
    G = lambda s: [[(s*(.0017*(1-j/3)**.8+.0001)*(1-.35*i/(m-1)), back[i][0]+(edge[i][0]-back[i][0])*j/3, back[i][1]+(edge[i][1]-back[i][1])*j/3) for j in range(4)] for i in range(m)]; su, sv = SCALE['bronze']
    for s in (1, -1):
        g_ = G(s)
        for i in range(m-1):
            for j in range(3): q = [g_[i][j], g_[i+1][j], g_[i+1][j+1], g_[i][j+1]]; g.poly('D', 'bronze', q, [(p[1]/su, p[2]/sv) for p in q], [(0, 0, 0)]*4, IRON if j < 2 else tuple(v*1.35 for v in IRON), (s, 0, 0), True, True)
    a, b = G(1), G(-1)
    for i in range(m-1): g.poly('D', 'bronze', [a[i][0], a[i+1][0], b[i+1][0], b[i][0]], [(0, 0), (.1, 0), (.1, .01), (0, .01)], [(0, 0, 0)]*4, IRON, (0, 0, -1), True, False)
    g.poly('D', 'bronze', [a[0][j] for j in range(4)]+[b[0][j] for j in (3, 2, 1, 0)], [(p[1]/su, p[2]/sv) for p in a[0]+b[0][::-1]], [(0, 0, 0)]*8, IRON, (0, -1, 0), True, False)
    for y in (-.030, .018): turned(g, 'bronze', [(0, .0018), (.0026, .0012), (.0034, 0)], 8, BRONZE, fn=lambda p, y=y: (.0108+p[1], y+p[0], p[2])); turned(g, 'bronze', [(0, .0018), (.0026, .0012), (.0034, 0)], 8, BRONZE, fn=lambda p, y=y: (-.0108-p[1], y+p[0], p[2]))
def ladle(g):
    """bronze dipper with an upright handle that ends in a hook"""
    turned(g, 'bronze', [(0, 0), (.016, .001), (.030, .008), (.038, .021), (.0405, .036), (.0430, .037), (.0425, .0395), (.0395, .039), (.0365, .022), (.028, .0105), (.015, .0038), (0, .003)], 22, BRONZE, (0, -.40, .040)); tube(g, 'bronze', [(0, -.372, -.001), (0, -.345, -.004), (0, -.30, -.003), (0, -.12, 0), (0, .06, 0), (0, .118, 0), (0, .135, .004), (0, .146, .014), (0, .146, .025), (0, .136, .031), (0, .128, .030)], [.0085, .0066, .0052, .0050, .0056, .0050, .0046, .0043, .0040, .0036, .0024], 9, BRONZE, squash=.62, wide=(1, 0, 0))
def tray(g):
    """a serving tray of thin boards with raised, pierced end boards"""
    L, B, T = .46, .30, (.74, .52, .36); lo = -.030
    for i in range(3): z = -B/2+.006+i*(B-.012)/3; g.box('D', 'wood_fine', (.006, lo, z+.0004), (L-.006, lo+.009, z+(B-.012)/3-.0004), .0015, g.vary(T, .07), 0)
    for s in (-1, 1): z = s*(B/2-.006); g.box('D', 'wood_fine', (.0, lo-.002, z-.0055), (L, lo+.034, z+.0055), .003, g.vary(T, .05), 0)
    for x in (0, L):            # end boards: a hump with a slot for the fingers
        out = [(-B/2, lo-.002), (B/2, lo-.002), (B/2, lo+.036), (.095, lo+.040), (.070, .0235), (.045, .030), (-.045, .030), (-.070, .0235), (-.095, lo+.040), (-B/2, lo+.036)]; s = 1 if x else -1
        g.slab('D', 'wood_fine', out, (x-.006 if s < 0 else x-.006, 0, 0), (0, 0, -1), (0, 1, 0), .012, g.vary(T, .06), .003)
def bowl(g): turned(g, 'terracotta', [(0, .004), (.024, .004), (.026, 0), (.031, 0), (.032, .007), (.050, .016), (.066, .032), (.0735, .052), (.0750, .059), (.0730, .0605), (.0705, .058), (.0625, .035), (.047, .020), (.022, .012), (0, .011)], 28, CLAY)
def beaker(g):
    """thin bronze drinking cup on a low foot"""
    turned(g, 'bronze', [(0, .006), (.017, .003), (.021, 0), (.024, .001), (.0235, .004), (.013, .010), (.012, .014), (.027, .021), (.037, .036), (.0405, .056), (.0415, .070), (.0425, .0715), (.0415, .073), (.0395, .071), (.0385, .056), (.034, .037), (.023, .024), (0, .019)], 24, BRONZE)
    for y in (.050, .062): turned(g, 'bronze', [(.0395, -.0012), (.0418, 0), (.0395, .0012)], 24, tuple(v*.8 for v in BRONZE), (0, y, 0))
def spoon(g):
    G = []; n = 7
    for i in range(n+1):
        v = -1+2*i/n; row = []
        for j in range(7): u = -1+2*j/6; hw = .0165*math.sqrt(max(0, 1-(abs(v)**2.2)))*(1-.18*v)+.0006; x = u*hw; d = (1-u*u)*(1-v*v); row.append((x, -.105+v*.0245, .010-.0085*d-.004*(1-v*v)*0))
        G.append(row)
    sheet(g, 'bronze', G, .0014, BRONZE); tube(g, 'bronze', [(0, -.083, .0085), (0, -.076, .0075), (0, -.070, .001), (0, -.060, 0), (0, 0, 0), (0, .040, 0), (0, .050, 0)], [.0036, .0032, .0030, .0026, .0023, .0018, .0008], 8, BRONZE)
def cloth(g):
    """a folded wiping cloth: two layers, puckered where the hand pushes, one corner turned out"""
    m, n = 15, 11
    def P(i, j, l): u, v = i/(m-1)*2-1, j/(n-1)*2-1; e = max(abs(u)**3, abs(v)**3); x = u*(.094+.007*math.sin(v*3.1+l*2)); z = v*(.070+.006*math.sin(u*2.6+l)); lift = .0030*math.sin(u*7+v*2.3+l)*e+.0055*math.exp(-((u-.86)**2*22+(v+.2)**2*3))+.004*math.exp(-((v+.9)**2*30+(u+.1)**2*4)); y = -.0065*l-.0025-(.0045-.0025*l)*e+max(0, lift)*(1-.5*l); return (x+(.016*(u > .55 and v > .4)*(u-.55)*2.2 if l else 0), y, z+(.010*l*(v+.2)))
    for l in (0, 1): sheet(g, 'linen', [[P(i, j, l) for j in range(n)] for i in range(m)], .0040, (.90, .86, .76), shade=lambda i, j: 1+.06*math.sin(i*1.3+j*.9))
def needle(g): turned(g, 'bronze', [(0, -.012), (.0006, -.006), (.0010, .004), (.0010, .034), (.0014, .040), (.0010, .045), (0, .0455)], 6, (1.15, 1.1, 1.)); tube(g, 'linen', [(0, .041, 0), (.004, .047, .002), (.012, .046, .006), (.021, .036, .011), (.028, .020, .014), (.032, -.004, .012), (.030, -.030, .006)], .0006, 4, (.95, .85, .70), False)
def comb(g):
    """boxwood comb with wide teeth on one edge and fine teeth on the other; held by a short side"""
    L, B = .105, .068; g.box('D', 'wood_fine', (-.004, .012-.012, -.012), (.004, L, .012), .0018, BOX, 1)
    for y in (.004, L-.004): g.box('D', 'wood_fine', (-.0036, y-.004 if y > .05 else 0, -B/2), (.0036, y+.004 if y > .05 else .008, B/2), .0016, BOX, 2)
    for i in range(13): y = .0125+i*(L-.025)/12; g.slab('D', 'wood_fine', [(-.0021, .0115), (.0021, .0115), (.0016, .028), (0, B/2-.0005), (-.0016, .028)], (-.0024, y, 0), (0, 1, 0), (0, 0, 1), .0048, BOX, .0006)
    for i in range(24): y = .0105+i*(L-.021)/23; g.box('D', 'wood_fine', (-.0019, y-.00115, -B/2+.0008), (.0019, y+.00115, -.0115), .0004, BOX, 2, skip=('+z',))
    for x in (-1, 1):
        for y in (.030, .0525, .075): turned(g, 'wood_fine', [(.0042, 0), (.0050, .0006), (.0058, 0)], 12, tuple(v*.6 for v in BOX), fn=lambda p, x=x, y=y: (x*(.0040+p[1]), y+p[0], p[2])); turned(g, 'wood_fine', [(0, .0005), (.0014, 0)], 8, tuple(v*.6 for v in BOX), fn=lambda p, x=x, y=y: (x*(.0040+p[1]), y+p[0], p[2]))
def lantern(g):
    """bronze lantern of the Pompeian kind: base with three feet, two uprights, pale horn round a small lamp, domed pierced lid, chains to a hand bar"""
    top = -.150; base = top-.215; R_ = .066; Tn = BRONZE
    tube(g, 'bronze', [(-.052, -.004, 0), (-.046, 0, 0), (-.02, .0015, 0), (.02, .0015, 0), (.046, 0, 0), (.052, -.004, 0)], [.0028, .0042, .0052, .0052, .0042, .0028], 9, Tn); turned(g, 'bronze', [(0, .004), (R_*.55, .004), (R_+.004, 0), (R_+.008, .004), (R_+.007, .015), (R_, .018), (R_*.5, .020), (0, .0205)], 22, Tn, (0, base, 0))
    for a in range(3): t = a*2.0944+.5; turned(g, 'bronze', [(0, -.016), (.0075, -.014), (.0085, -.008), (.006, -.002), (.007, .003)], 9, Tn, (math.cos(t)*R_*.88, base, math.sin(t)*R_*.88))
    turned(g, 'linen', [(R_-.0040, .019), (R_-.0036, .20), (R_-.0046, .20), (R_-.0050, .019)], 22, (1.18, .98, .66), (0, base, 0)); turned(g, 'bronze', [(R_+.001, -.004), (R_+.003, 0), (R_+.001, .004), (R_-.004, .004)], 22, Tn, (0, base+.198, 0))
    for s in (-1, 1): g.box('D', 'bronze', (s*(R_+.001)-.0035, base+.012, -.0075), (s*(R_+.001)+.0035, base+.207, .0075), .0015, Tn, 1); tube(g, 'bronze', [(s*(R_+.003), base+.200, 0), (s*(R_+.012), base+.208, 0), (s*(R_+.006), base+.217, 0), (s*(R_-.001), base+.209, 0)], .0022, 6, Tn, False)
    y = base+.206; turned(g, 'bronze', [(R_-.004, -.003), (R_+.005, 0), (R_+.004, .005), (R_*.88, .018), (R_*.62, .034), (R_*.30, .044), (.008, .047), (.0055, .054), (.0085, .060), (.0055, .067), (0, .068)], 22, Tn, (0, y, 0))
    for a in range(8):
        t = a*.7854; c, s_ = math.cos(t), math.sin(t); turned(g, 'bronze', [(0, 0), (.0045, .0003)], 7, (.05, .045, .04), fn=lambda p, c=c, s_=s_: V((c*(R_*.77+.0022), y+.0285, s_*(R_*.77+.0022)), V(V(K((-s_, 0, c), p[0]), K(N((-c*.55, .8, -s_*.55)), p[2])), K(N((c*.8, .55, s_*.8)), p[1]))))
    for s in (-1, 1):           # chains, link by link
        a, b = (s*(R_+.006), base+.215, 0), (s*.047, -.003, 0); ln = math.dist(a, b); n = 9; d = N(S(b, a))
        for i in range(n): c = V(a, K(d, ln*(i+.5)/n)); h = ln/n*.66; o = (0, 0, 1) if i % 2 else N(X(d, (0, 0, 1))); tube(g, 'bronze', [V(c, V(K(d, h*math.cos(t)), K(o, .0036*math.sin(t)))) for t in (0, 1.4, 3.14, 4.88, 6.2832)], .0011, 3, Tn, False)
    turned(g, 'terracotta', [(0, 0), (.020, .001), (.025, .010), (.018, .019), (0, .020)], 14, CLAY, (0, base+.020, 0))
def staff(g): pole(g, -1.12, .44, .0155, .0140, 11, (.70, .50, .34), .006, 14, 12); turned(g, 'bronze', [(0, -.016), (.010, -.014), (.0165, -.002), (.0175, .030), (.0160, .036)], 14, (.8, .8, .85), (0, -1.115, 0))
def crook(g):
    P = pole(g, -1.12, .30, .0145, .0125, 23, (.74, .55, .37), .006, 13, 12); x, y, z = P[-1]; c = [(x, .29, z), (x-.002, .335, z)]+[(x-.052+.054*math.cos(t), .37+.066*math.sin(t), z) for t in (.1, .55, 1., 1.45, 1.9, 2.35, 2.8, 3.25)]+[(x-.113, .340, z), (x-.134, .332, z)]; tube(g, 'wood_fine', c, [.0126, .0124, .0120, .0116, .0112, .0108, .0106, .0104, .0100, .0096, .0092, .0062], 12, (.74, .55, .37))
def hook(g):
    """vine dresser's hook: short wooden handle, iron blade curving forward like a beak"""
    tube(g, 'wood_fine', [(0, y, 0) for y in (-.066, -.060, -.045, -.010, .030, .050, .056)], [.008, .0135, .0145, .0125, .0130, .0115, .0100], 12, DARK, squash=1.2, wide=(1, 0, 0)); turned(g, 'bronze', [(.010, 0), (.0135, .001), (.0135, .011), (.010, .012)], 14, IRON, fn=lambda p: (p[0]*.95, .047+p[1], p[2]*1.12)); su, sv = SCALE['bronze']
    back = [(.055, -.008), (.085, -.013), (.120, -.018), (.155, -.014), (.185, .002), (.203, .028), (.206, .055), (.196, .080)]; edge = [(.060, .008), (.085, .009), (.115, .009), (.142, .016), (.160, .030), (.172, .046), (.180, .062), (.1945, .0805)]; m = len(back); G = lambda s: [[(s*(.0021*(1-j/2)**.8+.0001)*(1-.5*i/(m-1)), back[i][0]+(edge[i][0]-back[i][0])*j/2, back[i][1]+(edge[i][1]-back[i][1])*j/2) for j in range(3)] for i in range(m)]; a, b = G(1), G(-1)
    for s, q_ in ((1, a), (-1, b)):
        for i in range(m-1):
            for j in range(2): q = [q_[i][j], q_[i+1][j], q_[i+1][j+1], q_[i][j+1]]; g.poly('D', 'bronze', q, [(p[1]/su, p[2]/sv) for p in q], [(0, 0, 0)]*4, IRON if j < 1 else tuple(v*1.35 for v in IRON), (s, 0, 0), True, True)
    for i in range(m-1): d = S(a[i+1][0], a[i][0]); g.poly('D', 'bronze', [a[i][0], a[i+1][0], b[i+1][0], b[i][0]], [(0, 0), (.1, 0), (.1, .01), (0, .01)], [(0, 0, 0)]*4, IRON, (0, d[2], -d[1]) if False else (0, abs(d[2]), -abs(d[1])), True, False)
def basket_empty(g):
    """round willow basket: woven sides, plaited rim, two rope handles"""
    R0, R1, H_ = .120, .152, .235; seg = 26; rows = 12; c = (-R1, 0, 0); w = lambda t, i: 1+.024*math.cos(seg/2*t+math.pi*i); prof = [(R0+(R1-R0)*(i/rows)**.8, -H_+.006+(H_-.006)*i/rows) for i in range(rows+1)]
    tints = [g.vary(WICKER, .11) for _ in range(rows)]; g.lathe('D', 'wood_fine', prof, c, seg, WICKER, w, smooth=True, tints=tints); g.lathe('D', 'wood_fine', [(r-.007, y) for r, y in prof[1::2]][::-1], c, seg, tuple(v*.7 for v in WICKER), w, smooth=True); g.lathe('D', 'wood_fine', [(0, -H_+.012), (R0*.96, -H_+.012)], c, seg, tuple(v*.66 for v in WICKER)); g.lathe('D', 'wood_fine', [(0, -H_+.003), (R0*.6, -H_+.001), (R0*.97, -H_), (R0+.004, -H_+.006)][::-1], c, seg, WICKER)
    for s in range(3):          # three strands twisted round the rim
        P = []; n = 30
        for i in range(n+1): t = i/n*2*math.pi; a = t*9+s*2.0944; r = R1-.0035+.0052*math.cos(a); P.append((c[0]+r*math.cos(t), .001+.0052*math.sin(a), r*math.sin(t)))
        tube(g, 'wood_fine', P, .0047, 4, g.vary(WICKER, .08), False)
    for s in (-1, 1): tube(g, 'linen', [(c[0]+dx, y, s*(R1+dz)) for dx, y, dz in ((-.048, -.030, .004), (-.050, .004, .007), (-.044, .034, .010), (-.024, .054, .012), (0, .060, .013), (.024, .054, .012), (.044, .034, .010), (.050, .004, .007), (.048, -.030, .004))], .0052, 7, (.80, .62, .40))
GRAPE = ((.2, .09, .17), (.16, .1, .2), (.26, .1, .16), (.13, .07, .13), (.3, .15, .22))
def basket(g):
    """the harvest basket, full to a little above the rim, bunch by bunch"""
    basket_empty(g); c, q = (-.152, 0, 0), g.rng; g.lathe('D', 'stucco', [(.143, -.022), (.10, -.006), (.05, .006), (0, .010)], c, 14, (.09, .05, .08)); heads = [(0, 0)]+[(.082*math.cos(a*1.2566+.4), .082*math.sin(a*1.2566+.4)) for a in range(5)]; hue = [q.choice(GRAPE) for _ in heads]
    for i in range(104):
        r = .127*math.sqrt((i+.5)/104); a = i*2.39996+q.uniform(-.12, .12); x, z = r*math.cos(a), r*math.sin(a); k = min(range(6), key=lambda j: math.hypot(x-heads[j][0], z-heads[j][1])); d = math.hypot(x-heads[k][0], z-heads[k][1]); y = .012-.030*(r/.127)**2+.020*(1-(d/.06)**2)+q.uniform(-.003, .004); ball(g, 'stucco', (c[0]+x, y, z), q.uniform(.0132, .0160), g.vary(hue[k], .25), 1.08, (q.uniform(-1, 1), 1, q.uniform(-1, 1)), 6, 4)
    for k in (1, 3, 4): x, z = heads[k]; tube(g, 'wood_fine', [(c[0]+x*.8, .020, z*.8), (c[0]+x*.95, .038, z*.9+.004), (c[0]+x*1.2, .043, z*1.1)], [.0030, .0022, .0026], 5, (.50, .46, .22), False)
PULP = ((.36, .12, .20), (.26, .08, .16), (.44, .17, .22), (.20, .07, .14), (.50, .30, .22))
def crushed(g, at, r, n, up, seed=0, squash=.5):
    """a heap of trodden skins, pips and stalks lying on up(x, z)"""
    q = g.rng
    for i in range(n):
        d = r*math.sqrt((i+.5)/n); a = i*2.39996+seed; x, z = d*math.cos(a)*(1+q.uniform(-.06, .06)), d*math.sin(a); s = q.uniform(.012, .021); ball(g, 'stucco', (at[0]+x, at[1]+up(x, z)+q.uniform(-.002, .004), at[2]+z), s, g.vary(q.choice(PULP), .28), squash, (q.uniform(-.7, .7), 1, q.uniform(-.7, .7)), 6, 3)
    for i in range(max(3, n//7)): d, a, b = r*.8*math.sqrt(q.random()), q.uniform(0, 6.28), q.uniform(0, 6.28); x, z = at[0]+d*math.cos(a), at[2]+d*math.sin(a); y = at[1]+up(d*math.cos(a), d*math.sin(a))+.006; l = q.uniform(.014, .026); tube(g, 'wood_fine', [(x-l*math.cos(b), y, z-l*math.sin(b)), (x, y+.007, z), (x+l*math.cos(b), y+.003, z+l*math.sin(b))], [.0016, .0021, .0014], 4, (.46, .36, .18), False)
def basket_pulp(g):
    """the same basket heaped with wet skins from the press or the treading floor"""
    basket_empty(g); f = lambda x, z: .046-.075*(x*x+z*z)/.0169+.008*math.sin(x*38+1)*math.cos(z*31); g.lathe('D', 'stucco', [(.143, -.034), (.105, .002), (.055, .028), (0, .038)], (-.152, 0, 0), 14, (.17, .06, .11)); crushed(g, (-.152, 0, 0), .127, 88, f)
AMPH = [(0, -.045), (.017, -.044), (.0235, -.034), (.0225, -.010), (.0245, .020), (.036, .050), (.060, .092), (.083, .150), (.101, .220), (.1105, .295), (.1125, .350), (.108, .398), (.094, .438), (.072, .468), (.053, .488), (.0435, .512), (.0405, .560), (.0405, .632), (.0430, .650), (.0525, .656), (.0560, .668), (.0560, .694), (.0520, .705)]
def amphora(g):
    """Campanian wine jar: buff clay, pointed foot to hold on to, tall neck, two strap handles"""
    T = (.858, 1.0, .935); damp = lambda y: 1-.20*max(0., min(1., (y-.585)/.075))-.20*max(0., min(1., (.062-y)/.055))      # mouth and foot stay darker, they are wet at every filling
    g.lathe('D', 'terracotta', AMPH, (0, 0, 0), 26, T, lambda t, i: 1+.004*math.sin(3*t+i*.7), axis=lambda p: V(p, (0, 0, 0)), tints=[tuple(v*damp((a[1]+b[1])/2) for v in T) for a, b in zip(AMPH, AMPH[1:])]); turned(g, 'terracotta', [(.0520, .705), (.0440, .702), (.0390, .690), (.0365, .650), (.0345, .560)], 26, tuple(v*.72 for v in T)); turned(g, 'stucco', [(0, .575), (.0355, .575)], 16, (.13, .03, .06))
    for s in (-1, 1): tube(g, 'terracotta', [(s*x, y, 0) for x, y in ((.030, .628), (.052, .634), (.077, .630), (.0925, .612), (.0985, .580), (.0990, .540), (.0960, .500), (.0890, .462), (.0760, .444))], [.0100, .0108, .0110, .0110, .0108, .0106, .0106, .0112, .0100], 9, T, squash=1.55, wide=(1, 0, 0))
    turned(g, 'cocciopesto', [(.1128, .360), (.1132, .352), (.1130, .344)], 26, (.62, .30, .26))
def shovel(g):
    """cut from one beech board: round shaft, broad blade worn thin and stained by the skins"""
    T = (.74, .56, .40); pole(g, -.34, .60, .0165, .0150, 31, T, .004, 10, 12, False); n, m = 10, 8; prof = [(-.300, .020), (-.335, .046), (-.365, .083), (-.40, .098), (-.45, .102), (-.50, .102), (-.55, .100), (-.60, .096), (-.635, .088), (-.655, .070), (-.662, .050)]; G = [[((-1+2*j/m)*w, y, -.004+.024*(-1+2*j/m)**2*min(1, w/.09)+.010*max(0, (-.42-y)/.24)**2) for j in range(m+1)] for y, w in prof]
    sheet(g, 'wood_fine', G, .013, T, shade=lambda i, j: 1-.075*max(0, i-3)); tube(g, 'wood_fine', [(0, -.33, .006), (0, -.40, .006), (0, -.47, .004), (0, -.52, .001)], [.0165, .0150, .0110, .0050], 10, T, squash=.8, wide=(1, 0, 0))
def shovel_pulp(g): f = lambda x, z: .040-2.6*(x*x*1.1+z*z*.75)+.006*math.sin(x*60)*math.cos(z*45); g.rng.random(); turn_(g, lambda k: (k.lathe('D', 'stucco', [(.088, .004), (.066, .020), (.034, .032), (0, .036)], (0, 0, 0), 13, (.17, .06, .11), lambda t, i: 1+.16*math.cos(2*t)), crushed(k, (0, 0, 0), .086, 40, f)), lambda p: (p[0], -.530+p[2]*1.15, .012+p[1]))
def turn_(g, make, T):
    """makes something lying flat (y up) and then puts every point where T says"""
    old = {k: len(v["p"]) for k, v in g.groups.items()}; make(g)
    for k, v in g.groups.items():
        a = old.get(k, 0); v["p"][a:] = [T(p) for p in v["p"][a:]]
        if D(X(S(T((1, 0, 0)), T((0, 0, 0))), S(T((0, 1, 0)), T((0, 0, 0)))), S(T((0, 0, 1)), T((0, 0, 0)))) < 0: b = [i for i, f in enumerate(v["f"]) if f[0] >= a]; v["f"][b[0]:] = [f[::-1] for f in v["f"][b[0]:]] if b else []
def fork(g):
    """a hay fork grown from one forked branch, peeled and bent in the steam"""
    T = (.76, .60, .42); P = pole(g, -.16, .56, .0160, .0140, 37, T, .005, 10, 12)
    for s in (-1, 1): tube(g, 'wood_fine', [(P[1][0]+s*x, y, P[1][2]+z) for x, y, z in ((.002, -.125, 0), (.010, -.175, 0), (.034, -.230, .001), (.060, -.290, .004), (.072, -.360, .012), (.076, -.440, .027), (.077, -.520, .050), (.076, -.590, .079), (.074, -.645, .108), (.073, -.662, .118))], [.0135, .0140, .0132, .0122, .0114, .0105, .0095, .0080, .0056, .0016], 9, T)
    for y in (-.152, -.166): turned(g, 'linen', [(.0165, -.0062), (.0200, 0), (.0165, .0062)], 12, (.70, .55, .36), (P[1][0], y, P[1][2]))
def fork_hay(g):
    """a lifted bunch of hay lying across the prongs: a loose body of blades and some that hang down"""
    q = g.rng; c = (0, -.465, .085)
    for i in range(150):
        a = q.uniform(0, 6.283); e = q.uniform(-.5, .5); d = (math.cos(a)*math.cos(e), .72*math.sin(a)*math.cos(e), .55*math.sin(e)); u = [q.gauss(0, 1) for _ in range(3)]; m = math.sqrt(sum(v*v for v in u)); r = q.random()**.45; o = (c[0]+.150*r*u[0]/m, c[1]+.125*r*u[1]/m, c[2]+.070*r*u[2]/m); L = q.uniform(.09, .19); w = q.uniform(.0016, .0032); bow = q.uniform(-.03, .03); sd = N(X(d, (q.uniform(-1, 1), q.uniform(-1, 1), 1.01))); t = g.vary(q.choice(((.86, .74, .40), (.72, .66, .34), (.93, .82, .50), (.62, .60, .30))), .16); P = [V(V(o, K(d, L*k)), V(K(sd, bow*(1-4*k*k)), (0, 0, -.10*abs(k)*(abs(d[0])+.3)*L*4*abs(k)))) for k in (-.5, -.17, .17, .5)]; n = X(d, sd)
        for s in (1, -1):
            for k in range(3): g.poly('D', 'straw', [V(P[k], K(sd, -w)), V(P[k], K(sd, w)), V(P[k+1], K(sd, w*(.4 if k == 2 else 1))), V(P[k+1], K(sd, -w*(.4 if k == 2 else 1)))], [(0, k*.05), (.01, k*.05), (.01, k*.05+.05), (0, k*.05+.05)], [(0, 0, 0)]*4, t, K(n, s), True, True)
    turn_(g, lambda k: k.lathe('D', 'straw', [(.125, -.028), (.142, .006), (.112, .040), (.055, .062), (0, .068)], (0, 0, 0), 13, (.74, .64, .35), lambda t, i: 1+.13*math.sin(3*t+i)+.08*math.sin(7*t+2*i)), lambda p: (p[0]*.92, -.465+p[2]*.80, .070+p[1]*.85))
def goad(g):
    """an ox driver's stick of ash with a small iron point"""
    P = pole(g, -.38, 1.285, .0118, .0078, 41, (.72, .54, .37), .006, 16, 10); x, y, z = P[-2]; turned(g, 'bronze', [(.0070, -.020), (.0086, -.018), (.0082, .004), (.0040, .012), (.0022, .024), (0, .036)], 10, IRON, (x, y, z)); tube(g, 'leather', [(P[1][0], -.372, P[1][2]), (P[1][0], -.330, P[1][2])], .0132, 10, (.55, .40, .30))
def grains(g):
    """shallow winnowing basket with barley for the hens"""
    R, H_, seg, rows = .170, .080, 26, 5; c = (-R, 0, 0); w = lambda t, i: 1+.020*math.cos(seg/2*t+math.pi*i); prof = [(.118+(R-.118)*(i/rows)**.75, -H_+.005+(H_-.005)*i/rows) for i in range(rows+1)]; g.lathe('D', 'wood_fine', prof, c, seg, WICKER, w, smooth=True, tints=[g.vary(WICKER, .11) for _ in range(rows)]); g.lathe('D', 'wood_fine', [(r-.007, y) for r, y in prof][::-1], c, seg, tuple(v*.75 for v in WICKER), w); g.lathe('D', 'wood_fine', [(0, -H_+.002), (.075, -H_), (.122, -H_+.006)][::-1], c, seg, WICKER)
    for s in range(3): P = [(c[0]+(R-.0035+.005*math.cos(i/30*2*math.pi*10+s*2.0944))*math.cos(i/30*2*math.pi), .001+.005*math.sin(i/30*2*math.pi*10+s*2.0944), (R-.0035+.005*math.cos(i/30*2*math.pi*10+s*2.0944))*math.sin(i/30*2*math.pi)) for i in range(31)]; tube(g, 'wood_fine', P, .0046, 4, g.vary(WICKER, .08), False)
    q = g.rng; top = lambda x, z: -.030+.012*math.sin(x*22+.6)*math.cos(z*17)-.016*math.exp(-((x-.02)**2+(z-.03)**2)/.0022); G = [[(c[0]+.150*r/5*math.cos(a/16*6.2832), top(.150*r/5*math.cos(a/16*6.2832), .150*r/5*math.sin(a/16*6.2832)), .150*r/5*math.sin(a/16*6.2832)) for a in range(17)] for r in (.02, 1, 2, 3, 4, 5)]; sheet(g, 'stucco', G, .002, (.80, .62, .34), shade=lambda i, j: 1+.10*math.sin(i*2.3+j*1.7), rim=False)
    for i in range(130): r = .146*math.sqrt((i+.5)/130); a = i*2.39996; x, z = r*math.cos(a), r*math.sin(a); ball(g, 'stucco', (c[0]+x, top(x, z)+.0022, z), .0021, g.vary((.90, .72, .42), .2), 2.0, (q.uniform(-1, 1), q.uniform(-.2, .2), q.uniform(-1, 1)), 4, 3)
def stick(g):
    import random; q = random.Random(5); P = [(.004*math.sin(i*1.9), .40-i*.05, .005*math.sin(i*1.3+1)) for i in range(11)]; tube(g, 'wood_fine', [(P[0][0], P[0][1]+.004, P[0][2])]+P+[(P[-1][0], P[-1][1]-.004, P[-1][2])], [.010]+[.0155+.0022*q.uniform(-1, 1) if i < 6 else .0140 for i in range(11)]+[.009], 9, (.50, .40, .33)); tube(g, 'wood_fine', [(0, .22, .004), (.016, .246, .016), (.028, .262, .022)], [.0075, .0060, .0045], 7, (.50, .40, .33))
def mending(g):
    import json, os; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mending.json")
    if os.path.exists(f): d = json.load(open(f)); sheet(g, 'linen', [[tuple(p) for p in r] for r in d["points"]], .0022, (.80, .58, .40), shade=lambda i, j: 1+.05*math.sin(i*1.1+j*.7))
def ball(g, mat, c, r, tint, long=1., lean=(0, 1, 0), seg=8, rows=5):
    """an olive, an egg or a pear body: a ball drawn out along lean"""
    d = N(lean); a = N(X(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); b = X(d, a); fn = lambda p: V(c, V(V(K(a, p[0]), K(d, p[1])), K(b, p[2]))); g.lathe('D', mat, [(r*math.sin(math.pi*i/rows), -r*long*math.cos(math.pi*i/rows)) for i in range(rows+1)], (0, 0, 0), seg, tint, None, axis=fn)
SLIP = (.95, .40, .27)
def dish(g, r, h):
    """red gloss tableware, thrown and dipped"""
    turned(g, 'terracotta', [(0, .006), (r*.42, .006), (r*.45, 0), (r*.5, 0), (r*.52, .009), (r*.8, h*.45), (r*.97, h*.92), (r, h), (r*.985, h+.003), (r*.95, h*.96), (r*.78, h*.52), (r*.5, .017), (0, .015)], 28, SLIP)
def mensa(g):
    """the small round table that stands by a dining couch, on three lion's legs"""
    turned(g, 'wood_fine', [(0, .612), (.205, .612), (.222, .616), (.236, .624), (.25, .628), (.253, .636), (.25, .646), (.243, .65), (.236, .646), (.228, .642), (0, .642)], 40, (.62, .40, .27)); turned(g, 'wood_fine', [(0, .586), (.15, .586), (.168, .592), (.172, .602), (.165, .613), (0, .613)], 28, (.5, .32, .22))
    for k in range(3):
        a = k*2.0944+.5; c, s = math.cos(a), math.sin(a); P = lambda r, y: (r*c, y, r*s); pts = [P(*q) for q in ((.135, .6), (.168, .575), (.196, .53), (.203, .47), (.19, .4), (.166, .32), (.147, .24), (.142, .17), (.152, .11), (.171, .066), (.186, .04))]; tube(g, 'wood_fine', pts, [.021, .027, .031, .0295, .025, .0205, .0175, .016, .0165, .019, .02], 10, (.55, .35, .24), wide=(-s, 0, c), squash=1.15)
        for t in (-.55, 0, .55): b = a+t*.16; tube(g, 'bronze', [(.178*math.cos(b), .034, .178*math.sin(b)), (.2*math.cos(b), .029, .2*math.sin(b)), (.214*math.cos(b), .013, .214*math.sin(b))], [.0115, .0125, .009], 7, BRONZE)
        turned(g, 'bronze', [(0, 0), (.021, 0), (.023, .006), (.018, .013), (0, .013)], 14, BRONZE, P(.187, 0)); tube(g, 'bronze', [P(.004, .262), P(.075, .25), P(.146, .235)], [.0065, .005, .0065], 7, BRONZE); tube(g, 'bronze', [P(.196, .53), P(.224, .528)], [.013, .009], 8, BRONZE)
    turned(g, 'bronze', [(0, .244), (.012, .248), (.017, .26), (.012, .272), (.005, .28), (0, .283)], 12, BRONZE)
def olives(g):
    dish(g, .095, .04); q = g.rng
    for i in range(34): r = .072*math.sqrt((i % 19+.5)/19); a = i*2.39996; y = .026+.011*(i//19)+.18*r*r/.07; ball(g, 'stucco', (r*math.cos(a)*(1 if i < 19 else .7), y+q.uniform(0, .003), r*math.sin(a)*(1 if i < 19 else .7)), .0082, g.vary((.34, .37, .10) if q.random() < .6 else (.15, .08, .10), .2), 1.35, (q.uniform(-1, 1), q.uniform(-.3, .3), q.uniform(-1, 1)))
def breadcheese(g):
    dish(g, .125, .028); q = g.rng; turned(g, 'terracotta', [(0, .018), (.05, .018), (.064, .027), (.066, .04), (.055, .054), (.03, .06), (0, .057)], 32, (.86, .62, .36), (-.035, 0, .01), rfun=lambda a, i: 1-.09*max(0, math.cos(a*8))**8 if i > 2 else 1)
    for j, (x, z, w, turn) in enumerate(((.062, -.03, .05, .3), (.055, .04, .045, -.7), (.075, .008, .04, 1.4))): c, s = math.cos(turn), math.sin(turn); T = lambda p, x=x, z=z, c=c, s=s: (x+p[0]*c+p[2]*s, p[1], z-p[0]*s+p[2]*c); g.box('D', 'linen', (-w/2, .02, -.014), (w/2, .046-.004*j, .014), .003, g.vary((1.05, .98, .78), .04), 0, (), turn=T)
def eggs(g):
    dish(g, .11, .036); q = g.rng
    for i in range(6): a = i*1.0472+.3; r = .052; ball(g, 'stucco', (r*math.cos(a), .043, r*math.sin(a)), .0205, g.vary((.93, .84, .70), .05), 1.3, (math.cos(a+1.4), .15, math.sin(a+1.4)), 12, 8)
    ball(g, 'stucco', (0, .062, 0), .0205, (.93, .84, .70), 1.3, (1, .1, .4), 12, 8)
def pears(g):
    dish(g, .12, .045); q = g.rng
    for i in range(5):
        a = i*1.2566; r = .058 if i < 4 else .0; a = i*1.5708+.4; x, z = r*math.cos(a), r*math.sin(a); y = .03 if i < 4 else .052; lean = N((math.cos(a)*.5, 1, math.sin(a)*.5) if i < 4 else (.15, 1, .1)); b = N(X(lean, (0, 0, 1))); e = X(lean, b); fn = lambda p, x=x, y=y, z=z, l=lean, b=b, e=e: V((x, y, z), V(V(K(b, p[0]), K(l, p[1])), K(e, p[2]))); t = g.vary((.62, .60, .16) if i % 2 else (.74, .55, .17), .1)
        g.lathe('D', 'stucco', [(0, -.004), (.014, 0), (.027, .013), (.0305, .029), (.026, .046), (.016, .062), (.0115, .073), (.006, .08), (0, .081)], (0, 0, 0), 14, t, None, axis=fn); tube(g, 'wood_fine', [fn((0, .079, 0)), fn((.002, .09, .001)), fn((.006, .099, .002))], [.0016, .0013, .0018], 5, (.42, .3, .2))
# ---- garden and vines
def plate(g, back, edge, th, at, tint=IRON, cols=3, bright=1.45):
    """a forged blade: back and edge are lines of points in the blade's own plane, th half its thickness at the back, at(off the plane, (a, b)) -> room. The last column, along the edge, is ground bright"""
    su, sv = SCALE['bronze']; m = len(back); mix = lambda i, j: (back[i][0]+(edge[i][0]-back[i][0])*j/cols, back[i][1]+(edge[i][1]-back[i][1])*j/cols); H = lambda i, j: (th*(1-j/cols)**.7+.00012)*(1-.45*i/(m-1)); P = lambda s, i, j: at(s*H(i, j), mix(i, j)); UV = lambda q: (q[0]/su, q[1]/sv)
    for s in (1, -1):
        for i in range(m-1):
            for j in range(cols):
                q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; w = [P(s, *e) for e in q]; c = K(V(V(w[0], w[1]), V(w[2], w[3])), .25); d = S(at(s*.01, mix(i, j)), at(0, mix(i, j))); g.poly('D', 'bronze', w, [UV(mix(*e)) for e in q], [(0, 0, 0)]*4, tuple(v*(bright if j == cols-1 else 1) for v in tint), d, True, True)
    for i in range(m-1): a, b = P(1, i, 0), P(1, i+1, 0); g.poly('D', 'bronze', [a, b, P(-1, i+1, 0), P(-1, i, 0)], [(0, 0), (.1, 0), (.1, .01), (0, .01)], [(0, 0, 0)]*4, tint, S(at(0, mix(i, 0)), at(0, mix(i, 1))), True, False)
    for i in (0, m-1): g.poly('D', 'bronze', [P(1, i, j) for j in range(cols+1)]+[P(-1, i, j) for j in range(cols, -1, -1)], [UV(mix(i, j)) for j in range(cols+1)]+[UV(mix(i, j)) for j in range(cols, -1, -1)], [(0, 0, 0)]*(2*cols+2), tint, S(at(0, mix(i, 0)), at(0, mix(1 if i == 0 else m-2, 0))), True, False)
def hookknife(g):
    """the picker's small knife: a turned handle and a short iron blade bent over like a claw, hollow towards +z"""
    T = (.60, .42, .28); tube(g, 'wood_fine', [(0, y, z) for y, z in ((-.060, .003), (-.056, .003), (-.044, .002), (-.014, 0), (.022, 0), (.044, 0), (.050, 0))], [.007, .0112, .0124, .0112, .0118, .0104, .0090], 12, T, squash=1.15, wide=(1, 0, 0)); turned(g, 'bronze', [(.0092, 0), (.0112, .001), (.0112, .008), (.0092, .009)], 14, IRON, fn=lambda p: (p[0], .043+p[1], p[2]*1.1))
    plate(g, [(.050, -.0055), (.068, -.0085), (.088, -.0095), (.106, -.0060), (.119, .0040), (.125, .0180), (.1235, .0320), (.1170, .0440)], [(.052, .0060), (.068, .0065), (.083, .0080), (.096, .0125), (.1045, .0200), (.1085, .0290), (.1105, .0370), (.1160, .0443)], .0016, lambda o, q: (o, q[0], q[1]))
def shears(g, sg):
    """one half of a pair of iron spring shears, 52 cm long: blade, grip bound with cord and half of the bow. Origin where the hand holds it, blades towards +y, the other half .072 m away (sg * +x) when shut.
    The two halves turn about the end of the bow (.036*sg, -.165, 0): each hand carries its own half, so they open and shut with the hands."""
    X_ = lambda x: x*sg; c = .036
    tube(g, 'bronze', [(X_(x), y, 0) for x, y in ((c, -.1690), (.027, -.1672), (.012, -.1590), (-.001, -.1430), (-.0075, -.1220), (-.0065, -.1000), (-.0030, -.0800), (-.0006, -.0640), (0, -.0500))], [.0125, .0125, .0125, .0122, .0118, .0110, .0100, .0088, .0080], 10, IRON, squash=.26, wide=(0, 0, 1))      # the bow: a flat spring, broad side up
    tube(g, 'bronze', [(0, -.052, 0), (0, .058, 0), (X_(.0015), .072, 0), (X_(.0075), .088, X_(.0008)), (X_(.0160), .103, X_(.0014))], [.0078, .0078, .0080, .0088, .0105], 10, IRON, squash=.62, wide=(0, 0, 1))
    tube(g, 'linen', [(0, y, 0) for y in (-.050, -.046, -.020, .010, .044, .049)], [.0088, .0106, .0110, .0110, .0106, .0088], 12, (.50, .38, .25))      # cord wound round the grip
    for i in range(12): y = -.043+i*.0079; tube(g, 'linen', [(.0112*math.cos(t), y+.0040*t/6.2832, .0112*math.sin(t)) for t in [k*.7854 for k in range(9)]], .0021, 4, (.56, .43, .29) if i % 2 else (.47, .35, .23), False)
    z0 = .0017*sg
    plate(g, [(.0040, .094), (.0065, .125), (.0105, .170), (.0165, .225), (.0235, .280), (.0305, .322), (.0345, .340)], [(.0225, .094), (.0355, .112), (.0368, .170), (.0368, .225), (.0366, .280), (.0362, .322), (.0354, .340)], .0019, lambda o, q: (X_(q[0]), q[1], z0+o))
def shears_l(g): shears(g, -1)
def shears_r(g): shears(g, 1)
def rake(g):
    """a gravel rake: ash shaft, oak head .46 m wide with eleven iron teeth that point towards +z and down"""
    T = (.76, .58, .41); W_ = (.60, .43, .30); P = pole(g, -1.050, .42, .0160, .0142, 53, T, .004, 14, 12); c = (0, -1.072, 0); d = N((0, -.74, .67)); n = X(d, (1, 0, 0)); h = lambda x, a, b: V(c, V((x, 0, 0), V(K(d, a), K(n, b))))
    prof = [(-.018, -.016), (.018, -.016), (.018, .016), (-.018, .016)]; m = 8; w = lambda x: 1-.30*abs(x/.23)**3
    for i in range(m):
        x0, x1 = -.23+.46*i/m, -.23+.46*(i+1)/m
        for q, r in zip(prof, prof[1:]+prof[:1]): pts = [h(x0, q[0]*w(x0), q[1]*w(x0)), h(x1, q[0]*w(x1), q[1]*w(x1)), h(x1, r[0]*w(x1), r[1]*w(x1)), h(x0, r[0]*w(x0), r[1]*w(x0))]; g.poly('D', 'wood_fine', pts, [((x0+.3)/1.1, q[0]+q[1]), ((x1+.3)/1.1, q[0]+q[1]), ((x1+.3)/1.1, r[0]+r[1]+.03), ((x0+.3)/1.1, r[0]+r[1]+.03)], [(0, 0, 0)]*4, W_, S(K(V(pts[0], pts[2]), .5), h((x0+x1)/2, 0, 0)), True, False)
    for s in (-1, 1): g.poly('D', 'wood_fine', [h(s*.23, a*w(.23), b*w(.23)) for a, b in prof], [(a, b) for a, b in prof], [(0, 0, 0)]*4, W_, (s, 0, 0), True, False)
    for i in range(11): x = -.205+.041*i; tube(g, 'bronze', [h(x, .012, 0), h(x, .045, .001), h(x, .066, .003), h(x, .076, .005)], [.0048, .0044, .0032, .0010], 6, IRON)
    for s in (-1, 1): tube(g, 'wood_fine', [(0, -.910, 0), (s*.055, -.985, 0), V(h(s*.115, -.004, 0), (0, 0, 0))], [.0070, .0075, .0065], 7, T)      # two struts
def hoe(g):
    """a garden hoe (sarculum): ash shaft and a broad iron blade that looks back to the hands (+z)"""
    pole(g, -.692, .385, .0162, .0145, 59, (.72, .54, .38), .004, 12, 12); turned(g, 'bronze', [(.0150, -.737), (.0205, -.732), (.0212, -.702), (.0190, -.667), (.0165, -.665)], 14, IRON); d = N((0, -.46, .89)); n = X((1, 0, 0), d); o = (0, -.720, .012)
    tube(g, 'bronze', [(0, -.716, .004), V(o, K(d, .022)), V(o, K(d, .055))], [.0165, .0135, .0080], 8, IRON, squash=.55, wide=(1, 0, 0))
    H = lambda x: lambda o_, q: V(o, V(V((q[1], 0, 0), K(d, q[0])), K(n, o_-.10*q[0]*q[0]+.3*q[1]*q[1])))
    su, sv = SCALE['bronze']; rows = [(.018, .022), (.036, .050), (.062, .064), (.100, .070), (.140, .076), (.158, .078)]; m = 6
    for s in (1, -1):
        for (a0, w0), (a1, w1) in zip(rows, rows[1:]):
            for j in range(m): u0, u1 = -1+2*j/m, -1+2*(j+1)/m; q = [(a0, u0*w0), (a1, u0*w1), (a1, u1*w1), (a0, u1*w0)]; t0, t1 = .0026*(1-a0/.165)+.0003, .0026*(1-a1/.165)+.0003; f = H(0); pts = [f(s*t, e) for e, t in zip(q, (t0, t1, t1, t0))]; g.poly('D', 'bronze', pts, [(e[1]/su, e[0]/sv) for e in q], [(0, 0, 0)]*4, tuple(v*(1.4 if a1 > .15 else 1) for v in IRON) if a0 > .03 else IRON, K(n, s), True, True)
SPR = [(0, 0), (.046, 0), (.050, .004), (.062, .020), (.083, .055), (.0960, .092), (.0985, .118), (.0940, .146), (.0800, .172), (.0580, .190), (.0400, .197), (.0340, .204), (.0345, .214), (.0380, .220), (.0360, .224), (.0290, .222), (.0265, .210), (.0260, .196)]
ROSE = ((0, .186, .150), N((0, .22, .975)))          # middle of the pierced face and the way it looks, measured from the middle of the jar's foot; the handle is .139 m behind
def sprinkler(g):
    """a gardener's sprinkling jar: round-bellied red clay, filled through the neck, a short spout on the shoulder closed with a pierced face, a strap handle at the back. Origin in the hand on the handle"""
    T = (1.02, .90, .80); o = (0, -.128, .139); at = lambda p: V(p, o); turned(g, 'terracotta', SPR, 28, T, o); turned(g, 'stucco', [(0, .180), (.030, .180)], 14, (.05, .035, .03), o); turned(g, 'terracotta', [(.0965, .100), (.0995, .1025), (.0990, .1065), (.0965, .1085)], 28, tuple(v*.80 for v in T), o)
    tube(g, 'terracotta', [at((0, y, z)) for y, z in ((.196, -.030), (.213, -.062), (.211, -.098), (.190, -.126), (.160, -.139), (.128, -.139), (.098, -.131), (.074, -.112), (.066, -.084))], [.0125, .0118, .0112, .0110, .0110, .0110, .0110, .0116, .0130], 10, T, squash=1.12, wide=(0, 0, 1)); c, n = ROSE; u = N(X((1, 0, 0), n)); base = (0, .148, .066)
    tube(g, 'terracotta', [at(p) for p in (base, V(K(base, .55), K(c, .45)), S(c, K(n, .016)), S(c, K(n, .004)), c)], [.0300, .0270, .0300, .0375, .0365], 18, T, caps=False); f = lambda r, a, h: at(V(c, V(V(K((1, 0, 0), r*math.cos(a)), K(u, r*math.sin(a))), K(n, h)))); m = 18; R_ = [(.0365, 0), (.030, .0040), (.018, .0068), (0, .0078)]
    for (r0, h0), (r1, h1) in zip(R_, R_[1:]):
        for j in range(m): a, b = j/m*2*math.pi, (j+1)/m*2*math.pi; q = [f(r0, a, h0), f(r0, b, h0), f(r1, b, h1)]+([f(r1, a, h1)] if r1 else []); g.poly('D', 'terracotta', q, [(p[0], p[1]) for p in q], [(0, 0, 0)]*len(q), tuple(v*.92 for v in T), n, True, True)
    for r, k in ((0, 1), (.0125, 6), (.0245, 12)):
        for j in range(k): a = j/k*2*math.pi+r*30; h = .0082-.0030*(r/.030)**2*1.35; q = [f(r+.0017*math.cos(t), a+(.0017*math.sin(t)/max(r, .004)), h+.0004) for t in [i*1.0472 for i in range(6)]] if r else [f(.0017, t, h+.0004) for t in [i*1.0472 for i in range(6)]]; g.poly('D', 'stucco', q, [(0, 0)]*6, [(0, 0, 0)]*6, (.05, .032, .026), n, True, False)
SEEDB = [(0, .010), (.040, .010), (.044, 0), (.062, 0), (.066, .008), (.094, .028), (.114, .056), (.124, .084), (.1255, .091), (.1215, .0935), (.1175, .087)]
def seedbowl(g):
    """a turned wooden bowl of barley for sowing or for the birds; origin under its foot"""
    T = (.66, .47, .31); turned(g, 'wood_fine', SEEDB, 30, T); turned(g, 'wood_fine', [(.1175, .087), (.108, .058), (.090, .036)], 30, tuple(v*.72 for v in T)); q = g.rng; top = lambda x, z: .066+.007*math.sin(x*26+.6)*math.cos(z*21)-.012*math.exp(-((x+.03)**2+(z-.02)**2)/.0014); R = .1125
    G = [[(R*r/5*math.cos(a/16*6.2832), top(R*r/5*math.cos(a/16*6.2832), R*r/5*math.sin(a/16*6.2832)), R*r/5*math.sin(a/16*6.2832)) for a in range(17)] for r in (.02, 1, 2, 3, 4, 5)]; sheet(g, 'stucco', G, .002, (.80, .62, .34), shade=lambda i, j: 1+.10*math.sin(i*2.3+j*1.7), rim=False)
    for i in range(110): r = .108*math.sqrt((i+.5)/110); a = i*2.39996; x, z = r*math.cos(a), r*math.sin(a); ball(g, 'stucco', (x, top(x, z)+.0022, z), .0021, g.vary((.90, .72, .42), .2), 2.0, (q.uniform(-1, 1), q.uniform(-.2, .2), q.uniform(-1, 1)), 4, 3)
def bunch(g):
    """one cut bunch of dark grapes, .19 m long, hanging from its stalk: origin where the knife goes through, grapes from y -.045 to -.20"""
    q = g.rng; tube(g, 'wood_fine', [(0, .012, 0), (.001, -.012, .001), (0, -.045, 0), (.002, -.11, .001), (0, -.17, 0)], [.0026, .0028, .0032, .0026, .0014], 6, (.46, .44, .20)); tube(g, 'wood_fine', [(0, -.028, 0), (.018, -.034, .006), (.034, -.046, .010)], [.0022, .0020, .0014], 5, (.46, .44, .20)); n = 74; hue = [q.choice(GRAPE) for _ in range(5)]
    for i in range(n):
        u = (i+.5)/n; y = -.050-.142*u; w = float(__import__('numpy').interp(u, [0, .10, .32, .66, 1], [.016, .040, .045, .031, .006])); a = i*2.39996+q.uniform(-.3, .3); r = w*(.72+.34*q.random()); x, z = r*math.cos(a), r*math.sin(a)*.86; ball(g, 'stucco', (x+(.014 if u < .35 and x > 0 else 0), y+q.uniform(-.006, .006), z), q.uniform(.0100, .0122), g.vary(hue[i % 5], .25), 1.08, (q.uniform(-1, 1), 1, q.uniform(-1, 1)), 6, 4)
    tube(g, 'stucco', [(0, -.050, 0), (0, -.080, 0), (0, -.120, 0), (0, -.182, 0)], [.008, .025, .025, .005], 8, (.10, .05, .09))
# ---------------------------------------------------------------- the dinner
SILVER = (.60, .63, .68)            # over 'marble': the loose surfaces have only one metal, and that is brown
CUPP = [(0, .003), (.018, .003), (.0215, 0), (.026, .0012), (.0268, .0042), (.0205, .0078), (.0140, .0105), (.0135, .0140), (.0200, .0165), (.0380, .0212), (.0520, .0300), (.0602, .0410), (.0636, .0525), (.0642, .0572), (.0662, .0588), (.0664, .0612), (.0646, .0626)]
def silver_cup(g):
    """a shallow two-handled wine cup of silver, .13 m across: beaten bowl with a wreath in relief, a low foot, ring handles with a thumb plate; origin under the foot, handles along x"""
    T = SILVER; q = g.rng; flute = lambda t, i: 1+(.022*abs(math.sin(9*t))-.012 if 8 <= i <= 9 else 0)+(.006*math.cos(27*t) if i == 14 or i == 15 else 0); turned(g, 'marble', CUPP, 54, T, rfun=flute); turned(g, 'marble', [(.0646, .0626), (.0622, .0570), (.0585, .0430), (.0560, .0385)], 36, tuple(v*.92 for v in T)); turned(g, 'marble', [(0, .0432), (.0584, .0430)], 30, (.16, .022, .030))
    for y, r in ((.0325, .0545), (.0525, .0640)): turned(g, 'marble', [(r-.0014, -.0013), (r+.0009, 0), (r-.0010, .0013)], 48, tuple(v*1.12 for v in T), (0, y, 0))
    n = 11
    for i in range(2*n):            # the wreath: a leaf up and a leaf down in turn along a wavy stem
        a = i/(2*n)*6.2832; up = 1 if i % 2 else -1; y = .0425+up*.0040; r = .0620+(y-.0425)*.42; c = (r*math.cos(a), y, r*math.sin(a)); tn = (-math.sin(a), 0, math.cos(a)); ball(g, 'marble', c, .0034, tuple(v*1.10 for v in T), 2.3, N(V(K(tn, 1.), (0, up*.75, 0))), 5, 4)
    stem = [((.0602+.0004)*math.cos(a), .0425+.0011*math.sin(n*a), (.0602+.0004)*math.sin(a)) for a in [i/33*6.2832 for i in range(34)]]; tube(g, 'marble', stem, .0010, 4, T, False)
    for s in (1, -1):
        P = [(s*x, y, 0) for x, y in ((.0615, .0560), (.0740, .0585), (.0860, .0570), (.0915, .0480), (.0880, .0385), (.0770, .0335), (.0640, .0360), (.0580, .0375))]; tube(g, 'marble', P, [.0030, .0030, .0031, .0032, .0030, .0028, .0030, .0036], 8, T); G = [[(s*(.0610+.0330*u), .0622-.0014*math.sin(3.14*u)-.0030*u*u, w*(.0105+.0050*math.sin(3.14*min(1, u*1.15))-.0085*u**5)) for w in (-1, -.5, 0, .5, 1)] for u in [i/7 for i in range(8)]]; sheet(g, 'marble', G, .0020, T)
JUGP = [(0, .004), (.0295, .004), (.0315, 0), (.0375, 0), (.0385, .0045), (.0335, .0085), (.0400, .0180), (.0545, .0380), (.0640, .0620), (.0665, .0840), (.0635, .1060), (.0550, .1270), (.0430, .1440), (.0320, .1580), (.0265, .1730), (.0250, .1880), (.0280, .2010), (.0330, .2110), (.0345, .2145), (.0325, .2160), (.0285, .2090), (.0225, .1900), (.0215, .1750)]
JUG_O = (0, -.150, .1000)            # from the hand on the handle to the middle of the foot
def _spout(p):
    """draws the mouth out into a lip towards +z and pinches it at the sides"""
    x, y, z = p; w = min(1, max(0, (y-.176)/.034)); w = w*w*(3-2*w); a = math.atan2(z, x)-math.pi/2; f = math.exp(-(a/.42)**2); h = math.exp(-((abs(a)-.95)/.42)**2); k = 1+w*(.62*f-.16*h); return (x*k*(1-.22*w*f), y+w*(.0105*f-.004*h), z*k)
JUG_LIP = V(_spout((0, .2150, .0338)), JUG_O)          # where the wine leaves it
def jug(g):
    """a bronze wine jug, .24 m: round belly, narrow neck, mouth drawn out into a lip, a high handle with a leaf where it meets the belly; origin in the hand on the handle"""
    T = BRONZE; o = JUG_O; at = lambda p: V(p, o); turned(g, 'bronze', JUGP, 40, T, fn=lambda p: at(_spout(p)), rfun=lambda t, i: 1+(.010*abs(math.sin(10*t)) if 7 <= i <= 10 else 0)); turned(g, 'stucco', [(0, .176), (.0216, .176)], 14, (.10, .02, .03), o)
    for y, r in ((.1360, .0492), (.1600, .0312)): turned(g, 'bronze', [(r-.002, -.0022), (r+.0012, 0), (r-.002, .0022)], 32, tuple(v*1.15 for v in T), V(o, (0, y, 0)))
    H_ = [(.2120, -.0330), (.2260, -.0430), (.2360, -.0580), (.2330, -.0790), (.2150, -.0935), (.1880, -.0995), (.1500, -.1000), (.1180, -.0950), (.0960, -.0820), (.0840, -.0675)]; tube(g, 'bronze', [at((0, y, z)) for y, z in H_], [.0075, .0068, .0066, .0070, .0078, .0084, .0084, .0076, .0074, .0080], 10, T, squash=1.18, wide=(0, 0, 1)); ball(g, 'bronze', at((0, .2385, -.0590)), .0062, tuple(v*1.1 for v in T), 1.5, (0, .5, -1), 8, 5)
    for s in (-1, 0, 1): ball(g, 'bronze', at((s*.0100, .0800-.0060*(s == 0), -.0660)), .0085, tuple(v*1.08 for v in T), 1.7, N((s*.75, -1 if s == 0 else -.35, .10)), 7, 5)
# the lyre: as sources/objects/lyre.glb (.62 high, .32 across; strings to the front), a little shallower in the shell. Heights of the bridge and of the bar, and how far the strings stand forward there
LY = dict(bridge=(.106, .0665), bar=(.537, .0385), tail=(.012, .0500), low=.0340, high=.0720)
def lyre_string(i, y):
    """a point of string i (0 at the player's left .. 6) at height y"""
    u = 1-i/3; (y0, z0), (y1, z1) = LY["bridge"], LY["bar"]; w = (y-y0)/(y1-y0); return (u*(LY["low"]+(LY["high"]-LY["low"])*w), y, z0+(z1-z0)*w)
def lyre(g):
    """seven strings of gut over a tortoise shell with a hide face, two curved arms of wood, a bar with pegs, a red wrist strap on the outer arm; origin under the shell, front towards +z, x towards the player's left"""
    q = g.rng; T = (.86, .60, .40); A_, B_ = .1215, .1555; C_ = .160; zf = .0440; seg = 44
    rim = lambda a, k=1.: (A_*k*math.cos(a)*(1-.05*math.sin(a)), C_+B_*k*math.sin(a))
    scutes = [(0, C_+d, 1.) for d in (-.125, -.065, 0, .065, .125)]+[(s*.060, C_+d, 1.) for s in (-1, 1) for d in (-.090, -.030, .032, .090)]+[(s*.108*math.cos(b), C_+.142*math.sin(b), 1.) for s in (-1, 1) for b in (-1.2, -.8, -.4, 0, .4, .8, 1.2)]
    def back(a, k):                 # the shell: k 1 at the rim .. 0 at the crown
        x, y = rim(a, k); z = zf-.115*(1-k**3.2)**.62; d = sorted(math.hypot(x-c[0], (y-c[1])*.95) for c in scutes); e = d[1]-d[0]; gro = math.exp(-(e/.0055)**2); return (x*(1-.03*gro*(k > .3)), y, z+.0026*gro), gro, d[0]
    R_ = [1., .985, .96, .92, .86, .78, .68, .57, .45, .33, .21, .10, 0]; CH = (0, 0, 0)
    for i in range(len(R_)-1):
        for j in range(seg):
            e = [(j, i), (j+1, i), (j+1, i+1), (j, i+1)]; e = e if R_[i+1] > 0 else e[:3]; w = [back(a/seg*6.2832, R_[b]) for a, b in e]; tn = []
            for (p, gro, d) in w: m = .5+.5*math.sin(p[0]*190+math.sin(p[1]*120)*2.)*math.sin(p[1]*150+p[0]*60); m = m*m*(1-gro); tn.append((.115+.62*m, .062+.27*m, .036+.060*m))
            g.poly('D', 'marble', [p[0] for p in w], [(p[0][0]/1.6, p[0][1]/1.6) for p in w], [CH]*len(w), tn, S(K(V(w[0][0], w[2][0]), .5), (0, C_, zf-.03)), True, True)
    G = []                          # the hide: drawn over the edge, a little hollow
    for k in (1.012, 1.018, 1.0, .97, .85, .6, .3, .001): G.append([(lambda p: (p[0], p[1], zf+(-.012 if k == 1.012 else -.004 if k == 1.018 else .0022 if k == 1.0 else .0030-.0030*(1-k*k))))(rim(j/seg*6.2832, k)) for j in range(seg+1)])
    hide = lambda i, j: .80+.16*min(1, i/3)+.05*math.sin(j*.9+i*1.7)*math.sin(i*2.1+j*.35)
    sheet(g, 'stucco', G[::-1], .0014, (.86, .74, .55), shade=lambda i, j: hide(len(G)-1-i, j), rim=False)
    lace = [(lambda p, j: (p[0], p[1], zf-.0045-.0105*(j % 2)))(rim(j/52*6.2832, 1.020+.004*(j % 2)), j) for j in range(53)]; tube(g, 'linen', lace, .0011, 4, (.70, .52, .34), False)
    for s in (1, -1):               # arms: out of the shell, out and in again, tips turned out
        P = [(.074, .262, .004), (.098, .290, .013), (.126, .325, .017), (.142, .365, .0165), (.144, .405, .0155), (.134, .445, .0145), (.120, .485, .0135), (.1115, .525, .0130), (.112, .555, .0120), (.119, .585, .0105), (.129, .608, .0085), (.133, .616, .0080)]; tube(g, 'wood_fine', [(s*x, y, z) for x, y, z in P], [.0150, .0165, .0165, .0158, .0150, .0142, .0135, .0130, .0122, .0110, .0092, .0055], 12, g.vary(T, .05), squash=.92, wide=(0, 0, 1))
    y1, z1 = LY["bar"]; zb = z1-.0205; tube(g, 'wood_fine', [(x, y1, zb) for x in (-.159, -.156, -.10, 0, .10, .156, .159)], [.0125, .0155, .0158, .0155, .0158, .0155, .0125], 10, tuple(v*.92 for v in T)); m = lambda x, y, z, r, n_=5: tube(g, 'linen', [(x+.0008*math.sin(t*3), y+(.0172)*math.cos(t), z+.0172*math.sin(t)) for t in [i/12*2*6.2832 for i in range(13)]], r, n_, (.86, .76, .58), False)
    for i in range(7):
        a, b = lyre_string(i, y1), lyre_string(i, LY["bridge"][0]); tt = LY["tail"]; t0 = (b[0]*.62, tt[0]+.0040, tt[1]); tube(g, 'linen', [(a[0], a[1]+.004, a[2]-.0045), a, b, t0], .00095, 4, (1.02, .92, .72), False)
        turned(g, 'wood_fine', [(0, -.004), (.0042, -.002), (.0040, .010), (.0058, .015), (.0052, .021), (0, .0225)], 7, tuple(v*.70 for v in T), fn=lambda p, a=a, i=i: (a[0]+.0062+p[0]*(1.25 if i % 2 else .9), y1+.0045+p[2], zb+.013+p[1])); m(a[0], y1, zb, .0012, 4)
    yb, zz = LY["bridge"]; tube(g, 'wood_fine', [(x, yb-.003, zf+.0095) for x in (-.054, -.050, 0, .050, .054)], [.0055, .0095, .0088, .0095, .0055], 8, tuple(v*.82 for v in T), squash=.62, wide=(0, 0, 1)); tube(g, 'wood_fine', [(x, .0085-.0020*(1-(x/.03)**2), .0465) for x in (-.032, -.029, 0, .029, .032)], [.0045, .0080, .0085, .0080, .0045], 8, tuple(v*.78 for v in T))
    if STRAP: ring = STRAP+STRAP[:2]; sheet(g, 'linen', [[V(p, K(d, w)) for w in (-.0085, 0, .0085)] for p, d in ring], .0022, (.62, .13, .10))
STRAP = [((-0.0509, 0.3133, -0.0641), (0.00, 0.83, 0.56)), ((-0.0276, 0.3211, -0.0518), (0.01, 0.86, 0.51)), ((-0.0043, 0.3289, -0.0396), (0.01, 0.90, 0.44)), ((0.0189, 0.3367, -0.0274), (0.02, 0.93, 0.36)), ((0.0422, 0.3445, -0.0151), (0.03, 0.96, 0.28)), ((0.0655, 0.3524, -0.0029), (0.03, 0.98, 0.20)), ((0.0887, 0.3602, 0.0094), (0.04, 0.99, 0.12)), ((0.1120, 0.3680, 0.0216), (0.05, 1.00, 0.04)), ((0.1353, 0.3758, 0.0338), (0.05, 1.00, -0.02)), ((0.1425, 0.3755, 0.0353), (0.05, 1.00, -0.02)), ((0.1498, 0.3751, 0.0338), (0.05, 1.00, -0.02)), ((0.1559, 0.3747, 0.0297), (0.05, 1.00, -0.02)), ((0.1600, 0.3743, 0.0236), (0.05, 1.00, -0.02)), ((0.1615, 0.3741, 0.0163), (0.05, 1.00, -0.02)), ((0.1600, 0.3739, 0.0090), (0.05, 1.00, -0.02)), ((0.1559, 0.3740, 0.0029), (0.05, 1.00, -0.02)), ((0.1497, 0.3742, -0.0012), (0.05, 1.00, -0.02)), ((0.1258, 0.3702, -0.0173), (0.04, 1.00, 0.06)), ((0.1018, 0.3663, -0.0333), (0.04, 0.99, 0.15)), ((0.0779, 0.3623, -0.0494), (0.03, 0.97, 0.23)), ((0.0540, 0.3584, -0.0654), (0.02, 0.95, 0.32)), ((0.0300, 0.3544, -0.0814), (0.02, 0.92, 0.40)), ((0.0061, 0.3505, -0.0975), (0.01, 0.88, 0.48)), ((-0.0179, 0.3465, -0.1135), (0.00, 0.84, 0.55)), ((-0.0280, 0.3481, -0.1159), (0.00, 0.83, 0.56)), ((-0.0393, 0.3484, -0.1163), (0.00, 0.83, 0.56)), ((-0.0505, 0.3472, -0.1145), (0.00, 0.83, 0.56)), ((-0.0600, 0.3444, -0.1103), (0.00, 0.83, 0.56)), ((-0.0672, 0.3404, -0.1043), (0.00, 0.83, 0.56)), ((-0.0712, 0.3344, -0.0954), (0.00, 0.83, 0.56)), ((-0.0714, 0.3278, -0.0857), (0.00, 0.83, 0.56)), ((-0.0677, 0.3223, -0.0774), (0.00, 0.83, 0.56)), ((-0.0611, 0.3174, -0.0702), (0.00, 0.83, 0.56))]      # (point, the band's width direction) round the left wrist and the outer arm, as play_lyre in tools/person/31_dinner.py holds it
def plectrum(g):
    """bone: a leaf-shaped blade at the lower end of a thin rod with a knob; the hand holds the rod just above the blade, tip at y -.046"""
    T = (1.02, .92, .74); G = [[(w*h, y, .0004+.0010*(1-w*w)*0) for w in (-1, 0, 1)] for y, h in ((-.0460, .0006), (-.0420, .0032), (-.0340, .0064), (-.0240, .0072), (-.0140, .0048), (-.0060, .0028))]; sheet(g, 'stucco', G, .0022, T); turned(g, 'stucco', [(0, -.0120), (.0022, -.0100), (.0032, .000), (.0031, .030), (.0026, .062), (.0040, .066), (.0040, .069), (.0027, .072), (.0046, .077), (.0030, .082), (0, .083)], 9, T); tube(g, 'linen', [(0, .064, .0042), (.0042, .064, 0), (0, .064, -.0042), (-.0042, .064, 0), (0, .064, .0042), (.004, .050, .008), (.007, .030, .011), (.008, .012, .010)], .0010, 4, (.62, .13, .10), False)
PIPE = (.176, -.244)                # the reed's tip and the foot end
def pipe(g, sg):
    """one of a pair of tibiae: boxwood with bronze rings, a cane reed and two bulbs at the top; holes towards +z"""
    T = BOX; r = lambda y: .0084+.0008*max(0, (-y-.10)/.144)
    turned(g, 'straw', [(0, .176), (.0030, .1758), (.0040, .168), (.0036, .156), (.0050, .146)], 10, (1.05, .86, .50)); turned(g, 'linen', [(.0050, .1465), (.0058, .149), (.0056, .153), (.0042, .155)], 10, (.62, .13, .10)); turned(g, 'wood_fine', [(.0050, .1470), (.0082, .1445), (.0108, .1350), (.0084, .1255), (.0112, .1150), (.0086, .1040)][::-1], 14, T)
    ys = [.104, .050, .0]+[-.050, -.100, -.150, -.200, -.236]; turned(g, 'wood_fine', ([(r(y), y) for y in ys]+[(.0098, -.2400), (.0102, -.2430), (.0092, -.2440), (.0062, -.2436), (.0052, -.2300)])[::-1], 14, T); turned(g, 'stucco', [(0, -.232), (.0056, -.232)], 9, (.04, .03, .025))
    for y, h in ((.1020, .0050), (.0650 if sg > 0 else .0720, .0035), (-.0720, .0045), (-.1180 if sg > 0 else -.1300, .0035), (-.1900, .0050), (-.2380, .0040)): b = r(y); turned(g, 'bronze', [(b-.0004, -h), (b+.0014, -h*.8), (b+.0017, 0), (b+.0014, h*.8), (b-.0004, h)], 16, tuple(v*1.12 for v in BRONZE), (0, y, 0))
    for y in (.034, .011, -.012, -.035, -.092, -.158):
        b = r(y)+.0003; F_ = [(.0032*math.cos(t), y+.0038*math.sin(t)) for t in [i*.7854 for i in range(8)]]; g.poly('D', 'stucco', [(x, v, math.sqrt(b*b-x*x)) for x, v in F_], [(0, 0)]*8, [(0, 0, 0)]*8, (.035, .025, .02), (0, 0, 1), True, False)
def pipe_r(g): pipe(g, 1)
def pipe_l(g): pipe(g, -1)
TAPER = .158                        # its tip
def taper(g):
    """a thin wax taper, held near its lower end; the wick ends at y .158"""
    T = (1.10, .92, .60); P = [(0, -.074, .0006), (0, -.070, .0004), (0, -.02, 0), (.0004, .03, 0), (.0012, .08, .0006), (.0012, .125, .0004), (.0004, .1440, .0002), (.0002, .1490, .0001)]; tube(g, 'stucco', P, [.0022, .0033, .0033, .0031, .0030, .0029, .0027, .0012], 8, T); tube(g, 'linen', [(.0002, .1480, .0001), (.0001, .1535, 0), (0, TAPER, 0)], [.0009, .0010, .0007], 5, (.10, .08, .07), False)
    for y, a, l in ((.118, .6, .020), (.128, 2.9, .012)): tube(g, 'stucco', [(.0030*math.cos(a), y+l*.5, .0030*math.sin(a)), (.0033*math.cos(a), y, .0033*math.sin(a)), (.0036*math.cos(a), y-l*.5, .0036*math.sin(a))], [.0006, .0011, .0014], 5, T)
ALL = dict(mensa=mensa, olives=olives, breadcheese=breadcheese, eggs=eggs, pears=pears, broom=broom, scroll=scroll, tablets=tablets, stylus=stylus, knife=knife, ladle=ladle, tray=tray, bowl=bowl, spoon=spoon, cup=silver_cup, beaker=beaker, cloth=cloth, needle=needle, mending=mending, comb=comb, lantern=lantern, staff=staff, crook=crook, hook=hook, basket=basket, stick=stick, basket_empty=basket_empty, basket_pulp=basket_pulp, amphora=amphora, shovel=shovel, shovel_pulp=shovel_pulp, fork=fork, fork_hay=fork_hay, goad=goad, grains=grains, hookknife=hookknife, bunch=bunch, shears_l=shears_l, shears_r=shears_r, rake=rake, hoe=hoe, sprinkler=sprinkler, seedbowl=seedbowl, jug=jug, lyre=lyre, plectrum=plectrum, pipe_r=pipe_r, pipe_l=pipe_l, taper=taper)
def build(loose):
    for n, f in ALL.items(): f(loose(n))
if __name__ == "__main__":
    import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../proof")); from kit import Kit
    def loose(n): L[n] = Kit(); return L[n]
    L = {}; build(loose)
    for n, g in L.items(): p = [q for h in g.groups.values() for q in h["p"]]; print("%-9s %5d triangles  %s" % (n, sum(len(f)-2 for h in g.groups.values() for f in h["f"]), " ".join("%s %.3f..%.3f" % ("xyz"[i], min(q[i] for q in p), max(q[i] for q in p)) for i in range(3)) if p else ""))
