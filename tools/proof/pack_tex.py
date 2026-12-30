"""Prepares surfaces for compression: colour with the cracks darkened, and one texture holding bumps + roughness. Usage: python3 pack_tex.py [name...]"""
import os, sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); T=H+'/../../sources/proof/tex/'; O=H+'/../../sources/proof/pack/'
# name: (colour size, bump size or 0 to share the plaster's)
SIZE=dict(fresco_atrium=((3072,3072),0),fresco_garden=((3072,3072),0),fresco_upper=((2048,2048),0),fresco_study=((2048,2048),0),mosaic_white=((2048,2048),(1024,1024)),mosaic_border=((2048,1024),(1024,512)),floor_cubes=((1024,1024),(1024,1024)),cocciopesto=((1024,1024),(1024,1024)),marble=((1024,1024),(1024,1024)),stucco=((1024,1024),(1024,1024)),terracotta=((512,512),(512,512)),bronze=((512,512),(512,512)),linen=((512,512),(512,512)),wood_beam=((1024,1024),(1024,1024)),wood_boards=((1024,1024),(1024,1024)),wood_fine=((1024,1024),(1024,1024)),gravel=((1024,1024),(1024,1024)),soil=((512,512),(512,512)))
def one(n):
    cs,ns=SIZE[n]; im=lambda s,z:np.asarray(Image.open(f'{T}{n}_{s}.png').convert('RGB').resize(z,Image.LANCZOS)).astype(np.float32)/255
    lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
    c=srgb(lin(im('c',cs))*((.85+.15*im('orm',cs)[...,:1]) if 'mosaic' in n else (.45+.55*im('orm',cs)[...,:1]))); out={}
    def put(k,a): a=np.clip(np.rint(a*255),0,255).astype(np.uint8)[::-1]; np.dstack([a,np.full(a.shape[:2],255,np.uint8)]).tofile(f'{O}{n}_{k}.rgba'); out[k]=[a.shape[1],a.shape[0]]
    put('c',c)
    if ns:
        v=im('n',ns)*2-1; v/=np.linalg.norm(v,axis=-1,keepdims=True); put('n',np.dstack([v[...,:2]*.5+.5,im('orm',ns)[...,1]]))
    return n,out
if __name__=='__main__':
    names=sys.argv[1:] or list(SIZE); p=O+'tex.json'; J=json.load(open(p)) if os.path.exists(p) else {}
    with ProcessPoolExecutor(5) as ex:
        for n,o in ex.map(one,names): J[n]=o
    json.dump(J,open(p,'w')); print(len(names),'prepared')
