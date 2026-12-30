"""bank.py tunic|dress: keeps the fitted cloth weights of a family's model garment as a table over its sewing pattern -> sources/person/family/<fam>_weights.npz"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np, tunic; from anim import *; from partlib import *
def rows_of(jb, NZ): return np.array(sorted(set([0, 1, 4, 8, 12, 16, 20, 24, 28]+list(range(32, jb-12, 4))+[jb-12, jb-9, jb-7, jb-5, jb-4, jb-3, jb-2, jb-1, jb+1, jb+3, jb+6]+list(range(jb+11, NZ-3, 5))+[NZ-2, NZ])))
def order(g, cols, rows):
    ids, pos, F = {}, [], []
    def vid(sd, i, j):
        q = g[sd, cols[i], rows[j]]
        if q not in ids: ids[q] = len(ids); pos.append((sd, i, j))
        return ids[q]
    for sd in (0, 1):
        for j in range(len(rows)-1):
            for i in range(len(cols)-1): q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; q = q[::-1] if sd else q; F.append([vid(sd, *a) for a in q])
    return ids, pos, F
if __name__ == "__main__":
    fam = sys.argv[1]; d = get("tunic"); t = tunic.build(.012); jb = int(round(tunic.BELT_S/.012)); rows = rows_of(jb, t["nz"]); cols = np.arange(t["nx"]+1); ids, pos, F = order(t["grid"], cols, rows); assert len(pos) == d["base"], (len(pos), d["base"]); names = list(d["W"]); W = np.stack([np.asarray(d["W"][n])[:d["base"]] for n in names], 1); T = np.zeros((2, len(cols), len(rows), len(names)))
    for sd in (0, 1):
        for i in range(len(cols)):
            for j in range(len(rows)): T[sd, i, j] = W[ids[t["grid"][sd, cols[i], rows[j]]]]
    np.savez(os.path.join(BASE, "family", fam+"_weights.npz"), W=T, names=names, x=(cols*.012)/(2*tunic.HW), z=rows*.012, belt=tunic.BELT_S, length=tunic.LEN); print("bank", fam, T.shape, "sums", T.sum(3).min().round(3), T.sum(3).max().round(3))
