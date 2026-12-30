"""Library and the light court beside it."""
from lib import *
PAPYRUS=(1.0,.78,.47); WINE=(.42,.1,.09); BLUEB=(.25,.36,.4)
finish_room('library',painted('library'),floor=None,ceil='wood_boards',ceil_tint=(.3,.4,.42),skirt=('marble',(.4,.33,.31)),frame='marble')
finish_room('lightcourt',[(-2,0,'marble',None,STONE),(0,.35,'limewash',None,(.4,.1,.08)),(.35,3.55,'fresco_court',lambda y:max(.002,min(.998,(y-.35)/3.2)),(1,1,1)),(3.55,20,'stucco',None,(1,.9,.74))],floor=None,ceil=None,period=7.45,frame='stucco')

# ---------------------------------------------------------------- books
def rollend(ch,x0,y0,cx,cy,z,r,tint,back=.15,pin=False,m=9,high=0.):
    """The visible end of a rolled book: the edge of the papyrus, the hollow of the roll, sometimes its rod. All ends in one hole share the hole's light. high = its height above the floor, so the side nobody can see is left out."""
    t0=rnd.uniform(0,.6); C=[(math.cos(t0+j/m*6.2832),math.sin(t0+j/m*6.2832)) for j in range(m)]; P=lambda q,j,zz:(cx+C[j%m][0]*q,cy+C[j%m][1]*q,zz); lm=lambda p:(ch,p[0]-x0,p[1]-y0); ou,ov=rnd.random(),rnd.random(); U=lambda p:(ou+p[0]/.6,ov+(p[1]+p[2])/.6); dk=tuple(c*.6 for c in tint); hol=tuple(c*.16 for c in tint)
    for j in range(m):
        ny=(C[j][1]+C[(j+1)%m][1])/2
        if not((ny<-.55 and high<1.5) or (ny>.55 and high>1.85)): q=[P(r,j,z),P(r,j+1,z),P(r,j+1,z-back),P(r,j,z-back)]; k.poly(Z,'stucco',q,[U(p) for p in q],[lm(p) for p in q],tint,(C[j][0]+C[(j+1)%m][0],C[j][1]+C[(j+1)%m][1],0),True,True)
        q=[P(r,j,z),P(r,j+1,z),P(r*.36,j+1,z-.003),P(r*.36,j,z-.003)]; k.poly(Z,'stucco',q,[U(p) for p in q],[lm(p) for p in q],[tint,tint,dk,dk],E3)
    q=[P(r*.36,j,z-.003) for j in range(m)]; k.poly(Z,'stucco',q,[U(p) for p in q],[lm(p) for p in q],hol,E3)
    if pin: # the rod's turned knob
        w=.0085; zz=z+.022; q=[(cx-w,cy-w,zz),(cx+w,cy-w,zz),(cx+w,cy+w,zz),(cx-w,cy+w,zz)]; k.poly(Z,'wood_fine',q,[U(p) for p in q],[lm(p) for p in q],DARK,E3)
        for a in range(4): b=(a+1)%4; e=[q[a],q[b],(q[b][0],q[b][1],z-.006),(q[a][0],q[a][1],z-.006)]; k.poly(Z,'wood_fine',e,[U(p) for p in e],[lm(p) for p in e],DARK,S(K(V(q[a],q[b]),.5),(cx,cy,zz)))
def roll(x,y,z,L=.27,r=.022,rot=0.,tint=PAPYRUS):
    """A whole rolled book lying down along x."""
    with here(x,z,rot,y): lathe('stucco',[(0,-L/2+.004),(r*.36,-L/2+.004),(r,-L/2),(r,L/2),(r*.36,L/2-.004),(0,L/2-.004)],(0,0,0),12,(1,1,1),axis=lambda p:(p[1],r+p[2],p[0]),dens=.4,tints=[K(tint,.16),K(tint,.75),vary(tint,.1),K(tint,.75),K(tint,.16)])
def tag(ch,x0,y0,cx,cy,z,r):
    """A strip of parchment with the title, hanging from the roll."""
    w,l=rnd.uniform(.008,.011),rnd.uniform(.05,.075); s=rnd.uniform(-.012,.012); q=[(cx-w+s,cy-r*.3-l,z+.012),(cx+w+s,cy-r*.3-l,z+.012),(cx+w,cy-r*.3,z+.003),(cx-w,cy-r*.3,z+.003)]; k.poly(Z,'linen',q,[(p[0]/.35,p[1]/.35) for p in q],[(ch,p[0]-x0,p[1]-y0) for p in q],rnd.choice(((.62,.13,.1),(1,.9,.7),(1,.9,.7),(.86,.6,.25))),E3)
def fill(x0,y0,w,h,z,spots,tags=.16):
    ch=k.chart(Z,w,h,.55)
    for cx,cy,r in spots:
        t=vary(K(PAPYRUS,rnd.choice((1,1,.93,.85,.74))),.06); zz=z-rnd.uniform(0,.05); rollend(ch,x0,y0,cx,cy,zz,r*rnd.uniform(.9,1.0),t,pin=rnd.random()<.22,high=cy)
        if rnd.random()<tags: tag(ch,x0,y0,cx,cy,zz,r)
def lattice(x0,y0,w,h,zb,zf,wood,nx=2,ny=3):
    """Crossed boards make diamond holes, so the rolls lie snug in the angle."""
    dx,dy=w/nx,h/ny; T=.007
    for sg in (1,-1):
        for c in range(-(ny-1),nx):
            # the line x/dx - y/dy = c, clipped to the bay; the mirror image for the other set
            p=[(c+t,t) for t in (max(0,-c),min(ny,nx-c))]; a,b=[((q[0]*dx if sg>0 else w-q[0]*dx)+x0,q[1]*dy+y0) for q in p]; L=math.dist(a,b); e=((b[0]-a[0])/L,(b[1]-a[1])/L); f=(-e[1],e[0]); tt=vary(wood,.12)
            box('wood_fine',(0,-T,zb),(L,T,zf-(.004 if sg<0 else 0)),.0025,tt,0,('-x','+x','-z'),turn=lambda q,a=a,e=e,f=f:(a[0]+e[0]*q[0]+f[0]*q[1],a[1]+e[1]*q[0]+f[1]*q[1],q[2]),dens=.45)
    r=.0355; la=math.hypot(dx,dy); ea,eb=(dx/la,dy/la),(-dx/la,dy/la)
    def vee(cx,yb,many,lim):
        S_=[]
        for i in range(4):
            for j in range(4):
                if i+j<=many and i+j<=lim: d1,d2=r+T+2.02*r*i,r+T+2.02*r*j; S_.append((cx+ea[0]*d1+eb[0]*d2,yb+ea[1]*d1+eb[1]*d2,r))
        if S_: fill(cx-dx/2,yb,dx,dy,zf-.012,S_)
    for i in range(nx):
        for j in range(1,ny): vee(x0+(i+.5)*dx,y0+(j-.5)*dy,rnd.choice((2,3,3,3,3)),3)
        vee(x0+(i+.5)*dx,y0+h-dy/2,1,1)
        fill(x0+i*dx,y0,dx,dy/2,zf-.012,[(x0+(i+.5)*dx+s*r,y0+r+.002,r) for s in ((-3,-1,1,3),(-1,1,3),(-3,-1,1))[rnd.randrange(3)]]+[(x0+(i+.5)*dx+s*r,y0+2.75*r,r) for s in ((0,),(0,2),(-2,0),())[rnd.randrange(4)]])
    for i in range(1,nx):
        for j in range(ny): vee(x0+i*dx,y0+j*dy,rnd.choice((2,3,3,3)),3)
    for j in range(ny):
        for s in (1,-1): xx=x0 if s>0 else x0+w; fill(min(xx,xx+s*dx/2),y0+j*dy,dx/2,dy,zf-.012,[(xx+s*(a*r+.003),y0+j*dy+(b*r+.012),r) for a,b in ((1,2.41),(1,4.43),(3,4.43),(1,6.45),(3,6.45))[:rnd.choice((3,3,5,5))]])
def pigeon(x0,y0,w,h,zb,zf,wood,nx=3,ny=4):
    T=.007; dx,dy=w/nx,h/ny
    for i in range(1,nx): box('wood_fine',(x0+i*dx-T,y0,zb),(x0+i*dx+T,y0+h,zf),.0025,vary(wood,.12),1,('-z','+y','-y'),dens=.45)
    for j in range(1,ny): box('wood_fine',(x0,y0+j*dy-T,zb),(x0+w,y0+j*dy+T,zf+.003),.0025,vary(wood,.12),0,('-z','+x','-x'),dens=.45)
    for i in range(nx):
        for j in range(ny):
            r=rnd.choice((.031,.034,.037)); n=int((dx-2*T)/(2*r)); xs=x0+i*dx+T+(dx-2*T-2*r*n)/2; S_=[]; yb=y0+j*dy+T
            for row in range(rnd.choice((1,2,3,4,4))):
                m=n-row%2
                if row and rnd.random()<.25: m=max(1,m-rnd.randint(1,2))
                if r+row*1.74*r+r>dy-2*T: break
                S_+=[(xs+r*(1+row%2)+2*r*c,yb+r+row*1.74*r,r) for c in range(m)]
            fill(x0+i*dx,yb,dx,dy,zf-.01,S_)
def tablet(x,y,z,rot=0,wax=(.16,.09,.07),w=.135,l=.19,ink=False):
    """A wooden writing board with a sunk field of coloured wax."""
    with here(x,z,rot,y):
        t=vary(WALNUT,.15); box('wood_fine',(-w/2,0,-l/2),(w/2,.011,l/2),.003,t,2,('-y',),dens=.6); flat('leather',(-w/2+.014,.0115,l/2-.014),E1,(0,0,-1),w-.028,l-.028,(0,0),wax,dens=.6)
        if ink:
            for i in range(7): a=-w/2+.024; flat('linen',(a,.0121,-l/2+.034+i*.02),E1,(0,0,-1),(w-.05)*rnd.uniform(.55,1),.0022,(0,0),(.8,.62,.45),dens=.3)
def tablets(x,y,z,n,rot=0):
    """Boards tied up in a bundle."""
    with here(x,z,rot,y):
        for i in range(n): box('wood_fine',(-.066+rnd.uniform(-.003,.003),i*.013,-.095),(.066,i*.013+.0118,.095+rnd.uniform(-.004,.004)),.003,vary(rnd.choice((WALNUT,OAK,DARK)),.15),2,('-y',),dens=.4)
        H_=n*.013; [box('linen',a,b,.001,(.6,.14,.1),0,('-y',),dens=.3) for a,b in (((-.069,0,-.006),(.069,H_+.002,.006)),((-.006,0,-.099),(.006,H_+.0025,.099)))]
def capsa(x,y,z,r=.115,h=.31,tint=(.8,.75,.7),lid=True):
    """Round leather box for a set of rolls, with a carrying strap."""
    t=vary(tint,.15); lathe('leather',[(0,0),(r*.96,0),(r,.008),(r,.022),(r*.975,.026),(r*.975,h*.5),(r*.975,h-.055),(r*1.0,h-.05)]+([(r*1.03,h-.048),(r*1.03,h-.01),(r*.98,h),(r*.3,h+.006),(0,h+.007)] if lid else [(r*1.0,h-.045),(r*.93,h-.045),(r*.92,h-.12),(0,h-.12)]),(x,y,z),16,t,dens=.7)
    for yy in (h*.2,h*.62): lathe('bronze',[(r*.98,yy-.007),(r*1.0,yy-.006),(r*1.0,yy+.006),(r*.98,yy+.007)],(x,y,z),16,(1,.85,.6),dens=.3)
    if not lid:
        for i in range(6): a=i*1.047+.3; rr=.027; lathe('stucco',[(rr,h-.13),(rr,h+rnd.uniform(-.03,.035)),(rr*.4,h-.032),(0,h-.032)],(x+math.cos(a)*r*.6,y,z+math.sin(a)*r*.6),8,vary(PAPYRUS,.12),dens=.3)
    else:
        a0=rnd.uniform(.6,1.4); P=[(x+math.cos(a0)*r*1.01,y+h-.03,z+math.sin(a0)*r*1.01),(x+math.cos(a0)*r*1.05,y+h*.55,z+math.sin(a0)*r*1.05),(x+math.cos(a0+.5)*r*1.05,y+h*.35,z+math.sin(a0+.5)*r*1.05),(x+math.cos(a0+1)*r*1.05,y+h*.55,z+math.sin(a0+1)*r*1.05),(x+math.cos(a0+1)*r*1.01,y+h-.03,z+math.sin(a0+1)*r*1.01)]
        for p,q in zip(P,P[1:]): rope(p,q,.005,0,'leather',(.5,.4,.35),1,4)
def lying(x,y,z,n,L=.27,r=.03,rot=0.):
    """A small heap of rolls lying on a shelf, seen from the side."""
    row=0; m=n; yy=y
    while m>0:
        for i in range(m): roll(x,yy,z+(i-(m-1)/2)*2*r,L*rnd.uniform(.9,1.05),r,rot+rnd.uniform(-.05,.05),PAPYRUS)
        yy+=1.74*r; m-=1
def press(w,h,d,order):
    """Book press: panelled doors below, open holes above, a cornice on top. order names what each bay holds."""
    F=d/2; n=len(order); bw=w/n; W_=(.5,.33,.235); D2=tuple(c*.86 for c in W_); LO=.8; UP=2.13; zf=F-.05
    box('wood_fine',(-w/2,0,-F),(w/2,.09,F),.014,D2,0,('-y','-z')); box('wood_fine',(-w/2+.012,.09,-F),(w/2-.012,LO-.04,F-.035),.004,W_,1,('-y','-z','+y'))
    box('wood_fine',(-w/2-.012,LO-.04,-F),(w/2+.012,LO,F+.016),.014,vary(W_,.05),0,('-z',)); box('wood_fine',(-w/2,LO-.065,-F),(w/2,LO-.04,F),.01,D2,0,('-z','+y'))
    flat('wood_boards',(-w/2+.02,LO,-F+.02),E1,E2,w-.04,UP-LO,(rnd.uniform(0,2),0),(.24,.17,.13),dens=.35)
    for i in range(n+1):
        x=min(max(-w/2+i*bw,-w/2+.025),w/2-.025); box('wood_fine',(x-.022,LO,-F),(x+.022,UP,F-.045),.004,vary(W_,.08),1,('-z','-y','+y')); q=.034 if 0<i<n else .025
        box('wood_fine',(x-q,LO,F-.05),(x+q,UP,F-.026),.006,vary(W_,.08),1,('-z','-y','+y')); box('wood_fine',(x-q-.008,LO,F-.05),(x+q+.008,LO+.055,F-.014),.007,vary(W_,.08),0,('-z','-y')); box('wood_fine',(x-q-.008,UP-.05,F-.05),(x+q+.008,UP,F-.014),.007,vary(W_,.08),0,('-z','+y'))
        if i<n:
            a0,a1=-w/2+i*bw+(.03 if i else .02),-w/2+(i+1)*bw-(.03 if i<n-1 else .02); mid=(a0+a1)/2
            for s,(a,b) in ((-1,(a0,mid-.002)),(1,(mid+.002,a1))): # two leaves
                y0,y1=.105,LO-.075; B=lambda lo,hi,al,z,bv=.005:box('wood_fine',(*lo,F-.038),(*hi,z),bv,vary(W_,.09),al,('-z',),dens=.6); e=.055
                B((a,y0),(a+e,y1),1,F-.006); B((b-e,y0),(b,y1),1,F-.006); B((a+e,y0),(b-e,y0+.065),0,F-.007); B((a+e,y1-.065),(b-e,y1),0,F-.007); B((a+e+.012,y0+.078),(b-e-.012,y1-.078),1,F-.014,.016)
                c=b-.028 if s<0 else a+.028; lathe('bronze',[(0,.02),(.01,.018),(.013,.008),(.009,.004),(.019,.002),(.02,0)],(0,0,0),10,(1.1,1,.85),axis=lambda p,c=c:(c+p[0],.44+p[2],F-.006+p[1]),dens=.25)
            x0,x1=a0+.002,a1-.002; kind=order[i]
            if kind=='x': lattice(x0,LO,x1-x0,UP-LO,-F+.06,zf-.012,W_)
            elif kind=='o': pigeon(x0,LO,x1-x0,UP-LO,-F+.06,zf-.012,W_)
            else: # shelves for boxes and boards
                hh=(UP-LO); Y=[LO,LO+hh*.36,LO+hh*.7]
                for y in Y[1:]: box('wood_fine',(x0,y-.018,-F+.02),(x1,y,zf),.004,vary(W_,.1),0,('-z','-x','+x'),dens=.5)
                capsa(x0+.15,LO,.0,.118,.33); capsa(x0+.41,LO,-.02,.105,.29,(.62,.5,.45),lid=rnd.random()<.6); tablets(x1-.13,LO,.04,6,.15); tablets(x1-.14,LO+.08,.03,4,-.2)
                lying(x0+.2,Y[1],.0,3,.3,.032); tablets(x0+.52,Y[1],.05,rnd.randint(5,9),.1); capsa(x1-.14,Y[1],0,.11,.3,(.95,.7,.55))
                capsa(x0+.13,Y[2],0,.1,.27,(.55,.5,.5)); lying(x1-.27,Y[2],.0,4,.31,.03,.06)
    box('wood_fine',(-w/2,UP,-F),(w/2,UP+.05,F-.02),.004,vary(W_,.05),0,('-z','+y')); box('bronze',(-w/2+.01,UP+.018,F-.03),(w/2-.01,UP+.032,F-.016),.003,(1,.85,.6),0,('-z',),dens=.3)
    pr=[(-.02,0),(0,0),(0,.02),(.012,.03),(.016,.06),(.04,.095),(.05,.1),(.05,.135),(.066,.15),(.07,.19),(.07,.2),(.0,.22),(-.1,.22)]; zz=F-.022; sweep('wood_fine',[(w/2,UP+.05,-F),(w/2,UP+.05,zz),(-w/2,UP+.05,zz),(-w/2,UP+.05,-F)],pr,tint=W_)
    m=round(w/.085); [box('wood_fine',(-w/2+(i+.5)*w/m-.02,UP+.106,zz),(-w/2+(i+.5)*w/m+.02,UP+.143,zz+.064),.003,D2,0,('-z','+y'),dens=.25) for i in range(m)]
    flat('wood_fine',(-w/2-.02,h-.004,F),E1,(0,0,-1),w+.04,d,(0,0),D2,dens=.4)

ORDERS=iter((['x','o','s','x','x','s','o'],['o','x','s'],['x','s','o','x']))
for w,h,d,p in each('books'):
    o=next(ORDERS); press(w,h,d,o)
    if w>5: capsa(-w/2+.4,h,.02,.13,.34); capsa(-w/2+.72,h,-.05,.11,.29,(.6,.5,.45)); lying(.6,h,.0,4,.42,.035,.1); pot('jar',w/2-.5,h,0,.85); capsa(w/2-1.2,h,.02,.13,.33,(.9,.65,.5)); capsa(1.6,h,-.04,.12,.32,(.55,.48,.45))
    elif w>3: capsa(-1.2,h,0,.13,.34); lying(.2,h,.02,3,.42,.035,-.08); capsa(1.3,h,-.02,.12,.3,(.62,.5,.45)); capsa(1.58,h,.05,.1,.26)
    else: pot('jug',-.9,h,0,1.4,(1,1,1),'bronze',20); capsa(.6,h,0,.125,.33); capsa(.92,h,.03,.105,.27,(.6,.5,.45))

# ---------------------------------------------------------------- library: floor, ceiling, furniture
x0,z0,x1,z1=edges('library'); hx,hz=64,33.5
q=carpet_floor('library',None,rim=.55,border=.5,f=lambda r,a,l:(r/l*round(l/.25)*.25,1-a/.5)); P=(hx+9.1,hz+38.7,hx+12.9,hz+41.9); R=grow(P,.24)
for a in ((q[0],q[1],R[0],q[3]),(R[2],q[1],q[2],q[3]),(R[0],q[1],R[2],R[1]),(R[0],R[3],R[2],q[3])): pave('mosaic_white',a,0,(.93,.9,.84))
ringfloor('mosaic_wave',R,P,0,lambda r,a,l:(r/l*round(l/.96),1-a/.24)); w,d=P[2]-P[0],P[3]-P[1]; flat('sectile',(P[0],0,P[3]),E1,(0,0,-1),w,d,(.3-(w/2)%1.2,.3-(d/2)%1.2),(.86,.84,.8))
chips(grow(q,-.1),420,R)
cornice('library',3.78,CORN2)
for i in range(5): # painted main beams on the cornice, smaller joists above them
    c=x0+1+2*i; t=vary((.5,.33,.25),.08); box('wood_beam',(c-.13,3.905,z0),(c+.13,4.2,z1),.014,t,2,('+y','-z','+z')); box('stucco',(c-.075,3.898,z0+.09),(c+.075,3.91,z1-.09),.003,(.17,.3,.35),2,('+y',),dens=.5)
    for s in (-1,1): box('wood_fine',(c+s*.13-.012,3.96,z0),(c+s*.13+.012,3.985,z1),.005,(.8,.5,.2),2,('-z','+z'),dens=.4)
    for j in range(15): z=z0+.45+j*(z1-z0-.9)/14; m=8; Q=[(c+.045*math.cos(a)*(1 if b%2 else .62),3.8955,z+.045*math.sin(a)*(1 if b%2 else .62)) for b in range(2*m) for a in (b/m*math.pi,)]; ch=k.chart(Z,.09,.09,.4); k.poly(Z,'stucco',Q,[(a[0],a[2]) for a in Q],[(ch,a[0]-c+.045,a[2]-z+.045) for a in Q],(.95,.66,.27) if j%2 else (.75,.2,.13),(0,-1,0))
n=19
for i in range(n): c=z0+(z1-z0)*(i+.5)/n; box('wood_beam',(x0,4.08,c-.05),(x1,4.2,c+.05),.01,vary((.52,.33,.24),.12),0,('+y','-x','+x'),dens=.8)
for p in props('lampstand'): lampstand(p['at'][0],p['at'][2])
def openroll(x,y,z,rot=0,mid=.44,wd=.25):
    """A book lying open: flat in the middle, still rolled at both ends, with three columns of writing."""
    with here(x,z,rot,y):
        ch=k.chart(Z,mid+.1,wd); r=.021; prof=[(-mid/2-.0,.002)]+[(-mid/2+t*mid,.0025+.006*abs(2*t-1)**4) for t in (.05,.15,.3,.5,.7,.85,.95)]+[(mid/2,.002)]
        prof=[(a,.003+.012*max(0,abs(a)/(mid/2)-.72)**2*13) for a,b in prof]
        for (a,ya),(b,yb) in zip(prof,prof[1:]): q=[(a,ya,wd/2),(b,yb,wd/2),(b,yb,-wd/2),(a,ya,-wd/2)]; k.poly(Z,'stucco',q,[(p[0]/.6,p[2]/.6) for p in q],[(ch,p[0]+mid/2,p[2]+wd/2) for p in q],PAPYRUS,E2,True,True)
        for s in (-1,1): lathe('stucco',[(0,-wd/2-.002),(r*.4,-wd/2+.002),(r,-wd/2-.003),(r,wd/2+.003),(r*.4,wd/2-.002),(0,wd/2+.002)],(0,0,0),12,PAPYRUS,axis=lambda p,s=s:(s*(mid/2+.012)+p[0],r+p[2],p[1]),dens=.6); rope((s*(mid/2+.012),r,-wd/2-.03),(s*(mid/2+.012),r,wd/2+.03),.006,0,'wood_fine',DARK,1,6)
        for c in range(3):
            for i in range(15): a=-.155+c*.108; flat('linen',(a,.0046,-wd/2+.03+i*.0132),E1,(0,0,-1),.088*rnd.choice((1,1,.95,.9,.6 if i>12 else 1)),.0042,(0,0),(.2,.13,.09),dens=.2)
        for a,b in ((-.17,-.095),(.17,-.09),(-.165,.1),(.172,.095)): box('marble',(a-.018,.004,b-.018),(a+.018,.026,b+.018),.008,(.2,.17,.15),0,('-y',),dens=.6)
for w,h,d,p in each('desk'): # carved ends joined by a stretcher, a moulded top with an inlaid line
    T=(.52,.34,.24); box('wood_fine',(-w/2,h-.035,-d/2),(w/2,h,d/2),.01,T,0,dens=1.3); box('wood_fine',(-w/2+.02,h-.055,-d/2+.02),(w/2-.02,h-.035,d/2-.02),.009,vary(T,.05),0); box('wood_fine',(-w/2+.1,h-.13,-d/2+.1),(w/2-.1,h-.055,d/2-.1),.006,tuple(c*.88 for c in T),0)
    for r0,r1 in ((.05,.058),):
        for a,b in (((-w/2+r0,d/2-r1),(w/2-r0,d/2-r0)),((-w/2+r0,-d/2+r0),(w/2-r0,-d/2+r1)),((-w/2+r0,-d/2+r1),(-w/2+r1,d/2-r1)),((w/2-r1,-d/2+r1),(w/2-r0,d/2-r1))): flat('bronze',(a[0],h+.0008,b[1]),E1,(0,0,-1),b[0]-a[0],b[1]-a[1],(0,0),(1.1,.95,.7),dens=.4)
    half=[(.0,.05),(.17,.05),(.2,.0),(.36,.0),(.385,.035),(.375,.075),(.33,.1),(.285,.14),(.25,.21),(.255,.29),(.3,.37),(.35,.43),(.375,.5),(.36,.56),(.315,.59),(.27,.575),(.262,.54),(.285,.52),(.3,.545),(.32,.525),(.31,.48),(.27,.46),(.25,.5),(.24,.56),(.26,.61),(.33,.63),(.0,.63)]
    out=[(a,b) for a,b in half[1:-1]]+[(-a,b) for a,b in half[1:-1]][::-1]
    for s in (-1,1): slab('wood_fine',out,(s*(w/2-.33)-.035,0,0),(0,0,-1),E2,.07,vary(T,.06),.01); box('wood_fine',(s*(w/2-.33)-.05,.6,-d/2+.13),(s*(w/2-.33)+.05,h-.12,d/2-.13),.01,T,2)
    box('wood_fine',(-w/2+.36,.21,-.045),(w/2-.36,.27,.045),.012,T,0); [lathe('wood_fine',[(.03,.27),(.022,.29),(.034,.33),(.04,.38),(.028,.43),(.022,.48),(.034,.52),(.03,.56),(.04,.6),(.04,h-.12)],(a,0,0),12,T,dens=.6) for a in (-.36,0,.36)]
    openroll(.02,h,.2,.06); tablet(.52,h,.26,-.35,ink=True); tablet(.55,h+.0,.02,.2,(.45,.1,.07)); tablets(-.86,h,-.25,7,.25); tablets(-.68,h,-.36,5,-.1); lying(.72,h,-.3,3,.29,.03,.12); lying(-.6,h,.3,1,.27,.027,.5); capsa(-.42,h,-.33,.1,.27,(.85,.65,.5),lid=False)
    lathe('bronze',[(0,.002),(.03,0),(.032,.006),(.03,.012),(.034,.02),(.034,.055),(.036,.06),(.03,.062),(.02,.058),(.016,.05),(0,.05)],(.4,h,-.06),18,(1.1,1,.8)); lathe('leather',[(0,.045),(.017,.046)],(.4,h,-.06),10,(.04,.03,.03),dens=.3)
    rope((.41,h+.05,-.058),(.47,h+.17,-.1),.0032,0,'straw',(.85,.7,.45),1,5); rope((.31,h+.004,.06),(.33,h+.004,.24),.0032,0,'straw',(.8,.62,.4),1,5); box('bronze',(.355,h,.3),(.365,h+.004,.42),.001,(1.2,1,.7),2)
    lathe('bronze',[(.05,0),(.052,.01),(.03,.02),(.012,.035),(.01,.16),(.018,.17),(.012,.18),(.045,.2),(.05,.205),(0,.203)],(-.12,h,-.3),16,(1.1,1,.85)); oillamp(-.12,h+.205,-.3,.6,(.7,.6,.5))
for w,h,d,p in each('pillar'):
    T=(.42,.2,.17); box('marble',(-w/2,0,-d/2),(w/2,.1,d/2),.012,STONE); box('marble',(-w/2+.03,.1,-d/2+.03),(w/2-.03,.15,d/2-.03),.02,STONE); box('marble',(-w/2+.055,.15,-d/2+.055),(w/2-.055,h-.12,d/2-.055),.008,T,1); box('marble',(-w/2+.03,h-.12,-d/2+.03),(w/2-.03,h-.06,d/2-.03),.022,STONE); box('marble',(-w/2,h-.06,-d/2),(w/2,h,d/2),.01,STONE)
for i,(w,h,d,p) in enumerate(each('chest')):
    chest(w,h,d)
    if i==0: pillow(.5,.11,.42,h,'wool',(.55,.17,.13)); lying(.38,h,.0,2,.36,.03,1.2)
    else: folded(.42,.36,3,h,((.3,.42,.44),(.8,.6,.32),(.9,.85,.75))); capsa(-.38,h,0,.11,.29,(.7,.55,.45))
def carpet(x0,z0,x1,z1,field,bands,y=.005):
    """A woven rug: plain field, striped ends along x, a knotted fringe."""
    W=x1-x0; pave('wool',(x0,z0,x1,z1),y,field); RC=len(k.charts)-1
    for a,b,t in bands:
        for f in (lambda q:z0+q,lambda q:z1-q): u,v=sorted((f(a),f(b))); pave('wool',(x0,u,x1,v),y+(.0075 if any(p<a and b<q for p,q,_ in bands) else .004),t,dens=.5)
    for i in range(round(W/.29)): # rows of woven lozenges
        for j in range(round((z1-z0-1.3)/.32)):
            a,b=x0+(i+.5)*W/round(W/.29),z0+.65+(j+.5)*(z1-z0-1.3)/round((z1-z0-1.3)/.32)
            for s_,t in ((.075,(.86,.66,.36)),(.05,field),(.026,(.2,.3,.36))): h_=y+.0035+(.075-s_)*.14; q=[(a-s_,h_,b),(a,h_,b+s_*1.25),(a+s_,h_,b),(a,h_,b-s_*1.25)]; k.poly(Z,'wool',q,[(p[0]/.42,p[2]/.42) for p in q],[(RC,p[0]-x0,z1-p[2]) for p in q],t,E2)
    n=int(W/.035); ch=k.chart(Z,W,.1,.4)
    for s,ze in ((-1,z0),(1,z1)):
        for i in range(n): a=x0+(i+.5)*W/n; j=rnd.uniform(-.008,.008); q=[(a-.009,y,ze),(a+.009,y,ze),(a+.004+j,.002,ze+s*.055),(a-.004+j,.002,ze+s*.055)]; k.poly(Z,'wool',q,[(p[0]/.42,p[2]/.42) for p in q],[(ch,p[0]-x0,.05) for p in q],(.9,.78,.58),E2)
carpet(hx+13.45,hz+39.6,hx+15.2,hz+42.9,(.46,.12,.1),((.08,.12,(.86,.66,.36)),(.15,.3,(.16,.24,.3)),(.2,.25,(.86,.66,.36)),(.33,.37,(.86,.66,.36)),))
# the wide window to the court: a marble frame, two small columns, shutters folded back in the library
OP=next(o for o in SH['openings'] if abs(o['rect'][0]-(hx+15.45))<.02 and (o.get('sill') or 0)>.5); SH['openings'].remove(OP); wx,wz,wt,wl=OP['rect']; ws,wh=OP['sill'],OP['head']
for f,sg,tn in ((wx,-1,(1,.97,.9)),(wx+wt,1,(.95,.88,.76))):
    n_=(sg,0,0); o=(f,0,wz); frame('marble' if sg<0 else 'stucco',o,E3,n_,wl,wh,ARCH,tn,ws); pp=[(f,wh+.2,wz-.2),(f,wh+.2,wz+wl+.2)]; pp=pp if sg>0 else pp[::-1]; pp=pp if D((pp[1][2]-pp[0][2],0,0),n_)>0 else pp[::-1]; sweep('marble' if sg<0 else 'stucco',pp,CAPP,tint=tn,ends=True); q=sorted((f-sg*.02,f+sg*.11)); box('marble',(q[0],ws-.05,wz-.24),(q[1],ws+.012,wz+wl+.24),.012,STONE,2)
for i in (1,2):
    z=wz+wl*i/3; xx=wx+wt/2; hh=wh-ws; box('marble',(xx-.085,ws,z-.085),(xx+.085,ws+.05,z+.085),.008,STONE,0,('-y',))
    lathe('marble',[(.08,.05),(.084,.065),(.08,.082),(.064,.09),(.064,.098),(.074,.11),(.07,.128),(.06,.135)],(xx,ws,z),20,STONE,dens=.7); lathe('marble',[(.06,.135),(.059,.6),(.056,1.2),(.052,1.8),(.051,hh-.2)],(xx,ws,z),40,(.9,.6,.5),lambda t,j:1-.07*abs(math.sin(t*6))**.8,dens=.8)
    lathe('marble',[(.051,hh-.2),(.058,hh-.195),(.058,hh-.185),(.053,hh-.18),(.056,hh-.13),(.085,hh-.075),(.09,hh-.06)],(xx,ws,z),20,STONE,lambda t,j:1+(.1*abs(math.cos(t*4)) if j>=4 else 0),dens=.7); box('marble',(xx-.1,wh-.06,z-.1),(xx+.1,wh,z+.1),.01,STONE,0,('+y',))
for s in (-1,1): # shutters, two leaves each side
    for e in (0,1):
        a=(wz-.24-.02-.38*(e+1)) if s<0 else (wz+wl+.24+.02+.38*e); b=a+.37; X_=lambda q,e=e:wx-.012-q[2]-.004*e; T=lambda q:(wx-.014-q[2],q[1],q[0])
        for lo,hi,al in (((a,ws),(a+.06,wh),1),((b-.06,ws),(b,wh),1),((a+.06,ws),(b-.06,ws+.09),0),((a+.06,wh-.09),(b-.06,wh),0),((a+.06,(ws+wh)/2-.04),(b-.06,(ws+wh)/2+.04),0)): box('wood_fine',(*lo,0),(*hi,.032),.005,vary((.5,.33,.235),.08),al,('-z',),turn=T,dens=.7)
        for u,v in ((ws+.1,(ws+wh)/2-.05),((ws+wh)/2+.05,wh-.1)): box('wood_fine',(a+.068,u,0),(b-.068,v,.022),.014,vary((.5,.33,.235),.08),1,('-z',),turn=T,dens=.7)

# ---------------------------------------------------------------- light court
x0,z0,x1,z1=edges('lightcourt'); TRAV=(.72,.62,.49); pave('dirt',grow(edges('lightcourt'),.1),-.075,(.4,.35,.3),dens=.3)
def slabs(r,along,step):
    L=(r[2]-r[0]) if along=='x' else (r[3]-r[1]); n=round(L/step); C=[0]+sorted((i+rnd.uniform(-.14,.14))/n for i in range(1,n))+[1]
    for u,v in zip(C,C[1:]):
        g=.004; q=(r[0]+L*u+g,r[1]+g,r[0]+L*v-g,r[3]-g) if along=='x' else (r[0]+g,r[1]+L*u+g,r[2]-g,r[1]+L*v-g); y=rnd.uniform(-.004,.003); box('marble',(q[0],-.03,q[1]),(q[2],y,q[3]),.009,vary(TRAV,.16),0,('-y',),dens=.9)
A,G,B=.4,.64,1.35
for a,b,st in ((-.025,A+.012,.85),(G-.012,B,.95)): # the stone runs under the wall foot and under the gutter's lips
    slabs((x0+a,z0+a,x1-a,z0+b),'x',st); slabs((x0+a,z1-b,x1-a,z1-a),'x',st); slabs((x0+a,z0+b,x0+b,z1-b),'z',st); slabs((x1-b,z0+b,x1-a,z1-b),'z',st)
sweep('marble',ring_in(x0+A,z0+A,x1-A,z1-A,0),[(.24,-.006),(.22,-.006),(.205,-.03),(.17,-.05),(.12,-.058),(.07,-.05),(.035,-.03),(.02,-.006),(0,-.006)],True,(.62,.56,.47))
g=(x0+B,z0+B,x1-B,z1-B); CX,CZ=hx+21.4,hz+40; pave('gravel',g,.002,(1.3,1.14,.9)); GC=len(k.charts)-1
lathe('marble',[(1.2,-.01),(1.2,.016),(1.185,.024),(.0,.026)],(CX,0,CZ),28,TRAV); lathe('marble',[(.93,.02),(.93,.04),(.915,.048),(.0,.05)],(CX,0,CZ),28,(.9,.84,.74))
for i in range(4): z=z0+B+.12+i*.5; box('marble',(CX-.42+rnd.uniform(-.03,.03),-.02,z),(CX+.42+rnd.uniform(-.03,.03),.012,z+.4),.012,vary(TRAV,.08),0,('-y',))
for i in range(130): # fallen leaves
    a=rnd.uniform(g[0]+.1,g[2]-.1) if i%3 else rnd.gauss(hx+24.6,.9); b=rnd.uniform(g[1]+.1,g[3]-.1) if i%3 else rnd.gauss(hz+42.2,.7)
    if not(g[0]<a<g[2] and g[1]<b<g[3]) or math.hypot(a-CX,b-CZ)<1.25: continue
    t=rnd.uniform(0,6.28); l,w=rnd.uniform(.03,.055),rnd.uniform(.009,.017); c,s=math.cos(t),math.sin(t); q=[(a+c*u-s*v,.006+h_,b+s*u+c*v) for u,v,h_ in ((-l,0,.0),(0,-w,.008),(l,0,.004),(0,w,.008))]; k.poly(Z,'leather',q,[(p[0],p[2]) for p in q],[(GC,p[0]-g[0],g[3]-p[2]) for p in q],vary(rnd.choice(((1.0,.85,.35),(.8,.5,.25),(.6,.75,.35),(.9,.65,.3))),.15),E2)
cornice('lightcourt',3.55,CORN2,(1,.92,.8)); sweep('stucco',ring_in(x0,z0,x1,z1,4.96),[(0,0),(.012,.002),(.012,.05),(0,.052)],True,(.5,.14,.1))
eaves((x0+.5,z0+.5,x1-.5,z1-.5),5.43,.38)
for a in ((x0,z0,x1,z0+.62),(x0,z1-.62,x1,z1),(x0,z0+.62,x0+.62,z1-.62),(x1-.62,z0+.62,x1,z1-.62)): flat('wood_boards',(a[0],5.345,a[1]),E1,E3,a[2]-a[0],a[3]-a[1],(a[0],a[1]),(.6,.5,.42))
for ax,lo,hi in (('x',x0+.3,x1-.3),('z',z0+.3,z1-.3)): # rafter ends
    n=round((hi-lo)/.62)
    for i in range(n+1):
        c=lo+(hi-lo)*i/n
        for s in (0,1):
            t=vary(DARK,.15); u,v=((z0,z0+.5) if s==0 else (z1-.5,z1)) if ax=='x' else ((x0,x0+.5) if s==0 else (x1-.5,x1))
            if ax=='x': box('wood_beam',(c-.04,5.235,u),(c+.04,5.345,v),.008,t,2,('+y',),dens=.5)
            else: box('wood_beam',(u,5.235,c-.04),(v,5.345,c+.04),.008,t,0,('+y',),dens=.5)
for w,h,d,p in each('labrum'): # wide shallow basin on a fluted foot
    R=w/2; M=(.95,.9,.82); fl=lambda t,i:1-.09*abs(math.sin(t*10))**.7
    box('marble',(-.3,0,-.3),(.3,.09,.3),.014,M,0,('-y',)); lathe('marble',[(.28,.09),(.285,.11),(.27,.135),(.235,.145),(.235,.155),(.255,.175),(.25,.2),(.215,.215)],(0,0,0),32,M); lathe('marble',[(.215,.215),(.185,.25),(.165,.33),(.155,.42),(.16,.5),(.185,.55)],(0,0,0),80,M,fl); lathe('marble',[(.185,.55),(.205,.56),(.21,.58),(.19,.595)],(0,0,0),32,M)
    lathe('marble',[(.19,.595),(.3,.62),(.46,.67),(.6,.74),(.685,.81),(.7,.84),(.735,.85),(R,.868),(R,.89),(.735,h),(.7,.895),(.67,.86),(.64,.83)],(0,0,0),48,M,lambda t,i:1+(.018*math.cos(t*24) if 1<=i<=4 else 0),dens=1.2); lathe('marble',[(.665,.853),(0,.853)],(0,0,0),40,(.1,.2,.19),dens=.8)
    lathe('bronze',[(.05,.84),(.05,.87),(.03,.88),(.022,.9),(.03,.92),(.045,.95),(.047,.98),(.035,1.02),(.015,1.05),(0,1.056)],(0,0,0),16,(.6,.8,.65),lambda t,i:1+(.1*math.cos(t*8+i*3.14) if i>=4 else 0))
for w,h,d,p in each('marblebench'):
    M=(.93,.87,.77); box('marble',(-w/2,h-.075,-d/2),(w/2,h,d/2),.016,M,0); box('marble',(-w/2+.04,h-.11,-d/2+.04),(w/2-.04,h-.075,d/2-.03),.014,M,0)
    leg=[(-.17,0),(.17,0),(.19,.03),(.175,.07),(.13,.1),(.11,.16),(.12,.22),(.165,.28),(.175,.34),(-.18,.34),(-.18,.07)]
    for s in (-1,0,1): slab('marble',leg,(s*(w/2-.3)-.05,0,0),(0,0,-1),E2,.1,M,.012)
    with here(-.62,0): folded(.42,.34,1,h,((.3,.42,.46),),('wool',),.04)
    lying(.05,h,.05,1,.27,.026,.5); pot('jug',.75,h,0,1.05,(1.1,1,.8),'bronze',20)
for a,b in ((19.4,35.86),(23.3,35.86),(26.52,38.2),(26.52,41.8),(18.6,44.14),(24.2,44.14)): hanging_lamp(hx+a,2.35,hz+b,5.3)
bracket(hx+11.1,1.78,hz+35.51,'+z',always=False)
finish()
