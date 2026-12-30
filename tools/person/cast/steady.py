"""steady.py <family>: a cloth bone that swings round within a frame or two (a flat patch says little about its own turn) is led through more slowly there; everything else stays as fitted. Run after fit_clips.py."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np; from anim import BASE; from scipy.ndimage import gaussian_filter1d
F = os.path.join(BASE, "family", sys.argv[1]+"_bones.npz"); Z = dict(np.load(F)); H = Z["H"]
def limit(R, most):
    """no more than so many degrees a frame, following the fitted turn"""
    o = R.copy()
    for f in range(1, len(R)):
        d = R[f]@o[f-1].T; a = np.arccos(np.clip((np.trace(d)-1)/2, -1, 1))
        if a > most:
            w, v = np.linalg.eigh((d+d.T)/2); x = v[:, -1]; s = np.array([d[2, 1]-d[1, 2], d[0, 2]-d[2, 0], d[1, 0]-d[0, 1]]); x = x if x@s >= 0 else -x; K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); o[f] = (np.eye(3)+np.sin(most)*K+(1-np.cos(most))*K@K)@o[f-1]
    return o
for n in [k[:-2] for k in Z if k.endswith("_R") and k[:-2] not in ("idle", "walk", "turn_left", "turn_right")]:
    R, T = Z[n+"_R"], Z[n+"_T"]; loop = np.linalg.norm(R[0]-R[-1], axis=(1, 2)).max() < .3; md = "wrap" if loop else "nearest"; pc = np.einsum('fjab,jb->fja', R, H)+T; did = []
    jerk = lambda R, pc: (lambda p: np.linalg.norm(p[2:]-2*p[1:-1]+p[:-2], axis=3).max(2))(np.stack([np.einsum('fjab,b->fja', R, o)+pc for o in np.vstack([np.eye(3)*.06, np.zeros((1, 3))])], 2))
    j0 = jerk(R, pc)
    for b in np.where(j0.max(0) > .014)[0]:
        k = 12 if loop else 0; ex = lambda a: np.concatenate([a[-k:], a, a[:k]]) if k else a; r = limit(ex(R[:, b]), np.radians(9)); r = r[::-1].copy(); r = limit(r, np.radians(9))[::-1]; m = gaussian_filter1d(r, 2.5, axis=0, mode="nearest"); U, _, Vt = np.linalg.svd(m); D = np.sign(np.linalg.det(U@Vt)); U[..., 2] *= D[:, None]; m = U@Vt; c = gaussian_filter1d(ex(pc[:, b]), 2.5, axis=0, mode="nearest"); R[:, b] = m[k:len(m)-k]; pc[:, b] = c[k:len(c)-k]; did.append(b)
    if did: Z[n+"_R"], Z[n+"_T"] = R, pc-np.einsum('fjab,jb->fja', R, H); print("STEADY", sys.argv[1], n, "bones", len(did), "largest jerk mm %.0f -> %.0f" % (j0.max()*1000, jerk(R, pc).max()*1000), "loop" if loop else "once")
np.savez(F+".part.npz", **Z); os.replace(F+".part.npz", F)
