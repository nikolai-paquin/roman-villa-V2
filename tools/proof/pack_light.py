"""Denoises baked light, writes it for compression, and turns the light meters into a small grid. Usage: python3 pack_light.py [step...]"""
import os, sys, json, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from oidn import calm, denoise, fill_own, thin
B=H+'/../../sources/proof/bake/'; O=H+'/../../sources/proof/pack/'; PUB=H+'/../../public/proof/room/'
def hdr(p,a):
    a=np.clip(a,0,None)[::1]; m=a.max(-1); f,e=np.frexp(np.maximum(m,1e-32)); s=np.where(m>1e-32,f*256/np.maximum(m,1e-32),0); q=np.dstack([np.clip(a*s[...,None],0,255),np.where(m>1e-32,e+128,0)]).astype(np.uint8); h,w=m.shape
    open(p,'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n'%(h,w)+q.tobytes())
STEPS=sys.argv[1:] or [f't{i}' for i in range(8)]+['night','lamps']
for s in STEPS:
    for at in 'AB':
        p=f'{B}{s}_{at}.npy'
        if not os.path.exists(p): continue
        R=np.load(B+f'../charts_{at}.npy'); raw=fill_own(np.load(p).astype(np.float32),R); hdr(f'{O}{s}_{at}.hdr',calm(thin(raw,denoise(raw),R),R))
G=json.load(open(B+'probe.json')); N=G['nx']*G['ny']*G['nz']; bad=np.fromfile(B+'probe_bad.u8',np.uint8).reshape(G['ny'],G['nz'],G['nx'])>0
from scipy import ndimage as nd
sp=(G['sy'],G['sz'],G['sx']); near=nd.distance_transform_edt(bad,sampling=sp,return_distances=False,return_indices=True); order=[f't{i}' for i in range(8)]+['night','lamps']; out=np.zeros((10,3,G['ny'],G['nz'],G['nx'],4),np.float32)
for i,s in enumerate(order):
    p=f'{B}{s}_P.npy'
    if not os.path.exists(p): continue
    a=np.load(p).astype(np.float32).reshape(-1,3)[:N*6].reshape(G['ny'],G['nz'],G['nx'],6,3); a=a[near[0],near[1],near[2]]
    w=np.ones_like(bad,np.float32); a=np.stack([nd.gaussian_filter(a[...,d,c],.45) for d in range(6) for c in range(3)],-1).reshape(*a.shape)  # meters are a little noisy; neighbours agree
    for c in range(3):
        f=a[...,c]; out[i,c,...,0]=f.mean(-1); out[i,c,...,1]=(f[...,0]-f[...,1])/2; out[i,c,...,2]=(f[...,2]-f[...,3])/2; out[i,c,...,3]=(f[...,4]-f[...,5])/2
out.astype(np.float16).tofile(PUB+'probes.bin'); sun=json.load(open(B+'sun.json')); json.dump(dict(grid={k:G[k] for k in ('x','y','z','nx','ny','nz','sx','sy','sz')},times=sun['times'],order=order),open(PUB+'light.json','w')); print('light grid',out.shape,'levels',[round(float(out[i,1,...,0].mean()),4) for i in range(10)])
