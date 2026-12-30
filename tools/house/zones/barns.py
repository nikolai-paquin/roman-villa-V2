"""The south side of the farmyard: ox stalls, stable, tool store and cart shed."""
from gear import *
import carts
from carts import picking_basket
MUDC=(.52,.4,.29); BM=(.6,.49,.39); GW=(.76,.65,.53); HAY=(1.12,.93,.6)
for r in ('oxen','stable','tools','carts'): finish_room(r,[],floor=None,ceil=None,frame='wood',sill='wood_boards',jamb=('limewash',(.86,.78,.66)))
rnd.seed(91)
def ceiling(room,along,step,tint=BM,n=None):
    x0,z0,x1,z1=edges(room); t=rooms[room]['ceil']; w=(z1-z0) if along=='x' else (x1-x0); n=n or round(w/.3)
    if along=='x': boards(x0,x1,z0,z1,n,lambda a,b,q:(a,t-q,b),.02,.01,tint,'wood_boards',dens=.45,skip=('-y','+x','-x')); beams_((x0,z0,x1,z1),t-.22,'z',step,.15,.19,mul(tint,.9),round_=True)
    else: boards(z0,z1,x0,x1,n,lambda a,b,q:(b,t-q,a),.02,.01,tint,'wood_boards',dens=.45,skip=('-y','+x','-x')); beams_((x0,z0,x1,z1),t-.22,'x',step,.15,.19,mul(tint,.9),round_=True)
def cobbled(rect,gutters=(),beds=(),tint=(.95,.88,.78),step=.4,seed=0,dens=.7):
    """River stones set on edge; gutters = (x,z,x,z) lines where it dips and stays wet (the yard's earth lies .04 below, so no deeper than .03); beds = rectangles strewn with straw."""
    x0,z0,x1,z1=rect; n,m=round((x1-x0)/step),round((z1-z0)/step); ch=lib.k.chart(Z,x1-x0,z1-z0,dens); su,sv=SCALE['cobbles']
    seg=lambda x,z,g:(lambda t:math.hypot(x-g[0]-(g[2]-g[0])*t,z-g[1]-(g[3]-g[1])*t))(clamp(((x-g[0])*(g[2]-g[0])+(z-g[1])*(g[3]-g[1]))/((g[2]-g[0])**2+(g[3]-g[1])**2)))
    D_=lambda x,z:min([9]+[seg(x,z,g) for g in gutters]); xs=sorted({x0+(x1-x0)*i/n for i in range(n+1)}|{v for g in gutters if abs(g[0]-g[2])<.01 for v in (g[0]-.14,g[0],g[0]+.14)}); zs=sorted({z0+(z1-z0)*i/m for i in range(m+1)}|{v for g in gutters if abs(g[1]-g[3])<.01 for v in (g[1]-.14,g[1],g[1]+.14)})
    H=lambda x,z:-.026*(1-ease(.02,.17,D_(x,z)))+.012*(noise(x,z,.7,seed)-.5)*(min(x-x0,x1-x,z-z0,z1-z)>.05)-.003
    T=lambda x,z:mul(mix(mul(tint,.72+.5*fbm(x,z,.9,seed+3)),(.42,.33,.24),.75*(1-ease(.05,.7,D_(x,z)+.35*noise(x,z,.5,seed+5)))),1-.35*(1-clamp(min(x-x0,x1-x,z-z0,z1-z)/.3)))
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]): q=[(a,c),(b,c),(b,d),(a,d)]; poly('cobbles',[(x,H(x,z),z) for x,z in q],[(x/su,z/sv) for x,z in q],[(ch,x-x0,z-z0) for x,z in q],[T(x,z) for x,z in q],E2)
def bedding(rect,seed=0,h=.06,tint=(1.3,1.08,.68)): # trodden straw: thick in the middle, kicked out in a ragged edge
    x0,z0,x1,z1=rect; cx,cz,rx,rz=(x0+x1)/2,(z0+z1)/2,(x1-x0)/2,(z1-z0)/2; m=max(24,round((rx+rz)*2/.2)); R=(0,.4,.7,.88,1); ch=lib.k.chart(Z,2*rx+.4,2*rz+.4,.7); su,sv=SCALE['straw']
    def P(j,i):
        t=(j%m)/m*6.28318; c,s_=math.cos(t),math.sin(t); q=(abs(c)**5+abs(s_)**5)**-.2; w=1+(.17*(noise(c*rx*2.2+9,s_*rz*2.2,1,seed)-.5)+.12*(noise(c*rx*6,s_*rz*6+5,1,seed+1)-.5))*2*(R[i]**3)
        x=cx+rx*q*c*R[i]*w; z=cz+rz*q*s_*R[i]*w; return (x,-.012 if i==4 else h*(.45+1.0*fbm(x,z,.45,seed))*(1,1,.95,.6)[i],z)
    T=lambda p:mul(mix(tint,(.62,.47,.29),clamp(1.7*fbm(p[0],p[2],.5,seed+7)-.55)),.75+.25*clamp(p[1]/.03))
    for i in range(4):
        for j in range(m): q=[P(j,i),P(j,i+1),P(j+1,i+1),P(j+1,i)][(i==0):] if i else [P(0,0),P(j,1),P(j+1,1)]; poly('straw',q,[(p[0]/su,p[2]/sv) for p in q],[(ch,p[0]-cx+rx+.2,p[2]-cz+rz+.2) for p in q],[T(p) for p in q],E2)
    E=[P(rnd.uniform(0,m)//1,4) for _ in range(int(m*2.2))]; blades([(x+rnd.uniform(-.1,.1),.012,z+rnd.uniform(-.1,.1)) for x,_,z in E]+[(rnd.uniform(x0+.1,x1-.1),h*.85,rnd.uniform(z0+.1,z1-.1)) for _ in range(int(rx*rz*30))],(.1,.3),.005,tilt=.15)
def haypile(w,h,d,seed=0): # forked up into a corner: steep sides, a slumped top, no two sides alike
    m=44; SH_=[(1,0),(.985,.2),(.95,.42),(.9,.62),(.8,.8),(.62,.92),(.36,.985),(0,1)]; su,sv=SCALE['straw']; per=2*(w+d); c1=lib.k.chart(Z,per,h*1.1,.7); c2=lib.k.chart(Z,w,d,.7)
    def P(j,i):
        t=(j%m)/m*6.28318; c,s_=math.cos(t),math.sin(t); q=(abs(c)**5+abs(s_)**5)**-.2; r,y=SH_[i]; g=1+(.3*(fbm(c*2+3,s_*2+y*1.6,.8,seed)-.6)+.1*(noise(c*7+3,s_*7+y*6,1,seed+9)-.5))*(i>0); return (w/2*q*c*r*g,h*y*(.93+.42*(fbm(c*r*2+5,s_*r*2,.6,seed+3)-.55)),d/2*q*s_*r*g)
    T=lambda p:mul(mix((1.35,1.15,.72),(.85,.8,.48),clamp(1.6*fbm(p[0]+p[2],p[1],.7,seed+5)-.45)),.55+.45*clamp(p[1]/.5))
    for i in range(7):
        for j in range(m):
            I=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)][:3 if i==6 else 4]; q=[P(*a) for a in I]; side=i<4; t=(j+.5)/m*6.28318
            poly('straw',q,[(a/m*per/su,b[1]/sv) if side else (b[0]/su,b[2]/sv) for (a,_),b in zip(I,q)],[(c1,a/m*per,b[1]) if side else (c2,b[0]+w/2,b[2]+d/2) for (a,_),b in zip(I,q)],[T(b) for b in q],(math.cos(t)*(1.2-i*.15),.15+i*.25,math.sin(t)*(1.2-i*.15)))
    S=[]
    for _ in range(230): j=rnd.uniform(0,m); i=rnd.randint(1,6); p=P(int(j),i); S.append((p,(p[0]/w,.1+.2*i*rnd.random(),p[2]/d)))
    spikes(S,.7,(.12,.36),.006,((1.45,1.25,.78),(1.0,.95,.58)),droop=.5)
def manger(w,h,d,parts=2,hay=True): # a trough of split boards between posts, polished by necks along the front
    n=parts; FR,BK=d/2-.03,-d/2+.02; y0=h-.34
    for i in range(n+1):
        x=-w/2+.05+(w-.1)*i/n
        for z in (-d/2+.05,d/2-.05): timber((x,0,z),(x,h-.02+(.05 if z>0 and 0<i<n else 0),z),.09,.09,vary(GW,.12),c=.015,up=E3,segs=2)
        slab('oldwood',[(-d/2+.04,y0),(d/2-.06,y0),(d/2-.02,h-.03),(-d/2+.02,h-.02)],(x-.015,0,0),(0,0,-1),E2,.03,vary(GW,.12),.004)
    L=w-.02; boards(-L/2,L/2,y0+.02,h-.045,2,lambda a,b,t:(a,b,FR-.05+(b-y0)*.12+t),.028,.007,GW,uneven=.01,nails=(.05,L/2,L-.05)); boards(-L/2,L/2,y0+.02,h,2,lambda a,b,t:(a,b,BK+.028-t),.028,.006,GW,uneven=.01); boards(-L/2,L/2,-d/2+.05,d/2-.08,2,lambda a,b,t:(a,y0+t,b),.028,.008,GW,uneven=.01)
    loft('oldwood',[(-w/2+w*i/8,h-.03-.012*abs(math.sin(i*1.9)),d/2-.045) for i in range(9)],[.075]*9,[.07]*9,vary(mul(GW,1.12),.05),.024,rough=.005)
    if hay:
        bulkw=w-.12; ch=None
        with here(0,-.03): bulk('straw',bulkw,.36,d-.13,lambda x,y,z:mul(mix((1.4,1.2,.76),(.88,.86,.5),clamp(1.6*fbm(x,z+y,.5,17)-.4)),.6+.4*clamp((y-y0-.1)/.25)),y=y0+.1,n=(max(18,int(w*8)),8),sq=(.25,.5),bump=.17,seed=int(w*7))
        spikes([((rnd.uniform(-w/2+.1,w/2-.1),h+rnd.uniform(-.02,.07),rnd.uniform(-.1,d/2-.06)),(rnd.uniform(-.5,.5),.35,1)) for _ in range(int(w*34))],.5,(.12,.34),.006,((1.45,1.25,.78),(1.0,.98,.58)),droop=.6)
    for i in range(n): x=-w/2+(w)*(i+.5)/n; tube('bronze',[(x+.032*math.cos(t),y0+.13+.032*math.sin(t),d/2-.005) for t in [i*.7 for i in range(9)]],.006,IRN,5,closed=True)
def stallrail(w,h,L): # posts and poles between two beasts; the poles run along z
    for z in (-L/2+.07,L/2-.07)+((0,) if L>2.5 else ()): tube('bark',[(0,-.02,z),(.004,h*.5,z+.006),(0,h,z)],[.066,.06,.056],(.9,.78,.66),10,.7)
    for y,r_ in ((h-.14,.043),(h*.58,.04),(h*.28,.038)):
        s=rnd.choice((-1,1)); tube('wood_beam',[(rnd.uniform(-.008,.008),y+rnd.uniform(-.012,.012),-L/2+L*i/4) for i in range(5)],[r_,r_*.97,r_*.94,r_*.9,r_*.86][::s],vary(mul(GW,1.05),.1),8,.7)
        for z in (-L/2+.07,L/2-.07): lash((0,y,z),E1,E2,.125,.1,3,.007,along=E3)
def bridle(tint=(.62,.42,.3)): # hangs from the pen: headstall, cheek straps, a jointed bit, reins
    for e in (-1,1): tube('leather',[(0,.01,0),(e*.05,-.03,.01),(e*.075,-.16,.02),(e*.07,-.3,.02)],.007,tint,4); tube('bronze',[(e*.07+.022*math.cos(t),-.325+.022*math.sin(t),.02) for t in [i*.785 for i in range(8)]],.0045,IRN,5,closed=True); tube('leather',[(e*.07,-.35,.02),(e*.085,-.6,.03),(e*.03,-.82,.035),(0,-.86,.04)],.006,mul(tint,.85),4)
    tube('leather',[(-.072,-.11,.02),(0,-.085,.05),(.072,-.11,.02)],.007,tint,4); tube('leather',[(-.072,-.22,.02),(0,-.21,.06),(.072,-.22,.02)],.007,tint,4); tube('bronze',[(-.07,-.325,.02),(0,-.335,.045),(.07,-.325,.02)],.006,IRN,5); [lathe('bronze',[(0,.004),(.014,.003),(.016,0)],(0,0,0),10,(1.,.85,.6),axis=lambda p,e=e:(e*.074+p[0],-.11+p[2],.03+p[1]),dens=.2) for e in (-1,1)]
def halter(tint=(.8,.66,.48)): # rope
    tube('sacking',[(0,.01,0),(-.06,-.06,.01),(-.075,-.22,.02),(0,-.27,.05),(.075,-.22,.02),(.06,-.06,.01),(0,.01,0)],.009,tint,5,.3); tube('sacking',[(-.072,-.16,.02),(0,-.15,.05),(.072,-.16,.02)],.009,tint,5,.3); tube('sacking',[(0,-.27,.05),(.02,-.5,.04),(-.02,-.75,.03),(.03,-.98,.035)],[.009,.009,.009,.013],tint,5,.3)
def girth(tint=(.7,.48,.34),n=3): # straps doubled over the peg
    for i in range(n):
        x=(i-(n-1)/2)*.035; L1,L2=rnd.uniform(.5,.95),rnd.uniform(.4,.85)
        for L_,z in ((L1,.03),(L2,-.005)): box('leather',(x-.014,-L_,z-.0025),(x+.014,.012,z+.0025),.001,vary(tint,.15),1,dens=.4)
        if i%2==0: q=(x,-L1-.02,.03); tube('bronze',[(q[0]+.02*math.cos(t),q[1]+.02*math.sin(t),q[2]) for t in [i*.785 for i in range(8)]],.0035,(1.,.85,.6),4,closed=True)
def neckyoke(L=1.36,tint=GW): # one beam for two oxen, hollowed for the necks, along x; origin in its middle
    X_=[-.5,-.46,-.4,-.31,-.23,-.15,-.07,0,.07,.15,.23,.31,.4,.46,.5]; Y_=[-.01,0,.035,.055,.04,.005,-.005,0]; Y_=Y_+Y_[:-1][::-1]; Q=[.05,.062,.07,.074,.078,.094,.11,.115]; Q=Q+Q[:-1][::-1]
    loft('oldwood',[(x*L,y,0) for x,y in zip(X_,Y_)],[q*.95 for q in Q],Q,tint,.02,rough=.002,dens=.9); lash((0,0,0),E2,E3,.125,.115,5,.009,along=E1)
    for e in (-1,1):
        for o in (-.115,.115): x=e*.31*L+o; tube('wood_fine',[(x,.09,0),(x+o*.1,-.3,0)],.013,vary(ASH,.12),6,.5)
        tube('leather',[(e*.31*L-.12,-.27,0),(e*.31*L-.06,-.34,.01),(e*.31*L+.06,-.34,.01),(e*.31*L+.12,-.27,0)],.011,(.6,.42,.3),5)
def grainsack(w,h,tint=(1,.92,.78),seed=0): # standing, slumped into its own weight, gathered and tied at the neck
    r=random.Random(seed); a,b,c=(r.uniform(0,6) for _ in range(3)); lx,lz=r.uniform(-.05,.05),r.uniform(-.05,.05); m=34
    Q=[(.0,.0),(.36,.0),(.47,.03),(.53,.12),(.55,.26),(.52,.42),(.45,.56),(.35,.67),(.23,.745),(.125,.79),(.078,.82),(.075,.835),(.1,.865),(.15,.92),(.185,.985),(.17,.99),(.09,.9),(0,.86)]
    D=[0,.002,.004,.006,.008,.012,.022,.05,.11,.18,.2,.2,.24,.26,.3,.3,.2,0]; ch=lib.k.chart(Z,w*3.4,h*1.6,.8); su,sv=SCALE['sacking']
    def P(j,i):
        t=(j%m)/m*6.28318; q,y=Q[i]; k_=min(1,y/.8); f=1+D[i]*(math.cos(7*t+a+.6*math.sin(2*t+b))*.6+math.cos(12*t+c)*.4)+(.07*math.sin(2*t+a)+.05*math.sin(3*t+b+y*4))*(1-k_*.6); s_=math.sin
        return (w*(q*f*math.cos(t)*(1+.05*(1-k_)))+lx*k_*k_,h*(y+(.03*math.sin(t+c)*(i>11))),w*q*f*s_(t)+lz*k_*k_)
    for i in range(len(Q)-1):
        for j in range(m):
            I=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; I=I[1:] if i==0 else I[:3] if i==len(Q)-2 else I; q=[P(*v) for v in I]; t=(j+.5)/m*6.28318; dy=Q[i+1][1]-Q[i][1]; dq=Q[i+1][0]-Q[i][0]; T=lambda v:mul(tint,(.78+.22*min(1,Q[v[1]][1]*3))*(1-.5*D[v[1]]*(1-math.cos(7*(v[0]%m)/m*6.28318+a)))*(.55 if v[1]>15 else 1))
            poly('sacking',q,[(v[0]/m*w*3.4/su,v[1]*h*.085/sv) for v in I],[(ch,v[0]/m*w*3.4,v[1]*h*.09) for v in I],[T(v) for v in I],(math.cos(t)*dy,-dq,math.sin(t)*dy))
    tube('sacking',[(w*.09*math.cos(t)+lx,h*.828+.004*math.sin(t*2),w*.09*math.sin(t)+lz) for t in [i*.5236 for i in range(12)]],.006,(.7,.55,.4),5,closed=True); tube('sacking',[(w*.09+lx,h*.828,lz),(w*.15+lx,h*.77,.01+lz),(w*.2+lx,h*.68,.015+lz)],.005,(.7,.55,.4),4)

# ================================================================ the ox stalls: two at either end, tails to the middle
SM=lambda a,y:.5
wl=lambda s,top:limes((.93,.86,.74),MUDC,.75,s,top,0,.25,.55)
room_skin('oxen',wl(301,2.9),{'W':[(60.4,.9,.8,.5),(67.6,1.9,.6,.4),(63.6,.4,.7,.4)],'E':[(61.2,.6,.6,.7),(67.3,1.1,.9,.5),(69.4,2.3,.4,.3)],'N':[(32.0,2.0,.7,.35)],'S':[(33.2,1.7,.5,.4)]},size=SM,seed=300,lamps={'E':[(62.45,2.1),(66.75,2.1)]},root=.9,least=.2,wavy=.012); ceiling('oxen','z',.85)
cobbled(edges('oxen'),[(30.55,61.95,34.0,61.95),(30.55,66.55,34.0,66.55),(33.55,61.95,33.55,66.55)],seed=3)
for i,(a,b) in enumerate(((30.62,32.12),(32.5,33.95))):
    for j,(c,d) in enumerate(((59.15,61.7),(66.8,69.35))): bedding((a,c,b,d),seed=10+i*2+j)
for w,h,d,p in each('manger'): manger(w,h,d,4 if w>5 else 2)
for w,h,d,p in each('stallrail'): stallrail(w,h,d)
for i,(x,z) in enumerate(((31.5,61.9),(33.1,66.7),(31.4,66.9))): # nobody has been round with the fork yet
    with at(x,z,i): heap('mud',.17,.15,.06,(.42,.33,.22),seed=i,n=(4,14),bump=.3,p=2.4)
lantern(34.02,2.1,62.45,'-x',.24); lantern(34.02,2.1,66.75,'-x',.24)
with hook(34.05,65.95,'-x',1.72):
    P_=pegrail(.75,3)
    with on_peg(P_[0]) if False else moved(P_[0],0,.05): halter()
    with moved(P_[1],0,.05): halter((.7,.56,.4))
    with moved(P_[2],0,.05): girth()
with hook(30.5,64.2,'+x',0):
    for x,a,f in ((-.55,.1,lambda:hayfork(1.65)),(-.2,.09,lambda:broom(1.25)),(.15,.1,lambda:spade(1.25))):
        with moved(x,0,.17):
            with lean(a): f()
with hook(30.5,63.2,'+x',1.7): coil(0,-.2,.05,.17,axis=lambda p:(p[0],-.2+(p[2]-.05),.05+(p[1]+.2)*1.),turns=4,n=20,t=.013); nail((0,0,.02),E3,.014)
for x,y,z,f in ((31.4,2.05,58.5,'+z'),(33.2,2.05,58.5,'+z'),(31.4,2.05,70,'-z'),(33.2,2.05,70,'-z')): # a sprig against the evil eye over each beast
    with hook(x,z,f,y): herbs(.2,(.5,.48,.3),7)

# ================================================================ the stable
room_skin('stable',wl(311,3),{'W':[(72.0,.6,.6,.5),(74.9,2.0,.5,.4)],'E':[(73.2,.7,.8,.5),(76.4,2.1,.5,.4)],'N':[(33.2,.8,.7,.5),(44.3,.5,.5,.35)],'S':[(33.9,2.2,.6,.35),(43.6,2.3,.8,.3)]},size=SM,seed=310,lamps={'N':[(35.6,2.1)],'E':[(72.5,2.1)]},root=.9,least=.2,wavy=.012); ceiling('stable','x',.95)
cobbled(edges('stable'),[(36.3,73.75,45.4,73.75),(37.5,71.05,37.5,73.75)],seed=5,step=.45)
for i,(a,b) in enumerate(((36.55,38.1),(38.5,40.4),(40.8,42.8),(43.2,45.3))): bedding((a,74.15,b,77.35),seed=30+i)
bedding((30.8,75.1,34.2,77.8),seed=37,h=.04)
for w,h,d,p in each('hay'):
    haypile(w-.06,h,d-.06,45)
    with moved(w/2-.3,h*.45,-d/2+.1):
        with lean(.45,-.3): haft(-.2,1.25,.016); 
for w,h,d,p in each('saddlerack'): # a stout trestle: the top bar waits for the saddle, blankets and pads on the one below
    timber((-w/2,h-.06,0),(w/2,h-.06,0),.13,.12,vary(GW,.08),c=.035,segs=4)
    for e in (-1,1):
        x=e*(w/2-.22); [timber((x+e*.05,0,s*(d/2-.05)),(x,h-.1,s*.03),.085,.08,vary(GW,.12),c=.014,up=E1,segs=2) for s in (-1,1)]; timber((x+e*.03,.5,-d/2+.13),(x+e*.03,.5,d/2-.13),.06,.07,vary(GW,.12),c=.01,segs=1); nail((x+e*.045,.95,.09),E3,.011)
    timber((-w/2+.18,.56,0),(w/2-.18,.56,0),.07,.08,vary(GW,.12),segs=3)
    for x,c1,c2,W_ in ((-.62,(.46,.36,.27),(.7,.58,.4),.6),(.1,(.36,.17,.13),(.72,.6,.36),.55),(.72,(.4,.42,.38),(.62,.56,.42),.42)): # saddle cloths over the lower bar
        n,m=8,16; ch=lib.k.chart(Z,W_,1.0,.8); c2_=lib.k.chart(Z,W_,1.0,.3); su,sv=SCALE['wool']; q={}
        for i in range(n+1):
            for j in range(m+1): s_=-.47+.94*j/m; a=abs(s_); q[i,j]=(x-W_/2+W_*i/n+.008*math.sin(j*1.3+i),.62-max(0,a-.05)*1.0+.006*math.sin(i*2.1+j),math.copysign(min(a,.055)+.012*math.sin(i*1.7+x)*min(1,a*4)+max(0,a-.05)*.12,s_))
        for i in range(n):
            for j in range(m):
                Q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; t=c2 if j in (1,m-2) else c1; e=1 if j>=m/2 else -1
                for sg in ((1,-1) if j in (0,1,m-2,m-1) else (1,)): poly('wool',[q[a] for a in Q],[(a/n*W_/su,b/m/sv) for a,b in Q],[(ch if sg>0 else c2_,a/n*W_,b/m*.94) for a,b in Q],t,(0,.3*sg,e*sg))
for w,h,d,p in each('feedbin'): # barley, the lid propped open a hand's breadth
    boards(-w/2,w/2,.04,h-.1,3,lambda a,b,t:(a,b,d/2-.026+t),.026,.004,GW,nails=(.05,w-.05)); boards(-w/2,w/2,.04,h-.06,3,lambda a,b,t:(a,b,-d/2+.026-t),.026,.004,GW)
    for s in (-1,1): boards(-d/2+.02,d/2-.02,.04,h-.09,3,lambda a,b,t,s=s:(s*(w/2-.026+t),b,a),.026,.004,GW); [timber((s*(w/2-.04),0,e*(d/2-.04)),(s*(w/2-.04),h-.09,e*(d/2-.04)),.07,.07,vary(GW,.1),c=.01,up=E3,segs=1) for e in (-1,1)]
    timber((0,.03,d/2+.01),(0,h-.1,d/2+.01),.07,.025,vary(GW,.1),up=E3,segs=1); poly('dirt',[(-w/2+.03,h-.16,d/2-.03),(w/2-.03,h-.16,d/2-.03),(w/2-.03,h-.14,-d/2+.03),(-w/2+.03,h-.14,-d/2+.03)],[(0,0),(.7,0),(.7,.3),(0,.3)],[(lib.k.chart(Z,w,d,.5),*c) for c in ((0,0),(w,0),(w,d),(0,d))],(1.35,1.1,.62),E2)
    boards(-w/2-.03,w/2+.03,0,d+.02,2,lambda a,b,t:(a,h-.075+b*.13+t,-d/2+b*.99),.026,.005,GW,nails=(.12,w-.06)); timber((w/2-.12,h-.12,d/2-.05),(w/2-.12,h+.02,d/2-.02),.03,.03,GW,up=E3,segs=1); lathe('wood_fine',[(0,0),(.06,0),(.066,.09),(.058,.09),(.05,.014),(0,.012)],(-.35,h-.13,d/2-.1),14,(.8,.6,.44),dens=.5)
lantern(35.6,2.1,71.03,'+z',.24); lantern(45.47,2.1,72.5,'-x',.26)
with hook(42.6,71,'+z',1.78):
    P_=pegrail(3.0,9)
    for i,f in enumerate((bridle,girth,halter,bridle,lambda:hung(.5,.75,(.45,.36,.28),'wool',4,seed=91),girth,lambda:bridle((.45,.32,.25)),halter,lambda:girth((.5,.36,.28),2))):
        with moved(P_[i],0,.05): f()
with hook(45.5,74.4,'-x',1.7): coil(0,-.22,.05,.2,axis=lambda p:(p[0],-.22+(p[2]-.05),.05+(p[1]+.22)*1.),turns=4,n=20,t=.013); nail((0,0,.02),E3,.014)
with hook(34.6,71,'+z',0):
    for x,a,f in ((-.75,.1,lambda:hayfork(1.7)),(-.4,.1,lambda:woodrake(1.6)),(-.05,.09,lambda:broom(1.3)),(.35,.1,lambda:spade(1.2))):
        with moved(x,0,.17):
            with lean(a): f()
with hook(32.2,71,'+z',1.62): # a pair of pack baskets
    timber((-.75,0,.05),(.75,0,.05),.08,.05,GW,up=E3,segs=2)
    for e in (-1,1):
        with moved(e*.38,-.62,.25):
            [tube('leather',[(q,.40,-.235),(q,.58,-.215),(q*.9,.63,-.19)],.008,(.6,.42,.3),4) for q in (-.12,.12)]
            with pose(lambda v:(v[0]*1.24,v[1]*1.38,v[2]*1.24)): picking_basket(False,(.66,.49,.34),seed=70+e)
with hook(30.5,73.4,'+x',1.75): # over the saddle rack; nothing hangs behind the place of the pack saddle
    P_=pegrail(1.9,6)
    for i,f in ((0,girth),(1,lambda:bridle((.5,.34,.25))),(5,lambda:girth((.72,.5,.36),4))):
        with moved(P_[i],0,.05): f()
pot('jar',45.1,0,71.4,.8,CLAY); [lathe('wood_fine',[(0,.02),(.12,.0),(.125,.01),(.15,.23),(.142,.235),(.118,.03),(0,.03)],(x,0,71.42),20,(.62,.47,.36),dens=.6) for x in (44.6,)]; tube('sacking',[(44.6-.145,.22,71.42),(44.6-.08,.33,71.42),(44.6+.08,.33,71.42),(44.6+.145,.22,71.42)],.008,(.8,.66,.48),5)

# ================================================================ the tool store
tl=limes((.96,.89,.77),MUDC,.4,331,3,0,.3,.45); room_skin('tools',tl,{'N':[(47.2,.6,.6,.45),(52.2,2.2,.6,.3)],'E':[(73.0,2.3,.5,.3),(76.8,.8,.6,.6)],'W':[(75.9,2.1,.5,.4)],'S':[(47.0,2.3,.6,.3),(52.8,.8,.4,.6)]},size=SM,seed=330,lamps={'W':[(74.95,1.66)],'N':[(51.2,2.1)]},root=.9,least=.2,wavy=.01); ceiling('tools','z',.9)
earth(edges('tools'),[(49.5,71,49.5,74.5),(49.5,74.5,49.7,77),(49.5,74,47.2,74),(49.5,74.3,52.6,74.5)],(.88,.8,.7),step=.5,seed=61); bracket(45.965,1.6,74.95,'+x',always=False); lantern(51.2,2.1,71.03,'+z',.24)
for w,h,d,p in each('toolrack'): # everything with an iron in it, each in its place
    for x in (-w/2+.06,-w/6,w/6,w/2-.06): timber((x,0,-d/2+.06),(x,h,-d/2+.06),.09,.09,vary(GW,.1),c=.014,up=E3,segs=3); timber((x,.12,-d/2+.06),(x,.12,d/2-.04),.07,.08,vary(GW,.1),c=.01,segs=1); timber((x,.0,d/2-.06),(x,.16,d/2-.06),.08,.08,vary(GW,.1),c=.01,up=E3,segs=1)
    boards(-w/2,w/2,-d/2+.12,d/2-.02,2,lambda a,b,t:(a,.15+t,b),.03,.03,GW,nails=(.1,w/3,w*2/3,w-.1)); timber((-w/2,.24,d/2-.03),(w/2,.24,d/2-.03),.03,.09,vary(GW,.1),segs=5); timber((-w/2,.98,-d/2+.15),(w/2,.98,-d/2+.15),.07,.08,vary(GW,.1),segs=6); boards(-w/2,w/2,h-.3,h-.04,2,lambda a,b,t:(a,b,-d/2+.12+t),.025,.006,GW,nails=(.1,w-.1))
    T=[lambda:spade(1.22),lambda:spade(1.18),lambda:spade(1.25),lambda:spade(1.15),lambda:mattock(1.05),lambda:mattock(1.1),lambda:mattock(1.0),lambda:mattock(1.05,False),lambda:mattock(1.1,False),lambda:axe(.78),lambda:axe(.72),lambda:billhook(1.32),lambda:billhook(1.25),lambda:hayfork(1.28),lambda:woodrake(1.3),lambda:woodrake(1.25)]; PX=[-2.78,-2.52,-2.26,-2.0,-1.62,-1.28,-.94,-.55,-.2,.2,.52,.86,1.14,1.5,1.98,2.55]
    for x,f in zip(PX,T):
        with moved(x+rnd.uniform(-.02,.02),.18,d/2-.12):
            with lean(rnd.uniform(.17,.2),rnd.uniform(-.03,.03)): f()
    x=-2.72; i=0
    while x<2.8: # sickles and vine knives on their pegs above
        z=-d/2+.145; tube('wood_fine',[(x,h-.12,z),(x,h-.1,z+.09)],[.011,.009],vary(ASH,.15),6)
        with moved(x,h-.12,z+.045):
            if i%5 in (0,1):
                with rolled(math.pi): 
                    with moved(0,-.02,0): sickle()
            else:
                with rolled(math.pi+rnd.uniform(-.08,.08)):
                    with moved(0,-.01,0): vineknife(rnd.uniform(.92,1.05))
        x+=.27; i+=1
for w,h,d,p in each('workbench'): # half a tree on four legs; an ash handle being shaved to shape
    loft('oldwood',[(-w/2+w*i/5,h-.055-.004*(i in (2,3)),0) for i in range(6)],[d-.02]*6,[.11]*6,vary((.8,.67,.52),.06),.016,rough=.004,dens=.9)
    for sx in (-1,1):
        for sz in (-1,1): timber((sx*(w/2-.28),h-.1,sz*(d/2-.2)),(sx*(w/2-.16),0,sz*(d/2-.06)),.11,.1,vary(GW,.12),c=.018,up=E3,segs=2)
        timber((sx*(w/2-.2),.24,-d/2+.1),(sx*(w/2-.2),.24,d/2-.1),.06,.08,vary(GW,.12),segs=1)
    boards(-w/2+.2,w/2-.2,-d/2+.12,d/2-.1,3,lambda a,b,t:(a,.28+t,b),.026,.01,GW)
    tube('wood_fine',[(-.75,h+.05,.12),(-.2,h+.055,.11),(.45,h+.05,.13)],[.028,.022,.017],(1.1,.88,.62),9,.7); [timber((x,h-.01,.12+o),(x,h+.08,.12+o),.03,.03,GW,'wood_fine',.005,up=E3,segs=1) for x,o in ((-.55,-.045),(-.52,.045),(.28,-.04),(.31,.045))]
    with here(.02,.13,1.4,h+.085): iron([(-.13,-.012),(.13,-.012),(.12,.012),(-.12,.012)],0,.004) if False else box('bronze',(-.13,-.004,-.016),(.13,.0,.016),.0005,STEEL,0,dens=.5); [tube('wood_fine',[(e*.125,-.002,0),(e*.145,.0,.03),(e*.15,.003,.115)],[.006,.012,.013],(.62,.44,.32),7) for e in (-1,1)] # the drawknife
    for i in range(34): # curled shavings on the bench and under it
        on_b=i<16; x,z=(rnd.uniform(-.5,.6),rnd.uniform(-.05,.32)) if on_b else (rnd.uniform(-.8,.8),rnd.uniform(.05,.75)); y=h+.002 if on_b else .004; a=rnd.uniform(0,6.28); r0=rnd.uniform(.009,.02); ch=tiny(); t=vary((1.2,.98,.7),.12); n=9; Q=[(r0*(1-.05*j)*math.cos(j*.8),r0+r0*(1-.05*j)*math.sin(j*.8),j*.0055) for j in range(n+1)]
        with here(x,z,a,y):
            for j in range(n): p0,p1=Q[j],Q[j+1]; [poly('wood_fine',[p0,p1,(p1[0],p1[1],p1[2]+.02),(p0[0],p0[1],p0[2]+.02)],[(0,j*.02),(0,j*.02+.02),(.02,j*.02+.02),(.02,j*.02)],[(ch,0,0)]*4,t if s>0 else mul(t,.8),(s*(p0[0]+p1[0]),s*(p0[1]+p1[1]-2*r0)+1e-4,0)) for s in (1,-1)]
    with here(-.95,-.12,.5,h): box('wood_fine',(-.05,.0,-.045),(.05,.13,.045),.012,(.72,.52,.38),1,dens=.7); tube('wood_fine',[(-.0,.065,.04),(.0,.06,.28)],.013,ASH,7)
    with here(.8,-.15,-.3,h): [tube('wood_fine',[(q*.05,.014,0),(q*.05+.01,.014,.32)],[.016,.013],vary(ASH,.15),7) for q in range(3)]
    with here(.72,.1,.8,h): slab('bronze',[(-.02,-.09),(.02,-.09),(.028,.06),(-.028,.06)],(0,.006,0),E1,E3,.006,STEEL,.0006); tube('wood_fine',[(0,.008,-.08),(0,.01,-.2)],[.012,.016],(.6,.43,.32),7)
    for x,s_,t in ((-.55,.3,0),(.1,.34,1)): basket(.2,.24,x,.306,-.05,(.8,.62,.44))
with hook(45.95,73.7,'+x',1.75): saw()
with hook(45.95,74.35,'+x',1.95):
    P_=pegrail(.5,3)
    for i in range(3):
        with moved(P_[i],-.02,.05): tube('wood_fine',[(0,.0,0),(0,-.12,0)],[.013,.015],vary((.62,.44,.32),.15),7); slab('bronze',[(-.008,-.3),(.008,-.3),(.009,-.12),(-.009,-.12)],(0,0,-.003),E1,E2,.006,vary(STEEL,.1),.0006,dens=.4)
for w,h,d,p in each('yokes'): # the place in the middle is for the pair that is out
    for x in (-w/2+.05,w/2-.05): timber((x,0,-d/2+.06),(x,h,-d/2+.06),.1,.09,vary(GW,.1),c=.014,up=E3,segs=3); timber((x,.05,-d/2+.06),(x,.05,d/2),.09,.09,vary(GW,.1),c=.014,segs=1)
    for y in (h-.1,.62): timber((-w/2,y,-d/2+.07),(w/2,y,-d/2+.07),.06,.12,vary(GW,.1),segs=4)
    for x in (-1.12,1.12): tube('wood_fine',[(x-.07,h-.1,-d/2+.08),(x-.07,h-.06,d/2-.06)],[.018,.015],ASH,7); tube('wood_fine',[(x+.07,h-.1,-d/2+.08),(x+.07,h-.06,d/2-.06)],[.018,.015],ASH,7)
    for x in (-.36,.36): tube('wood_fine',[(x,1.12,-d/2+.0),(x,1.16,d/2-.08)],[.019,.016],ASH,7)
    timber((-w/2,1.1,-d/2+.05),(w/2,1.1,-d/2+.05),.04,.09,vary(GW,.1),segs=4)
    for x,t in ((-1.12,(.7,.58,.46)),(1.12,(.62,.53,.45))):
        with moved(x,h-.83,.05):
            with rolled(math.pi/2+(.03 if x>0 else -.02)): neckyoke(1.36,t)
    for x in (-.72,.7):
        with moved(x,h-.06,.0): girth((.55,.4,.3),2)
for w,h,d,p in each('sacks'):
    for i,(x,z,a) in enumerate(((-.36,.2,.44),(.02,.22,.46),(.38,.18,.42),(-.2,-.2,.46),(.22,-.2,.46))):
        with here(x,z,i*1.3): grainsack(a,h*(.96 if i>2 else .78),vary((1,.92,.78),.1),i)
with hook(53.45,72.95,'-x',1.8): coil(0,-.22,.05,.19,axis=lambda p:(p[0],-.22+(p[2]-.05),.05+(p[1]+.22)*1.),turns=4,n=20,t=.014); nail((0,0,.02),E3,.014)
with hook(47.3,71,'+z',0):
    for x,a,f in ((-.8,.11,lambda:hayfork(1.7)),(.55,.1,lambda:broom(1.25))):
        with moved(x,0,.17):
            with lean(a): f()
with hook(47.3,71,'+z',1.75): [(nail((x,0,.02),E3,.012),basket(.17+.02*(x>0),.14,x,-.0,.0) if False else None) for x in (-.2,.2)]; X_=pegrail(.9,4); coil(X_[0],-.17,.05,.14,axis=lambda p:(p[0],-.17+(p[2]-.05),.05+(p[1]+.17)*1.),turns=3,n=20,t=.01); [tube('sacking',[(X_[2]+.02*q,.01,.05),(X_[2]+.03*q,-.35-.05*q,.05),(X_[2]+.035*q,-.6-.04*q,.055)],.006,vary((.85,.7,.5),.1),4) for q in (-1,0,1)]

# ================================================================ the cart shed
cl=limes((.92,.85,.73),MUDC,.6,341,3,.1,.3,.55); room_skin('carts',cl,{'E':[(72.6,.7,.7,.5),(75.6,1.9,.6,.4)],'W':[(72.1,.5,.6,.4),(76.9,1.8,.6,.45)],'S':[(56.6,.7,.9,.5),(60.9,2.1,.6,.35)]},size=SM,seed=340,lamps={'E':[(74.6,2.1)],'W':[(72.2,2.1)]},root=.9,least=.2,wavy=.012); ceiling('carts','x',1.0)
earth(edges('carts'),[(55.1,71,55.1,77),(56.7,71,56.7,77),(58.0,71,58.0,76),(59.7,71,59.7,76)],(.86,.78,.68),step=.5,seed=71,worn=(.72,.6,.48)); lantern(63.47,2.1,74.6,'-x',.26); lantern(53.93,2.1,72.2,'+x',.24)
for q in [p for p in SH['props'] if p.get('look')=='post' and 53<p['at'][0]<64 and p['at'][2]>70]: # the two posts of its open front
    w,h,d=q['size']
    with here(q['at'][0],q['at'][2]):
        stonebox((-.17,-.02,-.17),(.17,.16,.17),(.7,.63,.53),.03,('-y',),.006); timber((0,.16,0),(0,h,0),w-.02,d-.02,vary((.78,.68,.57),.1),c=.035,up=E3,segs=5,crook=.006,dens=.9)
        for s in (-1,1): timber((s*.08,2.3,0),(s*.56,h,0),.12,.12,vary((.78,.68,.57),.1),c=.016,up=E3,segs=2)
for w,h,d,p in each('wagon'): # the old cart: smaller, greyer, its shaft on the ground
    q=.86; A=.315; ca,sa=math.cos(A),math.sin(A)
    with here(0,.55,math.pi/2): # x points to the way out
        with pose(lambda v:(v[0]*q,v[1]*q,v[2]*q)):
            with pose(lambda v:(v[0]*ca+(v[1]-.6)*sa,.6-v[0]*sa+(v[1]-.6)*ca,v[2])): carts.body(1.0,2.55,.95,.27,True,carts.OLD,False,3,rows=6)
            for s in (1,-1):
                with here(0,s*.86,0 if s>0 else math.pi,.6): carts.wheel(carts.OLD,.35,4+s)
        with at(2.33,0) if False else here(2.2,0): lump('fieldstone',0,-.02,0,.12,(.8,.74,.64),.07,8)
def logpile(w,h,d):
    r_=random.Random(8); y=0; row=0; X0=-d/2
    for e in (-1,1): timber((e*(w/2-.12),0,-d/2+.05),(e*(w/2-.12),h,-d/2+.05),.08,.08,GW,up=E3,segs=2)
    R0=.088; nrow=int((h-.1)/(R0*1.74)); 
    for j in range(nrow):
        n=int(d/(2*R0))-(j%2)-(j*2//nrow)
        for i in range(n):
            z=-d/2+R0+(R0 if j%2 else 0)+i*2*R0; y=R0+j*R0*1.74; r=R0*r_.uniform(.82,1.04); o=r_.uniform(-.05,.05); L_=w/2-r_.uniform(.0,.07); hid=0<i<n-1 and j<nrow-1
            P=[(-L_+o,y,z),(o,y+r_.uniform(-.008,.008),z+r_.uniform(-.008,.008)),(L_+o,y,z)]; tube('bark',P,[r,r*.96,r*.92],vary((.85,.74,.62),.18),7 if hid else 9,.5,caps=False)
            for s,c,rr in ((-1,P[0],r),(1,P[2],r*.92)):
                m=9; ch=lib.k.chart(Z,.18,.18,.6); t=vary((1.05,.82,.56),.14); e=[(c[0],c[1]+rr*math.sin(a),c[2]+rr*math.cos(a)) for a in [k_*6.283/m for k_ in range(m)]]; [poly('wood_fine',[c,e[k_],e[(k_+1)%m]],[(.5,.5),(.5+.08*math.cos(k_*.7),.5+.08*math.sin(k_*.7)),(.5+.08*math.cos(k_*.7+.7),.5+.08*math.sin(k_*.7+.7))],[(ch,.09,.09),(ch,.09+.08*math.cos(k_*.7),.09+.08*math.sin(k_*.7)),(ch,.09+.08*math.cos(k_*.7+.7),.09+.08*math.sin(k_*.7+.7))],[mul(t,.72),mul(t,1.08),mul(t,1.08)],(s,0,0),False) for k_ in range(m)]
for w,h,d,p in each('logs'): logpile(w,h,d)
for w,h,d,p in each('baskets'):
    for x,z,n in ((-.7,-.1,4),(-.22,-.16,5),(.27,-.12,4),(.72,-.05,3),(-.45,.18,1)):
        n=min(n,int((h-.4)/.15)+1)
        for i in range(n):
            with here(x+rnd.uniform(-.012,.012),z,i*1.1+x,i*.15): picking_basket(False,seed=i+int(x*9)+20,inside=i>0,over=i<n-1)
with here(63.37,72.75,-math.pi/2,.59): # a spare wheel against the wall
    with lean(.09): carts.wheel((.8,.69,.55),.15,9)
with hook(53.9,73.2,'+x',1.75): X_=pegrail(1.2,4); coil(X_[0],-.22,.05,.19,axis=lambda p:(p[0],-.22+(p[2]-.05),.05+(p[1]+.22)*1.),turns=4,n=20,t=.014); coil(X_[2],-.18,.05,.15,axis=lambda p:(p[0],-.18+(p[2]-.05),.05+(p[1]+.18)*1.),turns=3,n=20,t=.011,tint=(.6,.48,.36)); [None for _ in ()]
with hook(53.9,75.6,'+x',0):
    for x,a,f in ((-.3,.08,lambda:tube('wood_beam',[(0,0,0),(.01,1.1,.01),(0,2.3,0)],[.05,.045,.035],GW,8,.6)),(.05,.07,lambda:tube('bark',[(0,0,0),(-.012,1.0,.01),(0,2.1,0)],[.045,.04,.03],(.85,.74,.62),8,.6))):
        with moved(x,0,.22):
            with lean(a): f()
with at(58.05,77.62): pot('pot',0,0,0,1.15,DARKCLAY); tube('wood_fine',[(.02,.06,.0),(.1,.36,.03)],[.01,.008],(.4,.3,.24),6)
blades([(rnd.uniform(54.1,63.3),.008,rnd.uniform(71.2,77.6)) for _ in range(120)],(.08,.24)); blades([(rnd.uniform(46.2,53),.008,rnd.uniform(71.2,77.2)) for _ in range(50)],(.06,.18))
finish()
