import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anim import *; from PIL import Image, ImageDraw
name = sys.argv[1]; out = sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
s = S("skel.npz"); c = np.load(os.path.join(SRC, "clips", name+".npz")); R, t = c["R"], c["t"]; P, T = s.fk(R, t); fr = np.linspace(0, len(R), n, endpoint=False).astype(int)
im = Image.new("RGB", (230*n, 960), "white"); d = ImageDraw.Draw(im)
for k, f in enumerate(fr):
    for row, (ax, sg) in enumerate(((1, -1), (0, 1))):   # side view (facing right), front view
        pr = lambda p: (k*230+115+(sg*p[ax])*230*(1 if row == 0 else 1), 470+row*480-p[2]*255)
        d.line([(k*230, pr((0, 0, 0))[1]), (k*230+230, pr((0, 0, 0))[1])], fill=(180, 180, 180))
        for i, nme in enumerate(s.names):
            if nme.startswith("eye") or nme == "Root": continue
            a = P[f, i]; tail = R[f, i]@s.tail[i]+T[f, i]
            col = (200, 30, 30) if nme.endswith("_l") else (30, 60, 200) if nme.endswith("_r") else (40, 40, 40)
            d.line([pr(a), pr(tail)], fill=col, width=3 if row == 0 else 2)
im.save(out)
