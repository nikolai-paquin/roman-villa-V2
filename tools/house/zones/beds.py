"""Three bedrooms on the south side of the atrium, the linen room, and the service corridor behind them."""
from lib import *
hx,hz=64,33.5; HR=lambda x,z,w,d:(hx+x,hz+z,hx+x+w,hz+z+d)
finish_room('lady',painted('lady'),floor=None,ceil=None,skirt=('marble',(.66,.52,.44)),frame='marble')
finish_room('children',painted('children'),floor=None,ceil=None,skirt=('stucco',(.52,.16,.11)),frame='stucco')
finish_room('owner',painted('owner'),floor=None,ceil=None,skirt=('marble',(.36,.26,.25)),frame='marble')
finish_room('linen',plain((.47,.52,.42),1.0,LIME,smoke=.35),floor='cocciopesto',floor_tint=(.95,.9,.85),ceil='wood_boards',ceil_tint=(.5,.41,.33),sill='wood_boards',jamb=('limewash',LIME))
UP=plain(None,1.1,LIME,smoke=.75,ceil=2.8); RED_=(.55,.2,.13)
finish_room('southway',[(-3,0,'limewash',None,RED_),(0,.25,'limewash',None,lambda y:K(RED_,.72+.28*min(1,max(0,y)/.25))),(.25,.95,'limewash',None,RED_),(.95,.985,'limewash',None,(.95,.86,.68)),(.985,1.02,'limewash',None,(.24,.12,.09)),(1.02,1.95,'limewash',None,(.95,.66,.33)),(1.95,1.985,'limewash',None,(.24,.12,.09))]+[(max(1.985,a),b,m,v,t) for a,b,m,v,t in UP if b>1.985],floor='herringbone',ceil='wood_boards',ceil_tint=(.42,.34,.27),sill='wood_boards',jamb=('limewash',(1,.86,.66)))

# ---------------------------------------------------------------- small things used in more than one room
def ball(x,y,z,r,mat,tint,seg=8,rings=5,tints=None): lathe(mat,[(r*math.sin(math.pi*i/rings),r-r*math.cos(math.pi*i/rings)) for i in range(rings+1)],(x,y,z),seg,tint,dens=.3,tints=tints)
FACES={'+z':0,'+x':math.pi/2,'-z':math.pi,'-x':-math.pi/2}
def onwall(x,z,face): return here(hx+x,hz+z,FACES[face])   # drawn as you face the wall: x to the right, z out of it
def paint(x0,y0,x1,y1,tint,out=.0022,mat='limewash'): flat(mat,(x0,y0,out),E1,E2,x1-x0,y1-y0,(x0,y0),tint,dens=.5)
def lined(x0,y0,x1,y1,t,tint,out=.0022): paint(x0,y0,x1,y0+t,tint,out); paint(x0,y1-t,x1,y1,tint,out); paint(x0,y0+t,x0+t,y1-t,tint,out); paint(x1-t,y0+t,x1,y1-t,tint,out)
def cloth(w,d,h,y=0,mat='linen',tint=CREAM,layers=2,stripe=None,x=0,z=0):
    """One folded cloth: soft folds to the front, layer on layer. stripe = a coloured band woven near both ends."""
    lh=h/layers; O=[(-d/2,y)]+[(d/2-lh/2+lh/2*math.cos(a),y+lh*(l+.5)+lh/2*math.sin(a)*.98) for l in range(layers) for a in [math.pi*(-.5+i/6) for i in range(7)]]+[(-d/2,y+h)]
    seg=[(-w/2,w/2,tint)] if not stripe else [(-w/2,-w/2+.05,tint),(-w/2+.05,-w/2+.085,stripe),(-w/2+.085,w/2-.085,tint),(w/2-.085,w/2-.05,stripe),(w/2-.05,w/2,tint)]; su,sv=SCALE.get(mat,(1,1)); L=[0]
    for a,b in zip(O,O[1:]): L.append(L[-1]+math.dist(a,b))
    ch=k.chart(Z,w,L[-1],.5); tw=rnd.uniform(-.012,.012); sag=rnd.uniform(0,.004); ou=rnd.random()
    P=lambda xx,q:(x+xx,q[1]-sag*(1-abs(2*xx/w))*(q[1]>y+h*.6),z+q[0]+tw*xx/w)
    for a,b,t in seg:
        for i in range(len(O)-1): p,q=O[i],O[i+1]; k.poly(Z,mat,[P(a,p),P(b,p),P(b,q),P(a,q)],[((a+ou)/su,L[i]/sv),((b+ou)/su,L[i]/sv),((b+ou)/su,L[i+1]/sv),((a+ou)/su,L[i+1]/sv)],[(ch,a+w/2,L[i]),(ch,b+w/2,L[i]),(ch,b+w/2,L[i+1]),(ch,a+w/2,L[i+1])],t,(0,p[0]-q[0],q[1]-p[1]),True,True)
    for s in (-1,1): k.poly(Z,mat,[P(s*w/2,q) for q in O],[(q[0]/su,q[1]/sv) for q in O],[(ch,0 if s<0 else w,l) for l in L],K(tint,.93),(s,0,0))
DYES=((1,.97,.9),(1,.95,.85),(.95,.88,.74),(.62,.2,.15),(.3,.4,.43),(.86,.62,.3),(.45,.5,.36),(.55,.4,.45))
def pile(w,d,n,y=0,x=0,z=0,h=.045,dyes=DYES,wool=.4):
    for i in range(n): m='wool' if rnd.random()<wool else 'linen'; hh=h*rnd.uniform(.8,1.3)*(1.3 if m=='wool' else 1); t=vary(rnd.choice(dyes),.06); cloth(w*rnd.uniform(.88,1),d*rnd.uniform(.9,1),hh,y,m,t,2,rnd.choice(((.55,.15,.12),(.25,.33,.4))) if rnd.random()<.25 else None,x+rnd.uniform(-.008,.008),z); y+=hh
    return y
def rolled(x,y,z,r,L,mat,tint,rot=0.):
    """A blanket rolled up, its end towards you."""
    with here(x,z,rot,y): lathe(mat,[(0,L/2-.01),(r*.3,L/2-.008),(r*.34,L/2-.016),(r*.62,L/2-.012),(r*.66,L/2-.02),(r*.94,L/2-.006),(r,L/2-.02),(r,-L/2)][::-1],(0,0,0),14,tint,lambda t,i:1+.03*math.sin(t*2+1),axis=lambda p:(p[0],r+p[2],p[1]),dens=.5)
def hung(x,y,w,l,tint,mat='wool',folds=5,depth=.05,border=None,n=18,m=10):
    """A cloak or towel hanging from a peg at x,y (inside onwall)."""
    ch=k.chart(Z,w*1.5,l,.8); su,sv=SCALE[mat]; P={}; sk=rnd.uniform(-.03,.03); ph0=rnd.uniform(0,6)
    for i in range(n+1):
        s=-1+2*i/n
        for j in range(m+1): t=j/m; hw=w/2*(.16+.84*min(1,t*1.5)**.55); P[i,j]=(x+s*hw+sk*t,y-l*t-.09*abs(s)**1.4*(1-t)*min(1,t*6)+.02*math.sin(s*5+ph0)*t,.055+depth*(.35+.65*t)*math.sin(s*folds*2.2+ph0+.6*t)*.55+.02*(1-t)*(1-s*s))
    for i in range(n):
        for j in range(m): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; k.poly(Z,mat,[P[a] for a in q],[(a*w*1.5/n/su,-l*b/m/sv) for a,b in q],[(ch,a*w*1.5/n,l*(1-b/m)) for a,b in q],border if border and j==m-1 else tint,E3,True,True)
def pegs(x0,x1,y,n):
    box('wood_boards',(x0,y-.045,0),(x1,y+.045,.022),.005,OAK,0,('-z',))
    for i in range(n): x=x0+(x1-x0)*(i+.5)/n; lathe('wood_fine',[(.011,0),(.009,.05),(.014,.075),(.012,.085),(0,.087)],(0,0,0),8,DARK,axis=lambda p,x=x:(x+p[0],y+p[2]+p[1]*.25,.02+p[1]),dens=.3)
def carpet(x0,z0,x1,z1,field,bands,mark=None,along='z',y=.005):
    """A woven rug: striped ends, small woven marks, a knotted fringe. The ends are at z0 and z1, or at x0 and x1 for along='x'."""
    W,L=(x1-x0,z1-z0) if along=='z' else (z1-z0,x1-x0); T=(lambda a,b,h=0:(x0+a,y+h,z0+b)) if along=='z' else (lambda a,b,h=0:(x0+b,y+h,z0+a)); ch=k.chart(Z,W,L)
    def patch(q,t,h=0.): k.poly(Z,'wool',[T(a,b,h) for a,b in q],[(a/.42,b/.42) for a,b in q],[(ch,a,b) for a,b in q],t,E2)
    patch([(0,0),(W,0),(W,L),(0,L)],field)
    for a,b,t in bands: lift=.004 if b-a>.06 or not any(p<a and b<q for p,q,_ in bands) else .0075; patch([(0,a),(W,a),(W,b),(0,b)],t,lift); patch([(0,L-b),(W,L-b),(W,L-a),(0,L-a)],t,lift)
    if mark:
        e=max(b for a,b,t in bands)+.1; nx,nz=max(1,round(W/.3)),max(1,round((L-2*e)/.32))
        for i in range(nx):
            for j in range(nz):
                a,b=(i+.5)*W/nx,e+(j+.5)*(L-2*e)/nz
                if (i+j)%2 and nx>2: patch([(a-.02,b),(a,b-.025),(a+.02,b),(a,b+.025)],mark[0],.004); continue
                for s_,t,h in ((.07,mark[0],.004),(.045,field,.0075),(.022,mark[1],.011)): patch([(a-s_,b),(a,b-s_*1.25),(a+s_,b),(a,b+s_*1.25)],t,h)
    n=int(W/.035)
    for s,e in ((-1,0),(1,L)):
        for i in range(n): a=(i+.5)*W/n; j=rnd.uniform(-.008,.008); q=[T(a-.009,e),T(a+.009,e),T(a+.004+j,e+s*.055,-.003),T(a-.004+j,e+s*.055,-.003)]; k.poly(Z,'wool',q,[(p[0]/.42,p[2]/.42) for p in q],[(ch,a,min(L,max(0,e))) for p in q],(.9,.78,.58),E2)
def always(i=-1): LAMPS[i][3]=1
def beads(cx,y,cz,r,n,tints,s=.0065,squash=.8,start=0.,arc=6.2832):
    for i in range(n): a=start+arc*i/n; ball(cx+r*math.cos(a),y,cz+r*squash*math.sin(a),s*rnd.uniform(.8,1.1),'marble',rnd.choice(tints),6,4)
def comb(x,y,z,rot,tint=(1,.9,.7)):
    with here(x,z,rot,y):
        box('marble',(-.045,0,-.009),(.045,.005,.009),.0015,tint,0,('-y',),dens=.5); ch=k.chart(Z,.1,.07,.4)
        for s in (-1,1):
            for i in range(19 if s>0 else 12): w=.0014 if s>0 else .0026; a=-.041+.082*i/(18 if s>0 else 11); q=[(a-w,.0035,s*.008),(a+w,.0035,s*.008),(a+w*.6,.003,s*.03),(a-w*.6,.003,s*.03)]; k.poly(Z,'marble',q,[(p[0],p[2]) for p in q],[(ch,p[0]+.05,p[2]+.035) for p in q],tint,E2)
        for a in (-.043,.043): box('marble',(a-.003,0,-.03),(a+.003,.0045,.03),.001,tint,2,('-y',),dens=.4)
def tablet(x,y,z,rot=0,wax=(.16,.09,.07),w=.12,l=.17):
    with here(x,z,rot,y): box('wood_fine',(-w/2,0,-l/2),(w/2,.011,l/2),.003,vary(WALNUT,.15),2,('-y',),dens=.6); flat('leather',(-w/2+.013,.0115,l/2-.013),E1,(0,0,-1),w-.026,l-.026,(0,0),wax,dens=.6)
def book(x,y,z,L=.27,r=.024,rot=0.,tint=(1,.78,.47)):
    with here(x,z,rot,y): lathe('stucco',[(0,-L/2+.004),(r*.36,-L/2+.004),(r,-L/2),(r,L/2),(r*.36,L/2-.004),(0,L/2-.004)],(0,0,0),12,(1,1,1),axis=lambda p:(p[1],r+p[2],p[0]),dens=.4,tints=[K(tint,.16),K(tint,.75),vary(tint,.1),K(tint,.75),K(tint,.16)])
def flask(x,y,z,s,tint): lathe('marble',[(a*s,b*s) for a,b in POTS['flask']],(x,y,z),14,tint,dens=.5)

# ---------------------------------------------------------------- lady's bedroom
R=edges('lady'); x0,z0,x1,z1=R; ringfloor('mosaic_white',R,grow(R,-.34),0,mw); ringfloor('mosaic_wave',grow(R,-.34),grow(R,-.62),0,lambda r,a,l:(r/l*round(l/1.12),1-a/.28)); bed('cocciopesto','lady'); pave('cocciopesto',grow(R,-.62),0,(.98,.86,.8))
cornice('lady',3.70,CORN,(1,.96,.88)); coffers(R,6,6,4.0,panel=((.24,.4,.44),(.66,.3,.22)),wood=(.56,.42,.31))
for i,p in enumerate(q for q in props('lampstand') if room_of(q['at'][0],q['at'][2])=='lady'): lampstand(p['at'][0],p['at'][2]); always()
ROD=2.75; rod((hx+9.02,ROD,hz+29.35),(hx+9.02,ROD,z1),.014)
for z in (29.4,31.2): rope((hx+9.02,ROD,hz+z),(hx+9.02,3.85,hz+z),.006,0,'wool',(.75,.5,.25),1)
with here(hx+9.02,hz+29.4,math.pi/2): curtain(0,-.52,.03,ROD-.02,(.42,.62,.58),4.6,.5,.045)
with here(hx+9.02,z1-.04,math.pi/2): curtain(0,.6,.03,ROD-.02,(.42,.62,.58),5.2,.5,.045)
for z in (29.4+.24,33.15-.3): lathe('wool',[(.075,1.09),(.09,1.11),(.09,1.14),(.075,1.16)],(hx+9.02,0,hz+z),14,(.8,.55,.25),lambda t,i:1.25-.45*abs(math.cos(t)),dens=.4)
carpet(hx+7.75,hz+29.75,hx+8.95,hz+32.1,(.5,.14,.12),((.05,.08,(.88,.7,.4)),(.11,.24,(.2,.34,.4)),(.15,.2,(.88,.7,.4)),(.27,.3,(.88,.7,.4))),((.88,.7,.4),(.2,.34,.4)))
for w,h,d,p in each('table'):
    lady=p['at'][0]<hx+10; table(w,h,d,(.5,.33,.24) if lady else (.4,.27,.2))
    if not lady: continue
    flat('linen',(-w/2+.1,h+.001,d/2-.08),E1,(0,0,-1),w-.2,d-.16,(0,0),(1,.9,.76)) # a runner of thin cloth
    lathe('bronze',[(.0,.004),(.06,.0045),(.066,.007),(.072,.008),(.078,.006),(.08,.002),(.078,0)],(.3,h+.002,.1),28,(1.55,1.45,1.25)); box('bronze',(.292,h+.002,.175),(.308,h+.01,.26),.003,(1.4,1.25,1),2); ball(.3,h+.002,.268,.009,'bronze',(1.4,1.25,1))
    Q=[(.3+.068*math.cos(i/28*6.2832),h+.0082,.1+.068*math.sin(i/28*6.2832)) for i in range(28)]; ch=k.chart(Z,.14,.14); k.poly(Z,'bronze',Q,[(.8+(a-.3),.69+(c-.1)) for a,b,c in Q],[(ch,a-.23,c-.03) for a,b,c in Q],(1.6,1.6,1.7),E2) # the polished face, from a clean part of the metal
    comb(-.3,h+.002,.15,.35); comb(-.42,h+.002,.06,-.5,(.75,.5,.3)); flask(.44,h,-.1,1.15,(.35,.62,.6)); flask(.36,h,-.14,.85,(.75,.55,.2)); flask(.47,h,.02,.7,(.42,.25,.45)); flask(-.26,h,-.16,.95,(.4,.55,.62))
    lathe('marble',[(0,0),(.036,0),(.038,.01),(.034,.016),(.034,.05),(.037,.053),(.037,.06),(.03,.07),(.012,.076),(.012,.084),(0,.088)],(-.44,h,-.12),18,(1,.9,.72)) # ivory box for rouge
    box('wood_fine',(-.38,h,-.02-.16),(-.32,h+.03,-.12),.004,(.4,.2,.14),0); beads(.16,h+.002,.2,.05,22,((.2,.45,.42),(.85,.6,.2),(.55,.15,.12)))
    with here(-.16,.17,-.3,h+.002): box('wood_fine',(-.07,0,-.045),(.07,.05,.045),.004,(.42,.22,.16),0); box('bronze',(-.072,.016,-.047),(.072,.022,.047),.001,(1.2,1,.7),0,('-y',),dens=.4); box('bronze',(-.012,.026,.044),(.012,.045,.05),.002,(1.3,1.1,.75),0,dens=.4)
    for i in range(4): rope((-.06+i*.012,h+.006,.215+i*.004),(-.0+i*.012,h+.006,.235-i*.005),.0014,0,'bronze',(1.4,1.2,.8),1,4)   # hairpins
for w,h,d,p in each('cupboard'): cupboard(w,h,d,(.48,.31,.23),(1.2,1,.7)); basket(.17,.2,-.32,h,0); pile(.4,.34,3,h,.1,0,dyes=((.45,.62,.6),(1,.93,.8),(.75,.35,.28))); pot('jug',.46,h,0,.9)
# ---------------------------------------------------------------- children's room
R=edges('children'); x0,z0,x1,z1=R; q=carpet_floor('children',None,rim=.3,border=.46,f=lambda r,a,l:(r/l*round(l/.23)*.25,1-a/.46)); pave('mosaic_white',q,0,(1,.95,.86)); chips(q,300)
sweep('stucco',ring_in(x0,z0,x1,z1,3.62),CORN,True,(1,.96,.88)); pave('stucco',R,3.985,(.16,.27,.36)); k.groups[(Z,'stucco',True,False)]['f'][-1]=k.groups[(Z,'stucco',True,False)]['f'][-1][::-1]; SC=len(k.charts)-1 # a night-blue ceiling, facing down
sweep('stucco',ring_in(x0+.17,z0+.17,x1-.17,z1-.17,3.885),[(0,0),(.05,.0),(.06,.03),(.09,.05),(.1,.1),(0,.1)],True,(.93,.66,.3))
for i in range(11): # gilt stars
    for j in range(9):
        cx,cz=x0+.55+(i+.5*(j%2))*(x1-x0-1.1)/10.5+rnd.uniform(-.02,.02),z0+.5+j*(z1-z0-1)/8; r=.05 if (i*3+j)%4 else .075
        Q=[(cx+r*(1 if a%2 else .4)*math.cos(a*math.pi/6),3.981,cz+r*(1 if a%2 else .4)*math.sin(a*math.pi/6)) for a in range(12)]; k.poly(Z,'stucco',Q,[(p[0],p[2]) for p in Q],[(SC,p[0]-x0,z1-p[2]) for p in Q],(1.0,.74,.32),(0,-1,0))
for p in props('lampstand'):
    if room_of(p['at'][0],p['at'][2])=='children': lampstand(p['at'][0],p['at'][2]); always()
hanging_lamp(hx+13.65,2.45,hz+30.45,3.97)
carpet(hx+12.35,hz+29.6,hx+15.0,hz+31.4,(.24,.38,.42),((.05,.09,(.92,.72,.38)),(.13,.2,(.62,.2,.14)),(.24,.28,(.92,.72,.38))),((.92,.72,.38),(.62,.2,.14)),'x')
def cot(w,h,d,blanket,border,wood):
    """A child's bed: turned legs, a shaped headboard at +z, a strapped frame, mattress, pillow and a striped blanket."""
    t=h-.13
    for b,H_ in ((-1,h+.02),(1,h+.2)):
        for a in (-1,1): lathe('wood_fine',[(.018,0),(.028,.015),(.028,.045),(.016,.06),(.018,.085),(.03,.12),(.031,.17),(.019,.215),(.019,.23),(.03,.24),(.03,t+.07),(.021,t+.085),(.021,H_-.05),(.03,H_-.035),(.026,H_-.01),(.0,H_)],(a*(w/2-.032),0,b*(d/2-.032)),12,wood,dens=.6)
    for a in (-1,1): box('wood_fine',(a*(w/2-.032)-.016,t-.02,-d/2+.05),(a*(w/2-.032)+.016,t+.05,d/2-.05),.006,wood,2)
    box('wood_fine',(-w/2+.05,t-.02,-d/2+.016),(w/2-.05,t+.05,-d/2+.048),.006,wood,0); box('wood_fine',(-w/2+.05,t-.02,d/2-.048),(w/2-.05,t+.05,d/2-.016),.006,wood,0)
    e=w/2-.055; slab('wood_fine',[(-e,t+.05),(e,t+.05),(e,h+.1),(e*.86,h+.125),(e*.7,h+.115),(e*.5,h+.16),(e*.25,h+.205),(0,h+.22),(-e*.25,h+.205),(-e*.5,h+.16),(-e*.7,h+.115),(-e*.86,h+.125),(-e,h+.1)],(0,0,d/2-.044),E1,E2,.024,wood,.006)
    lathe('bronze',[(0,.012),(.03,.01),(.036,.004),(.05,.003),(.052,0)],(0,0,0),16,(1.2,1,.7),lambda t,i:1+(.12*math.cos(6*t) if i>=3 else 0),axis=lambda p:(p[0],h+.115+p[2],d/2-.045-p[1]),dens=.4)
    box('linen',(-w/2+.045,t+.01,-d/2+.055),(w/2-.045,h-.03,d/2-.055),.04,(1,.94,.82),0); cw=w-.09
    with here(0,-.17): cloth_top(cw-.02,d*.74,h-.03,.15,'wool',blanket,.013,(16,18))
    for zz in (-d*.36,-d*.27,d*.2): flat('wool',(-cw/2+.012,h-.0125,zz-.17+.05),E1,(0,0,-1),cw-.024,.035,(0,0),border,dens=.6)
    with here(0,d/2-.25): pillow(cw*.72,.12,.27,h-.045,'linen',(1,.95,.86))
    with here(0,d*.2-.05): cloth(cw-.02,.16,.035,h-.022,'linen',(1,.95,.86),1)
C=iter((((.62,.2,.14),(.95,.76,.4)),((.3,.47,.5),(.95,.86,.66))))
for w,h,d,p in each('cot'): a,b=next(C); cot(w,h,d,a,b,vary((.62,.43,.3),.06))
for w,h,d,p in each('lowtable'): # the toy horse stands in the middle
    T=(.6,.42,.29); box('wood_fine',(-w/2,h-.035,-d/2),(w/2,h,d/2),.012,T,0); box('wood_fine',(-w/2+.06,h-.08,-d/2+.06),(w/2-.06,h-.035,d/2-.06),.006,K(T,.9),0)
    for a in (-1,1):
        for b in (-1,1): lathe('wood_fine',[(.02,0),(.03,.015),(.03,.04),(.018,.055),(.024,.12),(.033,.2),(.022,.27),(.02,.28),(.03,.295),(.028,h-.08)],(a*(w/2-.09),0,b*(d/2-.09)),12,T,dens=.6)
    for i in range(7): ball(.2+.028*math.cos(i*2.1)*(1+i*.12),h+(.0 if i<6 else .022),.1+.03*math.sin(i*2.1)*(1+i*.12),.013,'wood_fine',vary((.75,.5,.3),.15),7,5) # walnuts for a game
    tablet(-.3,h,.1,.3,(.5,.13,.09)); rope((-.25,h+.005,-.05),(-.33,h+.005,.0),.003,0,'wood_fine',DARK,1,5)
    lathe('wood_fine',[(0,0),(.004,.01),(.024,.032),(.026,.04),(.012,.048),(.005,.052),(.005,.075),(0,.076)],(.32,h,-.12),14,(.75,.3,.2),axis=None,dens=.4,tints=[(.7,.25,.18),(.7,.25,.18),(.9,.7,.35),(.3,.4,.42),(.7,.5,.3),(.7,.5,.3),(.7,.5,.3)]) # spinning top
def duck(x,y,z,rot):
    with here(x,z,rot,y):
        T=(.85,.6,.36); body=[(-.07,.05),(-.045,.036),(.0,.032),(.035,.037),(.056,.055),(.06,.078),(.057,.1),(.074,.102),(.094,.104),(.092,.113),(.074,.122),(.06,.134),(.043,.136),(.028,.126),(.022,.108),(.012,.094),(-.015,.088),(-.05,.092),(-.088,.106),(-.084,.075)]
        slab('wood_fine',body,(0,0,-.021),E1,E2,.042,T,.0035,dens=.8); [slab('wood_fine',[(-.05,.058),(.012,.055),(.022,.07),(.0,.082),(-.045,.082),(-.066,.09)],(0,0,s*.021-(.007 if s<0 else 0)),E1,E2,.007,(.3,.42,.42),.001,dens=.5) for s in (-1,1)]
        box('wood_fine',(-.062,.018,-.012),(.05,.034,.012),.003,DARK,0,dens=.5)
        for a in (-.045,.035):
            for s in (-1,1): lathe('wood_fine',[(0,.008),(.006,.009),(.008,.006),(.019,.005),(.02,0),(.019,-.004),(0,-.004)],(0,0,0),14,(.66,.24,.17),axis=lambda p,a=a,s=s:(a+p[0],.02+p[2],s*(.03+p[1])),dens=.4)
            rope((a,.02,-.03),(a,.02,.03),.003,0,'wood_fine',DARK,1,5)
        ball(.052,.116,.017,.0035,'bronze',(.2,.15,.12),6,4); ball(.052,.116,-.024,.0035,'bronze',(.2,.15,.12),6,4); rope((.06,.04,0),(.16,.004,.05),.0018,0,'linen',(.8,.65,.45),2,4)
def doll(x,y,z,rot):
    """A small jointed wooden doll in a wool dress, lying on her back."""
    with here(x,z,rot,y):
        A=lambda p:(p[0],.026+p[2]*.62,p[1]); lathe('wool',[(.04,-.1),(.036,-.05),(.026,0),(.024,.03),(.029,.055),(.016,.072),(.009,.076)],(0,0,0),12,(.75,.5,.2),lambda t,i:1+(.08*math.cos(t*6) if i<3 else 0),axis=A,dens=.6)
        lathe('wood_fine',[(.0085,.072),(.009,.08),(.017,.09),(.019,.102),(.016,.116),(.0,.124)],(0,0,0),10,(.95,.7,.48),axis=A,dens=.5); lathe('wool',[(.0195,.1),(.0205,.112),(.013,.126),(0,.13)],(0,0,0),10,(.28,.17,.12),axis=lambda p:(p[0]*1.05,.022+p[2]*.66,p[1]),dens=.4)
        for s in (-1,1): rope((s*.026,.03,.055),(s*.05,.02,-.01),.0062,0,'wood_fine',(.95,.7,.48),1,6); rope((s*.016,.022,-.09),(s*.02,.016,-.15),.0075,0,'wood_fine',(.95,.7,.48),1,6)
        lathe('leather',[(.028,-.002),(.0285,.006),(.0265,.012)],(0,0,0),12,(.6,.25,.2),axis=A,dens=.4)
NB=[]
for w,h,d,p in each('chest'):
    x=p['at'][0]-hx; T={0:(.5,.34,.25),1:(.66,.42,.28),2:(.4,.27,.2)}[0 if x<10 else 1 if x<17 else 2]; chest(w,h,d,T)
    if x<10: # lady: a dress laid out over the lid, a cushion
        with here(-.16,0): cloth_top(.5,d+.02,h,.2,'linen',(.93,.7,.5),.012,(14,12))
        with here(.33,0,.1): pillow(.36,.13,.36,h,'wool',(.3,.45,.46))
    elif x<17:
        ball(-.36,h,.03,.075,'wool',(1,1,1),14,8,tints=[(.8,.25,.17),(.8,.25,.17),(.95,.78,.42),(.27,.42,.46),(.27,.42,.46),(.95,.78,.42),(.8,.25,.17),(.8,.25,.17)]); duck(-.09,h,.06,-.35); doll(.3,h,-.02,1.25)
        for i in range(5): a,b=.13+rnd.uniform(-.05,.05),.13+rnd.uniform(-.045,.045); lathe('marble',[(0,0),(.008,.001),(.006,.007),(.0085,.013),(.003,.016),(0,.015)],(a,h,b),6,(1,.9,.72),lambda t,i:1+.45*math.cos(2*t),dens=.3)
    else:
        with here(.2,0): folded(.5,.36,1,h,((.42,.1,.1),),('wool',),.05); cloth(.46,.33,.05,h+.05,'linen',(1,.95,.86),2,(.42,.1,.16))
        lathe('bronze',[(0,.004),(.05,0),(.055,.01),(.09,.035),(.13,.06),(.134,.066),(.125,.064),(.05,.018),(0,.016)],(-.32,h,0),24,(1.15,1,.75))

# ---------------------------------------------------------------- owner's bedroom
R=edges('owner'); x0,z0,x1,z1=R; q=carpet_floor('owner','floor_cubes',rim=.25,border=.42,tint=(.78,.76,.74),f=lambda r,a,l:(r/l*round(l/.21)*.25,1-a/.42))
cornice('owner',3.70,CORN,(.96,.88,.76)); coffers(R,7,4,4.0,panel=((.4,.1,.08),(.14,.16,.18)),wood=(.4,.29,.22))
for p in props('lampstand'):
    if room_of(p['at'][0],p['at'][2])=='owner': lampstand(p['at'][0],p['at'][2]); always()
rod((hx+21.32,ROD,hz+28.75),(hx+21.32,ROD,z1),.014)
for z in (28.8,30.2): rope((hx+21.32,ROD,hz+z),(hx+21.32,3.85,hz+z),.006,0,'wool',(.6,.4,.2),1)
with here(hx+21.32,hz+28.8,math.pi/2): curtain(0,-.42,.03,ROD-.02,(.5,.13,.1),3.8,.5,.045)
with here(hx+21.32,z1-.04,math.pi/2): curtain(0,.5,.03,ROD-.02,(.5,.13,.1),4.3,.5,.045)
for z in (28.8+.19,31.45-.25): lathe('wool',[(.07,1.09),(.085,1.11),(.085,1.14),(.07,1.16)],(hx+21.32,0,hz+z),14,(.8,.55,.25),lambda t,i:1.25-.45*abs(math.cos(t)),dens=.4)
carpet(hx+19.75,hz+28.95,hx+21.2,hz+30.75,(.16,.24,.3),((.05,.08,(.8,.6,.32)),(.11,.2,(.46,.12,.1)),(.23,.26,(.8,.6,.32))),((.8,.6,.32),(.46,.12,.1)))
for w,h,d,p in each('table'):
    if p['at'][0]<hx+10: continue
    tablet(-.38,h,.06,.25); tablet(-.36,h+.011,.05,.12,(.45,.12,.09)); book(.3,h,-.12,.28,.026,.15); book(.3,h,-.065,.27,.024,.1); book(.31,h+.043,-.09,.27,.024,.2)
    lathe('bronze',[(.05,0),(.052,.01),(.03,.02),(.012,.035),(.01,.16),(.018,.17),(.012,.18),(.045,.2),(.05,.205),(0,.203)],(-.02,h,-.13),16,(1.1,1,.85)); oillamp(-.02,h+.205,-.13,-1.2,(.7,.6,.5))
    pot('cup',.12,h,.1,1.15,(1.5,1.5,1.55),'bronze',20); pot('jug',.5,h,.08,.8,(1.1,1,.8),'bronze',20)
    with here(-.16,.12,.4,h): box('wood_fine',(-.05,0,-.035),(.05,.035,.035),.004,(.3,.2,.15),0); box('bronze',(-.03,.035,-.02),(.03,.038,.02),.001,(1.2,1,.7),0,dens=.4)
    lathe('bronze',[(.0085,0),(.0105,.0025),(.0085,.005),(.0078,.0025),(.0085,0)],(-.05,h,.17),14,(1.5,1.15,.5),dens=.5); rope((-.5,h+.004,-.05),(-.48,h+.004,-.2),.003,0,'bronze',(1.2,1,.7),1,5)

# ---------------------------------------------------------------- linen room
R=edges('linen'); x0,z0,x1,z1=R; beams(R,2.98,'x',.62,.12,.2)
for w,h,d,p in each('shelf'):
    Y=shelf(w,h,d,5); FL=[]
    for i,y in enumerate(Y[:-1]):
        x=-w/2+.07; hh=Y[i+1]-y-.05; j=0
        while x<w/2-.3:
            up=[-w/2+w*q_/3 for q_ in (1,2)]; ww=rnd.uniform(.34,.42) if i else rnd.uniform(.4,.5)
            for u in up:
                if x-.02<u<x+ww+.02: x=u+.03
            if x+ww>w/2-.04: break
            c=x+ww/2; r=rnd.random()
            if i==0 and r<.45: basket(ww*.46,hh*.8,c,y,.02); lathe('linen',[(0,hh*.86),(ww*.2,hh*.84),(ww*.36,hh*.72),(ww*.4,hh*.6)],(c,y,.02),14,vary(rnd.choice(DYES[:3]),.05),lambda t,q_:1+.09*math.sin(t*3+q_)+.05*math.sin(t*7),dens=.5)
            elif i in (0,4) and r<.8:
                rr=min(.068,hh/3.9); [rolled(x+rr*(1+row)+2*rr*a,y+row*1.72*rr,.0,rr,d-.06,'wool',vary(rnd.choice(((.5,.42,.34),(.35,.32,.3),(.55,.2,.15),(.3,.38,.4),(.75,.62,.42))),.1)) for row in range(2) for a in range(int(ww/(2*rr))-row)]
            else:
                n=rnd.randint(3,7); top=min(n,int(hh/.062)); pile(ww-.03,d-.1,top,y,c,.0,.047,DYES if r<.6 else DYES[:3],.45 if r<.6 else .1)
            x+=ww+rnd.uniform(.015,.05)
    basket(.2,.24,-w/2+.35,h,0); pile(.5,.36,4,h,-.9,0,.055,((.5,.42,.34),(.35,.32,.3),(.55,.2,.15)),1); [rolled(.5+a*.17,h,0,.08,.42,'wool',vary((.7,.56,.4),.2)) for a in range(3)]; basket(.18,.2,1.5,h,0); pot('jar',w/2-.3,h,0,.7)
for w,h,d,p in each('worktable'):
    trestle(w,h,d); pile(.42,.34,5,h,-.58,-.06,.045,DYES[:3],.1)
    with here(.1,.02): cloth_top(.62,d-.1,h+.002,.17,'linen',(1,.95,.86),.011,(18,16)); cloth(.6,.24,.02,h+.012,'linen',(1,.96,.88),1,(.55,.15,.12),0,-.12)
    lathe('marble',[(0,0),(.05,.002),(.062,.02),(.05,.045),(.02,.055),(.018,.075),(.03,.09),(.026,.105),(0,.11)],(.56,h,.1),16,(.32,.42,.36)); pile(.3,.26,2,h,.66,-.16,.045,((.3,.4,.43),(.62,.2,.15)),1); pot('bowl',.72,h,.18,.9)
for w,h,d,p in each('baskets'):
    for x,z,r,hh,t in ((-.17,-.16,.225,.46,(1,.95,.86)),(.2,-.06,.19,.38,(.62,.24,.18)),(-.1,.24,.16,.28,(1,.92,.78))):
        basket(r,hh,x,0,z); lathe('linen',[(0,hh+.07),(r*.35,hh+.06),(r*.7,hh+.025),(r*.93,hh-.03),(r*.95,hh-.06)],(x,0,z),18,t,lambda a,i,x=x:1+(.12*math.sin(a*3+i*1.3+x*9)+.07*math.sin(a*7-i) if i else 0),dens=.7)
        for s in (-1,1): rope((x+s*r*1.02,hh-.02,z-.06),(x+s*r*1.02,hh-.02,z+.06),.009,-.05,'sacking',(.8,.65,.42),5,5)
    with here(.2,-.06,.4): cloth_top(.12,.2,.385,.13,'linen',(1,.94,.8),.01,(10,10))
with onwall(26.9,33.15,'-z'): pegs(-1.2,.5,1.72,5); hung(-1.02,1.72,.42,1.05,(1,.93,.8),'linen',5,.04,(.6,.2,.15)); hung(-.35,1.72,.3,.75,(.9,.84,.72),'linen',4,.03)
with onwall(27.55,33.15,'-z'): bundle(-.0,2.3,.08,.3,.05,(.62,.55,.75)); bundle(.17,2.32,.08,.26,.045,(.62,.55,.75)); bundle(-.19,2.31,.08,.28,.045,(.55,.6,.4)); rope((-.35,2.37,.08),(.35,2.37,.08),.006,.02) # lavender for the chests
bracket(hx+25.06,1.72,hz+29.35,'+x'); bracket(hx+26.55,1.75,z1-.01,'-z',always=False)

# ---------------------------------------------------------------- the corridor: thin painted frames on the ochre, a lamp every few steps
CW=HR(.5,33.6,29.8,1.45); beams(CW,2.675,'z',.98,.11,.13); beams(HR(21.85,26.45,7.4,1.25),2.675,'z',.95,.11,.13); beams(HR(23.1,27.7,1.5,5.9),2.675,'x',.95,.11,.13)
B_=HR(21.85,26.45,7.4,1.25); pave('herringbone',(B_[0],B_[1],B_[2]-.3,B_[3])); box('marble',(B_[2]-.3,-.03,B_[1]),(B_[2],.004,B_[3]),.003,(.8,.72,.62),2,('-y',)) # the branch to the inner garden: its floor is missing from the shell
WL=(.98,.87,.66); DR=(.5,.14,.1)
def panels(x,z,face,length,gaps,step=2.35):
    """Lines on one wall, from its left end as you face it, leaving out doors."""
    with onwall(x,z,face):
        free=[]; a=0
        for g0,g1 in sorted(gaps): free.append((a,g0-.28)); a=g1+.28
        free.append((a,length))
        for a,b in free:
            if b-a<.5: continue
            n=max(1,round((b-a)/step)); w=(b-a)/n
            for i in range(n):
                u,v=a+i*w+.1,a+(i+1)*w-.1; lined(u,1.12,v,1.86,.012,DR); 
                if v-u>.7: lined(u+.05,1.17,v-.05,1.81,.005,WL)
                paint(u,.36,v,.372,WL); paint(u,.84,v,.852,WL); paint(u,.372,u+.012,.84,WL); paint(v-.012,.372,v,.84,WL)
panels(.5,33.6,'+z',29.8,((1.7,2.7),(22.6,24.1))); panels(30.3,35.05,'-z',29.8,((1.5,2.95),(8.2,9.8),(19.6,20.8),(27.1,28.1)))
with onwall(28.8,35.05,'-z'): # the way through to the serving room: a cased opening, so that the two rooms' paint each end at wood
    H_=2.25; t=vary(OAK,.08); W_=1.45; box('wood_beam',(-.13,0,0),(0,H_,.035),.008,vary(t,.08),1,('-z',)); box('wood_beam',(W_,0,0),(W_+.13,H_,.035),.008,vary(t,.08),1,('-z',)); box('wood_beam',(-.2,H_,0),(W_+.2,H_+.17,.05),.008,vary(t,.08),0,('-z',))
    for x0_,x1_ in ((-.002,.045),(W_-.045,W_+.002)): box('wood_beam',(x0_,0,-.24),(x1_,H_,.012),.006,vary(t,.08),1)
    box('wood_beam',(0,H_-.05,-.24),(W_,H_,.012),.006,vary(t,.08),0); smoky=lambda y:tuple(c*(1-.75*(.62,.68,.74)[i]*((y-1.2)/1.6)**1.3) for i,c in enumerate(LIME))
    for y0_,y1_ in ((H_,2.5),(2.5,2.8),(2.8,3.22)): box('limewash',(0,y0_,-.24),(W_,y1_,0),.0,smoky(min(2.8,(y0_+y1_)/2)),0,('-y','+y','-x','+x'))
panels(21.85,26.45,'+z',7.4,()); panels(29.25,27.7,'-z',7.4,((4.65,6.15),)); panels(23.1,33.6,'+x',5.9,()); panels(24.6,27.7,'-x',5.9,((2.3,3.3),))
def niche(vase):
    """A painted niche: an arched dark-blue field in a red border, with a bronze vase and sprays of laurel."""
    arch=lambda r,b,t:[(-r,b),(r,b)]+[(r*math.cos(math.pi*i/14),t+r*math.sin(math.pi*i/14)) for i in range(15)]; slab('stucco',arch(.36,1.04,1.72),(0,0,-.006),E1,E2,.012,(.5,.14,.1),.002); slab('stucco',arch(.315,1.08,1.72),(0,0,.0),E1,E2,.0085,(.95,.86,.66),.001); slab('stucco',arch(.3,1.095,1.72),(0,0,0),E1,E2,.0105,(.15,.25,.31),.001)
    if vase:
        key_=[(.06,1.125),(.064,1.14),(.03,1.16),(.028,1.175),(.075,1.215),(.115,1.27),(.13,1.33),(.122,1.385),(.09,1.43),(.058,1.462),(.05,1.495),(.062,1.525),(.092,1.55),(.092,1.56)]; half=[]
        for a,b,c,e in zip([key_[0]]+key_,key_,key_[1:],key_[2:]+[key_[-1]]): half+=[tuple(.5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-e[m])*t*t+(3*b[m]-a[m]-3*c[m]+e[m])*t**3) for m in (0,1)) for t in (0,.5)]
        slab('stucco',half+[(-a,b) for a,b in half[::-1]],(0,0,.0),E1,E2,.0125,(.93,.62,.26),.001)
        for q0,q1,t in ((1.3,1.312,(.55,.18,.12)),(1.352,1.364,(.55,.18,.12))): slab('stucco',[(-.124,q0),(.124,q0),(.124,q1),(-.124,q1)],(0,0,.004),E1,E2,.009,t,.0004,dens=.4)
        for s in (-1,1): # handles and stems
            H_=[(s*(.055+.075*math.sin(math.pi*t/10)**.7),1.41+.012*t) for t in range(11)]; ST=[(s*(.02+.2*(t/12)**1.2),1.55+.28*math.sin(t/12*2.2)) for t in range(13)]
            for L_,w,tt in ((H_,.007,(.93,.62,.26)),(ST,.003,(.5,.62,.36))):
                for (a,b),(c,e) in zip(L_,L_[1:]): l=math.dist((a,b),(c,e)) or 1; u,v=-(e-b)/l*w,(c-a)/l*w; q=[(a-u,b-v,.0115),(c-u,e-v,.0115),(c+u,e+v,.0115),(a+u,b+v,.0115)]; ch=k.chart(Z,.03,.02,.2); k.poly(Z,'stucco',q,[(p[0],p[1]) for p in q],[(ch,.01,.01)]*4,tt,E3)
        for s in (-1,1):
            for i in range(7):
                t=i/6; a,b=s*(.02+.2*t**1.2),1.55+.28*math.sin(t*2.2); 
                for e in (-1,1): c=s*(.5-t)+e*.8; slab('stucco',[(a,b),(a+.022*math.cos(c)-.009*math.sin(c),b+.022*math.sin(c)+.009*math.cos(c)),(a+.052*math.cos(c),b+.052*math.sin(c)),(a+.022*math.cos(c)+.009*math.sin(c),b+.022*math.sin(c)-.009*math.cos(c))],(0,0,.004),E1,E2,.0085,vary((.55,.72,.4),.2),.0005,dens=.3)
    box('wood_fine',(-.3,1.02,0),(.3,1.045,.13),.006,WALNUT,0,('-z',)); [box('wood_fine',(s*.22-.015,.93,0),(s*.22+.015,1.02,.1),.005,WALNUT,1,('-z','+y')) for s in (-1,1)]
with onwall(15.7,33.6,'+z'): niche(True); pot('cup',-.17,1.045,.07,1); pot('bowl',.16,1.045,.07,.62)
with onwall(23.1,30.5,'+x'): niche(True); pot('flask',.18,1.045,.07,1); pot('cup',-.15,1.045,.06,.9)
with onwall(.5,34.325,'+x'): niche(True); oillamp(0,1.045,.07,-math.pi/2,always=True)
with onwall(12.9,33.6,'+z'): pegs(-.8,.8,1.98,6); hung(-.53,1.98,.46,1.15,(.45,.36,.28),'wool',5,.045); hung(.27,1.98,.4,.95,(.42,.16,.12),'wool',4,.04,(.8,.6,.35))
for x,z,f in ((6.4,33.61,'+z'),(18.9,33.61,'+z'),(27.2,33.61,'+z'),(13.4,35.04,'-z'),(26.4,26.46,'+z'),(24.59,29.0,'-x')): bracket(hx+x,1.72,hz+z,f,.3)
finish()
