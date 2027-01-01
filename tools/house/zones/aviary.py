"""The bird garden after Marcus Varro (On Farming 3.5): a paved court with two netted galleries for the songbirds and two long fish basins, and at its head the round dining pavilion with its ring of birds, its duck pond, its turning table, the stars that tell the hour and the hand that shows the wind."""
from garden import *
from carts import bunch
handmade(); rnd.seed(39)
A=lambda q:q*math.pi/180
CX,CZ=75.,14.6; OAKW=(.66,.53,.41); FIR=(.93,.77,.59); MARB=(.94,.89,.8); LIMES=(.95,.87,.74); SAND=(1.02,.93,.78); BRZ=(1.05,.92,.66); GOLD=(1.5,1.12,.5); EGYPT=(.17,.31,.5)
# ---------------------------------------------------------------- walls
def hues(seed,**o): return weathered((1,.95,.85),seed,**o)
def plainwall(axis,f,sg,a0,a1,y1=3.2,seed=0,n=2,dens=.6,y0=-.06,tint=None,size=None):
    r=random.Random(seed); B=[(r.uniform(a0,a1),r.random()**1.7*y1*.8,r.uniform(.2,.6),r.uniform(.14,.42)) for _ in range(n)]; skin(axis,f,sg,a0,a1,y0,y1,tint or hues(seed),holes_in(B,seed) if n else None,size=size or (lambda a,y:.5 if y<.7 else 1.),seed=seed,dens=dens)
plainwall('x',7.5,1,66.5,80.7,seed=1,n=3); plainwall('x',7.5,1,102,105,seed=2,n=1); plainwall('z',66.5,1,7.5,33.5,seed=3,n=5); plainwall('z',105,-1,7.5,33.5,seed=4,n=4); plainwall('x',22.1,1,80.7,102,seed=5,n=4,tint=weathered((1,.95,.85),5,dado=(.8,.52,.22),h=.92,line=(.45,.14,.1),green=.25))
plainwall('z',80.7,-1,21.7,22.1,seed=6,n=0); plainwall('z',102,1,21.7,22.1,seed=7,n=0)
for q in (('x',7,-1,66,105.5,3.2,8,5),('z',66,-1,7,33.5,3.2,9,4),('z',105.5,1,7,33.5,3.2,10,4)): plainwall(*q,dens=.3,y0=-.4,size=lambda a,y:1.)
PLA=limes((1,.93,.79),(.5,.4,.29),.5,11,5.4,.5,dirt=.34,dado=(.52,.19,.13),h=.95)
plainwall('x',33.5,-1,66.5,105,5.46,12,6,.6,tint=PLA); plainwall('x',33.5,-1,64,66,5.46,13,1,.35,-.3,PLA); plainwall('x',33.5,-1,105.5,110.1,5.46,14,1,.4,-.3,PLA)
eave('x',33.5,-1,64,110.1,5.45,.5,.38,.6)
for o in SH['openings']:
    x,z,w,d=o['rect']
    if abs(z-33.5)>.1: continue
    s,h=o.get('sill') or 0,o['head']; timber((x-.24,h+.09,33.47),(x+w+.24,h+.09,33.47),.12,.18,vary((.62,.5,.4),.12),'oldwood',.014,dens=.8)
    if s: box('marble',(x-.14,s-.09,33.38),(x+w+.14,s,33.52),.014,vary(LIMES,.1),0,('+z',))
    if not s: # the garden door at the end of the terrace walk: dressed stones up both sides and a worn threshold
        for e,o_ in ((x,-1),(x+w,1)): jambstones('x',33.5,-1,e,o_,0,h,deep=.1)
        doorstones((x,.021,33.44),(x+w,.021,33.98)); continue
    for a in (x-.11,x+w): box('limewash',(a,s,33.44),(a+.11,h,33.5),.012,(1,.93,.8),1,('+z',))
coping('x',66,105.5,7,7.5,3.2); coping('z',7.55,33.4,66,66.5,3.2); coping('z',7.55,33.4,105,105.5,3.2); coping('x',80.7,102,21.7,22.1,3.2)
reveal('z',24,25.3,105,105.5,0,2.2,sill='marble'); reveal('z',20,21.3,66,66.5,0,2.2,sill='marble')
for a0,a1,n_ in ((82.2,84.6,150),(86.6,89.,60),(91.,93.4,170),(95.4,97.8,90),(99.2,101.4,130)): trellis('x',22.1,1,a0,a1,.25,2.75,.3,climb=int(n_*1.7),seed=int(a0))
for a0,a1,n_ in ((75.2,78.,190),(80.2,83.,120),(85.,87.8,210),(96.2,98.8,170),(102.6,104.6,90)): trellis('x',33.5,-1,a0,a1,.3,3.6,.34,climb=int(n_*1.7),seed=int(a0),hues=((.45,.58,.26),(.58,.62,.28),(.78,.5,.2),(.72,.3,.16)))
# ---------------------------------------------------------------- ground
SOIL=lambda x,z:mul((.93,.9,.85),.8+.4*fbm(x,z,1.4,3)); GRASS=lambda x,z:mix((.8,.86,.66),(1.12,1.0,.62),clamp(fbm(x,z,2.6,5)*1.8-.35)); LEAFY=lambda x,z:mul(mix((.8,.86,.74),(1.1,1.0,.86),fbm(x,z,1.7,7)),.78+.35*noise(x,z,.7,9)); GRIT=lambda x,z:mul(mix((1.34,1.12,.82),(1.02,.8,.55),clamp(fbm(x,z,1.3,11)*2.2-.75)),.86+.26*fbm(x,z,.7,12)); TROD=lambda x,z:mul((1.0,.9,.76),.8+.34*fbm(x,z,.9,13))
def nearline(P,w): return lambda x,z:w-min(math.hypot(x-a-(c-a)*t,z-b-(d-b)*t) for (a,b),(c,d) in zip(P,P[1:]) for t in (clamp(((x-a)*(c-a)+(z-b)*(d-b))/((c-a)**2+(d-b)**2)),))
WAY=nearline([(66.2,20.65),(68.3,20.8),(69.4,21.9),(69.9,24.3)],.62)
ground((66.5,7.5,14.2,16.5),[(None,lambda x,z:5.45-math.hypot(x-CX,z-CZ),0),('dirt',lambda x,z:WAY(x,z)+wob(x,z,.16,.7),TROD),('duff',None,LEAFY)],step=.6,dens=.6)
ground((80.7,22.1,21.3,1.9),[('loam',lambda x,z:22.75-z+wob(x,z,.2,.8),SOIL),('lawn',None,GRASS)],step=.63,dens=.5)
ground((66.5,25.4,38.5,8.1),[('loam',lambda x,z:z-28.15+wob(x,z,.22,.8),SOIL),('lawn',None,GRASS)],step=.66,dens=.5)
ground((66.5,24,38.5,1.4),[('walk',None,GRIT)],lambda x,z:gentle(x,z)*.5+.004,.7,.6); ground((102,19.05,3,4.95),[('walk',None,GRIT)],lambda x,z:gentle(x,z)*.5+.003,.7,.6); ground((102,7.5,3,2.65),[('walk',None,GRIT)],lambda x,z:gentle(x,z)*.4,.7,.5)
edgetiles([(66.6,25.42),(104.9,25.42)],seed=1); edgetiles([(66.6,23.98),(69.1,23.98)],seed=2); edgetiles([(70.7,23.98),(101.98,23.98),(101.98,22.15)],seed=3)
BAS=[(82.15,10.5,18.1,1.8),(82.15,16.9,18.1,1.8)]; off=lambda x,z:-max(inside(b,x,z,-.02) for b in BAS); [ground(r_,[('dirt',None,(.5,.44,.36))],lambda x,z:-.008,3,.3) for r_ in ((80.7,12.2,24.3,4.8),(80.7,10.1,1.5,2.2),(100.2,10.1,4.8,2.2),(80.7,16.9,1.5,2.2),(100.2,16.9,4.8,2.2),(82.2,10.1,18,.45),(82.2,18.65,18,.45))]
trod=lambda x,z:.92+.2*clamp(1.2-abs(z-14.6)/2.4)-.12*clamp(1-abs(off(x,z))/.4)+.1*(noise(x,z,.8,15)-.5)
flagstones((80.62,12.3,24.36,4.6),.66,(.8,1.35),'x',worn=trod,seed=4); flagstones((80.7,10.2,24.28,2.1),.6,(.7,1.2),'x',inside_=off,worn=trod,seed=5); flagstones((80.7,16.9,24.28,2.13),.6,(.7,1.2),'x',inside_=off,worn=trod,seed=6)
# ---------------------------------------------------------------- the two galleries: x as in the world (the south one mirrored), z towards the court, the net at z=0, the wall behind at z=-2.5
PX=[80.85+i*2.625 for i in range(9)]
def feed(w,d,y,h,tint=(1,1,1),scale=1.): # a flat heap of seed
    n,m=8,4; su=.16*scale; ch=lib.k.chart(Z,w,d,.6); Q=lambda i,j:(lambda a,b:(a*w/2,y+h*(1-a**4)*(1-b*b)*(.8+.4*noise(a*2,b*2,1,3)),b*d/2))(-1+2*i/n,-1+2*j/m)
    for i in range(n):
        for j in range(m): I=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; poly('grain',[Q(*a) for a in I],[(Q(*a)[0]/su,Q(*a)[2]/su) for a in I],[(ch,a/n*w,b/m*d) for a,b in I],tint,E2)
def trough(w,h,d,mat='marble',tint=LIMES,foot=True,fill='seed'):
    t=.05; y=h*.45 if foot else 0
    if foot: [box(mat,(s*w*.32-.07,0,-d*.4),(s*w*.32+.07,y,d*.4),.015,mul(tint,.9),0,('+y','-y')) for s in (-1,1)]
    box(mat,(-w/2,y,-d/2),(w/2,y+t,d/2),.012,tint,0,()); [box(mat,(-w/2,y+t-.004,s*(d/2-t/2)-t/2),(w/2,h,s*(d/2-t/2)+t/2),.014,vary(tint,.06),0,('-y',)) for s in (-1,1)]; [box(mat,(s*(w/2-t/2)-t/2,y+t-.004,-d/2+t),(s*(w/2-t/2)+t/2,h-.003,d/2-t),.012,vary(tint,.06),0,('-y',)) for s in (-1,1)]
    if fill=='seed': feed(w-2*t,d-2*t,h-.06,.035,(1.1,1.05,.9))
    else: a,b=w/2-t+.006,d/2-t+.006; water([(-a,-b),(0,-b),(a,-b),(a,b),(0,b),(-a,b)],h-.045,.25)
def limb(p,d,L,r,depth,ch,tint,seed): # a branch and what grows out of it
    q=random.Random(seed); P=[p]; R=[r]; n=4
    for i in range(n): d=N(V(d,(q.uniform(-.28,.28),q.uniform(-.08,.22),q.uniform(-.28,.28)))); P.append(V(P[-1],K(d,L/n))); R.append(r*(1-.62*(i+1)/n))
    tube('bark',P,R,vary(tint,.1),6 if depth>1 else 4,.4 if depth>1 else .25,caps=depth==0 or depth>2)
    if depth:
        for i in range(2,n+1):
            for _ in range(1 if i<n else 2): a=q.uniform(0,TAU); e=N(V(K(d,.75),(math.cos(a)*.8,q.uniform(.0,.5),math.sin(a)*.8))); limb(P[i],e,L*q.uniform(.45,.68),R[i]*.8,depth-1,ch,tint,q.randrange(10**6))
def nestbasket(x,y,z,seed=0): # a round wicker nest on two pegs in the wall
    with moved(x,y,z):
        lathe('sacking',[(0,-.09),(.06,-.085),(.105,-.04),(.115,.01),(.108,.035),(.09,.03),(.085,-.01),(.05,-.05),(0,-.055)],(0,0,.13),14,vary((.9,.72,.5),.14),lambda t,i:1+.05*math.sin(9*t+i*3.1),dens=.5); blades([(rnd.uniform(-.07,.07),-.03,.13+rnd.uniform(-.07,.07)) for _ in range(9)],(.05,.12)); [tube('wood_fine',[(s*.07,-.07,-.01),(s*.07,-.075,.2)],.009,OAKW,5,.3) for s in (-1,1)]
def droppings(n,put,s=(.006,.016)):
    ch=speck(.3,.3,.4)
    for _ in range(n): x,y,z=put(); r=rnd.uniform(*s); a=rnd.uniform(0,6); poly('stucco',[(x+r*math.cos(a+k_*1.257)*rnd.uniform(.6,1.4),y+.0035,z+r*math.sin(a+k_*1.257)*rnd.uniform(.6,1.4)) for k_ in range(5)],[(.1*k_,.1) for k_ in range(5)],[(ch,.15,.15)]*5,(1.05,1.03,.97),E2)
def gallery(seed,flip):
    r=random.Random(seed)
    # painted wall, one garland to a bay
    ch=lib.k.chart(Z,21.3,3.2,1.); nx,ny=4,8; o=lambda a,y:-2.5+.014+.012*(fbm(a,y,1.2,seed)-.5)
    for b in range(-1,9):
        for i in range(nx):
            a0,a1=[max(80.7,min(102,80.85+(b+q/nx)*2.625)) for q in (i,i+1)]
            if a1-a0<.002: continue
            for j in range(ny):
                y0,y1=3.2*j/ny-.02*(j==0),3.2*(j+1)/ny; q=[(a0,y0),(a1,y0),(a1,y1),(a0,y1)]; U=lambda a:(lambda u:1-u if b%2 else u)((a-80.85)/2.625-b); f=lambda a,y:mul((1,.985,.95),1.02-.3*math.exp(-max(0,y)/.22)-.16*clamp(fbm(a,y*.4,1.3,seed+5)*2-.9)); poly('fresco_aviary',[(a,y,o(a,y)) for a,y in q],[(U(a),clamp(y/3.2,.004,.996)) for a,y in q],[(ch,a-80.7,max(0,y)) for a,y in q],[f(a,y) for a,y in q],E3)
    for x,s_ in ((80.72,1),(101.98,-1)):
        lo,hi=sorted((x,x+s_*.24)); box('stucco',(lo,0,-2.505),(hi,.98,-2.44),.012,(.5,.16,.11),1,('-z','-y'),dens=.8); box('stucco',(lo+.012*(s_<0),.98,-2.505),(hi-.012*(s_>0),2.96,-2.448),.012,(1,.93,.78),1,('-z',),dens=.8); box('stucco',(lo-.03,2.96,-2.505),(hi+.03,3.19,-2.42),.02,(1,.95,.84),0,('-z',),dens=.8)
        for i in range(3): box('marble',(x-.09,-.02,-2.44+i*.76),(x+.09,.05+r.uniform(-.006,.006),-1.69+i*.76),.016,vary((.8,.73,.6),.1),2,('-y',),dens=.7)
    # floor of sand, the kerb the net comes down to, the channel with its thread of water
    ground((80.7,-2.5,21.3,2.66),[('dirt',None,lambda x,z:mul(mix(SAND,(.8,.7,.54),clamp(fbm(x,z,1.1,seed+2)*1.9-.5)),.86+.24*noise(x,z,.4,seed)))],lambda x,z:.018+.014*(fbm(x,z,.9,seed)-.5),.66,.55)
    for i in range(16): a0,a1=80.7+21.3*i/16,80.7+21.3*(i+1)/16; box('marble',(a0+.003,0,-.17+r.uniform(-.004,.004)),(a1-.003,.2+r.uniform(-.004,.004),.17+r.uniform(-.004,.004)),.02,vary(mul(LIMES,.96),.1),0,('-y',),dens=.8)
    U_=[(-.12,.02),(-.12,.105),(-.105,.115),(-.075,.112),(-.062,.07),(.062,.07),(.075,.112),(.105,.115),(.12,.105),(.12,.02)]; sweep('marble',[(80.72,0,-.44),(101.98,0,-.44)],[(-a,b) for a,b in U_],tint=mul(LIMES,.84),dens=.6,ends=True); water([(80.74+21.22*i/14,-.508) for i in range(15)]+[(101.96-21.22*i/14,-.372) for i in range(15)],.092,.12)
    # columns, beam, poles to the wall, net over all of it
    for x in PX: pillar(x,0,2.78,.125,.195,(1,.95,.84),seed*20+int(x),18,low=(.95,(.62,.2,.13)),shaft='stucco',shade=1.6 if not flip else 4.7,green=.35)
    for a,b in zip(PX,PX[1:]): timber((a-.0,2.985+.19-.09,0),(b+.0,2.985+.19-.09,0),.24,.2,vary(OAKW,.12),'oldwood',.016,segs=3,crook=.004,dens=.8)
    P9=[80.95+i*21.1/18 for i in range(19)]
    for x in P9: j=r.uniform(-.03,.03); tube('bark' if r.random()<.25 else 'wood_beam',[(x+j,3.13,-2.5),(x+j+r.uniform(-.02,.02),3.14,-1.3),(x+j,3.2,.2)],[.05,.047,.04],vary(FIR,.16),7,.5)
    for a,b in zip(PX,PX[1:]): netsheet(lambda s,t,a=a,b=b:(a+(b-a)*s,3.245-.05*(math.sin(math.pi*s)*math.sin(math.pi*t))-.028*math.sin(s*TAU*2.2)**2-.015*t,.12-1.45*t),b-a,1.45,(6,3),n=E2,dens=.3)
    tube('sacking',[(x,3.25+.01*math.sin(x*5),.13) for x in lines(80.75,101.95,.9)],.009,(.86,.72,.52),5,.3)
    # the net in front, tied to hooks; at each end one with a small door
    for a,b in zip(PX,PX[1:]): nethang((a+.135,.03),(b-.135,.03),.225,2.95,(0,0,1),.055)
    for x,sg in ((80.85,-1),(101.85,1)):
        door=(sg<0)!=flip; z0=-1.5 if door else -.15; nethang((x,z0),(x,-2.44),.05,3.08,(sg,0,0),.035,ropes=(1,1,1))
        if door:
            for z in (-.72,-1.5): timber((x,.02,z),(x,3.05,z),.07,.07,vary(OAKW,.12),'oldwood',.01,up=E3,segs=2)
            nethang((x,-.15),(x,-.7),.22,3.05,(sg,0,0),.02); timber((x,1.93,-.72),(x,1.93,-1.5),.06,.07,vary(OAKW,.12),'oldwood',.01,segs=1); nethang((x,-.74),(x,-1.48),1.97,3.05,(sg,0,0),.012,ropes=(1,1,0)); q=x+sg*.045
            for z in (-.77,-1.45): timber((q,.06,z),(q,1.88,z),.03,.055,vary(FIR,.12),'wood_fine',.007,up=E3,segs=1)
            for y in (.09,.95,1.85): timber((q,y,-.77),(q,y,-1.45),.03,.055,vary(FIR,.12),'wood_fine',.007,segs=1)
            nethang((q,-.79),(q,-1.43),.12,.92,(sg,0,0),.012,ropes=(0,0,0),hooks=False); nethang((q,-.79),(q,-1.43),.98,1.82,(sg,0,0),.012,ropes=(0,0,0),hooks=False); [slab('leather',[(-.09,-.025),(.05,-.025),(.05,.025),(-.09,.025)],(q+sg*.017,y,-.77),(0,0,-1),E2,.006*sg,(.55,.38,.26),.001,dens=.4) for y in (.35,1.55)]; rope((q+sg*.03,1.0,-1.44),(q+sg*.03,.98,-1.53),.007,seg=2)
    # a narrow tiled roof along the wall for wet days, nests under it
    for i in range(13): x=81.4+i*1.655; timber((x,2.66,-2.5),(x,2.42,-1.52),.06,.08,vary(OAKW,.12),'wood_beam',.01,segs=1,ends=True,dens=.5); timber((x,2.2,-2.49),(x,2.44,-1.85),.05,.06,vary(OAKW,.12),'wood_beam',.008,segs=1,ends=False,dens=.4)
    for q in (0,.5,1): timber((80.75,2.72-.24*q*.96,-2.44+.9*q),(101.95,2.72-.24*q*.96,-2.44+.9*q),.05,.035,vary(OAKW,.1),'wood_beam',0,segs=6,dens=.4,ends=False)
    L_=math.hypot(1.0,.25); tileslope((80.72,2.485,-1.47),E1,N((0,.25,-1.)),21.26,L_,(1,1,1),.45,L_/2,sides=4,ends=True); flat('wood_boards',(80.75,2.745-.012,-2.48),E1,N((0,-.25,1.)),21.2,.98,(0,0),(.5,.4,.32),dens=.4) if 0 else None
    poly('wood_boards',[(80.75,2.735,-2.48),(101.95,2.735,-2.48),(101.95,2.49,-1.5),(80.75,2.49,-1.5)],[(0,0),(11.8,0),(11.8,.55),(0,.55)],[(lib.k.chart(Z,21.2,1.,.5),*q) for q in ((0,0),(21.2,0),(21.2,1),(0,1))],(.5,.4,.32),(0,-1,-.2),False)
    for i in range(11): nestbasket(82.1+i*1.9+r.uniform(-.2,.2),2.08+r.uniform(-.06,.05),-2.48,i)
    # what the birds live on: racks of perches in rising rows, dead boughs, feeding troughs
    for b in range(8):
        a=PX[b]; m=a+1.3125
        if b%2==0:
            x0,x1=a+.3,a+2.32
            for x in (x0,x1): timber((x,.05,-1.02),(x,2.05,-2.3),.05,.06,vary(OAKW,.14),'wood_beam',.01,segs=2,dens=.5); timber((x,.05,-2.2),(x,1.86,-2.2),.045,.045,vary(OAKW,.14),'wood_beam',.008,up=E3,segs=1,dens=.4,ends=False)
            for i in range(7): t=.12+.86*i/6; y,z=.09+2.0*t,-1.0-1.28*t; j=r.uniform(-.02,.02); tube('bark' if r.random()<.4 else 'wood_fine',[(x0-.12-r.uniform(0,.1),y+j,z),((x0+x1)/2,y-.012,z+r.uniform(-.015,.015)),(x1+.12+r.uniform(0,.1),y-j,z)],[.015,.013,.012],vary((.86,.72,.56),.2),6,.5); [lash((x,y-.005,z),E2,E3,.05,.05,2,.005,along=E1) for x in (x0,x1)] if i%2==0 else None
        else:
            limb((m+r.uniform(-.3,.3),.0,-1.45),(r.uniform(-.15,.15),1,r.uniform(-.1,.12)),1.75,.055,2,0,(.98,.92,.84),seed*10+b); limb((m+r.uniform(.5,.75),.0,-1.95),(-.1,1,.12),1.35,.04,2,0,(.9,.86,.8),seed*17+b); lump('fieldstone',m,.0,-1.42,.19,(.95,.9,.82),.16)
        if b in (1,3,6):
            with at(m+(.55 if b!=3 else -.7),-.86,r.uniform(-.05,.05)): trough(.95,.24,.26,fill='seed' if b!=3 else 'water')
        elif b in (0,4,7):
            with at(m,-.8,r.uniform(-.1,.1)): trough(.8,.16,.24,'wood_beam',(.7,.56,.43),False)
    droppings(170,lambda:(r.uniform(81,101.8),.028,-r.uniform(.7,2.4))); blades([(r.uniform(81,101.8),.03,-r.uniform(.6,2.4)) for _ in range(150)],(.04,.16))
    ch=speck(.2,.2) # moulted feathers
    for _ in range(34): x,z,a=r.uniform(81,101.8),-r.uniform(.6,2.3),r.uniform(0,6.28); c,s_=math.cos(a),math.sin(a); l,w=r.uniform(.03,.06),.007; poly('linen',[(x-c*l/2,.034,z-s_*l/2),(x-s_*w,.04,z+c*w),(x+c*l/2,.046,z+s_*l/2),(x+s_*w,.04,z-c*w)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(ch,.1,.1)]*4,vary(r.choice(((.9,.85,.75),(.35,.33,.33),(.75,.55,.35))),.15),E2)
    for b in (0,2,5,7): oscillum((PX[b]+PX[b+1])/2,2.42,.17,r.uniform(-.5,.5),.125,.44)
with here(0,10): gallery(3,False)
with here(182.7,19.2,math.pi): gallery(4,True)
# ---------------------------------------------------------------- the fish basins
for bx,bz,bw,bd in BAS:
    x1,z1=bx+bw,bz+bd; sweep('marble',ring_out(bx,bz,x1,z1,0),[(0,-.02),(.03,-.02),(.03,.055),(.022,.075),(.008,.09),(0,.1),(0,.27),(.012,.285),(.02,.31),(.03,.325),(.03,.34)],True,mul(MARB,.93)); ix0,iz0,ix1,iz1=bx+.25,bz+.25,x1-.25,z1-.25
    ch=lib.k.chart(Z,17.6,1.3,.8); ground((ix0,iz0,17.6,1.3),[('cocciopesto',None,lambda x,z:mix((.62,.86,.8),(.5,.56,.36),clamp(fbm(x,z,.9,17)*1.8-.5)*.8))],lambda x,z:-.45,1.4,.5)
    for axis,f,sg,a0,a1 in (('x',iz0,1,ix0,ix1),('x',iz1,-1,ix0,ix1),('z',ix0,1,iz0,iz1),('z',ix1,-1,iz0,iz1)): skin(axis,f,sg,a0,a1,-.45,.35,lambda a,y:mix((.36,.62,.62),(.5,.56,.4),clamp(1-abs(y-.24)/.09)*.8),size=lambda a,y:1.6,mat='stucco',off=.0,wavy=0.,back=False,holes=[],dens=.6)
    n=20
    for s in (0,1):
        for i in range(n): a0,a1=bx-.035+(bw+.07)*i/n,bx-.035+(bw+.07)*(i+1)/n; zc=(bz-.035,bz+.255) if s==0 else (z1-.255,z1+.035); box('marble',(a0+.002,.335,zc[0]+rnd.uniform(-.004,.004)),(a1-.002,.402+rnd.uniform(-.003,.003),zc[1]+rnd.uniform(-.004,.004)),.018,vary(MARB,.09),0,(),dens=.9)
    for x in (bx-.035,x1-.255):
        for i in range(2): a0,a1=[bz+.255+(bd-.51)*q/2 for q in (i,i+1)]; box('marble',(x,.335,a0+.002),(x+.29,.402,a1-.002),.018,vary(MARB,.09),2,(),dens=.9)
    for i in range(5): # clay pipes let into the sides where fish can hide
        x=bx+2+i*3.5; z_,sg=(iz0,1) if i%2 else (iz1,-1); lathe('terracotta',[(.075,0),(.095,.0),(.095,.03),(.07,.03),(.06,-.12),(0,-.12)],(0,0,0),12,(.8,.7,.6),axis=lambda p,x=x,z_=z_,sg=sg:(x+p[0],-.28+p[2],z_+sg*p[1]),dens=.4)
# ---------------------------------------------------------------- the round pavilion; the pen stands in its middle
cone=lambda r:3.25+2.5*(1-r/5.85); COL=[A(15+30*i) for i in range(12)]; Pt=lambda r,a,y=0.:(r*math.cos(a),y,r*math.sin(a))
DR,DY,DH=3.9,3.64,1.16; domey=lambda r:DY+DH*math.sqrt(max(0,1-(r/DR)**2))
def ringstones(r0,r1,n,y,tint,a0=0.,a1=TAU,mat='marble',seg=2,edge=.02,dens=.9,gap=.008,inner=False,outer=False,deep=.25,worn=None):
    """Slabs cut to the curve; inner/outer = also their upright faces, going down by `deep`."""
    ch=lib.k.chart(Z,2*r1,2*r1,dens) if 6.2<a1-a0 else None; su,sv=SCALE[mat]
    for i in range(n):
        b0,b1=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; g0,g1=gap/2/r0,gap/2/r1; R0=[(r0,b0+g0+(b1-b0-2*g0)*q/seg) for q in range(seg+1)]; R1=[(r1,b1-g1-(b1-b0-2*g1)*q/seg) for q in range(seg+1)]; O=R0+R1; cr,ca=(r0+r1)/2,(b0+b1)/2; e=.012; I=[(r0+e,min(b1-g0-e/r0,max(b0+g0+e/r0,a))) for r,a in R0]+[(r1-e,min(b1-g1-e/r1,max(b0+g1+e/r1,a))) for r,a in R1]; t=vary(tint,.12); wm=rnd.uniform(-.04,.04); t=(t[0]*(1+wm),t[1],t[2]*(1-wm)); lift=rnd.uniform(-.003,.003); ou,ov=rnd.random(),rnd.random(); own=ch if ch is not None else lib.k.chart(Z,(r1-r0),r1*(b1-b0),dens)
        lm=(lambda r,a:(own,r1+r*math.cos(a),r1+r*math.sin(a))) if ch is not None else (lambda r,a:(own,r-r0,(a-b0)*r1)); uv=lambda r,a:((r*math.cos(a-ca)-cr)/su+ou,r*math.sin(a-ca)/sv+ov); T=lambda r,a:mul(t,worn(r,a)) if worn else t
        poly(mat,[Pt(r,a,y+lift) for r,a in I],[uv(*q) for q in I],[lm(*q) for q in I],[T(*q) for q in I],E2)
        for j in range(len(O)): k2=(j+1)%len(O); p,q=O[j],O[k2]; mid=S(K(V(Pt(*p),Pt(*q)),.5),Pt(cr,ca)); poly(mat,[Pt(*I[j],y+lift),Pt(*I[k2],y+lift),Pt(*q,y-edge),Pt(*p,y-edge)],[uv(*e_) for e_ in (I[j],I[k2],q,p)],[lm(*e_) for e_ in (I[j],I[k2],q,p)],[T(*I[j]),T(*I[k2]),mul(t,.55),mul(t,.55)],(mid[0],.35,mid[2]))
        for on_,rr,sg in ((inner,r0,-1),(outer,r1,1)):
            if on_:
                c2=lib.k.chart(Z,rr*(b1-b0),deep,.7)
                for q in range(seg): p0,p1=b0+(b1-b0)*q/seg,b0+(b1-b0)*(q+1)/seg; poly(mat,[Pt(rr,p0,y-deep),Pt(rr,p1,y-deep),Pt(rr,p1,y-edge),Pt(rr,p0,y-edge)],[(rr*p0/su,0),(rr*p1/su,0),(rr*p1/su,deep/sv),(rr*p0/su,deep/sv)],[(c2,rr*(p0-b0),0),(c2,rr*(p1-b0),0),(c2,rr*(p1-b0),deep-edge),(c2,rr*(p0-b0),deep-edge)],[mul(t,.72)]*2+[t]*2,K(Pt(1,(p0+p1)/2),sg))
def star(c,n,up,r,tint,k_=8,thin=.32,mat='bronze',ch=None): # a painted or gilded star on a surface; the first ray points along up
    s=N(X(up,n)); u=X(n,s); O=[V(c,V(K(u,(r if i%2==0 else r*thin)*math.cos(math.pi*i/k_)),K(s,(r if i%2==0 else r*thin)*math.sin(math.pi*i/k_)))) for i in range(2*k_)]; ch=ch or speck(.1,.1)
    for i in range(2*k_): poly(mat,[c,O[i],O[(i+1)%(2*k_)]],[(0,0),(.1,0),(0,.1)],[(ch,.05,.05)]*3,tint if i%2 else mul(tint,.78),n,False)
def arcpad(r0,r1,a0,a1,y,h,tint,mat='wool',n=22,stripe=None,dents=.012,seed=0,hang=0.,edge=0.,dens=.9):
    """A long cushion or cloth laid along the ledge. hang = how far it falls over its two long sides (a cloth); stripe(s,t) = another colour or None."""
    m=10; L=(a1-a0)*(r0+r1)/2; su,sv=SCALE[mat]; W=r1-r0+2*hang; ch=lib.k.chart(Z,L,W+.1,dens); r=random.Random(seed); ph=[r.uniform(0,6) for _ in range(4)]
    def P(i,j):
        s,t=i/n,j/m; e=min(1,min(s,1-s)*n/1.1); w=2*t-1; a=a0+(a1-a0)*s; er=edge*math.sin(s*L*7+ph[0])*(.5+.5*math.sin(s*L*2.7+ph[1]))
        if hang: rr=(r0+r1)/2+w*((r1-r0)/2+hang); over=max(0,abs(w)*((r1-r0)/2+hang)-(r1-r0)/2); rr=(r0+r1)/2+math.copysign(min(abs(rr-(r0+r1)/2),(r1-r0)/2+.012+.012*math.sin(s*L*13+ph[2])*(over>0)),w); return Pt(rr,a,y+h-over*.96+.006*math.sin(s*L*11+w*3+ph[3])+er*.3-(.0 if e>=1 else .004))
        k_=(1-abs(w)**3.4)**.45*(.25+.75*e**.5); return Pt((r0+r1)/2+w*(r1-r0)/2,a,y+h*k_*(1+.10*(fbm(s*L*2.2,w*1.5,1,seed)-.5))-dents*(.5+.5*math.cos(s*L*TAU/.42))**6*(1-abs(w)**2)+0.)
    for i in range(n):
        for j in range(m):
            I=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; Q=[P(*q) for q in I]; tt=(stripe and stripe((i+.5)/n,(j+.5)/m)) or tint; c=K(V(Q[0],Q[2]),.5); w=2*(j+.5)/m-1; am=math.atan2(c[2],c[0]); f=lambda q:mul(tt,.8+.32*noise(q[0]/n*L*3,q[1]*.7,1.,seed+3)); poly(mat,Q,[(q[0]/n*L/su,q[1]/m*W/sv) for q in I],[(ch,q[0]/n*L,q[1]/m*W) for q in I],[f(q) for q in I],V(K(Pt(1,am),w**3*1.2),(0,1-abs(w)*.5,0)))
def names(s,h,put,tint,w=.016,mat='stucco'):
    """Roman numbers in strokes: put(a,b) places a point a along and b up."""
    G=dict(I=(.3,[((0,0),(0,1))]),V=(.75,[((0,1),(.33,0)),((.33,0),(.66,1))]),X=(.75,[((0,0),(.62,1)),((0,1),(.62,0))])); L=sum(G[c][0] for c in s)-.1; x=-L/2; ch=speck(.1,.1)
    for c in s:
        for (a0,b0),(a1,b1) in G[c][1]: d=N((a1-a0,b1-b0,0)); ww=w/h*(1.15 if a1>a0 or a0==a1 else .7)/2; q=(-d[1]*ww,d[0]*ww); poly(mat,[put((x+a0+q[0])*h,(b0+q[1])*h),put((x+a0-q[0])*h,(b0-q[1])*h),put((x+a1-q[0])*h,(b1-q[1])*h),put((x+a1+q[0])*h,(b1+q[1])*h)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(ch,.05,.05)]*4,tint,S((0,0,0),(lambda p:(p[0],0,p[2]))(put(0,0))),False)
        x+=G[c][0]
with at(CX,CZ):
    # floors: the ledge of the guests, the ring of the birds, the step the columns stand on, the way in
    ch=lib.k.chart(Z,11.3,11.3,.25)
    for i in range(36): # packed earth under the slabs, seen in their joints
        for r0,r1 in ((2.8,4.2),(4.2,5.6)): q=[Pt(r0,TAU*i/36,-.02),Pt(r1,TAU*i/36,-.02),Pt(r1,TAU*(i+1)/36,-.02),Pt(r0,TAU*(i+1)/36,-.02)]; poly('dirt',q,[(p[0]/2,p[2]/2) for p in q],[(ch,p[0]+5.65,p[2]+5.65) for p in q],(.42,.38,.3),E2)
    ringstones(2.86,3.86,22,.012,(.8,.72,.6),.13,TAU+.13,worn=lambda r,a:(1.04-.16*clamp((r-3.5)/.4))*(.8+.36*noise(*Pt(r,a)[::2],.6,5))); ringstones(5.02,5.62,24,.03,(.78,.7,.58),.13,TAU+.13,outer=True,deep=.14,worn=lambda r,a:.76+.44*noise(*Pt(r,a)[::2],.7,6)); ringstones(3.87,5.03,3,.012,(.84,.75,.62),-A(14.6),A(14.6),seg=3); ringstones(3.87,4.13,33,.105,MARB,A(16.2),TAU-A(16.2),inner=True,outer=True,deep=.12,seg=1)
    n=33
    for i in range(n):
        a0,a1=A(15)+(TAU-A(30))*i/n,A(15)+(TAU-A(30))*(i+1)/n; q=[(4.12,a0),(5.04,a0),(5.04,a1),(4.12,a1)]; ch=lib.k.chart(Z,.92,.9,.6) if 1 else 0; poly('dirt',[Pt(r,a,.03) for r,a in q],[(p[0]/2,-p[2]/2) for p in (Pt(*e) for e in q)],[(ch,r-4.12,(a-a0)*5) for r,a in q],[mul(SAND,.8+.35*noise(*Pt(r,a)[::2],.6,8)) for r,a in q],E2)
    # the kerb over the water with twelve little boat-houses for the ducks
    KR=2.6; hw=.205/KR; TOPY=.05; stain=lambda y:mix(mul(MARB,.94),(.42,.47,.33),clamp(1.15-abs(y+.36)/.13)) if y>-.36 else mix((.42,.47,.33),(.3,.42,.36),clamp((-.36-y)/.3))
    fch=lib.k.chart(Z,TAU*KR,.9,.9); fl=lambda a,y:(fch,(a%TAU)*KR,y+.82) 
    def fp(L_,y0y1=None): poly('marble',[Pt(KR,a,y) for a,y in L_],[(a*KR/1.6,y/1.6) for a,y in L_],[(fch,a*KR,y+.82) for a,y in L_],[stain(y) for a,y in L_],K(Pt(1,sum(a for a,_ in L_)/len(L_)),-1))
    arch=[(-hw,-.335),(-hw,-.2)]+[(hw*math.cos(t),-.2+.115*math.sin(t)) for t in [math.pi*(1-j/8) for j in range(1,8)]]+[(hw,-.2),(hw,-.335)]
    for i in range(12):
        c=A(30*i+15); h_=A(15)
        for s in (-1,1):
            for e in range(2): p,q=[c+s*(hw+(h_-hw)*g/2) for g in (e,e+1)]; [fp([(p,y0),(q,y0),(q,y1),(p,y1)]) for y0,y1 in ((-.82,-.5),(-.5,-.335),(-.335,-.2),(-.2,TOPY-.02))]
        for e in range(2): p,q=c-hw+hw*e,c+hw*e; [fp([(p,y0),(q,y0),(q,y1),(p,y1)]) for y0,y1 in ((-.82,-.5),(-.5,-.335))]
        for (p,y0),(q,y1) in zip(arch[1:-1],arch[2:-1]): fp([(c+p,y0),(c+q,y1),(c+q,TOPY-.02),(c+p,TOPY-.02)])
        ich=lib.k.chart(Z,1.2,.55,.6); run=0
        for (p,y0),(q,y1) in zip(arch+[arch[0]],arch[1:]+[arch[0]]): # inside it
            l=math.hypot((p-q)*KR,y0-y1)
            if l<1e-4: continue
            P2=lambda a,y,g:V(Pt(KR,c,y),V(K(Pt(1,c),g),K((-math.sin(c),0,math.cos(c)),a*KR))); m_=((p+q)/2*KR,(y0+y1)/2+.24); poly('marble',[P2(p,y0,0),P2(q,y1,0),P2(q,y1,.5),P2(p,y0,.5)],[(run,0),(run+l,0),(run+l,.3),(run,.3)],[(ich,run,.02),(ich,run+l,.02),(ich,run+l,.5),(ich,run,.5)],[(.72,.68,.56)]*2+[(.4,.37,.3)]*2,V(K((-math.sin(c),0,math.cos(c)),-m_[0]),(0,-m_[1],0)),False); run+=l
        poly('marble',[P2(p,y,.5) for p,y in arch],[(p*2,y) for p,y in arch],[(ich,.6+p*KR,.45) for p,y in arch],(.36,.33,.27),K(Pt(1,c),-1),False)
        with here(*Pt(1,c)[::2]) if 0 else pose(lambda p,c=c:V(Pt(KR-.07,c,-.345),V(V(K((-math.sin(c),0,math.cos(c)),p[0]),(0,p[1],0)),K(Pt(1,c),p[2])))): box('marble',(-.24,-.03,-.06),(.24,.012,.09),.012,(.6,.6,.47),0,(),dens=.5) # a landing stone
    lathe('marble',[(2.6,TOPY-.022),(2.588,TOPY-.012),(2.59,TOPY+.0),(2.62,TOPY+.012),(2.74,TOPY+.014),(2.83,TOPY+.008),(2.862,TOPY-.01),(2.868,.0)],(0,0,0),60,MARB,dens=.8) if 0 else ringstones(2.585,2.868,36,TOPY+.012,MARB,inner=True,outer=True,deep=.055,seg=2)
    n=36; ch=lib.k.chart(Z,5.4,5.4,.8)
    for i in range(n): # the floor of the pond
        for r0,r1 in ((.3,1.1),(1.1,1.9),(1.9,2.62)): q=[Pt(r0,TAU*i/n,-.8),Pt(r1,TAU*i/n,-.8),Pt(r1,TAU*(i+1)/n,-.8),Pt(r0,TAU*(i+1)/n,-.8)]; poly('cocciopesto',q,[(p[0]/2,p[2]/2) for p in q],[(ch,p[0]+2.7,p[2]+2.7) for p in q],[mul((.4,.6,.55),.75+.5*fbm(p[0],p[2],.8,31)) for p in q],E2)
    # the island and the post the table turns on
    lathe('marble',[(.47,-.82),(.45,-.5),(.43,-.3),(.455,-.285),(.46,-.25),(.44,-.225),(.2,-.215),(0,-.21)],(0,0,0),24,(.84,.82,.7),dens=.8); lathe('wood_beam',[(.13,-.22),(.125,-.12),(.095,-.1),(.09,.27),(0,.28)],(0,0,0),14,(.62,.48,.36),dens=.7); [lathe('bronze',[(.1,y),(.1,y+.035),(.09,y+.035)],(0,0,0),14,IRN,dens=.4) for y in (-.06,.22)]; lathe('bronze',[(.035,.27),(.03,.3),(0,.3)],(0,0,0),8,IRN,dens=.4)
    # columns and slender fir posts
    for i,a in enumerate(COL):
        x,_,z=Pt(5.3,a)
        pillar(x,z,3.2,.182,0,vary((.9,.83,.72),.08),50+i,20,.25,rot=-a,shade=2.2+a); x,_,z=Pt(4.,a); q=vary(FIR,.1); lathe('marble',[(.12,.09),(.12,.15),(.1,.17),(.08,.18)],(x,0,z),12,LIMES,dens=.5); lathe('wood_fine',[(.074,.17),(.072,1.),(.069,2.),(.066,3.18)],(x,0,z),12,q,lambda t,j,a=a:1+.03*math.sin(3*t+j+a*5),dens=.8); [lathe('bronze',[(.076,y),(.08,y+.005),(.08,y+.04),(.074,y+.045)],(x,0,z),12,BRZ,dens=.3) for y in (.2,3.02)]
    R12=[Pt(5.3,a,3.2) for a in COL]; sweep('stucco',R12,[(-.14,.0),(.14,.0),(.14,.075),(.15,.08),(.15,.15),(.17,.16),(.19,.19),(.19,.215),(.0,.22)],True,(1,.95,.84)); sweep('stucco',R12,[(-.14,.0),(-.14,.2)],True,(1,.95,.84),normals=None) if 0 else None
    for i in range(12):
        a,b=COL[i],COL[(i+1)%12]; timber(Pt(4.,a,3.25),Pt(4.,b,3.25),.13,.16,vary(OAKW,.1),'wood_beam',.012,segs=2,dens=.8); q=[Pt(5.16,a,3.2),Pt(5.16,b,3.2),Pt(5.16,b,3.42),Pt(5.16,a,3.42)]; q=[V(K((p[0],0,p[2]),5.16/5.16),(0,p[1],0)) for p in q]; poly('stucco',q,[(0,0),(1.7,0),(1.7,.15),(0,.15)],[(lib.k.chart(Z,2.7,.22,.8),*e) for e in ((0,0),(2.7,0),(2.7,.22),(0,.22))],(1,.95,.84),K(Pt(1,(a+b)/2),-1),False)
    # the roof from below and above
    n=48
    for i in range(n):
        a,b=TAU*i/n,TAU*(i+1)/n; q=[(3.93,a),(5.84,a),(5.84,b),(3.93,b)]; poly('wood_boards',[Pt(r,p,cone(r)-.03) for r,p in q],[((p-a)*4/1.8+i*.31,r/1.8) if 0 else (r/1.8,(p-a)*4/1.8+i*.31) for r,p in q],[(lib.k.chart(Z,1.93,.76,.6),r-3.93,(p-a)*5) for r,p in q],vary((.62,.49,.37),.12),(0,-1,0),False)
    for i in range(24): a=A(7.5+15*i); timber(Pt(3.96,a,cone(3.96)-.105),Pt(5.78,a,cone(5.78)-.085),.075,.11,vary(OAKW,.14),'wood_beam',.012,segs=1,skip=('top',),dens=.6)
    sweep('wood_beam',[Pt(5.83,TAU*i/n,cone(5.83)-.07) for i in range(n)],[(0,0),(.022,0),(.022,.075),(0,.075)],True,(.6,.48,.37),dens=.4); conetiles(0,0,5.93,cone(5.93)+.01,5.72,42,.56)
    lathe('bronze',[(.42,-.12),(.36,-.02),(.2,.05),(.1,.08),(.075,.12),(.085,.16),(.07,.2),(.03,.23)],(0,5.72,0),20,BRZ,dens=.5)
    # inside it the dome: narrow boards painted night blue, with the drum that carries the hours
    G_=48; prof=[(DR,3.33),(DR,3.6)]+[(DR*math.cos(t),DY+DH*math.sin(t)) for t in [math.pi/2*j/10 for j in range(10)]]+[(.3,domey(.3))]; ch=lib.k.chart(Z,2*DR+.2,2*DR+.2,.9); dch=lib.k.chart(Z,TAU*DR,.3,.9); night=lambda r,y,a:mul(mix((.30,.52,.74),(.12,.23,.56),clamp((y-3.6)/.95)),.8+.4*fbm(math.cos(a)*r+5,math.sin(a)*r+y,.8,41))
    for i in range(G_*2):
        a,b=math.pi*i/G_,math.pi*(i+1)/G_; da,db=(.0,.014)[i%2],(.0,.014)[(i+1)%2] # the joints stand a little back
        for (r0,y0),(r1,y1) in zip(prof,prof[1:]):
            drum=y1<3.61; q=[(r0+da,a,y0),(r0+db,b,y0),(r1+db*r1/DR,b,y1),(r1+da*r1/DR,a,y1)]; m_=(a+b)/2; poly('stucco',[Pt(r,p,y) for r,p,y in q],[(p*2.6,(y-3.3)*.67+(DR-r)*.5) for r,p,y in q],[(dch,p*DR,y-3.33) if drum else (ch,DR+.1+r*math.cos(p),DR+.1+r*math.sin(p)) for r,p,y in q],[(.42,.12,.085) if drum else night(r,y,p) for r,p,y in q],V(K(Pt(1,m_),-(y1-y0)),(0,-(r0-r1),0)),False)
    for y,h in ((3.30,.045),(3.6,.04)): sweep('wood_fine',[Pt(DR-.004,TAU*i/60,y) for i in range(60)][::-1],[(0,0),(.018,0),(.026,h*.4),(.018,h),(0,h)],True,GILT,dens=.5)
    ROM=['I','II','III','IIII','V','VI','VII','VIII','IX','X','XI','XII'] # each half circle has its twelve hours, beginning in the east (day) and in the west (night)
    for h in range(24):
        a=A(-135+15*h); m_=a+A(7.5); ink=(1.02,.93,.72); names(ROM[h%12],.135,lambda p,q,m_=m_:Pt(DR-.006,m_+p/DR,3.385+q),ink,.02); poly('stucco',[Pt(DR-.006,a-.0022,3.35),Pt(DR-.006,a+.0022,3.35),Pt(DR-.006,a+.0022,3.595),Pt(DR-.006,a-.0022,3.595)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(speck(.1,.1),.05,.05)]*4,GILT,K(Pt(1,a),-1),False)
    def heaven(az,r,s,k_=6,tint=(1.02,.94,.72),mat='stucco'): y=domey(r); sl=DH*r/(DR**2*max(.18,math.sqrt(max(0,1-(r/DR)**2)))); nn=N(V(K(Pt(1,az),-sl),(0,-1,0))); star(V(Pt(r,az,y),K(nn,.012)),nn,K(Pt(1,az),-1),s,tint,k_,.36,mat)
    got=[]; tries=0
    while len(got)<120 and tries<4000:
        tries+=1; az,r=rnd.uniform(0,TAU),DR*.985*math.sqrt(rnd.uniform(.075,.965)); p=Pt(r,az)
        if all(math.dist(p,q)>.34 for q in got): got.append(p); heaven(az,r,rnd.choice((.028,.034,.04,.052)),rnd.choice((5,6,6,8)))
    for bx,bz,s in ((0,0,.07),(.34,-.06,.065),(.62,-.02,.065),(.93,.08,.065),(1.0,.36,.06),(1.42,.34,.075),(1.46,.02,.08)): p=(-1.55-bx*.72,0,1.35+bz*.9+bx*.62); heaven(math.atan2(p[2],p[0]),math.hypot(p[0],p[2]),s*1.15,8,(1.25,.92,.4)) # the Bear stands in the north
    # the compass of the eight winds
    WY,WR=4.66,.95; ch=lib.k.chart(Z,1.9,1.9,1.4); q=[Pt(WR,TAU*i/40,WY) for i in range(40)]; [poly('winds',[(0,WY,0),q[i],q[(i+1)%40]],[(.5+p[0]/1.9,.5+p[2]/1.9) for p in ((0,0,0),q[i],q[(i+1)%40])],[(ch,.95+p[0],.95+p[2]) for p in ((0,0,0),q[i],q[(i+1)%40])],(1,.97,.9),(0,-1,0),False) for i in range(40)]
    tube('wood_fine',[Pt(WR+.005,TAU*i/40,WY+.01) for i in range(40)],.026,GILT,7,.5,closed=True); lathe('wood_fine',[(WR,WY+.02),(WR*.98,WY+.05),(.4,WY+.06)],(0,0,0),30,(.4,.3,.22),dens=.3); [tube('bronze',[Pt(.8,A(45+90*i),WY+.04),Pt(.8,A(45+90*i),domey(.8))],.009,BRZ,6,.3) for i in range(4)]
    for i in range(12): a=A(30*i); tube('bronze',[Pt(DR-.0,a,3.652),Pt(DR-.17,a,3.652),Pt(DR-.185,a,3.675)],[.008,.008,.007],BRZ,5,.3) # the pins on which the ring of the two stars runs
    # nets: gut outside, so fine that one looks through it at the wood, hemp inside
    for i in range(11):
        a,b=COL[i],COL[i+1]; m_=(a+b)/2; p,q=Pt(5.3,a),Pt(5.3,b); d=N(S(q,p)); p,q=V(p,K(d,.2)),V(q,K(d,-.2)); nethang((p[0],p[2]),(q[0],q[2]),.25,3.18,Pt(1,m_),.04,.42,.56,GUT,(1,1,1),.006,True,(.95,.85,.68)); c=Pt(5.3*math.cos(A(15)),m_)
        with here(c[0],c[2],math.pi/2-m_): box('marble',(-1.13,.028,-.11),(1.13,.235,.11),.022,vary(mul(LIMES,.97),.08),0,('-y',),dens=.8)
        p,q=Pt(4.,a),Pt(4.,b); nethang((p[0]+d[0]*.075,p[2]+d[2]*.075),(q[0]-d[0]*.075,q[2]-d[2]*.075),.125,3.16,Pt(-1,m_),.045,.34)
    for s in (-1,1): p,q=Pt(4.08,s*A(15)),Pt(5.12,s*A(15)); nethang((p[0],p[2]),(q[0],q[2]),.05,3.16,Pt(-s,s*A(15)+math.pi/2),.03,.34)
    # the theatre of the birds: rows of perches climbing from post to column
    for i,a in enumerate(COL): timber(Pt(4.1,a,.3),Pt(5.1,a,2.42),.045,.07,vary(OAKW,.12),'wood_beam',.01,segs=2,dens=.5)
    for i in range(11):
        a,b=COL[i],COL[i+1]
        for j in range(7):
            t=.05+.92*j/6; r_,y=4.1+t*1.0,.365+2.12*t; e=.16/r_; p,q=Pt(r_,a-e*.3,y+rnd.uniform(-.012,.012)),Pt(r_,b+e*.3,y+rnd.uniform(-.012,.012)); m_=V(K(V(p,q),.5),(0,-.012+rnd.uniform(-.01,.01),0)); tube('bark' if rnd.random()<.3 else 'wood_fine',[p,m_,q],[.0135,.0125,.0125],vary((.9,.75,.57),.2),6,.5)
        if i in (3,7): c=Pt(4.7,A(30*(i+1))); limb((c[0],.0,c[2]),(0,1,0),1.7,.045,2,0,(.95,.9,.82),70+i)
        c=Pt(4.45,A(30*(i+1)+7)); lathe('terracotta',[(0,.0),(.075,.004),(.105,.05),(.11,.062),(.098,.06),(.07,.022),(0,.02)],(c[0],.03,c[2]),14,vary((1,.9,.8),.12),dens=.5); lathe('grain',[(.088,0),(.05,.014),(0,.02)],(c[0],.076,c[2]),10,(1.1,1.,.85),dens=.5) if i%3 else water(disc(.092,c[0],c[2],14),.078,.1)
    droppings(110,lambda:(lambda r,a:Pt(r,a,.031))(rnd.uniform(4.2,5.),rnd.uniform(A(17),TAU-A(17)))); blades([Pt(rnd.uniform(4.2,5.),rnd.uniform(A(17),TAU-A(17)),.032) for _ in range(60)],(.04,.14))
    # where the guests lie: long wool cushions, coverlets thrown over them, bolsters for the elbow
    CLOTH=[((.62,.2,.13),(.95,.75,.42)),((.24,.4,.46),(.9,.82,.62)),((.8,.55,.24),(.5,.16,.12)),((.36,.42,.26),(.92,.8,.55)),((.45,.17,.24),(.9,.68,.4)),((.2,.33,.44),(.8,.42,.24)),((.7,.32,.18),(.95,.85,.65))]
    for i in range(7):
        c=A(49+43.7*i); h_=A(19.3); (t0,t1)=CLOTH[i]; arcpad(3.17,3.83,c-h_,c+h_,.012,.13,(1.0,.93,.8),'linen',24,(lambda s,t,t1=t0:t1 if int(s*33)%6==0 else None),.02,i)
        s0,s1=((-.95,.25),(-.2,.9),(-.9,.45),(-.55,.95),(-.95,.1),(-.35,.85),(-.9,.6))[i]; arcpad(3.17,3.83,c+h_*s0,c+h_*s1,.022,.137,t0,'wool',22,(lambda s,t,t0=t0,t1=t1:t1 if t<.1 or t>.9 or s<.05 or s>.95 else mul(t0,.62) if int(s*22)%7==3 else None),0.,20+i,.075,.02,1.)
        for s in ((-1,1) if i%2 else (-1,)):
            a=c+s*h_*.72; p=Pt(3.34,a)
            with here(p[0],p[2],math.pi/2-a+s*.35+rnd.uniform(-.1,.1),.135): pillow(.44,.17,.25,0,'wool' if i%2 else 'linen',t1 if i%3 else t0,12)
    for s in (45,135,225,315): p=Pt(3.35,A(s)); hanging_lamp(p[0],2.42,p[2],domey(3.35)+.01)
# ---------------------------------------------------------------- the table that turns, the stars that turn, the hand of the wind (each round its own upright axis)
CORAL=(1.0,.42,.28); GLOSS=(.13,.12,.13); SILV=(1.05,1.08,1.1); PLACE={}
def dish(r,kind,tint=CORAL,mat='terracotta',h=.028): lathe(mat,[(0,.003),(r*.42,0),(r*.45,.006),(r*.8,h*.55),(r*.97,h),(r,h+.004),(r*.965,h+.002),(r*.78,h*.62),(r*.4,.011),(0,.01)],(0,0,0),22,tint,dens=.6)
def cup(mat='bronze',tint=SILV): lathe(mat,[(0,0),(.028,0),(.03,.004),(.011,.012),(.01,.02),(.03,.032),(.043,.052),(.046,.074),(.049,.077),(.044,.076),(.04,.052),(.0,.036)],(0,0,0),18,tint,dens=.7); [tube(mat,[(s*.044,.07,0),(s*.068,.072,0),(s*.066,.05,0),(s*.04,.044,0)],.0035,tint,5,.3,caps=False) for s in (-1,1)]; lathe('must',[(.041,0),(0,0)],(0,.062,0),12,(1.2,.8,.9),dens=.3)
def round_(x,y,z,r,tint,mat='stucco',flat_=.9,seg=11,stalk=None): lathe(mat,[(0,-r*flat_),(r*.55,-r*.8*flat_),(r*.92,-r*.35*flat_),(r,r*.05),(r*.88,r*.5*flat_),(r*.5,r*.84*flat_),(r*.12,r*.9*flat_),(0,r*.8*flat_)],(x,y+r*flat_,z),seg,tint,dens=.3); stalk and tube('wood_fine',[(x,y+r*1.75*flat_,z),(x+.004,y+r*1.75*flat_+.014,z)],.0025,stalk,4,.2)
def pears(n,r=.03): 
    for i in range(n): a=i*2.4; q=.05*math.sqrt(i/n)*1.6; lathe('stucco',[(0,0),(r*.7,.004),(r,.026),(r*.86,.046),(r*.5,.066),(r*.3,.08),(0,.084)],(q*math.cos(a),.016+(.028 if i<1 else 0),q*math.sin(a)),12,vary(rnd.choice(((.72,.66,.26),(.8,.6,.24),(.62,.6,.25))),.12),dens=.3); tube('wood_fine',[(q*math.cos(a),.098+(.028 if i<1 else 0),q*math.sin(a)),(q*math.cos(a)+.006,.116+(.028 if i<1 else 0),q*math.sin(a))],.002,(.35,.25,.18),4,.2)
def figs(n): 
    for i in range(n): a=i*2.4; q=.075*math.sqrt(i/n); lathe('must',[(0,0),(.014,.003),(.021,.016),(.017,.032),(.007,.044),(0,.05)],(q*math.cos(a),.014+(.022 if i<3 else 0),q*math.sin(a)),10,vary((1.3,1.05,1.5),.2),lambda t,i:1+.03*math.cos(8*t),dens=.3)
def nuts(n): [lump('wood_boards',.055*math.sqrt(i/n)*math.cos(i*2.4),.012+.016*(i<n*.3),.055*math.sqrt(i/n)*math.sin(i*2.4),.0145,vary((1.0,.75,.5),.2),.024,7,.08) for i in range(n)]
def olives(n): [lathe('stucco',[(0,0),(.007,.002),(.0095,.009),(.007,.016),(0,.018)],(.045*math.sqrt(i/n)*math.cos(i*2.4),.016+.012*(i<n*.3),.045*math.sqrt(i/n)*math.sin(i*2.4)),7,vary(rnd.choice(((.3,.33,.13),(.16,.12,.14))),.2),dens=.2) for i in range(n)]
def cheese(r=.055): lathe('stucco',[(0,0),(r,.002),(r*1.03,.02),(r,.042),(r*.9,.047),(0,.045)],(0,.014,0),18,(1.08,1.0,.8),lambda t,i:1 if t<5.2 or t>6.1 else .35,dens=.5)
with on('wheeltable'):
    IN,OUT_,TOP=1.75,2.5,.62; WOODT=(.74,.52,.34); lathe('wood_beam',[(.1,.3),(.17,.3),(.19,.34),(.19,.5),(.17,.545),(.1,.55),(.1,.5)],(0,0,0),20,(.62,.44,.3),dens=.8); [lathe('bronze',[(.192,y),(.197,y+.004),(.197,y+.03),(.192,y+.034)],(0,0,0),20,IRN,dens=.4) for y in (.35,.47)]
    for i in range(12):
        a=A(30*i); d=Pt(1,a); loft('wood_beam',[V(K(d,r),(0,y,0)) for r,y in ((.17,.42),(.6,.425),(1.2,.45),(1.76,.5),(2.42,.52))],[.062,.052,.046,.052,.05],[.075,.062,.055,.062,.05],vary((.66,.47,.32),.08),.01,dens=.6); [slab('wood_fine',[(0,0),(.16,.0),(.02,.09),(0,.1)],V(K(d,1.9),V((0,.545-.09,0),K(X(d,E2),.02*s))),d,E2,.02,(.6,.42,.29),.003,dens=.4) for s in ()]
    su,sv=SCALE['wood_fine']; n=12
    for i in range(n): # twelve curved boards pegged together
        a0,a1=TAU*i/n+.0014,TAU*(i+1)/n-.0014; t=vary(WOODT,.09); m_=5; ch=lib.k.chart(Z,1,1); ou=rnd.random()
        for j in range(m_):
            p,q=a0+(a1-a0)*j/m_,a0+(a1-a0)*(j+1)/m_
            for k_ in range(3): r0,r1=IN+.02+(OUT_-IN-.04)*k_/3,IN+.02+(OUT_-IN-.04)*(k_+1)/3; Q=[(r0,p),(r1,p),(r1,q),(r0,q)]; f=lambda r,a:mul(t,1.05-.22*clamp(fbm(*Pt(r,a)[::2],.5,51)*2-.8)); poly('wood_fine',[Pt(r,a,TOP) for r,a in Q],[(ou+(a-a0)*2.1/su,r/sv+k_*.21) for r,a in Q],[(ch,0,0)]*4,[f(r,a) for r,a in Q],E2)
            Q=[(IN,p),(OUT_,p),(OUT_,q),(IN,q)]; poly('wood_fine',[Pt(r,a,TOP-.04) for r,a in Q],[(ou+(a-a0)*2.1/su,r/sv) for r,a in Q],[(ch,0,0)]*4,mul(t,.6),(0,-1,0))
    RIM=lambda r,s:[(r,TOP-.045),(r+s*.028,TOP-.045),(r+s*.034,TOP-.02),(r+s*.03,TOP+.045),(r+s*.022,TOP+.066),(r+s*.004,TOP+.07),(r-s*.006,TOP+.055),(r-s*.008,TOP)]
    for r,s in ((OUT_-.012,1),(IN+.012,-1)): # the raised edges, bent from thin ash and nailed
        P_=RIM(r,s); n=72; ch=lib.k.chart(Z,1,1)
        for i in range(n):
            a,b=TAU*i/n,TAU*(i+1)/n
            for (r0,y0),(r1,y1) in zip(P_,P_[1:]): nn=V(K(Pt(1,(a+b)/2),s*(y1-y0)),(0,-(r1-r0)*s,0)); poly('wood_fine',[Pt(r0,a,y0),Pt(r0,b,y0),Pt(r1,b,y1),Pt(r1,a,y1)],[(a*r/su,y0/sv),(b*r/su,y0/sv),(b*r/su,y1/sv+.02),(a*r/su,y1/sv+.02)],[(ch,0,0)]*4,(.62,.42,.27),nn)
        for i in range(24): a=A(15*i+3); nail(Pt(r+s*.033,a,TOP+.01),K(Pt(1,a),s),.006,BRZ)
    for i in range(12): # little taps at the ends of the spokes, for warm and cold water
        a=A(30*i); d=Pt(1,a); s_=(-d[2],0,d[0]); o=K(d,OUT_+.02); tube('bronze',[V(o,V(K(d,q),(0,y,0))) for q,y in ((-.03,.6),(.05,.6),(.085,.592),(.095,.57),(.094,.555))],[.011,.0115,.011,.01,.012],BRZ,8,.4); lathe('bronze',[(0,.0),(.013,.002),(.013,.02),(.007,.026),(.006,.045),(0,.046)],(0,0,0),8,BRZ,axis=lambda p,o=o,d=d,s_=s_:V(V(o,V(K(d,.045),(0,.605+p[1],0))),V(K(d,p[0]),K(s_,p[2]))),dens=.3); tube('bronze',[V(o,V(V(K(d,.045),K(s_,q)),(0,.648,0))) for q in (-.022,0,.022)],[.004,.005,.004],BRZ,5,.3)
    def set_(r,deg,rot=None): p=Pt(r,A(deg)); return here(p[0],p[2],rnd.uniform(0,6) if rot is None else rot,TOP)
    MENU=[lambda:(dish(.15,0,GLOSS),pears(6)),lambda:(dish(.13,0),figs(13)),lambda:(dish(.17,0,BRZ,'bronze',.034),[bunch((q*.05,.025,-.07),(0,.0,1),E2,.15,.045,seed=i) for i,q in enumerate((-1.1,.2,1.3))],bunch((0,.07,-.06),(.2,.05,1),E2,.14,.042,seed=7)),lambda:(dish(.12,0,CORAL),nuts(20)),lambda:(dish(.115,0,GLOSS),olives(34)),lambda:(dish(.13,0),cheese()),lambda:(dish(.16,0,CORAL),[round_(q[0],.014+q[2],q[1],.031,vary((.75,.24,.14),.15),stalk=(.3,.22,.15)) for q in ((0,.05,0),(.05,-.02,0),(-.045,-.03,0),(0,0,.045))]),lambda:(dish(.125,0,GLOSS),eggs(0,.008,0,7,.062))]
    for i in range(12):
        e=30*i+15; r=2.12
        with set_(r+rnd.uniform(-.06,.04),e+rnd.uniform(-2,2)): MENU[(i*5)%8]()
        with set_(2.37,e-7.5+rnd.uniform(-1,1)): cup('bronze' if i%3 else 'terracotta',SILV if i%3==1 else BRZ if i%3 else CORAL)
        with set_(1.95,e+9): loaf(0,0,0,.092,vary((1.55,1.05,.62),.1))
        if i%2==0:
            with set_(2.36,e+6.5): dish(.075,0,CORAL if i%4 else GLOSS); [lump('sacking',.02*math.cos(q*2.1),.012,.02*math.sin(q*2.1),.016,(.8,.55,.35),.02) for q in range(3)]
        if i%3==1:
            with set_(1.9,e-4): pot('jug',0,0,0,.62,BRZ,'bronze',18)
        if i%4==2:
            with set_(2.3,e+1): box('linen',(-.1,0,-.055),(.1,.013,.055),.006,(1,.95,.85),0,('-y',)); box('linen',(-.096,.013,-.05),(.08,.024,.052),.005,(.98,.92,.8),0,('-y',))
    [lump('dirt',*(lambda p:(p[0],TOP,p[2]))(Pt(rnd.uniform(1.84,2.42),rnd.uniform(0,TAU))),rnd.uniform(.004,.009),(1.05,.78,.5),None,5) for _ in range(46)]
PLACE['wheeltable']=(CX,0,CZ,0)
with on('starring'):
    n=60; ch=0
    for r0,y0,r1,y1,nn in ((3.735,-.018,3.735,.018,1),(3.75,-.018,3.75,.018,-1),(3.735,.018,3.75,.018,0),(3.735,-.018,3.75,-.018,2)):
        c=lib.k.chart(Z,1,.1)
        for i in range(n): a,b=TAU*i/n,TAU*(i+1)/n; m_=(a+b)/2; poly('bronze',[Pt(r0,a,y0),Pt(r0,b,y0),Pt(r1,b,y1),Pt(r1,a,y1)],[(a*7,y0),(b*7,y0),(b*7,y1+.05),(a*7,y1+.05)],[(c,0,0)]*4,BRZ,{1:K(Pt(1,m_),-1),-1:Pt(1,m_),0:E2,2:(0,-1,0)}[nn])
    for deg,tint in ((-135,(1.3,.93,.36)),(45,(1.06,1.1,1.14))): # Hesperus, golden, and Lucifer, silver
        a=A(deg); nn=N(V(Pt(-1,a),(0,-.55,0))); s_=(-math.sin(a),0,math.cos(a)); u=X(s_,nn); u=u if u[1]>0 else K(u,-1); c=Pt(3.66,a,.03)
        for sg in (1,-1):
            for i in range(16):
                R_=lambda i:(.0 if 0 else (.21 if i%16==8 else .15 if i%4==0 else .105 if i%2==0 else .034)); f=lambda i:V(c,V(K(u,R_(i)*math.cos(math.pi*i/8)),K(s_,R_(i)*math.sin(math.pi*i/8)))); poly('stucco',[V(c,K(nn,sg*.018)),f(i),f(i+1)],[(0,0),(.1,0),(0,.1)],[(lib.k.chart(Z,.1,.1),0,0)]*3,tint if i%2 else mul(tint,.82),K(nn,sg),False)
        lathe('stucco',[(.034,0),(.03,.012),(.018,.02),(0,.023)],(0,0,0),12,tint,axis=lambda p,c=c,nn=nn,s_=s_,u=u:V(c,V(K(nn,p[1]+.008),V(K(s_,p[0]),K(u,p[2])))),dens=.3); tube('bronze',[V(c,K(nn,-.01)),Pt(3.74,a,.0)],.006,BRZ,5,.3)
PLACE['starring']=(CX,3.70,CZ,0)
with on('windhand'):
    tube('bronze',[(0,-.05,0),(0,2.02,0)],.0115,BRZ,8,.3); lathe('bronze',[(0,-.085),(.022,-.075),(.034,-.05),(.03,-.028),(.014,-.018)],(0,0,0),14,BRZ,dens=.4)
    slab('bronze',[(-.32,-.02),(-.24,-.055),(-.2,-.014),(.0,-.02),(.42,-.013),(.5,-.045),(.56,-.02),(.80,0),(.56,.02),(.5,.045),(.42,.013),(0,.02),(-.2,.014),(-.24,.055),(-.32,.02)],(0,-.056,0),E1,(0,0,-1),.008,GOLD,.002,dens=.4)
    lathe('bronze',[(0,1.3),(.03,1.305),(.055,1.35),(.03,1.395),(.014,1.41)],(0,0,0),14,BRZ,dens=.4)
    T_=[(.42,1.66),(.34,1.7),(.30,1.76),(.24,1.80),(.19,1.9),(.14,1.93),(.10,1.885),(.11,1.83),(.05,1.80),(-.06,1.80),(-.18,1.76),(-.30,1.75),(-.40,1.83),(-.44,1.95),(-.50,1.90),(-.58,1.94),(-.54,1.84),(-.60,1.76),(-.49,1.77),(-.42,1.68),(-.28,1.64),(-.12,1.64),(.02,1.66),(.04,1.58),(.10,1.64),(.18,1.70),(.26,1.70),(.33,1.64)]; slab('bronze',T_,(0,0,-.005),E1,E2,.01,(.62,.82,.62),.002,dens=.4); tube('bronze',[(.2,1.75,.0),(.62,1.71,0)],[.007,.004],BRZ,6,.3) # a Triton with his rod, turning to face the wind
PLACE['windhand']=(CX,4.62,CZ,0)
# ---------------------------------------------------------------- what the bird keeper left about
with at(103.9,8.3,.6): basket(.23,.3); lathe('grain',[(.205,0),(.12,.035),(0,.05)],(0,.235,0),16,(1.1,1.03,.88),dens=.6); tube('wood_fine',[(.05,.27,.02),(.2,.4,.1)],[.011,.009],OAKW,6,.4)
with at(104.45,9.1): pot('jar',0,0,0,1.25,(1.05,.88,.74))
with at(104.9,9.9,-math.pi/2): # a catching net on a pole
    with lean(.09): haft(.02,1.95,.013); tube('wood_fine',[(.16*math.sin(q),2.1-.16*math.cos(q),0) for q in [TAU*i/14 for i in range(14)]],.007,(.7,.52,.36),5,.4,closed=True); netsheet(lambda s,t:(.155*math.cos(s*TAU)*(1-t**2.2),2.1+.155*math.sin(s*TAU)*(1-t**2.2)-.1*t,.0-.36*t),1.,.4,(12,4),.6)
FALL=((.55,.5,.2),(.62,.44,.18),(.45,.3,.16),(.5,.56,.26)); lch=speck(.4,.4)
def fallen(x,y,z,s): a=rnd.uniform(0,6.28); c,q=math.cos(a),math.sin(a); u=rnd.uniform(.004,.014); poly('linen',[(x-c*s,y,z-q*s),(x-q*s*.32,y+u*.4,z+c*s*.32),(x+c*s,y+u,z+q*s),(x+q*s*.32,y+u*.3,z-c*s*.32)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(lch,.1+.2*rnd.random(),.1+.2*rnd.random())]*4,vary(rnd.choice(FALL),.2),E2)
for _ in range(620):
    x,z=rnd.uniform(66.7,80.6),rnd.uniform(7.7,23.8)
    if math.hypot(x-CX,z-CZ)>5.7: fallen(x,gentle(x,z)+.012,z,rnd.uniform(.03,.055))
for _ in range(90): fallen(rnd.uniform(80.8,104.8),.02,rnd.choice((rnd.uniform(10.25,10.45),rnd.uniform(12.35,16.85),rnd.uniform(18.75,19.)))+0.,rnd.uniform(.025,.045))
for _ in range(120): x,z=rnd.uniform(66.8,104.8),rnd.uniform(24.1,28); fallen(x,gentle(x,z)*.6+.014,z,rnd.uniform(.025,.045))
lantern(104.98,2.5,23.4,'-x'); lantern(66.52,2.5,22.1,'+x'); lantern(81.6,2.55,22.12,'+z')
json.dump(PLACE,open(OUT+'/place.json','w'))
finish()
