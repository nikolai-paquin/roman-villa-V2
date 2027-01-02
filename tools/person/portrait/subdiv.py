"""Smooth subdivision (Catmull-Clark) of a mesh of quads as one table of shares, so that the same table serves the head at rest and every shape; chosen lines stay sharp (rims of lids and lips)."""
import numpy as np; from scipy.sparse import coo_matrix
def split(F, n, crease=()):
    """F: quads (a triangle repeats its last corner); crease: pairs of points -> (new quads, table (m, n), ring order: old points, then edges, then faces)"""
    nf = len(F); e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1); E, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(4, nf); ne = len(E); real = E[:, 0] != E[:, 1]; cnt = np.zeros(ne, int); np.add.at(cnt, inv.ravel(), 1)
    sharp = (cnt == 1) & real
    if len(crease): key = E[:, 0]*(n+1)+E[:, 1]; c = np.sort(np.array(list(crease)), 1); sharp |= np.isin(key, c[:, 0]*(n+1)+c[:, 1]) & real
    fr, fc, fv = np.repeat(np.arange(nf), 4), F.ravel(), np.full(nf*4, .25); Pf = coo_matrix((fv, (fr, fc)), (nf, n)).tocsr()
    mid = coo_matrix((np.full(ne*2, .5), (np.repeat(np.arange(ne), 2), E.ravel())), (ne, n)).tocsr(); EF = coo_matrix((np.full(nf*4, 1.), (inv.ravel(), np.tile(np.arange(nf), 4))), (ne, nf)).tocsr(); soft = (~sharp) & (cnt == 2)
    from scipy.sparse import diags, vstack
    Pe = diags(np.where(soft, .5, 1.))@mid+diags(np.where(soft, .25, 0.))@EF@Pf
    ve = coo_matrix((np.ones(ne*2)*np.repeat(real, 2), (E.ravel(), np.repeat(np.arange(ne), 2))), (n, ne)).tocsr(); vf = coo_matrix((np.ones(nf*4), (F.ravel(), fr)), (n, nf)).tocsr(); vf.data[:] = 1; dE = np.asarray(ve.sum(1)).ravel(); dF = np.asarray(vf.sum(1)).ravel(); N_ = np.maximum(dE, 1.)
    I = diags(np.ones(n)); smooth = diags(1/N_)@(diags(1/np.maximum(dF, 1))@vf@Pf)+diags(2/N_)@(diags(1/N_)@ve@mid)+diags((N_-3)/N_)@I
    sh = diags(sharp.astype(float)); vs = ve@sh; ns = np.asarray(vs.sum(1)).ravel(); crv = diags(np.full(n, .75))@I+diags(np.where(ns > 0, .25/np.maximum(ns, 1), 0))@vs@(2*mid)-diags(np.where(ns > 0, .25, 0))@I
    # on a sharp line a point only listens to its two neighbours there; where lines meet it stays
    line = diags(np.where(ns == 2, 1., 0.)); stay = diags(np.where(ns > 2, 1., 0.)); free = diags(np.where(ns < 2, 1., 0.)); two = vs@(2*mid)-diags(ns)@I      # sum of the two neighbours
    Pv = free@smooth+stay@I+line@(.75*I+.125*two)
    T = vstack([Pv, Pe, Pf]).tocsr(); a, b, c, d = F.T; e0, e1, e2, e3 = (inv+n); f = np.arange(nf)+n+ne
    Q = np.concatenate([np.stack([a, e0, f, e3], 1), np.stack([e0, b, e1, f], 1), np.stack([f, e1, c, e2], 1), np.stack([e3, f, e2, d], 1)]); return Q, T, E
def split_flat(F, n):
    """the same, but points only go to the middles (for places in the picture)"""
    nf = len(F); e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1); E, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(4, nf); ne = len(E); from scipy.sparse import vstack, identity
    mid = coo_matrix((np.full(ne*2, .5), (np.repeat(np.arange(ne), 2), E.ravel())), (ne, n)).tocsr(); Pf = coo_matrix((np.full(nf*4, .25), (np.repeat(np.arange(nf), 4), F.ravel())), (nf, n)).tocsr(); T = vstack([identity(n), mid, Pf]).tocsr(); a, b, c, d = F.T; e0, e1, e2, e3 = (inv+n); f = np.arange(nf)+n+ne
    return np.concatenate([np.stack([a, e0, f, e3], 1), np.stack([e0, b, e1, f], 1), np.stack([f, e1, c, e2], 1), np.stack([e3, f, e2, d], 1)]), T
