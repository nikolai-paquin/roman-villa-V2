"""The north side of the farmyard: the overseer's room, five workers' rooms, the clothes store, the farm kitchen and the porch in front of them."""
from gear import *
from carts import picking_basket
MUDC=(.6,.47,.34); BM=(.6,.48,.38); POST=(.78,.68,.57)
ROOMS_=['overseer']+[f'cell{i}' for i in range(1,7)]+['farmkitchen','porch']
for r in ROOMS_: finish_room(r,[],floor=None,ceil=None,frame='wood',jamb=('limewash',(.88,.81,.69)))
rnd.seed(77)
def ceiling(room,along='x',step=.78,top=None,tint=BM,n=None,seed=0):
    x0,z0,x1,z1=edges(room); t=top or rooms[room]['ceil']
    if along=='x': boards(x0,x1,z0,z1,n or round((z1-z0)/.26),lambda a,b,q:(a,t-q,b),.02,.007,tint,'wood_boards',dens=.55,skip=('-y','+x','-x')); beams_((x0,z0,x1,z1),t-.19,'z',step,.12,.16,mul(tint,.9),round_=True)
    else: boards(z0,z1,x0,x1,n or round((x1-x0)/.26),lambda a,b,q:(b,t-q,a),.02,.007,tint,'wood_boards',dens=.55,skip=('-y','+x','-x')); beams_((x0,z0,x1,z1),t-.19,'x',step,.12,.16,mul(tint,.9),round_=True)
def on_peg(x,dy=.02,z=.055): return moved(x,dy,z)
SM=lambda a,y:.5

# ================================================================ five rooms with two beds each
BASE=((1,.95,.86),(.96,.9,.79),(1,.94,.82),(.97,.93,.85),(.95,.88,.76))
BARE=({'W':[(37.35,.5,.35,.4)],'N':[(38.2,2.2,.3,.25)]},{'E':[(34.8,1.9,.35,.3)],'S':[(39.6,.4,.3,.35)]},{'N':[(45.0,1.9,.45,.3)],'W':[(37.4,2.1,.3,.35)]},{'W':[(36.6,.35,.5,.3)],'E':[(35.1,2.3,.3,.25)]},{'E':[(37.4,1.3,.3,.5)],'N':[(52.3,2.3,.35,.25)]})
for i in range(5):
    x0=35+4.15*i; room_skin(f'cell{i+1}',limes(BASE[i],MUDC,.28,110+i*7,2.9,0,.35,.42),BARE[i],size=SM,seed=100+5*i,lamps={'E':[(35.75,1.6)]},root=.9,least=.2,wavy=.005); ceiling(f'cell{i+1}','x' if i%2 else 'z',.8)
    earth(edges(f'cell{i+1}'),[(x0+1.8,37.95,x0+1.6,36.1),(x0+1.6,36.1,x0+2.4,35.2),(x0+1.7,36.6,x0+2.9,36.6)],seed=20+i); bracket(x0+3.685,1.54,35.75,'-x',always=False)
    plank((x0+1.302,-.02,37.94),(x0+2.298,.016,38.41),(.62,.5,.4),0,'oldwood',.008)
stripe=lambda c,*S:(lambda q,u:next((t for a,b,t in S if a<q<b),None))
gaul=lambda q,u:(lambda a,b:(.6,.56,.44) if a%3==0 and b%3==0 else (.4,.42,.38) if a%3==0 or b%3==0 else (.17,.27,.33) if (a//3+b//3)%2 else (.4,.16,.1))(int(q*18),int(u*16))
COTS=[(((.28,.36,.38),gaul,'made',None),((.78,.7,.56),stripe(0,(.7,.74,(.5,.13,.1)),(.8,.9,(.5,.13,.1)),(.93,.97,(.5,.13,.1))),'made',None)),
 (((.4,.29,.2),stripe(0,(.86,.93,(.66,.52,.34))),'thrown',(.3,.32,.3)),((.5,.42,.33),None,'rolled',None)),
 (((.55,.29,.14),stripe(0,(.1,.2,(.75,.62,.36)),(.45,.5,(.75,.62,.36)),(.7,.8,(.75,.62,.36)),(.9,.95,(.35,.12,.1))),'thrown',None),((.33,.22,.3),stripe(0,(.84,.9,(.7,.55,.3))),'made',(.5,.36,.22))),
 (((.46,.45,.42),None,'thrown',(.36,.24,.17)),((.17,.22,.32),stripe(0,(.05,.1,(.62,.56,.44)),(.88,.93,(.62,.56,.44))),'made',None)),
 (((.38,.42,.28),stripe(0,(.8,.85,(.66,.6,.4))),'made',(.55,.45,.3)),((.62,.5,.34),stripe(0,(.3,.36,(.3,.36,.34)),(.6,.66,(.3,.36,.34)),(.9,.96,(.3,.36,.34))),'thrown',None))]
B=[c for p in COTS for c in p]
for j,p in list(enumerate(props('pallet')))[2:]:
    w,h,d=p['size']
    wool,pat,state,patch=B[j-2]
    with here(p['at'][0],p['at'][2],p.get('rotY') or 0): cot(w,h,d,wool,-1,pat,state,seed=j,patch=patch,pil=vary((1,.93,.8),.12))
def farmchest(w,h,d,tint): # nailed boards, a lid that no longer shuts flat
    boards(-w/2,w/2,.05,h-.05,2,lambda a,b,t:(a,b,d/2-.022+t),.022,.004,tint,'wood_boards',nails=(.05,w-.05)); boards(-w/2,w/2,.05,h-.05,2,lambda a,b,t:(a,b,-d/2+.022-t),.022,.004,tint,'wood_boards')
    for s in (-1,1): boards(-d/2+.02,d/2-.02,.05,h-.05,2,lambda a,b,t,s=s:(s*(w/2-.022+t),b,a),.022,.004,tint,'wood_boards'); [timber((s*(w/2-.03),0,e*(d/2-.03)),(s*(w/2-.03),h-.05,e*(d/2-.03)),.055,.055,vary(tint,.1),'wood_beam',.008,up=E3,segs=1) for e in (-1,1)]
    boards(-w/2-.02,w/2+.02,-d/2-.02,d/2+.025,2,lambda a,b,t:(a,h-.032+t,b),.03,.004,vary(tint,.1),'wood_boards',nails=(.1,w-.1)); [box('bronze',(s*w*.28-.018,h-.12,d/2),(s*w*.28+.018,h-.02,d/2+.006),.001,(.4,.36,.34),1,dens=.4) for s in (-1,1)]; tube('sacking',[(-.03,h-.09,d/2+.004),(0,h-.12,d/2+.02),(.03,h-.09,d/2+.004)],.005,(.7,.55,.4),5)
CH=[p for p in props('chest')]
for j,p in enumerate(CH):
    w,h,d=p['size']
    with here(p['at'][0],p['at'][2],p.get('rotY') or 0): farmchest(w,h,d,vary((.68,.52,.39),.2))
X=lambda i:35+4.15*(i-1)
def chest_top(i): return here(X(i)+3.46,36.6,-math.pi/2,.45)   # x along the chest, z towards the room
# ---- one: Litugena, who picks, from beyond the mountains; and the girl who sews
x0=X(1)
with hook(35,34.95,'+x',1.05): # the way home, scratched over her bed: mountains, rivers, an arrow
    scratch([(-.42,.02),(-.33,.13),(-.28,.07),(-.2,.19),(-.12,.05),(-.05,.15),(.04,.02),(.12,.1),(.2,.0)],.005); scratch(curve(lambda t:(-.4+t*.62,.3+.022*math.sin(t*16)),0,1,22),.004); scratch(curve(lambda t:(-.36+t*.6,.42+.026*math.sin(t*13+1)),0,1,22),.004); scratch([(.32,.0),(.33,.5)],.005); scratch([(.28,.43),(.33,.51),(.375,.42)],.005)
with hook(35,37.05,'+x',1.66):
    P_=pegrail(.95,4); 
    with on_peg(P_[0]): hung(0.41,1.05,(.36,.36,.33),'wool',5,seed=11,hem=(.55,.5,.4))
    with on_peg(P_[1],-.01,.09): tube('leather',[(0,.01,-.01),(.004,-.07,.0),(0,-.1,.0)],.004,(.6,.4,.28),4)
    with on_peg(P_[1],-.35,.05): vineknife(.95)
    with on_peg(P_[2]): hung(0.31,.8,(.42,.22,.36),'linen',4,seed=12,hem=(.3,.1,.2))
    with on_peg(P_[3],.0,.05): herbs(.3,(.5,.5,.36),12,(.58,.45,.62))
with hook(x0+2.9,34,'+z',1.5): herbs(.24,(.6,.55,.3),8,(.9,.7,.25))
clogs(x0+1.12,35.35,math.pi/2+.2); sandals(x0+2.2,35.08,.15,(.95,.72,.5))
doll(x0+3.28,.61,34.45,1.4)
with chest_top(1): comb(-.2,.0,.05,.3); spindle(.1,0,.08,.5); pot('flask',.28,0,-.08,.9,(1,.8,.62)); pot('dish',-.02,0,-.1,.6,(1,.7,.55))
with hook(x0+3.7,37.45,'-x',0):
    with moved(0,0,.14):
        with lean(.13): distaff(1.05)
with at(x0+.5,37.45): matting(.75,.6)
with at(x0+.48,37.45,.4): picking_basket(False,seed=3)
# ---- two: Ampliatus the carter, with his two oxen in wood
x0=X(2)
with chest_top(2): toy_ox(-.17,0,.03,.35,1.25,(.86,.62,.42)); toy_ox(.1,0,.07,-.2,1.35,(.55,.38,.27)); lathe('bronze',[(.012,.075),(.03,.07),(.036,.045),(.045,.004),(.042,.0),(.03,.04),(0,.06)],(.29,0,-.06),14,(.85,.75,.55),lambda t,i:1+.12*abs(math.cos(t)),dens=.5); pot('cup',.02,0,-.12,1.1)
with hook(39.15,37.05,'+x',1.68):
    P_=pegrail(.95,4)
    with on_peg(P_[0]): hung(0.50,1.25,(.4,.28,.18),'wool',6,seed=21)
    with on_peg(P_[1],-.03,.07):
        with lean(-1.25): cap(0,0,0,(.52,.42,.32))
    coil(P_[2],-.17,.05,.16,axis=lambda p:(p[0],-.17+(p[2]-.05),.05+(p[1]+.17)*1.),tint=(.72,.55,.4),mat='leather',turns=3,n=18,t=.007)
    with on_peg(P_[3]): hung(0.31,.82,(.8,.72,.58),'linen',4,seed=22,hem=(.6,.5,.38))
with hook(39.15,34.95,'+x',1.0): tally(37,-.42,.42,.05,.015,20); scratch([(-.36,.0),(-.3,.06),(-.12,.065),(-.06,.1),(-.02,.07),(-.04,.03),(-.1,.02),(-.11,-.06)],.004); scratch([(-.3,.055),(-.3,-.06)],.004); scratch([(-.05,.1),(-.07,.135)],.0035); scratch([(-.03,.09),(.0,.125)],.0035) # trips counted, and a beast
with hook(x0+.32,37.95,'-z',0):
    with moved(0,0,.17):
        with lean(.11): haft(0,1.75,.012,(.8,.62,.44)); tube('bronze',[(0,1.74,0),(0,1.79,0)],[.008,.002],STEEL,5)
sandals(x0+1.15,34.9,math.pi/2-.25,(.7,.48,.34)); clogs(x0+1.2,36.2,1.1)
with at(x0+.55,37.4,.3): matting(.7,.55)
# ---- three: Felix and Dama, the treaders
x0=X(3)
with chest_top(3): die(-.05,0,.08,.3); die(.0,0,.11,1.); pot('cup',-.28,0,.06,1.1); pot('cup',.2,0,.1,1.1); lathe('terracotta',[(0,0),(.045,0),(.062,.03),(.058,.065),(.03,.09),(.008,.098),(0,.1)],(.28,0,-.07),16,CLAY,dens=.7); box('stucco',(.262,.0935,-.073),(.298,.101,-.067),.0005,(.08,.05,.04),0,dens=.2); [lathe('bronze',[(0,.002*i),(.011,.002*i),(.011,.002*i+.0022),(0,.002*i+.0022)],(.17+.012*j,0,-.05-.008*i),10,(.9,.6,.4),dens=.2) for i,j in ((0,0),(1,.4),(0,2))]
with hook(43.3,37.2,'+x',1.72):
    P_=pegrail(1.05,4)
    with on_peg(P_[0],.0,.05): drum(.17)
    with on_peg(P_[1],-.03,.05): panpipe()
    with on_peg(P_[2]): hung(0.37,.9,(.66,.52,.34),'linen',4,seed=31,hem=(.36,.1,.2))
    with on_peg(P_[3]): hung(0.44,1.1,(.3,.27,.3),'wool',5,seed=32)
with hook(x0+3.2,34,'+z',1.12): # the owl, and thirty-one baskets
    scratch(ring(0,.2,.1,16,1.35)); scratch(ring(-.038,.26,.026,10)); scratch(ring(.038,.26,.026,10)); scratch([(-.07,.31),(-.09,.37),(-.03,.335),(.03,.335),(.09,.37),(.07,.31)]); scratch([(-.01,.235),(0,.205),(.01,.235)]); [scratch([(-.05+.033*i,.12+.0*i),(-.035+.033*i,.105),(-.02+.033*i,.12)],.003) for i in range(4)]; tally(31,-1.25,.2,.05,.0155,20)
pot('jug',x0+1.05,0,34.3,1.0,(1.,.72,.55)); clogs(x0+1.16,35.6,1.8,1.04); clogs(x0+2.5,35.12,.1,.98,(.6,.45,.34))
with at(x0+.5,37.42,.2): matting(.72,.58,(.9,.72,.44))
# ---- four: Stichus, who is strong, and Pamphilus, who kept the books
x0=X(4)
with chest_top(4): tablet(-.2,0,.03,.15,True); pot('flask',.18,0,-.1,1.05,(.8,.85,.82)); lathe('terracotta',[(0,.004),(.026,0),(.03,.02),(.024,.036),(.013,.037),(.013,.03),(0,.028)],(.09,0,.06),14,(.35,.3,.28),dens=.5); tube('straw',[(.08,.035,.06),(.15,.075,.1)],[.0032,.004],(1.,.8,.5),5); scroll(.27,0,.05,.2,.017,1.45)
with hook(47.45,37.15,'+x',1.7):
    P_=pegrail(1.,4)
    with on_peg(P_[0]): hung(0.53,1.2,(.33,.33,.34),'wool',6,seed=41)
    with on_peg(P_[1]): hung(0.09,.62,(1,.95,.85),'linen',3,(8,9),seed=42)
    with on_peg(P_[2]): hung(0.34,.88,(.86,.78,.64),'linen',4,seed=43,hem=(.34,.1,.17))
    with on_peg(P_[3]): hung(0.37,1.02,(.2,.24,.33),'wool',4,seed=44)
with hook(x0+3.45,37.95,'-z',0):
    with moved(0,0,.13):
        with lean(.13): staff(1.05,False,(.75,.5,.34)); tube('wood_fine',[(0,1.03,0),(.03,1.075,0),(.08,1.085,0),(.115,1.06,0)],[.014,.015,.014,.012],(.75,.5,.34),7)
with hook(47.45,34.9,'+x',1.1): scratch([(-.3,.1),(-.18,.2),(.14,.2),(.24,.1),(-.3,.1)],.004); scratch([(-.02,.2),(-.02,.42),(.16,.23),(-.02,.23)],.004); scratch(curve(lambda t:(-.42+.8*t,.07+.012*math.sin(t*22)),0,1,24),.0035) # a ship
sandals(x0+1.2,35.2,1.4,(.62,.42,.3)); clogs(x0+1.15,36.15,2.2,1.12); pot('bowl',x0+1.02,0,34.28,1.1,(.9,.7,.55))
with at(x0+.52,37.45,-.1): matting(.75,.6,(.98,.84,.56))
# ---- five: the basket maker and his boy
x0=X(5)
with chest_top(5):
    loft('wood_fine',[(-.3,.022,.03),(-.24,.016,.03),(-.14,.013,.03),(-.05,.016,.03),(-.01,.028,.03)],[.012,.046,.056,.042,.01],[.02,.03,.03,.03,.02],(.8,.58,.4),.006,rough=.001); tube('wood_fine',[(-.15,.02,.03),(-.15,.14,.03)],.003,(.7,.5,.35),5); [poly('linen',[(-.15,.04,.03),(-.15,.13,.03),(-.07,.05,.045)],[(0,0),(0,.2),(.2,0)],[(tiny(),0,0)]*3,(.85,.72,.52),(0,0,s)) for s in (1,-1)]; lathe('stucco',[(0,-.02),(.014,-.014),(.02,0),(.014,.014),(0,.02)],(.12,.02,.1),12,(.7,.5,.36),dens=.3); pot('jug',.27,0,-.02,.85,(.85,.62,.48))
    tube('sacking',[(.27+.075*math.cos(a),.09+.012*math.sin(3*a),-.02+.075*math.sin(a)) for a in [i*.5236 for i in range(12)]],.0035,(.7,.55,.4),4,closed=True)
with at(x0+.5,37.4): # a basket on the last
    lathe('sacking',[(0,.004),(.13,0),(.15,.06),(.165,.13)],(0,0,0),20,(.7,.52,.36),lambda t,i:1+.015*math.cos(10*t+i*3.14),dens=.8); lathe('sacking',[(.16,.13),(.144,.06),(.12,.012),(0,.012)],(0,0,0),20,(.4,.3,.2),dens=.6); [tube('straw',[(.16*math.cos(a),.1,.16*math.sin(a)),(.19*math.cos(a),.25,.19*math.sin(a)),(.24*math.cos(a+.05),.36+.05*math.sin(a*3),.24*math.sin(a+.05))],[.005,.004,.002],(.8,.62,.42),5) for a in [i*.3927 for i in range(16)]]; tube('straw',[(.17*math.cos(a),.14+.005*math.sin(8*a),.17*math.sin(a)) for a in [i*.2618 for i in range(24)]],.006,(.85,.66,.45),5,closed=True)
with hook(51.6,37.85,'+x',0):
    with moved(0,0,.12):
        with lean(.1): [tube('straw',[(a,0,b),(a*.7,.5,b*.7),(a*1.5+rnd.uniform(-.02,.02),1.45+rnd.uniform(-.2,.1),b*1.5)],[.0045,.004,.0015],vary((.75,.55,.38),.25),4,.3) for a,b in [(rnd.uniform(-.05,.05),rnd.uniform(-.04,.04)) for _ in range(20)]]; tube('sacking',[(.05*math.cos(t),.55,.045*math.sin(t)) for t in [i*.785 for i in range(8)]],.006,(.8,.65,.45),4,closed=True)
with hook(51.6,36.9,'+x',1.66):
    P_=pegrail(.95,4)
    with on_peg(P_[0]): hung(0.44,1.1,(.36,.4,.28),'wool',5,seed=51)
    with on_peg(P_[1]): hung(0.27,.62,(.85,.76,.6),'linen',4,seed=52)
    with on_peg(P_[2],-.02,.05): herbs(.26,(.45,.5,.3),9)
    with on_peg(P_[3]): hung(0.22,.55,(.55,.3,.2),'wool',3,(10,8),seed=53)
with hook(x0+2.75,34,'+z',.95): # drawn lying in bed: a man, a boy, a dog, a cart
    man=lambda x,h:(scratch(ring(x,.1+h,.022*h/.2,9),.0035),scratch([(x,.1+h-.02),(x,.1+h*.42)],.0035),scratch([(x-.045*h/.2,.08),(x,.1+h*.42),(x+.045*h/.2,.08)],.0035),scratch([(x-.06*h/.2,.1+h*.55),(x,.1+h*.75),(x+.06*h/.2,.1+h*.6)],.0035)); man(-.5,.24); man(-.34,.15); scratch([(-.2,.09),(-.19,.16),(-.06,.165),(-.05,.09)],.0035); scratch([(-.06,.165),(-.03,.21),(.015,.19)],.0035); scratch([(-.19,.16),(-.24,.21)],.0035); scratch(ring(.25,.14,.055,12),.0035); scratch(ring(.25,.14,.012,6),.003); scratch([(.12,.2),(.42,.2),(.42,.28)],.004); scratch([(.42,.2),(.6,.17)],.004)
clogs(x0+1.15,35.3,1.5); clogs(x0+2.35,35.1,.2,.72,(.85,.65,.46)); blades([(x0+rnd.uniform(.2,1.),.01,37.4+rnd.uniform(-.35,.4)) for _ in range(26)],(.05,.16),.004,((.8,.6,.4),(.65,.48,.32)))

# ================================================================ six: blankets, tunics, sacks; and what the old master left in the wall
x0=X(6); room_skin('cell6',limes((.95,.88,.76),MUDC,.3,160,2.9,0,.35,.45),{'E':[(35.2,.6,.4,.45)],'W':[(37.5,1.7,.3,.4)]},size=SM,seed=130,lamps={'E':[(35.3,1.6)]},root=.9,least=.2,wavy=.005); ceiling('cell6','x',.8); earth(edges('cell6'),[(x0+1.8,37.95,x0+1.8,35.2),(x0+1.8,35.2,x0+3,35.0)],seed=26); bracket(x0+3.685,1.54,35.3,'-x',always=False); plank((x0+1.302,-.02,37.94),(x0+2.298,.016,38.41),(.62,.5,.4),0,'oldwood',.008)
WOOLS=((.42,.3,.2),(.5,.45,.38),(.33,.38,.4),(.62,.52,.38),(.4,.18,.13),(.7,.64,.52)); LINENS=((.95,.88,.74),(.85,.76,.6),(.75,.68,.55))
for w,h,d,p in [(*q['size'],q) for q in props('shelf')][:1]:
    with here(p['at'][0],p['at'][2]):
        Y=shelf(w,h,d,4,tint=(.62,.48,.36),back=False); timber((0,0,d/2-.04),(0,h,d/2-.04),.05,.05,(.6,.46,.35),'wood_beam',.008,up=E3,segs=2)
        for l,y in enumerate(Y):
            x=-w/2+.28
            while x<w/2-.25:
                if abs(x)<.2: x=.22; continue
                if l==0: sack(.34,.36,x,y,0,vary((.95,.86,.7),.12)) if rnd.random()<.6 else basket(.17,.24,x,y,0,(.8,.62,.42)); x+=.42
                elif l==len(Y)-1:
                    with here(x,0,rnd.uniform(-.1,.1),y): folded(.44,.34,rnd.randint(1,3),0,WOOLS,('wool',),.06) if rnd.random()<.6 else pot('jar',0,0,0,.6,CLAY)
                    x+=.52
                else:
                    with here(x,.0,rnd.uniform(-.06,.06),y): folded(.42,.33,rnd.randint(3,5),0,WOOLS if (l+int(x*2))%2 else LINENS,('wool',) if (l+int(x*2))%2 else ('linen',),.062)
                    x+=.5
for w,h,d,p in [(*q['size'],q) for q in props('baskets')][:1]:
    with here(p['at'][0],p['at'][2]):
        for x,z,n in ((-.18,-.36,3),(.17,-.02,2),(-.17,.36,3)):
            for i in range(n):
                with here(x+rnd.uniform(-.015,.015),z,i*1.1+x,i*.17): picking_basket(False,seed=i+int(x*10),inside=i>0,over=i<n-1)
with here(59.2,36.6,-math.pi/2,.5): # on the chest, in front of the ring
    sack(.36,.44,.2,0,-.02,(.95,.85,.68)); 
    with here(-.2,-.02,.1): folded(.4,.32,3,0,WOOLS,('wool',),.07)
with hook(59.45,36.98,'-x',1.0,.014): wallring()
with hook(59.45,37.28,'-x',0):
    with moved(0,0,.2):
        with lean(.13,.05): woodrake(1.55)
with hook(59.45,37.55,'-x',0):
    with moved(0,0,.2):
        with lean(.14,-.03): broom(1.3)
with hook(55.75,37.45,'+x',1.68):
    P_=pegrail(.7,3)
    for j,(c,m) in enumerate((((.88,.8,.66),'linen'),((.8,.72,.58),'linen'),((.45,.34,.24),'wool'))):
        with on_peg(P_[j]): hung(.46,.95,c,m,4,seed=61+j)
with at(58.35,36.0,.3): matting(1.1,.8)

# ================================================================ the overseer's room: Davus, and Chreste who has the keys
R_=(.47,.17,.11); room_skin('overseer',limes((1,.95,.85),(.62,.48,.36),.2,171,2.9,0,.2,.25,dado=R_,h=1.1,line=(.18,.11,.09)),{'W':[(35.6,2.3,.3,.25)],'S':[(34.0,.35,.35,.3)]},size=SM,seed=140,lamps={'E':[(35.6,1.62)],'W':[(39.55,.8)]},root=.9,least=.2,wavy=.004,at_y=(1.1,1.18)); ceiling('overseer','z',.8,tint=(.66,.53,.42))
flat('cocciopesto',(30.5,0,40),E1,(0,0,-1),4.05,6,(0,0),(.95,.82,.74)); bracket(34.535,1.56,35.6,'-x',always=False); plank((34.54,-.02,38.802),(35.01,.016,39.798),(.62,.5,.4),2,'oldwood',.008)
for j,(wool,pat,state) in enumerate((((.44,.15,.1),stripe(0,(.08,.12,(.8,.65,.36)),(.16,.19,(.8,.65,.36)),(.8,.84,(.8,.65,.36)),(.88,.91,(.8,.65,.36))),'made'),((.27,.37,.33),stripe(0,(.1,.16,(.74,.66,.5)),(.84,.92,(.74,.66,.5))),'made'))):
    p=props('pallet')[j]; w,h,d=p['size']
    with here(p['at'][0],p['at'][2],p.get('rotY') or 0): cot(w,h,d,wool,-1,pat,state,seed=60+j,pil=((.95,.85,.68),(1.05,1.,.9))[j],wood=(.6,.43,.31))
for w,h,d,p in [(*q['size'],q) for q in props('table')][:1]:
    with here(p['at'][0],p['at'][2],p.get('rotY') or 0):
        trestle(w,h,d,(.66,.5,.37)); tablet(-.2,h,.1,.1,True); tablet(-.42,h,-.1,.4); tablet(-.43,h+.018,-.1,.1); oillamp(.42,h,-.05,2.6,always=False); pot('jug',.5,h,-.2,.9); pot('cup',.3,h,.17,1.1); lathe('terracotta',[(0,.004),(.028,0),(.032,.022),(.026,.04),(.014,.041),(.014,.032),(0,.03)],(.1,h,-.1),14,(.35,.3,.28),dens=.5); tube('straw',[(.09,h+.04,-.1),(.17,h+.085,-.05)],[.0032,.004],(1.,.8,.5),5)
        for i in range(13): lathe('stucco',[(0,0),(.008,.002),(.009,.005),(0,.008)],(.12+.024*(i%5)+rnd.uniform(-.003,.003),h,.09+.03*(i//5)),7,rnd.choice(((.9,.86,.78),(.25,.22,.2))),dens=.2) # pebbles to count with
with here(34.28,36.6,-math.pi/2,.55): # the measure for the grain, and cloth to be patched
    lathe('wood_fine',[(0,.004),(.135,0),(.14,.01),(.14,.19),(.13,.195),(.127,.19),(.127,.02),(0,.02)],(.24,0,-.02),26,(.72,.54,.4),dens=.7); [lathe('bronze',[(.1405,y),(.143,y+.002),(.143,y+.016),(.1405,y+.018)],(.24,0,-.02),26,(.5,.47,.45),dens=.3) for y in (.012,.165)]; basket(.16,.15,-.2,0,.0,(.85,.65,.45)); lump('linen',-.22,.1,.02,.11,(.85,.76,.6),.1,9,.2); lump('wool',-.13,.11,-.04,.07,(.5,.3,.2),.07,8,.2)
with hook(34.55,38.25,'-x',1.6): # her keys by the door
    P_=pegrail(.5,3)
    for j,L in ((0,.13),(0,.1),(2,.16)): x=P_[j]+rnd.uniform(-.015,.015); tube('bronze',[(x+.014*math.cos(t),-.005+.014*math.sin(t),.06) for t in [i*.785 for i in range(8)]],.003,(.6,.55,.5),4,closed=True); tube('bronze',[(x,-.02,.06),(x+.004,-L,.058)],.0045,(.5,.47,.44),5); box('bronze',(x+.002,-L,.055),(x+.03,-L+.022,.061),.001,(.5,.47,.44),0,dens=.3); [box('bronze',(x+.012+.009*q,-L-.012,.055),(x+.017+.009*q,-L+.002,.061),0,(.5,.47,.44),1,dens=.3) for q in (0,1)]
    with on_peg(P_[1]): hung(.14,.5,(.9,.8,.6),'linen',3,(8,8),seed=71)
with hook(30.5,38.25,'+x',1.75): # the steelyard
    pegrail(.2,1); tube('bronze',[(0,.0,.09),(0,-.09,.09)],.003,(1,.9,.7),4); tube('bronze',[(-.09,-.095,.09),(.0,-.09,.09),(.34,-.078,.09)],[.008,.007,.004],(1.,.88,.65),6); [tube('bronze',[(-.085,-.1,.09),(-.085+.09*math.cos(a),-.34,.11+.08*math.sin(a))],.0018,(1,.9,.7),3) for a in (0,2.1,4.2)]; lathe('bronze',[(0,-.365),(.06,-.36),(.095,-.342),(.1,-.338),(.06,-.352),(0,-.357)],(-.085,0,.11),20,(1.,.88,.65),dens=.6); tube('sacking',[(.2,-.08,.09),(.2,-.13,.09)],.003,(.7,.6,.45),4); lathe('stucco',[(0,-.185),(.018,-.18),(.023,-.155),(.01,-.132),(0,-.13)],(.2,0,.09),10,(.4,.38,.36),dens=.3)
with hook(32.3,40,'-z',1.7):
    P_=pegrail(1.5,5)
    with on_peg(P_[0]): hung(.75,1.3,(.42,.17,.11),'wool',6,seed=72,hem=(.72,.58,.34))
    with on_peg(P_[2]): hung(.55,1.2,(.62,.62,.5),'wool',5,seed=73,hem=(.35,.4,.3))
    with on_peg(P_[3]): hung(.4,.85,(.95,.88,.74),'linen',4,seed=74)
    with on_peg(P_[4],-.02,.06): lathe('straw',[(0,.05),(.07,.045),(.085,-.0),(.19,-.03),(.2,-.034),(.19,-.036),(.08,-.012),(0,-.01)],(0,0,0),20,(1.15,1.,.7),axis=lambda p:(p[0],-.16+p[2],.02+p[1]),dens=.5)
with hook(30.5,35.0,'+x',1.45): # a small shelf for the goddess of the house, with a garland
    box('wood_fine',(-.2,-.025,0),(.2,0,.15),.005,(.6,.42,.3),0); [slab('wood_fine',[(0,-.025),(.12,-.025),(.02,-.12),(0,-.12)],(e*.14,0,0),E3,E2,.02,(.55,.38,.28),.003) for e in (-1,1)]; goddess(0,0,.07,-math.pi/2,1.15); pot('dish',-.12,0,.08,.4,CLAY); pot('cup',.12,0,.08,.8,CLAY); ch=tiny()
    for i in range(20): t=(i+.5)/20; a=rnd.uniform(0,6.28); leaf((-.2+.4*t,-.02-.12*4*t*(1-t),.155),N((math.cos(a),math.sin(a)-.4,.25)),N((-math.sin(a),math.cos(a),.1)),.045,vary((.12,.19,.06),.3),(ch,.02,.02),mat='stucco')
with at(32.4,35.35,0): matting(1.2,.55,(.95,.78,.5))
with at(31.75,37.0,math.pi/2): matting(1.2,.55,(.98,.82,.55))
sandals(31.75,37.3,1.4,(.8,.55,.36)); sandals(32.8,35.35,.1,(.55,.38,.28))

# ================================================================ the farm kitchen
KX=60.65; kt=limes((.88,.8,.67),(.5,.4,.3),.35,181,2.9,0,.55,.5); x0,z0,x1,z1=edges('farmkitchen')
room_skin('farmkitchen',kt,{'E':[(36.2,2.2,.35,.3)]},size=SM,seed=150,lamps={'E':[(35.45,1.62)]},sides='SE',root=.9,least=.2,wavy=.006)
skin('x',34,1,x0,x1,-.02,2.9,soot(kt,KX,.95,.75),holes_in([(62.9,2.3,.3,.25)],155),size=lambda a,y:.25 if y>.8 and a<62 else .5,seed=150,root=.9,least=.2,wavy=.006); skin('z',59.9,1,z0,z1,-.02,2.9,soot(kt,34.45,.95,.55,.8),None,size=lambda a,y:.25 if y>.8 and a<35.7 else .5,seed=152,root=.9,least=.2,wavy=.006)
ceiling('farmkitchen','z',.75,tint=(.3,.25,.21)); earth((x0,z0,x1,z1),[(61.6,37.95,61.6,35.6),(61.2,35.5,62.8,35.0),(60.7,36.6,62.6,36.6)],(.8,.72,.62),seed=31); bracket(63.485,1.56,35.45,'-x',always=False); plank((61.002,-.02,37.94),(62.198,.016,38.41),(.55,.44,.35),0,'oldwood',.008)
ST=(.66,.59,.49)
for w,h,d,p in each('hearth'):
    aw=.27; ah=.46 # rubble in clay, an arch underneath for the wood
    def blk(a,b,y0,y1,z0_=-d/2,z1_=d/2): stonebox((a+.004,y0+.004,z0_),(b-.004,y1-.004,z1_),mul(vary(ST,.14),.85),.022,('-z',),.007,dens=.9)
    for y0,y1,j in ((-.02,.2,0),(.2,.4,1),(.4,.56,0)):
        for lo,hi in ((-w/2,-aw),(aw,w/2)): m=(lo+hi)/2+(.07 if j else -.06); blk(lo,m,y0,y1); blk(m,hi,y0,y1)
    m=7
    for i in range(m): # voussoirs of tile
        a0,a1=math.pi*i/m,math.pi*(i+1)/m; q=lambda a,r:(r*math.cos(a),.42+r*.62*math.sin(a)); O=[q(a0+.02,aw-.0),q(a0+.02,aw+.13),q(a1-.02,aw+.13),q(a1-.02,aw)]; slab('terracotta',O,(0,0,d/2-.14),E1,E2,.15,vary((.95,.72,.56),.15),.006)
    for lo,hi in ((-w/2,-w/4),(-w/4,0),(0,w/4),(w/4,w/2)): blk(lo,hi,.56,.72) if abs(lo+hi)/2>.3 else stonebox((lo+.004,.66,-d/2),(hi-.004,.74,d/2-.006),vary(ST,.1),.012,('-z',),.004)
    poly('stucco',[(-aw,0,-d/2+.12),(aw,0,-d/2+.12),(aw,.7,-d/2+.12),(-aw,.7,-d/2+.12)],[(0,0),(.4,0),(.4,.5),(0,.5)],[(tiny(),0,0)]*4,(.05,.04,.035),E3); [poly('stucco',[(e*aw,0,-d/2+.1),(e*aw,0,d/2-.02),(e*aw,.7,d/2-.02),(e*aw,.7,-d/2+.1)],[(0,0),(.6,0),(.6,.4),(0,.4)],[(lib.k.chart(Z,.9,.5,.5),*c) for c in ((0,0),(.9,0),(.9,.5),(0,.5))],(.13,.1,.085),(-e,0,0)) for e in (-1,1)]
    for i in range(9): x,y=-.19+.095*(i%5)+.045*(i//5),.045+.08*(i//5); tube('bark',[(x,y,-d/2+.15),(x+rnd.uniform(-.02,.02),y+.01,d/2-.1+rnd.uniform(-.06,.08))],rnd.uniform(.028,.042),vary((.8,.68,.56),.15),7,.6)
    for i in range(3):
        for j in range(4): box('terracotta',(-w/2+w*j/4+.004,h-.055,-d/2+d*i/3+.004),(-w/2+w*(j+1)/4-.004,h-.012,-d/2+d*(i+1)/3-.004),.006,mul(vary((.9,.68,.54),.15),.42 if 0<j<3 or i==0 else .8),0,('-y',),dens=.9) # tiles on top
    for lo,hi,z in ((-w/2,-.15,d/2-.06),(-.15,.4,d/2-.06),(.4,w/2,d/2-.06)): stonebox((lo+.004,h-.09,z-.07),(hi-.004,h,z+.07),mul(vary(ST,.1),.8),.018,(),.005)
    [blk(a,b,.73,h-.07) for a,b in ((-w/2,-.3),(-.3,.25),(.25,w/2))]
    c=-.07
    with here(c,-.06,0,h-.012): heap('stucco',.34,.3,.055,lambda x,y,z:mix((.3,.28,.26),(.07,.06,.055),clamp(2*noise(x,z,.12,7)-.4)),seed=9,n=(5,20)); [tube('bark',[(.12*math.cos(a),.04,.12*math.sin(a)),(.36*math.cos(a),.035,.3*math.sin(a))],[.022,.028],((.07,.06,.055),(.3,.24,.2))[i%2],6,.5) for i,a in enumerate((.5,2.2,3.3,5.2))]; [lump('stucco',rnd.uniform(-.2,.2),.03,rnd.uniform(-.18,.18),.022,(.05,.045,.045),.03,6,.2) for _ in range(12)]
    with here(c-.12,-.17,.4,h): # iron tripod and the big pot
        IR=(.26,.25,.25); tube('bronze',[(.2*math.cos(t),.2,.2*math.sin(t)) for t in [i*.3927 for i in range(16)]],.011,IR,6,closed=True); [tube('bronze',[(.2*math.cos(a),.2,.2*math.sin(a)),(.23*math.cos(a),.1,.23*math.sin(a)),(.25*math.cos(a),.0,.25*math.sin(a)),(.28*math.cos(a),-.004,.28*math.sin(a))],[.011,.01,.009,.011],IR,6) for a in (.3,2.4,4.5)]
        lathe('bronze',[(0,.1),(.1,.105),(.19,.16),(.245,.27),(.24,.38),(.205,.45),(.2,.475),(.225,.5),(.228,.51),(.212,.51),(.19,.47),(.2,.42)],(0,0,0),28,(.24,.23,.225),lambda t,i:1+.006*math.sin(3*t+i),dens=.9); lathe('mud',[(.205,.425),(.1,.432),(0,.436)],(0,0,0),20,(.95,.74,.4),dens=.7); [tube('bronze',[(e*.218,.44,-.035),(e*.262,.45,-.03),(e*.27,.45,.0),(e*.262,.45,.03),(e*.218,.44,.035)],.008,IR,5) for e in (-1,1)]; tube('wood_fine',[(.03,.4,.02),(.12,.56,.07),(.2,.72,.12)],[.012,.01,.011],(.6,.44,.32),7)
    fire(c-.12,h+.02,-.17,.4,.26,.24,.2); fire(.02,h+.012,.36,.2,.09,.17,.12)
    with here(.02,.36,0,h): # what she stirs: the porridge pot, among its own embers, where the ladle comes down
        lathe('terracotta',[(0,.0),(.09,.002),(.135,.04),(.15,.095),(.143,.15),(.122,.188),(.121,.2),(.136,.214),(.131,.216),(.114,.2),(.116,.185),(.13,.15)],(0,0,0),26,(.42,.32,.27),lambda t,i:1+.005*math.sin(3*t+i),dens=1.2); lathe('mud',[(.128,.155),(.06,.159),(0,.16)],(0,0,0),18,(.95,.8,.5),lambda t,i:1,dens=1.)
        heap('stucco',.23,.17,.03,lambda x,y,z:mix((.3,.28,.26),(.07,.06,.055),clamp(2*noise(x,z,.09,17)-.4)),seed=19,n=(4,18)); [lump('stucco',.17*math.cos(a),.02,min(.13,.17*math.sin(a)),rnd.uniform(.014,.022),(.06,.05,.05),.03,6,.2) for a in (.2,.9,2.2,2.9,3.6,4.4,5.3,5.9)]
    pot('pot',.55,h,.2,1.05,DARKCLAY); pot('jug',.6,h,-.25,1.05,(.6,.46,.38)); pot('dish',-.6,h,.22,1.,(.7,.52,.42)); spoon(-.58,h+.02,.22,.7,.26)
with hook(60.72,34,'+z',2.0,.0): # the garland she hangs at the new moon, dry by now
    ch=tiny(); C=[(-.62+1.24*i/12,-.17*4*(i/12)*(1-i/12),.04) for i in range(13)]; tube('sacking',C,.006,(.6,.48,.34),4); [nail((e*.62,0,.03),E3,.01) for e in (-1,1)]
    for i in range(44): t=(i+.5)/44; a=rnd.uniform(0,6.28); leaf((-.62+1.24*t,-.17*4*t*(1-t),.045),N((math.cos(a),math.sin(a)-.5,.3)),N((-math.sin(a),math.cos(a),.1)),.06,vary((.2,.19,.08) if i%3 else (.27,.16,.06),.3),(ch,.02,.02),mat='stucco')
for w,h,d,p in each('worktable'):
    trestle(w,h,d,(.6,.47,.36)); loaf(-.42,h,-.1); loaf(-.28,h+.0,.13,.1); loaf(-.45,h+.058,-.06,.095); box('wood_boards',(.0,h,-.12),(.42,h+.022,.14),.005,(.72,.56,.42),0); lump('dirt',.17,h+.022,.0,.085,(1.6,1.45,1.15),.06,11,.08); pot('bowl',.56,h,.12,1.4,CLAY); pot('jar',.52,h,-.2,.7,CLAY); spoon(.28,h+.022,.1,.3)
    with here(.05,.1,.5,h+.022): slab('bronze',[(0,-.013),(.13,-.011),(.17,.004),(.13,.012),(0,.011)],(0,.003,0),E1,E3,.003,STEEL,.0006); tube('wood_fine',[(-.1,.006,0),(0,.005,0)],.008,(.5,.36,.27),6)
    for x,s_ in ((-.42,.4),(-.02,.42),(.36,.38)): sack(s_,.52,x,.0,-.08,vary((1.,.92,.78),.08))
    [lathe('stucco',[(0,.001),(.05,.0015),(.07,.0)],(x,0,z),9,(1.05,1.,.9),lambda t,i:1+.3*math.sin(3*t),dens=.3) for x,z in ((-.2,.2),(.12,.24))]
for w,h,d,p in [(*q['size'],q) for q in props('shelf')][1:2]:
    with here(p['at'][0],p['at'][2],p.get('rotY') or 0):
        Y=shelf(w,h,d,4,tint=(.55,.43,.33),back=False)
        for x,n in ((-.62,4),(-.36,3),(-.08,5),(.2,2)): [pot('bowl',x+rnd.uniform(-.006,.006),Y[2]+i*.027,rnd.uniform(-.006,.006),1.05,rnd.choice(((1.,.72,.55),(.85,.66,.52),(.62,.5,.42))),seg=12) for i in range(n)]
        for x,n in ((.48,4),(.7,3)): [pot('dish',x,Y[2]+i*.016,0,.8,rnd.choice(((1.,.72,.55),(.8,.6,.46))),seg=14) for i in range(n)]
        pot('pot',-.6,Y[1],0,1.1,DARKCLAY); pot('pot',-.28,Y[1],0,.95,DARKCLAY); pot('jug',.02,Y[1],0,1.15,CLAY); pot('jug',.24,Y[1],0,1.05,(.8,.62,.5)); pot('pot',.55,Y[1],0,1.2,(.6,.46,.38))
        pot('jar',-.6,Y[0],0,.85,CLAY); pot('jar',-.25,Y[0],0,.8,(.85,.68,.55)); basket(.17,.2,.15,Y[0],0); [lump('stucco',.15+a,Y[0]+.17,b,.03,(.95,.9,.8),.04,9,.04) for a,b in ((0,0),(.06,.03),(-.05,.05),(0,-.06),(-.07,-.03))]; sack(.32,.34,.58,Y[0],0)
        lathe('terracotta',[(0,.004),(.09,0),(.16,.05),(.18,.085),(.2,.09),(.195,.1),(.17,.09),(.1,.03),(0,.02)],(-.55,Y[3],0),24,(1.,.82,.65),lambda t,i:1+(.13*max(0,math.cos(t-1.5))**20 if 2<i<7 else 0),dens=.8); pot('dish',-.1,Y[3],0,1.2,CLAY); eggs(-.1,Y[3]+.015,0,8,.09); basket(.15,.16,.3,Y[3],0); loaf(.62,Y[3],0,.1)
for w,h,d,p in each('millstand'): # a drum of lava stone and masonry; its top belongs to the mill
    m=9
    for j in range(2):
        for i in range(m//2+1):
            a0,a1=(i+j*.5)*6.283185/5+.02,(i+1+j*.5)*6.283185/5-.02; y0,y1=-.02+j*(h-.08)/2,-.01+(j+1)*(h-.08)/2-.02; n=4; R0=w/2-.01; ch=lib.k.chart(Z,.4,.3,.9); t=vary(ST,.12); su,sv=SCALE['fieldstone']; f=lib.k.rng.uniform(0,1)
            for q in range(n): b0,b1=a0+(a1-a0)*q/n,a0+(a1-a0)*(q+1)/n; P=[(R0*math.cos(b),y,R0*math.sin(b)) for b,y in ((b0,y0),(b1,y0),(b1,y1),(b0,y1))]; poly('stucco',P,[(b*R0/su+f,y/sv) for b,y in ((b0,y0),(b1,y0),(b1,y1),(b0,y1))],[(ch,(b-a0)*R0,y-y0) for b,y in ((b0,y0),(b1,y0),(b1,y1),(b0,y1))],t,(math.cos(b0),0,math.sin(b0)))
    lathe('mud',[(w/2-.03,0),(w/2-.03,h-.08)],(0,0,0),20,(.62,.55,.45),dens=.5); lathe('stucco',[(w/2-.02,h-.11),(w/2+.012,h-.1),(w/2+.012,h-.015),(w/2-.005,h),(0,h)],(0,0,0),28,(.62,.57,.5),lambda t,i:1+.008*math.sin(5*t+i),dens=.9)
lathe('stucco',[(.5,.0005),(.38,.003),(.33,.002)],(63.08,0,36.75),26,(1.05,.98,.86),lambda t,i:1+.12*math.sin(3*t+i)*(i==0),dens=.6) # flour on the floor round it
with hook(62.95,37.95,'-z',1.78):
    P_=pegrail(1.0,5)
    with on_peg(P_[0],.0,.05): onions(9,.55)
    with on_peg(P_[1],-.02,.05): tube('bronze',[(0,.02,.0),(.0,-.02,.0),(0,-.26,.0)],[.004,.004,.005],STEEL,5); lathe('bronze',[(0,.0),(.03,.004),(.045,.02),(.048,.034),(.043,.034),(.03,.012),(0,.008)],(0,0,0),14,STEEL,axis=lambda p:(p[0],-.3+p[2],.0+p[1]),dens=.4)
    with on_peg(P_[2]): hung(.35,.55,(.8,.72,.58),'linen',3,(10,8),seed=81)
    with on_peg(P_[3],.0,.05): onions(12,.42,'garlic')
    with on_peg(P_[4],.0,.05): herbs(.28,(.44,.5,.3),12)
with hook(60.4,37.95,'-z',0):
    with moved(0,0,.13):
        with lean(.11): broom(1.25)

# ================================================================ the porch
pw=limes((.97,.9,.78),MUDC,.35,191,2.8,.05,.2,.4,dado=(.66,.52,.38),h=.6,line=(.62,.48,.35)); PB=holes_in([(39.4,.35,.5,.3),(42.6,2.1,.3,.35),(46.3,.5,.4,.35),(50.7,1.5,.3,.4),(56.0,.3,.6,.25),(59.9,2.2,.3,.25),(35.9,.4,.25,.35)],199)
skin('x',38.4,1,35,63.5,-.02,2.8,lampblack(pw,[(x,2.1) for x in (38.7,47.2,55.4,60.45)]),PB,size=lambda a,y:.25 if y>2.05 and min(abs(a-q) for q in (38.7,47.2,55.4,60.45))<.3 else .5,seed=199,root=.8,least=.125,wavy=.006,at_y=(.6,.645))
skin('z',35,1,38.4,40.5,-.02,2.8,pw,holes_in([(40.1,.4,.3,.35)],201),size=SM,seed=201,root=.8,least=.2,wavy=.006,at_y=(.6,.645)); skin('z',63.5,-1,38.4,40.5,-.02,2.8,pw,holes_in([(39.3,1.7,.35,.4)],203),size=SM,seed=203,root=.8,least=.2,wavy=.006,at_y=(.6,.645))
boards(35,63.5,38.4,40.4,8,lambda a,b,t:(a,2.8-t,b),.02,.008,(.68,.56,.45),'wood_boards',dens=.4,skip=('-y','+x','-x')); beams_((35,38.4,63.5,40.36),2.62,'z',.83,.12,.15,(.6,.49,.39),round_=True)
earth((35,38.4,63.5,40.5),[(35,39.7,63.5,39.75)]+[(x+.5,38.4,x+.5,39.7) for x in (36.3,40.45,44.6,48.75,52.9,57.05,61.1)],step=.62,seed=41,dens=.6)
x=35.05
while x<63.4: # a kerb of flat stones, worn at the ways out
    l=rnd.uniform(.4,.85); l=min(l,63.45-x); stonebox((x+.008,-.05,40.36+rnd.uniform(-.02,.02)),(x+l-.008,.022+rnd.uniform(-.006,.006),40.53),vary((.7,.63,.53),.12),.02,('-y',),.004,dens=.7); x+=l
for w,h,d,p in each('post'):
    a=rnd.uniform(-.004,.004); stonebox((-.135,-.02,-.135),(.135,.13,.135),vary((.7,.63,.53),.1),.025,('-y',),.005); timber((0,.13,0),(a,h,0),.19,.19,vary(POST,.12),c=.03,up=E3,segs=5,crook=.005,dens=.9)
    for s in (-1,1):
        if 35.2<p['at'][0]+s*.5<63.3: timber((s*.06,2.32,0),(s*.52,2.8,0),.1,.11,vary(POST,.12),c=.016,up=E3,segs=2)
    for i in range(3): nail((.05*(i-1),h-.1,.097),E3,.01)
for x in (38.7,47.2,55.4,60.45): lantern(x,2.12,38.43,'+z',.24)
for j,(w,h,d,p) in enumerate(each('bench')): # benches worn hollow by three generations
    loft('oldwood',[(-w/2,h-.03,0),(-w/4,h-.034,0),(0,h-.037,0),(w/4,h-.034,0),(w/2,h-.03,0)],[d]*5,[.06]*5,vary((.84,.73,.6),.08),.014,rough=.003,dens=.9)
    for s in (-1,1): [timber((s*(w/2-.3),h-.05,e*.08),(s*(w/2-.2),0,e*(d/2-.05)),.06,.06,vary(POST,.1),c=.012,up=E3,segs=1) for e in (-1,1)]
    if j==0: pot('bowl',-.7,h,.04,1.1,CLAY); spoon(-.66,h+.035,.04,.6); pot('bowl',-.35,h,-.05,1.1,(.8,.62,.5)); loaf(.1,h,0,.1); pot('jug',.75,h,-.04,1.05,CLAY); pot('cup',.55,h,.06,1.1); clogs(-.3,-.02,.3); clogs(.45,.0,-.2,1.05,(.6,.46,.35))
    if j==1: tablet(.6,h,.02,.2); [pot('bowl',-.6,h+i*.027,0,1.1,CLAY,seg=12) for i in range(3)]; sandals(.2,.0,.4)
    if j==2:
        with here(-.55,0,.1,h): folded(.36,.28,2,0,WOOLS,('wool',),.055)
        with here(.35,0,.2,h): cap(0,0,0,(.55,.46,.36))
        pot('pot',.85,0,.02,1.05,DARKCLAY)
for w,h,d,p in each('amphorae'):
    for i in range(8):
        with moved(-w/2+.14+i*(w-.28)/7,0,.05*(i%2)): amph(h*rnd.uniform(.92,.98),rnd.uniform(.02,.08),math.pi/2+rnd.uniform(-.3,.3),stop=i in (1,2,5))
    timber((-w/2,.36,d/2-.03),(w/2,.36,d/2-.03),.045,.07,(.8,.7,.58),segs=2); [timber((s*(w/2-.02),0,d/2-.03),(s*(w/2-.02),.46,d/2-.03),.06,.06,(.78,.68,.56),up=E3,segs=1) for s in (-1,1)]
for w,h,d,p in [(*q['size'],q) for q in props('baskets')][1:2]:
    with here(p['at'][0],p['at'][2]):
        for x,z,n,f in ((-.66,0,4,0),(-.2,.05,3,0),(.24,-.03,1,1),(.67,.03,4,0)):
            for i in range(n):
                with here(x+rnd.uniform(-.012,.012),z+rnd.uniform(-.01,.01),i*1.3+x*3,i*.155): picking_basket(bool(f),seed=i+int(x*7)+9,inside=i>0,over=i<n-1)
with hook(41.0+.9,38.4,'+z',1.55): tally(73,-.25,.28,.055,.0165,20,(.4,.3,.22))
with hook(45.95,38.4,'+z',2.02): P_=pegrail(.75,4); [(lambda c,f:c.__enter__() or (f(),c.__exit__(None,None,None)))(on_peg(P_[i],0,.055),f) for i,f in enumerate((lambda:onions(11,.7),lambda:onions(10,.62),lambda:onions(14,.5,'garlic'),lambda:herbs(.34,(.44,.5,.3),13)))]
with hook(54.35,38.4,'+z',2.02): P_=pegrail(.7,4); [(lambda c,f:c.__enter__() or (f(),c.__exit__(None,None,None)))(on_peg(P_[i],0,.055),f) for i,f in enumerate((lambda:herbs(.36,(.5,.52,.3),13),lambda:herbs(.33,(.42,.5,.32),12,(.6,.5,.65)),lambda:onions(10,.6),lambda:herbs(.3,(.6,.55,.34),11)))]
with hook(58.45,38.4,'+z',0):
    with moved(0,0,.13):
        with lean(.1): broom(1.3)
with hook(38.05,38.4,'+z',1.75):
    P_=pegrail(.5,2)
    with on_peg(P_[1],-.02,.06): lathe('straw',[(0,.05),(.07,.045),(.085,-.0),(.19,-.03),(.2,-.034),(.19,-.036),(.08,-.012),(0,-.01)],(0,0,0),20,(1.15,1.,.7),axis=lambda p:(p[0],-.16+p[2],.02+p[1]),dens=.5)
with hook(63.5,39.2,'-x',1.7): coil(0,-.2,.06,.2,axis=lambda p:(p[0],-.2+(p[2]-.06),.06+(p[1]+.2)*1.),turns=4,t=.014); nail((0,.0,.02),E3,.014)
clogs(41.85,38.62,-.1); clogs(50.15,38.62,.15,1.05,(.62,.46,.34)); clogs(38.75+.0,38.65,.05,.95,(.8,.6,.44))
blades([(rnd.uniform(35.2,63.3),.008,rnd.uniform(38.6,40.3)) for _ in range(150)],(.06,.2))
finish()
