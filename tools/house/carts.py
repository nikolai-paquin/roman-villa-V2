"""The ox cart and the picking baskets. Everything is drawn round the pen: x forward, y up, z to the right, the origin on the ground midway between the wheels."""
from farm import *
import farm
WD=(.76,.64,.51); OLD=(.62,.57,.51); RUST=(.44,.36,.31); MUD=(.92,.8,.64)

def wheel(tint=WD,mud=.5,seed=0,R=.6):
    """Three planks pegged edge to edge, held by battens, shod with an iron tyre; the axle runs along z and the outer face looks towards +z."""
    r_=random.Random(seed); T=.036; r0=R-.022; su,sv=SCALE['oldwood']; X_=[-r0,-.205,.2,r0]; seg=44; cir=lambda x:math.sqrt(max(0,r0*r0-x*x))
    field=lambda x,y,s:fbm(x+s*4+seed*3,y,.13,5)-.7+mud*.5*clamp((math.hypot(x,y)/R-.42)/.5)+.1*clamp(-y)
    for k_ in range(3):
        a,b=X_[k_]+(.004 if k_ else 0),X_[k_+1]-(.004 if k_<2 else 0); t=vary(tint,.12); lift=r_.uniform(-.004,.004); u0,v0=r_.random(),r_.random(); xs=[a+(b-a)*(.5-.5*math.cos(math.pi*i/6)) if k_!=1 else a+(b-a)*i/5 for i in range(7 if k_!=1 else 6)]; n=12
        for s in (1,-1):
            ch=lib.k.chart(Z,b-a,2*r0,.8); z=s*T+lift; P=lambda i,j:(xs[i],cir(xs[i])*(-1+2*j/n),z)
            col=lambda p:mix(mul(t,.82+.36*noise(p[0]*9,p[1]*1.5,1,seed+k_)),(.62,.5,.38),.65*clamp(1.6*fbm(p[0],p[1],.3,seed+7)+mud*clamp((math.hypot(p[0],p[1])-.25)/.35)-.75))
            for i in range(len(xs)-1):
                for j in range(n): q=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]; poly('oldwood',q,[(u0+p[1]/su,v0+p[0]/sv) for p in q],[(ch,p[0]-a,p[1]+r0) for p in q],[col(p) for p in q],(0,0,s),False)
        for x in (a,b):
            if abs(x)<r0-.01: c=cir(x); poly('oldwood',[(x,-c,-T),(x,c,-T),(x,c,T),(x,-c,T)],[(0,0),(2*c/su,0),(2*c/su,.04),(0,.04)],[(lib.k.chart(Z,.05,.05,.2),0,0)]*4,mul(t,.3),(1 if x==b else -1,0,0))
    tz=T+.004; lathe('bronze',[(r0-.012,-tz),(R-.004,-tz),(R,-tz+.006),(R,tz-.006),(R-.004,tz),(r0-.012,tz)],(0,0,0),seg,RUST,lambda t,i:1+.0025*math.sin(5*t+i),axis=lambda p:(p[0],p[2],p[1]),dens=.5,tints=[vary(RUST,.1),mul(RUST,1.1),mix(RUST,MUD,.45),mul(RUST,1.1),vary(RUST,.1)])
    for i in range(8): t=i*.785+.3; nail((R*math.cos(t),R*math.sin(t),.004),(math.cos(t),math.sin(t),0),.011,mul(RUST,.8))
    for i in range(4): # the lozenge of battens on the outer face
        a,b=[(.405*math.cos(q),.405*math.sin(q),T+.012) for q in (i*1.5708+.12,(i+1)*1.5708+.12)]; d=S(b,a); p,q=V(a,K(d,-.012)),V(b,K(d,-.05)); timber(p,q,.055,.034,vary(tint,.12),c=.007,up=E3,segs=2,crook=.003); [nail(V(V(a,K(d,f)),(0,0,.017)),E3,.008,RUST) for f in (.08,.36,.64,.87)]
    for x in (-.26,.26): timber((x-.3 if x<0 else x-.42,-x*.9,-T-.012),(x+.42 if x<0 else x+.3,-x*.9,-T-.012),.07,.034,vary(tint,.12),c=.007,up=E3,segs=2,crook=.003)
    hub=lambda s,prof,**o:lathe(prof[0],prof[1],(0,0,0),18,prof[2],axis=lambda p:(p[0],p[2],s*p[1]),dens=.6,**o)
    hub(1,('oldwood',[(.118,T),(.122,T+.02),(.112,T+.06),(.092,T+.095),(.088,T+.108),(.043,T+.108),(.041,T+.03)],mul(tint,.92)),rfun=lambda t,i:1+.012*math.sin(4*t+i)); hub(-1,('oldwood',[(.1,T),(.098,T+.03),(.08,T+.036),(.043,T+.036)],mul(tint,.8)))
    for y0,y1,q in ((.004,.026,.124),(.08,.104,.0985)): hub(1,('bronze',[(q-.012,T+y0-.002),(q+.003,T+y0),(q+.001 if y0<.05 else q-.003,T+y1),(q-.014,T+y1+.002)],RUST))
    # dried mud, thick towards the rim
    for s in (1,-1):
        nr,nt=6,54; ch=lib.k.chart(Z,1.2,1.2,.4); f=lambda a,y:field(y*math.cos(a),y*math.sin(a),s)
        for i in range(nr):
            for j in range(nt):
                y0,y1=.32+.0383*i,.32+.0383*(i+1); a0,a1=j/nt*6.283185,(j+1)/nt*6.283185; A=cut([(a0,y0),(a1,y0),(a1,y1),(a0,y1)],f)[0]
                if len(A)<3: continue
                pts=[(y*math.cos(a),y*math.sin(a),s*(T+.0035+.07*clamp(f(a,y),0,.25)*(.6+.8*noise(a*9,y*30,1,5)))) for a,y in A]; poly('mud',pts,[(p[0]*.9,p[1]*.9) for p in pts],[(ch,p[0]+.6,p[1]+.6) for p in pts],[mul(MUD,.75+.5*noise(p[0],p[1],.07,3)) for p in pts],(0,0,s))

def body(L=1.15,P=3.55,PY=1.15,side=.48,front=True,tint=WD,must=True,seed=0,sides=True,rows=13):
    """All of the cart but its wheels. Bed floor .92 high, open behind; the pole reaches P forward and is PY high there."""
    zb=.655; F=.92; v=lambda q=.12:vary(tint,q)
    for s in (-1,1): loft('oldwood',[(-L-.15,.872,s*zb),(-L*.5,.865,s*(zb+.004)),(0,.868,s*zb),(L*.5,.866,s*(zb-.003)),(L+.15,.876,s*zb)],[.085,.1,.1,.1,.08],[.095,.12,.122,.12,.09],v(),.02)
    for x in (-L+.07,-L*.34,L*.34,L-.07): timber((x,.848,-.755),(x,.848,.755),.085,.068,v(),c=.012,segs=2,crook=.004); [timber((x+.0,.80,s*.727),(x,.905,s*.727),.022,.022,v(),c=.004,up=E3,segs=1,crook=.002) for s in (-1,1)]
    boards(-L-.03,L+.035,-.6,.6,6,lambda a,b,t:(a,F-.036+t,b),.036,.011,tint,uneven=.05,nails=(-L+.07,-L*.34,L*.34,L-.07))
    # must that ran from the baskets, straw and crumbs of earth on the floor
    ch=lib.k.chart(Z,2*L,1.2,.6)
    if must:
        r=random.Random(seed+5)
        for i in range(8):
            x,z,a=r.uniform(-L+.3,L-.3),r.uniform(-.42,.42),r.uniform(.08,.2); m=11; f=[r.uniform(.6,1.15) for _ in range(m)]; Q=[(x+a*1.7*f[j]*math.cos(j/m*6.283),F+.0035,z+a*.62*f[j]*math.sin(j/m*6.283)) for j in range(m)]; c=(x,F+.004,z)
            for j in range(m): q=[c,Q[j],Q[(j+1)%m]]; poly('oldwood',q,[(p[0]/1.7,p[2]/1.7) for p in q],[(ch,p[0]+L,p[2]+.6) for p in q],[(.3,.11,.15),(.5,.3,.27),(.5,.3,.27)],E2)
        grs=[(r.uniform(-L+.1,L-.1),F,r.uniform(-.56,.56)) for _ in range(9)]
        for x,y,z in grs: lathe('stucco',[(0,0),(.0115,.006),(.0105,.016),(0,.021)],(x,y,z),5,(.2,.08,.15),dens=.1)
    blades([(rnd.uniform(-L+.1,L-.1),F+.002,rnd.uniform(-.55,.55)) for _ in range(26)],(.06,.18),.004,tilt=.05)
    # bolster, axle tree, linch pins
    timber((0,.735,-.63),(0,.735,.63),.17,.16,v(),c=.02,segs=2); timber((0,.618,-.66),(0,.618,.66),.13,.1,v(),c=.02,segs=1)
    for s in (-1,1):
        lathe('wood_fine',[(.055,.6),(.047,.7),(.04,.82),(.038,1.035),(.03,1.045),(0,1.047)],(0,0,0),12,mul(tint,.62),axis=lambda p,s=s:(p[0],.6+p[2],s*p[1]),dens=.4)
        timber((.004,.515,s*1.016),(-.004,.69,s*1.016),.02,.012,RUST,'bronze',.003,up=E1,segs=1,crook=.001); lash((0,.68,s*.5),E1,E2,.18,.24,4,.009,along=E3)
        timber((.17,.72,s*.655),(.0,.815,s*.655),.05,.05,v(),c=.01,segs=1); timber((-.17,.72,s*.655),(0,.815,s*.655),.05,.05,v(),c=.01,segs=1)
    # the pole
    C=[(-.62,.772,0),(0,.775,.004),(L-.05,.782,0),(L+.33,.81,-.004),(L+.8,.9 if P>2.6 else .8,.004),(P-1.0,PY-.085,.01),(P-.4,PY-.02,.004),(P,PY,0),(P+.23,PY+.012,-.004)]; C=[c for i,c in enumerate(C) if i<4 or c[0]>C[3][0]+.05]
    if P<2.6: C=C[:4]+[(P-.45,PY-.03,.005),(P,PY,0),(P+.12,PY+.004,0)]
    n=len(C); loft('oldwood',C,[.1,.115,.12,.115]+[.115-.05*(i-3)/(n-4) for i in range(4,n)],[.09,.1,.105,.105]+[.105-.045*(i-3)/(n-4) for i in range(4,n)],v(.08),.02,rough=.003)
    on_=lambda x:next(V(a,K(S(b,a),(x-a[0])/(b[0]-a[0]))) for a,b in zip(C,C[1:]) if a[0]<=x<=b[0]+1e-6)
    for s in (-1,1): a,b=on_(L-.02),on_(L+.36); timber(V(a,(0,.01,s*.062)),V(b,(0,0,s*.06)),.007,.036,RUST,'bronze',.002,segs=1,crook=.001); [nail(V(on_(x),(0,.005,s*.066)),(0,0,s),.009,mul(RUST,.8)) for x in (L+.05,L+.19,L+.32)]
    lash(on_(L+.02),E3,E2,.13,.12,4,.009,along=E1)
    if P>2.6:
        q=V(on_(L+.75),(0,.052,0)); tube('bronze',[V(q,(-.1,-.002,0)),V(q,(-.03,0,0))]+[V(q,(.005-.032*math.cos(t),.004+.045*math.sin(t),0)) for t in (.25,.7,1.2,1.7,2.2,2.7)]+[V(q,(.05,.0,0)),V(q,(.11,-.003,0))],.0085,RUST,6) # hook for the drag rope
        q=on_(L+1.05); tube('bronze',[V(q,(.035*math.cos(t),-.085+.035*math.sin(t),.0)) for t in [i*.785 for i in range(8)]],.006,RUST,5,closed=True)
        tube('wood_fine',[V(on_(L+1.0),(0,-.06,.02)),V(on_(L+.55),(0,-.085,.015)),V(on_(L+.12),(0,-.085,.0))],.018,v(),6); lash(V(on_(L+.95),(0,-.03,.01)),E3,E2,.1,.14,2,.006,along=E1); lash(V(on_(L+.22),(0,-.035,0)),E3,E2,.12,.16,2,.006,along=E1) # the prop that holds the pole up when the oxen are out
        for x in (P-.09,P+.1): q=on_(x); tube('wood_fine',[V(q,(0,-.055,0)),V(q,(0,.085,0))],[.012,.014],v(),6)
    # the sides: posts, a rail with the stakes coming through it, woven withies
    if sides:
        T_=F+side
        for s in (-1,1):
            Zy=lambda y:s*(.655+.075*(y-F)/side); xp=L-.05
            for x in (-xp,xp): timber((x,.86,Zy(.88)),(x+.015*(1 if x>0 else -1),T_+.02,Zy(T_)),.068,.05,v(),c=.012,up=E3,segs=2,crook=.004)
            timber((-L-.06,T_-.075,Zy(T_-.075)),(L+.06,T_-.07,Zy(T_-.07)),.045,.055,v(),c=.012,segs=4,crook=.006); m=15; X_=[-xp+.06+(2*xp-.12)*i/(m-1) for i in range(m)]
            for i,x in enumerate(X_):
                if i%2==0: tube('wood_fine',[(x,F-.01,Zy(F)),(x+rnd.uniform(-.006,.006),T_-.0+rnd.uniform(-.02,.012),Zy(T_))],[.013,.0125],v(.2),5,.4)
                else: tube('wood_fine',[(x,F-.01,Zy(F)),(x,T_-.1,Zy(T_-.1))],.008,v(.2),4,.4)
            for j in range(rows):
                y=F+.012+(side-.125)*(j+.5)/rows; pts=[(-xp-.035,y,Zy(y)-s*.012)]
                for i,x in enumerate(X_): pts.append((x,y+rnd.uniform(-.004,.004)+.004*math.sin(i*.6+j),Zy(y)+(1 if (i+j)%2 else -1)*(.0125 if i%2 else .017)))
                pts.append((xp+.03,y,Zy(y)-s*.012)); tube('straw',pts,.0088*rnd.uniform(.85,1.2),vary((.62,.47,.33),.28),3,.4,caps=False)
            for x in (-xp,xp): lash((x,T_-.073,Zy(T_-.073)),E1,E2,.075,.062,3,.007,along=E3)
        if front:
            for y in (F+side*.38,T_-.1): timber((L-.015,y,-.74),(L-.012,y+rnd.uniform(-.01,.01),.74),.04,.05,v(),c=.01,segs=3,crook=.005); [lash((L-.03,y,s*.7),E2,E1,.062,.09,3,.007,along=E3) for s in (-1,1)]
            for i in range(5): z=-.46+i*.23; tube('wood_fine',[(L-.012,F-.03,z),(L-.034,F+side*.38,z),(L-.01,T_-.02+rnd.uniform(-.03,.03),z+rnd.uniform(-.01,.01))],[.014,.013,.011],v(.2),5,.4)
            coil(.0,.0,.0,.115,turns=4,t=.0095,axis=lambda p:(L+.045+p[1],T_-.24+p[2],.42+p[0])); tube('sacking',[(L+.0,T_-.075,.42),(L+.05,T_-.08,.42),(L+.07,T_-.14,.42)],.0095,(.8,.66,.48),5)
    with here(-L+.16,.3,0,.6): pot('pot',0,0,0,.62,(.5,.44,.4),seg=9); [tube('sacking',[(.066*math.cos(a),.12,.066*math.sin(a)),(0,.235,0)],.004,(.7,.58,.42),3) for a in (0,2.1,4.2)] # grease for the axle, on a string
    # mud thrown up by the wheels
    for s in (-1,1):
        for _ in range(9): x=rnd.uniform(-.5,.5); farm.lump('mud',x,.86+rnd.uniform(-.05,.0),s*(.71+.0),rnd.uniform(.012,.03),vary(MUD,.12),.02,5,dens=.1)

def bunch(p,d,up,L=.15,R=.05,tint=(1,.95,1.05),seed=0): # a whole bunch lying on its side: d = towards its tip
    s=N(X(d,up)); u=X(s,d); T=lambda q:V(p,V(V(K(d,q[1]),K(s,q[0])),K(u,q[2]*.8))); lathe('grapes',[(0,0),(R*.62,.006),(R,L*.22),(R*.86,L*.55),(R*.5,L*.86),(0,L)],(0,0,0),12,tint,lambda t,i:1+.13*math.sin(3*t+i*1.7+seed)+.07*math.sin(5*t-i+seed),axis=T,dens=.4)
def picking_basket(full=True,tint=(.6,.43,.3),seed=0,inside=0,over=0):
    """A deep basket of split willow, .42 across and .40 high; full: heaped with whole dark bunches."""
    r=random.Random(seed+11); H=.355; m=24; rows=8; Rr=lambda y:.126+.068*math.sin(min(1,y/H)*1.45); ch=lib.k.chart(Z,1.3,H,.7); sv=1.25 # the sacking weave, drawn three times as large, is a willow weave
    def P(j,i): j%=m; t=j/m*6.283185; y=H*i/rows; a=Rr(y)*(1+(.022 if j%2 else -.012)*(0<i<rows))+.004*math.sin(i*2.4+j*.5); return (a*math.cos(t),y,a*math.sin(t))
    for i in range(4 if inside else 0,rows): # inside=1: it stands in another one; over=1: another one stands in it
        for j in range(m): q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; t=(j+.5)/m*6.283; poly('sacking',[P(*a) for a in q],[(a/m*.75,b/rows*H/sv) for a,b in q],[(ch,a/m*1.3,b/rows*H) for a,b in q],[mul(tint,(1.12 if a%2 else .72)*(.5+.5*min(1,b/rows*1.6+.1))*(.8+.45*noise(a%m,b*1.3,1.7,seed))) for a,b in q],(math.cos(t),.05,math.sin(t)))
    for k_,(y,q,e) in enumerate(((H+.004,.199,.0115),(H+.019,.194,.0095),(H*.55,Rr(H*.55)+.002,.008),(.012,.131,.0105))): tube('straw',[((q+.0035*math.sin(j*2.6+k_))*math.cos(j/18*6.283),y+.0035*math.cos(j*2.6+k_),(q+.0035*math.sin(j*2.6+k_))*math.sin(j/18*6.283)) for j in range(18)],e,mul(tint,(1.25,1.45,1.05,.8)[k_]),3,.3,closed=True) if not(inside and k_>1) else None
    for s in (-1,1): tube('straw',[(s*.188,H-.06,-.06),(s*.206,H+.022,-.052),(s*.205,H+.046,-.02),(s*.205,H+.046,.02),(s*.206,H+.022,.052),(s*.188,H-.06,.06)],.0105,mul(tint,1.4),4,.4)
    if over: return
    if not full:
        n=16; Q=lambda j,i:(lambda a,y:(a*math.cos(j/n*6.283185),y,a*math.sin(j/n*6.283185)))(*((.19,H),(.166,.16),(.116,.03))[i])
        ci,cb=lib.k.chart(Z,1.3,.34,.45),lib.k.chart(Z,.24,.24,.6) # the inside has its own light
        for i in range(2):
            for j in range(n): q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; t=(j+.5)/n*6.283; poly('sacking',[Q(*a) for a in q],[(a/n*.75,b*.17/sv) for a,b in q],[(ci,a/n*1.3,b*.17) for a,b in q],[mul(tint,(.9,.55,.34)[b]) for a,b in q],(-math.cos(t),.1,-math.sin(t)))
        poly('sacking',[Q(j,2) for j in range(n)],[(math.cos(j/n*6.283)*.1,math.sin(j/n*6.283)*.1) for j in range(n)],[(cb,.12+.116*math.cos(j/n*6.283),.12+.116*math.sin(j/n*6.283)) for j in range(n)],[mul(tint,.4)]*n,E2)
        bunch((.03,.05,.02),N((.8,.0,.5)),E2,.07,.03,seed=2); leaf((-.05,.045,-.03),N((-.5,.1,.6)),N((.6,.1,.5)),.08,(.1,.07,.015),(ch,.2,.2),mat='stucco')
    else:
        su,sv=SCALE['grapes']; ch=lib.k.chart(Z,.42,.42,.6); a_,b_=5,20
        def G(j,i): t=j/b_*6.283185; q=i/a_; x,z=.187*q*math.cos(t),.187*q*math.sin(t); return (x,H-.03+.062*(1-q**2.4)+.045*(fbm(x+seed,z,.1,seed)-.5)*(i<a_),z)
        for i in range(a_):
            for j in range(b_): q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)] if i else [(0,0),(j,1),(j+1,1)]; A=[G(*a) for a in q]; poly('grapes',A,[(p[0]/su,p[2]/sv) for p in A],[(ch,p[0]+.21,p[2]+.21) for p in A],[mul((1.,.95,1.05),.4+.7*noise(p[0],p[2],.09,seed+1)) for p in A],E2)
        for i in range(8): t=i*.785+r.uniform(-.3,.3); q=(.05,.115)[i%2]; a=t+r.uniform(1.,2.2); bunch((q*math.cos(t)-.05*math.cos(a),H+(.034,.014)[i%2]+r.uniform(-.006,.008),q*math.sin(t)-.05*math.sin(a)),N((math.cos(a),r.uniform(-.1,.12),math.sin(a))),E2,r.uniform(.12,.16),r.uniform(.034,.044),r.choice(((1.05,.95,1.05),(.8,.78,1.),(1.15,.85,.9))),i)
        for t,q,g in ((r.uniform(0,2),.09,(.05,.09,.02)),(r.uniform(3,5),.13,(.13,.08,.015))): leaf((q*math.cos(t),H+.066-(q>.1)*.02,q*math.sin(t)),N((math.cos(t+.5),-.16,math.sin(t+.5))),N((-math.sin(t+.5),.1,math.cos(t+.5))),.1,g,(ch,.2,.2),.4,mat='stucco')
        tube('wood_fine',[(.02,H+.04,.03),(.06,H+.075,.05),(.1,H+.06,.09)],.0035,(.5,.5,.25),4)

def yoke_rope(): # round the pole where the yoke lies across it; origin in the middle of the pole there
    for s in (-1,1): lash((s*.055,.045,0),E3,E2,.075,.2,3,.0085,along=E1)
    for s in (-1,1): lash((0,.075,s*.05),E1,E2,.125,.13,2,.0085,along=E3)
    tube('bronze',[(.0+.038*math.cos(t),-.105+.038*math.sin(t),.0) for t in [i*.6283 for i in range(10)]],.0065,RUST,5,closed=True); tube('sacking',[(.0,-.05,.012),(.03,-.09,.03),(.045,-.19,.04),(.04,-.27,.05)],[.0085,.0085,.0085,.012],(.8,.66,.48),5)
