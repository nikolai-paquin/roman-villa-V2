"""act.py <id> <out.jpg> WxH clip:second:azimuth:distance:camera height:look-at height:lens[:x of the look-at] ... : the finished person doing the clip, with the things held and stand-ins for what they work at (daylight).
FLAT=1 lights the cloth by its surface alone, as the villa does where a lifted arm turns a crushed fold round (else such spots look black).
Exports test_<id>.glb with those clips and hands the rest to b_act.py. Nothing in public/ is touched. PERSON_SRC and WHO are set here."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
who, out, size = sys.argv[1:4]; shots = [q.split(":") for q in sys.argv[4:]]; clips = list(dict.fromkeys(q[0] for q in shots)); os.environ.setdefault("WHO", "steward")
import subprocess, numpy as np; from sheet import *; HERE = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([os.path.join(HERE, "go.sh"), who, "export.py", who]+clips, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-900:]
d = {}; k = 0
for i, q in enumerate(shots):
    R, t, m = clip(q[0]); f = min(int(round(float(q[1])*FPS)), len(R)-1); P, _ = s.fk(R, t)
    for v, fc, c, _ in furniture(m)+carried(m, R[f], P[f], float(q[1])):
        fl = [list(map(int, a)) for a in (fc.tolist() if isinstance(fc, np.ndarray) else fc)]; d["v%d" % k] = np.asarray(v); d["f%d" % k] = np.concatenate([np.array(a) for a in fl]); d["l%d" % k] = np.array([len(a) for a in fl]); d["c%d" % k] = np.array(c, float); d["s%d" % k] = i; k += 1
p = os.path.join(TMP, "act_%s.npz" % who); np.savez(p, n=k, **d); r = subprocess.run([os.path.join(HERE, "go.sh"), who, "b_act.py", who, os.path.abspath(out), size, p]+sys.argv[4:], capture_output=True, text=True); os.remove(p); print("\n".join(l for l in (r.stdout+r.stderr).splitlines() if "SHEET" in l or "Error" in l or "line " in l)[-1500:])
