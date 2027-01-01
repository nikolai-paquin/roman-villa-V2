"""Shared set-up for test pictures and light baking: surfaces, surroundings, sun and sky."""
import bpy, json, math, os, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'../..'); TEX=ROOT+'/sources/proof/tex/'; SH=json.load(open(ROOT+'/sources/proof/shell.json'))
bl=lambda p:(p[0],-p[2],p[1])
def gpu(sc,samples):
    sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); 
    for d in pr.devices: d.use=d.type=='METAL'
    sc.cycles.device='GPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.max_bounces=10; sc.cycles.diffuse_bounces=8; sc.cycles.sample_clamp_indirect=6
METAL={'bronze'}
def surface(m,name,simple=False):
    m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; out=N('ShaderNodeOutputMaterial'); b=N('ShaderNodeBsdfPrincipled'); L(b.outputs[0],out.inputs[0]); uv=N('ShaderNodeUVMap'); uv.uv_map='UVMap'
    if not os.path.exists(TEX+name+'_c.png'): b.inputs['Base Color'].default_value=(.5,.5,.5,1); return
    c=N('ShaderNodeTexImage'); c.image=bpy.data.images.load(TEX+name+'_c.png',check_existing=True); L(uv.outputs[0],c.inputs[0]); col=N('ShaderNodeVertexColor'); col.layer_name='Color'; mix=N('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1; L(c.outputs[0],mix.inputs[6]); L(col.outputs[0],mix.inputs[7]); L(mix.outputs[2],b.inputs['Base Color'])
    if simple: b.inputs['Roughness'].default_value=.8; b.inputs['Specular IOR Level'].default_value=.2; return
    r=N('ShaderNodeTexImage'); r.image=bpy.data.images.load(TEX+name+'_orm.png',check_existing=True); r.image.colorspace_settings.name='Non-Color'; L(uv.outputs[0],r.inputs[0]); sp=N('ShaderNodeSeparateColor'); L(r.outputs[0],sp.inputs[0]); L(sp.outputs[1],b.inputs['Roughness'])
    if name in METAL: b.inputs['Metallic'].default_value=1
    n=N('ShaderNodeTexImage'); n.image=bpy.data.images.load(TEX+name+'_n.png',check_existing=True); n.image.colorspace_settings.name='Non-Color'; L(uv.outputs[0],n.inputs[0]); nm=N('ShaderNodeNormalMap'); nm.uv_map='UVMap'; L(n.outputs[0],nm.inputs[1]); L(nm.outputs[0],b.inputs['Normal'])
def flat_material(name='context'):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; c=nt.nodes.new('ShaderNodeVertexColor'); c.layer_name='Color'; nt.links.new(c.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9; return m
def surroundings():
    mat=flat_material(); 
    def add(name,d):
        P=np.array(d['p'],np.float32).reshape(-1,3); C=np.array(d['c'],np.float32).reshape(-1,3); I=np.array(d['i']).reshape(-1,3); me=bpy.data.meshes.new(name); me.from_pydata([bl(p) for p in P.tolist()],[],I.tolist()); c=me.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT'); c.data.foreach_set('color',np.c_[C,np.ones(len(C))].astype(np.float32).ravel()); me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
    add('ctx_walls',SH['context']); add('ctx_land',SH['land']); 
    for i,r in enumerate(SH['roofs']): add(f'ctx_roof{i}',r)
    # closed doors block light
    for d in SH['doors']:
        for l in d['leaves']:
            a=l['dir']+(l['swing']*1.75 if d['open'] else 0); hx,hz=l['hinge']; w,h=l['width'],d['height']; q=[(hx,0,hz),(hx+math.cos(a)*w,0,hz+math.sin(a)*w),(hx+math.cos(a)*w,h,hz+math.sin(a)*w),(hx,h,hz)]
            me=bpy.data.meshes.new('door'); me.from_pydata([bl(p) for p in q],[],[(0,1,2,3)]); m=bpy.data.materials.get('doorwood') or bpy.data.materials.new('doorwood'); m.diffuse_color=(.12,.07,.04,1); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.12,.07,.04,1); me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('door',me))
def sky(sun,disc=False,strength=1.):
    sc=bpy.context.scene; w=sc.world or bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputWorld'); b=nt.nodes.new('ShaderNodeBackground'); s=nt.nodes.new('ShaderNodeTexSky'); s.sky_type='MULTIPLE_SCATTERING'; s.sun_disc=disc; s.sun_elevation=math.radians(max(.3,sun['altitude'])); d=bl(sun['dir']); s.sun_rotation=math.atan2(d[0],d[1]); s.altitude=80; s.air_density=1; s.aerosol_density=1.6; s.ozone_density=1; b.inputs[1].default_value=strength; nt.links.new(s.outputs[0],b.inputs[0]); nt.links.new(b.outputs[0],o.inputs[0])
def lamp(sun,strength,color=(1,1,1),angle=.6):
    l=bpy.data.lights.get('sun') or bpy.data.lights.new('sun','SUN'); l.energy=strength; l.color=color; l.angle=math.radians(angle); o=bpy.data.objects.get('sun') or bpy.data.objects.new('sun',l)
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    from mathutils import Vector; o.rotation_euler=Vector(bl(sun['dir'])).to_track_quat('Z','Y').to_euler(); return o
def water():
    m=bpy.data.materials.new('water'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.02,.05,.05,1); b.inputs['Roughness'].default_value=.03
    for p in SH['patches']:
        if not p.get('water'): continue
        x,z,w,d=p['rect']; me=bpy.data.meshes.new('water'); me.from_pydata([bl(q) for q in ((x,-.08,z),(x,-.08,z+d),(x+w,-.08,z+d),(x+w,-.08,z))],[],[(0,1,2,3)]); me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('water',me))

# finished objects as simple shapes, for the light: about 700 triangles each, written by tools/objects/shade.sh
PALE=dict(mars=.6,muse=.6,marblelion=.6,plinth=.5,longplinth=.4,pedestal=.5,throne=.5,tusks=.62,obelisk=.35,gardenkrater=.6,bust=.6,krater=.5,sphinx=.3)
def standin(p):
    """One finished object where it stands. False if its shape is not known."""
    f=ROOT+'/sources/objects/shade.json'; g=globals(); S=g.get('SHADES')
    if S is None: S=g['SHADES']=json.load(open(f)) if os.path.exists(f) else {}
    q=S.get(p['model'])
    if not q: return False
    x,y,z=p['at']; r=p.get('rotY') or 0; c,s=math.cos(r),math.sin(r); P=q['p']; me=bpy.data.meshes.new('fix'); me.from_pydata([bl((x+P[i]*c+P[i+2]*s,y+P[i+1]*.99+.002,z-P[i]*s+P[i+2]*c)) for i in range(0,len(P),3)],[],[tuple(q['i'][i:i+3]) for i in range(0,len(q['i']),3)])
    v=PALE.get(p['model'],0); n='fix%g'%v; m=bpy.data.materials.get(n)
    if not m: m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(v,v*.95,v*.86,1) if v else (.22,.15,.1,1)
    me.materials.append(m); bpy.context.scene.collection.objects.link(bpy.data.objects.new('fix',me)); return True
