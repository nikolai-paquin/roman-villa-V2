"""Pieces only the light model needs: a merged leather part, a closed hair shell over the scalp, and a coarse tunic taken from the full one's own weights. Plain python."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, tunic, hairline as hl; from anim import *; from partlib import *; from scipy.spatial import cKDTree
a, b = get("belt"), get("sandals"); n = len(a["v"]); W = {}
for k in set(a["W"]) | set(b["W"]): W[k] = np.r_[a["W"].get(k, np.zeros(n)), b["W"].get(k, np.zeros(len(b["v"])))]
put("leather_all", v=np.vstack([a["v"], b["v"]]), f=a["f"]+[[i+n for i in q] for q in b["f"]], uv=a["uv"]+b["uv"], mat=["leather"]*(len(a["f"])+len(b["f"])), n=np.vstack([a["n"], b["n"]]), c=np.ones((n+len(b["v"]), 4)), W=W, morph={})
d = get("head"); V = d["v"]; f = [q for q in d["f"]]; ed = hl.edge(V); fn = np.zeros_like(V); 
for q in f: fn[q] += np.cross(V[q[2]]-V[q[0]], V[q[-1]]-V[q[1]])
fn /= np.linalg.norm(fn, axis=1, keepdims=True)+1e-12; ear = (np.abs(V[:, 0]) > .0725) & (V[:, 2] < 1.625) & (V[:, 1] > -.07) & (V[:, 1] < 0); keep = [q for q in f if all(ed[i] > -.002 and V[i, 2] > 1.53 and not ear[i] for i in q)]; u = np.unique([i for q in keep for i in q]); mp = -np.ones(len(V), int); mp[u] = np.arange(len(u)); top = np.clip((V[u, 2]-1.60)/.09, 0, 1); off = np.clip((ed[u]+.002)/.014, 0, 1)*(.0035+.0065*top); v = V[u]+fn[u]*off[:, None]
uv = [[((V[i, 1]*6) % 1 if False else np.clip(.5+V[i, 1]*4, .02, .98), np.clip((V[i, 2]-1.5)*4.5, .02, .98)) for i in q] for q in keep]; put("hair_shell", v=v, f=[[int(mp[i]) for i in q] for q in keep], uv=uv, mat=["hair"]*len(keep), n=np.full((len(u), 3), np.nan), c=np.ones((len(u), 4)), W={"head": np.ones(len(u))}, morph={})
# tunic: every 4th column, chosen rows, weights and positions straight from the full garment
t = get("tunic"); hf, tn, vf, _, _ = tunic.drape(); K = int(round(.012/hf)); jb = int(round(tunic.BELT_S/.012)); NX, NZ = tn["nx"]//K, tn["nz"]//K; T = cKDTree(t["v"][:t["base"]]); rows = [0, 4, 9, 16, 24, 33, jb-6, jb-3, jb, jb+3, jb+12, jb+24, jb+36, NZ]; cols = list(range(0, NX+1, 4)); ids, P, F, UV = {}, [], [], []
def vid(sd, i, j):
    q = tn["grid"][sd, cols[i]*K, rows[j]*K]
    if q not in ids: ids[q] = len(P); P.append(vf[q])
    return ids[q]
uvp = lambda sd, i, j: ((cols[i]*.012+.010+(0 if sd == 0 else .874))/1.76, 1-(rows[j]*.012+.009)/1.17)
for sd in (0, 1):
    for j in range(len(rows)-1):
        for i in range(len(cols)-1): q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; q = q[::-1] if sd else q; F.append([vid(sd, *a) for a in q]); UV.append([uvp(sd, *a) for a in q])
P = np.array(P); d_, i_ = T.query(P); put("tunic_far", v=P, f=F, uv=UV, mat=["cloth"]*len(F), n=np.full((len(P), 3), np.nan), c=np.ones((len(P), 4)), W={k: w[i_] for k, w in t["W"].items()}, morph={}); print("nearest full vertex mm", (d_.max()*1000).round(1))
