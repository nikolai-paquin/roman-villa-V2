"""Shared bits for the farm animals: reading a downloaded model, where things are kept, small vector maths. Run with python3 -I.
Every array is in the page's own axes: +X forward, +Y up, +Z to the animal's right, metres."""
import json, os, struct, sys, io, site
sys.path.append(site.getusersitepackages())      # -I leaves out the user's own packages, and numpy lives there
import numpy as np
S = os.environ.get("ANIMALS_TMP", "/tmp/villa/animals"); PLAIN = os.path.join(os.path.dirname(S), "plain")
np.seterr(divide="ignore", over="ignore", invalid="ignore")      # Accelerate on this Mac warns without cause in matmul
def tmp(*p): q = os.path.join(S, *p); os.makedirs(os.path.dirname(q), exist_ok=True); return q
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def read_glb(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); bn = b[28+n:]
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); t = CT[a["componentType"]]; k = NC[a["type"]]; st = v.get("byteStride", 0); sz = np.dtype(t).itemsize*k
        if st and st != sz: raw = np.frombuffer(bn, np.uint8, (a["count"]-1)*st+sz, o); d = np.stack([raw[q*st:q*st+sz] for q in range(a["count"])]).copy().view(t).reshape(-1, k)
        else: d = np.frombuffer(bn, t, a["count"]*k, o).reshape(-1, k)
        d = d.astype(np.float64) if t == np.float32 else d
        if a.get("normalized"): d = d/np.iinfo(t).max
        return d
    def image(i): v = j["bufferViews"][j["images"][i]["bufferView"]]; o = v.get("byteOffset", 0); return bn[o:o+v["byteLength"]]
    return j, acc, image
def rot(axis, deg):
    a = np.radians(deg); x, y, z = np.asarray(axis, float)/np.linalg.norm(axis); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def normals(v, f):
    q = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); n = np.zeros_like(v)
    for k in range(3): np.add.at(n, f[:, k], q)
    return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-20)
def weld(v, f, eps=1e-6):
    """same place = same point: gives the point number of every corner"""
    _, first, inv = np.unique(np.round(v/eps).astype(np.int64), axis=0, return_index=True, return_inverse=True); return first, inv.reshape(-1)
def pieces(n, f):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    i = np.r_[f[:, 0], f[:, 1]]; k = np.r_[f[:, 1], f[:, 2]]; return connected_components(coo_matrix((np.ones(len(i)), (i, k)), (n, n)), directed=False)
def sstep(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
