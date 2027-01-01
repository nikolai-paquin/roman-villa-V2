"""Contact sheet of a clip with the body, stand-in furniture and the held things.
sheet.py sit out.png [n=10] [az=-35,60] [frames=0,12,...] [close=l|r|head] [w=1.5] : az in degrees, 0 = from the front, 90 = from his left. close follows a hand.
From another script: draw(out, cells) with cells = [(body verts or None, [(verts, faces, colour), ...], centre, azimuth, scale)]"""
import subprocess; from motion import *
FACE = [tuple(f) for f in s.faces.tolist()]; _d = {n: s.W[:, i] for i, n in enumerate(s.names)}
_cl = _d["pelvis"]+_d["spine_01"]+_d["spine_02"]+_d["spine_03"]+_d["thigh_l"]+_d["thigh_r"]+_d["clavicle_l"]+_d["clavicle_r"]+_d["upperarm_l"]+_d["upperarm_r"]; _low = sum(_d[n+k] for n in ("calf_", "foot_", "ball_") for k in "lr"); CLOTH = np.array([_cl[list(f)].mean() > .5 for f in FACE]); FQ = np.array(FACE)
BC, SC, WC = (.62, .55, .42), (.72, .50, .38), (.45, .32, .22)
def box(lo, hi):
    a, b = np.array(lo, float), np.array(hi, float); v = np.array([[(a, b)[(i >> j) & 1][j] for j in range(3)] for i in range(8)]); return v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
def rod(a, b, r, n=10):
    a, b = np.asarray(a, float), np.asarray(b, float); u = nrm(b-a); p = nrm(np.cross(u, [.3, .5, .8])); q = np.cross(u, p); t = np.arange(n)*2*np.pi/n; ring = np.outer(np.cos(t), p)*r+np.outer(np.sin(t), q)*r; return np.concatenate([a+ring, b+ring]), [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[tuple(range(n))[::-1], tuple(range(n, 2*n))]
def kit_mesh(g):
    """a kit.Kit as (verts, faces, colour) lists in Blender axes"""
    TC = dict(wood_fine=(.42, .28, .18), bronze=(.55, .42, .2), linen=(.8, .76, .66), terracotta=(.62, .33, .2), marble=(.85, .84, .8), wood_boards=(.5, .36, .22), wood_beam=(.4, .28, .18)); return [(np.array([(p[0], -p[2], p[1]) for p in q["p"]], float), q["f"], tuple(min(1, a*b*1.4) for a, b in zip(TC.get(m, (.6, .6, .6)), np.mean(q["c"], 0)))) for (_, m, _, _), q in g.groups.items()]
def draw(out, cells, cols, w=1.5, h=1.9, px=170, pitch=10, clip=False):
    """cells row by row; each: (list of (verts, faces, colour, smooth), look-at point, azimuth, zoom)"""
    acc = {}; rows = (len(cells)+cols-1)//cols; T = np.radians(pitch); Pm = np.array([[1, 0, 0], [0, np.cos(T), -np.sin(T)], [0, np.sin(T), np.cos(T)]])
    for i, (things, c, az, zoom) in enumerate(cells):
        Q = Pm@axang(Z, -az); o = np.array([(i % cols+.5)*w, 0, (rows-1-i//cols+.5)*h])
        for v, f, col, sm in things:
            v = (np.asarray(v)-c)@Q.T*zoom+o
            if clip:
                ok = (np.abs(v[:, 0]-o[0]) < w*.49) & (np.abs(v[:, 2]-o[2]) < h*.49); f = [q for q in (f.tolist() if isinstance(f, np.ndarray) else f) if ok[list(q)].all()]
                if not f: continue
            k = (tuple(np.round(col, 3)), sm); a = acc.setdefault(k, [[], [], [], 0]); a[0].append(v)
            if isinstance(f, np.ndarray): a[1].append(f.ravel()+a[3]); a[2].append(np.full(len(f), f.shape[1]))
            else: a[1].append(np.concatenate([np.array(q) for q in f])+a[3]); a[2].append(np.array([len(q) for q in f]))
            a[3] += len(v)
    d = dict(n=len(acc), size=np.array([cols*w, rows*h]), px=px)
    for i, ((col, sm), a) in enumerate(acc.items()): d.update({"v%d" % i: np.concatenate(a[0]), "f%d" % i: np.concatenate(a[1]), "l%d" % i: np.concatenate(a[2]), "c%d" % i: np.array(col), "s%d" % i: sm})
    p = os.path.join(TMP, "layout_%d.npz" % os.getpid()); np.savez(p, **d); r = subprocess.run([os.path.join(HERE, "run.sh"), "sheet_render.py", p, os.path.abspath(out)], capture_output=True, text=True); os.remove(p)
    if r.returncode or not os.path.exists(out): print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit("render failed")
def body(v): return [(v, FQ[CLOTH], BC, True), (v, FQ[~CLOTH], SC, True)]
def furniture(meta):
    o = []
    for r in meta.get("works_on", []):
        if r["kind"] == "rail": o.append((*rod((-.7, -r["at"][2], r["at"][1]), (.7, -r["at"][2], r["at"][1]), r["size"][1]/2), WC, False))
        elif r["kind"] == "post": o.append((*rod((r["at"][0], -r["at"][2], 0), (r["at"][0], -r["at"][2], r["top"]), .075), WC, False))
        elif r["kind"] == "edge": o.append((*box((-.6, -r["at"][2]-.12, 0), (.6, -r["at"][2], r["top"])), (.6, .55, .5), False))
        elif r["kind"] == "cart bed": o.append((*box((-.5, -r["at"][2]-.4, r["top"]-.05), (.5, -.43, r["top"])), WC, False))
        elif r["kind"] == "manger": o.append((*box((-.7, -r["at"][2]-.5, r["top"]-.25), (.7, -r["at"][2], r["top"])), WC, False))
        elif r["kind"] in ("vat", "buried jar"):
            c0, rr = (np.array([0, -r["at"][2]-.6, 0]), .6) if r["kind"] == "vat" else (np.array([r["at"][0], -r["at"][2], 0]), .22); an = np.radians(np.arange(0, 360, 20)); ring = lambda k, z: c0+np.stack([np.cos(an)*k, np.sin(an)*k, 0*an+z], 1); v = np.r_[ring(rr, 0), ring(rr, r["top"]), ring(rr-.05, r["top"]), ring(rr-.05, r["top"]-.2)]; n_ = len(an); o.append((v, np.array([[i+k*n_, (i+1) % n_+k*n_, (i+1) % n_+(k+1)*n_, i+(k+1)*n_] for k in range(3) for i in range(n_)]), (.62, .42, .32), False))
        elif r["kind"] == "vine row": o += [(*rod((x, -r["at"][2]-.10, .4), (x, -r["at"][2]-.10, 1.75), .02), (.30, .24, .16), False) for x in (-.6, .6)]+[(*box((-.7, -r["at"][2]-.35, z-.012), (.7, -r["at"][2], z+.012)), (.35, .48, .25), False) for z in (.55, 1.75)]
        elif r["kind"] == "hedge": o.append((*box((-.75, -r["at"][2]-.6, 0), (.75, -r["at"][2], r["top"])), (.30, .42, .22), False))
        elif r["kind"] == "bed": o.append((*box((-.7, -r["at"][2]-1.1, 0), (.7, -r["at"][2], r["top"])), (.45, .34, .24), False))
        elif r["kind"] == "tank wall": o.append((*box((-.9, 1.1, r["floor"]-.02), (.9, 1.9, r["floor"])), (.45, .44, .42), False))
    for r in meta.get("rests", []):
        a, z_ = np.array(r["at"], float), np.array(r["size"], float); lo, hi = a-z_/2, a+z_/2; b = box((lo[0], -hi[2], lo[1]), (hi[0], -lo[2], hi[1])); o.append((*b, (.45, .36, .3) if r["kind"] not in ("couch", "bed") else (.5, .25, .22), False) if r["kind"] not in ("cushion", "pillow") else (*b, (.75, .72, .65), False))
    return o
_props = None
def props():
    global _props
    if _props is None:
        _props = {}; p = os.path.join(HERE, "../house"); sys.path[:0] = [p, os.path.join(HERE, "../proof")]
        try:
            import held, kit
            def loose(n): _props[n] = kit.Kit(); return _props[n]
            held.build(loose)
        except ImportError as e: print("no held things yet:", e)
        _props = {k: kit_mesh(v) for k, v in _props.items()}; g_ = os.path.join(HERE, "../../sources/person/build/gear/props.npz")
        if os.path.exists(g_):      # the guards' gear: cast/gear.py
            z = np.load(g_); one = lambda n, c: [(z[n+"_v"]@np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]), z[n+"_f"], c)]; _props.update(spear=one("spear", WC), vine=one("vine", WC), wood_sword=one("wood_sword", WC), shield=one("shield", (.62, .18, .14))+one("shield_bar", WC))
    return _props
def shown(h, sec): a = h.get("when"); return a is None or sec is None or (a[0] <= sec < a[1] if a[0] <= a[1] else sec >= a[0] or sec < a[1])
def carried(meta, R, P, sec=None):
    """held things for one frame, placed exactly as the game will"""
    o = []; Ci = CG.T
    for h in meta.get("moves", []):
        t_ = np.array(h["seconds"]); j = int(np.clip(np.searchsorted(t_, sec or 0, "right")-1, 0, len(t_)-1)); k = min(j+1, len(t_)-1); w = 0 if k == j else ((sec or 0)-t_[j])/(t_[k]-t_[j]); q = np.array(h["quaternion"][j])*(1-w)+np.array(h["quaternion"][k])*w; q /= np.linalg.norm(q); at = np.array(h["at"][j])*(1-w)+np.array(h["at"][k])*w; Rq = Ci@r_from(np.r_[q[3], q[:3]][None])[0]@CG
        for v, f, c in props().get(h["then"] if "then" in h and (sec or 0) >= meta["turn"] else h["prop"], []): o.append((mv(Rq, v)+Ci@at, f, c, False))
    for h in meta.get("holds", []):
        if not shown(h, sec): continue
        i = ix[h["bone"]]; q = np.array(h["quaternion"]); Rq = Ci@r_from(np.r_[q[3], q[:3]][None])[0]@CG; pg = Ci@np.array(h["position"])
        for v, f, c in props().get(h["prop"], []): o.append((mv(R[i], mv(Rq, v)+pg)+P[i], f, c, False))
    for h in meta.get("works_on", []):
        if h["kind"] == "windlass":          # the drum turns with the pull
            a, b = meta["pull"]; u = np.clip(((sec or 0)-a)/(b-a), 0, 1); u = u**3*(10-15*u+6*u*u); c0 = Ci@np.array(h["at"]); o.append((*rod(c0-np.array([.5, 0, 0]), c0+np.array([.5, 0, 0]), .07), WC, False))
            for i in range(h["bars"]): w = np.radians(h["start"]+h["turn"]*(u+i)); o.append((*rod(c0, c0+np.array([0, np.sin(w), np.cos(w)])*h["bar"], .02), WC, False))
    for h in meta.get("lies", []):
        q = np.array(h["quaternion"]); Rq = Ci@r_from(np.r_[q[3], q[:3]][None])[0]@CG
        for v, f, c in props().get(h["prop"], []): o.append((mv(Rq, v)+Ci@np.array(h["at"]), f, c, False))
    return o
def clip(name):
    c = np.load(os.path.join(CLIPS, name+".npz")); j = os.path.join(CLIPS, "clips.json"); m = json.load(open(j))["clips"].get(name, {}) if os.path.exists(j) else {}; return c["R"], c["t"], m
if __name__ == "__main__":
    name, out = sys.argv[1:3]; o = dict(a.split("=", 1) for a in sys.argv[3:]); R, t, m = clip(name); F = len(R); n = int(o.get("n", 10)); fs = np.array([int(q) for q in o["frames"].split(",")]) if "frames" in o else np.linspace(0, F-(0 if m.get("loop") else 1), n, endpoint=not m.get("loop")).astype(int); P, _ = s.fk(R, t); V = skin(R, t, fs); az = [float(q) for q in o.get("az", "-35,60").split(",")]; cl = o.get("close"); fur = furniture(m) if o.get("fur", "1") == "1" else []; floor = [(*box((-.7, -.7, -.01), (.7, .7, 0)), (.7, .68, .64), False)]; cells = []; w = float(o.get("w", 1.5)); h = float(o.get("h", 1.95)); mid = np.array([float(q) for q in o["at"].split(",")]) if "at" in o else np.r_[P[fs, 1, :2].mean(0), .86]
    if "with" in o:            # with=sit:0,-.5 draws a second person, the first picture of that clip, standing there
        w_, at_ = o["with"].split(":"); R2, t2, m2 = clip(w_); off = np.r_[[float(q) for q in at_.split(",")], 0.][:3]; fur = fur+[(np.asarray(q[0])+off, *q[1:]) for q in body(skin(R2, t2, [0])[0])+furniture(m2)]
    for a in az:
        for i, f in enumerate(fs):
            c = mid if not cl else P[f, ix["head"]]+np.array([0, -.03, .06]) if cl == "head" else P[f, ix["middle_01_"+cl]]; cells.append((body(V[i])+fur+carried(m, R[f], P[f], f/FPS)+([] if cl else floor), c, a, float(o.get("zoom", 6 if cl else 1))))
    draw(out, cells, len(fs), w, h, int(o.get("px", 170)), float(o.get("pitch", 10)), clip=bool(cl)); print(out, "frames", fs.tolist())
