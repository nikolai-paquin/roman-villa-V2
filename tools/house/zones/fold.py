"""The shepherd's corner of the pasture: a pen of woven hazel hurdles set in the open ground, trodden straw, and beside it a lean-to of poles and reeds with his bed, his log, his fire and the morning's cheeses hung to drain."""
from garden import *
from gear import panpipe,mattock
handmade(); lightmap(512); rnd.seed(33); G=height
HAZEL=((.78,.66,.52),(.62,.53,.43),(.86,.68,.48),(.55,.48,.41),(.7,.62,.52)); POLE=(.72,.62,.5)
# ---------------------------------------------------------------- hurdles
def hurdle(p,q,seed,top=1.1,sag=0.,out=1,loose=False):
    """One woven panel from p to q (x,z): ten upright rods, split hazel wound in and out, turned back round the last rod at each side."""
    r=random.Random(seed); L=math.dist(p,q); u=((q[0]-p[0])/L,(q[1]-p[1])/L); n=(-u[1],u[0]); g0,g1=G(*p),G(*q); W=lambda a,y,o=0.:(p[0]+u[0]*a+n[0]*(o+bulge(a,y)),g0+(g1-g0)*a/L+y,p[1]+u[1]*a+n[1]*(o+bulge(a,y))); ph=r.uniform(-1,1); bulge=lambda a,y:.022*ph*math.sin(math.pi*a/L)*y+.012*math.sin(a*2.1+seed); m=max(6,round(L/.205)); S_=[.03+(L-.06)*i/(m-1)+(r.uniform(-.012,.012) if 0<i<m-1 else 0) for i in range(m)]
    for i,a in enumerate(S_): e=i in (0,m-1); h=top+r.uniform(-.02,.07)+.03*e; tube('bark' if r.random()<.7 else 'wood_fine',[W(a,-.12),W(a+r.uniform(-.012,.012),top*.5),W(a+r.uniform(-.015,.015),h)],[.0185,.017,.0145] if e else [.0145,.013,.0115],vary(r.choice(HAZEL),.15),5,.35)
    F=lib.k.chart(Z,L+.1,top+.1,.8); B=lib.k.chart(Z,L+.1,top+.1,.8); y=.035+r.uniform(0,.02); j=0
    while y<top-.03:
        th=r.uniform(.0125,.0175); mat='bark' if r.random()<.55 else 'wood_fine'; tt=vary(r.choice(HAZEL),.2); tt=mix(tt,(.42,.42,.34),.5*clamp(1-y/.25)*r.random()); a0=0 if r.random()<.75 else r.randrange(1,3); a1=m-1 if r.random()<.75 else m-1-r.randrange(1,3); s=1 if j%2 else -1; su,sv=SCALE[mat]; uo=r.random()*3; P=[]; dy=r.uniform(-.006,.006)
        for i in range(a0,a1+1): P.append((S_[i],y+dy*(i-a0)/m+r.uniform(-.003,.003)-sag*math.sin(math.pi*S_[i]/L),s*(1 if i%2 else -1)*.0215))
        for e in (0,-1): # ends turned round the outer rod, or left sticking out
            a,yy,o=P[e]; k_=-1 if e==0 else 1; edge=(a0==0) if e==0 else (a1==m-1); x_=(a+k_*(.032 if edge else r.uniform(.03,.09)),yy+(.012 if edge else r.uniform(-.01,.015)),0 if edge else o*1.6); P.insert(0,x_) if e==0 else P.append(x_)
        for (a,yy,o),(b,yb,ob) in zip(P,P[1:]):
            for side,ch in ((1,F),(-1,B)):
                for v in (1,-1): poly(mat,[W(a,yy+v*th,o),W(b,yb+v*th,ob),W(b,yb,ob+side*.0095),W(a,yy,o+side*.0095)],[((uo+a)/su,.02*v),((uo+b)/su,.02*v),((uo+b)/su,0),((uo+a)/su,0)],[(ch,clamp(a+.05,0,L+.1),yy+v*th+.03),(ch,clamp(b+.05,0,L+.1),yb+v*th+.03),(ch,clamp(b+.05,0,L+.1),yb+.03),(ch,clamp(a+.05,0,L+.1),yy+.03)],mul(tt,1.04 if v>0 else .8),(n[0]*side,v*.75,n[1]*side))
        y+=th*2*r.uniform(.72,.86)+(r.uniform(.012,.03) if r.random()<.07 else 0); j+=1
    if r.random()<.75: # a tuft of wool caught on it
        for _ in range(r.randint(1,3)): a=r.uniform(.1,L-.1); c=W(a,r.uniform(.3,.8),.028*r.choice((-1,1))); lathe('wool',[(0,-.02),(.012,-.012),(.017,.002),(.009,.018),(0,.03)],(0,0,0),6,(1.2,1.12,.95),lambda t,i:1+.3*math.sin(3*t+i),axis=lambda p,c=c:(c[0]+p[0],c[1]+p[1]*1.6-.01,c[2]+p[2]),dens=.4)
def stake(x,z,seed,h=1.28): # rammed in, its head split by the mallet, two rings of twisted withy over the hurdle's end rods
    r=random.Random(seed); y=G(x,z); d,e=r.uniform(-.03,.03),r.uniform(-.03,.03); R=r.uniform(.03,.038); hh=h+r.uniform(-.06,.09); tube('bark',[(x,y-.15,z),(x+d*.5,y+hh*.5,z+e*.5),(x+d,y+hh,z+e)],[R*1.1,R,R*.9],vary(POLE,.16),7,.7); lathe('wood_fine',[(R*.9,0),(R*.98,.012),(R*.8,.03),(0,.034)],(x+d,y+hh-.002,z+e),8,vary((.95,.8,.62),.1),lambda t,i:1+.12*math.sin(3*t+seed),dens=.4)
    for yy in (.34,.86): q=yy/hh; tube('bark',[(x+d*q+(R+.034)*math.cos(t),y+yy+.012*math.sin(2*t+seed),z+e*q+(R+.034)*math.sin(t)) for t in [TAU*i/9 for i in range(9)]],.0065,vary((.72,.52,.36),.15),4,.4,closed=True)
n_=0
for p in props('hurdle'):
    (x,_,z),(w,h,d)=p['at'],p['size']; along=w>d; L=max(w,d); m=max(1,round(L/1.85)); at_=lambda a:(x-L/2+a,z) if along else (x,z-L/2+a)
    for i in range(m): a,b=L*i/m+.035,L*(i+1)/m-.035; hurdle(at_(a),at_(b),n_*7+3,sag=.03 if n_%5==2 else 0.); n_+=1
    for i in range(m+1):
        X_=at_(L*i/m); corner=i in (0,m); X_=(X_[0]+(0 if along else .045*(-1 if x<40 else 1)),X_[1]+(.045*(-1 if z<95 else 1) if along else 0)) if not corner else X_; along and corner and x<41 and i==0 and None; stake(X_[0],X_[1],n_*11+i,1.28 if not corner else 1.36)
stake(46.1,96.2,92,1.42); _G,G=G,lambda x,z:0.
with on('foldgate'): hurdle((0,.09),(0,2.14),91) # the one that closes the gap: a loose piece that turns on the tall stake; the page swings it
G=_G; json.dump(dict(foldgate=(46.1,G(46.1,95.2),96.2,math.pi)),open(OUT+'/place.json','w'))
tube('sacking',[(46.12+.05*math.cos(t),G(46.1,96.2)+1.0+.01*math.sin(t*2),96.24+.06*math.sin(t)) for t in [TAU*i/9 for i in range(9)]],.008,(.85,.7,.5),5,.5,closed=True)
# ---------------------------------------------------------------- straw trodden into the ground, deepest out of the wind; dung; a little hay along the hurdles
IN=lambda x,z:min(x-35.12,45.88-x,z-91.12,98.88-z); deep=lambda x,z:min(IN(x,z)*1.6-.02,(fbm(x,z,1.7,41)-.47)*1.2+.4*(noise(x,z,.5,43)-.5)+.34*clamp(1-IN(x,z)/1.6)-.95*clamp(1-math.hypot(x-46.1,z-95.1)/2.6)+.1)
def litter(rect,f,mat,tint,thick,step=.55,dens=1.,seed=0):
    top=lambda x,z:G(x,z)+thick*clamp(f(x,z)/.3)**.6*(.8+.4*noise(x,z,.3,seed+5))-.04*(1-clamp(f(x,z)/.13)); ground(rect,[(mat,f,tint)],top,step,dens,lambda x,z:step/2 if abs(f(x,z))<.16 else 9)
STR=lambda x,z:mix(mul(mix((1.12,1.0,.74),(.72,.6,.42),clamp(fbm(x,z,1.1,45)*2.2-.6)),.78+.42*noise(x,z,.36,46)),(.5,.4,.28),.7*clamp(1-deep(x,z)/.16))
litter((35.1,91.1,10.8,7.8),deep,'straw',STR,.045)
S_=[]
while len(S_)<1500:
    x,z=35.2+10.6*rnd.random(),91.2+7.6*rnd.random()
    if deep(x,z)>-.1 or rnd.random()<.15: S_.append((x,G(x,z)+.02+.03*clamp(deep(x,z)/.3),z))
blades(S_,(.08,.3),lift=.006,tilt=.2)
for x,z in [(46+rnd.uniform(-.6,1.9),94.2+rnd.random()*1.7) for _ in range(130)]: S_=[(x,G(x,z)+.012,z)]; blades(S_,(.06,.22))
pc=speck(.5,.5)
for _ in range(46): # droppings, in little drifts
    cx,cz=35.5+10*rnd.random(),91.5+7*rnd.random()
    for _ in range(rnd.randint(4,9)): x,z=cx+rnd.gauss(0,.05),cz+rnd.gauss(0,.05); y=G(x,z)+.026+.03*clamp(deep(x,z)/.3); a=rnd.uniform(0,3); c,s=.0075*math.cos(a),.0075*math.sin(a); t=vary((.16,.125,.085),.2); T_=(x,y+.009,z); B_=[(x-c,y,z-s),(x+s*.7,y,z-c*.7),(x+c,y,z+s),(x-s*.7,y,z+c*.7)]; [poly('stucco',[B_[i],B_[(i+1)%4],T_],[(0,0),(.1,0),(.1,.1)],[(pc,.2,.2)]*3,t,S(K(V(B_[i],B_[(i+1)%4]),.5),(x,y-.004,z))) for i in range(4)]
# ---------------------------------------------------------------- the lean-to
BX,BZ=50.,91.; g=G(BX,BZ); ROOFY=lambda z:g+1.80+(z-90.15)*.2; ROW=lambda x,z,o=0.:(x,ROOFY(z)+o,z)
for p in props('leantopost'):
    x,_,z=p['at']; y=G(x,z); d=rnd.uniform(-.02,.02); tube('bark',[(x,y-.12,z),(x+d,y+.95,z+.01),(x,ROOFY(z)-.03,z)],[.062,.056,.05],vary(POLE,.1),9,1.); s=1 if x>50 else -1 # a forked trunk
    for e in (-1,1): tube('bark',[(x,ROOFY(z)-.13,z),(x+.0,ROOFY(z)-.05,z+e*.055),(x,ROOFY(z)+.05,z+e*.085)],[.036,.03,.02],POLE,6,.7)
for x in (48.86,51.14): z=91.74; y=G(x,z); tube('bark',[(x,y-.12,z),(x+rnd.uniform(-.03,.03),y+1.,z-.01),(x,ROOFY(z)-.05,z)],[.043,.038,.034],vary(POLE,.12),8,1.); [tube('bark',[(x,ROOFY(z)-.12,z),(x+e*.0,ROOFY(z)+.04,z+e*.075)],[.026,.016],POLE,5,.6) for e in (-1,1)]
for z,r_ in ((90.4,.044),(91.74,.038)): tube('bark',[ROW(48.62,z,-.02),ROW(50,z,-.045),ROW(51.38,z,-.015)],[r_,r_*.94,r_*.82],vary(POLE,.1),8,1.); [lash(ROW(x,z,-.03),(0,1,0),(0,0,1),.1,.1,3,.0065,(.85,.7,.5),along=E1) for x in (48.9,51.1)]
for i in range(8): x=48.76+i*.355; tube('bark',[ROW(x+rnd.uniform(-.02,.02),90.12,.03),ROW(x,91,.018),ROW(x+rnd.uniform(-.02,.02),91.9,.03)],[.024,.021,.017],vary(POLE,.16),6,.8)
for i in range(6): z=90.25+i*.31; tube('wood_fine',[ROW(48.68,z,.055),ROW(50,z,.05),ROW(51.32,z,.055)],.0095,vary((1.,.84,.6),.12),5,.6)
def reedcoat(a0,a1,z0,z1,lift,seed,thick=.04): # bundles laid side by side, the upper row over the lower
    r=random.Random(seed); n=round((a1-a0)/.115); L=z1-z0; ch=lib.k.chart(Z,a1-a0,L,1.); cu=lib.k.chart(Z,a1-a0,L,.9); su,sv=SCALE['thatch']; m=3
    for i in range(n):
        c=a0+(a1-a0)*(i+.5)/n; w=(a1-a0)/n*.62; e0,e1=r.uniform(-.05,.03),r.uniform(-.03,.05); t=vary((.92,.84,.72),.16); uo=r.random(); pf=[(-w,-.004),(-w*.55,thick*.75),(0,thick),(w*.55,thick*.75),(w,-.004),(w*.5,-.014),(-w*.5,-.014)]
        for k_ in range(m):
            q0,q1=[z0+e0+(L+e1-e0)*k_/m,z0+e0+(L+e1-e0)*(k_+1)/m]; f=lambda z:lift*(1 if 1 else 0)
            for j in range(7):
                (a,b),(c_,d_)=pf[j],pf[(j+1)%7]; under=j>=4; P_=[ROW(c+a,q0,b+lift),ROW(c+a,q1,b+lift),ROW(c+c_,q1,d_+lift),ROW(c+c_,q0,d_+lift)]; H=cu if under else ch; lm=[(H,clamp(c+v-a0,0,a1-a0),clamp(q-z0,0,L)) for v,q in ((a,q0),(a,q1),(c_,q1),(c_,q0))]; poly('thatch',P_,[((c+a)/su+uo,q0/sv),((c+a)/su+uo,q1/sv),((c+c_)/su+uo,q1/sv),((c+c_)/su+uo,q0/sv)],lm,mul(t,.62 if under else .86+.2*noise(c,q0,.5,seed)),((a+c_)*6,b+d_ if not under else -1,0))
        for q,s_ in ((z0+e0,-1),(z0+L+e1,1)): spikes([(ROW(c+r.uniform(-w,w),q-s_*.02,lift+r.uniform(0,thick)),(r.uniform(-.12,.12),-.08+.2*s_*.5,s_)) for _ in range(9)],.12,(.05,.17),.0052,droop=.8)
reedcoat(48.68,51.32,90.08,91.2,.062,1); reedcoat(48.66,51.34,90.95,91.94,.094,2)
for z in (90.45,90.98,91.55): tube('wood_fine',[ROW(48.62,z,.125 if z<90.9 else .15),ROW(50,z,.13 if z<90.9 else .155),ROW(51.38,z,.125 if z<90.9 else .15)],.013,vary(POLE,.1),5,.6) # poles that hold the reeds down
def screen(p,q,y1f,seed,gap=0): # reeds stood side by side and sewn to two rails
    r=random.Random(seed); L=math.dist(p,q); u=((q[0]-p[0])/L,(q[1]-p[1])/L); n=(-u[1],u[0]); W=lambda a,y,o=0.:(p[0]+u[0]*a+n[0]*o,G(p[0]+u[0]*a,p[1]+u[1]*a)+y,p[1]+u[1]*a+n[1]*o); k_=round(L/.02); chs=[lib.k.chart(Z,L,1.9,.8) for _ in (0,1)]; su,sv=SCALE['straw']
    for i in range(k_):
        if r.random()<.05: continue
        a=L*(i+.5)/k_+r.uniform(-.004,.004); w=r.uniform(.008,.0125); h=y1f(a/L)-r.uniform(.0,.09); d=r.uniform(-.012,.012); t=vary(r.choice(((1.08,.94,.68),(.92,.8,.58),(1.16,1.,.7),(.8,.72,.54))),.14); uo=r.random()
        for sd,ch in ((1,chs[0]),(-1,chs[1])):
            for v in (-1,1): poly('straw',[W(a+v*w,.0),W(a+d+v*w*.8,h),W(a+d,h,sd*w*.85),W(a,.0,sd*w)],[(uo,0),(uo,h/sv),(uo+.012,h/sv),(uo+.012,0)],[(ch,clamp(a+v*w,0,L),0),(ch,clamp(a+d,0,L),h),(ch,clamp(a+d,0,L),h),(ch,clamp(a,0,L),0)],[mul(t,.7),t,t,mul(t,.7)],(n[0]*sd+u[0]*v*.8,0,n[1]*sd+u[1]*v*.8))
    for y in (.35,1.05,1.6): tube('wood_fine',[W(-.04,y,-.024),W(L*.5,y+.012,-.026),W(L+.04,y,-.024)],.0125,vary(POLE,.12),5,.6); tube('sacking',[W(L*i/24,y+.012*(1 if i%2 else -1),.016) for i in range(25)],.0035,(.82,.68,.5),3,.4,caps=False)
screen((48.9,90.36),(51.1,90.36),lambda t:1.76,5); screen((48.84,91.62),(48.84,90.46),lambda t:1.98-.2*t,6)
# his bed: straw between two logs, sacking over it, the brown blanket he was wrapped in
for w,h,d,p in each('foldbed'):
    with at(0,0,math.pi/2): cot(d,h-.02,w,(.4,.235,.12),1,state='thrown',seed=4,wood=(.68,.58,.46),pil=(.82,.74,.62))
    spikes([((rnd.uniform(-w/2+.05,w/2-.05),h-.13+rnd.uniform(-.03,.02),s*(d/2-.03)),(rnd.uniform(-.4,.4),-.1,s)) for s in (-1,1) for _ in range(70)],.4,(.06,.2),.005)
blades([(x,G(x,z)+.012,z) for x,z in [(50+rnd.gauss(0,.8),91.55+rnd.gauss(0,.35)) for _ in range(260)]],(.06,.24))
bare=lambda x,z:.62-math.hypot((x-51.2)/3.6,(z-93.1)/2.6)**1.5*.8+.5*(fbm(x,z,.8,81)-.5)+.2*(noise(x,z,.3,82)-.5)
litter((47.6,90.4,7.2,5.8),bare,'dirt',lambda x,z:mix(mul((1.0,.86,.66),.76+.42*fbm(x,z,.6,83)),(.6,.58,.42),.6*clamp(1-bare(x,z)/.2)),.026,.5,.9,9)
# a line under the front pole: three rush baskets of new cheese, whey dripping, a goatskin of water, his cloak; the pail under them
F=lambda x:ROW(x,91.74,-.05); by=ROOFY(91.74)-.09
def cheese(x,L,r_=.075,full=True):
    y=by-L; [tube('sacking',[(x,by+.04,91.74),(x,y+.12,91.76),(x+r_*math.cos(t),y,91.76+r_*math.sin(t))],.0028,(.85,.72,.5),3,.4,caps=False) for t in (.4,2.5,4.6)]; h=.1; k_=15; [tube('straw',[(x+R_*math.cos(t)*(1+.03*((e+j)%2)),y-h+h*j/8,91.76+R_*math.sin(t)*(1+.03*((e+j)%2))) for e,t in [(e,TAU*e/k_) for e in range(k_)]],.0068,vary((.95,.84,.52),.14),3,.4,closed=True) for j,R_ in ((j,r_*(.74+.26*(j/8)**.6)) for j in range(9))]
    lathe('stucco',[(0,-h*.96),(r_*.7,-h*.95),(r_*.9,-h*.2),(r_*.8,.004),(0,.012)],(x,y-.012,91.76),14,(1.12,1.08,.98),dens=.6)
cheese(49.32,.42); cheese(49.56,.5,.068); cheese(49.79,.4,.08)
def skinbag(x,z,y): # a whole kidskin, hair side out, tied at the neck; its legs make the sling
    H_=lambda t,i:1+.16*math.cos(2*t)+.06*math.sin(3*t+i*.7)+.03*math.sin(7*t+i*1.9); lathe('leather',[(0,-.37),(.03,-.365),(.066,-.33),(.088,-.27),(.094,-.2),(.084,-.13),(.058,-.07),(.028,-.025),(.013,-.004),(.017,.016),(.022,.03),(0,.03)],(x,y,z),20,(.62,.56,.5),H_,dens=1.,tints=[mul((.62,.56,.5),q) for q in (.6,.7,.8,.95,1.1,.9,1.05,.8,.5,.7,.9,.8)]); tube('sacking',[(x+.018*math.cos(t),y-.005+.003*math.sin(2*t),z+.018*math.sin(t)) for t in (0,1.2,2.5,3.8,5.)],.0045,(.85,.7,.5),4,.4,closed=True)
    for s in (-1,1): tube('leather',[(x+s*.07,y-.12,z),(x+s*.098,y-.05,z+.012),(x+s*.06,y+.06,z+.004),(x+s*.012,y+.17,z)],[.02,.013,.0095,.008],(.56,.5,.45),6,.6); tube('leather',[(x+s*.055,y-.32,z),(x+s*.085,y-.37,z+.01),(x+s*.09,y-.43,z+.012)],[.018,.012,.007],(.5,.45,.4),6,.6)
skinbag(50.55,91.76,by-.2); tube('sacking',[(50.55,by+.05,91.74),(50.55,by-.04,91.76)],.005,(.8,.66,.48),4)
horn(49.98+.02,by-.56,91.76,by+.05,False)
with at(51.14,91.8,0,by-.22): nail((0,.02,.0),E3,.01); hung(.4,.98,(.44,.27,.145),'wool',4,z=.03,seed=8,hem=(.6,.4,.22))
with at(48.86,91.8,0,g+1.3): tube('sacking',[(0,.1,.02),(0,.02,.03)],.003,(.8,.65,.45),4); panpipe(0,-.08,.03)
def pail(x,z,r=.13,h=.24,fill=None): # staves bound with split withies, one stave left long to carry it by
    y=G(x,z)+.012; T_=(.98,.82,.62)
    for i in range(12):
        a0,a1=TAU*(i+.04)/12,TAU*(i+.96)/12; hh=h+(.09 if i==0 else rnd.uniform(-.004,.003)); t=vary(T_,.12); ch=lib.k.chart(Z,.08,hh,.8); R=lambda a,e,yy:(x+(r+e+.022*yy/h)*math.cos(a),y+yy,z+(r+e+.022*yy/h)*math.sin(a)); am=(a0+a1)/2
        for e,s in ((0,1),(-.014,-1)): poly('wood_fine',[R(a0,e,0),R(a1,e,0),R(a1,e,hh),R(a0,e,hh)],[(i*.13,0),(i*.13+.07,0),(i*.13+.07,hh),(i*.13,hh)],[(ch,0,0),(ch,.08,0),(ch,.08,hh),(ch,0,hh)],t if s>0 else mul(t,.8),(s*math.cos(am),0,s*math.sin(am)))
        poly('wood_fine',[R(a0,0,hh),R(a1,0,hh),R(a1,-.014,hh),R(a0,-.014,hh)],[(0,0),(.05,0),(.05,.01),(0,.01)],[(ch,.04,hh)]*4,mul(t,1.1),E2)
    lathe('wood_fine',[(0,.03),(r-.01,.03)],(x,y,z),16,mul(T_,.7),dens=.5); [tube('bark',[(x+(r+.006+.022*yy/h)*math.cos(t),y+yy,z+(r+.006+.022*yy/h)*math.sin(t)) for t in [TAU*i/16 for i in range(16)]],.0065,(.68,.5,.35),4,.5,closed=True) for yy in (.045,.06,.19,.205)]
    if fill: lathe('stucco',[(r+.004,h*.7),(0,h*.7)],(x,y,z),16,fill,dens=.6)
pail(49.55,91.95,fill=(1.18,1.14,1.04)); pail(49.98,92.12,.1,.17); blades([(49.6+rnd.gauss(0,.2),G(49.6,91.9)+.02,92.+rnd.gauss(0,.15)) for _ in range(30)],(.05,.14))
with at(48.62,91.6,.0,G(48.62,91.6)):
    with lean(-.0,.12): staff(1.62,tint=(.7,.55,.4)); tube('wood_fine',[(0,1.6,0),(.004,1.68,0),(-.03,1.75,0),(-.08,1.76,0),(-.115,1.71,0),(-.1,1.66,0)],[.014,.0135,.013,.012,.011,.008],(.72,.56,.4),7,.6) # his crook
# ---------------------------------------------------------------- the log
for w,h,d,p in each('foldlog'):
    r=random.Random(3); n=13; m=16; R=.2; ch=lib.k.chart(Z,w,TAU*R,1.); su,sv=SCALE['bark']; P={}
    for i in range(n+1):
        for j in range(m): t=TAU*j/m; x=-w/2+w*i/n; f=1+.07*math.sin(2*t+x*1.4)+.05*(fbm(x*2+math.cos(t)*2,math.sin(t)*2,.7,5)-.5)*2-.1*(i==0); y,zz=.215+R*f*math.sin(t),R*f*math.cos(t)*.98; P[i,j]=(x+(.02*math.sin(3*t) if i in (0,n) else 0),min(y,h-.03+.012*noise(x*2,zz*4,.5,8)),zz) # its top worn flat by sitting
    for i in range(n):
        for j in range(m): I=[(i,j),(i+1,j),(i+1,(j+1)%m),(i,(j+1)%m)]; A_=[P[q] for q in I]; t=TAU*(j+.5)/m; flat_=min(a[1] for a in A_)>h-.05; mat='oldwood' if flat_ else 'bark'; su,sv=SCALE[mat]; poly(mat,A_,[(a[0]/su,(q*TAU*R/m)/sv) for a,q in zip(A_,(j,j,j+1,j+1))],[(ch,a[0]+w/2,q*TAU*R/m) for a,q in zip(A_,(j,j,j+1,j+1))],[mul((1.0,.84,.66) if flat_ else (.78,.68,.56),.75+.45*noise(a[0],a[1]+a[2],.3,9)) for a in A_],(0,.0+math.sin(t),math.cos(t)) if not flat_ else E2)
    for e,s in ((0,-1),(n,1)): # sawn ends with their rings
        rc=lib.k.chart(Z,.5,.5,1.)
        for k_,(q0,q1) in enumerate(((0,.2),(.2,.4),(.4,.58),(.58,.76),(.76,.9),(.9,1.))): c=(P[e,0][0],.21,0); [poly('wood_fine',[V(c,K(S(P[e,j%m],c),q)) for j,q in ((j,q0),(j,q1),(j+1,q1),(j+1,q0))][(1 if q0==0 else 0):],[(q*3,j*.02) for j,q in ((j,q0),(j,q1),(j+1,q1),(j+1,q0))][(1 if q0==0 else 0):],[(rc,.25+.22*q*math.cos(TAU*j/m),.25+.22*q*math.sin(TAU*j/m)) for j,q in ((j,q0),(j,q1),(j+1,q1),(j+1,q0))][(1 if q0==0 else 0):],mul((.92,.74,.54),(.95,.78,.98,.8,1.,.6)[k_]),(s,0,0)) for j in range(m)]
    tube('bark',[(.32,.3,.12),(.37,.36,.24),(.4,.4,.28)],[.05,.04,.034],(.76,.66,.54),8,.8); lathe('wood_fine',[(0,0),(.03,0)],(0,0,0),8,(.95,.78,.58),axis=lambda p:(.4+p[0]*.8,.402+p[2]*.5,.283+p[1]-p[2]*.5),dens=.4)
    [lump('fieldstone',x,.02,z,.09,vary((.9,.84,.74),.1),.1) for x,z in ((-.42,.17),(-.44,-.16),(.45,.17),(.43,-.18))]
    with at(-.3,.0,.25,h-.022): heap('wool',.27,.215,.05,lambda x,y,z:mul((1.15,1.03,.8),.72+.55*noise(x,z,.06,4)),n=(7,22),seed=2,bump=.55,dens=1.2,p=3.) # a fleece to sit on
# ---------------------------------------------------------------- the fire: a ring of blackened stones, grey ash, ends of sticks, the pot he cooks in
FX,FZ=53.,95.; fy=G(FX,FZ); ash=lambda x,z:.0+math.hypot(x-FX,z-FZ)
r=random.Random(12); ch=lib.k.chart(Z,1.6,1.6,1.4); rr=[0,.07,.14,.21,.28,.38,.5,.64]; m=22; A_T=lambda q,x,z:mix(mul((.62,.59,.55),.55+.7*noise(x,z,.1,6)),(.09,.08,.075),clamp(clamp((q-.16)/.2)*.8*clamp(.4+noise(x,z,.16,7))+.7*clamp(noise(x,z,.09,17)*2.4-1.5))) if q<.4 else mix((.16,.14,.12),(.7,.6,.46),clamp((q-.4)/.2))
for (a,b) in zip(rr,rr[1:]):
    for j in range(m): Q=[(q,TAU*k_/m) for q,k_ in ((a,j),(b,j),(b,j+1),(a,j+1))][(1 if a==0 else 0):]; X_=[(FX+q*math.cos(t),FZ+q*math.sin(t),q) for q,t in Q]; Y_=lambda x,z,q:G(x,z)+.055*max(0,1-(q/.42)**2)+.012*(noise(x,z,.11,9)-.5)+.03-.05*(q>.6); poly('dirt' if a>=.38 else 'limewash',[(x,Y_(x,z,q),z) for x,z,q in X_],[(x/2,z/2) for x,z,q in X_],[(ch,x-FX+.8,z-FZ+.8) for x,z,q in X_],[A_T(q,x,z) for x,z,q in X_],E2)
for i in range(10): a=TAU*i/10+r.uniform(-.1,.1); x,z=FX+.44*math.cos(a),FZ+.44*math.sin(a); lump('marble',x,G(x,z)+.02,z,r.uniform(.075,.11),vary(r.choice(((.36,.32,.28),(.62,.55,.46),(.22,.2,.18))),.15),r.uniform(.09,.15),seg=9,rough=.11)
for i in range(9): a=r.uniform(0,TAU); l=r.uniform(.2,.44); q=r.uniform(.02,.1); x,z=FX+q*math.cos(a+1.5),FZ+q*math.sin(a+1.5); e=(FX+l*math.cos(a),fy+r.uniform(.07,.12),FZ+l*math.sin(a)); tube('bark',[(x,fy+.07,z),K(V((x,fy+.07,z),e),.5)],[.011,.015],(.1,.09,.085),5,.6); tube('bark',[K(V((x,fy+.07,z),e),.5),e],[.015,.017],vary((.62,.54,.44),.15),5,.6)
for _ in range(26): a,q=r.uniform(0,TAU),r.uniform(.05,.3); x,z=FX+q*math.cos(a),FZ+q*math.sin(a); s=r.uniform(.012,.026); lump('stucco',x,G(x,z)+.08*(1-q/.42)+.028,z,s,vary((.09,.08,.075),.2),s*1.1,seg=5)
with at(FX+.12,FZ-.06,.4,fy+.1): lathe('stucco',[(0,.0),(.07,.004),(.105,.05),(.112,.1),(.09,.15),(.078,.165),(.1,.185),(.094,.188),(.07,.165),(.08,.14),(.0,.05)],(0,0,0),20,(.3,.24,.2),dens=.9,tints=[(.05,.045,.04),(.05,.045,.04),(.06,.05,.045),(.09,.07,.055),(.2,.12,.08),(.32,.18,.11),(.4,.23,.15),(.38,.22,.14),(.16,.1,.07),(.1,.07,.05),(.12,.08,.05)]); tube('wood_fine',[(.03,.06,0),(-.09,.24,.05)],[.008,.007],(.8,.62,.45),5,.5)
with at(FX+.95,FZ+.35,.5): # sticks for tonight
    for i in range(22): x,y=r.uniform(-.13,.13),.02+.028*(i//6); l=r.uniform(.28,.44); y0=G(FX+.95,FZ+.35); tube('bark',[(-l+r.uniform(-.05,.05),y0+y+r.uniform(-.01,.02),x+r.uniform(-.03,.03)),(0,y0+y+.01,x),(l,y0+y+r.uniform(-.01,.02),x+r.uniform(-.03,.03))],[.014,.013,.009],vary(r.choice(HAZEL),.2),5,.6)
with at(52.42,93.35,.5,G(52.42,93.35)): lathe('wood_fine',[(0,.0),(.05,0),(.085,.03),(.1,.065),(.094,.066),(.075,.03),(0,.014)],(0,0,0),18,(.86,.64,.44),dens=.8); pot('jug',.24,.0,.06,.95,(1.,.84,.68))
# no grass of its own here: the page draws the living grass of the pasture right up to it
finish()
