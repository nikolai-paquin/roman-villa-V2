"""Shared starting points for the clips: standing, seated, and small tools for resting hands on the body and bodies on furniture."""
from motion import *
IDLE = grab("idle"); LEGLEN = LEN["thighl"]["l1"]+LEN["thighl"]["l2"]
# ---- where idle stands when it leads into sitting: heels .28 m in front of the seat centre
SEAT = .45; SIT_SHIFT = np.array([0., -.317, 0.])
STOOL = dict(kind="seat", at=[0, .4275, 0], size=[.46, .045, .36], top=.45)
def bone_path(R, t, bone, p):
    """where a point of the resting body goes"""
    P, _ = s.fk(R, t); i = ix[bone]; return P[:, i]+mv(R[:, i], np.asarray(p, float)-H[i])
def surf(bone, frac, d, side=0., r=.035):
    """rest-space point on the skin of a limb bone: frac of the way to the next joint, out along d, shifted sideways"""
    nx = dict(thigh="calf", calf="foot", upperarm="lowerarm", lowerarm="hand")[bone[:-2]]+bone[-2:]; a, b = H[ix[bone]], H[ix[nx]]; d = nrm(np.asarray(d, float)); c = a+(b-a)*frac+np.array([side, 0, 0]); q = s.body-c; u = q@d; m = (np.linalg.norm(q-np.outer(u, d), axis=1) < r) & (u > 0) & (s.W[:, [ix[bone], ix[nx]]].sum(1) > .5); return c+d*u[m].max()
def rest_z(R, t, zone, top, gap=.003, frames=8):
    """how far the body must rise so that its lowest skin over a box (x0,x1,y0,y1) lies just above top"""
    m = PART("pelvis", "thigh", "spine"); v = skin(R, t, np.linspace(0, len(R)-1, frames).astype(int), m); q = (v[..., 0] > zone[0]) & (v[..., 0] < zone[1]) & (v[..., 1] > zone[2]) & (v[..., 1] < zone[3]); z = np.where(q, v[..., 2], 9).min(1); return top+gap-np.median(z)
def torso(F, pel, yaw=0., pitch=0., roll=0., cyaw=0., cpitch=0., croll=0., hyaw=0., hpitch=0., hroll=0.):
    return dict(pel=np.broadcast_to(np.asarray(pel, float), (F, 3)), Rp=eul(np.broadcast_to(yaw, (F,)), pitch, roll), Rc=eul(np.broadcast_to(cyaw, (F,)), cpitch, croll), Rh=eul(np.broadcast_to(hyaw, (F,)), hpitch, hroll))
def feet_of(pose, shift): return {("foot_"+k): dict(pose["foot_"+k], p=pose["foot_"+k]["p"]+shift) for k in "lr"}
def stand_z(Rp, xy, feet, bend=.9965, sig=3., loop=True):
    """pelvis height that leaves the straighter leg almost, never quite, straight"""
    F = len(Rp); z = np.full(F, 9.)
    for k in "lr": an = fr(feet["foot_"+k]["p"], F, (3,)); o = mv(Rp, H[ix["thigh_"+k]]-H[1]); d2 = (LEGLEN*bend)**2-np.sum((xy+o[:, :2]-an[:, :2])**2, 1); z = np.minimum(z, an[:, 2]+np.sqrt(np.maximum(d2, .01))-o[:, 2])
    n = int(sig*2); pad = np.r_[z[-n:], z, z[:n]] if loop else np.r_[np.full(n, z[0]), z, np.full(n, z[-1])]; mn = np.array([pad[i:i+2*n+1].min() for i in range(F)]); return np.minimum(soft(mn, sig, loop), z)
def planted(feet):
    """for clips.json"""
    o = {}
    for k in "lr": q = np.asarray(feet["foot_"+k]["p"], float); q = q[0] if q.ndim == 2 else q; Rf = np.asarray(feet["foot_"+k]["R"], float); Rf = Rf[0] if Rf.ndim == 3 else Rf; d = -Rf[:, 1]; o[dict(l="left", r="right")[k]] = dict(at=rnd(axg(q)), turn=round(float(np.degrees(np.arctan2(d[0], -d[1]))), 1))
    return o
def solids(meta, parts=None):
    o = []
    for r in meta.get("rests", []): a, z_ = np.array(r["at"], float), np.array(r["size"], float); lo, hi = a-z_/2, a+z_/2; o.append((r["kind"], (lo[0], -hi[2], lo[1]), (hi[0], -lo[2], hi[1]), parts))
    return o
# ---------------------------------------------------------------- sitting on a stool
def seated(F, seed, breaths=3, lean=0., look=None, still=1., side=0.):
    """body of someone at ease on a stool: curves without arms. lean: degrees the trunk tips forward. returns curves and the breath"""
    b = breath(F, breaths, .15); w = still; a = lambda sd, m, hi=4: noise(F, seed*50+sd, m*w, 1, hi); roll = a(1, 1.6, 3)+side; sh = -roll*.0022
    c = torso(F, np.stack([.004+sh, .012+a(2, .003, 3), np.full(F, .545)], 1), -1.5+a(3, .9), -13+lean*.45+a(4, 1.2, 3), roll*.6, 1.+a(5, 1.4)+.4*roll, 5.+lean-1.3*b+a(6, .9), -.55*roll+a(7, .6), 0, 0, 0)
    hy, hp = look if look is not None else (0., 0.); c["Rh"] = eul(a(8, 2.2)+hy, 3.+a(9, 1.2)-.5*b+hp, a(10, 1.1)); f = feet_of(IDLE, SIT_SHIFT)
    for k in "lr": f["foot_"+k] = dict(f["foot_"+k], pole=np.array([.13 if k == "l" else -.12, -1, .55]), share=.4)
    c.update(f); return c, b
ARM0 = lambda k: dict(p=np.array([.3*SG[k], -.1, .7]), R=I3)
def on_thigh(k, R, t, frac=.60, inward=16., F=None, side=0., lift=.006):
    """palm lying on the thigh: point path, hand turn"""
    p = surf("thigh_"+k, frac, -Y, side); i = ix["thigh_"+k]; path = bone_path(R, t, "thigh_"+k, p); n = mv(R[:, i], -Y); along = mv(R[:, i], nrm(H[ix["calf_"+k]]-H[i])); sg = SG[k]; inn = np.cross(along, n)*sg; f = along*np.cos(np.radians(inward))+inn*np.sin(np.radians(inward))*(1 if (inn[:, 0]*sg).mean() < 0 else -1); return path+n*lift, hand_R(k, f, -n)
def calibrate_seat(c, F, top=SEAT, zone=(-.23, .23, -.17, .17)):
    c = dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")); R, t, D = solve(c, F); return rest_z(R, t, zone, top)
# ---------------------------------------------------------------- from one pose to another
def moved(A, d):
    """a pose from grab() with its root shifted"""
    d = np.asarray(d, float); B = dict(A, pel=A["pel"]+d, t=A["t"]+d, P=A["P"]+d)
    for q in ("arm_l", "arm_r", "foot_l", "foot_r"): B[q] = dict(A[q], p=A[q]["p"]+d)
    return B
def lerp(a, b, w): w = np.asarray(w, float); a, b = np.asarray(a, float), np.asarray(b, float); return a+(b-a)*w.reshape(-1, *([1]*a.ndim))
def turn_mix(A, B, w): return slerp(np.tile(A, (len(w), 1, 1)), np.tile(B, (len(w), 1, 1)), np.asarray(w, float))
def between(A, B, F, w, fing=None):
    """curves from pose A to pose B; w: progress (0..1) per part: pel, Rp, Rc, Rh, arm_l, arm_r, foot_l, foot_r (others fall back to 'all')"""
    g = lambda n: np.asarray(w.get(n, w["all"]), float); c = dict(pel=lerp(A["pel"], B["pel"], g("pel")), loop=False, **{n: turn_mix(A[n], B[n], g(n)) for n in ("Rp", "Rc", "Rh")})
    for k in "lr":
        for q in ("arm_"+k, "foot_"+k): c[q] = dict(p=lerp(A[q]["p"], B[q]["p"], g(q)), R=turn_mix(A[q]["R"], B[q]["R"], g(q)), pole=nrm(lerp(A[q]["pole"], B[q]["pole"], g(q))), pole_in="world"); q[0] == "a" and c[q].update(pt=A[q]["pt"])
        c["fing_"+k] = lerp(*(fing[k] if fing else (EASY, EASY)), g("fing_"+k) if "fing_"+k in w else g("arm_"+k))
    return c
def finish(c, F, A=None, B=None, n=14):
    """solve, then make the ends exactly A and B"""
    R, t, D = solve(c, F); P, _ = s.fk(R, t); at = lambda b: P[:, ix[b]].copy(); R, t = pin_ends(R, t, None if A is None else (A["R"], A["t"]), None if B is None else (B["R"], B["t"]), n, {k: at("foot_"+k) for k in "lr"}, {k: at("hand_"+k) for k in "lr"}); return R, t, D
def ends(name, R, t, A, B):
    P, _ = s.fk(R[[0, -1]], t[[0, -1]]); print("   ends of %s: start gap %.3f mm %.3f deg, end gap %.3f mm %.3f deg" % (name, np.abs(P[0]-A["P"]).max()*1e3, angle(mm(tr(R[0]), A["R"])).max(), np.abs(P[1]-B["P"]).max()*1e3, angle(mm(tr(R[-1]), B["R"])).max()))
def make(n, c, F, loop, meta, A=None, B=None, step="lr"):
    """solve, check, save"""
    c = dict(c, loop=loop); R, t, D = solve(c, F) if A is None and B is None else finish(c, F, A, B); meta.setdefault("planted", {k: v for k, v in planted(c).items() if k[0] in step} if step else {}); check(n, R, t, D, loop, step, solids=solids(meta))
    if A is not None: ends(n, R, t, A, B)
    save(n, R, t, loop, **meta); return R, t, D
# ---------------------------------------------------------------- lying on a couch, head towards +X, front towards -Y
COUCH = .52; CUSH = .16
def shoulder(c, k, F, el, pr):
    """where the shoulder joint is for a given lift and forward slide of the blade"""
    sg = SG[k]; R0, t0, _ = solve(dict(c, **{"arm_"+q: ARM0(q) for q in "lr"}), F); P, _ = s.fk(R0, t0); i = ix["clavicle_"+k]; return P[:, i]+mv(mm(mm(c["Rc"], rot(Y, -sg*el)), rot(Z, -sg*pr)), H[ix["upperarm_"+k]]-H[i])
def plant_elbow(c, k, E, W, F, R=None, el=12., pr=10.):
    """keeps an elbow on one spot while the trunk moves: the shoulder blade slides to make up the difference. E, W: elbow and wrist in the room"""
    E, W = fr(E, F, (3,)), fr(W, F, (3,)); sg = SG[k]; Rc = c["Rc"]; tmp = dict(c, **{"arm_"+q: ARM0(q) for q in "lr"}); R0, t0, _ = solve(tmp, F); P, _ = s.fk(R0, t0); i = ix["clavicle_"+k]; o = H[ix["upperarm_"+k]]-H[i]; l1 = LEN["upperarm"+k]["l1"]
    err = lambda q: np.linalg.norm(P[:, i]+mv(mm(mm(Rc, rot(Y, -sg*q[0])), rot(Z, -sg*q[1])), o)-E, axis=1)-l1; q = [np.full(F, el), np.full(F, pr)]
    for _ in range(12): e = err(q); g0 = (err([q[0]+.5, q[1]])-e)/.5; g1 = (err([q[0], q[1]+.5])-e)/.5; d = g0**2+g1**2+1e-9; q = [q[0]-e*g0/d, q[1]-e*g1/d]
    el, pr = q; S0 = P[:, i]+mv(mm(mm(Rc, rot(Y, -sg*el)), rot(Z, -sg*pr)), o); print("   elbow %s: shoulder lift %.1f..%.1f, forward %.1f..%.1f deg, off by %.2f mm" % (k, el.min(), el.max(), pr.min(), pr.max(), np.abs(err(q)).max()*1e3)); return dict(p=W, pt=H[ix["hand_"+k]], R=R, pole=E-S0, pole_in="world", shrug=el, prot=pr, auto=0.)
def couch_meta(kind="couch", soft="cushion", x=.52, w=.36, h=CUSH, d=.80, y=.02, len_=2.1): return [dict(kind=kind, at=[0, COUCH/2, 0], size=[len_, COUCH, .95], top=COUCH), dict(kind=soft, at=[x, round(COUCH+h/2, 4), y], size=[w, h, d], top=round(COUCH+h, 4))]
def raise_clear(c, F, top, zone, gap=.002, parts=("pelvis", "thigh", "spine"), sig=2.5):
    """lifts the pelvis just enough, frame by frame, that nothing sinks into a flat top over a zone (x0,x1,y0,y1)"""
    R, t, _ = solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F); m = PART(*parts); v = skin(R, t, None, m); q = (v[..., 0] > zone[0]) & (v[..., 0] < zone[1]) & (v[..., 1] > zone[2]) & (v[..., 1] < zone[3]) & (v[..., 2] > top-.12); low = np.where(q, v[..., 2], 9).min(1); need = np.maximum(top+gap-low, 0); n = int(sig*2); pad = np.r_[np.full(n, need[0]), need, np.full(n, need[-1])]; mx = np.array([pad[i:i+2*n+1].max() for i in range(F)]); up = np.maximum(soft(mx, sig, False), 0); up *= mj(np.arange(F)/6)*mj((F-1-np.arange(F))/6); print("   raised by up to %.1f mm at %d" % (up.max()*1e3, up.argmax())); c["pel"] = c["pel"]+np.array([0, 0, 1.])*up[:, None]; return c
def anchor(p, start=None, end=None, n=10):
    """moves the first and last point of a path exactly onto given points, fading the difference over n pictures"""
    f = np.arange(len(p)); p = p.copy()
    if start is not None: p += (np.asarray(start)-p[0])*(1-mj(f/n))[:, None]
    if end is not None: p += (np.asarray(end)-p[-1])*(1-mj((len(p)-1-f)/n))[:, None]
    return p
def clear_hands(c, F, meta, gap=.001, sig=2.5, loop=False, hands="lr", deep=.12, edge=True):
    """lifts hands frame by frame so that no finger sinks into the furniture"""
    R, t, _ = solve(c, F)
    for k in hands:
        m = PART("hand_"+k, *[f+"_0%d_%s" % (j, k) for f in FING for j in (1, 2, 3)]); v = skin(R, t, None, m); up = np.zeros(F)
        for nm, lo, hi, _ in solids(meta): q = (v[..., 0] > lo[0]) & (v[..., 0] < hi[0]) & (v[..., 1] > lo[1]) & (v[..., 1] < hi[1]) & (v[..., 2] > hi[2]-deep); up = np.maximum(up, np.maximum(hi[2]+gap-np.where(q, v[..., 2], 9).min(1), 0))
        n = int(sig*2); pad = np.concatenate([up[-n:], up, up[:n]]) if loop else np.r_[np.full(n, up[0]), up, np.full(n, up[-1])]; mx = np.array([pad[i:i+2*n+1].max() for i in range(F)]); up = np.maximum(soft(mx, sig, loop), up)
        if not loop: up = up*mj(np.arange(F)/6)*mj((F-1-np.arange(F))/6)
        if up.max() > 1e-4: print("   hand %s lifted by up to %.1f mm at %d" % (k, up.max()*1e3, up.argmax()))
        c["arm_"+k] = dict(c["arm_"+k], p=fr(c["arm_"+k]["p"], F, (3,))+np.array([0, 0, 1.])*up[:, None])
    return c
# ---------------------------------------------------------------- standing
def bump_at(F, t0, amp, width, loop=True):
    """a soft push of a given size round a moment"""
    f = np.arange(F)/FPS; T = F/FPS; d = f-t0; d = (d+T/2) % T-T/2 if loop else d; return amp*np.exp(-.5*(d/width)**2)
def put_foot(x, y, turn): return dict(foot(np.array([x]), np.array([y]), np.array([float(turn)])), p=np.array([x, y, FOOT_Z]), R=axang(Z, turn))
def standing(F, seed, w=.22, breaths=3, feet=None, yaw=0., lean=0., hips=(0., 0.), cyaw=0., croll=0., look=(0., 0., 0.), still=1., bend=.9965, loop=True, back=0., breath_off=.1):
    """body of someone on both feet: w = share of the weight on the left leg (number or curve). lean = trunk forward, back = hips pushed back (m). returns curves without arms, and the breath"""
    b = breath(F, breaths, breath_off); a = lambda sd, m, hi=4: noise(F, seed*50+sd, m*still, 1, hi); one = np.ones(F); feet = feet or {q: IDLE[q] for q in ("foot_l", "foot_r")}; w = w*one+a(1, .03, 3); fl, fr_ = (np.asarray(feet["foot_"+k]["p"], float) for k in "lr"); fl = fr(fl, F, (3,)); fr_ = fr(fr_, F, (3,))
    xy = fr_[:, :2]*(1-w)[:, None]+fl[:, :2]*w[:, None]+np.stack([hips[0]+a(2, .003, 3), -.016+back+hips[1]+a(3, .004, 3)], 1); tilt = 6.0*(.5-w)+a(4, .4, 3); Rp = eul(yaw-2.5+a(5, .7), 1.+.35*lean+a(6, .4), tilt); Rc = eul(yaw+cyaw+1.+a(7, 1.), 1.5+lean-1.1*b+a(8, .4), -.5*tilt+croll+a(9, .4)); hy, hp, hr = look; Rh = eul(yaw+hy+a(10, 2.), 1.5+hp-.4*b+a(11, 1.), hr+a(12, .8))
    c = dict(feet, Rp=Rp, Rc=Rc, Rh=Rh, loop=loop); z = stand_z(Rp, xy, feet, bend, loop=loop); c["pel"] = np.c_[xy, z]; return c, b
def chest_path(c, F, p, follow=1.):
    """hand path given for an upright, still trunk -> the same path carried along by the trunk's own small movements"""
    R, t, _ = solve(dict(c, arm_l=ARM0("l"), arm_r=ARM0("r")), F); P, _ = s.fk(R, t); i = ix["spine_03"]; m = P[:, i].mean(0); q = R[:, i]; mean = r_from(np.mean(q_from(q)*np.sign((q_from(q)*q_from(q)[:1]).sum(1, keepdims=True)), 0)); d = mix(np.tile(I3, (F, 1, 1)), mm(q, np.tile(mean.T, (F, 1, 1))), follow); return P[:, i]*1.+mv(d, np.asarray(p)-m) if follow == 1. else m+(P[:, i]-m)*follow+mv(d, np.asarray(p)-m)
def hand_keys(F, k, pts, loop=True, kind="mj", drift=.004, seed=1, tau=.10):
    """pts: (second, (x, y, z), fingers towards, palm towards, finger pose) with x counted outwards. Fingers and wrist trail a little behind the arm"""
    sg = SG[k]; out = lambda v: np.array([v[0]*sg, v[1], v[2]], float); p = keys(F, [(q[0], out(q[1])) for q in pts], loop, kind); Rk = [hand_R(k, out(q[2]), out(q[3]))[0] for q in pts]; q4 = [q_from(Rk[0][None])[0]]
    for M in Rk[1:]: q = q_from(M[None])[0]; q4.append(q if q@q4[-1] >= 0 else -q)
    T = F/FPS; closed = loop and q4[0]@q4[-1] < 0; q4 = [(-v if False else v) for v in q4]
    if closed: raise ValueError("hand %s turns all the way round in one loop" % k)
    R = r_from(lag(keys(F, [(q[0], v) for q, v in zip(pts, q4)], loop, kind), tau, loop)); g = lag(keys(F, [(q[0], np.asarray(q[4]).ravel()) for q in pts], loop, kind), tau*1.5, loop).reshape(F, 5, 5); p = lag(p, tau*.5, loop); d = noise(F, seed+ord(k), drift, 1, 5, 3) if loop else 0; g = g+(noise(F, seed+7+ord(k), 2., 1, 5, 25).reshape(F, 5, 5)*np.array([1, 1, 1, .3, .3]) if loop else 0); return p+d, R, g
OPEN = fingers((-14, -8, -4, -8, 0), (-26, -20, -10), (-22, -17, -9), (-18, -14, -8), (-13, -10, -6)); LOOSE = fingers((2, 4, 4), (-14, -4, -2), (-6, 2, 0), (0, 6, 2), (3, 6, 2)); POINT = fingers((18, 14, 14, 8, 0), (-32, -24, -12), (28, 40, 20), (34, 42, 22), (36, 42, 22)); EDGE = fingers((-6, -6, -4, -4, 0), (-28, -20, -10), (-28, -20, -11), (-27, -19, -11), (-24, -16, -8))
def stepping(F, x, y, yaw, moves, lift=.045):
    """a foot that stands still except for a few steps. moves: [(start, end, x, y, yaw)...] in seconds; the last must lead back to the first place"""
    f = np.arange(F)/FPS; P = np.tile(np.array([x, y, yaw], float), (F, 1)); z = np.zeros(F); pit = np.zeros(F); cur = np.array([x, y, yaw], float); still = np.ones(F, bool)
    for a, b, *to in moves: u = np.clip((f-a)/(b-a), 0, 1); to = np.array(to, float); P += (to-cur)*mj(u)[:, None]; z += lift*np.sin(np.pi*mj(u))**1.5; pit += 16*np.sin(np.pi*np.clip(u*1.25, 0, 1))*(u < 1)*(1-u); cur = to; still &= ~((f > a) & (f < b))
    return dict(foot(P[:, 0], P[:, 1], P[:, 2], z+.10*np.sin(np.radians(pit)), pit), toe=0.), still
def look_at(eye, target):
    """yaw and pitch (degrees) that turn the face from one point to another"""
    d = np.asarray(target, float)-np.asarray(eye, float); return np.degrees(np.arctan2(d[..., 0], -d[..., 1])), np.degrees(np.arctan2(-d[..., 2], np.hypot(d[..., 0], d[..., 1])))
def blend_arm(c, F, k, A, B, w, out=None):
    """from one way of holding the arm (A, w = 0) to another (B, w = 1): wrist path and elbow are blended in the room, the hand against the forearm, so the wrist never takes the long way round. out: extra path for the wrist on the way"""
    w = np.asarray(w, float); lim = "upperarm"+k; i, j, l = ix["upperarm_"+k], ix["lowerarm_"+k], ix["hand_"+k]; q = []
    for a in (A, B): R, t, _ = solve(dict(c, **{"arm_"+k: a}), F); P, _ = s.fk(R, t); S0, E, W = P[:, i], P[:, j], P[:, l]; _, Rl0, _, _ = two_bone(lim, S0, W, E-S0); tw = np.degrees(np.unwrap(np.radians(twist_of(mm(tr(Rl0), R[:, l]), LEN[lim]["f0"])))); q.append((W, nrm(E-S0), mm(mm(tr(Rl0), R[:, l]), rot(LEN[lim]["f0"], -tw)), tw))
    (Wa, pa, sa, ta), (Wb, pb, sb, tb) = q; tb = tb-360*np.round((tb.mean()-ta.mean())/360); W = Wa*(1-w)[:, None]+Wb*w[:, None]+(0 if out is None else out); pole = nrm(pa*(1-w)[:, None]+pb*w[:, None]); g = lambda n: A.get(n, 0.)*(1-w)+B.get(n, 0.)*w; arm = dict(p=W, pt=H[l], R=mix(np.tile(I3, (F, 1, 1)), np.tile(I3, (F, 1, 1)), w), pole=pole, pole_in="world", shrug=g("shrug"), prot=g("prot"))
    R, t, _ = solve(dict(c, **{"arm_"+k: arm}), F); P, _ = s.fk(R, t); _, Rl0, _, _ = two_bone(lim, P[:, i], W, pole); arm["R"] = mm(mm(Rl0, mix(sa, sb, w)), rot(LEN[lim]["f0"], ta*(1-w)+tb*w)); print("   arm %s blended: twist %.0f to %.0f" % (k, ta.mean(), tb.mean())); return arm
