"""Paints the skin sheets. args: head|limbs size -> tex/skin_<sheet>_{color,normal,rough}.png masters"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skinlib import *; import hairline as hl; KK = hl.KK; WR = KK["wr"]
which, size = sys.argv[1], int(sys.argv[2]); t0 = time.time(); s = Sheet(which, size, KK["seed"]); P, N = s.P, s.N; x, y, z = P.T; ax = np.abs(x); rg = s.rng; print("texels", s.n, "px/mm median %.1f" % np.median(s.pxmm), "%.0fs" % (time.time()-t0))
tan = KK["tone"]; old = KK["detail"]
A = lin(s.source(tan, 1)); O = lin(s.source(old, 3 if size <= 2048 else 1)); Ob = lin(s.source(old, 1, blur=9)); Of = lin(s.source(old, 1, blur=2.2)); Ab = lin(s.source(tan, 1, blur=5))
lum = lambda c: c@np.array([.2126, .7152, .0722])
det = np.clip(lum(np.clip(O, 1e-4, 1))/np.maximum(lum(Ob), 1e-3), .45, 1.7)      # photographic pores, spots, creases
smooth_nose = np.exp(-((ax/.02)**2+((z-1.58)/.03)**2)) if which == "head" else 0
col = (.45*A+.55*Ab)*(det[:, None]**(.55*KK["det"]*(1-.6*smooth_nose))[:, None] if which == "head" else det[:, None]**(.5*KK["det"]))
# grade: the CC0 skin is orange; bring it to a weathered olive
g = lum(col)[:, None]; col = g+(col-g)*KK["sat"]; col = col*np.array(KK["grade"]); col = np.clip(col, .004, .9)
def tint(c, target, w): return c*(1-w[:, None])+c*np.asarray(target)*w[:, None]
n1, n2, n3 = s.noise(.030, 1), s.noise(.011, 2), s.noise(.0035, 3)
col *= (1+.055*n1+.035*n2+.02*n3)[:, None]; col = tint(col, (1.05, .965, .93), np.clip(.5+.5*s.noise(.02, 5), 0, 1)*.7)
h = np.zeros(s.n)                                                                   # height in millimetres
pore_d = {}
def pores(per_cm2, r_mm, depth, weight=None):
    p = s.scatter(per_cm2, weight); T = cKDTree(P[p]); d, i = T.query(P, k=1, distance_upper_bound=r_mm*2.6/1000, workers=-1); rr = rg.uniform(.6, 1.25, len(p)+1)*r_mm/1000; ok = np.isfinite(d); v = np.zeros(s.n); v[ok] = np.exp(-(d[ok]/rr[np.minimum(i[ok], len(p))])**2); return v*depth
def leather(per_cm2, depth):
    """fine criss-cross skin lines: borders between random cells"""
    p = s.scatter(per_cm2); d, i = cKDTree(P[p]).query(P, k=2, workers=-1); e = (d[:, 1]-d[:, 0]); w = np.sqrt(1e-4/per_cm2)*.28; return -depth*np.exp(-(e/w)**2)
if which == "head":
    XZ = np.stack([x, z], 1); front = sstep_ = hl.sstep(-.055, -.085, y); face = front*hl.sstep(1.49, 1.51, z)
    nose = np.exp(-((ax/.017)**2+((z-1.573)/.020)**2))*front; cheek = np.exp(-(((ax-.043)/.020)**2+((z-1.572)/.018)**2))*front; fore = hl.sstep(1.622, 1.634, z)*front; ear = hl.sstep(.0705, .0755, ax)*hl.sstep(1.55, 1.565, z)*hl.sstep(1.625, 1.612, z)*hl.sstep(.0, -.03, y)
    lip = hl.sstep(1.12, .84, np.hypot(ax/.0250, (z-1.5350-.0012)/np.where(z > 1.536, .0062, .0086)))*front; eye = np.exp(-((((ax-.030)/.021)**2+((z-1.600)/.0125)**2)**1.5)); chin = np.exp(-((ax/.016)**2+((z-1.515)/.012)**2))*front
    neck = hl.sstep(1.505, 1.485, z)
    # colour life: flushed nose, cheeks and ears, brown-violet eye sockets, tanned forehead
    col = tint(col, (1.13, .80, .74), np.clip(KK["flush"]*(.30*nose+.40*cheek*(1+.4*n2)+.30*ear+.20*chin), 0, 1.1)); col = tint(col, (.80, .74, .76), .50*eye); col = tint(col, (.95, .90, .84), .45*fore); col = tint(col, (.98, .94, .90), neck*.4)
    col = tint(col, KK["lip"], KK["lip_k"]*lip)
    veins = pores(9, .16, 1, nose*1.0+cheek*.55); col = tint(col, (1.02, .66, .62), np.clip(veins, 0, 1)*.24*min(KK["flush"], 1.6)*KK["pores"])
    spots = pores(.55, 1.15, 1, fore*.9+cheek*.9+hl.sstep(.05, .066, ax)*.8+neck*.4); col = tint(col, (.70, .60, .52), np.clip(spots*(.7+.3*n3)*KK["spots"], 0, 1)*.42); fre = pores(4, .42, 1, .3+fore+cheek); col = tint(col, (.78, .69, .62), np.clip(fre*KK["spots"], 0, 1)*.34)
    if KK["freckles"]: fk = KK["freckles"]*(.25+1.1*np.exp(-(((ax-.028)/.030)**2+((z-1.578)/.020)**2))+.35*fore)*front; f1 = np.clip(pores(26, .55, 1, fk)+pores(9, .95, 1, fk), 0, 1); col = tint(col, (.72, .50, .36), f1*.62*(.75+.25*n3))
    # --- wrinkles (x, z in metres), depth mm, half width mm
    W = []
    for sg in (-1, 1):
        j = lambda k: rg.normal(0, k)
        for zz, xx, dep in ((1.6420, .047, .30), (1.6500, .050, .34), (1.6578, .044, .24)): W.append((spline([(sg*-.004, zz-.0012+j(.0004)), (sg*.014, zz+.0010+j(.0006)), (sg*.030, zz+.0016+j(.0008)), (sg*xx, zz-.0022+j(.0010))]), dep, .55))
        W.append((spline([(sg*.0062, 1.6100), (sg*.0056, 1.6170), (sg*.0074, 1.6250)]), .42, .6))
        for a0, L, dep in ((22, .017, .22), (8, .021, .30), (-6, .022, .32), (-20, .020, .26), (-34, .016, .20)):
            c, sn = np.cos(np.radians(a0)), np.sin(np.radians(a0)); o = np.array([.0468, 1.6000]); p1 = o+np.array([c, sn])*.002; p2 = o+np.array([c, sn])*L*.55+np.array([0, .0008+j(.0005)]); p3 = o+np.array([c, sn])*L+np.array([0, -.0012+j(.0006)]); W.append((spline([(sg*q[0], q[1]) for q in (p1, p2, p3)]), dep, .42))
        for k, dep in ((0, .22), (1, .17), (2, .12)): W.append((spline([(sg*(.0195+k*.002), 1.5930-k*.0030), (sg*.0290, 1.5898-k*.0032), (sg*(.0420-k*.002), 1.5930-k*.0030)]), dep, .5))
        W.append((spline([(sg*.0175, 1.5655), (sg*.0245, 1.5555), (sg*.0300, 1.5440), (sg*.0315, 1.5340)]), .60, 1.1)); W.append((spline([(sg*.0265, 1.5355), (sg*.0290, 1.5290), (sg*.0285, 1.5220)]), .34, .8))
        W.append((spline([(sg*.0390, 1.5560), (sg*.0430, 1.5440), (sg*.0420, 1.5320)]), .16, 1.0))
    for zz, dep in ((1.4830, .30), (1.4680, .34)): W.append((spline([(-.055, zz+.006), (-.022, zz), (.004, zz-.0012), (.030, zz+.001), (.055, zz+.007)]), dep, .8))
    W.append((spline([(-.0125, 1.5245), (0, 1.5262), (.0125, 1.5245)]), .30, 1.2))
    wob = np.stack([s.noise(.006, 11), s.noise(.006, 12)], 1)*.00035; wr = np.zeros(s.n)
    grp = lambda l_: "neck" if l_[0][1] < 1.49 else "fore" if l_[0][1] > 1.634 else "frown" if abs(l_[0][0]) < .010 and l_[0][1] > 1.60 else "crow" if abs(l_[0][0]) > .046 else "bag" if l_[0][1] > 1.58 else "naso" if abs(l_[0][0]) > .0155 else "chin"
    for line, dep, wd in W:
        dep = dep*WR[grp(line)]
        yy = front if line[0][1] > 1.49 else hl.sstep(.0, -.04, y); d, at = polyline_dist(XZ+wob, line); fade = np.sin(np.clip(at, 0, 1)*np.pi)**.6*(.75+.25*np.sin(at*17+line[0][0]*900)); k = d*1000/wd; wr -= dep*fade*yy*(np.exp(-k*k)-.35*np.exp(-((k-2.2)/1.1)**2))
    lipl = hl.sstep(.2, .9, lip)*np.sin(x*1000*5.2+2.5*s.noise(.004, 21)+z*900)*.05
    B = hl.beard(P, n2); hair = hl.scalp(P)
    h += wr+lipl+leather(260, .028)*(1-.7*nose)*(1-lip)*min(1, .3+.7*KK["pores"])-pores(230, .19, .075, .35+1.3*nose+.9*cheek+.5*fore+.5*chin)*(1-lip)*KK["pores"]-pores(26, .30, .055, nose+.6*cheek)*KK["pores"]+.05*n3*(1-lip)
    h += np.clip((det-1), -.4, .4)*.16*(1-hair)*(1-lip)
    col *= (1+np.clip(wr, -.6, .2)*.42)[:, None]
    # stubble: two days, dark with some grey; short hairs drawn one by one over a cool under-skin shadow
    col = tint(col, (.80, .815, .85), KK["stub_shadow"]*B*(1+.25*n2)); pts = s.scatter(62, B*(1+.3*n1)*KK["stub"]); nn = N[pts]; down = np.stack([np.sign(x[pts])*.15, -.25*np.ones(len(pts)), -np.ones(len(pts))], 1); chinup = (z[pts] < 1.50)[:, None]; down = np.where(chinup, np.array([0, -.5, .35]), down); down -= nn*(down*nn).sum(1, keepdims=True); down /= np.linalg.norm(down, axis=1, keepdims=True)+1e-9
    grey = rg.random(len(pts)) < (KK["stub_grey"]+min(.25, KK["stub_grey"])*np.exp(-(ax[pts]/.016)**2)); L = rg.uniform(.0006, .0016, len(pts))
    dk = s.strokes(pts[~grey], down[~grey], L[~grey], .085, jitter=.45); lt = s.strokes(pts[grey], down[grey], L[grey], .085, jitter=.45); dk, lt = s.vals(dk), s.vals(lt); a = np.clip(dk*.95, 0, .85)[:, None]; col = col*(1-a)+np.array(KK["stub_dark"])*a; a = np.clip(lt*.8, 0, .6)[:, None]; col = col*(1-a)+np.array(KK["stub_light"])*a; h += np.clip(dk+lt, 0, 1)*.035
    if KK["beard"]: w = np.clip(1.25*B-.12, 0, 1)*(.85-.45*KK["beard"]["grey"]); col = col*(1-w[:, None])+np.array(KK["dk"])*(1.15+.25*n3[:, None])*w[:, None]      # the skin inside a grown beard is dark (or pale, for a white one)
    def combed(p, n):      # long hair leaves the brow upwards and to the sides, away from the parting
        d = np.stack([np.sign(p[:, 0])*(.35+.5*hl.sstep(.0, .05, np.abs(p[:, 0]))), np.full(len(p), .55), .75-1.1*hl.sstep(1.655, 1.60, p[:, 2])], 1); d -= n*(d*n).sum(1, keepdims=True); return d/(np.linalg.norm(d, axis=1, keepdims=True)+1e-9)
    # scalp under the hair: dark roots so the cards never show bald skin, thinning out through the hairline
    pts = s.scatter(150, hl.sstep(-.004, .010, hl.edge(P))*.9+.1*hair); f = hl.flow(P[pts], N[pts]) if KK["hair"] != "long" else combed(P[pts], N[pts]); L = rg.uniform(.004, .010, len(pts))*np.clip(.35+hl.sstep(-.003, .014, hl.edge(P[pts])), .3, 1); L = L*(.28 if KK["hair"] == "shaved" else 1); g_ = rg.random(len(pts)) < KK["root_grey"]+min(.35, KK["root_grey"]*7/6)*hl.sstep(1.655, 1.60, z[pts])
    dk = s.vals(s.strokes(pts[~g_], f[~g_], L[~g_], .085, jitter=.30)); lt = s.vals(s.strokes(pts[g_], f[g_], L[g_], .085, jitter=.30)); crown = hl.sstep(1.660, 1.690, z)*hl.sstep(.075, .03, y); hair = hair*(1-(KK["thin"] if KK["hair"] != "shaved" else .55)*crown); keepd = 1-KK["thin"]*s.img(crown)*.6 if KK["thin"] else 1; dk = dk*(keepd[s.mask] if KK["thin"] else 1)*(.55 if KK["hair"] == "shaved" else 1)*(1-.75*crown*(KK["hair"] == "shaved")); lt = lt*(.5 if KK["hair"] == "shaved" else 1)*(1-.75*crown*(KK["hair"] == "shaved")); ring = hl.sstep(-.001, .0085, hl.edge(P)) if KK["bald"] else 1; dk = dk*ring; lt = lt*ring; col = tint(col, (.66, .60, .56) if KK["bald"] else (.50, .47, .46) if KK["hair"] != "shaved" else (.86, .86, .88), .85*hair*ring); sc_ = (KK["scalp_k"]*(hl.sstep(-.001, .015, hl.edge(P)) if KK["bald"] else hl.sstep(.003, .016, hl.edge(P)))*np.clip(hair*1.3, 0, 1))[:, None]; col = col*(1-sc_)+np.array(KK["root"])*(1+.25*n3[:, None])*sc_; a = np.clip(dk*.85, 0, .93)[:, None]; col = col*(1-a)+np.array(KK["root_dark"])*a; a = np.clip(lt*.7, 0, .7)[:, None]; col = col*(1-a)+np.minimum(np.array(KK["gr"])*np.array([.20/.30, .185/.275, .17/.24]), .5)*a
    if KK["hair"] != "shaved" and not KK["bald"]:      # the edge of the hair thins out into the skin: a breath of shade that begins a little outside it, and single short hairs standing in it, fewer and finer the further out
        e_ = hl.edge(P)+.0016*n2; away = 1-hl.sstep(.0715, .0745, ax)*hl.sstep(1.632, 1.622, z); sh_ = (.62*hl.sstep(-.0080, .0050, e_)**1.5*(1-hl.sstep(.006, .016, e_))*away)[:, None]; root_ = np.array(KK["root"])*(1+.2*n3[:, None]); col = col*(1-sh_)+(.45*col*np.array([.62, .56, .53])+.55*root_)*sh_
        pts = s.scatter(120, np.exp(-((e_-.0015)/.0052)**2)*away); f = hl.flow(P[pts], N[pts]) if KK["hair"] != "long" else combed(P[pts], N[pts]); L = rg.uniform(.0035, .0085, len(pts))*np.clip(.45+hl.sstep(-.006, .006, e_[pts]), .4, 1.3); g_ = rg.random(len(pts)) < KK["root_grey"]
        dk = s.vals(s.strokes(pts[~g_], f[~g_], L[~g_], .075, jitter=.28)); lt = s.vals(s.strokes(pts[g_], f[g_], L[g_], .075, jitter=.28)); a = np.clip(dk*.9, 0, .85)[:, None]; col = col*(1-a)+np.array(KK["root_dark"])*a; a = np.clip(lt*.7, 0, .6)[:, None]; col = col*(1-a)+np.minimum(np.array(KK["gr"])*.65, .5)*a
    if KK["bald"]:      # the photographed scalp is a shaved one: bald skin takes the forehead's colour, with some of its own unevenness, a little redder on top
        e_ = hl.edge(P); fh = (z > 1.632) & (z < 1.648) & (ax < .030) & (y < -.09); m_ = (hl.sstep(-.0005, -.006, e_)*hl.sstep(1.646, 1.668, z))[:, None]; tgt = np.median(col[fh], 0)*np.array([1.03, .985, .975])*(1+.045*n3[:, None]); lo_ = np.clip(lum(col)/max(np.median(lum(col[(z > 1.68)])), 1e-3), .8, 1.2)[:, None]; col = col*(1-m_)+tgt*(1+.18*(lo_-1))*m_
    # photographed redness of nose and ears: half way back to the cheek's own hue
    ck = cheek > .6; hue = col[ck].mean(0)/lum(col[ck].mean(0)[None])[0]; w = np.clip(1.0*np.exp(-((ax/.021)**2+((z-1.575)/.026)**2)**1.5)*front+hl.sstep(.0690, .0740, ax)*hl.sstep(1.53, 1.55, z)*hl.sstep(1.66, 1.64, z), 0, 1)[:, None]*.55; col = col*(1-w)+lum(col)[:, None]*hue*w; w = (.22*lip)[:, None]; col = col*(1-w)+lum(col)[:, None]*(hue*.6+.4)*w
    # eyebrows, stroke by stroke, under the cards: these are what is seen from two metres and more
    mid = np.interp(ax, [.010, .018, .030, .042, .052], np.array([1.6135, 1.6165, 1.6195, 1.6190, 1.6120])+KK["brow_dz"]); wd = np.interp(ax, [.008, .013, .024, .040, .054], [.0010, .0040, .0044, .0030, .0012])*KK["brow_w"]; bw = np.exp(-(np.abs(z-mid)/wd)**2.6)*hl.sstep(.0070, .0125, ax)*hl.sstep(.0565, .049, ax)*front; SC = hl.scar(P, .0014); bw = bw*(1-np.clip(hl.scar(P, .0027)*1.5, 0, 1)); SE = np.clip(hl.scar(P, .0030)-SC, 0, 1); col = tint(col, (.90, .80, .79), .55*SE); col = tint(col, (1.34, 1.22, 1.18), .85*SC); h += .20*SC-.14*SE
    pts = s.scatter(170, bw); px_ = np.abs(P[pts, 0]); sg_ = np.sign(P[pts, 0]); dr = np.stack([sg_, np.full(len(pts), .25), np.interp(px_, [.010, .020, .035, .052], [1.6, .65, .20, -.35])+rg.normal(0, .15, len(pts))], 1); dr -= N[pts]*(dr*N[pts]).sum(1, keepdims=True); dr /= np.linalg.norm(dr, axis=1, keepdims=True); g_ = rg.random(len(pts)) < KK["brow_grey"]; Lb = rg.uniform(.0045, .0085, len(pts)); a = (.40*KK["brow_k"]*bw)[:, None]; col = col*(1-a)+np.array(KK["brow_c"])*np.array([2.1, .078/.036, .060/.027])*a
    for q_, c_, o_ in ((~g_, KK["brow_c"], .80*KK["brow_k"]), (g_, KK["brow_g"], .55*KK["brow_k"])): a = np.clip(s.vals(s.strokes(pts[q_], dr[q_], Lb[q_], .10, jitter=.25))*o_, 0, .85)[:, None]; col = col*(1-a)+np.array(c_)*a
    rough = .50+.055*n2+.03*n3-.13*nose-.085*fore*hl.sstep(.05, .02, ax)-.05*chin+.05*cheek-.17*lip-.06*eye+.06*B+.10*hair+.05*neck+np.clip(-h, 0, .3)*.35
else:
    hand = s.W([n for n in s.sk.names if n.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb")]); foot = s.W([n for n in s.sk.names if n.split("_")[0] in ("foot", "ball")]); fore = s.W(["lowerarm_l", "lowerarm_r"]); shin = s.W(["calf_l", "calf_r"]); sg = np.sign(x)
    finger = s.W([n for n in s.sk.names if n[-4:-2] in ("01", "02", "03") and n.split("_")[0] in ("index", "middle", "ring", "pinky", "thumb")]); palm = hand*hl.sstep(.05, .55, -N[:, 0]*sg)*hl.sstep(.9, .95, 1-foot)
    col = tint(col, (.93, .88, .82), .55*fore+.5*hand*(1-palm)+.35*shin+.35*foot); col = tint(col, (1.12, .90, .84), .45*palm+.30*finger); col = tint(col, (.86, .80, .74), .40*foot*hl.sstep(.05, .01, z)*(1+.4*n2))
    spots = pores(.35, 1.2, 1, fore+hand*(1-palm)*1.3+.3*shin); col = tint(col, (.70, .60, .52), np.clip(spots*KK["spots"], 0, 1)*.42); fre = pores(2.4+14*KK["freckles"], .45, 1, .4+fore); col = tint(col, (.80, .72, .65) if not KK["freckles"] else (.76, .56, .43), np.clip(fre*(KK["spots"]+2*KK["freckles"]), 0, 1)*(.32+.2*KK["freckles"]))
    # raised veins on the back of the hands and forearms: ridges of a smooth noise field
    v = s.noise(.030, 31, 1); vein = np.exp(-(v/.085)**2)*(hand*(1-palm)*(1-finger)+.55*fore*hl.sstep(-.4, .3, N[:, 0]*sg)+.5*foot*hl.sstep(.03, .05, z)); vein = vein*min(KK["veins"], 1.6); col = tint(col, (.90, .955, .98), .30*vein)
    h += .30*gaussian_filter(s.img(vein), 1.5)[s.mask]+leather(150, .040)*(1-.4*palm)-pores(110, .20, .035, 1-palm)+.05*n3+np.clip(det-1, -.4, .4)*.26
    pts = s.scatter(9*KK["limb_hair"], fore*hl.sstep(-.75, .25, N[:, 0]*sg)*1.0+shin*1.25+.35*hand*(1-palm)*(1-.6*finger)); nn = N[pts]; dn = np.stack([.25*sg[pts], .35*np.ones(len(pts)), -np.ones(len(pts))], 1); dn -= nn*(dn*nn).sum(1, keepdims=True); dn /= np.linalg.norm(dn, axis=1, keepdims=True)+1e-9
    dk = s.vals(s.strokes(pts, dn, rg.uniform(.004, .013, len(pts)), .075, jitter=.55)); a = np.clip(dk*.75, 0, .62)[:, None]; col = col*(1-a)+np.array([.040, .028, .020])*a
    if KK["stain"]:      # a treader's legs: dyed by the juice, darkest between the toes and on the ankles, thinning upwards in runs and splashes
        run = gaussian_filter(s.img(s.noise(.016, 71)), (1, 1))[s.mask]; tongues = s.noise(.022, 72, 2); a_ = np.arctan2(y, x-np.sign(x)*.11); drip = np.sin(a_*7+3*np.sin(z*30))*.5+np.sin(a_*13+1.7+np.sign(x))*.5; line = .425+.022*drip+.012*tongues; k = hl.sstep(line+.012, line-.055, z)*(.50+.34*hl.sstep(.34, .03, z)+.13*tongues*hl.sstep(.05, .2, z)+.07*n2); k = k*(1-.35*hl.sstep(.5, 1.2, run)*hl.sstep(.10, .25, z))
        d1 = np.clip(pores(.55, 3.0, 1., hl.sstep(.535, .44, z)*hl.sstep(.36, .42, z)*1.)+pores(1.6, 1.3, 1., hl.sstep(.56, .43, z)*hl.sstep(.36, .42, z)), 0, 1); k = np.clip(np.maximum(k, .62*hl.sstep(.35, .55, d1)), 0, .93)*KK["stain"]
        col = col*(1-k[:, None])+(col*np.array([.62, .30, .42])*.45+np.array([.088, .016, .034])*.75)*k[:, None]; wet = k*hl.sstep(.30, .02, z)
    nail = 0; rough = .53+.05*n2+.03*n3+.04*palm+.05*foot-.03*hand
    dirt = foot*hl.sstep(.035, .012, z)*np.clip(.6+.5*n2, 0, 1); dirt = np.clip(dirt*KK["dirt"], 0, 1.4); col = tint(col, (.72, .66, .58), .5*dirt); rough = rough+.12*dirt
    if KK["stain"]: rough = rough-.17*wet
col = np.clip(col, .003, .95); nm = s.normal(h)
C = srgb(s.bleed(col)); save(f"skin_{which}_color.png", C); save(f"skin_{which}_normal.png", fill(s.img(nm*.5+.5), s.mask)); save(f"skin_{which}_rough.png", np.repeat(fill(s.img(np.clip(rough, .22, .85)), s.mask)[..., None], 3, 2)); print("done %.0fs" % (time.time()-t0), "height mm", np.percentile(h, [1, 50, 99]).round(3), "mean colour", srgb(col.mean(0)).round(3))
