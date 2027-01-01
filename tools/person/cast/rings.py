"""rings.py: a small repeating picture of mail, rg = way the wire faces, b = how open the place lies (dark between the rings) -> sources/person/tex/rings.png; rings.mjs packs it -> public/house/people/rings.ktx2
Four rings through each one, as Roman mail is made: rows of rings leaning one way, then the other. 9 mm across, wire 1.1 mm; the tile is 28.8 mm (4 rings across, 8 rows down), the same everywhere on the shirt (mail.py lays its uv in metres / 1.70)."""
import os, numpy as np; from PIL import Image
T, N, S = .0288, 1024, 256; PX = T/N; R, r, TILT = .00392, .00056, np.radians(33.); Z, NX, NY = np.full((N, N), -1.), np.zeros((N, N)), np.zeros((N, N))
a, b = np.meshgrid(np.linspace(0, 2*np.pi, 1500, endpoint=False), np.linspace(0, 2*np.pi, 150, endpoint=False)); a, b = a.ravel(), b.ravel(); rg = np.random.default_rng(4)
for row in range(8):
    for col in range(4):
        s = 1 if row % 2 else -1; tl = TILT*s+rg.normal(0, .05); yw = rg.normal(0, .06); R_ = R*(1+rg.normal(0, .012)); n = np.stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)], 1); p = np.stack([np.cos(a), np.sin(a), 0*a], 1)*R_+n*r*np.array([1, 1, .82])      # wire a little flattened
        ct, st, cy, sy = np.cos(tl), np.sin(tl), np.cos(yw), np.sin(yw); M = np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); p, n = p@M.T, n@M.T
        x = (col+.5*(row % 2)+.25)*T/4+rg.normal(0, .00007)+p[:, 0]; y = (row+.5)*T/8+rg.normal(0, .00007)+p[:, 1]; i = np.floor(y/PX).astype(int) % N; j = np.floor(x/PX).astype(int) % N; o = np.argsort(p[:, 2]); i, j, z = i[o], j[o], p[o, 2]; nn = n[o]; top = np.full((N, N), -1.); kx = np.zeros((N, N)); ky = np.zeros((N, N)); top[i, j] = z; kx[i, j] = nn[:, 0]; ky[i, j] = nn[:, 1]; m = top > Z; Z[m], NX[m], NY[m] = top[m], kx[m], ky[m]
gap = Z < -.9; print("open", round(gap.mean(), 3)); Z[gap] = Z[~gap].min()-.0006
from scipy.ndimage import gaussian_filter as G, uniform_filter as U; w = dict(mode="wrap"); lie = np.clip((Z-G(Z, 34, **w))/.0016+.62, 0, 1); lie[gap] = .0; B = G(lie, 1.2, **w)*.88+.12
q = N//S; f = lambda k: k.reshape(S, q, S, q).mean((1, 3)); out = np.dstack([f(NX)*.5+.5, -f(NY)*.5+.5, f(B)]); d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../sources/person/tex"); Image.fromarray((out.clip(0, 1)*255+.5).astype(np.uint8)).save(os.path.join(d, "rings.png")); print("rings.png tone", out[..., 2].mean().round(3))
