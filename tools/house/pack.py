"""Denoises a zone's baked light and writes its geometry as plain arrays. Run: python3 tools/house/pack.py <zone> (after Blender has run tools/house/export.py)"""
import sys, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../proof'); from oidn import calm, denoise, fill_own, thin
src=open(H+'/../proof/pack_light.py').read(); exec(src[src.index('def hdr'):src.index('STEPS=')])
for z in sys.argv[1:]:
    D=f'{H}/../../sources/house/{z}/'; R=np.load(D+'charts.npy'); os.makedirs(D+'pack',exist_ok=True)
    for s in [f't{i}' for i in range(8)]+['night','lamps']:
        p=f'{D}bake/{s}.npy'
        if os.path.exists(p): raw=fill_own(np.load(p).astype(np.float32),R); hdr(f'{D}pack/{s}.hdr',calm(thin(raw,denoise(raw),R),R))
    print(z,'light ready')
