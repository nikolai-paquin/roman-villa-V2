"""What the farm shares (zones yard, cells, barns and the pack cart): plaster that has fallen off its rubble, paving, squared timbers, eaves, straw, wicker. `from farm import *` brings lib.py with it.
Small differences from the house: walls are drawn by hand with skin(), so finish_room gets no bands; stone things take a whole stone's face from the fieldstone scan (stonebox, paving)."""
import lib
from lib import *
import numpy as np
FACE={'+z':0,'+x':math.pi/2,'-z':math.pi,'-x':-math.pi/2}
def at(x,z,rot=0,y=0): return here(x,z,rot,y)                 # world metres
def wall(x,z,face,y=0): return here(x,z,FACE[face],y)          # on a wall: x runs along it, z comes out of it
mul=lambda c,q:tuple(a*q for a in c); mix=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b)); clamp=lambda v,a=0.,b=1.:max(a,min(b,v)); ease=lambda a,b,v:(lambda t:t*t*(3-2*t))(clamp((v-a)/(b-a)))
_h={}
def noise(x,z,s=1.,o=0):
    x,z=x/s,z/s; i,j=math.floor(x),math.floor(z); u,v=x-i,z-j; u,v=u*u*(3-2*u),v*v*(3-2*v)
    def h(a,b):
        q=(a,b,o)
        if q not in _h: _h[q]=(math.sin(a*127.1+b*311.7+o*74.7)*43758.5453)%1
        return _h[q]
    return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v
fbm=lambda x,z,s,o=0:noise(x,z,s,o)*.55+noise(x+3.1,z+1.7,s*.47,o+1)*.3+noise(x+5.3,z+9.1,s*.21,o+2)*.15
def pick(g):
    """Everything drawn from here on goes to the kit g instead of the room (for loose pieces); returns the one before."""
    was=lib.k; lib.k=g; globals()['k']=g; return was
@contextmanager
def on(name):
    was=pick(loose(name))
    try: yield
    finally: pick(was)
# Straws, leaves and scratches are too small for a light chart each, so many share one small chart. A face that names a single point of it would never be baked (black in the page):
# here such a face is spread over the chart (or, on a larger one, over a patch round its point), so that something real is baked there.
SPREAD={}
def speck(w=.06,h=.06,dens=.5): c=lib.k.chart(Z,w,h,dens); SPREAD[id(lib.k),c]=(w,h); return c
_plain=lib.Pen.poly
def _spread(k,atlas,mat,pts,uvs,lms,*a,**o):
    c=lms[0]; S_=SPREAD.get((id(k),c[0]))
    if S_ and all(q==c for q in lms):
        w,h=S_; small=max(w,h)<.1; cx,cy,q=(w/2,h/2,.75) if small else (c[1],c[2],.17); m=len(pts); lms=[(c[0],cx+w*q*math.cos(6.28318*i/m+.785),cy+h*q*math.sin(6.28318*i/m+.785)) for i in range(m)]
    return _plain(k,atlas,mat,pts,uvs,lms,*a,**o)
lib.Pen.poly=_spread
def poly(mat,pts,uvs,lms,tint,n,smooth=True):
    """One face; tint may be a list, one for each corner, and stays in step when the face has to be turned round."""
    a=(0,0,0)
    for i in range(1,len(pts)-1): a=V(a,X(S(pts[i],pts[0]),S(pts[i+1],pts[0])))
    if D(a,a)<1e-18: return
    if isinstance(tint,list) and D(a,n)<0: pts,uvs,lms,tint=pts[::-1],uvs[::-1],lms[::-1],tint[::-1]
    lib.k.poly(Z,mat,pts,uvs,lms,tint,n,True,smooth)
def cut(P,f):
    """Cuts a polygon [(a,b)...] where f changes sign: the part where f>0, the rest, and the two ends of the cut."""
    v=[f(*p) for p in P]; A,B,C=[],[],[]
    for i in range(len(P)):
        p,q,u,w=P[i],P[(i+1)%len(P)],v[i],v[(i+1)%len(P)]; (A if u>0 else B).append(p)
        if (u>0)!=(w>0): t=clamp(u/(u-w),.02,.98); m=(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t); A.append(m); B.append(m); C.append(m)
    return A,B,C
def gaps(axis,fixed):
    """The doors and windows in a wall: (from, to, sill, head)."""
    r=[]
    for o in SH['openings']:
        x,z,w,d=o['rect']; a,L,c,t=(x,w,z,d) if axis=='x' else (z,d,x,w)
        if (w<d)==(axis=='z') and c-.06<fixed<c+t+.06: r.append((a,a+L,o.get('sill') or 0,o['head']))
    return r
def lines(a,b,step,*more):
    m=max(1,round((b-a)/step)); K_=sorted({round(q,4) for q in (a,b,*[q for q in more if a<q<b])}); return sorted(K_+[q for q in (a+(b-a)*i/m for i in range(1,m)) if min(abs(q-e) for e in K_)>.05*min(1,step)])

# ---------------------------------------------------------------- walls
def holes_in(blobs,o=0,rough=1.):
    """Where plaster has come off: blobs = (along, y, half width, half height). Below zero inside a hole."""
    def f(a,y):
        m=9.
        for (ba,by,ra,ry) in blobs:
            if abs(a-ba)<ra*1.9 and abs(y-by)<ry*1.9: m=min(m,math.hypot((a-ba)/ra,(y-by)/ry)-1)
        return m+rough*(.95*(fbm(a,y,.55,o+40)-.5)+.5*(noise(a,y,.13,o+44)-.5)) if m<3 else 3.
    return f
def skin(axis,fixed,sg,a0,a1,y0,y1,tint,bare=None,paint=None,size=None,holes=None,mat='limewash',off=.02,stone='fieldstone',stint=lambda a,y:(1,.97,.92),dens=1.,wavy=.011,root=1.,least=.125,seed=0,back=True,at_y=()):
    """A plastered wall face over rubble. tint(a,y) colours the plaster; bare(a,y)<0 = plaster gone, stone showing, with a broken edge; paint=(field, tint2): where the field is <0 a second colour shows (worn paint);
    size(a,y) = the longest a piece may be there; holes = doors and windows; at_y = heights where a painted line needs a clean edge."""
    holes=gaps(axis,fixed) if holes is None else holes; su,sv=SCALE[mat]; tu,tv=SCALE[stone]; ch=lib.k.chart(Z,a1-a0,y1-y0,dens); hid=lib.k.chart(Z,.1,.1,.5); size=size or (lambda a,y:.5); n=(0,0,sg) if axis=='x' else (sg,0,0); u=fixed*.37+seed*.61
    W=lambda a,y,o:(a,y,fixed+sg*o) if axis=='x' else (fixed+sg*o,y,a); O=lambda a,y:off+wavy*2*(fbm(a,y,1.3,seed+60)-.5); L=lambda P:[(ch,a-a0,y-y0) for a,y in P]
    def plaster(P,t):
        if len(P)>2: cy=sum(p[1] for p in P)/len(P); poly(mat,[W(a,y,O(a,y)) for a,y in P],[(a/su+u,y/sv) for a,y in P],L(P),[t(a,y+(cy-y)*.004) for a,y in P],n)
    def leaf(P):
        A,B,C=cut(P,bare) if bare else (P,[],[])
        if len(A)>2:
            if paint: A1,A2,_=cut(A,paint[0]); plaster(A1,tint); plaster(A2,paint[1])
            else: plaster(A,tint)
        if len(B)>2: poly(stone,[W(a,y,.002) for a,y in B],[(a/tu+u*1.3,y/tv) for a,y in B],L(B),[stint(a,y) for a,y in B],n) # only where it shows: behind the plaster it would write its dark over the plaster's light
        if len(C)==2 and math.dist(*C)>1e-4:
            (p,q)=C; ca,cb=[sum(e[i] for e in A)/len(A) for i in (0,1)],[sum(e[i] for e in B)/len(B) for i in (0,1)]; d=S(W(*cb,0),W(*ca,0)); poly(mat,[W(*p,O(*p)),W(*q,O(*q)),W(*q,0),W(*p,0)],[(p[0]/su,p[1]/sv),(q[0]/su,q[1]/sv),(q[0]/su,q[1]/sv+.01),(p[0]/su,p[1]/sv+.01)],[(ch,e[0]-a0,e[1]-y0) for e in (p,q,q,p)],[mul(tint(*e),.8) for e in (p,q,q,p)],d,False)
    def split(p0,q0,p1,q1):
        w,h=p1-p0,q1-q0; m=max(w,h); go=m>size((p0+p1)/2,(q0+q1)/2)*1.02
        if not go and m>least*1.02:
            for f in ([bare] if bare else [])+([paint[0]] if paint else []):
                v=[f(p0+w*i/4,q0+h*j/4)>0 for i in range(5) for j in range(5)]
                if any(v) and not all(v): go=True; break
        if not go: return leaf([(p0,q0),(p1,q0),(p1,q1),(p0,q1)])
        ps=[p0,(p0+p1)/2,p1] if w>.55*m else [p0,p1]; qs=[q0,(q0+q1)/2,q1] if h>.55*m else [q0,q1]
        for a,b in zip(ps,ps[1:]):
            for c,d in zip(qs,qs[1:]): split(a,c,b,d)
    ea=[v for h in holes for v in h[:2]]; ey=[v for h in holes for v in h[2:]]; AL,YL=lines(a0,a1,root,*ea),lines(y0,y1,root,*ey,*at_y)
    for p0,p1 in zip(AL,AL[1:]):
        for q0,q1 in zip(YL,YL[1:]):
            if any(h[0]-1e-3<(p0+p1)/2<h[1]+1e-3 and h[2]-1e-3<(q0+q1)/2<h[3]+1e-3 for h in holes): continue
            split(p0,q0,p1,q1)
            if back: P=[(p0,q0),(p1,q0),(p1,q1),(p0,q1)]; poly(mat,[W(a,y,-.012) for a,y in P],[(a/su+u,y/sv) for a,y in P],[(hid,.05,.05)]*4,[tint(a,y) for a,y in P],n) # behind, so that no crack shows daylight; it must never share the light chart of the wall in front
def limes(base=(1,.955,.87),low=(.6,.46,.33),foot=.4,seed=0,top=3.6,streak=.35,smoke=0.,dirt=.3,dado=None,h=1.1,line=(.24,.13,.1)):
    """Weathered limewash: mud splashed up from the ground, rain streaks from the eaves, big soft stains; indoors smoke. dado = a painted lower part."""
    def t(a,y):
        c=mix(base,mul(base,.74),dirt*2*clamp(fbm(a,y,2.7,seed+3)*1.7-.45)); s=noise(a,y*.13,.37,seed+5)*.6+noise(a,y*.1,.15,seed+6)*.4; c=mul(c,1-streak*clamp(s*2.1-.95)*clamp((y-top+2.6)/2.4))
        if smoke: q=clamp((y-1.)/(top-1.))**1.3*smoke; c=tuple(v*(1-q*e) for v,e in zip(c,(.62,.68,.74)))
        if dado and y<h+.045: c=mul(line if y>h else dado,.72+.5*fbm(a,y,.9,seed+8))
        w=(.62+.75*fbm(a,y*.4,.8,seed+9))*math.exp(-max(0,y)/foot*(1.5-.9*noise(a,0,1.7,seed+10))); return mix(c,low,clamp(w*.92))
    return t
def lampblack(t,lamps):
    """The same colours with the soot of lamps on them: lamps = [(along, height of the flame)...]."""
    def f(a,y):
        c=t(a,y)
        for l,y0 in lamps:
            q=(y-y0)/1.
            if 0<q<1: s=(a-l)/.28; g=.62*math.exp(-(s/(.16+.62*q))**2)*min(1,q*9)*(1-q)**.7; c=tuple(v*(1-g*e) for v,e in zip(c,(.92,.97,1.05)))
        return c
    return f
def room_skin(room,tint,bare=(),paint=None,size=None,top=None,seed=0,near=.25,sides='NSWE',lamps=(),**o):
    """All four walls inside a room. bare = {side: [holes]}; lamps = {side: [(along, height)]}; N is the wall at small z."""
    x0,z0,x1,z1=edges(room); top=top or rooms[room]['ceil']; bare=dict(bare); lamps=dict(lamps); size=size or (lambda a,y:.25 if y<.5 else .5)
    for i,(s,ax,f,sg,a,b) in enumerate((('N','x',z0,1,x0,x1),('S','x',z1,-1,x0,x1),('W','z',x0,1,z0,z1),('E','z',x1,-1,z0,z1))):
        if s not in sides: continue
        L=lamps.get(s,[]); sz=(lambda a_,y,L=L:.125 if any(abs(a_-l)<.45 and yy-.1<y<yy+1. for l,yy in L) else size(a_,y)) if L else size
        skin(ax,f,sg,a,b,-.02,top,lampblack(tint,L) if L else tint,holes_in(bare[s],seed+i) if s in bare else None,paint,sz,seed=seed+i,**o)
# ---------------------------------------------------------------- stone: every piece takes the face of one stone of the scan
FACES=[(.15,.19,.38,.33),(.35,.05,.58,.145),(.66,.055,.87,.15),(.07,.47,.40,.57),(.46,.47,.65,.57),(.70,.47,.89,.565),(.27,.615,.54,.715),(.58,.62,.73,.70),(.10,.76,.29,.86),(.72,.76,.98,.87)]
def stonemap(w,h,r=None):
    """(a,b) in metres from the middle of a stone w x h -> its place on one stone of the scan, never over a joint."""
    r=r or rnd; best=min(FACES,key=lambda f:abs((f[2]-f[0])/(f[3]-f[1])-w/h)*.35+r.random()); u0,v0,u1,v1=best; fx,fy=r.choice((1,-1)),r.choice((1,-1)); q=min((u1-u0)/w,(v1-v0)/h,.62); cu,cv=(u0+u1)/2,1-(v0+v1)/2; return lambda a,b:(cu+a*q*fx,cv+b*q*fy)
def stonebox(lo,hi,tint=(1,.97,.9),bev=.02,skip=(),rough=.006,dens=.6,turn=None,wear=None,shared={}):
    """A squared stone with knocked-off arrises, its sides a little uneven. wear(p) moves a corner point.
    shared = {(axis,sign): (axis,sign)}: a side that is mostly buried in the wall, whose visible lip takes the light of the open side next to it; measured by itself it would come out black."""
    c=[(a+b)/2 for a,b in zip(lo,hi)]; H=[(b-a)/2 for a,b in zip(lo,hi)]; bev=min(bev,min(H)*.6); j={}; T=turn or (lambda p:p); O=T((0,0,0)); NN=lambda n:S(T(n),O)
    def P(a,sg,e1,e2):
        b,d=(a+1)%3,(a+2)%3; p=[0,0,0]; p[a]=sg*H[a]; p[b]=e1*(H[b]-bev); p[d]=e2*(H[d]-bev); q=tuple(p)
        if q not in j: w=[rnd.uniform(-rough,rough) if i==a else rnd.uniform(-bev,bev)*.3 for i in range(3)]; z=tuple(c[i]+p[i]+w[i] for i in range(3)); j[q]=T(wear(z) if wear else z)
        return j[q]
    chs={}; lights={}
    def LT(F,p): # where a point of the stone (each number from -1 to 1) finds the light of side F
        F=shared.get(F,F); a,_=F; b,d=(a+1)%3,(a+2)%3
        if F not in lights: lights[F]=lib.k.chart(Z,2*H[b],2*H[d],dens)
        return (lights[F],H[b]*(1+p[b]),H[d]*(1+p[d]))
    for a in range(3):
        b,d=(a+1)%3,(a+2)%3
        for sg in (1,-1):
            nm=('+' if sg>0 else '-')+'xyz'[a]
            if nm in skip: continue
            up=d if d==1 or (b!=1 and H[b]>H[d]) else b; al=b if up==d else d; M=stonemap(2*H[al],2*H[up]); Q=[(-1,-1),(1,-1),(1,1),(-1,1)]; n=[0,0,0]; n[a]=sg
            f=lambda e1,e2:M(*((e1*H[b],e2*H[d]) if al==b else (e2*H[d],e1*H[b]))); poly('fieldstone',[P(a,sg,*q) for q in Q],[f(*q) for q in Q],[LT((a,sg),tuple(sg if i==a else q[0] if i==b else q[1] for i in range(3))) for q in Q],tint,NN(tuple(n)),False); chs[a,sg]=f
    lt=mul(tint,1.08)
    for a in range(3): # the worn edges
        b,d=(a+1)%3,(a+2)%3
        for sb in (1,-1):
            for sd in (1,-1):
                k1,k2=(b,sb) in chs,(d,sd) in chs
                if not (k1 and k2): continue
                f=chs[b,sb]; F=(b,sb) if b!=1 and (b,sb) not in shared else (d,sd); at_=lambda e:LT(F,tuple(sb if i==b else sd if i==d else e for i in range(3))); q=[P(b,sb,sd,-1),P(b,sb,sd,1),P(d,sd,1,sb),P(d,sd,-1,sb)]; n=[0,0,0]; n[b]=sb; n[d]=sd; poly('fieldstone',q,[f(sd,-1),f(sd,1),f(sd*.93,1),f(sd*.93,-1)],[at_(-1),at_(1),at_(1),at_(-1)],lt,NN(tuple(n)),False)
    for sx in (1,-1):
        for sy in (1,-1):
            for sz in (1,-1):
                if not all(q in chs for q in ((0,sx),(1,sy),(2,sz))): continue
                f=chs[1,sy]; F=(0,sx) if (0,sx) not in shared else (2,sz); poly('fieldstone',[P(0,sx,sy,sz),P(1,sy,sz,sx),P(2,sz,sx,sy)],[f(sz,sx),f(sz*.95,sx),f(sz,sx*.95)],[LT(F,(sx,sy,sz))]*3,lt,NN((sx,sy,sz)),False)
def doorstones(lo,hi):
    """The threshold of a door in a garden wall: two or three thick stones, hollowed where everybody steps."""
    al=0 if hi[0]-lo[0]>hi[2]-lo[2] else 2; L=hi[al]-lo[al]; n=max(2,round(L/.62)); c=[0]+[(i+rnd.uniform(-.16,.16))/n for i in range(1,n)]+[1]; mid=(lo[al]+hi[al])/2
    dip=lambda p:(p[0],p[1]-.016*math.exp(-((p[al]-mid)/(L*.27))**2) if p[1]>lo[1]-.03 else p[1],p[2])
    for a,b in zip(c,c[1:]):
        p,q=list(lo),list(hi); p[al]=lo[al]+a*L+.005; q[al]=lo[al]+b*L-.005; p[1]=lo[1]-.09; q[1]=lo[1]+rnd.uniform(.009,.017); o=2-al; p[o]-=rnd.uniform(.02,.06); q[o]+=rnd.uniform(.02,.06); stonebox(tuple(p),tuple(q),vary((.74,.6,.44),.12),.018,('-y',),.004,.8,wear=dip)
def quoins(x,z,y0,y1,sx,sz,long=.52,short=.3,h=.34,proud=.035,tint=(1,.97,.9)):
    """Squared corner stones, long and short by turns, on an outer corner at x,z that points towards (sx,sz)."""
    m=max(1,round((y1-y0)/h)); h=(y1-y0)/m
    for i in range(m):
        a,b=(long,short) if i%2 else (short,long); a*=rnd.uniform(.88,1.1); b*=rnd.uniform(.88,1.1); g=.006; xs=sorted((x+sx*proud,x-sx*a)); zs=sorted((z+sz*proud,z-sz*b)); stonebox((xs[0],y0+i*h+g,zs[0]),(xs[1],y0+(i+1)*h-g,zs[1]),vary(tint,.12),.02,('-y',) if i==0 else (),dens=.5,shared={(0,-sx):(2,sz),(2,-sz):(0,sx)})
def jambstones(axis,fixed,sg,a,out,y0,y1,long=.42,short=.26,h=.33,proud=.035,deep=.12,tint=(1,.97,.9)):
    """Squared stones up one side of an opening in a wall face; a = the edge of the opening, out = which way the wall goes from it."""
    m=max(1,round((y1-y0)/h)); h=(y1-y0)/m
    for i in range(m):
        w=(long if i%2 else short)*rnd.uniform(.9,1.1); A=sorted((a,a+out*w)); F=sorted((fixed+sg*proud,fixed-sg*deep)); lo,hi=((A[0],F[0]),(A[1],F[1])) if axis=='x' else ((F[0],A[0]),(F[1],A[1])); stonebox((lo[0],y0+i*h+.005,lo[1]),(hi[0],y0+(i+1)*h-.005,hi[1]),vary(tint,.12),.018,(),dens=.5,shared={(0,out):(2,sg)} if axis=='x' else {(2,out):(0,sg)})
def paving(inside,rect,size,tint=lambda x,z:(1,.97,.9),y=lambda x,z:.014,gap=.011,seed=1,ch=None,squash=1.,jit=.42,mat='marble',edge=.016,dens=.8):
    """Stone slabs of many sides, laid close: inside(x,z)>0 = where they lie. squash>1 makes them longer along x."""
    r=random.Random(seed); x0,z0,x1,z1=rect; sx,sz=size*squash,size; nx,nz=math.ceil((x1-x0)/sx)+2,math.ceil((z1-z0)/sz)+2; own=ch is None; ch=ch or (lib.k.chart(Z,x1-x0+2,z1-z0+2,dens),x0-1,z0-1)
    P={(i,j):(x0+(i-.5+(j%2)*.5+r.uniform(-jit,jit))*sx,z0+(j-.5+r.uniform(-jit,jit))*sz) for i in range(-1,nx+1) for j in range(-1,nz+1)}
    for (i,j),(cx,cz) in P.items():
        if i<0 or j<0 or i>=nx or j>=nz or inside(cx,cz)<=0: continue
        C=[(cx-sx*1.2,cz-sz*1.2),(cx+sx*1.2,cz-sz*1.2),(cx+sx*1.2,cz+sz*1.2),(cx-sx*1.2,cz+sz*1.2)]
        for a in range(-2,3):
            for b in range(-2,3):
                if (a or b) and (i+a,j+b) in P: qx,qz=P[i+a,j+b]; dx,dz=qx-cx,qz-cz; l=math.hypot(dx,dz); C,_,_=cut(C,lambda x,z:(l/2-gap/2-((x-cx)*dx+(z-cz)*dz)/l)) if len(C)>2 else (C,0,0)
        if len(C)<3: continue
        R=[]
        for q in range(len(C)): # corners knocked round
            p0,p,p1=C[q-1],C[q],C[(q+1)%len(C)]; l0,l1=math.dist(p0,p),math.dist(p,p1); e=min(.055,l0*.28,l1*.28)
            if l0<.02: continue
            if e<.04: R.append(p); continue
            R+=[(p[0]+(p0[0]-p[0])*e/l0,p[1]+(p0[1]-p[1])*e/l0),(p[0]+(p1[0]-p[0])*e/max(l1,1e-6),p[1]+(p1[1]-p[1])*e/max(l1,1e-6))]
        C=R; m=len(C); gx,gz=sum(p[0] for p in C)/m,sum(p[1] for p in C)/m; I=[(gx+(a-gx)*(1-.022/max(.03,math.hypot(a-gx,b-gz))),gz+(b-gz)*(1-.022/max(.03,math.hypot(a-gx,b-gz)))) for a,b in C]; tx,tz=r.uniform(-.012,.012),r.uniform(-.012,.012); lift=r.uniform(-.004,.004); h=lambda a,b:y(a,b)+lift+(a-gx)*tx+(b-gz)*tz
        w,d=max(p[0] for p in C)-min(p[0] for p in C),max(p[1] for p in C)-min(p[1] for p in C); su,sv=SCALE[mat]; ou,ov=r.random(),r.random(); M=stonemap(w,d,r) if mat=='fieldstone' else (lambda a,b:(a/su+ou,b/sv+ov)); tt=1+r.uniform(-.16,.13); warm=r.uniform(-.06,.06); T=lambda a,b:(lambda c:(c[0]*tt*(1+warm),c[1]*tt,c[2]*tt*(1-warm)))(tint(a,b)); L=lambda a,b:(ch[0],a-ch[1],b-ch[2])
        poly(mat,[(a,h(a,b),b) for a,b in I],[M(a-gx,b-gz) for a,b in I],[L(a,b) for a,b in I],[T(a,b) for a,b in I],E2)
        for q in range(m):
            p,s_,pi,si=C[q],C[(q+1)%m],I[q],I[(q+1)%m]; o=((p[0]+s_[0])/2-gx,0,(p[1]+s_[1])/2-gz); ol=math.hypot(o[0],o[2]) or 1
            poly(mat,[(pi[0],h(*pi),pi[1]),(si[0],h(*si),si[1]),(s_[0],h(*s_)-edge,s_[1]),(p[0],h(*p)-edge,p[1])],[M(e[0]-gx,e[1]-gz) for e in (pi,si,s_,p)],[L(*e) for e in (pi,si,s_,p)],[T(*pi),T(*si),mul(T(*s_),.55),mul(T(*p),.55)],(o[0]/ol*.5,1,o[2]/ol*.5))
    return ch
# ---------------------------------------------------------------- timber
def tube(mat,pts,r,tint=(1,1,1),sides=6,dens=.3,closed=False,caps=True,ch=None):
    """A round bar along any path; r may be a list. ch = one spot of an existing light chart, for things too small for their own."""
    n=len(pts); R=r if isinstance(r,(list,tuple)) else [r]*n; su,sv=SCALE.get(mat,(1,1)); seg=n if closed else n-1; dirs=[N(S(pts[(i+1)%n],pts[(i-1)%n] if closed or i else pts[0]) if closed or i<n-1 else S(pts[-1],pts[-2])) for i in range(n)]; a=N(X(dirs[0],(0,1,0) if abs(dirs[0][1])<.9 else (1,0,0))); F=[]
    for d in dirs: a=N(S(a,K(d,D(a,d)))); F.append((a,X(d,a)))
    L=[0]; [L.append(L[-1]+math.dist(pts[i],pts[(i+1)%n])) for i in range(seg)]; W=6.283*max(R); own=ch is None; ch=lib.k.chart(Z,L[-1],W,dens) if own else ch; u0=rnd.random(); P=lambda i,j:(lambda c,s:V(pts[i%n],V(K(F[i%n][0],R[i%n]*c),K(F[i%n][1],R[i%n]*s))))(math.cos(j/sides*6.283185),math.sin(j/sides*6.283185)); lm=lambda a_,b_:(ch,a_,b_) if own else ch
    for i in range(seg):
        for j in range(sides): m=(j+.5)/sides*6.283185; lib.k.poly(Z,mat,[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],[(u0+L[i]/su,u0+j/sides*W/sv),(u0+L[i+1]/su,u0+j/sides*W/sv),(u0+L[i+1]/su,u0+(j+1)/sides*W/sv),(u0+L[i]/su,u0+(j+1)/sides*W/sv)],[lm(L[i],j/sides*W),lm(L[i+1],j/sides*W),lm(L[i+1],(j+1)/sides*W),lm(L[i],(j+1)/sides*W)],tint,V(K(F[i][0],math.cos(m)),K(F[i][1],math.sin(m))),True,True)
    if caps and not closed:
        for i,e in ((0,-1),(n-1,1)):
            if R[i]>.004: lib.k.poly(Z,mat,[P(i,j) for j in range(sides)],[(u0+R[i]/su*math.cos(j/sides*6.283),u0+R[i]/sv*math.sin(j/sides*6.283)) for j in range(sides)],[lm(L[-1]*(i>0),W/2)]*sides,mul(tint,1.15) if isinstance(tint,tuple) else tint,K(dirs[i],e))
def timber(p,q,w,h,tint=(.8,.72,.62),mat='oldwood',c=.018,up=E2,segs=2,crook=.006,skip=(),dens=.6,ends=True,taper=1.,sag=0.):
    """A beam squared with the axe from p to q: w wide, h high (towards `up`), its corners taken off, never quite straight. skip: 'top','bottom','left','right'."""
    d=N(S(q,p)); L=math.dist(p,q); s=N(X(d,up)); u=X(s,d); s=K(s,1); su,sv=SCALE[mat]; c=min(c,w*.3,h*.3); O=[(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)]; names=['bottom',0,'right',0,'top',0,'left',0]
    if c<=0: O=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]; names=['bottom','right','top','left']
    m=len(O); P=[]
    for i in range(segs+1):
        t=i/segs; e=crook if 0<i<segs else crook*.4; ja,jb=rnd.uniform(-e,e),rnd.uniform(-e,e)-sag*4*t*(1-t); g=1+(taper-1)*t; P.append([V(V(p,K(d,L*t)),V(K(s,(a*g+ja+rnd.uniform(-1,1)*crook*.3)),K(u,b*g+jb))) for a,b in O])
    run=[0]; [run.append(run[-1]+math.dist(O[i],O[(i+1)%m])) for i in range(m)]; ch=lib.k.chart(Z,L,run[-1],dens); u0,v0=rnd.random(),rnd.random()
    for i in range(segs):
        for j in range(m):
            if names[j] in skip: continue
            j2=(j+1)%m; mid=((O[j][0]+O[j2][0])/2,(O[j][1]+O[j2][1])/2); e=(O[j2][1]-O[j][1],O[j][0]-O[j2][0]); n=V(K(s,e[0]),K(u,e[1])); a,b=L*i/segs,L*(i+1)/segs; lib.k.poly(Z,mat,[P[i][j],P[i+1][j],P[i+1][j2],P[i][j2]],[(u0+a/su,v0+run[j]/sv),(u0+b/su,v0+run[j]/sv),(u0+b/su,v0+run[j+1]/sv),(u0+a/su,v0+run[j+1]/sv)],[(ch,a,run[j]),(ch,b,run[j]),(ch,b,run[j+1]),(ch,a,run[j+1])],tint if names[j] else mul(tint,1.14),n)
    if ends:
        for i,e in ((0,-1),(-1,1)): lib.k.poly(Z,'wood_fine',P[i],[(a+u0,b+v0) for a,b in O],[(ch,min(L/2,.16) if i==0 else L-min(L/2,.16),run[-1]*.4)]*m,mul(tint,.95),K(d,e)) # its light is taken a little way in from the end: the last light point of the chart may be empty
def nail(p,n,r=.009,tint=(.32,.29,.27)): # a big hand-made nail head
    n=N(n); a=N(X(n,E2 if abs(n[1])<.9 else E1)); b=X(n,a); ch=lib.k.chart(Z,.02,.02,.1); q=[V(p,V(K(a,r*math.cos(t)*rnd.uniform(.8,1.15)),K(b,r*math.sin(t)))) for t in (0,1.05,2.1,3.14,4.19,5.24)]; top=V(p,K(n,r*.55))
    for i in range(6): lib.k.poly(Z,'bronze',[q[i],q[(i+1)%6],top],[(0,0),(.02,0),(.01,.02)],[(ch,.01,.01)]*3,tint,V(n,S(K(V(q[i],q[(i+1)%6]),.5),p)))
def eave(axis,fixed,sg,a0,a1,ye=3.65,over=.5,slope=.42,step=.56,tint=(.62,.5,.4),fine=True):
    """What is under an overhanging roof: boards and the tails of the rafters. ye = height of the roof's outer edge."""
    Y=lambda d:ye+slope*(over-d); W=lambda a,y,d:(a,y,fixed+sg*d) if axis=='x' else (fixed+sg*d,y,a); m=max(1,round((a1-a0)/step)); su,sv=SCALE['wood_boards']; ch=lib.k.chart(Z,a1-a0,over,.7); d1=over-.012; q=[(a0,0),(a1,0),(a1,d1),(a0,d1)]
    lib.k.poly(Z,'wood_boards',[W(a,Y(d)-.03,d) for a,d in q],[(a/su,d/sv) for a,d in q],[(ch,a-a0,d) for a,d in q],mul(tint,.62),(0,-1,0))
    for i in range(m):
        a=a0+(a1-a0)*(i+.5)/m+rnd.uniform(-.03,.03); t=vary(tint,.2); e=over-rnd.uniform(.035,.06); y0,y1=Y(-.02)-.03-.055,Y(e)-.03-.055; timber(W(a,y0,-.02),W(a,y1,e),.085 if fine else .08,.11,t,'wood_beam',.012 if fine else 0,segs=1,skip=('top',),dens=.5,ends=False)
def beams_(rect,y,along='x',step=.75,w=.15,h=.19,tint=(.55,.43,.34),mat='wood_beam',round_=False):
    """Ceiling timbers of the farm: rougher than the house's, some only barked poles. Undersides at y, tops at y+h."""
    x0,z0,x1,z1=rect; L=(z1-z0) if along=='x' else (x1-x0); m=max(1,round(L/step))
    for i in range(m):
        c=(z0 if along=='x' else x0)+L*(i+.5)/m+rnd.uniform(-.05,.05); p,q=((x0,y+h/2,c),(x1,y+h/2,c)) if along=='x' else ((c,y+h/2,z0),(c,y+h/2,z1)); t=vary(tint,.2)
        if round_: g=[rnd.uniform(.86,1.06)*h/2 for _ in range(5)]; tube('bark' if rnd.random()<.35 else mat,[V(p,V(K(S(q,p),j/4),(rnd.uniform(-.02,.02)*(0<j<4),rnd.uniform(-.012,.004)*(0<j<4),rnd.uniform(-.02,.02)*(0<j<4)))) for j in range(5)],g,t,8,.6,caps=False)
        else: timber(p,q,w*rnd.uniform(.9,1.1),h,t,mat,.02,segs=3,crook=.01,skip=('top',),dens=.8,ends=False)
def plank(lo,hi,tint=(.8,.72,.62),along=0,mat='oldwood',bev=.005,dens=.8,turn=None,skip=()): box(mat,lo,hi,bev,vary(tint,.14),along,skip,dens=dens,**(dict(turn=turn) if turn else {}))
def boards(a0,a1,b0,b1,n,put,thick=.025,gap=.006,tint=(.8,.72,.62),mat='oldwood',uneven=.02,nails=(),dens=.8,skip=()):
    """Planks side by side: they run along a and are laid out along b. put(a,b,t) places a point; nails = distances along a where battens lie behind."""
    w=(b1-b0)/n
    for i in range(n):
        lo,hi=b0+i*w+gap/2,b0+(i+1)*w-gap/2; e0,e1=a0+rnd.uniform(0,uneven),a1-rnd.uniform(0,uneven); up=rnd.uniform(-.002,.002); box(mat,(e0,0,lo),(e1,thick,hi),.004,vary(tint,.16),0,skip,dens=dens,turn=lambda p:put(p[0],p[2],p[1]+up))
        o=put(0,0,0); nn=S(put(0,0,1),o)
        for q in nails: [nail(put(q+rnd.uniform(-.012,.012),lo+(hi-lo)*e+rnd.uniform(-.008,.008),thick+up),nn,.007) for e in (.25,.75)]
def pegrail(w,n,y=0,tint=OAK):
    box('wood_boards',(-w/2,y-.045,0),(w/2,y+.045,.022),.005,vary(tint,.1),0,('-z',)); X_=[-w/2+w*(i+.5)/n for i in range(n)]
    for x in X_: tube('wood_fine',[(x,y,.015),(x,y+.012,.06),(x,y+.03,.1)],[.011,.01,.012],vary(WALNUT,.1),6)
    return X_
def lump(mat,x,y,z,r,tint,h=None,seg=7,rough=.16,dens=.25):
    a,b=rnd.uniform(0,6),rnd.uniform(0,6); h=h or r*1.5; lathe(mat,[(0,0),(r*.75,h*.1),(r,h*.42),(r*.72,h*.84),(0,h)],(x,y,z),seg,tint,lambda t,i:1+rough*math.sin(2*t+a+i)+rough*.6*math.sin(3*t+b-i),dens=dens)
def coil(x,y,z,r,tint=(.8,.68,.5),turns=3,t=.011,axis=None,mat='sacking',n=11):
    """A rope wound up and lying flat, or hung on a peg with axis."""
    T=axis or (lambda p:p); P=[]
    for i in range(turns*n+1): a=i/n*6.283; q=r*(1-.13*(i/n/turns)+.05*math.sin(i*1.7)); P.append(T((x+q*math.cos(a),y+t+(i/n)*t*.9+.004*math.sin(i*2.3),z+q*math.sin(a))))
    tube(mat,P,t,tint,5,.3)
# ---------------------------------------------------------------- straw, leaves, wicker
def blades(spots,L=(.12,.3),w=.005,tints=((1.25,1.05,.68),(1.1,.86,.5),(1.3,1.15,.8)),mat='straw',lm=None,lift=.004,tilt=.12,both=False):
    """Loose straws: spots = [(x,y,z)...]; each lies at a turn of its own. lm(x,z) = a place in an existing light chart."""
    ch=None if lm else speck(.6,.6)
    for x,y,z in spots:
        a=rnd.uniform(0,6.283); l=rnd.uniform(*L)/2; c,s=math.cos(a),math.sin(a); r=rnd.uniform(-tilt,tilt); e=lift+rnd.uniform(0,.006)+abs(r)*l; b=rnd.uniform(-.12,.12)*l; q=lm(x,z) if lm else (ch,.3+.2*c,.3+.2*s); t=vary(rnd.choice(tints),.2); u=rnd.random()
        A=[(x-l*c,y+e-r*l,z-l*s),(x-b*s,y+e+.002,z+b*c),(x+l*c,y+e+r*l,z+l*s)]; hw=w/2*rnd.uniform(.7,1.4); o=(-s*hw,0,c*hw)
        for p0,p1,v in (((A[0],A[1],0),(A[1],A[2],.2)) if l>.11 else ((A[0],A[2],0),)):
            for sg in ((1,-1) if both else (1,)): lib.k.poly(Z,mat,[S(p0,o),V(p0,o),V(p1,o),S(p1,o)],[(u,v),(u+.01,v),(u+.01,v+.2),(u,v+.2)],[q]*4,t,(0,sg,0),True,True)
def spikes(roots,out,L=(.15,.4),w=.006,tints=((1.25,1.05,.68),(1.1,.86,.5)),mat='straw',lm=None,droop=.3):
    """Stalks sticking out of a heap or a thatch: roots = [(point, direction)...]."""
    ch=None if lm else speck(.6,.6)
    for p,d in roots:
        l=rnd.uniform(*L); d=N(V(d,(rnd.uniform(-out,out),rnd.uniform(-out,out),rnd.uniform(-out,out)))); s=N(X(d,(rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-1,1)))); m=V(p,K(d,l*.55)); e=V(V(p,K(d,l)),(0,-droop*l*l,0)); t=vary(rnd.choice(tints),.22); q=lm(p) if lm else (ch,.3+.2*d[0],.3+.2*d[2]); u=rnd.random()
        for a,b,w0,w1 in ((p,m,w,w*.8),(m,e,w*.8,w*.25)):
            for sg in (1,-1): lib.k.poly(Z,mat,[S(a,K(s,w0/2)),V(a,K(s,w0/2)),V(b,K(s,w1/2)),S(b,K(s,w1/2))],[(u,0),(u+.01,0),(u+.01,.2),(u,.2)],[q]*4,t if sg>0 else mul(t,.85),K(X(s,d),sg),True,True)
def tuft(x,z,n=12,h=.16,r=.07,tint=(.5,.62,.28),y=0,ch=None):
    """Weeds or rough grass at the foot of a wall."""
    ch=ch or (speck(.2,.2,.4),.1,.1)
    for i in range(n):
        a=rnd.uniform(0,6.283); q=r*rnd.random()**.5; l=h*rnd.uniform(.5,1.15); b=rnd.uniform(.15,.75); px,pz=x+q*math.cos(a),z+q*math.sin(a); w=rnd.uniform(.004,.008); s=(-math.sin(a)*w,0,math.cos(a)*w); t=vary(tint,.25); P=[(px,y-.01,pz),(px+b*l*.35*math.cos(a),y+l*.62,pz+b*l*.35*math.sin(a)),(px+b*l*math.cos(a),y+l*(1-.35*b),pz+b*l*math.sin(a))]
        for (p0,w0),(p1,w1) in (((P[0],1),(P[1],.85)),((P[1],.85),(P[2],.08))):
            for sg in (1,-1): m=4 if w1>.1 else 3; lib.k.poly(Z,'straw',[S(p0,K(s,w0)),V(p0,K(s,w0)),V(p1,K(s,w1)),S(p1,K(s,w1))][:m],[(.1,0),(.11,0),(.11,.1),(.1,.1)][:m],[ch]*m,mul(t,.6) if p0 is P[0] else t,(sg*math.cos(a),.5,sg*math.sin(a)),True,True)
def leaf(p,d,s,size,tint,ch,fold=.25,mat='linen'):
    """A five-pointed vine leaf, both sides: p = its stalk end, d = the way it points, s = across."""
    n=X(d,s); O=[(0,0),(-.28,.02),(-.5,.32),(-.3,.5),(-.36,.82),(-.1,.72),(0,1.05),(.1,.72),(.36,.82),(.3,.5),(.5,.32),(.28,.02)]; P=[V(p,V(V(K(d,b*size),K(s,a*size)),K(n,-abs(a)*fold*size-.12*b*b*size))) for a,b in O]; mid=V(p,V(K(d,.5*size),K(n,.03*size)))
    for sg in (1,-1):
        for h in ((0,1,2,3,4,5,6),(6,7,8,9,10,11,0)): lib.k.poly(Z,mat,[P[i] for i in h]+([mid] if h[0]==0 else [mid]),[(O[i][0],O[i][1]) for i in h]+[(0,.5)],[ch]*8,tint if sg>0 else mul(tint,1.12),K(n,sg),True,True)
def wickerwall(P0,h,rows,r=.007,tint=(.9,.72,.5),lean=None,stakes=True,dens=.4,closed=True,mat='straw'):
    """Woven rods between uprights: P0 = the points of the uprights at the foot; lean(i) = where upright i goes per metre of height."""
    n=len(P0); lean=lean or (lambda i:(0,0,0)); at_=lambda i,y,o:V(V(P0[i%n],K(lean(i%n),y)),V((0,y,0),o)); c=K((sum(p[0] for p in P0),sum(p[1] for p in P0),sum(p[2] for p in P0)),1/n)
    if stakes: [tube('wood_fine',[at_(i,0,(0,0,0)),at_(i,h*1.03,(0,0,0))],r*1.1,mul(tint,.8),5,dens) for i in range(n)]
    for j in range(rows):
        y=h*(j+.5)/rows; pts=[]
        for i in range(n+(0 if closed else 0)): q=P0[i]; o=N((q[0]-c[0],0,q[2]-c[2])) if closed else N(X(S(P0[-1],P0[0]),E2)); s=1 if (i+j)%2 else -1; pts.append(at_(i,y+rnd.uniform(-.2,.2)*h/rows,K(o,s*r*1.15)))
        tube(mat,pts,r*rnd.uniform(.85,1.15),vary(tint,.22),4,dens,closed,caps=False)

# ---------------------------------------------------------------- standing, leaning and hanging things
@contextmanager
def pose(f):
    g=lib.k; old=g.M; g.M=(lambda p:old(f(p))) if old else f
    try: yield
    finally: g.M=old
def lean(a,b=0.): ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b); return pose(lambda p:(lambda x,y,z:(x,y*ca+z*sa,z*ca-y*sa))(p[0]*cb-p[1]*sb,p[0]*sb+p[1]*cb,p[2])) # tips back by a towards -z, then sideways by b
def moved(x=0,y=0,z=0): return pose(lambda p:(p[0]+x,p[1]+y,p[2]+z))
def rolled(a,x=0,y=0): c,s=math.cos(a),math.sin(a); return pose(lambda p:(x+p[0]*c-p[1]*s,y+p[0]*s+p[1]*c,p[2])) # turned in the plane of the wall round (x,y)
def bulk(mat,w,h,d,tint,y=0,n=(22,16),sq=(.32,.42),bump=.07,seed=0,uvs=None,dens=.7,flatness=1.):
    """A big soft heap with steep sides that fills a box: hay, sacks of chaff. tint(x,y,z)."""
    su,sv=SCALE[mat]; m,q=n; ch=lib.k.chart(Z,2*h+w,d+h,dens); f=lambda v,e:math.copysign(abs(v)**e,v); P={}
    for i in range(m+1):
        for j in range(q+1):
            a,b=math.pi*i/m,math.pi*j/q; e=max(1e-3,math.sin(b)); x=w/2*f(math.cos(a),sq[0])*e**.22; yy=h*max(0,math.sin(a))**sq[1]*e**.3; z=d/2*f(math.cos(b),sq[0]); o=bump*(fbm(x+z*.7,yy-z*.6,.7,seed)-.55)*2; l=math.hypot(x/w,z/d)*2 or 1; P[i,j]=(x*(1+o/w*1.6),y+yy*(1+o/h*1.2),z*(1+o/d*1.6))
    for i in range(m):
        for j in range(q):
            I=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; A=[P[a] for a in I]; c=K(V(V(A[0],A[1]),V(A[2],A[3])),.25); poly(mat,A,[(a/m*(2*h+w)/su,b/q*(d+h)/sv) for a,b in I],[(ch,a/m*(2*h+w),b/q*(d+h)) for a,b in I],[tint(*p) for p in A],(c[0]/w,(c[1]-y)/h*.6+.05,c[2]/d))
def heap(mat,rx,rz,h,tint,y=0,n=(5,18),seed=0,bump=.25,dens=.6,lm=None,p=1.4):
    """A low rounded heap round the pen."""
    su,sv=SCALE[mat]; ch=None if lm else lib.k.chart(Z,2*rx,2*rz,dens); a,b=n; P={}
    for i in range(a+1):
        for j in range(b): t=j/b*6.283185; q=i/a*(1+bump*(fbm(math.cos(t)+seed,math.sin(t)+3,.8,seed)-.5)*2*(i/a)); x,z=rx*q*math.cos(t),rz*q*math.sin(t); P[i,j]=(x,y+h*max(0,1-(i/a)**p)*(1+.35*bump*(noise(x*3+seed,z*3,.6,seed+2)-.5)*(0<i<a))-(.01 if i==a else 0),z)
    for i in range(a):
        for j in range(b):
            I=[(i,j),(i+1,j),(i+1,(j+1)%b),(i,(j+1)%b)] if i else [(0,0),(1,j),(1,(j+1)%b)]; A=[P[q] for q in I]; poly(mat,A,[(q[0]/su,q[2]/sv) for q in A],[lm(q[0],q[2]) if lm else (ch,q[0]+rx*1.2,q[2]+rz*1.2) for q in A],[tint(*q) for q in A] if callable(tint) else tint,E2)
def hung(w,h,tint,mat='wool',folds=5,n=(16,12),z=.03,seed=0,hem=None,off=0.):
    """A cloak or cloth hanging from a peg at the pen: gathered at the top, falling in folds."""
    P={}; su,sv=SCALE[mat]; ch=lib.k.chart(Z,w*1.3,h,.7); r=random.Random(seed); ph=[r.uniform(0,6.28) for _ in range(4)]
    for i in range(n[0]+1):
        for j in range(n[1]+1):
            s,t=i/n[0],j/n[1]; g=.16+.84*min(1,t*1.15)**.8; x=(s-.5)*w*g+off*t; q=math.sin(s*6.283*folds/2+ph[0]+.7*math.sin(t*3+ph[1])); yy=-h*t*(1-.13*abs(s-.5)*2*math.cos(ph[2]))+.014*(1-t)**3*(1-abs(s-.5)*2); P[i,j]=(x,yy,z+.055*(1-t*.35)*math.sin(math.pi*min(1,.18+t))*(1-(2*s-1)**4*.6)+(.018+.02*t)*q)
    for i in range(n[0]):
        for j in range(n[1]):
            I=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; t2=hem if hem and j==n[1]-1 else tint; f=lambda a:mul(t2,.8+.35*(.5+.5*math.sin(a[0]/n[0]*6.283*folds/2+ph[0]))); poly(mat,[P[a] for a in I],[(a/n[0]*w*1.3/su,-b/n[1]*h/sv) for a,b in I],[(ch,a/n[0]*w*1.3,h*(1-b/n[1])) for a,b in I],[f(a) for a in I],E3)
# ---------------------------------------------------------------- tools; each stands along y with its foot at the pen, broad side to +z
IRN=(.42,.39,.37); ASH=(.95,.74,.52)
def haft(y0,y1,r=.015,tint=None,bend=.006): t=tint or vary(ASH,.15); a,b=rnd.uniform(-1,1),rnd.uniform(-1,1); tube('wood_fine',[(bend*a*math.sin(q*3),y0+(y1-y0)*q,bend*b*math.sin(q*4)) for q in (0,.33,.66,1)],[r*1.05,r,r*.96,r*.9],t,7,.5)
def hayfork(L=1.65):
    haft(0,L-.42); t=vary(ASH,.12)
    for s in (-1,0,1): tube('wood_fine',[(0,L-.46,0),(s*.05,L-.36,.0),(s*.1,L-.2,.012),(s*.115,L-.02,.05),(s*.112,L+.03,.075)],[.013,.012,.01,.008,.004],t,6,.4)
    rope((-.014,L-.44,.014),(.014,L-.4,.016),.006,seg=1)
def woodrake(L=1.7):
    haft(0,L-.02,.014); t=vary(ASH,.12); box('wood_fine',(-.28,L-.03,-.018),(.28,L+.012,.02),.006,t,0,dens=.6)
    for i in range(9): x=-.25+i*.0625; tube('wood_fine',[(x,L-.01,.01),(x+rnd.uniform(-.004,.004),L-.015,.1)],[.007,.004],t,5,.3)
def broomstick(L=1.4):
    haft(.3,L,.012); lathe('straw',[(0,0),(.075,0),(.08,.04),(.06,.2),(.03,.33),(.02,.4),(0,.4)],(0,0,0),14,(1,.85,.6),lambda t,i:1+.1*math.cos(t*7+i),dens=.4)
def staff(L=1.5,knob=False,tint=None): haft(0,L,.014,tint,.014); knob and lathe('wood_fine',[(0,0),(.024,.01),(.034,.04),(.028,.075),(0,.09)],(0,L-.05,0),9,tint or ASH,lambda t,i:1+.1*math.sin(3*t),dens=.4)
def spear(L=1.95):
    haft(0,L-.26,.013); tube('bronze',[(0,L-.32,0),(0,L-.2,0)],[.017,.01],IRN,7,.4); slab('bronze',[(0,-.02),(.028,.06),(.018,.14),(0,.24),(-.018,.14),(-.028,.06)],(0,L-.22,-.003),E1,E2,.006,IRN,.002,dens=.5)

BUFF=((.95,.97,.98),(.8,.86,.9),(1.,.92,.84),(.72,.74,.76))
def amph(h=.95,lean_=0.,turn=0.,tint=None,seg=12,stop=False):
    """An amphora for rows and heaps, cheaper than the house's, the clay buff or pink; stands on its spike at the pen."""
    t=vary(tint or rnd.choice(BUFF),.1)
    with here(0,0,turn):
        with lean(0,-lean_):
            lathe('terracotta',[(a*h,b*h) for a,b in ((0,0),(.024,.004),(.03,.1),(.075,.19),(.125,.31),(.147,.47),(.143,.6),(.075,.69),(.05,.74),(.048,.9),(.064,.94),(.064,.99),(.046,1.),(.042,.93))],(0,0,0),seg,t,dens=.6)
            for s in (-1,1): tube('terracotta',[(s*.05*h,.89*h,0),(s*.09*h,.9*h,0),(s*.105*h,.86*h,0),(s*.103*h,.72*h,0),(s*.115*h,.63*h,0)],.013*h,mul(t,.95),5,.4,caps=False)
            if stop: lathe('stucco',[(.045*h,.985*h),(.04*h,1.012*h),(0,1.018*h)],(0,0,0),10,(.95,.9,.8),dens=.3)

def cot(w,h,d,wool=(.45,.4,.36),head=1,pat=None,state='made',seed=0,rope_=True,pil=(1,.95,.85),wood=None,patch=None):
    """A farm hand's bed, long side along z, head at head*z: a frame of rough poles laced with rope, a lumpy straw mattress, a blanket that hangs and wrinkles, a small pillow. pat(row 0..1, col 0..1) gives a stripe colour or None; state: made, thrown (pushed back by a sleeper) or rolled."""
    r=random.Random(seed*7+3); W=wood or vary((.66,.52,.4),.15); fr=h-.17; w2,d2=w/2-.045,d/2-.05
    for a in (-1,1):
        timber((a*(w/2-.035),fr,-d/2+.02),(a*(w/2-.035),fr,d/2-.02),.06,.075,vary(W,.12),'wood_beam',.016,segs=3,crook=.008)
        for b in (-1,1): e=h+(.13 if b==head else .02); timber((a*(w/2-.035),0,b*(d/2-.04)),(a*(w/2-.035),e,b*(d/2-.04)),.07,.07,vary(W,.12),'wood_beam',.018,up=E3,segs=1)
    for b in (-1,1): timber((-w/2+.02,fr+.02,b*(d/2-.04)),(w/2-.02,fr+.02,b*(d/2-.04)),.055,.07,vary(W,.12),'wood_beam',.014,up=E2,segs=1)
    timber((-w/2+.02,h+.07,head*(d/2-.04)),(w/2-.02,h+.07,head*(d/2-.04)),.045,.09,vary(W,.12),'wood_beam',.012,segs=1)
    if rope_:
        for a in (-1,1):
            for i in range(6): z=-d/2+.17+i*(d-.34)/5; tube('sacking',[(a*(w/2-.09),fr+.03,z),(a*(w/2-.03),fr+.047,z+.01),(a*(w/2+.0),fr+.0,z+.012),(a*(w/2-.03),fr-.045,z+.02),(a*(w/2-.09),fr-.03,z+.03)],.007,(.85,.7,.5),3,.3,caps=False)
    H=h-fr-.015; e_=lambda q,p,g:max(0.,1-min(1,abs(q))**p)**g
    top=lambda x,z:fr+.015+H*e_(x/w2,5,.42)*e_(z/d2,8,.36)*(1+.16*(noise(x*4+seed*3,z*4,1,seed)-.6))-.022*math.exp(-(x/(w*.22))**2)*e_(z/d2,4,1)
    ch=lib.k.chart(Z,w+.1,d,.8); m,n=10,10; su,sv=SCALE['sacking']
    XS=[-math.cos(math.pi*i/m)*w2 for i in range(m+1)]; XS=[math.copysign(abs(x/w2)**.7*w2,x) for x in XS]; ZS=[math.copysign(abs(math.cos(math.pi*j/n))**.6*d2,-math.cos(math.pi*j/n)) for j in range(n+1)]
    for i in range(m):
        for j in range(n): q=[(XS[i],ZS[j]),(XS[i+1],ZS[j]),(XS[i+1],ZS[j+1]),(XS[i],ZS[j+1])]; poly('sacking',[(x,top(x,z),z) for x,z in q],[(x/su,z/sv) for x,z in q],[(ch,x+w/2,z+d/2) for x,z in q],vary((.95,.86,.7),.0),E2)
    hz=head*d2
    if state!='rolled':
        L0=d*(.72 if state=='made' else .56); drop=.2; S_=w+2*drop; m,n=16,18; su,sv=SCALE['wool']; ch=lib.k.chart(Z,S_,L0+.1,.8); P={}; ph=r.uniform(0,6.28); skew=0 if state=='made' else r.choice((-1,1))*.42; low=lambda a,b:drop*(.75+.35*noise(b*3,a,1.,seed+4))
        for i in range(m+1):
            for j in range(n+1):
                sx=-S_/2+S_*i/m; q=j/n; z=-head*(d2+.012)+head*q*(L0+skew*sx*q); over=max(0,abs(sx)-w/2); x=max(-w2,min(w2,sx)); wr=.006*math.sin(z*23+sx*9+ph)+.005*math.sin(sx*31-z*13); bun=0 if state=='made' else .075*q**5*(.6+.4*math.sin(sx*21+ph)); y=top(x*.93,max(-d2*.93,min(d2*.93,z)))+.014+wr+bun
                if over>0 or abs(sx)>w2*.93: f=min(1,(abs(sx)-w2*.93)/.09); hang=over*low(math.copysign(1,sx),z)/drop; y=y-.02*f-hang; x=math.copysign(w2*.93+(.0+w/2+.014-w2*.93)*f+min(1,over/.1)*(.012+.014*math.sin(z*19+ph+i*.2)),sx)
                P[i,j]=(x,y,z)
        for i in range(m):
            for j in range(n):
                q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; c=K(V(P[q[0]],P[q[2]]),.5); t=(pat and pat((j+.5)/n,(i+.5)/m)) or wool; flat_=abs(c[0])<w2*.93; f=lambda a:mul(t,.82+.3*noise(a[0]*.5,a[1]*.6,1.,seed+9)); poly('wool',[P[a] for a in q],[(S_*a/m/su,L0*b/n/sv) for a,b in q],[(ch,S_*a/m,L0*b/n) for a,b in q],[f(a) for a in q],(0 if flat_ else c[0],1 if flat_ else .05,0))
        tube('wool',[V(P[i,n],(0,-.004,0)) for i in range(m+1)],.013,mul(wool,.9),5,.4) # the turned edge
        if patch:
            i0,j0=r.randint(5,8),r.randint(6,12)
            for i in range(i0,i0+3):
                for j in range(j0,j0+2): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; poly('wool',[V(P[a],(0,.005,0)) for a in q],[(S_*a/m/su+.3,L0*b/n/sv+.2) for a,b in q],[(ch,S_*a/m,L0*b/n) for a,b in q],patch,E2)
    else:
        with here(0,-head*(d2-.2)): lathe('wool',[(0,-w*.36),(.05,-w*.37),(.1,-w*.36),(.115,-w*.2),(.112,0),(.116,w*.2),(.1,w*.35),(.05,w*.365),(0,w*.36)],(0,h+.075,0),14,wool,lambda t,i:1+.08*math.sin(2*t+i),axis=lambda p:(p[1]-(h+.075),h+.075+p[2]*.85,p[0]),dens=.6); tube('leather',[(-.12,h+.0,.118),(-.12,h+.17,.05),(-.12,h+.17,-.05),(-.12,h+.0,-.118)],.007,(.6,.4,.28),4,.3)
    with here(r.uniform(-.05,.05),hz-head*.18,r.uniform(-.12,.12)): pillow(w*.6,.11,.25,h-.012,'sacking',pil,7)

def loft(mat,pts,W_,H_,tint,c=.014,up=E2,dens=.6,ends=True,rough=.004):
    """A beam hewn from a tree that grew bent: pts = its middle line, W_ and H_ = width and height at each point."""
    n=len(pts); su,sv=SCALE[mat]; L=[0]; [L.append(L[-1]+math.dist(a,b)) for a,b in zip(pts,pts[1:])]; P=[]; w0,h0=max(W_),max(H_); g=2*(w0+h0); ch=lib.k.chart(Z,L[-1],g,dens); u0,v0=rnd.random(),rnd.random(); O=lambda w,h:[(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)]
    run=[0]; o=O(w0,h0); [run.append(run[-1]+math.dist(o[i],o[(i+1)%8])) for i in range(8)]; DN=[]
    for i,p in enumerate(pts):
        d=N(S(pts[min(n-1,i+1)],pts[max(0,i-1)])); s=N(X(d,up)); u=X(s,d); DN.append((d,s,u)); P.append([V(p,V(K(s,a+rnd.uniform(-rough,rough)),K(u,b+rnd.uniform(-rough,rough)))) for a,b in O(W_[i],H_[i])])
    for i in range(n-1):
        for j in range(8): q=(j+1)%8; a,b=(o[j][0]+o[q][0])/2,(o[j][1]+o[q][1])/2; lib.k.poly(Z,mat,[P[i][j],P[i+1][j],P[i+1][q],P[i][q]],[(u0+L[i]/su,v0+run[j]/sv),(u0+L[i+1]/su,v0+run[j]/sv),(u0+L[i+1]/su,v0+run[j+1]/sv),(u0+L[i]/su,v0+run[j+1]/sv)],[(ch,L[i],run[j]),(ch,L[i+1],run[j]),(ch,L[i+1],run[j+1]),(ch,L[i],run[j+1])],tint if j%2==0 else mul(tint,1.12),V(K(DN[i][1],a/w0),K(DN[i][2],b/h0)))
    if ends:
        for i,e in ((0,-1),(n-1,1)): lib.k.poly(Z,'wood_fine',P[i],[(a+u0,b+v0) for a,b in o],[(ch,L[i],g*.4)]*8,mul(tint,.9),K(DN[i][0],e))
def lash(c,u,v,w,h,turns=4,r=.007,tint=(.8,.66,.48),along=None,mat='sacking'):
    """Rope wound round a bar or a crossing: c its middle, u and v the two directions across it, w and h how thick it is there."""
    a=along or N(X(u,v)); n=turns*6; P=[]
    for i in range(n+1): t=i/6*6.283185+.5; e=1.08/max(abs(math.cos(t)),abs(math.sin(t)),.82); P.append(V(V(c,V(K(u,(w/2+r)*math.cos(t)*e),K(v,(h/2+r)*math.sin(t)*e))),K(a,(i/n-.5)*turns*r*2.05+rnd.uniform(-.0015,.0015))))
    tube(mat,P,r,vary(tint,.15),4,.3)
