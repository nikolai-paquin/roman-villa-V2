"""Step 1. Takes a downloaded animal, turns it to face +X, makes it its true size, takes the bend out of its neck and stands it over the origin.
python3 -I tools/animals/1_straight.py ox mule hen     -> <tmp>/<name>_straight.npz (v, f, uv per corner) and a picture to judge it by"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pic import *
from scipy.optimize import minimize; from scipy.spatial import cKDTree
# turn: degrees about the upright; tall: metres from the ground to `top` (the withers, or the comb), measured at that share of the raw height. neck: where the head's own turn is taken out, first guess (total degrees, from x, to x)
KIND = dict(ox=dict(turn=37, k=1.45/.63, neck=(40, .32, .84), cut=.42, slim=(.92, .45, .75)), mule=dict(turn=0, k=1.40/.612, neck=(27, .55, .92), cut=.50), hen=dict(turn=-90, k=.40),
    sheep=dict(turn=90, k=1.04, neck=(35, .20, .44), cut=.16, straw=True), goat=dict(turn=90, k=1.10, heel=.012, neck=(18, .22, .48), cut=.2), dog=dict(turn=90, k=1.2),
    goose=dict(turn=90, k=.80), duck=dict(turn=90, k=.53), peacock=dict(turn=90, k=1.75, whole=True), dove=dict(turn=90, k=.33), thrush=dict(turn=90, k=.22))
BIRDS = ("hen", "goose", "duck", "peacock", "dove", "thrush")
def curve(A, s0, s1, z0, n=1200, end=2.2):
    s = np.linspace(-2.2, end, n); th = np.radians(A)*sstep(s0, s1, s); ds = s[1]-s[0]; T = np.stack([np.cos(th), -np.sin(th)], 1); C = np.cumsum(T*ds, 0); i = np.searchsorted(s, s0); return s, C-C[i]+[s0, z0], T
def unbend(p, A, s0, s1, z0):
    """p in plan (x, z) -> the same with the axis straightened; heights stay"""
    s, C, T = curve(A, s0, s1, z0); o = p.copy(); N = np.stack([-T[:, 1], T[:, 0]], 1)
    for a in range(0, len(p), 4000):
        q = p[a:a+4000, None, [0, 2]]-C[None]; g = np.einsum('nsk,sk->ns', q, T); d = np.einsum('nsk,sk->ns', q, N); flip = (g[:, :-1] >= 0) & (g[:, 1:] < 0); cost = np.where(flip, np.abs(d[:, :-1]), 1e9); i = cost.argmin(1); r = np.arange(len(i)); w = g[r, i]/(g[r, i]-g[r, i+1]+1e-12); o[a:a+4000, 0] = s[i]+w*(s[1]-s[0]); o[a:a+4000, 2] = d[r, i]*(1-w)+d[r, i+1]*w
    return o
def unstraw(v, f):
    """stray straws sticking out of the fleece sink back into it: thin things whose skin faces every way at once"""
    from scipy.sparse import coo_matrix, diags
    N = normals(v, f); t = cKDTree(v); m = np.zeros(len(v), bool); L = np.ptp(v, 0).max(); part = np.flatnonzero((np.abs(v[:, 2]) > .115*L) & (v[:, 1] < .62*v[:, 1].max()) & (v[:, 1] > .3*v[:, 1].max()))
    for i, q in zip(part, t.query_ball_point(v[part], .012*L)): m[i] = np.linalg.norm(N[q].mean(0)) < .45
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))).tocsr(); A.data[:] = 1; A = diags(1/np.asarray(A.sum(1)).ravel())@A
    for _ in range(3): m = m | (A@m.astype(float) > .3)
    v = v.copy()
    for _ in range(400): v[m] = (A@v)[m]
    print("straws:", m.sum(), "points drawn in"); return v
def lop(q, far=.05):
    """how unlike its mirror image it is"""
    m = q*[1, 1, -1]; d, _ = cKDTree(q).query(m); return np.sqrt((np.minimum(d, far)**2).mean())
if __name__ == "__main__":
    jobs = []
    for n in sys.argv[1:] or KIND:
        c = KIND[n]; j, acc, _ = read_glb(os.path.join(PLAIN, n+".glb")); a = j["meshes"][0]["primitives"][0]; v = acc(a["attributes"]["POSITION"]); f = acc(a["indices"]).reshape(-1, 3).astype(int); uv = acc(a["attributes"]["TEXCOORD_0"]); uv = np.stack([uv[:, 0], 1-uv[:, 1]], 1)[f]
        first, inv = weld(v, f); f = inv[f]; v = v[first]; m, lab = pieces(len(v), f)
        if m > 1 and not c.get('whole'):      # crumbs left floating by the maker
            big = np.bincount(lab).argmax(); keep = lab[f[:, 0]] == big; print(n, "crumbs dropped:", (~keep).sum(), "triangles"); f, uv = f[keep], uv[keep]; used, g = np.unique(f, return_inverse=True); v = v[used]; f = g.reshape(-1, 3)
        ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, uv = f[ok], uv[ok]
        v = v@rot([0, 1, 0], c["turn"]).T*c["k"]; v[:, 1] -= v[:, 1].min(); mid = v[(v[:, 0] > np.quantile(v[:, 0], .2)) & (v[:, 0] < np.quantile(v[:, 0], .6)) & (v[:, 1] > v[:, 1].max()*.4)]
        if c.get("straw"): v = unstraw(v, f)
        z0 = minimize(lambda q: lop(mid[::5]-[0, 0, q[0]]), [np.median(mid[:, 2])], method="Nelder-Mead", options=dict(initial_simplex=[[-.01], [.02]])).x[0]; v[:, 2] -= z0
        if "neck" in c:
            A, s0, s1 = c["neck"]; fore = v[v[:, 0] > c["cut"]]; fore = fore[::4]; far = .04
            def bad(q): u = unbend(fore, q[0]*10, q[1], q[2], q[3]*.1); return lop(u, far)+max(0, .18-(q[2]-q[1]))
            r = minimize(bad, [A/10, s0, s1, 0], method="Nelder-Mead", options=dict(initial_simplex=[[A/10, s0, s1, 0], [A/10+.6, s0, s1, 0], [A/10, s0+.08, s1, 0], [A/10, s0, s1+.08, 0], [A/10, s0, s1, .15]], xatol=1e-3, fatol=1e-6, maxiter=160)); q = r.x; print(n, "neck bend %.1f deg from %.2f to %.2f m, side step %.3f; lopsided before %.4f after %.4f" % (q[0]*10, q[1], q[2], q[3]*.1, lop(fore, far), r.fun)); v = unbend(v, q[0]*10, q[1], q[2], q[3]*.1)
        if "slim" in c: k, a, b = c["slim"]; v[:, 2] *= 1-(1-k)*(1-sstep(a, b, v[:, 0]))
        low = v[v[:, 1] < v[:, 1].max()*.03]; split = (low[:, 0].min()+low[:, 0].max())/2; h, g = low[low[:, 0] < split], low[low[:, 0] >= split]
        x0 = (np.mean([h[:, 0].min(), h[:, 0].max()])+np.mean([g[:, 0].min(), g[:, 0].max()]))/2
        if n in BIRDS and n != "hen": foot = v[(v[:, 1] < v[:, 1].max()*.03) & (v[:, 0] > v[:, 0].max()-c["k"]*(.3 if n == "peacock" else 1))]; x0 = (foot[:, 0].min()+foot[:, 0].max())/2
        v[:, 0] -= x0
        if "heel" in c: v[:, 1] -= c["heel"]*(1-sstep(-.15, .15, v[:, 0]))*(1-sstep(.2, .6, v[:, 1]))      # hind feet that hung a little over the ground
        print(n, "box", v.min(0).round(3), v.max(0).round(3)); np.savez(tmp(n+"_straight.npz"), v=v, f=f, uv=uv)
        sp = np.ptp(v, 0).max()*1.08; cy = (v[:, 1].max())/2; cx = (v[:, 0].min()+v[:, 0].max())/2
        for vw in ("right", "left", "top", "front", "back", "below"): jobs.append(dict(npz=tmp(n+"_straight.npz"), image=tmp(n+"_0.png"), out=tmp("o", f"{n}_s_{vw}.png"), view=vw, centre=[cx if vw not in ("front", "back") else 0, cy, 0], span=sp, px=[1000, 860], n=n))
    render(jobs)
    for n in {j["n"] for j in jobs}: sheet([draw(j, .02 if n in ("hen", "duck", "dove", "thrush") else .05 if n == "goose" else .1, text=n+" "+j["view"]) for j in jobs if j["n"] == n], 3, tmp(f"straight_{n}.png"))
