"""Denoising through the Open Image Denoise library that ships with Blender."""
import ctypes as C, glob, numpy as np
_L=None
def lib():
    global _L
    if _L: return _L
    p=sorted(glob.glob('/Applications/Blender.app/Contents/Resources/lib/libOpenImageDenoise*.dylib'),key=len)[0]; L=C.CDLL(p); V=C.c_void_p; S=C.c_size_t; s=C.c_char_p
    for n,r,a in (('oidnNewDevice',V,[C.c_int]),('oidnCommitDevice',None,[V]),('oidnNewFilter',V,[V,s]),('oidnNewBuffer',V,[V,S]),('oidnGetBufferData',V,[V]),('oidnSetFilterImage',None,[V,s,V,C.c_int,S,S,S,S,S]),('oidnSetFilterBool',None,[V,s,C.c_bool]),('oidnCommitFilter',None,[V]),('oidnExecuteFilter',None,[V]),('oidnGetDeviceError',C.c_int,[V,C.POINTER(s)]),('oidnReleaseFilter',None,[V]),('oidnReleaseBuffer',None,[V]),('oidnReleaseDevice',None,[V])): f=getattr(L,n); f.restype=r; f.argtypes=a
    _L=L; return L
def denoise(img):
    L=lib(); h,w=img.shape[:2]; n=w*h*12; d=L.oidnNewDevice(0); L.oidnCommitDevice(d); i=L.oidnNewBuffer(d,n); o=L.oidnNewBuffer(d,n); a=np.ascontiguousarray(img,np.float32); C.memmove(L.oidnGetBufferData(i),a.ctypes.data,n)
    f=L.oidnNewFilter(d,b'RT'); L.oidnSetFilterBool(f,b'hdr',True); L.oidnSetFilterImage(f,b'color',i,3,w,h,0,0,0); L.oidnSetFilterImage(f,b'output',o,3,w,h,0,0,0); L.oidnCommitFilter(f); L.oidnExecuteFilter(f); m=C.c_char_p(); e=L.oidnGetDeviceError(d,C.byref(m))
    if e: raise RuntimeError(m.value)
    r=np.empty((h,w,3),np.float32); C.memmove(r.ctypes.data,L.oidnGetBufferData(o),n); L.oidnReleaseFilter(f); L.oidnReleaseBuffer(i); L.oidnReleaseBuffer(o); L.oidnReleaseDevice(d); return r

def fill(img,rel=.012,grow=2):
    """Patches hidden inside other pieces are black; give them the light of the nearest lit neighbour, smoothed."""
    from scipy import ndimage as nd
    l=img.mean(-1); lit=l[l>0]; m=np.median(lit); dark=nd.uniform_filter(l,5)<rel*m; dark=nd.binary_dilation(dark,iterations=grow)
    ok=(~dark).astype(np.float32); w=nd.gaussian_filter(ok,4)+1e-6; sm=np.stack([nd.gaussian_filter(img[...,c]*ok,4)/w for c in range(3)],-1); ok2=nd.binary_erosion(~dark,iterations=1); i=nd.distance_transform_edt(~ok2,return_distances=False,return_indices=True)
    return np.where(dark[...,None],sm[i[0],i[1]],img)

def fill_own(img,rects,rel=.012,grow=2,least=.08):
    """As fill(), but each piece takes light only from its own lit spots: its neighbour in the light map may be a lamp. Pieces with no light at all get a dim, even minimum."""
    from scipy import ndimage as nd
    l=img.mean(-1); lit_=l>0; m=np.median(l[lit_]); dim=np.median(img[lit_],0)*least; out=img.copy()
    for x,y,W,H in rects:
        s=np.s_[y:y+H,x:x+W]; a=img[s]; q=l[s]; core=np.zeros(q.shape,bool); core[1:max(2,H-2),1:max(2,W-2)]=True; lit=core&(q>=rel*m)
        if lit.all(): continue
        if not lit.any(): out[s]=np.maximum(a[core].mean(0),dim); continue
        dark=~lit
        if min(W,H)>12: dark|=nd.binary_dilation(core&(nd.uniform_filter(q,5)<rel*m),iterations=grow)
        if dark.all(): dark=~lit
        ok=(~dark).astype(np.float32); w=nd.gaussian_filter(ok,2)+1e-6; sm=np.stack([nd.gaussian_filter(a[...,c]*ok,2)/w for c in range(3)],-1); i=nd.distance_transform_edt(dark,return_distances=False,return_indices=True); out[s]=np.where(dark[...,None],sm[i[0],i[1]],a)
    return out

def thin(raw,clean,rects,least=7):
    """Narrow strips of the light map are too small for the denoiser, which smears neighbours into them. Rebuild those from their own samples."""
    from scipy import ndimage as nd
    out=clean.copy()
    for x,y,W,H in rects:
        w,h=W-3,H-3
        if min(w,h)>=least: continue
        a=raw[y+1:y+1+h,x+1:x+1+w]
        if not a.size: continue
        if w<=h: line=a.mean(1); line=nd.gaussian_filter1d(line,min(3,h/4),axis=0,mode='nearest') if h>3 else line.mean(0,keepdims=True).repeat(h,0); v=np.pad(line,((1,2),(0,0)),mode='edge')[:,None]; out[y:y+H,x:x+W]=v[:H]
        else: line=a.mean(0); line=nd.gaussian_filter1d(line,min(3,w/4),axis=0,mode='nearest') if w>3 else line.mean(0,keepdims=True).repeat(w,0); v=np.pad(line,((1,2),(0,0)),mode='edge')[None]; out[y:y+H,x:x+W]=v[:,:W]
    return out

def calm(img,rects):
    """The denoiser leaves some grain in small pieces and blotches of colour in dim ones. Smooth inside each piece only: brightness a little (small pieces), colour more (all pieces)."""
    from scipy import ndimage as nd
    for x,y,W,H in rects:
        a=img[y:y+H,x:x+W]; m=min(W,H)
        if m<5: continue
        l=a@np.array((.2126,.7152,.0722),np.float32)+1e-7; c=nd.gaussian_filter(a,(min(3,m/6),min(3,m/6),0),mode='nearest'); c/=(c@np.array((.2126,.7152,.0722),np.float32)+1e-7)[...,None]
        s=1.25 if m<40 else .8 if m<80 else 0
        if s: l=nd.gaussian_filter(nd.median_filter(l,3,mode='nearest'),s,mode='nearest')
        img[y:y+H,x:x+W]=c*l[...,None]
    return img
