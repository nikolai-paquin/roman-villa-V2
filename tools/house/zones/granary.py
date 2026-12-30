"""The granary on the farm road: a building of its own turned nine degrees, its floor raised on dry air, four plank bins of grain, sacks on the back wall; and out in the sun the threshing floor, the flint sledge and the straw stack."""
from garden import *
from gear import tally,scratch,broom
handmade(); lightmap(768); rnd.seed(14)
ROT=SH['turn']['rotY']; OX,OZ=SH['turn']['origin']; OAKW=(.86,.72,.56); GREYW=(.72,.66,.58); FL=.1
building=lambda:at(OX,OZ,ROT)
def open_(q): return [(o['rect'][0],o['rect'][0]+o['rect'][2],o['sill'] if o['sill']>1 else -.4,o['head']) for o in SH['openings'] if q[0]=='x' and o['rect'][1]-.06<q[1]<o['rect'][1]+o['rect'][3]+.06] # the slits are deeper than wide, which the common gaps() takes for holes in the other wall
def horn(x,y,z): # a closed lantern of bronze and thin horn on a cord: the only light allowed near dry corn, so it burns all day
    tube('sacking',[(x,3.96,z),(x,y+.3,z)],.006,(.7,.55,.4),5,.3); B=(.95,.82,.6); lathe('bronze',[(0,.3),(.012,.3),(.012,.25),(.05,.235),(.085,.195),(.088,.185),(0,.185)][::-1],(x,y,z),16,B,dens=.6); lathe('bronze',[(0,0),(.08,0),(.088,.01),(.088,.022),(0,.022)],(x,y,z),16,B,dens=.6)
    for i in range(6): a=i*TAU/6; tube('bronze',[(x+.08*math.cos(a),y+.02,z+.08*math.sin(a)),(x+.08*math.cos(a),y+.19,z+.08*math.sin(a))],.0045,B,5,.3)
    oillamp(x,y+.022,z,x,always=True)
# ---------------------------------------------------------------- outside
def shed(seed,k_=1.9): # where the old limewash has fallen: low down where rain splashes, and in big ragged islands
    return lambda a,y:(fbm(a,y*.8,2.4,seed)-.47)*5.2+(y-1.5)*k_*.33-.9*math.exp(-((y-.2)/.6)**2)
LW=lambda s:limes((1,.95,.84),(.55,.45,.33),.5,s,4.6,.5,dirt=.45); ST=lambda a,y:mul((1,.93,.82),.78+.4*noise(a,y,1.3,4))
with building():
    for q,s in ((('x',9,1,-14,14),21),(('x',-9,-1,-14,14),22),(('z',-14,-1,-9,9),23),(('z',14,1,-9,9),24)): skin(*q,-.3,4.68,LW(s),shed(s),size=(lambda a,y:.6) if s==21 else (lambda a,y:.9),stint=ST,seed=s,dens=.42 if s==21 else .3,least=.3,off=.025,holes=open_(q))
    for x,z in ((-14,9),(14,9),(-14,-9),(14,-9)): quoins(x,z,-.2,4.66,1 if x>0 else -1,1 if z>0 else -1,proud=.04)
    for sg in (-1,1):
        eave('x',sg*9,sg,-14.5,14.5,4.45,.5,.4,.62,fine=False); eave('z',sg*14,sg,-9.5,9.5,4.45,.5,.4,.62,fine=False)
    # ---------------------------------------------------------------- slits with a wicker grille, the doorway, the doors laid back against the wall
    for o in SH['openings']:
        x,z,w,d=o['rect']; s,h=o['sill'],o['head']
        if w>1: continue
        reveal('x',x,x+w,z,z+d,s,h,sill='marble',tint=(.95,.87,.72)); zo=z+d-.16 if z>0 else z+.16
        with moved(0,s-.012,0): slabrow('x',x-.06,x+w+.06,z-.02 if z<0 else z+.3,z+.3 if z<0 else z+d+.05,-.07,.0,1.,seed=int(x),bev=.012)
        for i in range(2): timber((x+.17+i*.165,s,zo),(x+.17+i*.165,h,zo),.032,.032,vary((.72,.58,.42),.15),'oldwood',.006,up=E3,segs=1,ends=False)
    reveal('x',-1.4,1.4,8.4,9,FL,3.1,tint=(.9,.8,.64)); [jambstones('x',9,1,a,o,.0,3.1,deep=.2) for a,o in ((-1.4,-1),(1.4,1))]; box('marble',(-1.42,-.02,8.38),(1.42,FL+.004,9.06),.02,(.7,.63,.52),0,('-y',)); 
    for s in (-1,1): # one leaf each side
        X=lambda a:s*(1.43+a); tt=GREYW
        for i in range(5): a0,a1=.01+i*.274,.01+(i+1)*.274-.008; lo,hi=sorted((X(a0),X(a1))); y1=3.02+rnd.uniform(-.02,.01); box('oldwood',(lo,.09+rnd.uniform(0,.03),9.075),(hi,y1,9.115),.006,vary(tt,.16),1,(),dens=.7)
        for y in (.45,1.55,2.65): lo,hi=sorted((X(.03),X(1.34))); timber((lo,y,9.14),(hi,y,9.14),.05,.15,vary(tt,.12),'oldwood',.01,segs=2); [nail((X(.147+i*.274),y+q,9.167),E3,.012) for i in range(5) for q in (-.035,.04)]
        timber((X(.08),.5,9.14),(X(1.28),1.5,9.14),.045,.12,vary(tt,.12),'oldwood',.01,segs=1); timber((X(.08),1.6,9.14),(X(1.28),2.58,9.14),.045,.12,vary(tt,.12),'oldwood',.01,segs=1); tube('wood_beam',[(X(0),.02,9.09),(X(0),3.12,9.09)],.036,OAKW,8,.5)
        with at(X(1.18),9.165,0,1.32): wallring()
    paving(lambda x,z:min(1.75-abs(x),z-9.03,10.45-z)+.12*(noise(x,z,.4,9)-.5),(-1.9,9,1.9,10.6),.52,tint=lambda x,z:mul((.78,.7,.58),.8+.4*noise(x,z,.8,5)),y=lambda x,z:FL-.004-(FL-.012)*clamp((z-9.05)/1.35)**1.2,seed=8,squash=1.3,edge=.05)
    lantern(0,3.42,9.03,'+z',.36)
    for x in lines(-13.6,13.6,1.1): 
        for z,sg in ((9.1,1),(-9.1,-1)):
            if (z<0 or abs(x)>2.9) and rnd.random()<.75: tuft(x+rnd.uniform(-.4,.4),z+sg*rnd.uniform(0,.1),rnd.randint(7,16),rnd.uniform(.12,.34),.07,vary(rnd.choice(((.56,.6,.28),(.75,.66,.36),(.5,.58,.26))),.15))
    with wall(-9.4,9.03,'+z',1.62): # the long ladder lies on two pegs
        [tube('wood_fine',[(x,-.27,-.06),(x,-.235,.17)],[.024,.02],OAKW,7,.7) for x in (.75,2.8)]
        with pose(lambda p:(p[1],p[0],.08+p[2])): ladder(3.6)
    with at(5.4,9.2): pot('jar',0,0,0,1.5,(1.,.86,.72)); pot('dish',.02,.5,.0,1.0) if 0 else None
    with at(-3.35,9.2,.1): 
        with lean(.13): hayfork(1.8)
    # ---------------------------------------------------------------- inside: walls, floor of planks over the dark, posts, beams
    INW=limes((1.1,1.05,.95),(.8,.68,.5),.35,31,4.1,.15,dirt=.32)
    def rub(a,y): c=INW(a,y); return mul(c,1-.22*clamp(1-abs(y-1.35)/.5)*clamp(noise(a,y,.9,12)*1.6-.3)) # greasy where backs and sacks rub
    for q,s,b in ((('x',-8.4,1,-13.4,13.4),41,[(-1.8,3.1,.7,.35),(12.6,2.2,.5,.4)]),(('x',8.4,-1,-13.4,13.4),42,[(-7.7,.7,.9,.4),(7.6,2.1,.45,.6),(3.1,.5,.5,.3)]),(('z',-13.4,1,-8.4,8.4),43,[(2.2,2.6,.6,.5),(6.2,.6,.7,.4)]),(('z',13.4,-1,-8.4,8.4),44,[(-1.5,.7,.6,.45),(4.4,2.8,.7,.35)])): skin(*q,.05,4.12,rub,holes_in(b,s),size=lambda a,y:.62,seed=s,dens=.72,holes=open_(q))
    su,sv=SCALE['planks']; row=.27; nr=round(16.8/row); row=16.8/nr; ch=lib.k.chart(Z,26.8,16.8,.8); chd=lib.k.chart(Z,26.8,16.8,.1); poly('planks',[(-13.4,FL-.03,-8.4),(13.4,FL-.03,-8.4),(13.4,FL-.03,8.4),(-13.4,FL-.03,8.4)],[(0,0),(16,0),(16,10),(0,10)],[(chd,*q) for q in ((0,0),(26.8,0),(26.8,16.8),(0,16.8))],(.12,.1,.08),E2)
    DUST=lambda x,z:mix(mul((1.42,1.26,1.04),.78+.4*fbm(x,z,1.4,51)),(1.5,1.28,.86),clamp(fbm(x,z,1.1,53)*2.2-1.05)*.5*clamp(1.5-math.hypot(x*.2,(z-5)*.25)+.3)); walk_=lambda x,z:1+.16*clamp(1-abs(x)/1.6)*clamp((z+3)/4)+.1*clamp(1-abs(z)/1.7)
    for j in range(nr):
        z0,z1=-8.4+j*row+.003,-8.4+(j+1)*row-.003; x=-13.4-rnd.uniform(0,3)
        while x<13.4:
            L=rnd.uniform(3.2,5.4); a,b=max(-13.4,x)+.003,min(13.4,x+L)-.003; x+=L
            if b-a<.06: continue
            t=vary((1,1,1),.16); lift=rnd.uniform(-.004,.004); tl=rnd.uniform(-.003,.003); ou,ov=rnd.random(),rnd.random(); m=max(1,round((b-a)/1.1)); Y=lambda z:FL+lift+tl*((z-z0)/row*2-1); e=.008
            for i in range(m):
                p,q=a+(b-a)*i/m,a+(b-a)*(i+1)/m; F=lambda x_,z_:mul(mul3(DUST(x_,z_),t),walk_(x_,z_)); R=[(z0,-.012,.25),(z0+e,0,1),(z1-e,0,1),(z1,-.012,.25)]
                for (u,h0,f0),(v,h1,f1) in zip(R,R[1:]): poly('planks',[(p,Y(u)+h0,u),(q,Y(u)+h0,u),(q,Y(v)+h1,v),(p,Y(v)+h1,v)],[(p/su+ou,u/sv+ov),(q/su+ou,u/sv+ov),(q/su+ou,v/sv+ov),(p/su+ou,v/sv+ov)],[(ch,g+13.4,w+8.4) for g,w in ((p,u),(q,u),(q,v),(p,v))],[mul(F(p,u),f0),mul(F(q,u),f0),mul(F(q,v),f1),mul(F(p,v),f1)],(0,1,(u+v)/2-(z0+z1)/2))
            for u in (a+.07,b-.07): [nail((u,FL+lift+.001,z0+row*f),E2,.007) for f in (.25,.75)] if rnd.random()<.6 else None
    su,sv=SCALE['wood_boards']; chc=lib.k.chart(Z,26.8,16.8,.35)
    for i in range(12):
        for j in range(8): a,b,c,d=-13.4+26.8*i/12,-13.4+26.8*(i+1)/12,-8.4+16.8*j/8,-8.4+16.8*(j+1)/8; poly('wood_boards',[(a,4.1,c),(b,4.1,c),(b,4.1,d),(a,4.1,d)],[(c/su+i*.37,a/sv),(c/su+i*.37,b/sv),(d/su+i*.37,b/sv),(d/su+i*.37,a/sv)],[(chc,p+13.4,q+8.4) for p,q in ((a,c),(b,c),(b,d),(a,d))],vary((1.0,.86,.68),.12),(0,-1,0),False)
    for i in range(31): x=-13.+i*26./30; timber((x,4.02,-8.4),(x,4.02,8.4),.12,.15,vary(OAKW,.16),'wood_beam',.014,segs=4,crook=.012,skip=('top',),ends=False,dens=.45)
    for z in (-3,3):
        for a,b in ((-13.4,-6.75),(-6.75,2.25),(2.25,13.4)): timber((a,3.8,z),(b,3.8,z),.27,.3,vary(OAKW,.1),'oldwood',.022,segs=max(3,round((b-a)/2)),crook=.012,ends=True,dens=.6)
        for x in (-9,-4.5,0,4.5,9):
            t=vary(OAKW,.12); timber((x,FL-.02,z),(x,3.5,z),.34,.34,t,'oldwood',.035,up=E3,segs=3,crook=.006,ends=False,dens=.8); loft('oldwood',[(x-.62,3.575,z),(x-.4,3.56,z),(x+.4,3.56,z),(x+.62,3.575,z)],[.28]*4,[.12,.2,.2,.12],vary(OAKW,.1),.015); box('marble',(x-.2,FL-.03,z-.2),(x+.2,.3,z+.2),.03,(.7,.64,.54),0,('-y',),dens=.7)
            for s in (-1,1): timber((x+s*.16,2.75,z),(x+s*.78,3.62,z),.12,.13,vary(OAKW,.14),'oldwood',.015,segs=1,ends=False)
    # ---------------------------------------------------------------- the four bins
    KIND=[((1.5,1.36,1.15),1.,.34),((1.8,1.66,1.35),1.25,.2),((.85,.56,.42),2.5,.3),((1.65,1.38,.9),1.6,.42)]
    for i,x in enumerate((-10.5,-6.5,6.5,10.5)):
        gt,gs,lf=KIND[i]
        with at(x,-6.4):
            t=vary((.8,.7,.58),.08); W=1.6; H=1.6
            for sx in (-1,1):
                for sz in (-1,1): timber((sx*(W-.07),FL-.01,sz*(W-.07)),(sx*(W-.07),H+rnd.uniform(-.02,.03),sz*(W-.07)),.14,.14,vary(OAKW,.12),'oldwood',.016,up=E3,segs=2)
                timber((sx*(W-.0),FL,0),(sx*(W-.0),H-.05,0),.1,.09,vary(OAKW,.12),'oldwood',.012,up=E3,segs=1)
            n=6; hh=(H-.06-FL)/n
            for j in range(n):
                y0,y1=FL+.01+j*hh,FL+.01+(j+1)*hh-.007
                for s in (-1,1): plank((s*(W-.05)-.018,y0,-W+.13),(s*(W-.05)+.018,y1+rnd.uniform(-.004,.002),W-.13),t,2,'planks',.006,dens=.7)
                plank((-W+.13,y0,-W+.032),(W-.13,y1,-W+.068),t,0,'planks',.006,dens=.5)
                for a,b in ((-W+.13,-.42),(.42,W-.13)) if j<n-1 else (): plank((a,y0,W-.068),(b,y1+rnd.uniform(-.004,.002),W-.032),t,0,'planks',.006,dens=.8)
                if j<n-2: plank((-.36,y0,W-.066),(.36,y1,W-.034),mul(t,1.12),0,'planks',.006,dens=.8) # loose boards that slide out between two grooved posts
            for s in (-1,1): timber((s*.39,FL,W-.04),(s*.39,H-hh+.03,W-.04),.09,.12,vary(OAKW,.12),'oldwood',.012,up=E3,segs=1)
            grainfield(2*W-.14,2*W-.14,1.02+.08*(i%3),i+3,gt,gs,13,lf,slope=.16); scratch([(-.95+.0,1.12),(-.95,1.2)]) if 0 else None
            with moved(-1.02 if i%2 else .98,1.06,W-.032): tally([23,41,17,36][i],0,0,.055,.02,10)
            if i in (0,3): # some let out at the foot
                with moved(0,FL,W+.02): heap('grain',.3,.24,.09,mul(gt,1.0),n=(4,16),seed=i)
            if i==0:
                with at(.5,.3,.5,1.25): 
                    with lean(-.9): shovel(1.2)
            if i==2: basket(.2,.2,-.5,1.18,.5); lathe('grain',[(.18,0),(.1,.035),(0,.05)],(-.5,1.34,.5),14,gt,dens=.5)
    # ---------------------------------------------------------------- sacks along the back wall, tools and measures along the others
    r=random.Random(4)
    for i,(x,z,w_,h_,b) in enumerate(((-4.25,-7.95,.52,.9,0),(-3.62,-8.02,.46,.8,.06),(-3.1,-7.9,.55,.95,0),(-2.35,-8.0,.5,.84,-.05),(-1.1,-7.98,.56,.98,0),(-.45,-7.94,.48,.78,.08),(.12,-8.03,.52,.9,0),(1.35,-7.96,.5,.86,0),(1.9,-8.02,.46,.74,-.08),(2.5,-7.93,.57,.96,.0),(3.7,-7.98,.5,.88,.05),(4.25,-7.92,.52,.8,0),(-3.4,-7.32,.5,.82,0),(-.8,-7.34,.54,.88,.05),(2.15,-7.3,.5,.8,-.06))):
        with at(x,z,r.uniform(0,6),FL):
            with lean(b,b*.5): grainsack(w_,h_,vary((1.,.92,.78),.16),i)
    for x,z,a,y in ((-1.75,-7.75,.25,0),(.72,-7.7,-.35,0),(3.12,-7.78,.1,0),(-1.7,-7.8,1.4,.3)): # some thrown down on their sides
        with at(x,z,a,FL+.2+y):
            with pose(lambda p:(p[0]*.92,p[2]*.78,p[1]-.4)): grainsack(.48,.84,vary((1.,.92,.78),.16),int(x*9)+30)
    # wheat spread on the boards to dry and turned with the rake
    gx,gz,gw,gd=6.1,.9,4.6,3.; ch_=lib.k.chart(Z,gw+.8,gd+.8,.8); edge=lambda x,z:min(gw/2-abs(x),gd/2-abs(z))+.42*(fbm(x,z,.7,71)-.5)+.12*(noise(x,z,.18,72)-.5); top=lambda x,z:FL+.008+.04*clamp(edge(x,z)/.3)**.7*(1+.42*math.sin((x+.12*math.sin(z*2.3))*33)*clamp(edge(x,z)/.3)); nx,nz=92,14
    for i in range(nx):
        for j in range(nz):
            a,b,c,d=[-gw/2-.3+(gw+.6)*q/nx for q in (i,i+1)]+[-gd/2-.3+(gd+.6)*q/nz for q in (j,j+1)]; A_=cut([(a,c),(b,c),(b,d),(a,d)],edge)[0]
            if len(A_)>2: poly('grain',[(gx+x,top(x,z),gz+z) for x,z in A_],[(x/.16,z/.16) for x,z in A_],[(ch_,x+gw/2+.4,z+gd/2+.4) for x,z in A_],[mul((1.5,1.36,1.14),.84+.3*noise(x,z,.6,73)) for x,z in A_],E2)
    with at(gx+1.5,gz+.4,.5,FL+.055):
        with pose(lambda p:(p[1]-.8,.02-p[2]*.45,p[0])): woodrake(1.75)
    lathe('grain',[(.13,0),(.07,.03),(0,.04)],(-2.1,FL+.66,-7.32),12,(1.1,1.,.86),dens=.5) if 0 else None
    with wall(13.38,-2.4,'-x',0):
        for k_,(a,y,rr) in enumerate(((0,1.85,.27),(.8,2.05,.22),(.55,1.4,.18))):
            nail((a,y+rr+.02,.02),E3,.01)
            with moved(a,y,.03): 
                with pose(lambda p:(p[0],p[2],.085-p[1])): sieve(rr)
        with moved(-1.05,1.8,.05):
            nail((0,.42,0),E3,.01)
            with pose(lambda p:(p[0],p[2],p[1]+.02)): lathe('sacking',[(0,0),(.25,.01),(.36,.06),(.4,.13),(.42,.13),(.38,.05),(.26,-.008),(0,-.012)],(0,0,0),26,(.92,.72,.48),lambda t,i:1+.02*math.cos(13*t+i*3.1),dens=.7)
    for i,(z,f) in enumerate(((1.2,lambda:shovel(1.4)),(1.65,lambda:shovel(1.3)),(2.1,lambda:woodrake(1.7)),(2.6,lambda:broom(1.25)),(3.15,lambda:hayfork(1.7)))):
        with at(13.18,z,-math.pi/2,FL):
            with lean(.1): f()
    for i,(z,w_) in enumerate(((4.6,.26),(5.25,.22),(5.8,.3),(6.5,.24))):
        with at(13.02,z,i,FL): basket(w_,w_*1.15); i%2==0 and lathe('grain',[(w_*.92,0),(w_*.5,.05),(0,.07)],(0,w_*.95,0),16,KIND[i][0],dens=.5)
    for i,(z,r_,h_) in enumerate(((-1.2,.17,.22),(-.72,.13,.17),(-.36,.1,.13))):
        with at(-13.1,z,.4*i,FL): modius(r_,h_,(.82,.68,.46),KIND[0][0] if i==1 else None)
    with at(-13.12,-2.1,.2,FL): modius(.2,.26,(.7,.6,.42)); box('wood_fine',(-.24,.262,-.022),(.24,.28,.022),.004,(.8,.62,.44),0,(),dens=.5)
    with at(-12.86,1.4,math.pi/2,FL):
        with lean(.15): ladder(3.1)
    for i,(z,n_) in enumerate(((3.2,5),(3.95,3))):
        with at(-13.02,z,.05+.1*i,FL): folded(.6,.44,n_,0,((1.,.9,.74),(.9,.8,.62),(.8,.7,.55)),('sacking',),.05)
    for i,z in enumerate((5.,5.62,6.3)):
        with at(-12.98,z,i*2.,FL): grainsack(.5,.84,vary((1.,.9,.74),.12),40+i)
    with wall(-13.38,-3.5,'+x',1.75): # cords for the sacks, an empty sack, the strickle that levels a measure
        pegrail(1.6,5)
        for x,r_,n_ in ((-.62,.13,5),(.66,.105,4)): coil(0,0,0,r_,turns=n_,t=.0085,axis=lambda p,x=x,r_=r_:(x+p[0],-r_-.0+p[2],.085+p[1]))
        with moved(-.3,-.02,.05): hung(.34,.74,(1.,.88,.7),'sacking',3,n=(10,9),z=.03,seed=5)
        with moved(.0,-.02,.05): hung(.3,.66,(.86,.74,.56),'sacking',3,n=(10,9),z=.03,seed=6)
        tube('sacking',[(.33,.0,.085),(.33,-.1,.075)],.003,(.8,.66,.48),4); box('wood_fine',(.31,-.62,.06),(.35,-.1,.08),.005,(.86,.68,.48),1,(),dens=.6)
    with wall(1.95,8.37,'-z',0): # the count of the harvest, scratched beside the door, five and five
        for j,m_ in enumerate((50,50,43,37)): tally(m_,-.45,1.62-j*.17,.09,.02,10)
    with wall(-2.05,8.37,'-z',0):
        nail((0,1.9,.02),E3,.011); rope((0,1.9,.03),(0,1.62,.03),.004); slab('wood_fine',[(-.03,0),(.03,0),(.03,.34),(-.03,.34)],(0,1.28,.012),E1,E2,.016,(.85,.68,.48),.003); [scratch([(-.022,1.31+q*.02),(.022,1.313+q*.02)],.004,z=.0295) for q in range(13)]
        with moved(.6,0,.3):
            with lean(.085): tube('oldwood',[(0,FL,0),(0,2.6,0)],.055,OAKW,8,.6) # the bar of the door
    pot('dish',2.5,FL,8.0,.9,(1,.9,.8)); lathe('stucco',[(.07,0),(0,0)],(2.5,FL+.03,8.0),10,(1.05,1.02,.95),dens=.3) # milk for the cat
    for x,z in ((-8.5,-3.95),(-2.25,-2.6),(3.4,-2.6),(8.5,-3.95),(-6.75,4.6),(6.75,4.6),(3.2,4.55),(-2.6,.4)): horn(x,2.3,z)
    blades([(rnd.gauss(0,5),FL+.004,rnd.uniform(-4.6,8.2)) for _ in range(420)],(.03,.16)); gch=speck(.4,.4)
    for _ in range(520): # spilled corn on the floor
        x,z=(rnd.choice((-10.5,-6.5,6.5,10.5))+rnd.gauss(0,.7),-4.7+abs(rnd.gauss(0,.45))) if rnd.random()<.6 else (rnd.gauss(0,1.1),rnd.uniform(-4,8.3)); a=rnd.uniform(0,6); c,q=math.cos(a)*.0055,math.sin(a)*.0055; poly('stucco',[(x-c,FL+.004,z-q),(x-q*.5,FL+.009,z+c*.5),(x+c,FL+.004,z+q),(x+q*.5,FL+.009,z-c*.5)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(gch,.2,.2)]*4,vary((.86,.62,.34),.2),E2)
# ---------------------------------------------------------------- what this year brought in, stacked and counted between the bins and the door
WHEAT=(1.5,1.36,1.15); BEANS=(.85,.56,.42); LENTIL=(.62,.5,.34)
for i,(w,h,d,p) in enumerate(each('sackstack')): sackstack(w,d,h,60+i)
for w,h,d,p in each('wheatheap'): # pushed up from the drying floor, a shovel left standing in it
    heap('grain',w*.52,d*.52,h,lambda x,y,z:mul(WHEAT,.86+.28*noise(x,z,.5,81)),n=(9,30),seed=4,bump=.3,p=1.15); heap('grain',w*.68,d*.68,.045,mul(WHEAT,.96),n=(3,26),seed=9,bump=.7,p=2.)
    with here(-.35,.3,.7,.42):
        with pose(lambda q:(q[0],1.02-q[1],q[2])):
            with lean(.24): shovel(1.35)
    with here(-w*.62,.75,.3): modius(.2,.26,(.82,.68,.46),WHEAT)
    with here(-w*.66,.2,.0): opensack(.5,.62,('grain',WHEAT))
    with here(-w*.6,-.5,1.): opensack(.48,.55,('grain',mul(WHEAT,1.08)))
    with here(.2,d*.6,.4): basket(.27,.3); lathe('grain',[(.24,0),(.13,.05),(0,.07)],(0,.27,0),16,WHEAT,dens=.5)
for w,h,d,p in each('grainjars'): # beans, lentils and chickpeas, in jars a mouse cannot climb
    for i in range(5):
        x=-w/2+.45+i*(w-.9)/4+rnd.uniform(-.03,.03); q=rnd.uniform(.92,1.04); t=vary((1.,.82,.66),.12); a=rnd.uniform(0,6)
        lathe('terracotta',[(0,0),(.17*q,.0),(.19*q,.02),(.3*q,.2),(.395*q,.44),(.41*q,.6),(.37*q,.78),(.275*q,.89),(.255*q,.92),(.3*q,.955),(.315*q,.985),(.285*q,1.0),(.245*q,.985),(.235*q,.86)],(x,0,0),30,t,lambda b,j:1+.008*math.sin(3*b+a+j),tints=[mul(t,.7),mul(t,.72),mul(t,.75),mul(t,.88),t,t,mul(t,1.04),t,mul(t,.92),t,mul(t,1.05),t,mul(t,.8),mul(t,.5)],dens=.8)
        if i in (1,3): lathe('grain' if i==1 else 'gravel',[(.24*q,.88),(.12*q,.91),(0,.92)],(x,0,0),18,BEANS if i==1 else LENTIL,dens=.6) if i==1 else lathe('grain',[(.24*q,.88),(.12*q,.91),(0,.92)],(x,0,0),18,LENTIL,dens=.6)
        else:
            lathe('oldwood',[(0,1.0),(.3*q,1.0),(.305*q,1.008),(.305*q,1.024),(.3*q,1.03),(0,1.031)],(x,0,0),22,vary(OAKW,.15),dens=.6); box('oldwood',(x-.2,1.028,-.03),(x+.2,1.062,.03),.006,vary(OAKW,.15),0,('-y',)); lump('fieldstone',x+.06,1.055,.01,.075,(.9,.84,.74),.07)
        with here(x,.0,0,0):
            with pose(lambda q_:(q_[0],q_[1],.412*q+q_[2]*1-.0)): tally([18,27,12,33,21][i],-.09,.6,.05,.014,10,(.95,.9,.8))
    with here(-w/2+.45+(w-.9)/4+.15,.0,.6,.9): 
        with lean(-.9): tube('wood_fine',[(0,0,0),(0,.34,0)],.011,OAKW,6,.5); lathe('wood_fine',[(0,-.03),(.045,-.02),(.055,.015),(.05,.017),(.03,-.01),(0,-.012)],(0,0,0),14,OAKW,dens=.5)
for w,h,d,p in each('counting'): # the table where every sack is written down
    for z in (-d/2+.09,d/2-.09): plank((-w/2,h-.045,z-.155),(w/2,h,z+.155),OAKW,0,'oldwood',.008)
    for sx in (-1,1):
        for sz in (-1,1): timber((sx*(w/2-.12),0,sz*(d/2-.02)),(sx*(w/2-.17),h-.04,sz*(d/2-.12)),.06,.06,vary(OAKW,.14),'oldwood',.008,up=E3,segs=1)
        timber((sx*(w/2-.135),.22,-d/2+.05),(sx*(w/2-.135),.22,d/2-.05),.04,.05,vary(OAKW,.14),'oldwood',.006,segs=1)
    timber((-w/2+.14,.22,0),(w/2-.14,.22,0),.05,.05,vary(OAKW,.14),'oldwood',.006,segs=1)
    tablet(-.12,h,-.1,.2,True); tablet(.18,h,-.16,-.35); tablet(.19,h+.02,-.155,-.2)
    for i,(t,x) in enumerate(((WHEAT,-.6),((1.8,1.66,1.35),-.44),(BEANS,-.28))): pot('dish',x,h,.17,.62,(1.1,.85,.7)); lathe('grain',[(.058,0),(.03,.012),(0,.017)],(x,h+.017,.17),12,t,dens=.5) # a pinch of every sort
    with here(.52,.08,.5,h): modius(.12,.15,(.85,.7,.46),WHEAT)
    with here(.3,.17,1.2,h): modius(.08,.1,(.75,.62,.42))
    tube('wood_fine',[(-.35,h+.008,-.24),(.02,h+.008,-.27)],.008,OAKW,6,.5); oillamp(-.62,h,-.16,2.4)
    [lathe('marble',[(0,0),(.01,.002),(.012,.006),(0,.01)],(.06+.035*(i%4)+rnd.uniform(-.008,.008),h,.12+.035*(i//4)),7,vary(((.9,.86,.78),(.35,.32,.3))[i%2],.1),dens=.2) for i in range(11)] # counting pebbles
    with here(.95,-.42,.4): basket(.2,.26); [scroll(.03*i-.04,.12+.03*(i%2),.0,.24,.018,1.4+.1*i) for i in range(4)]
for w,h,d,p in each('scales'): # a balance hung from the beam: a sack against stones
    Y=1.86; tl=.05; tube('sacking',[(0,3.55,0),(.0,Y+.12,0)],.011,(.8,.66,.48),6,.4); ring_=[(.045*math.cos(q),Y+.08+.045*math.sin(q),0) for q in [i*TAU/12 for i in range(12)]]; tube('bronze',ring_,.007,(.6,.5,.4),5,.3,closed=True)
    A=lambda s:(s*.62,Y+s*tl,0); timber(A(-1),A(1),.034,.05,(.85,.66,.46),'wood_fine',.008,segs=2,dens=.8); lathe('bronze',[(0,-.05),(.02,-.045),(.028,0),(.02,.045),(0,.05)],(0,Y,0),12,(.8,.66,.42),dens=.4)
    for s in (-1,1):
        x,y,_=A(s); yp=.66+s*tl*1.; tube('bronze',[(x,y+.03,0),(x,y-.05,0)],.008,(.6,.5,.4),5,.3)
        for i in range(4): a=i*TAU/4+.78; rope((x,y-.04,0),(x+.265*math.cos(a),yp+.055,.265*math.sin(a)),.0045)
        lathe('bronze',[(0,0),(.12,.004),(.22,.022),(.27,.05),(.285,.062),(.278,.066),(.262,.055),(.21,.03),(.11,.013),(0,.01)],(x,yp,0),28,(.95,.78,.5),dens=.7)
        if s<0: 
            with here(x,0,.5,yp+.012): grainsack(.3,.5,(1.,.9,.74),77)
        else: [lathe('marble',[(0,0),(.05*q,.0),(.075*q,.02*q),(.08*q,.05*q),(.07*q,.08*q),(.04*q,.095*q),(0,.095*q)],(x+a,yp+.014+c,b),14,vary((.55,.53,.5),.12),dens=.4) for a,b,c,q in ((-.08,.05,0,1.1),(.09,.03,0,1.),(0,-.09,0,.95),(.01,.0,.09,.9))]
    for i,q in enumerate((1.5,1.25,1.,.8)): lathe('marble',[(0,0),(.05*q,.0),(.075*q,.02*q),(.08*q,.05*q),(.07*q,.08*q),(.04*q,.095*q),(0,.095*q)],(-.35+.24*i,.0,-.42),14,vary((.5,.48,.46),.12),dens=.5); ring_=[(-.35+.24*i+.03*q*math.cos(e),.095*q+.028*q*math.sin(e),-.42) for e in [f*math.pi/6 for f in range(7)]]; tube('bronze',ring_,.006,(.5,.45,.4),5,.3)
# ---------------------------------------------------------------- the threshing floor
CX,CZ=15,20; dome=lambda r,a=0:.135-.085*(r/6.05)**2+.012*(fbm(CX+r*math.cos(a),CZ+r*math.sin(a),.9,61)-.5); RR=[0,.7,1.5,2.4,3.2,3.9,4.3,4.65,4.95,5.25,5.55,5.8,6.06]; N_=84; ch=lib.k.chart(Z,12.4,12.4,.9)
CLAY=lambda x,z:mul(mix((1.02,.9,.7),(.84,.7,.5),clamp(fbm(x,z,1.8,63)*2-.6)),.84+.3*noise(x,z,.5,64)); chaff=lambda x,z:math.hypot(x-CX,z-CZ)-5.2+1.3*(fbm(x,z,.8,66)-.5)+.7*(noise(x,z,.22,68)-.5)-.35*math.cos(math.atan2(z-CZ,x-CX)-2.2)
for i,(r0,r1) in enumerate(zip(RR,RR[1:])):
    n=N_ if r0>3 else N_//2
    for j in range(n):
        a,b=TAU*j/n,TAU*(j+1)/n; P=[(CX+r*math.cos(q),CZ+r*math.sin(q)) for r,q in ((r0,a),(r1,a),(r1,b),(r0,b))]; P=P[1:] if i==0 else P; y=lambda x,z:dome(math.hypot(x-CX,z-CZ),math.atan2(z-CZ,x-CX)); A,B,_=cut(P,chaff)
        for mat,Q,T in (('straw',A,lambda x,z:mul(mix((1.0,.86,.62),(1.15,1.02,.74),clamp(chaff(x,z)*1.6)),.75+.45*noise(x,z,.4,67))),('clay',B,CLAY)):
            if len(Q)>2: su,sv=SCALE[mat]; poly(mat,[(x,y(x,z)+(.006 if mat=='straw' else 0),z) for x,z in Q],[(x/su,z/sv) for x,z in Q],[(ch,x-CX+6.2,z-CZ+6.2) for x,z in Q],[T(x,z) for x,z in Q],E2)
crk=speck(.4,.4)
for _ in range(26): # cracks where the clay dried
    a,r=rnd.uniform(0,6.28),4.6*math.sqrt(rnd.random()); x,z=CX+r*math.cos(a),CZ+r*math.sin(a); d=rnd.uniform(0,6.28); P=[(x,z)]
    for _ in range(rnd.randint(4,8)): d+=rnd.uniform(-.8,.8); l=rnd.uniform(.12,.3); P.append((P[-1][0]+l*math.cos(d),P[-1][1]+l*math.sin(d)))
    for i,((p,q),(u,v)) in enumerate(zip(P,P[1:])): w0,w1=[.007*(1-abs(2*e/(len(P)-1)-1)**2) for e in (i,i+1)]; l=math.hypot(u-p,v-q); nx,nz=-(v-q)/l,(u-p)/l; h=lambda x,z:dome(math.hypot(x-CX,z-CZ),math.atan2(z-CZ,x-CX))+.004; poly('clay',[(p-nx*w0,h(p,q),q-nz*w0),(p+nx*w0,h(p,q),q+nz*w0),(u+nx*w1,h(u,v),v+nz*w1),(u-nx*w1,h(u,v),v-nz*w1)][:],[(0,0),(.01,0),(.01,.1),(0,.1)],[(crk,.2,.2)]*4,(.3,.24,.17),E2) if min(w0,w1)>1e-4 else None
m=46
for i in range(m): # the ring of kerb stones
    a=TAU*(i+.5)/m+rnd.uniform(-.008,.008); L=TAU*6.17/m*rnd.uniform(.88,.97); h=.14+rnd.uniform(-.02,.012)
    with here(CX+6.18*math.cos(a),CZ+6.18*math.sin(a),-a): stonebox((-.13+rnd.uniform(-.015,.01),-.15,-L/2),(.12,h,L/2),vary((.93,.86,.74),.16),.028,('-y',),.014,dens=.8)
def onfloor(r0,r1,n): return [(lambda a,r:(CX+r*math.cos(a),dome(r,a)+.004,CZ+r*math.sin(a)))(rnd.uniform(0,TAU),rnd.uniform(r0,r1)) for _ in range(n)]
blades(onfloor(4.2,5.6,900),(.05,.22)); blades(onfloor(5.4,6.05,260),(.06,.24)); blades(onfloor(0,4.4,190),(.04,.16)); blades([(CX+r*math.cos(a),.008+height(CX+r*math.cos(a),CZ+r*math.sin(a)),CZ+r*math.sin(a)) for a,r in [(rnd.uniform(0,TAU),6.3+abs(rnd.gauss(0,.5))) for _ in range(260)]],(.06,.24))
with at(CX+3.6*math.cos(2.2),CZ+3.6*math.sin(2.2),.6,.075): heap('straw',1.15,.8,.12,(1.2,1.05,.76),n=(5,22),seed=3); blades([(rnd.gauss(0,.55),.07,rnd.gauss(0,.4)) for _ in range(120)],(.06,.2),lift=.03)
for x,z,a,f in ((CX-5.2,CZ-1.6,.5,'s'),(CX-4.9,CZ-1.1,.62,'f')): # winnowing shovel and fork laid down
    with at(x,z,a,.115): 
        with pose(lambda p:(p[1]-.7,.012-p[2],p[0])): shovel(1.45) if f=='s' else hayfork(1.7)
# ---------------------------------------------------------------- the threshing sledge on its back: rows of flints set in elm boards
for w,h,d,p in each('sledge'):
    t=(.72,.6,.46); rise=lambda z:.075+.05*clamp((-z-.55)/.4)**1.5+.03*(-z/d+.5)
    for i in range(3):
        x0,x1=-w/2+i*w/3+.004,-w/2+(i+1)*w/3-.004; loft('oldwood',[((x0+x1)/2,rise(z),z) for z in lines(-d/2,d/2,.24)],[x1-x0]*len(lines(-d/2,d/2,.24)),[.055]*len(lines(-d/2,d/2,.24)),vary(t,.12),.008)
        for a in range(17):
            z=-.62+a*.09+rnd.uniform(-.008,.008)
            for b in range(4):
                x=x0+.045+b*.088+(a%2)*.03+rnd.uniform(-.014,.014); 
                if x>x1-.02 or rnd.random()<.07: continue
                q=rnd.uniform(-.35,.35); c,s=math.cos(q)*.025,math.sin(q)*.025; y=rise(z)+.0275; hh=rnd.uniform(.02,.034); fch=lib.k.chart(Z,.04,.04,.4); T=(x,y+hh,z); B=[(x-s*.3-c*.0,y,z-c),(x+c*.42,y,z),(x+s*.3,y,z+c),(x-c*.42,y,z)]; tt=vary(rnd.choice(((.62,.52,.42),(.9,.82,.7),(.45,.4,.38),(.8,.62,.44))),.2); [poly('marble',[B[e],B[(e+1)%4],T],[(0,0),(.05,0),(.02,.05)],[(fch,.0,.0),(fch,.04,.0),(fch,.02,.04)],tt,S(K(V(B[e],B[(e+1)%4]),.5),(x,y-.02,z)),False) for e in range(4)]
    for z in (-.72,.7): timber((-w/2+.03,rise(z)-.05,z),(w/2-.03,rise(z)-.05,z),.09,.06,vary(t,.1),'oldwood',.01,segs=1)
    tube('sacking',[(-.1,rise(-.93)+.035,-.86),(-.1,rise(-.93)+.02,-.96),(-.1,.035,-1.03)]+[(.1+.21*math.cos(q),.014,-1.2+.15*math.sin(q)) for q in [2.6+.42*e for e in range(13)]],.011,(.8,.66,.48),5,.5); lump('fieldstone',.1,.03,-.88,.17,(.9,.84,.72),.09)
# ---------------------------------------------------------------- the straw stack round its pole
for w,h,d,p in each('strawstack'):
    R=w/2-.08; pr=[(R*a,b) for a,b in ((.9,-.03),(.94,.22),(.93,.45),(.99,.6),(.97,.85),(1.02,1.02),(1.0,1.24),(1.02,1.38),(.985,1.56),(.93,1.76),(.86,1.98),(.77,2.2),(.67,2.42),(.56,2.62),(.44,2.82),(.31,3.),(.19,3.17),(.09,3.32),(.025,3.4))]; m=56; ch=lib.k.chart(Z,TAU*R,4.6,.9); su,sv=SCALE['straw']; run=[0]; [run.append(run[-1]+math.dist(a,b)) for a,b in zip(pr,pr[1:])]
    def P(j,i): t=(j%m)/m*TAU; r_,y=pr[i]; bite=.3*clamp(1-abs(((t-.9+math.pi)%TAU)-math.pi)/.55)*clamp((1.5-y)/.6); f=1+.11*(fbm(math.cos(t)*2+3,math.sin(t)*2+y*1.1,.8,7)-.5)*2*(i<15)+.05*(noise(math.cos(t)*4,math.sin(t)*4+y*3,.5,8)-.5)*(i<16)-bite; return (r_*f*math.cos(t),y,r_*f*math.sin(t))
    for i in range(len(pr)-1):
        for j in range(m): I=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; A_=[P(*q) for q in I]; t=(j+.5)/m*TAU; dr,dy=pr[i+1][0]-pr[i][0],pr[i+1][1]-pr[i][1]; T=lambda q:mul(mix((1.02,.96,.84),(.82,.76,.66),clamp(fbm(q[0],q[2]+q[1],1.1,9)*1.8-.45)+.35*clamp((q[1]-2.2)/1.2)),.72+.5*noise(q[0]*1.4+q[2],q[1]*2.4,.35,10)); poly('straw',A_,[(run[q[1]]/su,q[0]/m*14/sv) for q in I],[(ch,q[0]/m*TAU*R,run[q[1]]) for q in I],[T(q) for q in A_],(math.cos(t)*dy,-dr,math.sin(t)*dy))
    roots=[]
    for _ in range(1100): i=rnd.choices(range(16),[pr[q][0]*(2 if q in (3,5,7) else 1) for q in range(16)])[0]; j=rnd.randrange(m); q=K(V(P(j,i),P(j+1,i+1)),.5); t=math.atan2(q[2],q[0]); roots.append((V(q,(-.03*math.cos(t),0,-.03*math.sin(t))),(math.cos(t)*.7,-.55,math.sin(t)*.7)))
    spikes(roots,.55,(.12,.34),.007); tube('bark',[(0,3.1,0),(.02,3.6,.01),(-.01,4.05,.02)],[.05,.045,.035],(.85,.72,.56),8,.6); coil(0,3.42,0,.08,turns=3,t=.012)
    for a in (.4,1.97,3.54,5.1): # ropes weighted with stones against the wind
        L=[(lambda q:(q[0]*1.02,q[1]+.02,q[2]*1.02))(P(round(a/TAU*m),i)) for i in range(17,6,-1)]; tube('sacking',L,.0105,(.78,.62,.44),5,.4,caps=False); e=L[-1]; lump('fieldstone',e[0]*1.02,e[1]-.16,e[2]*1.02,.1,vary((.9,.84,.74),.15),.17)
    blades([(r_*math.cos(a),.008+.02*(r_<2.4),r_*math.sin(a)) for a,r_ in [(rnd.uniform(0,TAU),2.05+abs(rnd.gauss(0,.4))) for _ in range(340)]],(.08,.3))
finish()
