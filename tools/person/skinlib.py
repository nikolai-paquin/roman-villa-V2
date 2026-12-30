"""Texel-space tools for painting skin: every texel knows its 3D position, so pores, stubble and wrinkles are placed in millimetres."""
import numpy as np, os
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
from anim import S as Skel, SRC
from atlas import raster, fill
MH = os.path.join(SRC, "mh", "skins")
def lin(c): return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)
def sstep(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
class Sheet:
    def __init__(s, name, size, rng=7):
        z = np.load(os.path.join(SRC, "atlas.npz")); sk = Skel(); s.sk = sk; s.size = size; s.rng = np.random.default_rng(rng); s.name = name
        q = z[name+"_uvi"]; v = z[name+"_v"]; uv = z[name+"_uv"]; tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); tv = np.concatenate([v[:, [0, 1, 2]], v[:, [0, 2, 3]]])
        cache = os.path.join(SRC, "tex", f"raster_{name}_{size}.npz"); sig = float(uv.sum()+len(tri))
        if os.path.exists(cache) and abs(np.load(cache)["sig"]-sig) < 1e-6: c = np.load(cache); idx, bc = c["idx"], c["bc"]
        else: idx, bc = raster(uv, tri, size); np.savez(cache, idx=idx, bc=bc, sig=sig)
        s.mask = idx >= 0; s.ij = np.where(s.mask); t = idx[s.mask]; b = bc[s.mask].astype(np.float64); s.t = t; s.n = len(t)
        body = sk.body; N = np.zeros_like(body); f = sk.faces; fn = np.cross(body[f[:, 2]]-body[f[:, 0]], body[f[:, 3]]-body[f[:, 1]])
        for k in range(4): np.add.at(N, f[:, k], fn)
        N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12; s.vn = N
        ip = lambda A, ix: np.einsum('nk,nkj->nj', b, A[ix[t]])
        s.P = ip(body, tv); s.N = ip(N, tv); s.N /= np.linalg.norm(s.N, axis=1, keepdims=True); s.src = ip(z[name+"_src"], tri); s.W = lambda names: np.einsum('nk,nk->n', b, sk.W[:, [sk.ix[n] for n in names]].sum(1)[tv[t]])
        U = uv[tri]; X = body[tv]; e1, e2 = X[:, 1]-X[:, 0], X[:, 2]-X[:, 0]; d1, d2 = (U[:, 1]-U[:, 0])*size, (U[:, 2]-U[:, 0])*size; det = d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0]; det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]
        Pu = (e1*d2[:, 1:]-e2*d1[:, 1:])/det; Pv = (e2*d1[:, :1]-e1*d2[:, :1])/det; s.area = np.linalg.norm(np.cross(e1, e2), axis=1)/np.maximum(np.abs(det[:, 0]), 1e-9)
        # average the texel jacobian at vertices so gradients do not show facets
        def smooth(A):
            acc = np.zeros((len(uv), 3)); cnt = np.zeros(len(uv))
            for k in range(3): np.add.at(acc, tri[:, k], A); np.add.at(cnt, tri[:, k], 1)
            return np.einsum('nk,nkj->nj', b, (acc/np.maximum(cnt, 1)[:, None])[tri[t]])
        s.Pu, s.Pv = smooth(Pu), smooth(Pv); s.pxmm = 1/np.sqrt(np.maximum(s.area[t], 1e-14))/1000
    def img(s, vals, fillv=0.0):
        vals = np.asarray(vals); o = np.full((s.size, s.size)+vals.shape[1:], fillv, np.float32); o[s.mask] = vals; return o
    def vals(s, im): return im[s.mask]
    def bleed(s, vals): return fill(s.img(vals), s.mask)
    def source(s, rel, order=1, blur=0):
        im = np.asarray(Image.open(os.path.join(MH, rel)).convert("RGB"), np.float32)/255; h, w = im.shape[:2]; c = np.stack([(1-s.src[:, 1])*h-.5, s.src[:, 0]*w-.5]); out = []
        for k in range(3): a = im[..., k]; a = gaussian_filter(a, blur) if blur else a; out.append(map_coordinates(a, c, order=order, mode='nearest'))
        return np.stack(out, 1)
    def noise(s, scale, seed=0, octaves=3):
        """smooth 3D value noise, feature size `scale` metres, about -1..1"""
        rg = np.random.default_rng(seed); o = np.zeros(s.n); a = 1; tot = 0
        for k in range(octaves):
            g = rg.standard_normal((48, 48, 48)).astype(np.float32); c = (s.P.T/(scale/2**k)+rg.uniform(0, 48, 3)[:, None]) % 48; o += a*map_coordinates(g, c, order=1, mode='grid-wrap'); tot += a*a; a *= .55
        return o/np.sqrt(tot)/.6
    def scatter(s, per_cm2, weight=None):
        """random surface points (texel indices), density per cm2 modulated by weight"""
        a = s.area[s.t]*1e4*per_cm2*(1 if weight is None else np.clip(weight, 0, None)); return np.where(s.rng.random(s.n) < a)[0]
    def strokes(s, pts, dirs, length, width_mm, taper=True, jitter=.25, steps=None):
        """draw short hairs starting at texels pts along 3D tangent directions dirs; returns coverage 0..1 per texel image"""
        im = np.zeros((s.size, s.size), np.float32)
        if not len(pts): return im      # nobody grows hair there
        P0 = np.stack([s.ij[1][pts]+.5, s.ij[0][pts]+.5], 1).astype(float); Pu, Pv = s.Pu[pts], s.Pv[pts]
        g11, g12, g22 = (Pu*Pu).sum(1), (Pu*Pv).sum(1), (Pv*Pv).sum(1); det = g11*g22-g12**2+1e-30; du, dv = (dirs*Pu).sum(1), (dirs*Pv).sum(1); a = (g22*du-g12*dv)/det; b_ = (g11*dv-g12*du)/det
        step = np.stack([a, -b_], 1)*np.asarray(length).reshape(-1, 1); L = np.linalg.norm(step, axis=1); n = steps or int(np.clip(np.percentile(L, 98)*1.6, 4, 260)); ang = s.rng.normal(0, jitter, len(pts)); c, sn = np.cos(ang), np.sin(ang); step = np.stack([step[:, 0]*c-step[:, 1]*sn, step[:, 0]*sn+step[:, 1]*c], 1); bend = s.rng.normal(0, .12, len(pts))
        w = np.asarray(width_mm)*s.pxmm[pts]; dens = np.minimum(L/n, 1)
        for k in range(n):
            t = (k+.5)/n; q = P0+step*t+np.stack([-step[:, 1], step[:, 0]], 1)*(bend*t*t)[:, None]; i = np.floor(q-.5).astype(int); f = q-.5-i; av = w*dens*(1-t*.8 if taper else 1)
            for dx in (0, 1):
                for dy in (0, 1):
                    x, y = i[:, 0]+dx, i[:, 1]+dy; m = (x >= 0) & (y >= 0) & (x < s.size) & (y < s.size); np.add.at(im, (y[m], x[m]), (av*np.abs(1-dx-f[:, 0])*np.abs(1-dy-f[:, 1]))[m])
        return im
    def normal(s, h_mm, strength=1.0):
        """tangent-space normal map (OpenGL, +Y up) from a height field in millimetres (per texel values)"""
        H = fill(s.img(np.asarray(h_mm, np.float32)/1000), s.mask); hu = (np.roll(H, -1, 1)-np.roll(H, 1, 1))/2; hv = -(np.roll(H, -1, 0)-np.roll(H, 1, 0))/2; hu, hv = s.vals(hu)*strength, s.vals(hv)*strength
        g11, g12, g22 = (s.Pu*s.Pu).sum(1), (s.Pu*s.Pv).sum(1), (s.Pv*s.Pv).sum(1); det = g11*g22-g12**2+1e-30; a = (g22*hu-g12*hv)/det; b = (g11*hv-g12*hu)/det; G = s.Pu*a[:, None]+s.Pv*b[:, None]
        T = s.Pu-s.N*(s.Pu*s.N).sum(1, keepdims=True); T /= np.linalg.norm(T, axis=1, keepdims=True)+1e-20; B = np.cross(s.N, T); B *= np.sign((B*s.Pv).sum(1, keepdims=True)+1e-30)
        n = np.stack([-(G*T).sum(1), -(G*B).sum(1), np.ones(s.n)], 1); return n/np.linalg.norm(n, axis=1, keepdims=True)
def polyline_dist(p2, line, z=None):
    """distance from 2D points to a polyline and the 0..1 position along it"""
    line = np.asarray(line, float); best = np.full(len(p2), 9.0); at = np.zeros(len(p2)); seg = np.linalg.norm(np.diff(line, axis=0), axis=1); cum = np.r_[0, np.cumsum(seg)]
    for i in range(len(seg)):
        a, d = line[i], line[i+1]-line[i]; t = np.clip(((p2-a)@d)/(d@d), 0, 1); r = np.linalg.norm(p2-a-t[:, None]*d, axis=1); m = r < best; best[m] = r[m]; at[m] = (cum[i]+t[m]*seg[i])/cum[-1]
    return best, at
def spline(pts, n=24):
    pts = np.asarray(pts, float); t = np.linspace(0, len(pts)-1, n); P = np.vstack([2*pts[0]-pts[1], pts, 2*pts[-1]-pts[-2]]); o = []
    for x in t:
        i = min(int(x), len(pts)-2); f = x-i; a, b, c, d = P[i:i+4]; o.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return np.array(o)
def save(name, im, q=95):
    p = os.path.join(SRC, "tex", name); im = np.clip(np.asarray(im)*255+.5, 0, 255).astype(np.uint8); Image.fromarray(im).save(p, quality=q); return p
