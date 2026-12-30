import numpy as np, pickle, os
from anim import SRC
D = os.path.join(SRC, "parts"); os.makedirs(D, exist_ok=True)
def put(name, **k): pickle.dump(k, open(os.path.join(D, name+".pkl"), "wb")); print("part", name, "verts", len(k["v"]), "tris", sum(len(f)-2 for f in k["f"]))
def get(name): return pickle.load(open(os.path.join(D, name+".pkl"), "rb"))
class Build:
    """collects small pieces into one part: vertices, faces, corner uvs, optional normals, colours, bone weights by name, morph deltas"""
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.n = []; s.c = []; s.w = []; s.m = {}; s.k = 0; s.mat = []
    def add(s, v, f, uv, mat, w, n=None, c=None, morph=None):
        """uv: per vertex (V,2) or per corner list; w: bone name or dict bone->(V,)"""
        v = np.asarray(v, float); V = len(v); b = s.k; s.v.append(v); s.k += V
        uv = [[tuple(uv[i]) for i in q] for q in f] if not isinstance(uv, list) else uv
        s.f += [[int(i)+b for i in q] for q in f]; s.uv += uv; s.mat += [mat]*len(f); s.n.append(np.full((V, 3), np.nan) if n is None else np.asarray(n, float)); s.c.append(np.ones((V, 4)) if c is None else np.asarray(c, float))
        s.w.append((V, {w: np.ones(V)} if isinstance(w, str) else w))
        for k, d in (morph or {}).items(): s.m.setdefault(k, []).append((b, np.asarray(d)))
    def done(s, name, morphs=()):
        v = np.concatenate(s.v); bones = sorted({b for _, w in s.w for b in w}); W = {b: np.concatenate([w.get(b, np.zeros(V)) for V, w in s.w]) for b in bones}; M = {}
        for k in list(morphs)+[k for k in s.m if k not in morphs]:
            d = np.zeros_like(v)
            for b, x in s.m.get(k, []): d[b:b+len(x)] = x
            M[k] = d
        put(name, v=v, f=s.f, uv=s.uv, mat=s.mat, n=np.concatenate(s.n), c=np.concatenate(s.c), W=W, morph=M)
