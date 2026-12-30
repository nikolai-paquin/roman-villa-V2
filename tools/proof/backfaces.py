"""Shows any surface seen from behind in magenta, and any gap in green."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=ROOT+'/sources/proof/room.blend'); sc=bpy.context.scene; gpu(sc,4); sc.cycles.use_denoising=False
for m in bpy.data.materials:
    m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; o=N('ShaderNodeOutputMaterial'); g=N('ShaderNodeNewGeometry'); a=N('ShaderNodeEmission'); b=N('ShaderNodeEmission'); x=N('ShaderNodeMixShader'); d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; d.inputs[1].default_value=(.3,.5,.81); s=N('ShaderNodeMath'); s.operation='MULTIPLY_ADD'; s.inputs[1].default_value=.25; s.inputs[2].default_value=.4; L=nt.links.new; L(g.outputs['Normal'],d.inputs[0]); L(d.outputs['Value'],s.inputs[0]); L(s.outputs[0],a.inputs[0]); b.inputs[0].default_value=(1,0,1,1); L(g.outputs['Backfacing'],x.inputs[0]); L(a.outputs[0],x.inputs[1]); L(b.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0])
for o in list(sc.collection.objects):
    if o.name.startswith('loose_'): bpy.data.objects.remove(o)
surroundings(); m=bpy.data.materials['context']; m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.1,.15,.5,1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,1,0,1)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; sc.render.resolution_x,sc.render.resolution_y=800,500; sc.view_settings.view_transform='Standard'; c.clip_start=.02
V=[((70.6,1.62,56.9),(80,2,55.6),86),((84.5,1.62,55),(74,2,57.5),86),((77.6,2.2,53),(77.6,0,56.2),80),((77.6,1.6,56.1),(78.6,8,55.4),100),((72.9,1.5,58.9),(72.5,.4,61.5),60),((66,1.6,55.2),(72,2,57),90),((86.9,1.62,58.6),(91.5,1.4,53.4),86),((92.2,1.6,53),(87,2,58),86),((93.9,1.62,47.2),(102,2.4,60),90),((104.6,1.62,64.8),(97,2.4,52),90),((99.2,1.6,60),(99,.3,55),90),((99.2,1.6,56),(99.6,6,50.2),90)]
for i,(p,t,f) in enumerate(V): co.location=bl(p); co.rotation_euler=(Vector(bl(t))-Vector(bl(p))).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(f); sc.render.filepath=f'/tmp/villa-bf_{i:02d}.png'; bpy.ops.render.render(write_still=True)
