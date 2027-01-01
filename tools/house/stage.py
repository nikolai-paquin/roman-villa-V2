"""The proof rooms' set-up, pointed at one zone of the house."""
import os, sys
HH=os.path.dirname(os.path.abspath(__file__)); Z=sys.argv[sys.argv.index('--')+1]; PR=HH+'/../proof'; sys.path.insert(0,PR); _f=__file__; __file__=PR+'/stage.py'
exec(compile(open(PR+'/stage.py').read().replace("'/sources/proof/shell.json'",f"'/sources/house/{Z}/shell.json'"),PR+'/stage.py','exec')); __file__=_f; OUT=ROOT+f'/sources/house/{Z}'
def fixed(models=False):
    """Stands in for the finished objects that sit in the room: real models for pictures, simple blocks for light."""
    from mathutils import Matrix
    for p in SH['heroProps']:
        if not p.get('model') or (p['model']=='plough' and not models): continue # a plough is open beams: as a block it would bake a black floor
        x,y,z=p['at']; w,h,d=p['size']; r=p.get('rotY') or 0; f=os.path.join(os.environ.get('PLAIN',''),p['model']+'.glb')
        if models and os.path.exists(f):
            was=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new=[o for o in bpy.data.objects if o not in was]
            for o in new:
                if o.parent is None: o.matrix_world=Matrix.Translation(bl((x,y,z)))@Matrix.Rotation(r,4,'Z')@o.matrix_world
        elif not standin(p):
            c,s=math.cos(r),math.sin(r); k_=.94; q=[(a*w/2*k_,b,e*d/2*k_) for b in (.01,h*.96) for a,e in ((-1,-1),(1,-1),(1,1),(-1,1))]; q=[bl((x+a*c+e*s,y+b,z-a*s+e*c)) for a,b,e in q]; me=bpy.data.meshes.new('fix'); me.from_pydata(q,[],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); m=bpy.data.materials.get('fixmat') or bpy.data.materials.new('fixmat'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.22,.15,.1,1); me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('fix',me))

HOLES={'net'}
_surface=surface
def surface(m,name,simple=False):
    """As in the proof rooms; what is drawn with holes also lets light and looks through them. In the light bake a net takes light from both sides and shades only as much as its yarn covers."""
    _surface(m,name,simple)
    if name not in HOLES or not os.path.exists(TEX+name+'_a.png'): return
    nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'); b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); uv=next(q for q in nt.nodes if q.type=='UVMAP'); a=N('ShaderNodeTexImage'); a.image=bpy.data.images.load(TEX+name+'_a.png',check_existing=True); a.image.colorspace_settings.name='Non-Color'; L(uv.outputs[0],a.inputs[0]); see=N('ShaderNodeBsdfTransparent'); mix=N('ShaderNodeMixShader'); two=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTranslucent'); two.inputs[0].default_value=.42
    if simple: tr.inputs[0].default_value=(.5,.42,.3,1)
    else: L(next(q for q in nt.nodes if q.type=='MIX').outputs[2],tr.inputs[0])
    L(b.outputs[0],two.inputs[1]); L(tr.outputs[0],two.inputs[2]); L(see.outputs[0],mix.inputs[1]); L(two.outputs[0],mix.inputs[2]); L(mix.outputs[0],out.inputs[0])
    if simple: # the baked surface itself counts as whole, so that its light is recorded; every ray that passes meets only the yarn
        lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMath'); mx.operation='MAXIMUM'; my=N('ShaderNodeMath'); my.operation='MAXIMUM'; mz=N('ShaderNodeMix'); mz.data_type='FLOAT'; L(lp.outputs['Is Shadow Ray'],mx.inputs[0]); L(lp.outputs['Is Diffuse Ray'],mx.inputs[1]); L(mx.outputs[0],my.inputs[0]); L(lp.outputs['Is Transmission Ray'],my.inputs[1]); L(my.outputs[0],mz.inputs[0]); mz.inputs[2].default_value=1.; L(a.outputs[0],mz.inputs[3]); L(mz.outputs[0],mix.inputs[0])
    else: L(a.outputs[0],mix.inputs[0])
# what each kind of tree looks like from far: crowns as (dx, middle, dz, half width, half height) in parts of its height, trunk radius, how thick the leaves stand
CROWN=dict(cypress=([(0,.53,0,.085,.47)],.02,5.),olive=([(.1,.66,.04,.3,.2),(-.17,.6,.12,.24,.18),(-.02,.74,-.18,.24,.17)],.045,2.4),fruit=([(0,.66,0,.36,.29)],.03,2.8),pine=([(0,.86,0,.3,.12),(.12,.8,.1,.2,.09)],.03,3.4),bay=([(0,.56,0,.3,.43)],.02,3.6))
def greens(seed=5):
    """Simple crowns and hedges of loose leaves. They are only here for their shade (and to judge pictures by); the page draws the real plants."""
    q=SH.get('leafy')
    if not q: return
    g=np.random.default_rng(seed); m=bpy.data.materials.new('leafstand'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.075,.11,.035,1); b.inputs['Roughness'].default_value=.6; t=nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(.14,.2,.04,1); x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=.35; nt.links.new(b.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],nt.nodes['Material Output'].inputs[0])
    w=bpy.data.materials.new('trunkstand'); w.use_nodes=True; w.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.1,.075,.05,1); P=[]
    def leaves(at,s): # small square leaves at turns of their own
        n=len(at); a=g.normal(size=(n,3)); a/=np.linalg.norm(a,axis=1,keepdims=True); c=np.cross(a,g.normal(size=(n,3))); c/=np.linalg.norm(c,axis=1,keepdims=True); s=(s*g.uniform(.7,1.3,n))[:,None]/2; P.append(np.stack([at-a*s-c*s,at+a*s-c*s,at+a*s+c*s,at-a*s+c*s],1))
    def solid(lo,hi,mat):
        c=[(x,y,z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]; me=bpy.data.meshes.new('stand'); me.from_pydata([bl(p) for p in c],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]); me.materials.append(mat); bpy.context.scene.collection.objects.link(bpy.data.objects.new('stand',me))
    for t_ in q['trees']:
        x0,y0,z0=t_['at']; h=t_['h']; L_,r,dense=CROWN[t_['kind']]; s=.05*h**.75; 
        for dx,my,dz,rx,ry in L_:
            n=int(dense*math.pi*(rx*h)**.5*(ry*h)**.5*(rx*h)/(s*s)*1.0/(rx*h)*max(rx,ry)*h); n=min(n,9000); v=g.normal(size=(n,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); v*=g.uniform(.3,1,n)[:,None]**.45; leaves(np.array([x0+dx*h,y0+my*h,z0+dz*h])+v*np.array([rx*h,ry*h,rx*h]),s)
        solid((x0-r*h/2,y0-.1,z0-r*h/2),(x0+r*h/2,y0+L_[0][1]*h,z0+r*h/2),w)
    for b_ in q['boxes']:
        x0,y0,z0=b_['at']; sx,sy,sz=b_['size']; k=b_['kind']; s=dict(hedge=.05,crop=.07,vine=.11)[k]; n=int(dict(hedge=5.,crop=1.3,vine=2.2)[k]*2*(sx*sz+sx*sy+sz*sy)/2/(s*s)); u=g.uniform(-.5,.5,(n,3))
        if k=='hedge': i=g.integers(0,3,n); u[np.arange(n),i]=np.sign(u[np.arange(n),i])*g.uniform(.4,.5,n); solid((x0-sx/2+.07,y0+.05,z0-sz/2+.07),(x0+sx/2-.07,y0+sy-.07,z0+sz/2-.07),m)
        u[:,1]+=.5
        if k=='vine': u[:,1]=.38+.62*u[:,1]
        leaves(np.array([x0,y0,z0])+u*np.array([sx,sy,sz]),s)
    if P:
        A=np.concatenate(P).reshape(-1,3); A=np.c_[A[:,0],-A[:,2],A[:,1]]; n=len(A)//4; me=bpy.data.meshes.new('leaves'); me.vertices.add(len(A)); me.vertices.foreach_set('co',A.astype(np.float32).ravel()); me.loops.add(len(A)); me.loops.foreach_set('vertex_index',np.arange(len(A),dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*4); me.materials.append(m); me.update(); me.validate(); bpy.context.scene.collection.objects.link(bpy.data.objects.new('leaves',me)); print('stand-ins:',len(q['trees']),'trees',len(q['boxes']),'boxes',n,'leaves')
