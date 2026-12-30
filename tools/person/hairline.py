"""Where hair and beard grow. Shared by the skin painter and the hair-card builder so the two always agree."""
import numpy as np, os, sys; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast"))
import looks; KK = looks.get()
C = np.array([0, -.045, 1.615])
AZ = np.array([0, 18, 32, 44, 53, 60, 67, 74, 82, 88, 98, 106, 114, 124, 142, 180.]); HZ = np.array([1.6655, 1.6675, 1.6735, 1.6665, 1.6480, 1.632, 1.610, 1.5895, 1.5890, 1.6100, 1.6135, 1.598, 1.576, 1.559, 1.546, 1.539]); HZ = HZ+KK["hz"]*np.interp(AZ, [0, 55, 80], [1, 1, 0])+KK["temple"]*np.exp(-((AZ-42)/15.)**2)
def sstep(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def azimuth(P): return np.degrees(np.arctan2(P[:, 0]-C[0], -(P[:, 1]-C[1])))
def edge(P):
    """signed distance-like height above the hairline, metres (positive = in the hair), slightly uneven"""
    a = azimuth(P); w = .0022*np.sin(a*.23+1)+.0014*np.sin(a*.71)+.0009*np.sin(a*1.9+2); e = P[:, 2]-np.interp(np.abs(a), AZ, HZ)-w
    if KK["bald"]: e = np.minimum(e, (KK["bald"]+.012*sstep(110, 180, np.abs(a))-1.1*w+.0016*np.sin(a*.33+P[:, 2]*90)*np.sin(a*.13+2)-P[:, 2])*.42)      # only a fringe is left, below this height
    return e
def scalp(P, soft=.007): return sstep(-.001, soft, edge(P))
def beard(P, n=0):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; line = np.interp(x, [0, .010, .022, .032, .042, .055, .068, .08], [1.5575, 1.5565, 1.5535, 1.5475, 1.5520, 1.5660, 1.5900, 1.5950])+n*.0025-(.0055 if KK["beard"] else 0)*np.interp(x, [.02, .045], [.2, 1])
    top = sstep(.004, -.005, z-line); lips = np.hypot(x/.0265, (z-1.5345)/.0088); m = top*sstep(.95, 1.18, lips); bald = sstep(0, 1, 1-np.exp(-((x-.030)**2/.006**2+(z-1.5335)**2/.007**2)))   # thin patch beside the mouth
    neck = sstep(1.462, 1.488, z) if not KK["beard"] else sstep(1.476, 1.494, z); side = sstep(-.018, -.042, y+np.clip(1.52-z, 0, 1)*.35) if not KK["beard"] else sstep(-.032, -.066, y+np.clip(1.52-z, 0, 1)*.35); return m*neck*side*(.45+.55*bald)
def flow(P, N):
    """combing direction on the skull: forward over the crown to the brow, down and slightly forward at the sides, down at the back. Unit tangents."""
    whorl = np.array([.012, .030, 1.700]); a = np.radians(azimuth(P)); d = P-whorl; d[:, 2] *= .6; d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-9; fwd = np.array([0, -1., 0]); top = sstep(1.640, 1.690, P[:, 2])[:, None]*(0 if KK["bald"] else 1); back = sstep(-.02, .03, P[:, 1])[:, None]
    down = np.stack([np.zeros(len(P)), -.55*(1-back[:, 0]), -np.ones(len(P))], 1); v = top*(.75*fwd+.45*d)+(1-top)*down+back*.25*d; v = v-N*(v*N).sum(1, keepdims=True); return v/(np.linalg.norm(v, axis=1, keepdims=True)+1e-9)

def scar(P, half=.0011):
    """an old cut, 0..1: along KK["scar"], points (x, z) on the front of the head"""
    half = half*KK.get("scar_w", 1.)
    if not KK["scar"]: return np.zeros(len(P))
    q = P[:, [0, 2]]; best = np.full(len(P), 9.); at = np.zeros(len(P)); l = np.array(KK["scar"], float); n = len(l)-1
    for i in range(n): d = l[i+1]-l[i]; t = np.clip(((q-l[i])@d)/(d@d), 0, 1); r = np.linalg.norm(q-l[i]-t[:, None]*d, axis=1); m = r < best; best[m] = r[m]; at[m] = (i+t[m])/n
    return np.exp(-(best/half/(.45+.75*np.sin(np.pi*np.clip(at, .05, .95))))**2)*(P[:, 1] < -.05)
