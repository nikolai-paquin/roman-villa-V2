"""CMU 07_02 -> in-place looping walk on our skeleton, with foot locking. Plain python + numpy. -> clips/walk.npz"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bvh; from anim import *
s = S(); FPS = 30; NOUT = 39   # 1.3 s per full cycle (the recording is 1.09 s: slowed, he is not in a hurry)
b = bvh.read(os.path.join(HERE, "../../sources/cmu-mocap/07_02.bvh")); n = b["names"]; C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
G = np.einsum('ij,fbjk,lk->fbil', C, b["G"], C); X = b["X"]@C.T; T0 = X[0]; G0 = G[0]
D = np.einsum('fbij,bkj->fbik', G, G0)[1:]; X = X[1:]
sd = lambda a, c: (T0[n.index(c)]-T0[n.index(a)])/np.linalg.norm(T0[n.index(c)]-T0[n.index(a)])
F = len(D); R = np.tile(np.eye(3), (F, len(s.names), 1, 1)); set_ = {}
def put(bone, src, A): R[:, s.ix[bone]] = np.einsum('fij,jk->fik', D[:, n.index(src)], A); set_[bone] = 1
I = np.eye(3)
put("Root", "Hips", I); R[:, 0] = I; put("pelvis", "Hips", I); put("spine_01", "LowerBack", I); put("spine_02", "Spine", I); put("spine_03", "Spine1", I); put("neck_01", "Neck", I); put("head", "Head", I)
for sd_, S_ in (("l", "Left"), ("r", "Right")):
    A = align(s.dir("thigh_"+sd_, "calf_"+sd_), sd(S_+"UpLeg", S_+"Leg")); put("thigh_"+sd_, S_+"UpLeg", A)
    A2 = align(A@s.dir("calf_"+sd_, "foot_"+sd_), sd(S_+"Leg", S_+"Foot"))@A; put("calf_"+sd_, S_+"Leg", A2)
    fy = lambda v: np.degrees(np.arctan2(v[0], -v[1])); f0 = s.dir("foot_"+sd_, "ball_"+sd_); f1 = sd(S_+"Foot", S_+"ToeBase")
    put("foot_"+sd_, S_+"Foot", axang((0, 0, 1), (fy(f1)-fy(f0))*.6)); R[:, s.ix["ball_"+sd_]] = R[:, s.ix["foot_"+sd_]]
    x = 1 if sd_ == "l" else -1
    put("clavicle_"+sd_, S_+"Shoulder", I); R[:, s.ix["clavicle_"+sd_]] = slerp(R[:, s.ix["spine_03"]], R[:, s.ix["clavicle_"+sd_]], np.full(F, .6))
    A = align(s.dir("upperarm_"+sd_, "lowerarm_"+sd_), sd(S_+"Arm", S_+"ForeArm")); put("upperarm_"+sd_, S_+"Arm", A)
    fa = A@s.dir("lowerarm_"+sd_, "hand_"+sd_); A2 = align(fa, sd(S_+"ForeArm", S_+"Hand"))@A; put("lowerarm_"+sd_, S_+"ForeArm", A2)
    ha = A2@s.dir("hand_"+sd_, "middle_01_"+sd_); A3 = align(ha, sd(S_+"ForeArm", S_+"Hand"))@A2
    put("hand_"+sd_, S_+"Hand", A3)
    # hands follow the forearm for the most part, keeping the relaxed rest bend at the wrist
    R[:, s.ix["hand_"+sd_]] = slerp(R[:, s.ix["lowerarm_"+sd_]], R[:, s.ix["hand_"+sd_]], np.full(F, .35))
for i in s.order:
    if s.names[i] not in set_ and s.names[i][:4] != "ball" and i: R[:, i] = R[:, s.par[i]]
ll = lambda P, a, c, d: np.linalg.norm(P[c]-P[a])+np.linalg.norm(P[d]-P[c])
ratio = ll(s.H, s.ix["thigh_l"], s.ix["calf_l"], s.ix["foot_l"])/ll(T0, n.index("LeftUpLeg"), n.index("LeftLeg"), n.index("LeftFoot"))
hip = X[:, 0]*ratio
# --- find the best loop
J = [n.index(k) for k in ("LeftFoot", "RightFoot", "LeftLeg", "RightLeg", "LeftHand", "RightHand", "Head", "Spine1")]
rel = X[:, J]-X[:, :1]; vel = np.gradient(rel, axis=0)*12
best = min(((np.linalg.norm(rel[a]-rel[a+L])+np.linalg.norm(vel[a]-vel[a+L]), a, L) for a in range(45, F-150) for L in range(112, 142)), key=lambda q: q[0])
err, a, L = best; disp = hip[a+L]-hip[a]; head = np.degrees(np.arctan2(disp[0], -disp[1])); print("loop start", a, "len", L, "err %.3f" % err, "ratio %.3f" % ratio, "heading %.1f" % head)
Z = axang((0, 0, 1), -head); R = np.einsum('ij,fbjk->fbik', Z, R); hip = hip@Z.T; disp = Z@disp; print("disp", disp.round(3))
K = int(L*.35); fr = np.arange(L); w = smooth((fr-(L-K))/K)
Rl = slerp(R[a+fr], R[np.maximum(a+fr-L, 0)], w); hl = hip[a+fr]*(1-w[:, None])+(hip[np.maximum(a+fr-L, 0)]+disp)*w[:, None]
Rl = np.concatenate([Rl, Rl[:1]]); hl = np.concatenate([hl, hl[:1]+disp])
tt = np.arange(NOUT+1)*L/NOUT; R, hip = resample(Rl, hl, tt); R = R[:-1]; hip = hip[:-1]
v = np.linalg.norm(disp[:2])/(NOUT/FPS); print("speed m/s %.3f" % v)
mid = (hip[:, 0]).mean(); t = hip-np.array([mid, 0, 0]); t[:, 1] += v*np.arange(NOUT)/FPS; t[:, 1] -= t[:, 1].mean()  # in place
pz = s.h("pelvis"); 
# keep arms slightly calmer than the actor, and level the head
def damp(bone, k):
    q = R[:, s.ix[bone]]; m = q_from(q); m = m*np.sign((m*m[:1]).sum(1, keepdims=True)); mean = r_from(m.mean(0)); return slerp(np.tile(mean, (len(q), 1, 1)), q, np.full(len(q), k)), mean
hd, m = damp("head", .7); fwd = m@np.array([0, -1, 0]); pit = np.degrees(np.arcsin(fwd[2])); print("head pitch removed %.1f" % pit); fix = align(fwd, np.array([0, -1, -.03])); R[:, s.ix["head"]] = np.einsum('ij,fjk->fik', fix, hd)
R[:, s.ix["neck_01"]] = slerp(R[:, s.ix["spine_03"]], R[:, s.ix["head"]], np.full(NOUT, .5))
# calmer arms: pull 25% of the swing towards the mean pose and open the elbow a little
for k in "lr":
    for bn in ("upperarm_", "lowerarm_", "hand_"): R[:, s.ix[bn+k]], _ = damp(bn+k, .78)
    fi_ = [i for i, m_ in enumerate(s.names) if m_[-2:] == "_"+k and m_[:5] in ("index", "middl", "ring_", "pinky", "thumb")]
    for i in fi_: R[:, i] = R[:, s.ix["hand_"+k]]
# --- feet
def sole_pts(sd_):
    W = s.W[:, [s.ix["foot_"+sd_], s.ix["ball_"+sd_]]]; g = s.body[W.sum(1) > .5]; bx, by = s.h("ball_"+sd_)[:2]
    return dict(heel=np.array([s.h("foot_"+sd_)[0], g[:, 1].max()-.012, 0]), ball=np.array([bx, by, 0]), toe=np.array([bx+(bx-s.h("foot_"+sd_)[0])*.5, g[:, 1].min()+.008, 0]))
grid = np.arange(NOUT)
P, _ = s.fk(R, t-0); lift = []
SP = {k: sole_pts(k) for k in "lr"}
for k in "lr":
    lift += [np.minimum(s.point(R, P, "foot_"+k, SP[k]["heel"])[:, 2], s.point(R, P, "foot_"+k, SP[k]["ball"])[:, 2])]
low = np.minimum(*lift); t[:, 2] -= np.median(low)-.013; print("pelvis drop", np.median(low).round(4), "spread", low.min().round(3), low.max().round(3))
targets = {}
back = np.array([0, v/FPS, 0])   # planted feet move backwards (+Y) at walking speed
for k in "lr":
    fi, bi = s.ix["foot_"+k], s.ix["ball_"+k]; P, _ = s.fk(R, t); 
    he = s.point(R, P, "foot_"+k, SP[k]["heel"]); ba = s.point(R, P, "foot_"+k, SP[k]["ball"])
    vel = lambda q: np.linalg.norm((np.roll(q, -1, 0)-np.roll(q, 1, 0))[:, :2]/2-back[:2], axis=1)*FPS
    hs = (he[:, 2] < .045) & (vel(he) < .55); bs = (ba[:, 2] < .04) & (vel(ba) < .55); st = hs | bs
    for g_ in (1, 2, 3):   # close short gaps in the contact
        st = st | (np.roll(st, g_) & np.logical_or.reduce([np.roll(st, -o) for o in range(1, 4)]))
    # tidy: longest cyclic run
    r2 = np.concatenate([st, st]); runs = []; c = 0
    for i, q in enumerate(r2):
        c = c+1 if q else 0; runs.append((c, i))
    c, e = max(runs); c = min(c, NOUT-6); i0 = (e-c+1) % NOUT; idx = (i0+np.arange(c)) % NOUT
    pitch = np.degrees(np.arcsin(np.clip((ba-he)[:, 2]/np.linalg.norm(ba-he, axis=1), -1, 1)))
    print(k, "stance", i0, c, "%.0f%%" % (100*c/NOUT), "foot pitch", pitch[idx].round(0))
    # foot orientation in stance: remove roll and yaw drift, flatten in mid stance
    yaw = np.degrees(np.arctan2((ba-he)[:, 0], -(ba-he)[:, 1])); my = np.mean(yaw[idx]); my = np.clip(my, -12, 12)
    my = (9 if k == "l" else -9)*.5+my*.5
    base = axang((0, 0, 1), 0); Rf = R[:, fi].copy(); u = np.arange(c)/(c-1)
    p2 = np.where(u < .16, np.interp(u, [0, .16], [pitch[idx[0]].clip(8, 20), 0]), np.where(u < .58, 0, -np.interp(u, [.58, 1], [0, 1])**1.5*min(48, -pitch[idx[-1]]+6)))
    rest_yaw = np.degrees(np.arctan2(*( (SP[k]["ball"]-SP[k]["heel"])[[0, 1]]*np.array([1, -1]) )))
    for j, q in enumerate(idx):
        # rotate about the left-right axis of the foot; positive pitch = toes up
        yw = axang((0, 0, 1), my-rest_yaw); lat = yw@axang((0, 0, 1), rest_yaw)@np.array([1, 0, 0]); clean = axang(lat, -p2[j])@yw
        wj = 1.0 if 1 <= j <= c-2 else .6; Rf[q] = slerp(Rf[q][None], clean[None], np.array([wj]))[0]
    # smooth across the swing joins
    qf = q_from(Rf); 
    for i in range(1, NOUT): qf[i] *= np.sign((qf[i]*qf[i-1]).sum()) or 1
    ker = np.array([.2, .6, .2]); qs = sum(np.roll(qf, o, 0)*np.where(np.sign((np.roll(qf, o, 0)*qf).sum(1, keepdims=True)) == 0, 1, np.sign((np.roll(qf, o, 0)*qf).sum(1, keepdims=True)))*w_ for o, w_ in zip((-1, 0, 1), ker)); Rf = r_from(qs)
    R[:, fi] = Rf
    # lock: anchor = where the flat foot sits half way through stance
    P, _ = s.fk(R, t); an = P[:, fi].copy(); off = lambda pt: np.einsum('fij,j->fi', Rf, SP[k][pt]-s.H[fi])
    midq = idx[int(c*.35)]; anchor_ball = an[midq]+off("ball")[midq]; flat = Rf[midq]; hb = flat@(SP[k]["heel"]-SP[k]["ball"]); corr = np.zeros((NOUT, 3)); 
    for j, q in enumerate(idx):
        shift = back*(j-int(c*.35)); A_b = anchor_ball+shift; A_b[2] = 0; A_h = A_b+hb; A_h[2] = 0
        tgt_b = A_b-off("ball")[q]; tgt_h = A_h-off("heel")[q]; wt = smooth((u[j]-.08)/.1); corr[q] = (tgt_h*(1-wt)+tgt_b*wt)-an[q]
    sw = [(i0+c+i) % NOUT for i in range(NOUT-c)]; m_ = len(sw)
    for j, q in enumerate(sw):
        w_ = smooth((j+1)/(m_+1)); corr[q] = corr[idx[-1]]*(1-w_)+corr[idx[0]]*w_
    tg = an+corr
    # toes bend to stay on the ground at push-off, relax in swing
    Rt = Rf.copy(); P2 = tg
    for q in range(NOUT):
        ptch = np.degrees(np.arcsin(np.clip((Rf[q]@(SP[k]["ball"]-SP[k]["heel"]))[2]/np.linalg.norm(SP[k]["ball"]-SP[k]["heel"]), -1, 1)))
        if q in idx and ptch < 0: lat = np.cross(np.array([0, 0, 1]), Rf[q]@(SP[k]["toe"]-SP[k]["ball"])); Rt[q] = align(Rf[q]@(SP[k]["toe"]-SP[k]["ball"]), (Rf[q]@(SP[k]["toe"]-SP[k]["ball"]))*np.array([1, 1, 0]))@Rf[q]
    j0 = sw[0]; bend = slerp(np.einsum('fji,fjk->fik', Rf, Rt), np.tile(np.eye(3), (NOUT, 1, 1)), np.zeros(NOUT)); last = bend[idx[-1]]
    for j, q in enumerate(sw): bend[q] = slerp(last[None], np.eye(3)[None], np.array([smooth((j+1)/4)]))[0]
    R[:, bi] = np.einsum('fij,fjk->fik', Rf, bend)
    # never let the swing foot dip into the floor
    for q in sw:
        lo = min((tg[q]+Rf[q]@(SP[k][z_]-s.H[fi]))[2] for z_ in ("heel", "ball")); lo = min(lo, (tg[q]+Rf[q]@(s.H[bi]-s.H[fi])+R[q, bi]@(SP[k]["toe"]-s.H[bi]))[2]); tg[q, 2] += max(0, .006-lo)
    targets[k] = (tg, Rf, idx)
# --- solve legs, lowering the pelvis when a leg cannot reach
for it in range(3):
    over = np.zeros(NOUT); Rn = R.copy()
    for q in range(NOUT):
        for k in "lr":
            Rn[q], o = leg_ik(s, Rn[q], t[q], k, targets[k][0][q], targets[k][1][q]); over[q] = max(over[q], o)
    print("over-reach mm", (over*1000).max().round(1)); 
    if over.max() < 5e-4: break
    dz = over*1.05; dz = np.maximum.reduce([np.roll(dz, o)*f for o, f in ((0, 1), (1, .8), (-1, .8), (2, .45), (-2, .45), (3, .15), (-3, .15))]); t[:, 2] -= dz*1.5
R = Rn
for k in "lr":
    P, _ = s.fk(R, t); c = targets[k][2]; q = s.point(R, P, "foot_"+k, SP[k]["ball"]); vv = (np.roll(q, -1, 0)-q-back)[c[3:-2]]*FPS; print(k, "ball slide max m/s %.4f" % np.linalg.norm(vv[:, :2], axis=1).max(), "sole z in stance mm", (q[c[3:-1], 2]*1000).round(1))
    kn = np.degrees(np.arccos(np.clip(np.einsum('fi,fi->f', P[:, s.ix["calf_"+k]]-P[:, s.ix["thigh_"+k]], P[:, s.ix["foot_"+k]]-P[:, s.ix["calf_"+k]])/(np.linalg.norm(s.h("calf_"+k)-s.h("thigh_"+k))*np.linalg.norm(s.h("foot_"+k)-s.h("calf_"+k))), -1, 1))); print("  knee flex", kn.round(0))
os.makedirs(os.path.join(SRC, "clips"), exist_ok=True); np.savez(os.path.join(SRC, "clips", "walk.npz"), R=R, t=t, fps=FPS, speed=v, loop=True)
