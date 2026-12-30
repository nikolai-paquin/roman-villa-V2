"""clips.py tunic|dress [clip ...]: writes clips_<fam>.glb (raw) with every clip that has cloth tracks. Then: node tools/person/cast/pack_cast.mjs clips_<fam>; python3 people.py"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from expo import *
fam = sys.argv[1]; z = np.load(os.path.join(FAMDIR, fam+"_bones.npz")); have = [n[:-2] for n in z.files if n.endswith("_R")]; first = ["idle", "walk", "turn_left", "turn_right"]; write_clips(fam, sys.argv[2:] or [n for n in first if n in have]+sorted(n for n in have if n not in first))
