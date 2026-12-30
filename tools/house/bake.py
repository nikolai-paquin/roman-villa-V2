"""Bakes a zone's light. Run: Blender --background --python tools/house/bake.py -- <zone> <samples> <step,step,...>   steps 0-7 = times of day, night, lamps"""
import sys, os, time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
A=sys.argv[sys.argv.index('--')+1:]; SPP=int(A[1]); STEPS=A[2].split(','); BK=OUT+'/bake'; os.makedirs(BK,exist_ok=True); S_=int(open(OUT+'/lightsize').read()) if os.path.exists(OUT+'/lightsize') else 1024
bpy.ops.wm.open_mainfile(filepath=OUT+'/room.blend'); sc=bpy.context.scene; gpu(sc,SPP); sc.cycles.use_denoising=False; sc.cycles.use_adaptive_sampling=False
for m in bpy.data.materials: surface(m,m.name,True)
for o in list(sc.collection.objects):
    if o.name.startswith('loose_'): bpy.data.objects.remove(o)
L=[o for o in sc.collection.objects]; bpy.ops.object.select_all(action='DESELECT')
for o in L: o.select_set(True)
bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); R=L[0]; R.data.uv_layers['Light'].active=True; surroundings(); fixed(); greens()
im=bpy.data.images.new('lm',S_,S_,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'
for s in R.material_slots:
    nt=s.material.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im
    for q in nt.nodes: q.select=False
    t.select=True; nt.nodes.active=t
def bake(direct,indirect):
    bpy.ops.object.select_all(action='DESELECT'); R.select_set(True); bpy.context.view_layer.objects.active=R; b=sc.render.bake; b.use_pass_direct=direct; b.use_pass_indirect=indirect; b.use_pass_color=False; b.margin=2; b.margin_type='EXTEND'
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={x for x,y in (('DIRECT',direct),('INDIRECT',indirect)) if y},margin=2,use_clear=True); a=np.empty(S_*S_*4,np.float32); im.pixels.foreach_get(a); return a.reshape(S_,S_,4)[...,:3]*math.pi # as irradiance
def off():
    o=bpy.data.objects.get('sun')
    if o: o.hide_render=True
def dark(): sc.world.node_tree.nodes['Background'].inputs[1].default_value=0
def lit(which):
    """Light of the lamps that burn all day (1) or only in the evening (0)."""
    off(); sky(SH['suns'][0]); dark(); made=[]
    for i,(x,y,z,al,*_) in enumerate(json.load(open(OUT+'/room.json'))['lamps']):
        if (al>0)!=bool(which): continue   # al: 0 = evenings only, 1 = all day, a fraction = all day but that much weaker
        l=bpy.data.lights.new(f'lamp{i}','POINT'); l.energy=14*(al or 1); l.color=(1,.52,.2); l.shadow_soft_size=.02; o=bpy.data.objects.new(f'lamp{i}',l); o.location=bl((x-.02,y+.11,z)); sc.collection.objects.link(o); made.append(o)
    a=bake(True,True) if made else np.zeros((S_,S_,3),np.float32)
    for o in made: bpy.data.objects.remove(o)
    return a
save=lambda n,a:np.save(f'{BK}/{n}.npy',a.astype(np.float16)); cal=json.load(open(ROOT+'/sources/proof/bake/sun.json')); t0=time.time()
al=BK+'/always.npy'; 
if os.environ.get('FRESH') or not os.path.exists(al) or os.path.getmtime(al)<os.path.getmtime(OUT+'/room.blend'): save('always',lit(1))
always=np.load(al).astype(np.float32)
for st in STEPS:
    if st=='lamps': save('lamps',lit(0))
    elif st=='night':
        off(); sky(SH['suns'][0]); nt=sc.world.node_tree; bg=nt.nodes['Background']; [nt.links.remove(l) for l in list(bg.inputs[0].links)]; bg.inputs[0].default_value=(.45,.62,1,1); bg.inputs[1].default_value=.012; save('night',always+bake(True,True))
    else:
        i=int(st); s=SH['suns'][i]; c=np.array(cal['times'][i]['sun']); m=max(c.max(),1e-6); off(); sky(s,False,cal['scale']); a=bake(True,True); dark(); lamp(s,m,tuple(c/m),.55).hide_render=False; save(f't{i}',always+a+bake(False,True))
    print('baked',Z,st,f'{time.time()-t0:.0f}s',flush=True)
def unlit():
    """Share of each surface whose baked light at t3 is exactly 0. Outdoor walls should be near 0 %; a high share means that something hidden shares a light chart with it, or covers it."""
    T=np.load(BK+'/t3.npy').astype(np.float32).sum(-1); me=R.data; n=len(me.polygons); ar=np.empty(n,np.float32); mi=np.empty(n,np.int32); st=np.empty(n,np.int32); ct=np.empty(n,np.int32); uv=np.empty(len(me.loops)*2,np.float32)
    me.polygons.foreach_get('area',ar); me.polygons.foreach_get('material_index',mi); me.polygons.foreach_get('loop_start',st); me.polygons.foreach_get('loop_total',ct); me.uv_layers['Light'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    sp=np.maximum.reduceat(uv,st)-np.minimum.reduceat(uv,st); pt=sp.max(1)<1e-6; N_=[m.name for m in me.materials]; g=np.random.default_rng(1); z=np.zeros(n); K_=24
    for _ in range(K_): # places spread over each face, not only its middle: a floor may be a single face
        w=g.exponential(size=len(uv)); c=np.add.reduceat(uv*w[:,None],st)/np.add.reduceat(w,st)[:,None]; px=np.clip((c*S_).astype(int),0,S_-1); z+=(T[px[:,1],px[:,0]]==0)/K_
    def by(q): # per surface: the dark share and the area, worst first
        L=[((ar*z)[q&(mi==i)].sum(),ar[q&(mi==i)].sum(),m) for i,m in enumerate(N_)]; return ', '.join(f'{m} {d/a:.0%} of {a:.1f}' for d,a,m in sorted(L,reverse=True) if d>.05) or 'none'
    q=~pt; print(f'baked {Z} check at t3: {(ar*z)[q].sum()/ar[q].sum():.1%} of {ar[q].sum():.0f} m2 has light exactly 0: {by(q)}',flush=True)
    print(f'baked {Z} check: faces with no light area of their own (hidden wall backing; anything else here would be black in the page): {by(pt)}',flush=True)
if os.path.exists(BK+'/t3.npy'): unlit()
