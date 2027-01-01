"""The farmyard, seen from the road: gate, yard ground, the house front, hay store and lodge, and the outer walls of the farm."""
from farm import *
W0=(1.,.95,.86); MUDC=(.58,.44,.31); TIMB=(.66,.54,.44); GREY=(.82,.75,.66); DADO=(.47,.12,.085); MUST=(.2,.05,.085)
for r in ('yard','gate','hay','lodge','outside'): finish_room(r,[],floor=None if r in ('yard','gate','outside') else 'dirt',floor_tint=(.92,.84,.74),ceil=None,frame='wood' if r in ('hay','lodge') else None,sill='wood_boards',jamb=('limewash',(.9,.84,.73)))
rnd.seed(39)

# ================================================================ the ground: one skin over the whole yard
def spline(P,n=14):
    P=[P[0]]+list(P)+[P[-1]]; o=[]
    for i in range(1,len(P)-2):
        a,b,c,d=[np.array(p,float) for p in P[i-1:i+3]]
        for t in np.linspace(0,1,n,endpoint=False): o.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    return o+[tuple(P[-2])]
# the way of the carts: in through the gate to the press-room door, round and out again; and a lesser one to the cart shed
IN=spline([(29.5,56.1),(35,56.1),(41.5,55.0),(48,51.6),(53.6,47.4),(58.4,43.6),(62.6,41.75)]); OUT_=spline([(60.8,42.2),(61.2,45.2),(59.6,48.6),(55.2,51.7),(49,54.3),(42.5,56.8),(36,56.3),(29.5,55.8)]); SHED=spline([(35,56.4),(41,58.6),(47.5,62.3),(53,66.2),(57.6,68.9),(58.7,71)])
def wheels(L,g=.86):
    r=[[],[]]
    for i,p in enumerate(L):
        a,b=L[max(0,i-1)],L[min(len(L)-1,i+1)]; d=math.dist(a,b) or 1; n=(-(b[1]-a[1])/d,(b[0]-a[0])/d); [r[j].append((p[0]+n[0]*s*g,p[1]+n[1]*s*g)) for j,s in enumerate((-1,1))]
    return r
X0,Z0,ST=29.,40.,.1; NX,NZ=361,316; GX,GZ=np.meshgrid(X0+np.arange(NX)*ST,Z0+np.arange(NZ)*ST,indexing='ij')
def dist(L):
    d=np.full((NX,NZ),99.)
    for (a,b),(c,e) in zip(L,L[1:]):
        l=(c-a)**2+(e-b)**2 or 1e-9; t=np.clip(((GX-a)*(c-a)+(GZ-b)*(e-b))/l,0,1); d=np.minimum(d,np.hypot(GX-a-(c-a)*t,GZ-b-(e-b)*t))
    return d
RUT=np.min([dist(w)+j for L,j in ((IN,0),(OUT_,0.02),(SHED,.05)) for w in wheels(L)],0); WAY=np.min([dist(IN),dist(OUT_),dist(SHED)+.5],0)
FEET=np.min([dist(spline(q)) for q in ([(48,40.6),(49,46),(53,55),(56,62)],[(34.8,43),(38,49.6),(36.5,54.8)],[(61.6,40.6),(61.7,48),(63,55)],[(34.8,64.2),(40,63.5),(50,64),(56,62.6)],[(37.5,70),(38.5,63),(36,58.4)],[(49.5,70),(50.5,64),(54,57.6)],[(41,40.6),(43.8,48),(44.5,55)])],0) # where people walk
def grab(A):
    L=A.tolist()
    def f(x,z):
        u,v=clamp((x-X0)/ST,0,NX-1.001),clamp((z-Z0)/ST,0,NZ-1.001); i,j=int(u),int(v); u-=i; v-=j; return (L[i][j]*(1-u)+L[i+1][j]*u)*(1-v)+(L[i][j+1]*(1-u)+L[i+1][j+1]*u)*v
    return f
rut,way,foot=grab(RUT),grab(WAY),grab(FEET); box_d=lambda x,z,a,b,c,d:math.hypot(max(a-x,0,x-c),max(b-z,0,z-d))
STACK,WELL,TROUGH=(39.4,46.2),(56.4,63.4),(60.5,63.2)
strip=lambda x,z:min(z-54.93,57.17-z,64.2-x)+.16*(noise(x,z,.5,7)-.5) if x>34.7 else min(z-53.9,58.1-z)
apron=lambda x,z:min(43.95+.5*noise(x,z,.9,8)-z,x-60.9-.9*noise(z,x,1.1,9),z-40.3) # stones before the press room
paved=lambda x,z:max(strip(x,z),apron(x,z))
def damp(x,z): # 0 dry ... 1 wet
    w=max(1.25-box_d(x,z,59.3,62.75,61.7,63.65)/1.5,1.2-abs(math.hypot(x-WELL[0],z-WELL[1])-.65)/1.25,1.1-box_d(x,z,41.8,68.75,44.2,70.5)/.9); w=max(w,.95-.5*rut(x,z)/.16 if rut(x,z)<.3 else 0); return clamp(w*(.55+.8*fbm(x,z,.9,21)))
def juice(x,z): return clamp(clamp(1.35-math.hypot((x-63.3)/2.6,(z-41.7)/1.9))*(.35+1.15*fbm(x,z,.8,23)))
def litter(x,z): # straw lying about: thick by the stack, the hay store, the stalls and the dung
    d=min(math.hypot(x-STACK[0],z-STACK[1])-2.2,box_d(x,z,34.5,42.5,35.4,43.6),box_d(x,z,34.5,63.1,35.3,65.3)+.1,box_d(x,z,36.2,69.9,38.8,70.5)+.25,box_d(x,z,41.6,68.6,44.4,70.5)+.1,box_d(x,z,51,69.2,53,70.5)+.3); return .62-d/1.25+1.5*(fbm(x,z,.62,31)-.5)+.45*(noise(x,z,.17,35)-.5)
gravel=lambda x,z:1.05-way(x,z)/1.75+1.5*(fbm(x,z,1.1,41)-.5)+.5*(noise(x,z,.2,45)-.5)
muddy=lambda x,z:max(damp(x,z)*1.5-.62,.42-rut(x,z)/.34)+.75*(fbm(x,z,.5,51)-.5)+.3*(noise(x,z,.14,55)-.5)
drip=lambda x,z:min(abs(x-35.02) if (z<53.6 or z>58.4) else 9,abs(z-41.02) if x<63.5 else 9,abs(z-69.98),abs(x-63.48))
lin=lambda c:tuple(((v+.055)/1.055)**2.4 for v in c); MEAN={'dirt':lin((.6,.49,.37)),'trackway':lin((.58,.5,.4)),'mud':lin((.5,.41,.31)),'straw':lin((.66,.55,.36))}
PALE,EARTH,WARM,DAMP,GOLDEN=lin((.69,.55,.375)),lin((.58,.44,.285)),lin((.62,.45,.28)),lin((.29,.215,.15)),lin((.66,.53,.31))
def soil(x,z):
    """The colour the ground should have here, whatever it is made of."""
    c=mix(EARTH,PALE,clamp(fbm(x,z,5.5,61)*2.2-.55)); c=mix(c,WARM,.6*clamp(fbm(x,z,3.1,65)*2.4-.95)); c=mix(c,PALE,.5*clamp(1-foot(x,z)/.5)*(.5+.7*noise(x,z,.6,69))); c=mul(c,.86+.3*fbm(x,z,.7,71)); c=mix(c,DAMP,.88*damp(x,z)); c=mix(c,GOLDEN,.75*clamp(litter(x,z)*1.4)); c=mix(c,mul(lin((.3,.1,.14)),.9),.85*juice(x,z)); e=min(x-34.5 if not 54<z<58 else 9,z-40.5 if x>35 else 9,70.5-z,64-x); c=mul(c,1-.3*clamp(1-e/.45)); return mul(c,1-.16*clamp(1-drip(x,z)/.13))
def level(x,z):
    d=rut(x,z)+.03*(noise(x,z,.5,81)-.5); h=.016*(fbm(x,z,1.6,83)-.5)+.006*(noise(x,z,.3,85)-.5); q=.55+.55*noise(x,z,2.3,87); h+=q*(-.024*math.exp(-(d/.085)**2)+.014*math.exp(-((d-.19)/.07)**2)); h-=.01*clamp(1-drip(x,z)/.12); p=paved(x,z); return h*clamp(.7-p*3)+(-.014 if p>0 else 0)*clamp(p*8)
GR=lib.k.chart(Z,34.4,30.4,.42); gl=lambda x,z:(GR,clamp(x-29.8,0,34.4),clamp(z-40.3,0,30.4))
def need(x,z): d=rut(x,z); return .125 if d<.2 and paved(x,z)<.1 else .25 if d<.6 or damp(x,z)>.3 else .5
_c={}
def at_ground(x,z):
    q=(round(x,4),round(z,4))
    if q not in _c: _c[q]=(level(x,z),soil(x,z),(x+.55*fbm(x,z,7.,91),z+.55*fbm(x,z,7.,95)))
    return _c[q]
def gpoly(mat,P):
    if len(P)<3: return
    su,sv=SCALE[mat]; m=MEAN[mat]; Q=[at_ground(*p) for p in P]; poly(mat,[(p[0],q[0],p[1]) for p,q in zip(P,Q)],[(q[2][0]/su,-q[2][1]/sv) for q in Q],[gl(*p) for p in P],[tuple(min(1.55,v/w) for v,w in zip(q[1],m)) for q in Q],E2)
WELL=(56.4,63.4); shaft=lambda x,z:.52-math.hypot(x-WELL[0],z-WELL[1]) # the ground is open where the well goes down
def gleaf(P):
    P=cut(P,shaft)[1]
    if len(P)>2: P=cut(P,lambda x,z:max(x-34.2,min(z-53.8,58.2-z)))[0] # it stops under the west wall, or it would show inside as a bright line; only the gateway goes on
    if len(P)<3: return
    for f,m in ((litter,'straw'),(muddy,'mud'),(gravel,'trackway')):
        A,P,_=cut(P,f); gpoly(m,A)
        if len(P)<3: return
    gpoly('dirt',P)
def gsplit(a,b,s):
    P=[(a,b),(a+s,b),(a+s,b+s),(a,b+s)]
    if all(paved(*p)>.3 for p in P) and s<=.5: return
    if s>.13:
        go=s>need(a+s/2,b+s/2)*1.01
        if not go and s>.26:
            for f in (litter,muddy,gravel,shaft):
                v=[f(a+s*i/2,b+s*j/2)>0 for i in range(3) for j in range(3)]; go=go or (any(v) and not all(v))
        if go: h=s/2; [gsplit(a+i*h,b+j*h,h) for i in (0,1) for j in (0,1)]; return
    gleaf(P)
for i in range(30):
    for j in range(30): gsplit(34.+i,40.5+j,1.)
for i in range(4):
    for j in range(4): gsplit(30.+i,54.+j,1.)
[flat('dirt',(x0,-.04,z1),E1,(0,0,-1),x1-x0,z1-z0,(0,0),(.5,.42,.34),dens=.05) for x0,z0,x1,z1 in ((29.8,40.4,WELL[0]-.45,70.7),(WELL[0]+.45,40.4,64.2,70.7),(WELL[0]-.45,40.4,WELL[0]+.45,WELL[1]-.45),(WELL[0]-.45,WELL[1]+.45,WELL[0]+.45,70.7))] # a last sheet below, so that no crack shows daylight
for x0,z0,w,d in ((34.3,57.12,29.8,2.14),(30.,58.,4.5,4.),(61.,43.9,3.1,3.5)): flat('dirt',(x0,-.021,z0),E1,(0,0,-1),w,d,(0,0),(.66,.54,.42),dens=.45) # trodden earth in the joints between the stones, with light of its own
# ---- stones: the way to the front door, the gate passage, the press-room apron
def wear(x,z): r=rut(x,z); c=mix((.49,.43,.35),(.36,.32,.27),noise(x,z,.45,105)); c=mix(c,(.42,.33,.24),.5*clamp(fbm(x,z,.8,101)*2.2-.8)+.3*clamp(1-r/.2)); return mix(c,(.23,.06,.1),.92*juice(x,z))
top=lambda x,z:.012+.004*noise(x,z,.8,103)
pc=(GR,29.8,40.3); paving(strip,(29.9,53.9,64.1,58.1),.62,wear,top,seed=5,dens=.45,squash=1.25,mat='stucco'); paving(apron,(60.2,40.4,64.1,44.6),.5,wear,top,seed=9,dens=.45,squash=1.1,mat='stucco')
stonebox((63.35,-.03,54.62),(64.02,.028,57.48),(1.02,.99,.92),.014,('-y','+x'),.002)
# ---- must and crushed grapes at the press-room door
def blot(mat,cx,cz,r,y,tint,seed,n=22,stretch=(1,1),dome=0.):
    P=[(cx+r*stretch[0]*(.62+.75*fbm(math.cos(i/n*6.283)*1.3+seed,math.sin(i/n*6.283)*1.3,.7,seed))*math.cos(i/n*6.283),cz+r*stretch[1]*(.62+.75*fbm(math.cos(i/n*6.283)*1.3+seed,math.sin(i/n*6.283)*1.3,.7,seed))*math.sin(i/n*6.283)) for i in range(n)]; su,sv=SCALE[mat]
    for i in range(n): a,b=P[i],P[(i+1)%n]; m0,m1=[((p[0]+cx)/2,(p[1]+cz)/2) for p in (a,b)]; F=lambda q,h:poly(mat,[(p[0],y+e,p[1]) for p,e in zip(q,h)],[(p[0]/su,p[1]/sv) for p in q],[gl(*p) for p in q],tint,E2); F([(cx,cz),m0,m1],[dome,dome*.8,dome*.8]); F([m0,a,b,m1],[dome*.8,0,0,dome*.8])
for i,(x,z,r,st) in enumerate(((63.2,41.3,.34,(1.3,.8)),(62.3,42.5,.22,(1,1)),(61.7,41.2,.26,(.8,1.2)),(63.5,42.5,.16,(1,1)),(62.6,41.7,.2,(1.6,.5)))): blot('must',x,z,r,.026,(1.1,1,1),i+200,stretch=st)
for i,(x,z,r) in enumerate(((63.62,40.92,.26),(63.3,42.35,.2),(62.05,42.05,.13),(61.35,42.7,.16),(62.75,40.95,.12))): blot('grapeskin',x,z,r,.024,(1,1,1),i+230,dome=.035 if r>.18 else .018)
def grapes(spots,r=.011,ch=None):
    for x,y,z in spots: lathe('stucco',[(r*.7,0),(r,r*.7),(r*.7,r*1.4),(0,r*1.7)],(x,y,z),5,vary(rnd.choice(((.2,.09,.17),(.16,.1,.2),(.26,.1,.16),(.13,.07,.13))),.2),dens=.12)
grapes([(63.2+rnd.gauss(0,.55),.022,41.7+rnd.gauss(0,.75)) for _ in range(46)])
# ---- what lies on the ground: straws, prints, stones, dung, weeds
S_=[]
while len(S_)<1300:
    x,z=rnd.uniform(34.6,63.8),rnd.uniform(40.7,70.3)
    if litter(x,z)>rnd.uniform(-.75,.2) or rnd.random()<.018: S_.append((x,at_ground(x,z)[0]+(.02 if paved(x,z)>0 else 0),z))
blades(S_,lm=gl)
def print_(x,z,a,kind,t):
    c,s=math.cos(a),math.sin(a); T=lambda u,v:(x+u*c-v*s,z+u*s+v*c)
    if paved(x,z)>-.05 or litter(x,z)>.1: return
    def shape(P,t2): Q=[T(*p) for p in P]; poly('mud',[(p[0],level(*p)+.004,p[1]) for p in Q],[(p[0]/2.4,-p[1]/2.4) for p in Q],[gl(*p) for p in Q],t2,E2)
    m=[min(1.5,v/w)*t for v,w in zip(soil(x,z),MEAN['mud'])]; m=tuple(m)
    if kind=='ox':
        for e in (-1,1): shape([(-.055,e*.012),(-.02,e*.046),(.03,e*.045),(.062,e*.02),(.05,e*.008),(0,e*.006)],m)
    else: shape([(-.13,-.02),(-.1,-.036),(-.04,-.03),(.03,-.042),(.1,-.04),(.135,-.012),(.125,.025),(.07,.042),(0,.03),(-.08,.034),(-.13,.02)],m)
for L,e in ((IN,.55),(OUT_,.55),(SHED,.5)): # two oxen before every cart, treading between and beside the ruts
    run=0
    for a,b in zip(L,L[1:]):
        run+=math.dist(a,b); ang=math.atan2(b[1]-a[1],b[0]-a[0])
        while run>.42: run-=.42; [print_(a[0]-math.sin(ang)*o+rnd.gauss(0,.09),a[1]+math.cos(ang)*o+rnd.gauss(0,.09),ang+rnd.gauss(0,.14),'ox',rnd.uniform(.5,.68)) for o in (-e,e) if rnd.random()<.8]
for x,z in [(rnd.uniform(35,63),rnd.uniform(41,70)) for _ in range(900)]:
    if foot(x,z)<.45 and rnd.random()<.55: print_(x,z,rnd.uniform(0,6.283),'man',rnd.uniform(.62,.78))
    elif damp(x,z)>.35 and rnd.random()<.8: print_(x,z,rnd.uniform(0,6.283),rnd.choice(('ox','ox','man')),.55)
for _ in range(130):
    x,z=rnd.uniform(34.8,63.6),rnd.uniform(40.8,70.2); r=rnd.uniform(.008,.03)
    if paved(x,z)<-.05 and (drip(x,z)<.3 or way(x,z)<2.4 or rnd.random()<.25): lathe('stucco',[(r,-.004),(r*.95,r*.35),(r*.5,r*.72),(0,r*.78)],(x,level(x,z),z),6,vary((.62,.55,.45),.25),lambda t,i,a=rnd.uniform(0,6):1+.22*math.sin(2*t+a),dens=.12)
for x,z in ((45.6,52.2),(52.4,49.3),(37.3,60.4),(38.2,66.8),(57.6,65.3),(48.3,57.9)): # what the oxen leave
    a=rnd.uniform(0,6); lathe('mud',[(.14,0),(.135,.016),(.09,.026),(.085,.034),(.04,.038),(0,.034)],(x,level(x,z)-.004,z),14,vary((.42,.36,.24),.15),lambda t,i,a=a:1+.12*math.sin(2*t+a)+.05*math.sin(5*t),dens=.3)
def weeds(x0,z0,x1,z1,n):
    for _ in range(n):
        t=rnd.random(); x,z=x0+(x1-x0)*t,z0+(z1-z0)*t
        if noise(x,z,1.7,111)>.5: tuft(x+rnd.uniform(-.04,.04),z+rnd.uniform(-.04,.04),rnd.randint(5,9),rnd.uniform(.07,.2),.06,rnd.choice(((.5,.6,.27),(.62,.6,.3),(.8,.68,.38))),ch=gl(x,z))
weeds(34.6,44,34.6,53.4,22); weeds(34.6,58.6,34.6,62.8,12); weeds(34.6,65.6,34.6,70.3,12); weeds(39.2,70.38,48.4,70.38,20); weeds(50.6,70.38,54.2,70.38,8); weeds(63.88,47,63.88,54,12); weeds(63.88,58,63.88,70.3,24)

# ================================================================ walls
def ragged(a0,a1,n,o,lo=.0,hi=2.6): r=random.Random(o); return [(r.uniform(a0,a1),lo+(hi-lo)*r.random()**1.6,r.uniform(.25,.75),r.uniform(.16,.5)) for _ in range(n)]
FT=lambda a,y:.25 if y<.75 else .5
farmwall=limes(W0,MUDC,.42,3,3.8); T_=3.83
skin('z',34.5,1,40.5,53.5,-.04,T_,farmwall,holes_in([(45.1,.35,1.1,.5),(47.6,2.6,.5,.35),(50.6,.5,.8,.62),(53.2,1.9,.5,.7),(41.6,1.2,.4,.7)]+ragged(44,53,3,1),1),size=FT,seed=1,dens=.75,root=.8,least=.2)
skin('z',34.5,1,58.5,70.5,-.04,T_,farmwall,holes_in([(60.2,.4,1.2,.55),(62.5,2.9,.7,.35),(66.6,.9,.7,.8),(69.3,2.4,.6,.4),(59.2,2.6,.45,.45)],2),size=FT,seed=2,dens=.75,root=.8,least=.2)
skin('x',70.5,-1,34.5,64,-.04,T_,farmwall,holes_in([(40.6,.4,1.4,.5),(44.8,1.9,.8,.55),(47.7,.7,.5,.75),(51.7,.35,.8,.45),(53.4,2.6,.5,.4),(63.5,.8,.4,.8),(35.2,1.5,.45,.6)]+ragged(40,53,2,5),3),size=FT,seed=3,dens=.75,root=.8,least=.2)
skin('x',40.5,1,34.5,35,-.04,T_,farmwall,size=FT,seed=4,holes=[]); skin('x',40.5,1,63.5,64,-.04,T_,farmwall,size=FT,seed=4,holes=[]); skin('x',40.5,1,35,63.5,3.05,T_,limes(W0,MUDC,.1,5,3.8,.5),holes_in([(41,3.4,.7,.2),(52.2,3.5,.9,.16),(59.9,3.35,.5,.2)],4),seed=5,dens=.6,holes=[])
# gatehouse: yard side, sides above the lower roofs, passage
skin('z',34.5,1,53.5,58.5,-.04,4.83,limes(W0,MUDC,.4,7,4.8),holes_in([(53.75,3.9,.4,.3),(57.6,4.2,.6,.22)],6),size=FT,seed=7,dens=.75,root=.8,least=.2,holes=[(54,58,-1,3.5)])
for z,s in ((53.5,-1),(58.5,1)): skin('x',z,s,30,34.5,3.4,4.83,limes(W0,MUDC,.1,8,4.8,.5),seed=8,dens=.5,holes=[])
for z,s,h in ((54,1,[(32.95,33.95,-1,2.1)]),(58,-1,[])): skin('x',z,s,30.104,34.5,-.03,3.5,limes(W0,MUDC,.4,9,3.5,.1,.15,dado=(.5,.2,.14),h=1.),holes_in([(31.6,.3,.5,.35),(34,1.7,.3,.4)] if s<0 else [(31.2,1.5,.35,.45)],7),size=FT,seed=9+s,holes=h,at_y=(1.,1.045),root=.8,least=.2)
skin('z',30.4,1,54,58,3.38,3.5,farmwall,holes=[],back=False)
# ---- the house front
HD=1.24; redish=limes((1.02,.98,.9),(.56,.42,.31),.3,11,5.5,.3,dado=DADO,h=HD); undr=lambda a,y:mul(limes((.98,.9,.78),(.56,.42,.31),.3,11,5.5)(a,y),.92)
def housewall(a,y):
    c=redish(a,y) if a>47.6 else limes((1.02,.98,.9),(.56,.42,.31),.45,11,5.5,.3)(a,y); q=clamp(1.3-math.hypot((a-41.65)/1.7,max(0,y-.2)/1.5))*(.2+1.3*fbm(a,y,.5,13)); return mix(c,(.4,.16,.22),.8*clamp(q-.25))
flake=lambda a,y:(9 if y>HD+.01 else .66+clamp((y-.05)/.6)*.28-.9*clamp(fbm(a,y,.6,17)*2.3-.75)+.5*(noise(a,y,.11,19)-.5)-.3*clamp((y-1.12)/.1)*noise(a,0,.35,18))
NZ_,NY_=59.7,1.42
skin('z',64,-1,40.5,47.6,-.04,5.6,housewall,holes_in([(44.2,.4,.9,.5),(43.3,2.9,.35,.3),(47.3,1.1,.35,.6)],11,.9),size=lambda a,y:.25 if y<1.5 else .5,seed=11)
for z0,z1,k_ in ((33.5,40.5,12),(70.5,78.5,13)): skin('z',64,-1,z0,z1,2.6,5.6,housewall,size=lambda a,y:.5,seed=k_,dens=.6,holes=[]) # what shows above the lower roofs
skin('z',64,-1,47.6,70.5,-.04,5.6,housewall,holes_in([(49.0,4.4,.8,.3),(62.9,3.6,.9,.4),(67.4,4.7,.6,.25),(66.2,.28,.7,.32),(70.2,2.2,.3,.6),(52.2,3.2,.3,.35)],11,.9),(flake,undr),lambda a,y:.25 if y<1.2 else .5,gaps('z',64)+[(NZ_-.25,NZ_+.25,NY_,NY_+.62)],'stucco',seed=11,at_y=(HD,HD+.045))
# ---- outer walls, towards the road and the fields
owall=limes((.98,.92,.82),(.6,.47,.34),.55,21,3.8,.5,dirt=.42); osz=lambda a,y:.5 if y<1. else 1.
skin('z',30,-1,33.5,53.5,-.32,T_,owall,holes_in([(35.6,.5,1.6,.6),(39.6,2.2,.9,.55),(43.8,.4,1.3,.5),(46.7,2.7,.6,.4),(51.8,.8,.9,.8),(50,3.2,.8,.25)],21),size=osz,seed=21,dens=.45,least=.25)
skin('z',30,-1,53.5,58.5,-.32,4.83,limes((1.,.95,.86),(.6,.47,.34),.5,22,4.8,.4),holes_in([(53.7,4.1,.4,.35),(57.1,4.25,.7,.2)],22),size=osz,seed=22,dens=.6,holes=[(54,58,-1,3.4)])
skin('z',30,-1,58.5,78.5,-.32,T_,owall,holes_in([(60.4,.5,1.1,.55),(63.6,2.6,.7,.4),(68.6,.4,1.5,.5),(72.2,1.9,.9,.7),(76.2,.5,1.2,.7)],23),size=osz,seed=23,dens=.45,least=.25)
skin('x',33.5,-1,30,64,-.32,T_,owall,holes_in(ragged(31,63,6,24),24),size=lambda a,y:.7 if y<.7 else 1.2,seed=24,dens=.4,least=.35,root=1.4); skin('x',78.5,1,30,64,-.32,T_,owall,holes_in(ragged(31,63,6,25),25),size=lambda a,y:.7 if y<.7 else 1.2,seed=25,dens=.4,least=.35,root=1.4,holes=[(40,40.8,1.8,2.5)]) # the barn's back window
# ---- squared stones at the corners and the openings
for x,z,sx,sz in ((30,33.5,-1,-1),(30,78.5,-1,1),(34.5,54,1,1),(34.5,58,1,-1)): quoins(x,z,-.3 if x==30 else -.03,3.6 if x==30 else 3.5,sx,sz)
for z,s in ((54,-1),(58,1)): jambstones('z',30,-1,z,s,-.3,3.4,.62,.4,.38)
for a,s,h in ((63,-1,2.6),(65.4,1,2.6),(42.4,-1,2.2),(43.7,1,2.2)): jambstones('z',34.5,1,a,s,-.03,h)
for a,s,h in ((36,-1,2.7),(39,1,2.7),(48.6,-1,2.4),(50.4,1,2.4),(54.4,-1,2.8),(63,1,2.8)): jambstones('x',70.5,-1,a,s,-.03,h)
for a,s,h in ((40.7,-1,2.8),(42.6,1,2.8),(45.6,-1,2.2),(46.8,1,2.2)): jambstones('z',64,-1,a,s,-.03,h,tint=(.98,.93,.86))
# ---- lintels: whole trunks squared with the axe
def lintel(axis,fixed,sg,a0,a1,y,h=.26,tint=TIMB,mat='oldwood',out=.05,deep=.2,over=.32): f=fixed+sg*(out-deep/2); p,q=((a0-over,y+h/2,f),(a1+over,y+h/2,f)) if axis=='x' else ((f,y+h/2,a0-over),(f,y+h/2,a1+over)); timber(p,q,deep,h,vary(tint,.12),mat,.025,segs=4,crook=.012)
lintel('z',34.5,1,42.4,43.7,2.2); lintel('z',34.5,1,63,65.4,2.6,.3); lintel('x',70.5,-1,36,39,2.7,.3); lintel('x',70.5,-1,48.6,50.4,2.4); lintel('x',70.5,-1,54.4,63,2.8,.32,over=.2); lintel('z',64,-1,40.7,42.6,2.8,.3); lintel('z',64,-1,45.6,46.8,2.2,.24)
for x0,x1 in zip((34.9,43.1,53.0),(43.1,53.0,63.6)): timber((x0,2.93,40.47),(x1,2.93,40.47),.16,.27,vary(TIMB,.12),'oldwood',.022,segs=5,crook=.012) # over the porch posts
for d in (.12,.3): timber((30+d-.07,3.4+.17,53.35),(30+d-.07,3.4+.17,58.65),.2,.34,vary(TIMB,.1),'oldwood',.03,segs=4,crook=.012)
timber((34.46,3.5+.16,53.4),(34.46,3.5+.16,58.6),.2,.32,vary(TIMB,.1),'oldwood',.03,segs=4,crook=.012)
for (ax,f,s,a0,a1,y0,y1) in (('z',30,-1,48.4,49,1.8,2.4),('z',30,-1,65,65.6,1.8,2.4),('x',78.5,1,40,40.8,1.8,2.5),('z',64,-1,49.9,50.6,2.2,3.),('z',64,-1,69.4,70.1,2.1,2.9)): # slits
    lintel(ax,f,s,a0,a1,y1,.14,out=.04,over=.16); m=(a0+a1)/2; q=((a0-.1,y0-.1),(a1+.1,y0)); lo,hi=((q[0][0],q[0][1],min(f+s*.06,f-s*.1)),(q[1][0],q[1][1],max(f+s*.06,f-s*.1))) if ax=='x' else ((min(f+s*.06,f-s*.1),q[0][1],q[0][0]),(max(f+s*.06,f-s*.1),q[1][1],q[1][0])); stonebox(lo,hi,(1,.96,.88),.015)
# ---- eaves
eave('z',34.5,1,41,53,3.65); eave('z',34.5,1,59,70,3.65); eave('x',40.5,1,34.5,64,3.65); eave('x',70.5,-1,34.5,64,3.65); eave('z',64,-1,40.5,70.5,5.45,.5,.38,.5)
eave('z',30,-1,33,53,3.65,fine=False); eave('z',30,-1,59,79,3.65,fine=False); eave('x',33.5,-1,29.5,64,3.65,fine=False,step=.7); eave('x',78.5,1,29.5,64,3.65,fine=False,step=.7)
eave('z',34.5,1,53,59,4.65); eave('z',30,-1,53,59,4.65); eave('x',53.5,-1,29.5,35,4.65); eave('x',58.5,1,29.5,35,4.65)
# ================================================================ the front door: plastered pillars on stone feet, carved capitals, a full moulding above
FX=64; ST_=(1.02,.97,.87); PL=(1.04,.97,.85); d0,d1,DH=54.8,57.3,3.6
def out(lo,hi,mat='stucco',bev=.006,tint=PL,**o): box(mat,(FX-hi[0],lo[1],lo[2]),(FX-lo[0],hi[1],hi[2]),bev,tint,1,('+x',),**o) # x counted outwards from the wall
for e in (d0-.56,d1+.04):
    a,b=e,e+.52
    out((0,-.02,a-.06),(.17,.2,b+.06),'marble',.014,(.8,.76,.68)); out((0,.2,a-.035),(.145,.27,b+.035),'marble',.03,(.8,.76,.68)); out((0,.27,a-.012),(.12,.32,b+.012),'marble',.02,(.8,.76,.68))
    out((0,.32,a),(.105,1.22,b),'stucco',.012,(.5,.13,.09)); out((0,1.22,a-.006),(.112,1.27,b+.006),'stucco',.012,(.9,.72,.42)) # red foot, ochre band
    for i in range(3): w=(b-a-.1)/3; c=a+.05+w*i; out((0,1.27,c+.012),(.105,DH-.42,c+w-.012),'stucco',.022) # the shaft: three flat reeds between two edges
    out((0,1.27,a),(.085,DH-.42,b)); out((0,DH-.42,a-.02),(.125,DH-.38,b+.02),bev=.014); out((0,DH-.38,a),(.105,DH-.2,b),tint=(.42,.16,.12),bev=.004)
    for i in range(5): z=a+.052+i*.104; lathe('stucco',[(0,.03),(.03,.026),(.041,.012),(.043,0)],(0,0,0),8,PL,lambda t,i:1+.22*abs(math.cos(2*t)),axis=lambda p,z=z:(FX-.105-p[1],DH-.29+p[0],z+p[2]),dens=.4)
    out((0,DH-.2,a-.03),(.14,DH-.13,b+.03),bev=.03); out((0,DH-.13,a-.06),(.175,DH-.04,b+.06),bev=.012); out((0,DH-.04,a-.075),(.19,DH,b+.075),bev=.006)
A0,A1=d0-.62,d1+.62
out((0,DH,A0),(.13,DH+.09,A1)); out((0,DH+.09,A0-.012),(.145,DH+.19,A1+.012)); out((0,DH+.19,A0-.02),(.165,DH+.225,A1+.02),bev=.016); out((0,DH+.225,A0+.01),(.12,DH+.5,A1-.01),tint=(.45,.135,.1),bev=.004)
m=round((A1-A0)/.125)
for i in range(m): z=A0+(A1-A0)*(i+.5)/m; box('stucco',(FX-.2,DH+.5,z-.033),(FX-.1,DH+.57,z+.033),.004,PL,1,('+x','+y'),dens=.4)
out((0,DH+.5,A0-.01),(.13,DH+.57,A1+.01)); zz=(A0-.02,A1+.02); sweep('stucco',[(FX,DH+.57,zz[1]),(FX-.13,DH+.57,zz[1]),(FX-.13,DH+.57,zz[0]),(FX,DH+.57,zz[0])],[(0,0),(.05,.01),(.075,.035),(.16,.045),(.16,.085),(.175,.095),(.2,.14),(.205,.165),(-.13,.2)],tint=PL)
# garlands of leaves and grapes for the vintage, on the frieze and over the gate
def garland(P,sag,n,size=.085,tints=((.36,.45,.16),(.45,.5,.2),(.6,.5,.2),(.62,.3,.14),(.3,.4,.15)),out_=(-1,0,0),fat=.05):
    for p,q in zip(P,P[1:]):
        c=lambda t:V(V(p,K(S(q,p),t)),(0,-sag*4*t*(1-t),0)); tube('wood_fine',[c(i/8) for i in range(9)],.008,(.5,.42,.3),4,.3); ch=speck(.5,.3,.4); d=N(S(q,p))
        for i in range(n):
            t=(i+.5)/n; o=c(t); a=rnd.uniform(-1.9,1.9)-1.57; r=N(V(V(K(d,math.cos(a)),(0,math.sin(a),0)),K(out_,rnd.uniform(.25,.9)))); s=N(X(r,out_)); leaf(V(o,K(out_,rnd.uniform(0,fat))),r,s,size*rnd.uniform(.75,1.25),vary(rnd.choice(tints),.2),(ch,.5*t,.15),mat='linen')
        for t in (0.02,.98): tube('linen',[V(c(t),(0,.03,0)),V(c(t),V(K(out_,.02),(0,-.1,0))),V(c(t),V(K(out_,.01),(0,-.24,.03)))],[.012,.016,.006],(.6,.16,.1),4,.3)
F_=FX-.125; garland([(F_,DH+.46,d0-.45),(F_,DH+.46,d0+.62),(F_,DH+.46,d1-.62),(F_,DH+.46,d1+.45)],.17,20,.075)
garland([(29.9,3.72,54.5),(29.9,3.72,56),(29.9,3.72,57.5)],.26,22,.09)
def cluster(x,y,z,n=22,R=.055,L=.17): # a hanging bunch of dark grapes
    t=rnd.choice(((.2,.09,.17),(.16,.1,.2),(.26,.1,.16)))
    for i in range(n): q=rnd.random(); u=(1-q*.85)*R; b=rnd.uniform(0,6.283); lathe('stucco',[(0,0),(.0118,.007),(.0105,.018),(0,.024)],(x+u*math.cos(b),y-.03-q*L,z+u*math.sin(b)),5,vary(t,.25),dens=.12)
for z in (d0-.45,d0+.62,d1-.62,d1+.45): cluster(F_-.03,DH+.42,z,14)
for z in (54.5,56,57.5): cluster(29.86,3.68,z,18)

# ================================================================ the household gods beside the door: a small arched niche, and their snakes painted below
def niche(cz,y0,w=.5,h=.62,deep=.26):
    with wall(FX,cz,'-x',y0): # x along the wall, z out of it
        a=w/2-.055; s=h-.05-a*.9; R=[(a*math.cos(math.pi*i/10),s+a*.9*math.sin(math.pi*i/10)) for i in range(11)]; back=(.9,.8,.6); side=(.62,.2,.13)
        for sg in (1,-1): # the plaster round the arch
            P=[(sg*w/2,0),(sg*a,0)]+[(sg*x,y) for x,y in R[:6]]+[(0,h),(sg*w/2,h)]; ch=lib.k.chart(Z,w,h); lib.k.poly(Z,'limewash',[(x,y,.03) for x,y in P],[(x/2.6,y/2.6) for x,y in P],[(ch,x+w/2,y) for x,y in P],W0,E3)
        B=[(a,0)]+R+[(-a,0)]; ch=lib.k.chart(Z,2.2,deep+.03)
        run=0
        for p,q in zip(B,B[1:]): l=math.dist(p,q); poly('limewash',[(*p,.03),(*q,.03),(*q,-deep),(*p,-deep)],[(run/2.6,0),((run+l)/2.6,0),((run+l)/2.6,.1),(run/2.6,.1)],[(ch,run,0),(ch,run+l,0),(ch,run+l,deep),(ch,run,deep)],side,(-(p[0]+q[0])/2,.25-(p[1]+q[1])/2,0)); run+=l
        ch=lib.k.chart(Z,2*a,h); lib.k.poly(Z,'limewash',[(x,y,-deep) for x,y in B],[(x/2.6,y/2.6) for x,y in B],[(ch,x+a,y) for x,y in B],back,E3)
        box('marble',(-w/2-.07,-.06,-deep),(w/2+.07,.0,.12),.012,(.85,.79,.68),0,()) # shelf
        for sg in (1,-1): x=sg*(w/2+.045); box('stucco',(x-.045,0,.0),(x+.045,h-.02,.06),.008,PL,1,('-z',)); box('stucco',(x-.058,h-.06,.0),(x+.058,h-.02,.075),.01,PL,0,('-z',)); box('stucco',(x-.055,0,0),(x+.055,.05,.072),.01,PL,0,('-z',))
        box('stucco',(-w/2-.115,h-.02,0),(w/2+.115,h+.05,.085),.012,PL,0,('-z',)); slab('stucco',[(-w/2-.13,h+.05),(w/2+.13,h+.05),(0,h+.25)],(0,0,0),E1,E2,.05,(.95,.78,.5),.006)
        for sg in (1,-1): timberish=[(sg*(w/2+.16),h+.045,.045),(0,h+.275,.045)]; timber(*timberish,.09,.035,PL,'stucco',.008,segs=1,dens=.6)
        for sg,u0 in ((-1,.02),(1,.354)): # two dancing Lares painted on the back wall (tools/house/shrine.py)
            X0,X1=(-a,0) if sg<0 else (0,a); Y1=.352; lib.k.poly(Z,'fresco_shrine',[(X0,0,-deep+.004),(X1,0,-deep+.004),(X1,Y1,-deep+.004),(X0,Y1,-deep+.004)],[(u/.52,v/.6196) for u,v in ((u0,.262),(u0+.146,.262),(u0+.146,.525),(u0,.525))],[(ch,X0+a,0),(ch,X1+a,0),(ch,X1+a,Y1),(ch,X0+a,Y1)],(1,1,1),E3)
        lib.k.poly(Z,'stucco',[(-a,.35,-deep+.005),(a,.35,-deep+.005),(a,.362,-deep+.005),(-a,.362,-deep+.005)],[(0,0),(.3,0),(.3,.01),(0,.01)],[(ch,0,.35),(ch,2*a,.35),(ch,2*a,.36),(ch,0,.36)],(.55,.18,.12),E3)
        oillamp(.0,.0,-.02,math.pi/2,always=False); pot('dish',-.13,0,.02,.6,(1.1,.62,.5)); [lump('stucco',-.13+x,.012,.02+z,.014,(.4,.12,.1),seg=6) for x,z in ((0,0),(.025,.01),(-.015,.02))]; pot('flask',.15,0,-.03,.9,(.9,.75,.6))
    # the painted ground below, with two crested snakes at an altar
    with wall(FX,cz,'-x',0):
        z_=.036; P0,P1,Y0,Y1=-.95,.95,.42,1.3; box('stucco',(P0,Y0,0),(P1,Y1,z_),.004,(1.,.95,.83),0,('-z','+z'),dens=1.); ch=lib.k.chart(Z,1.9,.9); lib.k.poly(Z,'fresco_shrine',[(P0,Y0,z_),(P1,Y0,z_),(P1,Y1,z_),(P0,Y1,z_)],[(.001,.001),(.999,.001),(.999,.3965),(.001,.3965)],[(ch,0,0),(ch,1.9,0),(ch,1.9,.88),(ch,0,.88)],(1,1,1),E3)
niche(NZ_,NY_)
garland([(FX-.07,NY_+.86,NZ_-.36),(FX-.07,NY_+.86,NZ_+.36)],.2,16,.05)

# ================================================================ lanterns on iron arms
IRON_=(.36,.34,.33)
def lantern(x,y,z,face,arm=.3,always=False):
    """A bronze lantern hung from an iron arm: foot, lid and three rods, its horn panes taken out to clean."""
    with wall(x,z,face,y):
        tube('bronze',[(0,.18,0),(0,.2,arm*.6),(0,.2,arm),(0,.18,arm+.03)],.009,IRON_,5); tube('bronze',[(0,-.08,.005),(0,.06,arm*.35),(0,.19,arm*.72)],.007,IRON_,5); box('bronze',(-.02,-.13,0),(.02,.24,.012),.003,IRON_,1,('-z',),dens=.4); [nail((0,q,.012),E3,.009,IRON_) for q in (-.1,.21)]
        c=(0,0,arm); rope((0,.19,arm),(0,.1,arm),.003,mat='bronze',tint=(.8,.75,.65),seg=1)
        lathe('bronze',[(.0,.1),(.012,.1),(.03,.085),(.062,.07),(.078,.052),(.08,.045),(0,.045)][::-1],c,14,(.75,.68,.55),dens=.5); lathe('bronze',[(0,-.115),(.075,-.115),(.08,-.108),(.08,-.095),(.0,-.095)],c,14,(.75,.68,.55),dens=.5)
        for i in range(3): a=i*2.0944+.6; tube('bronze',[(.072*math.cos(a),-.1,arm+.072*math.sin(a)),(.072*math.cos(a),.05,arm+.072*math.sin(a))],.005,(.75,.68,.55),4)
        oillamp(0,-.095,arm,math.pi/2,always=always)
lantern(29.96,2.45,53.62,'-x'); lantern(29.96,2.45,58.38,'-x'); lantern(63.97,2.35,53.95,'-x'); lantern(63.97,2.35,58.15,'-x'); lantern(33.2,2.35,57.97,'-z'); lantern(35.9,2.5,40.53,'+z',.26)

# ================================================================ things in the yard
HAY=(1.12,.93,.6)
for w,h,d,p in each('haystack'): # the hay of June, trodden down round a pole and combed to shed the rain; since then a slice has been cut out of it with the hay knife
    R0=w/2; T0=2.95; CUT=.62; lx,lz=.07,.045; m=64; L_=6.283*R0; H1=h-.1
    PR=[(.0,.86),(.18,.9),(.45,.955),(.8,.99),(1.12,.995),(1.42,.97),(1.62,1.0),(1.7,.985),(1.95,.9),(2.25,.765),(2.55,.61),(2.85,.42),(3.1,.24),(H1,.07)]; EAVE=6 # from here up it is thatched
    ch=lib.k.chart(Z,L_,4.2); run=[0]; [run.append(run[-1]+math.dist((a[0],a[1]*R0),(b[0],b[1]*R0))) for a,b in zip(PR,PR[1:])]
    def SP(j,i):
        t=(j%m)/m*6.283185; y,q=PR[i]; g=fbm(math.cos(t)*1.7+7,y*.9+math.sin(t)*1.7,.55,3)-.5; rr=R0*q*(1+.13*g*(1 if i<EAVE else .6)); rr*=1 if i!=EAVE else 1+.05*noise(j*.9,1,1,14); y-=(.1*noise(j*.37,3,1,16)+.05*noise(j*1.3,5,1,18)) if i==EAVE else 0; c=math.cos(t-T0); face=CUT+.16*max(0,1.-y)+.07*(noise(t*5,y*3,.7,5)-.5)
        if c>.05 and i<EAVE and rr*c>face*(1+.05*i): rr=min(rr,face*(1+.05*i)/c)
        return (rr*math.cos(t)+lx*y,y,rr*math.sin(t)+lz*y)
    def look_(j,i):
        t=j/m*6.283185; q=SP(j,i); c=math.cos(t-T0); incut=c>.36 and i<EAVE; y=PR[i][0]
        if incut: a=mix((1.25,1.08,.66),(.82,.68,.4),clamp(1.6*noise(y*5.5+.3*math.sin(t*4),t*.8,1.,11)-.3)) # the beds it was trodden in
        elif i<EAVE: a=mix((.98,.82,.55),(.66,.58,.43),clamp(1.5*fbm(t*2.6,y,.7,9)-.35))
        else: a=mix((.98,.9,.76),(.6,.57,.5),clamp(1.7*fbm(t*3,y*1.3,.8,17)-.3))
        return mul(a,.55+.45*min(1,y/.35)) if i<EAVE else mul(a,.7 if i==EAVE else 1)
    for i in range(len(PR)-1):
        mat='thatch' if i>=EAVE else 'straw'; su,sv=SCALE[mat]
        for j in range(m):
            q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; A=[SP(*a) for a in q]; t=(j+.5)/m*6.283; c=math.cos(t-T0)>.36 and i<EAVE; poly(mat,A,[((a/m*L_/su,run[b]/sv) if not c else (run[b]*1.3/su,a/m*L_/sv)) for a,b in q],[(ch,a/m*L_,run[b]) for a,b in q],[look_(*a) for a in q],(math.cos(t),.1 if i<EAVE else .7,math.sin(t)))
    EV_=lib.k.chart(Z,L_,.2,.5)
    for j in range(m): A=[SP(j,EAVE),SP(j+1,EAVE),SP(j+1,EAVE-1),SP(j,EAVE-1)]; poly('thatch',A,[(j/m*L_/1.5,0),((j+1)/m*L_/1.5,0),((j+1)/m*L_/1.5,.1),(j/m*L_/1.5,.1)],[(EV_,j/m*L_,0),(EV_,(j+1)/m*L_,0),(EV_,(j+1)/m*L_,.2),(EV_,j/m*L_,.2)],(.4,.34,.25),(0,-1,0))
    for y,i in ((2.4,9),(2.72,10)): tube('straw',[(lambda A,B,f:(lambda P:(P[0]+.012*math.cos(t),P[1]+.012,P[2]+.012*math.sin(t)))(V(A,K(S(B,A),f))))(SP(j,i),SP(j,i+1),clamp((y+.03*math.sin(2*t)-PR[i][0])/(PR[i+1][0]-PR[i][0]))) for j,t in [(j,j/m*6.283185) for j in range(0,m,2)]],.02,(.95,.78,.5),5,.4,closed=True) # twisted straw ropes hold the top
    tube('wood_beam',[(lx*2.9,2.9,lz*2.9),(lx*4.2,3.98,lz*4.2)],[.05,.035],(.6,.5,.4),8); lathe('thatch',[(.2,H1-.12),(.13,H1+.06),(.075,H1+.12),(.09,H1+.24),(.05,H1+.27),(0,H1+.27)],(lx*3.35,0,lz*3.35),14,(.85,.76,.6),lambda t,i:1+.09*math.sin(5*t+i),dens=.5)
    c_,s_=math.cos(T0),math.sin(T0)
    with moved(c_*1.3,0,s_*1.3):
        with here(0,0,-T0): heap('straw',.68,1.35,.36,lambda x,y,z:mul((1.15,.98,.62),.7+.55*noise(x,z,.25,19)),seed=4,n=(5,22),bump=.5)
    RT=[]
    for _ in range(150): j,i=rnd.randrange(m),rnd.randrange(1,EAVE); t=j/m*6.283; RT.append((SP(j,i),(math.cos(t),rnd.uniform(-.7,.1),math.sin(t))))
    for _ in range(150): j=rnd.randrange(m); t=j/m*6.283; RT.append((SP(j,EAVE),(math.cos(t)*.5,-.8,math.sin(t)*.5)))
    spikes(RT,.5,(.07,.24),.006,lm=lambda p:(ch,(math.atan2(p[2],p[0])%6.283)*R0,clamp(p[1],0,2)))
    with moved(c_*.95-.9*s_,0,s_*.95+.9*c_):
        with here(0,0,math.pi/2-T0):
            with lean(.26): hayfork(1.75)
STN=(.62,.56,.47)
for w,h,d,p in each('well'): # a well head cut from one block; the ropes of three generations have worn its lip
    r_=w/2; NT=((.4,1.),(1.42,.7),(1.62,1.2),(2.9,.8),(4.15,1.1),(4.42,.6),(5.5,.9)); rope_=lambda t:sum(q*math.exp(-((t-a+3.1416)%6.2832-3.1416)**2/.0021) for a,q in NT) # smooth grooves in the inner edge, none in the outer
    chip_=lambda t,i:.012*(noise(math.cos(t)*1.4,math.sin(t)*1.4,.33,300+i)-.5)+.004*(noise(math.cos(t)*1.4,math.sin(t)*1.4,.09,340)-.5); GR_={9:.028,10:.052,11:.064,12:.06,13:.045,14:.022}
    lathe('stucco',[(r_*.97,-.03),(r_,.02),(r_,.1),(r_*.94,.13),(r_*.925,.4),(r_*.935,.66),(r_*.985,.7),(r_*.99,h-.035),(r_*.965,h-.008),(r_*.9,h),(r_*.8,h),(r_*.75,h-.007),(r_*.722,h-.024),(r_*.71,h-.055),(r_*.702,h-.1),(r_*.7,h-.2),(r_*.7,.3)],(0,0,0),144,STN,lambda t,i:1+chip_(t,i)*(1 if i<15 else .3)+GR_.get(i,0)*rope_(t),tints=[mul(STN,q) for q in (.42,.5,.62,.75,.85,.86,.8,.95,1.02,1.,.96,.9,.84,.78,.72,.66,.52)],dens=1.)
    for j_ in range(6): # the shaft: rings of rough stones, wet and green near the water
        y1_,y0_=.3-j_*.21,.3-(j_+1)*.21+.012; n_=11; a0_=rnd.uniform(0,6)
        for i_ in range(n_):
            t0_,t1_=a0_+(i_+.03)/n_*6.2832,a0_+(i_+.97)/n_*6.2832; rr=r_*.7+rnd.uniform(-.012,.012); Q_=[(rr*math.cos(t),y,rr*math.sin(t)) for t,y in ((t0_,y0_),((t0_+t1_)/2,y0_),(t1_,y0_),(t1_,y1_),((t0_+t1_)/2,y1_),(t0_,y1_))]; c_=lib.k.chart(Z,.3,.22,.5); T_1=mix(vary((.5,.46,.38),.16),(.24,.3,.16),clamp(.55-j_*.0+(.1-y0_)*1.4)); M_=stonemap(.28,.2); lib.k.poly(Z,'fieldstone',Q_,[M_(*q) for q in ((-.13,-.095),(0,-.095),(.13,-.095),(.13,.095),(0,.095),(-.13,.095))],[(c_,a_,b_) for a_,b_ in ((0,0),(.15,0),(.29,0),(.29,.2),(.15,.2),(0,.2))],T_1,(-math.cos((t0_+t1_)/2),0,-math.sin((t0_+t1_)/2)))
    lathe('dirt',[(r_*.735,.32),(r_*.735,-.97)],(0,0,0),30,(.16,.14,.11),dens=.25); lathe('dirt',[(r_*.735,-.95),(0,-.95)],(0,0,0),24,(.1,.1,.08),dens=.2)
    water(disc(r_*.72,n=40),-.13,.8,(-.115,.0,.1))
    for s in (-1,1): timber((s*.55,h-.02,0),(s*.5,2.42,0),.11,.1,vary(TIMB,.1),up=E1,segs=3); timber((s*.5,1.9,0),(s*.16,2.3,0),.06,.06,TIMB,up=E3,segs=1); nail((s*.53,h+.1,.052),E3)
    timber((-.82,2.42,0),(.82,2.42,0),.13,.14,vary(TIMB,.1),segs=3)
    T=lambda p:(p[0],2.12+p[2],p[1]); lathe('wood_fine',[(.03,-.028),(.125,-.028),(.135,-.02),(.112,0),(.135,.02),(.125,.028),(.03,.028)],(0,0,0),20,(.4,.3,.22),axis=T,dens=.6); tube('bronze',[(0,2.12,-.06),(0,2.12,.06)],.012,IRN,6)
    for z in (-.05,.05): box('bronze',(-.018,2.09,z-.005),(.018,2.38,z+.005),.002,IRN,1,dens=.4)
    tube('sacking',[(-.115,1.0,.0),(-.116,2.12,0)]+[(-.116*math.cos(a),2.12+.116*math.sin(a),0) for a in (.5,1.,1.57,2.1,2.6)]+[(.116,2.12,0),(.13,1.6,0),(.33,1.12,.33)],.011,(.8,.66,.48),6,.4); tube('sacking',[(-.115,1.05,0),(-.113,.4,.005),(-.115,-.3,.0)],.011,(.62,.5,.36),6,.4)
    with moved(.36,h,.36): lathe('bronze',[(0,.004),(.075,0),(.085,.012),(.105,.12),(.12,.22),(.128,.23),(.122,.235),(.1,.12),(.07,.03),(0,.03)],(0,0,0),18,(.7,.62,.5),dens=.6); tube('bronze',[(.12*math.cos(a),.22+.13*math.sin(a),0) for a in [math.pi*i/8 for i in range(9)]],.006,(.6,.55,.45),5,.4)
for w,h,d,p in each('trough'): # slabs of stone set on edge and sealed with mortar
    t=.13; f=(.66,.6,.5)
    for s in (-1,1): stonebox((-w/2,-.02,s*(d/2-t/2)-t/2),(w/2,h+(.0 if s<0 else -.012),s*(d/2-t/2)+t/2),vary(f,.06),.022,('-y',),.005,dens=.9); stonebox((s*(w/2-t/2)-t/2+.0,-.02,-d/2+t),(s*(w/2-t/2)+t/2,h-.02,d/2-t),vary(f,.08),.02,('-y',),.004,dens=.9)
    flat('fieldstone',(-w/2+t-.03,.12,d/2-t+.03),E1,(0,0,-1),w-2*t+.06,d-2*t+.06,(0,0),(.4,.44,.3),dens=.6); a_,b_=w/2-t+.012,d/2-t+.012; water([(-a_,-b_),(0,-b_),(a_,-b_),(a_,0),(a_,b_),(0,b_),(-a_,b_),(-a_,0)],h-.1,.45)
    for i in range(16): a=rnd.uniform(-w/2,w/2); tuft(a,(d/2+.03)*rnd.choice((-1,1)),5,.09,.05,(.4,.55,.22),0)
    blades([(rnd.uniform(-w/2+.2,w/2-.2),h-.1,rnd.uniform(-.25,.25)) for _ in range(14)],(.05,.16),lift=.002,tilt=0)
    pot('pot',-w/2+.09,h-.005,-d/2+.07,.5,(.9,.72,.55))
for w,h,d,p in each('coop'): # a hen house of old boards and withies on short legs
    F=.24; B0=-d/2; fl=.3
    for sx in (-1,1):
        for z in (B0+.05,F-.05): timber((sx*(w/2-.06),0,z),(sx*(w/2-.06),(h-.05) if z<0 else h-.2,z),.07,.07,vary(GREY,.12),up=E3,segs=2)
    boards(-w/2+.02,w/2-.02,B0,F,3,lambda a,b,t:(a,fl+t,b),.025,tint=GREY)
    boards(-w/2,w/2,fl,h-.1,4,lambda a,b,t:(a,b,B0+.03-t),.022,tint=GREY)
    for sx in (-1,1): boards(B0,F,fl,h-.16,4,lambda a,b,t,sx=sx:(sx*(w/2-.03+t),b,a),.02,tint=GREY)
    for x0,x1 in ((-w/2+.08,-.2),(.2,w/2-.08)): m_=round((x1-x0)/.105); wickerwall([(x0+(x1-x0)*i/m_,fl+.02,F-.03) for i in range(m_+1)],h-.52-.02,15,.0075,(.85,.66,.45),closed=False)
    timber((-.21,fl,F-.03),(-.21,h-.2,F-.03),.05,.05,GREY,up=E3,segs=1); timber((.21,fl,F-.03),(.21,h-.2,F-.03),.05,.05,GREY,up=E3,segs=1); timber((-w/2,h-.2,F-.03),(w/2,h-.2,F-.03),.06,.06,GREY,segs=2)
    sl=(h-.02-(h-.19))/(d-.12); boards(-w/2-.05,w/2+.05,B0-.0,F+.14,4,lambda a,b,t:(a,h-.02-(b-B0)*.2+t-.03,b),.024,gap=.003,tint=GREY,uneven=.05)
    with moved(0,fl+.02,-.1): heap('straw',.7,.26,.13,HAY,seed=6); [lathe('stucco',[(0,-.029),(.014,-.024),(.022,0),(.016,.024),(0,.033)],(x,.14,z),9,(1.05,.95,.82),dens=.3) for x,z in ((.03,.1),(.09,.13),(-.03,.14))]
    q0,q1=(0,.0,d/2-.01),(0,fl+.03,F-.02); timber(q0,q1,.17,.025,GREY,segs=1); [box('oldwood',(-.09,.05+i*.07,d/2-.055-i*.052),(.09,.065+i*.07,d/2-.035-i*.052),.003,GREY,0,dens=.4) for i in range(4)]
    spikes([((rnd.uniform(-.16,.16),fl+.04,F-.05),(0,-.2,1)) for _ in range(24)],.4,(.08,.2)); pot('dish',.55,.0,d/2-.12,1.,(.85,.7,.55)); lathe('straw',[(0,.014),(.09,.012)],(.55,0,d/2-.12),10,(1.3,1.1,.7),dens=.3)
for w,h,d,p in each('dung'):
    heap('mud',w/2,d/2,h,lambda x,y,z:mix((.5,.42,.32),(.92,.78,.45),clamp(1.5*noise(x,z,.22,23)-.45)*clamp(y/h+.4)),seed=8,n=(9,34),bump=.34,p=1.7)
    RT=[]
    for _ in range(150): a,q=rnd.uniform(0,6.283),rnd.random()**.6; RT.append(((w/2*q*.95*math.cos(a),h*(1-q**1.7)*.97,d/2*q*.95*math.sin(a)),(math.cos(a),.35,math.sin(a))))
    spikes(RT,.9,(.08,.24),.006,((1.1,.9,.5),(.8,.62,.35)))
    with moved(.35,h*.72,-.1):
        with lean(.3,.2): haft(-.2,1.2,.016)
# ================================================================ work in the yard
from gear import axe
TAU=6.2832
for w,h,d,p in each('pitching'): # pine pitch melting over a small fire, to line this year's jars
    r_=.42
    for i in range(11): a=i*TAU/11+rnd.uniform(-.1,.1); lump('fieldstone',r_*math.cos(a),-.02,r_*math.sin(a),rnd.uniform(.08,.115),vary((.62,.56,.5),.2),rnd.uniform(.12,.17),seg=7)
    heap('dirt',.36,.36,.05,(.36,.33,.31),n=(3,16),seed=3); fire(0,.05,0,.42,.44,.24,.24,hours=(6.5,17.5))
    for i in range(7): a=i*TAU/7+.3; tube('bark',[(.06*math.cos(a),.09,.06*math.sin(a)),(rnd.uniform(.32,.46)*math.cos(a),.06,rnd.uniform(.32,.46)*math.sin(a))],[.022,.03],vary((.34,.27,.23),.2),6,.4)
    T_3=[(.62*math.cos(a),0,.62*math.sin(a)) for a in (.5,2.6,4.7)]; top_=(0,1.42,0)
    for q in T_3: tube('wood_beam',[q,(q[0]*.5,.72,q[2]*.5),(-q[0]*.09,1.56,-q[2]*.09)],[.032,.03,.024],vary((.6,.48,.38),.15),7,.5)
    coil(0,1.38,0,.05,turns=4,t=.012)
    tube('bronze',[(0,1.4,0),(0,.86,0)],.007,(.4,.37,.34),5,.3); BK=(.34,.31,.29); lathe('bronze',[(0,.42),(.1,.425),(.18,.46),(.225,.54),(.23,.62),(.2,.69),(.215,.705),(.21,.715),(.185,.7),(.19,.66),(0,.655)],(0,0,0),28,BK,dens=.6); lathe('must',[(.192,.665),(0,.667)],(0,0,0),20,(.07,.05,.04),dens=.6); tube('bronze',[(-.205,.7,0),(-.14,.82,0),(0,.87,0),(.14,.82,0),(.205,.7,0)],.007,BK,5,.3)
    tube('wood_fine',[(.1,.67,.02),(.3,1.12,.1)],.012,(.45,.34,.26),6,.5)
    for a,t in ((3.6,.3),(5.6,.5)): # lumps of raw pitch, and a brush of rags on a stick
        [lump('marble',.95*math.cos(a)+rnd.uniform(-.12,.12),0,.95*math.sin(a)+rnd.uniform(-.12,.12),rnd.uniform(.04,.07),(.16,.1,.07),seg=6) for _ in range(4)]
    blades([(rnd.gauss(0,.8),.012,rnd.gauss(0,.8)) for _ in range(90)],(.05,.16))
for w,h,d,p in each('pitchjars'): # washed and drying: they lean from both sides on the rail of a rack, their points set in the straw
    heap('straw',w*.56,d*.62,.08,(1.1,.95,.68),n=(4,22),seed=5); blades([(rnd.uniform(-w*.55,w*.55),.06,rnd.uniform(-d*.6,d*.6)) for _ in range(140)],(.08,.24),lift=.03)
    RY,TH,OUT=.55,.3,.352 # height of the rail, how far the jars tip, and how far from the rail their points stand
    def jar(x,side,tint,k=1.):
        with moved(x,.02,side*OUT):
            with lean(side*TH): amph(k,0,math.pi/2,tint,14)
    for i in range(5): jar(-.82+i*.36,1 if i%2 else -1,((1.02,.88,.76),(.86,.95,.98),(1.05,.84,.68),(.93,.98,.98),(.88,.8,.74))[i])
    st=rnd.getstate(); rnd.seed(77) # what follows leaves the rest of the yard's chances as they were
    for i,(x,s_) in enumerate(((-.82,1),(-.1,1),(.62,1),(-.46,-1),(.26,-1))): jar(x,s_,((.8,.86,.88),(1.04,.86,.72),(.95,.99,.99))[i%3],.97)
    R_=(.62,.5,.4)
    tube('wood_beam',[(-1.12,RY+.012,0),(-.3,RY-.004,.006),(.45,RY,-.006),(1.02,RY+.01,0)],.03,R_,8,.6)
    for x in (-1.04,.92): # crossed legs at either end, tied where they meet
        for s_ in (-1,1): tube('wood_beam',[(x+s_*.022,-.03,s_*.3),(x+s_*.022,RY-.02,s_*.012),(x+s_*.022,RY+.15,-s_*.07)],[.03,.027,.022],vary(R_,.12),7,.6)
        coil(x,RY-.05,0,.045,turns=4,t=.009)
    rnd.setstate(st)
for w,h,d,p in each('drying'): # figs, grapes and split plums on reed mats in the sun
    k_=p['at'][0]<47; OA=(.72,.6,.48)
    for sx in (-1,1):
        x=sx*(w/2-.3); timber((x,h-.07,-d/2+.04),(x,h-.07,d/2-.04),.07,.07,vary(OA,.14),'oldwood',.008,segs=1)
        for sz in (-1,1): timber((x-.13*sx,0,sz*(d/2-.06)),(x+.04*sx,h-.1,sz*(d/2-.2)),.05,.05,vary(OA,.14),'oldwood',.008,up=E3,segs=1); timber((x+.2*sx,0,sz*(d/2-.06)),(x+.02*sx,h-.1,sz*(d/2-.2)),.05,.05,vary(OA,.14),'oldwood',.008,up=E3,segs=1)
    for i in range(24): z=-d/2+.03+(d-.06)*i/23; tube('straw',[(-w/2+rnd.uniform(-.03,.03),h-.02,z),(0,h-.028,z),(w/2+rnd.uniform(-.03,.03),h-.02,z)],.014,vary((1.05,.88,.6),.16),5,.4,caps=False)
    for x in (-w/2+.25,0,w/2-.25): tube('sacking',[(x,h-.006,-d/2),(x,h-.008,d/2)],.006,(.7,.55,.36),4,.3)
    if k_:
        for i in range(15):
            for j in range(8):
                if rnd.random()<.08: continue
                x,z=-w/2+.13+i*(w-.26)/14+rnd.uniform(-.025,.025),-d/2+.1+j*(d-.2)/7+rnd.uniform(-.025,.025); t=vary(rnd.choice(((.42,.24,.3),(.36,.2,.27),(.5,.38,.24))),.18); lathe('leather',[(0,.0),(.029,.005),(.029,.018),(.01,.032),(0,.034)],(x,h-.008,z),7,mul(t,1.5),lambda b,q,e=rnd.uniform(0,6):1+.09*math.sin(2*b+e),dens=.3)
    else:
        for i in range(26): # bunches shrinking to raisins
            x,z=rnd.uniform(-w/2+.16,w/2-.16),rnd.uniform(-d/2+.14,d/2-.14); a=rnd.uniform(0,6); t=rnd.choice(((.3,.16,.24),(.38,.2,.2),(.55,.5,.26)))
            for _ in range(11): q=rnd.random(); s_=(1-q)*.045; lathe('grapeskin',[(0,.002),(.0125,.009),(0,.019)],(x+(q*.17-.08)*math.cos(a)+rnd.gauss(0,s_),h-.008+max(0,rnd.gauss(.004,.008)),z+(q*.17-.08)*math.sin(a)+rnd.gauss(0,s_)),5,vary(t,.2),dens=.15)
    with here(w/2+.28,.1,.5): basket(.23,.3); [lathe('leather',[(0,0),(.031,.012),(.022,.032),(0,.038)],(rnd.gauss(0,.08),.24+rnd.uniform(0,.03),rnd.gauss(0,.08)),7,vary((.6,.35,.42),.2),dens=.3) for _ in range(22)] if k_ else [lathe('grapeskin',[(0,0),(.0115,.006),(.0105,.014),(0,.019)],(rnd.gauss(0,.09),.25+rnd.uniform(0,.03),rnd.gauss(0,.09)),5,vary((.3,.16,.24),.2),dens=.15) for _ in range(70)]
for w,h,d,p in each('linepost'):
    timber((0,-.1,0),(.02,h,0),.085,.085,vary((.66,.54,.43),.12),'oldwood',.014,up=E3,segs=3,crook=.02); lump('fieldstone',.09,-.02,.05,.1,(.8,.74,.64),.12); lump('fieldstone',-.08,-.02,-.07,.09,(.85,.76,.62),.1)
def cloth(x0,w,h,t,mat,seed,tunic,line,hem): # thrown over the line: the long side in front, the short one behind; tunic = with its short wide sleeves
    r=random.Random(seed); a,b=r.uniform(0,6),r.uniform(0,6); su,sv=SCALE[mat]; n=16
    for side,hh in ((1,h),(-1,h*r.uniform(.55,.75))):
        Ys=[0,.02,.12,.24,.27,.4,.6,.8,.94,1.]; ch=lib.k.chart(Z,w*1.1,hh,.9); W_=lambda y:w/2*(1 if not tunic or y<=.24 else .64)
        def P(i,j): y=Ys[j]; u=(i/n*2-1); x=u*W_(y)*(1-.03*y); X_=x0+x; f=(y*hh)**.7; return (X_+.02*math.sin(y*5+a)*y,line(X_)+.008*(j<1)-y*hh*(1-.02*math.cos(u*4+b))-.012*(y>.9)*math.sin(u*7+b),side*(.009+.016*min(1,y*hh*9)+.014*f)+.05*f*math.sin(u*w*8.5+a)*(.5+.5*math.sin(u*3+b))+.025*f*math.sin(u*w*19+b)+.04*(y*hh)**2)
        for j in range(len(Ys)-1):
            for i in range(n):
                I=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; A=[P(*q) for q in I]; nn=X(S(A[1],A[0]),S(A[3],A[0])); nn=nn if nn[2]*side>0 else K(nn,-1); T_=lambda q:mul(hem if hem and Ys[q[1]]>=.94 else t,(.86+.14*math.cos(q[0]/n*w*9+a))*(1.05-.1*Ys[q[1]])); poly(mat,A,[(q[0]/su,q[1]/sv) for q in A],[(ch,q[0]-x0+w*.55,Ys[k_[1]]*hh) for q,k_ in zip(A,I)],[T_(q) for q in I],nn)
for w,h,d,p in each('washing'): # the household's working clothes and two blankets
    L=lambda x:h-.09-.13*(1-(2*x/w)**2); tube('sacking',[(-w/2+w*i/14,L(-w/2+w*i/14),0) for i in range(15)],.007,(.85,.7,.5),5,.4,caps=False)
    for x,ww,hh,t,m,sd,kind in ((-2.0,1.15,1.1,(.78,.66,.48),'linen',1,0),(-.95,.98,.98,(.95,.88,.74),'linen',2,1),(-.02,.96,1.02,(.5,.36,.26),'wool',3,1),(.92,.94,.92,(.98,.92,.8),'linen',4,1),(2.05,1.2,1.2,(.42,.16,.13),'wool',5,0)):
        cloth(x,ww,hh,t,m,sd,kind,L,(.5,.18,.13) if sd in (2,4) else mul(t,.62) if kind==0 else None)
for w,h,d,p in each('woodpile'): # split oak and vine roots for the kitchen and the furnace, against the warm wall
    y=.07; j=0
    while y<h-.05:
        x=-w/2+.07+(j%2)*.06; lim=w/2-.07-.05*max(0,j-6)
        while x<lim:
            r=rnd.uniform(.05,.078); full=rnd.random()<.3; a0=rnd.uniform(0,6.28); m_=8 if full else 5; O=[(r*math.cos(a0+(6.283 if full else 3.4)*i/m_)*(1+.08*rnd.random()),r*math.sin(a0+(6.283 if full else 3.4)*i/m_)*(1+.08*rnd.random())) for i in range(m_ if full else m_+1)]; z0,z1=-d/2+rnd.uniform(0,.06),d/2-rnd.uniform(0,.09); cx=x+r*.9; cy=y+rnd.uniform(-.012,.012); W_=vary((.92,.72,.5),.16); B_=vary((.44,.36,.3),.2); ch=lib.k.chart(Z,.95,.55,.45); n=len(O); g=sum(q[0] for q in O)/n,sum(q[1] for q in O)/n
            for i in range(n):
                p0,p1=O[i],O[(i+1)%n]; bark=full or i<n-1; lib.k.poly(Z,'bark' if bark else 'wood_fine',[(cx+p0[0],cy+p0[1],z0),(cx+p1[0],cy+p1[1],z0),(cx+p1[0],cy+p1[1],z1),(cx+p0[0],cy+p0[1],z1)],[(i*.06,0),(i*.06+.06,0),(i*.06+.06,.9),(i*.06,.9)],[(ch,0,i*.06),(ch,0,i*.06+.06),(ch,.9,i*.06+.06),(ch,.9,i*.06)],B_ if bark else W_,(p0[0]+p1[0]-2*g[0],p0[1]+p1[1]-2*g[1],0),True,False)
            c2=lib.k.chart(Z,.2,.2,.6); lib.k.poly(Z,'wood_fine',[(cx+q[0],cy+q[1],z1) for q in O],[(q[0]*3,q[1]*3) for q in O],[(c2,q[0]+.1,q[1]+.1) for q in O],W_,E3); x+=r*1.86+.004
        y+=.112; j+=1
    for s in (-1,1): timber((s*(w/2-.0),0,d/2-.2),(s*(w/2+.03),h+.1,d/2-.2),.07,.07,vary((.62,.5,.4),.14),'oldwood',.01,up=E3,segs=2)
    blades([(rnd.uniform(-w*.6,w*.6),.012,d/2+abs(rnd.gauss(0,.35))) for _ in range(60)],(.03,.1))
for w,h,d,p in each('chopblock'):
    t=(.5,.4,.33); lathe('bark',[(.3,-.02),(.275,.05),(.262,.25),(.268,h-.03),(.255,h)],(0,0,0),22,t,lambda a,i:1+.04*math.sin(5*a+i*.4)+.025*math.sin(11*a),dens=.7); lathe('wood_fine',[(.256,h-.001),(.15,h+.004),(0,h+.002)],(0,0,0),22,(.92,.74,.54),lambda a,i:1+.04*math.sin(5*a+1.6)+.025*math.sin(11*a),dens=1.)
    for _ in range(9): a=rnd.uniform(-.5,.5); x,z=rnd.uniform(-.12,.12),rnd.uniform(-.12,.12); lib.k.poly(Z,'dirt',[(x-.07*math.cos(a),h+.006,z-.07*math.sin(a)),(x+.003,h+.006,z-.004),(x+.07*math.cos(a),h+.006,z+.07*math.sin(a)),(x-.003,h+.006,z+.004)],[(0,0),(.05,0),(.1,.01),(.05,.01)],[(lib.k.chart(Z,.04,.04,.5),.02,.02)]*4,(.3,.22,.16),E2)
    with here(.03,.0,.6,h-.02): # the axe left in it
        with pose(lambda q:(q[0],.75*.0+(.665-q[1])*.42+.02+q[2]*.0+.0,q[2]+(.665-q[1])*.9)) if 0 else pose(lambda q:(q[2],.03+(.66-q[1])*.55-q[0]*.84,(.66-q[1])*.84+q[0]*.55)): axe(.72)
    for i in range(10): # split pieces round the block
        a=rnd.uniform(0,6.28); q=rnd.uniform(.42,.95); b=rnd.uniform(0,3); x,z=q*math.cos(a),q*math.sin(a); timber((x-.2*math.cos(b),.045,z-.2*math.sin(b)),(x+.2*math.cos(b),.045+.02*rnd.random(),z+.2*math.sin(b)),rnd.uniform(.05,.08),rnd.uniform(.06,.09),vary((.9,.7,.5),.16),'wood_fine',.012,segs=1)
    blades([(rnd.gauss(0,.45),.012,rnd.gauss(0,.45)) for _ in range(150)],(.02,.07),w=.012,tints=((1.2,1.,.7),(1.05,.82,.55)))
for w,h,d,p in each('basketstack'): # pickers' baskets, empty, one in another
    for x,z,n_,l_ in ((-.45,.0,5,.03),(.05,.12,4,-.04),(.5,-.05,3,.02)):
        for i in range(n_): basket(.25,.33,x+l_*i+rnd.uniform(-.012,.012),.002+i*.115,z+rnd.uniform(-.012,.012),vary((.86,.66,.42),.14))
    with here(-.08,.42,.4,.21):
        with pose(lambda q:(q[0],q[2]*1.,.0+q[1])): basket(.25,.33,tint=(.82,.62,.4))
for w,h,d,p in each('handcart'): # two solid wheels, a bed of boards, hurdles for sides; pumpkins and cabbages from the kitchen garden
    OA=(.66,.53,.42); yb=.52
    for s in (-1,1):
        wx=s*(w/2-.03); lathe('oldwood',[(0,-.03),(.4,-.03),(.415,-.02),(.415,.02),(.4,.03),(0,.03)],(0,0,0),30,vary(OA,.1),axis=lambda q,wx=wx:(wx+q[1],.415+q[0],.12+q[2]),dens=.7); lathe('bronze',[(.41,-.026),(.422,-.026),(.422,.026),(.41,.026)],(0,0,0),30,(.42,.38,.35),axis=lambda q,wx=wx:(wx+q[1],.415+q[0],.12+q[2]),dens=.4); lathe('oldwood',[(0,-.06),(.07,-.06),(.07,.06),(0,.06)],(0,0,0),12,vary(OA,.1),axis=lambda q,wx=wx:(wx+q[1],.415+q[0],.12+q[2]),dens=.5)
        for q_ in (-.2,.2): box('oldwood',(wx+s*.028,.2,.12+q_-.03),(wx+s*.045,.63,.12+q_+.03),.004,vary(OA,.12),1,dens=.5)
        timber((s*.36,yb-.04,d/2+.02),(s*.36,yb-.06,-d/2+.55),.07,.07,vary(OA,.1),'oldwood',.01,segs=2); tube('wood_beam',[(s*.36,yb-.06,-d/2+.6),(s*.33,yb-.16,-d/2+.1),(s*.3,yb-.33,-d/2-.32)],[.034,.03,.024],vary((.72,.58,.44),.1),8,.6)
    timber((-w/2-.02,.415,.12),(w/2+.02,.415,.12),.07,.07,vary(OA,.1),'oldwood',.012,segs=1); [plank((-.42,yb-.005,z0),(.42,yb+.02,z0+.19),OA,0,'oldwood',.005) for z0 in [-d/2+.58+i*.2 for i in range(9)] if z0+.19<d/2+.05]
    tube('wood_beam',[(-.3,0,-d/2+.42),(-.34,yb-.1,-d/2+.5)],.022,vary(OA,.1),6,.5); tube('wood_beam',[(.3,0,-d/2+.42),(.34,yb-.1,-d/2+.5)],.022,vary(OA,.1),6,.5) # the legs it rests on
    for s in (-1,1):
        for z in (-d/2+.66,.1,d/2-.04): timber((s*.41,yb,z),(s*.44,yb+.34,z),.035,.035,vary(OA,.12),'oldwood',.006,up=E3,segs=1)
        for y in (.1,.2,.3): tube('wood_fine',[(s*(.41+.09*y),yb+y,-d/2+.6),(s*(.415+.09*y),yb+y+.006,0),(s*(.41+.09*y),yb+y,d/2)],.013,vary((.85,.68,.48),.15),5,.4)
    def cabbage(x,y,z,r):
        e=rnd.uniform(0,6); lathe('linen',[(0,0),(r*.5,r*.05),(r*.95,r*.5),(r*.9,r*1.05),(r*.5,r*1.5),(0,r*1.62)],(x,y-r*.6,z),16,vary((.42,.52,.28),.12),lambda a,i:1+.05*math.sin(5*a+e+i),dens=.6)
        for i in range(6): a=i*1.047+e; q=lambda u,v,o:(x+(r*(1.03+.2*v*v)+o)*math.cos(a+u*.62),y-r*.6+r*(.25+1.05*v),z+(r*(1.03+.2*v*v)+o)*math.sin(a+u*.62)); ch=lib.k.chart(Z,.1,.1,.6); [poly('linen',[q(u,v,0),q(u+.5,v,0),q(u+.5,v+.33,0),q(u,v+.33,0)],[(u*.2,v*.2),(u*.2+.1,v*.2),(u*.2+.1,v*.2+.07),(u*.2,v*.2+.07)],[(ch,.05+u*.04,v*.09),(ch,.07+u*.04,v*.09),(ch,.07+u*.04,v*.09+.03),(ch,.05+u*.04,v*.09+.03)],[vary((.4,.55,.27),.1)]*4,(math.cos(a+u*.62+.15),.2,math.sin(a+u*.62+.15))) for u in (-1,-.5,0,.5) for v in (0,.33,.66)]
    def pumpkin(x,y,z,r,t): lathe('stucco',[(0,.0),(r*.5,.004),(r*.9,r*.28),(r,r*.62),(r*.88,r*1.0),(r*.5,r*1.22),(r*.16,r*1.18),(0,r*1.12)],(x,y,z),32,t,lambda a,i:1-.11*abs(math.cos(4.5*a))**6,dens=.7); tube('bark',[(x,y+r*1.1,z),(x+.01,y+r*1.34,z+.015)],[.016,.011],(.6,.6,.36),6,.3)
    for x,z,r,t in ((-.2,-.25,.19,(.9,.62,.3)),(.2,-.1,.17,(.62,.62,.34)),(-.18,.17,.16,(.78,.7,.42)),(.16,.32,.2,(.92,.58,.26)),(-.2,.58,.17,(.66,.6,.32))): pumpkin(x,yb+.02,z,r,vary(t,.12))
    pumpkin(.0,yb+.2,.08,.14,(.85,.6,.3))
    with here(.12,.78,.3,yb+.02): basket(.22,.26); [cabbage(a,b,c,.085) for a,b,c in ((-.09,.2,.05),(.08,.2,.07),(.01,.21,-.1),(.01,.29,.0))]
for w,h,d,p in each('bench'):
    plank((-w/2,h-.06,-d/2),(w/2,h,d/2),(.76,.64,.52),0,'oldwood',.012); [stonebox((s*(w/2-.3)-.11,-.03,-d/2+.02),(s*(w/2-.3)+.11,h-.06,d/2-.02),vary((.85,.78,.68),.12),.015,('-y','+y'),.006) for s in (-1,1)]
    with here(-.62,.05,.4,h): coil(0,.0,0,.11,turns=3,t=.01)
for w,h,d,p in each('amphorae'):
    for i in range(8):
        with moved(-w/2+.15+i*(w-.3)/7,0,-d/2+.27+.05*(i%2)): amph(h*rnd.uniform(.93,.99),.15,math.pi/2+rnd.uniform(-.25,.25),stop=i>4)
    for y in (.3,): timber((-w/2,y,d/2-.32),(w/2,y,d/2-.32),.05,.08,GREY,segs=2)
    for s in (-1,1): timber((s*(w/2-.03),0,d/2-.32),(s*(w/2-.03),.42,d/2-.32),.07,.07,GREY,up=E3,segs=1); timber((s*(w/2-.03),.3,d/2-.32),(s*(w/2-.03),.3,-d/2),.05,.06,GREY,segs=1)
for w,h,d,p in each('mountingblock'):
    stonebox((-w/2,-.02,-d/2),(w/2,h,.02),STN,.03,('-y',),.006,dens=.9); stonebox((-w/2+.01,-.02,.025),(w/2-.02,h*.5,d/2),vary(STN,.08),.03,('-y',),.006,dens=.9)

# ================================================================ the gate passage
x0,z0,x1,z1=edges('gate'); boards(30.36,34.5,54,58,14,lambda a,b,t:(a,3.5-t,b),.02,.008,(.7,.58,.47),'wood_boards',dens=.5)
beams_((30.5,54,34.35,58),3.27,'z',.72,.17,.22,(.62,.5,.4))
stonebox((29.98,-.05,54),(30.42,.022,58),(.8,.74,.64),.012,('-y',),.002)

# ================================================================ hay store
hayt=limes((.95,.87,.74),MUDC,.35,31,2.9,0,.3,.35); room_skin('hay',hayt,{'S':[(33.6,.6,.45,.5)],'E':[(41.4,2.1,.35,.4),(44.7,.5,.5,.4)],'N':[(33.5,1.7,.4,.5)]},size=lambda a,y:.5,seed=30,lamps={'E':[(44.45,1.86)]},root=.8,least=.2)
boards(30.5,34.05,40.5,45.5,17,lambda a,b,t:(a,2.9-t,b),.02,.009,(.62,.5,.4),'wood_boards',dens=.5,skip=('-y','+x','-x')); beams_((30.5,40.5,34.05,45.5),2.7,'x',.8,.15,.18,round_=True)
bracket(34.05,1.8,44.45,'-x',always=False)
for w,h,d,p in each('hay'):
    bulk('straw',w-.02,h,d,lambda x,y,z:mul(mix(HAY,(.75,.68,.42),clamp(1.5*fbm(x+z,y,.8,33)-.4)),.55+.45*clamp(y/.8)),n=(24,22),bump=.11,seed=35)
    for z in (-d/2+.1,-d/6,d/6,d/2-.1): timber((w/2-.03,0,z),(w/2-.03,1.0,z),.08,.09,vary(TIMB,.12),up=E3,segs=2)
    for y in (.2,.52,.84): timber((w/2+.01,y,-d/2+.03),(w/2+.01,y,d/2-.03),.03,.17,vary(GREY,.14),segs=4,crook=.01)
    RT=[]
    for _ in range(130): z=rnd.uniform(-d/2+.1,d/2-.1); y=rnd.uniform(.95,h-.2); RT.append(((w/2*(1-.12*(y/h)**3)-.02,y,z),(1,-.3,0)))
    spikes(RT,.7,(.12,.34),.006)
for (x,z,rx,rz) in ((33.2,41.5,.8,.8),(33.1,43.3,.75,1.),(33.4,44.9,.55,.45)):
    with at(x,z): heap('straw',rx,rz,.035,(1.0,.85,.56),seed=int(z*9),n=(3,16),bump=.5,p=2.2)
blades([(rnd.uniform(32.9,34),.012,rnd.uniform(40.6,45.4)) for _ in range(110)])
for x,a,f in ((33.05,.13,hayfork),(33.45,.11,woodrake),(33.8,.12,broomstick)):
    with wall(x,45.47,'-z'):
        with moved(0,0,.24):
            with lean(a): f()
with wall(33.35,40.5,'+z',1.75): X_=pegrail(1.1,4); coil(X_[0],-.13,.05,.13,axis=lambda p:(p[0],-.13+(p[2]-.05),.05+(p[1]+.13)*1.)); basket(.16,.18,X_[2],-.2,.13)

# ================================================================ lodge: two men sleep here by turns and mind the gate
lodge=limes((.98,.9,.78),MUDC,.3,41,2.9,0,.35,.3,dado=(.56,.4,.27),h=.95,line=(.36,.24,.16)); room_skin('lodge',lodge,{'W':[(51.6,.5,.4,.35)],'E':[(49.6,2.,.45,.4),(52.6,.35,.5,.35)]},size=lambda a,y:.5,seed=40,lamps={'E':[(49.2,1.86)],'S':[(31.6,1.81)]},root=.8,least=.2,at_y=(.95,.995))
boards(46,53.5,30.5,34.05,12,lambda a,b,t:(b,2.9-t,a),.02,.008,(.62,.5,.4),'wood_boards',dens=.5,skip=('-y','+x','-x')); beams_((30.5,46,34.05,53.5),2.68,'x',.85,.15,.2)
bracket(34.05,1.8,49.2,'-x',always=False); bracket(31.6,1.75,53.5,'-z',always=False)
for i,(w,h,d,p) in enumerate(each('pallet')): cot(w,h,d,((.4,.15,.11),(.28,.35,.4))[i%2],(-1,1)[i%2],(lambda q,c:(.75,.62,.42) if .8<q<.86 or .9<q<.93 else None) if i else None,('thrown','made')[i%2],seed=i+1,patch=(.36,.33,.28) if i else None)
for w,h,d,p in each('table'): # a board on crossed legs, with a game of dice left on it
    boards(-w/2,w/2,-d/2,d/2,3,lambda a,b,t:(a,h-.035+t,b),.035,.004,(.85,.66,.5),'wood_boards')
    for s in (-1,1):
        for e in (-1,1): timber((s*(w/2-.13),0,e*(d/2-.05)),(s*(w/2-.13),h-.035,-e*(d/2-.09)),.05,.06,vary(OAK,.1),'wood_beam',.008,up=E1,segs=1)
    timber((-w/2+.13,h*.5,0),(w/2-.13,h*.5,0),.04,.05,OAK,'wood_beam',.008,segs=1); oillamp(.42,h,-.1,2.2); pot('jug',-.42,h,-.08,.95); pot('cup',-.18,h,.1,1.1); pot('cup',.2,h,-.13,1.1)
    for x,z,a in ((.0,.02,.3),(.045,.05,1.),(-.03,.075,.7)):
        with here(x,z,a,h): box('stucco',(-.009,0,-.009),(.009,.018,.009),.002,(1.05,.95,.78),0,dens=.3); [box('stucco',(u-.0015,.0175,v-.0015),(u+.0015,.0186,v+.0015),0,(.1,.07,.06),0,dens=.1) for u,v in ((-.004,-.004),(.004,.004),(0,0))]
    lathe('leather',[(0,.004),(.03,0),(.034,.03),(.03,.075),(.034,.085),(.028,.084),(.024,.03),(0,.02)],(.12,h,.13),12,(.8,.55,.4),dens=.4); lathe('leather',[(0,0),(.085,.002),(.095,.02),(.09,.045),(.05,.065),(0,.068)],(-.4,h,.13),18,(1.4,.95,.6),dens=.5)
for w,h,d,p in each('shelf'):
    Y=shelf(w,h,d,3,back=False)
    x=-w/2+.2
    while x<w/2-.2: pot('jar',x,Y[0],0,rnd.uniform(.55,.72),(.95,.8,.68)); x+=rnd.uniform(.25,.32)
    for i in range(4): pot('bowl',-.45+rnd.uniform(-.01,.01),Y[1]+i*.03,0,1,(1.05,.75,.58))
    pot('pot',-.05,Y[1],.02,.95,(.55,.47,.42)); pot('jug',.3,Y[1],0,1); pot('cup',.52,Y[1],.06,1.1); pot('cup',.6,Y[1],-.03,1.1)
    with here(-.4,0,0,Y[2]): folded(.42,.28,3,0,((.42,.3,.2),(.5,.45,.38),(.33,.38,.4)),('wool',))
    basket(.15,.2,.2,Y[2],0); [lump('leather',.2+x,Y[2]+.15,z,.035,(1.1,.6,.4),.06) for x,z in ((0,0),(.06,.03),(-.05,.04),(.01,-.06))]; pot('flask',.5,Y[2],.05,1.3); basket(.17,.16,-.35,Y[3],0); sack(.3,.3,.35,Y[3],0)
for w,h,d,p in each('staffrack'): # cudgels, a crook, two boar spears and the horn that calls the house
    for s in (-1,1): timber((s*(w/2-.04),0,-d/2+.06),(s*(w/2-.04),h,-d/2+.06),.07,.07,vary(OAK,.1),'wood_beam',.01,up=E3,segs=2); timber((s*(w/2-.04),.05,-d/2+.05),(s*(w/2-.04),.05,d/2),.07,.08,OAK,'wood_beam',.01,segs=1)
    timber((-w/2,.07,d/2-.09),(w/2,.07,d/2-.09),.1,.05,OAK,'wood_beam',.01,segs=2)
    for y,z in ((h-.3,-d/2+.1),(.55,-d/2+.12)):
        timber((-w/2,y,z),(w/2,y,z),.05,.07,OAK,'wood_beam',.008,segs=2)
    for i,f in enumerate((lambda:spear(1.95),lambda:staff(1.45,True),lambda:staff(1.5),lambda:staff(1.35,True,(.6,.42,.3)),lambda:spear(1.9),lambda:staff(1.6))):
        with moved(-w/2+.17+i*(w-.34)/5,.09,d/2-.1):
            with lean(.12,rnd.uniform(-.02,.02)): f()
    tube('wood_fine',[(-.2+.0,h-.36,.0),(-.13,h-.43,.03),(-.02,h-.46,.04),(.09,h-.43,.04),(.17,h-.34,.03)],[.03,.026,.019,.012,.008],(.95,.82,.6),9); rope((-.2,h-.34,.0),(.17,h-.33,.03),.004,-.09,mat='leather',tint=(.5,.35,.25))
with wall(34.05,51.35,'-x',1.72):
    X_=pegrail(1.3,5)
    for i,(t,w_,h_,m_) in enumerate((((.36,.24,.16),.62,1.12,'wool'),((.5,.42,.32),.5,.95,'wool'))):
        with moved(X_[i*2],.0,.05): hung(w_,h_,t,m_,5,seed=i+3)
    with moved(X_[4],-.02,.06): lathe('straw',[(0,.05),(.07,.045),(.085,-.0),(.19,-.03),(.2,-.034),(.19,-.036),(.08,-.012),(0,-.01)],(0,0,0),20,(1.15,1.,.7),axis=lambda p:(p[0],-.16+p[2],.02+p[1]),dens=.5) # a straw hat
with at(33.4,48.9): heap('sacking',.44,.34,.06,lambda x,y,z:mul((.8,.64,.47),.75+.5*noise(x,z,.12,3)),seed=3,n=(5,22),bump=.3,p=3.2) # the watchdog's bed
pot('dish',33.7,0,49.35,1.3,(.8,.6,.45))
finish()
