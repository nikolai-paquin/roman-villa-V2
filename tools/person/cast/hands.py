"""hands.py (WHO, PERSON_SRC set): what makes skin on a hand read as a hand, painted over the limbs' pictures: folds over the knuckles, folds inside the fingers, the lines of the palm, tendons, redder knuckles, smoother nails, shade inside the fist. Sizes in millimetres on the real skin.
The pictures as 05_skin.py left them are kept beside them (*_plain.png), so this can run again."""
import sys, os, hashlib, json, warnings; warnings.filterwarnings("ignore", "..* encountered in matmul"); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np; from PIL import Image; from skinlib import *; from atlas import fill; from scipy.ndimage import label; from scipy.spatial import cKDTree
T = os.path.join(SRC, "tex"); MARK = os.path.join(T, "hands.json"); sha = lambda p: hashlib.sha1(open(p, "rb").read()).hexdigest(); old = json.load(open(MARK)) if os.path.exists(MARK) else {}
def plain(n):
    p, q = (os.path.join(T, "skin_limbs_%s%s.png" % (n, e)) for e in ("", "_plain"))
    if not os.path.exists(q) or old.get(n) != sha(p): Image.open(p).save(q)      # freshly painted skin: this is the plain picture now
    return Image.open(q).convert("RGB")
col, nrm_, rgh, occ = (plain(n) for n in ("color", "normal", "rough", "ao")); size = col.size[0]; s = Sheet("limbs", size); sk = s.sk; H = sk.H; ix = sk.ix; G = lambda x, w: np.exp(-.5*(x/w)**2)
unit = lambda v: v/np.linalg.norm(v); h = np.zeros(s.n); dark = np.zeros(s.n); red = np.zeros(s.n); gloss = np.zeros(s.n); hollow = np.zeros(s.n); rip = s.noise(.006, 51, 2); rip2 = s.noise(.0022, 52, 1); FF = ("index", "middle", "ring", "pinky"); rg = np.random.default_rng(int(hashlib.sha1(os.environ["WHO"].encode()).hexdigest()[:6], 16))
for k in "lr":
    hb = H[ix["hand_"+k]]; kn = [H[ix["%s_01_%s" % (f, k)]] for f in FF]; f0 = unit(np.mean(kn, 0)-hb); a0 = kn[0]-kn[3]; a0 = unit(a0-f0*(a0@f0)); n0 = np.cross(a0, f0)*(-1 if k == "l" else 1); mm = (s.P-hb)*1e3; F, A = mm@f0, mm@a0; back = sstep(.05, .5, -(s.N@n0)); palm = sstep(.05, .5, s.N@n0); hand = s.W([n for n in sk.names if n.endswith("_"+k) and n.split("_")[0] in ("hand",)+FF+("thumb",)])
    for f in FF+("thumb",):
        on = np.clip(s.W(["%s_0%d_%s" % (f, j, k) for j in (1, 2, 3)])*1.6, 0, 1); near = np.where((on > .02) | ((hand > .3) & (F > 60)))[0]; P = s.P[near]; J = [H[ix["%s_0%d_%s" % (f, j, k)]] for j in (1, 2, 3)]+[sk.tail[ix["%s_03_%s" % (f, k)]]]; L = [np.linalg.norm(J[i+1]-J[i]) for i in range(3)]
        for j in (1, 2, 3):
            b = ix["%s_0%d_%s" % (f, j, k)]; R = sk.rest[b, :3, :3]; flex = R[:, 0]; up = R[:, 2]; c = s.P[s.W(["%s_0%d_%s" % (f, j, k)]) > .7].mean(0)-J[j-1]; before = J[j-1]-(J[j-2] if j > 1 else hb); along = unit(unit(before)+unit(J[j]-J[j-1])); side = unit(flex-along*(flex@along)); dors = np.cross(side, along); tip_ = unit(J[3]-J[2]); dors = dors if (dors@n0 < 0) == (f != "thumb") or f != "thumb" else dors
            if f != "thumb": dors = dors if dors@n0 < 0 else -dors
            else: dors = -dors if (s.N[np.where(s.W(["thumb_03_"+k]) > .8)[0]]*0+dors)[0]@unit(np.cross(a0, f0)*0+unit(a0*1.-n0*.35)) < 0 else dors      # the nail side of the thumb looks away from the palm and up
            d = (P-J[j-1])*1e3; y, x = d@along, d@side; Nn = s.N[near]; top, low = sstep(.15, .65, Nn@dors), sstep(.15, .65, -(Nn@dors)); w = on[near] if j > 1 else np.maximum(on[near], .9*hand[near]); big = dict(index=1., middle=1.05, ring=.95, pinky=.80, thumb=1.15)[f]; wob = rip[near]*.55+rip2[near]*.25+.010*x*x/big
            if j == 2 or (j == 3 and f != "thumb") or (j == 3 and f == "thumb"):
                big_ = j == 2 or f == "thumb"; lines = (-5.4, -2.8, -.2, 2.5, 5.0) if big_ else (-1.9, .3, 2.4); reach = 5.6*big if big_ else 3.4*big
                fold = sum(G(y-l*big-wob*(.7+.3*np.cos(i*2.1+j)), .52)*(1 if i % 2 == 0 else .7) for i, l in enumerate(lines))*G(x, 5.4*big)*top*w; h[near] -= .20*np.clip(fold, 0, 1.2); dark[near] += .24*np.clip(fold, 0, 1); pad = G(y, reach)*G(x, 6.*big)*top*w; h[near] += .22*pad; red[near] += .55*pad
            if j == 1 and f != "thumb": pad = G(y-1, 6.5)*G(x, 6.)*top*w; h[near] += .45*pad; red[near] += .40*pad; fold = sum(G(y-l-wob, .6) for l in (-3.6, -.6, 2.4))*G(y, 5.)*G(x, 5.)*top*w; h[near] -= .10*fold; dark[near] += .10*fold
            # inside: two folds at the middle joint, one at the last, two where the finger leaves the palm
            ins = (-1.5, 1.3) if j == 2 else (0.,) if j == 3 else ((.42*L[0]*1e3-1.2, .42*L[0]*1e3+1.5) if f != "thumb" else ())
            for l in ins: q = G(y-l-.35*wob, .55)*G(x, 7.5*big)*low*w; h[near] -= .30*q; dark[near] += .30*q
            hollow[near] = np.maximum(hollow[near], .42*low*on[near]*(sstep(1., .3, y/(L[2]*1e3)) if j == 3 else 1))
            if j == 3: t = y/(L[2]*1e3); nail = sstep(.34, .44, t)*sstep(5.6*big, 4.4*big, np.abs(x))*sstep(.45, .8, Nn@dors)*on[near]; gloss[near] = np.maximum(gloss[near], nail)
    # palm
    p2 = np.stack([F, A], 1); mid = palm*hand*(1-np.clip(s.W(["%s_0%d_%s" % (f, j, k) for f in FF for j in (2, 3)]), 0, 1))
    for line, w_, d_ in ((((82, -36), (88, -20), (93, -4), (99, 12)), .62, 1.), (((84, 35), (80, 20), (72, 2), (60, -20)), .58, .9), (((86, 34), (78, 20), (62, 9), (42, 5), (22, 8), (12, 10)), .66, 1.1), (((30, -2), (52, -4), (74, -2)), .5, .45), (((6, -18), (8, 0), (5, 18)), .6, .8), (((1, -18), (2, 0), (0, 18)), .55, .6)):
        D, at = polyline_dist(p2+np.stack([rip, rip2], 1)*.6, spline(line)); q = G(D, w_)*mid*d_*np.clip(4*at, .25, 1)*np.clip(4*(1-at), .2, 1); h -= .34*q; dark += .30*q
    hollow = np.maximum(hollow, .36*mid*sstep(20, 45, F))
    # tendons run from the wrist to the knuckles
    bk = back*hand
    for i, f in enumerate(FF): b = kn[i]-hb; e = np.array([b@f0, b@a0])*1e3; line = [np.array([12., 2.+3.*(1.5-i)]), np.array([12., 2.+3.*(1.5-i)])*.5+e*.5+np.array([0, 1.]), e-np.array([6., 0])]; D, at = polyline_dist(p2, spline(line)); q = G(D, 2.0)*bk*sstep(.10, .45, at)*sstep(1., .90, at); h += .42*q; red += .06*q; dark += .05*G(np.abs(D)-4.6, 1.6)*bk*sstep(.3, .6, at)*sstep(1., .9, at)
    web = G(F-94, 7)*bk; fine = s.noise(.0016, 77+ord(k), 1); h += .05*fine*bk
c = lin(s.vals(np.asarray(col, np.float32)/255)); tint = lambda c, t, a: c*(1+(np.array(t)-1)*np.clip(a, 0, 1)[:, None]); c = tint(c, (.985, .80, .74), red*.62); c = tint(c, (.30, .22, .20), dark); c = tint(c, (1.10, 1.06, 1.05), gloss*.5)
n1 = s.vals(np.asarray(nrm_, np.float32)/255)*2-1; n2 = s.normal(h); n = np.stack([n1[:, 0]/np.maximum(n1[:, 2], .2)+n2[:, 0]/n2[:, 2], n1[:, 1]/np.maximum(n1[:, 2], .2)+n2[:, 1]/n2[:, 2], np.ones(s.n)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); r = s.vals(np.asarray(rgh, np.float32)/255)[:, 0]; r = np.clip(r-.16*gloss+.03*np.clip(dark, 0, 1), .22, .9)
# the hand and the forearm are two pieces of the picture with points of different size: near the edge between them both go over into one soft average taken in space, so no glove ends at the wrist
lab, _ = label(s.mask); lab = lab[s.ij]; isl = np.bincount(lab, s.W([n_ for n_ in sk.names if n_.split("_")[0] in ("hand",)+FF+("thumb",)])) / np.maximum(np.bincount(lab), 1); handy = isl[lab] > .5; z_ = s.W([n_ for n_ in sk.names if n_.split("_")[0] in ("hand", "lowerarm")]) > .3; hi, lo = np.where(handy & z_)[0], np.where(~handy & z_)[0]
for sg in (1, -1):
    hi_, lo_ = hi[s.P[hi, 0]*sg > 0], lo[s.P[lo, 0]*sg > 0]; dh, dl = cKDTree(s.P[lo_]).query(s.P[hi_], distance_upper_bound=.05)[0], cKDTree(s.P[hi_]).query(s.P[lo_], distance_upper_bound=.05)[0]; ih, il = hi_[dh < .05], lo_[dl < .05]; both = np.r_[ih, il]; w_ = np.r_[1-sstep(.002, .042, dh[dh < .05]), 1-sstep(.012, .048, dl[dl < .05])]; ar = s.area[s.t[both]]
    rgn = np.random.default_rng(1); pick = rgn.choice(len(both), 6000, p=ar/ar.sum()); T6 = cKDTree(s.P[both][pick]); d6, i6 = T6.query(s.P[both], k=60); g6 = np.exp(-.5*(d6/.007)**2); g6 /= g6.sum(1, keepdims=True)+1e-12
    for arr in (c, r[:, None]): m_ = np.einsum("nk,nkj->nj", g6, arr[both][pick][i6]); arr[both] = arr[both]*(1-w_[:, None])+m_*w_[:, None]
    n[both, :2] *= 1-.85*w_[:, None]
n /= np.linalg.norm(n, axis=1, keepdims=True); o_ = s.vals(np.asarray(occ.resize((size, size), Image.LANCZOS), np.float32)/255)[:, 0]*(1-hollow)      # the inside of a hand is in its own shade nearly always
put = lambda im, n_: (Image.fromarray((np.clip(im, 0, 1)*255+.5).astype(np.uint8)).save(os.path.join(T, "skin_limbs_%s.png" % n_)))
put(srgb(s.bleed(c)), "color"); put(fill(s.img(n*.5+.5), s.mask), "normal"); put(np.repeat(fill(s.img(r), s.mask)[..., None], 3, 2), "rough"); put(np.repeat(fill(s.img(o_), s.mask)[..., None], 3, 2), "ao"); json.dump({n_: sha(os.path.join(T, "skin_limbs_%s.png" % n_)) for n_ in ("color", "normal", "rough", "ao")}, open(MARK, "w")); print("HANDS", os.environ["WHO"], "height mm", np.percentile(h, [.5, 50, 99.5]).round(2), "mm a point %.2f" % (1/np.median(s.pxmm[h != 0])))
