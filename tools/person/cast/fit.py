"""fit.py [ids]: bends every MPFB body onto the steward's joints and gives it his rest pose -> sources/person/cast/<id>/skel.npz (same bones, same lengths, own skin).
Limbs: every bone's flesh is carried from the person's own bone to the steward's, stretched along the bone only. Head: one size and place, so that both eyes sit on the eye bones."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]; os.environ.pop("PERSON_SRC", None)
import numpy as np; from anim import *; from skel import axang, align; import bodies
RAW = os.path.join(BASE, "cast", "raw"); s = S(); z0 = np.load(os.path.join(RAW, "steward.npz")); NB = len(z0["names"]); nm = [str(a) for a in z0["names"]]; mp = [s.ix[n] for n in nm]; ix = {n: i for i, n in enumerate(nm)}; W = s.W[:, mp].astype(float); W /= W.sum(1, keepdims=True); par = [ix[str(s.names[s.par[i]])] if s.par[i] >= 0 else -1 for i in mp]      # MPFB's own bone order, without the eyes
M0 = s.rest[mp]@np.linalg.inv(z0["rest"])                 # the steward's own way from the MPFB pose to the hanging-arms rest pose
def lbs(A, W, v): Q = np.tensordot(W, A[:, :3], axes=(1, 0)); return np.einsum('nij,nj->ni', Q[:, :, :3], v)+Q[:, :, 3]
def qm(a, b): w1, x1, y1, z1 = np.moveaxis(a, -1, 0); w2, x2, y2, z2 = np.moveaxis(b, -1, 0); return np.stack([w1*w2-x1*x2-y1*y2-z1*z2, w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2], -1)
def dqs(M, W, v):
    q = q_from(M[:, :3, :3]); d = .5*qm(np.c_[np.zeros(len(M)), M[:, :3, 3]], q); sg = np.sign(q[W.argmax(1)]@q.T); sg[sg == 0] = 1; Q = (W*sg)@q; D = (W*sg)@d; l = np.linalg.norm(Q, axis=1, keepdims=True); Q /= l; D /= l; cj = Q*np.array([1, -1, -1, -1]); return qm(qm(Q, np.c_[np.zeros(len(v)), v]), cj)[:, 1:]+2*qm(D, cj)[:, 1:]
chk = dqs(M0, W, z0["v"]); print("steward through the same road: worst mm", (np.linalg.norm(chk-s.body, axis=1).max()*1000).round(2))
kids = {i: [j for j in range(NB) if par[j] == i] for i in range(NB)}; main = {"hand": "middle_01", "foot": "ball"}
F = s.faces; E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0); deg = np.maximum(np.bincount(E.ravel(), minlength=13380), 1)
def lap(d): o = np.zeros_like(d); np.add.at(o, E[:, 0], d[E[:, 1]]); np.add.at(o, E[:, 1], d[E[:, 0]]); return o/deg.reshape((-1,)+(1,)*(d.ndim-1))
import garb; SOLE = {w: .0012 if garb.get(w)["shoes"] == "bare" else .009 for w in bodies.BODY}      # the bare foot stands on the ground itself
for who in (sys.argv[1:] or bodies.BODY):
    z = np.load(os.path.join(RAW, who+".npz")); J, J0, t, t0 = z["rest"][:, :3, 3], z0["rest"][:, :3, 3], z["tail"], z0["tail"]; A = np.tile(np.eye(4), (NB, 1, 1))
    for i in range(NB):
        n = str(z0["names"][i]); b, sd = n.rsplit("_", 1)[0] if n[-2:] in ("_l", "_r") else n, n[-2:]; e, e0 = t[i], t0[i]
        if b in main: j = ix[main[b]+sd]; e, e0 = J[j], J0[j]
        elif len(kids[i]) == 1: e, e0 = J[kids[i][0]], J0[kids[i][0]]
        a, a0 = e-J[i], e0-J0[i]; L, L0 = np.linalg.norm(a), np.linalg.norm(a0); u = a/L; R_ = align(a, a0) if b in ("upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball") or n[-4:-2] in ("01", "02", "03") and "spine" not in n else np.eye(3)
        k = L0/L; St = np.eye(3)+(k-1)*np.outer(u, u)
        if b in ("ball",) or n.split("_")[0] in ("index", "middle", "ring", "pinky", "thumb"): St = np.eye(3)*(k if b == "ball" else 1)+(0 if b == "ball" else (k-1)*np.outer(u, u))
        A[i, :3, :3] = R_@St; A[i, :3, 3] = J0[i]-A[i, :3, :3]@J[i]
    h = ix["head"]; e, e0 = z["eyes"], z0["eyes"]; k = (e0[0, 0]-e0[1, 0])/(e[0, 0]-e[1, 0]); A[h] = np.eye(4); A[h, :3, :3] *= k; A[h, :3, 3] = e0[:, :3].mean(0)-k*e[:, :3].mean(0)
    v = lbs(A, W, z["v"]); v = dqs(M0, W, v)
    # the soles stand on the floor of the shoe, as his do
    for sd in "lr":
        f = W[:, [ix["foot_"+sd], ix["ball_"+sd]]].sum(1); an = s.h("foot_"+sd)[2]; lo = v[f > .5][:, 2].min(); q = v[:, 2]; new = an-(an-q)*(an-SOLE[who])/(an-lo); v[:, 2] = np.where(q < an, q*(1-f)+new*f, q)
    # joints of the torso were moved apart: even out the change where the skin was stretched unevenly (shoulders, hips), never the hands, feet or face
    d = v-chk; w = (W[:, [ix[n] for n in ("clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "spine_03", "neck_01", "thigh_l", "thigh_r", "pelvis")]].sum(1)**2)[:, None]*.35
    for _ in range(14): d = d+(lap(d)-d)*w
    if who in getattr(bodies, "LUMP", {}):
        sg = 1 if bodies.LUMP[who] == "l" else -1; em = (v[:, 0]*sg > .0700) & (v[:, 2] > 1.535) & (v[:, 2] < 1.650) & (v[:, 1] > -.070) & (v[:, 1] < .014); wy = (em*np.clip((v[:, 0]*sg-.0700)/.004, 0, 1))[:, None]; v0_ = v.copy()
        for _ in range(26): v = v+(lap(v)-v)*.55*wy
        c_ = v[em].mean(0); r_ = np.random.default_rng(3); q = (v-c_)/np.array([.012, .016, .028]); bump = .0032*np.exp(-((q-np.array([.6*sg, -.1, .55]))**2).sum(1))+.0026*np.exp(-((q-np.array([.5*sg, .5, -.35]))**2).sum(1)*1.3); v = v+wy*np.array([sg, 0, 0])*bump[:, None]; v = np.where(wy > 0, v0_+(v-v0_)*.92, v); d = v-chk; print("LUMP ear moved mm", (np.linalg.norm(v-v0_, axis=1).max()*1000).round(1))
    v = chk+d; body = v; ey = (e[:, 3].mean()*k); os.makedirs(os.path.join(BASE, "cast", who), exist_ok=True)
    np.savez(os.path.join(BASE, "cast", who, "skel.npz"), names=s.names, par=s.par, rest=s.rest, tail=s.tail, W=s.W, body=body, faces=F, eye_r=ey, head_k=k)
    q = lambda m: body[m]; torso = W[:, [ix[n] for n in ("pelvis", "spine_01", "spine_02", "spine_03")]].sum(1) > .7; wd = lambda zz: (lambda p: "%.3f x %.3f" % (np.ptp(p[:, 0]), np.ptp(p[:, 1])))(body[torso & (np.abs(body[:, 2]-zz) < .012)])
    print("%-12s head x%.3f eyeball %.1f mm top %.3f sole %.4f chest %s waist %s hips %s" % (who, k, ey*1000, body[:, 2].max(), body[:, 2].min(), wd(1.27), wd(1.07), wd(.93)))
