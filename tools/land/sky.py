"""The stuff clouds are made of: a block of billows that repeats in every direction. python3 -I tools/land/sky.py -> public/land/sky.bin (64 x 64 x 64, one byte each, z fastest last)
Round heads packed at three sizes, each the distance to the nearest of a scatter of points turned upside down, so that every lump bulges outwards as on a cauliflower."""
import sys, site, os; sys.path.append(site.getusersitepackages())
import numpy as np
from scipy.spatial import cKDTree
R = os.path.dirname(os.path.abspath(__file__)) + '/../../'; N = 64; g = np.random.default_rng(39); c = (np.arange(N) + .5) / N; P = np.stack(np.meshgrid(c, c, c, indexing='ij'), -1).reshape(-1, 3)
def heads(n):
    q = (np.stack(np.meshgrid(*[np.arange(n)] * 3, indexing='ij'), -1).reshape(-1, 3) + .5 + g.uniform(-.46, .46, (n ** 3, 3))) / n; r = g.uniform(0, .22, n ** 3) # some heads are larger than others
    t = cKDTree(q % 1, boxsize=1); d, i = t.query(P % 1, k=4); v = 1 - (d * n + r[i]).min(1); return v
v = sum(w * (lambda a: (a - a.mean()) / a.std())(heads(n)) for n, w in ((4, .62), (8, .3), (16, .17))); v = (v - v.mean()) / v.std(); v = np.clip(v * .19 + .5, 0, 1)
print('billows', np.percentile(v, (1, 25, 50, 75, 99)).round(2)); open(R + 'public/land/sky.bin', 'wb').write((v * 255 + .5).astype(np.uint8).tobytes())
