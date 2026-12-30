"""The terrace walk: a colonnade 44 m long, open to the gardens on the east."""
from lib import *
hx,hz=64,33.5; DEEP=(.56,.14,.09); YEL=(.88,.58,.22); WL=(.98,.88,.68); LEDGE=.86; TOPP=3.55
finish_room('loggia',[(-2,0,'marble',None,STONE),(0,.7,'fresco_study',lambda y:max(.002,y/4),(1,1,1)),(.7,LEDGE,'stucco',None,(.34,.5,.44)),(LEDGE,TOPP,'stucco',None,DEEP),(TOPP,20,'stucco',None,(1,.95,.85))],floor=None,ceil='wood_boards',ceil_tint=(.6,.49,.4),skirt=('marble',(.5,.42,.4)),frame='marble')
x0,z0,x1,z1=edges('loggia'); WX=x0

# ---------------------------------------------------------------- floor: red mortar between two mosaic strips, a coloured carpet on the axis of the house, marble under the columns
SX=hx+45.42; O=(x0,z0,SX,z1); A=grow(O,-.16); B=grow(A,-.42); ringfloor('mosaic_white',O,A,0,mw); ringfloor('mosaic_border',A,B,0,lambda r,a,l:(r/l*round(l/.21)*.25,1-a/.42))
P=(B[0]+.12,hz+20.75,B[2]-.12,hz+24.35); R=grow(P,.12)
for a in ((B[0],B[1],B[2],R[1]),(B[0],R[3],B[2],B[3])): pave('cocciopesto',a,0,(1,.92,.86))
ringfloor('mosaic_border',R,P,0,thin); w,d=P[2]-P[0],P[3]-P[1]; flat('sectile',(P[0],0,P[3]),E1,(0,0,-1),w,d,(.3-(w/2)%1.2,.3-(d/2)%1.2),(.88,.86,.82))
pave('mosaic_white',(x0-.05,z0-.05,SX+.05,z1+.05),-.004,dens=.3); chips((B[0],B[1],B[2],R[1]),150); chips((B[0],R[3],B[2],B[3]),150)
n=30; C=[z0+(z1-z0)*i/n+(rnd.uniform(-.12,.12) if 0<i<n else 0) for i in range(n+1)]
for a,b in zip(C,C[1:]): box('marble',(SX,-.06,a+.002),(x1+.05,rnd.uniform(.001,.004),b-.002),.008,vary((.9,.84,.75),.09),2,('-y',))

# ---------------------------------------------------------------- inner wall: painted bays between stucco half columns, with calm stretches of plain colour
def onwall(z): return here(WX,hz+z,math.pi/2)   # x runs to the right as you face the wall (towards smaller z)
def picture(mat,w,ya,yb,u,v,out=.004,flip=False,tint=(1,1,1)):
    ch=k.chart(Z,w,yb-ya); C=((0,0),(1,0),(1,1),(0,1)); k.poly(Z,mat,[(-w/2+s*w,ya+t*(yb-ya),out) for s,t in C],[(u[0]+((1-s) if flip else s)*(u[1]-u[0]),v[0]+t*(v[1]-v[0])) for s,t in C],[(ch,s*w,t*(yb-ya)) for s,t in C],tint,E3)
def lined(a,b,c,d,t,tint,out=.006):
    for q in ((a,b,c,b+t),(a,d-t,c,d),(a,b+t,a+t,d-t),(c-t,b+t,c,d-t)): flat('stucco',(q[0],q[1],out),E1,E2,q[2]-q[0],q[3]-q[1],(q[0],q[1]),tint,dens=.5)
def field(w,tint,out=.004): flat('stucco',(-w/2,LEDGE,out),E1,E2,w,TOPP-LEDGE,(rnd.uniform(0,1),0),tint)
def bay(kind,a,b,flip=False):
    """Paints the wall from z=a to z=b (house metres)."""
    w=b-a
    with onwall((a+b)/2):
        if kind=='garden': c=.5045; picture('fresco_garden',w,LEDGE,TOPP,(c-w/8,c+w/8),(.219,.887),flip=flip)
        elif kind=='study': c=.5025; picture('fresco_study',w,.795,TOPP,(c-w/8,c+w/8),(.2,.889),flip=flip)
        elif kind=='framed':
            pw=min(1.85,w-.9); s=1.6/1.85; field(w,(.36,.1,.1)); picture('fresco_garden',pw,1.13,3.29,(1.004-pw*s/8,1.004+pw*s/8),(.235,.235+2.16*s/4),.008,flip); lined(-pw/2-.05,1.08,pw/2+.05,3.34,.05,(.9,.62,.26),.011); lined(-pw/2-.075,1.055,pw/2+.075,3.365,.02,WL,.009); lined(-w/2+.12,LEDGE+.08,w/2-.12,TOPP-.08,.012,(.9,.62,.26))
        else:
            c,l,i=((DEEP,WL,(.9,.62,.26)) if kind=='red' else (YEL,(.5,.12,.09),WL)); field(w,c); lined(-w/2+.13,LEDGE+.11,w/2-.13,TOPP-.11,.035,l if kind=='ochre' else (.2,.32,.3)); lined(-w/2+.185,LEDGE+.165,w/2-.185,TOPP-.165,.009,WL if kind=='red' else (.62,.2,.13))
            if w>1.3: # a small gilt garland across the top and a disc hanging from it
                m=9; g=lambda t:(-w/2+.3+(w-.6)*t,TOPP-.32-.34*4*t*(1-t)*min(1,w/3))
                for j in range(m*2):
                    a_,b_=g(j/(2*m)),g((j+1)/(2*m)); q=[(a_[0],a_[1]-.006,.0062),(b_[0],b_[1]-.006,.0062),(b_[0],b_[1]+.006,.0062),(a_[0],a_[1]+.006,.0062)]; ch=k.chart(Z,.1,.05,.3); tn=(.4,.5,.3) if kind=='red' else (.34,.4,.26); k.poly(Z,'stucco',q,[(p[0],p[1]) for p in q],[(ch,.05,.02)]*4,tn,E3)
                    for e in (-1,1): r=e*1.1+rnd.uniform(-.2,.2); x,y=a_; q=[(x,y,.0066),(x+.03*math.cos(r)-.011*math.sin(r),y+.03*math.sin(r)+.011*math.cos(r),.0066),(x+.068*math.cos(r),y+.068*math.sin(r),.0066),(x+.03*math.cos(r)+.011*math.sin(r),y+.03*math.sin(r)-.011*math.cos(r),.0066)]; k.poly(Z,'stucco',q,[(p[0],p[1]) for p in q],[(ch,.05,.02)]*4,vary(tn,.25),E3)
                for r,t,o in ((.1,(.9,.62,.26),.0064),(.085,(.5,.12,.09) if kind=='ochre' else (.2,.32,.3),.0068),(.03,(.9,.62,.26),.0072)):
                    y=g(.5)[1]-.2; Q=[(r*math.cos(i/18*6.2832),y+r*math.sin(i/18*6.2832),o) for i in range(18)]; ch=k.chart(Z,2*r,2*r,.6); k.poly(Z,'stucco',Q,[(p[0],p[1]) for p in Q],[(ch,p[0]+r,p[1]-y+r) for p in Q],t,E3)
                q=[(-.004,g(.5)[1]-.1,.0062),(.004,g(.5)[1]-.1,.0062),(.004,g(.5)[1],.0062),(-.004,g(.5)[1],.0062)]; ch=k.chart(Z,.02,.1,.4); k.poly(Z,'stucco',q,[(p[0],p[1]) for p in q],[(ch,0,p[1]-q[0][1]) for p in q],(.9,.62,.26),E3)
BAYS=(('red',.5,4.3),('garden',4.3,7.7),('ochre',7.7,9.3),('study',9.3,12.7),('ochre',12.7,14.9),('framed',14.9,18.1),('red',18.1,20.65),('red',24.45,27.0),('garden',27.0,30.6),('ochre',30.6,33.8),('framed',36.4,40.2),('red',42.8,44.5))
for i,(a,b,c) in enumerate(BAYS): # beside the great openings the frames cover .4 m of wall
    bay(a,b+(.4 if b in (24.45,36.4,42.8) else 0),c-(.4 if c in (20.65,33.8,40.2) else 0),flip=i%2==1)
def halfcolumn(z,r=.165,out=.085,foot=(.5,.14,.1)):
    """A stucco half column on the painted ledge line, echoing the real ones opposite."""
    FL=18; H=TOPP; s=r/.243; cx=out-r; am=math.acos(min(1,-cx/r))+.05; q=lambda y:.243-.03*(max(0,y-.33)/3.2)**1.5
    prof=[(.31,.0,0),(.31,.1,0),(.285,.12,0),(.31,.155,0),(.285,.19,0),(.262,.21,0),(.272,.25,0),(.284,.283,0),(.258,.315,0),(.243,.33,0)]+[(q(y),y,f) for y,f in ((LEDGE+.3,0),(LEDGE+.31,1),(LEDGE+.36,1),(2.2,1),(H-.42,1),(H-.38,1),(H-.37,0))]+[(.225,H-.36,0),(.215,H-.345,0),(.215,H-.26,0),(.226,H-.25,0),(.226,H-.235,0),(.262,H-.185,0),(.282,H-.14,0),(.28,H-.12,0)]
    m=26; T=[-am+2*am*i/m for i in range(m+1)]; L=[0]
    for a,b in zip(prof,prof[1:]): L.append(L[-1]+math.dist(a[:2],b[:2]))
    ch=k.chart(Z,2*am*r,L[-1],.9)
    with onwall(z):
        Pt=lambda i,t:(lambda R:(R*math.sin(t),prof[i][1],cx+R*math.cos(t)))(prof[i][0]*s*(1-(.085*abs(math.sin(t*FL/2))**.75 if prof[i][2] else 0)))
        for i in range(len(prof)-1):
            smooth=prof[i][2] or prof[i+1][2]
            for j in (range(m) if smooth else range(0,m,2)):
                j2=j+(1 if smooth else 2); q_=[(i,T[j]),(i,T[j2]),(i+1,T[j2]),(i+1,T[j])]; tm=(T[j]+T[j2])/2; dr,dh=prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]
                k.poly(Z,'stucco',[Pt(*e) for e in q_],[(e[1]*r/1.5+z,prof[e[0]][1]/1.5) for e in q_],[(ch,(e[1]+am)*r,L[e[0]]) for e in q_],foot if prof[i][1]<LEDGE+.3 else CREAM,(dh*math.sin(tm),-dr*s,dh*math.cos(tm)),True,True)
        box('stucco',(-.2,H-.12,0),(.2,H,out+.035),.012,CREAM,0,('-z','+y'))
for z in (4.3,7.7,9.3,12.7,14.9,18.1,27.0,30.6): halfcolumn(z)
for a,b in ((.5,20.2),(24.9,33.35),(36.85,39.75),(43.25,44.5)): sweep('stucco',[(WX,TOPP,hz+a),(WX,TOPP,hz+b)],CORN,tint=(1,.94,.83),ends=True); sweep('stucco',[(WX,.7,hz+a),(WX,.7,hz+b)],[(0,0),(.012,.004),(.012,.02),(.022,.03),(.028,.05),(.028,.066),(0,.075)],tint=(.42,.58,.51),ends=True)
for s,z in ((1,z0),(-1,z1)): # the two short walls beside the garden doors
    with here(hx+42.32,z,0 if s>0 else math.pi): field(1.1,YEL); lined(-.42,LEDGE+.11,.42,TOPP-.11,.035,(.5,.12,.09)); lined(-.365,LEDGE+.165,.365,TOPP-.165,.009,WL)
    p=[(x0,TOPP,z),(SX,TOPP,z)]; sweep('stucco',p[::-s],CORN,tint=(1,.94,.83),ends=True)

# ---------------------------------------------------------------- ceiling and columns
beams((x0,z0,hx+45.46,z1),4.19,'x',1.4667,.16,.21,(.44,.34,.27))
sweep('wood_beam',[(x0,4.3,z0),(x0,4.3,z1)],[(0,0),(.05,0),(.05,.1),(0,.1)],tint=(.44,.34,.27)); CH=4.05
COL=[p['at'][2] for p in props(None) if p['shape']=='cyl' and p['size'][1]>4]
for z in COL: column(hx+45.75,z,CH,FL=18)
E_=CREAM; box('stucco',(hx+45.45,CH,z0),(hx+46.112,4.4,z1),.01,E_,2,('+y',)); sweep('stucco',[(hx+45.45,CH+.0,z1),(hx+45.45,CH+.0,z0)],[(0,.1),(.014,.105),(.014,.2),(.03,.21),(.045,.24),(0,.245)],tint=E_)
ZA,ZB=hz-.02,hz+45.02; run=lambda y:[(hx+46.1,y,ZA),(hx+46.1,y,ZB)]
sweep('stucco',run(CH),[(-.02,0),(.018,0),(.018,.11),(.034,.115),(.034,.235),(.052,.24),(.052,.35),(.07,.365),(.085,.39),(.085,.42),(.02,.43)],tint=E_,ends=True)
sweep('stucco',run(CH+.43),[(.02,0),(.02,.46)],tint=(.3,.44,.42)); sweep('stucco',run(CH+.89),[(.02,0),(.045,0),(.045,.035),(.06,.04),(.06,.13),(.12,.13),(.14,.15),(.14,.2),(.155,.215),(.17,.25),(.17,.28),(.0,.29)],tint=E_,ends=True)
m=round((ZB-ZA)/.17)
for i in range(m): z=ZA+.06+(ZB-ZA-.12)*(i+.5)/m; box('stucco',(hx+46.155,CH+.935,z-.036),(hx+46.215,CH+1.015,z+.036),.003,E_,2,('+y','-x'),dens=.3)
for i in range(29): # little shields along the frieze
    z=hz+1+3.071*i/2; lathe('stucco',[(.135,0),(.135,.012),(.12,.02),(.105,.014),(.05,.02),(.04,.034),(0,.04)],(0,0,0),16,(.93,.66,.32) if i%2 else CREAM,lambda t,j:1+(.07*math.cos(t*8) if j==4 else 0),axis=lambda p,z=z:(hx+46.12+p[1],CH+.66+p[2],z+p[0]),dens=.4)
flat('wood_boards',(hx+46.08,5.345,ZA),E1,E3,.54,ZB-ZA,(0,0),(.6,.5,.42),rot=True)
for i in range(73): z=ZA+.2+(ZB-ZA-.4)*i/72; box('wood_beam',(hx+46.1,5.235,z-.04),(hx+46.585,5.345,z+.04),.008,vary(DARK,.15),0,('+y','-x'),dens=.4)
# the edge of the roof: gutter moulding, two rows of tiles, leaf-shaped ends
EX,EY,SL=hx+46.6,5.43,.38; sweep('terracotta',[(EX,EY,ZA),(EX,EY,ZB)],SIMA,tint=(1,1,1),ends=True); st=.31; L_=.62; m=round((ZB-ZA)/st); s_=(ZB-ZA)/m
PAL=[(-.088,-.02),(-.082,.04),(-.108,.085),(-.075,.118),(-.062,.155),(-.026,.15),(0,.178),(.026,.15),(.062,.155),(.075,.118),(.108,.085),(.082,.04),(.088,-.02)]
for i in range(m+1):
    c=ZA+i*s_; t=vary((1,1,1),.17)
    for row in range(2):
        al=lambda b,row=row:b+row*(L_-.07); T=lambda a,h,b,c=c,row=row:(EX-(al(b,row)-.05),EY+.07+al(b,row)*SL+h+row*.012,c+a); ch=k.chart(Z,.3,L_,.4); N_=5
        for j in range(N_):
            g0,g1=math.pi*j/N_,math.pi*(j+1)/N_; q=[T(.088*math.cos(g0),.088*math.sin(g0),0),T(.088*math.cos(g1),.088*math.sin(g1),0),T(.074*math.cos(g1),.074*math.sin(g1),L_),T(.074*math.cos(g0),.074*math.sin(g0),L_)]
            k.poly(Z,'terracotta',q,[(i*.37+j*.05,row*.4),(i*.37+j*.05+.05,row*.4),(i*.37+j*.05+.05,row*.4+1),(i*.37+j*.05,row*.4+1)],[(ch,.06*j,0),(ch,.06*j+.06,0),(ch,.06*j+.06,L_),(ch,.06*j,L_)],t,(.1,math.sin((g0+g1)/2),math.cos((g0+g1)/2)),True,True)
        if i<m: q=[(EX+.06-row*(L_-.07),c+.03),(EX+.06-row*(L_-.07),c+s_-.03),(EX-L_-row*(L_-.07),c+s_-.03),(EX-L_-row*(L_-.07),c+.03)]; ch=k.chart(Z,s_,L_,.4); k.poly(Z,'terracotta',[(a,EY+.055+(EX-a)*SL+row*.012,b) for a,b in q],[(b/.6,a/.6) for a,b in q],[(ch,0,0),(ch,s_-.06,0),(ch,s_-.06,L_),(ch,0,L_)],vary((1,1,1),.14),E2)
    ch=k.chart(Z,.24,.22,.6); F=[(EX+.082,EY+.05+b,c+a) for a,b in PAL]; k.poly(Z,'terracotta',F,[(i*.31+a/.6,b/.6) for a,b in PAL],[(ch,a+.12,b+.03) for a,b in PAL],t,E1)
    for (a,b),(e,f) in zip(PAL,PAL[1:]): q=[(EX+.082,EY+.05+b,c+a),(EX+.082,EY+.05+f,c+e),(EX+.054,EY+.05+f,c+e),(EX+.054,EY+.05+b,c+a)]; k.poly(Z,'terracotta',q,[(p[2]/.6,p[1]/.6) for p in q],[(ch,.12,.1)]*4,K(t,.9),(0,e-a,-(f-b)) if abs(e-a)+abs(f-b)>0 else E2)
    rr=.045; Q=[(EX+.0835,EY+.12+rr*math.sin(h/8*6.2832),c+rr*math.cos(h/8*6.2832)) for h in range(8)]; k.poly(Z,'terracotta',Q,[(p[2]/.6,p[1]/.6) for p in Q],[(ch,.12+p[2]-c,p[1]-EY-.02) for p in Q],K(t,.72),E1)

# ---------------------------------------------------------------- benches, hanging lamps and marble discs between the columns
def disc(z,y,kind):
    """An oscillum: a thin marble disc with a raised rim and a simple carved figure, hung to turn in the wind."""
    a0=rnd.uniform(-.35,.35); x=hx+45.75; ca,sa=math.cos(a0),math.sin(a0); M=(.95,.9,.8); A=lambda p:(x+p[1]*ca-p[0]*sa,y+p[2],z+p[1]*sa+p[0]*ca)
    if kind%3<2:
        lathe('marble',[(0,-.007),(.14,-.007),(.148,-.014),(.168,-.014),(.172,0),(.168,.014),(.148,.014),(.14,.007),(0,.007)],(0,0,0),28,M,axis=A,dens=.8)
        lathe('marble',[(.1,.007),(.092,.016),(.05,.012),(.03,.02),(0,.022)],(0,0,0),24,(.8,.5,.4) if kind%2 else M,lambda t,i:1+(.16*math.cos(t*(6 if kind%2 else 8)) if i<3 else 0),axis=A,dens=.6); lathe('marble',[(.1,-.007),(.092,-.016),(.05,-.012),(.03,-.02),(0,-.022)][::-1],(0,0,0),24,M,lambda t,i:1+(.16*math.cos(t*6) if i>1 else 0),axis=A,dens=.6)
    else: # crescent shield
        Q=[(-.2,.1),(-.215,.02),(-.17,-.07),(-.09,-.125),(0,-.14),(.09,-.125),(.17,-.07),(.215,.02),(.2,.1),(.165,.065),(.12,.055),(.075,.075),(.05,.115),(0,.135),(-.05,.115),(-.075,.075),(-.12,.055),(-.165,.065)]; slab('marble',Q,(x-ca*.01,y,z-sa*.01),(-sa,0,ca),E2,.02,M,.004,dens=.8)
        lathe('marble',[(.05,.01),(.045,.02),(.02,.024),(0,.03)],(0,0,0),14,(.8,.5,.4),axis=A,dens=.5)
    for s in ((-1,1) if kind%3==2 else (0,)): rope((x-sa*s*.19,y+(.1 if s else .172),z+ca*s*.19),(x-(sa*s*.02),CH-.32 if s else CH,z+ca*s*.02),.0035,0,'bronze',(1,.9,.7),1,4)
    if kind%3==2: rope((x,CH-.32,z),(x,CH,z),.0035,0,'bronze',(1,.9,.7),1,4)
mids=[(a+b)/2 for a,b in zip(COL,COL[1:])]
for i,z in enumerate(mids):
    if i==6: continue
    if i%2==0: hanging_lamp(hx+45.75,2.45,z,CH)
    else: disc(z,2.95,i//2)
for z in (21.05,24.05): hanging_lamp(hx+45.75,2.55,hz+z,CH)
for z in (5.9,16.2,28.8,38.3): hanging_lamp(hx+42.55,2.4,hz+z-.05,4.38)
def cushion(x,z,w,d,h,t): 
    with here(x,z): pillow(w,.1,d,h,'wool',t)
for i,(w,h,d,p) in enumerate(each('marblebench')):
    M=(.93,.87,.77); box('marble',(-w/2,h-.075,-d/2),(w/2,h,d/2),.016,M,0); box('marble',(-w/2+.04,h-.11,-d/2+.04),(w/2-.04,h-.075,d/2-.03),.014,M,0)
    leg=[(-.17,0),(.17,0),(.19,.03),(.175,.07),(.13,.1),(.11,.16),(.12,.22),(.165,.28),(.175,.34),(-.18,.34),(-.18,.07)]
    for s in (-1,1): slab('marble',leg,(s*(w/2-.3)-.05,0,0),(0,0,-1),E2,.1,M,.012)
    if i==0: cushion(-.5,0,.46,.38,h,(.24,.38,.42)); cushion(.02,.01,.44,.38,h,(.6,.18,.13))
    elif i==1: pot('dish',.4,h,.02,1.15,(1.15,.62,.5),seg=22); [lathe('leather',[(0,0),(.018,.006),(.024,.022),(.015,.04),(.005,.052),(0,.054)],(.4+a,h+.022,.02+b),9,vary((.55,.4,.6),.2),dens=.4) for a,b in ((-.045,0),(.035,.03),(.03,-.04),(-.01,.045),(-.015,-.04))]
    elif i==2:
        with here(.38,0): cloth_top(.5,d-.06,h,.17,'wool',(.8,.55,.25),.012,(14,12))
    else: cushion(.45,0,.46,.38,h,(.6,.18,.13)); lathe('stucco',[(0,-.12),(.009,-.12),(.025,-.125),(.025,.125),(.009,.12),(0,.12)],(0,0,0),12,(1,.78,.47),axis=lambda p:(-.12+p[1],h+.025+p[2],.03+p[0]+p[1]*.3),dens=.4)
finish()
