"""New rest pose: arms hanging, elbows soft, fingers curled. Everything later binds to this. -> rest.blend"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from skel import *
load("base.blend"); mpfb()
bm = bpy.data.objects["Human"]; arm = bm.parent; arm.name = arm.data.name = "Steward"
sk = Skel(arm); W = weights(bm, sk)
def d(a, b): v = sk.head(b)-sk.head(a); return v/np.linalg.norm(v)
D = {}
for s, x in (("l", 1), ("r", -1)):
    ua = d("upperarm_"+s, "lowerarm_"+s); fa = d("lowerarm_"+s, "hand_"+s)
    print(s, "upper", ua.round(2), "fore", fa.round(2))
    D["clavicle_"+s] = axang((0, 1, 0), 5*x)
    up = np.array([x*math.sin(math.radians(13)), .06, -math.cos(math.radians(13))])   # 13 deg out, a touch back
    Ru = align(ua, up); D["upperarm_"+s] = Ru
    fo = np.array([x*math.sin(math.radians(6)), -math.sin(math.radians(17)), -math.cos(math.radians(17))])
    Rf = align(Ru@fa, fo)@Ru; D["lowerarm_"+s] = Rf
    ha = Rf@d("hand_"+s, "middle_01_"+s); ho = np.array([x*.02, -.18, -1.0]); Rh = align(ha, ho)@Rf
    D["hand_"+s] = Rh
    # palm normal and curl axis from the knuckle line (index -> pinky)
    kn = Rh@d("index_01_"+s, "pinky_01_"+s); fd = Rh@d("middle_01_"+s, "middle_02_"+s)
    ax = -kn
    for f, c in dict(index=(9, 15, 8), middle=(14, 19, 11), ring=(18, 22, 12), pinky=(20, 22, 12)).items():
        # fan the fingers together a little, then curl towards the palm
        pal = np.cross(fd, ax)
        R0 = axang(pal, dict(index=-3, middle=0, ring=3.5, pinky=8)[f]*x)@Rh
        for i, a in enumerate(c):
            R0 = axang(ax, -a*x)@R0; D[f"{f}_0{i+1}_{s}"] = R0
    # thumb: swing it in beside the index finger, slight flexion
    th = Rh@d("thumb_01_"+s, "thumb_03_"+s); want = fd*.86+np.array([-x*.10, -.38, 0]); 
    R0 = axang(np.cross(th, want), 24)@Rh; D["thumb_01_"+s] = R0
    for i, a in ((2, 10), (3, 14)):
        R0 = axang(pal*x*-.75+ax*-x*.65, a)@R0; D[f"thumb_0{i}_{s}"] = R0
M = sk.fk(D)
v = co(bm); v2 = dqs(M, W, v)
# blend with LBS near the shoulder to avoid dual-quaternion bulge
SOLE = 0.009   # sandal sole thickness: he stands on it, the floor is z = 0
M = [np.array(Matrix.Translation((0, 0, SOLE)))@m for m in M]
v2 = v2+np.array([0, 0, SOLE]); set_co(bm.data, v2)
for o in ("Eyes", "Teeth", "Eyelashes", "Eyebrows", "Tongue"): set_co(bpy.data.objects[o].data, co(bpy.data.objects[o])+np.array([0, 0, SOLE]))
# armature: move bones
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
for b in arm.data.edit_bones:
    i = sk.ix[b.name]; m = Matrix((M[i]@sk.rest[i]).tolist()); L = (sk.tail[i]-sk.rest[i, :3, 3]); l = np.linalg.norm(L)
    b.use_connect = False
for b in arm.data.edit_bones:
    i = sk.ix[b.name]; m = Matrix((M[i]@sk.rest[i]).tolist()); l = np.linalg.norm(sk.tail[i]-sk.rest[i, :3, 3])
    b.matrix = m; b.length = l
# eye bones
eo = bpy.data.objects["Eyes"]; ec = co(eo)
hd = arm.data.edit_bones["head"]
for s, x in (("l", 1), ("r", -1)):
    e = ec[ec[:, 0]*x > 0]
    # sphere fit through the back half of the ball
    b0 = e[e[:, 1] > np.percentile(e[:, 1], 45)]; A = np.c_[2*b0, np.ones(len(b0))]; sol = np.linalg.lstsq(A, (b0**2).sum(1), rcond=None)[0]; cen = sol[:3]; rad = math.sqrt(sol[3]+cen@cen)
    print("eye", s, cen.round(4), "r", round(rad, 4))
    b = arm.data.edit_bones.new("eye_"+s); b.head = Vector(cen.tolist()); b.tail = b.head+Vector((0, -.03, 0)); b.roll = 0; b.parent = hd
bpy.ops.object.mode_set(mode='OBJECT')
for o in ("Eyes", "Teeth", "Eyelashes", "Eyebrows", "Tongue"):
    ob = bpy.data.objects[o]
    for m in list(ob.modifiers): ob.modifiers.remove(m)
save("rest.blend")
b = v2[:13380]; print("feet z", b[:, 2].min(), "top", b[:, 2].max(), "hands", [v2[W[:, sk.ix["hand_"+s]] > .5].mean(0).round(3) for s in "lr"])

sk = Skel(arm); W = weights(bm, sk)
np.savez(os.path.join(SRC, "skel.npz"), names=np.array(sk.names), par=np.array(sk.par), rest=sk.rest, tail=sk.tail, W=W[:13380].astype(np.float32), body=co(bm)[:13380],
         faces=np.array([list(p.vertices) for p in bm.data.polygons if len(p.vertices) == 4 and max(p.vertices) < 13380]))
f = co(bm)[:13380]
for s in "lr":
    m = W[:13380, [sk.ix["foot_"+s], sk.ix["ball_"+s]]].sum(1) > .5; g = f[m]; print("foot", s, g.min(0).round(3), g.max(0).round(3), "ankle", sk.head("foot_"+s).round(3), "ball", sk.head("ball_"+s).round(3))
