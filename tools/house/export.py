"""Writes the finished room as plain arrays for packing. Run: Blender --background --python tools/house/export.py -- <zone>"""
import bpy, json, os, numpy as np
import sys; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'); Z=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=f'{R}/sources/house/{Z}/room.blend'); O=f'{R}/sources/house/{Z}/pack/'; os.makedirs(O,exist_ok=True); J=[]; blob=[]; off=0
for o in sorted(bpy.context.scene.collection.objects,key=lambda o:o.name):
    if o.type!='MESH': continue
    me=o.data; me.calc_loop_triangles(); T=len(me.loop_triangles); L=np.empty(T*3,np.int32); me.loop_triangles.foreach_get('loops',L); lv=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',lv); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); n=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3)
    p=co[lv[L]]; n=n[L]; f=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],-1)
    u=np.empty(len(me.loops)*2,np.float32); me.uv_layers['UVMap'].data.foreach_get('uv',u); u=u.reshape(-1,2)[L]; l=me.uv_layers.get('Light'); q=np.zeros((T*3,2),np.float32)
    if l: a=np.empty(len(me.loops)*2,np.float32); l.data.foreach_get('uv',a); q=a.reshape(-1,2)[L]
    c=np.empty(len(me.loops)*4,np.float32); me.color_attributes['Color'].data.foreach_get('color',c); c=c.reshape(-1,4)[L][:,:3]
    a=np.concatenate([f(p),f(n),u,q,c],1).astype(np.float32); blob.append(a); J.append(dict(name=o.name,material=me.materials[0].name,tris=T,offset=off)); off+=a.size
np.concatenate([b.ravel() for b in blob]).tofile(O+'room.f32'); json.dump(J,open(O+'room.json','w')); print(sum(j['tris'] for j in J),'triangles')
