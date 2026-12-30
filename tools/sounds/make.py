"""Turns the raw recordings in sources/sounds/raw into the finished sounds in public/house/sounds, plus sounds.json (where each take starts and how long it is).
Loops are written with a little of themselves before and after, so start..start+length is seamless wherever a decoder puts the first sample.
Usage: python3 tools/sounds/make.py [id ...]   (no ids: everything)"""
import json,os,subprocess,sys,tempfile,warnings,numpy as np
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt,resample_poly,stft,istft,fftconvolve
from fractions import Fraction
warnings.filterwarnings('ignore'); R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'); S=R+'/sources/sounds/raw/'; V=R+'/sources/voices/takes/'; O=R+'/public/house/sounds/'; os.makedirs(O,exist_ok=True); T=tempfile.mkdtemp(); SR=44100; PAD=.15; GAP=.12
db=lambda v:10**(v/20)
def filt(x,f,kind,n=2): return sosfiltfilt(butter(n,np.array(f)/(SR/2),kind,output='sos'),x,axis=0)
@lru_cache(None)
def load(name,voice=False):
    w=f'{T}/raw-{name}.wav'; subprocess.run(['afconvert','-f','WAVE','-d','LEI16@44100',(V if voice else S)+name+'.mp3',w],check=True); r,x=wavfile.read(w); x=x.astype(np.float32)/32768; return x if x.ndim>1 else np.stack([x,x],1)
@lru_cache(None)
def mono(name,hp=70,clean=12):
    """mono, without rumble, and with the steady hiss turned down by `clean` dB"""
    x=load(name); a,b=x[:,0],x[:,1]; m=(a+b)/2; m=a if np.sqrt((m**2).mean())<.35*np.sqrt((a**2).mean()) else m; m=filt(m,hp,'high',3)
    if clean:
        _,_,Z=stft(m,SR,nperseg=1024,noverlap=768); P=np.abs(Z); N=np.percentile(P,20,axis=1,keepdims=True)*1.5; G=np.clip((P**2-(N*1.6)**2)/(P**2+1e-12),0,1)**.5; k=np.ones((3,3))/9; G=fftconvolve(np.pad(G,1,'edge'),k,'valid'); G=db(-clean)+(1-db(-clean))*np.clip(G,0,1); _,m=istft(Z*G,SR,nperseg=1024,noverlap=768); m=m[:len(x)]
    return m.astype(np.float32)
def pitch(x,p):
    if abs(p-1)<.002: return x
    f=Fraction(1/p).limit_denominator(60); return resample_poly(x,f.numerator,f.denominator,axis=0)
def fades(x,a=.004,b=.02):
    x=x.copy(); a=min(int(a*SR),len(x)//3); b=min(int(b*SR),len(x)//2); w=np.sin(np.linspace(0,np.pi/2,a))**2; v=np.cos(np.linspace(0,np.pi/2,b))**2; x[:a]*=w if x.ndim<2 else w[:,None]; x[-b:]*=v if x.ndim<2 else v[:,None]; return x
def cut(name,a,b,p=1,g=0,fi=.004,fo=.03,hp=70,lp=0,clean=12):
    x=mono(name,hp,clean)[int(a*SR):int(b*SR)]; x=filt(x,lp,'low') if lp else x; return fades(pitch(x,p),fi,fo)*db(g)
def loud(x):
    """how loud the loudest 60 ms are to the ear, in dB"""
    m=x if x.ndim<2 else x.mean(1); y=filt(m,120,'high',1); y=y+.6*filt(y,1500,'high',1); n=int(.06*SR); y=np.pad(y,(0,max(0,n-len(y)))); c=np.cumsum(np.concatenate([[0],y**2])); return 10*np.log10(((c[n:]-c[:-n])/n).max()+1e-12)
def limit(x,top):
    a=np.abs(x); k=top*.7; y=np.where(a<k,a,k+(top-k)*np.tanh((a-k)/(top-k))); return np.sign(x)*y
def even(ts,top=-4,level=None):
    ls=[loud(t) for t in ts]; ts=[t*db(-l) for t,l in zip(ts,ls)]; pk=np.median([np.abs(t).max() for t in ts]); return [limit(t*db(top)/pk*.99,db(top)) for t in ts]
# ---- loops: everything is laid round a circle of the loop's length, so the end always runs into the beginning
def ring(L,ch=1): return np.zeros((int(L*SR),ch) if ch>1 else int(L*SR),np.float32)
def put(r,x,t,g=0):
    i=(int(t*SR)+np.arange(len(x)))%len(r); np.add.at(r,i,x*db(g)); return r
def extend(x,L,seg,xf,seed=1,match=True,swap=False):
    """fills L seconds with overlapping stretches of x (seconds: seg long, xf of crossfade)"""
    r=ring(L,x.shape[1] if x.ndim>1 else 1); n=max(1,round(L/(seg-xf))); step=L/n; k=int((step+xf)*SR); f=int(xf*SR); room=len(x)-k; assert room>=0,('too short',len(x)/SR,step+xf); rng=np.random.default_rng(seed); w=np.ones(k); w[:f]=np.sin(np.linspace(0,np.pi/2,f)); w[-f:]=np.cos(np.linspace(0,np.pi/2,f)); ref=np.sqrt((x**2).mean()); off=(rng.permutation(n)+rng.random(n)*.5)/max(1,n-.5)
    for i in range(n):
        o=int(off[i]*room); s=x[o:o+k]; s=s*(ref/np.sqrt((s**2).mean()))**.7 if match else s; s=s[:,::-1] if swap and i%2 else s; put(r,s*(w if x.ndim<2 else w[:,None]),i*step)
    return r
def beats(L,evs): 
    r=ring(L)
    for t,x,g in evs: put(r,x,t,g)
    return r
def level(x,goal,top=-4,squash=11):
    """brings a loop to the wished level, measured only while something sounds; hard single knocks are held down a little, never more than `squash` dB"""
    m=x**2 if x.ndim<2 else (x**2).mean(1); h=2205; n=len(m)//h; e=m[:n*h].reshape(n,h).mean(1); on=e[e>e.max()*db(-60)]; on=on[on>on.mean()*.02]; g=min(db(goal)/np.sqrt(on.mean()),db(top+squash)/np.abs(x).max()); return limit(x*g,db(top))
def far(x,lp=1800,len_=.5,seed=3):
    """a sound from a long way off: dull and a little smeared"""
    n=int(len_*SR); h=np.random.default_rng(seed).normal(size=n)*np.exp(-np.arange(n)/SR*9); h/=np.sqrt((h**2).sum()); y=np.concatenate([x,np.zeros(n)]); return fades(filt(.5*y+.6*fftconvolve(y,h)[:len(y)],lp,'low'),.01,.1)
def wide(x,pan): return np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)
def swell(L,seed,depth,k=(1,2,3)):
    t=np.arange(int(L*SR))/SR; rng=np.random.default_rng(seed); return db(sum(depth/len(k)*np.sin(2*np.pi*(q*t/L+rng.random())) for q in k))[:,None]
rn=lambda s:np.random.default_rng(s)
def soft(x): return x*np.hanning(len(x))**.7
def strokes(L,n,cuts,seed,jit=.06,gj=2,pj=.04,skip=()):
    g=rn(seed); r=[]
    for i in range(n):
        if i in skip: continue
        c=cuts[i%len(cuts)] if i<len(cuts) else cuts[int(g.integers(len(cuts)))]; x=c() if callable(c) else c; r.append(((i+g.uniform(-jit,jit))*L/n+.02,pitch(x,1+g.uniform(-pj,pj)),g.uniform(-gj,gj)))
    return beats(L,r)
C=cut; norm=lambda x,l=-20:x*db(l-loud(x))
AIR,WORK=-30,-24
def air_day(): x=filt(load('air-day'),90,'high'); return filt(extend(x,20,21.4,1.4),12000,'low')
def air_land():
    x=filt(load('air-land'),140,'high'); x=x+.35*filt(x,900,'low')-.3*filt(x,7000,'high'); r=extend(x,20.6,11.3,1,swap=True)*swell(20.6,4,3); a=20*np.log10(np.sqrt((r**2).mean())); k=far(mono('lark',900)[int(.05*SR):int(3.4*SR)],6500,.25)
    for t,p,g,q in ((2.5,1,0,-.35),(5.6,.97,-1.5,-.2),(13.2,1.03,-3,.1)): put(r,wide(norm(soft(pitch(k,p)),a+g+5),q),t)
    return filt(r,9000,'low')
def air_dawn():
    x=filt(load('air-dawn'),110,'high'); r=extend(x,21,11.9,1.4,seed=2,swap=True); a=np.sqrt((r**2).mean()); q=lambda y,g:norm(y,20*np.log10(a)+g)
    r=filt(r,11000,'low'); put(r,wide(q(far(mono('cock-2')[:int(2.95*SR)],2200),1),-.6),8.2); put(r,wide(q(far(pitch(mono('cock')[:int(1.5*SR)],.94),1500),-3),.7),17.2); put(r,wide(q(far(mono('thrush')[int(2.55*SR):int(3.9*SR)],5000,.3),0),.4),13.2); return r
def air_night():
    x=filt(load('air-night'),200,'high'); r=extend(x,21,7.4,.4,seed=5,swap=True)*swell(21,8,1.5); r=filt(r,11000,'low'); a=20*np.log10(np.sqrt((r**2).mean())); o=lambda y,g:norm(y,a+g)
    put(r,wide(o(far(C('owl',.3,1.3,fo=.1),1600),-2),-.5),5.5); put(r,wide(o(far(C('owl-2',.92,1.6,fo=.1),2600),-6),.65),14.6); return r
def air_wind(): x=filt(load('air-wind'),110,'high'); r=extend(x,21,7.6,.6,seed=7,swap=True); return filt((r+.5*filt(r,2500,'high')*swell(21,3,7))*swell(21,11,4.5),9000,'low')
def hearth(): x=mono('hearth',140,10); return extend(x,10.6,5.8,.5,match=False)
def furnace():
    x=mono('furnace',45,0)[int(.2*SR):int(4.35*SR)]; r=extend(x,9,4,1); r=r+5*filt(r,220,'high',1); c=extend(filt(mono('hearth',140,10),1100,'low'),9,5,.5,3); return r/np.sqrt((r**2).mean())+.35*c/np.sqrt((c**2).mean())
def flies():
    b=mono('flies-stable',110,6)[int(.65*SR):int(4.1*SR)]; r=ring(12)
    for t,p,l,g in ((.3,1.08,2.4,0),(4.4,.96,1.6,-4),(7.6,1.16,2.9,-2)): y=pitch(b,p)[:int(l*SR)]; y=y*np.hanning(len(y))**1.3*(1+.35*np.sin(np.arange(len(y))/SR*9)); put(r,norm(y,-20+g),t)
    for t,g in ((2.9,-9),(6.3,-7),(10.8,-10)): put(r,norm(C('step-grass',2.5,3.0,.9,fi=.12,fo=.2,lp=6000,hp=300),-20+g),t)
    bed=extend(filt(mono('flies-stable',200,0)[int(4.2*SR):],[300,6000],'band'),12,.75,.2,4); return r+bed*db(-46)/np.sqrt((bed**2).mean())
def cart(): return extend(mono('cartwheels',55,6)[int(.25*SR):int(4.2*SR)],9.6,3.8,.6,2)
def chop():
    c=[C('chop',1.0,1.3),C('chop',2.25,2.5),C('chop',4.1,4.4),C('chop',.05,.25,g=2)]; c=[norm(x) for x in c]; g=rn(3); ts=[.02,.74,1.5,2.2,3.5,4.2,4.98,5.7,6.42,7.75,8.5]; return beats(9.4,[(t+g.uniform(0,.05),pitch(c[int(g.integers(4))],1+g.uniform(-.05,.05)),g.uniform(-3,1)) for t in ts])
def loom():
    sh=norm(C('loom',.08,.5,fi=.05,fo=.12,hp=150),-24); be=norm(C('loom',4.7,5.7,fi=.05,fo=.2,hp=110),-19); th=norm(C('loom',3.85,4.45,fi=.05,fo=.15,hp=110),-21); w=norm(C('grab',2.46,2.8,1.25,lp=2500),-31); w2=norm(C('grab',2.52,2.8,1.45,lp=2500),-33); r=[]; g=rn(5)
    for i in range(4):
        t=i*3+g.uniform(0,.12)
        for dt,x,q in ((.05,sh,0),(.62,w,0),(.8,w2,-2),(1.2,be if i%2 else th,0),(2.05,w2,1),(2.3,w,-3)): r.append((t+dt+g.uniform(-.04,.04),pitch(x,1+g.uniform(-.05,.05)),q+g.uniform(-2,1)))
    return beats(12,r)
def knead():
    a=[norm(C('knead',.08,.5,fi=.08,fo=.15,hp=160,clean=18),-23),norm(C('knead',1.75,2.15,fi=.08,fo=.15,hp=160,clean=18),-23),norm(filt(C('tread',.55,1.3,.85,fi=.15,fo=.3),1600,'low'),-24),norm(C('cloth',.35,.9,.8,fi=.12,fo=.2,lp=1300),-25)]; sl=norm(C('knead',3.03,3.35,fo=.08),-17); r=[]; g=rn(9)
    for i in range(10): r.append((i*1.02+g.uniform(0,.08),pitch(a[(i*2+i//4)%4],1+g.uniform(-.06,.06)),g.uniform(-2,1)))
    for t,p in ((3.62,1),(8.7,.93),(9.35,1.05)): r.append((t,pitch(sl,p),0 if t<9 else -5))
    return beats(10.2,r)
def stir():
    a=C('stir',.9,1.7); b=C('stir',2.55,3.5); c=C('stir',3.58,4.35); s=norm(filt(C('mill',2.6,3.7,.8,fi=.3,fo=.4),[250,1800],'band'),-33); s=soft(s)*db(-5); r=[(.2,a,0),(2.3,b,-1),(4.4,pitch(c,.97),0),(5.9,pitch(a,.95),-2),(7.8,pitch(b,1.04),-3)]; r+=[(t,pitch(s,p),0) for t,p in ((1.1,1),(3.3,.93),(5.1,1.05),(6.9,.97),(8.9,1))]; return beats(9.8,r)
def stylus():
    x=[(.12,.78),(1.0,1.9),(2.25,3.05),(3.45,4.35),(1.5,1.92)]; c=[C('stylus',a,b,fi=.02,fo=.06,hp=500,clean=14) for a,b in x]; return beats(11,[(.2,c[0],0),(1.4,c[1],0),(3.0,c[2],0),(4.7,c[3],0),(6.4,pitch(c[4],1.06),0),(7.1,pitch(c[0],.95),0),(8.6,pitch(c[2],1.05),-1),(9.7,pitch(c[4],.94),0)])
def feed():
    x=mono('feed-birds',160,8); r=extend(x,10,5.35,.35,2,match=False); h=[C('hen',.46,.75,.9),C('hen',1.3,1.6,.86)]; a=loud(r); g=rn(2)
    for t in (1.1,1.55,3.6,6.0,6.5,6.95,9.1): put(r,norm(pitch(h[int(g.integers(2))],1+g.uniform(-.06,.04)),a-7+g.uniform(-4,0)),t)
    return r
def eating(): return beats(12,[(.4,norm(C('eating',.14,.75,fo=.15),-24),0),(2.7,norm(C('eating',1.6,2.0),-29),0),(4.3,norm(C('grab',2.46,2.8,1.1),-28),0),(5.9,norm(C('eating',3.38,3.6,1.03,hp=400,fo=.1,clean=18),-36),0),(6.8,norm(C('eating',.3,.75,.94,fo=.15),-26),0),(8.6,norm(C('eating',1.6,2.0,.92),-28),0),(9.1,norm(C('eating',1.62,2.0,1.08),-32),0),(10.6,norm(C('grab',2.5,2.8,.92,lp=3000),-29),0)])
def shears():
    c=[norm(C('shears',a,b)) for a,b in ((1.0,1.3),(2.26,2.5),(3.04,3.5),(4.37,4.5))]; lf=norm(soft(C('pick',.9,1.6,hp=600)),-36); return beats(9.2,[(.05,c[0],0),(1.35,c[1],-2),(2.3,c[2],0),(3.9,pitch(c[0],1.05),-1),(4.75,pitch(c[1],.95),0),(6.3,pitch(c[2],1.04),-2),(7.4,pitch(c[3],.97),0),(8.2,pitch(c[0],.94),-2),(.3,lf,0),(2.5,lf,-2),(4.9,pitch(lf,1.1),0),(7.6,pitch(lf,.9),-1)])
def tread(): c=[norm(C('tread',a,b,fi=.06,fo=.25,hp=110)) for a,b in ((.5,1.55),(1.75,2.95),(3.92,4.7))]; return strokes(9.6,9,c,4,.05,1.5,.06)
def press(): a=C('press',.25,3.9,fi=.1,fo=.2,hp=60); b=C('press',3.55,5.3,fi=.1,fo=.2,hp=60); return beats(12,[(.3,a,0),(4.6,pitch(b,.92),0),(6.7,pitch(a,.88),-2),(11.0,pitch(b,1.06),-5)])
def murmur():
    """the villa's own speakers, many at once, through a wall: only the tune of talk is left, no words"""
    r=ring(12); g=rn(6)
    for i,n in enumerate(('p_owner','p_lady','p_steward','p_carter','p_cook','p_overseer','p_gardener','p_vilica')):
        x=load(n,True).mean(1); a=int(g.uniform(1,max(1.1,len(x)/SR-7))*SR); y=x[a:a+int(5.6*SR)]; y=y/np.sqrt((y**2).mean()+1e-9); put(r,fades(y,.5,.5),i*1.5+g.uniform(0,.6),g.uniform(-5,0))
    r=np.tile(r,3); n=int(.35*SR); h=g.normal(size=n)*np.exp(-np.arange(n)/SR*14); h/=np.sqrt((h**2).sum()); r=.3*r+fftconvolve(r,h)[:len(r)]; r=filt(filt(r,430,'low',4),110,'high'); k=int(12*SR); return r[k:2*k]
steady=lambda n,a,b,L,seg,xf,hp=90,clean=0,seed=1:(lambda:extend(mono(n,hp,clean)[int(a*SR):int(b*SR)],L,seg,xf,seed))
def swp(): return strokes(9.6,8,[norm(C('sweep',a,b,fi=.1,fo=.2,hp=250,clean=16)) for a,b in ((1.7,2.22),(3.64,4.12),(4.45,4.98))],3,.05,1.5,.05)
def rak(): return strokes(10,8,[norm(C('rake',a,b,fi=.03,fo=.1,hp=150)) for a,b in ((.27,.85),(1.5,1.92),(3.13,3.85),(4.3,4.62))],3,.05,2,.05)
def ho(): h=[norm(C('hoe',1.05,1.75,fo=.2,hp=80)),norm(C('hoe',4.08,4.95,fo=.2,hp=80))]; d=norm(soft(C('hoe',2.0,2.65,hp=120,clean=16)),-34); return beats(10.4,[(.1,h[0],0),(1.0,d,0),(2.2,h[1],-1),(3.2,pitch(d,.94),0),(4.3,pitch(h[0],.95),-1),(6.3,pitch(h[1],1.05),0),(7.2,pitch(d,1.06),0),(8.4,pitch(h[0],1.04),0),(9.3,d,-2)])
def drg(): return extend(mono('drag',60,0)[int(.75*SR):int(3.45*SR)],4,2.45,.45,2)
LOOPS={'air-dawn':(air_dawn,AIR),'air-day':(air_day,AIR),'air-land':(air_land,AIR),'air-night':(air_night,AIR),'air-wind':(air_wind,AIR),
 'fountain':(steady('fountain',.3,5.45,8.4,5,.8,150),WORK),'trickle':(steady('trickle',.03,4.45,8,4.35,.35,250,8),WORK),'stream':(steady('stream',.25,4.45,8.4,3.4,.6,130),WORK),'hearth':(hearth,WORK),'furnace':(furnace,WORK),'bees':(steady('bees',.35,4.3,9.6,3.8,.6,110,4),WORK),'flies-stable':(flies,WORK),'cartwheels':(cart,WORK),
 'mill':(steady('mill',.03,4.97,9,4.9,.4,60),WORK),'loom':(loom,WORK),'chop':(chop,WORK),'knead':(knead,WORK),'stir':(stir,WORK),'sweep':(swp,WORK),'rake':(rak,WORK),'hoe':(ho,WORK),'tread':(tread,WORK),'press':(press,WORK),'must':(steady('must',.72,2.9,9,2.15,.35,110,4),WORK),'brush':(steady('brush',.35,3.85,9.3,3.4,.3,140,8),WORK),'stylus':(stylus,WORK),'shears':(shears,WORK),'feed-birds':(feed,WORK),'eating':(eating,WORK),'murmur':(murmur,WORK),'drag':(drg,WORK)}
def K(name,*cs,**kw): return lambda:[C(*( (c[0],)+c[1:3] if isinstance(c[0],str) else (name,)+c[:2]),**{**kw,**(c[-1] if isinstance(c[-1],dict) else {})}) for c in cs]
P=lambda p,**k:{'p':p,**k}
def knocks():
    k=[norm(C('knock',a,b,fo=.05)) for a,b in ((1.87,2.3),(3.38,3.8),(4.29,4.48))]; o=[]
    for ts,ps in (((0,.34,.69),(1,1.02,.98)),((0,.38,.74),(.97,1,.95)),((0,.3,.62),(1.03,.99,1.01))): r=np.zeros(int(1.4*SR),np.float32); [r.__setitem__(slice(int(t*SR),int(t*SR)+len(x)),r[int(t*SR):int(t*SR)+len(x)]+x) for t,x in ((t,pitch(k[(i+len(o))%3 if i<2 else (i+len(o))%2],p)*db((-2,0,1)[i])) for i,(t,p) in enumerate(zip(ts,ps)))]; o.append(fades(r,.002,.08))
    return o
def flame(up):
    f=mono('furnace',45,0)[int(.4*SR):]; c=mono('hearth',600,12); o=[]
    if up:
        for s,l,p in ((0,.75,2.2),(1.7,.6,2.5)): y=pitch(f[int(s*SR):],p)[:int(l*SR)]; y=filt(y+3*filt(y,500,'high',1),110,'high'); t=np.linspace(0,1,len(y)); y=norm(y*(t/.22)**2*np.exp(2*(1-t/.22)),-22); q=norm(c[int((1.35+s)*SR):int((1.35+s)*SR)+len(y)],-27); o.append(fades(y+q*np.exp(-t*3),.02,.15))
    else:
        for a,b,p in ((.76,1.25,1),(.79,1.3,.88)): o.append(cut('snuff',a,b,p,fi=.03,fo=.25,hp=700))
    return o
def clap():
    x=mono('clap',120,8)[int(.36*SR):int(5.75*SR)]; y=np.concatenate([x[int(2.85*SR):int(4.7*SR)],x[int(.02*SR):int(2.78*SR)]]); return [fades(x[:int(5*SR)],.004,.5),fades(pitch(y,.965),.004,.6)]
def pick():
    a=norm(C('pick',.4,1.15,fi=.05,fo=.25,hp=250)); s=norm(C('shears',1.02,1.2,1.15,lp=7000),-25); b=norm(C('pick',.55,1.25,fi=.05,fo=.25,hp=250)); o=[]
    for r,p,t in ((a,1,.26),(b,1.07,.15),(a,.93,.31),(b,.96,.17)): y=pitch(r,p).copy(); z=pitch(s,p); i=int(t*SR); y[i:i+len(z)]+=z[:len(y)-i]; o.append(y)
    return o
def sit():
    """the wood giving under the weight, with a rustle of wicker over it"""
    w=norm(C('sit-2',1.88,2.62,fi=.02,fo=.15)); q=norm(soft(C('sit',1.3,2.3,hp=200,clean=16)),-27); o=[]
    for p,t,g in ((1,.12,0),(.9,.2,-2),(1.12,.05,1)): y=pitch(q,2-p)*db(g); z=pitch(w,p); r=np.zeros(max(len(y),int(t*SR)+len(z)),np.float32); r[:len(y)]+=y; r[int(t*SR):int(t*SR)+len(z)]+=z; o.append(r)
    return o
bell=dict(hp=250,lp=3200,fo=.15,clean=16)
TAKES={'step-stone':K('step-stone',(.42,.62),(.78,1.05),(1.16,1.45),(1.89,2.2),(2.67,3.0),(3.29,3.58),(3.82,4.1),(4.6,4.92),fi=.008,fo=.05,hp=90),
 'step-gravel':K('step-gravel',(.72,1.12),(1.44,1.88),(3.26,3.62),(.86,1.3),(1.52,1.98),(3.26,3.6,P(.93)),(.74,1.15,P(1.08)),(1.44,1.84,P(1.09)),fi=.015,fo=.12,hp=110),
 'step-earth':K('step-earth',(1.15,1.5),(2.12,2.48),(3.02,3.36),(3.77,4.0),(1.15,1.48,P(.93)),(2.12,2.44,P(1.08)),(3.02,3.34,P(.94)),(3.77,4.0,P(.92)),fi=.008,fo=.1,hp=80),
 'step-grass':K('step-grass',(.37,.8),(.92,1.4),(2.13,2.52),(2.5,2.9),(3.25,3.62),(3.52,3.9),(.37,.78,P(1.08)),(2.13,2.5,P(.92)),fi=.02,fo=.14,hp=160),
 'step-wood':K('step-wood',(1.13,1.42),(2.36,2.66),(3.35,3.5),(1.13,1.4,P(.94)),(2.36,2.62,P(1.07)),(3.35,3.5,P(.93)),fi=.004,fo=.07),
 'step-water':K('step-water',(.96,1.5),(1.18,1.72),(1.42,2.0),(1.2,1.8,P(.9)),fi=.02,fo=.18,hp=120),
 'hoof':K('hoof',(.5,.8),(.97,1.25),(2.28,2.56),(2.63,2.92),(3.01,3.32),(3.34,3.5),fo=.09,hp=45),
 'door-open':K('door-open',(1.02,2.38),(2.4,3.95),(1.02,3.95,P(.93)),fi=.02,fo=.12,hp=55),'door-shut':K('door-shut',(1.42,3.45),(2.74,3.45),(1.42,3.45,P(.93)),fi=.02,fo=.2,hp=45),
 'bar':K('bar',(.22,2.35),(1.05,2.35,P(.94)),fi=.04,fo=.2,hp=55),'knock':knocks,'pour':K('pour',(2.45,4.62),(2.45,4.2,P(1.06)),(2.7,4.62,P(.95)),fi=.05,fo=.15,hp=200),
 'sip':K('sip',(.28,.62),(1.42,1.78),fi=.03,fo=.1,hp=200,clean=16),'bite':K('bite-2',(.4,.85),(1.18,1.72),(.4,.85,P(.92)),(1.18,1.72,P(1.08)),fi=.04,fo=.12,hp=160,clean=14),'light':lambda:flame(1),'snuff':lambda:flame(0),'clap':clap,
 'sit':sit,'grab':K('grab',(2.46,2.82),(2.52,2.82,P(1.12)),('eating',1.6,1.95),fo=.1,hp=120),
 'drop-wood':K('drop-wood',(1.02,1.255),(1.27,1.98),(2.55,2.98),fo=.08,hp=60),'drop-pot':K('drop-pot',(0,.42),(.9,1.42),(.9,1.42,P(.9)),fi=.001,fo=.12,hp=60),'drop-metal':K('drop-metal',(0,.85),(0,.8,P(.88)),(0,.8,P(1.13)),fi=.001,fo=.3,hp=90),'drop-soft':K('drop-soft',(1.76,2.4),(1.76,2.35,P(.9)),(1.76,2.35,P(1.1)),fo=.2,hp=60),
 'grapes':K('grapes',(.25,1.95),(2.0,3.15),fi=.1,fo=.3,hp=110),'pick':pick,'splash':K('splash',(.6,1.5),(1.93,2.62),(.95,1.75,P(.94)),fi=.01,fo=.2,hp=130),'creak':K('creak',(.1,.45),('press',3.0,4.0,P(.92)),(1.38,1.95),('press',.3,1.15,P(1.1)),fo=.12,fi=.02,hp=80),
 'coins':K('coins',(.01,.8),(.84,2.1),fi=.004,fo=.12,hp=300,clean=6),'cloth':K('cloth',(.33,.85),(.92,1.5),(1.85,2.6),fi=.06,fo=.2,hp=90,clean=6),
 'dog-bark':K('dog-bark',(.26,.62),(1.01,1.38),(1.93,2.32),(2.73,3.1),(4.15,4.48),(1.93,2.3,P(.94)),fi=.008,fo=.1),'dog-growl':K('dog-growl',(.02,1.3),(1.45,3.85),fi=.04,fo=.15,hp=55),
 'dog-small':K('dog-small-3',(.85,1.2,P(1.22)),(1.76,2.1,P(1.25)),(2.45,2.8,P(1.2)),(1.76,2.1,P(1.34)),fi=.008,fo=.08,hp=110),
 'sheep':K('sheep',(.7,1.45),(3.15,4.03),(4.88,5.7),(.7,1.45,P(1.12)),(3.15,4.03,P(.92)),(4.88,5.7,P(1.07)),fi=.03,fo=.06,hp=110),'goat':K('goat',('goat',.76,1.25),('goat-2',.52,1.76),('goat-2',2.7,3.27),('goat',.76,1.25,P(.91)),fi=.03,fo=.06,hp=110),
 'sheepbell':K('sheepbell',(.865,1.24,P(.6)),(1.245,1.85,P(.6)),(.865,1.24,P(.66)),(1.245,1.75,P(.55)),**bell),
 'ox':K('ox',(.4,2.85),(3.55,5.35),(3.55,5.35,P(.92)),fi=.12,fo=.12,hp=60),'mule':K('mule',('mule',.38,1.15),('mule-2',.03,1.45),('mule-2',1.6,2.5),fi=.02,fo=.12,hp=70),'hen':K('hen',(.47,.8),(1.31,1.62),(3.4,3.5),(.47,.8,P(.92)),(1.31,1.62,P(1.07)),fo=.05,hp=150),
 'cock':K('cock',('cock-2',.03,2.97),('cock',0,1.58),('cock-2',.03,2.97,P(.94)),fo=.08,hp=150),'dove-coo':K('dove-coo',(.2,1.0),(1.18,1.75),(2.26,3.05),(3.47,4.05),(4.12,4.62),fi=.03,fo=.1,hp=120),'wings':K('wings',(.48,1.0),(1.12,2.05),(2.68,3.35),(3.2,3.95),fi=.02,fo=.15,hp=120),
 'thrush':K('thrush',(0,.95),(2.55,3.95),(6.04,6.99),(2.92,3.95,P(1.07)),(0,.95,P(.94)),(6.25,6.99,P(.95)),fi=.01,fo=.08,hp=700,clean=6),'peacock':K('peacock',(1.47,2.7),(1.47,2.6,P(.94)),(1.47,2.6,P(1.06)),fi=.006,fo=.2,hp=200),
 'duck':K('duck',(.74,1.0),(1.5,1.78),(2.56,2.8),(.74,1.0,P(.92)),(1.5,1.78,P(1.08)),fi=.006,fo=.06,hp=150),'goose-honk':K('goose-honk',(.02,.72),(2.67,3.49),(.02,.72,P(1.09)),(2.67,3.49,P(.92)),(.02,.72,P(.95)),fi=.006,fo=.05,hp=100),'goose-hiss':K('goose-hiss',(.62,1.95),(.95,1.95,P(1.1)),(.62,1.9,P(.9)),fi=.08,fo=.2,hp=350),
 'owl':K('owl',('owl-2',.07,.42),('owl-2',.92,1.6),('owl',.35,1.35),('owl',.35,1.35,P(1.07)),fi=.01,fo=.12,hp=130)}
MUSIC={'music-1':('music-1b',0,82.5),'music-2':('music-2',0,82.5),'music-3':('music-3b',0,82.5)}
def song(k):
    n,a,b=MUSIC[k]; x=filt(load(n).mean(1),60,'high'); e=np.convolve(np.abs(x),np.ones(2205)/2205,'same'); on=np.nonzero(e>db(-46))[0]; i=max(0,on[0]-int(.03*SR)); j=min(on[-1]+int(.15*SR),i+int(83*SR),len(x)); j=max(j,min(len(x),i+int(80.2*SR))); x=fades(x[i:j],.005,1.2 if e[j-1]<db(-38) else 1.5); return limit(x*db(-20)/np.sqrt((x**2).mean()),db(-1.5))
RATE={'air':('-s','0','-b','80000'),'music':('-s','2','-b','48000'),'loop':('-s','3','-u','vbrq','34'),'take':('-s','3','-u','vbrq','52')}
def slim(p):
    """drops the empty block between the index and the sound, and moves the index's pointers to match"""
    b=bytearray(open(p,'rb').read()); i=0; at={}
    while i<len(b): n=int.from_bytes(b[i:i+4],'big'); at.setdefault(bytes(b[i+4:i+8]),(i,n)); i+=n
    if b'free' not in at or at[b'free'][0]>at[b'mdat'][0]: return
    f,n=at[b'free']; m,k=at[b'moov']; q=b.find(b'stco',m,m+k); c=int.from_bytes(b[q+8:q+12],'big')
    for j in range(c): o=q+12+4*j; b[o:o+4]=(int.from_bytes(b[o:o+4],'big')-n).to_bytes(4,'big')
    open(p,'wb').write(b[:f]+b[f+n:])
def write(k):
    if k in LOOPS:
        f,g=LOOPS[k]; x=level(f(),g); p=int(PAD*SR); n=len(x); y=np.concatenate([x[-p:],x,x[:p]]); marks=[[PAD,n/SR]]; kind='air' if k[:4]=='air-' else 'loop'
    elif k in MUSIC: x=song(k); y=np.concatenate([np.zeros(int(.05*SR)),x,np.zeros(int(.05*SR))]); marks=[[.05,len(x)/SR]]; kind='music'
    else:
        ts=even(TAKES[k]()); y=[np.zeros(int(.05*SR))]; marks=[]; at=len(y[0]); kind='take'
        for t in ts: marks.append([at/SR,len(t)/SR]); y+=[t,np.zeros(int(GAP*SR))]; at+=len(t)+int(GAP*SR)
        y=np.concatenate(y)
    w=f'{T}/{k}.wav'; wavfile.write(w,SR,(np.clip(y,-1,1)*32767).astype(np.int16)); m=O+k+'.m4a'; subprocess.run(['afconvert','-f','m4af','-d','aac',*RATE[kind],'-q','127',w,m],check=True); slim(m)
    d=f'{T}/{k}-back.wav'; subprocess.run(['afconvert','-f','WAVE','-d','LEI16@44100',m,d],check=True); z=wavfile.read(d)[1].astype(np.float32)/32768; a=y if y.ndim<2 else y[:,0]; b=z if z.ndim<2 else z[:,0]; q=min(len(a),len(b),SR*20); c=fftconvolve(b[:q],a[:q][::-1]); lag=int(np.argmax(c))-(q-1); lag=0 if abs(lag)>4000 or abs(lag)<8 else lag
    return k,{'loop':k in LOOPS,'takes':[[round(s+lag/SR,4),round(l,4)] for s,l in marks],'gain':1},lag,os.path.getsize(m)
if __name__=='__main__':
    ids=sys.argv[1:] or [*LOOPS,*TAKES,*MUSIC]; J=O+'sounds.json'; notes=json.load(open(J)) if os.path.exists(J) else {}; total=0
    def safe(k):
        try: return write(k)
        except Exception as e: return k,None,repr(e),0
    with ThreadPoolExecutor(6) as ex:
        for k,n,lag,size in ex.map(safe,ids):
            if n is None: print('PROBLEM',k,lag); continue
            notes[k]=n
            if lag: print(k,'starts',lag,'samples late in the decoded file')
    json.dump({k:notes[k] for k in [*LOOPS,*TAKES,*MUSIC] if k in notes},open(J,'w'),separators=(',',':')); print(len(notes),'sounds',round(sum(os.path.getsize(O+k+'.m4a') for k in notes)/1e6,2),'MB')
