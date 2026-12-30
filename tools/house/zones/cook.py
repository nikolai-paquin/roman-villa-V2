"""Kitchen, the north corridor and the jar store."""
from lib import *
import farm
from farm import mul,mix,clamp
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
def billet(p,d,L,r,roll=0.,arc=math.pi,wood=(1.2,.95,.7),bark=(.5,.41,.35),seg=4,dens=.3):
    """A split log: p = the middle of one end, d = the way it lies, arc = how much of the round trunk it keeps."""
    d=N(d); a=N(X(d,(0,1,0) if abs(d[1])<.9 else (1,0,0))); b=X(d,a); full=arc>6.2; O=[(r*math.cos(roll+arc*i/seg)*(1+.06*math.sin(i*2.7+roll)),r*math.sin(roll+arc*i/seg)) for i in range(seg if full else seg+1)]+([] if full else [(0,0)]); m=len(O); c=(sum(q[0] for q in O)/m,sum(q[1] for q in O)/m)
    P=lambda q,l:V(p,V(K(d,l),V(K(a,q[0]),K(b,q[1])))); per=sum(math.dist(O[i],O[(i+1)%m]) for i in range(m)); ch=k.chart(Z,L,per,dens); run=0; u0=rnd.random()
    for i in range(m):
        q0,q1=O[i],O[(i+1)%m]; l=math.dist(q0,q1); out=((q0[0]+q1[0])/2-c[0],(q0[1]+q1[1])/2-c[1]); e=(q1[1]-q0[1],q0[0]-q1[0]); e=e if e[0]*out[0]+e[1]*out[1]>0 else (-e[0],-e[1]); rind=full or i<seg
        k.poly(Z,'wood_beam',[P(q0,0),P(q0,L),P(q1,L),P(q1,0)],[(u0,run/2),(u0+L/2,run/2),(u0+L/2,(run+l)/2),(u0,(run+l)/2)],[(ch,0,run),(ch,L,run),(ch,L,run+l),(ch,0,run+l)],bark if rind else wood,V(K(a,e[0]),K(b,e[1])),True,rind); run+=l
    for l,s in ((0,-1),(L,1)): c2=k.chart(Z,2*r,2*r,dens); k.poly(Z,'wood_fine',[P(q,l) for q in O],[(u0+q[0],q[1]) for q in O],[(c2,q[0]+r,q[1]+r) for q in O],mul(wood,.95),K(d,s))
def logs(w,h,deep,r=.055,keep=1.):
    """Split wood piled across a niche w wide, ends to the front (+z at 0), the pile h high."""
    y=0; row=0
    while y+r<h:
        x=-w/2+r*(1+.6*(row%2))
        while x<w/2-r*.8:
            if rnd.random()<keep: q=r*rnd.uniform(.85,1.2); billet((x,y+r*.55,-rnd.uniform(.0,.07)),(rnd.uniform(-.04,.04),rnd.uniform(-.02,.02),-1),deep,q,rnd.choice((0,.4,math.pi,2.7,1.5)),rnd.choice((math.pi,math.pi,1.7,6.283)),vary((1.2,.95,.7),.15),vary((.5,.41,.35),.2))
            x+=r*1.85
        y+=r*1.35; row+=1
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
def archring(c,s,z,a,r,wide,deep,n,tint=(.95,.85,.78),mat='terracotta',dens=.35):
    """Bricks set on edge round an arch, their faces at z."""
    for i in range(n):
        t0,t1=math.pi*(i+.06)/n,math.pi*(i+.94)/n; slab(mat,[(q*math.cos(t),(q+r-a)*math.sin(t)) for q,t in ((a,t0),(a+wide,t0),(a+wide,t1),(a,t1))],(c,s,z-deep),E1,E2,deep,vary(tint,.2),.005,dens=dens)
def tiles(x0,z0,x1,z1,y0,y1,nx,nz,tint=(.95,.85,.78),mat='terracotta'):
    for i in range(nx):
        for j in range(nz): box(mat,(x0+(x1-x0)*i/nx+.003,y0,z0+(z1-z0)*j/nz+.003),(x0+(x1-x0)*(i+1)/nx-.003,y1+rnd.uniform(-.004,.0),z0+(z1-z0)*(j+1)/nz-.003),.005,vary(tint,.18),0,('-y',),dens=.55)
# ---------------------------------------------------------------- things
CRUST=(1.5,.95,.6); GOLD=(.82,.5,.22); IRONT=(.5,.48,.46)
def loaf(x,y,z,r=.1):
    """The round loaf of the town bakeries, scored into eight."""
    a=rnd.random(); q=vary(CRUST,.14); PR=[(0,0),(r*.9,.002),(r,r*.2),(r*.97,r*.42),(r*.72,r*.62),(r*.4,r*.7),(0,r*.66)]; lathe('leather',PR,(x,y,z),24,q,lambda t,i:1-(.1*(abs(math.cos(4*(t+a)))**14) if 1<=i<=4 else 0),dens=.7); ch=k.chart(Z,.05,.1,.3)
    for i in range(8):
        t=(i+.0)*math.pi/4-a; u=(math.cos(t),0,math.sin(t)); s=(-u[2],0,u[0])
        for (r0,y0,w0),(r1,y1,w1) in (lambda L:zip(L,L[1:]))([(r*a_,r*b_,w_) for a_,b_,w_ in ((.88,.415,.003),(.8,.51,.005),(.655,.643,.006),(.4,.716,.004),(.05,.678,.001))]): k.poly(Z,'leather',[V((x,y+yy,z),V(K(u,rr),K(s,e*w))) for rr,yy,e,w in ((r0,y0,-1,w0),(r0,y0,1,w0),(r1,y1,1,w1),(r1,y1,-1,w1))],[(0,0),(.01,0),(.01,.05),(0,.05)],[(ch,.02,.0),(ch,.03,.0),(ch,.03,.05),(ch,.02,.05)],mul(q,.35),E2)
def onion(x,y,z,r=.036,tint=None):
    t=vary(tint or rnd.choice(((.78,.45,.2),(.55,.2,.2),(.82,.52,.26))),.15); lathe('stucco',[(0,0),(r*.55,r*.08),(r*.95,r*.5),(r,r*.85),(r*.75,r*1.32),(r*.28,r*1.6),(r*.1,r*1.75),(r*.13,r*2.),(0,r*2.05)],(x,y,z),10,t,tints=[mul(t,.8),t,t,t,t,mul(t,1.15),mul(t,1.15),mul(t,1.1)],dens=.3)
def garlic(x,y,z,L=.5):
    rope((x,y,z),(x,y-L,z),.007,mat='straw',tint=(.9,.85,.6),seg=2)
    for i in range(int(L/.045)): a=i*2.4; lathe('stucco',[(0,0),(.018,.005),(.026,.02),(.017,.038),(.005,.05),(0,.055)],(x+.024*math.cos(a),y-L+i*.045,z+.024*math.sin(a)),8,vary((1,.93,.86),.08),lambda t,i:1+.08*math.cos(5*t),dens=.25)
def herbs(x,y,z,L=.4,r=.09,tint=(.5,.6,.3),n=15):
    """A bunch tied at the stalks and hung head down: narrow leaves fanning out below the string."""
    lathe('straw',[(.016,-.1),(.02,-.05),(.012,0),(.02,.03),(0,.035)],(x,y,z),7,mul(tint,.8),dens=.3); lathe('sacking',[(.019,-.03),(.021,-.015),(.017,0)],(x,y,z),7,(.8,.7,.5),dens=.3); CH=[k.chart(Z,.06,L) for _ in range(4)] # light: three sides of the bunch, and its inside
    for i in range(n):
        a=i*2.4+rnd.uniform(-.3,.3); q=r*(.35+.65*((i+.5)/n)**.5)*rnd.uniform(.8,1.15); l=L*rnd.uniform(.72,1.05); w=r*rnd.uniform(.2,.34); u=(math.cos(a),0,math.sin(a)); s=(-u[2],0,u[0]); t=vary(tint,.3); C=[V(K(u,q*e),(x,y-l*g,z)) for e,g in ((.12,.1),(.7,.45),(1.,.74),(.85,1.))]; W=(.12,.8,1.,.05)
        for (p0,w0),(p1,w1),v in zip(zip(C,W),zip(C[1:],W[1:]),(0,.33,.66)):
            for sg in (1,-1): m=V(K(u,sg),(0,.35*sg,0)); ch=CH[int(a%6.2832/2.0944)%3 if sg>0 else 3]; o_=K(m,.0012); k.poly(Z,'straw',[V(V(p0,o_),K(s,-w*w0)),V(V(p0,o_),K(s,w*w0)),V(V(p1,o_),K(s,w*w1)),V(V(p1,o_),K(s,-w*w1))],[(a,v),(a+.08,v),(a+.08,v+.12),(a,v+.12)],[(ch,0,v*L),(ch,.06,v*L),(ch,.06,(v+.34)*L),(ch,0,(v+.34)*L)],t if sg>0 else mul(t,.75),m)
def pan(x,y,z,r=.13,deep=.05,L=.2,mat='bronze',tint=(1.2,1.0,.75)):
    """A long-handled pan hanging on a peg at (x,y), its bowl turned to the wall."""
    c=y-L-r; T=lambda p:(x+p[0],c+p[2],z+p[1]); lathe(mat,[(0,deep),(r*.8,deep),(r*.94,deep*.6),(r,0),(r*.93,.002),(r*.75,deep*.8),(0,deep*.85)],(0,0,0),20,vary(tint,.1),axis=T,dens=.5)
    slab(mat,[(-.012,0),(.012,0),(.016,L*.75),(.022,L*.9),(.012,L+.012),(-.012,L+.012),(-.022,L*.9),(-.016,L*.75)],(x,c+r*.96,z+.004),E1,E2,.008,tint,.002,dens=.4)
def ladle(x,y,z,L=.36,r=.035,mat='bronze',tint=(1.2,1.,.75)):
    tube(mat,[(x,y-.02,z+.012),(x,y+.012,z+.008),(x,y+.006,z-.004),(x,y-.03,z),(x,y-L,z)],[.003,.004,.004,.004,.005],tint,5); lathe(mat,[(0,-r),(r*.7,-r*.75),(r,-r*.2),(r,0),(r*.9,0),(r*.6,-r*.6),(0,-r*.8)],(x,y-L,z+r*.7),12,tint,dens=.4)
def sieve(x,y,z,r=.16,rot=0.):
    """A bent-wood hoop with a woven bottom, hung flat on a wall."""
    T=lambda p:(x+p[0],y-r+p[2],z+p[1]); lathe('wood_fine',[(r,.0),(r,.07),(r*.965,.07),(r*.965,.02)],(0,0,0),22,(1.1,.85,.6),axis=T,dens=.4); lathe('sacking',[(r*.965,.02),(0,.026)],(0,0,0),22,(1.1,1,.85),axis=T,dens=.4)
def pegs(w,n,y=0,tint=OAK):
    box('wood_boards',(-w/2,y-.045,0),(w/2,y+.045,.022),.005,vary(tint,.1),0,('-z',)); X_=[-w/2+w*(i+.5)/n for i in range(n)]
    for x in X_: tube('wood_fine',[(x,y,.015),(x,y+.012,.06),(x,y+.03,.1)],[.011,.01,.012],vary(WALNUT,.1),6)
    return X_
def ham(x,y,z,L=.42,r=.1):
    rope((x,y+.14,z),(x,y,z),.005,seg=1); a=rnd.uniform(0,6); lathe('leather',[(0,-L),(r*.55,-L*.97),(r*.95,-L*.82),(r,-L*.62),(r*.72,-L*.36),(r*.36,-L*.16),(r*.3,-.02),(r*.38,0),(0,.01)],(x,y,z),12,vary((1.05,.7,.55),.12),lambda t,i:1+.12*math.cos(t+a),dens=.5)
def broom(x,z,face,lean=.16,L=1.35):
    with wall(x,z,face):
        T=lambda s:(0,L*s,.05+lean*(1-s)); tube('wood_fine',[T(.24),T(1)],.012,WALNUT,7); d=N(S(T(1),T(0))); a=E1; b=X(d,a)
        lathe('straw',[(.075,0),(.08,.03),(.062,.2),(.03,.33),(.02,.4),(0,.4)],(0,0,0),14,(1,.85,.6),lambda t,i:1+.09*math.cos(t*7+i),axis=lambda p:V(T(0),V(V(K(a,p[0]),K(d,p[1]+.01)),K(b,p[2]*.6))),dens=.5)
        for q in (.24,.3): lathe('sacking',[(.052-q*.05,q),(.05-q*.05,q+.012)],(0,0,0),12,(.5,.4,.3),axis=lambda p:V(T(0),V(V(K(a,p[0]),K(d,p[1]+.01)),K(b,p[2]*.6))),dens=.3)
def ash(x,y,z,rx,rz,fire=None,m=120):
    """A low heap of ash and soot that thins out to nothing: its edge dips just under the surface it lies on, and crumbs of ash and charcoal lie scattered beyond it. fire = (x, z) of a flame over it: sootier there, or the strong light would turn it white."""
    o=rnd.uniform(0,40); T=[6.283185*i/m for i in range(m)]; su,sv=SCALE['dirt']; ch=k.chart(Z,2.8*rx,2.8*rz,1.3)
    rim=[1+.09*math.sin(2*t+o)+.06*math.sin(5*t+2*o)+.34*(noise(9*math.cos(t)+o,9*math.sin(t)+o,2.1)-.5)+.2*(noise(9*math.cos(t)+o,9*math.sin(t)+o,.7,3)-.5)+.22*(noise(9*math.cos(t)+o,9*math.sin(t)+o,.33,8)-.5)+rnd.uniform(-.03,.03) for t in T]; RR=(0,.16,.32,.48,.63,.76,.87,.95,1.)
    def at_(i,q): # a point of the heap, q = 0 in the middle and 1 at its edge
        i%=m; t=T[i]; r=q*(rim[i]*q**3+(1-q**3)); px,pz=r*rx*math.cos(t),r*rz*math.sin(t); g=noise(px+o,pz,.075,5); f=noise(px+o,pz,.022,6); hgt=.03*(1-q)**.85*(.55+.9*g)+.006*(f-.5)*min(1,(1-q)*5)-.007*q**10
        v=(.17+.24*g+.2*(f-.5)-.05*q**2)*(1-.55*clamp(noise(px-o,pz,.05,9)*2.6-1.5)); v/=1+(2.8*math.exp(-(math.dist((x+px,z+pz),fire)/.15)**2) if fire else 0); c=(v*.84,v*1.24,v*2.1); # grey, once the brown of the earth texture is taken out
        return (x+px,y+hgt,z+pz),mix(c,(.3,.23,.195),clamp((q-.82)/.18)*.7),(px,pz)
    for q0,q1 in zip(RR,RR[1:]):
        for i in range(0,m,1 if q0>.5 else 2):
            e=1 if q0>.5 else 2; C=[at_(i,q0),at_(i,q1)]+([at_(i+1,q1)] if e==2 and q1>.6 else [])+[at_(i+e,q1)]+([at_(i+e,q0)] if q0 else [])
            face('dirt',[c[0] for c in C],[(c[2][0]/su+o,c[2][1]/sv) for c in C],[(ch,c[2][0]+1.4*rx,c[2][1]+1.4*rz) for c in C],[c[1] for c in C],E2)
    CR=[k.chart(Z,.04,.04,.5) for _ in range(8)]
    for _ in range(int(260*(rx+rz))):
        i=rnd.randrange(m); q=rim[i]*(.93+abs(rnd.gauss(0,.11))); r=rnd.choice((.0025,.003,.004,.005,.007,.01)); px,pz=x+q*rx*math.cos(T[i]),z+q*rz*math.sin(T[i]); c=vary((.13,.115,.11),.35) if rnd.random()<.5 else vary((.28,.41,.68),.25); w=rnd.uniform(0,6); B_=[(px+r*rnd.uniform(.7,1.3)*math.cos(w+1.5708*j),y-.003,pz+r*rnd.uniform(.7,1.3)*math.sin(w+1.5708*j)) for j in range(4)]; top=(px+rnd.uniform(-.3,.3)*r,y+r*rnd.uniform(.7,1.2),pz+rnd.uniform(-.3,.3)*r); h_=CR[i*8//m]
        for j in range(4): p,q_=B_[j],B_[(j+1)%4]; k.poly(Z,'dirt',[p,q_,top],[(0,0),(.02,0),(.01,.02)],[(h_,0,0),(h_,.08,0),(h_,0,.08)],mul(c,rnd.uniform(.8,1.1)),V(S(K(V(p,q_),.5),(px,y,pz)),(0,.4*r,0)),True,False)
def embers(x,y,z,rx,rz,n=26,hot=.45,fire=None):
    """A raked bed of ash with charcoal on it, some of it glowing."""
    ash(x,y,z,rx,rz,fire)
    for i in range(n):
        t,q=rnd.uniform(0,6.283),rnd.random()**.6*.9; g=rnd.random()<hot and q<.72; r=rnd.uniform(.016,.034); lump('stucco' if g else 'dirt',x+q*rx*math.cos(t),y+.026*(1-q),z+q*rz*math.sin(t),r,rnd.choice(((.5,.1,.014),(.45,.07,.01),(.55,.15,.03))) if g else vary((.2,.17,.16),.3),r*rnd.uniform(1,1.5),5,.22,.2)
def ring(x,y,z,r,t=.007,tint=IRONT,mat='bronze',sides=5,n=18): tube(mat,[(x+r*math.cos(i/n*6.283185),y,z+r*math.sin(i/n*6.283185)) for i in range(n)],t,tint,sides,closed=True)
def trivet(x,z,y0,y1,r):
    """An iron ring on three splayed legs."""
    ring(x,y1-.007,z,r); ring(x,y0+(y1-y0)*.35,z,r*.95,.004)
    for j in range(3): a=j*2.0944+.6; c,s=math.cos(a),math.sin(a); tube('bronze',[(x+c*(r-.004),y1-.01,z+s*(r-.004)),(x+c*r,y0+.03,z+s*r),(x+c*(r+.03),y0+.006,z+s*(r+.03))],[.007,.006,.008],IRONT,5)
def sack(w,h,x=0,y=0,z=0,tint=(1,.94,.82)):
    """A full sack tied at the neck: a sagging belly, folds drawn in under the cord, two ears."""
    a,lx_,lz_=rnd.uniform(0,6),rnd.uniform(-.1,.1),rnd.uniform(-.06,.1); t=vary(tint,.08); q=lambda i:(0,0,.02,.03,.05,.08,.14,.2,.16,.2,.12,0)[min(i,11)]
    lathe('sacking',[(0,0),(w*.4,.005),(w*.52,h*.07),(w*.56,h*.22),(w*.53,h*.42),(w*.44,h*.6),(w*.29,h*.73),(w*.12,h*.81),(w*.1,h*.835),(w*.16,h*.9),(w*.2,h),(0,h*.9)],(0,0,0),26,t,lambda b,i:1+.05*math.sin(2*b+a)+.035*math.sin(3*b-a+i*.5)+q(i)*math.cos(9*b+a),axis=lambda p:(x+p[0]+lx_*(p[1]/h)**2*w,y+p[1]*(1+.03*math.sin(3*math.atan2(p[2],p[0])+a)),z+p[2]*.92+lz_*(p[1]/h)**2*w),tints=[mul(t,.75),mul(t,.85),t,t,t,t,t,mul(t,.85),t,t,mul(t,.7)],dens=.7)
    ring(x+lx_*.68*w,y+h*.825,z+lz_*.68*w,w*.115,.008,(.7,.55,.35),'sacking',5,10)
def opensack(w,h,x,y,z,fill,tint=(1,.94,.82)):
    """A sack with its mouth rolled down, showing what is in it: fill = (surface, tint)."""
    lathe('sacking',[(0,0),(w*.42,.01),(w*.53,h*.14),(w*.55,h*.45),(w*.5,h*.78),(w*.47,h*.86),(w*.55,h*.88),(w*.57,h*.94),(w*.5,h),(w*.43,h*.96),(w*.42,h*.8)],(x,y,z),20,vary(tint,.08),lambda t,i:1+.045*math.sin(t*3+i*.7)+.03*math.sin(t*7+i*1.3),dens=.7); lathe(fill[0],[(w*.45,h*.84),(w*.3,h*.9),(0,h*.95)],(x,y,z),14,fill[1],lambda t,i:1+.05*math.sin(t*2),dens=.5)
def amph(x,y,z,h=.95,lean=0.,turn=0.,seg=12,tint=(1.05,.95,.85),dust=.0,marks=False,cork=True):
    """The lib's wine amphora with fewer sides, dust on its shoulders, a plaster stopper and the shipper's strokes of paint."""
    with here(x,z,turn,y):
        c,s=math.cos(lean),math.sin(lean); A=lambda p:(p[0]*c+p[1]*s,p[1]*c-p[0]*s,p[2]); q=h; t=vary(tint,.14); g=(.95,.93,.9); P=[(0,0),(.022,.004),(.03,.1),(.07,.18),(.12,.3),(.145,.45),(.147,.56),(.13,.63),(.075,.69),(.052,.72),(.046,.8),(.048,.9),(.062,.93),(.066,.99),(.056,1.0),(.044,.98),(0,.95)]
        lathe('terracotta',[(a*q,b*q) for a,b in P],(0,0,0),seg,t,axis=A,dens=.55,tints=[mix(t,g,dust*d) for d in (0,0,0,.1,.15,.3,.7,1,1,.8,.4,.4,.7,.9,.9,.6)])
        if cork: lathe('limewash',[(.05*q,.985*q),(.045*q,1.012*q),(0,1.02*q)],(0,0,0),10,vary((.95,.8,.7),.1),axis=A,dens=.4)
        for sg in (-1,1): tube('terracotta',[A((sg*a*q,b*q,0)) for a,b in ((.048,.905),(.092,.905),(.1,.86),(.1,.74),(.096,.655))],[.012*q,.0125*q,.0125*q,.0125*q,.014*q],mix(t,g,dust*.6),5,.35,caps=False)
        if marks:
            f=rnd.choice(((.3,.06,.04),(.1,.08,.07))); ch=k.chart(Z,.14,.16,.35); R=lambda b:(.052+(.8-b)*.0-(b-.72)*.02)*q
            for r_ in range(rnd.choice((1,2,2))):
                b=.86-r_*.055; a0=-1.05
                while a0<.95:
                    da=rnd.uniform(.12,.3); lh=rnd.uniform(.018,.034); sl=rnd.uniform(-.12,.12); w_=.055 if rnd.random()<.6 else da*.8
                    for sd in (math.pi,):
                        pt=lambda a,bb:A((R(bb)*1.035*math.cos(sd+a),bb*q,R(bb)*1.035*math.sin(sd+a))); k.poly(Z,'stucco',[pt(a0,b),pt(a0+w_,b),pt(a0+w_+sl,b+lh),pt(a0+sl,b+lh)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(ch,.07+a0*.05,b-.72),(ch,.07+a0*.05+.01,b-.72),(ch,.07+a0*.05+.01,b-.7),(ch,.07+a0*.05,b-.7)],f,S(pt(a0+.03,b+.01),A((0,(b+.01)*q,0))))
                    a0+=da

# ---------------------------------------------------------------- walls
DADO=(.46,.2,.14); SM=.82; WH=1.0
finish_room('kitchen',plain(DADO,WH,LIME,smoke=SM,ceil=4.4),floor=None,ceil='wood_boards',ceil_tint=(.2,.155,.125),sill='wood_boards',jamb=('limewash',mul(LIME,.8)))
finish_room('northway',plain((.36,.17,.13),1.15,LIME,smoke=.35,ceil=2.8),floor=None,ceil='wood_boards',ceil_tint=(.4,.32,.25),sill='wood_boards',jamb=('limewash',mul(LIME,.9)))
finish_room('jars',plain(None,1.1,(.8,.76,.69),smoke=.4,ceil=2.6),floor=None,ceil='wood_boards',ceil_tint=(.3,.25,.2),sill='wood_boards',jamb=('limewash',(.8,.76,.69)))
def limed(y,mid):
    """The kitchen wall's own colour at a height."""
    if mid<WH: return mul(DADO,.78+.22*clamp(y/.25))
    if mid<WH+.045: return (.25,.14,.1)
    return tuple(c*(1-SM*(.62,.68,.74)[i]*clamp((y-1.2)/3.2)**1.3) for i,c in enumerate(LIME))
FIRES=((26.05,.55),(27.1,1.),(28.75,1.05),(31.5,.95)) # where smoke has been climbing the wall for years
def soot(a,y):
    q=1
    for f,s in FIRES: q*=1-s*.93*math.exp(-((a-f)/(.3+.4*max(0,y-.8)))**2)*clamp((y-.7)/.35)*(1-.35*clamp((y-2.6)/2))
    return q*(.86+.14*noise(a*3,y*2,1))*(1-.5*clamp((y-.9)/1.4)*(.6+.4*noise(a,y,.9,7)))
def sooty(c,q): return tuple(v*(q*(1,.94,.88)[i]+(1-q)*.045) for i,v in enumerate(c))
YL=lines(.85,4.5,.3,WH,WH+.045,2.2,3.3); W0,W1=64+25.2,64+32.5
coat('x',33.5+.5,1,lines(W0,W1,.3,64+27,64+27.9,64+30,64+30.9),[0,.45]+YL,lambda a,y,m:sooty(limed(y,m),soot(a-64,max(y,.71)) if y>.5 else 1),gaps('x',33.5+.5))
def side(fixed,sg,x,reach,power=1.2,stain=None): # a side wall: smoke from the hearth fading out along it
    g=gaps('z',fixed); e=[q for h in g for q in h[:2]]; v=[q for h in g for q in h[2:]]+[WH,WH+.045]
    coat('z',fixed,sg,grid(34,45,.8,[(34,34+reach+.4,.4)]+([(37.2,39,.15)] if stain else []),e),grid(0,4.5,.42,[(.85,1.5,.11)] if stain else [],v),lambda a,y,m:mul(sooty(limed(y,m),1-(1-soot(x,y)*.75)*clamp((34+reach-a)/(reach-.4 if reach>3.4 else reach-.4))**power if y>.8 else 1),stain(a,y) if stain else 1),g)
side(W0,1,25.2,3.6); side(W1,-1,32.5,3.2,stain=lambda a,y:1-.5*math.exp(-((a-38.1)/(.18+.3*max(0,1.5-y)))**2)*clamp((1.45-y)/.25)*clamp((y-.6)/.25)) # and the damp streak behind the water spout

# ---------------------------------------------------------------- floors: brick in the kitchen, beaten clay in the corridor, earth among the jars
def trod(x,z):
    q=.74+.3*noise(x,z,1.1,1)+.14*noise(x,z,.35,2); q*=1-.42*math.exp(-((x-27.9)/2.6)**2-((z-1.9)/.8)**2); q*=1-.55*clamp(1.25-math.hypot((x-31.6)/.75,(z-4.6)/1.05)); q*=.72+.28*clamp(min(x-25.2,32.5-x,11.5-z)/.45); w=clamp(1.3-math.hypot((x-28.4)/1.8,(z-3.6)/1.4))
    return mix(mul((.92,.86,.8),q),(1.0,.93,.86),w*.25)
with at(0,0): ground('herringbone',(25.2,.5,32.5,11.5),.42,trod)
clayey=lambda c,edge:lambda x,z:mul(c,(.78+.34*noise(x,z,1.3,3)+.12*noise(x,z,.4,4))*(.68+.32*clamp(edge(x,z)/.4)))
with at(0,0):
    ground('clay',(.5,11.95,28.8,13.45),.36,clayey((.8,.68,.58),lambda x,z:min(z-11.95,13.45-z)+(.3 if 16.9<x<18.3 or 27.4<x else 0))); ground('clay',(27.35,13.45,28.8,18.05),.36,clayey((.8,.68,.58),lambda x,z:min(x-27.35,28.8-x))); ground('clay',(16.85,13.45,18.35,17.4),.36,clayey((.8,.68,.58),lambda x,z:min(x-16.85,18.35-x)))
    ground('dirt',(.5,9.75,14.8,11.5),.35,clayey((.72,.66,.6),lambda x,z:min(z-9.7,.4)))

# ---------------------------------------------------------------- kitchen: roof timbers
KZ=[.98,2.12,3.27,4.42,5.6,6.76,7.92,9.08,10.24,11.2]
for i,z in enumerate(KZ):
    with at(28.85,z): big=i in (4,); box('wood_beam',(-3.65,4.22 if not big else 4.16,-.1),(3.65,4.5,.1),.018,vary(mul((.3,.225,.175),.62 if z<4 else .85),.14),0,('+y',))
def hook(x,z,y,top=4.22): tube('bronze',[(x,top,z),(x,y+.05,z),(x+.018,y+.012,z),(x,y,z),(x-.018,y+.014,z)],.004,IRONT,4,.2,caps=False)

# ---------------------------------------------------------------- kitchen: the cooking bench
for w,h,d,p in each('hearth'):
    SO=lambda q:mul(LIME,q); b=.03; box('limewash',(-w/2,0,-d/2),(w/2,h-.052,d/2),b,SO(.62),0,('-y','+z','-z')); AR=[(-1.5,.52,.3,.33),(0,.52,.3,.33),(1.5,.52,.3,.33)]; arcade(-w/2+b,w/2-b,0,h-.05,d/2,.95,AR,'limewash',SO(.68),('brick',(.42,.36,.33)))
    for c,a,s,r in AR: archring(c,s,d/2+.014,a,r,.115,.05,13)
    tiles(-w/2,-d/2,w/2,d/2-.13,h-.05,h,14,4,(.62,.53,.48)); tiles(-w/2,d/2-.13,w/2,d/2+.015,h-.05,h+.035,17,1,(.8,.68,.6)) # tiled top, a low kerb along the front
    for c,wd,ht,keep in ((-1.5,.98,.44,.95),(0,.98,.5,1.),(1.5,.98,.24,.9)):
        with here(c,d/2-.14): logs(wd,ht,.62,.058,keep)
    with here(1.62,d/2-.32,.35): basket(.17,.2,0,.27,0) ; [lump('dirt',rnd.uniform(-.1,.1),.44+rnd.uniform(0,.03),rnd.uniform(-.1,.1),.035,vary((.2,.17,.16),.3),seg=5) for _ in range(9)] # charcoal
    lx=lambda q:q-27.9
    embers(lx(26.05),h,-.02,.34,.28,34,.4); embers(lx(27.18),h,.0,.36,.31,44,.55,(lx(27.4),.06)); embers(lx(28.8),h,-.04,.54,.29,64,.55,(lx(28.74),-.04))
    trivet(lx(27.1),-.07,h,.98,.145); trivet(lx(28.4),-.12,h,.98,.1); trivet(lx(29.1),.08,h,.98,.1); trivet(lx(28.72),.23,h,.98,.075)
    fire(lx(27.4),h+.03,.06,.34,.27,.2,.17); fire(lx(28.74),h+.03,-.04,.42,.24,.26,.16)
    with here(lx(26.05),-.02,.08): # gridiron with sausages
        for s in (-1,1): tube('bronze',[(-.25,h+.11,s*.17),(.25,h+.11,s*.17)],.008,IRONT,5); [tube('bronze',[(a,h+.11,s*.17),(a,h+.005,s*.18)],.008,IRONT,5) for a in (-.24,.24)]
        for i in range(9): a=-.23+i*.0575; tube('bronze',[(a,h+.112,-.17),(a,h+.112,.17)],.0045,IRONT,4)
        tube('bronze',[(.25,h+.11,.03),(.5,h+.1,.05),(.5,h+.1,-.05),(.25,h+.11,-.03)],.006,IRONT,5)
        for i,(a,b) in enumerate(((-.14,.06),(-.03,-.05),(.09,.05))): tube('leather',[(a-.085,h+.133,b-.03),(a-.06,h+.136,b-.03),(a,h+.137,b+.01),(a+.06,h+.136,b+.0),(a+.085,h+.133,b)],[.008,.017,.019,.017,.007],vary((1.1,.62,.45),.15),7,.6)
    with here(lx(29.92),-.1): pot('jar',0,h,-.2,.62,(.9,.8,.72)); pot('pot',.02,h,.22,.85,(.42,.38,.36)); tube('wood_fine',[(.02,h+.05,.2),(.1,h+.34,.12)],.007,WALNUT,5)
    with here(lx(25.78),.36): pot('jug',0,h,0,.95,(1.1,.9,.75)); pot('dish',.0,h,-.72,1.1,(1.15,.62,.5)); [lump('stucco',rnd.uniform(-.06,.06),h+.02,-.72+rnd.uniform(-.05,.05),.012,(.95,.92,.86),seg=5) for _ in range(6)]
    # poker, tongs
    tube('bronze',[(lx(27.65),h+.045,.5),(lx(27.62),h+.02,.0),(lx(27.6),h+.02,-.15)],.007,IRONT,5); tube('bronze',[(lx(29.55),h+.02,-.1),(lx(29.62),h+.045,.5)],.006,IRONT,5); tube('bronze',[(lx(29.55),h+.02,-.1),(lx(29.66),h+.045,.49)],.006,IRONT,5)

# ---------------------------------------------------------------- kitchen: the bread oven
for w,h,d,p in each('oven'):
    B=.72; box('brick',(-w/2,0,-d/2),(w/2,B-.062,d/2),.02,(.8,.72,.66),0,('-y','+z')); arcade(-w/2+.02,w/2-.02,0,B-.06,d/2,.9,[(0,.48,.2,.3)],'brick',(.82,.74,.68),('brick',(.4,.34,.31))); archring(0,.2,d/2+.012,.48,.3,.11,.05,13)
    with here(0,d/2-.12): logs(.9,.34,.6,.055,.95)
    tiles(-w/2,-d/2,w/2,d/2,B-.06,B,6,5,(.75,.65,.58))
    R=.84; Hh=h-B; dome=[(R*1.0,0),(R*1.01,.1),(R*.985,.25),(R*.93,.42),(R*.83,.58),(R*.68,.73),(R*.48,.86),(R*.24,.945),(0,.985)]; zc=-.1; sq=.82
    a,s,zf=.27,.16,.6; ch=k.chart(Z,2*math.pi*R,1.3); NU,NV=52,18
    def DP(i,j): t=i/NU*6.283185; g=j/NV*math.pi/2; r=R*math.cos(g)**.8*(1+.012*math.sin(t*3+j*.4)+.008*math.sin(t*7+j)); return (r*math.cos(t),B+Hh*.985*math.sin(g)**.93,zc+r*math.sin(t)*sq)
    def DQ(t,g,off=0.): # a point of the dome, off = how far outside its skin
        r=R*max(0.,math.cos(g))**.8*(1+.012*math.sin(t*3+g*4.6)+.008*math.sin(t*7+g*11))+.02*(farm.fbm(t*2.2,g*2.,.7,5)-.5)*math.cos(g); y=Hh*.985*math.sin(g)**.93; e=1+off/R; return (r*e*math.cos(t),B+y*(1+off/Hh),zc+r*e*math.sin(t)*sq)
    bare=lambda t,g:(farm.fbm(t*1.9,g*1.7,.62,97)-.565)*1.6+.16*math.exp(-(g/.16)**2)-.5*max(0,g-1.05)+.1*(farm.noise(t*3,g*3,.16,98)-.5) # where the clay has come away from the brick
    def claytint(p): # washed with lime once, smoked since; blackest above the mouth, rubbed by hands at the sides
        soot_=math.exp(-(p[0]/(.2+.5*max(0,p[1]-B-.45)))**2-((p[1]-B-.72)/.3)**2)*(p[2]>zc); n_=farm.fbm(p[0]+p[2]*.7,p[1],.42,5); c=mul(mix((1.62,1.36,1.1),(1.24,.95,.72),clamp(n_*2.2-.55)),(.62+.38*clamp((p[1]-B)/.22))*(.82+.36*farm.noise(p[0]*1.3+p[2],p[1]*1.3,.13,8))); return mul(c,1-.8*soot_)
    NU,NV=64,24
    for i in range(NU):
        for j in range(NV):
            G=[(i/NU*6.283185,j/NV*1.5708),((i+1)/NU*6.283185,j/NV*1.5708),((i+1)/NU*6.283185,(j+1)/NV*1.5708),(i/NU*6.283185,(j+1)/NV*1.5708)]; m=DQ((i+.5)/NU*6.283185,(j+.5)/NV*1.5708); e=(m[1]-B-s)/.31
            if m[2]>0 and abs(m[0])<.345*(1 if e<0 else max(0,1-e*e)**.5): continue # the mouth
            nn=(m[0],(m[1]-B+.05)*1.1,(m[2]-zc)/sq/sq); G=G[:3] if j==NV-1 else G; A_,C_,E_=farm.cut(G,bare)
            for poly_,off,mat_ in ((A_,-.022,'brick'),(C_,0.,'clay')):
                if len(poly_)<3: continue
                poly_=poly_[::-1] # wound so that the kit need not turn it round, which would mix up the tints
                su,sv=SCALE[mat_]; k.poly(Z,mat_,[DQ(*q,off) for q in poly_],[(q[0]*R/su,q[1]*R*1.08/sv) for q in poly_],[(ch,q[0]*R,q[1]/1.5708*1.3) for q in poly_],[mul(claytint(DQ(*q)),.8) if mat_=='brick' else claytint(DQ(*q)) for q in poly_],nn,True,True)
            if E_ and len(E_)==2: p_,q_=E_; k.poly(Z,'clay',[DQ(*p_),DQ(*q_),DQ(*q_,-.024),DQ(*p_,-.024)],[(0,0),(.05,0),(.05,.01),(0,.01)],[(ch,p_[0]*R,p_[1]/1.5708*1.3),(ch,q_[0]*R,q_[1]/1.5708*1.3)]*2,mul(claytint(DQ(*p_)),.62),(0,1,.3),True,True)
    cc=k.chart(Z,.05,.05,.5)
    for _ in range(15): # cracks from the heat
        t_,g_=rnd.uniform(.2,2.94) if _<10 else rnd.uniform(0,6.28),rnd.uniform(.1,.7); a_=rnd.uniform(.6,2.5); P_=[(t_,g_)]
        for _i in range(rnd.randint(4,8)): a_+=rnd.uniform(-.7,.7); l_=rnd.uniform(.05,.1); P_.append((P_[-1][0]+l_*math.cos(a_)/max(.4,math.cos(P_[-1][1])),min(1.35,P_[-1][1]+l_*math.sin(a_))))
        for i_,(p_,q_) in enumerate(zip(P_,P_[1:])):
            m=DQ(*p_); e=(m[1]-B-s)/.33
            if (m[2]>0 and abs(m[0])<.44 and m[1]<B+.6) or bare(*p_)>-.03 or bare(*q_)>-.03: continue
            w0,w1=[.0065*(1-(e_/(len(P_)-1))**1.6) for e_ in (i_,i_+1)]; d_=math.dist(p_,q_); nx,ny=-(q_[1]-p_[1])/d_,(q_[0]-p_[0])/d_; k.poly(Z,'dirt',[DQ(p_[0]-nx*w0,p_[1]-ny*w0,.0022),DQ(p_[0]+nx*w0,p_[1]+ny*w0,.0022),DQ(q_[0]+nx*w1,q_[1]+ny*w1,.0022),DQ(q_[0]-nx*w1,q_[1]-ny*w1,.0022)] if w1>1e-4 else [DQ(p_[0]-nx*w0,p_[1]-ny*w0,.0022),DQ(p_[0]+nx*w0,p_[1]+ny*w0,.0022),DQ(*q_,.0022)],[(0,0),(.01,0),(.01,.05),(0,.05)][:4 if w1>1e-4 else 3],[(ch,p_[0]*R,p_[1]/1.5708*1.3)]*(4 if w1>1e-4 else 3),(.2,.14,.11),(m[0],m[1]-B,m[2]-zc),False,True)
    # a garland with rings of bread, hung there for Vesta; the sheet-iron door on the floor, its bar and handle; a pail and a mop for the oven's floor
    GP=[(math.pi/2+q,.78+.17*(q/.62)**2) for q in [-.62+1.24*i/14 for i in range(15)]]; tube('sacking',[DQ(*q,.016) for q in GP],.006,(.62,.5,.32),4); lc=k.chart(Z,.05,.05,.5)
    for i in range(70):
        u=rnd.random()*13.99; i0=int(u); q=GP[i0][0]+(GP[i0+1][0]-GP[i0][0])*(u-i0),GP[i0][1]+(GP[i0+1][1]-GP[i0][1])*(u-i0); p_=DQ(*q,.02); a_=rnd.uniform(0,6.28); l_=rnd.uniform(.035,.06); x_,y_=math.cos(a_)*l_,math.sin(a_)*l_*.8-.012; o_=rnd.uniform(.004,.022); k.poly(Z,'linen',[p_,(p_[0]+x_*.5-y_*.2,p_[1]+y_*.5+x_*.2,p_[2]+o_),(p_[0]+x_,p_[1]+y_,p_[2]+o_*.6),(p_[0]+x_*.5+y_*.2,p_[1]+y_*.5-x_*.2,p_[2]+o_)],[(0,0),(.02,.02),(.04,0),(.02,-.02)],[(lc,.02,.02)]*4,vary(rnd.choice(((.3,.36,.16),(.42,.42,.18),(.46,.36,.16))),.2),(0,.3,1),False,True)
    for i in (2,5,9,12): p_=DQ(*GP[i],.034); tube('dirt',[(p_[0]+.034*math.cos(q),p_[1]-.03+.034*math.sin(q),p_[2]) for q in [e*.6283 for e in range(10)]],.014,(1.5,.98,.55),6,.5,closed=True)
    with here(-.66,d/2+.045,0,0):
        dm=k.M; ca,sa=math.cos(.13),math.sin(.13); LE=lambda p:(p[0],p[1]*ca,p[2]-p[1]*sa+.02); O_=[(.25,0),(.25,.15)]+[(.25*math.cos(math.pi*i/10),.15+.23*math.sin(math.pi*i/10)) for i in range(1,10)]+[(-.25,.15),(-.25,0)]; IR=(.3,.27,.25)
        ch_=k.chart(Z,.55,.42,1.); k.poly(Z,'bronze',[LE((x,y,.012)) for x,y in O_],[(x,y) for x,y in O_],[(ch_,x+.27,y) for x,y in O_],[mul(IR,.7+.6*farm.noise(x,y,.12,4)) for x,y in O_],E3,True,True); tube('bronze',[LE((x,y,.006)) for x,y in O_],.0085,mul(IR,1.2),5,.5,closed=True)
        for y in (.08,.2): tube('bronze',[LE((-.24,y,.02)),LE((.24,y,.02))],.009,mul(IR,1.3),5,.5)
        tube('bronze',[LE((-.06,.14,.02)),LE((-.055,.14,.06)),LE((.055,.14,.06)),LE((.06,.14,.02))],.009,mul(IR,1.4),6,.6); [lathe('bronze',[(.011,0),(.008,.006),(0,.008)],(0,0,0),6,mul(IR,1.3),axis=lambda q,x=x,y=y:LE((x+q[0],y+q[2],.026+q[1])),dens=.3) for x in (-.2,.2) for y in (.08,.2)]
    # the mouth: a brick arch standing out from the dome, black inside, with the last of the fire
    out=.42; O=[(out,0),(out,s)]+[(out*math.cos(math.pi*i/12),s+out*.88*math.sin(math.pi*i/12)) for i in range(1,12)]+[(-out,s),(-out,0)]; ch=k.chart(Z,1.7,.55); run=0
    for q0,q1 in zip(O,O[1:]): l=math.dist(q0,q1); m=((q0[0]+q1[0])/2,(q0[1]+q1[1])/2-.1); k.poly(Z,'clay',[(q0[0],B+q0[1],zf),(q1[0],B+q1[1],zf),(q1[0],B+q1[1],.1),(q0[0],B+q0[1],.1)],[(run/2.4,0),((run+l)/2.4,0),((run+l)/2.4,.2),(run/2.4,.2)],[(ch,run,0),(ch,run+l,0),(ch,run+l,.5),(ch,run,.5)],(.95,.85,.75),(m[0],m[1],0),True,True); run+=l
    I=[(a,0),(a,s)]+[(a*math.cos(math.pi*i/10),s+a*.9*math.sin(math.pi*i/10)) for i in range(1,10)]+[(-a,s),(-a,0)]; c2=k.chart(Z,1.2,1.,.5); run=0
    for q0,q1 in zip(I,I[1:]): l=math.dist(q0,q1); m=((q0[0]+q1[0])/2,(q0[1]+q1[1])/2-.1); k.poly(Z,'brick',[(q0[0],B+q0[1],zf),(q1[0],B+q1[1],zf),(q1[0]*1.7,B+q1[1]*1.25,-.5),(q0[0]*1.7,B+q0[1]*1.25,-.5)],[(run,0),(run+l,0),(run+l,.6),(run,.6)],[(c2,run,0),(c2,run+l,0),(c2,run+l,1),(c2,run,1)],[(.3,.26,.24),(.3,.26,.24),(.08,.07,.065),(.08,.07,.065)],(-m[0],-m[1],0),True,True); run+=l
    c3=k.chart(Z,1,.5,.4); k.poly(Z,'dirt',[(q[0]*1.7,B+q[1]*1.25,-.5) for q in I],[(q[0],q[1]) for q in I],[(c3,q[0]*1.7+.5,q[1]) for q in I],(.08,.07,.065),E3)
    front=[(out,0)]+O[1:-1]+[(-out,0),(-a,0)]+I[1:-1][::-1]+[(a,0)]
    ch=k.chart(Z,.9,.6,.4); AR_=lambda q,t:(q*math.cos(t),B+s+q*(.9 if q==a else .88)*math.sin(t),zf-.012)
    for i in range(12): t0,t1=math.pi*i/12,math.pi*(i+1)/12; P_=[AR_(a,t0),AR_(out,t0),AR_(out,t1),AR_(a,t1)]; k.poly(Z,'dirt',P_,[(q[0],q[1]) for q in P_],[(ch,q[0]+.45,q[1]-B) for q in P_],(.3,.26,.23),E3)
    for i in range(9): # voussoirs
        t0,t1=math.pi*(i+.05)/9,math.pi*(i+.95)/9; slab('terracotta',[(q*math.cos(t),s+q*(.9 if q==a else .885)*math.sin(t)) for q,t in ((a,t0),(out+.005,t0),(out+.005,t1),(a,t1))],(0,B,zf-.05),E1,E2,.075,vary(mul((.9,.75,.66),.55+.45*abs(math.cos((t0+t1)/2))),.15),.006,dens=.5)
    for sg in (-1,1):
        for j in range(2): x0_,x1_=sorted((sg*a,sg*(out+.005))); box('terracotta',(x0_,B+.003+j*.08,zf-.05),(x1_,B+.077+j*.08,zf+.025),.005,vary((.9,.78,.7),.15),0,dens=.5)
    embers(0,B+.001,.16,.24,.26,22,.6); lathe('stucco',[(1,0),(.6,.005),(0,.007)],(0,0,0),14,(.4,.37,.34),lambda t,i:1+.14*math.sin(3*t)+.08*math.sin(7*t),axis=lambda q:(q[0]*.27+.02,B+.012+q[1],zf+.1+q[2]*.075),dens=.2)
    box('marble',(-.44,B-.03,d/2-.22),(.44,B+.012,d/2+.03),.01,(.62,.58,.53),0) # ash shelf
    fire(.02,B+.012,.2,.36,.27,.2,.17)
    for x,z,r,y in ((-.68,.62,.105,0),(-.7,.42,.1,0),(-.67,.54,.1,.066),(.66,.62,.11,0),(.72,.4,.1,0)): loaf(x,B+y,z,r)
with at(30.42,.56): # the oven peel and a rake for the ash, in the gap beside it
    tube('wood_fine',[(-.05,.02,.12),(-.02,1.5,.02)],.014,PINE,7); slab('wood_boards',[(-.13,0),(.13,0),(.14,.3),(.03,.42),(-.03,.42),(-.14,.3)],(-.02,1.38,.03),E1,N((0,1,-.06)),.014,PINE,.004); tube('wood_fine',[(.09,.02,.14),(.1,1.55,.02)],.012,OAK,7); box('bronze',(.0,1.53,.005),(.2,1.62,.02),.004,IRONT,0)

# ---------------------------------------------------------------- kitchen: the work table, in the middle of the morning's work
for w,h,d,p in each('worktable'):
    trestle(w,h,d,(.7,.57,.45),4)
    with here(.6,.325,0,h): # flour, dough and a rolling stick, where the cook stands (south side, the last 10 cm of the edge clear)
        a=2.1; k.poly(Z,'stucco',[(.21*(1+.16*math.sin(t*3+a)+.1*math.sin(t*5))*math.cos(t),.0025,.1*(1+.12*math.sin(t*3+a)+.1*math.sin(t*5))*math.sin(t)) for t in [i/22*6.283 for i in range(22)]],[(math.cos(i/22*6.283),math.sin(i/22*6.283)) for i in range(22)],[(k.chart(Z,.6,.5,.6) if i==0 else len(k.charts)-1,.3+.21*math.cos(i/22*6.283),.25+.1*math.sin(i/22*6.283)) for i in range(22)],(1.25,1.2,1.1),E2)
        lathe('stucco',[(0,0),(.075,.0),(.097,.01),(.105,.028),(.098,.047),(.08,.063),(.052,.075),(.024,.08),(0,.081)],(0,0,.0),18,(1.05,.95,.78),lambda t,i:1+.05*math.sin(2*t+1)+.03*math.sin(3*t),dens=.7); [lathe('stucco',[(0,0),(.03,.0),(.04,.012),(.034,.03),(0,.038)],(-.16-.02*(i%2),0,-.05+i*.075),10,(1.05,.95,.78),lambda t,i:1+.06*math.sin(2*t),dens=.4) for i in range(2)]
        tube('wood_fine',[(-.24,.018,-.15),(.08,.018,-.125)],[.016,.018],PINE,9)
    with here(-.5,.33,.0,h): # board, knife, onions being cut
        box('wood_fine',(-.2,0,-.115),(.2,.028,.115),.008,(.95,.72,.5),0); slab('bronze',[(0,-.018),(.17,-.014),(.21,.004),(.17,.016),(0,.014)],(-.02,.029,.06),E1,(0,0,-1),.003,(1.5,1.55,1.6),.001,dens=.6); tube('wood_fine',[(-.13,.034,.061),(-.02,.033,.061)],[.013,.01],WALNUT,6)
        onion(-.1,.028,-.05,.036); lathe('stucco',[(0,.028),(.036,.028),(.034,.045),(.02,.06),(0,.063)],(.0,0,-.06),12,(1.05,1.0,.86),dens=.4)
        for _ in range(13): lump('stucco',.08+rnd.uniform(-.04,.08),.028,rnd.uniform(-.09,.02),.009,rnd.choice(((1.05,1.02,.88),(.62,.72,.36),(1.05,1.02,.88))),.007,5)
    pot('bowl',-.24,h,-.32,1.35,(1.15,.62,.5),seg=22); [lathe('stucco',[(0,0),(.014,.004),(.021,.02),(.018,.036),(.008,.048),(0,.05)],(-.24+x,h+.045,-.32+z),10,vary((1.0,.88,.74),.08),dens=.3) for x,z in ((-.045,-.02),(.0,-.045),(.045,-.01),(-.02,.03),(.025,.035),(.0,-.005))]
    for x,z in ((-.13,.16),(-.05,.21),(-.12,.25),(-.03,.3),(.03,.17),(-.07,.36)): onion(x,h,z,rnd.uniform(.034,.042))
    [pot('bowl',-1.08,h+i*.034,-.34,1.25,(1.15,.62,.5) if i<3 else (1,.95,.88),seg=18) for i in range(4)]; pot('jug',1.16,h,-.36,1.1,(1.1,.9,.78)); pot('cup',1.17,h,.36,1.2); lathe('stucco',[(.045,h+.07),(0,h+.085)],(1.17,0,.36),10,(1.15,1.13,1.08),dens=.3); pot('dish',.62,h,-.4,1.,(1.15,.62,.5)); [lump('stucco',.62+x,h+.015,-.4+z,.018,(.42,.5,.24),.03) for x,z in ((-.05,.02),(0,-.04),(.05,.01),(.01,.03),(-.03,-.03))]
    with here(-1.04,.16,.35,h): [tube('stucco',[(-.02+i*.02,.012+.006*(i%2),-.1),(-.01+i*.021,.014,.0),(.0+i*.026,.012,.13)],[.004,.007,.009],(.95,1.0,.75) if i%2 else (.55,.68,.34),6,.25) for i in range(5)] # leeks

# ---------------------------------------------------------------- kitchen: shelves of dishes and stores along the west wall
def stock(w,h,Y,plan):
    """Fills shelves bay by bay: plan[level](x,y) draws one thing at x and returns how much room it took."""
    m=max(1,round(w/1.6))
    for y,f in zip(Y,plan):
        for b in range(m):
            x,e=-w/2+w*b/m+.045,-w/2+w*(b+1)/m-.03
            while x<e-.37: x+=f(x,y)
            while x<e-.21: x+=small_(x,y)
def jars_(x,y): s=rnd.uniform(.6,.78); pot('jar',x+.12,y,.0,s,rnd.choice(((1.1,.9,.75),(.95,.75,.62),(1.15,1.05,.95)))); lathe('sacking',[(.112*s,.425*s),(.108*s,.445*s),(0,.452*s)],(x+.12,y,0),12,(.95,.85,.7),dens=.3) if rnd.random()<.6 else None; return .235
def plates_(x,y): 
    n=rnd.randint(3,8); t=rnd.choice(((1.15,.62,.5),(1.15,.62,.5),(1.05,.95,.85))); [pot('dish',x+.15,y+j*.017,.0,.98,t,seg=16) for j in range(n)]; return .31
def bowls_(x,y): n=rnd.randint(2,5); t=rnd.choice(((1.15,.62,.5),(1,.95,.88))); [pot('bowl',x+.12,y+j*.032,rnd.uniform(-.03,.03),1.05,t,seg=14) for j in range(n)]; return .245
def small_(x,y): pot(rnd.choice(('jug','jug','flask','cup','pot')),x+.1,y,rnd.uniform(-.05,.05),rnd.uniform(.8,1.15),rnd.choice(((1.1,.9,.75),(1.05,.7,.55),(.5,.45,.42)))); return .215
def bask_(x,y): 
    basket(.15,.17,x+.17,y,0); t=rnd.choice(((.55,.3,.14),(.8,.6,.3),(.45,.5,.22))); [lump('stucco',x+.17+rnd.uniform(-.09,.09),y+.13+rnd.uniform(0,.03),rnd.uniform(-.09,.09),.032,vary(t,.2),seg=6) for _ in range(11)]; return .37
def metal_(x,y): lathe('bronze',[(0,.004),(.09,0),(.13,.03),(.145,.1),(.155,.13),(.165,.135),(.15,.13),(.135,.09),(0,.02)],(x+.17,y,0),20,vary((1.25,1.05,.75),.15),dens=.6); return .36
for w,h,d,p in each('shelf'):
    Y=shelf(w,h,d,4,(.5,.4,.32)); pick=lambda *F:(lambda x,y:rnd.choice(F)(x,y)); stock(w,h,Y,[pick(jars_,jars_,bask_),pick(plates_,plates_,bowls_),pick(bowls_,small_,metal_),pick(small_,small_,bask_,jars_)])
    pot('pot',-w/2+.3,h,0,1.4,(.5,.45,.42)); basket(.2,.24,-.85,h,0); basket(.18,.2,-.5,h+.0,.02); pot('jar',.1,h,0,.85); metal_(.55,h); basket(.21,.13,1.3,h,0)
# ---------------------------------------------------------------- kitchen: the water trough
for w,h,d,p in each('sink'):
    t=.09; ST=(.7,.66,.6); 
    for s in (-1,1): box('limewash',(s*(w/2-.22)-.14,0,-d/2),(s*(w/2-.22)+.14,.42,d/2-.06),.02,(.62,.57,.51),1,('-y',))
    box('marble',(-w/2,.42,d/2-t),(w/2,h,d/2),.022,ST); box('marble',(-w/2,.42,-d/2),(w/2,h,-d/2+t),.022,ST); [box('marble',(min(s*w/2,s*(w/2-t)),.42,-d/2+.02),(max(s*w/2,s*(w/2-t)),h,d/2-.02),.022,ST,2) for s in (-1,1)]; box('marble',(-w/2+.02,.42,-d/2+.02),(w/2-.02,.52,d/2-.02),.01,mul(ST,.85))
    flat('marble',(-w/2+t-.01,.53,d/2-t+.01),E1,(0,0,-1),w-2*t+.02,d-2*t+.02,(0,0),(.4,.47,.42),dens=.7); a_,b_=w/2-t+.006,d/2-t+.006; lx_,lz_=stream(0,h+.262,-d/2+.238,0,.16,h-.1,.0075); water([(-a_,-b_),(0,-b_),(a_,-b_),(a_,0),(a_,b_),(0,b_),(-a_,b_),(-a_,0)],h-.1,.3,(lx_,lz_,1.))
    lathe('sacking',[(0,.0),(.02,.002),(.028,.02),(.018,.04),(0,.046)],(w/2-t*.5,h,.1),8,(.85,.72,.5),lambda t_,i:1+.2*math.sin(3*t_+i),dens=.4); pot('jug',-w/2+.045,h,-.08,.62,(1.1,.9,.74)) # a scrubbing wisp and a jug on the rim
    lathe('bronze',[(0,.0),(.075,.0),(.08,.012),(.06,.022),(.03,.03),(0,.032)],(0,0,0),18,(1.2,1,.7),lambda t_,i:1+.07*math.cos(8*t_),axis=lambda q:(q[0],h+.34+q[2],-d/2+.004+q[1]),dens=.6); tube('bronze',[(0,h+.34,-d/2),(0,h+.35,-d/2+.12),(0,h+.33,-d/2+.2),(0,h+.27,-d/2+.235)],[.026,.024,.022,.025],(1.1,.95,.7),10,.6)
with at(32.2,5.75): tube('wood_boards',[(0,0,0),(0,.28,0)],[.13,.15],(.8,.65,.52),18,.7,caps=False); lathe('wood_fine',[(.15,.28),(.137,.281),(.122,.17)],(0,0,0),18,(.75,.6,.48),dens=.6); lathe('wood_fine',[(.122,.06),(0,.06)],(0,0,0),18,(.5,.42,.34),dens=.5); water(disc(.127,n=20),.17,.35); [lathe('bronze',[(.134+.02*(q/.28),q-.012),(.138+.02*(q/.28),q),(.134+.02*(q/.28),q+.012)],(0,0,0),18,IRONT,dens=.3) for q in (.06,.22)]; tube('bronze',[(-.146,.27,0),(-.1,.4,0),(0,.45,0),(.1,.4,0),(.146,.27,0)],.005,IRONT,5)
# ---------------------------------------------------------------- kitchen: oil and wine by the door, sacks, the chopping block
def rack(w,d,ys=(.3,),front=None,tint=OAK,z=None):
    z=d/2-.05 if z is None else z; m=max(1,round(w/1.6))
    for y in ys: box('wood_boards',(-w/2,y,z-.022),(w/2,y+.075,z+.018),.006,vary(tint,.12),0)
    for i in range(m+1): x=-w/2+.035+(w-.07)*i/m; box('wood_beam',(x-.032,0,z-.026),(x+.032,max(ys)+.11,z+.03),.007,vary(tint,.12),1)
    for x in (-w/2+.02,w/2-.02): box('wood_boards',(x-.017,ys[-1]+.005,-d/2),(x+.017,ys[-1]+.07,z-.02),.005,vary(tint,.12),2)
for w,h,d,p in each('amphorae'):
    if w>1: continue
    for i in range(3): amph(-w/2+.16+i*.29,0,.13,.97,.17,math.pi/2,14,marks=i==1)
    for i in range(2): amph(-w/2+.3+i*.29,0,-.14,.97,.15,math.pi/2,12)
    rack(w,d,(.3,.62))
for w,h,d,p in each('sacks'):
    sack(.5,.74,-.22,0,-.27); sack(.48,.7,.25,0,-.3,(.95,.86,.72)); opensack(.46,.5,.24,0,.24,('stucco',(1.15,1.1,1.0))); sack(.42,.5,-.24,0,.26,(.9,.8,.66)); tube('wood_fine',[(.2,.47,.22),(.36,.62,.36)],[.012,.014],PINE,6); lathe('wood_fine',[(0,0),(.035,.01),(.045,.04),(.04,.04),(0,.012)],(.18,.455,.2),10,PINE,dens=.4)
    k.poly(Z,'stucco',[(.3+.16*(1+.2*math.sin(3*t))*math.cos(t),.003,.52+.07*math.sin(t)*(1+.2*math.sin(4*t))) for t in [i/14*6.283 for i in range(14)]],[(math.cos(i/14*6.283),math.sin(i/14*6.283)) for i in range(14)],[(k.chart(Z,.4,.2,.5) if i==0 else len(k.charts)-1,.2+.16*math.cos(i/14*6.283),.1+.07*math.sin(i/14*6.283)) for i in range(14)],(1.2,1.15,1.05),E2)
for w,h,d,p in each('chopblock'):
    r=w/2; wob=lambda t,i:1+.035*math.sin(3*t+.5)+.02*math.sin(7*t); [box('wood_beam',(.2*math.cos(a)-.05,0,.2*math.sin(a)-.05),(.2*math.cos(a)+.05,.2,.2*math.sin(a)+.05),.012,WALNUT,1,('+y',)) for a in (.4,2.5,4.6)]
    tube('wood_beam',[(0,.16,0),(0,.2,0),(0,.42,0),(0,h-.03,0),(0,h-.004,0)],[r*.88,r*.97,r*.99,r*.96,r*.91],(.55,.45,.38),24,1.); lathe('wood_fine',[(r*.9,h-.003),(r*.72,h),(r*.45,h-.001),(r*.2,h-.003),(0,h-.004)],(0,0,0),26,(.9,.7,.52),wob,tints=[(.8,.62,.46),(.95,.75,.56),(.82,.62,.45),(.9,.7,.5)])
    slab('bronze',[(0,-.05),(.16,-.055),(.17,.03),(0,.02)],(.05,h+.012,.24),E1,(0,.25,-.97),.005,(.75,.75,.76),.001,dens=.5); tube('wood_fine',[(.05,h+.012,.24),(-.08,h+.014,.25)],[.012,.015],WALNUT,6)

# ---------------------------------------------------------------- kitchen: the benches where the household eats
for w,h,d,p in each('bench'):
    BT=vary((.6,.47,.37),.08)
    for i,(a,b) in enumerate(((-d/2,-.004),(.004,d/2))): e=rnd.uniform(0,.018); box('wood_boards',(-w/2+e,h-.055,a),(w/2-rnd.uniform(0,.018),h-.003*i,b),.014,vary(BT,.1),0) # two thick planks, their edges worn round
    for s in (-1,1):
        x=s*(w/2-.27); slab('wood_boards',[(-d/2+.015,0),(-.07,0),(-.045,.09),(0,.125),(.045,.09),(.07,0),(d/2-.015,0),(d/2-.05,h-.05),(-d/2+.05,h-.05)],(x-.024,0,0),(0,0,-1),E2,.048,vary(mul(BT,.86),.1),.008)
        for q in (-.1,.1): box('wood_fine',(x-.021,h-.02,q-.036),(x+.021,h+.0015,q+.036),.002,mul(BT,.7),2,('-y',),dens=.4) # the leg's tenons come up through the seat
        slab('wood_boards',[(-.0,.0),(.13,.14),(.1,.14),(0,.035)],(x-s*.02,h-.2,-.016),(-s,0,0),E2,.032,vary(mul(BT,.8),.1),.004) # a brace
    box('wood_beam',(-w/2+.29,.15,-.022),(w/2-.29,.21,.022),.008,vary(mul(BT,.8),.1),0)

# ---------------------------------------------------------------- kitchen: what hangs overhead and on the walls
for x in (27.3,30.3): rope((64+x,4.2,33.5+5.6),(64+x,3.52,33.5+5.6),.008); 
with at(0,5.6): tube('wood_beam',[(27.05,3.5,0),(28.8,3.485,0),(30.55,3.5,0)],.024,(.5,.4,.32),7,.5)
rope((64+28.2,4.18,33.5+5.6),(64+28.2,3.28,33.5+5.6),.009)
for x,f in ((27.35,'pan'),(27.62,'ladle'),(29.0,'garlic'),(29.22,'herb'),(29.45,'ladle'),(29.66,'pan'),(29.95,'herb'),(30.2,'garlic'),(30.42,'ladle')):
    with at(x,5.6,rnd.uniform(-.5,.5)):
        rope((0,3.5,0),(0,3.4,0),.004,seg=1)
        if f=='pan': pan(0,3.4,0,rnd.uniform(.12,.15))
        elif f=='ladle': ladle(0,3.4,0,.4,.045)
        elif f=='garlic': garlic(0,3.4,0,.55)
        else: herbs(0,3.36,0,.4,.075,rnd.choice(((.5,.6,.3),(.6,.62,.42))))
for x,z,f in ((26.4,6.76,'ham'),(26.75,6.76,'ham'),(26.1,7.92,'herb'),(26.45,7.92,'herb'),(26.8,7.92,'herb'),(31.2,6.76,'garlic'),(31.45,6.76,'garlic'),(31.7,6.76,'herb'),(30.9,7.92,'basket'),(26.2,4.42,'herb'),(26.5,4.42,'herb'),(31.3,4.42,'herb'),(26.6,9.08,'basket'),(31.4,9.08,'ham')):
    with at(x,z+.0):
        top=4.22; y=3.45+rnd.uniform(-.08,.12)
        rope((0,top,0),(0,y,0),.005,seg=1)
        if f=='ham': ham(0,y-.12,0,.46,.115)
        elif f=='herb': herbs(0,y-.05,0,.42,.08,rnd.choice(((.5,.6,.3),(.62,.62,.4),(.55,.45,.35))))
        elif f=='garlic': garlic(0,y,0,.6)
        else: [rope((0,y,0),(.17*math.cos(a),y-.28,.17*math.sin(a)),.004,seg=2) for a in (0,2.1,4.2)]; basket(.18,.2,0,y-.46,0); [onion(rnd.uniform(-.09,.09),y-.32,rnd.uniform(-.09,.09),.038) for _ in range(9)]
with wall(25.2,2.35,'+x',2.05): # the west wall between bench and shelves
    q=pegs(1.5,6); pan(q[0],0,.1,.14); pan(q[1],0,.1,.11); ladle(q[2],0,.1,.42,.05); pan(q[3],0,.1,.155); sieve(q[4],.0,.055,.13); ladle(q[5],0,.1,.38,.035)
with wall(32.5,7.9,'-x',1.95):
    q=pegs(1.6,6); sieve(q[0],0,.055,.17); garlic(q[1],-.0,.09,.5); ladle(q[2],0,.1,.4,.05,'wood_fine',PINE); pan(q[3],0,.1,.13); herbs(q[4],-.02,.1,.36,.06,(.55,.6,.35)); sieve(q[5],0,.055,.14)
with wall(26.6,11.5,'-z',1.85): q=pegs(.9,3); sieve(q[0],0,.055,.19); herbs(q[1],-.02,.1,.42,.07,(.62,.6,.4)); ladle(q[2],0,.1,.42,.045,'wood_fine',PINE)
broom(25.2,7.45,'+x',.2)
for x,z,f,al in ((25.2,8.95,'+x',False),(32.5,6.75,'-x',False),(30.3,11.5,'-z',True),(32.5,3.05,'-x',.75)): bracket(64+x,1.72,33.5+z,f,al)
hanging_lamp(64+29.35,2.5,33.5+5.6,3.47)

# ---------------------------------------------------------------- the north corridor
def crossbeams(a0,a1,b0,b1,y,h_,step,along,tint):
    m=max(1,round((a1-a0)/step))
    for i in range(m):
        c=a0+(a1-a0)*(i+.5)/m
        with at(0,0): box('wood_beam',(c-.07,y,b0) if along=='z' else (b0,y,c-.07),(c+.07,y+h_,b1) if along=='z' else (b1,y+h_,c+.07),.013,vary(tint,.18),2 if along=='z' else 0,('+y',))
crossbeams(.5,28.8,11.95,13.45,2.62,.18,1.13,'z',(.42,.32,.25)); crossbeams(13.6,18.05,27.35,28.8,2.62,.18,1.1,'x',(.42,.32,.25)); crossbeams(13.6,17.4,16.85,18.35,2.62,.18,1.1,'x',(.42,.32,.25))
for x,z,f in ((3.2,11.95,'+z'),(9.0,13.45,'-z'),(14.6,11.95,'+z'),(20.9,13.45,'-z'),(25.6,11.95,'+z'),(18.35,15.6,'-x'),(27.35,16.6,'+x')): bracket(64+x,1.78,33.5+z,f,.3) # by day at less than a third, so that the corridor stays darker than the atrium
with wall(6.2,11.95,'+z',1.95): q=pegs(1.2,4); [tube('sacking',[(q[1]+.12*math.sin(a)*(1+.1*j),-.16-.17*math.cos(a),.05+j*.018) for a in [i/14*6.283 for i in range(14)]],.012,(.85,.72,.52),5,.25,True) for j in range(4)]; herbs(q[3],-.01,.08,.34,.055,(.6,.6,.38)); sieve(q[0],0,.05,.15)
with wall(12.6,13.45,'-z',1.95): q=pegs(1.2,4); herbs(q[0],-.01,.08,.36,.06,(.55,.6,.32)); garlic(q[1],0,.08,.42); garlic(q[2],0,.08,.36); herbs(q[3],-.01,.08,.34,.055,(.6,.58,.4))
with wall(23.9,11.95,'+z',1.95): q=pegs(1.2,4); sieve(q[0],0,.05,.17); ladle(q[1],0,.09,.42,.045); pan(q[3],0,.09,.13)

# ---------------------------------------------------------------- the jar store: wine and oil laid down, dusty, in the half dark
for w,h,d,p in each('amphorae'):
    if w<1: continue
    n=int((w-.3)/.292); st=(w-.32)/n
    for i in range(n+1): x=-w/2+.16+i*st; amph(x,0,.17,1.0,.15,math.pi/2,12,rnd.choice(((1.05,.95,.85),(.95,.8,.68),(1.1,1.02,.92))),rnd.uniform(.35,.8),rnd.random()<.6)
    for i in range(n): x=-w/2+.16+(i+.5)*st; amph(x,0,-.12,1.0,.13,math.pi/2,10,dust=rnd.uniform(.5,.95))
    rack(w,d,(.27,.6),tint=(.5,.42,.35),z=d/2-.035)
crossbeams(.5,14.8,9.75,11.5,2.44,.16,1.2,'z',(.34,.27,.22))
with wall(7.0,9.75,'+z',1.7): # a shelf for small jars and spare stoppers
    box('wood_boards',(-1.3,0,0),(1.3,.03,.22),.005,(.5,.42,.35),0); [slab('wood_boards',[(0,0),(.18,0),(.02,-.18),(0,-.18)],(x-.0125,0,0),(0,0,1),E2,.025,(.5,.42,.35),.004) for x in (-1.0,0,1.0)]
    x=-1.18
    while x<1.15: s=rnd.uniform(.45,.62); pot(rnd.choice(('jar','jar','jug','flask')),x+.09,.03,.11,s if rnd.random()<.75 else .9,(.98,.88,.78)); x+=rnd.uniform(.17,.24)
with wall(11.6,9.75,'+z',1.25): # the count of jars in charcoal strokes
    for r_ in range(3):
        for i in range(rnd.randint(6,13)): x=-.5+i*.05+.05*(i//5); q=rnd.uniform(-.006,.006); flat('stucco',(x,-r_*.14,.0022),E1,N((q*3,1,0)),.008,rnd.uniform(.07,.09),(0,0),(.12,.11,.1),dens=.15)
        flat('stucco',(-.53,-r_*.14+.025,.0024),N((1,.13,0)),N((-.13,1,0)),.24,.007,(0,0),(.12,.11,.1),dens=.15)
for x,z,f in ((2.2,9.75,'+z'),(9.2,9.75,'+z'),(12.9,9.75,'+z')): bracket(64+x,1.7,33.5+z,f)
finish()
