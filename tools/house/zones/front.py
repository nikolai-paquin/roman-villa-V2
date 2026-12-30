"""Rooms by the front door: the waiting room, the doorkeeper, the clothes store and the room where the household sleeps."""
from lib import *
from farm import lump
hx,hz=64,33.5; HR=lambda x,z,w,d:(hx+x,hz+z,hx+x+w,hz+z+d); OCH=(.93,.64,.29); DR=(.5,.14,.1); WL=(1,.93,.8)
finish_room('waiting',[(-2,0,'stucco',None,DR),(0,.12,'stucco',None,(.2,.1,.09)),(.12,.95,'stucco',None,(.46,.12,.09)),(.95,.975,'stucco',None,WL),(.975,1.03,'stucco',None,(.2,.1,.09)),(1.03,2.62,'stucco',None,(1,.95,.85)),(2.62,2.67,'stucco',None,(.5,.14,.1)),(2.67,20,'stucco',None,(1,.94,.83))],floor='cocciopesto',floor_tint=(1,.94,.88),ceil='wood_boards',ceil_tint=(.58,.47,.37),frame='stucco',sill='wood_boards')
finish_room('doorkeeper',plain((.6,.33,.2),1.05,LIME,smoke=.6),floor='herringbone',ceil='wood_boards',ceil_tint=(.42,.34,.27),sill='wood_boards',jamb=('limewash',LIME))
finish_room('wardrobe',plain((.42,.47,.4),.95,LIME,smoke=.25),floor='cocciopesto',floor_tint=(.95,.88,.82),ceil='wood_boards',ceil_tint=(.5,.41,.33),sill='wood_boards',jamb=('limewash',LIME))
finish_room('household',plain((.66,.36,.24),1.0,LIME,smoke=.5),floor='cocciopesto',floor_tint=(.84,.78,.72),ceil='wood_boards',ceil_tint=(.42,.34,.27),sill='wood_boards',jamb=('limewash',LIME))

# ---------------------------------------------------------------- small things
def ball(x,y,z,r,mat,tint,seg=8,rings=5,tints=None): lathe(mat,[(r*math.sin(math.pi*i/rings),r-r*math.cos(math.pi*i/rings)) for i in range(rings+1)],(x,y,z),seg,tint,dens=.3,tints=tints)
FACES={'+z':0,'+x':math.pi/2,'-z':math.pi,'-x':-math.pi/2}
def onwall(x,z,face): return here(hx+x,hz+z,FACES[face])   # drawn as you face the wall: x to the right, z out of it
def paint(x0,y0,x1,y1,tint,out=.0022,mat='limewash'): flat(mat,(x0,y0,out),E1,E2,x1-x0,y1-y0,(x0,y0),tint,dens=.5)
def lined(x0,y0,x1,y1,t,tint,out=.0022,mat='limewash'): paint(x0,y0,x1,y0+t,tint,out,mat); paint(x0,y1-t,x1,y1,tint,out,mat); paint(x0,y0+t,x0+t,y1-t,tint,out,mat); paint(x1-t,y0+t,x1,y1-t,tint,out,mat)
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
def always(i=-1): LAMPS[i][3]=1
def beads(cx,y,cz,r,n,tints,s=.0065,squash=.8,start=0.,arc=6.2832):
    for i in range(n): a=start+arc*i/n; ball(cx+r*math.cos(a),y,cz+r*squash*math.sin(a),s*rnd.uniform(.8,1.1),'marble',rnd.choice(tints),6,4)
def comb(x,y,z,rot,tint=(1,.9,.7)):
    with here(x,z,rot,y):
        box('marble',(-.045,0,-.009),(.045,.005,.009),.0015,tint,0,('-y',),dens=.5); ch=k.chart(Z,.1,.07,.4)
        for s in (-1,1):
            for i in range(19 if s>0 else 12): w=.0014 if s>0 else .0026; a=-.041+.082*i/(18 if s>0 else 11); q=[(a-w,.0035,s*.008),(a+w,.0035,s*.008),(a+w*.6,.003,s*.03),(a-w*.6,.003,s*.03)]; k.poly(Z,'marble',q,[(p[0],p[2]) for p in q],[(ch,p[0]+.05,p[2]+.035) for p in q],tint,E2)
        for a in (-.043,.043): box('marble',(a-.003,0,-.03),(a+.003,.0045,.03),.001,tint,2,('-y',),dens=.4)

def mark(pts,w,tint,out=.0024,mat='stucco',close=False):
    """A painted or scratched line through the given points on a wall (inside onwall)."""
    ch=k.chart(Z,.05,.03,.2); P=pts+[pts[0]] if close else pts
    for i,((a,b),(c,e)) in enumerate(zip(P,P[1:])): l=math.dist((a,b),(c,e)) or 1; u,v=-(e-b)/l,(c-a)/l; w0,w1=(w(i/len(P)),w((i+1)/len(P))) if callable(w) else (w,w); q=[(a-u*w0,b-v*w0,out),(c-u*w1,e-v*w1,out),(c+u*w1,e+v*w1,out),(a+u*w0,b+v*w0,out)]; k.poly(Z,mat,q,[(p[0]/1.5,p[1]/1.5) for p in q],[(ch,.02,.01)]*4,tint,E3)
def leaf(x,y,r,l,w,tint,out=.0026):
    c,s=math.cos(r),math.sin(r); q=[(x,y,out),(x+c*l*.5+s*w,y+s*l*.5-c*w,out),(x+c*l,y+s*l,out),(x+c*l*.5-s*w,y+s*l*.5+c*w,out)]; ch=k.chart(Z,.05,.03,.2); k.poly(Z,'stucco',q,[(p[0]/1.5,p[1]/1.5) for p in q],[(ch,.02,.01)]*4,vary(tint,.2),E3)
def swag(x0,x1,y,drop,tint=(.35,.45,.27),tie=(.6,.17,.12)):
    n=16; g=lambda t:(x0+(x1-x0)*t,y-drop*4*t*(1-t)); mark([g(i/n) for i in range(n+1)],.004,K(tint,.8))
    for i in range(n+1):
        a,b=g(i/n)
        for e in (-1,1): leaf(a,b,e*1.05+rnd.uniform(-.25,.25),.055,.0095,tint)
    for x in (x0,x1): mark([(x,y),(x+.012,y-.05),(x-.006,y-.1)],.004,tie)
def sprig(x,y,h,tint=(.35,.42,.25),flower=(.7,.2,.14)):
    mark([(x,y),(x+.006,y+h*.5),(x-.004,y+h)],.0025,tint)
    for i in range(1,6): t=i/6; leaf(x,y+h*t,.5+rnd.uniform(-.1,.2),h*.24,.008,tint); leaf(x,y+h*(t-.05),math.pi-.5-rnd.uniform(-.1,.2),h*.24,.008,tint)
    for a in range(5): leaf(x-.004,y+h,a*1.2566+.3,.03,.009,flower,.003)
def bunk(w,h,d,head,blanket,stripe,patch=None,board=True):
    """A plank bed on legs with a straw mattress. The mattress top lies at h; the pillow is on it at the head end (+1: towards +z)."""
    wood=vary((.6,.47,.36),.12); t=h-.17
    for a in (-1,1):
        for b in (-1,1): hh=(h+.2 if board else h+.02) if b==head else h-.05; box('wood_boards',(a*(w/2-.03)-.03,0,b*(d/2-.03)-.03),(a*(w/2-.03)+.03,hh,b*(d/2-.03)+.03),.009,vary(wood,.1),1,('-y',))
        box('wood_boards',(a*(w/2-.03)-.016,t-.07,-d/2+.05),(a*(w/2-.03)+.016,t+.06,d/2-.05),.007,vary(wood,.1),2)
    box('wood_boards',(-w/2+.05,t-.07,-head*(d/2-.03)-.015),(w/2-.05,t+.07,-head*(d/2-.03)+.015),.007,vary(wood,.1),0)
    for i,(y0,y1) in enumerate(((t-.07,t+.1),(t+.115,h+.17)) if board else ((t-.07,t+.07),)): box('wood_boards',(-w/2+.05,y0,head*(d/2-.03)-.013),(w/2-.05,y1,head*(d/2-.03)+.013),.007,vary(wood,.12),0)
    for i in range(6): z=-d/2+.18+i*(d-.36)/5; box('wood_boards',(-w/2+.04,t-.01,z-.05),(w/2-.04,t+.012,z+.05),.004,vary(wood,.12),0,dens=.4)
    # mattress: a stuffed sacking bag, a little lumpy
    W,D_,lo=w-.075,d-.08,t+.008; Tm=lambda s:max(.0,1-abs(s)**7)**.5; m,n=20,14; ch=k.chart(Z,2*(W+.17),D_); P={}
    for j in range(n+1):
        s=-1+2*j/n; f=.35+.65*Tm(s*.985)
        for i in range(m): a=2*math.pi*i/m; c_,s_=math.cos(a),math.sin(a); e=.32; x=math.copysign(abs(c_)**e,c_)*W/2*(.93+.07*f); y=math.copysign(abs(s_)**e,s_); hh=(h-lo)/2; P[i,j]=(x+.004*math.sin(j*1.7+i),lo+hh+y*hh*(f if y>0 else 1)+(.004*math.sin(x*14+j*1.1)-.004 if y>.5 else 0),s*D_/2)
    for j in range(n):
        for i in range(m): i2=(i+1)%m; q=[P[i,j],P[i2,j],P[i2,j+1],P[i,j+1]]; a=2*math.pi*(i+.5)/m; k.poly(Z,'sacking',q,[((i+u)/m*2*(W+.17)/.45,(j+v)/n*D_/.45) for u,v in ((0,0),(1,0),(1,1),(0,1))],[(ch,(i+u)/m*2*(W+.17),(j+v)/n*D_) for u,v in ((0,0),(1,0),(1,1),(0,1))],(1,.94,.82),(math.cos(a),math.sin(a),0),True,True)
    for j in (0,n): Q=[P[i,j] for i in range(m)]; k.poly(Z,'sacking',Q,[(p[0]/.45,p[1]/.45) for p in Q],[(ch,W+p[0],.02) for p in Q],(.95,.88,.76),(0,0,1 if j else -1))
    for i in range(9): x=rnd.uniform(-W/2,W/2)*.9; z=-head*(D_/2-.01); rope((x,lo+.05,z),(x+rnd.uniform(-.04,.04),lo+rnd.uniform(.0,.1),z-head*rnd.uniform(.02,.05)),.0016,0,'straw',(1,.85,.5),1,3) # straw working out of the seam
    L=d*.6; zc=-head*(d/2-L/2+.006)
    with here(0,zc): cloth_top(w+.016,L,h+.007,.15,'wool',blanket,.009,(16,16))
    with here(0,zc+head*(L/2-.09)): cloth(w+.01,.2,.03,h+.014,'wool',K(blanket,1.12),1)
    for o,ww in ((.10,.035),(.17,.014),(.215,.035)): flat('wool',(-w/2+.004,h+.0215,zc-head*(L/2-o)+ww/2),E1,(0,0,-1),w-.008,ww,(0,0),stripe,dens=.5)
    for px,pz,s,tt in patch or (): flat('wool',(px-s/2,h+.022,zc+pz+s/2),E1,(0,0,-1),s,s*.85,(.1,.2),tt,dens=.5)
    with here(0,head*(d/2-.25)): pillow(w*.7,.14,.3,h-.012,'linen' if stripe[0]>.7 else 'sacking',(1,.92,.8),8)
def sandals(x,y,z,rot=0,tint=(.75,.68,.6),gap=.055,s=1.):
    """A pair of leather sandals, toes towards +z."""
    with here(x,z,rot,y):
        for e in (-1,1):
            o=[(-.03,-.115),(.0,-.128),(.03,-.115),(.034,-.06),(.031,.0),(.042,.06),(.04,.105),(.012,.13),(-.022,.12),(-.037,.08),(-.032,.0),(-.034,-.06)]; o=[(e*a*s,b*s) for a,b in o]; t=vary(tint,.12)
            with here(e*gap*s,0,rnd.uniform(-.12,.12)):
                ch=k.chart(Z,.1,.27,.5); area=sum(o[i][0]*o[(i+1)%12][1]-o[(i+1)%12][0]*o[i][1] for i in range(12)); Q=[(a,.013,b) for a,b in o]; k.poly(Z,'leather',Q,[(a/.8,b/.8) for a,b in o],[(ch,a+.05,b+.13) for a,b in o],K(t,1.1),E2)
                for i in range(12): (a,b),(c,f)=o[i],o[(i+1)%12]; q=[(a,0,b),(c,0,f),(c,.013,f),(a,.013,b)]; k.poly(Z,'leather',q,[(p[0]/.8,(p[1]+p[2])/.8) for p in q],[(ch,p[0]+.05,p[2]+.13) for p in q],K(t,.6),(a+c,0,b+f-.0))
                for z0,hh,z1 in ((.07,.04,.05),(.02,.05,.0),(-.075,.075,-.095)):
                    A=[(s*.036*math.cos(math.pi*i/6),.012+s*hh*math.sin(math.pi*i/6)**.8,s*(z0+(z1-z0)*math.sin(math.pi*i/6))) for i in range(7)]
                    for p,q_ in zip(A,A[1:]): q=[(p[0],p[1],p[2]-.006),(q_[0],q_[1],q_[2]-.006),(q_[0],q_[1],q_[2]+.006),(p[0],p[1],p[2]+.006)]; k.poly(Z,'leather',q,[(c[0],c[2]) for c in q],[(ch,.05,.13)]*4,K(t,.8),(p[0]+q_[0],.05+hh*.3,0),True,True)
def keyring(x,y,z,n,rot=0,flat_=True):
    """Iron keys with square teeth, lying or (inside onwall) hanging."""
    for i in range(n):
        a=rot+(i-(n-1)/2)*(.5 if flat_ else .16); l=rnd.uniform(.09,.13); T=(lambda u,v,a=a,i=i:(x+math.cos(a)*u-math.sin(a)*v,y+.004+.004*i,z+math.sin(a)*u+math.cos(a)*v)) if flat_ else (lambda u,v,a=a,i=i:(x+math.sin(a)*u+math.cos(a)*v,y-math.cos(a)*u+math.sin(a)*v,z+.006*i)); I=(.42,.4,.4)
        rope(T(.02,0),T(l,0),.0042,0,'bronze',I,1,5); [rope(T(l-e,0),T(l-e,.026),.0032,0,'bronze',I,1,4) for e in (.004,.014,.024)]; C=[T(.008+.014*math.cos(h),.014*math.sin(h)) for h in [j*1.0472 for j in range(7)]]; [rope(p,q,.0028,0,'bronze',I,1,4) for p,q in zip(C,C[1:])]
def loaf(x,y,z,r=.1): lathe('clay',[(0,0),(r*.92,.004),(r,.02),(r*.97,.036),(r*.75,.052),(r*.3,.058),(0,.05)],(x,y,z),32,(1.15,.85,.55),lambda t,i:1-(.1*max(0,1-abs(math.sin(4*t))*5) if 1<=i<=4 else 0),dens=.7)
def flowers(x,y,z,n=11,tints=((.5,.38,.6),(.44,.33,.55),(.72,.56,.3))):
    """Dried lavender and corn standing in a clay cup."""
    pot('cup',x,y,z,1.15)
    for i in range(n): a=i*2.4; r=.03+.035*rnd.random(); h=rnd.uniform(.13,.2); q=(x+r*math.cos(a),y+h,z+r*math.sin(a)); rope((x+.012*math.cos(a),y+.05,z+.012*math.sin(a)),q,.0014,0,'straw',(.75,.7,.4),1,3); t_=vary(rnd.choice(tints),.15); lx_,lz_=(q[0]-x)*.35,(q[2]-z)*.35; [lathe('straw',[(0,-.003),(.0044,.001),(.0036,.007),(0,.011)],(q[0]+lx_*b*.1+.0042*math.cos(b*2.4),q[1]-.012+b*.0052,q[2]+lz_*b*.1+.0042*math.sin(b*2.4)),5,vary(t_,.18),dens=.2) for b in range(11)]
def beast(x,y,z,rot,s=1.,tint=(1,.8,.62)):
    """A little clay horse, shaped by hand."""
    o=[(-.045,0),(-.03,0),(-.026,.026),(.018,.026),(.022,0),(.036,0),(.036,.034),(.044,.058),(.066,.056),(.07,.066),(.05,.086),(.04,.094),(.026,.078),(.012,.056),(-.03,.056),(-.044,.05),(-.056,.03),(-.05,.026)]
    with here(x,z,rot,y): slab('terracotta',[(a*s,b*s) for a,b in o],(0,0,-.013*s),E1,E2,.026*s,vary(tint,.08),.004*s,dens=.6)
def ledge(w,dp=.13):
    """A small wall shelf on two pegs (inside onwall); its top is at y=0 of the pen."""
    box('wood_boards',(-w/2,-.024,0),(w/2,0,dp),.005,vary(OAK,.12),0,('-z',)); [box('wood_boards',(s*(w/2-.06)-.012,-.075,0),(s*(w/2-.06)+.012,-.024,dp-.03),.004,vary(OAK,.12),2,('-z','+y')) for s in (-1,1)]
def ledge_at(x,z,face,y,w,dp=.13): 
    @contextmanager
    def cm():
        with here(hx+x,hz+z,FACES[face],y): ledge(w,dp); yield
    return cm()
def mat_(x0,z0,x1,z1,tint=(.95,.85,.6)): # a plaited rush mat with a bound edge
    r=(hx+x0,hz+z0,hx+x1,hz+z1); pave('straw',r,.006,tint); ringfloor('sacking',grow(r,.012),grow(r,-.02),.0085,lambda a,b,l:(a/.45,b/.45),K(tint,.75))

# ---------------------------------------------------------------- waiting room
R=edges('waiting'); x0,z0,x1,z1=R; beams(R,3.38,'x',.95,.15,.22,(.44,.32,.25)); sweep('stucco',[(x0,2.67,hz+17.6)]+ring_in(x0,z0,x1,z1,2.67)+[(x0,2.67,hz+15.9)],[(0,0),(.018,.004),(.018,.03),(.035,.05),(.05,.075),(.05,.095),(0,.1)],False,(1,.94,.84)) # stops either side of the window and its shutters
for m_,w_ in ((.38,.05),(.5,.025)): ringfloor('mosaic_white',grow(R,-m_),grow(R,-m_-w_),.004,mw)
cx,cz=(x0+x1)/2-.1,(z0+z1)/2+.25
for r0,r1 in ((.75,.7),(.52,.49)): # a plain diamond of white stones in the middle
    for i in range(4): a,b=i*math.pi/2,(i+1)*math.pi/2; q=[(cx+r*math.cos(t),.004,cz+r*1.2*math.sin(t)) for r,t in ((r0,a),(r0,b),(r1,b),(r1,a))]; ch=k.chart(Z,1.2,.1); k.poly(Z,'mosaic_white',q,[(p[0]/1.45,p[2]/1.45) for p in q],[(ch,0,0),(ch,1.2,0),(ch,1.2,.05),(ch,0,.05)],(1,1,1),E2)
Q=[(cx+.13*math.cos(i*math.pi/8)*(1 if i%2 else .55),.004,cz+.13*math.sin(i*math.pi/8)*(1 if i%2 else .55)) for i in range(16)]; ch=k.chart(Z,.3,.3); k.poly(Z,'mosaic_white',Q,[(p[0]/1.45,p[2]/1.45) for p in Q],[(ch,p[0]-cx+.15,p[2]-cz+.15) for p in Q],(1,1,1),E2)
def panelled(x,z,face,parts):
    """Panels on one wall: (from, to, kind) from its left end as you face it."""
    with onwall(x,z,face):
        for a,b,kd in parts:
            w=b-a; lined(a+.1,.24,b-.1,.85,.006,(.85,.66,.45),mat='stucco') if kd!='-' else None
            if kd in 'ow':
                if kd=='o': flat('stucco',(a+.09,1.13,.0025),E1,E2,w-.18,1.39,(rnd.random(),0),OCH); lined(a+.09,1.13,b-.09,2.52,.022,(.5,.14,.1),.0045,'stucco'); lined(a+.15,1.19,b-.15,2.46,.006,WL,.0045,'stucco')
                else: lined(a+.09,1.13,b-.09,2.52,.022,(.5,.14,.1),.0025,'stucco'); lined(a+.15,1.19,b-.15,2.46,.006,(.32,.42,.36),.0025,'stucco')
                if w>.8:
                    o=.0055 if kd=='o' else .003
                    with here(0,o): swag(a+.24,b-.24,2.36,.16+.05*w)
panelled(.5,13.9,'+z',((0,1.5,'w'),(1.5,3.0,'o'),(3.0,4.5,'w'))); panelled(5,13.9,'-x',((0,1.45,'w'),(1.45,2.85,'o'),(2.85,4.25,'w'),(4.25,5.7,'o'))); panelled(.5,19.6,'+x',((0,1.45,'w'),(1.45,2.35,'-'),(2.35,3.35,'-'),(3.35,4.4,'o'),(4.4,5.7,'w'))); panelled(5,19.6,'-z',((0,1.55,'o'),(3.05,4.5,'w')))
with onwall(.5,16.75,'+x'): lined(-.55,1.13,.55,2.0,.022,(.5,.14,.1),.0025,'stucco'); lined(-.49,1.19,.49,1.94,.006,(.32,.42,.36),.0025,'stucco'); [sprig(a,1.35,.36) for a in (-.25,.25)]
with onwall(5,16.2,'-x'): # idle scratches above the bench
    G=(.36,.27,.22); sp=[(.1+(.006+.0062*i/3)*math.cos(i*.7),1.25+(.006+.0062*i/3)*math.sin(i*.7)) for i in range(34)]; mark(sp,.0011,G,.0068); [mark([(-.35+i*.022,1.22+rnd.uniform(-.006,.006)),(-.346+i*.022,1.275+rnd.uniform(-.008,.008))],.0011,G,.0068) for i in range(9)]; mark([(-.36,1.232),(-.17,1.262)],.0011,G,.0068); mark([(.3+i*.03,1.2+.03*(i%2)) for i in range(8)],.0011,G,.0068); mark([(-.05+.06*math.sin(i*.3927),1.42+.03*math.sin(i*.7854)) for i in range(17)],.0011,G,.0068)
with onwall(2.6,13.9,'+z'): G=(.36,.24,.16); [mark([(-.5+i*.02,1.24),(-.502+i*.02,1.29+rnd.uniform(-.01,.01))],.0011,G,.0068) for i in range(5)]; mark([(.3+.07*math.cos(i*.45),1.3+.05*math.sin(i*.45)) for i in range(15)],.0011,G,.0068)
for w,h,d,p in each('bench'):
    bench(w,h,d,(.62,.48,.37))
    if w>4: # an extra support, a straw hat and a small bundle left on it
        slab('wood_boards',[(-d/2+.02,0),(-.06,0),(0,.1),(.06,0),(d/2-.02,0),(d/2-.05,h-.05),(-d/2+.05,h-.05)],(-.02,0,0),(0,0,-1),E2,.04,(.6,.46,.36),.005)
        lathe('straw',[(.2,0),(.205,.006),(.15,.014),(.105,.022),(.098,.07),(.08,.1),(.04,.112),(0,.114)],(.9,h,.02),26,(1.1,.9,.6),lambda t,i:1+(.025*math.sin(t*2+1) if i<3 else 0)); lathe('leather',[(.104,.024),(.106,.028),(.102,.045),(.1,.045)],(.9,h,.02),26,(.6,.5,.45),dens=.5)
        with here(1.38,0,.3): cloth(.3,.24,.09,h,'wool',(.5,.42,.36),2); rope((0,h+.092,.13),(0,h+.092,-.1),.005,0,'sacking',(.8,.65,.45),1,5)
with ledge_at(.5,18.62,'+x',1.16,.75,.2):
    pot('jug',-.2,0,.1,1.05); pot('cup',.05,0,.09,1.05); pot('cup',.16,0,.11,1.05); pot('cup',.27,0,.08,1.05)
bracket(hx+.51,1.8,hz+15.35,'+x'); bracket(hx+4.99,1.85,hz+18.75,'-x',always=False); bracket(hx+4.4,1.85,hz+13.91,'+z',always=False)

# ---------------------------------------------------------------- doorkeeper
R=edges('doorkeeper'); x0,z0,x1,z1=R; beams(R,2.99,'x',.7,.13,.2)
for w,h,d,p in each('pallet'):
    if p['at'][2]<hz+30: bunk(w,h,d,-1,(.4,.36,.33),(.62,.25,.16))
def dogmat():
    mat_(1.72,28.25,2.62,28.86,(.85,.72,.5)); lathe('terracotta',[(0,.012),(.07,.012),(.085,.05),(.095,.056),(.105,.05),(.11,.0)],(hx+2.8,0,hz+28.5),20,(.9,.8,.7)); lathe('marble',[(.068,.03),(0,.03)],(hx+2.8,0,hz+28.5),16,(.2,.24,.24),dens=.4)
    b=(hx+2.3,.016,hz+28.5); rope(b,(b[0]+.12,b[1],b[2]+.05),.007,0,'marble',(1,.9,.75),1,6); [ball(b[0]+a,b[1]-.01,b[2]+c,.012,'marble',(1,.9,.75),6,4) for a,c in ((-.006,-.008),(-.004,.01),(.126,.044),(.122,.06))]
dogmat()
for w,h,d,p in each('shelf'):
    if hz+26<p['at'][2]<hz+29:
        Y=shelf(w,h,d,4); loaf(-.45,Y[2],.03); loaf(-.42,Y[2]+.055,.02,.085); lathe('stucco',[(0,0),(.075,.002),(.08,.02),(.075,.045),(0,.047)],(-.16,Y[2],.04),18,(1,.84,.54)); box('bronze',(-.12,Y[2]+.002,.12),(.06,Y[2]+.006,.145),.001,(.8,.8,.8)); box('wood_fine',(.06,Y[2],.122),(.15,Y[2]+.018,.143),.004,DARK)
        pot('jug',.3,Y[2],.0,1.1); pot('cup',.5,Y[2],.05,1.1); pot('bowl',.62,Y[2],-.04,.8); pot('jar',-.5,Y[0],0,.72); pot('jar',-.18,Y[0],.01,.66); basket(.16,.24,.38,Y[0],0); lathe('linen',[(0,.29),(.08,.28),(.14,.24),(.15,.2)],(.38,Y[0],0),14,(1,.93,.8),lambda t,i:1+.08*math.sin(t*3+i),dens=.5)
        pile(.42,.3,3,Y[1],-.45,0,.05,((.45,.38,.32),(1,.93,.8),(.55,.22,.16)),1); keyring(.0,Y[1],.05,4,.8); box('wood_fine',(.22,Y[1],-.08),(.52,Y[1]+.12,.1),.005,WALNUT); box('bronze',(.35,Y[1]+.05,.099),(.39,Y[1]+.1,.105),.002,(1,.85,.6),dens=.4)
        pile(.44,.3,2,Y[3],-.42,0,.06,((.42,.32,.26),(.3,.38,.4)),1); pot('jar',.0,Y[3],0,.62); box('wood_fine',(.22,Y[3],-.12),(.6,Y[3]+.16,.1),.006,(.55,.4,.3)); rope((.41,Y[3]+.16,-.12),(.41,Y[3]+.16,.1),.006,0,'leather',(.6,.45,.4),1,5)
        # a lantern: bronze frame and horn sides
        lathe('bronze',[(.0,0),(.07,0),(.075,.01),(.06,.02),(.06,.03)],(-.35,Y[4],.02),18,(1,.9,.7)); lathe('linen',[(.055,.03),(.055,.17)],(-.35,Y[4],.02),18,(1.1,.85,.5),dens=.6); lathe('bronze',[(.06,.17),(.062,.18),(.05,.2),(.02,.225),(.01,.24),(0,.24)],(-.35,Y[4],.02),18,(1,.9,.7)); [box('bronze',(-.35+math.cos(a)*.057-.004,Y[4]+.02,.02+math.sin(a)*.057-.004),(-.35+math.cos(a)*.057+.004,Y[4]+.18,.02+math.sin(a)*.057+.004),.001,(1,.9,.7),1,dens=.3) for a in (.5,2.07,3.64,5.21)]; C=[(-.35+.05*math.cos(a),Y[4]+.23+.06*math.sin(a),.02) for a in [math.pi*i/6 for i in range(7)]]; [rope(p,q,.003,0,'bronze',(1,.9,.7),1,4) for p,q in zip(C,C[1:])]
        basket(.17,.17,.3,Y[4],0); rolled(.05,Y[4],0,.06,.34,'wool',(.45,.4,.36))
for w,h,d,p in each('chest'):
    X_,Y_=p['at'][0]-hx,p['at'][2]-hz
    if Y_<29.4: chest(w,h,d,(.52,.38,.28)); pot('bowl',-.25,h,0,1); [box('marble',(a-.008,h,b-.008),(a+.008,h+.016,b+.008),.002,(1,.9,.75),dens=.4) for a,b in ((.1,.03),(.16,-.02))]
with onwall(3.9,25.5,'+z'): pegs(-.45,.75,1.78,4); hung(-.3,1.78,.62,1.3,(.38,.3,.24),'wool',6,.055); keyring(.3,1.77,.1,3,0,False); rope((.6,1.77,.09),(.63,1.25,.05),.007,0,'leather',(.55,.45,.4),2,5); C=[(.63+.075*math.sin(a),1.17-.075*math.cos(a),.03) for a in [i*.6283 for i in range(11)]]; [rope(p,q,.009,0,'leather',(.5,.35,.3),1,5) for p,q in zip(C,C[1:])]
with onwall(.5,27.0,'+x'): [mark([(-.5+i*.018+(i//5)*.02,1.3),(-.498+i*.018+(i//5)*.02,1.36)],.0016,(.3,.2,.16),.0026,'limewash') for i in range(23)]; [rope((a,1.5,0),(a,1.52,.09),.008,0,'wood_fine',DARK,1,6) for a in (-.6,.6)]; rope((-.85,1.535,.06),(.85,1.525,.06),.014,0,'wood_fine',(.6,.42,.3),2,8); ball(-.86,1.51,.06,.026,'wood_fine',(.6,.42,.3))
bracket(hx+3.45,1.75,z1-.01,'-z'); bracket(hx+.51,1.72,hz+26.0,'+x'); bracket(hx+4.99,1.95,hz+26.3,'-x',always=False)

# ---------------------------------------------------------------- clothes store
R=edges('wardrobe'); x0,z0,x1,z1=R; beams(R,2.99,'x',.7,.13,.2)
DY=((1,.95,.85),(1,.9,.74),(.62,.5,.4),(.45,.38,.33),(.6,.22,.15),(.32,.4,.42),(.85,.6,.3),(.5,.52,.38))
for w,h,d,p in each('shelf'):
    if not hz+29.5<p['at'][2]<hz+33: continue
    Y=shelf(w,h,d,5)
    for i,y in enumerate(Y[:-1]):
        hh=Y[i+1]-y-.05
        for s in (0,1):
            a,b=(-w/2+.05,-.03) if s==0 else (.03,w/2-.05); x=a
            if i==0: 
                for j in range(5): sandals(a+.15+j*(b-a-.3)/4,y,.07+.02*(j%2),rnd.uniform(-.12,.12),rnd.choice(((.75,.68,.6),(.55,.45,.4),(.95,.8,.65))),s=rnd.uniform(.86,1.05))
                continue
            if i==1 and s==0:
                for j in range(4): sandals(a+.17+j*(b-a-.34)/3,y,.06,rnd.uniform(-.12,.12),rnd.choice(((.75,.68,.6),(.5,.4,.36))),s=rnd.uniform(.8,1.05))
                continue
            while x<b-.3:
                ww=min(b-x,rnd.uniform(.36,.44)); r=rnd.random(); c=x+ww/2
                if i==4 and r<.5: rr=.062; [rolled(x+rr*(1+q)+2*rr*e,y+q*1.72*rr,0,rr,d-.07,'wool',vary(rnd.choice(DY[2:]),.1)) for q in range(2) for e in range(int(ww/(2*rr))-q)]
                else: pile(ww-.03,d-.1,min(rnd.randint(3,6),int(hh/.062)),y,c,0,.048,DY,.6)
                x+=ww+rnd.uniform(.015,.05)
    basket(.2,.24,-1.1,h,0); pile(.46,.36,4,h,-.45,0,.055,DY[2:6],1); basket(.17,.2,.3,h,0); pile(.42,.34,3,h,1.0,0,.05,DY,1)
def draped(x,w,l,tint,stripes=None,mat='wool',back=.75,bar=1.83,r=.022,n=24):
    """A garment thrown over the rail, hanging down in front and behind, its folds deeper towards the hem."""
    rows=[(-1,t) for t in (1,.7,.35,.08)]+[(0,a) for a in (0,.5,1)]+[(1,t) for t in (.06,.2,.4,.6,.8,1)]; ch=k.chart(Z,w*1.3,l*(1+back)+.1,.8); su,sv=SCALE[mat]; ph=rnd.uniform(0,6); nf=rnd.uniform(2.2,3.2); P={}; run=[0]; hem=rnd.uniform(-.02,.02)
    for i in range(n+1):
        s=-1+2*i/n
        for j,(sd,t) in enumerate(rows):
            if sd==0: a=math.pi*(1-t); P[i,j]=(x+s*w/2*.9,bar+r*math.sin(a)+.004,r*1.3*math.cos(a)); continue
            L_=l*(back if sd<0 else 1); am=.016+.052*t; f=math.sin(s*nf*3.14+ph+t*.5); P[i,j]=(x+s*w/2*(.9+.12*t)+.01*math.sin(ph+t*3),bar-L_*t+hem*s*t,sd*(r*1.3+.012+am*(1+f)*.8+.02*t*(1-t)))
    for j in range(1,len(rows)): run.append(run[-1]+math.dist(P[n//2,j-1][:3],P[n//2,j][:3]))
    for i in range(n):
        tt=stripes if stripes and i in (n//4,n-1-n//4) else tint
        for j in range(len(rows)-1): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; k.poly(Z,mat,[P[a] for a in q],[(a*w*1.3/n/su,run[b]/sv) for a,b in q],[(ch,a*w*1.3/n,run[b]) for a,b in q],tt,(0,.3 if rows[j][0]==0 or rows[j+1][0]==0 else 0,rows[j+1][0] or rows[j][0] or 0) if (rows[j][0] or rows[j+1][0]) else E2,True,True)
for w,h,d,p in each('rail'):
    T=(.55,.42,.32)
    for s in (-1,1): x=s*(w/2-.05); box('wood_beam',(x-.03,.05,-.03),(x+.03,h,.03),.008,vary(T,.1),1); box('wood_beam',(x-.035,0,-d/2),(x+.035,.07,d/2),.01,vary(T,.1),2); [slab('wood_boards',[(0,0),(.12,0),(0,.16)] if e>0 else [(0,0),(0,.16),(-.12,0)],(x-.012,.07,e*.03),(0,0,1),E2,.024,vary(T,.1),.003) for e in (-1,1)]
    rope((-w/2,1.83,0),(w/2,1.83,0),.021,0,'wood_fine',T,3,10); box('wood_beam',(-w/2+.08,.16,-.02),(w/2-.08,.22,.02),.006,vary(T,.1),0)
    x=-w/2+.13
    for ww,l,t,st in ((.4,1.12,(1,.95,.85),(.5,.13,.14)),(.36,1.0,(.45,.38,.33),None),(.42,1.2,(.62,.24,.16),None),(.34,.92,(1,.9,.76),(.35,.3,.28)),(.38,1.06,(.32,.4,.42),None),(.36,.98,(.8,.66,.46),None),(.3,.86,(1,.94,.84),(.5,.13,.14))): draped(x+ww/2,ww,l,vary(t,.05),st,'wool' if not st else 'linen'); x+=ww*.94
for w,h,d,p in each('chest'):
    X_,Y_=p['at'][0]-hx,p['at'][2]-hz
    if 29.4<Y_<33.2:
        chest(w,h,d,(.5,.36,.27) if X_<4.5 else (.42,.3,.23))
        if X_<4.5: pile(.44,.36,3,h,-.22,0,.05,DY,1); box('wood_fine',(.18,h,-.1),(.4,h+.03,.02),.004,(.7,.5,.34),0); [rope((.2+i*.011,h+.03,-.06),(.2+i*.011,h+.045,-.06),.0022,0,'straw',(.8,.7,.5),1,3) for i in range(18)] # brush
        else: basket(.17,.17,.28,h,0); lathe('wool',[(0,.21),(.07,.2),(.13,.175),(.15,.14)],(.28,h,0),14,(.55,.22,.16),lambda t,i:1+.08*math.sin(t*3+i),dens=.5); cloth(.4,.32,.05,h,'wool',(.45,.38,.33),2,None,-.24,0)
bracket(hx+4.99,1.8,hz+32.0,'-x'); bracket(hx+1.6,1.8,z1-.01,'-z'); bracket(hx+4.6,1.95,z0+.01,'+z',always=False)

# ---------------------------------------------------------------- where the household sleeps: four beds, and what little belongs to each of them
R=edges('household'); x0,z0,x1,z1=R; beams(R,2.98,'x',.75,.14,.21)
B=iter((((.42,.37,.33),(.8,.6,.32),None),((.58,.2,.14),(.88,.72,.48),((.15,-.2,.13,(.75,.55,.35)),)),((.3,.4,.42),(.85,.7,.45),((-.2,.1,.15,(.45,.3,.25)),(.18,-.25,.11,(.6,.5,.38)))),((.62,.48,.3),(.35,.2,.15),((.1,.2,.14,(.42,.45,.36)),))))
BZ=[]
for w,h,d,p in each('pallet'):
    if p['at'][2]>hz+30: a,b,c=next(B); bunk(w,h,d,1,a,b,c,board=len(BZ)%2==0); BZ.append(p['at'][2]-hz)
for i,z in enumerate(BZ):
    mat_(2.55,z-.3,3.15,z+.3,vary((.92,.82,.58),.1)) if i in (0,2) else None
    sandals(2.62 +hx,.007 if i in (0,2) else .0,hz+z+(.12 if i%2 else -.05),math.pi/2+rnd.uniform(-.3,.3),((.75,.68,.6),(.55,.45,.4),(.95,.8,.65),(.7,.55,.45))[i],s=(1,.86,1.04,.92)[i])
# one: tidy, with a comb and flowers
with ledge_at(.5,37.0,'+x',1.28,.5): flowers(-.13,0,.065); comb(.1,.001,.07,.3,(.8,.55,.35)); pot('flask',.2,0,.05,.8)
with onwall(.5,38.0,'+x'): pegs(-.36,.36,1.72,3); hung(-.22,1.72,.42,1.0,(.95,.86,.7),'linen',5,.04,(.5,.15,.12)); hung(.16,1.72,.44,1.08,(.42,.36,.31),'wool',5,.045)
# two: a clay horse and painted sprigs, done with leftover red
with ledge_at(.5,38.9,'+x',1.28,.42): beast(-.09,0,.06,.25,1.1); beast(.09,0,.075,-.5,.8,(.8,.6,.5)); ball(.17,0,.05,.016,'terracotta',(1,.9,.8))
with onwall(.5,38.9,'+x'): [sprig(a,1.46,.2+.05*(j%2),(.42,.4,.26),(.66,.18,.12)) for j,a in enumerate((-.34,-.17,0,.17,.34))]
with onwall(.5,39.85,'+x'): pegs(-.34,.34,1.72,3); hung(-.2,1.72,.4,.92,(.6,.24,.17),'wool',4,.04,(.88,.72,.48)); hung(.2,1.72,.34,.7,(1,.92,.78),'linen',4,.035); beads(0,1.55,.045,.05,18,((.3,.5,.5),(.85,.6,.25),(.6,.18,.13)),.006,.12)
# three: pipes hung by a cord, days counted on the wall
with onwall(.5,40.8,'+x'):
    rope((-.05,1.52,.01),(-.05,1.55,.05),.004,0,'bronze',IRON,1,4); [rope((-.05,1.54,.035),(-.05+s*.012,1.46,.03),.0018,0,'linen',(.7,.5,.35),1,3) for s in (-1,1)]
    for s in (-1,1): lathe('wood_fine',[(.006,-.36),(.009,-.35),(.008,-.05),(.0105,-.045),(.0105,-.03),(.006,-.02),(.005,0)],(-.05+s*.018,1.46,.03),8,(1,.78,.52),dens=.5); [ball(-.05+s*.018,1.2+j*.045,.0375,.0028,'leather',(.2,.15,.12),5,3) for j in range(4)]
    [mark([(.16+(i%6)*.02,1.22+.075*(i//6)),(.162+(i%6)*.02+(.0 if i%6<5 else -.1),1.272+.075*(i//6))],.0015,(.3,.2,.16),.0026,'limewash') for i in range(30)]
with onwall(.5,41.75,'+x'): pegs(-.34,.34,1.72,3); hung(-.18,1.72,.48,1.15,(.36,.3,.26),'wool',6,.05); hung(.22,1.72,.34,.85,(.8,.66,.46),'wool',4,.035)
# four: a carved bird, a cup, a folded letterless tablet
with ledge_at(.5,42.7,'+x',1.28,.46): pot('cup',-.15,0,.06,1); slab('wood_fine',[(-.05,.012),(-.02,0),(.02,.002),(.04,.018),(.052,.04),(.066,.044),(.054,.054),(.04,.056),(.026,.044),(-.01,.036),(-.06,.034)],(.03,0,.05),E1,E2,.018,(.9,.68,.45),.003); lathe('stucco',[(0,0),(.012,.002),(.016,.014),(.01,.024),(0,.026)],(.17,0,.06),8,(.6,.5,.45),dens=.3)
with onwall(.5,43.7,'+x'): pegs(-.34,.34,1.72,3); hung(-.18,1.72,.4,.95,(.5,.5,.38),'wool',5,.045); bundle(.2,1.75,.07,.28,.045,(.9,.75,.45))
CH_=0
for w,h,d,p in each('chest'):
    if p['at'][2]<hz+35.5: continue
    chest(w,h,d,((.58,.44,.33),(.46,.33,.25),(.62,.46,.32))[CH_])
    if CH_==0: pile(.38,.32,2,h,-.2,0,.05,((.95,.86,.7),(.6,.24,.17)),.5); pot('bowl',.2,h,.02,.9); ball(.32,h,-.08,.03,'wool',(.75,.55,.3)); rope((.15,h+.035,-.12),(.33,h+.03,-.13),.003,0,'wood_fine',(.85,.65,.4),1,5)
    elif CH_==1: basket(.13,.12,-.22,h,0); [ball(-.22+a,h+.1,b,.035,'wool',t) for a,b,t in ((-.04,0,(.6,.22,.16)),(.045,.03,(1,.93,.8)),(.02,-.05,(.32,.42,.44)))]; cloth(.34,.3,.035,h,'wool',(.62,.48,.3),1,(.4,.2,.15),.18,0); beads(.18,h+.045,.02,.04,16,((.85,.62,.3),(.4,.2,.14),(1,.9,.75)))
    else: oillamp(-.28,h,.02,-1.2,always=False); pot('jug',.05,h,-.04,.9); pot('cup',.2,h,.06,1); comb(.33,h+.001,.02,1.2,(1,.88,.68))
    CH_+=1
for w,h,d,p in each('shelf'):
    if p['at'][2]<hz+40: continue
    Y=shelf(w,h,d,4,(.58,.46,.36)); x=-w/2+.25
    for i in range(4): basket(.19 if i%2 else .16,.27 if i%2 else .22,x+i*.36,Y[0],.0); 
    [lathe('linen',[(0,.31),(.09,.3),(.15,.27),(.17,.23)],(x+i*.36,Y[0],0),14,t,lambda a,j:1+.09*math.sin(a*3+j),dens=.5) for i,t in ((1,(1,.93,.8)),(3,(.6,.25,.18)))]; pot('jar',.52,Y[0],0,.72); pot('jar',.86,Y[0],.02,.62)
    pile(.42,.32,4,Y[1],-.9,0,.055,((.42,.37,.33),(.58,.2,.14),(.62,.48,.3)),1); pile(.38,.32,5,Y[1],-.44,0,.045,DYES[:3],.2); pile(.42,.32,3,Y[1],.32,0,.055,((.3,.4,.42),(.5,.42,.35)),1); [rolled(.72+q*.13,Y[1],0,.062,.32,'wool',vary((.6,.48,.36),.2)) for q in range(3)]
    for j in range(4): pot('bowl',-.95,Y[2]+j*.03,.02,1)
    for a in (-.72,-.6,-.48,-.36): pot('cup',a,Y[2],rnd.uniform(-.05,.06),1)
    pot('jug',-.16,Y[2],0,1.1); loaf(.2,Y[2],.02,.09); pot('pot',.48,Y[2],0,.75,(.7,.6,.52)); pot('dish',.85,Y[2],.0,1.1); [ball(.85+a,Y[2]+.02,b,.03,'marble',t,8,5) for a,b,t in ((-.04,0,(.65,.3,.14)),(.035,.03,(.75,.55,.18)),(.01,-.045,(.6,.22,.12)))]
    pile(.4,.32,3,Y[3],-.92,0,.05,((1,.92,.78),(.6,.24,.17)),.5); basket(.16,.2,-.5,Y[3],0); pot('flask',-.28,Y[3],.04,1.2); pot('flask',-.2,Y[3],-.03,1); pot('jar',.2,Y[3],0,.6); pot('jug',.42,Y[3],.02,.95); pile(.4,.32,4,Y[3],.84,0,.05,DYES[2:7],.8)
    basket(.2,.24,-.85,Y[4],0); rolled(-.45,Y[4],0,.075,.34,'wool',(.42,.37,.33)); rolled(-.29,Y[4],0,.075,.34,'wool',(.62,.48,.3)); pot('jar',.1,Y[4],0,.8); sack(.24,.4,.5,Y[4],0); flowers(.88,Y[4],.02,11)
# the shrine: a stucco front a hand high above the chests, its picture painted by one of them (tools/house/shrine.py): the genius between two Lares, the snakes below
with onwall(5,43.05,'-x'):
    yb=1.3; box('stucco',(-.35,yb-.05,0),(.35,yb-.012,.2),.008,(1,.94,.84),0,('-z',)); box('stucco',(-.365,yb-.014,0),(.365,yb,.215),.005,(.95,.86,.72),0,('-z',)); ch=k.chart(Z,.52,.62,1.5); k.poly(Z,'fresco_shrine',[(-.26,yb,.004),(.26,yb,.004),(.26,yb+.62,.004),(-.26,yb+.62,.004)],[(.001,.001),(.999,.001),(.999,.999),(.001,.999)],[(ch,0,0),(ch,.52,0),(ch,.52,.62),(ch,0,.62)],(1,1,1),E3)
    for s in (-1,1): # two half columns with leafy capitals
        CC=lambda p,s=s:(s*.285+p[0],yb+p[1],.006+max(0,p[2])); lathe('stucco',[(.042,0),(.042,.014),(.036,.02),(.039,.03),(.033,.038),(.031,.05),(.029,.3),(.027,.53),(.031,.536),(.031,.544),(.028,.55),(.034,.57),(.041,.592),(.043,.6)],(0,0,0),28,(.62,.2,.14),lambda t,i:1-(.09*abs(math.sin(t*6)) if 5<=i<=7 else 0)+(.12*abs(math.cos(t*4)) if i>=11 else 0),axis=CC,tints=[(.95,.84,.66)]*5+[(.6,.19,.13)]*3+[(.92,.72,.38)]*6,dens=.8)
        box('stucco',(s*.285-.046,yb+.598,0),(s*.285+.046,yb+.622,.052),.004,(.95,.84,.66),0,('-z',))
    box('stucco',(-.35,yb+.62,0),(.35,yb+.645,.054),.004,(.95,.84,.66),0,('-z',)); box('stucco',(-.345,yb+.645,0),(.345,yb+.678,.047),.003,(.58,.2,.14),0,('-z',)); box('stucco',(-.37,yb+.678,0),(.37,yb+.69,.072),.004,(.97,.88,.72),0,('-z',)) # beam, frieze and cornice
    for i in range(23): x=-.33+i*.03; box('stucco',(x-.008,yb+.664,.046),(x+.008,yb+.679,.064),.002,(.97,.88,.72),0,('-z',),dens=.3) # teeth under the cornice
    for i in range(9): x=-.3+i*.075; [leaf(x+q*.012,yb+.661,1.57+q*.9,.013,.0035,(.92,.72,.38),.0485) for q in (-1,0,1)]
    slab('stucco',[(-.34,yb+.69),(.34,yb+.69),(0,yb+.865)],(0,0,0),E1,E2,.036,(.5,.17,.12),.004)
    for s in (-1,1): PQ=[(s*.375,yb+.69),(s*.0,yb+.885),(s*.0,yb+.862),(s*.335,yb+.69)]; slab('stucco',PQ if s<0 else PQ[::-1],(0,0,0),E1,E2,.07,(.97,.88,.72),.004)
    lathe('stucco',[(.05,0),(.05,.006),(.043,.012),(.038,.008),(.012,.013),(0,.015)],(0,0,0),24,(.93,.74,.4),axis=lambda p:(p[0],yb+.755+p[2],.036+p[1]),dens=.8); [leaf(s*(.075+.05*q),yb+.722+.004*q,(0 if s>0 else math.pi)+s*(.5-.25*q),.05,.012,(.93,.74,.4),.0385) for s in (-1,1) for q in range(3)]
    oillamp(-.24,yb,.13,-math.pi/2,always=True); pot('dish',-.07,yb,.12,.5,(1.1,.62,.5)); [lump('stucco',-.07+x,yb+.012,.12+z,.011,t,seg=7) for x,z,t in ((0,0,(.42,.13,.12)),(.018,.008,(.75,.55,.2)),(-.014,.014,(.42,.13,.12)),(.004,-.018,(.5,.42,.2)))]; pot('cup',.05,yb,.13,.6,(1,.8,.65)); flowers(.27,yb,.12,8); beast(.14,yb,.12,.4,.5)
# kept under the beds: baskets, a bundle, a spare jar
for i,z in enumerate(BZ):
    X_=hx+1.75; Z_=hz+z
    if i==0: basket(.17,.19,X_,0,Z_+.05); lathe('wool',[(0,.21),(.08,.2),(.14,.17)],(X_,0,Z_+.05),12,(.55,.42,.33),lambda t,j:1+.09*math.sin(t*3+j),dens=.5); pot('bowl',X_-.42,0,Z_-.1,1.2)
    elif i==1: rolled(X_,0,Z_,.09,.5,'sacking',(.95,.85,.7),math.pi/2); rolled(X_-.05,0,Z_+.2,.08,.45,'wool',(.45,.4,.36),math.pi/2)
    elif i==2: basket(.19,.17,X_,0,Z_-.1); pot('jar',X_-.05,0,Z_+.2,.55)
    else: sack(.26,.27,X_,0,Z_); basket(.14,.16,X_-.4,0,Z_+.06)
with onwall(5,38.6,'-x'): pegs(-.62,-.2,1.72,2); hung(-.5,1.72,.36,.8,(.86,.64,.36),'wool',4,.035); hung(-.3,1.72,.3,.95,(1,.93,.8),'linen',4,.035,(.32,.42,.44))
with onwall(5,41.7,'-x'): pegs(-.5,.5,1.72,4); hung(-.36,1.72,.46,1.05,(.46,.36,.28),'wool',5,.045); hung(.12,1.72,.38,.62,(.62,.24,.17),'wool',4,.035); rope((.37,1.73,.08),(.37,1.5,.06),.004,0,'sacking',(.8,.65,.45),1,4); lathe('sacking',[(0,-.02),(.06,.0),(.085,.05),(.08,.12),(.04,.19),(.012,.23),(0,.24)],(.37,1.27,.09),12,(.9,.75,.5),lambda t,j:1+.06*math.sin(t*3+j),dens=.5)
for a,z,t in ((3.75,37.1,(.8,.6,.4)),(3.85,37.12,(.85,.65,.45)),(1.3,39.85,(.6,.58,.4))): bundle(hx+a,2.95,hz+z,.42 if a>2 else .3,.06,t)
# a line for washing in front of the shelf, herbs on the beam, the lamps
rope((x0,2.42,hz+43.75),(x1,2.42,hz+43.75),.005,.05)
for a,w_,l_,t,m_ in ((1.0,.5,.5,(1,.94,.82),'linen'),(1.65,.34,.42,(1,.9,.75),'linen'),(3.95,.46,.52,(.95,.86,.7),'linen')):
    with here(hx+a,hz+43.75): draped(0,w_,l_,t,None,m_,.8,2.375,.006,12)
for a,t in ((3.0,(.6,.6,.4)),(3.14,(.7,.55,.35)),(3.27,(.6,.6,.4))): bundle(hx+a,2.95,hz+41.6,.32,.045,t)
bracket(hx+4.99,1.78,hz+39.1,'-x'); bracket(hx+4.99,1.78,hz+40.6,'-x',always=False); bracket(hx+4.0,1.8,z0+.01,'+z',always=False)
finish()
