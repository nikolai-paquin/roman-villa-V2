"""New UV layout for the visible skin (head sheet and limbs sheet) and a texel rasteriser. Plain python + numpy/scipy. -> atlas.npz
Source UVs are MakeHuman's (base.obj), so the CC0 skins can be resampled into the new sheets."""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import S, SRC
def load_obj():
    V, T, F, FT = [], [], [], []; g = None
    for l in open(os.path.join(SRC, "blender-home/extensions/user_default/mpfb/data/3dobjs/base.obj")):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append(p[1:4])
        elif p[0] == 'vt': T.append(p[1:3])
        elif p[0] == 'g': g = p[1]
        elif p[0] == 'f' and g == 'body': F.append([int(a.split('/')[0])-1 for a in p[1:]]); FT.append([int(a.split('/')[1])-1 for a in p[1:]])
    F = [f+[f[2]] if len(f) == 3 else f for f in F]; FT = [f+[f[2]] if len(f) == 3 else f for f in FT]
    return np.array(T, float), np.array(F), np.array(FT)
def islands(FT, n):
    p = np.arange(n)
    def find(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for f in FT:
        r = find(f[0])
        for k in f[1:]: p[find(k)] = r
    return np.array([find(f[0]) for f in FT])
def pack(isl, T, FT, scale, rot, W=1.0, pad=.006):
    """shelf pack. isl: island id per face; scale(id)->texel density multiplier; rot(id)->0/90/-90 degrees"""
    items = []
    for i in np.unique(isl):
        m = isl == i; uv = T[FT[m]].reshape(-1, 2); a = np.radians(rot(i)); M = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])*scale(i); q = uv@M.T; lo, hi = q.min(0), q.max(0); items.append((i, M, lo, hi-lo))
    items.sort(key=lambda t: -t[3][1]); x = y = pad; row = 0; out = {}
    for i, M, lo, sz in items:
        if x+sz[0]+pad > W: x = pad; y += row+pad; row = 0
        out[i] = (M, lo, np.array([x, y])); x += sz[0]+pad; row = max(row, sz[1])
    return out, y+row+pad
def raster(uv, tri, size):
    """uv (N,2) in 0..1 (v up), tri (M,3) -> tri index map (-1 empty) and barycentrics; row 0 = top (v = 1)"""
    idx = -np.ones((size, size), np.int32); bc = np.zeros((size, size, 3), np.float32); P = uv*size; P = np.stack([P[:, 0], size-P[:, 1]], 1)
    for t, (a, b, c) in enumerate(tri):
        A, B, C = P[a], P[b], P[c]; x0, y0 = np.floor(np.minimum(np.minimum(A, B), C)-.5).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(A, B), C)+.5).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, size-1), min(y1, size-1)
        if x1 < x0 or y1 < y0: continue
        d = (B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if abs(d) < 1e-12: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); l0 = ((B[1]-C[1])*(X-C[0])+(C[0]-B[0])*(Y-C[1]))/d; l1 = ((C[1]-A[1])*(X-C[0])+(A[0]-C[0])*(Y-C[1]))/d; l2 = 1-l0-l1
        m = (l0 >= -1e-5) & (l1 >= -1e-5) & (l2 >= -1e-5); s = idx[y0:y1+1, x0:x1+1]; m &= s < 0; s[m] = t; bc[y0:y1+1, x0:x1+1][m] = np.stack([l0, l1, l2], -1)[m]
    return idx, bc
def fill(img, mask, r=24):
    """bleed colours outside the islands"""
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(~mask, return_distances=False, return_indices=True); return img[i[0], i[1]]
if __name__ == "__main__":
    s = S(); T, F, FT = load_obj(); c = s.body[F].mean(1); up = lambda pre: s.W[:, [i for i, n in enumerate(s.names) if n.split("_")[0] in pre]].sum(1)[F].mean(1)
    head = (c[:, 2] > 1.31) & (up(("head", "neck", "spine", "clavicle")) > .5) & (np.abs(c[:, 0]) < .19) & ((c[:, 2] > 1.38) | (np.abs(c[:, 0]) < .15))
    arm = (up(("lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")) > .02) | ((up(("upperarm",)) > .5) & (c[:, 2] < 1.30)); leg = (c[:, 2] < .66) & (up(("thigh", "calf", "foot", "ball")) > .5)
    out = {}
    for name, mask, W in (("head", head, 1), ("limbs", (arm | leg) & ~head, 1)):
        f = np.where(mask)[0]; ft = FT[f]; isl = islands(ft, len(T)); info = {}
        for i in np.unique(isl): m = isl == i; uv = T[ft[m]].reshape(-1, 2); info[i] = (m.sum(), uv.min(0), uv.max(0), c[f[m]].mean(0))
        def scale(i):
            n, lo, hi, cc = info[i]
            if name == "head": return 1.0 if n > 2000 else (.80 if cc[2] < 1.47 else (1.1 if abs(cc[0]) > .03 else .42))
            return 1.9 if (cc[2] < .95 and cc[2] > .7 and hi[1] < .25) else (1.05 if cc[2] < .2 else (.95 if cc[2] > .8 else .62))
        def rot(i): return 90 if (name == "head" and info[i][0] > 2000) else 0
        lo_, hi_ = .1, 8.0
        for _ in range(40):
            k = (lo_+hi_)/2; wide = max((info[i][2]-info[i][1])[1 if rot(i) else 0]*scale(i)*k for i in info)+.012; pl, H = pack(isl, T, ft, lambda i: scale(i)*k, rot)
            if H <= 1 and wide <= 1: lo_ = k
            else: hi_ = k
        pl, H = pack(isl, T, ft, lambda i: scale(i)*lo_, rot); nuv = np.zeros(ft.shape+(2,))
        for i, (M, l, o) in pl.items(): m = isl == i; nuv[m] = T[ft[m]]@M.T-l+o
        if name == "head":      # warp the big head island: more texels on the face, fewer on the scalp under the hair
            big = [i for i in info if info[i][0] > 2000][0]; m = isl == big; q = nuv[m]; lo2, hi2 = q.reshape(-1, 2).min(0), q.reshape(-1, 2).max(0); t = (q-lo2)/(hi2-lo2); g = np.linspace(0, 1, 2001)
            for ax, cen, wd, amp in ((0, .5, .17, 1.7), (1, .72, .24, 1.3)):
                den = 1+amp*np.exp(-((g-cen)/wd)**2); cum = np.r_[0, np.cumsum((den[1:]+den[:-1])/2)]; cum /= cum[-1]; t[..., ax] = np.interp(t[..., ax], g, cum)
            top = 1-.006; free = top-H; nuv[m] = lo2+t*(hi2-lo2)*np.array([1, 1]); others = ~m; grow = max(0, 1-.006-nuv[others].reshape(-1, 2)[:, 1].max()); nuv[others] += np.array([0, grow]); nuv[m] = lo2+t*((hi2-lo2)+np.array([0, grow]))
        # merge identical corners
        key = np.stack([ft.ravel()], 1); u, first, inv = np.unique(ft.ravel(), return_index=True, return_inverse=True); uvn = nuv.reshape(-1, 2)[first]; out[name+"_f"] = f; out[name+"_uvi"] = inv.reshape(ft.shape); out[name+"_uv"] = uvn; out[name+"_src"] = T[u]; out[name+"_v"] = F[f]
        print(name, "faces", len(f), "scale %.2f" % lo_, "height used %.2f" % H, [(int(v[0]), v[3].round(2).tolist(), round(scale(i)*lo_, 2)) for i, v in info.items()])
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (900, 900), "white"); d = ImageDraw.Draw(im)
        for q in nuv: d.polygon([(a*900, 900-b*900) for a, b in q], outline=(40, 40, 160))
        im.save(os.path.join(SRC, "tex", "uv_"+name+".png"))
    np.savez(os.path.join(SRC, "atlas.npz"), **out)
