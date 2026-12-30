"""Test pictures. Run: Blender --background --python tools/house/preview.py -- <zone> <out folder> <step 0-7> [HX|HXN]x,z,yaw,pitch[,fov[,exposure[,height of the ground]]] ... (house metres; yaw 0 looks along +x, 90 along +z; lamps on with LIT=1)"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; O,st,V_=A[1],int(A[2]),A[3:]; bpy.ops.wm.open_mainfile(filepath=OUT+'/room.blend'); sc=bpy.context.scene; gpu(sc,int(os.environ.get('SPP','48')))
for m in bpy.data.materials: surface(m,m.name)
PL=json.load(open(OUT+'/place.json')) if os.path.exists(OUT+'/place.json') else {} # loose parts the zone wants shown where they belong
for o in list(sc.collection.objects):
    if o.name.startswith('loose_'):
        at=PL.get(o.name[6:].split('__')[0])
        if at: o.location=bl(at[:3]); o.rotation_euler=(0,0,at[3])
        else: bpy.data.objects.remove(o)
surroundings(); fixed(True); greens(); water(); s=SH['suns'][st]; cal=json.load(open(ROOT+'/sources/proof/bake/sun.json')); c=np.array(cal['times'][st]['sun']); m=max(c.max(),1e-6); sky(s,False,cal['scale']); lamp(s,m,tuple(c/m),.55)
for i,(x,y,z,al,*_) in enumerate(json.load(open(OUT+'/room.json'))['lamps']):
    if al or os.environ.get('LIT'): l=bpy.data.lights.new(f'lamp{i}','POINT'); l.energy=14; l.color=(1,.52,.2); l.shadow_soft_size=.02; o=bpy.data.objects.new(f'lamp{i}',l); o.location=bl((x-.02,y+.11,z)); sc.collection.objects.link(o)
sc.render.resolution_x,sc.render.resolution_y=[int(v) for v in os.environ.get('RES','1100x640').split('x')]; sc.view_settings.view_transform='AgX'; cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=.03
for i,v in enumerate(V_):
    x,z,yaw,pitch,*f=[float(q) for q in v.split(',')]; f=f or [68]; ev=f[1] if len(f)>1 else float(os.environ.get('EV','2.2')); cam.data.angle=math.radians(f[0]); a,b=math.radians(yaw),math.radians(pitch); d=Vector(bl((math.cos(a)*math.cos(b),math.sin(b),math.sin(a)*math.cos(b)))); cam.location=bl((64+x,1.62+(f[2] if len(f)>2 else 0),33.5+z)); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.view_settings.exposure=ev; sc.render.filepath=f'{O}/{Z}_{i}.png'; bpy.ops.render.render(write_still=True)
