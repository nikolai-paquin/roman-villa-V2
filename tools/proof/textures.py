"""Makes the finished surfaces: colour, normal and (occlusion, roughness, height) maps. Run: python3 tools/proof/textures.py [names]"""
import numpy as np, sys, os
from PIL import Image
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'); SRC=R+'/sources'; OUT=SRC+'/proof/tex'; os.makedirs(OUT,exist_ok=True)
hexc=lambda h: np.array([int(h[i:i+2],16)/255 for i in (1,3,5)],np.float32)
def noise(n,beta,seed,m=None):
    """Seamless cloud noise, mean 0, spread 1. Higher beta is smoother."""
    m=m or n; r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((m,n)).astype(np.float32)); k=np.hypot(np.fft.fftfreq(m)[:,None]*m,np.fft.rfftfreq(n)[None]*n); k[0,0]=1; f/=k**(beta/2); f[0,0]=0; a=np.fft.irfft2(f,(m,n)); return (a/a.std()).astype(np.float32)
def normal(h,px):
    """h in metres, px in metres per pixel. OpenGL style, wraps round."""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px); gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px); n=np.stack([-gx,gy,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
def save(name,c,n=None,orm=None,q=93):
    Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_c.png')
    if n is not None: Image.fromarray((np.clip(n*.5+.5,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_n.png')
    if orm is not None: Image.fromarray((np.clip(np.stack(np.broadcast_arrays(*orm),-1),0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_orm.png')
    print(name,c.shape,'mean',np.round(c.mean((0,1)),2))
def srgb(x): return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
smooth=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))

def tessellate(w,h,size,colour,seed,diag=False,grout='#8d8272',gap=.07,wob=.12,round_=.16):
    """Stone cubes set by hand in mortar. w,h pixels; size pixels per cube; colour(i,j,rng)->(rgb array, rough array) for whole cell index arrays."""
    r=np.random.default_rng(seed); y,x=np.mgrid[0:h,0:w].astype(np.float32); nx,ny=round(w/size),round(h/size)
    warp=lambda s,a:(noise(w,3.2,s,h)*a)
    X=x/w*nx+warp(seed+1,wob); Y=y/h*ny+warp(seed+2,wob)
    if diag: X,Y=(X+Y)*.5*1.0,(Y-X)*.5; NX,NY=nx,ny  # 45 degrees keeps the tile seamless when nx==ny is even
    else: NX,NY=nx,ny
    J=lambda s:np.random.default_rng(seed+s).uniform(-1,1,(NY,NX)).astype(np.float32)
    ox,oy,rot,sx,sy,tx,ty,lift=[J(10+k) for k in range(8)]
    ii,jj=np.meshgrid(np.arange(NX),np.arange(NY)); col,rough=colour(ii,jj,r)
    best=np.full((h,w),-9,np.float32); H=np.zeros((h,w),np.float32); C=np.zeros((h,w,3),np.float32); Q=np.full((h,w),.9,np.float32)
    cx,cy=np.floor(X),np.floor(Y); tilt=.05
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            a,b=cx+dx,cy+dy
            if diag: # wrap (a,b) in the rotated lattice: u=(X+Y)/2, v=(Y-X)/2 -> shifting x by nx moves (u,v) by (nx/2,-nx/2)
                A,B=a.astype(int),b.astype(int); k=np.floor((A-B)/nx).astype(int); A2,B2=A-k*(nx//2),B+k*(nx//2); m=np.floor((A2+B2)/ny).astype(int); A2,B2=A2-m*(ny//2),B2-m*(ny//2); ia,ib=A2%NX,B2%NY
            else: ia,ib=a.astype(int)%NX,b.astype(int)%NY
            px=X-(a+.5+ox[ib,ia]*.045); py=Y-(b+.5+oy[ib,ia]*.045); t=rot[ib,ia]*.075; qx=px*np.cos(t)+py*np.sin(t); qy=-px*np.sin(t)+py*np.cos(t)
            hx=.5-gap/2-.03+sx[ib,ia]*.035; hy=.5-gap/2-.03+sy[ib,ia]*.035; ex=np.abs(qx)-hx+round_; ey=np.abs(qy)-hy+round_
            d=round_-(np.hypot(np.maximum(ex,0),np.maximum(ey,0))+np.minimum(np.maximum(ex,ey),0)) # positive inside
            win=d>best; best=np.where(win,d,best); H=np.where(win,qx*tx[ib,ia]*tilt+qy*ty[ib,ia]*tilt+lift[ib,ia]*.02,H); C=np.where(win[...,None],col[ib,ia],C); Q=np.where(win,rough[ib,ia],Q)
    inside=smooth(0,.05,best); edge=smooth(0,.16,best); g=noise(w,1.2,seed+30,h); f=noise(w,.6,seed+31,h)
    mm=(.55+.45*edge**.6+H*1.6)*inside+(1-inside)*(.2+.05*g) # height in units of ~2 mm
    chip=(noise(w,1.6,seed+32,h)>2.2)*edge; mm-=chip*.12
    c=C*(1+.05*g[...,None]*0+.035*f[...,None])*(.86+.14*edge[...,None]); mort=hexc(grout)*(1+.09*g[...,None]+.06*f[...,None])
    c=mort*(1-inside[...,None])+c*inside[...,None]
    return c,mm,Q*inside+.93*(1-inside)+chip*.2,inside*.35+.65*np.minimum(1,.55+edge),inside

STONES={'w':'#d9cfba','k':'#33302e','r':'#8c4234','o':'#b98a45','g':'#6c7f6a','p':'#6d4a50','b':'#8f959a'}
def stone(ch,r,shape,vary=.07):
    base=np.stack([hexc(STONES[q]) for q in STONES],0); idx=np.vectorize(list(STONES).index)(ch); c=base[idx]*(1+r.normal(0,vary,shape+(1,)))+r.normal(0,.004,shape+(3,)); return c.astype(np.float32),(.3+r.uniform(0,.22,shape)).astype(np.float32)
def white(i,j,r):
    c,q=stone(np.full(i.shape,'w'),r,i.shape,.06); odd=r.random(i.shape); c=np.where((odd<.07)[...,None],c*hexc('#e2c9a0')*1.05,c); c=np.where((odd>.955)[...,None],c*.8,c); return c.astype(np.float32),q
def mosaic_white():
    s=2048; c,m,q,o,_=tessellate(s,s,s/132,white,3,diag=True); d=noise(s,2.6,8); c*=(1+.035*d[...,None]); n=normal(m*.0011,1.45/s); save('mosaic_white',c,n,(o,q+.05*np.maximum(d,0),m*.5))
def pattern(rows): return rows
def mosaic_border():
    w,h=2048,1024; NX,NY=136,68
    g=np.full((NY,NX),'w')
    def band(a,b,ch): g[a:b]=ch
    band(4,7,'k'); band(9,11,'r'); band(57,59,'r'); band(61,64,'k')
    # swastika-free running key, 34 cubes per repeat, with coloured fills
    P=34; y0,y1=14,54
    for k in range(NX//P):
        x=k*P
        def box(xa,xb,ya,yb,ch): g[y0+ya:y0+yb,[(x+q)%NX for q in range(xa,xb)]]=ch
        box(0,34,0,40,'w'); box(0,34,37,40,'k'); box(0,3,3,40,'k'); box(0,28,3,6,'k'); box(25,28,3,31,'k'); box(9,28,28,31,'k'); box(9,12,12,31,'k'); box(9,20,12,15,'k'); box(17,20,12,23,'k')
        for a,b,ya,yb,ch in ((3,25,6,8,'o'),(23,25,6,28,'o'),(12,17,15,17,'r'),(12,14,15,28,'g'),(20,23,20,28,'b'),(28,34,8,11,'r'),(30,32,16,18,'o'),(30,32,24,26,'g'),(30,32,32,34,'r')): box(a,b,ya,yb,ch)
    def col(i,j,r): return stone(g[j,i],r,i.shape)
    c,m,q,o,_=tessellate(w,h,w/NX,col,21,wob=.1); d=noise(w,2.6,28,h); c*=(1+.03*d[...,None]); save('mosaic_border',c,normal(m*.0011,1.5/w),(o,q,m*.5))
def cubes():
    """Limestone, slate and green stone lozenges set as cubes, after the tablinum floor of the House of the Faun."""
    s=2048; px=1.2/s; y,x=np.mgrid[0:s,0:s].astype(np.float32); W=8; a=s/W; rowh=s/ (2*round(s/(a*np.sqrt(3)/2*1)/2)) # hexagon rows fitted to the tile
    ny=round(s/rowh/ 1); X=x/a; Y=y/rowh/1.5*1.5
    # hexagon lattice: centre (i + (j%2)/2, j*1.0) in units (a, rowh*?)
    H=s/8; best=np.full((s,s),9e9,np.float32); ci=np.zeros((s,s),int); cj=np.zeros((s,s),int); U=np.zeros((s,s),np.float32); V=np.zeros((s,s),np.float32)
    for dj in (-1,0,1,2):
        j=np.floor(y/H).astype(int)+dj
        for di in (-1,0,1):
            i=np.floor(x/a-(j%2)*.5).astype(int)+di; cx=(i+(j%2)*.5+.5)*a; cy=(j+.5)*H; u=(x-cx)/a; v=(y-cy)/H*.866; d=np.maximum(np.abs(u),np.maximum(np.abs(u*.5+v*.866),np.abs(u*.5-v*.866)))
            w_=d<best; best=np.where(w_,d,best); ci=np.where(w_,i%W,ci); cj=np.where(w_,j%8,cj); U=np.where(w_,u,U); V=np.where(w_,v,V)
    ang=np.arctan2(V,U); face=np.where((ang>-np.pi*5/6)&(ang<=-np.pi/6),0,np.where((ang>-np.pi/6)&(ang<=np.pi/2),1,2))
    e=np.minimum(.5-best,np.minimum.reduce([np.abs(np.where(np.cos(ang-t)>0,np.sin(ang-t),9))*np.hypot(U,V) for t in (-np.pi*5/6,-np.pi/6,np.pi/2)]))*a
    r=np.random.default_rng(5); jit=r.normal(0,1,(8,W,3)).astype(np.float32); tl=r.uniform(-1,1,(8,W,3,2)).astype(np.float32); pal=np.stack([hexc('#d6ccb6'),hexc('#3a3a3c'),hexc('#66786a')])
    k=jit[cj,ci,face]; c=pal[face]*(1+.09*k[...,None]); v1=noise(s,2.4,41); v2=noise(s,2.0,42); vein=np.exp(-np.abs(noise(s,2.8,43)+.4*v2)*14); c=c*(1+.05*v1[...,None])+vein[...,None]*np.array([.1,.1,.09])*np.where(face==0,-.5,1)[...,None]
    ins=smooth(.8,3.2,e+.6*noise(s,1.2,44)); t=tl[cj,ci,face]; m=ins*(1+.25*(U*t[...,0]+V*t[...,1]))+.02*v2; c=c*ins[...,None]+hexc('#a59a86')*(1-ins[...,None])*(1+.08*v2[...,None]); q=(.26+.05*np.abs(k)+.05*np.maximum(v1,0))*ins+.9*(1-ins)
    save('floor_cubes',c,normal(m*.0009,px),(np.clip(.6+.4*ins,0,1),q,m*.7))
def cocciopesto():
    """Lime mortar full of crushed roof tile, with rows of white cubes pressed in."""
    s=2048; L=2.0; px=L/s; r=np.random.default_rng(9); base=np.ones((s,s,3),np.float32)*hexc('#b58a70'); n1,n2,n3=noise(s,2.4,1),noise(s,1.4,2),noise(s,.5,3); base*=(1+.06*n1+.05*n2+.05*n3)[...,None]; m=.02*n2+.012*n3; q=.62+.05*n2
    pal=['#a5533a','#b8674a','#8f4733','#c98a68','#d8cbb4','#7c5a4a','#c07a5a']; order=[(9,260),(5.2,1700),(2.8,7000),(1.6,16000)]
    lab=np.zeros((s,s),np.float32)
    for rad,cnt in order:
        P=r.uniform(0,s,(cnt,2)); K=int(rad*2)+2; yy,xx=np.mgrid[-K:K+1,-K:K+1]
        for (py,pxx) in P:
            t=r.uniform(0,np.pi); asp=r.uniform(.6,1); u=xx*np.cos(t)+yy*np.sin(t); v=-xx*np.sin(t)+yy*np.cos(t); an=np.arctan2(v,u); d=np.hypot(u,v/asp)/(rad*(.8+.25*np.cos(an*3+t*5)+.1*np.cos(an*5+t)));mk=np.clip((1-d)*rad*.8,0,1)
            iy=(yy+int(py))%s; ix=(xx+int(pxx))%s; col=hexc(pal[r.integers(len(pal))])*(1+r.normal(0,.08)); base[iy,ix]=base[iy,ix]*(1-mk[...,None]*.9)+col*mk[...,None]*.9; m[iy,ix]+=mk*.03; q[iy,ix]-=mk*.1
    # white cubes on a lozenge grid, 12 mm each
    step=s/16; hs=6.2
    for a in range(16):
        for b in range(16):
            for (ox,oy) in ((0,0),(.5,.5)):
                cx,cy=(a+ox)*step+r.normal(0,1.6),(b+oy)*step+r.normal(0,1.6)
                for (dx,dy) in ((0,0),(.25,.25),(-.25,.25)):
                    x0,y0=cx+dx*step,cy+dy*step; t=np.pi/4+r.normal(0,.12); K=12; yy,xx=np.mgrid[-K:K+1,-K:K+1]; u=xx*np.cos(t)+yy*np.sin(t); v=-xx*np.sin(t)+yy*np.cos(t); d=hs*(1+r.normal(0,.06))-np.maximum(np.abs(u),np.abs(v)); mk=np.clip(d,0,1); iy=(yy+int(y0))%s; ix=(xx+int(x0))%s
                    col=hexc('#ddd3bf')*(1+r.normal(0,.05)); base[iy,ix]=base[iy,ix]*(1-mk[...,None])+col*mk[...,None]; m[iy,ix]=m[iy,ix]*(1-mk)+mk*(.16+.1*np.clip(d/3,0,1)); q[iy,ix]=q[iy,ix]*(1-mk)+.36*mk
    wear=smooth(-.5,1.6,noise(s,3,77)); q=q-.12*wear; crack=np.exp(-np.abs(noise(s,2.7,78))*70)*smooth(.2,1.2,noise(s,3,79)); base*=(1-.35*crack)[...,None]; m-=crack*.08
    save('cocciopesto',base,normal(nd.gaussian_filter(m,.6,mode='wrap')*.006,px),(1-.3*crack,q,m*2+.3))
def marble():
    s=2048; px=1.6/s; w1,w2=noise(s,3.4,51),noise(s,3.4,52); y,x=np.mgrid[0:s,0:s]
    def warp(a,k): return nd.map_coordinates(a,[(y+w1*k)%s,(x+w2*k)%s],order=1,mode='wrap').astype(np.float32)
    a=warp(noise(s,2.7,53),70); b=warp(noise(s,2.4,54),110); v=np.exp(-np.abs(a)*7)*smooth(-.6,1.1,noise(s,3,55)); f=np.exp(-np.abs(b)*16)*smooth(-.2,1.2,noise(s,3,56)); cl=warp(noise(s,2.9,57),90); g=noise(s,.8,58)
    c=hexc('#e3dccb')*(1+.03*cl+.012*g)[...,None]; c=c*(1-(.2*v+.13*f)[...,None])+(.2*v+.13*f)[...,None]*hexc('#8b8a86')*.9; c=c*(1-.1*smooth(.6,2,cl))[...,None]
    pit=smooth(2.5,3.1,noise(s,1.1,59)); c*=(1-.3*pit)[...,None]; scr=noise(s,1.9,60); m=-pit*.5+.1*scr+.03*g
    save('marble',c,normal(nd.gaussian_filter(m,.7,mode='wrap')*.0006,px),(1-.3*pit,.3+.05*scr+.25*pit+.04*smooth(0,2,cl),m*.3+.5))
def terracotta():
    s=1024; px=.6/s; a,b,c1,d=noise(s,2.6,61),noise(s,1.5,62),noise(s,.6,63),noise(s,2.2,64); c=hexc('#b2694a')*(1+.09*a+.05*b+.04*c1)[...,None]; pale=smooth(.3,1.8,d); c=c*(1-.35*pale[...,None])+hexc('#cfa384')*.35*pale[...,None]
    grit=smooth(2.1,2.8,noise(s,.9,65)); c=c*(1-.4*grit[...,None]); lich=smooth(1.35,1.9,noise(s,2.1,66)+.25*c1); c=c*(1-.7*lich[...,None])+hexc('#a5a08a')*(1+.12*c1[...,None])*.7*lich[...,None]
    m=.25*b+.18*c1+.5*lich-.6*grit; save('terracotta',c,normal(nd.gaussian_filter(m,.7,mode='wrap')*.0011,px),(1-.35*grit,.82+.05*b+.08*lich,m*.2+.4))
def stucco():
    """Fine lime stucco smoothed by hand over stone: broad float marks, tiny pits, hairline cracks."""
    s=2048; px=1.5/s; big=noise(s,3.2,71); y,x=np.mgrid[0:s,0:s]; w1,w2=noise(s,3.4,82),noise(s,3.4,83); sw=lambda k,a,b:(lambda q:q/q.std())(nd.map_coordinates(nd.gaussian_filter(noise(s,1.4,k),(a,b),mode='wrap'),[(y+w1*95)%s,(x+w2*95)%s],order=1,mode='wrap').astype(np.float32)); tro=sw(72,5,20); tr2=sw(73,18,6); fine=noise(s,.7,74); pit=smooth(2.7,3.3,noise(s,1.3,75)); ck=np.exp(-np.abs(noise(s,2.75,76))*85)*smooth(.55,1.5,noise(s,3,80))
    m=1.1*big+.16*tro+.12*tr2+.035*fine-.55*pit-.6*ck; c=hexc('#ddd2bd')*(1+.03*big+.005*tro+.004*tr2+.012*fine)[...,None]; dirt=smooth(.4,2,noise(s,2.5,81)); c*=(1-.05*dirt-.22*pit-.42*ck)[...,None]
    save('stucco',c,normal(nd.gaussian_filter(m,.8,mode='wrap')*.0011,px),(1-.35*pit-.4*ck,.66+.04*tro+.1*dirt,m*.12+.5))
def seam(a,k):
    """Blend the last k columns into the first so the picture repeats sideways."""
    w=a.shape[1]; t=smooth(0,1,np.linspace(0,1,k))[None,:,None]; out=a[:,:w-k].copy(); out[:,:k]=a[:,w-k:]*(1-t)+a[:,:k]*t; return out
def fresco(name,src,size,wide,remap=None,after=None):
    a=np.asarray(Image.open(f'{SRC}/fresco/{src}').convert('RGB')).astype(np.float32)/255; h,w=a.shape[:2]
    l,r=a[:,:6].mean(1),a[:,-6:].mean(1); print(src,(w,h),'edge step',round(float(np.abs(l-r).mean()),3))
    k=round(w*.012); a=seam(a,k); 
    if remap: a=remap(a)
    a=np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize(size,Image.LANCZOS)).astype(np.float32)/255
    if after: a=after(a)
    g=a@np.array([.3,.59,.11],np.float32); lo=nd.gaussian_filter(g,5,mode=['nearest','wrap']); fine=g-nd.gaussian_filter(g,1.4,mode=['nearest','wrap']); crack=np.clip(lo-g-.06,0,.2)*4
    st=np.asarray(Image.open(f'{OUT}/stucco_orm.png').convert('RGB').resize((round(size[0]*1.5/wide),)*2,Image.LANCZOS)).astype(np.float32)/255; ty,tx=-(-size[1]//st.shape[0]),-(-size[0]//st.shape[1]); base=np.tile(st[...,2],(ty,tx,1))[...,:] if False else np.tile(st[...,2],(ty,tx))[:size[1],:size[0]]
    m=(base-.5)*8*.0011+np.clip(fine,-.08,.08)*.0035-crack*.0016; n=normal(m,wide/size[0]); rub=smooth(.3,1.6,noise(size[0],2.6,90,size[1])); save(name,a,n,(1-.5*crack,.42+.1*rub+.25*crack+np.clip(fine,-.05,.05)*.8,base))
def hsv(a):
    mx,mn=a.max(-1),a.min(-1); d=mx-mn+1e-6; r,g,b=a[...,0],a[...,1],a[...,2]; h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60; return h,d/(mx+1e-6),mx
def rgb(h,s,v):
    f=lambda n:(lambda k:v-v*s*np.clip(np.minimum(k,4-k),0,1))((n+h/60)%6); return np.stack([f(5),f(3),f(1)],-1)
def swap(a): # the study wears the same design with ochre fields and red columns
    h,s,v=hsv(a); hh=(h+180)%360-180; red=smooth(-25,-8,hh)*(1-smooth(17,25,hh))*smooth(.45,.6,s)*smooth(.33,.45,v); och=smooth(24,30,hh)*(1-smooth(48,58,hh))*smooth(.42,.55,s)*smooth(.3,.4,v)
    A=rgb(35+hh*.22,np.clip(s*.8,0,1),np.clip(v*1.1,0,1)); B=rgb((9+(hh-38)*.4)%360,np.clip(s*1.02,0,1),v*.86); return a*(1-red-och)[...,None]+A*red[...,None]+B*och[...,None]
def calm(a):
    g=a.mean(-1,keepdims=True); m=smooth(.55,.75,g); return a*(1-m)+(g+(a-g)*.5)*np.array([1.0,.975,.93],np.float32)*m
def bronze():
    s=1024; px=.5/s; a,b,g=noise(s,2.6,91),noise(s,1.6,92),noise(s,.8,93); pat=smooth(.5,1.9,noise(s,2.3,94)+.3*b); hand=smooth(-.4,1.2,a); c=(hexc('#7d5a35')*(1-hand[...,None])+hexc('#a67c48')*hand[...,None])*(1+.05*b+.02*g)[...,None]; c=c*(1-pat[...,None]*.75)+hexc('#4d5a48')*pat[...,None]*.75
    save('bronze',c,normal(nd.gaussian_filter(.3*b+.15*g-.25*pat,.8,mode='wrap')*.0004,px),(1-.2*pat,.34+.1*(1-hand)+.3*pat+.03*b,1-.75*pat))
def borrow(name,src,mean,sat=1.,hue=None,size=2048):
    '''A scanned surface, evened out so tints work on it.'''
    d=f'{SRC}/polyhaven/{src}/'; L=lambda f:np.asarray(Image.open(d+f).convert('RGB').resize((size,size),Image.LANCZOS)).astype(np.float32)/255
    c=L('diffuse.jpg'); lo=np.stack([nd.gaussian_filter(c[...,i],size/9,mode='wrap') for i in range(3)],-1); c=c/lo*lo.mean((0,1))*.7+c*.3; g=c.mean(-1,keepdims=True); c=g+(c-g)*sat; m=c.mean((0,1)); t=np.array(mean if hue is None else hue); c=c*(t/m)
    save(name,c,L('nor_gl.jpg')*2-1,(L('arm.jpg')[...,0],L('arm.jpg')[...,1],np.asarray(Image.open(d+'displacement.png').convert('I').resize((size,size))).astype(np.float32)/65535))
def linen():
    s=1024; L=.35; n=176; y,x=np.mgrid[0:s,0:s].astype(np.float32); a,b=noise(s,2.2,101),noise(s,2.2,102); r=np.random.default_rng(4); tw=r.normal(0,1,n); th=r.normal(0,1,n); u=x/s*n+.12*a; v=y/s*n+.12*b; iu,iv=np.floor(u).astype(int)%n,np.floor(v).astype(int)%n; fu,fv=u%1-.5,v%1-.5
    over=((iu+iv)%2==0); wa=np.sqrt(np.clip(1-(fu*2/(1.02+.1*tw[iu]))**2,0,1)); we=np.sqrt(np.clip(1-(fv*2/(1.02+.1*th[iv]))**2,0,1)); h=np.where(over,wa*(.75+.25*np.cos(fv*np.pi)),we*(.75+.25*np.cos(fu*np.pi))); fib=noise(s,.7,103); slub=np.where(over,tw[iu],th[iv])
    c=np.ones((s,s,3),np.float32)*.78*(1+.05*slub+.03*fib+.03*a)[...,None]*(.62+.38*h[...,None]); save('linen',c,normal((h+.08*fib)*.0005,L/s),(.6+.4*h,.86,h*.8))
JOBS={'bronze':bronze,'linen':linen,'wood_beam':lambda:borrow('wood_beam','dark_wood',None,.55,(.66,.56,.46)),'wood_boards':lambda:borrow('wood_boards','weathered_brown_planks',None,.8,(.66,.57,.48)),'wood_fine':lambda:borrow('wood_fine','wood_table_worn',None,.7,(.74,.58,.42)),
 'gravel':lambda:borrow('gravel','gravel_embedded_concrete',None,1,(.62,.56,.46)),'soil':lambda:borrow('soil','brown_mud_dry',None,1,(.42,.33,.23)),'grass':lambda:borrow('grass','leafy_grass',None,.85,(.44,.44,.25)),'stucco':stucco,'mosaic_white':mosaic_white,'mosaic_border':mosaic_border,'floor_cubes':cubes,'cocciopesto':cocciopesto,'marble':marble,'terracotta':terracotta,
 'fresco_atrium':lambda:fresco('fresco_atrium','gen_atrium.png',(4096,4096),4.1),'fresco_study':lambda:fresco('fresco_study','gen_atrium.png',(2048,2048),4.1,remap=swap),
 'fresco_garden':lambda:fresco('fresco_garden','gen_garden.png',(4096,4096),4.2),'fresco_upper':lambda:fresco('fresco_upper','gen_upper.png',(2048,2048),4.1,after=calm)}
for j in sys.argv[1:] or JOBS: JOBS[j]()
