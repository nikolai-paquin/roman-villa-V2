"""Baths, changing room and the furnace that heats them."""
from lib import *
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
CRUST=(1.5,.95,.6); GOLD=(.82,.5,.22); IRONT=(.5,.48,.46)
def pegs(w,n,y=0,tint=OAK):
    box('wood_boards',(-w/2,y-.045,0),(w/2,y+.045,.022),.005,vary(tint,.1),0,('-z',)); X_=[-w/2+w*(i+.5)/n for i in range(n)]
    for x in X_: tube('wood_fine',[(x,y,.015),(x,y+.012,.06),(x,y+.03,.1)],[.011,.01,.012],vary(WALNUT,.1),6)
    return X_
def embers(x,y,z,rx,rz,n=26,hot=.45):
    """A raked bed of ash with charcoal on it, some of it glowing."""
    a=rnd.uniform(0,6); lathe('dirt',[(1.12,0),(.98,.008),(.8,.022),(.5,.032),(0,.036)],(0,0,0),26,(.5,.47,.44),lambda t,i:1+.07*math.sin(2*t+a)+.06*math.sin(5*t)+.05*math.sin(11*t+i),axis=lambda p:(x+p[0]*rx,y+p[1],z+p[2]*rz),tints=[(.42,.4,.38),(.62,.62,.62),(.4,.38,.36),(.5,.26,.14)],dens=.12)
    for i in range(n):
        t,q=rnd.uniform(0,6.283),rnd.random()**.6*.9; g=rnd.random()<hot and q<.72; r=rnd.uniform(.016,.034); lump('stucco' if g else 'dirt',x+q*rx*math.cos(t),y+.026*(1-q),z+q*rz*math.sin(t),r,rnd.choice(((1.6,.38,.05),(1.5,.24,.03),(1.6,.55,.1))) if g else vary((.2,.17,.16),.3),r*rnd.uniform(1,1.5),5,.22,.2)
def ring(x,y,z,r,t=.007,tint=IRONT,mat='bronze',sides=5,n=18): tube(mat,[(x+r*math.cos(i/n*6.283185),y,z+r*math.sin(i/n*6.283185)) for i in range(n)],t,tint,sides,closed=True)
def barrel(rect,y,rise,along,relief,tint,nl,seg,mat='stucco',dens=1.):
    """A barrel ceiling without end walls. relief(run, turn 0-1) -> how far the plaster stands down from the curve; tint(run, turn)."""
    x0,z0,x1,z1=rect; W=(z1-z0) if along=='x' else (x1-x0); L=(x1-x0) if along=='x' else (z1-z0); su,sv=SCALE[mat]; R=(rise*rise+W*W/4)/(2*rise); a=math.asin(min(1,W/2/R)); per=2*a*R; ch=k.chart(Z,L,per,dens); G={}
    ls=nl if isinstance(nl,list) else [L*i/nl for i in range(nl+1)]
    def P(l,u,extra=0): t=-a+2*a*u; r=R-extra; s,h=r*math.sin(t),y+rise-R+r*math.cos(t); return (x0+l,h,z0+W/2+s) if along=='x' else (x0+W/2+s,h,z0+l)
    for l0,l1 in zip(ls,ls[1:]):
        for j in range(seg): u0,u1=j/seg,(j+1)/seg; q=[(l0,u0),(l1,u0),(l1,u1),(l0,u1)]; m=(u0+u1)/2; face(mat,[P(l,u,relief(l,u)) for l,u in q],[(l/su,u*per/sv) for l,u in q],[(ch,l,u*per) for l,u in q],[tint(l,u) for l,u in q],S(P(l0,m,.5),P(l0,m)))
def mbench(w,h,d,tint=(.86,.8,.72),legs=(.6,.52,.48)):
    """A marble seat on two carved, clawed uprights."""
    box('marble',(-w/2,h-.07,-d/2),(w/2,h,d/2),.016,tint,0); box('marble',(-w/2+.03,h-.095,-d/2+.02),(w/2-.03,h-.07,d/2-.025),.01,mul(tint,.94),0)
    O=[(-d/2+.04,0),(-d/2+.04,h-.095),(d/2-.03,h-.095),(d/2-.05,h-.15),(d/2-.1,h-.21),(d/2-.12,h-.27),(d/2-.09,.1),(d/2-.04,.05),(d/2-.03,.0)]
    for s in ((-1,1) if w<2.6 else (-1,0,1)): slab('marble',O,(s*(w/2-.26)+.045,0,0),(0,0,1),E2,.09,legs,.012); box('marble',(s*(w/2-.26)-.065,0,-d/2+.02),(s*(w/2-.26)+.065,.035,d/2-.005),.008,legs,0,('-y',))
def towel(w,d,y=0,n=3,tints=((1.1,1.06,.98),(1.05,.98,.86),(.95,.55,.42)),x=0,z=0,rot=0.):
    """Folded bath linen: soft flat bundles, the fold to the front."""
    with here(x,z,rot):
        for i in range(n):
            t=vary(rnd.choice(tints),.05); h=rnd.uniform(.035,.05); a,b=w*rnd.uniform(.9,1),d*rnd.uniform(.9,1); m=rnd.choice(('linen','linen','wool'))
            for j in range(2): box(m,(-a/2+.004*j,y+h*.52*j,-b/2),(a/2-.004*j,y+h*(.5+.5*j),b/2-.008*j),h*.23,mul(t,1-.06*j),0,('-y',) if j==0 else (),dens=.5)
            y+=h
    return y
def sandals(x,z,rot=0.,y=0.,tint=(.95,.62,.45)):
    """A pair of thick-soled bath sandals, one kicked a little askew."""
    for s in (-1,1):
        with here(x,z,rot,y):
            with here(s*.06,.02*s,rnd.uniform(-.25,.25)):
                O=[(-.03,-.125),(-.04,-.09),(-.032,-.02),(-.045,.06),(-.036,.115),(0,.135),(.034,.115),(.043,.06),(.03,-.02),(.036,-.09),(.026,-.125)]; slab('wood_fine',[(a,-b) for a,b in O],(0,0,0),E1,(0,0,-1),.028,(.8,.6,.45),.005,dens=.6)
                for z0,h,w in ((.055,.05,.016),(-.07,.055,.01)): A=[(-.042,.012),(-.036,h*.75),(0,h),(.036,h*.75),(.042,.012)]; [(k.poly(Z,'leather',[(a0,b0+.002,z0-w),(a1,b1+.002,z0-w),(a1,b1+.002,z0+w),(a0,b0+.002,z0+w)],[(0,0),(.05,0),(.05,.04),(0,.04)],[(k.chart(Z,.05,.04,.3),0,0),(len(k.charts)-1,.05,0),(len(k.charts)-1,.05,.04),(len(k.charts)-1,0,.04)],tint,((a0+a1)/2,.03,0),True,True)) for (a0,b0),(a1,b1) in zip(A,A[1:])]
def hung(x,y,z,w,L,mat='linen',tint=(1.05,1.,.92),folds=4,n=24,m=12):
    """Cloth hung up by its middle on one peg."""
    a=rnd.uniform(0,6); su,sv=SCALE[mat]; ch=k.chart(Z,w*1.5,L,.8); G={}
    for i in range(n+1):
        for j in range(m+1): s,t=-1+2*i/n,j/m; spread=.1+.9*t**.55; drop=.12*abs(s)**1.5*(1-t*.3); G[i,j]=(x+s*w/2*spread*(1+.05*math.sin(t*5+a)),y+.012-drop*L*.5-t*L*(1-.12*abs(s)),z+.035+(.018+.03*t)*math.cos(s*folds*math.pi+a+t)+.02*(1-abs(s)))
    for i in range(n):
        for j in range(m): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; k.poly(Z,mat,[G[e] for e in q],[(e[0]/n*w*1.5/su,-e[1]/m*L/sv) for e in q],[(ch,e[0]/n*w*1.5,(1-e[1]/m)*L) for e in q],tint,E3,True,True)
def flask(x,y,z,s=1.,tint=(.6,.75,.68)):
    """A round-bellied oil flask with a flat lip: glazed ware, glassy green or plain clay."""
    q=s*1.5; lathe('marble' if tint[1]>tint[0] else 'terracotta',[(a*q,b*q) for a,b in ((0,.001),(.018,0),(.026,.005),(.033,.016),(.0355,.029),(.033,.042),(.026,.054),(.017,.063),(.0105,.071),(.0085,.082),(.0088,.098),(.0125,.106),(.0175,.109),(.018,.113),(.011,.113),(.006,.104),(0,.095))],(x,y,z),18,vary(tint,.1),dens=.6)
def sponge(x,y,z,r=.045):
    t=vary((1.6,1.3,.75),.1); [lump('dirt',x+a*r,y,z+b*r,r*c,vary(t,.08),r*c*1.35,10,.13,.5) for a,b,c in ((0,0,.85),(.55,.2,.62),(-.4,.45,.6),(-.15,-.5,.62))]

# ---------------------------------------------------------------- walls
WARM=(1.0,.93,.84)
finish_room('baths',[(-2,0,'marble',None,(.6,.74,.7)),(0,3.0,'fresco_bath',lambda y:max(.002,min(.998,y/3)),(1,1,1)),(3.0,20,'stucco',None,WARM)],floor=None,ceil=None,skirt=('marble',(.5,.6,.58)),frame='marble',sill='marble')
REDD=(.42,.13,.09); SEA=(.3,.44,.43); PALE=(1.0,.94,.84)
finish_room('changing',[(-1,0,'marble',None,STONE),(0,.12,'stucco',None,(.2,.1,.08)),(.12,.78,'stucco',None,REDD),(.78,.83,'stucco',None,(.16,.11,.1)),(.83,2.62,'stucco',None,SEA),(2.62,2.68,'stucco',None,(.16,.11,.1)),(2.68,20,'stucco',None,PALE)],floor=None,ceil=None,skirt=('marble',(.42,.4,.4)),frame='stucco',sill='marble',jamb=('stucco',PALE))
SCALE['brick']=(2.9,1.3) # long flat Roman bricks
sootb=lambda y:mul((.74,.68,.64),1-.74*clamp((y-.4)/1.8)**1.1)
finish_room('furnace',[(a,b,'brick',None,sootb) for a,b in zip([-1,.0,.4,.8,1.2,1.6,2.,2.4],[0,.4,.8,1.2,1.6,2.,2.4,20])],floor=None,ceil='brick',ceil_tint=(.2,.17,.15),frame='wood',sill='brick',jamb=('brick',(.5,.44,.4)))

# ---------------------------------------------------------------- the baths: floor, pool
bx0,bz0,bx1,bz1=edges('baths'); px0,pz0,px1,pz1=64+38,33.5+1,64+40.8,33.5+6.6; KB=grow((px0,pz0,px1,pz1),.3)
O=(bx0,bz0,KB[0],bz1); I=grow(O,-.2); F=grow(I,-.3); ringfloor('mosaic_white',O,I,0,mw,(.93,.95,.93)); ringfloor('mosaic_wave',I,F,0,wave,(.95,.97,.95)); w,d=F[2]-F[0],F[3]-F[1]
def damp(x,z): q=clamp((x-(KB[0]-1.1))/1.1)*.7+.6*clamp(1.25-math.hypot(x-(64+34.4),z-35.5)/1.05); return mul((.95,.98,.95),1-.42*clamp(q)*(.55+.45*noise(x,z,.6,2))-.1*noise(x,z,1.5,4))
ground('mosaic_sea',F,.42,damp)
for r in ((KB[2],bz0,bx1,bz1),(KB[0],bz0,KB[2],KB[1]),(KB[0],KB[3],KB[2],bz1)): pave('mosaic_white',r,0,(.7,.75,.73))
[pave('mosaic_white',r,-.004,(.8,.8,.8),dens=.2) for r in ((bx0-.05,bz0-.05,px0,bz1+.05),(px1,bz0-.05,bx1+.05,bz1+.05),(px0,bz0-.05,px1,pz0),(px0,pz1,px1,bz1+.05))]
KERB=(.9,.84,.75); sweep('marble',ring_out(px0,pz0,px1,pz1,0),[(-.035,-.05),(-.035,.045),(-.02,.06),(.0,.068),(.05,.068),(.065,.055),(.2,.05),(.24,.035),(.27,.03),(.3,.0)][::-1],True,KERB)
q=(px0+.76,pz0,px1,pz1); pave('mosaic_white',q,-1,(.62,.8,.78)); ringfloor('mosaic_wave',grow(q,-.12),grow(q,-.42),-.997,wave,(.7,.86,.85))
box('marble',(px0,-1.02,pz0),(px0+.4,-.36,pz1),.02,(.82,.84,.78),2,('-y','-x','+z','-z')); box('marble',(px0+.4,-1.02,pz0),(px0+.78,-.68,pz1),.02,(.76,.8,.75),2,('-y','-x','+z','-z'))
for _ in (0,): # a band of darker marble under the rim, all round
    for ax,f0,f1,fx,sg in (('x',px0,px1,pz0,1),('x',px0,px1,pz1,-1),('z',pz0,pz1,px0,1),('z',pz0,pz1,px1,-1)):
        box('marble',(f0,-.2,min(fx,fx+sg*.02)) if ax=='x' else (min(fx,fx+sg*.02),-.2,f0),(f1,-.045,max(fx,fx+sg*.02)) if ax=='x' else (max(fx,fx+sg*.02),-.045,f1),.006,(.36,.5,.48),0 if ax=='x' else 2)
# hot water comes over the kerb from a bronze lion's mouth on the north wall
with wall(39.4,.5,'+z'):
    box('marble',(-.2,.42,0),(.2,.86,.05),.015,(.62,.7,.66),1,('-z',)); T=lambda p:(p[0],.64+p[2],.05+p[1]); lathe('bronze',[(.15,0),(.155,.02),(.13,.035),(.115,.05),(.09,.09),(.05,.12),(.03,.125),(.0,.12)],(0,0,0),28,(1.25,1.0,.65),lambda t,i:1+(.1*math.cos(12*t) if i in (0,1,2) else .04*math.cos(6*t)),axis=T,dens=.7)
    [lathe('bronze',[(.02,0),(.014,.014),(0,.018)],(0,0,0),8,(.5,.4,.3),axis=lambda p,sx=sx:(sx+p[0],.69+p[2],.13+p[1]),dens=.3) for sx in (-.045,.045)]
    tube('bronze',[(0,.6,.1),(0,.605,.3),(0,.59,.5),(0,.55,.6)],[.034,.03,.028,.032],(1.1,.9,.6),12,.7); stream(0,.545,.607,0,.3,-.09,.017)

# ---------------------------------------------------------------- the baths: ceiling fluted like a strigil, a moulding where it springs
PITCH=6.6/30; ls=[0,.02]+[.02+(6.56)*i/150 for i in range(1,151)]+[6.6]
def flute(l,u):
    if l<.38 or l>6.22: return .0 if (l<.3 or l>6.3) else .035
    return .035*abs(math.sin(math.pi*(l-.38)/(5.84/27)))
def plaster(l,u):
    q=.84+.16*noise(l,u*9,1.1,6)-.16*clamp(noise(l,u*9,.7,9)-.55)*2.2; f=flute(l,u)/.035 if .38<=l<=6.22 else 1
    return mul((.98,.5,.38) if (.1<l<.24 or 6.36<l<6.5) else mix((.72,.76,.74),(1.02,.96,.87),f),q*(.8+.2*clamp(min(u,1-u)/.1)))
barrel((bx0,bz0,bx1,bz1),3.02,1.12,'z',flute,plaster,ls,30)
sweep('stucco',[(64+35.1,2.93,bz0),(bx0,2.93,bz0),(bx0,2.93,bz1),(bx1,2.93,bz1),(bx1,2.93,bz0),(64+38.7,2.93,bz0)],CORN2,False,(.98,.92,.83),ends=True) # broken off at the window and its shutters
# ---------------------------------------------------------------- the baths: fittings
for w,h,d,p in each('labrum'):
    V1=(.92,.82,.8); V2=(.45,.56,.52); r=w/2; lathe('marble',[(.3,0),(.3,.07),(.285,.09),(.25,.1),(.255,.125),(.24,.15),(.19,.17)],(0,0,0),32,V2)
    lathe('marble',[(.19,.17),(.15,.23),(.125,.32),(.12,.4),(.14,.47),(.17,.5),(.175,.52),(.16,.535)],(0,0,0),40,V2,lambda t,i:1+(.055*abs(math.cos(8*t)) if 1<=i<=4 else 0))
    lathe('marble',[(.0,.53),(.17,.535),(.3,.57),(.44,.64),(.55,.74),(r-.02,.83),(r,.86),(r+.0,.885),(r-.02,h),(r-.05,h-.005),(r-.075,.85),(r-.12,.78),(.36,.7),(.2,.665),(0,.66)],(0,0,0),48,V1,lambda t,i:1+(.012*math.cos(24*t) if 3<=i<=4 else 0))
    lx_,lz_=stream(.012,.915,0,.42,.1,.84,.0055); stream(-.012,.915,0,-.42,-.1,.84,.0055); water(disc(r-.082,n=48),.84,.12,(lx_,lz_,.6))
    lathe('bronze',[(.05,.66),(.045,.7),(.02,.72),(.016,.86),(.03,.875),(.035,.9),(.02,.92),(0,.925)],(0,0,0),14,(1.2,.98,.65))
for w,h,d,p in each('marblebench'):
    if p['at'][0]<64+36: # baths: towels at one end, the strigils (a finished model) at the other
        mbench(w,h,d,(.84,.78,.7),(.5,.58,.55)); y=towel(.4,.3,h,4,x=-.62); towel(.3,.26,y,1,((.95,.5,.38),),x=-.62,rot=.12); flask(-.2,h,-.05,1.); flask(-.1,h,.03,.8,(1.05,.8,.6)); sponge(-.32,h,.12)
        sandals(-.45,d/2+.16,.15); sandals(.42,d/2+.02,-.3)
    else:
        mbench(w,h,d,(.9,.84,.76),(.62,.42,.36)); towel(.42,.32,h,2,x=-1.2); sandals(-.55,d/2+.1,.1); sandals(.75,d/2+.14,.5); sandals(-1.25,.04,0,0)
        with here(.35,0): cloth_top(.62,d-.04,h,.2,'wool',(.62,.2,.14),.013,(18,14))
        with here(1.2,0,.2): cloth_top(.3,.26,h,.05,'linen',(1.05,.98,.88),.01,(10,9)); lathe('leather',[(0,.0),(.07,0),(.075,.03),(.05,.06),(0,.065)],(0,h+.012,0),12,(.8,.55,.42),dens=.5)
# a marble shelf with oil flasks under a little gable, on the south wall
def niche_shelf(w,items):
    """An aedicula in stucco and marble: two half columns, a gable, a shelf."""
    box('marble',(-w/2-.05,-.045,0),(w/2+.05,0,.17),.01,(.8,.74,.66),0,('-z',)); [slab('marble',[(0,-.045),(.13,-.045),(.1,-.09),(.03,-.13),(0,-.16)],(x-.02,0,0),E3,E2,.04,(.8,.74,.66),.006,dens=.6) for x in (-w/2+.05,w/2-.05)]
    flat('stucco',(-w/2,0,.004),E1,E2,w,.52,(0,0),(.2,.34,.36)); 
    for s in (-1,1): lathe('marble',[(.03,0),(.03,.02),(.024,.03),(.022,.42),(.03,.44),(.032,.46)],(s*(w/2-.02),0,.035),12,(.62,.32,.26),dens=.6)
    box('stucco',(-w/2-.04,.46,0),(w/2+.04,.51,.08),.008,PALE,0,('-z',)); slab('stucco',[(-w/2-.07,.51),(w/2+.07,.51),(0,.51+w*.26)],(0,0,0),E1,E2,.075,PALE,.012); slab('stucco',[(-w/2+.05,.53),(w/2-.05,.53),(0,.5+w*.2)],(0,0,.074),E1,E2,.004,(.5,.16,.11),.001); items()
with wall(34.62,7.1,'-z',1.32): niche_shelf(.8,lambda:[flask(-.24,0,.09,1.15),flask(-.12,0,.1,.9,(1.05,.8,.6)),flask(.02,0,.08,1.25,(.4,.6,.66)),pot('jug',.18,0,.09,.8,(1.4,1.2,.8),'bronze'),sponge(.3,0,.1,.035)])
with wall(32.95,3.05,'+x',1.75):
    for x,L,m,t in ((-.3,.95,'linen',(1.1,1.04,.95)),(.28,1.1,'linen',(1.05,.72,.55))): lathe('bronze',[(.03,0),(.026,.01),(.01,.014),(.009,.07),(.02,.075),(.022,.085),(0,.095)],(0,0,0),12,(1.2,1.,.65),axis=lambda p,x=x:(x+p[0],p[2],p[1]),dens=.4); hung(x,0,.03,.46,L,m,t)
def corbel(x,y,z,f,always=False):
    """A lamp on a small marble corbel."""
    with wall(x,z,f,y): lathe('marble',[(.0,-.16),(.03,-.15),(.05,-.1),(.05,-.085),(.085,-.05),(.105,-.025),(.11,0),(0,.0)],(0,0,.0),20,(.86,.8,.72),axis=lambda p:(p[0],p[1],max(.0,p[2]*1.35)),dens=.6); oillamp(0,0,.075,-math.pi/2,(1.3,1.1,.8),always)
for z in (2.2,5.4): corbel(41.25,1.72,z,'-x')
corbel(32.95,1.72,1.35,'+x')
for p in props('lampstand'): lampstand(p['at'][0],p['at'][2])
# ---------------------------------------------------------------- the changing room
cx0,cz0,cx1,cz1=edges('changing')
def panel(a0,a1,y0,y1,pic=None):
    """One painted field, laid over the sea-green ground: pale, with a red outline and thin lines, sometimes a small picture (cut from the bath's sea views)."""
    w,h=a1-a0,y1-y0; flat('stucco',(a0,y0,.0025),E1,E2,w,h,(a0,y0),PALE); L=lambda m,t,c,o:[flat('stucco',(a0+m+(w-2*m-t)*i*(j==0),y0+m+(h-2*m-t)*i*(j==1),o),E1,E2,t if j==0 else w-2*m,h-2*m if j==0 else t,(rnd.random(),0),c,dens=.35) for j in (0,1) for i in (0,1)]; L(0,.035,REDD,.005); L(.075,.008,(.62,.3,.2),.005); L(.1,.004,(.35,.45,.42),.005)
    if pic:
        u0,u1,v0,v1=pic; W_=min(.78,w*.55); H_=W_*(v1-v0)/(u1-u0)*3/4; c,cy=(a0+a1)/2,y0+h*.56; ch=k.chart(Z,W_,H_); q=[(0,0),(1,0),(1,1),(0,1)]; flat('stucco',(c-W_/2-.035,cy-H_/2-.035,.0045),E1,E2,W_+.07,H_+.07,(0,0),(.34,.1,.07),dens=.6)
        k.poly(Z,'fresco_bath',[(c-W_/2+s*W_,cy-H_/2+t*H_,.0065) for s,t in q],[(u0+s*(u1-u0),v0+t*(v1-v0)) for s,t in q],[(ch,s*W_,t*H_) for s,t in q],(1,1,1),E3)
SHIP=(.045,.475,.43,.745); PORT=(.55,.965,.43,.745); Y0,Y1=.93,2.52
with wall(35,10.05,'+x'): [panel(a,a+1.45,Y0,Y1,q) for a,q in ((-2.36,PORT),(-.725,None),(.91,SHIP))]
with wall(41.25,10.05,'-x'): [panel(a,a+1.45,Y0,Y1,q) for a,q in ((-2.0,None),(-.4,SHIP),(1.0+.06,None))]
with wall(36.1,12.55,'-z'): panel(-.72,.96,Y0,Y1,PORT)
with wall(39.85,12.55,'-z'): panel(-1.26,-.02,Y0,Y1); panel(.1,1.24,Y0,Y1,SHIP)
FR_=(.83,.93) # the wave frieze again, under the ceiling
for f,c,a in (('+z',7.55,38.125),('-z',12.55,38.125),('+x',35,10.05),('-x',41.25,10.05)):
    with (wall(a,c,f) if f[1]=='z' else wall(c,a,f)):
        w=6.25 if f[1]=='z' else 5.; n=round(w/1.5); ch=k.chart(Z,w,.17); k.poly(Z,'fresco_bath',[(-w/2,2.71,.003),(w/2,2.71,.003),(w/2,2.88,.003),(-w/2,2.88,.003)],[(0,.8305),(n*.5,.8305),(n*.5,.932),(0,.932)],[(ch,0,0),(ch,w,0),(ch,w,.17),(ch,0,.17)],(1,1,1),E3)
cornice('changing',2.9,CORN2,PALE)
def bands(l,u): return .018 if any(abs(l-c)<.07 for c in (.07,1.32,2.55,3.7,4.93,6.18)) or any(abs(u-c)<.011 for c in (.25,.5,.75)) else 0
cl=sorted({round(q,3) for c in (.07,1.32,2.55,3.7,4.93,6.18) for q in (max(0,c-.071),max(0,c-.069),min(6.25,c+.069),min(6.25,c+.071))}|{0,6.25}); us=[0,.05,.11,.17,.236,.238,.262,.264,.32,.38,.44,.486,.488,.512,.514,.56,.62,.68,.736,.738,.762,.764,.83,.89,.95,1]
def barrel_u(rect,y,rise,relief,tint,ls,us,mat='stucco'): # the same with uneven steps, for flat raised bands
    x0,z0,x1,z1=rect; W=z1-z0; R=(rise*rise+W*W/4)/(2*rise); a=math.asin(W/2/R); per=2*a*R; ch=k.chart(Z,x1-x0,per); su,sv=SCALE[mat]; P=lambda l,u,e:(x0+l,y+rise-R+(R-e)*math.cos(-a+2*a*u),(z0+z1)/2+(R-e)*math.sin(-a+2*a*u))
    for l0,l1 in zip(ls,ls[1:]):
        for u0,u1 in zip(us,us[1:]): q=[(l0,u0),(l1,u0),(l1,u1),(l0,u1)]; m=((l0+l1)/2,(u0+u1)/2); face(mat,[P(l,u,relief(l,u)) for l,u in q],[(l/su,u*per/sv) for l,u in q],[(ch,l,u*per) for l,u in q],[tint(*m)]*4,S(P(*m,.4),P(*m,0)),False)
    for e,l in ((1,0.),(-1,x1-x0)): pts=[P(l,i/28,0) for i in range(29)]; c2=k.chart(Z,W,rise); k.poly(Z,mat,pts,[(p[2]/su,p[1]/sv) for p in pts],[(c2,p[2]-z0,p[1]-y) for p in pts],mul(PALE,.96),(e,0,0))
barrel_u((cx0+.0022,cz0,cx1-.0022,cz1),2.98,.4,bands,lambda l,u:vary((.52,.19,.13) if bands(l,u)>0 and abs(u-.5)<.02 else (.98,.93,.84) if bands(l,u)>0 else PALE if (int(l/1.24)+int(u*4))%2 else (.62,.72,.68),.03),cl,us)
# the floor: black and white triangles, a wave round them
O=(cx0,cz0,cx1,cz1); I=grow(O,-.17); F=grow(I,-.3); ringfloor('mosaic_white',O,I,0,mw,(.16,.16,.17)); ringfloor('mosaic_wave',I,F,0,wave); w,d=F[2]-F[0],F[3]-F[1]; nx,nz_=round(w/.29),round(d/.29); a,b=w/nx,d/nz_; ch=k.chart(Z,w,d); bed('mosaic_white','changing')
for i in range(nx):
    for j in range(nz_):
        q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; q=q if (i+j)%2 else q[1:]+q[:1]
        for tri,t in ((q[:3],(.17,.17,.18)),([q[0],q[2],q[3]],(1,.98,.94))): t=mul(vary(t,.05),.86+.2*noise(i,j,3.,3)); k.poly(Z,'mosaic_white',[(F[0]+u*a,0,F[1]+v*b) for u,v in tri],[(u*a/1.45,-v*b/1.45) for u,v in tri],[(ch,u*a,v*b) for u,v in tri],t,E2)
# the bank of cubby-holes
for w,h,d,p in each('niches'):
    LED=.46; box('stucco',(-w/2,0,-d/2),(w/2,LED-.05,d/2),.02,REDD,0,('-y','-z')); box('marble',(-w/2-.01,LED-.05,-d/2),(w/2+.01,LED,d/2+.02),.012,(.84,.78,.7),0,('-z',)); zf=d/2-.12; cols=7; cw=(w-.1)/cols; rows=((.56,.4,.12),(1.2,.36,.12))
    for i,(y0,s,r) in enumerate(rows):
        yb=LED if i==0 else rows[i][0]-.06; yt=rows[i+1][0]-.06 if i==0 else h-.1; flat('stucco',(-w/2,yb,zf),E1,E2,w,y0-yb,(0,yb),PALE); arcade(-w/2,w/2,y0,yt,zf,.34,[(-w/2+.05+cw*(c+.5),cw/2-.05,y0+s,r) for c in range(cols)],'stucco',PALE,('stucco',(.36,.5,.48)),12)
    for s in (-1,1): k.flat(Z,'stucco',(s*w/2,LED,zf if s>0 else -d/2),(0,0,-s),E2,d-.12,h-.1-LED,(0,0),PALE)
    box('stucco',(-w/2-.02,h-.1,-d/2),(w/2+.02,h-.055,zf+.03),.01,(.98,.93,.84),0,('-z',)); box('marble',(-w/2-.03,h-.055,-d/2),(w/2+.03,h,zf+.055),.012,(.84,.78,.7),0,('-z',))
    for c in range(cols+1): x=-w/2+.05+cw*c; [box('stucco',(x-.02,y0+.0,zf),(x+.02,y0+s+.03,zf+.018),.004,REDD if (c+i)%2 else (.24,.38,.38),1,('-z',),dens=.5) for i,(y0,s,r) in enumerate(rows)]; [box('stucco',(x-.032,y0+s+.03,zf),(x+.032,y0+s+.065,zf+.03),.006,(.98,.93,.84),0,('-z',),dens=.4) for i,(y0,s,r) in enumerate(rows)]
    for i,(y0,s,r) in enumerate(rows): flat('stucco',(-w/2+.02,y0-.03,zf+.002),E1,E2,w-.04,.012,(0,0),(.5,.16,.11),dens=.4)
    G=((0,0,'cloth'),(1,0,'cloth2'),(3,0,'sandals'),(4,0,'cloth'),(6,0,'flask'),(0,1,'towels'),(2,1,'cloth2'),(3,1,'flask'),(5,1,'towels'),(6,1,'cloth'))
    for c,r,f in G:
        with here(-w/2+.05+cw*(c+.5),zf-.17,rnd.uniform(-.12,.12),rows[r][0]+.004):
            if f=='cloth': folded(.26,.22,rnd.randint(2,4),0,((.55,.2,.14),(.3,.42,.42),(.95,.72,.4),(1.05,1,.92)),('wool',),.055)
            elif f=='cloth2': y=folded(.27,.23,2,0,((1.05,1,.92),(.6,.5,.4)),('wool','linen'),.06); tube('leather',[(-.08+.07*math.cos(t),y+.012,.07*math.sin(t)) for t in [i/12*6.283 for i in range(12)]],.012,(.7,.45,.35),5,.4,True); box('bronze',(-.03,y,.045),(.0,y+.03,.075),.004,(1.3,1.05,.6),0)
            elif f=='sandals': sandals(0,.02,0,0,(.8,.42,.3))
            elif f=='towels': towel(.27,.24,0,4)
            else: flask(-.06,0,0,1.2); flask(.05,0,.03,.9,(1.05,.8,.6)); sponge(.0,0,.09,.035)
    sandals(-.95,.17,.08,LED); towel(.36,.2,LED,2,x=.95,z=.14); pot('jug',1.35,LED,.15,1.,(1.1,.9,.78)); flask(.55,LED,.16,1.1); sandals(.3,d/2+.18,-.2)
for w,h,d,p in each('table'):
    table(w,h,d,(.5,.33,.23)); pot('dish',-.38,h,.0,1.15,(1.4,1.2,.85),'bronze'); [sponge(-.38+a,h+.02,b,.034) for a,b in ((-.05,.01),(.04,-.03),(.03,.05))]; towel(.34,.28,h,3,x=.4); flask(-.08,h,-.08,1.35); flask(.03,h,-.05,1.1,(1.05,.8,.6)); flask(-.02,h,.08,.9,(.4,.6,.66)); pot('jug',.13,h,.09,.85,(1.4,1.2,.85),'bronze')
corbel(37.32,1.72,7.55,'+z',True); corbel(39.81,1.75,12.55,'-z',True); corbel(41.25,1.98,8.35,'-x')

# ---------------------------------------------------------------- the furnace room
def ashy(x,z): q=clamp(1.3-math.hypot((x-33.75)/.8,(z-11.2)/1.1)); return mix(mul((.62,.56,.5),.7+.5*noise(x,z,.5,3)),mul((.62,.6,.58),.55+.6*noise(x,z,.22,5)),q)
with at(0,0): ground('dirt',(32.95,7.55,34.55,12.55),.2,ashy,lambda x,z:.014*noise(x,z,.4,8)*clamp(min(x-32.95,34.55-x,z-7.55,12.55-z)/.15))
bed('dirt','furnace',(.4,.36,.32))
for w,h,d,p in each('boiler'):
    BB=.98; SK=lambda y:mul((.85,.72,.64),.45+.3*clamp(y)); box('brick',(-w/2,0,-d/2),(w/2,BB,d/2),.018,(.55,.47,.42),0,('-y','+z')); arcade(-w/2+.018,w/2-.018,0,BB-.018,d/2,.75,[(0,.27,.3,.24)],'brick',(.52,.44,.4),('brick',(.32,.26,.23))); archring(0,.3,d/2+.012,.27,.24,.13,.06,11,(.8,.62,.52))
    with here(0,d/2-.36): embers(0,.004,0,.24,.3,34,.65); fire(.0,.02,.06,.46,.36,.2,.24); [billet(a,b,L,.042,1.,6.283,(.5,.24,.12),(.15,.12,.11),6) for a,b,L in (((-.17,.05,.1),(1,.04,-.35),.36),((.16,.05,-.02),(-1,.1,-.25),.34),((-.05,.1,.16),(.3,.06,-1),.4))]
    box('terracotta',(-.36,.0,d/2-.02),(.36,.035,d/2+.03),.008,(.6,.5,.45),0,('-y','-z')); BZ=(.62,.58,.56); r=.43
    lathe('limewash',[(.62,BB-.02),(.56,BB+.05),(.48,BB+.12),(r+.005,BB+.17)],(0,0,0),28,(.62,.54,.47),lambda t,i:1+.03*math.sin(3*t+i))
    lathe('bronze',[(r,BB+.02),(r+.004,BB+.2),(r+.012,BB+.21),(r+.012,BB+.235),(r+.002,BB+.245),(r-.002,h-.13),(r+.01,h-.12),(r+.01,h-.095),(r-.01,h-.085),(r*.86,h-.035),(r*.5,h-.008),(.13,h-.002),(.13,h+.018),(0,h+.022)],(0,0,0),30,BZ,tints=[BZ,BZ,(.8,.66,.45),(.8,.66,.45),BZ,BZ,(.8,.66,.45),(.8,.66,.45),BZ,BZ,BZ,(.8,.66,.45),(.8,.66,.45)])
    [lathe('bronze',[(.012,0),(.009,.006),(0,.008)],(0,0,0),6,(.8,.66,.45),axis=lambda q,a=a:((r+.01+q[1])*math.cos(a)-q[0]*math.sin(a),BB+.222+q[2],(r+.01+q[1])*math.sin(a)+q[0]*math.cos(a)),dens=.2) for a in [i/16*6.283 for i in range(16)]]
LEAD=(.42,.43,.45) # lead pipes: hot water to the pool, cold from the tank
with at(0,0):
    for x,y,r,z0 in ((34.44,1.92,.034,11.86),(34.46,2.08,.028,12.2)):
        tube('bronze',[(33.75+.36,1.38 if r>.03 else 1.52,z0),(34.3,1.38 if r>.03 else 1.52,z0),(x,1.5 if r>.03 else 1.62,z0),(x,y,z0),(x,y,z0-.12),(x,y+.01,9.8),(x,y,7.55)],r,LEAD,10,.8,caps=False)
        for z in (11.2,9.7,8.45): tube('bronze',[(34.55,y,z),(x,y+r+.008,z),(x-r-.01,y,z),(x,y-r-.008,z),(34.55,y-.01,z)],.007,(.4,.36,.33),4,.2,caps=False)
        for z in (10.6,8.9): lathe('bronze',[(r+.001,-.045),(r+.013,-.035),(r+.013,.035),(r+.001,.045)],(0,0,0),10,mul(LEAD,1.15),axis=lambda p,x=x,y=y,z=z:(x+p[0],y+p[2]+.006,z+p[1]),dens=.4)
    with here(34.41,10.15,0,1.92): lathe('bronze',[(.03,0),(.032,.05),(.02,.06),(.016,.09),(0,.092)],(0,0,0),12,(1.1,.9,.6),axis=lambda p:(-p[1],p[0],p[2]),dens=.5); box('bronze',(-.1,-.055,-.009),(-.082,.055,.009),.005,(1.1,.9,.6),1)
for w,h,d,p in each('logs'):
    for s in (-1,1): [tube('wood_beam',[(s*(w/2-.03),0,z),(s*(w/2-.035),h+.02,z)],.028,(.5,.4,.33),7,.5) for z in (-d/2+.1,d/2-.12)]
    with here(0,d/2-.05): logs(w-.13,h-.06,.6,.066,1.)
with at(33.0,10.95): tube('bronze',[(.02,.02,.05),(.035,1.45,.0)],.009,IRONT,6); box('bronze',(-.03,.0,-.02),(.07,.012,.12),.004,IRONT,0); tube('wood_fine',[(.03,.02,.3),(.03,1.3,.22)],.013,WALNUT,7); box('bronze',(-.04,.0,.2),(.11,.16,.215),.004,IRONT,1)
bracket(64+34.55,1.62,33.5+9.3,'-x')
finish()
