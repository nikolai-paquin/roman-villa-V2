"""hairdo.py: long hair, built on the canonical head (CANON=1): combed locks as slim solid ribbons, rolls and knots as twisted tubes, a few loose cards at the hairline.
KK["do"]: parted (centre parting, tied up at the back) | bound (parting, high knot behind the crown; the ribbon comes from feast.py) | roll (roll over the forehead, low knot) | nodus (one puff above the middle of the brow, a flat plait from it over the crown, waves over the ears, low knot) | scarf (parted front under a headscarf, plait starts at the nape)
-> parts/hairdo.pkl, hair.pkl, scarf.pkl; tex/hairdo_{color,normal,rough,ao}.png"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np; from anim import *; from partlib import *; import hairline as hl; from scipy.spatial import cKDTree; from scipy.interpolate import CubicSpline; from scipy.ndimage import gaussian_filter, gaussian_filter1d; from PIL import Image
KK = hl.KK; DO = KK["do"]; s = S(); rg = np.random.default_rng(KK["seed"]); C0 = np.array([0, -.035, 1.630]); ss = hl.sstep; TEXD = os.path.join(SRC, "tex"); LANES = 8
f = s.faces[(s.body[s.faces][:, :, 2].mean(1) > 1.48) & (np.abs(s.body[s.faces][:, :, 0]).max(1) < .11)]; t3 = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); q_ = np.cross(s.body[t3[:, 1]]-s.body[t3[:, 0]], s.body[t3[:, 2]]-s.body[t3[:, 0]]); a_ = np.linalg.norm(q_, axis=1); i_ = rg.choice(len(t3), 160000, p=a_/a_.sum()); u_ = rg.random((160000, 2)); m_ = u_.sum(1) > 1; u_[m_] = 1-u_[m_]
P = s.body[t3[i_, 0]]*(1-u_.sum(1))[:, None]+s.body[t3[i_, 1]]*u_[:, :1]+s.body[t3[i_, 2]]*u_[:, 1:]; PN = (q_/a_[:, None])[i_]; out = ((P-C0)*PN).sum(1) > 0; P, PN = P[out], PN[out]
unit = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-12); D3 = unit(P-C0); RA = np.linalg.norm(P-C0, axis=1); ear = (np.abs(P[:, 0]) > .0705) & (P[:, 2] < 1.625) & (P[:, 1] > -.070) & (P[:, 1] < -.012); TS = cKDTree(D3[~ear]); RS = RA[~ear]; TE = cKDTree(D3[ear]); RE = RA[ear]
def radius(d, over=True):
    """distance from the head's middle to the skull; over the upper ear the ear itself counts"""
    _, i = TS.query(d, k=30); r = RS[i].mean(1); e, j = TE.query(d, k=12); r2 = np.where(e < .035, RE[j], 0).max(1); return np.maximum(r, r2-.0010) if over else r
HA = np.abs(hl.azimuth(P)); HAs = hl.azimuth(P); HE = hl.edge(P)
def E(az, up=0.):
    """unit direction of the hairline at an azimuth, up metres inside the hair"""
    m = (np.abs(HAs-az) < 4) & (np.abs(HE-up) < .004) & ~ear; m = m if m.sum() > 5 else (np.abs(HAs-az) < 9) & (np.abs(HE-up) < .008); return unit(P[m].mean(0)-C0)
ang = lambda az, el: np.array([np.sin(np.radians(az))*np.cos(np.radians(el)), -np.cos(np.radians(az))*np.cos(np.radians(el)), np.sin(np.radians(el))]); 
def mix(a, b, t):
    """part of the way round the head from a to b"""
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); w = np.arccos(np.clip(a@b, -1, 1)); return unit(a*np.sin((1-t)*w)+b*np.sin(t*w)) if w > 1e-3 else a
B, TAN = Build(), []
def lane_uv(l, a, v): return np.stack([(l+.04+.92*a)/LANES, v], -1)
def lock(ctrl, width, h, n=16, kn=None, taper=(1, .55), thick=.0027, v1=1., wave=.0012, w="head"):
    """a combed lock through the given directions; width metres, h height above the skull along it (list)"""
    c = np.array(ctrl); kn = np.linspace(0, 1, len(c)) if kn is None else kn; t = np.linspace(0, 1, n); T_ = np.linspace(0, 1, 160); d = unit(CubicSpline(kn, c, bc_type="natural")(T_)) if len(c) > 2 else unit(c[0]*(1-T_)[:, None]+c[1]*T_[:, None]); q = np.r_[0, np.cumsum(np.arccos(np.clip((d[1:]*d[:-1]).sum(1), -1, 1)))]; d = unit(np.stack([np.interp(t*q[-1], q, d[:, k]) for k in range(3)], 1)); r = radius(d); r = np.maximum(gaussian_filter1d(r, 1.2, mode="nearest"), r-.001); hh = np.interp(t, np.linspace(0, 1, len(h)), h); hh = hh*(1-.80*np.clip(gaussian_filter1d(r-radius(d, False), 1.0, mode='nearest')/.006, 0, 1)); p = C0+d*(r+hh)[:, None]; tg = unit(np.gradient(p, axis=0)); nn = unit(d-tg*(d*tg).sum(1, keepdims=True)); sd = np.cross(tg, nn); wv = wave*np.sin(t*7+rg.uniform(0, 6)); p = p+sd*wv[:, None]; ww = width*np.interp(t, [0, .25, 1], [.85, 1, 1])*np.interp(t, [0, 1], taper); prof = [(-.5, -.0030), (-.34, thick*.62), (0, thick), (.34, thick*.62), (.5, -.0030)]; l = rg.integers(LANES); fl = rg.random() < .5
    V = np.concatenate([p+sd*(a*ww)[:, None]+nn*(b_*np.interp(t, [0, .12, 1], [.35, 1, 1]))[:, None] for a, b_ in prof]); UV = np.concatenate([lane_uv(l, np.full(n, .5+(a if fl else -a)), .01+.98*t*v1) for a, _ in prof]); F = [(k*n+j, (k+1)*n+j, (k+1)*n+j+1, k*n+j+1) for k in range(4) for j in range(n-1)]; x = np.cross(V[F[n][1]]-V[F[n][0]], V[F[n][3]]-V[F[n][0]]); F = F if x@nn[1] > 0 else [q[::-1] for q in F]; B.add(V, F, UV, "hairdo", w); TAN.append((p, tg, nn)); return p
def tube(p, r, up, ns=10, twist=0., strands=0, vs=6., across=False, w="head", ridge=.12, cap=True):
    """twisted hair along a path; across=True: the hair runs round the tube (a roll) instead of along it"""
    p = np.asarray(p, float); n = len(p); r = np.broadcast_to(r, n); tg = unit(np.gradient(p, axis=0)); o = unit(up-tg*(up*tg).sum(1, keepdims=True)); b = np.cross(tg, o); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; V, UV = [], []; l = rg.integers(LANES-1)
    for j in range(ns+1):
        th = 2*np.pi*j/ns; g = 1+(ridge*np.cos(strands*(th-twist*L)) if strands else ridge*.5*np.sin(L*330+1.3*np.sin(L*120))*(1 if across else 0)); V.append(p+(o*np.cos(th)+b*np.sin(th))*(r*g)[:, None]); a = j/ns; UV.append(np.stack([(L*2.2+.013) % 8, np.full(n, .02+.96*a)], 1) if across else np.stack([(l+2*(a if a < .5 else 1-a)+.0)/LANES+twist*0*L, L*vs], 1))
    V, UV = np.concatenate(V), np.concatenate(UV); F = [(j*n+i, (j+1)*n+i, (j+1)*n+i+1, j*n+i+1) for j in range(ns) for i in range(n-1)]; x = np.cross(V[F[2][1]]-V[F[2][0]], V[F[2][3]]-V[F[2][0]]); F = F if x@(V[F[2][0]]-p[2]) > 0 else [q[::-1] for q in F]; nr = np.concatenate([o*np.cos(2*np.pi*j/ns)+b*np.sin(2*np.pi*j/ns) for j in range(ns+1)]); B.add(V, F, UV, "hairdo", w, n=nr if not strands else None)
    if cap: [B.add(np.vstack([p[e]+(p[e]-p[e2])*.4, V[[j*n+e % n for j in range(ns)]]]), [((0, 1+j, 1+(j+1) % ns) if e else (0, 1+(j+1) % ns, 1+j)) for j in range(ns)], np.tile([(l+.5)/LANES, .5], (ns+1, 1)), "hairdo", w) for e, e2 in ((0, 1), (-1, -2))]
def knot(k, nrm, R0, turns, r0, lift):
    """hair wound round itself: a flat spiral of a two-strand rope, ending in the middle"""
    nrm = unit(nrm); x = unit(np.cross([0, 0, 1.], nrm)); y = np.cross(nrm, x); ph = np.linspace(-.6, 2*np.pi*turns, int(26*turns)); q = np.linspace(0, 1, len(ph)); Rr = R0*(1-.80*q**1.5); p = k+(x*np.cos(ph)[:, None]+y*np.sin(ph)[:, None])*Rr[:, None]+nrm*(lift*(.15+.85*q**.8))[:, None]; tube(p, r0*np.interp(q, [0, .1, .8, 1], [.6, 1, .95, .6]), nrm, 10, 75., 2, 5., ridge=.13)
def style_parted(K, crown=1., n=21, hmax=.0078):
    th0 = np.degrees(np.arcsin(E(0)[2]))
    for sg in (-1, 1):
        for i in range(n):
            q = i/(n-1); th = np.radians(th0+1+(128-th0)*q**.92); st = unit(np.array([sg*.035, -np.cos(th), np.sin(th)])); nat = lambda t: mix(st, K, t); pull = (1-q)**1.25; c1 = mix(nat(.26), E(sg*40, .0035), pull); c2 = mix(nat(.52), unit(E(sg*78, .010)+[0, 0, .05]), pull**.8); c3 = mix(nat(.78), unit(E(sg*122, .030)), pull); up = hmax*(.55+.45*np.sin(np.pi*min(1, q+.25)))*crown*rg.uniform(.85, 1.15); lock([st, c1, c2, c3, K], .0165*rg.uniform(.85, 1.2)*(1+.25*q), [.0012, up*.75, up, up*.85, .0075], 18, taper=(.75, .42))
def style_nape(K, lo=104, n=13, h=.0042):
    for sg in (-1, 1):
        for i in range(n): a = lo+(178-lo)*i/(n-1); lock([E(sg*a, .001), mix(E(sg*a, .001), K, .5), K], .0135*rg.uniform(.85, 1.2), [.0008, h*rg.uniform(.8, 1.2), h+.003], 10, taper=(1, .45))
ribbon_tie = None
if DO == "parted":
    K = ang(180, 6); style_nape(K); style_parted(K, 1.15); r = radius(K[None])[0]; k = C0+K*(r+.008); knot(k, K+[0, 0, .25], .0225, 1.75, .0125, .020)
elif DO == "bound":
    K = ang(180, 27); style_nape(K, 104, 13, .0046); style_parted(K, 1.05); r = radius(K[None])[0]; k = C0+K*(r+.012); knot(k, K+[0, 0, .15], .0275, 2.1, .0145, .026)
elif DO == "nodus":
    K = ang(180, -17); style_nape(K, 100, 11); xs_ = np.linspace(-1, 1, 39); azs = 90*np.sign(xs_)*np.abs(xs_)**1.15
    for a in azs:      # combed back from the hairline in two soft waves, over the tops of the ears
        sd = abs(a)/90; sg = np.sign(a) if a else 1; b = E(a, .0005); top_ = unit(ang(180, 76)*(1-sd)+mix(unit(b+[0, 0, .25]), K, .5)*sd); via = lambda t: mix(b, top_, t/.5) if t < .5 else mix(top_, K, (t-.5)/.5); c = [b, unit(b+[0, 0, .10+.05*(1-sd)]), mix(via(.45), unit(E(sg*88, .020)), .42*sd), mix(via(.74), unit(E(sg*125, .035)), .35*sd), K]; hw = .0105*(.7+.5*sd); lock(c, .0158*(1+1.15*(1-sd)**2)*rg.uniform(.95, 1.2), [.0008, hw*rg.uniform(.92, 1.08), hw*.62, hw*.95, .0075], 14, taper=(1.05, .42))
    # the puff: hair drawn forward, folded back on itself; broad in the middle, closed at both sides
    aa = np.linspace(-27, 27, 25); q = np.abs(aa)/27; dd = np.array([unit(E(a, .001)+[0, 0, .100-.012*(a/27)**2]) for a in aa]); dd = unit(gaussian_filter1d(dd, 2, axis=0, mode="nearest")); rr = .0055+.0155*np.sqrt(np.clip(1-q**2.4, 0, 1)); p = C0+dd*(radius(dd)+rr*.60)[:, None]; tube(p, rr, dd, 12, across=True, ridge=.10)
    for a in np.linspace(-25, 25, 11): e = E(a, -.0008); lock([e, unit(e+[0, 0, .045]), unit(e+[0, -.02, .10])], .0150, [.0006, .0065, .0150], 8, taper=(1, .95), thick=.0030)
    top = unit(E(0, .001)+[0, .02, .24]); t_ = np.linspace(0, 1, 34); dp = np.array([mix(top, K, x) for x in t_*.93]); hp_ = np.interp(t_, [0, .1, .9, 1], [.012, .0135, .0125, .010]); base = C0+dp*(radius(dp)+hp_)[:, None]; Lp = np.r_[0, np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=1))]      # the plait
    for k_ in range(3): ph = Lp*2*np.pi/.040+k_*2*np.pi/3; sdv = np.array([1., 0, 0]); tube(base+sdv*(np.sin(ph)*.0085)[:, None]+dp*(np.sin(2*ph)*.0028)[:, None], .0052*np.interp(t_, [0, .1, .9, 1], [.7, 1, 1, .7]), dp, 7, ridge=.06, vs=5.)
    r = radius(K[None])[0]; k = C0+K*(r+.010); knot(k, K+[0, 0, .05], .0240, 1.9, .0130, .020)
elif DO == "roll":
    K = ang(180, -20); style_nape(K, 100, 13); xs_ = np.linspace(-1, 1, 47); azs = 88*np.sign(xs_)*np.abs(xs_)**1.25; base = [unit(E(a, .004)+[0, 0, .10+.07*np.cos(np.radians(a))]) for a in azs]
    for a, b in zip(azs, base):      # behind the roll everything runs straight back and down to the knot
        sd = abs(a)/88; c = [b, mix(mix(b, K, .35), unit(E(np.sign(a)*85 if a else 0, .02)), .30*sd), mix(b, K, .72), K]; c[2] = mix(c[2], unit(E(np.sign(a)*125, .035)) if abs(a) > 20 else c[2], .35*sd); lock(c, .0150*(1+.55*(1-sd)**2)*rg.uniform(.85, 1.2), [.006, .0075*rg.uniform(.85, 1.2), .0065, .0075], 18, taper=(1.05, .42))
    aa = np.linspace(-80, 80, 49); dd = np.array([unit(E(a, .001)+[0, 0, .055+.075*np.cos(np.radians(a))]) for a in aa]); dd = unit(gaussian_filter1d(dd, 3, axis=0, mode="nearest")); rr = .0088+.0080*np.cos(np.radians(aa*1.02))**1.2; p = C0+dd*(radius(dd)+rr*.62)[:, None]; tube(p, rr, dd, 14, across=True, ridge=.09)
    for a in np.linspace(-84, 84, 23): e = E(a, -.0005); lock([e, unit(e+[0, 0, .05])], .0165, [.0004, .0045], 6, taper=(1, 1), thick=.0028)      # combed up under the roll
    r = radius(K[None])[0]; k = C0+K*(r+.010); knot(k, K+[0, 0, .05], .0250, 1.9, .0135, .019)
elif DO == "scarf":
    K = ang(180, -26); style_nape(K, 118, 10); style_parted(K, 1.0, 19, .0066); r = radius(K[None])[0]
    # headscarf: over the crown from above the brow to the nape, ears free, tied under the plait
    NA, NB = 45, 22; a = np.linspace(-1, 1, NA); G = np.zeros((NB, NA, 3)); front = []
    for j, x in enumerate(a): az = x*96; e = E(az, .030*(1-abs(x)**2.2)+.012); front.append(unit(e+[0, .10*(1-abs(x)**3), .05*(1-x*x)]))
    front = unit(gaussian_filter1d(np.array(front), 1.5, axis=0, mode="nearest")); nap = np.array([unit(E(x*62+180 if x*62+180 <= 180 else x*62-180, .010)) for x in -a]); nap = unit(gaussian_filter1d(nap, 1.5, axis=0, mode="nearest"))
    for i in range(NB): t = i/(NB-1); mid = unit(front*(1-t)+nap*t+np.array([0, .10, .30])*np.sin(np.pi*t)*(1-.8*np.abs(a)[:, None]**2)); G[i] = mid
    dirs = G.reshape(-1, 3); rd_ = radius(dirs).reshape(NB, NA); tt = np.linspace(0, 1, NB)[:, None]; fold = .0016*np.sin(a*21+3*tt)*np.sin(np.pi*tt)+.0022*np.sin(a*11+1.2)*tt+.0010*np.sin(tt*26+a*6); H_ = .0150+fold; H_[0] -= .0015; X = C0+G*(gaussian_filter(rd_, 1.0, mode="nearest")+H_)[..., None]; SC = Build(); F = [(i*NA+j, i*NA+j+1, (i+1)*NA+j+1, (i+1)*NA+j) for i in range(NB-1) for j in range(NA-1)]; Q = X.reshape(-1, 3); x = np.cross(Q[F[NA*5][1]]-Q[F[NA*5][0]], Q[F[NA*5][3]]-Q[F[NA*5][0]]); F = F if x@G.reshape(-1, 3)[F[NA*5][0]] > 0 else [q[::-1] for q in F]; g = np.stack(np.meshgrid(np.linspace(.06, .94, NA), np.linspace(.95, .30, NB)), -1).reshape(-1, 2); SC.add(Q, F, g, "linen", "head")
    rim = [j for j in range(NA)]+[i*NA+NA-1 for i in range(1, NB)]+[(NB-1)*NA+j for j in range(NA-2, -1, -1)]+[i*NA for i in range(NB-2, 0, -1)]; k_ = len(rim); inn = Q[rim]-G.reshape(-1, 3)[rim]*.0100; P2 = np.vstack([Q[rim], inn]); Fe = [(i, (i+1) % k_, (i+1) % k_+k_, i+k_) for i in range(k_)]; cen = X.reshape(-1, 3).mean(0); x = np.cross(P2[Fe[5][1]]-P2[Fe[5][0]], P2[Fe[5][3]]-P2[Fe[5][0]]); Fe = Fe if x@(P2[5]-cen) > 0 else [q[::-1] for q in Fe]; SC.add(P2, Fe, np.vstack([g[rim], g[rim]*.98+.01]), "linen", "head"); SC.done("scarf")
B.done("hairdo")
# ---- loose cards along the hairline, combed the way the nearest lock runs
H = Build(); ap = np.concatenate([a for a, _, _ in TAN]); at = np.concatenate([b for _, b, _ in TAN]); T = cKDTree(ap); TP = cKDTree(P); ok = (HE > -.0012) & (HE < .0075) & ~ear & (P[:, 2] > 1.53); w = ok*1.; cand = rg.choice(len(P), min(9000, int(ok.sum())), replace=False, p=w/w.sum()); alive = np.ones(len(cand), bool); Tc = cKDTree(P[cand]); n = 0
for a in range(len(cand)):
    if not alive[a]: continue
    alive[Tc.query_ball_point(P[cand[a]], .0024)] = False; i = cand[a]; p, nn = P[i], PN[i]; d = at[T.query(p, k=5)[1]].mean(0); d = d+(np.array([0, .3, .9]) if HA[i] < 92 and DO in ("roll", "nodus") else 0); d = unit(d-nn*(d@nn)); sv = np.cross(nn, d); th = rg.normal(0, .13); d = d*np.cos(th)+sv*np.sin(th); L = rg.uniform(.014, .024)*(.7 if HA[i] > 110 else 1); W_ = rg.uniform(.0050, .0068); pts, nr = [], []; q = p-d*L*.12; hm = rg.uniform(.0014, .0032)
    for t_, h_ in ((0, -.0003), (.5, hm), (1, hm*1.5)):
        j = TP.query(q, k=8)[1]; pn = unit(PN[j].mean(0)); bs = P[j].mean(0); dd = unit(d-pn*(d@pn)); s2 = np.cross(pn, dd)
        for e in (-.5, .5): pts.append(bs+s2*W_*e*(1 if t_ < .9 else .5)+pn*h_); nr.append(unit(pn+s2*e*.45))
        q = bs+dd*L*.5; d = dd
    tile = 1 if rg.random() < max(KK["gy"][0], .54) else 0; u0 = .004+tile*.0995; u0, u1 = (u0, u0+.095) if rg.random() < .5 else (u0+.095, u0); H.add(pts, [(0, 2, 3, 1), (2, 4, 5, 3)], np.array([(u0 if j % 2 == 0 else u1, .39+.60*(j//2)/2) for j in range(6)]), "hair", "head", n=nr); n += 1
H.done("hair"); print("hairline cards", n, "locks", len(TAN))
# ---- strands, painted once: eight lanes, root at the bottom
N = 1024; r = np.random.default_rng(11); xx = (np.arange(N)+.5)/N; col = np.zeros((N, N, 3)); hgt = np.zeros((N, N)); DK, GR = np.array(KK["dk"]), np.array(KK["gr"]); col[:] = DK*.55; yy = np.arange(N)
for k in range(5200):
    l = r.integers(LANES); a = np.clip(r.normal(.5, .27), .01, .99); w = N/LANES; amp = r.uniform(0, .05); x = (l+np.clip(a+amp*np.sin(yy/N*r.uniform(3, 9)+r.uniform(0, 6))+r.normal(0, .03)*(yy/N-.5), 0, .999))*w; y0 = int(max(0, r.uniform(-.7, .75))*N); y1 = int(min(1, y0/N+r.uniform(.3, 1.1))*N); y = yy[y0:y1]; c = (GR*r.uniform(.55, 1.05) if r.random() < .20+.35*(k/5200) else DK*r.uniform(.65, 1.7)); z = r.uniform(.2, 1)*np.sin(np.pi*np.linspace(.04, .96, len(y)))**.35; ix = np.clip(x[y0:y1].astype(int), 0, N-1); m = z >= hgt[y, ix]-.35; al = r.uniform(.55, .95); col[y[m], ix[m]] = col[y[m], ix[m]]*(1-al)+c*al; hgt[y[m], ix[m]] = z[m]
    if r.random() < .45: i2 = np.clip(ix+1, 0, N-1); col[y[m], i2[m]] = col[y[m], i2[m]]*(1-al*.7)+c*al*.7; hgt[y[m], i2[m]] = z[m]*.9
la = (xx*LANES) % 1; edge = ss(0, .16, la)*ss(1, .84, la); clump = gaussian_filter(np.random.default_rng(4).standard_normal((N, N)), (190, 5), mode="wrap"); clump /= clump.std(); root = ss(0, .10, yy/N)[:, None]; col = col*(.42+.58*edge[None])[..., None]*(1+.14*clump)[..., None]*(.72+.28*root)[..., None]; H2 = gaussian_filter(hgt, (2, .6))*.9+clump*.35+edge[None]*1.2; gx, gy = np.gradient(H2, axis=1), np.gradient(H2, axis=0); nn = np.dstack([-gx*1.5, gy*.5, np.ones((N, N))]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); srgb = lambda c: np.where(np.clip(c, 0, 1) <= .0031308, np.clip(c, 0, 1)*12.92, 1.055*np.clip(c, 0, 1)**(1/2.4)-.055); sv = lambda a, f: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)[::-1]).save(os.path.join(TEXD, f))
nn[..., 1] *= -1; sv(srgb(col), "hairdo_color.png"); sv(nn*.5+.5, "hairdo_normal.png"); sv(.46+.06*clump+.14*(1-edge[None])*np.ones((N, 1)), "hairdo_rough.png"); sv((.45+.55*edge[None])*np.ones((N, 1)), "hairdo_ao.png")
