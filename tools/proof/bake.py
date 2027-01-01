"""Bakes bounced light. Run: Blender --background --python tools/proof/bake.py -- samples step[,step] ; steps: 0-7 = times of day, night, lamps"""
import sys, os, time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; SPP=int(A[0]); STEPS=A[1].split(','); WHAT=os.environ.get('ONLY','ABP'); OUT=ROOT+'/sources/proof/bake'; os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=ROOT+'/sources/proof/room.blend'); sc=bpy.context.scene; gpu(sc,SPP); sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False
for m in bpy.data.materials: surface(m,m.name,True)
for o in list(sc.collection.objects):
    if o.name.startswith('loose_'): bpy.data.objects.remove(o)
surroundings()
for p in SH['heroProps']:
    if p.get('model'): standin(p)
def join(at):
    L=[o for o in sc.collection.objects if o.name.startswith(at+'_')]; bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); L[0].data.uv_layers['Light'].active=True; return L[0]
S_=int(os.environ.get('LM','2048')); T={}
for at in 'AB': im=bpy.data.images.new('lm_'+at,S_,S_,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; T[at]=(join(at),im)
# light meters: six small faces at every point of a grid, one texel each
G=dict(x=64.6,y=.2,z=46.2,nx=55,ny=11,nz=27,sx=.75,sy=.75,sz=.74); PW,PH=512,256; E=.012; vs=[];fs=[];uvs=[]
DIRS=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; n=0
for iy in range(G['ny']):
    for iz in range(G['nz']):
        for ix in range(G['nx']):
            c=(G['x']+ix*G['sx'],G['y']+iy*G['sy'],G['z']+iz*G['sz'])
            for d in DIRS:
                a=(0,1,0) if abs(d[1])<.5 else (1,0,0); u=Vector(a).cross(Vector(d)); v=Vector(d).cross(u); o=Vector(c)+Vector(d)*E; b=len(vs); q=[o-u*E-v*E,o+u*E-v*E,o+u*E+v*E,o-u*E+v*E]
                if (q[1]-q[0]).cross(q[2]-q[0]).dot(Vector(d))<0: q=q[::-1]
                vs+=[bl(p) for p in q]; fs.append((b,b+1,b+2,b+3)); X_,Y_=n%PW,n//PW; uvs+=[X_/PW,Y_/PH,(X_+1)/PW,Y_/PH,(X_+1)/PW,(Y_+1)/PH,X_/PW,(Y_+1)/PH]; n+=1
me=bpy.data.meshes.new('meter'); me.from_pydata(vs,[],fs); ul=me.uv_layers.new(name='Light'); ul.data.foreach_set('uv',np.array(uvs,np.float32)); mt=bpy.data.materials.new('meter'); mt.use_nodes=True; me.materials.append(mt); mo=bpy.data.objects.new('meter',me); sc.collection.objects.link(mo); mi=bpy.data.images.new('lm_meter',PW,PH,alpha=True,float_buffer=True); mi.colorspace_settings.name='Non-Color'
for a in ('diffuse','glossy','transmission','volume_scatter','shadow'): setattr(mo,'visible_'+a,False)
T['P']=(mo,mi)
# which meters sit inside a wall
dg=bpy.context.evaluated_depsgraph_get(); mo.hide_set(True); mo.hide_viewport=True; dg.update(); bad=np.zeros(G['nx']*G['ny']*G['nz'],np.uint8); i=0
for iy in range(G['ny']):
    for iz in range(G['nz']):
        for ix in range(G['nx']):
            c=Vector(bl((G['x']+ix*G['sx'],G['y']+iy*G['sy'],G['z']+iz*G['sz']))); back=0
            for d in DIRS:
                D_=Vector(bl(d)); h,loc,nr,_,ob,_=sc.ray_cast(dg,c,D_)
                if h and nr.dot(D_)>0 and not ob.name.startswith(('ctx_roof','ctx_land')): back+=1
            bad[i]=back>=2; i+=1
mo.hide_viewport=False; mo.hide_set(False); print('meters',i,'inside walls',int(bad.sum())); bad.tofile(OUT+'/probe_bad.u8'); json.dump(dict(G,pw=PW,ph=PH),open(OUT+'/probe.json','w'))
def bake(at,direct,indirect):
    o,im=T[at]; 
    for s in o.material_slots:
        nt=s.material.node_tree; t=nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); t.name='BAKE'; t.image=im
        for q in nt.nodes: q.select=False
        t.select=True; nt.nodes.active=t
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; b=sc.render.bake; b.use_pass_direct=direct; b.use_pass_indirect=indirect; b.use_pass_color=False; b.margin=0 if at=='P' else 2; b.margin_type='EXTEND'; b.use_clear=True
    t0=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter={x for x,y in (('DIRECT',direct),('INDIRECT',indirect)) if y},margin=b.margin,use_clear=True); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); print(f'   {at} {time.time()-t0:.1f}s',flush=True); return a.reshape(h,w,4)[...,:3]*math.pi # as irradiance
def hidden(on):
    for o in sc.collection.objects:
        if o.name not in ('field','meter') and o.type=='MESH' : o.hide_render=on
# a test card in open air reads the true strength of sun and sky
fm=bpy.data.meshes.new('field'); fm.from_pydata([(0,0,0),(1,0,0),(1,1,0),(0,1,0)],[],[(0,1,2,3)]); fu=fm.uv_layers.new(name='Light'); fu.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],np.float32)); fmt=bpy.data.materials.new('field'); fmt.use_nodes=True; fm.materials.append(fmt); fo=bpy.data.objects.new('field',fm); sc.collection.objects.link(fo); fi=bpy.data.images.new('lm_field',16,16,alpha=True,float_buffer=True); fi.colorspace_settings.name='Non-Color'; T['F']=(fo,fi)
def card(sun,towards):
    fo.location=(0,0,900); fo.rotation_euler=Vector(bl(sun['dir'])).to_track_quat('Z','Y').to_euler() if towards else (0,0,0); return bake('F',True,False).mean((0,1))
def off(): 
    o=bpy.data.objects.get('sun'); 
    if o: o.hide_render=True
CAL=OUT+'/sun.json'
def calibrate():
    if os.path.exists(CAL) and os.environ.get('RECAL') is None: return json.load(open(CAL))
    sc.cycles.samples=4096; hidden(True); fo.hide_render=False; off(); R=[]
    for s in SH['suns']:
        sky(s,False); a=card(s,True); h=card(s,False); sky(s,True); b=card(s,True); R.append(dict(sun=(b-a).tolist(),sky=h.tolist()))
    k=4.6/max(np.dot(r['sun'],(.2126,.7152,.0722)) for r in R); hidden(False); sc.cycles.samples=SPP
    out=dict(scale=float(k),times=[dict(hour=h,altitude=s['altitude'],sun=(np.array(r['sun'])*k).tolist(),sky=(np.array(r['sky'])*k).tolist()) for h,s,r in zip(SH['hours'],SH['suns'],R)]); json.dump(out,open(CAL,'w'),indent=1); return out
cal=calibrate(); fo.hide_render=True
for t in cal['times']: print(t['hour'],'sun',np.round(t['sun'],2),'sky',np.round(t['sky'],2))
def dark(): sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
def save(name,at,a): np.save(f'{OUT}/{name}_{at}.npy',a.astype(np.float16))
for st in STEPS:
    if st=='': continue
    t0=time.time()
    if st=='lamps':
        off(); sky(SH['suns'][0]); dark()
        for i,(x,z) in enumerate(json.load(open(ROOT+'/sources/proof/room.json'))['lamps']):
            l=bpy.data.lights.new(f'lamp{i}','POINT'); l.energy=14; l.color=(1,.52,.2); l.shadow_soft_size=.02; o=bpy.data.objects.new(f'lamp{i}',l); o.location=bl((x+.06,1.52,z)); sc.collection.objects.link(o)
        for at in WHAT: save('lamps',at,bake(at,True,True))
        for o in [o for o in sc.collection.objects if o.name.startswith('lamp')]: bpy.data.objects.remove(o)
    elif st=='night':
        off(); sky(SH['suns'][0]); w=sc.world; nt=w.node_tree; bg=nt.nodes['Background']; [nt.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value=(.45,.62,1,1); bg.inputs[1].default_value=.012
        for at in WHAT: save('night',at,bake(at,True,True))
    else:
        i=int(st); s=SH['suns'][i]; c=np.array(cal['times'][i]['sun']); m=max(c.max(),1e-6); off(); sky(s,False,cal['scale']); a={at:bake(at,True,True) for at in WHAT}; dark(); o=lamp(s,m,tuple(c/m),.55); o.hide_render=False
        for at in WHAT: save(f't{i}',at,a[at]+bake(at,False,True))
    print('baked',st,f'{time.time()-t0:.0f}s',flush=True)
