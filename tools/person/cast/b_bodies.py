"""All bodies as MPFB makes them, in its own standing pose -> sources/person/cast/raw/<id>.npz (skin points, joint heads and tails, eye centres). Also writes the steward's own base skeleton once.
b_bodies.py [ids]"""
import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(D), D]
from common import *; import bodies; from skel import Skel
RAW = os.path.join(BASE, "cast", "raw"); os.makedirs(RAW, exist_ok=True)
def eyes(e):
    out = []
    for x in (1, -1): q = e[e[:, 0]*x > 0]; b = q[q[:, 1] > np.percentile(q[:, 1], 45)]; sol = np.linalg.lstsq(np.c_[2*b, np.ones(len(b))], (b**2).sum(1), rcond=None)[0]; out.append(np.r_[sol[:3], math.sqrt(sol[3]+sol[:3]@sol[:3])])
    return np.array(out)
def store(name, bm, arm, k): sk = Skel(arm); np.savez(os.path.join(RAW, name+".npz"), v=co(bm)[:13380], names=np.array(sk.names), rest=sk.rest, tail=sk.tail, eyes=eyes(co(bpy.data.objects["Eyes"])), k=k); return sk
load("base.blend"); mpfb(); bm = bpy.data.objects["Human"]; sk = store("steward", bm, bm.parent, bm.data["k"]); print("steward", len(sk.names), np.load(os.path.join(RAW, "steward.npz"))["eyes"].round(4).tolist())
for who in (argv() or bodies.BODY):
    macro, T = bodies.BODY[who]; wipe(); mpfb(); from bl_ext.user_default.mpfb.services import HumanService, TargetService
    m = TargetService.get_default_macro_info_dict(); m.update({k: v for k, v in macro.items()}); bm = HumanService.create_human(mask_helpers=False, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict=m); bm.name = "Human"; root = os.path.join(MPFB_DATA, "targets")
    for k, w in T.items():
        for kk in ([k] if not k.startswith("lr:") else [k[3:].replace("/", "/l-"), k[3:].replace("/", "/r-")]):
            p = os.path.join(root, kk+".target.gz")
            if not os.path.exists(p): raise SystemExit(who+": missing target "+kk)
            TargetService.load_target(bm, p, weight=w, name=kk.split("/")[1])
    TargetService.bake_targets(bm); c = co(bm); b = c[:13380]; k = 1.70/(b[:, 2].max()-b[:, 2].min()); c = c*k; c[:, 2] -= c[:13380, 2].min(); set_co(bm.data, c); bpy.context.view_layer.objects.active = bm; rig = HumanService.add_builtin_rig(bm, "game_engine")
    e = HumanService.add_mhclo_asset(os.path.join(MH, "eyes/high-poly/high-poly.mhclo"), bm, asset_type="Eyes", subdiv_levels=0, material_type="MAKESKIN"); e.name = "Eyes"; sk = store(who, bm, rig, k); z = np.load(os.path.join(RAW, who+".npz")); print("BODY", who, "eyes apart mm %.1f" % ((z["eyes"][0, 0]-z["eyes"][1, 0])*1000), "ball mm %.1f" % (z["eyes"][0, 3]*1000), "eye height %.3f" % z["eyes"][0, 2], "shoulder joints %.3f hips %.3f" % (sk.head("upperarm_l")[0]*2, sk.head("thigh_l")[0]*2), flush=True)
