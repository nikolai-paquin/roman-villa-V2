"""Press room and wine yard, in the middle of the vintage."""
import lib
from lib import *
from contextlib import contextmanager
# Whatever moves with the work (beams, drums, press bags, grapes, juice) is drawn on a sheet of its own, about its own origin, and the page puts it in place.
def pick(g): was=lib.k; lib.k=g; globals()['k']=g; return was
@contextmanager
def on(name):
    was=pick(loose(name))
    try: yield
    finally: pick(was)
# ---------------------------------------------------------------- small helpers, in house metres (the estate's H numbers)
FACE={'+z':0,'+x':math.pi/2,'-z':math.pi,'-x':-math.pi/2}
def at(x,z,rot=0,y=0): return here(64+x,33.5+z,rot,y)
def wall(x,z,face,y=0): return at(x,z,FACE[face],y)   # on a wall: x runs along it, z comes out of it
def noise(x,z,s=1.,o=0):
    x,z=x/s,z/s; i,j=math.floor(x),math.floor(z); u,v=x-i,z-j; u,v=u*u*(3-2*u),v*v*(3-2*v); h=lambda a,b:(math.sin(a*127.1+b*311.7+o*74.7)*43758.5453)%1
    return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v
mul=lambda c,q:tuple(a*q for a in c); mix=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b)); clamp=lambda v,a=0.,b=1.:max(a,min(b,v))
def face(mat,pts,uvs,lms,tint,n,smooth=True):
    """One face with a tint for each corner, kept in step when the face has to be turned round."""
    a=(0,0,0)
    for i in range(1,len(pts)-1): a=V(a,X(S(pts[i],pts[0]),S(pts[i+1],pts[0])))
    if isinstance(tint,list) and D(a,n)<0: pts,uvs,lms,tint=pts[::-1],uvs[::-1],lms[::-1],tint[::-1]
    k.poly(Z,mat,pts,uvs,lms,tint,n,True,smooth)
def ground(mat,r,step,tint=None,y=lambda x,z:0,dens=1.):
    """A floor or heap over the rectangle r=(x0,z0,x1,z1) in the pen's metres, with a tint and a height for every corner."""
    x0,z0,x1,z1=r; n,m=max(1,round((x1-x0)/step)),max(1,round((z1-z0)/step)); su,sv=SCALE[mat]; ch=k.chart(Z,x1-x0,z1-z0,dens); P=lambda i,j:(x0+(x1-x0)*i/n,z0+(z1-z0)*j/m); tint=tint or (lambda x,z:(1,1,1))
    for i in range(n):
        for j in range(m): q=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]; face(mat,[(a,y(a,b),b) for a,b in q],[(a/su,-b/sv) for a,b in q],[(ch,a-x0,b-z0) for a,b in q],[tint(a,b) for a,b in q],E2)
def coat(axis,fixed,sg,A,Y,tint,holes=(),off=.003,mat='limewash',dens=1.):
    """A second skin just in front of a wall, its texture in step with the wall: tint(along, y, middle of the cell). A, Y = grid lines (world); holes = (a0,a1,y0,y1) left open."""
    su,sv=SCALE[mat]; ch=k.chart(Z,A[-1]-A[0],Y[-1]-Y[0],dens); f=fixed+sg*off; P=lambda a,y:(a,y,f) if axis=='x' else (f,y,a); n=(0,0,sg) if axis=='x' else (sg,0,0)
    for a0,a1 in zip(A,A[1:]):
        for y0,y1 in zip(Y,Y[1:]):
            if any(h[0]-1e-3<(a0+a1)/2<h[1]+1e-3 and h[2]-1e-3<(y0+y1)/2<h[3]+1e-3 for h in holes): continue
            q=[(a0,y0),(a1,y0),(a1,y1),(a0,y1)]; face(mat,[P(*c) for c in q],[(a/su+fixed*.37,y/sv) for a,y in q],[(ch,a-A[0],y-Y[0]) for a,y in q],[tint(a,y,(y0+y1)/2) for a,y in q],n)
def gaps(axis,fixed,*more):
    """The doors and windows in a wall, as holes for its skin: (from, to, sill, head)."""
    r=[]
    for o in SH['openings']:
        x,z,w,d=o['rect']; a,L,c,t=(x,w,z,d) if axis=='x' else (z,d,x,w)
        if (w<d)==(axis=='z') and c-.06<fixed<c+t+.06: r.append((a,a+L,o.get('sill') or 0,o['head']))
    return r
def grid(a,b,step,fine=(),more=()):
    """Grid lines from a to b: wide steps, closer ones in the stretches fine=[(from, to, step)], and exactly on every value in more."""
    m=max(1,round((b-a)/step)); L=[a+(b-a)*i/m for i in range(m+1)]
    for lo,hi,s in fine: lo,hi=max(a,lo),min(b,hi); n=max(1,round((hi-lo)/s)); L=[q for q in L if not lo-.4*s<q<hi+.4*s]+[lo+(hi-lo)*i/n for i in range(n+1)]
    K_=sorted({round(q,4) for q in (a,b,*[q for q in more if a<q<b])}); return sorted(K_+[q for q in set(L) if min(abs(q-e) for e in K_)>.035])
def lampblack(a,y,lamps):
    """How much of the wall's colour is left under the soot of the lamps standing against it: lamps = [(along, height of the flame)...]."""
    q=[1,1,1]
    for c,y0 in lamps:
        t=(y-y0)/1.0
        if 0<t<1: s=(a-c)/.28; g=.62*math.exp(-(s/(.16+.62*t))**2)*min(1,t*9)*(1-t)**.7; q=[v*(1-g*e) for v,e in zip(q,(.92,.97,1.05))]
    return q
def lines(a,b,step,*more):
    m=max(1,round((b-a)/step)); L=sorted([a+(b-a)*i/m for i in range(m+1)]+[q for q in more if a<q<b]); return [q for i,q in enumerate(L) if i==0 or q-L[i-1]>1e-3]
def tube(mat,pts,r,tint=(1,1,1),sides=6,dens=.3,closed=False,caps=True):
    """A round bar along any path; r may be a list."""
    n=len(pts); R=r if isinstance(r,(list,tuple)) else [r]*n; su,sv=SCALE.get(mat,(1,1)); seg=n if closed else n-1; dirs=[N(S(pts[(i+1)%n],pts[(i-1)%n] if closed or i else pts[0]) if closed or i<n-1 else S(pts[-1],pts[-2])) for i in range(n)]; a=N(X(dirs[0],(0,1,0) if abs(dirs[0][1])<.9 else (1,0,0))); F=[]
    for d in dirs: a=N(S(a,K(d,D(a,d)))); F.append((a,X(d,a)))
    L=[0]; [L.append(L[-1]+math.dist(pts[i],pts[(i+1)%n])) for i in range(seg)]; W=6.283*max(R); ch=k.chart(Z,L[-1],W,dens); P=lambda i,j:(lambda c,s:V(pts[i%n],V(K(F[i%n][0],R[i%n]*c),K(F[i%n][1],R[i%n]*s))))(math.cos(j/sides*6.283185),math.sin(j/sides*6.283185))
    for i in range(seg):
        for j in range(sides): m=(j+.5)/sides*6.283185; k.poly(Z,mat,[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],[(L[i]/su,j/sides*W/sv),(L[i+1]/su,j/sides*W/sv),(L[i+1]/su,(j+1)/sides*W/sv),(L[i]/su,(j+1)/sides*W/sv)],[(ch,L[i],j/sides*W),(ch,L[i+1],j/sides*W),(ch,L[i+1],(j+1)/sides*W),(ch,L[i],(j+1)/sides*W)],tint,V(K(F[i][0],math.cos(m)),K(F[i][1],math.sin(m))),True,True)
    if caps and not closed:
        for i,e in ((0,-1),(n-1,1)):
            if R[i]>.004: c2=k.chart(Z,2*R[i],2*R[i],dens); k.poly(Z,mat,[P(i,j) for j in range(sides)],[(j/sides,0) for j in range(sides)],[(c2,R[i]*(1+math.cos(j/sides*6.283)),R[i]*(1+math.sin(j/sides*6.283))) for j in range(sides)],tint,K(dirs[i],e))
def lump(mat,x,y,z,r,tint,h=None,seg=7,rough=.16,dens=.25):
    a,b=rnd.uniform(0,6),rnd.uniform(0,6); h=h or r*1.5; lathe(mat,[(0,0),(r*.75,h*.1),(r,h*.42),(r*.72,h*.84),(0,h)],(x,y,z),seg,tint,lambda t,i:1+rough*math.sin(2*t+a+i)+rough*.6*math.sin(3*t+b-i),dens=dens)
def arcade(x0,x1,y0,y1,z,deep,holes,mat='limewash',tint=LIME,inner=('limewash',(.45,.4,.36)),seg=8):
    """A wall face towards +z with arched openings into it: holes = (middle, half width, height where the arch starts, its rise)."""
    su,sv=SCALE[mat]; ch=k.chart(Z,x1-x0,y1-y0); f=lambda q:k.poly(Z,mat,[(a,b,z) for a,b in q],[(a/su,b/sv) for a,b in q],[(ch,a-x0,b-y0) for a,b in q],tint,E3); x=x0; im,it=inner; iu,iv=SCALE[im]
    for c,a,s,r in sorted(holes):
        f([(x,y0),(c-a,y0),(c-a,y1),(x,y1)]); A=[(c-a*math.cos(math.pi*i/seg),s+r*math.sin(math.pi*i/seg)) for i in range(seg+1)]
        for p,q in zip(A,A[1:]): f([p,q,(q[0],y1),(p[0],y1)])
        B=[(c-a,y0)]+A+[(c+a,y0)]; per=sum(math.dist(p,q) for p,q in zip(B,B[1:])); c2=k.chart(Z,per,deep,.6); run=0; mid=(c,(y0+s)/2)
        for p,q in zip(B,B[1:]): l=math.dist(p,q); m=((p[0]+q[0])/2,(p[1]+q[1])/2); k.poly(Z,im,[(*p,z),(*q,z),(*q,z-deep),(*p,z-deep)],[(run/iu,0),((run+l)/iu,0),((run+l)/iu,deep/iv),(run/iu,deep/iv)],[(c2,run,0),(c2,run+l,0),(c2,run+l,deep),(c2,run,deep)],it,(mid[0]-m[0],mid[1]-m[1],0),True,True); run+=l
        c3=k.chart(Z,2*a,s+r-y0,.5); k.poly(Z,im,[(p[0],p[1],z-deep) for p in B],[(p[0]/iu,p[1]/iv) for p in B],[(c3,p[0]-c+a,p[1]-y0) for p in B],mul(it,.7),E3); flat(im,(c-a,y0+.003,z),E1,(0,0,-1),2*a,deep,(0,0),mul(it,.6),dens=.5); x=c+a
    f([(x,y0),(x1,y0),(x1,y1),(x,y1)])
CRUST=(1.5,.95,.6); GOLD=(.82,.5,.22); IRONT=(.5,.48,.46)
def ladle(x,y,z,L=.36,r=.035,mat='bronze',tint=(1.2,1.,.75)):
    tube(mat,[(x,y-.02,z+.012),(x,y+.012,z+.008),(x,y+.006,z-.004),(x,y-.03,z),(x,y-L,z)],[.003,.004,.004,.004,.005],tint,5); lathe(mat,[(0,-r),(r*.7,-r*.75),(r,-r*.2),(r,0),(r*.9,0),(r*.6,-r*.6),(0,-r*.8)],(x,y-L,z+r*.7),12,tint,dens=.4)
def sieve(x,y,z,r=.16,rot=0.):
    """A bent-wood hoop with a woven bottom, hung flat on a wall."""
    T=lambda p:(x+p[0],y-r+p[2],z+p[1]); lathe('wood_fine',[(r,.0),(r,.07),(r*.965,.07),(r*.965,.02)],(0,0,0),22,(1.1,.85,.6),axis=T,dens=.4); lathe('sacking',[(r*.965,.02),(0,.026)],(0,0,0),22,(1.1,1,.85),axis=T,dens=.4)
def pegs(w,n,y=0,tint=OAK):
    box('wood_boards',(-w/2,y-.045,0),(w/2,y+.045,.022),.005,vary(tint,.1),0,('-z',)); X_=[-w/2+w*(i+.5)/n for i in range(n)]
    for x in X_: tube('wood_fine',[(x,y,.015),(x,y+.012,.06),(x,y+.03,.1)],[.011,.01,.012],vary(WALNUT,.1),6)
    return X_
def broom(x,z,face,lean=.16,L=1.35):
    with wall(x,z,face):
        T=lambda s:(0,L*s,.05+lean*(1-s)); tube('wood_fine',[T(.24),T(1)],.012,WALNUT,7); d=N(S(T(1),T(0))); a=E1; b=X(d,a)
        lathe('straw',[(.075,0),(.08,.03),(.062,.2),(.03,.33),(.02,.4),(0,.4)],(0,0,0),14,(1,.85,.6),lambda t,i:1+.09*math.cos(t*7+i),axis=lambda p:V(T(0),V(V(K(a,p[0]),K(d,p[1]+.01)),K(b,p[2]*.6))),dens=.5)
        for q in (.24,.3): lathe('sacking',[(.052-q*.05,q),(.05-q*.05,q+.012)],(0,0,0),12,(.5,.4,.3),axis=lambda p:V(T(0),V(V(K(a,p[0]),K(d,p[1]+.01)),K(b,p[2]*.6))),dens=.3)
def ring(x,y,z,r,t=.007,tint=IRONT,mat='bronze',sides=5,n=18): tube(mat,[(x+r*math.cos(i/n*6.283185),y,z+r*math.sin(i/n*6.283185)) for i in range(n)],t,tint,sides,closed=True)
MUST=(.17,.035,.075); SKIN=(.3,.1,.19); STAIN=(.44,.21,.25)
def hewn(secs,tint=(.6,.48,.38),c=.045,mat='wood_beam'):
    """A tree squared with the adze: secs = [(x, y low, y high, half width)...] along the pen's x, its arrises taken off, never quite straight."""
    W=lambda q:[(q[3]-c,q[1]),(q[3],q[1]+c),(q[3],q[2]-c),(q[3]-c,q[2]),(-q[3]+c,q[2]),(-q[3],q[2]-c),(-q[3],q[1]+c),(-q[3]+c,q[1])]; P=[[(q[0],y+rnd.uniform(-.006,.006),z+rnd.uniform(-.006,.006)) for z,y in W(q)] for q in secs]; su,sv=SCALE[mat]; L=secs[-1][0]-secs[0][0]; ch=k.chart(Z,L,1.8); run=[0]; [run.append(run[-1]+math.dist(P[0][i],P[0][(i+1)%8])) for i in range(8)]; u0=rnd.random()
    for a,b in zip(range(len(secs)-1),range(1,len(secs))):
        for i in range(8):
            j=(i+1)%8; m=K(V(V(P[a][i],P[a][j]),V(P[b][i],P[b][j])),.25); cy=(secs[a][1]+secs[a][2])/2; x0,x1=secs[a][0],secs[b][0]; k.poly(Z,mat,[P[a][i],P[b][i],P[b][j],P[a][j]],[(u0+x0/su,run[i]/sv),(u0+x1/su,run[i]/sv),(u0+x1/su,run[i+1]/sv),(u0+x0/su,run[i+1]/sv)],[(ch,x0-secs[0][0],run[i]),(ch,x1-secs[0][0],run[i]),(ch,x1-secs[0][0],run[i+1]),(ch,x0-secs[0][0],run[i+1])],mul(tint,1.12) if i%2 else tint,(0,m[1]-cy,m[2]))
    for e,s in ((0,-1),(-1,1)): c2=k.chart(Z,.5,.5,.6); k.poly(Z,'wood_fine',P[e],[(p[2],p[1]) for p in P[e]],[(c2,p[2]+.25,p[1]-secs[e][1]) for p in P[e]],mul(tint,1.25),(s,0,0))
def strap(x,y0,y1,hw,w=.06,t=.012): box('bronze',(x-w/2,y0-t,-hw-t),(x+w/2,y1+t,hw+t),.006,(.42,.4,.39),2,(),dens=.6)
def berry(x,y,z,r,tint,seg=5): lathe('stucco',[(r*.7,r*.35),(r,r),(r*.72,r*1.7),(0,r*2)],(x,y,z),seg,tint,dens=.2)
BLUE_=((.2,.09,.17),(.16,.1,.2),(.26,.1,.16),(.13,.07,.13),(.3,.15,.22))
def bunch(x,y,z,n=16,R=.05,L=.13,g=False):
    """A bunch of grapes lying down, its stalk to one side."""
    a=rnd.uniform(0,6.283); c,s=math.cos(a),math.sin(a); t=rnd.choice(BLUE_)
    for i in range(n): q=rnd.random(); u=(1-q)*R+.006; b=rnd.uniform(0,math.pi); l=q*L; o=u*math.cos(b)*rnd.uniform(.5,1); berry(x+c*l-s*o,y+u*.8*math.sin(b),z+s*l+c*o,rnd.uniform(.0095,.0125),vary((.55,.6,.25) if g else t,.25))
    tube('wood_fine',[(x-c*.05,y+.03,z-s*.05),(x+c*.02,y+.035,z+s*.02)],.003,(.6,.55,.3),4,.2)
def frail(r,h,y=0,tint=(.62,.42,.33)):
    """A round flat bag plaited from rushes, open in the middle, stained by the grapes in it."""
    a=rnd.uniform(0,6); lathe('straw',[(0,0),(r*.88,.0),(r*.97,h*.16),(r,h*.45),(r*.98,h*.8),(r*.9,h),(r*.6,h*1.03),(r*.24,h*.99),(r*.2,h*.7),(0,h*.7)],(0,y,0),30,vary(tint,.12),lambda t,i:1+(.014*math.cos(30*t/2+i*3.14)+.012*math.sin(2*t+a) if i>1 else 0),tints=[mul(tint,q) for q in (.6,.6,.7,.85,.95,1,.95,.5,.35)],dens=.6)
def splash(q,x,y,o): # a purple blot here and there: 0 none, 1 full
    return clamp((noise(x,y,.17,o)+.55*noise(x,y,.07,o+3)-1.12+q*.62)*3.2)

# ---------------------------------------------------------------- walls
FOOT=(.56,.33,.27); WH=.95
finish_room('press',plain(FOOT,WH,(.98,.93,.84),smoke=.34,ceil=4.9,line=(.34,.2,.17)),floor=None,ceil='wood_boards',ceil_tint=(.34,.27,.22),sill='wood_boards',jamb=('limewash',(.92,.87,.78)))
finish_room('wineyard',plain((.5,.25,.18),.9,(.95,.89,.79),smoke=0,ceil=5.3,line=(.36,.2,.16)),floor=None,ceil=None,sill='wood_boards',jamb=('limewash',(.92,.87,.78)))
def pressed(y,mid):
    if mid<WH: return mul(FOOT,.78+.22*clamp(y/.25))
    if mid<WH+.045: return (.34,.2,.17)
    return tuple(c*(1-.34*(.62,.68,.74)[i]*clamp((y-1.2)/3.7)**1.3) for i,c in enumerate((.98,.93,.84)))
edge=lambda v,a,b,m:clamp(min(v-a,b-v)/m)
def inside(axis,fixed,sg,a0,a1,o,q,fine,lamps):
    g=gaps(axis,fixed); e=[v for h in g for v in h[:2]]; v=[v for h in g for v in h[2:]]+[WH,WH+.045]; FA=[(lo,hi,.125) for lo,hi in fine]+[(c-.3,c+.3,.1) for c in lamps if not any(lo<=c<=hi for lo,hi in fine)]
    coat(axis,fixed,sg,grid(a0,a1,1.,FA,e),grid(0,5,.5,[(0,2.8,.125)],v),lambda a,y,m:tuple(c*b for c,b in zip(mix(pressed(y,m),mul((.4,.16,.22),.9),.85*splash(q(a,y),a,y,o)),lampblack(a,y,[(c,1.84) for c in lamps]))),g)
inside('x',33.5+.5,1,64.5,78.8,11,lambda a,y:1.25*edge(a,74.7,78.8,.35)*clamp((2.3-y)/1.3)-.2,[(74.8,78.8)],[64+2.7,64+11.6])
inside('z',64+14.8,-1,34,42.8,12,lambda a,y:max(1.15*edge(a,33.6,37.8,.4)*clamp((2.2-y)/1.3),1.1*edge(a,40.,42.9,.3)*clamp((1.9-y)/1.1))-.2,[(34,37.9),(40.,42.8)],[33.5+3.8])
inside('x',33.5+9.3,-1,64.5,78.8,14,lambda a,y:1.1*edge(a,74.6,78.9,.35)*clamp((1.9-y)/1.1)-.2,[(74.7,78.8)],[64+2.2,64+9.6,64+13.4])
inside('z',64+.5,1,34,42.8,15,lambda a,y:.95*edge(a,34.5,40.4,.5)*clamp((1.5-y)/1.1)-.25,[(34.6,40.3)],[33.5+5.0])

# ---------------------------------------------------------------- the press room floor: waterproof mortar, stained by every vintage, with gutters to the vat
GUT=(((3.2,3.1),(3.2,4.85)),((3.2,5.55),(3.2,4.85)),((3.05,4.85),(13.07,4.85)),((12.5,4.7),(12.5,6.95)),((13.07,3.4),(13.07,4.85))) # centre lines
def near(x,z):
    d=9
    for (a,b),(c,e) in GUT: l=math.hypot(c-a,e-b); t=clamp(((x-a)*(c-a)+(z-b)*(e-b))/l/l); d=min(d,math.hypot(x-a-(c-a)*t,z-b-(e-b)*t))
    return d
PALE=(.78,1.02,1.12) # worn mortar: the crushed tile shows as pale pink, not brick red
def pfloor(x,z):
    q=max(clamp(1.35-math.hypot(x-3.2,z-2.3)/1.5),clamp(1.35-math.hypot(x-3.2,z-6.4)/1.5),clamp(1.5-math.hypot((x-12.35)/2.1,(z-2.1)/2.)),clamp(1.4-math.hypot(x-12.5,z-7.7)/1.6),.75*clamp(1.2-near(x,z)/.5),.55*clamp(1.2-math.hypot((x-14)/1.5,(z-5.4)/.8)))
    g=.72+.36*noise(x,z,1.4,21)+.1*noise(x,z,.4,22); q*=.35+.9*noise(x,z,.55,23)+.25*noise(x,z,.2,24); e=.74+.26*clamp(min(x-.5,14.8-x,z-.5,9.3-z)/.4); return mix(mul(PALE,g*e),mul((.3,.13,.17),.8+.4*g),clamp(q*1.35))
with at(0,0): ground('cocciopesto',(.5,.5,14.8,9.3),.29,pfloor)
bed('cocciopesto','press',tuple(c*.8 for c in PALE))
with at(0,0):
    def kerb(vert,c,p,q): # a row of worn kerb stones, .08 wide
        n=max(1,round((q-p)/.58)); [box('marble',(c-.04,-.02,p+(q-p)*j/n+.004) if vert else (p+(q-p)*j/n+.004,-.02,c-.04),(c+.04,.022,p+(q-p)*(j+1)/n-.004) if vert else (p+(q-p)*(j+1)/n-.004,.022,c+.04),.008,vary((.62,.52,.5),.12),2 if vert else 0,('-y',),dens=.4) for j in range(n)]
    for a in ((True,3.07,3.1,5.6),(True,3.33,3.1,4.68),(True,3.33,5.02,5.6),(False,4.72,3.29,12.94),(False,4.98,3.29,12.41),(False,4.98,12.59,13.24),(True,12.37,5.02,6.95),(True,12.63,5.02,6.95),(True,12.94,3.44,4.68),(True,13.2,3.44,4.94)): kerb(*a)
    for x0_,z0_,x1_,z1_ in ((3.09,3.1,3.31,4.74),(3.09,4.96,3.31,5.6),(3.09,4.74,13.18,4.96),(12.39,4.96,12.61,6.95),(12.96,3.42,13.18,4.74)): flat('marble',(x0_,.004,z1_),E1,(0,0,-1),x1_-x0_,z1_-z0_,(x0_,-z1_),MUST,dens=.6)

# ---------------------------------------------------------------- roof timbers
with at(0,0):
    for i in range(6): x=.5+14.3*(i+.5)/6; box('wood_beam',(x-.16,4.42,.5),(x+.16,4.8,9.3),.025,vary((.42,.33,.26),.12),2,('+y',)); [slab('wood_beam',[(0,0),(.62,0),(.62,-.12),(.12,-.62),(0,-.62)],(x+.07 if s>0 else x-.07,4.43,.5 if s>0 else 9.3),(0,0,s),E2,.14,vary((.4,.31,.25),.12),.012) for s in (1,-1)]
    for i in range(11): z=.5+8.8*(i+.5)/11; box('wood_beam',(.5,4.8,z-.065),(14.8,5.0,z+.065),.012,vary((.46,.36,.28),.18),0,('+y',))

# ---------------------------------------------------------------- the two lever presses
OAKB=(.58,.46,.37)
for w,h,d,p in each('presspost'):
    for s in (-1,1):
        a,b=sorted((s*.237,s*d/2)); box('wood_beam',(-w/2,0,a),(w/2,h,b),.022,vary(OAKB,.1),1,('-y',))
        for y in (.62,.98,2.2,2.5): box('bronze',(w/2-.004,y-.035,(a+b)/2-.035),(w/2+.004,y+.035,(a+b)/2+.035),.003,(.2,.17,.15),0,('-x',),dens=.4) # empty pin holes
    box('wood_beam',(-w/2-.015,h-.3,-d/2+.0),(w/2+.015,h-.0,d/2-.0),.02,vary(OAKB,.08),2); box('wood_beam',(-.09,1.83,-d/2-.03),(.09,1.99,d/2+.03),.014,(.7,.56,.45),2); box('wood_beam',(-.075,1.2,-d/2-.03),(.075,1.34,d/2+.03),.014,(.66,.53,.43),2) # the pins over and under the beam's tail
    box('wood_boards',(-.16,1.99,-.2),(.16,2.06,.2),.01,(.7,.56,.45),2); box('marble',(-w/2-.02,0,-d/2-.02),(w/2+.02,.2,d/2+.02),.03,(.62,.57,.5),2,('-y',))
with on('press_beam'): # its pivot is the origin: the pin in the post, at the beam's underside
    w,h,d=8.2,.45,.45
    with here(4.1,0):
        n=11; hewn([(-w/2+w*i/n,0+.012*math.sin(i*1.7),h-.0-.045*(i/n)+.01*math.sin(i*2.3),d/2-.028*(i/n)) for i in range(n+1)],OAKB)
        for x in (-3.55,-3.0,-1.0,1.6,3.3): strap(x,.0,h-.045*(x/w+.5)+.004,d/2-.028*(x/w+.5)+.004,.055)
        for x in (-2.6,.3,2.6): lathe('wood_beam',[(.045,0),(.03,.012),(0,.014)],(0,0,0),9,(.46,.36,.28),axis=lambda q,x=x:(x+q[0]*1.3,h*.5+q[2],d/2-.015+q[1]),dens=.3) # knots
        for i,x in enumerate((-.075,-.02,.04,.095)): # turns of rope over the beam's end
            hw,t0,X0=.205,.432,3.9; tube('sacking',[(X0+x,-.03,-hw-.02),(X0+x,0,-hw-.02),(X0+x+.01,t0-.03,-hw-.016),(X0+x+.012,t0+.014,-hw+.04),(X0+x+.012,t0+.014,hw-.04),(X0+x+.01,t0-.03,hw+.016),(X0+x,0,hw+.02),(X0+x,-.03,hw+.02)],.0145,(.85,.72,.52),6,.4,caps=False)
for w,h,d,p in each('pressbed'):
    r=w/2; sgn=1 if p['at'][2]<33.5+4.5 else -1; ST=(.6,.55,.47); stain=lambda q:mix(ST,(.5,.26,.32),q)
    lathe('marble',[(r-.05,0),(r-.03,.03),(r-.035,h-.2),(r-.0,h-.16),(r,h-.03),(r-.02,h),(r-.1,h),(r-.115,h-.035),(r-.19,h-.035),(r-.205,h-.002),(.4,h+.004),(0,h+.004)],(0,0,0),44,ST,lambda t,i:1+.007*math.sin(5*t+i)+.005*math.sin(11*t),tints=[mul(ST,.62),mul(ST,.85),stain(.35),stain(.3),stain(.5),stain(.6),stain(.8),mul(MUST,1.6),stain(.9),stain(.8),stain(.7)])
    lathe('marble',[(r-.112,h-.022),(r-.193,h-.022)],(0,0,0),44,MUST) # must running round the channel
    with here(0,0,0 if sgn>0 else math.pi): # the lip that carries it off
        slab('marble',[(-.1,-.02),(.1,-.02),(.085,.06),(.045,.065),(.035,.035),(-.035,.035),(-.045,.065),(-.085,.06)],(0,h-.07,r-.13),E1,E2,.26,stain(.5),.01); flat('marble',(-.04,h-.03,r+.135),E1,(0,0,-1),.08,.28,(0,0),MUST,dens=.5); box('marble',(-.035,h-.034,r+.128),(.035,h-.022,r+.138),.004,MUST,0,dens=.3)
    lathe('must',[(.68,h+.005),(0,h+.006)],(0,0,0),30,(1,.9,.9),lambda t,i:1+.04*math.sin(5*t))
    for j in range(26): t=rnd.uniform(0,6.283); rr=rnd.uniform(.68,.74); lump('stucco',rr*math.cos(t),h+.002,rr*math.sin(t),rnd.uniform(.009,.02),vary(rnd.choice(((.3,.1,.18),(.45,.32,.2),(.2,.08,.13))),.3),.012,5,dens=.2) # skins and stalks
with on('frail'):
    frail(.66,.086)
    for j in range(46): t=rnd.uniform(0,6.283); lump('stucco',.655*math.cos(t),rnd.uniform(.02,.066),.655*math.sin(t),rnd.uniform(.01,.017),vary(rnd.choice(BLUE_),.3),seg=5,dens=.2)
    lathe('grapeskin',[(.24,.066),(0,.066)],(0,0,0),16,(.8,.8,.8))
with on('press_boards'):
    for s in (-1,0,1): box('wood_beam',(-.56+.03*abs(s),.0,s*.2-.095),(.56-.03*abs(s),.06,s*.2+.095),.01,vary((.55,.36,.32),.1),0)
    box('wood_beam',(-.2,.06,-.3),(.2,.176,.3),.012,vary((.6,.45,.37),.1),2)
with on('press_chock'):
    for s in (-1,1): box('wood_beam',(-.5,0,s*.26-.11),(.5,.086,s*.26+.11),.012,vary((.6,.44,.36),.12),0)
for w,h,d,p in each('windlass'):
    for s in (-1,1): box('wood_beam',(-w/2+.03,.0,s*(d/2-.12)-.115),(w/2-.03,h-.02,s*(d/2-.12)+.115),.018,vary(OAKB,.1),1,('-y',)); box('bronze',(-w/2+.02,.86,s*(d/2-.12)-.125),(w/2-.02,.93,s*(d/2-.12)+.125),.006,(.4,.38,.37),0)
    box('marble',(-w/2,0,-d/2+.24),(w/2,.44,d/2-.24),.05,(.68,.63,.55),2,('-y',)); [box('marble',(-w/2-.0,.0,s*(d/2-.12)-.12),(w/2,.12,s*(d/2-.12)+.12),.025,(.66,.61,.54),0,('-y',)) for s in (-1,1)]
    tube('bronze',[(.0+.07*math.cos(a),.44+.07*math.sin(a),0) for a in [math.pi*i/8 for i in range(9)]],.014,(.4,.38,.37),6)
with on('press_drum'): # turns about its own axis, which lies along z
    y=0; DR=lambda p:(p[0],y+p[2],p[1]); lathe('wood_beam',[(0,-.53),(.075,-.53),(.08,-.36),(.125,-.34),(.125,-.27),(.1,-.25),(.1,.25),(.125,.27),(.125,.34),(.08,.36),(.075,.53),(0,.53)],(0,0,0),18,(.62,.49,.39),axis=DR)
    for b in range(4): a=math.radians(80+90*b); c,q=math.cos(a),math.sin(a); tube('wood_fine',[(c*.05,y+q*.05,-.305),(c*.6,y+q*.6,-.305)],[.022,.018],(.95,.75,.55),8) # one man's bars, all at one end; at rest one stands ten degrees towards him
    for i in range(9): z=-.2+i*.05; ring_=[(.112*math.cos(a),y+.112*math.sin(a),z+.025*a/6.283) for a in [j/12*6.283 for j in range(13)]]; tube('sacking',ring_,.0135,(.85,.72,.52),5,.3)
with on('press_rope'): # from the drum up to the beam: one metre high, stretched to fit
    for i,x in enumerate((-.075,-.02,.04,.095)):
        for g in (-1,1): tube('sacking',[(x*.8-.02*g,.0,g*(.19-i*.02)),(x,.35,g*.216),(x,1.0,g*.225)],.0145,(.85,.72,.52),6,.4,caps=False)

# ---------------------------------------------------------------- the treading tank
PINK=(.86,.6,.52)
for w,h,d,p in each('tread'):
    a,b=w/2,d/2; ix0,ix1,iz0,iz1=-a+.22,a-.22,-b+.22,b-.36; fl=.34; WT=(.86,.78,.7); LN=(.72,.42,.38)
    # outside: rubble faced with mortar; in front an arched recess where the juice is drawn off
    for q0,q1,s in (((-a+.02,0,-b),(a-.02,h-.09,-b+.2),('-y','+z','-x','+x')),((-a,0,-b+.02),(-a+.2,h-.09,b),('-y','+x','-z','+z')),((a-.2,0,-b+.02),(a,h-.09,b),('-y','-x','-z','+z'))): box('limewash',q0,q1,.0,WT,0,s)
    NX=.72; arcade(-a,a,0,h-.09,b,.3,[(NX,.27,.36,.2)],'limewash',WT,('limewash',(.5,.4,.36)),10)
    for q0,q1 in (((-a-.005,h-.1,b-.36),(a+.005,h,b+.01)),((-a-.005,h-.1,-b-.01),(a+.005,h,-b+.22))): box('limewash',q0,q1,.03,PINK,0,())
    for s in (-1,1): box('limewash',(min(s*(a+.005),s*(a-.22)),h-.1,-b+.2),(max(s*(a+.005),s*(a-.22)),h-.0015,b-.34),.03,PINK,2,())
    for o,u,wd,n_ in (((ix0,fl,iz0),E1,ix1-ix0,E3),((ix1,fl,iz1),(-1,0,0),ix1-ix0,(0,0,-1)),((ix0,fl,iz1),(0,0,-1),iz1-iz0,E1),((ix1,fl,iz0),(0,0,1),iz1-iz0,(-1,0,0))): # lining, stained up to the last tide mark
        ch=k.chart(Z,wd,h-fl); [face('limewash',[V(o,V(K(u,s*wd/8),(0,y,0))) for s,y in ((i,y0),(i+1,y0),(i+1,y1),(i,y1))],[(s*wd/16,y/2) for s,y in ((i,y0),(i+1,y0),(i+1,y1),(i,y1))],[(ch,s*wd/8,y) for s,y in ((i,y0),(i+1,y0),(i+1,y1),(i,y1))],[mix(LN,(.36,.12,.18),clamp((.36-y)/.16+.4*noise(s*.9,y*3,.5,31))) for s,y in ((i,y0),(i+1,y0),(i+1,y1),(i,y1))],n_) for i in range(8) for y0,y1 in ((0,.22),(.22,.3),(.3,h-fl-.05))]
    top=lambda x,z:.07*noise(x,z,.3,41)+.06*noise(x,z,.1,42)+.018*noise(x,z,.05,45)-.03*clamp(1-min(x-ix0,ix1-x,z-iz0,iz1-z)/.12)
    ground('must',(ix0,iz0,ix1,iz1),.3,lambda x,z:mul((1.1,1,1),.7+.6*noise(x,z,.4,42)),lambda x,z:fl)
    with on('tank_grapes'):
        ground('grapeskin',(ix0,iz0,ix1,iz1),.07,lambda x,z:mul((1,1,1),.55+.8*noise(x,z,.3,42)),top)
        for _ in range(260): x,z=rnd.uniform(ix0+.02,ix1-.02),rnd.uniform(iz0+.02,iz1-.02); berry(x,top(x,z)-.006,z,rnd.uniform(.009,.0125),vary(rnd.choice(BLUE_+((.5,.52,.24),)),.25))
        for _ in range(55): x,z,t=rnd.uniform(ix0+.1,ix1-.1),rnd.uniform(iz0+.1,iz1-.1),rnd.uniform(0,6.28); e=(x+.07*math.cos(t),z+.07*math.sin(t)); g=(e[0]+.03*math.cos(t+1),e[1]+.03*math.sin(t+1)); tube('wood_fine',[(x,top(x,z)+.004,z),(*[e[0]],top(*e)+.012,e[1]),(g[0],top(*g)+.004,g[1])],.0028,vary((.7,.62,.34),.2),3,.2,caps=False)
        for _ in range(4): x,z=rnd.uniform(ix0+.2,ix1-.2),rnd.uniform(iz0+.2,iz1-.2); bunch(x,top(x,z)-.005,z,15)
    with on('pulp_heap'): # trodden skins raked to the end where they are scooped out: one metre high, to be flattened to the amount there is
        px0,pz0,pz1=ix1-1.0,iz0+.04,iz1-.04; hp=lambda x,z:max(0,(1-((ix1-x)/1.0)**2)*(1-abs((z-(pz0+pz1)/2)/(pz1-pz0)*2)**3))**.7*(.86+.2*noise(x,z,.2,47)+.1*noise(x,z,.07,48))-.004
        ground('grapeskin',(px0,pz0,ix1,pz1),.075,lambda x,z:mix((.95,.72,.72),(.8,.62,.5),noise(x,z,.2,49)),hp)
    for s in (-1,1): box('wood_beam',(s*(a-.11)-.045,h-.05,-.2-.045),(s*(a-.11)+.045,1.58,-.2+.045),.012,vary(OAKB,.1),1) # posts and the rail the treaders hold
    tube('wood_beam',[(-a-.04,1.52,-.2),(0,1.51,-.2),(a+.04,1.52,-.2)],.034,(.72,.56,.44),9,.7); [tube('sacking',[(s*(a-.11)+.055*math.cos(t),1.52+.06*math.sin(t),-.2+(.05 if math.cos(t*1)>0 else .05)*math.sin(t*2+q)) for t in [i/12*6.283 for i in range(12)]],.008,(.85,.72,.52),5,.3,True) for s in (-1,1) for q in (0,1.6)]
    for x in (-.55,.35): rope((x,1.49,-.2),(x,1.02,-.2),.011,seg=2); tube('wood_fine',[(x-.09,1.02,-.2),(x+.09,1.02,-.2)],.014,(.95,.75,.55),6) # hand loops
    with here(NX,b-.3): # the spout and what it fills
        slab('marble',[(-.07,0),(.07,0),(.06,.06),(.03,.06),(.025,.03),(-.025,.03),(-.03,.06),(-.06,.06)],(0,.37,.0),E1,E2,.33,(.6,.42,.42),.008); flat('marble',(-.24,.0045,.34),E1,(0,0,-1),.48,.34,(0,0),mul(MUST,1.6),dens=.3) # a stone lip that throws the juice into the gutter

# ---------------------------------------------------------------- the vat
for w,h,d,p in each('vat'):
    r=w/2; lathe('limewash',[(r+.0,0),(r-.01,.1),(r-.015,h-.12)],(0,0,0),44,WT,lambda t,i:1+.006*math.sin(4*t+i)+.004*math.sin(9*t),tints=[(.6,.42,.38),(.8,.68,.6)]); lathe('limewash',[(r-.02,h-.13),(r+.012,h-.12),(r+.015,h-.03),(r-.012,h),(r-.14,h),(r-.165,h-.03),(r-.17,h-.3)],(0,0,0),44,PINK,lambda t,i:1+.004*math.sin(7*t),tints=[PINK,PINK,mul(PINK,1.04),PINK,mul(PINK,.85),(.42,.16,.2)])
    lathe('limewash',[(r-.168,h-.2),(r-.18,.1),(r-.3,.06),(0,.06)],(0,0,0),40,(.42,.16,.2),tints=[(.5,.2,.24),(.36,.12,.17),(.3,.1,.14),(.3,.1,.14)])
    with on('vat_must'): # its surface is the origin
        lathe('must',[(r-.165,0.),(.3,0.),(0,0.)],(0,0,0),40,(1,.85,.9))
    with here(.28,r-.05,.4): tube('wood_fine',[(-.1,.36,-.5),(0,h+.012,.0),(.1,1.0,.32)],[.016,.017,.017],(.85,.66,.48),7) # a paddle for the cap of skins, its blade under

# ---------------------------------------------------------------- harvest baskets
def hbasket(r,h,x,z,fill=True,rot=0.,y=0):
    with here(x,z,rot,y):
        lathe('sacking',[(0,.004),(r*.6,0),(r*.68,h*.1),(r*.82,h*.45),(r*.95,h*.85),(r*1.0,h*.94),(r*1.07,h*.955),(r*1.07,h),(r*.96,h),(r*.89,h*.85),(r*.8,h*.6)],(0,0,0),28,vary((.95,.72,.46),.12),lambda t,i:1+.02*math.cos(t*14+i*3.14159),dens=.8); [ring(0,h*q,0,r*(.68+.33*q)+.008,.008,(.75,.55,.35),'sacking',5,20) for q in (.3,.62)]
        for s in (-1,1): tube('sacking',[(s*r*1.03,h*.93,-.05),(s*r*1.12,h*1.02,-.03),(s*r*1.12,h*1.02,.03),(s*r*1.03,h*.93,.05)],.009,(.75,.55,.35),5,.3)
        if fill:
            lathe('stucco',[(r*.9,h*.84),(r*.6,h*.94),(0,h*.99)],(0,0,0),16,(.15,.07,.13),dens=.4)
            c0=[rnd.choice(BLUE_+((.5,.55,.22),)) for _ in range(9)]
            for i in range(118): q=r*.86*math.sqrt((i+.5)/118); t=i*2.39996+rnd.uniform(-.1,.1); berry(q*math.cos(t),h*(.99-.17*(q/r)**2)-.016+rnd.uniform(-.004,.012),q*math.sin(t),rnd.uniform(.0125,.0155),vary(c0[int((t%6.2832)/2.1)*3+int(q/r*2.99)],.22),8) # packed to the brim, bunch by bunch
            for i in range(4): t=rnd.uniform(0,6.28); q=r*rnd.uniform(.2,.6); tube('wood_fine',[(q*math.cos(t),h*.95,q*math.sin(t)),(q*math.cos(t)+.015,h*1.0+.03,q*math.sin(t)+.02)],.0035,(.6,.55,.3),4,.2)
for w,h,d,p in each('baskets'):
    hbasket(.2,.44,.2,-.2,True,.5); hbasket(.21,.36,.19,.2,True,1.); hbasket(.17,.4,-.2,.23,False,2.); bunch(-.02,.0,.02,14)
    for i in range(5): hbasket(.2,.4,-.2+.012*math.sin(i*2.1),-.18+.012*math.cos(i*1.7),False,i*1.3,.1*i)

# ---------------------------------------------------------------- tools on the walls
def coil(x,y,r=.13,n=5,z=.05,tint=(.85,.72,.52)): [tube('sacking',[(x+(r+.008*j)*math.sin(a)*(1+.03*j),y-r-(r+.012*j)*math.cos(a)*1.25,z+.012*(j%3)) for a in [i/16*6.283 for i in range(16)]],.012,vary(tint,.1),5,.25,True) for j in range(n)]
def rake(x,face_,z0,teeth=7,L=1.75,lean=.18,shovel=False):
    with (wall(x,z0,face_) if face_[1]=='z' else wall(z0,x,face_)):
        tube('wood_fine',[(0,.12 if shovel else .03,.05+lean),(.02,L,.03)],[.016,.014],(.85,.66,.48),7)
        if shovel: slab('wood_boards',[(-.13,0),(.13,0),(.12,.3),(.04,.4),(-.04,.4),(-.12,.3)],(.0,.01,.07+lean),E1,N((0,1,-.1)),.018,(.6,.36,.32),.005)
        else: box('wood_beam',(-.24,L-.02,.01),(.26,L+.03,.05),.008,(.7,.54,.42),0); [tube('wood_fine',[(-.21+.44*i/(teeth-1),L+.005,.04),(-.21+.44*i/(teeth-1),L+.0,.14)],[.009,.005],(.9,.7,.5),5) for i in range(teeth)]
with wall(7.2,.5,'+z',1.95): # spare press bags on the north wall
    q=pegs(2.5,5)
    for i,x in enumerate(q):
        r=.23
        if i==2: coil(x,.02,.14); continue
        lathe('straw',[(r*.22,.0),(r*.26,.03),(r*.8,.035),(r,.022),(r*.98,.0)][::-1],(0,0,0),24,(.72,.5,.38),lambda t,j:1+.02*math.cos(t*12+j*3.14),axis=lambda e,x=x:(x+e[0],-r*.7+e[2],.035+e[1]),dens=.5)
with wall(7.4,9.3,'-z',1.55): # a shelf of jugs, funnels and strainers
    box('wood_boards',(-1.5,0,0),(1.5,.035,.26),.006,OAK,0,('-z',)); [slab('wood_boards',[(0,0),(.21,0),(.02,-.2),(0,-.2)],(x-.0125,0,0),E3,E2,.025,OAK,.004) for x in (-1.2,0,1.2)]
    for x,kd,s,t in ((-1.3,'jug',1.15,(1.1,.9,.76)),(-1.08,'jug',1.0,(1.05,.75,.6)),(-.86,'jar',.6,(1.1,.95,.82)),(.45,'jug',1.2,(1.1,.9,.76)),(.68,'cup',1.2,(1.1,.7,.55)),(.8,'cup',1.2,(1.1,.7,.55)),(1.25,'jar',.72,(1.,.82,.7))): pot(kd,x,.035,.13,s,t)
    for x in (-.55,-.22): lathe('bronze',[(.012,.0),(.013,.08),(.03,.1),(.1,.19),(.104,.195),(.097,.193),(.026,.1),(.009,.08)],(x,.036,.13),18,(1.15,.95,.68),dens=.6) # funnels
    lathe('bronze',[(0,.0),(.07,.012),(.11,.05),(.12,.085),(.128,.09),(.115,.086),(.1,.05),(0,.018)],(.12,.036,.13),20,(1.15,.95,.68),dens=.6); tube('bronze',[(.235,.12,.13),(.36,.125,.2)],[.009,.012],(1.15,.95,.68),6)
with wall(11.0,9.3,'-z',1.9): q=pegs(1.5,5); sieve(q[0],0,.055,.18); ladle(q[1],0,.1,.62,.07,'wood_fine',PINE); sieve(q[2],0,.055,.14); ladle(q[3],0,.1,.55,.055); coil(q[4],0,.12,4)
rake(5.1,'-z',9.3); rake(5.45,'-z',9.3,shovel=True); rake(14.3,'+z',.5,shovel=True); rake(14.55,'+z',.5,6)
broom(14.8,8.75,'-x',.18)
with wall(.5,3.9,'+x',1.9): q=pegs(1.2,4); coil(q[0],0,.15,6); coil(q[2],0,.13,4); sieve(q[3],0,.05,.15)
def pomace(x,z,r,h): # what is left of the skins, thrown in a heap
    f=lambda a,b:h*max(0,1-math.hypot(a-x,b-z)/r*(1+.35*noise(a,b,.16,51)))**.8*(.7+.6*noise(a,b,.08,52))
    with at(0,0):
        ground('stucco',(x-r,z-r,x+r,z+r),r/11,lambda a,b:mul(mix(SKIN,(.36,.22,.16),noise(a,b,.1,53)),.35+.75*noise(a,b,.05,54)),lambda a,b:f(a,b)-.006)
        for _ in range(130): t,q=rnd.uniform(0,6.28),rnd.random()**.6*r*1.12; a,b=x+q*math.cos(t),z+q*math.sin(t); berry(a,max(0,f(a,b)-.012),b,rnd.uniform(.007,.013),vary(rnd.choice(BLUE_+((.4,.24,.17),(.45,.36,.2))),.3))
        for _ in range(26): t,q,g=rnd.uniform(0,6.28),rnd.random()**.5*r,rnd.uniform(0,6.28); a,b=x+q*math.cos(t),z+q*math.sin(t); tube('wood_fine',[(a,max(0,f(a,b)-.004)+.003,b),(a+.05*math.cos(g),f(a+.05*math.cos(g),b+.05*math.sin(g))+.012,b+.05*math.sin(g))],.0028,vary((.6,.48,.28),.2),3,.2,caps=False)
pomace(4.75,1.05,.46,.17); pomace(1.95,8.55,.42,.15)

# ---------------------------------------------------------------- lamps in the press room
for x,z,f,al in ((2.7,.5,'+z',False),(11.6,.5,'+z',False),(.5,5.0,'+x',False),(2.2,9.3,'-z',True),(9.6,9.3,'-z',True),(13.4,9.3,'-z',False),(14.8,3.8,'-x',False)):
    bracket(64+x,1.75,33.5+z,f,al)
for x,z in ((5.98,4.35),(8.36,4.35)): hanging_lamp(64+x*1.0,2.35,33.5+z,4.42,True)

# ---------------------------------------------------------------- the wine yard: twelve great jars sunk to the shoulders
JX=(17,19.05,21.1,23.15); JZ=(1.9,3.95,6)
def sand(x,z):
    q=.78+.34*noise(x,z,1.6,61)+.14*noise(x,z,.4,62); j=min(math.hypot(x-a,z-b) for a in JX for b in JZ); q*=.7+.3*clamp((j-.56)/.3); q*=.74+.26*clamp(min(x-15.25,24.75-x,z-.5,11.5-z)/.5); t=max(clamp(1.3-math.hypot((x-15.6)/.9,(z-5.4)/1.2)),.0); c=mix((1.12,1.02,.88),(1.2,1.1,.96),clamp((z-6.8)/1.5)*.6); return mix(mul(c,q),mul(STAIN,q*1.1),.6*t*noise(x,z,.3,63))
def lie(x,z): j=min(math.hypot(x-a,z-b) for a in JX for b in JZ); return .028*clamp(1.2-abs(j-.68)/.22)*(.5+noise(x,z,.35,64))+.012*noise(x,z,.7,65)*clamp(min(x-15.25,24.75-x,z-.5,11.5-z)/.4)
with at(0,0): ground('dirt',(15.25,.5,24.75,11.5),.25,sand,lie)
bed('dirt','wineyard',(.8,.72,.62))
OPEN={(1,2),(2,0),(0,0),(0,1),(0,2)}; FILL={(0,0),(0,1),(0,2)}; CLOTH={(1,1)}; ASIDE={(3,1)}
for w,h,d,p in each('dolium'):
    i,j=round((p['at'][0]-64-17)/2.05),round((p['at'][2]-33.5-1.9)/2.05); full=(i,j) in OPEN|ASIDE; r=w/2; T0=vary((.78,1.02,1.14),.1)
    a=rnd.uniform(0,6); lathe('terracotta',[(r*1.0,-.12),(r*.995,.0),(r*.955,h*.32),(r*.87,h*.56),(r*.75,h*.74),(r*.7,h*.8),(r*.69,h*.85),(r*.76,h*.9),(r*.79,h*.95),(r*.77,h*.995),(r*.7,h),(r*.64,h*.95),(r*.62,h*.6),(r*.66,h*.2)],(0,0,0),40,T0,lambda t,i:1+.006*math.sin(3*t+a),tints=[mul(T0,q) for q in (.55,.72,.86,.95,.9,.8,.9,1.,1.05,1.03,.95,.7,.55)])
    for q in (0,1,2): # lead cramps over an old crack
        if (i+j*3)%4==0: t=a+.12*math.sin(q*2); y=h*(.25+.2*q); rr=r*(.97-.13*q*q*.5); box('bronze',(-.05,-.012,-.004),(.05,.012,.008),.003,(.5,.52,.55),0,(),turn=lambda e,t=t,y=y,rr=rr:(rr*math.cos(t)-e[0]*math.sin(t)+e[2]*math.cos(t),y+e[1],rr*math.sin(t)+e[0]*math.cos(t)+e[2]*math.sin(t)),dens=.4)
    if (i,j) in FILL: lathe('terracotta',[(r*.66,h*.2),(r*.64,.012),(0,.01)],(0,0,0),28,(.1,.06,.06)); full=False
    if full:
        lathe('must',[(r*.63,h*.72),(0,h*.72)],(0,0,0),28,(1,.85,.9)); [lathe('stucco',[(s,.0),(s*.7,.004),(0,.006)],(q*math.cos(t),h*.72,q*math.sin(t)),8,vary((.7,.4,.48),.15),dens=.2) for t,q,s in [(rnd.uniform(0,6.28),r*rnd.uniform(.3,.55),rnd.uniform(.01,.035)) for _ in range(12)]]
    if (i,j) in CLOTH:
        n=36; a=1.1; F=lambda e,t:((e*r*.79*math.cos(t),h*1.0+.012+.012*(1-e)-.02*e*(1-e)*math.sin(t*3),e*r*.79*math.sin(t)) if e<=1 else ((r*(.8+.13*(e-1)+.035*(e-1)*math.cos(t*13+a))*math.cos(t),h*1.0+.01-(e-1)*.17-.018*(e-1)*math.sin(t*5),r*(.8+.13*(e-1)+.035*(e-1)*math.cos(t*13+a))*math.sin(t)))); E_=[0,.35,.7,.95,1,1.15,1.4,1.7,2.]; ch=k.chart(Z,1.6,1.6)
        for u,v in zip(E_,E_[1:]):
            for q in range(n): t0,t1=q/n*6.28318,(q+1)/n*6.28318; P_=[F(u,t0),F(v,t0),F(v,t1),F(u,t1)]; P_=P_[1:] if u==0 else P_; k.poly(Z,'linen',P_,[(e[0]/.35,e[2]/.35) for e in P_],[(ch,.8+e[0]*1.3,.8+e[2]*1.3) for e in P_],(.98,.88,.72),(math.cos((t0+t1)/2)*(u>=1),.5,math.sin((t0+t1)/2)*(u>=1)),True,True)
        ring(0,h*.915,0,r*.825,.011,(.8,.65,.45),'sacking',6,28); tube('sacking',[(r*.83,h*.915,0),(r*.92,h*.8,.04),(r*.95,h*.55,.03)],.009,(.8,.65,.45),5)
    def lid(x,z,y,tilt=0.,t=(.8,1.,1.1)):
        t=vary(t,.1); T=lambda q:(x+q[0],y+q[1]*math.cos(tilt)+q[0]*math.sin(tilt),z+q[2]); R=r*.84; lathe('terracotta',[(R*.98,0),(R,.012),(R*.97,.03),(R*.9,.034),(R*.84,.028),(R*.5,.034),(R*.2,.04),(.055,.042),(.05,.06),(.062,.085),(.05,.1),(0,.102)],(0,0,0),32,t,axis=T)
        [slab('stucco',[(-.012,0),(.012,.004),(.014,L_),(-.01,L_-.006)],(x-.2+.05*n,y+.0385,z+.2),E1,(0,0,-1),.002,(.25,.07,.06),.0008,dens=.2) for n,L_ in enumerate((.09,.09,.09,.06))] if rnd.random()<.6 and not tilt else None
    if (i,j) not in OPEN|CLOTH|ASIDE:
        lid(rnd.uniform(-.015,.015),rnd.uniform(-.015,.015),h*1.0); lathe('limewash',[(r*.86,h*.965),(r*.85,h*1.02),(r*.8,h*1.075)],(0,0,0),30,(.86,.76,.64),lambda t,i:1+.012*math.sin(5*t+i)+.01*math.sin(11*t),dens=.5) # sealed with clay
        if (i,j) in ((1,0),(3,2),(2,1)): lump('marble',.16,h*1.0+.034,.08,.075,(.7,.66,.6),.09,9,dens=.5)
    if (i,j) in ASIDE: lid(-.28,-.1,h*1.0+.002)
    if (i,j)==(1,2): # dipping it out: a plank across, a long ladle
        box('wood_boards',(-.62,h+.0,.1),(.62,h+.028,.3),.006,(.8,.64,.5),0); tube('wood_fine',[(-.1,h*.6,-.12),(.03,h+.05,.1),(.36,h+.4,.62)],.013,PINE,7); pot('jug',.36,h+.028,.2,.9,(1.1,.9,.76))
with on('jar_must'):
    lathe('must',[(.378,0),(0,0)],(0,0,0),28,(1,.85,.9)) # the froth on it is drawn by the page (src/render/harvest.ts)
with on('jar_skins'):
    lathe('grapeskin',[(.378,0),(.2,.02),(0,.03)],(0,0,0),24,(.8,.7,.65),lambda t,i:1,dens=.5)
# the walls: rain, sun, and damp at the foot
YF,YH=(.5,.25,.18),.9
def weather(a,y,m):
    if m<YH: c=mix(mul(YF,.72+.28*clamp(y/.25)),(.62,.5,.4),.55*clamp(noise(a,y,.45,71)*2.1-1.05)); return mul(c,.86+.2*noise(a,y,.9,72))
    if m<YH+.045: return mul((.36,.2,.16),.8+.4*noise(a,y,.5,73))
    s=noise(a,0,.33,74)*.6+noise(a,y*.15,.14,75)*.4; q=1-.42*clamp(s*2-.85)*clamp((y-1.4)/2.6)-.16*clamp((y-4.5)/.8)-.14*clamp((1.7-y)/.7); c=mix((.98,.91,.79),(.8,.66,.5),.5*clamp(noise(a,y,.8,76)*2-.95)); return mul(c,q)
YW=lines(0,5.35,.38,.25,YH,YH+.045,2.2,2.7); WY=64+15.25,33.5+.5,64+24.75,33.5+11.5
coat('x',WY[1],1,lines(WY[0],WY[2],.38),YW,weather); coat('x',WY[3],-1,lines(WY[0],WY[2],.38,64+19.4,64+20.6),YW,weather,[(64+19.4,64+20.6,0,2.2)])
coat('z',WY[0],1,lines(WY[1],WY[3],.38,33.5+4.6,33.5+6.2),YW,weather,[(33.5+4.6,33.5+6.2,0,2.7)]); coat('z',WY[2],-1,lines(WY[1],WY[3],.38),YW,weather)
# eaves of plain tiles round the opening, on rafters
HO=(64+15.25,33.5+.5,64+24.75,33.5+11.5); EV=grow(HO,-.5); eaves(EV,5.43,.38,(1,.95,.88),False)
for a in ((HO[0],HO[1],HO[2],EV[1]+.12),(HO[0],EV[3]-.12,HO[2],HO[3]),(HO[0],EV[1]+.12,EV[0]+.12,EV[3]-.12),(EV[2]-.12,EV[1]+.12,HO[2],EV[3]-.12)): flat('wood_boards',(a[0],5.345,a[1]),E1,E3,a[2]-a[0],a[3]-a[1],(a[0],a[1]),(.6,.5,.42))
for ax,lo,hi,f,sg in (('x',EV[0],EV[2],EV[1],-1),('x',EV[0],EV[2],EV[3],1),('z',EV[1],EV[3],EV[0],-1),('z',EV[1],EV[3],EV[2],1)):
    m=round((hi-lo)/.31); s=(hi-lo)/m
    for i in range(m+1): # clay stops in the ends of the cover tiles
        c=lo+i*s; o=f-sg*.052; q=[(.086*math.cos(math.pi*j/6),.086*math.sin(math.pi*j/6)) for j in range(7)]; ch=k.chart(Z,.18,.09,.4); k.poly(Z,'terracotta',[((c+a,5.43+.07-.05*.38+b,o) if ax=='x' else (o,5.43+.07-.05*.38+b,c+a)) for a,b in q],[(a/.6+i*.3,b/.6) for a,b in q],[(ch,a+.09,b) for a,b in q],vary((.9,.84,.76),.15),(0,0,-sg) if ax=='x' else (-sg,0,0))
    m=round((hi-lo)/.62)
    for i in range(m+1): c=lo+(hi-lo)*i/m; q0,q1=sorted((f-sg*.0,f+sg*.5)); b=((c-.045,5.235,q0),(c+.045,5.345,q1)) if ax=='x' else ((q0,5.235,c-.045),(q1,5.345,c+.045)); box('wood_beam',*b,.01,vary((.5,.4,.32),.15),2 if ax=='x' else 0,('+y',),dens=.5)
# a ladder laid along the north wall
with wall(19.6,.5,'+z'):
    for y,z in ((.05,.2),(.44,.07)): tube('wood_beam',[(-2.0,y,z),(0,y+.004,z),(2.0,y,z)],.032,(.8,.66,.52),8,.6)
    for i in range(11): x=-1.8+i*.36; tube('wood_fine',[(x,.05,.2),(x,.44,.07)],.016,(.9,.74,.58),6)
# flat stones from the press room to the corridor door
for i in range(26):
    t=(i//2+.5*(i%2))/12.6; x=(1-t)**2*15.8+2*t*(1-t)*16.1+t*t*20.0; z=(1-t)**2*5.4+2*t*(1-t)*8.9+t*t*11.05; dx,dz=2*(1-t)*.3+2*t*3.9,2*(1-t)*3.5+2*t*2.15; l=math.hypot(dx,dz); o=.27*(1 if i%2 else -1)*rnd.uniform(.8,1.15); x+=dz/l*o; z-=dx/l*o; n=rnd.choice((5,6,6,7)); r=rnd.uniform(.2,.31); a=rnd.uniform(0,6)
    if x<15.5 or z>11.35: continue
    slab('marble',[(r*rnd.uniform(.72,1.12)*math.cos(a+6.283*(j+rnd.uniform(-.2,.2))/n),r*rnd.uniform(.72,1.12)*math.sin(a+6.283*(j+rnd.uniform(-.2,.2))/n)) for j in range(n)],(64+x,-.02,33.5+z),E1,(0,0,-1),rnd.uniform(.03,.04),vary((.46,.41,.33),.2),.008,dens=.7)
for _ in range(170): # gravel
    x,z=rnd.uniform(15.4,24.6),rnd.uniform(.65,11.35); r=rnd.uniform(.008,.024)
    if min(math.hypot(x-a,z-b) for a in JX for b in JZ)>.64: lathe('marble',[(r,0),(r*.85,r*.6),(0,r*.8)],(64+x,lie(x,z)-.001,33.5+z),5,vary((.6,.52,.42),.3),lambda t,i:1+.25*math.sin(2*t+x*9),dens=.15)
# spare lids leaning on the south wall
with wall(22.9,11.5,'-z'):
    for x,ln in ((-.62,.0),(-.38,.075),(.5,.0)): # each a disc tipped back: its rim on the ground, its top on the wall
        R=.5; c,q=math.cos(.2),math.sin(.2); lathe('terracotta',[(0,0),(R*.98,0),(R,.012),(R*.97,.03),(R*.9,.034),(R*.84,.028),(R*.5,.034),(R*.2,.04),(.055,.042),(.05,.06),(.062,.085),(.05,.1),(0,.102)],(0,0,0),30,vary((.92,.84,.76),.12),axis=lambda e,x=x,ln=ln,c=c,q=q:(x+e[0],(R-e[2])*c+e[1]*q+.002,.012+ln+(R+e[2])*q+e[1]*c),dens=.7)
# an old vine on canes against the east wall, dropping its leaves
LEAF=[(0,-.1),(.35,-.42),(.62,-.2),(.9,-.28),(.86,.08),(1.,.42),(.58,.46),(.42,.72),(0,1.),(-.42,.72),(-.58,.46),(-1.,.42),(-.86,.08),(-.9,-.28),(-.62,-.2),(-.35,-.42)]
LV=((.32,.42,.16),(.42,.48,.18),(.62,.52,.2),(.7,.42,.16),(.6,.24,.13),(.38,.45,.2))
def leaf(o,u,v,s,t):
    n=N(X(u,v)); ch=k.chart(Z,2*s,1.6*s,.35); c=V(o,K(v,s*.25)); m=len(LEAF); P_=[V(V(o,V(K(u,a*s*.55),K(v,b*s*.55+.0))),K(n,-.1*s*(a*a+.4*b*b))) for a,b in LEAF]; c=V(c,K(n,.02*s))
    for i in range(0,m,2): q=[P_[i],P_[(i+1)%m],P_[(i+2)%m]]; k.poly(Z,'linen',[c]+q,[(0,0),(.1,0),(.1,.1),(0,.1)],[(ch,0,0),(ch,2*s,0),(ch,2*s,1.6*s),(ch,0,1.6*s)],mul(t,.92+.16*(i%4==0)),n,True,False)
with wall(24.75,9.3,'-x'):
    for x in (-1.7,-.6,.5,1.6): tube('wood_fine',[(x,0,.05),(x+.03,3.0,.05)],.014,(.9,.78,.55),6)
    for y in (1.1,1.9,2.7): tube('wood_fine',[(-1.9,y,.075),(0,y+.02,.075),(1.85,y-.01,.075)],.011,(.9,.78,.55),6)
    TR=[(0,0,.09),(.04,.35,.1),(-.05,.75,.09),(.03,1.1,.1)]; tube('wood_beam',TR,[.055,.042,.036,.034],(.42,.34,.28),8,.7); arms=[[(.03,1.08,.1),(.4,1.25,.1),(.9,1.2,.1),(1.7,1.3,.1)],[(.03,1.08,.1),(-.35,1.3,.1),(-.8,1.75,.1),(-1.7,1.95,.1)],[(.03,1.1,.1),(.15,1.6,.1),(.5,2.1,.1),(1.4,2.65,.1)],[(-.35,1.3,.1),(-.3,1.9,.1),(-.6,2.5,.1),(-1.4,2.8,.1)]]
    for A in arms:
        tube('wood_beam',A,[.028,.022,.016,.008],(.42,.34,.28),6,.5)
        for (p0,p1) in zip(A,A[1:]):
            for _ in range(int(math.dist(p0,p1)/.023)):
                t=rnd.random(); c=V(p0,K(S(p1,p0),t)); g=rnd.uniform(-1.1,1.1); s=rnd.uniform(.07,.12); tl=rnd.uniform(.15,.9); u=N((math.cos(g),math.sin(g)*.6,rnd.uniform(-.4,.4))); vv=N((-math.sin(g)*.6+rnd.uniform(-.2,.2),-1,tl)); u=N(S(u,K(vv,D(u,vv)))); o=(c[0]+rnd.uniform(-.16,.16),c[1]+rnd.uniform(-.14,.18),.1+rnd.uniform(.02,.12)); 
                if X(u,vv)[2]<0: u=K(u,-1)
                leaf(o,u,vv,s,vary(rnd.choice(LV),.15))
    for x,y in ((.62,1.12),(1.3,1.18),(-.6,1.5),(.45,1.95),(-1.3,1.8)):
        t=rnd.choice(BLUE_); [berry(x+u*math.cos(b),y-.04-l,.14+u*.8*math.sin(b),.011,vary(t,.25)) for l,u,b in [(e*.16,(1-e)*.045+.008,rnd.uniform(0,6.283)) for e in [rnd.random() for _ in range(24)]]]
for i in range(130):
    x,z=(24.6-abs(rnd.gauss(0,1.5)),9.2+rnd.gauss(0,1.3)) if i<75 else (rnd.uniform(15.5,24.5),rnd.uniform(.8,11.2)); x=clamp(x,15.4,24.6); z=clamp(z,.65,11.35)
    if min(math.hypot(x-a,z-b) for a in JX for b in JZ)<.66: continue
    g=rnd.uniform(0,6.28); u=(math.cos(g),rnd.uniform(-.12,.12),math.sin(g)); vv=N((math.sin(g),rnd.uniform(-.12,.12),-math.cos(g))); leaf((64+x,lie(x,z)+.022,33.5+z),N(u),vv,rnd.uniform(.06,.11),vary(rnd.choice(LV[2:5]+((.45,.3,.18),)),.2))
for x,z,f in ((21.3,11.5,'-z'),(15.25,7.1,'+x'),(24.75,5.0,'-x')): bracket(64+x,1.75,33.5+z,f,False)
rake(16.1,'-z',11.5,shovel=True); broom(16.7,11.5,'-z',.18)
finish()
