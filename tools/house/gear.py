"""What farm people own and use: small belongings, food and tools. Everything is drawn at the pen: standing things on y=0, wall things with z out of the wall."""
from farm import *
import farm
BONE=(1.05,.95,.78); CLAY=(.95,.72,.55); DARKCLAY=(.5,.42,.38); STEEL=(.5,.48,.46)
def turned(f,**o): return pose(f)
def upright(): return pose(lambda p:(p[0],p[2],p[1]))                      # a lathe or slab lying flat, hung on a wall instead: its top looks out of the wall
def hook(x,z,face,y,out=.018): return here(x+dict(E=0).get(face,0)+{'+x':out,'-x':-out}.get(face,0),z+{'+z':out,'-z':-out}.get(face,0),FACE[face],y) # on the plaster, which lies a little proud of the wall
def tiny(): return speck()

def scratch(P,w=.0045,tint=(.33,.25,.17),z=.0135):
    """A line scratched into the plaster of a wall, through the points P=(x,y)."""
    ch=tiny()
    for (a,b),(c,d) in zip(P,P[1:]):
        l=math.dist((a,b),(c,d)) or 1; nx,ny=-(d-b)/l*w/2,(c-a)/l*w/2; j=rnd.uniform(.6,1.1); lib.k.poly(Z,'stucco',[(a+nx,b+ny,z),(c+nx*j,d+ny*j,z),(c-nx*j,d-ny*j,z),(a-nx,b-ny,z)],[(a,b),(c,d),(c+.01,d),(a+.01,b)],[(ch,.03,.03)]*4,tint,E3)
def curve(f,a,b,n): return [f(a+(b-a)*i/n) for i in range(n+1)]
def ring(x,y,r,n=14,q=1.): return [(x+r*math.cos(i/n*6.283),y+r*q*math.sin(i/n*6.283)) for i in range(n+1)]
def tally(n,x=0,y=0,h=.05,step=.017,per=20,tint=(.42,.34,.25)):
    """Strokes in fives: four upright, the fifth across."""
    for i in range(n):
        r_,c=divmod(i,per); g,j=divmod(c,5); X0=x+g*step*5.6; Y0=y-r_*h*1.5
        if j<4: a=rnd.uniform(-.003,.003); scratch([(X0+j*step+a,Y0),(X0+j*step-a,Y0+h*rnd.uniform(.85,1.1))],.0042,tint)
        else: scratch([(X0-step*.5,Y0+h*.2),(X0+step*3.6,Y0+h*.8)],.0042,tint)
def die(x,y,z,rot=0.,s=.017):
    with here(x,z,rot,y):
        box('stucco',(-s/2,0,-s/2),(s/2,s,s/2),.0022,BONE,0,dens=.3); ch=tiny()
        for u,v in ((-.26,-.26),(.26,.26),(0,0)): c=(u*s,s+.0006,v*s); lib.k.poly(Z,'stucco',[(c[0]+.0016*math.cos(t),c[1],c[2]+.0016*math.sin(t)) for t in (0,1.05,2.1,3.14,4.2,5.25)],[(0,0)]*6,[(ch,0,0)]*6,(.12,.08,.07),E2)
def tablet(x,y,z,rot=0.,open_=False):
    """A writing tablet: two wooden leaves with dark wax, a stylus on it."""
    with here(x,z,rot,y):
        for i in range(2 if open_ else 1): o=i*.128; box('wood_fine',(o-.06,0,-.082),(o+.06,.009,.082),.002,(.62,.42,.3),2,dens=.7); box('stucco',(o-.048,.0085,-.07),(o+.048,.0094,.07),.0002,(.09,.065,.055),0,dens=.5); [box('stucco',(o-.04,.0094,-.056+.016*j),(o-.04+rnd.uniform(.04,.078),.0098,-.0545+.016*j),0,(.3,.22,.17),0,dens=.2) for j in range(7)]
        if not open_: box('wood_fine',(-.06,.0095,-.082),(.06,.018,.082),.002,(.6,.4,.28),2,dens=.7); tube('leather',[(-.061,.0,.01),(-.061,.019,.01),(.061,.019,.01),(.061,0,.01)],.002,(.7,.5,.35),4)
        else: tube('bronze',[(.0,.0125,-.05),(.09,.0125,.05)],[.0022,.0032],(1,.9,.7),5)
def comb(x,y,z,rot=0.,broken=(3,4,9)):
    with here(x,z,rot,y):
        box('stucco',(-.045,0,-.009),(.045,.006,.009),.002,(.95,.78,.55),0,dens=.5)
        for i in range(17):
            for s in (-1,1):
                if s>0 and i in broken: continue
                q=.029*(1 if i%7 else .8); box('stucco',(-.043+i*.0051,.001,min(s*.008,s*q)),(-.0402+i*.0051,.005,max(s*.008,s*q)),0,(.95,.78,.55),0,dens=.2)
def clogs(x,z,rot=0.,s=1.,tint=(.72,.55,.4)): # pattens: wooden soles on two bars, a leather strap
    for e in (-1,1):
        with here(x+e*.062*math.cos(rot)*1.0,z-e*.062*math.sin(rot),rot+e*.06+rnd.uniform(-.05,.05)):
            O=[(-.03,-.125),(.028,-.128),(.036,-.07),(.032,0),(.043,.07),(.032,.125),(0,.14),(-.034,.12),(-.04,.06),(-.03,-.02),(-.036,-.08)]; slab('wood_fine',[(a*s*(-e if e<0 else 1),b*s) for a,b in (O if e>0 else [(-a,b) for a,b in O])],(0,.03,0),E1,E3,.022,vary(tint,.1),.005)
            for b in (-.07,.055): box('wood_fine',(-.032*s,0,b*s-.014),(.032*s,.033,b*s+.014),.004,vary(tint,.1),0,dens=.6)
            q=[(s*.04*math.cos(t),.045+s*.05*math.sin(t)) for t in [math.pi*i/8 for i in range(9)]]
            for i in range(8): (a,b),(c,d)=q[i],q[i+1]; [poly('leather',[(a,b,s*.03),(c,d,s*.03),(c,d,s*.075),(a,b,s*.075)],[(i*.02,0),(i*.02+.02,0),(i*.02+.02,.05),(i*.02,.05)],[(tiny(),0,0)]*4,mul((.75,.5,.36),1 if sg>0 else .5),(sg*(a+c),sg*(b+d-.09)+.001,0)) for sg in (1,-1)]
def sandals(x,z,rot=0.,tint=(.8,.55,.38)):
    for e in (-1,1):
        with here(x+e*.06*math.cos(rot),z-e*.06*math.sin(rot),rot+e*.1+rnd.uniform(-.08,.08)):
            slab('leather',[(e*a,b) for a,b in ((-.028,-.12),(.026,-.12),(.034,-.05),(.04,.06),(.028,.125),(-.01,.135),(-.036,.09),(-.034,0))][::e],(0,.013,0),E1,E3,.013,vary(tint,.1),.003); tube('leather',[(-e*.036,.014,.05),(-e*.02,.045,.03),(e*.015,.055,.0),(e*.036,.016,-.03)],.0045,tint,4); tube('leather',[(e*.038,.014,.05),(e*.02,.045,.03),(-e*.01,.055,-.01),(-e*.032,.016,-.05)],.0045,tint,4); tube('leather',[(-.03,.015,-.09),(-.034,.05,-.1),(0,.06,-.122),(.034,.05,-.1),(.03,.015,-.09)],.004,tint,4)
def toy_ox(x,y,z,rot=0.,s=1.,tint=(.85,.62,.44)):
    """An ox whittled from a stick, legs a bit unequal."""
    with here(x,z,rot,y):
        q=lambda *p:tuple(a*s for a in p); loft('wood_fine',[q(-.052,.046,0),q(-.03,.05,0),q(.012,.049,0),q(.036,.054,0),q(.05,.06,0),q(.072,.053,0)],[v*s for v in (.02,.032,.034,.03,.022,.014)],[v*s for v in (.026,.034,.036,.036,.026,.017)],tint,.007*s,rough=.001,dens=.8)
        for a,b in ((-.04,-.011),(-.038,.011),(.026,-.011),(.024,.011)): tube('wood_fine',[q(a,.04,b),q(a+.002,.0,b*1.15)],[.0065*s,.005*s],vary(tint,.08),6,.5)
        for e in (-1,1): tube('wood_fine',[q(.052,.07,e*.006),q(.054,.078,e*.02),q(.06,.09,e*.024)],[.0035*s,.003*s,.0015*s],mul(tint,1.15),4,.5)
        tube('sacking',[q(-.053,.056,0),q(-.06,.04,.002),q(-.057,.02,.0)],.0018*s,(.6,.45,.3),4)
def drum(r=.17,tint=(1.,.86,.68)): # a frame drum hanging on its nail, skin outwards
    ax=lambda p:(p[0],-r-.01+p[2],p[1]); lathe('wood_fine',[(r-.008,.0),(r,.0),(r+.002,.03),(r,.062),(r-.008,.064)],(0,0,0),30,(.62,.38,.25),axis=ax,dens=.7); lathe('leather',[(r-.004,.058),(r-.012,.064),(r*.5,.0645),(0,.064)],(0,0,0),30,(1.6,1.55,1.45),axis=ax,dens=.8,tints=[(1.5,1.35,1.1),(1.6,1.55,1.4),(1.35,1.15,.9)])
    lathe('leather',[(r+.0035,.036),(r+.004,.05),(r+.002,.06)],(0,0,0),30,(.8,.35,.25),axis=ax,dens=.3); [tube('sacking',[(math.cos(t)*(r+.004),-r-.01+math.sin(t)*(r+.004),.05),(math.cos(t)*(r+.012),-r-.05+math.sin(t)*(r+.02)-.02,.052),(math.cos(t)*(r+.01),-r-.1+math.sin(t)*(r+.02)-.03,.05)],.005,c,4) for t,c in ((3.6,(.6,.15,.1)),(5.6,(.6,.15,.1)),(4.7,(.75,.6,.25)))]
def panpipe(x=0,y=0,z=.02): # seven reeds bound with thread and wax
    for i in range(7): tube('straw',[(x-.045+i*.015,y,z),(x-.045+i*.015,y-.15+i*.013,z)],.0072,vary((1.2,1.,.66),.12),7,.5)
    for q in (.025,.06): box('sacking',(x-.055,y-q-.006,z-.009),(x+.055,y-q+.002,z+.009),.003,(.55,.2,.12),0,dens=.4)
def cap(x,y,z,tint=(.5,.38,.28)): lathe('wool',[(.105,0),(.108,.012),(.1,.05),(.075,.09),(.035,.115),(0,.118)],(x,y,z),18,tint,lambda t,i:1+.05*math.sin(2*t+i)+.03*math.sin(5*t),dens=.8)
def spindle(x,y,z,rot=0.):
    with here(x,z,rot,y): tube('wood_fine',[(-.11,.022,0),(.11,.02,0)],[.003,.005],(.8,.6,.42),6); lathe('terracotta',[(0,-.012),(.018,-.01),(.022,0),(.018,.01),(0,.012)],(0,0,0),12,DARKCLAY,axis=lambda p:(.085+p[1],.021+p[0],p[2]),dens=.4); lathe('wool',[(.004,-.05),(.018,-.02),(.024,.0),(.016,.03),(.004,.05)],(0,0,0),12,(1.05,.98,.85),lambda t,i:1+.04*math.sin(9*t+i*2),axis=lambda p:(-.0+p[1],.021+p[0],p[2]),dens=.5)
def distaff(L=.75): # leans or hangs: a stick with a cloud of combed wool
    haft(0,L,.008); lathe('wool',[(.008,L-.3),(.04,L-.26),(.062,L-.17),(.05,L-.07),(.015,L-.02)],(0,0,0),14,(1.1,1.02,.9),lambda t,i:1+.1*math.sin(3*t+i)+.06*math.sin(7*t-i),dens=.6); tube('linen',[(.063*math.cos(t*1.5),L-.25+.02*t,.063*math.sin(t*1.5)) for t in range(9)],.004,(.55,.16,.12),4)
def onions(n=9,L=.6,kind='onion'): # a plaited string, hanging from the pen
    tube('straw',[(0,.03,0),(.004,-L*.5,.004),(0,-L,0)],[.008,.014,.01],(1.15,.95,.6),5); 
    for i in range(n):
        y=-.1-(L-.1)*i/n; a=i*2.4; r=(.036 if kind=='onion' else .024)*rnd.uniform(.85,1.12); c=(.028*math.cos(a),y,abs(.028*math.sin(a))+.022); t=vary((1.05,.62,.34) if kind=='onion' else (1.05,.98,.9),.12); lathe('stucco',[(r*a_,r*b_) for a_,b_ in ((0,-.95),(.38,-.9),(.74,-.68),(.97,-.25),(.96,.18),(.7,.6),(.36,.88),(.14,1.15),(.07,1.7))],c,12,t,lambda t,i:1+.02*math.sin(6*t),dens=.4)
def loaf(x,y,z,r=.105,tint=(1.,.62,.36)): lathe('dirt',[(0,0),(r*.92,.004),(r,.022),(r*.94,.045),(r*.6,.062),(r*.18,.055),(0,.05)],(x,y,z),24,tint,lambda t,i:1-(.09*max(0,math.cos(4*t))**10 if 1<i<6 else 0),dens=.6,tints=[mul(tint,q) for q in (.6,.75,1.,1.15,1.2,.9)])
def spoon(x,y,z,rot=0.,L=.24,tint=(.75,.55,.4)):
    with here(x,z,rot,y): tube('wood_fine',[(-L*.6,.008,0),(L*.25,.012,0)],[.005,.006],tint,6); lathe('wood_fine',[(0,.0),(.022,.004),(.028,.014),(.025,.014),(.018,.006),(0,.004)],(L*.34,0,0),12,tint,lambda t,i:1+.25*abs(math.cos(t)),dens=.5)
def herbs(L=.32,tint=(.52,.55,.34),n=11,flower=None): # a bunch tied head down, from the pen
    n=round(n*.75)
    tube('sacking',[(0,.05,.0),(0,0,0)],.003,(.75,.6,.42),4); ch=tiny()
    for i in range(n):
        a=rnd.uniform(0,6.28); q=rnd.uniform(.03,.075); l=L*rnd.uniform(.75,1.05); e=(q*math.cos(a),-l,q*math.sin(a)*.6+.035); tube('wood_fine',[(0,.0,.03),(e[0]*.35,-l*.45,.03+(e[2]-.03)*.35),e],[.0025,.002,.001],mul(tint,.8),3,.2)
        for j in range(4): t=.5+.16*j; c=(e[0]*t,-l*t,.03+(e[2]-.03)*t); b=rnd.uniform(0,6.28); leaf(c,N((math.cos(b),-.8,math.sin(b)*.6)),N((-math.sin(b),0,math.cos(b))),.043,vary(flower if flower and j>1 else tint,.25),(ch,.02,.02),mat='wool')
def eggs(x,y,z,n=7,r=.07):
    for i in range(n): a=i*2.4; q=r*math.sqrt(i/n); lathe('stucco',[(0,-.028),(.008,-.0265),(.015,-.021),(.0195,-.012),(.021,-.002),(.0195,.009),(.015,.019),(.0085,.0265),(0,.029)],(x+q*math.cos(a),y+.022+(.02 if i<2 else 0),z+q*math.sin(a)),11,vary((1.05,.88,.7),.12),dens=.3)
def goddess(x,y,z,rot=0.,s=1.,tint=(1.,.75,.56)): # a small mould-made clay figure, draped, holding a basket of fruit
    with here(x,z,rot,y):
        lathe('terracotta',[(0,0),(.038,0),(.036,.012),(.028,.016),(.032,.05),(.026,.085),(.029,.115),(.02,.128),(.0095,.134),(.014,.145),(.0165,.16),(.013,.175),(.006,.182),(0,.182)] if s==1 else [(a*s,b*s) for a,b in ((0,0),(.038,0),(.03,.02),(.029,.11),(.01,.134),(.016,.16),(0,.182))],(0,0,0),18,tint,lambda t,i:1+(.09*math.cos(9*t) if 3<i<6 else 0)-.12*abs(math.sin(t))*(3<i<8),dens=.7)
        for e in (-1,1): tube('terracotta',[(.0,.112,e*.024),(.016,.086,e*.032),(.028,.082,e*.012)],.0062,tint,6)
        lathe('terracotta',[(0,.072),(.014,.074),(.018,.088),(.01,.096),(0,.097)],(.03,0,0),9,mul(tint,1.1),dens=.4)
def broom(L=1.25):
    haft(.3,L,.011); lathe('straw',[(.012,.42),(.03,.36),(.045,.2),(.075,.03),(.07,0),(0,.004)],(0,0,0),14,(1.05,.85,.5),lambda t,i:1+.12*math.cos(t*7+i),dens=.5); [tube('sacking',[(q*math.cos(a),y,q*math.sin(a)) for a in [i*1.047 for i in range(6)]],.004,(.6,.4,.25),4,closed=True) for y,q in ((.36,.032),(.3,.039))]
def wallring(y=0): # an old iron ring on a plate, rusted fast
    ax=(.4,.25,.17); box('bronze',(-.055,y-.07,-.004),(.055,y+.07,.011),.004,ax,0,('-z',)); [nail((e*.036,y+f*.05,.011),E3,.009,mul(ax,.8)) for e in (-1,1) for f in (-1,1)]
    tube('bronze',[(-.016,y+.012,.008),(-.014,y+.016,.034),(.0,y+.018,.044),(.014,y+.016,.034),(.016,y+.012,.008)],.0065,ax,6); tube('bronze',[(.056*math.sin(t),y-.04+.056*math.cos(t),.034+.018*math.cos(t)*.6+.004) for t in [i*.449 for i in range(14)]],.0075,vary(ax,.1),7,closed=True)
    for i in range(3): scratch([(-.02+.02*i,y-.075),(-.022+.021*i,y-.075-rnd.uniform(.05,.16))],.008,(.62,.42,.27)) # rust that ran down the lime
# ---------------------------------------------------------------- farm tools; each stands along y with its foot at the pen and its iron at the top, broad side to +z
def iron(outline,y=0,t=.006,tint=None,x=0,z=0): slab('bronze',outline,(x,y,z-t/2),E1,E2,t,tint or STEEL,.0004,dens=.7)
def spade(L=1.2): # ash blade shod with an iron edge
    haft(0,L-.27,.016); box('wood_fine',(-.09,L-.3,-.011),(.09,L-.06,.011),.006,vary(ASH,.1),1,dens=.7); t=vary(STEEL,.06); n=9
    for e in (-1,1): slab('bronze',[(e*.079,-.1),(e*.1,-.08),(e*.099,-.25),(e*.083,-.235)][::e],(0,L,-.014),E1,E2,.028,t,0,dens=.5)
    A=[(math.cos(math.pi*i/n),math.sin(math.pi*i/n)) for i in range(n+1)]
    for (c,d),(e,f) in zip(A,A[1:]): slab('bronze',[(.079*c,-.1+.052*d),(.1*c,-.08+.1*d),(.1*e,-.08+.1*f),(.079*e,-.1+.052*f)],(0,L,-.014),E1,E2,.028,t,0,dens=.5)
def mattock(L=1.0,two=True): # broad hoe on one side, two prongs on the other
    haft(0,L+.03,.017); box('bronze',(-.03,L-.05,-.026),(.03,L+.0,.026),.006,STEEL,1,dens=.6)
    slab('bronze',[(.026,-.035),(.14,-.05),(.25,-.085),(.255,-.0),(.14,-.003),(.026,-.01)],(0,L-.005,-.005),E1,E2,.01,STEEL,.002); poly('bronze',[(.25,L-.09,-.04),(.25,L-.09,.04),(.13,L-.045,.03),(.13,L-.045,-.03)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(tiny(),0,0)]*4,mul(STEEL,1.2),(0,-1,0)); poly('bronze',[(.255,L-.005,-.04),(.255,L-.005,.04),(.13,L-.008,.03),(.13,L-.008,-.03)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(tiny(),0,0)]*4,STEEL,E2)
    if two: [tube('bronze',[(-.024,L-.025,e*.012),(-.09,L-.03,e*.026),(-.2,L-.075,e*.028)],[.009,.008,.003],STEEL,5) for e in (-1,1)]
def sickle(): # balanced sickle, hung by its handle
    haft(0,.13,.014,(.62,.42,.3)); P=[(0,.12),(.008,.16),(-.03,.2),(-.085,.235),(-.13,.29),(-.135,.36),(-.1,.42),(-.04,.455),(.02,.455)]; W_=[.007,.008,.011,.014,.016,.016,.014,.01,.002]
    for (a,u),(b,v) in zip(zip(P,W_),zip(P[1:],W_[1:])): d=N((b[0]-a[0],b[1]-a[1],0)); n=(-d[1],d[0],0); slab('bronze',[(a[0]-n[0]*u,a[1]-n[1]*u),(a[0]+n[0]*u,a[1]+n[1]*u),(b[0]+n[0]*v,b[1]+n[1]*v),(b[0]-n[0]*v,b[1]-n[1]*v)],(0,0,-.002),E1,E2,.004,STEEL,.0008,dens=.5)
def vineknife(s=1.): # the hooked knife of the vintage, with the small axe on its back
    haft(0,.12*s,.0135,(.55,.36,.25)); O=[(-.014,.11),(.014,.11),(.02,.15),(.05,.152),(.052,.19),(.022,.196),(.022,.23),(.004,.262),(-.03,.275),(-.062,.262),(-.045,.255),(-.02,.24),(-.012,.21),(-.014,.16)]
    for q in ((0,1,2,13),(2,3,4,5),(13,2,5,12),(12,5,6,11),(11,6,7,10),(10,7,8,9)): iron([(O[i][0]*s,O[i][1]*s) for i in q],t=.005)
def billhook(L=1.4): haft(0,L-.2,.016); tube('bronze',[(0,L-.28,0),(0,L-.17,0)],.02,STEEL,8,.5); [iron(q,L-.2,.007) for q in ([(-.022,.02),(.026,.02),(.03,.13),(-.02,.13)],[(-.02,.13),(.03,.13),(.012,.2),(-.03,.18)],[(-.03,.18),(.012,.2),(-.05,.245),(-.06,.225)],[(-.06,.225),(-.05,.245),(-.105,.22),(-.1,.215)])]
def axe(L=.75): haft(0,L,.017); [iron(q,L-.09,.026 if i==0 else .013) for i,q in enumerate(([(-.03,0),(.03,0),(.03,.075),(-.03,.075)],[(.03,.005),(.1,-.02),(.1,.09),(.03,.07)],[(.1,-.02),(.15,-.045),(.158,.03),(.15,.105),(.1,.09)]))]
def saw(): # frame saw
    for s in (-1,1): timber((s*.3,-.16,0),(s*.28,.16,0),.024,.03,vary(ASH,.1),'wood_fine',.005,up=E3,segs=2,crook=.002)
    timber((-.29,0,0),(.29,0,0),.02,.026,vary(ASH,.1),'wood_fine',.005,segs=2,crook=.002); box('bronze',(-.3,-.17,-.001),(.3,-.135,.001),0,STEEL,0,dens=.6); [tube('sacking',[(-.28,.15,e*.006),(0,.145,-e*.005),(.28,.15,e*.006)],.004,(.8,.65,.45),4) for e in (-1,1)]
IRON_=(.36,.34,.33)
def lantern(x,y,z,face,arm=.3,always=False):
    """A bronze lantern hung from an iron arm: foot, lid and three rods, its horn panes taken out to clean."""
    with wall(x,z,face,y):
        tube('bronze',[(0,.18,0),(0,.2,arm*.6),(0,.2,arm),(0,.18,arm+.03)],.009,IRON_,5); tube('bronze',[(0,-.08,.005),(0,.06,arm*.35),(0,.19,arm*.72)],.007,IRON_,5); box('bronze',(-.02,-.13,0),(.02,.24,.012),.003,IRON_,1,('-z',),dens=.4); [nail((0,q,.012),E3,.009,IRON_) for q in (-.1,.21)]
        c=(0,0,arm); rope((0,.19,arm),(0,.1,arm),.003,mat='bronze',tint=(.8,.75,.65),seg=1)
        lathe('bronze',[(.0,.1),(.012,.1),(.03,.085),(.062,.07),(.078,.052),(.08,.045),(0,.045)][::-1],c,14,(.75,.68,.55),dens=.5); lathe('bronze',[(0,-.115),(.075,-.115),(.08,-.108),(.08,-.095),(.0,-.095)],c,14,(.75,.68,.55),dens=.5)
        for i in range(3): a=i*2.0944+.6; tube('bronze',[(.072*math.cos(a),-.1,arm+.072*math.sin(a)),(.072*math.cos(a),.05,arm+.072*math.sin(a))],.005,(.75,.68,.55),4)
        oillamp(0,-.095,arm,math.pi/2,always=always)

def earth(rect,paths=(),tint=(.92,.84,.74),step=.42,seed=0,dens=.8,worn=(1.12,1.05,.94)):
    """A floor of beaten earth: paler and smoother where people walk, darker and littered along the walls. paths = [(x,z,x,z)...]."""
    x0,z0,x1,z1=rect; n,m=max(1,round((x1-x0)/step)),max(1,round((z1-z0)/step)); ch=lib.k.chart(Z,x1-x0,z1-z0,dens); su,sv=SCALE['dirt']
    def d(x,z): return min([9]+[(lambda t:math.hypot(x-a-(c-a)*t,z-b-(e-b)*t))(clamp(((x-a)*(c-a)+(z-b)*(e-b))/((c-a)**2+(e-b)**2 or 1))) for a,b,c,e in paths])
    def T(x,z): w=1-ease(.15,.75,d(x,z)+.25*(noise(x,z,.4,seed)-.5)); e=min(x-x0,x1-x,z-z0,z1-z); return mul(mix(mul(tint,.8+.34*fbm(x,z,.8,seed+2)),worn,w*.75),1-.38*(1-clamp(e/.35)))
    P=lambda i,j:(x0+(x1-x0)*i/n,(.006*(noise(i,j,1,seed+4)) if 0<i<n and 0<j<m else 0)-.004,z0+(z1-z0)*j/m)
    for i in range(n):
        for j in range(m): q=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]; poly('dirt',q,[(p[0]/su,p[2]/sv) for p in q],[(ch,p[0]-x0,p[2]-z0) for p in q],[T(p[0],p[2]) for p in q],E2)
def soot(t,axis_at,y0=.9,w=.55,dark=.86):
    """Black from a fire below: axis_at = where the fire is along the wall."""
    def f(a,y):
        q=clamp((y-y0)/1.9); s=(a-axis_at)/(w*(.75+.9*q)); g=dark*math.exp(-s*s)*ease(y0-.25,y0+.35,y)*(1-.25*q); g=clamp(g*(.8+.45*fbm(a,y,.5,71))); c=t(a,y); return tuple(v*(1-g*e) for v,e in zip(c,(.94,.97,1.02)))
    return f
def matting(w,d,tint=(.95,.8,.52),rot=0): # a plaited rush mat, a corner turned by feet
    n,m=7,6; ch=lib.k.chart(Z,w,d,.8); r=random.Random(int(w*100+d*77)); f=lambda i,j:(-w/2+w*i/n+(r.uniform(-.008,.008)),.006+.004*r.random()+(.03 if (i,j)==(n,0) else .008 if (i,j) in ((n-1,0),(n,1)) else 0),-d/2+d*j/m); P={(i,j):f(i,j) for i in range(n+1) for j in range(m+1)}
    for i in range(n):
        for j in range(m): q=[P[i,j],P[i+1,j],P[i+1,j+1],P[i,j+1]]; poly('sacking',q,[(p[0]*.9,p[2]*1.3) for p in q],[(ch,p[0]+w/2,p[2]+d/2) for p in q],[mul(tint,.8+.35*noise(p[0],p[2],.2,5)) for p in q],E2)
    for e in (-1,1): tube('straw',[P[i,0 if e<0 else m] for i in range(n+1)],.007,mul(tint,1.05),4,.3); tube('straw',[P[0 if e<0 else n,j] for j in range(m+1)],.007,mul(tint,1.05),4,.3)
def doll(x,y,z,rot=0.): # rags tied into a child
    with here(x,z,rot,y):
        lathe('linen',[(0,-.07),(.034,-.068),(.03,-.02),(.02,.02),(.012,.035),(.02,.05),(.021,.066),(.012,.08),(0,.083)],(0,0,0),12,(.95,.82,.62),lambda t,i:1+.08*math.sin(4*t+i),axis=lambda p:(p[0],.022+p[2]*.8,p[1]),dens=.6); tube('linen',[(-.06,.02,-.0),(-.02,.026,.02),(.02,.026,.02),(.062,.018,.006)],[.007,.009,.009,.007],(.95,.82,.62),6); tube('wool',[(-.021,.022,.03),(0,.042,.03),(.021,.022,.03)],.004,(.5,.14,.1),4); [tube('wool',[(e*.004,.04,.077),(e*.02,.03,.066),(e*.024,.015,.03)],.005,(.35,.2,.12),4) for e in (-1,1)]
