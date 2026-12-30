"""Surfaces for the rest of the house: wall paintings with plaster relief, and worn materials made from scans. Run: python3 tools/house/surfaces.py [names]"""
import os, sys, json, math, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from scipy import ndimage as nd
H=os.path.dirname(os.path.abspath(__file__)); src=open(H+'/../proof/textures.py').read(); src=src[:src.index('for j in sys.argv[1:] or JOBS')]; _me=__file__; __file__=H+'/../proof/textures.py'; exec(src); __file__=_me # put back at once: worker processes start from this name
def scan(name,folder,mean,sat=1.,size=1024,crop=None,even=.7,flat=0.,rough=None,seamless=False,lift=1.):
    """A scanned surface, evened out so tints work on it. crop = (x0,y0,x1,y1) as parts of the picture; flat = how much of its own pattern to take out."""
    d=f'{SRC}/polyhaven/{folder}/'
    def L(f):
        a=Image.open(d+f).convert('RGB'); w,h=a.size
        if crop: a=a.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)))
        m=round(size*1.15) if seamless else size; a=np.asarray(a.resize((m,m),Image.LANCZOS)).astype(np.float32)/255
        if seamless:
            k=m-size; t=smooth(0,1,np.linspace(0,1,k)); b=a[:,:size].copy(); b[:,:k]=a[:,size:]*(1-t)[None,:,None]+a[:,:k]*t[None,:,None]; a=b[:size].copy(); a[:k]=b[size:]*(1-t)[:,None,None]+b[:k]*t[:,None,None]
        return a
    c=L('diffuse.jpg'); lo=np.stack([nd.gaussian_filter(c[...,i],size/9,mode='wrap') for i in range(3)],-1); c=c/np.maximum(lo,.02)*lo.mean((0,1))*even+c*(1-even); g=c.mean(-1,keepdims=True); g=g*(1-flat)+g.mean()*flat; c=g+(c-c.mean(-1,keepdims=True))*sat; c=np.clip(c.mean((0,1))+(c-c.mean((0,1)))*lift,0,None); c=c*(np.array(mean)/c.mean((0,1)))
    m=L('arm.jpg'); save(name,c,L('nor_gl.jpg')*2-1,(m[...,0],m[...,1] if rough is None else np.clip(m[...,1]-m[...,1].mean()+rough,0,1),L('displacement.jpg')[...,0]))
def wool():
    """Thick hand-woven wool twill: the scan's yarn, without its modern check."""
    d=f'{SRC}/polyhaven/wool_boucle/'; s=1024; L=lambda f:np.asarray(Image.open(d+f).convert('RGB').crop((0,0,min(Image.open(d+f).size),)*2 if False else (0,0,min(Image.open(d+f).size),min(Image.open(d+f).size))).resize((s,s),Image.LANCZOS)).astype(np.float32)/255
    h=L('displacement.jpg')[...,0]; h=(h-nd.gaussian_filter(h,14,mode='wrap')); h/=h.std(); a=noise(s,2.2,301); c=np.ones((s,s,3),np.float32)*(.72+.075*np.clip(h,-2,2)+.02*a)[...,None]; save('wool',c,L('nor_gl.jpg')*2-1,(np.clip(.85+.08*h,0,1),.92,np.clip(.5+.15*h,0,1)))
def limewash():
    """Lime plaster over rubble as in working rooms: trowelled, patched, a little sooty higher up. Pale, so that tints give it its colour."""
    scan('limewash','plastered_stone_wall',(.8,.76,.69),.35,2048,even=.86,lift=.75)
# pieces of the three figure paintings: file, x0,y0,x1,y1 in a 1530-wide view, width in metres; row by row
CUT=[[('gen_frieze1.png',22,72,1508,626,5.23),('gen_frieze3.png',375,48,1492,640,3.68)],[('gen_frieze2.png',2,40,1015,645,3.27),('gen_frieze3.png',44,48,375,640,1.11),('gen_frieze2.png',1015,40,1528,645,1.66)]]
def frieze():
    W,Hh=4096,1792; px=W/(5.23+3.68); canvas=np.zeros((Hh,W,3),np.float32); hall=np.asarray(Image.open(f'{SRC}/fresco/gen_hall.png').convert('RGB')).astype(np.float32)/255; h0=hall.shape[0]; red=np.median(hall[int(h0*.35):int(h0*.65)].reshape(-1,3),0); canvas[:]=red; out=[]
    for r,row in enumerate(CUT):
        x=0
        for f,x0,y0,x1,y1,w in row:
            a=Image.open(f'{SRC}/fresco/{f}').convert('RGB'); k=a.size[0]/1530; a=a.crop((round(x0*k),round(y0*k),round(x1*k),round(y1*k))); n=min(W-x,round(w*px)); a=np.asarray(a.resize((n,Hh//2),Image.LANCZOS)).astype(np.float32)/255
            hh,s,v=hsv(a); hue=(hh+180)%360-180; m=(np.abs(hue-6)<9)&(s>.68)&(v>.4); got=np.median(a[m],0); g=red/got; amt=smooth(24,14,np.abs(hue-6))*smooth(.5,.68,s); a=a*(1+(g-1)*amt[...,None]); print(f,'red',np.round(got,2),'to',np.round(red,2),round(float(m.mean()),2))
            canvas[r*Hh//2:(r+1)*Hh//2,x:x+n]=a; out.append(dict(w=w,u=[(x+2)/W,(x+n-2)/W],v=[1-(r+1)/2+2/Hh,1-r/2-2/Hh])); x+=n
    Image.fromarray((np.clip(canvas,0,1)*255).astype(np.uint8)).save(f'{SRC}/fresco/gen_friezes.png'); json.dump(out,open(H+'/friezes.json','w'))
    k=round(W*.012); fresco_('fresco_frieze','gen_friezes.png',(W,Hh),8.91)
def fresco_(name,src,size,wide):
    global seam
    was=seam; seam=lambda a,k:a # these do not repeat
    try: fresco(name,src,size,wide)
    finally: seam=was
def cells(draw,nx,ny,k=8):
    """A picture drawn at one square per stone, from a big smooth drawing."""
    from PIL import ImageDraw
    im=Image.new('L',(nx*k,ny*k),255); draw(ImageDraw.Draw(im),k); return np.asarray(im.resize((nx,ny),Image.BOX))<128
def spline(P,n=14):
    P=[np.array(p,float) for p in P]; o=[]; m=len(P)
    for i in range(m):
        a,b,c,d=P[i-1],P[i],P[(i+1)%m],P[(i+2)%m]
        for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    return o
DOLPHIN=[(0,20),(8,12),(18,7),(30,5),(36,-3),(43,4),(54,9),(64,16),(72,25),(78,33),(86,31),(95,34),(88,38),(90,47),(80,42),(72,39),(60,30),(50,25),(42,24),(38,33),(31,25),(20,25),(12,25),(5,25)]
def sea():
    """Black and white bath floor: dolphins and fish among lines of water, after floors at Ostia and Rome."""
    N_=216
    def draw(d,k):
        def put(P,x,y,s=1.,a=0.,flip=1,fill=0):
            Q=[]
            for px_,py in spline(P): px_,py=(px_-45)*s*flip,(py-20)*s; Q.append((px_*np.cos(a)-py*np.sin(a)+x,px_*np.sin(a)+py*np.cos(a)+y))
            for ox in (-N_,0,N_):
                for oy in (-N_,0,N_): d.polygon([((q[0]+ox)*k,(q[1]+oy)*k) for q in Q],fill=fill)
        def eye(x,y,r=1.4):
            d.ellipse([(x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k],fill=255)
        for x,y,s,a,f in ((56,52,.86,-.18,1),(160,98,.86,.2,-1),(58,160,.86,.1,-1)):
            put(DOLPHIN,x,y,s,a,f); ex,ey=(-31*s*f,-6*s); eye(ex*np.cos(a)-ey*np.sin(a)+x,ex*np.sin(a)+ey*np.cos(a)+y)
            for t in (0,): put([(14,16),(30,13),(46,15),(60,22),(46,17.6),(30,15.6)],x,y,s,a,f,255) # white line along the flank
        FISH=[(0,10),(10,3),(22,2),(33,8),(42,1),(40,10),(42,19),(33,12),(22,18),(10,17)]
        for x,y,s,a,f in ((150,30,.8,.1,1),(182,168,.8,-.25,1),(112,196,.7,.2,-1),(20,104,.65,-.3,1),(108,118,.6,.5,1)): put([(q[0]+24,q[1]+10) for q in FISH],x,y,s,a,f); 
        for x,y,w in ((20,20,22),(104,72,26),(190,50,20),(120,152,24),(196,128,22),(30,196,24),(168,200,18),(92,22,16),(66,104,18)): # broken lines of water
            for r in range(3): d.line([((x+t)*k,(y+r*4+1.2*np.sin(t*.5+r))*k) for t in np.linspace(r*3,w-r*2,30)],fill=0,width=int(1.25*k))
    g=np.where(cells(draw,N_,N_),'k','w')
    def col(i,j,r): return stone(g[j%N_,i%N_],r,i.shape,.06)
    s=2592; c,m,q,o,_=tessellate(s,s,s/N_,col,61,wob=.1); d=noise(s,2.6,62); c*=(1+.035*d[...,None]); save('mosaic_sea',c,normal(m*.0011,2.4/s),(o,q-.12,m*.5))
def wavebar():
    """Running-wave border, black on white."""
    NX,NY=108,27
    def draw(d,k):
        d.rectangle([0,0,NX*k,3*k],fill=0); d.rectangle([0,24*k,NX*k,NY*k],fill=0)
        for i in range(-1,5):
            x=i*27; P=[(x,24)]+[(x+27*t,24-17*t**2.2) for t in np.linspace(0,.62,12)]+[(x+20.5+6.2*np.cos(a),12.5+6.4*np.sin(a)) for a in np.linspace(-2.6,1.9,20)]+[(x+20+2.6*np.cos(a),13+2.6*np.sin(a)) for a in np.linspace(1.9,-2.2,14)]+[(x+15.5+0*a,14+a) for a in (0,3)]+[(x+18,20),(x+27,24)]; d.polygon([(a*k,b*k) for a,b in P],fill=0)
    g=np.where(cells(draw,NX,NY,12),'k','w'); w,h=2048,512
    def col(i,j,r): return stone(g[j%NY,i%NX],r,i.shape,.06)
    c,m,q,o,_=tessellate(w,h,w/NX,col,71,wob=.08); save('mosaic_wave',c,normal(m*.0011,1.2/w),(o,q,m*.5))
def sectile():
    """Cut coloured stone: a square set cornerwise in each paving slab, in four marbles."""
    s=2048; M=2; a=s//M; y,x=np.mgrid[0:s,0:s].astype(np.float32); base=np.asarray(Image.open(f'{OUT}/marble_c.png').convert('RGB').resize((s,s))).astype(np.float32)/255; nn=np.asarray(Image.open(f'{OUT}/marble_n.png').convert('RGB').resize((s,s))).astype(np.float32)/255*2-1
    i,j=(x//a).astype(int),(y//a).astype(int); u,v=x%a-a/2,y%a-a/2; d1=a*.5-np.abs(u)-np.abs(v); d2=a/2-np.maximum(np.abs(u),np.abs(v)); d3=a*.19-np.maximum(np.abs(u),np.abs(v)); k=np.where(d3>0,2,np.where(d1>0,1,0)); quad=(u>0)*1+(v>0)*2
    pal=[hexc('#8c4c3a'),hexc('#d9cdb4'),hexc('#5a6b5c'),hexc('#c29a52'),hexc('#3c3b3d')]; idx=np.where(k==0,np.where((i+j)%2==0,0,4),np.where(k==1,1,np.where((i+j)%2==0,2,3))); piece=(i*7+j*13+k*5+np.where(k==0,quad,0)*3)%17
    c=np.zeros((s,s,3),np.float32); r=np.random.default_rng(4)
    for p in range(17):
        q=np.roll(base,(int(r.integers(s)),int(r.integers(s))),(0,1)); mk=piece==p; g=q/q.mean((0,1)); c[mk]=(np.stack(pal)[idx]*(.94+.12*r.random())*(1+(g-1)*1.9))[mk]
    vein=np.exp(-np.abs(noise(s,2.7,88))*13)*(k!=1); c+=vein[...,None]*.13; e=np.minimum(np.abs(d1),np.minimum(d2,np.abs(d3))*1.0); ins=smooth(.6,2.6,e+.5*noise(s,1.2,89)); c=c*ins[...,None]+hexc('#9d927e')*(1-ins[...,None]); wear=noise(s,2.8,90)
    h=ins*(1+.12*np.sin(piece*2.1)*u/a); n=normal(h*.0008,1.2/s)+np.stack([nn[...,0],nn[...,1],0*nn[...,0]],-1)*.5; n/=np.linalg.norm(n,axis=-1,keepdims=True); save('sectile',c,n,(.65+.35*ins,(.25+.06*np.maximum(wear,0))*ins+.9*(1-ins),h*.6))
# ---------------------------------------------------------------- the farm: yard, stalls, workers' rooms and the cart
def scan2(name,folder,mean,sat=1.,size=1024,crop=None,even=.7,flat=0.,rough=None,lift=1.,turn=False,mend=None,bump=1.,smooth_n=0.,own=None):
    """Like scan(), for the later downloads (16-bit heights). turn lays the grain along u; mend = [(function(colour) -> mask, dx, dy)...]: what the mask covers is replaced by the surface dx, dy pixels away; own = a last change to (colour, normal)."""
    d=f'{SRC}/polyhaven/{folder}/'
    def L(f):
        a=np.asarray(Image.open(d+f)).astype(np.float32); a=a/(65535 if a.max()>300 else 255); a=np.repeat(a[...,None],3,2) if a.ndim==2 else a[...,:3]; h,w=a.shape[:2]
        if crop: a=a[int(crop[1]*h):int(crop[3]*h),int(crop[0]*w):int(crop[2]*w)]
        q=np.stack([np.asarray(Image.fromarray(a[...,i]).resize((size,size),Image.LANCZOS)) for i in range(3)],-1); return q
    c=L('diffuse.jpg'); n=L('nor_gl.jpg')*2-1; m=L('arm.jpg'); h=L('displacement.png' if os.path.exists(d+'displacement.png') else 'displacement.jpg')
    for f,dx,dy in mend or ():
        k=np.clip(nd.gaussian_filter(nd.maximum_filter(f(c).astype(np.float32),max(3,size//140),mode='wrap'),size/420,mode='wrap')*1.25,0,1)[...,None]; c,n,m,h=[a*(1-k)+np.roll(a,(dy,dx),(0,1))*k for a in (c,n,m,h)]
    lo=np.stack([nd.gaussian_filter(c[...,i],size/9,mode='wrap') for i in range(3)],-1); c=c/np.maximum(lo,.02)*lo.mean((0,1))*even+c*(1-even); g=c.mean(-1,keepdims=True); g=g*(1-flat)+g.mean()*flat; c=g+(c-c.mean(-1,keepdims=True))*sat; c=np.clip(c.mean((0,1))+(c-c.mean((0,1)))*lift,.004,None)
    if smooth_n: n=n-np.stack([nd.gaussian_filter(n[...,i],smooth_n,mode='wrap') for i in range(2)]+[0*n[...,0]],-1)
    n=n*np.array([bump,bump,1]); c=c*(np.array(mean)/c.mean((0,1)))
    if own: c,n=own(c,n)
    n/=np.linalg.norm(n,axis=-1,keepdims=True); r=m[...,1] if rough is None else np.clip(m[...,1]-m[...,1].mean()+rough,0,1); o=[m[...,0],r,h[...,0]]
    if turn: c=np.rot90(c).copy(); n=np.rot90(n); n=np.stack([-n[...,1],n[...,0],n[...,2]],-1); o=[np.rot90(a).copy() for a in o]
    save(name,c,n,tuple(o))
def oldwood():
    """Silver-grey weathered timber: the scan's door with its studs and the shadows of its ribs taken out, grain along u."""
    y,x=np.mgrid[0:1024,0:1024]; c0=np.asarray(Image.open(f'{SRC}/polyhaven/medieval_wood/diffuse.jpg').convert('RGB').resize((1024,1024),Image.LANCZOS)).astype(np.float32)/255; h=np.asarray(Image.open(f'{SRC}/polyhaven/medieval_wood/displacement.png').resize((1024,1024))).astype(np.float32)/65535
    base=nd.median_filter(h,(121,1),mode='wrap'); stud=nd.binary_dilation(nd.binary_opening(h-base>.05,iterations=3),iterations=9); g=nd.gaussian_filter1d(c0.mean(-1).mean(0),2,mode='wrap'); gap=np.broadcast_to(nd.binary_dilation(g<.2,iterations=4),(1024,1024)); print('studs',round(float(stud.mean()),3),'gaps',round(float(gap.mean()),3))
    def own(c,n):
        col=nd.gaussian_filter1d(c.mean((0,2)),2.2,mode='wrap'); c=c*(c.mean()/col)[None,:,None]; return c,n
    scan2('oldwood','medieval_wood',(.62,.57,.5),.75,even=.6,lift=1.05,rough=.86,turn=True,mend=[(lambda c:stud,0,71),(lambda c:gap,57,0)],smooth_n=6,bump=1.5,own=own)
def leaves(c): # orange leaves on the path
    return (c[...,0]>.42)&(c[...,0]>c[...,2]*1.55)
def tiles():
    """One course of flat pan tiles (tegulae), two side by side: .9 m along the eave, .6 m up the roof. Upturned edges, a lower lip that lies over the next course, lichen and rain streaks."""
    s=1024; y,x=np.mgrid[0:s,0:s].astype(np.float32); a,b,d=noise(s,2.7,301),noise(s,1.7,302),noise(s,.9,303); w=s//2; u=(x%w)/w; t=1-y/s; e=np.minimum(u,1-u)+.0035*b; tone=np.where(x<w,1.0,.93)
    joint=1-smooth(.006,.016,e); ridge=smooth(.012,.026,e)*(1-smooth(.05,.075,e)); lip=smooth(.0,.018,t+.004*a); shade=1-.3*np.exp(-(1-t)/.02) # just under the next course's lip
    c=hexc('#c98f6b')[None,None]*(1+.06*a+.045*b+.035*d)[...,None]*tone[...,None]; pale=smooth(.2,1.8,noise(s,2.3,304)+.35*b); c=c*(1-.45*pale[...,None])+hexc('#cbb193')*.45*pale[...,None]; lich=smooth(1.25,2.0,noise(s,1.9,305)+.5*a); c=c*(1-.6*lich[...,None])+hexc('#8d8a72')*.6*lich[...,None]
    streak=nd.gaussian_filter1d(noise(s,1.0,306),70,axis=0,mode='wrap'); streak/=streak.std(); c*=(1-.055*np.maximum(streak,0)*(.4+.6*(1-t)))[...,None]; c*=(shade*(1-.34*joint)*(.78+.22*lip)*(1+.05*ridge))[...,None]
    h=ridge*.0032-joint*.0045+.0005*b+.0003*d-.002*np.exp(-t/.012)+.0008*lich; n=normal(nd.gaussian_filter(h,1.1,mode='wrap'),.75/s); save('tiles',c,n,((1-.55*joint)*shade,.88+.05*b*.3-.04*pale,.5+ridge*.3))
def must():
    """Grape juice trodden into worn stone: dark, wet in the hollows, drying to a purple rim."""
    s=1024; px=.9/s; a,b,d,f=noise(s,2.8,311),noise(s,2.0,312),noise(s,1.2,313),noise(s,.6,314); st=.55*a+.3*b+.1*d; wet=smooth(-.35,.35,-st+.1); film=smooth(.2,1.3,st)
    c=(hexc('#4a1a2b')*(1-wet[...,None])+hexc('#250914')*wet[...,None])*(1+.10*b+.06*d)[...,None]; c=c*(1-.55*film[...,None])+hexc('#6d4148')*.55*film[...,None]*(1+.08*d+.05*f)[...,None]; rim=np.exp(-((st-.02)/.05)**2); c=c*(1-.35*rim[...,None])+hexc('#5c1531')*.35*rim[...,None]
    h=(st*.0022+.0007*d+.00025*f); level=np.where(st<-.05,-.05*.0022,h); hh=h*(1-wet*.92)+level*wet*.92; save('must',c,normal(nd.gaussian_filter(hh,.8,mode='wrap'),px),(1-.12*wet*0,np.clip(.72*(1-wet)+.16*wet+.03*d,.08,1),.5+.1*st))
def grapeskin():
    """Trodden dark grapes seen close: burst berries, folded skins, stalks and pips. .4 m a repeat."""
    s=1024; r=np.random.default_rng(321); H=np.full((s,s),-9.,np.float32); C=np.zeros((s,s,3),np.float32); Q=np.full((s,s),.35,np.float32); H[:]=.0; C[:]=hexc('#2a0b17'); M=1500; f1,f2=noise(s,1.6,322),noise(s,1.0,323)
    pal=[hexc(q) for q in ('#2a0d19','#201026','#36121f','#2b152f','#421a26','#1a0d22','#4f242d','#381b31')]
    def stamp(cx,cy,R,fn):
        X,Y=np.meshgrid(np.arange(int(cx-R),int(cx+R)+1),np.arange(int(cy-R),int(cy+R)+1)); ix,iy=X%s,Y%s; h,c,q,ok=fn(X-cx,Y-cy); w=ok&(h>H[iy,ix]); H[iy[w],ix[w]]=h[w]; C[iy[w],ix[w]]=c[w]; Q[iy[w],ix[w]]=q[w]
    for i in range(M):
        cx,cy=r.uniform(0,s,2); R=r.uniform(15,23); ang=r.uniform(0,6.28); el=r.uniform(.68,1); base=r.uniform(-.1,.55); burst=r.random()<.55; col=pal[r.integers(len(pal))]*r.uniform(.8,1.35); ph=r.uniform(0,6.28,3); dirx=r.uniform(0,6.28); bloom=r.uniform(0,.35)
        def fn(X,Y):
            a=X*np.cos(ang)+Y*np.sin(ang); b=(-X*np.sin(ang)+Y*np.cos(ang))/el; th=np.arctan2(b,a); rad=np.hypot(a,b)/(R*(1+.06*np.sin(2*th+ph[0])+.05*np.sin(3*th+ph[1]))); ok=rad<1; dome=np.sqrt(np.clip(1-rad**2,0,1)); h=base+dome*.75; q=np.full(X.shape,.3)
            c=col[None,None]*(.75+.45*dome[...,None]); c=c+bloom*dome[...,None]**2*hexc('#5d5a78')*.35
            if burst: # collapsed skin, wrinkled round a hollow, with flesh showing
                fold=np.sin(rad*9+2.2*np.sin(th*2+ph[2])+3*np.cos(th*3+ph[1])); h=base+.28*dome+.09*fold*dome+.12*np.exp(-((rad-.8)/.14)**2); hole=np.exp(-((a/R-.25*np.cos(dirx))**2+(b/R-.25*np.sin(dirx))**2)/.05); h=h-.3*hole; k=np.clip(hole*1.3-.25,0,1)[...,None]*.7; c=c*(1-k)+hexc('#8a4a4c')*k; q=.22+.1*rad
            return h,c,q,ok
        stamp(cx,cy,R+4,fn)
    for i in range(150): # pips
        cx,cy=r.uniform(0,s,2); ang=r.uniform(0,6.28); top=r.uniform(.5,.95)
        def pip(X,Y): a=X*np.cos(ang)+Y*np.sin(ang); b=-X*np.sin(ang)+Y*np.cos(ang); q=(a/7.5)**2+(b/(4.6-.22*a))**2; return top+.2*np.sqrt(np.clip(1-q,0,1)),np.broadcast_to(hexc('#8b6a45')*(.7+.4*np.sqrt(np.clip(1-q,0,1))[...,None]),X.shape+(3,)),np.full(X.shape,.45),q<1
        stamp(cx,cy,9,pip)
    for i in range(46): # stalks
        x0,y0=r.uniform(0,s,2); ang=r.uniform(0,6.28); bend=r.uniform(-.012,.012); L_=r.uniform(50,130); hh=r.uniform(.7,1.15); tone=hexc('#6f5a35')*r.uniform(.7,1.2)
        for t in np.arange(0,L_,3):
            an=ang+bend*t; x0+=3*np.cos(an); y0+=3*np.sin(an); R=3.4-1.2*t/L_
            def st(X,Y): q=np.hypot(X,Y)/R; dm=np.sqrt(np.clip(1-q*q,0,1)); return hh+.16*dm,np.broadcast_to(tone*(.6+.5*dm[...,None]),X.shape+(3,)),np.full(X.shape,.7),q<1
            stamp(x0,y0,R+1,st)
    H2=H+.03*f1+.012*f2; ao=np.clip(1-(nd.gaussian_filter(H2,14,mode='wrap')-H2)*1.3,.25,1); c=C*(1+.1*f1+.05*f2)[...,None]; save('grapeskin',c*(.55+.45*ao[...,None]),normal(nd.gaussian_filter(H2,1.0,mode='wrap')*.0062,.4/s),(ao,np.clip(Q+.05*f1,.12,1),H2*.5))
def grapes():
    """Fresh dark grapes in the bunch: whole berries, dull with bloom where nobody has touched them. .3 m a repeat."""
    s=1024; r=np.random.default_rng(411); H=np.full((s,s),-.004,np.float32); C=np.zeros((s,s,3),np.float32); C[:]=hexc('#120a0c'); Q=np.full((s,s),.8,np.float32); f1,f2=noise(s,1.7,412),noise(s,1.1,413); px=.3/s; pal=[hexc(q) for q in ('#2b1226','#22152f','#351528','#1f1a35','#47192b','#2a1a3a','#3a2036')]
    for i in range(2300):
        cx,cy=r.uniform(0,s,2); R=r.uniform(23,31); base=r.uniform(-.0045,.0045); el=r.uniform(.88,1); ang=r.uniform(0,6.28); col=pal[r.integers(len(pal))]*r.uniform(.75,1.3); X,Y=np.meshgrid(np.arange(int(cx-R)-1,int(cx+R)+2),np.arange(int(cy-R)-1,int(cy+R)+2)); ix,iy=X%s,Y%s; X=X-cx; Y=Y-cy
        a=X*np.cos(ang)+Y*np.sin(ang); b=(-X*np.sin(ang)+Y*np.cos(ang))/el; rad=np.hypot(a,b)/R; dome=np.sqrt(np.clip(1-rad**2,0,1)); h=base+dome*R*px*.95; w=(rad<1)&(h>H[iy,ix]); bl=np.clip(.45+.35*f1[iy,ix]+.18*f2[iy,ix],0,1)*r.uniform(.25,1.)*dome; c=col*(.5+.6*dome[...,None]); c=c+(hexc('#8583a6')-c)*(bl*.42)[...,None]; dot=np.hypot(a-R*.25,b+R*.2)<1.6; c[dot]=hexc('#3a2a1c')
        H[iy[w],ix[w]]=h[w]; C[iy[w],ix[w]]=c[w]; Q[iy[w],ix[w]]=(.5+.3*bl)[w]
    G=nd.gaussian_filter(H,16,mode='wrap'); ao=np.clip(1-(G-H)*150,.15,1); save('grapes',C*(.45+.55*ao[...,None]),normal(nd.gaussian_filter(H,.8,mode='wrap'),px),(ao,np.clip(Q,.35,.95),np.zeros((s,s))))
J2={'sea':sea,'wavebar':wavebar,'sectile':sectile,'limewash':limewash,'clay':lambda:scan('clay','clay_plaster',(.66,.52,.38),.8,rough=.92,lift=1.5),'brick':lambda:scan('brick','medieval_red_brick',(.62,.42,.33),.75,even=.4),'dirt':lambda:scan('dirt','dirt_floor',(.6,.49,.37),.85,lift=1.15,rough=.95),'herringbone':lambda:scan('herringbone','herringbone_brick',(.6,.4,.29),.75,even=.8,lift=.9,rough=.8),
 'wool':wool,'sacking':lambda:scan('sacking','hessian_230',(.62,.53,.4),.8),'leather':lambda:scan('leather','fabric_leather_01',(.5,.31,.2),.8,crop=(.3,0,1,.7),seamless=True),'straw':lambda:scan('straw','reed_roof_03',(.66,.55,.36),.7,crop=(.08,.32,.76,1),seamless=True,rough=.9),'frieze':frieze}
for n,s,w in (('dining',2560,4),('library',2560,4),('lady',2560,4),('owner',2048,4),('children',2560,4),('hall',2048,4)): J2[n]=lambda n=n,s=s,w=w:fresco('fresco_'+n,f'gen_{n}.png',(s,s),w)
J2['shrine']=lambda:fresco_('fresco_shrine','gen_shrine.png',(1024,1220),.52) # painted by shrine.py
J2['bath']=lambda:fresco('fresco_bath','gen_bath.png',(2560,1920),4); J2['court']=lambda:fresco('fresco_court','gen_court.png',(3072,1320),7.45)
J2.update(oldwood=oldwood,tiles=tiles,must=must,grapeskin=grapeskin,
 mud=lambda:scan2('mud','muddy_tracks',(.5,.41,.31),.55,lift=1.25,rough=.8,bump=1.4),trackway=lambda:scan2('trackway','stony_dirt_path',(.58,.5,.4),.55,lift=.5,flat=.3,rough=.95,bump=.8,mend=[(leaves,331,157),(leaves,-211,263)]),
 fieldstone=lambda:scan2('fieldstone','rustic_stone_wall',(.64,.57,.47),.8,even=.6,rough=.9),planks=lambda:scan2('planks','wood_planks_dirt',(.6,.5,.4),.42,even=.75,lift=.85,rough=.85,turn=True),
 cobbles=lambda:scan2('cobbles','cobblestone_floor_08',(.58,.54,.48),.55,even=.6,rough=.8,mend=[(lambda c:(c[...,1]>c[...,0]*1.06)&(c[...,1]>c[...,2]*1.2),97,203)]),
 bark=lambda:scan2('bark','bark_brown_02',(.5,.42,.34),.12,even=.85,rough=.92,turn=True),thatch=lambda:scan2('thatch','thatch_roof_angled',(.62,.52,.37),.35,rough=.9,lift=1.1))
J2['grapes']=grapes
# ---------------------------------------------------------------- the gardens: net, painted aviary wall, compass of the winds, ground
def net():
    """Knotted hemp net hung cornerwise: meshes 4 cm a side, yarn 2.7 mm in two plies, a knot at every crossing. .34 m a repeat. Its holes are in net_a.png (coverage), which goes into the colour picture's alpha."""
    s=1024; T=.34; px=T/s; p=s/6; r=np.random.default_rng(501); H=np.zeros((s,s),np.float32); A=np.zeros((s,s),np.float32); C=np.zeros((s,s,3),np.float32); C[:]=hexc('#a08a63'); f1,f2=noise(s,1.4,502),noise(s,.7,503); rad=.00135/px
    K_={}
    for q in range(2):
        for i in range(6):
            for j in range(6): K_[q,i,j]=((i+q*.5)*p+r.normal(0,2.6),(j+q*.5)*p+r.normal(0,2.6))
    def stamp(cx,cy,R,fn):
        X,Y=np.meshgrid(np.arange(int(cx-R),int(cx+R)+1),np.arange(int(cy-R),int(cy+R)+1)); ix,iy=X%s,Y%s; h,a,c=fn(X-cx,Y-cy); w=h>H[iy,ix]; H[iy[w],ix[w]]=h[w]; C[iy[w],ix[w]]=c[w]; A[iy,ix]=np.maximum(A[iy,ix],a)
    for i in range(6):
        for j in range(6):
            for di,dj in ((0,0),(-1,0),(0,-1),(-1,-1)): # from the knot in the middle of a square to its four corners
                a=K_[1,i,j]; q=K_[0,(i+di+1)%6,(j+dj+1)%6]; b=((i+di+1)*p+q[0]-((i+di+1)%6)*p,(j+dj+1)*p+q[1]-((j+dj+1)%6)*p); L=math.dist(a,b); ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; bow=r.normal(0,3.2); ph=r.uniform(0,6.28); tone=r.uniform(.84,1.12); warm=r.uniform(-.04,.04); R0=rad*r.uniform(.9,1.1)
                def yarn(X,Y):
                    t=X*ux+Y*uy; d=-X*uy+Y*ux; k=np.clip(t/L+.5,0,1); d=d-bow*np.sin(np.pi*k); rr=R0*(1+.07*np.sin(k*17+ph)); e=np.abs(d)/rr; in_=np.clip((rr-np.abs(d))+.5,0,1)*(np.abs(t)<L/2); dome=np.sqrt(np.clip(1-e*e,0,1)); tw=np.abs(np.sin((t/(rr*2.3)+d/rr*.62)*np.pi/2+ph)); h=dome*(.72+.28*tw**.6)*in_; c=(hexc('#b39a6e')*tone*np.array([1+warm,1,1-warm]))[None,None]*(.5+.52*dome*(.45+.55*tw))[...,None]; return h,in_,c
                stamp((a[0]+b[0])/2,(a[1]+b[1])/2,L/2+4,yarn)
    for (q,i,j),(cx,cy) in K_.items():
        an=r.uniform(-.5,.5)+(q*1.57); el=r.uniform(.66,.82); R0=rad*r.uniform(2.75,3.3); tone=r.uniform(.85,1.1); ph=r.uniform(0,6)
        def knot(X,Y):
            a=X*np.cos(an)+Y*np.sin(an); b=(-X*np.sin(an)+Y*np.cos(an))/el; e=np.hypot(a,b)/R0; dome=np.sqrt(np.clip(1-e*e,0,1)); wrap=np.abs(np.sin(a/rad*1.05+.45*b/rad+ph)); h=dome*(1.35+.45*wrap); in_=np.clip((1-e)*R0+.5,0,1); c=(hexc('#ab9268')*tone)[None,None]*(.42+.62*dome*(.35+.65*wrap))[...,None]; return h,in_,c
        stamp(cx,cy,R0+3,knot)
    c=C*(1+.09*f1+.05*f2)[...,None]; n=normal(nd.gaussian_filter(H,.7,mode='wrap')*.0011,px); n[A<.02]=(0,0,1); save('net',c,n,(1,.93,.5)); Image.fromarray((np.clip(A,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/net_a.png'); print('net covers',round(float(A.mean()),3))
def leafshape(L,w,n=13): t=np.linspace(0,1,n); e=w*np.sin(np.pi*t**.8)*L; return [(L*a,b) for a,b in zip(t,e)]+[(L*a,-b) for a,b in zip(t[::-1],e[::-1])]
def aviarywall():
    """One bay of the bird garden's wall: sea green below with a painted reed fence, Egyptian blue above it, a garland hung from two nails. 2.6625 m wide, 3.2 m high, painted wet and fast like the real ones."""
    from PIL import ImageDraw, ImageFilter
    W,Hh=1704,2048; q=2; M=640*q; r=np.random.default_rng(511); im=Image.new('RGB',(W*q,Hh*q)); d=ImageDraw.Draw(im); Y=lambda y:(3.2-y)*M; WM=2.6625; rgb8=lambda c:tuple(int(max(0,min(1,v))*255) for v in c)
    def band(y0,y1,c): d.rectangle([0,Y(y1),W*q,Y(y0)],fill=rgb8(hexc(c)))
    band(0,.13,'#26332f'); band(.13,.80,'#5f8f7c'); band(.80,.84,'#e4d6b4'); band(.84,.90,'#7c2f1f'); band(.90,2.72,'#3d6688'); band(2.72,2.77,'#7c2f1f'); band(2.77,2.80,'#e4d6b4'); band(2.80,3.06,'#4f8472'); band(3.06,3.2,'#dccfae')
    base=np.asarray(im.resize((W,Hh),Image.BOX)).astype(np.float32)/255; yy=(3.2-np.arange(Hh)/640)[:,None]; a1,a2=noise(max(W,Hh),2.4,512)[:Hh,:W],noise(max(W,Hh),1.5,513)[:Hh,:W]; br=nd.gaussian_filter1d(noise(max(W,Hh),1.0,514),9,axis=1)[:Hh,:W]; br=nd.gaussian_filter1d(br,1.6,axis=0); br/=br.std()
    seam_=lambda a:(lambda t:a*t+np.roll(a,W//2,1)*(1-t))(np.clip(np.minimum(np.arange(W),W-1-np.arange(W))/150,0,1)[None,:]); a1,a2,br=map(seam_,(a1,a2,br)); blue=((yy>.9)&(yy<2.72)).astype(np.float32); base*=(1+.055*a1+.04*a2+.014*br)[...,None]; base=base*(1-blue[...,None]*.16*np.clip(a1+.4,0,1)[...,None])+hexc('#7f9fae')*(blue*.16*np.clip(a1+.4,0,1))[...,None]
    im=Image.fromarray((np.clip(base,0,1)*255).astype(np.uint8)).resize((W*q,Hh*q),Image.BICUBIC); d=ImageDraw.Draw(im)
    def wrap(f):
        for ox in (-W*q,0,W*q): f(ox)
    def leaf(x,y,L,w,a,c,vein=None): # a stroke of the brush, lighter on one side
        P=leafshape(L,w); ca,sa=math.cos(a),math.sin(a); R=lambda X_,Y_:(x+X_*ca-Y_*sa,y-X_*sa-Y_*ca); half=P[:13]; m=lambda ox:(d.polygon([((lambda t:(t[0]*M+ox,Y(t[1])))((x+X_*ca-Y_*sa,y+X_*sa+Y_*ca))) for X_,Y_ in P],fill=rgb8(c)),vein is not None and d.polygon([((lambda t:(t[0]*M+ox,Y(t[1])))((x+X_*ca-Y_*sa,y+X_*sa+Y_*ca))) for X_,Y_ in half],fill=rgb8(vein))); wrap(m)
    def line(P,w,c): wrap(lambda ox:d.line([(x*M+ox,Y(y)) for x,y in P],fill=rgb8(c),width=max(1,int(w*M)),joint='curve'))
    def blob(x,y,R,c,hi=.35):
        for k,(f,sh) in enumerate(((1,.62),(.86,.85),(.66,1.05),(.36,1.05+hi))): o=(1-f)*R*.45; wrap(lambda ox:d.ellipse([(x-R*f-o)*M+ox,Y(y+R*f+o),(x+R*f-o)*M+ox,Y(y-R*f+o)],fill=rgb8(np.array(c)*sh)))
    # plants behind the fence, then the fence: reeds crossing, a rail above and below
    for i in range(150):
        x=r.uniform(0,WM); y=r.uniform(.13,.3); L=r.uniform(.16,.42); a=math.pi/2+r.normal(0,.35); g=np.array(hexc(['#2f5c45','#4a7a4a','#6d9355','#3b6b58'][r.integers(4)]))*r.uniform(.85,1.12); leaf(x,y,L,r.uniform(.03,.07),a,g,g*1.16)
    for i in range(26): x=r.uniform(0,WM); y=r.uniform(.38,.7); c=hexc(['#d9c7a8','#c9746a','#e2b84e','#b9a4c0'][r.integers(4)]); [leaf(x,y,.018,.42,k*1.257+r.uniform(-.2,.2),c*1.0,c*1.08) for k in range(5)]; blob(x,y,.005,hexc('#a8792f'))
    st=WM/12
    for lay in (1,-1):
        for i in range(-3,16):
            x0=i*st+r.normal(0,.004); P=[(x0,.17),(x0+lay*st*2.0,.66+r.normal(0,.006))]; line([(a+.006,b-.008) for a,b in P],.011,hexc('#2f5246')); line(P,.0115,hexc('#b48a45')*r.uniform(.9,1.05)); line([(a-.002,b+.002) for a,b in P],.004,hexc('#ddbd77'))
    for y in (.18,.655): line([(-.1,y-.01),(WM+.1,y-.01)],.013,hexc('#34564a')); line([(x,y+.003*math.sin(x*7.08)) for x in np.linspace(-.05,WM+.05,30)],.015,hexc('#a87d3c')); line([(x,y+.004+.003*math.sin(x*7.08)) for x in np.linspace(-.05,WM+.05,30)],.005,hexc('#dcbc78'))
    # the garland
    N0,N1,top,dip=0.,WM,2.5,.56; cat=lambda t:(N0+(N1-N0)*t,top-dip*(1-(2*t-1)**2)**.92); tan=lambda t:(lambda a,b:math.atan2(b[1]-a[1],b[0]-a[0]))(cat(max(0,t-.01)),cat(min(1,t+.01))); fat=lambda t:.02+.074*math.sin(math.pi*t)**.8*(1+.16*math.sin(t*41)+.1*math.sin(t*67+1))
    sh=Image.new('L',im.size,0); ds=ImageDraw.Draw(sh)
    for t in np.linspace(0,1,90): x,y=cat(t); f=fat(t)*1.08; ds.ellipse([(x-f+.035)*M,Y(y+f-.045),(x+f+.035)*M,Y(y-f-.045)],fill=150)
    sh=sh.filter(ImageFilter.GaussianBlur(.014*M)); im=Image.composite(Image.fromarray((np.asarray(im)*np.array([.45,.5,.6])).astype(np.uint8)),im,sh); d=ImageDraw.Draw(im)
    greens=['#2b4232','#3a5338','#50693f','#6f8248','#93975a','#8a7440']
    for lay in range(4):
        for i in range(520):
            t=r.uniform(0,1); x,y=cat(t); f=fat(t); o=r.uniform(-1,1)*f*(1-.12*lay); an=tan(t); side=r.choice((-1,1)); g=np.array(hexc(greens[min(5,int(r.integers(2)+lay))]))*r.uniform(.8,1.1)*(1.12-.3*(o<0)); L=r.uniform(.05,.105); a=an+(0 if side>0 else math.pi)*(r.random()<.5)+r.uniform(-.2,1.25)*(1 if o>0 else -1)+r.normal(0,.3); leaf(x-o*math.sin(an),y+o*math.cos(an)-.01*r.random(),L,r.uniform(.12,.26),a,g*.86,g*r.uniform(1.02,1.16))
        for i in range((0,8,12,17)[lay]):
            t=.08+.84*(i+r.uniform(.1,.9))/((1,8,12,17)[lay]); x,y=cat(t); f=fat(t); o=r.uniform(-.6,.6)*f; k=r.integers(5); X_,Y_=x-o*math.sin(tan(t)),y+o*math.cos(tan(t))
            if k==0: blob(X_,Y_,.036,hexc('#a9502f'),.2); blob(X_,Y_+.034,.009,hexc('#7c3a22'))
            elif k==1: [blob(X_+r.normal(0,.017),Y_-.02*r.random()+r.normal(0,.015),.0105,hexc('#4b3346'),.2) for _ in range(17)]
            elif k==2: blob(X_,Y_,.03,hexc('#bf9444'),.2)
            elif k==3: blob(X_,Y_,.026,hexc('#5b4a5a'),.2); 
            else: [blob(X_+.02*math.cos(b),Y_+.02*math.sin(b),.0125,hexc('#e6d8b8')) for b in np.arange(0,6.28,1.257)]; blob(X_,Y_,.009,hexc('#cf9a35'))
    for sx in (-1,1): # ribbons at the nail, tied and falling in waves
        for k in range(2):
            P=[(sx*(.02+.05*k+.05*u+.022*math.sin(u*9+k*2)),top-.03-u*(.52-.14*k)) for u in np.linspace(0,1,40)]; line([(a+.012,b-.014) for a,b in P],.02,hexc('#1f4468')); line(P,.022,hexc('#8f3323')); line([(a-.004,b) for a,b in P],.009,hexc('#c4654a')); a,b=P[-1]; line([(a,b),(a+.01,b-.03)],.004,hexc('#d9b464'))
    for sx in (-1,1): line([(0,top+.0),(sx*.05,top+.055),(sx*.085,top+.02),(0,top)],.016,hexc('#a5412c'))
    blob(0,top,.02,hexc('#c69a45'))
    for i in range(24): # a row of painted buds along the frieze
        x=(i+.5)*WM/24; c=hexc('#e2cf9f'); leaf(x,2.84,.12,.17,math.pi/2,c*.92,c*1.05); leaf(x,2.84,.07,.2,math.pi/2+.75,c*.8,c*.9); leaf(x,2.84,.07,.2,math.pi/2-.75,c*.85,c*.95)
    line([(-.1,2.835),(WM+.1,2.835)],.007,hexc('#e2cf9f')); line([(-.1,3.02),(WM+.1,3.02)],.006,hexc('#e2cf9f')); line([(-.1,1.0),(WM+.1,1.0)],.007,hexc('#a9c0c4')); line([(-.1,2.63),(WM+.1,2.63)],.007,hexc('#a9c0c4'))
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)).resize((W,Hh),Image.LANCZOS)).astype(np.float32)/255; g3,g4=map(seam_,(noise(max(W,Hh),1.9,515)[:Hh,:W],noise(max(W,Hh),1.1,516)[:Hh,:W])); a*=(1+.018*br+.025*g4)[...,None] # brush marks go over everything
    rain=nd.gaussian_filter1d(noise(max(W,Hh),1.0,517),60,axis=0)[:Hh,:W]; rain=nd.gaussian_filter1d(rain,7,axis=1); rain=seam_(rain/rain.std()); fade=np.clip(.10+.09*a1+.045*rain*(yy>.4)+.22*np.exp(-yy/.35)+.1*np.exp(-(3.2-yy)/.25),0,.5); a=a*(1-fade[...,None])+hexc('#d6cab0')*fade[...,None]
    f3=nd.gaussian_filter(g3+.4*g4,2.2); f3/=f3.std(); gone=smooth(1.95,2.12,f3+.75*np.exp(-yy/.22)-.05); a=a*(1-gone[...,None])+hexc('#cfc2a6')*(1+.05*g4)[...,None]*gone[...,None]; Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{SRC}/fresco/gen_aviary.png'); fresco_('fresco_aviary','gen_aviary.png',(W,Hh),2.6625)
# Letters as strokes of a flat brush on a grid 4 wide and 6 high
GLYPH={'A':[[(0,0),(2,6),(4,0)],[(.8,2),(3.2,2)]],'B':[[(0,0),(0,6),(2.6,6),(3.3,5),(2.6,3.3),(0,3.2)],[(2.4,3.2),(3.7,2.2),(3.2,.4),(2.2,0),(0,0)]],'C':[[(3.8,5.2),(2.6,6),(1.1,5.6),(.1,3.6),(.3,1.6),(1.5,.1),(2.8,0),(3.8,.8)]],'E':[[(3.3,6),(0,6),(0,0),(3.4,0)],[(0,3.1),(2.7,3.1)]],'F':[[(3.3,6),(0,6),(0,0)],[(0,3.1),(2.7,3.1)]],'H':[[(0,0),(0,6)],[(4,0),(4,6)],[(0,3.1),(4,3.1)]],'I':[[(0,0),(0,6)]],'K':[[(0,0),(0,6)],[(3.5,6),(0,2.8)],[(1.1,3.7),(3.8,0)]],'L':[[(0,6),(0,0),(3.1,0)]],'N':[[(0,0),(0,6),(4,0),(4,6)]],'O':[[(2,6),(.6,5.2),(0,3),(.6,.8),(2,0),(3.4,.8),(4,3),(3.4,5.2),(2,6)]],'P':[[(0,0),(0,6),(2.6,6),(3.5,4.9),(2.7,3.2),(0,3)]],'Q':[[(2,6),(.6,5.2),(0,3),(.6,.8),(2,0),(3.4,.8),(4,3),(3.4,5.2),(2,6)],[(2.2,.2),(4.6,-1.1)]],'R':[[(0,0),(0,6),(2.6,6),(3.5,4.9),(2.7,3.2),(0,3)],[(1.5,3.1),(3.8,0)]],'S':[[(3.4,5.2),(2.2,6),(.7,5.5),(.5,4.2),(2.9,2.4),(3.4,1.2),(2.4,0),(.9,0),(.1,.9)]],'T':[[(-.1,6),(4.1,6)],[(2,6),(2,0)]],'V':[[(0,6),(2,0),(4,6)]],'X':[[(0,0),(4,6)],[(0,6),(4,0)]],
 '\u03a3':[[(3.6,6),(0,6),(2,3.1),(0,0),(3.8,0)]],'\u039b':[[(0,0),(2,6),(4,0)]],'\u03a0':[[(0,0),(0,6),(4,6),(4,0)]],'\u03a8':[[(2,0),(2,6)],[(0,6),(.2,3.4),(2,2.2),(3.8,3.4),(4,6)]],'\u03a6':[[(2,-.4),(2,6.4)],[(2,5),(.3,4.2),(.3,2),(2,1.1),(3.7,2),(3.7,4.2),(2,5)]],'\u03a5':[[(0,6),(2,3),(4,6)],[(2,3),(2,0)]],'\u03a9':[[(0,0),(1.3,0),(.2,2.6),(.6,5),(2,6),(3.4,5),(3.8,2.6),(2.7,0),(4,0)]],'\u0396':[[(0,6),(3.8,6),(0,0),(3.9,0)]],'\u0397':[[(0,0),(0,6)],[(4,0),(4,6)],[(0,3.1),(4,3.1)]],'\u0393':[[(0,0),(0,6),(3.4,6)]]}
SAME=dict(zip('\u0391\u0392\u0395\u0399\u039a\u039d\u039f\u03a1\u03a4\u03a7','ABEIKNOPTX'))
def words(t): # the strokes of a word and how long it is
    x=0; o=[]
    for ch in t: G=GLYPH[SAME.get(ch,ch)]; o+=[[(a+x,b) for a,b in P] for P in G]; x+=max(a for P in G for a,b in P)+(1.25 if ch in 'LFTVA' else 1.75)
    return o,x-1.7
WINDS=[(0,'\u0392\u039f\u03a1\u0395\u0391\u03a3','AQVILO'),(45,'\u039a\u0391\u0399\u039a\u0399\u0391\u03a3','CAECIAS'),(90,'\u0391\u03a0\u0397\u039b\u0399\u03a9\u03a4\u0397\u03a3','SVBSOLANVS'),(135,'\u0395\u03a5\u03a1\u039f\u03a3','EVRVS'),(180,'\u039d\u039f\u03a4\u039f\u03a3','AVSTER'),(225,'\u039b\u0399\u03a8','AFRICVS'),(270,'\u0396\u0395\u03a6\u03a5\u03a1\u039f\u03a3','FAVONIVS'),(315,'\u03a3\u039a\u0399\u03a1\u03a9\u039d','CORVS')]
def winds():
    """The compass in the middle of the dome, seen from below: eight winds with their Greek and Latin names. u goes with the world's +x, v with +z; bearing = 225 degrees + the angle from +x towards +z."""
    from PIL import ImageDraw
    s=1024; q=3; S_=s*q; R=S_/2; im=Image.new('RGB',(S_,S_)); d=ImageDraw.Draw(im); col=lambda c:tuple(int(v*255) for v in hexc(c)); at=lambda r,a:(R+r*R*math.cos(a),R-r*R*math.sin(a)); disc=lambda r,c:d.ellipse([R-r*R,R-r*R,R+r*R,R+r*R],fill=col(c))
    d.rectangle([0,0,S_,S_],fill=col('#24486f')); disc(.995,'#24486f'); disc(.965,'#d8b05a'); disc(.95,'#7d2f20'); disc(.90,'#e6d8b6')
    for i,(b,g,l) in enumerate(WINDS):
        a=math.radians(b-225); w=math.pi/8; P=[at(0,0)]+[at(.66,a-w+2*w*k/16) for k in range(17)]; d.polygon(P,fill=col('#2f5f8f' if i%2 else '#4f8472'))
        for sd in (-1,1): P=[at(.05,a),at(.30,a+sd*.155),at(.385,a)]; d.polygon(P,fill=col('#e0c078' if sd>0 else '#a8763a')) # a ray
        d.line([at(0,0),at(.9,a+w)],fill=col('#e6d8b6'),width=int(.007*S_)//1)
        for t,r0,h,c in ((g,.605,.125,'#efe2c0'),(l,.855,.115,'#6e2519')):
            G,ln=words(t); k=h/6; k=min(k,(2*w*(r0-h/2)*.84)/ln) # shorter letters for the longest names
            for st in G:
                for (x0,y0),(x1,y1) in zip(st,st[1:]):
                    for m in range(61):
                        x_,y_=x0+(x1-x0)*m/60,y0+(y1-y0)*m/60; rr=r0-(h-6*k)/2-y_*k; an=a+(x_-ln/2)*k/(r0-h/2); X_,Y_=at(rr,an); e=S_*.0056*min(1,k/(h/6)+.12); f=an+2.45 # the brush is broad and held askew
                        d.polygon([(X_+e*(1.0*math.cos(q_)*math.cos(f)-.42*math.sin(q_)*math.sin(f)),Y_-e*(1.0*math.cos(q_)*math.sin(f)+.42*math.sin(q_)*math.cos(f))) for q_ in np.arange(0,6.28,.7)],fill=col(c))
    for r_ in (.66,.9): d.ellipse([R-r_*R,R-r_*R,R+r_*R,R+r_*R],outline=col('#7d2f20'),width=int(.006*S_))
    disc(.075,'#d8b05a'); disc(.055,'#a8763a'); im.resize((s,s),Image.LANCZOS).save(f'{SRC}/fresco/gen_winds.png'); fresco_('winds','gen_winds.png',(s,s),1.9)
def grain():
    """Threshed wheat seen close, a few husks in it. .16 m a repeat; larger and browner it serves for beans."""
    s=1024; r=np.random.default_rng(531); px=.16/s; H=np.full((s,s),-.003,np.float32); C=np.zeros((s,s,3),np.float32); C[:]=hexc('#4a3418'); f1,f2=noise(s,1.8,532),noise(s,.9,533); pal=[hexc(q) for q in ('#c99a55','#b9853f','#d6ad6b','#a97636','#c48f4b','#dcb97e')]
    for i in range(5200):
        cx,cy=r.uniform(0,s,2); L=r.uniform(17,23); w=L*r.uniform(.42,.52); base=r.uniform(-.0025,.0025); ang=r.uniform(0,6.28); col=pal[r.integers(len(pal))]*r.uniform(.8,1.15); R=L+2; X,Y=np.meshgrid(np.arange(int(cx-R),int(cx+R)+1),np.arange(int(cy-R),int(cy+R)+1)); ix,iy=X%s,Y%s; X=X-cx; Y=Y-cy; a=X*np.cos(ang)+Y*np.sin(ang); b=-X*np.sin(ang)+Y*np.cos(ang); e=(np.abs(a)/L)**2.3+(np.abs(b)/w)**2; dome=np.sqrt(np.clip(1-e,0,1)); crease=np.exp(-(b/1.6)**2)*(np.abs(a)<L*.8)*(i%2); h=base+dome*w*px*.9-crease*.0004; k=(e<1)&(h>H[iy,ix]); c=col*(.55+.5*dome[...,None])*(1-.35*crease[...,None]); H[iy[k],ix[k]]=h[k]; C[iy[k],ix[k]]=c[k]
    G=nd.gaussian_filter(H,9,mode='wrap'); ao=np.clip(1-(G-H)*260,.2,1); save('grain',C*(1+.05*f1+.04*f2)[...,None]*(.5+.5*ao[...,None]),normal(nd.gaussian_filter(H,.8,mode='wrap'),px),(ao,.72,.5))
J2.update(grain=grain,net=net,aviarywall=aviarywall,winds=winds,lawn=lambda:scan2('lawn','leafy_grass',(.40,.40,.22),.8,even=.75,rough=.95,lift=1.1),loam=lambda:scan2('loam','farm_soil',(.42,.325,.235),.75,even=.8,rough=.95,lift=1.2),
 duff=lambda:scan2('duff','dry_decay_leaves',(.43,.33,.21),.62,even=.7,rough=.85),walk=lambda:scan2('walk','gravel_floor_02',(.64,.575,.475),.6,even=.6,rough=.92,lift=1.15))
def go(n): J2[n](); return n
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: print(*ex.map(go,sys.argv[1:] or list(J2)))
