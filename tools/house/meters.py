"""Bakes the light meters for the whole house and its farmyard: how bright it is at knee, chest, eye and lintel height every 75 cm, at each time of day.
Run: node tools/house/export-shell.ts all && Blender --background --python tools/house/meters.py -- all <samples>   then: python3 tools/house/meters.py pack"""
import os, sys, json, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/../..'; O=R+'/sources/house/all/'; G=dict(x=30.1,y=.2,z=34.,nx=108,ny=4,nz=60,sx=.75,sy=.8,sz=.75); PW,PH=512,320; N=G['nx']*G['ny']*G['nz']; ORDER=[f't{i}' for i in range(8)]+['night','lamps']; DIRS=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
if 'pack' in sys.argv:
    from scipy import ndimage as nd
    shape=(G['ny'],G['nz'],G['nx']); bad=np.fromfile(O+'bad.u8',np.uint8).reshape(shape)>0; room=np.fromfile(O+'room.i16',np.int16).reshape(shape); total=sum(np.load(O+n+'.npy').astype(np.float32).reshape(-1,3)[:N*6].reshape(shape+(6,3)).mean((3,4))*k for n,k in (('always',1),('lamps',1),('t2',.5),('t5',.5)))
    # a reading buried in furniture or behind a pillar is far darker than its neighbours in the same room: use a neighbour's instead
    around=[]
    for dz in (-1,0,1):
        for dx in (-1,0,1):
            if dz or dx: r=lambda q:np.roll(q,(dz,dx),(1,2)); around.append(np.where((r(room)==room)&~r(bad),r(total),np.nan))
    import warnings; warnings.simplefilter('ignore'); mid=np.nanmedian(np.stack(around),0); buried=~bad&(total<.22*np.nan_to_num(mid)); print('buried readings replaced:',int(buried.sum())); bad=bad|buried
    near=nd.distance_transform_edt(bad,sampling=(2.4,G['sz'],G['sx']),return_distances=False,return_indices=True); out=np.zeros((10,3)+shape+(4,),np.float32); always=np.load(O+'always.npy').astype(np.float32)
    hot=0
    for i,s in enumerate(ORDER):
        a=np.load(O+s+'.npy').astype(np.float32)+(0 if s=='lamps' else always); a=a.reshape(-1,3)[:N*6].reshape(shape+(6,3)); a=a[near[0],near[1],near[2]]
        # a reading taken a hand's breadth from a flame is far brighter than anyone standing there would look: no more than four times its neighbours
        for _ in range(3):
            m=a.mean((3,4)); med=np.nan_to_num(np.nanmedian(np.stack([np.where((np.roll(room,q,(1,2))==room)&~np.roll(bad,q,(1,2)),np.roll(m,q,(1,2)),np.nan) for q in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1))]),0),nan=np.inf); k=np.minimum(1,4*med/np.maximum(m,1e-9)); hot+=int(((k<.999)&~bad).sum()) if _==0 else 0; a=a*k[...,None,None]
        # neighbours in the same room agree; walls are never averaged across
        t=a.copy(); w=np.ones(shape,np.float32)
        for ax in (1,2):
            for d in (1,-1):
                same=(np.roll(room,d,ax)==room)&~np.roll(bad,d,ax)&~bad; t+=np.roll(a,d,ax)*(.35*same)[...,None,None]; w+=.35*same
        a=t/w[...,None,None]
        for c in range(3): f=a[...,c]; out[i,c,...,0]=f.mean(-1); out[i,c,...,1]=(f[...,0]-f[...,1])/2; out[i,c,...,2]=(f[...,2]-f[...,3])/2; out[i,c,...,3]=(f[...,4]-f[...,5])/2
    # kept small: how bright as a half float, and which way it leans (three sides, never more than 3 times the brightness) as whole numbers from -127 to 127
    lean=np.clip(np.rint(out[...,1:]/np.maximum(out[...,:1],1e-9)*127/3),-127,127).astype(np.int8); open(R+'/public/house/meters.bin','wb').write(out[...,0].astype(np.float16).tobytes()+lean.tobytes()); json.dump(dict(G,packed=1),open(R+'/public/house/meters.json','w')); print('too bright, eased:',hot); print('light meters',out.shape,f'{out.size*2/1048576:.1f} MB',[round(float(out[i,1,...,0].mean()),4) for i in range(10)]); sys.exit()
import time; sys.path.insert(0,H); from stage import *; from mathutils import Vector
SPP=int(sys.argv[-1]); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; gpu(sc,SPP); sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False; 
# finished rooms as they are; plain blocks, toned down to the depth of painted walls, for those not made yet
rest=dict(p=[],c=[],i=[]); fine=set()
for z,d in SH['parts'].items():
    f=R+('/sources/proof/room.blend' if z=='main' else f'/sources/house/{z}/room.blend')
    if z!='rest' and os.path.exists(f):
        fine.add(z)
        with bpy.data.libraries.load(f) as (src,dst): dst.objects=[n for n in src.objects if not n.startswith('loose_')]
        for o in dst.objects:
            if o and o.type=='MESH': o.name='fine_'+o.name; sc.collection.objects.link(o)
        continue
    b=len(rest['p'])//3; rest['p']+=d['p']; rest['c']+=[v*(1 if z=='rest' else .5) for v in d['c']]; rest['i']+=[i+b for i in d['i']]
for m in list(bpy.data.materials): surface(m,m.name.split('.')[0],True)
SH['context']=rest; surroundings(); mat=bpy.data.materials['context']; print('finished:',' '.join(sorted(fine)))
for p in SH['blocks']:
    if p['zone'] in fine and not p.get('model'): continue
    x,y,z=p['at']; w,h,d=p['size']; r=p.get('rotY') or 0; c,s=math.cos(r),math.sin(r); q=[bl((x+a*c+e*s,y+b,z-a*s+e*c)) for a,b,e in [(i*w/2,j*h,k*d/2) for j in (0,1) for i,k in ((-1,-1),(1,-1),(1,1),(-1,1))]]; me=bpy.data.meshes.new('block'); me.from_pydata(q,[],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); v=p['color'].lstrip('#'); rgb=[(int(v[i:i+2],16)/255)**2.2 for i in (0,2,4)]; a=me.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT'); a.data.foreach_set('color',np.tile(rgb+[1],8).astype(np.float32)); me.materials.append(mat); sc.collection.objects.link(bpy.data.objects.new('block',me))
vs=[];fs=[];uvs=[];n=0;E=.012; bad=np.zeros(N,np.uint8)
dg=bpy.context.evaluated_depsgraph_get(); dg.update(); i=0
for iy in range(G['ny']):
    for iz in range(G['nz']):
        for ix in range(G['nx']):
            c=(G['x']+ix*G['sx'],G['y']+iy*G['sy'],G['z']+iz*G['sz']); back=0
            for d in DIRS:
                a=(0,1,0) if abs(d[1])<.5 else (1,0,0); u=Vector(a).cross(Vector(d)); v=Vector(d).cross(u); o=Vector(c)+Vector(d)*E; b=len(vs); q=[o-u*E-v*E,o+u*E-v*E,o+u*E+v*E,o-u*E+v*E]
                if (q[1]-q[0]).cross(q[2]-q[0]).dot(Vector(d))<0: q=q[::-1]
                vs+=[bl(p) for p in q]; fs.append((b,b+1,b+2,b+3)); X_,Y_=n%PW,n//PW; uvs+=[X_/PW,Y_/PH,(X_+1)/PW,Y_/PH,(X_+1)/PW,(Y_+1)/PH,X_/PW,(Y_+1)/PH]; n+=1
                D_=Vector(bl(d)); h,_,nr,_,ob,_=sc.ray_cast(dg,Vector(bl(c)),D_); back+=bool(h and nr.dot(D_)>0 and ob.name.startswith(('ctx_walls','fine_')))
            bad[i]=back>=2; i+=1
bad.tofile(O+'bad.u8'); print('meters',i,'inside walls',int(bad.sum()))
me=bpy.data.meshes.new('meter'); me.from_pydata(vs,[],fs); ul=me.uv_layers.new(name='Light'); ul.data.foreach_set('uv',np.array(uvs,np.float32)); mt=bpy.data.materials.new('meter'); mt.use_nodes=True; me.materials.append(mt); mo=bpy.data.objects.new('meter',me); sc.collection.objects.link(mo)
for a in ('diffuse','glossy','transmission','volume_scatter','shadow'): setattr(mo,'visible_'+a,False)
im=bpy.data.images.new('lm',PW,PH,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; t=mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; mt.node_tree.nodes.active=t; bpy.context.view_layer.objects.active=mo; mo.select_set(True)
def bake(direct,indirect):
    b=sc.render.bake; b.use_pass_direct=direct; b.use_pass_indirect=indirect; b.use_pass_color=False; b.margin=0; bpy.ops.object.bake(type='DIFFUSE',pass_filter={x for x,y in (('DIRECT',direct),('INDIRECT',indirect)) if y},margin=0,use_clear=True); a=np.empty(PW*PH*4,np.float32); im.pixels.foreach_get(a); return a.reshape(PH,PW,4)[...,:3]*math.pi
def off():
    o=bpy.data.objects.get('sun')
    if o: o.hide_render=True
def dark(): sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
L=[]; import glob
for f in glob.glob(R+'/sources/house/*/room.json'): L+=json.load(open(f))['lamps']
L+=[(x+.08,1.408,z,0) for x,z in json.load(open(R+'/public/proof/room/room.json'))['lamps']]; print('lamps',len(L))
def lit(which):
    off(); sky(SH['suns'][0]); dark(); made=[]
    for i,(x,y,z,al,*_) in enumerate(L):
        if (al>0)!=bool(which): continue
        l=bpy.data.lights.new(f'lamp{i}','POINT'); l.energy=14*(al or 1); l.color=(1,.52,.2); l.shadow_soft_size=.02; o=bpy.data.objects.new(f'lamp{i}',l); o.location=bl((x-.02,y+.11,z)); sc.collection.objects.link(o); made.append(o)
    a=bake(True,True)
    for o in made: bpy.data.objects.remove(o)
    return a
save=lambda n,a:np.save(O+n+'.npy',a.astype(np.float16)); cal=json.load(open(R+'/sources/proof/bake/sun.json')); t0=time.time(); save('always',lit(1)); save('lamps',lit(0))
off(); sky(SH['suns'][0]); nt=sc.world.node_tree; bg=nt.nodes['Background']; [nt.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value=(.45,.62,1,1); bg.inputs[1].default_value=.012; save('night',bake(True,True))
for i,s in enumerate(SH['suns']): c=np.array(cal['times'][i]['sun']); m=max(c.max(),1e-6); off(); sky(s,False,cal['scale']); a=bake(True,True); dark(); lamp(s,m,tuple(c/m),.55).hide_render=False; save(f't{i}',a+bake(False,True))
print('baked',f'{time.time()-t0:.0f}s')
