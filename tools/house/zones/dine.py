"""Dining room, painted hall and the serving room between them."""
from lib import *
finish_room('dining',painted('dining'),floor=None,ceil=None,skirt=('marble',(.62,.57,.52)),frame='marble')
finish_room('hall',painted('hall'),floor=None,ceil=None,skirt=('marble',(.5,.46,.42)),frame='marble')
finish_room('serving',plain(OXBLOOD,1.15,LIME,smoke=.45),floor='herringbone',ceil='wood_boards',ceil_tint=(.42,.34,.27),sill='wood_boards',jamb=('limewash',LIME))

# ---------------------------------------------------------------- dining room
x0,z0,x1,z1=edges('dining'); q=carpet_floor('dining',None,rim=.32,border=.3,edge='mosaic_wave',f=wave)
CX,CZ=64+38.5,33.5+35.1; P=(CX-.75,CZ-.75,CX+.75,CZ+.75) # the coloured stone panel lies where the table stands, between the couches
pave('cocciopesto',(q[0],q[1],P[0]-.13,q[3])); pave('cocciopesto',(P[2]+.13,q[1],q[2],q[3])); pave('cocciopesto',(P[0]-.13,q[1],P[2]+.13,P[1]-.13)); pave('cocciopesto',(P[0]-.13,P[3]+.13,P[2]+.13,q[3])); ringfloor('mosaic_border',grow(P,.13),P,0,thin); flat('sectile',(P[0],0,P[3]),E1,(0,0,-1),1.5,1.5,(0,0),(.86,.84,.8))
cornice('dining',4.0,CORN); cornice('dining',4.36,CORN2,(.93,.88,.8)); coffers((x0,z0,x1,z1),12,6,4.6,panel=(BLUE,(.45,.14,.09)))
for p in props('lampstand'): lampstand(p['at'][0],p['at'][2])
# curtains to the garden, drawn back on their rod
rod((64+33.6,3.72,33.5+32.52),(64+38.4,3.72,33.5+32.52),.016)
for a,b in ((33.72,34.35),(38.28,37.65)):
    with here(64+a,33.5+32.52): curtain(0,b-a,.03,3.7,(.72,.52,.26),6.2,.45)
for w,h,d,p in each('abacus'): # silver table: a marble slab on two carved posts
    box('marble',(-w/2,h-.06,-d/2),(w/2,h,d/2),.012,CREAM,0); box('marble',(-w/2+.03,h-.095,-d/2+.03),(w/2-.03,h-.06,d/2-.03),.01,CREAM,0)
    for s in (-1,1): lathe('marble',[(.13,0),(.13,.05),(.1,.07),(.105,.1),(.06,.14),(.05,.22),(.062,.36),(.085,.5),(.078,.6),(.05,.66),(.07,.7),(.12,.74),(.12,h-.095)],(s*(w/2-.24),0,0),24,CREAM,lambda t,i:1+(.05*math.cos(t*9) if 4<=i<=9 else 0))
    for i,(kind,x,z,s) in enumerate((('jug',-.55,.0,1.05),('cup',-.34,.1,1.1),('cup',-.27,-.05,1.1),('dish',.46,.02,1.1),('cup',.42,.05,1.05),('cup',.62,-.08,1.05))): pot(kind,x,h+(.012 if i==4 else 0),z,s,(1.5,1.5,1.55),'bronze',22)

# ---------------------------------------------------------------- painted hall: figures nearly life size on a red ground, with a marble-look base and stucco above
x0,z0,x1,z1=edges('hall'); FR=json.load(open(HERE+'/friezes.json')); Y0,Y1=1.0,2.95
def figures(i,axis,a,fixed,n):
    """Lays painting i on a wall from its left edge (as you face it) at a. The plaster it is painted on stands 4 mm proud."""
    f=FR[i]; w=f['w']; u=K(X(n,E2),-1); o=(a,Y0,fixed) if axis=='x' else (fixed,Y0,a); o=V(o,K(n,.004)); ch=k.chart(Z,w,Y1-Y0); pts=[V(o,V(K(u,s*w),(0,t*(Y1-Y0),0))) for s,t in ((0,0),(1,0),(1,1),(0,1))]
    k.poly(Z,'fresco_frieze',pts,[(f['u'][0]+s*(f['u'][1]-f['u'][0]),f['v'][0]+t*(f['v'][1]-f['v'][0])) for s,t in ((0,0),(1,0),(1,1),(0,1))],[(ch,s*w,t*(Y1-Y0)) for s,t in ((0,0),(1,0),(1,1),(0,1))],(1,1,1),n)
N_=(0,0,1); figures(0,'x',x0+.045,z0,N_); figures(1,'x',x0+.045+5.23,z0,N_)       # north wall: harvest procession, then the offering
S_=(0,0,-1); figures(2,'x',x1-.24,z1,S_); figures(3,'x',x0+3.3,z1,S_); figures(4,'x',x0+3.3-1.4,z1,S_) # south wall: musicians left of the window, listeners right
cornice('hall',4.0,CORN); dentils((x0,z0,x1,z1),4.09,.075,.05,.1,(.93,.88,.8),depth=.045); cornice('hall',4.33,CORN2,(.93,.88,.8)); coffers((x0,z0,x1,z1),9,6,4.6,panel=((.42,.13,.09),(.62,.44,.2)))
q=carpet_floor('hall',None,rim=.42,border=.75); m=grow(q,-.13); ringfloor('mosaic_border',q,m,0,thin); w,d=m[2]-m[0],m[3]-m[1]; flat('sectile',(m[0],0,m[3]),E1,(0,0,-1),w,d,(.3-(w/2)%1.2,.3-(d/2)%1.2),(.86,.84,.8))
for w,h,d,p in each('table'): table(w,h,d)
for w,h,d,p in each('pillar'): # coloured marble pillar for a portrait head
    T=(.78,.62,.46); box('marble',(-w/2,0,-d/2),(w/2,.1,d/2),.012,STONE); box('marble',(-w/2+.03,.1,-d/2+.03),(w/2-.03,.15,d/2-.03),.02,STONE); box('marble',(-w/2+.055,.15,-d/2+.055),(w/2-.055,h-.12,d/2-.055),.008,T,1); box('marble',(-w/2+.03,h-.12,-d/2+.03),(w/2-.03,h-.06,d/2-.03),.022,STONE); box('marble',(-w/2,h-.06,-d/2),(w/2,h,d/2),.01,STONE)
rug(64+35,33.5+40.2,64+38.6,33.5+42.6,(.5,.17,.13),(.8,.62,.34))
rod((105.12,3.52,73.4),(105.12,3.52,76.6),.016)

# ---------------------------------------------------------------- serving room: everything passes through here between the kitchen and the couches
beams((64+27.35,33.5+38.5,64+31.8,33.5+44.5),2.98,'x',.75,.15,.2); beams((64+27.35,33.5+35.05,64+28.8,33.5+38.5),3.02,'x',.8,.13,.18)
for w,h,d,p in each('shelf'):
    Y=shelf(w,h,d,4)
    for i,y in enumerate(Y[:-1]):
        x=-w/2+.2
        while x<w/2-.16:
            r=rnd.random()
            if i==0: pot('jar',x,y,.02,.72 if r<.5 else .62); x+=.27
            elif i==1:
                for j in range(rnd.randint(2,5)): pot('dish',x,y+j*.017,.0,.95,(1.15,.62,.5),seg=18)
                x+=.31
            elif i==2:
                for j in range(rnd.randint(1,4)): pot('bowl',x,y+j*.03,rnd.uniform(-.03,.04),1,(1.15,.62,.5) if r<.6 else (1,.95,.88),seg=16)
                x+=.24
            else: pot(rnd.choice(('jug','jug','flask','cup')),x,y,rnd.uniform(-.05,.05),1); x+=.22
    pot('pot',-w/2+.3,h,0,1.1); basket(.17,.2,.1,h,0); pot('jar',w/2-.35,h,0,.7)
for w,h,d,p in each('worktable'): trestle(w,h,d); folded(.42,.3,3,h) ; pot('jug',-.55,h,.05,1.1); pot('dish',.5,h,0,1.3,(1.15,.62,.5)); pot('dish',.5,h+.02,0,1.3,(1.15,.62,.5)); pot('bowl',.8,h,-.12,1)
for w,h,d,p in each('stove'): # low masonry range for keeping dishes warm: two arches for charcoal, a tiled top
    masonry((-w/2,0,-d/2),(w/2,h-.05,d/2)); box('terracotta',(-w/2-.01,h-.05,-d/2),(w/2+.01,h,d/2+.02),.008,(.9,.85,.8),0)
    for s in (-1,1):
        A=[(-.24,.14),(.24,.14)]+[(.24*math.cos(math.pi*i/10),.38+.2*math.sin(math.pi*i/10)) for i in range(11)]; slab('brick',[(a*1.16,b*1.05-.01) for a,b in A],(s*.46,0,d/2-.02),E1,E2,.028,(1,.95,.9),.004); slab('dirt',A,(s*.46,0,d/2+.004),E1,E2,.01,(.12,.1,.09),.002)
    for x in (-.5,.42): lathe('terracotta',[(.16,h),(.17,h+.05),(.14,h+.06),(.12,h+.02),(0,h+.015)],(x,0,0),20,(.55,.45,.4)); lathe('dirt',[(0,h+.05),(.06,h+.045),(.12,h+.02)],(x,0,0),10,(.2,.13,.1),lambda t,i:1+.12*math.sin(t*5))
    pot('pot',-.5,h+.06,0,1.05,(.6,.5,.45))
for w,h,d,p in each('amphorae'):
    for i in range(3): amphora(-w/2+.17+i*.26,0,-d/2+.3+.05*(i%2),.96,.14,math.pi/2+rnd.uniform(-.2,.2))
    for y in (.32,): box('wood_boards',(-w/2,y,d/2-.36),(w/2,y+.07,d/2-.32),.005,OAK,0)
bracket(64+31.79,1.75,33.5+40.3,'-x'); bracket(64+27.36,1.8,33.5+43.4,'+x'); bracket(64+28.79,1.8,33.5+37,'-x')
finish()
