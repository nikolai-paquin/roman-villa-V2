"""Base man: MPFB macro targets + hand-chosen face and body targets, game rig, fitted eyes/teeth/lashes. -> base.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
wipe(); sv = mpfb()
from bl_ext.user_default.mpfb.services import HumanService, TargetService
macro = TargetService.get_default_macro_info_dict()
macro.update(gender=1.0, age=0.72, muscle=0.56, weight=0.42, proportions=0.62, height=0.50)
macro["race"] = dict(asian=0.0, caucasian=1.0, african=0.0)
bm = HumanService.create_human(mask_helpers=False, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
bm.name = "Human"
T = {
 # skull and jaw: long oval, lean, firm but not square
 "head/head-oval": .45, "head/head-fat-decr": .28, "head/head-scale-depth-incr": .18, "head/head-age-incr": .20, "head/head-scale-vert-decr": .18,
 "forehead/forehead-nubian-incr": .15, "forehead/forehead-temple-decr": .12, "forehead/forehead-scale-vert-decr": .30,
 "eyebrows/eyebrows-trans-forward": .15, "eyebrows/eyebrows-angle-down": .10, "eyebrows/eyebrows-trans-up": .18,
 # aquiline Roman nose
 "nose/nose-hump-incr": .36, "nose/nose-scale-depth-incr": .08, "nose/nose-scale-vert-incr": .06, "nose/nose-point-down": .06, "nose/nose-width1-decr": .12, "nose/nose-width2-decr": .05,
 "nose/nose-greek-incr": .10, "nose/nose-nostrils-width-incr": .10, "nose/nose-volume-decr": .22, "nose/nose-point-width-decr": .1,
 # mouth: wide, calm, corners level
 "mouth/mouth-scale-horiz-incr": .20, "mouth/mouth-upperlip-volume-incr": .12, "mouth/mouth-lowerlip-volume-incr": .18, "mouth/mouth-cupidsbow-incr": .25,
 "mouth/mouth-laugh-lines-in": .35, "mouth/mouth-angles-up": .20, "mouth/mouth-philtrum-volume-incr": .15,
 "chin/chin-width-incr": .10, "chin/chin-prominent-incr": .16, "chin/chin-cleft-incr": .12, "chin/chin-bones-incr": .20, "chin/chin-height-decr": .15,
 "neck/neck-double-decr": .3, "neck/neck-scale-horiz-decr": .15, "neck/neck-scale-vert-incr": .15,
 "asym/asym-nose-1-l": .35, "asym/asym-mouth-1-r": .30, "asym/asym-brown-1-l": .35, "asym/asym-eye-3-r": .25, "asym/asym-jaw-1-l": .30, "asym/asym-ear-1-r": .4, "asym/asym-cheek-1-l": .3,
}
for s in "lr":
    T.update({f"cheek/{s}-cheek-bones-incr": .34, f"cheek/{s}-cheek-volume-decr": .34, f"cheek/{s}-cheek-inner-decr": .25,
              f"eyes/{s}-eye-bag-incr": .28, f"eyes/{s}-eye-eyefold-down": .15, f"eyes/{s}-eye-height2-incr": .28, f"eyes/{s}-eye-height1-incr": .12, f"eyes/{s}-eye-height3-incr": .15, f"eyes/{s}-eye-corner2-down": .10, f"eyes/{s}-eye-scale-incr": .95,
              f"ears/{s}-ear-scale-incr": .12, f"ears/{s}-ear-lobe-incr": .25, f"ears/{s}-ear-wing-incr": .10,
              f"hands/{s}-hand-fingers-diameter-incr": .12, f"arms/{s}-lowerarm-muscle-incr": .25, f"legs/{s}-lowerleg-muscle-incr": .2})
root = os.path.join(MPFB_DATA, "targets")
for k, v in T.items():
    p = os.path.join(root, k + ".target.gz")
    if not os.path.exists(p): raise SystemExit("missing target " + k)
    TargetService.load_target(bm, p, weight=v, name=k.split("/")[1])
TargetService.bake_targets(bm)
c = co(bm); body = c[:13380]
bpy.context.view_layer.objects.active = bm
print("HEIGHT", body[:, 2].min(), body[:, 2].max(), "verts", len(c))
# scale to 1.70 m standing height with the floor at zero (sandal soles are added later)
k = 1.70/(body[:, 2].max()-body[:, 2].min()); c = c*k; c[:, 2] -= c[:13380, 2].min(); set_co(bm.data, c); bm.data["k"] = k
print("scale", k)
rig = HumanService.add_builtin_rig(bm, "game_engine")
print("bones", len(rig.data.bones), [b.name for b in rig.data.bones])
for kind, f in (("Eyes", "eyes/high-poly/high-poly.mhclo"), ("Teeth", "teeth/teeth_base/teeth_base.mhclo"), ("Eyelashes", "eyelashes/eyelashes02/eyelashes02.mhclo"), ("Eyebrows", "eyebrows/eyebrow001/eyebrow001.mhclo"), ("Tongue", "tongue/tongue01/tongue01.mhclo")):
    o = HumanService.add_mhclo_asset(os.path.join(MH, f), bm, asset_type=kind, subdiv_levels=0, material_type="MAKESKIN")
    o.name = kind; print(kind, len(o.data.vertices), len(o.data.polygons), [round(x, 4) for x in co(o).min(0)], [round(x, 4) for x in co(o).max(0)], o.matrix_world.translation)
save("base.blend")
