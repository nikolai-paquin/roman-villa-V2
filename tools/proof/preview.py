"""Path-traced test pictures of the room. Run: Blender --background --python tools/proof/preview.py -- hour view [view...]"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; hour=float(A[0]); bpy.ops.wm.open_mainfile(filepath=ROOT+'/sources/proof/room.blend'); sc=bpy.context.scene; gpu(sc,96)
for m in bpy.data.materials: surface(m,m.name)
for o in list(sc.collection.objects):
    if o.name.startswith('loose_'): o.location=(82+7*0,-(53.2),0) if 'crate' in o.name else (81,-53.4,0) if 'stool' in o.name else (-100,-100,-50)
surroundings(); water(); s=min(range(len(SH['hours'])),key=lambda i:abs(SH['hours'][i]-hour)); sun=SH['suns'][s]; sky(sun,strength=.09); lamp(sun,4.2,(1,.93,.82))
VIEWS={'atrium':((70.6,1.62,56.9),(80,2.5,55.6),68),'corner':((79.5,1.62,58.8),(70,2.2,51.4),60),'ceiling':((73.5,1.62,58.6),(79,7.4,54.5),68),'table':((79.9,1.5,57.6),(82.4,.5,55.9),45),'chest':((72.0,1.45,54.2),(70.1,.4,52.3),45),'column':((94.4,1.6,60.6),(96.0,1.3,58.6),50),'garden':((93.9,1.62,47.2),(102,2.4,60),72),'eave':((94.6,1.6,57.6),(102.7,5,55),55),'study':((86.9,1.62,58.6),(91.5,1.4,53.4),68),'floor':((74.2,1.1,59.6),(75.5,0,58.0),50),'roofhole':((77.6,1.6,56.1),(78.6,8,55.2),50)}
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x,sc.render.resolution_y=1200,750; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
for v in A[1:]:
    p,t,f=VIEWS[v]; co.location=bl(p); co.rotation_euler=(Vector(bl(t))-Vector(bl(p))).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(f+18); c.clip_start=.02; sc.view_settings.exposure=4.6 if v in('atrium','corner','ceiling','table','chest','floor','study','roofhole') else 1.0; sc.render.filepath=f'/tmp/villa-p_{v}.png'; bpy.ops.render.render(write_still=True); print('done',v)
