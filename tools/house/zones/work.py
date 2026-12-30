"""Steward's room, stores and weaving room, along the kitchen corridor. None has a window, so a lamp or two always burns."""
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
CRUST=(1.5,.95,.6); GOLD=(.82,.5,.22); IRONT=(.5,.48,.46)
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
            for sg in (1,-1): m=V(K(u,sg),(0,.35*sg,0)); ch=CH[int(a%6.2832/2.0944)%3 if sg>0 else 3]; o_=K(m,.0003); k.poly(Z,'straw',[V(V(p0,o_),K(s,-w*w0)),V(V(p0,o_),K(s,w*w0)),V(V(p1,o_),K(s,w*w1)),V(V(p1,o_),K(s,-w*w1))],[(a,v),(a+.08,v),(a+.08,v+.12),(a,v+.12)],[(ch,0,v*L),(ch,.06,v*L),(ch,.06,(v+.34)*L),(ch,0,(v+.34)*L)],t if sg>0 else mul(t,.75),m)
def pegs(w,n,y=0,tint=OAK):
    box('wood_boards',(-w/2,y-.045,0),(w/2,y+.045,.022),.005,vary(tint,.1),0,('-z',)); X_=[-w/2+w*(i+.5)/n for i in range(n)]
    for x in X_: tube('wood_fine',[(x,y,.015),(x,y+.012,.06),(x,y+.03,.1)],[.011,.01,.012],vary(WALNUT,.1),6)
    return X_
def ham(x,y,z,L=.42,r=.1): # a smoked ham: dark rind, pale fat where it was cut, the bone at the string
    rope((x,y+.14,z),(x,y,z),.005,seg=1); a=rnd.uniform(0,6); t=vary((.95,.6,.45),.12); lathe('leather',[(0,-L*.99),(r*.5,-L),(r*.86,-L*.94),(r*1.0,-L*.8),(r*1.02,-L*.64),(r*.86,-L*.46),(r*.58,-L*.3),(r*.36,-L*.17),(r*.27,-L*.08),(r*.3,-.02),(r*.2,.0),(0,.004)],(x,y,z),18,t,lambda q,i:1+.13*math.cos(q+a)+.04*math.cos(2*q-a+i*.4),tints=[(1.15,.8,.66),(1.15,.82,.68),mul(t,1.15),t,t,mul(t,.9),mul(t,.85),mul(t,.8),mul(t,.8),(1.2,1.05,.85),(1.2,1.05,.85),(1.2,1.05,.85)],dens=.5)
def broom(x,z,face,lean=.16,L=1.35):
    with wall(x,z,face):
        T=lambda s:(0,L*s,.05+lean*(1-s)); tube('wood_fine',[T(.24),T(1)],.012,WALNUT,7); d=N(S(T(1),T(0))); a=E1; b=X(d,a)
        lathe('straw',[(.075,0),(.08,.03),(.062,.2),(.03,.33),(.02,.4),(0,.4)],(0,0,0),14,(1,.85,.6),lambda t,i:1+.09*math.cos(t*7+i),axis=lambda p:V(T(0),V(V(K(a,p[0]),K(d,p[1]+.01)),K(b,p[2]*.6))),dens=.5)
        for q in (.24,.3): lathe('sacking',[(.052-q*.05,q),(.05-q*.05,q+.012)],(0,0,0),12,(.5,.4,.3),axis=lambda p:V(T(0),V(V(K(a,p[0]),K(d,p[1]+.01)),K(b,p[2]*.6))),dens=.3)
def ring(x,y,z,r,t=.007,tint=IRONT,mat='bronze',sides=5,n=18): tube(mat,[(x+r*math.cos(i/n*6.283185),y,z+r*math.sin(i/n*6.283185)) for i in range(n)],t,tint,sides,closed=True)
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
def rack(w,d,ys=(.3,),front=None,tint=OAK,z=None):
    z=d/2-.05 if z is None else z; m=max(1,round(w/1.6))
    for y in ys: box('wood_boards',(-w/2,y,z-.022),(w/2,y+.075,z+.018),.006,vary(tint,.12),0)
    for i in range(m+1): x=-w/2+.035+(w-.07)*i/m; box('wood_beam',(x-.032,0,z-.026),(x+.032,max(ys)+.11,z+.03),.007,vary(tint,.12),1)
    for x in (-w/2+.02,w/2-.02): box('wood_boards',(x-.017,ys[-1]+.005,-d/2),(x+.017,ys[-1]+.07,z-.02),.005,vary(tint,.12),2)
def crossbeams(a0,a1,b0,b1,y,h_,step,along,tint):
    m=max(1,round((a1-a0)/step))
    for i in range(m):
        c=a0+(a1-a0)*(i+.5)/m
        with at(0,0): box('wood_beam',(c-.07,y,b0) if along=='z' else (b0,y,c-.07),(c+.07,y+h_,b1) if along=='z' else (b1,y+h_,c+.07),.013,vary(tint,.18),2 if along=='z' else 0,('+y',))
def stock(w,h,Y,plan):
    """Fills shelves bay by bay: plan[level](x,y) draws one thing at x and returns how much room it took."""
    m=max(1,round(w/1.6))
    for y,f in zip(Y,plan):
        for b in range(m):
            x,e=-w/2+w*b/m+.045,-w/2+w*(b+1)/m-.03
            while x<e-.37: x+=f(x,y)
            while x<e-.21: x+=small_(x,y)
def small_(x,y): pot(rnd.choice(('jug','jug','flask','cup','pot')),x+.1,y,rnd.uniform(-.05,.05),rnd.uniform(.8,1.15),rnd.choice(((1.1,.9,.75),(1.05,.7,.55),(.5,.45,.42)))); return .215
def sandals(x,z,rot=0.,y=0.,tint=(.95,.62,.45)):
    """A pair of thick-soled bath sandals, one kicked a little askew."""
    for s in (-1,1):
        with here(x,z,rot,y):
            with here(s*.06,.02*s,rnd.uniform(-.25,.25)):
                O=[(-.03,-.125),(-.04,-.09),(-.032,-.02),(-.045,.06),(-.036,.115),(0,.135),(.034,.115),(.043,.06),(.03,-.02),(.036,-.09),(.026,-.125)]; slab('wood_fine',[(a,-b) for a,b in O],(0,0,0),E1,(0,0,-1),.028,(.8,.6,.45),.005,dens=.6)
                for z0,h,w in ((.055,.05,.016),(-.07,.055,.01)): A=[(-.042,.012),(-.036,h*.75),(0,h),(.036,h*.75),(.042,.012)]; [(k.poly(Z,'leather',[(a0,b0+.002,z0-w),(a1,b1+.002,z0-w),(a1,b1+.002,z0+w),(a0,b0+.002,z0+w)],[(0,0),(.05,0),(.05,.04),(0,.04)],[(k.chart(Z,.05,.04,.3),0,0),(len(k.charts)-1,.05,0),(len(k.charts)-1,.05,.04),(len(k.charts)-1,0,.04)],tint,((a0+a1)/2,.03,0),True,True)) for (a0,b0),(a1,b1) in zip(A,A[1:])]
def hung(x,y,z,w,L,mat='wool',tint=(1.05,1.,.92),n=34,m=16):
    """A cloak hung up by its middle on one peg: soft uneven folds that open out downwards."""
    a=rnd.uniform(0,6); su,sv=SCALE[mat]; ch=k.chart(Z,w*1.5,L,.9); G={}
    for i in range(n+1):
        for j in range(m+1): s,t=-1+2*i/n,j/m; spread=.1+.9*t**.6; drop=.12*abs(s)**1.5*(1-t*.3); f=math.cos(s*7.5+a+t*.8)+.55*math.cos(s*13.1+2*a-t*1.3)+.25*math.cos(s*23+a*3); G[i,j]=(x+s*w/2*spread*(1+.05*math.sin(t*5+a)),y+.012-drop*L*.5-t*L*(1-.1*abs(s)-.02*math.sin(s*6+a)),z+.03+(.007+.017*t)*(1+f*.62)+.025*(1-abs(s))*(1-t*.4))
    for i in range(n):
        for j in range(m): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; k.poly(Z,mat,[G[e] for e in q],[(e[0]/n*w*1.5/su,-e[1]/m*L/sv) for e in q],[(ch,e[0]/n*w*1.5,(1-e[1]/m)*L) for e in q],mul(tint,.9 if j>m-2 else 1),E3,True,True)
def coil(x,y,r=.13,n=5,z=.05,tint=(.85,.72,.52)): [tube('sacking',[(x+(r+.008*j)*math.sin(a)*(1+.03*j),y-r-(r+.012*j)*math.cos(a)*1.25,z+.012*(j%3)) for a in [i/16*6.283 for i in range(16)]],.012,vary(tint,.1),5,.25,True) for j in range(n)]
def web(mat,P,n,m,colour,W,L,out,back=None,ch=None,dens=1.):
    """Woven cloth as a net of small cells, each in one yarn colour: P(i,j) = where a knot lies, colour(i,j) = the cell's tint."""
    su,sv=SCALE.get(mat,(1,1)); c=k.chart(Z,W,L,dens)
    for i in range(n):
        for j in range(m): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; k.poly(Z,mat,[P(*e) for e in q],[(e[0]/n*W/su,-e[1]/m*L/sv) for e in q],[(c,e[0]/n*W,(1-e[1]/m)*L) for e in q],colour(i,j),out,True,True)
MADDER,WELD,TEAL,WOOL_=(.62,.17,.12),(.86,.62,.2),(.2,.42,.42),(1.05,.98,.84)
DYES=(MADDER,(.75,.32,.22),WELD,(.95,.78,.42),TEAL,(.36,.56,.5),WOOL_,(.82,.72,.56),(.42,.32,.25))
def patA(i,j): # madder and blue bands with a row of stepped lozenges
    r=j%19; d=abs(i%10-4.5)+.5
    if r in (0,1,15,16): return MADDER
    if r in (2,14): return WELD
    if r in (3,13): return TEAL
    if 4<=r<=12: e=abs(r-8); return MADDER if d+e<=3.6 else WELD if d+e<=4.6 else WOOL_
    return WOOL_
def patB(i,j): # undyed, with blue-green stripes and a dark brown check
    r=j%14; c=i%12
    if r in (0,1,3): return TEAL
    if r==6 or c==5: return (.5,.38,.29)
    return (.98,.88,.7) if (r+c)%2 else (.92,.81,.62)
def patC(i,j): r=j%11; return WELD if r in (0,1) else MADDER if r==3 else (.98,.9,.74)
def patD(i,j): return MADDER if j%9 not in (0,2) else WOOL_

# ---------------------------------------------------------------- walls and ceilings
def paint(dado,h,tint,smoke,ceil,line): # the wall's own colour at a height, as plain() draws it
    return lambda y:mul(dado or tint,.78+.22*clamp(y/.25)) if y<(h if dado else .25) else line if dado and y<h+.045 else tuple(c*(1-smoke*(.62,.68,.74)[i]*clamp((y-1.2)/(ceil-1.2))**1.3) for i,c in enumerate(tint))
RM={'steward':((.8,.5,.16),1.05,(1.0,.94,.83),.12,3.0,(.42,.13,.08)),'stores':(None,1.1,(.84,.79,.7),.3,3.0,(.3,.2,.15)),'weaving':((.42,.47,.38),1.0,(1.0,.95,.85),.14,3.0,(.45,.16,.1))}
WC={r:paint(*a) for r,a in RM.items()}
for r,(da,h,t,sm,ce,li) in RM.items(): finish_room(r,plain(da,h,t,smoke=sm,line=li,ceil=ce),floor=None,ceil='wood_boards',ceil_tint={'steward':(.62,.5,.4),'stores':(.36,.29,.23),'weaving':(.56,.45,.36)}[r],sill='wood_boards',jamb=('limewash',mul(t,.94)))
SE,GE,WE=(5.45,13.9,10.45,16.95),(10.9,13.9,16.4,16.95),(18.8,13.9,26.9,16.95)
def worn(r,c,o,door): # swept clean in the middle, grey along the walls, trodden pale from the door
    return lambda x,z:mul(mix(c,(1.05,.98,.88),.35*clamp(1.2-math.hypot((x-door[0])/1.7,(z-door[1])/2.))),(.76+.3*noise(x,z,1.2,o)+.12*noise(x,z,.35,o+1))*(.66+.34*clamp(min(x-r[0],r[2]-x,z-r[1],r[3]-z)/.38)))
with at(0,0):
    ground('cocciopesto',SE,.32,worn(SE,(.95,.88,.8),1,(8.5,16.9))); ground('cocciopesto',GE,.32,worn(GE,(.72,.66,.6),4,(14.7,16.9))); ground('cocciopesto',WE,.32,worn(WE,(.86,.8,.74),7,(22.5,13.9)))
for r in RM: bed('cocciopesto',r,(.6,.55,.5))
crossbeams(SE[0],SE[2],SE[1],SE[3],2.98,.22,.62,'z',(.5,.39,.3)); crossbeams(GE[0],GE[2],GE[1],GE[3],2.98,.22,.7,'z',(.34,.27,.21)); crossbeams(WE[0],WE[2],WE[1],WE[3],2.98,.22,.74,'z',(.46,.36,.28))
def skin(room,axis,fixed,sg,a0,a1,lamps=(),panels=()):
    """One coat of paint over a whole wall, a hair in front of it: dado, line and limewash as below, thin painted lines round the panels, soot above the lamps."""
    da,h,*_=RM[room]; g=gaps(axis,fixed); W=.016; PA=[q for a,b in panels for q in (a,a+W,a+.04,a+.046,b-.046,b-.04,b-W,b)]; PY=(1.2,1.2+W,1.24,1.246,2.734,2.74,2.78-W,2.78) if panels else (); hb=(0,h,h+.045,9) if da else (0,.25,9)
    A=sorted({round(q,4) for q in grid(a0,a1,.9,[(c-.3,c+.3,.1) for c in lamps],[q for e in g for q in e[:2]])+PA}); Y=sorted({round(q,4) for q in grid(0,3.2,.5,[(1.82,2.82,.125)] if lamps else (),[*hb[1:-1],.25,*[q for e in g for q in e[2:] if q]])+list(PY)}); su,sv=SCALE['limewash']; ch=k.chart(Z,a1-a0,3.2,1.); f=fixed+sg*.003
    for p0,p1 in zip(A,A[1:]):
        for y0,y1 in zip(Y,Y[1:]):
            a,y=(p0+p1)/2,(y0+y1)/2
            if any(e[0]<a<e[1] and e[2]<y<e[3] for e in g): continue
            line=None; lo,hi=next((u,v) for u,v in zip(hb,hb[1:]) if u<=y<v)
            for u,v in panels:
                for m,w,c in ((0,W,(.5,.15,.09)),(.04,.006,(.72,.45,.16))):
                    if u+m<a<v-m and 1.2+m<y<2.78-m and not (u+m+w<a<v-m-w and 1.2+m+w<y<2.78-m-w): line=c
            q=[(p0,y0),(p1,y0),(p1,y1),(p0,y1)]; face('limewash',[(c,e,f) if axis=='x' else (f,e,c) for c,e in q],[(c/su+fixed*.37,e/sv) for c,e in q],[(ch,c-a0,e) for c,e in q],[tuple(t*b for t,b in zip(line or WC[room](min(max(e,lo+1e-4),hi-1e-4)),lampblack(c,e,[(l,1.84) for l in lamps]))) for c,e in q],(0,0,sg) if axis=='x' else (sg,0,0))
X0,Z0=64,33.5
skin('steward','x',Z0+13.9,1,X0+5.45,X0+10.45,(),[(X0+5.57,X0+6.75),(X0+6.87,X0+8.07),(X0+8.19,X0+10.33)]); skin('steward','x',Z0+16.95,-1,X0+5.45,X0+10.45,(X0+7.3,),[(X0+5.57,X0+7.74),(X0+9.31,X0+10.33)])
skin('steward','z',X0+5.45,1,Z0+13.9,Z0+16.95,(Z0+14.35,),[(Z0+14.02,Z0+15.37),(Z0+15.48,Z0+16.83)]); skin('steward','z',X0+10.45,-1,Z0+13.9,Z0+16.95,(),[(Z0+14.02,Z0+15.37),(Z0+15.48,Z0+16.83)])
skin('stores','x',Z0+16.95,-1,X0+10.9,X0+16.4,(X0+13.72,))
skin('weaving','x',Z0+16.95,-1,X0+18.8,X0+26.9,(X0+22.6,)); skin('weaving','x',Z0+13.9,1,X0+18.8,X0+26.9,(X0+23.6,)); skin('weaving','z',X0+26.9,-1,Z0+13.9,Z0+16.95,(Z0+14.9,)); skin('weaving','z',X0+18.8,1,Z0+13.9,Z0+16.95,(Z0+16.2,))
def lit(x,z,f,room,always,y=1.75): bracket(64+x,y,33.5+z,f,always)

# ================================================================ the steward's room
def cover(w,d,y,over,mat,tint,fold,n):
    W,L=w+2*over,d+2*over; ch=k.chart(Z,W,L); G={}; su,sv=SCALE.get(mat,(1,1))
    for i in range(n[0]+1):
        for j in range(n[1]+1):
            a,b=-W/2+W*i/n[0],-L/2+L*j/n[1]; ox,oz=max(0,abs(a)-w/2),max(0,abs(b)-d/2); wob=math.sin(a*17+b*5)+math.sin(b*21-a*4); out=.006+fold*(1+.5*wob)*min(1,max(ox,oz)/.06)
            G[i,j]=(math.copysign(w/2+out if ox>0 else abs(a),a),y+.006+fold*.3*(1+.5*wob)*(ox+oz==0)-max(ox,oz)*.97-min(ox,oz)*.25,math.copysign(d/2+out if oz>0 else abs(b),b))
    for i in range(n[0]):
        for j in range(n[1]):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; a,b=-W/2+W*(i+.5)/n[0],-L/2+L*(j+.5)/n[1]; ox,oz=abs(a)>w/2,abs(b)>d/2
            k.poly(Z,mat,[G[e] for e in q],[(W*e[0]/n[0]/su,L*e[1]/n[1]/sv) for e in q],[(ch,W*e[0]/n[0],L*e[1]/n[1]) for e in q],tint,(math.copysign(1,a)*ox,.05 if ox or oz else 1,math.copysign(1,b)*oz),True,True)
for w,h,d,p in each('pallet'): # plank bed, head to the north
    t=h-.15; BW=vary((.62,.48,.37),.06)
    for a in (-1,1):
        for b in (-1,1): box('wood_beam',(a*(w/2-.04)-.036,0,b*(d/2-.045)-.036),(a*(w/2-.04)+.036,t+(.02 if b>0 else .1),b*(d/2-.045)+.036),.01,vary(BW,.1),1,('-y',))
        box('wood_boards',(a*(w/2-.036)-.02,t-.15,-d/2+.08),(a*(w/2-.036)+.02,t-.01,d/2-.08),.008,vary(BW,.1),2)
    for b in (-1,1): box('wood_boards',(-w/2+.076,t-.15,b*(d/2-.04)-.018),(w/2-.076,t+(.0 if b>0 else .08),b*(d/2-.04)+.018),.008,vary(BW,.1),0)
    for i in range(9): z=-d/2+.06+(d-.12)*(i+.5)/9; q=(d-.12)/18-.006; box('wood_boards',(-w/2+.02,t-.012,z-q),(w/2-.02,t+.008,z+q),.004,vary(BW,.14),0)
    box('sacking',(-w/2+.035,t+.008,-d/2+.075),(w/2-.035,h,d/2-.06),.055,(1.0,.94,.82),2); [tube('sacking',[(s*(w/2-.036),y,-d/2+.15),(s*(w/2-.032),y,0),(s*(w/2-.036),y,d/2-.13)],.006,(.8,.7,.55),5,.3) for s in (-1,1) for y in (t+.05,h-.045)] # straw mattress with corded seams
    with here(0,-d*.02): cover(w-.06,d*.36,h-.002,.05,'linen',(1.05,1.0,.92),.003,(16,12)) # the sheet turned back
    with here(0,d*.17): cover(w-.04,d*.56,h+.004,.17,'wool',(.66,.13,.085),.011,(26,24))
    with here(0,-d*.115): cover(w-.02,.13,h+.014,.15,'wool',(.72,.16,.1),.01,(26,8)) # its top edge folded over
    with here(.0,-d/2+.23,.05): pillow(w*.7,.14,.3,h-.006,'linen',(1.05,1.0,.92))
def leaf_(x,z,rot,y,t=(.62,.45,.32),lines_=7):
    """One leaf of a writing tablet: a rimmed board filled with dark wax, scratched with writing."""
    with here(x,z,rot,y):
        a,b=.062,.082; box('wood_fine',(-a,0,-b),(a,.006,b),.002,t,2,('-y',),dens=.6); [box('wood_fine',q0,q1,.0015,t,al,('-y',),dens=.4) for q0,q1,al in (((-a,.005,-b),(-a+.011,.011,b),2),((a-.011,.005,-b),(a,.011,b),2),((-a+.011,.005,-b),(a-.011,.011,-b+.011),0),((-a+.011,.005,b-.011),(a-.011,.011,b),0))]
        flat('stucco',(-a+.01,.0072,b-.01),E1,(0,0,-1),2*a-.02,2*b-.02,(0,0),(.1,.055,.04),dens=.6); ch=k.chart(Z,.05,.05,.4)
        for i in range(lines_):
            zz=-b+.026+i*.0185; x0=-a+.018
            while x0<a-.03: l=rnd.uniform(.007,.02); k.poly(Z,'stucco',[(x0,.0077,zz+.0026),(x0+l,.0077,zz+.0014),(x0+l,.0077,zz),(x0,.0077,zz)],[(0,0),(.02,0),(.02,.01),(0,.01)],[(ch,.01,.01),(ch,.03,.01),(ch,.03,.03),(ch,.01,.03)],(.5,.36,.24),E2); x0+=l+.005
def tablets(x,z,rot,y,t=(.62,.45,.32)): # a pair laid open, tied along the spine
    with here(x,z,rot,y): leaf_(-.065,0,.03,0,t); leaf_(.065,0,-.02,0,t,5); [ring(0,.007,q,.007,.0012,(.85,.7,.5),'sacking',4,8) for q in (-.045,.045)]
def closed(x,z,rot,y,n=1,t=(.62,.45,.32)):
    with here(x,z,rot,y):
        for i in range(n):
            with here(rnd.uniform(-.006,.006),rnd.uniform(-.006,.006),rnd.uniform(-.12,.12),i*.024): q=vary(t,.18); box('wood_fine',(-.062,0,-.082),(.062,.0105,.082),.002,q,2,(),dens=.6); box('wood_fine',(-.062,.0115,-.082),(.062,.022,.082),.002,q,2,(),dens=.6); box('sacking',(-.064,-.0005,-.003),(.064,.0235,.003),.001,(.9,.74,.5),0,('-y',),dens=.3)
def key_(x,z,rot,y,L=.085,t=(.62,.56,.5)):
    with here(x,z,rot,y): tube('bronze',[(.0,.005,0),(L,.005,0)],.0034,t,6,.4); box('bronze',(L-.022,.002,.002),(L-.002,.008,.022),.001,t,0,(),dens=.4); box('bronze',(L-.016,.0015,.013),(L-.009,.0085,.0225),.0005,mul(t,.35),0,(),dens=.3)
for w,h,d,p in each('table'):
    table(w,h,d,(.66,.45,.32))
    tablets(.03,.1,.06,h); tube('bronze',[(.17,h+.004,.02),(.2,h+.005,.1),(.235,h+.004,.19)],[.004,.0028,.0012],(1.2,1.,.7),6,.5); closed(-.62,-.17,.2,h,3); closed(-.45,-.2,-.25,h,1,(.75,.55,.36))
    with here(-.42,.07,-.05,h): # counting board: grooves scratched in a rimmed board, pebbles laid in the columns
        a,b=.19,.13; T=(.8,.58,.4); box('wood_fine',(-a,0,-b),(a,.012,b),.003,T,0,('-y',)); [box('wood_fine',q0,q1,.003,mul(T,.8),al,('-y',),dens=.6) for q0,q1,al in (((-a-.012,0,-b-.012),(a+.012,.02,-b),0),((-a-.012,0,b),(a+.012,.02,b+.012),0),((-a-.012,0,-b),(-a,.02,b),2),((a,0,-b),(a+.012,.02,b),2))]
        for i in range(8): X0=-a+2*a*i/7; flat('stucco',(X0-.0012,.0126,b-.012),E1,(0,0,-1),.0024,2*b-.024,(0,0),(.16,.08,.05),dens=.3) if 0<i<7 else None
        flat('stucco',(-a+.01,.0127,-.042),E1,(0,0,-1),2*a-.02,.0024,(0,0),(.45,.12,.07),dens=.3)
        for i,(lo,up) in enumerate(((0,0),(1,0),(3,1),(0,1),(4,0),(2,1),(1,1))):
            xx=-a+2*a*(i+.5)/7
            for q in range(lo): lump('marble',xx+rnd.uniform(-.004,.004),.0125,b-.028-q*.021,.0078,vary(rnd.choice(((.9,.86,.78),(.45,.4,.36),(.68,.5,.42))),.12),.009,8,.08,.3)
            if up: lump('marble',xx,.0125,-.075,.0085,vary((.4,.36,.34),.1),.009,8,.08,.3)
        for _ in range(9): lump('marble',a+.04+rnd.uniform(0,.05),0,rnd.uniform(-.06,.06),.0078,vary(rnd.choice(((.9,.86,.78),(.45,.4,.36),(.68,.5,.42))),.12),.009,8,.08,.3)
    with here(.42,.13,.5,h): # his keys
        tube('bronze',[(.036*math.cos(t),.004,.036*math.sin(t)) for t in [i/18*6.283 for i in range(18)]],.0026,(.7,.64,.58),6,.4,True)
        for a,L in ((.35,.095),(.85,.08),(1.5,.105),(2.3,.075)): key_(.034*math.cos(a),.034*math.sin(a),-a+rnd.uniform(-.15,.15),.003,L)
    with here(.5,-.13,0,h): # a lamp on a little bronze foot
        lathe('bronze',[(.05,0),(.052,.006),(.03,.014),(.012,.024),(.01,.07),(.016,.078),(.048,.086),(.05,.092),(0,.093)],(0,0,0),18,(1.15,.95,.68),dens=.6); oillamp(0,.093,0,2.7,always=True)
    lathe('bronze',[(0,0),(.026,0),(.028,.006),(.024,.012),(.025,.044),(.029,.048),(.028,.052),(.012,.052),(.01,.03),(0,.03)],(.2,h,-.17),16,(1.1,.92,.68),dens=.6); tube('straw',[(.2,h+.03,-.17),(.235,h+.14,-.2)],[.0025,.004],(1.1,.95,.6),5,.3); tube('straw',[(.2,h+.03,-.17),(.18,h+.135,-.215)],[.0025,.004],(1.,.85,.5),5,.3)
    [scroll(-.02+i*.062,h,-.19+.02*(i%2),.25,.021,1.5+rnd.uniform(-.1,.1)) for i in range(2)]; scroll(.01,h+.037,-.185,.25,.02,1.58); pot('cup',.65,h,.08,1.25,(1.1,.66,.52)); pot('jug',.63,h,-.16,.78,(1.1,.92,.78))
for w,h,d,p in each('cupboard'):
    cupboard(w,h,d,(.56,.36,.25),(1.15,.95,.7)); box('bronze',(-.03,.98,d/2+.004),(.03,1.08,d/2+.012),.003,(1.05,.88,.62),1,('-z',),dens=.5)
    with here(-.3,-.02,0,h): lathe('leather',[(.12,0),(.125,.01),(.12,.03),(.12,.25),(.124,.26),(.115,.262),(.1,.262),(.095,.2)],(0,0,0),22,(.72,.46,.34),dens=.7); [lathe('linen',[(.021,.05),(.022,.29+.02*(i%3)),(.012,.288+.02*(i%3)),(0,.29+.02*(i%3))],(.055*math.cos(i*1.05)*(i>0),0,.055*math.sin(i*1.05)*(i>0)),10,vary((1.05,.95,.78),.08),dens=.4) for i in range(7)]; lathe('leather',[(.105,.1),(0,.1)],(0,0,0),16,(.2,.13,.1),dens=.3) # box of rolls
    closed(.06,.0,.3,h,4); pot('jar',.36,h,-.03,.62,(1.05,.9,.76))
for w,h,d,p in each('chest'):
    if p['at'][0]>64+10.6: continue
    WD=(.42,.29,.22); IR=(.5,.46,.44); box('wood_fine',(-w/2+.012,.05,-d/2+.012),(w/2-.012,h-.09,d/2-.012),.008,WD,0,('-y',)); box('wood_fine',(-w/2,h-.095,-d/2),(w/2,h-.004,d/2),.014,mul(WD,1.1),0,('-y',)) # the money chest: oak under iron
    for a in (-1,1):
        for b in (-1,1): box('bronze',(a*(w/2-.05)-.045,0,b*(d/2-.05)-.045),(a*(w/2-.05)+.045,.075,b*(d/2-.05)+.045),.01,mul(IR,.8),1,('-y',),dens=.6)
        box('bronze',(min(a*w/2,a*(w/2-.05)),.07,d/2-.016),(max(a*w/2,a*(w/2-.05)),h-.1,d/2-.004),.003,IR,1,('-z',)); box('bronze',(min(a*(w/2-.016),a*(w/2-.004)),.07,-d/2+.01),(max(a*(w/2-.016),a*(w/2-.004)),.13,d/2-.01),.003,IR,2,()); tube('bronze',[(a*(w/2+.0),.36,-.075),(a*(w/2+.018),.3,-.06),(a*(w/2+.022),.285,0),(a*(w/2+.018),.3,.06),(a*(w/2+.0),.36,.075)],.0085,IR,6)
    for x in (-.24,0,.24): box('bronze',(x-.024,.07,d/2-.016),(x+.024,h-.1,d/2-.004),.003,vary(IR,.08),1,('-z',)); box('bronze',(x-.024,h-.0045,-d/2+.004),(x+.024,h,d/2-.004),.0015,vary(IR,.08),2,('-y',)); box('bronze',(x-.024,h-.09,d/2-.003),(x+.024,h-.004,d/2+.004),.002,IR,1,('-z',))
    for y in (.09,h-.125): box('bronze',(-w/2+.004,y-.022,d/2-.0145),(w/2-.004,y+.022,d/2-.001),.003,vary(IR,.08),0,('-z',))
    for x in [-.42+.06*i for i in range(15)]:
        for y in (.09,h-.125): lathe('bronze',[(0,.0095),(.006,.0075),(.0095,0)][::-1],(0,0,0),8,(.72,.6,.44),axis=lambda e,x=x,y=y:(x+e[0],y+e[2],d/2-.002+e[1]),dens=.2)
    box('bronze',(-.062,.21,d/2-.006),(.062,.345,d/2+.006),.004,(1.05,.86,.58),1,('-z',)); box('bronze',(-.018,.28,d/2+.004),(.018,h-.02,d/2+.014),.004,(.95,.78,.52),1,('-z',)); box('bronze',(-.004,.235,d/2+.0055),(.004,.262,d/2+.0068),.0005,(.05,.04,.03),1,('-z',),dens=.3) # lock, hasp, keyhole
with wall(10.45,15.12,'-x',1.82): # his cloak, hat and stick
    q=pegs(.95,4,0,(.6,.45,.35)); hung(q[1],-.005,.05,.56,1.14,'wool',(.3,.31,.36)); lathe('straw',[(.185,.0),(.19,.006),(.11,.02),(.095,.07),(.06,.1),(0,.108)],(0,0,0),24,(1.1,.95,.68),lambda t,i:1+.012*math.sin(t*3),axis=lambda e:(q[3]-.02+e[0],-.12+e[2],.045+e[1]),dens=.6); tube('leather',[(q[2],.02,.09),(q[2]-.03,-.2,.05),(q[2]+.01,-.42,.05),(q[2]+.05,-.2,.055),(q[2]+.01,.018,.09)],.007,(.6,.4,.3),5,.4)
with wall(10.45,14.68,'-x'): tube('wood_fine',[(.0,.0,.16),(.01,.7,.09),(-.005,1.3,.03)],[.012,.013,.016],(.8,.58,.42),7)
with wall(5.45+3.75,13.9,'+z',1.36): # whitened board with the month's accounts
    a,hb=.48,.62; box('wood_fine',(-a-.03,-.03,.002),(a+.03,hb+.03,.022),.006,(.58,.4,.29),0,('-z',)); flat('stucco',(-a,0,.0235),E1,E2,2*a,hb,(0,0),(1.05,1.0,.9)); ch=k.chart(Z,.05,.05,.4)
    def stroke(x,y,l,hh,sl,t): k.poly(Z,'stucco',[(x,y,.0245),(x+l,y,.0245),(x+l+sl,y+hh,.0245),(x+sl,y+hh,.0245)],[(0,0),(.02,0),(.02,.02),(0,.02)],[(ch,.01,.01),(ch,.03,.01),(ch,.03,.03),(ch,.01,.03)],t,E3)
    for c in range(3):
        x0=-a+.035+c*.315
        for r in range(11):
            y=hb-.07-r*.049; x=x0; red=r==0; T=(.62,.13,.08) if red else (.13,.09,.07); H_=.03 if red else .022
            while x<x0+(.23 if red else rnd.uniform(.1,.17)): stroke(x,y,.0034,H_,rnd.uniform(-.006,.008),T); (stroke(x,y+H_*rnd.choice((0,.5,.9)),.013,.003,0,T) if rnd.random()<.55 else None); x+=rnd.uniform(.011,.02)
            if not red: [stroke(x0+.205+i*.011,y,.0032,H_,.0,T) for i in range(rnd.randint(1,5))]
        if c: flat('stucco',(x0-.022,.02,.0243),E1,E2,.002,hb-.04,(0,0),(.62,.13,.08),dens=.3)
rug(64+6.62,33.5+14.95,64+7.42,33.5+16.4,(.5,.17,.12)); 
with at(0,0): sandals(6.75,16.2,.25,.009,(.5,.32,.24))
lit(7.3,16.95,'-z','steward',True); lit(5.45,14.35,'+x','steward',False)

# ================================================================ the stores
def pick(*F): return lambda x,y:rnd.choice(F)(x,y)
def jars_(x,y): s=rnd.uniform(.6,.74); pot('jar',x+.115,y,.02,s,rnd.choice(((1.1,.9,.75),(.95,.75,.62),(1.15,1.05,.95))),seg=14); lathe('sacking',[(.1*s,.402*s),(.114*s,.4*s),(.112*s,.425*s),(.106*s,.447*s),(0,.455*s)],(x+.115,y,.02),12,(.95,.85,.7),lambda t,i:1+(.06*math.cos(9*t) if i<2 else 0),dens=.3); return .235
def honey_(x,y): # small pots of honey, waxed cloths tied over them
    for z in (.1,-.09): s=.43; t=vary((1.12,.8,.6),.12); pot('jar',x+.07,y,z,s,t,seg=12); lathe('linen',[(.105*s,.385*s),(.128*s,.375*s),(.112*s,.42*s),(.1*s,.447*s),(0,.46*s)],(x+.07,y,z),12,vary((1.05,.85,.52),.08),lambda q,i:1+(.09*math.cos(7*q) if i<2 else 0),dens=.4); ring(x+.07,y+.405*s,z,.113*s,.0028,(.6,.42,.26),'sacking',4,12)
    return .148
def bask_(x,y):
    r=.15; basket(r,.19,x+.165,y,.01); t=rnd.choice(((.55,.3,.14),(.85,.62,.3),(.5,.55,.24),(1.1,1.0,.85))); [lump('stucco',x+.165+.1*math.sqrt(rnd.random())*math.cos(i),y+.13+rnd.uniform(0,.03),.01+.1*math.sqrt(rnd.random())*math.sin(i),.03,vary(t,.2),seg=7,rough=.07) for i in range(13)]; return .345
def coils_(x,y):
    n=rnd.randint(3,5); t=vary((.88,.72,.5),.15); [tube('sacking',[(x+.14+(.105-.006*(j%2))*math.cos(a),y+.016+j*.029,.02+(.105-.006*(j%2))*math.sin(a)) for a in [i/14*6.283 for i in range(14)]],.0155,vary(t,.07),5,.35,True) for j in range(n)]; tube('sacking',[(x+.14+.1,y+.02,.03),(x+.14+.125,y+.016+n*.015,.04),(x+.14+.1,y+n*.029+.014,.03),(x+.14+.08,y+n*.015,.02)],.007,mul(t,.8),5,.3,True); return .29
def bales_(x,y): # cloth sewn up in sacking and corded
    w_,h_,d_=rnd.uniform(.3,.36),rnd.uniform(.2,.27),.36; c=x+.02+w_/2; m,t=rnd.choice((('sacking',(1,.92,.78)),('linen',(.95,.86,.7)),('wool',(.6,.42,.32)),('wool',(.45,.5,.44)))); box(m,(c-w_/2,y,-d_/2),(c+w_/2,y+h_,d_/2),.045,vary(t,.08),0,(),dens=.7)
    e=.004; [box('sacking',(c+q*w_-.007,y-.0+.001,-d_/2-e),(c+q*w_+.007,y+h_+e,d_/2+e),.003,(.7,.52,.33),1,('-y',),dens=.3) for q in (-.24,.24)]; box('sacking',(c-w_/2-e,y+h_*.5-.007,-d_/2-e),(c+w_/2+e,y+h_*.5+.007,d_/2+e),.003,(.7,.52,.33),0,('-y',),dens=.3); return w_+.05
def lampsrow_(x,y): [oill(x+.08+.115*(i%2),y+.043*(i//4),.1-.13*((i//2)%2),rnd.uniform(1.2,1.9)) for i in range(8)]; return .25
def oill(x,y,z,rot): # an unlit spare lamp
    with here(x,z,rot,y): lathe('terracotta',[(.034,0),(.05,.013),(.052,.028),(.04,.042),(.03,.04),(.012,.033),(0,.03)],(0,0,0),12,vary((1.05,.8,.64),.1),lambda t,i:1+.62*max(0,math.cos(t))**14,dens=.4)
for w,h,d,p in each('shelf'):
    if w<3: continue
    Y=shelf(w,h,d,4,(.52,.42,.34)); stock(w,h,Y,[pick(jars_,bales_,jars_),pick(bales_,coils_,bask_),pick(honey_,honey_,jars_,small_,lampsrow_),pick(bask_,honey_,small_,coils_)])
    for x,r,hh in ((-2.3,.21,.3),(-1.82,.2,.22),(1.5,.22,.26)): basket(r,hh,x,h,0)
    bales_(-1.45,h); bales_(-1.05,h); jars_(-.4,h); jars_(-.12,h); coils_(.25,h); bales_(.72,h); jars_(1.9,h); jars_(2.2,h)
for w,h,d,p in each('sacks'):
    with here(0,0,math.pi): # mouths towards the room
        sack(.44,.74,-.19,0,-.27); sack(.42,.69,.2,0,-.3,(.95,.86,.72)); opensack(.42,.5,.19,0,.22,('stucco',(1.0,.78,.42))); opensack(.4,.44,-.2,0,.25,('stucco',(.62,.4,.24)),(.92,.82,.68)); [lump('stucco',.19+rnd.uniform(-.13,.13),.47,.22+rnd.uniform(-.13,.13),.012,vary((1.05,.82,.45),.2),seg=5,dens=.2) for _ in range(40)]; [lump('stucco',-.2+rnd.uniform(-.12,.12),.41,.25+rnd.uniform(-.12,.12),.014,vary((.66,.42,.25),.25),seg=5,dens=.2) for _ in range(40)]
        tube('wood_fine',[(.16,.45,.2),(.33,.62,.32)],[.012,.014],PINE,6); lathe('wood_fine',[(0,0),(.035,.01),(.045,.04),(.04,.04),(0,.012)],(.14,.455,.18),10,PINE,dens=.4)
for w,h,d,p in each('amphorae'):
    for i in range(5): amph(-w/2+.18+i*.31,0,.12,.97,.16,math.pi/2,14,marks=i%2==1,dust=.3)
    for i in range(4): amph(-w/2+.33+i*.31,0,-.13,.96,.14,math.pi/2,12,dust=.5)
    rack(w,d,(.3,.62))
for w,h,d,p in each('chest'):
    if not 64+10.6<p['at'][0]<64+17: continue
    chest(w,h,d,(.5,.36,.27)); basket(.17,.15,-.27,h,.0); [onion(-.27+.09*math.cos(i*2.4)*(i>0),h+.1+.012*(i%3),.09*math.sin(i*2.4)*(i>0),.034) for i in range(7)]
    with here(.16,0,.2): folded(.4,.3,3,h,((1.0,.93,.8),(.75,.6,.45)),('linen','sacking'))
with at(0,16.2): # a pole under the beams with hams, garlic and herbs
    tube('wood_fine',[(10.92,2.7,0),(12.4,2.685,0),(13.95,2.7,0)],.019,(.72,.55,.42),7,.6); [rope((x,3.0,0),(x,2.69,0),.007,seg=1) for x in (11.4,13.4)]
    for x,f in ((11.12,'ham'),(11.42,'herb'),(11.7,'garlic'),(11.95,'ham'),(12.22,'garlic'),(12.45,'herb'),(12.72,'ham'),(12.98,'herb'),(13.2,'garlic'),(13.55,'ham'),(13.8,'herb')):
        with here(x,0,rnd.uniform(-.6,.6)):
            rope((0,2.7,0),(0,2.58,0),.005,seg=1)
            if f=='ham': ham(0,2.46,0,rnd.uniform(.38,.46),rnd.uniform(.095,.115))
            elif f=='garlic': garlic(0,2.6,0,.5)
            else: herbs(0,2.55,0,.38,.075,rnd.choice(((.5,.6,.3),(.62,.62,.4),(.55,.45,.35))))
with wall(10.9,15.05,'+x',1.95): # steelyard, coils, a sieve on the west wall
    q=pegs(1.1,4); coil(q[0],0,.13,5); rope((q[2],.02,.09),(q[2],-.16,.09),.004,seg=1); tube('bronze',[(q[2]-.14,-.165,.09),(q[2]-.02,-.16,.09),(q[2]+.38,-.145,.09)],[.013,.013,.008],(.9,.78,.6),6,.5)
    lathe('bronze',[(0,0),(.022,.012),(.03,.04),(.024,.068),(.01,.08),(0,.082)],(q[2]+.2,-.27,.09),12,(.7,.66,.62),dens=.4); rope((q[2]+.2,-.19,.09),(q[2]+.2,-.152,.09),.003,seg=1); [rope((q[2]-.13,-.17,.09),(q[2]-.13+.085*math.cos(a),-.5,.09+.07*math.sin(a)),.0022,seg=2) for a in (.5,2.6,4.7)]; lathe('bronze',[(0,.0),(.07,.008),(.1,.028),(.104,.03),(.095,.027),(.06,.013),(0,.006)],(q[2]-.13,-.53,.1),18,(1.1,.92,.66),dens=.5)
broom(16.4,14.72,'-x',.15,1.3)
lit(13.72,16.95,'-z','stores',True); hanging_lamp(64+14.7,2.25,33.5+15.45,2.98,True)

# ================================================================ the weaving room
def loom(w,h,d,pat,F,seed,hang):
    """An upright loom leaning on the wall: cloth grows down from the beam, the warp is kept taut by clay weights."""
    zb,zt=d/2-.075,-d/2+.05; LZ=lambda y:zb+(zt-zb)*y/h; lean=lambda e:(e[0],e[1],e[2]+LZ(e[1])); U=w/2-.06; T=vary((.6,.45,.34),.08); cw=1.44; yb=h-.085; zr=LZ(yb)+.085; SH=.6
    for s in (-1,1):
        box('wood_beam',(s*U-.045,0,-.035),(s*U+.045,h-.02,.035),.012,vary(T,.08),1,('-y',),turn=lean); box('wood_beam',(s*U-.04,yb-.1,.03),(s*U+.04,yb-.045,.15),.01,T,2,('-z',),turn=lean); box('wood_beam',(s*U-.04,yb-.06,.125),(s*U+.04,yb+.01,.15),.008,T,1,(),turn=lean) # cradles for the beam
        tube('wood_fine',[(s*U,.99,LZ(.99)+.02),(s*U,1.0,LZ(1.)+.2)],[.016,.013],(.75,.55,.4),6); tube('wood_fine',[(s*U,1.0,LZ(1.)+.19),(s*U,1.05,LZ(1.)+.215)],.012,(.75,.55,.4),6)
    tube('wood_beam',[(-w/2+.005,yb,zr),(0,yb-.004,zr),(w/2-.005,yb,zr)],.041,T,12,.7); tube('wood_fine',[(-U-.05,SH,LZ(SH)+.055),(0,SH-.003,LZ(SH)+.055),(U+.05,SH,LZ(SH)+.055)],.019,vary(T,.1),8,.6); [ring_t(s*U,SH,LZ(SH)+.02) for s in (-1,1)]
    tube('wood_fine',[(-U-.04,1.018,LZ(1.)+.17),(U+.04,1.018,LZ(1.)+.17)],.0125,(.85,.62,.44),7,.6) # heddle rod
    # cloth wound on the beam, then hanging to the edge where the weaving has got to
    R=.064; NX,NY=60,max(8,round((yb-F)/.0225)); WZ=lambda y:zr+R+(LZ(SH)+.08-zr-R)*(yb-y)/(yb-SH); ED=lambda y:cw/2+.006*math.sin(y*23+seed)+.004*math.sin(y*61)
    lathe('wool',[(.04,-cw/2),(R,-cw/2+.002),(R,cw/2-.002),(.04,cw/2)],(0,0,0),18,pat(0,0),axis=lambda e:(e[1],yb+e[2],zr+e[0]),dens=.7)
    def P(i,j): y=yb-(yb-F)*j/NY; return ((-1+2*i/NX)*ED(y),y-(.004*math.sin(i*.9+seed) if j==NY else 0),WZ(y)+.0035*math.sin(i*.31+y*7)*min(1,i/8,(NX-i)/8,j/5,(NY-j)/5))
    web('wool',P,NX,NY,lambda i,j:vary(pat(i,j),.07),cw,yb-F,E3); web('wool',lambda i,j:V(P(i*15,j),(0,0,-.0006-.012*(0<i<4 and 0<j<NY))),4,NY,lambda i,j:(.5,.4,.32),cw,yb-F,(0,0,-1),dens=.3)
    ch=[k.chart(Z,cw+.2,1.6,.3) for _ in range(3)]; YR=(1.02,.93,.78)
    def thread(pts,wd,t,row=0): # a flat strip of yarn, one face to the room and one to the wall
        l,r=pts[0][0]+cw/2+.092,pts[0][0]+cw/2+.108
        for (x0,y0,z0),(x1,y1,z1) in zip(pts,pts[1:]):
            for o,g,q,c in ((0,1,1,ch[row]),(-.0004,-1,.7,ch[2])): k.poly(Z,'wool',[(x0-wd,y0,z0+o),(x0+wd,y0,z0+o),(x1+wd,y1,z1+o),(x1-wd,y1,z1+o)],[(x0*3,y0*3),(x0*3+.01,y0*3),(x1*3+.01,y1*3),(x1*3,y1*3)],[(c,l,y0),(c,r,y0),(c,r,y1),(c,l,y1)],mul(t,q),(0,.02*(z0-z1)*g,g))
    NG=13; TPG=7; zf,zk=LZ(SH)+.082,WZ(F)-.012; ph=lambda g:.0+.02*math.sin(g*1.9+seed)
    for g in range(NG):
        gx=-cw/2+cw*(g+.5)/NG; yf,yk=.335+ph(g),.29+ph(g+5)
        for i in range(TPG):
            x=gx+cw/NG*((i+.5)/TPG-.5); t=vary(YR,.1); a=(i/(TPG-1)-.5)*.016; thread([(x,F,WZ(F)+.0005),(x,SH,zf),(gx+a,yf,zf+.006)],.0022,t); xk=x+cw/NG/TPG/2; thread([(xk,F,WZ(F)-.004),(xk+(gx+a-xk)*.25,SH-.02,zk+.0),(gx+.03+a,yk,zk)],.0022,mul(t,.8),1)
            if i%2==0: thread([(xk,1.012,LZ(1.)+.162),(xk,.985,zk+.004)],.0014,(.9,.8,.6))
        for xg,yg,zg in ((gx,yf,zf+.006),(gx+.03,yk,zk)): weight(xg,yg,zg,rnd.uniform(-.25,.25))
    slab('wood_fine',[(-.34,-.014),(.2,-.017),(.27,0),(.2,.017),(-.34,.014),(-.42,.01),(-.42,-.01)],(rnd.uniform(-.15,.15),F-.035,WZ(F-.035)+.004),(1,.03,0),(-.03,1,0),.007,(.88,.62,.42),.002,dens=.6) # the beater laid against the threads
    for x,l,t in hang: y0=F-.0; thread([(x,y0,WZ(y0)+.012),(x+.008,y0-l,WZ(y0)+.03)],.0014,t); bobbin(x+.008,y0-l,WZ(y0)+.03,t)
def ring_t(x,y,z): [tube('sacking',[(x+.05*math.cos(a),y+.012*(q-.5)+.028*math.sin(a),z+.045*math.sin(a+.6)) for a in [i/10*6.283 for i in range(10)]],.006,(.85,.7,.48),5,.3,True) for q in (0,1,2)]
def weight(x,y,z,r): # a pierced clay weight, tied on
    t=vary(rnd.choice(((1.05,.8,.62),(.9,.64,.5),(1.1,.95,.8))),.12); c,s=math.cos(r),math.sin(r); slab('terracotta',[(-.03,-.095),(.03,-.095),(.019,-.012),(.011,0),(-.011,0),(-.019,-.012)],(x-c*0+s*.018,y+.012,z-c*.018),(c,0,s),E2,.036,t,.006,dens=.4); box('stucco',(x-.004,y-.012,z+.0165),(x+.004,y-.004,z+.0195),.001,(.12,.07,.05),0,('-z',),dens=.2)
def bobbin(x,y,z,t): tube('wood_fine',[(x,y+.01,z),(x,y-.13,z)],.0035,(.9,.66,.46),5,.3); lathe('wool',[(.004,-.115),(.014,-.105),(.017,-.07),(.013,-.03),(.004,-.018)],(x,y,z),10,t,lambda a,i:1+.05*math.sin(9*a+i*2),dens=.4)
for i,(w,h,d,p) in enumerate(each('loom')): loom(w,h,d,*((patA,1.2,.4,((-.35,.17,MADDER),(.18,.23,TEAL),(.4,.15,WELD))) if i==0 else (patB,1.32,2.1,((.05,.2,TEAL),(-.45,.26,(.5,.38,.29))))))

def hank(x,y,z,t,L=.3,r=.05): # a skein of wool twisted on itself: two plies wound round each other, lying front to back
    a=rnd.uniform(0,6.28); m,sg=11,16; t=vary(t,.12); E=lambda u:max(0,1-abs(u)**4)**.5; su,sv=SCALE['wool']; ch=k.chart(Z,L*1.1,6.28*r,.45)
    def P(i,j): u=-1+2*i/m; b=j/sg*6.283185; q=r*(.16+.86*E(u))*(.52+.5*abs(math.cos(b))**.75); w=a+u*2.1; return (x+q*math.cos(b+w),y+r*.94+q*math.sin(b+w),z+u*L*.5)
    for i in range(m):
        for j in range(sg):
            e=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; p=[P(*c) for c in e]; n=X(S(V(p[2],p[3]),V(p[0],p[1])),S(V(p[1],p[2]),V(p[0],p[3]))) # pointing out of the ply by how the net runs, not by guesswork
            k.poly(Z,'wool',p,[(c[0]/m*L/su,c[1]/sg*6.28*r/sv) for c in e],[(ch,c[0]/m*L*1.1,c[1]/sg*6.28*r) for c in e],mul(t,(.72,.86)[i] if i<2 else (.86,.72)[i-m+2] if i>m-3 else 1),n,True,True)
    for i,q in ((0,-1),(m,1)): p=[P(i,j) for j in range(sg)]; k.poly(Z,'wool',p,[(c[0]/su,c[1]/sv) for c in p],[(ch,.01,.01+.001*j) for j in range(sg)],mul(t,.62),(0,0,q),True,True)
def ball(x,y,z,r,t): # yarn wound slantwise into a ball
    t=vary(t,.1); a=rnd.uniform(0,6); g=rnd.uniform(-.6,.6); m=9; c,q=math.cos(g),math.sin(g)
    lathe('wool',[(r*math.sin(math.pi*i/m),-r*.96*math.cos(math.pi*i/m)) for i in range(m+1)],(0,0,0),20,t,lambda b,i:1+.05*math.cos(5*b+i*1.0+a),axis=lambda e:(x+e[0]*c-e[1]*q,y+r*.97+e[0]*q+e[1]*c,z+e[2]),tints=[mul(t,1+.1*math.sin(i*2.3+a)) for i in range(m+1)],dens=.5)
def fleece(x,y,z,r,t): # combed wool, in soft tufts
    for i in range(8): lump('wool',x+r*.56*math.cos(i*2.4)*(i>0),y+r*.13*(i%3)+(r*.16 if i==0 else 0),z+r*.56*math.sin(i*2.4)*(i>0),r*rnd.uniform(.46,.6),vary(t,.07),r*.7,12,.07,.35)
def skein(x,y,z,L,t,n=4): # hanging open from a peg
    t=vary(t,.08)
    for j in range(n): w_=.026+.011*j; q=rnd.uniform(-.008,.008); tube('wool',[(x+w_*math.sin(a)*(1.1 if math.cos(a)<0 else .75)+q,y+.012-L/2+(L/2+.004*j)*math.cos(a)+(.0 if math.cos(a)>0 else -.012*j),z+.008*(j%3)+.012*math.sin(a*2+j)) for a in [i/14*6.283 for i in range(14)]],.0115,vary(t,.09),6,.35,True)
def spindle(x,y,z,rot,t):
    with here(x,z,rot,y): A=lambda e:(e[1],.014+e[2],e[0]); tube('wood_fine',[(-.13,.012,0),(.0,.014,0),(.13,.012,0)],[.0025,.0045,.003],(.9,.68,.48),6,.4); lathe('terracotta',[(.0,-.112),(.018,-.112),(.02,-.104),(.012,-.095),(0,-.095)],(0,0,0),12,(.85,.6,.48),axis=A,dens=.4); lathe('wool',[(.004,-.09),(.021,-.075),(.02,-.03),(.009,.04),(.004,.07)],(0,0,0),12,vary(t,.1),lambda a,i:1+.05*math.sin(8*a+i*3),axis=A,dens=.5)
for w,h,d,p in each('shelf'):
    if w>3: continue
    Y=shelf(w,h,d,4,(.6,.47,.36)); GR=((WOOL_,(.82,.72,.56)),(MADDER,(.75,.32,.22),MADDER),(WELD,(.95,.78,.42)),(TEAL,(.36,.56,.5),(.42,.32,.25)))
    for y,g in zip(Y,GR):
        n=9; X0=-w/2+.125; st=(w-.25)/(n-1)
        for i in range(n): hank(X0+i*st,y,.02+rnd.uniform(-.02,.03),g[min(len(g)-1,int(i/n*len(g)))],rnd.uniform(.33,.38),st*.455)
        for i in range(n-1):
            if rnd.random()<.86: hank(X0+(i+.5)*st,y+st*.76,.02+rnd.uniform(-.02,.03),g[min(len(g)-1,int(i/n*len(g)))],rnd.uniform(.32,.37),st*.455)
    basket(.2,.2,-.55,h,0); [ball(-.55+.095*math.cos(i*2.1),h+.11+.03*(i%2),.095*math.sin(i*2.1),.055,DYES[(i*2)%9]) for i in range(5)]; ball(-.55,h+.17,0,.055,MADDER)
    with here(.05,0,.05): folded(.42,.32,4,h,(MADDER,WOOL_,TEAL,(.85,.7,.5)),('wool',))
    basket(.18,.24,.58,h,0); fleece(.58,h+.17,0,.12,WOOL_)
for w,h,d,p in each('worktable'):
    trestle(w,h,d,(.6,.46,.35))
    with here(-.62,-.06,.06): folded(.44,.34,5,h,(WOOL_,MADDER,(.95,.84,.62),TEAL),('wool','wool','linen'),.052)
    with here(-.14,-.09,-.08): folded(.4,.32,3,h,((1.05,1.,.9),(.95,.84,.62)),('linen','wool'),.05)
    with here(-.1,.17,.35,h): # shears: two blades sprung from one strip of iron
        for s in (-1,1): slab('bronze',[(0,-.002),(.05,-.012),(.155,-.0),(.05,.013),(0,.011)] if s>0 else [(0,.002),(0,-.011),(.05,-.013),(.155,.0),(.05,.012)],(.0,.003+.003*(s>0),-s*.013),E1,(0,0,-1),.0022,(.78,.77,.78),.0006,dens=.5)
        tube('bronze',[(.004,.006,.017),(-.06,.007,.024),(-.1,.007,.03),(-.128,.007,.018),(-.135,.007,.0),(-.128,.007,-.018),(-.1,.007,-.03),(-.06,.007,-.024),(.004,.006,-.017)],.0045,(.55,.53,.52),5,.5)
    spindle(.32,h,.17,.3,MADDER); spindle(.4,h,.08,-.25,WOOL_); [ball(x,h,z,.045,t) for x,z,t in ((.24,-.12,WELD),(.35,-.17,TEAL),(.13,.03,MADDER))]
    with here(.62,.1,-.2,h): box('wood_fine',(-.075,0,-.012),(.075,.012,.03),.003,(.95,.7,.48),0); [box('wood_fine',(-.07+i*.0117,.002,.028),(-.0645+i*.0117,.009,.085),.0008,(.95,.7,.48),2,('-z',),dens=.2) for i in range(12)] # weaving comb
    with here(.7,-.14,0,h): lathe('terracotta',[(.055,0),(.058,.008),(.03,.02),(.022,.07),(.03,.085),(.06,.095),(.062,.102),(0,.102)],(0,0,0),18,(1.05,.85,.7),dens=.6); oillamp(0,.102,0,2.4,always=True)
for w,h,d,p in each('baskets'):
    basket(.22,.34,-.17,0,-.09); fleece(-.17,.27,-.09,.172,WOOL_); basket(.18,.27,.21,0,-.13); fleece(.21,.205,-.13,.14,(.82,.72,.56)); basket(.17,.2,.12,0,.18); [ball(.12+.085*math.cos(i*2.1)*(i>0),.1+.03*(i%2)+.05*(i==0),.18+.085*math.sin(i*2.1)*(i>0),.055,DYES[(i*4+1)%9]) for i in range(5)]; spindle(-.21,.34,.07,.9,WELD); fleece(-.24,.0,.24,.07,WOOL_)
with wall(20.35,13.9,'+z',1.95): # dyed skeins hung to dry
    q=pegs(1.9,8,0,(.6,.46,.35)); [skein(x,.0,.075,rnd.uniform(.5,.62),t) for x,t in zip(q,(MADDER,MADDER,(.75,.32,.22),WELD,WELD,TEAL,(.36,.56,.5),WOOL_))]
def rail(L,cloths): # finished lengths thrown over a rod; pen on the wall at the rod's height
    tube('wood_fine',[(-L/2,0,.085),(0,-.003,.085),(L/2,0,.085)],.014,(.75,.56,.41),7,.6); [box('wood_fine',(s*(L/2-.06)-.014,-.02,0),(s*(L/2-.06)+.014,.0,.1),.004,WALNUT,2) for s in (-1,1)]
    for c,w_,l,pt,sd in cloths:
        n,m=round(w_/.034),round(l/.031)
        def P(i,j,c=c,w_=w_,l=l,sd=sd,n=n,m=m): # up from behind the rod, over it, and down in front
            v=j/m*(l+.05); a=math.pi*clamp(v/.05); f=.011*math.sin(i*.42+sd)*clamp((v-.05)/.5)+.004*math.sin(i*1.1+sd*2)*clamp((v-.05)/.3); return (c-w_/2+w_*i/n+.006*math.sin(v*5+sd),.018*math.sin(a) if v<=.05 else -(v-.05),.085-.018*math.cos(a)+f)
        web('wool',P,n,m,lambda i,j,m=m,pt=pt:vary(pt(i,j if j<m*.4 or j>m*.72 else 6) if pt is patC else pt(i,j),.05),w_,l,(0,.3,1)); RW=sorted({3,round(m*.25),round(m*.5),min(m-1,round(m*.55/(l+.05))),round(m*.8),m}); web('wool',lambda i,j,n=n,RW=RW,P=P:V(P(i,RW[j]),(0,0,-.0008-.004*(0<i<n and 0<j<len(RW)-1))),n,len(RW)-1,lambda i,j:(.5,.42,.34),w_,l,(0,0,-1),dens=.3)
with wall(26.9,16.0,'-x',2.02): rail(1.6,((-.4,.62,1.15,patC,.3),(.35,.66,.95,patD,1.4)))
with at(23.35,16.72): # spare weights in a heap
    for i in range(9): x,z=.085*(i%4)-.12+(.04 if i>7 else 0),-.03*(i//4); slab('terracotta',[(-.03,-.04),(.03,-.04),(.018,.04),(-.018,.04)],(x,.0+.037*(i//8),z-.05*(i//4)+rnd.uniform(-.01,.01)),N((1,0,rnd.uniform(-.5,.5))),(0,0,-1),.034,vary((1.0,.75,.6),.15),.006,dens=.4)
for _ in range(26): x,z=rnd.choice(((22.6,15.95),(20.5,15.8),(25.4,15.2),(19.6,15.2))); lump('wool',64+x+rnd.gauss(0,.35),.0,33.5+z+rnd.gauss(0,.2),rnd.uniform(.007,.016),vary(rnd.choice(DYES),.1),.008,5,dens=.15)
lit(22.6,16.95,'-z','weaving',True); lit(23.6,13.9,'+z','weaving',True); lit(26.9,14.9,'-x','weaving',False); lit(18.8,16.2,'+x','weaving',False)
finish()
