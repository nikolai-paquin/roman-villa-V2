"""Tiny BVH reader. Returns joints, parents, offsets (m), local rotations and global transforms. Y up, faces +Z in the T pose (frame 0)."""
import numpy as np
SCALE = 0.056444  # CMU cgspeed release: units are inches/0.45 -> metres
def rot(axis, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); z = np.zeros_like(a); o = np.ones_like(a)
    m = {"X": [[o, z, z], [z, c, -s], [z, s, c]], "Y": [[c, z, s], [z, o, z], [-s, z, c]], "Z": [[c, -s, z], [s, c, z], [z, z, o]]}[axis]
    return np.array(m).transpose(2, 0, 1)
def read(path):
    T = open(path).read().split(); i = 0; J = []; P = []; O = []; C = []; stack = []; end = False
    while T[i] != "MOTION":
        t = T[i]
        if t in ("ROOT", "JOINT"): J.append(T[i+1]); P.append(stack[-1] if stack else -1); O.append(None); C.append([]); cur = len(J)-1; end = False; i += 2
        elif t == "End": end = True; i += 2
        elif t == "{": stack.append(cur if not end else None); i += 1
        elif t == "}": stack.pop(); cur = next((s for s in reversed(stack) if s is not None), None); end = False; i += 1
        elif t == "OFFSET":
            v = list(map(float, T[i+1:i+4]))
            if not end: O[cur] = v
            i += 4
        elif t == "CHANNELS": n = int(T[i+1]); C[cur] = T[i+2:i+2+n]; i += 2+n
        else: i += 1
    nf = int(T[i+2]); dt = float(T[i+5]); M = np.array(T[i+6:], float).reshape(nf, -1)
    L = np.zeros((nf, len(J), 3, 3)); pos = np.zeros((nf, len(J), 3)); k = 0
    for j, ch in enumerate(C):
        R = np.tile(np.eye(3), (nf, 1, 1)); p = np.tile(np.array(O[j]), (nf, 1))
        for c in ch:
            if c.endswith("position"): p[:, "XYZ".index(c[0])] = M[:, k] + (0 if P[j] < 0 else 0)
            else: R = R @ rot(c[0], M[:, k])
            k += 1
        L[:, j] = R; pos[:, j] = p
    G = np.zeros_like(L); X = np.zeros_like(pos)
    for j in range(len(J)):
        if P[j] < 0: G[:, j] = L[:, j]; X[:, j] = pos[:, j]
        else: G[:, j] = G[:, P[j]] @ L[:, j]; X[:, j] = X[:, P[j]] + np.einsum('nij,nj->ni', G[:, P[j]], pos[:, j])
    return dict(names=J, parent=P, G=G, X=X*SCALE, dt=dt, off=np.array(O)*SCALE)
