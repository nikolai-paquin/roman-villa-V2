"""The terrace garden west of the house: raked walks, four beds behind clipped box, a fountain in the middle, and along the edge above the vineyard a parapet with six little dove towers and a flight of twenty steps."""
from garden import *
handmade(); lightmap(768); rnd.seed(57)
X0,X1,Z0,Z1=110.1,141.2,34.,78.; MARB=(.8,.735,.62); STEPC=(.8,.73,.62); BRZ=(1.05,.92,.66); PAR=[(111.8,36,9,14.6),(128,36,9.6,14.6),(111.8,61.4,9,14.6),(128,61.4,9.6,14.6)]
# ---------------------------------------------------------------- ground
GRASS=lambda x,z:mul(mix((.8,.88,.64),(1.12,1.0,.62),clamp(fbm(x,z,2.6,5)*1.8-.35)),.84+.3*noise(x,z,.9,6)); SOIL=lambda x,z:mul((.95,.9,.84),.76+.45*fbm(x,z,1.2,3)); GRIT=lambda x,z:mul(mix((1.36,1.14,.84),(1.02,.8,.56),clamp(fbm(x,z,1.5,11)*2.1-.7)),.84+.3*fbm(x,z,.7,12))
bed=lambda x,z:max(inside((a+.5,b+.5,w-1,d-1),x,z) for a,b,w,d in PAR); pool=lambda x,z:inside((122.15,53.85,4.3,4.3),x,z); flat_=lambda x,z:gentle(x,z)*clamp(min(x-110.1,140.2-x)/1.2,0,1)
for r in ((110.1,34,1.4,44),(111.5,54.4,7.5,3.2),(129.6,54.4,10.6,3.2),(122.7,34,3.2,17),(122.7,61,3.2,17)): ground(r,[('walk',None,GRIT)],lambda x,z:flat_(x,z)*.5+.002,.75,.55)
ground((119,51,10.6,10),[(None,pool,0),('walk',None,GRIT)],lambda x,z:gentle(x,z)*.5+.002,.75,.55)
for r in ((111.5,34,11.2,17),(111.5,51,7.5,3.4),(125.9,34,14.3,17),(129.6,51,10.6,3.4),(111.5,61,11.2,17),(111.5,57.6,7.5,3.4),(125.9,61,14.3,17),(129.6,57.6,10.6,3.4)): ground(r,[('loam',bed,SOIL),('lawn',None,GRASS)],flat_,.8,.5)
for i,P in enumerate((((111.5,34.03),(111.5,54.4),(119,54.4),(119,51),(122.7,51),(122.7,34.03)),((125.9,34.03),(125.9,51),(129.6,51),(129.6,54.4),(140.18,54.4)),((111.5,77.97),(111.5,57.6),(119,57.6),(119,61),(122.7,61),(122.7,77.97)),((125.9,77.97),(125.9,61),(129.6,61),(129.6,57.6),(140.18,57.6)))): edgetiles(list(P),seed=i,h=.06)
for i,b in enumerate(b for b in SH['leafy']['boxes'] if b['kind']=='hedge' and b['at'][0]>111): (x,_,z),(w,h,d)=b['at'],b['size']; twigs(x,z,w-.16 if w>d else w,.66,d-.16 if d>w else d,i)
for i,(x,z,w,d) in enumerate(PAR): lattice([(x+2.25,z+2.65),(x+w-2.25,z+2.65),(x+w-2.25,z+d-2.65),(x+2.25,z+d-2.65)],.46,.21,seed=i)
# ---------------------------------------------------------------- the fountain
def fountain():
    a,b,s=122.1,53.8,4.4; e=a+s; f=b+s; q=.35; M=mul(MARB,.96)
    sweep('marble',ring_out(a+.05,b+.05,e-.05,f-.05,0),[(0,-.02),(.05,-.02),(.05,.06),(.04,.08),(.02,.092),(.012,.105),(0,.12),(0,.3),(.012,.318),(.02,.33),(.036,.35),(.05,.375),(.05,.4)],True,M,dens=.9)
    for i in range(4): # panels in low relief on its four sides
        for j in range(3):
            with here((a+e)/2,(b+f)/2,i*math.pi/2): c=(j-1)*1.36; z=s/2-.05; [box('marble',p,r,.006,mul(M,1.03),0,('-z',),dens=.7) for p,r in (((c-.58,.145,z),(c+.58,.16,z+.012)),((c-.58,.265,z),(c+.58,.28,z+.012)),((c-.58,.16,z),(c-.565,.265,z+.012)),((c+.565,.16,z),(c+.58,.265,z+.012)))]
    for i in range(4): # the rim, mitred at the corners
        for j in range(3):
            t0,t1=-s/2-.03+(s+.06)*j/3,-s/2-.03+(s+.06)*(j+1)/3
            with here((a+e)/2,(b+f)/2,i*math.pi/2):
                zi,zo=s/2-q-.02,s/2+.03; L0=(zi if 0 else -zi) if j==0 else t0; L1=zi if j==2 else t1; t=vary(MARB,.08); g=.002; O=[(t0+g*(j>0),zo),(t1-g*(j<2),zo),(L1-g*(j<2),zi),(L0+g*(j>0),zi)]; slab('marble',O,(0,.4,0),E1,E3,.1,t,.018,dens=.9) if 0 else None; ch=lib.k.chart(Z,t1-t0,q+.35,.9); H=[(zo-.02,.5),(zo-.004,.492),(zo,.475),(zo,.42),(zo-.012,.4)]; T=lambda x_,y_:mul(t,.8+.36*fbm(x_+i*7,y_,.5,3))
                XL=lambda z_:-z_ if j==0 else O[0][0]; XR=lambda z_:z_ if j==2 else O[1][0]; P=[(XL(zo-.02),zo-.02,.5),(XR(zo-.02),zo-.02,.5),(XR(zi+.015),zi+.015,.5),(XL(zi+.015),zi+.015,.5)]; poly('marble',[(p,y,z) for p,z,y in P],[(p/1.6,z/1.6) for p,z,y in P],[(ch,p-t0,zo-z) for p,z,y in P],[T(p,z) for p,z,y in P],E2)
                for (z0,y0),(z1,y1) in zip(H,H[1:]): poly('marble',[(XL(z0),y0,z0),(XR(z0),y0,z0),(XR(z1),y1,z1),(XL(z1),y1,z1)],[(O[0][0]/1.6,y0),(O[1][0]/1.6,y0),(O[1][0]/1.6,y1),(O[0][0]/1.6,y1)],[(ch,O[0][0]-t0,.4+.5-y0),(ch,O[1][0]-t0,.4+.5-y0),(ch,O[1][0]-t0,.4+.5-y1),(ch,O[0][0]-t0,.4+.5-y1)],t,(0,y0-y1 if 0 else .3 if z0<z1 else 0,1))
                poly('marble',[(XL(zi+.015),.5,zi+.015),(XR(zi+.015),.5,zi+.015),(XR(zi),.42,zi),(XL(zi),.42,zi)],[(0,0),(1,0),(1,.1),(0,.1)],[(ch,O[3][0]-t0,.36),(ch,O[2][0]-t0,.36),(ch,O[2][0]-t0,.45),(ch,O[3][0]-t0,.45)],mul(t,.9),(0,.2,-1))
    i0,j0,i1,j1=a+q,b+q,e-q,f-q; W_=i1-i0
    for i in range(4): # inside: a band of sea waves in mosaic, below it blue plaster with a green line where the water stands
        with here((a+e)/2,(b+f)/2,i*math.pi/2):
            z=W_/2; ch=lib.k.chart(Z,W_,.9,.9); n=6
            for y0,y1,mat in ((.12,.42,'mosaic_wave'),(-.4,-.12,'stucco'),(-.12,.0,'stucco'),(.0,.12,'stucco')):
                for k_ in range(n): p0,p1=-W_/2+W_*k_/n,-W_/2+W_*(k_+1)/n; Q=[(p1,y0),(p0,y0),(p0,y1),(p1,y1)]; poly(mat,[(p,y,z) for p,y in Q],[(-p/1.2333,(y-.12)/.3*.996+.002) if mat=='mosaic_wave' else (p/1.4,y/1.4) for p,y in Q],[(ch,p+W_/2,y+.4) for p,y in Q],(1,1,1) if mat=='mosaic_wave' else [mix((.25,.47,.6),(.42,.5,.34),clamp(1-abs(y+.02)/.1)*.7+.25*noise(p+i*4,y,.4,5)) for p,y in Q],(0,0,-1))
    ground((i0,j0,W_,W_),[('mosaic_sea',None,lambda x,z:mul((.8,.95,.95),.75+.4*fbm(x,z,.9,8)))],lambda x,z:-.4,.95,.6)
    x,z=124.3,56.; prof=[(.33,-.41),(.33,-.3),(.3,-.28),(.27,-.2),(.255,-.14),(.25,-.1),(.245,.44),(.25,.47),(.27,.485),(.275,.51),(.29,.54),(.31,.58),(.31,.69),(.3,.72),(0,.722)]
    with here(x,z): turned('marble',prof,lambda a,y:mix(mul(MARB,.8+.35*fbm(a*2,y,.4,6)),(.4,.46,.32),clamp(1.1-abs(y-.02)/.16)*.75) if y>-.05 else mix((.4,.46,.32),(.34,.45,.42),.4),32,lambda t,i:1-(.05*abs(math.sin(8*t))**.6 if 4<i<7 else 0),dens=1.)
    for k_ in range(4): c,s_=math.cos(k_*math.pi/2+.785),math.sin(k_*math.pi/2+.785); lathe('bronze',[(0,-.03),(.013,-.03),(.016,-.012),(.021,0),(.013,.004),(.008,-.004),(0,-.006)],(0,0,0),9,BRZ,axis=lambda p,c=c,s_=s_:(x+c*(.262+p[1])-s_*p[0],.35+p[2],z+s_*(.262+p[1])+c*p[0]),dens=.3)
fountain()
# ---------------------------------------------------------------- benches on lion feet
for i,(w,h,d,p) in enumerate(each('gardenbench')):
    M=vary(MARB,.07); L=d; D_=w; Q=lambda a,y,o:(o,y,a)
    slab('marble',[(-L/2+.0,-D_/2),(L/2,-D_/2),(L/2,D_/2),(-L/2,D_/2)],(0,h-.07,0),E3,E1,.07,M,.018,dens=1.) if 0 else box('marble',(-D_/2,h-.07,-L/2),(D_/2,h,L/2),.018,M,2,dens=1.); box('marble',(-D_/2+.03,h-.1,-L/2+.04),(D_/2-.03,h-.07,L/2-.04),.012,mul(M,.95),2,('+y',),dens=.6)
    for s in (-1,1):
        z=s*(L/2-.3); O=[(-.19,.0),(-.075,0),(-.06,.05),(-.085,.1),(-.05,.16),(-.03,.2),(.03,.2),(.05,.16),(.085,.1),(.06,.05),(.075,0),(.19,0),(.2,.035),(.185,.07),(.15,.09),(.125,.14),(.13,.2),(.165,.26),(.19,.32),(.19,.355),(-.19,.355),(-.19,.32),(-.165,.26),(-.13,.2),(-.125,.14),(-.15,.09),(-.185,.07),(-.2,.035)]; slab('marble',O,(0,0,z-.06),E1,E2,.12,mul(M,.93),.012,dens=.9)
        for sx in (-1,1):
            for t in range(4): lathe('marble',[(0,-.03),(.012,-.022),(.0165,0),(.012,.02),(0,.028)],(0,0,0),7,mul(M,.96),axis=lambda p,sx=sx,t=t:(sx*(.19+p[1]*.9),.017+p[0]*.9,z-.045+t*.03+p[2]*.8),dens=.3) # its claws
        for sx in (-1,1): lathe('marble',[(0,0),(.05,.004),(.052,.014),(.03,.02),(.026,.03),(0,.034)],(0,0,0),12,mul(M,.97),axis=lambda p,s=s,sx=sx:(sx*.1+p[0],.27+p[2],z+s*(.055+p[1])),dens=.3)
    if i==1: basket(.17,.2) if 0 else None
# ---------------------------------------------------------------- the low walls to north and south, the colonnade's front
RUST=(.52,.18,.11); wallpaint=lambda s:limes((1,.94,.82),(.46,.4,.28),.32,s,1.,.3,dirt=.4,dado=RUST,h=.72,line=(.86,.68,.32))
for z,sg,s in ((34,1,1),(78,-1,2)):
    r=random.Random(s); skin('x',z,sg,X0,139.9,-.05,.97,wallpaint(s),holes_in([(r.uniform(112,138),r.uniform(.1,.6),r.uniform(.2,.5),r.uniform(.12,.28)) for _ in range(6)],s),size=lambda a,y:.5,holes=[],seed=s,dens=.8,at_y=(.72,.765)); lo=z-.5 if sg>0 else z; slabrow('x',X0,X1,lo-.05,lo+.55,.95,1.03,seed=s)
def land(z): return lambda a:height(a,z)-.35
for z,sg,s in ((33.5,-1,3),(78.5,1,4)):
    rubble('x',z,sg,X0,X1,land(z+sg*.4),.95,s)
    for a in lines(X0+3.2,X1-.3,3.1): b=height(a,z+sg*.4)-.3; lo,hi=sorted((z,z+sg*.12)); a=min(a,X1-.23); box('brick',(a-.23,b,lo),(a+.23,.82,hi),.012,vary((.95,.8,.7),.12),1,('-z' if sg>0 else '+z','-y'),dens=.5); box('marble',(a-.27,.82,lo-.02*(sg<0)),(a+.27,.95,hi+.02*(sg>0)),.014,STEPC,0,('-z' if sg>0 else '+z',),dens=.5)
for z0,z1 in ((33.5,34),(78,78.5)): skin('z',X0,1,z0,z1,.95,5.46,limes((1,.94,.82),(.6,.46,.33),.3,5,5.4),size=lambda a,y:1.,holes=[],dens=.6)
P=[(X0,0,78.5),(X0,0,33.5)]; sweep('stucco',P,[(-.01,4.4),(.012,4.4),(.012,4.56),(.024,4.565),(.024,4.72),(.04,4.735),(.05,4.76),(.05,4.79),(.012,4.8)],tint=(1,.95,.84),dens=.7); sweep('stucco',P,[(.012,4.8),(.012,5.1)],tint=(.2,.34,.42),dens=.7); sweep('stucco',P,[(.012,5.1),(.03,5.105),(.045,5.13),(.06,5.18),(.1,5.2),(.1,5.27),(.12,5.3),(.12,5.36),(0,5.37)],tint=(1,.95,.84),dens=.7)
sch=speck(.4,.4)
for i in range(74): # the blue frieze: palmettes in white stucco between rosettes
    z=34.2+i*.592; lathe('stucco',[(0,.022),(.035,.018),(.075,.012),(.085,.0)],(0,0,0),12,(1,.93,.76),lambda t,j:1+(.2*math.cos(6*t) if j==2 else 0),axis=lambda p,z=z:(X0+.012+p[1],4.95+p[0],z+p[2]),dens=.4)
    if i<73:
        for q in range(7): a=(q-3)*.36; c,s=math.cos(a),math.sin(a); l=.115-.008*abs(q-3); B=(X0+.02,4.87,z+.296); poly('stucco',[B,(X0+.03,B[1]+c*l*.65-s*.014,B[2]+s*l*.65+c*.014),(X0+.024,B[1]+c*l,B[2]+s*l),(X0+.03,B[1]+c*l*.65+s*.014,B[2]+s*l*.65-c*.014)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(sch,.2,.2)]*4,(1,.93,.76),E1)
for i in range(147): z=33.65+i*.3; box('stucco',(X0+.05,5.115,z-.05),(X0+.115,5.195,z+.05),.006,(1,.95,.85),2,('-x','+y'),dens=.35)
eave('z',X0,1,33.5,78.5,5.45,.5,.38,.6)
# ---------------------------------------------------------------- the edge above the vineyard
TUR=(34,41,48,61.6,69,76.4); RUN_=[(35.6,41),(42.6,48),(49.6,54.4),(57.6,61.6),(63.2,69),(70.6,76.4)]
for i,(a,b) in enumerate(RUN_):
    box('stucco',(140.13,-.05,a),(140.23,.13,b),.02,(.5,.2,.13),2,('+x','-y'),dens=.7); n=round((b-a)/1.32); pr=.3; pw=(b-a-pr*(n+1))/n; t=limes((1,.94,.82),(.5,.42,.3),.3,20+i,.9,.4)
    for j in range(n+1): p=a+j*(pw+pr); skin('z',140.2,-1,p-.02*(j==0 and a==57.6),p+pr+.02*(j==n and b==54.4),.1,.82,t,size=lambda a,y:.36,holes=[],seed=i,off=.0,wavy=.005,back=False,dens=.8)
    for j in range(n):
        p=a+pr+j*(pw+pr); skin('z',140.2,-1,p,p+pw,.1,.22,t,holes=[],off=0.,wavy=.0,back=False,dens=.8); skin('z',140.2,-1,p,p+pw,.7,.82,t,holes=[],off=0.,wavy=.0,back=False,dens=.8); tilescreen('z',140.2,-1,p,p+pw,.22,.7,.1,.094)
        for u,s in ((p,1),(p+pw,-1)): poly('limewash',[(140.2,.22,u),(140.3,.22,u),(140.3,.7,u),(140.2,.7,u)],[(0,0),(.04,0),(.04,.2),(0,.2)],[(lib.k.chart(Z,.1,.5,.6),*q) for q in ((0,0),(.1,0),(.1,.5),(0,.5))],(.8,.74,.62),(0,0,s),False)
        for y,s in ((.22,1),(.7,-1)): poly('limewash',[(140.2,y,p),(140.3,y,p),(140.3,y,p+pw),(140.2,y,p+pw)],[(0,0),(.04,0),(.04,.4),(0,.4)],[(lib.k.chart(Z,.1,pw,.6),*q) for q in ((0,0),(.1,0),(.1,pw),(0,pw))],(.8,.74,.62),(0,s,0),False)
    slabrow('z',a,b,140.13,141.27,.82,.92,1.1,seed=i,dens=.7)
for z,s in ((54.4,1),(57.6,-1)): skin('x',z,s,140.18,141.225,-.05,.82,limes((1,.94,.82),(.5,.42,.3),.3,40+s,.9,.4),size=lambda a,y:.5,holes=[],seed=9,dens=.8); lo,hi=sorted((z,z-s*.3))
OUTB=lambda a:height(141.9,a)-.35
for a,b in ((33.5,53.9),(58.1,78.5)): rubble('z',141.2,1,a,b,OUTB,.84,int(a))
for z in (38.3,45.3,51.8,59.9,66.1,73.5): b=OUTB(z); box('brick',(141.2,b,z-.25),(141.33,.7,z+.25),.012,vary((.95,.8,.7),.12),1,('-x','-y'),dens=.5); box('marble',(141.2,.7,z-.29),(141.36,.82,z+.29),.014,STEPC,2,('-x',),dens=.5)
for a,b in ((33.5,34),(35.6,41),(42.6,48),(49.6,53.9),(58.1,61.6),(63.2,69),(70.6,76.4),(78,78.5)): sweep('terracotta',[(141.2,0,b),(141.2,0,a)],[(0,-.14),(.05,-.13),(.05,-.08),(.075,-.075),(.075,-.03),(0,-.01)],tint=(.95,.78,.66),dens=.4)
for z in (36.9,39.8,43.9,46.9,50.9,59.,60.8,64.6,67.6,72,75): y=-1.9+rnd.uniform(-.2,.2); lathe('terracotta',[(.05,-.02),(.07,-.02),(.07,.07),(.05,.075),(.045,.0),(0,-.01)],(0,0,0),10,vary((.8,.62,.5),.15),axis=lambda p,z=z,y=y:(141.2+p[1],y+p[0],z+p[2]),dens=.3) # drains through the wall
def dovetower(z0,seed):
    r=random.Random(seed); HOLES=[(c,y) for y in (1.86,2.3,2.74) for c in (-.45,0,.45)]; w,h=.085,.2; H_=[(c-w,c+w,y,y+h) for c,y in HOLES]; base=limes((1.03,.98,.88),(.5,.42,.28),.45,seed,3.4,.55,dirt=.42)
    def lime(u,y,k_=0): # white streaks under every ledge
        c=base(u+k_*3+seed,y); d=max([0]+[math.exp(-max(0,yy-.05-y)/.32)*clamp(1-abs(u-cc)/.17) for cc,yy in HOLES if y<yy]); return mix(c,(1.12,1.1,1.04),clamp(d*(1.4*noise(u*3,y*.35,.3,seed+k_+4)+.1)))
    with at(140.7,z0+.8):
        def face(axis,f,sg,a0,a1,y0,k_,holed): skin(axis,f,sg,a0-.021*(a0<-.7),a1+.021*(a1>.7),y0,3.3,lambda u,y:lime(u,y,k_),holes_in([(r.uniform(-.7,.7),r.uniform(y0,1.4),r.uniform(.12,.3),r.uniform(.12,.3))],seed+k_) if k_ in (0,1) else None,size=lambda a,y:.27 if y>.9 and holed else .55,holes=H_ if holed else [],seed=seed+k_,dens=.85,wavy=.004)
        yl=OUTB(z0+.8); face('z',-.8,-1,-.8,.8,-.05,0,True); face('z',.8,1,-.8,.8,yl,1,True); face('x',-.8,-1,-.8,.8,-.05,2,True); face('x',.8,1,-.8,.8,-.05,3,True)
        for s in (-1,1): rubble('x',s*.8,s,.5,.82,yl,-.05,seed+7,.6)
        for i,rot in enumerate((0,math.pi/2,math.pi,-math.pi/2)): # each side in turn: a = along, o = out
            c,s=math.cos(rot),math.sin(rot); W=lambda a,y,o,c=c,s=s:(s*o+c*a,y,c*o-s*a)
            with pose(lambda p,W=W:W(p[0],p[1],.8+p[2])):
                for y in (1.86,2.3,2.74): box('terracotta',(-.7,y-.055,-.02),(.7,y-.012,.12),.008,vary((.9,.72,.6),.14),0,('-z',),dens=.7); droppings_(r,y-.012,16)
                for a,y in HOLES:
                    ch=lib.k.chart(Z,1.,.3,.6); D_=.3; L=[(a-w,y),(a+w,y),(a+w,y+h),(a-w,y+h)]; run=0
                    for (p,q),(u,v) in zip(L,L[1:]+L[:1]): l=math.hypot(u-p,v-q); poly('stucco',[(p,q,.03),(u,v,.03),(u,v,-D_),(p,q,-D_)],[(0,0),(.1,0),(.1,.2),(0,.2)],[(ch,run,.02),(ch,run+l,.02),(ch,run+l,.28),(ch,run,.28)],[(.8,.72,.58)]*2+[(.3,.26,.2)]*2,(a-(p+u)/2,y+h/2-(q+v)/2,0),False); run+=l
                    poly('stucco',[(p,q,-D_) for p,q in L],[(0,0),(.1,0),(.1,.1),(0,.1)],[(ch,.8+(p-a),.05+(q-y)*.8) for p,q in L],(.24,.2,.16),E3); A=[(a+(w+.028)*math.cos(q),y+h-.012+(w+.02)*.55*math.sin(q)) for q in [math.pi*(1-j/6) for j in range(7)]]
                    for (p,q),(u,v) in zip(A,A[1:]): poly('terracotta',[(p,q,.055),(u,v,.055),(u-(u-a)*.24,v-.016,.055),(p-(p-a)*.24,q-.016,.055)],[(0,0),(.05,0),(.05,.03),(0,.03)],[(ch,.05,.29)]*4,(.88,.68,.55),E3,False); poly('terracotta',[(p,q,.055),(u,v,.055),(u,v,0),(p,q,0)],[(0,0),(.05,0),(.05,.05),(0,.05)],[(ch,.12,.29)]*4,(.8,.6,.48),(p-a,q-y-h+.05,0))
        R=lambda h_,y:ring_out(-h_,-h_,h_,h_,y); sweep('stucco',R(.8,0),[(0,-.05),(.05,-.05),(.05,.16),(.035,.19),(.02,.2),(0,.21)],True,(.5,.2,.13),dens=.7); sweep('stucco',R(.8,0),[(0,1.42),(.03,1.425),(.045,1.45),(.06,1.5),(.06,1.55),(0,1.58)],True,(1,.95,.84),dens=.7); sweep('stucco',R(.8,0),[(0,3.12),(.03,3.13),(.05,3.17),(.06,3.22),(.1,3.25),(.1,3.33),(.13,3.36),(.13,3.41),(0,3.42)],True,(1,.95,.84),dens=.7)
        pyramid(0,0,.97,3.4,.52,row=.36,tile=.4,sides=4); lathe('terracotta',[(.1,0),(.11,.05),(.06,.08),(.05,.12),(.09,.17),(.095,.22),(.06,.28),(.02,.32),(0,.33)],(0,3.4+.97*.52-.04,0),12,vary((.95,.78,.66),.1),dens=.5)
def droppings_(r,y,n):
    ch=speck(.2,.1,.4)
    for _ in range(n): x,z,q=r.uniform(-.68,.68),r.uniform(.03,.11),r.uniform(.006,.016); a=r.uniform(0,6); poly('stucco',[(x+q*math.cos(a+k_*1.257),y+.003,z+q*.8*math.sin(a+k_*1.257)) for k_ in range(5)],[(.1*k_,.1) for k_ in range(5)],[(ch,.1,.05)]*5,(1.08,1.06,1.),E2)
for i,z in enumerate(TUR): dovetower(z,60+i)
# ---------------------------------------------------------------- twenty steps down to the vineyard
slabs=random.Random(5); wear=lambda z:-.024*math.exp(-((z-56)/.72)**2)-.004
ground((140.2,54.4,1.02,3.2),[('dirt',None,(.4,.36,.28))],lambda x,z:-.016,1.6,.3); flagstones((140.2,54.4,1.,3.2),.5,(.8,1.2),'z',y=.008,seed=3,worn=lambda x,z:.95)
su,sv=SCALE['marble']; ch=lib.k.chart(Z,20*.5,3.2,1.)
for i in range(20):
    x0,x1,y,yp=141.2+i*.32,141.2+(i+1)*.32,-(i+1)*.16,-i*.16; c=[54.4]+sorted(slabs.uniform(54.4+q*1.07-.22,54.4+q*1.07+.22) for q in (1,2))+[57.6]; run=i*.5
    for a,b in zip(c,c[1:]):
        t=vary(slabs.choice(STONES),.1); m=max(2,round((b-a)/.24)); ox=slabs.uniform(-.004,.004); ou=slabs.random(); g=.004; Zs=[a+g+(b-a-2*g)*j/m for j in range(m+1)]; T=lambda z,q,t=t:mix(mul(t,(.78+.36*noise(z,i*.7+q,.35,4))*(1+.12*math.exp(-((z-56)/.7)**2))),(.36,.4,.24),clamp((abs(z-56)-1.05)/.5)*.55*q)
        Y=lambda z:y+wear(z); N_=.03; xn=x1+N_ if i<19 else x1
        for z0,z1 in zip(Zs,Zs[1:]):
            for (p0,q0,s0),(p1,q1,s1),nn in (((x0,0,1.),(xn-.018,0,.0),E2),((xn-.018,0,.0),(xn-.003,-.01,.0),(1,1.4,0)),((xn-.003,-.01,.0),(xn,-.03,.2),(1,.2,0)),((xn,-.03,.2),(xn-.01,-.16,1.),E1)):
                R=lambda q:(q+(x1-x0)) if 0 else q; d0,d1=(p0-x0) if nn==E2 else .33+(-q0),(p1-x0) if nn==E2 else .33+(-q1); Q=[(p0,Y(z0)+q0,z0),(p0,Y(z1)+q0,z1),(p1,Y(z1)+q1,z1),(p1,Y(z0)+q1,z0)]; D0,D1=[(p0-x0+(-q0 if nn!=E2 else 0)) for _ in (0,)][0],p1-x0+(-q1); poly('marble',Q,[(z0/su+ou,D0/sv),(z1/su+ou,D0/sv),(z1/su+ou,D1/sv),(z0/su+ou,D1/sv)],[(ch,run+min(.48,max(0,D0)),z0-54.4),(ch,run+min(.48,max(0,D0)),z1-54.4),(ch,run+min(.48,D1),z1-54.4),(ch,run+min(.48,D1),z0-54.4)],[T(z0,s0),T(z1,s0),T(z1,s1),T(z0,s1)],nn)
    for _ in range(2 if i%2 else 1):
        if slabs.random()<.75: s=slabs.choice((-1,1)); tuft(x0+.012,56+s*slabs.uniform(.95,1.55),slabs.randint(6,12),slabs.uniform(.07,.2),.035,vary((.55,.62,.26),.2),y-.005)
poly('marble',[(141.24,-.16,54.4),(141.24,-.16,57.6),(141.2,.0,57.6),(141.2,.0,54.4)],[(0,0),(2,0),(2,.1),(0,.1)],[(lib.k.chart(Z,3.2,.16,.8),*q) for q in ((0,0),(3.2,0),(3.2,.16),(0,.16))],STEPC,E1)
for lo,hi in ((53.9,54.4),(57.6,58.1)):
    inn,out=(hi,lo) if lo<55 else (lo,hi); s=1 if lo<55 else -1; stairb=lambda a:-((a-141.2)/.32+1.4)*.16; base=lambda a:height(a,out-s*.3)-.35
    skin('z',141.2,1,lo-.02,hi+.02,.2,.82,limes((1,.94,.82),(.5,.42,.3),.3,44,.9,.4),size=lambda a,y:.5,holes=[],dens=.7)
    n=20; chw=lib.k.chart(Z,6.4,3.6,.6); fw=limes((1,.94,.82),(.42,.42,.27),.5,int(lo),.3,.5)
    for i in range(n): # inner face following the steps
        a,b=141.2+6.4*i/n,141.2+6.4*(i+1)/n; ya,yb=stairb(a),stairb(b); m=max(1,round((.24-min(ya,yb))/.55))
        for j in range(m): q=[(a,ya+(.24-ya)*j/m),(b,yb+(.24-yb)*j/m),(b,yb+(.24-yb)*(j+1)/m),(a,ya+(.24-ya)*(j+1)/m)]; poly('limewash',[(p,y,inn+s*.0) for p,y in q],[(p/2.6,y/2.6) for p,y in q],[(chw,p-141.2,y+3.4) for p,y in q],[mix(fw(p,y-stairb(p)),(1,.94,.82),.0) for p,y in q],(0,0,s))
    rubble('x',out,-s,141.2,147.6,base,.24,int(lo)+3); rubble('z',147.6,1,lo,hi,OUTB(lo)-.2,.24,int(lo)+4)
    slabrow('x',141.2,147.63,lo-.04,hi+.04,.22,.32,1.1,seed=int(lo)); pinecone(147.3,.32,(lo+hi)/2,.5)
for z in (54.6,57.35,54.9): tuft(147.7,z,14,.24,.09,(.52,.6,.26),height(147.8,z))
# ---------------------------------------------------------------- what the gardener left, evening lights
with at(139.62,37.4,.25): basket(.21,.27); [blades([(rnd.uniform(-.15,.15),.22,rnd.uniform(-.15,.15)) for _ in range(40)],(.04,.12),.012,((.5,.62,.3),(.42,.55,.26),(.62,.6,.3)))]
with at(139.8,38.1,-math.pi/2): # leaning on the parapet
    with lean(.32): woodrake()
with at(110.75,69.2,.4): basket(.17,.2)
fch=speck(.4,.4)
for _ in range(620): # leaves and petals blown together along walls and kerbs
    k_=rnd.random(); x,z=(rnd.uniform(111,139.6),rnd.choice((34+abs(rnd.gauss(0,.22)),78-abs(rnd.gauss(0,.22))))) if k_<.45 else (140.05-abs(rnd.gauss(0,.25)),rnd.uniform(34,78)) if k_<.65 else (rnd.uniform(110.3,139.8),rnd.uniform(34.3,77.7))
    if pool(x,z)>-.1 or x>139.7 and any(t-.1<z<t+1.7 for t in TUR): continue
    a=rnd.uniform(0,6.28); s=rnd.uniform(.018,.04); c,q=math.cos(a)*s,math.sin(a)*s; y=flat_(x,z)+.01; poly('linen',[(x-c,y,z-q),(x-q*.45,y+.006,z+c*.45),(x+c,y+rnd.uniform(.004,.014),z+q),(x+q*.45,y+.005,z-c*.45)],[(0,0),(.1,0),(.1,.1),(0,.1)],[(fch,.1+.2*rnd.random(),.2)]*4,vary(rnd.choice(((.6,.45,.18),(.5,.3,.14),(.62,.58,.24),(.8,.5,.45),(.9,.75,.7))),.2),E2)
for z in (48.8,62.4): lantern(139.88,1.02,z,'-x')
for x,z in ((122.28,53.98),(126.32,53.98),(122.28,58.02),(126.32,58.02)): oillamp(x,.5,z,math.atan2(56-z,x-124.3))
finish()
