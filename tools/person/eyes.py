"""Eyelid topology helpers and MakeHuman target reader without bpy."""
import numpy as np, gzip, os
from anim import SRC
K = None
def target(rel, k):
    idx, d = [], []
    with gzip.open(os.path.join(SRC, "blender-home/extensions/user_default/mpfb/data/targets", rel+".target.gz"), "rt") as f:
        for l in f:
            if l.startswith("#") or not l.strip(): continue
            a = l.split(); x, y, z = map(float, a[1:4]); idx.append(int(a[0])); d.append((x*.1*k, -z*.1*k, y*.1*k))
    o = np.zeros((13380, 3)); idx = np.array(idx); m = idx < 13380; o[idx[m]] = np.array(d)[m]; return o
def adjacency(F, n):
    A = [set() for _ in range(n)]
    for q in F:
        for a, b in zip(q, np.roll(q, -1)): A[a].add(int(b)); A[b].add(int(a))
    return A
def eye_rings(s, sd, A, n=26):
    c = s.h("eye_"+sd); v = s.body; m = np.where((np.abs(v[:, 0]-c[0]) < .02) & (np.abs(v[:, 2]-c[2]) < .02) & (v[:, 1] < -.09))[0]; st = int(m[np.argmax(v[m, 1])]); ring = {st}; seen = {st}; out = []
    for k in range(n):
        out.append(sorted(ring)); ring = {b for a in ring for b in A[a]}-seen; seen |= ring
    return out
def order(s, ring):
    q = s.body[ring]; c = q.mean(0); a = np.arctan2(q[:, 2]-c[2], q[:, 0]-c[0]); return [ring[i] for i in np.argsort(a)]
def area(p): x, z = p[:, 0], p[:, 2]; return .5*abs(np.dot(x, np.roll(z, -1))-np.dot(z, np.roll(x, -1)))
