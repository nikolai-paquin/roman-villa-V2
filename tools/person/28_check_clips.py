"""Reads every finished clip back from disk and measures it again, apart from the scripts that made it: arrays, loop join, planted feet, ends of the once-clips, lowest skin, quickest joint, notes in clips.json."""
from motion import *; import sys
J = json.load(open(os.path.join(CLIPS, "clips.json"))); D = J["clips"]; L = lambda n: np.load(os.path.join(CLIPS, n+".npz")); bad = 0
sys.path[:0] = [os.path.join(HERE, "../house"), os.path.join(HERE, "../proof")] if "HERE" in globals() else [os.path.join(os.path.dirname(os.path.abspath(__file__)), q) for q in ("../house", "../proof")]
import held
ang = lambda A, B: np.degrees(np.arccos(np.clip((np.einsum('...ij,...ij->...', A, B)-1)/2, -1, 1)))
ref = L("idle"); print("%-13s %6s %5s %8s %8s %8s %8s %8s  %s" % ("clip", "s", "loop", "join mm", "join deg", "foot mm", "low mm", "deg/pic", "holds"))
for n in sorted(D):
    m = D[n]; c = L(n); R, t = c["R"], c["t"]; F = len(R); ok = R.shape == (F, NB, 3, 3) and t.shape == (F, 3) and sorted(c.files) == sorted(ref.files) and np.isfinite(R).all() and abs(np.einsum('fbij,fbkj->fbik', R, R)-np.eye(3)).max() < 2e-5 and m["frames"] == F and float(c["fps"]) == 30
    P, _ = s.fk(R, t); st = np.linalg.norm(np.diff(P, axis=0), axis=2).max(1); a = ang(R[1:], R[:-1]).max(); jn = ja = float("nan")
    if m["loop"]: jn = np.linalg.norm(P[0]-P[-1], axis=1).max()*1e3; ja = ang(R[0], R[-1]).max(); ok &= jn <= max(st.max()*1e3, 1)*1.05
    dr = []
    for k, side in (("l", "left"), ("r", "right")):
        q = m.get("planted", {}).get(side)
        if q: V = skin(R, t, np.arange(0, F, 3), PART("ball_"+k) if "PART" in globals() else None); lo = V[:, :, 2] < V[0, :, 2].min()+.02; keep = P[:, ix["foot_"+k]]; low = keep[:, 2] < keep[:, 2].min()+.004; idx = np.where(low[1:] & low[:-1])[0]; dr.append(np.linalg.norm(keep[idx+1]-keep[idx], axis=1).max()*1e3 if len(idx) else 0)
    low = min(skin(R, t, fs)[..., 2].min() for fs in np.array_split(np.arange(0, F, 5), 6))*1e3; H_ = [h["prop"]+"/"+h["bone"] for h in m.get("holds", [])]; miss = [h["prop"] for h in m.get("holds", []) if h["prop"] not in held.ALL]; ok &= not miss
    bad += not ok; print("%-13s %6.2f %5s %8.1f %8.2f %8s %8.1f %8.1f  %s%s" % (n, m["seconds"], m["loop"], jn, ja, "/".join("%.2f" % q for q in dr) or "-", low, a, ", ".join(H_), "" if ok else "   <-- LOOK"))
for n, a, b in (("sit_down", "idle", "sit"), ("get_on", "idle", "recline"), ("lie_down", "recline", "sleep")):
    c, A, B = L(n), L(a), L(b); PA = [s.fk(q["R"][i:i+1], q["t"][i:i+1])[0][0] for q, i in ((A, 0), (c, 0), (c, len(c["R"])-1), (B, 0))]; off = PA[1].mean(0)-PA[0].mean(0); print("%s: first picture = %s to %.3f deg, %.2f mm (after moving it by %s); last = first of %s to %.3f deg, %.2f mm" % (n, a, ang(c["R"][0], A["R"][0]).max(), np.linalg.norm(PA[1]-PA[0]-off, axis=1).max()*1e3, off.round(3).tolist(), b, ang(c["R"][-1], B["R"][0]).max(), np.linalg.norm(PA[2]-PA[3], axis=1).max()*1e3))
UP = [i for i, n in enumerate(s.names) if n.split("_")[0] not in ("root", "pelvis", "thigh", "calf", "foot", "ball")]      # shoulder and amphora are layers over idle: only the upper body counts there
for n, a, b in (("heave", "idle", "shoulder"), ("tip", "shoulder", "shoulder"), ("climb", "idle", "idle"), ("fill", "amphora", "amphora"), ("pour", "amphora", "amphora"), ("call", "lean", "lean"), ("peer", "lantern", "lantern")):
    c, A, B = L(n), L(a), L(b); print("%s: first picture = %s to %.3f deg, last = first of %s to %.3f deg (upper body)" % (n, a, ang(c["R"][0], A["R"][0])[UP].max(), b, ang(c["R"][-1], B["R"][0])[UP].max()))
want = "sit sit_down recline get_on sleep lie_down talk_a talk_b listen sweep table_work stir carry tally sit_read sit_write sit_eat recline_eat recline_talk sit_talk sit_sew knead wipe shoulder pick dress_hair lean tend lantern tread heave tip load climb winch fill amphora pour scoop lead fork feed grind cut clip rake hoe water scatter call stoop thumbs hip sit_drink sit_clap recline_drink serve play_lyre play_pipes light peer".split(); print("missing:", [q for q in want if q not in D] or "none", "| extra:", [q for q in D if q not in want], "| to look at:", bad)
