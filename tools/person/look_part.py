"""look_part.py tag parts(,) x,y,z az,az dist light  -> renders/look_<tag>_<az>.jpg"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene import *
a = argv(); wipe(); [build(n) for n in a[1].split(",")]; setup_render(1000, 750, 96, a[5] if len(a) > 5 else "soft"); t = tuple(float(x) for x in a[2].split(","))
for v in a[3].split(","): shot("look_%s_%s.jpg" % (a[0], v), t, float(v), float(a[4]), t[2]+float(a[4])*.35, 50, 1000, 750)
