"""Step 4. Writes public/house/animals/animals.json: the joints of every animal and the few places the walking code needs, measured on the mesh itself; and hands the meshes to pack.mjs as plain numbers."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from beast import *; from rig import RIG, BIRDS, build
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/house/animals"); os.makedirs(OUT, exist_ok=True); r3 = lambda p: [round(float(q), 4) for q in p]; sheet = {}
for n, rig in RIG.items():
    z = np.load(tmp(n+"_skin.npz")); v, f, uv, J, W = (z[k] for k in ("v", "f", "uv", "J", "W")); names = list(rig); marks = {}
    if n in ("sheep", "goat", "dog", "watchdog"):
        for l in ("FL", "FR", "HL", "HR"):
            sg = -1 if l[1] == "L" else 1; m = (v[:, 1] < .025) & (v[:, 2]*sg > 0) & ((v[:, 0] > 0) if l[0] == "F" else (v[:, 0] < 0)); q = v[m]; marks["toe"+l] = r3([q[:, 0].max()-.01, q[:, 1].min(), (q[:, 2].min()+q[:, 2].max())/2]); marks["heel"+l] = r3([q[:, 0].min(), q[:, 1].min(), (q[:, 2].min()+q[:, 2].max())/2])
        marks["mouth"] = dict(sheep=[.655, .605, 0], goat=[.63, .64, 0], dog=[.62, .605, 0], watchdog=r3(build([[.62, .605, 0]])[0]))[n]; low = v[(np.abs(v[:, 0]) < .12) & (np.abs(v[:, 2]) < .05)]; marks["belly"] = r3([0, low[:, 1].min(), 0]); marks["chest"] = r3([v[(v[:, 1] < .5) & (v[:, 1] > .4)][:, 0].max(), .45, 0])
    elif n in BIRDS and n != "hen":
        marks["beak"] = r3(v[v[:, 0].argmax()]); low = v[(np.abs(v[:, 2]) < .02*(4 if n in ("goose", "peacock") else 1)) & (v[:, 1] > rig["cannonR"][1][1]*.6)]; marks["belly"] = r3([0, low[:, 1].min(), 0])
        for s in "LR": q = rig["foot"+s][2]; m = (np.abs(v[:, 0]-q[0]) < .3*abs(q[0]-rig["foot"+s][1][0])) & (v[:, 2]*q[2] > 0); marks["toe"+s] = r3([q[0], v[m][:, 1].min(), q[2]])
    elif n != "hen":
        for l in ("FL", "FR", "HL", "HR"):
            sg = -1 if l[1] == "L" else 1; m = (v[:, 1] < .03) & (v[:, 2]*sg > 0) & ((v[:, 0] > .3) if l[0] == "F" else ((v[:, 0] < -.3) & (v[:, 0] > -.85))); q = v[m]; marks["toe"+l] = r3([q[:, 0].max()-.012, q[:, 1].min(), (q[:, 2].min()+q[:, 2].max())/2]); marks["heel"+l] = r3([q[:, 0].min(), q[:, 1].min(), (q[:, 2].min()+q[:, 2].max())/2])
        marks["mouth"] = [1.425, .945, 0] if n == "ox" else [1.40, .940, 0]; m = np.abs(v[:, 2]) < .12
        marks["chest"] = [.80, .85, 0]      # the front of the breast, from which a manger is measured
        top = v[(np.abs(v[:, 0]-.72) < .02) & (np.abs(v[:, 2]) < .02)]; marks["yoke"] = r3([.72, top[:, 1].max(), 0]); back = v[(np.abs(v[:, 0]-.45) < .02) & (np.abs(v[:, 2]) < .02)]; print(n, "withers", back[:, 1].max())
    else: marks["beak"] = r3(v[v[:, 0].argmax()]); marks["toeL"] = [.046, .004, -.056]; marks["toeR"] = [.046, .004, .056]
    sheet[n] = dict(file=n+".glb", height=round(float(v[:, 1].max()), 3), joints=[[k, names.index(q[0]) if q[0] else -1, *r3(q[1])] for k, q in rig.items()], marks=marks); print(n, marks); c = sum(os.path.exists(tmp(n+"_0"+q+".png")) for q in ("", "b", "c"))
    if c > 1: sheet[n]["coats"] = c
    # for pack.mjs: one point per corner of the picture, kept apart where the picture is cut
    key = np.c_[f.reshape(-1, 1), np.round(uv.reshape(-1, 2)*1e6)].astype(np.int64); u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = f.reshape(-1)[first]; N = normals(v, f); q = np.round(W*255).astype(int); q[np.arange(len(q)), q.argmax(1)] += 255-q.sum(1); d = tmp("raw", n+"_"); T = uv.reshape(-1, 2)[first]; T = np.stack([T[:, 0], 1-T[:, 1]], 1)
    for k, a, t in (("position", v[vi], np.float32), ("normal", N[vi], np.float32), ("uv", T, np.float32), ("joints", J[vi], np.uint8), ("weights", q[vi], np.uint8), ("index", inv.reshape(-1), np.uint32)): a.astype(t).tofile(d+k+".bin")
    print(n, "points", len(vi), "triangles", len(f))
    for lod in ("near", "mid", "far"):      # the opened wings go in beside the body, ready made
        if not os.path.exists(tmp(f"{n}_wing_{lod}.npz")): continue
        w = np.load(tmp(f"{n}_wing_{lod}.npz")); q = np.round(w["W"]*255).astype(int); q[np.arange(len(q)), q.argmax(1)] += 255-q.sum(1); d = tmp("raw", f"{n}_wing{lod}_")
        for k, a, t in (("position", w["v"], np.float32), ("normal", w["n"], np.float32), ("uv", np.stack([w["uv"][:, 0], 1-w["uv"][:, 1]], 1), np.float32), ("joints", w["J"], np.uint8), ("weights", q, np.uint8), ("index", w["f"].reshape(-1), np.uint32)): a.astype(t).tofile(d+k+".bin")
        if n != "watchdog": sheet[n]["spread"] = 1
        else: sheet[n]["gear"] = .16015625; h = rig["ring"][1]; marks["ring"] = r3([h[0], h[1]-.032, 0])      # collar and mouth; the share of the picture that is theirs. A chain's first link goes through the ring there
json.dump(sheet, open(os.path.join(OUT, "animals.json"), "w"), separators=(",", ":"))
