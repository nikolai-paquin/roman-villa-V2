"""Prepares and compresses the house's own surfaces into public/house/tex/. Usage: python3 tools/house/pack_tex.py [name...]"""
import os, sys, json, subprocess
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../proof'); import pack_tex as P
from concurrent.futures import ProcessPoolExecutor
P.O=H+'/../../sources/house/pack/'; os.makedirs(P.O,exist_ok=True); os.makedirs(H+'/../../public/house/tex',exist_ok=True)
sq=lambda a,b=None:((a,a),(b,b) if b else 0)
P.SIZE=dict(fresco_dining=sq(2048),fresco_library=sq(2048),fresco_lady=sq(2048),fresco_owner=sq(2048),fresco_children=sq(2048),fresco_hall=sq(2048),fresco_bath=((2048,1536),0),fresco_court=((3072,1320),0),fresco_shrine=((1024,1220),0),fresco_frieze=((4096,1792),0),limewash=sq(2048,1024),clay=sq(1024,512),brick=sq(1024,1024),dirt=sq(1024,1024),herringbone=sq(1024,1024),wool=sq(512,512),sacking=sq(512,512),leather=sq(512,512),straw=sq(1024,512),sectile=sq(1024,512),mosaic_sea=sq(2048,1024),mosaic_wave=((2048,512),(1024,256)),tiles=sq(1024,512),must=sq(1024,512),grapeskin=sq(1024,512),grapes=sq(512,512),oldwood=sq(1024,512),mud=sq(1024,512),trackway=sq(1024,1024),fieldstone=sq(1024,1024),planks=sq(1024,512),cobbles=sq(1024,1024),bark=sq(1024,512),thatch=sq(1024,512),net=sq(1024,512),fresco_aviary=((1704,2048),0),winds=((1024,1024),0),lawn=sq(1024,512),loam=sq(1024,512),duff=sq(1024,512),walk=sq(1024,512),grain=sq(1024,512))
def holes(n):
    """Surfaces with holes (net): how much of each point is covered goes into the colour picture's alpha."""
    import numpy as np; from PIL import Image
    f=P.T+n+'_a.png'
    if not os.path.exists(f): return
    w,h=P.SIZE[n][0]; q=P.O+n+'_c.rgba'; a=np.fromfile(q,np.uint8).reshape(h,w,4); a[...,3]=np.asarray(Image.open(f).convert('L').resize((w,h),Image.LANCZOS))[::-1]; a.tofile(q)
if __name__=='__main__':
    names=sys.argv[1:] or list(P.SIZE); p=P.O+'tex.json'; J=json.load(open(p)) if os.path.exists(p) else {}
    for n in names: J[n]=P.one(n)[1]; holes(n)
    json.dump(J,open(p,'w')); js=open(H+'/../proof/pack_tex.mjs').read().replace("'../../sources/proof/pack/'","'../../sources/house/pack/'").replace("'../../public/proof/room/'","'../../public/house/tex/'").replace('length: 6','length: 4'); q=H+'/.pack_tex.mjs'; open(q,'w').write(js); r=subprocess.run(['node',q,*names],capture_output=True,text=True,cwd=H+'/../..'); os.remove(q); print('\n'.join(l for l in r.stdout.split('\n') if ' KB ' in l)); print(r.stderr[-300:])
