"""cloak.py prep|post: a second, heavier cloth over the finished garment, settled with real weight. GB["cloak"]: kind = pinned (watchman) | hooded (shepherd) | shawl (not worn now) | mantle (over the left shoulder only: a short end in front above the girdle, the full width down the back; for a high girdle, whose gathers would come through a wound one when she sits) | wrap (dinner guests: a long mantle from the left shoulder across the chest, under the right arm, up the back and over the shoulder again; ends above the belt, so nothing sticks out when he sits). Runs after b_settle and extras.
prep lays the cloth round the figure (cloak_a.npz), b_cloak.py (Blender) lets it settle (cloak_b.npz), post makes the game part.
-> parts/cloak.pkl (material "mantle") and tex/mantle_{color,normal,orm}.png. No joints of its own: every point is carried by what lies under it, evened out over the cloth."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import json, numpy as np, tunic, anim; from anim import SRC; from partlib import *; from waist import hull; from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates; from scipy.spatial import cKDTree; from PIL import Image
GB = tunic.GB; CK = GB["cloak"]; kind = CK["kind"]; s = anim.S(); tu = get("shell" if GB.get("mail") else "tunic"); tv = np.asarray(tu.get("v_pre", tu["v"]), float)[:tu["base"]]; TEXD = os.path.join(SRC, "tex"); rg = np.random.default_rng(GB["seed"]+5); ss = anim.smooth; h = .016; D2 = np.pi/180
fam_ = lambda *a: s.W[:, [i for i, n in enumerate(s.names) if n.split("_")[0] in a or n in a]].sum(1) > .5; hand = fam_("hand", "index", "middle", "ring", "pinky", "thumb"); fore = fam_("lowerarm_l", "lowerarm_r"); b = s.body; free = {"pinned": "r", "hooded": "", "shawl": "", "mantle": "", "wrap": ""}[kind]
slv = np.zeros(len(tv), bool)
if kind == "wrap":      # it runs between his right arm and his side: that arm and its sleeve are left out of everything here; of the left sleeve only the shoulder counts
    uv_ = np.zeros((len(tv), 2)); [uv_.__setitem__(i, u) for q, w in zip(tu["f"], tu["uv"]) for i, u in zip(q, w) if i < tu["base"]]; HW_ = tunic.HW; X_ = uv_[:, 0]*(4*HW_+.032)-.010; X_ = np.where(X_ > 2*HW_+.005, X_-2*HW_-.010, X_)-HW_; row = (1-uv_[:, 1])*tu["vs"]-.009; out_ = (np.abs(X_) > CK.get("trunk", .235)) & (row < tunic.ARMO+.012); slv = out_ & ((tv[:, 0] < 0) | (tv[:, 2] < 1.36)); print("SLEEVES left out", int(slv.sum()), "x of what stays %.3f %.3f" % (tv[~slv & (tv[:, 2] > 1.05)][:, 0].min(), tv[~slv & (tv[:, 2] > 1.05)][:, 0].max()))
if sys.argv[1] == "prep":
    interp = lambda th, tab: np.interp(th, [a for a, _ in tab], [c for _, c in tab])
    def tent(hem, top, ease, pts, NU, NV, folds, edges):
        """cloth hanging round everything above it: at each height the outline of all that is higher. hem: [(azimuth, height)], top: height of the neckline"""
        th = np.linspace(hem[0][0], hem[-1][0], NU+1); hz = gaussian_filter1d(interp(th, hem), NU*.022, mode="nearest"); zs = np.linspace(top, min(z for _, z in hem)-.02, 90); fine = np.linspace(-180, 180, 721); prof = []; cy = np.median(b[(b[:, 2] > 1.38) & (b[:, 2] < 1.46), 1])
        for z in zs:
            q = pts[pts[:, 2] >= z][:, :2]; hp = hull(q); hp = np.vstack([hp, hp[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hp, axis=0), axis=1))]; d = np.stack([np.interp(np.linspace(0, L[-1], 1500), L, hp[:, k]) for k in (0, 1)], 1)-np.array([0, cy]); a = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); o = np.argsort(a); prof.append(np.interp(fine, a[o], np.hypot(d[:, 0], d[:, 1])[o], period=360))
        prof = np.array(prof); prof = gaussian_filter(prof, (1.2, 6), mode=("nearest", "wrap")); G = np.zeros((NU+1, NV+1, 3)); ph = np.cumsum(rg.uniform(.7, 1.3, NU+1)); ph = ph/ph[-1]*folds*2*np.pi+rg.uniform(0, 6)
        for i in range(NU+1):
            # points evenly along the profile from neckline to hem
            t = th[i]; r = np.array([np.interp((t+180) % 360-180, fine, p) for p in prof])+.010; m = zs >= hz[i]; rr, zz = np.r_[r[m], np.interp(-hz[i], -zs, r)], np.r_[zs[m], hz[i]]; L = np.r_[0, np.cumsum(np.hypot(np.diff(rr), np.diff(zz)))]; q = np.linspace(0, L[-1], NV+1); rr, zz = np.interp(q, L, rr), np.interp(q, L, zz); w = ss((q-.10)/.40)*ease; rr = rr+w*(1+np.sin(ph[i]))*.5; tt = t+edges*np.array([1 if t > 0 else -1])*0; G[i] = np.stack([rr*np.sin(tt*D2), cy-rr*np.cos(tt*D2), zz], 1)
        return G
    def band(NU, NV, w0, w1, front, back, pleat):
        """a long cloth folded lengthwise over the left shoulder: down the front, up over the shoulder, down the back"""
        P = np.concatenate([b[~(hand | fore) & (b[:, 2] < 1.478)], tv]); x0 = lambda q: w0[0]+q*w0[1]; G = np.zeros((NU+1, NV+1, 3)); zt = 1.0
        for i in range(NU+1):
            u = i/NU; zf = np.linspace(front, 1.60, 160); xs = lambda z, lo, hi, zz: 0
            def col(sg, zl, shift):
                pts = []
                for z in np.linspace(zl, 1.60, 170):
                    k = ss((1.42-z)/.5); x = (w0[0]+w0[1]*u)*(1-k)+(shift[0]+shift[1]*u)*k; q = P[(np.abs(P[:, 0]-x) < .016) & (P[:, 2] >= z)]
                    if len(q) < 2: break
                    pts.append((x, (q[:, 1].min()-.012) if sg < 0 else (q[:, 1].max()+.012), z))
                return np.array(pts)
            A, B_ = col(-1, front, w1[0]), col(1, back, w1[1]); A, B_ = [np.stack([gaussian_filter1d(q[:, k], 2.2, mode="nearest") for k in range(3)], 1) for q in (A, B_)]; za = max(A[-1, 2], B_[-1, 2])+.014; tp = np.array([[a[0], a[1], za-.02*0] for a in (A[-1]*.75+B_[-1]*.25, A[-1]*.5+B_[-1]*.5, A[-1]*.25+B_[-1]*.75)]); p = np.vstack([A, tp, B_[::-1]]); p = np.stack([gaussian_filter1d(p[:, k], 1.5, mode="nearest") for k in range(3)], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; G[i] = np.stack([np.interp(np.linspace(0, L[-1], NV+1), L, p[:, k]) for k in range(3)], 1); a = pleat*(.55+.45*np.abs(np.linspace(-1, 1, NV+1))**1.0)*(1+np.sin(u*2*np.pi*4.5+.6))*.5; n = np.zeros((NV+1, 3)); g = np.gradient(G[i], axis=0); n[:, 1], n[:, 2] = -g[:, 2], g[:, 1]; n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9; n *= np.sign((n[:, 1:]*(G[i][:, 1:]-np.array([0., 1.15]))).sum(1, keepdims=True)); G[i] += n*a[:, None]
        return G
    def wrap(NU, NV, S0, S1, R0_, R1_, tail, pleat, folds, sag):
        """i across the cloth (0: edge at the neck), j along it: bottom of the end that hangs down the back, up over the left shoulder, down across the chest to the right side, round and up the back to the shoulder again.
        Every line is a cord drawn tight round the trunk in its own slanting plane through shoulder S and right side R; pleats and slack are added to that"""
        tr = b[(b[:, 2] < 1.50) & ~hand & ~fore & ~(arm("r") | arm("l"))]; P = np.concatenate([tr, tv[~slv & (tv[:, 2] > .86) & (tv[:, 0] < .235)]]); G = np.zeros((NU+1, NV+1, 3)); nT = int(round(NV*.20))
        topz = lambda x: P[(np.abs(P[:, 0]-x) < .010) & (np.abs(P[:, 1]-.0) < .09)][:, 2].max()
        for i in range(NU+1):
            u = i/NU; S_ = np.array([S0+(S1-S0)*u, 0]); S_[1] = topz(S_[0])+.004; R_ = np.array([-.17, R0_+(R1_-R0_)*u]); e = S_-R_; e /= np.linalg.norm(e); n = np.array([-e[1], e[0]]); d = (P[:, [0, 2]]-S_)@n; q = P[np.abs(d) < .013]; w = np.stack([(q[:, [0, 2]]-S_)@e, q[:, 1]], 1); w = w[w[:, 0] < .012]; hp = hull(w); c = hp.mean(0); hp = np.vstack([hp, hp[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hp, axis=0), axis=1))]; r = np.stack([np.interp(np.linspace(0, L[-1], 1201)[:-1], L, hp[:, k]) for k in (0, 1)], 1); r = np.stack([gaussian_filter1d(r[:, k], 14, mode="wrap") for k in (0, 1)], 1); k0 = np.argmax(r[:, 0]-.25*np.abs(r[:, 1]-c[1])); r = np.roll(r, -k0, 0); r = r if r[60, 1] < r[-60, 1] else np.roll(r[::-1], 1, 0); r = np.vstack([r, r[:1]])
            T = np.gradient(r, axis=0); o = np.stack([T[:, 1], -T[:, 0]], 1); o /= np.linalg.norm(o, axis=1, keepdims=True); o *= np.sign(((r-c)*o).sum(1).mean()); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]/1.; q_ = L/L[-1]; pl = pleat*np.interp(q_, [0, .10, .5, .88, 1], [.75, 1, .8, 1, .6])*(1+np.sin(2*np.pi*folds*u+.8*np.sin(q_*5+.6)+.5*np.sin(q_*11)))*.5; low = np.interp(q_, [.02, .26, .5, .76, 1], [0, 1, .25, .6, 0])*sag*u**1.3
            r = r+o*(.010+pl+.35*low*0)[:, None]; X = np.stack([S_[0]+r[:, 0]*e[0], r[:, 1], S_[1]+r[:, 0]*e[1]], 1); X[:, 2] -= low
            for a in np.where((q_ > .02) & (q_ < .97) & (low > .002))[0][::12]:      # let down, it still lies outside the belly and the back
                m = P[(np.abs(P[:, 0]-X[a, 0]) < .020) & (np.abs(P[:, 2]-X[a, 2]) < .016)][:, 1]; sl_ = slice(max(0, a-6), a+6)
                if len(m): X[sl_, 1] = np.minimum(X[sl_, 1], m.min()-.010) if q_[a] < .46 else (np.maximum(X[sl_, 1], m.max()+.010) if q_[a] > .54 else X[sl_, 1])
            for rep in range(2):      # soft wool sinks into the hollows a tight cord would span: chest, small of the back
                ya = X[:, 1].copy()
                for a in range(0, len(X), 8):
                    f_ = ss((q_[a]-.012)/.035)*ss((.46-q_[a])/.10); k_ = ss((q_[a]-.54)/.10)*ss((.985-q_[a])/.07)
                    if max(f_, k_) < .02: continue
                    m = P[(np.abs(P[:, 0]-X[a, 0]) < .020) & (np.abs(P[:, 2]-X[a, 2]) < .018)][:, 1]
                    if len(m): ya[a:a+8] = X[a, 1]+.85*(f_*max(0, m.min()-.012-pl[a]*.6-X[a, 1]) if f_ > k_ else k_*min(0, m.max()+.012+pl[a]*.6-X[a, 1]))
                X[:, 1] = gaussian_filter1d(ya, 16, mode="nearest"); X[:, 2] -= .006*ss((q_-.90)/.08)      # the last stretch goes under the end thrown over it
            sx = np.linspace(tail[0]+(tail[1]-tail[0])*u, X[0, 2], 60); xs = S_[0]*1.0+(np.array([tail[2]+tail[3]*u])-S_[0])*np.clip((X[0, 2]-sx)/.30, 0, 1); bk = []
            for x_, z_ in zip(xs, sx): m = P[(np.abs(P[:, 0]-x_) < .018) & (P[:, 2] >= z_-.004) & (P[:, 2] < z_+.055)]; bk.append((x_, m[:, 1].max() if len(m) else np.nan, z_))
            bk = np.array(bk); k = ~np.isnan(bk[:, 1]); bk[:, 1] = np.interp(np.arange(60), np.arange(60)[k], bk[k, 1]); bk[:, 1] = np.maximum(gaussian_filter1d(bk[:, 1], 2.5, mode="nearest"), bk[:, 1]-.004)+.014+pleat*.5*(1+np.sin(2*np.pi*folds*u+.5)); h_ = X[0]+np.array([0, 0, .007]); bk = bk[bk[:, 2] < h_[2]-.030]; q = np.vstack([bk, [h_*.5+np.array([bk[-1, 0], bk[-1, 1], h_[2]])*.5], h_[None], X[25:]]); q = np.stack([gaussian_filter1d(q[:, k], 1.0, mode="nearest") for k in range(3)], 1); nb_ = len(bk)+2; a = q[:nb_]; La = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; b2 = q[nb_-1:]; Lb = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b2, axis=0), axis=1))]; G[i] = np.concatenate([np.stack([np.interp(np.linspace(0, La[-1], nT+1), La, a[:, k]) for k in range(3)], 1), np.stack([np.interp(np.linspace(0, Lb[-1], NV-nT+1), Lb, b2[:, k]) for k in range(3)], 1)[1:]])
        return np.stack([gaussian_filter(G[..., k], (.5, .8), mode="nearest") for k in range(3)], -1), nT
    arm = lambda sd: (np.sign(b[:, 0]) == (1 if sd == "l" else -1)) & fam_("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")
    pb = b[(b[:, 2] < 1.475) & ~hand & ~fore & ~(arm("r") if free == "r" else np.zeros(len(b), bool))]; pt = tv[(tv[:, 0] > -.205)] if free == "r" else tv; pts = np.concatenate([pb, pt[pt[:, 2] < CK.get("top", 1.462)+.012]])
    if kind == "mantle": G = band(CK["nu"], CK["nv"], CK["w0"], CK["w1"], CK["front"], CK["back"], CK["pleat"])
    elif kind == "wrap": G, nT = wrap(CK["nu"], CK["nv"], *CK["shoulder"], *CK["side"], CK["tail"], CK["pleat"], CK["folds"], CK["sag"])
    else: G = tent(CK["hem"], CK.get("top", 1.462), CK["ease"], pts, CK["nu"], CK["nv"], CK["folds"], 0)
    NU, NV = G.shape[0]-1, G.shape[1]-1; ids = np.arange((NU+1)*(NV+1)).reshape(NU+1, NV+1); FQ = [(ids[i, j], ids[i, j+1], ids[i+1, j+1], ids[i+1, j]) for i in range(NU) for j in range(NV)]; V = G.reshape(-1, 3)
    m = b[:, 2] > .3; m &= ~hand; m = m & ~fore & ~arm("r") & ~(arm("l") & (b[:, 2] < 1.33)) if kind == "wrap" else m; rem = -np.ones(len(b), int); rem[m] = np.arange(m.sum()); TF = [q for q in tu["f"] if max(q) < tu["base"] and not slv[list(q)].any()]; pn = np.zeros((NU+1, NV+1))
    if kind == "mantle": k = np.argmax(G[..., 2], 1); gs = np.linalg.norm(np.diff(G, axis=1), axis=2).mean(); pn = np.exp(-((np.arange(NV+1)[None]-k[:, None])*gs/.05)**2)*.9; pn = np.maximum(pn, CK.get("hold", 0))
    elif kind == "wrap":      # held on the shoulder and where its end is tucked in; everywhere else it only remembers a little how it was laid
        j = np.arange(NV+1); pn = np.maximum(np.maximum(np.exp(-((j-nT)/3.0)**2), np.clip((j-(NV-5))/4, 0, 1))*.95, CK.get("hold", .3))[None].repeat(NU+1, 0)
    else:
        pn[:, 0] = 1; pn[:, 1] = .8; pn[:, 2] = .5
        if kind == "shawl":      # the two front falls keep the line they were laid in, or they bunch up on the bust; the rest is held a little
            e = np.minimum(np.arange(NU+1), NU-np.arange(NU+1))[:, None]; pn = np.maximum(pn, np.maximum(.72*np.clip(1-(e-10)/8, 0, 1), .58)*np.ones((1, NV+1)))
        pn = np.maximum(pn, CK.get("hold", 0))      # keeps a little to the shape it was laid in: left quite free, the front now and then climbs up and bunches at the throat
        if kind == "pinned": k = int(.10/(np.linalg.norm(np.diff(G, axis=1), axis=2).mean())); pn[0, :k] = 1; pn[-1, :k] = 1
    np.savez(os.path.join(SRC, "cloak_a.npz"), G=G, body=b[m], bf=np.array([rem[q] for q in s.faces if m[q].all()]), under=tv, uf=np.array([(list(q)+[-1])[:4] for q in TF]), pin=pn, bend=CK.get("bend", 26)); print("CLOAK laid", kind, G.shape, "z %.2f %.2f" % (G[..., 2].min(), G[..., 2].max())); sys.exit()
z = np.load(os.path.join(SRC, "cloak_b.npz")); G = z["G"]
if kind == "wrap":      # where the cloth caught on a fold and was torn long, it goes back to how it was laid
    from scipy.ndimage import maximum_filter; GA = np.load(os.path.join(SRC, "cloak_a.npz"))["G"]; bad = np.zeros(G.shape[:2])
    for ax in (0, 1): l0, l1 = [np.linalg.norm(np.diff(q, axis=ax), axis=2) for q in (GA, G)]; e = np.clip((l1/np.maximum(l0, .012 if ax == 0 else .018)-(2.0 if ax == 0 else 1.55))/.5, 0, 1); a_ = [slice(None)]*2; c__ = [slice(None)]*2; a_[ax] = slice(0, -1); c__[ax] = slice(1, None); bad[tuple(a_)] = np.maximum(bad[tuple(a_)], e); bad[tuple(c__)] = np.maximum(bad[tuple(c__)], e)
    bad = np.maximum(bad, np.clip((np.linalg.norm(G-GA, axis=2)-.070)/.03, 0, 1)); w_ = np.clip(gaussian_filter(maximum_filter(bad, (7, 7)), 2.0, mode="nearest")*1.3, 0, 1)[..., None]; G = G*(1-w_)+GA*w_; print("CLOAK laid shape kept at %.0f %% of the points" % ((w_ > .3).mean()*100))
if kind == "wrap":      # folds run from end to end, a blister does not: how far the cloth moved from where it was laid may change along its length only slowly
    D_ = G-GA; Ds = np.stack([gaussian_filter1d(D_[..., k], 5, axis=1, mode="nearest") for k in range(3)], -1); off = np.linalg.norm(D_-Ds, axis=2); w_ = gaussian_filter(np.clip((off-.006)/.008, 0, 1), 1.5, mode="nearest")[..., None]; G = G*(1-w_)+(GA+Ds)*w_; print("CLOAK blisters drawn flat at %.0f %% of the points" % ((w_ > .3).mean()*100))
NU_, NV_ = G.shape[0]-1, G.shape[1]-1; c_ = CK.get("calm", .9); G = np.stack([gaussian_filter(G[..., k], c_, mode="nearest") for k in range(3)], -1)      # small crumples ironed out, then clear of what lies beneath
vn = np.zeros_like(tv); tri = np.array([(q[0], q[k], q[k+1]) for q in tu["f"] if max(q) < tu["base"] for k in range(1, len(q)-1)]); fn = np.cross(tv[tri[:, 1]]-tv[tri[:, 0]], tv[tri[:, 2]]-tv[tri[:, 0]]); [np.add.at(vn, tri[:, k], fn) for k in range(3)]; bn = np.zeros_like(b); tb = np.array([(q[0], q[k], q[k+1]) for q in s.faces for k in range(1, len(q)-1)]); fn = np.cross(b[tb[:, 1]]-b[tb[:, 0]], b[tb[:, 2]]-b[tb[:, 0]]); [np.add.at(bn, tb[:, k], fn) for k in range(3)]; mb = ~hand & (b[:, 2] < (1.455 if kind in ("mantle", "wrap") else 1.50)); mb = mb & ~fore & ~fam_("upperarm_r") if kind == "wrap" else mb; up = np.concatenate([tv[~slv], b[mb]]); un = np.concatenate([vn[~slv], bn[mb]]); un /= np.linalg.norm(un, axis=1, keepdims=True)+1e-12; UT = cKDTree(up)
def outw(G): n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n = np.stack([gaussian_filter(n[..., k], 1.5, mode="nearest") for k in range(3)], -1); n /= np.linalg.norm(n, axis=2, keepdims=True)+1e-12; c = G-np.stack([np.zeros(G.shape[:2]), np.full(G.shape[:2], .02), G[..., 2]], -1); return n*np.sign((n*c).sum(2).mean())
def deep(G):
    """how far cloth or skin beneath stands above each point of the cloak, along its own outward direction"""
    q, n = G.reshape(-1, 3), outw(G).reshape(-1, 3); o = np.full(len(q), -1.)
    for a, l in enumerate(UT.query_ball_point(q, .045)):
        if l: w = up[l]-q[a]; h_ = w@n[a]; m_ = (np.linalg.norm(w-h_[:, None]*n[a], axis=1) < .014) & (un[l]@n[a] > (.35 if kind in ("mantle", "shawl", "wrap") else -.3)) & (h_ < (.018 if kind in ("mantle", "shawl", "wrap") else .045)); o[a] = h_[m_].max(initial=-1)
    return o.reshape(G.shape[:2]), n.reshape(G.shape)
from scipy.ndimage import maximum_filter
for _ in range(6):
    d, n = deep(G); push = np.clip(d+.0065, 0, .03); e = maximum_filter(push, 3); G = G+n*np.maximum(gaussian_filter(e, 1.1, mode="nearest"), push*.8)[..., None]
d = deep(G)[0]; 
if kind == "mantle":      # folds laid lengthwise by hand: they run from end to end and wander a little
    u_ = np.linspace(0, 1, NU_+1)[:, None]; l_ = np.linspace(0, 1, NV_+1)[None]; ph = 2*np.pi*(u_*5.2+.10*np.sin(l_*7+1)+.05*np.sin(l_*17)+.06*np.sin(u_*9)); sh = np.abs(np.cos(ph/2))**.8; G = G+outw(G)*((sh-.25)*.017*(.75+.25*np.sin(l_*11+u_*5)))[..., None]
    for _ in range(3): d, n = deep(G); push = np.clip(d+.004, 0, .02); G = G+n*np.maximum(gaussian_filter(push, .8, mode="nearest"), push*.8)[..., None]
    d = deep(G)[0]
if kind == "wrap":      # the end thrown over the shoulder lies on the last stretch, nowhere in it
    jt = int(np.argmax(G[:, :NV_//3, 2].mean(0))); j1 = int(NV_*.72); worst = 0; done_ = np.zeros(G.shape[:2])
    for _ in range(4):
        n = outw(G); T2 = cKDTree(G[:, j1:].reshape(-1, 3)); L_ = G[:, j1:].reshape(-1, 3); push = np.zeros(G.shape[:2])
        for i in range(NU_+1):
            for j in range(jt+2):
                l = T2.query_ball_point(G[i, j], .032)
                if l: w = L_[l]-G[i, j]; h_ = w@n[i, j]; m_ = np.linalg.norm(w-h_[:, None]*n[i, j], axis=1) < .017; push[i, j] = np.clip(h_[m_].max(initial=-1)+.0065, 0, .025)
        worst = max(worst, push.max()); e = maximum_filter(push, 3); mv_ = np.minimum(np.maximum(gaussian_filter(e, 1.6, mode="nearest"), push*.6)*np.clip((jt+5-np.arange(NV_+1))/5, 0, 1)[None], .015-done_); done_ += mv_; G = G+n*mv_[..., None]
    print("CLOAK end lifted off the last stretch by up to mm %.0f, left %.0f" % (worst*1000, push.max()*1000)); d = deep(G)[0]
print("CLOAK points with something above them", int((d > 0).sum()), "deepest mm %.0f" % (max(0, d.max())*1000)); NU, NV = G.shape[0]-1, G.shape[1]-1; ids = np.arange((NU+1)*(NV+1)).reshape(NU+1, NV+1); FQ = [(ids[i, j], ids[i, j+1], ids[i+1, j+1], ids[i+1, j]) for i in range(NU) for j in range(NV)]; V = G.reshape(-1, 3)
# ---- game mesh: the settled grid itself, edges turned in; the hood lies as a soft pouch on the shoulders
def norms(G): n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n /= np.linalg.norm(n, axis=2, keepdims=True)+1e-12; c = G-np.array([0, 0, 0])-np.stack([np.zeros(G.shape[:2]), np.full(G.shape[:2], .02), G[..., 2]], -1); return n*np.sign((n*c).sum(2).mean())
N0 = norms(G); per = np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1); hgt = np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0); US, VS = per.sum()+.02, hgt.sum()+.02; uc, vc = (np.r_[0, np.cumsum(per)]+.01)/US, 1-(np.r_[0, np.cumsum(hgt)]+.01)/VS; uv = np.stack(np.meshgrid(uc, vc, indexing="ij"), -1)
fl = np.cross(V[FQ[0][1]]-V[FQ[0][0]], V[FQ[0][2]]-V[FQ[0][0]])@N0[0, 0] < 0; F = [q[::-1] if fl else q for q in FQ]; F = [[int(i) for i in q] for q in F]; P = [p for p in G.reshape(-1, 3)]; UV = [p for p in uv.reshape(-1, 2)]; NN = [p for p in N0.reshape(-1, 3)]; base = len(P)
rim = [ids[i, 0] for i in range(NU+1)]+[ids[NU, j] for j in range(1, NV+1)]+[ids[i, NV] for i in range(NU-1, -1, -1)]+[ids[0, j] for j in range(NV-1, 0, -1)]; inn = {0: ids[0, 0]}; TH = .0034
def step(i): a, c = divmod(int(i), NV+1); a2, c2 = min(max(a, 1), NU-1), min(max(c, 1), NV-1); return ids[a2, c2]
k = len(P)
for i in rim: P.append(G.reshape(-1, 3)[i]-N0.reshape(-1, 3)[i]*TH); UV.append(uv.reshape(-1, 2)[i]); NN.append(-N0.reshape(-1, 3)[i])
for i in rim: a = step(i); P.append(G.reshape(-1, 3)[a]-N0.reshape(-1, 3)[a]*TH*.9); UV.append(uv.reshape(-1, 2)[a]); NN.append(-N0.reshape(-1, 3)[a])
n = len(rim); cen = np.array(P)
for a in range(n):
    c = (a+1) % n
    for q in ([rim[a], rim[c], k+c, k+a], [k+a, k+c, k+n+c, k+n+a]): F.append([int(x) for x in (q if not fl else q)])
P = np.array(P); UV = np.array(UV); NN = np.array(NN)
# outward test for the turned edge: its first strip must face away from the cloth's middle
def carried(p, kk=26):
    """weights of what lies underneath: garment and skin together"""
    names = [str(n) for n in s.names]; cl = [n for n in tu["W"] if n not in names]; al = names+cl; A = np.zeros((len(tv), len(al))); [A.__setitem__((slice(None), al.index(n)), np.asarray(w)[:tu["base"]]) for n, w in tu["W"].items()]; m = (b[:, 2] > 1.36) & (b[:, 2] < 1.50) & ~fore & ~hand; Bw = np.zeros((m.sum(), len(al))); Bw[:, :len(names)] = s.W[m]; q = np.concatenate([tv, b[m]]); Q = np.concatenate([A, Bw]);
    if kind == "shawl": m = (b[:, 2] > 1.02) & (b[:, 2] < 1.50) & ~fore & ~hand; q = b[m]; Q = np.zeros((m.sum(), len(al))); Q[:, :len(names)] = s.W[m]      # carried by the body alone: skirt and overhang move too much at the waist
    d, i = cKDTree(q).query(p, k=kk); w = 1/(d+.02)**2; w /= w.sum(1, keepdims=True); return al, np.einsum("nk,nkb->nb", w, Q[i])
al, W = carried(G.reshape(-1, 3), 14 if kind == "shawl" else 26); Wg = W.reshape(NU+1, NV+1, -1); sg_ = 1.4 if kind == "shawl" else 2.2; Wg = gaussian_filter(Wg, (sg_, sg_, 0), mode="nearest"); hd = al.index("head"); nk = al.index("neck_01"); s3 = al.index("spine_03")
if kind in ("wrap", "mantle"):      # it lies on the trunk: an arm that is lifted slides under it and does not take it along
    for sd in "lr": Wg[..., al.index("clavicle_"+sd) if sd == "l" else s3] += Wg[..., al.index("upperarm_"+sd)]*(.75 if sd == "l" else 1); Wg[..., s3] += Wg[..., al.index("upperarm_"+sd)]*(.25 if sd == "l" else 0); Wg[..., al.index("upperarm_"+sd)] = 0
Wg[..., s3] += Wg[..., hd]+Wg[..., nk]*.7; Wg[..., nk] *= .3; Wg[..., hd] = 0; W = Wg.reshape(-1, len(al)); W = np.concatenate([W, W[rim], W[[step(i) for i in rim]]])
c4 = np.sort(W, 1)[:, -4][:, None]; W = np.where(W >= c4, W, 0); W /= W.sum(1, keepdims=True); mats = ["mantle"]*len(F); parts = dict(v=P, f=F, uv=[[tuple(UV[i]) for i in q] for q in F], n=NN)
if kind == "hooded":      # the hood, let down: a pouch of cloth lying round the neck and on the upper back
    A, C = 40, 14; th = np.linspace(-128, 128, A+1)*D2; H = np.zeros((A+1, C+1, 3)); nr = b[(b[:, 2] > 1.44) & (b[:, 2] < 1.50) & (np.abs(b[:, 0]) < .09)]; nc = np.array([0, nr[:, 1].mean()]); T_ = cKDTree(G.reshape(-1, 3))
    for i, t in enumerate(th):
        bk = .5+.5*np.cos(t); d = np.array([np.sin(t), np.cos(t)]); al_ = (nr[:, :2]-nc)@d; r0 = al_.max()*.96+.010; wd = .038+.075*bk**2; tall = .020+.026*bk; drop = .030+.150*bk**2.2
        for j in range(C+1): a = np.pi*j/C; x = (1-np.cos(a))/2; r = r0+wd*x+.014*np.sin(a*3+4*t)*np.sin(a)*bk; z = 1.468+.012*bk+tall*np.sin(a)**.8*(1-.35*x)-drop*x**1.5; H[i, j] = [nc[0]+d[0]*r, nc[1]+d[1]*r, z]
    H = np.stack([gaussian_filter(H[..., k_], (1.0, .5), mode="nearest") for k_ in range(3)], -1); H += (.004*np.sin(th*9+1)[:, None]*np.sin(np.linspace(0, np.pi, C+1))[None])[..., None]*np.array([0, 0, 1.])
    for i in range(A+1):      # never into the shoulders or the cloak
        for j in range(2, C+1): d_, k_ = T_.query(H[i, j], k=3); g_ = G.reshape(-1, 3)[k_].mean(0); n_ = N0.reshape(-1, 3)[k_].mean(0); x = (H[i, j]-g_)@n_; H[i, j] += n_*max(0, .007+(.010 if j < C-1 else 0)-x) if d_[0] < .06 else 0
    hn = np.cross(np.gradient(H, axis=1), np.gradient(H, axis=0)); hn /= np.linalg.norm(hn, axis=2, keepdims=True)+1e-9; hn *= np.sign(hn[A//2, C//2]@np.array([0, .5, 1.])); hi = np.arange((A+1)*(C+1)).reshape(A+1, C+1)+len(P); FH = [[int(hi[i, j]), int(hi[i, j+1]), int(hi[i+1, j+1]), int(hi[i+1, j])] for i in range(A) for j in range(C)]; Hq = H.reshape(-1, 3); q = FH[A//2*C+C//2]; o = len(P); x = np.cross(Hq[q[1]-o]-Hq[q[0]-o], Hq[q[2]-o]-Hq[q[0]-o])@hn[A//2, C//2]; FH = FH if x > 0 else [q[::-1] for q in FH]; hu = np.stack(np.meshgrid(np.linspace(.1, .9, A+1)*min(1, .72/US)+.05, .5+np.linspace(-.5, .5, C+1)*.24/VS, indexing="ij"), -1).reshape(-1, 2); _, WH = carried(Hq, 40); WH = gaussian_filter(WH.reshape(A+1, C+1, -1), (2, 3, 0), mode="nearest"); WH[..., s3] += WH[..., hd]+WH[..., nk]*.5; WH[..., nk] *= .5; WH[..., hd] = 0; WH = WH.reshape(-1, len(al)); c4 = np.sort(WH, 1)[:, -4][:, None]; WH = np.where(WH >= c4, WH, 0); WH /= WH.sum(1, keepdims=True)
    parts = dict(v=np.vstack([P, Hq]), f=F+FH, uv=parts["uv"]+[[tuple(hu[i-o]) for i in q] for q in FH], n=np.vstack([NN, hn.reshape(-1, 3)])); W = np.vstack([W, WH]); mats = ["mantle"]*len(parts["f"])
put("cloak", **parts, mat=mats, c=np.ones((len(parts["v"]), 4)), W={n_: W[:, i] for i, n_ in enumerate(al) if W[:, i].max() > 0}, morph={}, us=US, vs=VS, base=base, grid=(NU, NV), **(dict(skip=slv) if kind == "wrap" else {}))
# ---- what holds it: a bronze ring brooch on the right shoulder, or a wooden toggle and its cord at the throat
if kind in ("pinned", "hooded"):
    j0, j1 = (2, 5) if kind == "pinned" else (1, 3); c = (G[0, j0:j1]+G[-1, j0:j1]).mean(0)/2; n = N0[0, j0:j1].sum(0)+N0[-1, j0:j1].sum(0); n = n/np.linalg.norm(n); q = np.concatenate([G[0:4, 0:7].reshape(-1, 3), G[-4:, 0:7].reshape(-1, 3)]); m = np.linalg.norm((q-c)-((q-c)@n)[:, None]*n, axis=1) < .028; c = c+n*(((q[m]-c)@n).max(initial=0)+.003); ac = (G[0, j0:j1]-G[-1, j0:j1]).mean(0); ac -= n*(ac@n); ac = ac/np.linalg.norm(ac) if np.linalg.norm(ac) > .004 else np.cross(n, [0, 0, 1.]); dn = np.cross(n, ac); jv, jf = [], []; IR = (.55, .25)
    def rod(p, r, ns=8):
        p = np.asarray(p, float); r = np.broadcast_to(r, len(p)); T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); o = n-T*(T@n)[:, None]; o /= np.linalg.norm(o, axis=1, keepdims=True); s_ = np.cross(T, o); k0 = sum(len(x) for x in jv); L = len(p); jv.append(np.concatenate([p+(o*np.cos(a)+s_*np.sin(a))*r[:, None] for a in np.linspace(0, 2*np.pi, ns, endpoint=False)])); f = [(k0+j*L+i, k0+j*L+i+1, k0+((j+1) % ns)*L+i+1, k0+((j+1) % ns)*L+i) for j in range(ns) for i in range(L-1)]; v = jv[-1]; x = np.cross(v[f[1][1]-k0]-v[f[1][0]-k0], v[f[1][3]-k0]-v[f[1][0]-k0]); jf.extend(f if x@(v[f[1][0]-k0]-p[(f[1][0]-k0) % L]) > 0 else [q[::-1] for q in f])
    if kind == "pinned":
        a = np.linspace(-np.pi/2+.22, 1.5*np.pi-.22, 23); rod(c+n*.0022+(ac[None]*np.cos(a)[:, None]+dn[None]*np.sin(a)[:, None])*.0205, .0024)
        for e in (0, -1): q = c+n*.0024+(ac*np.cos(a[e])+dn*np.sin(a[e]))*.0205; rod([q-ac*.0045, q-ac*.0038, q, q+ac*.0038, q+ac*.0045], [.0004, .0032, .0040, .0032, .0004])
        t_ = np.linspace(-1, 1, 7); rod(c+dn[None]*0+ac[None]*(t_*.031)[:, None]+n*(.0062-.0085*t_**2)[:, None], np.interp(t_, [-1, -.8, .7, 1], [.0021, .0017, .0013, .0004]), 6)
    else:
        t_ = np.linspace(-1, 1, 9); ax = ac*.5+dn*.86; rod(c+n*.0052+ax[None]*(t_*.022)[:, None], np.interp(np.abs(t_), [0, .15, .3, .9, 1], [.0040, .0046, .0058, .0048, .0006]))
        for e in (-1, 1): rod([c+ac*e*.002+n*.0095, c+ac*e*.007+n*.0080, c+ac*e*.017+n*.0028, c+ac*e*.026+n*.0012], .0014, 6)
    J_ = np.concatenate(jv); wj = (W[ids[0, j0:j1]].sum(0)+W[ids[-1, j0:j1]].sum(0)); wj = np.where(wj >= np.sort(wj)[-4], wj, 0); wj /= wj.sum(); uj = np.stack([IR[0]+.04*rg.uniform(-1, 1, len(J_)), IR[1]+.10*rg.uniform(-1, 1, len(J_))], 1); put("jewel", v=J_, f=jf, uv=[[tuple(uj[i]) for i in q] for q in jf], mat=["leather"]*len(jf), n=np.full(J_.shape, np.nan), c=np.ones((len(J_), 4)), W={n_: np.full(len(J_), wj[i]) for i, n_ in enumerate(al) if wj[i] > 0}, morph={})
# ---- cloth pictures: colour with wear and dirt, folds finer than the mesh as relief
N1, N2 = 1024, int(round(1024*VS/US/64))*64; N2 = min(max(N2, 512), 1024); y, x = np.mgrid[0:N2, 0:N1].astype(float)+.5; X, Z = x/N1*US, y/N2*VS; mm = US/N1*1000; nz = lambda sy, sx, sd: (lambda q: q/q.std())(gaussian_filter(np.random.default_rng(sd).standard_normal((N2, N1)), (sy, sx), mode="wrap")); srgb = lambda c: np.where(np.clip(c, 0, 1) <= .0031308, np.clip(c, 0, 1)*12.92, 1.055*np.clip(c, 0, 1)**(1/2.4)-.055); sv = lambda a, f: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).save(os.path.join(TEXD, f))
n1, n2, n3 = nz(48, 40, 1), nz(14, 12, 2), nz(4, 3, 3); edge = np.minimum(np.minimum(X, US-X), np.minimum(Z, VS-Z)); low = np.clip(1-(VS-Z)/.16+.12*n2, 0, 1); col = np.array(CK["cloth"])*(1+.028*nz(1.0, 300, 4)+.03*nz(7, 380, 5)+.05*n1+.028*n2)[..., None]; col = col*(1-.5*CK["dirt"]*low[..., None])+np.array(CK.get("dirt_c", (.16, .12, .08)))*.5*CK["dirt"]*low[..., None]; wn = CK["wear"]*np.clip(n2*.5+n3*.35, 0, 1.3)[..., None]; col = col*(1+.20*wn)+.018*wn; col *= (1-.20*np.exp(-((edge-.012)/.004)**2))[..., None]
if CK.get("border"): bd = (ss((edge-.022)/.002)*ss((.040-edge)/.002))[..., None]; col = col*(1-bd)+np.array(CK["border"])*(1+.1*n2)[..., None]*bd
if CK.get("goat"): col *= (1+.16*nz(16, 1.3, 7)+.10*nz(5, .8, 8))[..., None]      # long hair of the goat wool, lying downwards
cur = gaussian_filter(G, (1.2, 1.2, 0))-gaussian_filter(G, (4, 4, 0)); cav = np.clip(1+(cur*N0).sum(2)/(.0045 if kind == "wrap" else .010), .25 if kind == "wrap" else .35, 1); cav = map_coordinates(cav, [np.clip(np.interp(X[0], uc*US, np.arange(NU+1)), 0, NU)[None].repeat(N2, 0), np.clip(np.interp(Z[:, 0], (1-vc)*VS, np.arange(NV+1)), 0, NV)[:, None].repeat(N1, 1)], order=1); col *= ((.50+.50*cav) if kind == "wrap" else (.80+.20*cav))[..., None]
Hc = nz(9, 6, 9)*.20+nz(3.5, 2.5, 10)*.06+(nz(14, 1.2, 11)*.10 if CK.get("goat") else 0); gx, gy = np.gradient(Hc, axis=1)/mm, np.gradient(Hc, axis=0)/mm; nn = np.dstack([-gx*1.1, gy*1.1, np.ones((N2, N1))]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); sv(srgb(col), "mantle_color.png"); sv(nn*.5+.5, "mantle_normal.png"); sv(np.dstack([cav, np.clip(.92+.02*n2, 0, 1), np.zeros_like(cav)]), "mantle_orm.png"); json.dump(dict(weave=[round(US/CK.get("tile", .042), 2), round(VS/CK.get("tile", .042), 2)]), open(os.path.join(SRC, "mantle.json"), "w")); print("CLOAK tris", sum(len(q)-2 for q in parts["f"]), "size m %.2f %.2f" % (US, VS))
