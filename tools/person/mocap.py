"""CMU recordings on our skeleton, as curves that motion.solve() understands. load('79_10', a, b): seconds a..b, turned to face -Y, feet or seat near the origin."""
from motion import *
import bvh
_C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); _raw = {}
def raw(name):
    if name in _raw: return _raw[name]
    b = bvh.read(os.path.join(HERE, "../../sources/cmu-mocap", name+".bvh")); n = b["names"]; q = int(round(1/FPS/b["dt"])); G0 = _C@b["G"][0]@_C.T; T0 = b["X"][0]@_C.T; G = np.einsum('ij,fbjk,lk->fbil', _C, b["G"][1::q], _C); X_ = b["X"][1::q]@_C.T
    D = np.einsum('fbij,bkj->fbik', G, G0); F = len(D); R = np.tile(I3, (F, NB, 1, 1)); done = set()
    sd = lambda a, c: nrm(T0[n.index(c)]-T0[n.index(a)])
    def put(bone, src, A=I3): R[:, ix[bone]] = D[:, n.index(src)]@A; done.add(bone)
    for a, c in (("pelvis", "Hips"), ("spine_01", "LowerBack"), ("spine_02", "Spine"), ("spine_03", "Spine1"), ("neck_01", "Neck"), ("head", "Head")): put(a, c)
    for k, K in (("l", "Left"), ("r", "Right")):
        A = align(s.dir("thigh_"+k, "calf_"+k), sd(K+"UpLeg", K+"Leg")); put("thigh_"+k, K+"UpLeg", A); A2 = align(A@s.dir("calf_"+k, "foot_"+k), sd(K+"Leg", K+"Foot"))@A; put("calf_"+k, K+"Leg", A2); put("foot_"+k, K+"Foot"); R[:, ix["ball_"+k]] = R[:, ix["foot_"+k]]; done.add("ball_"+k)
        put("clavicle_"+k, K+"Shoulder"); R[:, ix["clavicle_"+k]] = slerp(R[:, ix["spine_03"]], R[:, ix["clavicle_"+k]], np.full(F, .6)); A = align(s.dir("upperarm_"+k, "lowerarm_"+k), sd(K+"Arm", K+"ForeArm")); put("upperarm_"+k, K+"Arm", A)
        A2 = align(A@s.dir("lowerarm_"+k, "hand_"+k), sd(K+"ForeArm", K+"Hand"))@A; put("lowerarm_"+k, K+"ForeArm", A2); A3 = align(A2@HB[k]["f"], sd(K+"ForeArm", K+"Hand"))@A2; put("hand_"+k, K+"Hand", A3)
    for i in s.order:
        if s.names[i] not in done and i: R[:, i] = R[:, s.par[i]]
    ll = lambda P, a, c, d: np.linalg.norm(P[c]-P[a])+np.linalg.norm(P[d]-P[c]); ratio = ll(H, ix["thigh_l"], ix["calf_l"], ix["foot_l"])/ll(T0, n.index("LeftUpLeg"), n.index("LeftLeg"), n.index("LeftFoot")); _raw[name] = (R, X_[:, 0]*ratio); return _raw[name]
def curves(R, t):
    P, _ = s.fk(R, t); o = dict(pel=P[:, 1], Rp=R[:, 1], Rc=R[:, ix["spine_03"]], Rh=R[:, ix["head"]], P=P, R=R, t=t)
    for k in "lr":
        for nm, (a, b, c) in (("arm_", ("upperarm", "lowerarm", "hand")), ("foot_", ("thigh", "calf", "foot"))):
            S0, E, W = (P[:, ix[q+"_"+k]] for q in (a, b, c)); u = nrm(W-S0); n = E-S0; n = nrm(n-u*dot(n, u)[:, None]); o[nm+k] = dict(p=W, pt=H[ix[c+"_"+k]], R=R[:, ix[c+"_"+k]], pole=n, pole_in="world")
    return o
def load(name, a=0., b=None, face=None, at=None):
    """face: heading to take out in degrees (default: the mean heading of the pelvis)"""
    R, p = raw(name); i, j = int(a*FPS), None if b is None else int(b*FPS); R, p = R[i:j].copy(), p[i:j].copy(); d = -R[:, 1, :, 1].mean(0); y = np.degrees(np.arctan2(d[0], -d[1])) if face is None else face; Q = axang(Z, -y); R = np.einsum('ij,fbjk->fbik', Q, R); p = p@Q.T; p[:, :2] -= p[:, :2].mean(0) if at is None else (Q@np.r_[at, 0])[:2]
    return curves(R, p-H[1])
if __name__ == "__main__":      # stick figures: mocap.py out.png 75_17 [seconds from] [to] [n]
    from PIL import Image, ImageDraw
    out, name = sys.argv[1:3]; a = float(sys.argv[3]) if len(sys.argv) > 3 else 0.; b = float(sys.argv[4]) if len(sys.argv) > 4 else None; n = int(sys.argv[5]) if len(sys.argv) > 5 else 16; m = load(name, a, b); P = m["P"]; F = len(P); fs = np.linspace(0, F-1, n).astype(int); im = Image.new("RGB", (150*n, 640), "white"); d = ImageDraw.Draw(im); T = P-mv(m["R"], H[None])
    for c, f in enumerate(fs):
        d.text((c*150+4, 2), "%.1f s" % (a+f/FPS), fill=(0, 0, 0))
        for row, (ax_, sg) in enumerate(((1, -1), (0, 1))):
            o = P[f, 1]; pr = lambda p: (c*150+75+sg*(p[ax_]-o[ax_])*150, 300+row*320-p[2]*150); d.line([(c*150, pr(np.zeros(3))[1]), (c*150+150, pr(np.zeros(3))[1])], fill=(190, 190, 190))
            for i, nm in enumerate(s.names):
                if nm[:3] == "eye" or i == 0: continue
                d.line([pr(P[f, i]), pr(m["R"][f, i]@s.tail[i]+T[f, i])], fill=(200, 30, 30) if nm.endswith("_l") else (30, 60, 200) if nm.endswith("_r") else (40, 40, 40), width=2)
    im.save(out); print(name, F/FPS, "s")
