"""The kitchen garden south of the house: four walls of old limewash with fruit trained along cords, eighteen raised beds, straw on the paths, the dipping basin, the bees in their row, the tools under the kitchen window."""
from garden import *
handmade(); lightmap(768); rnd.seed(88)
X0,X1,Z0,Z1=66.5,105.,78.5,100.; BEDS=[(69+i*3.9,80.8,2.4,5.6) for i in range(9)]+[(69+i*3.9,90.8,2.4,6.6) for i in range(9)]; OAKW=(.8,.68,.54); STEEL=(.42,.4,.39); PEAR=((.36,.44,.12),(.46,.45,.12),(.28,.38,.1),(.58,.3,.09),(.44,.4,.11),(.32,.42,.13))
# ---------------------------------------------------------------- ground: straw trodden into the paths, earth showing where the barrow-men and women walk
inbed=lambda x,z:max(inside(b,x,z) for b in BEDS)-.1
SOIL=lambda x,z:mul((.98,.92,.84),.78+.42*fbm(x,z,1.2,3)); DRY=lambda x,z:mix(mul(mix((1.18,1.02,.82),(.94,.8,.62),fbm(x,z,1.3,8)),.84+.3*noise(x,z,.6,9)),(1.65,1.4,1.0),.75*clamp(1+strawy(x,z)/.14)); STR=lambda x,z:mix(mul(mix((1.16,1.04,.78),(.8,.7,.52),clamp(fbm(x,z,.9,13)*2.2-.6)),.78+.42*noise(x,z,.4,14)),(.62,.5,.36),.8*clamp(1-strawy(x,z)/.13))
midway=lambda x,z:min(abs(z-88.6),abs(x-67.75)*1.2,abs(x-103.8)*1.2,abs(z-79.7)*1.3,abs(z-98.5)*1.3) # how far from the middle of the walk
def strawy(x,z): a=clamp(min(x-67.,104.6-x,z-79,99.4-z)/.5,0,1); return (fbm(x,z,1.5,21)-.45)*1.2+.34*(noise(x,z,.5,23)-.5)-.26*clamp(1-midway(x,z)/.45)+.12-.3*(1-a)
edge_=lambda x,z:.31 if abs(strawy(x,z))<.12 else 9; path=[('straw',strawy,STR),('loam',None,DRY)]; low=lambda x,z:gentle(x,z)*.8+.003*clamp(strawy(x,z)*4,0,1)
for r in ((66.5,78.5,38.5,2.3),(66.5,86.4,38.5,4.4),(66.5,97.4,38.5,2.6)): ground(r,path,low,.6,.75,edge_)
for z,d in ((80.8,5.6),(90.8,6.6)):
    for x,w in [(66.5,2.5)]+[(69+i*3.9+2.4,1.5) for i in range(8)]+[(102.6,2.4)]: ground((x,z,w,d),path,low,.5,.75,edge_)
for (a,b,c,d_),n in (((67,79.2,37.6,1.4),300),((67,86.7,37.6,3.8),800),((67,97.6,37.6,1.8),430)):
    S_=[]
    while len(S_)<n:
        x,z=a+c*rnd.random(),b+d_*rnd.random()
        if strawy(x,z)>-.12 or rnd.random()<.12: S_.append((x,low(x,z)+.004,z))
    blades(S_,(.06,.219))
S_=[]
for i in range(8):
    for z,d in ((80.8,5.6),(90.8,6.6)): S_+=[(lambda x,q:(x,low(x,q)+.004,q))(69+i*3.9+2.44+rnd.random()*1.42,z+d*rnd.random()) for _ in range(26)]
blades(S_,(.06,.219))
# ---------------------------------------------------------------- eighteen beds: boards on stakes, or field stones set on edge; the soil drawn up in ridges
def soil(x,z,w,d,seed):
    r=random.Random(seed); kind=seed%3; ch=lib.k.chart(Z,w,d,1.); su,sv=SCALE['loam']; L=(lambda a,b:(x+a,z+b)) if kind!=1 else (lambda a,b:(x+a,z+b)); n=round(w/.125) if kind!=2 else round(w/.2); m=round(d/.95) if kind!=2 else round(d/.42)
    if kind==1: n,m=round(w/.4),round(d/.16) # drills across the bed
    H=lambda a,b:.272+.012*(fbm(x+a,z+b,.6,31)-.5)*2+({0:.016*math.cos(a/w*TAU*4),1:.015*math.cos(b/.48*TAU),2:.03*(noise(x+a,z+b,.24,33)-.5)}[kind])*clamp(min(a,w-a,b,d-b)/.12)-.02*clamp(1-min(a,w-a,b,d-b)/.1)
    for i in range(n):
        for j in range(m): q=[(w*i/n,d*j/m),(w*(i+1)/n,d*j/m),(w*(i+1)/n,d*(j+1)/m),(w*i/n,d*(j+1)/m)]; poly('loam',[(x+a,H(a,b),z+b) for a,b in q],[((x+a)/su,-(z+b)/sv) for a,b in q],[(ch,a,b) for a,b in q],[mul(SOIL(x+a,z+b),.74+9*(H(a,b)-.255)) for a,b in q],E2)
def boardbed(x,z,w,d,seed):
    r=random.Random(seed); G=[(.72,.66,.58),(.62,.53,.43),(.78,.7,.58)][seed%3]
    for (ax,az),(bx,bz),(nx,nz) in (((x,z),(x+w,z),(0,-1)),((x+w,z),(x+w,z+d),(1,0)),((x+w,z+d),(x,z+d),(0,1)),((x,z+d),(x,z),(-1,0))):
        D_=math.dist((ax,az),(bx,bz)); ux,uz=(bx-ax)/D_,(bz-az)/D_; m=max(1,round(D_/2.4)); alongx=abs(ux)>.5
        for row in range(2):
            y0,y1=(-.03,.155) if row==0 else (.161,.32)
            for i in range(m):
                a0,a1=D_*i/m+.003,D_*(i+1)/m-.003; o=r.uniform(-.006,.004); t=vary(G,.16); y1_=y1+r.uniform(-.012,.004); P=[(ax+ux*a-nx*(.04+o)*s_,az+uz*a-nz*(.04+o)*s_) for a,s_ in ((a0,1),(a1,1),(a0,0),(a1,0))]; lo=(min(p for p,_ in P),y0,min(q for _,q in P)); hi=(max(p for p,_ in P),y1_,max(q for _,q in P)); box('oldwood',lo,hi,.007,t,0 if alongx else 2,('-y',),dens=.8)
        k_=max(2,round(D_/1.2))
        for i in range(k_+1): a=clamp(D_*i/k_,.07,D_-.07); px,pz=ax+ux*a+nx*.026,az+uz*a+nz*.026; tube('bark' if r.random()<.6 else 'oldwood',[(px,-.03,pz),(px+r.uniform(-.008,.008),.3+r.uniform(.02,.1),pz+r.uniform(-.008,.008))],[.024,.019],vary(OAKW,.16),6,.6); r.random()<.5 and nail((px+nx*.02,.24,pz+nz*.02),(nx,0,nz),.007)
def stonebed(x,z,w,d,seed):
    r=random.Random(seed)
    for (ax,az),(bx,bz),rot in (((x,z),(x+w,z),0),((x+w,z),(x+w,z+d),-math.pi/2),((x+w,z+d),(x,z+d),math.pi),((x,z+d),(x,z),math.pi/2)): # +x along the side, the bed towards +z
        D_=math.dist((ax,az),(bx,bz)); a=.0
        with here(ax,az,rot):
            while a<D_-.16:
                l=min(r.uniform(.4,.78),D_-.13-a); l=D_-.13-a if D_-.13-a-l<.2 else l; h=.32+r.uniform(-.035,.02); stonebox((a+.004,-.05,r.uniform(.0,.018)),(a+l-.004,h,.13+r.uniform(-.01,.012)),vary(r.choice(((.92,.84,.7),(.8,.74,.62),(.98,.88,.7),(.74,.7,.62))),.1),.026,('-y',),.011,dens=.7); a+=l
for i,(x,z,w,d) in enumerate(BEDS):
    k_=i if i<9 else i+1
    if k_%2: stonebed(x,z,w,d,i); soil(x+.1,z+.1,w-.2,d-.2,i)
    else: boardbed(x,z,w,d,i); soil(x+.035,z+.035,w-.07,d-.07,i)
    for _ in range(3): # weeds where nobody hoes
        a,b=rnd.choice(((x-.05,z+d*rnd.random()),(x+w+.05,z+d*rnd.random()),(x+w*rnd.random(),z-.05),(x+w*rnd.random(),z+d+.05))); tuft(a,b,rnd.randint(5,10),rnd.uniform(.07,.17),.05,vary((.48,.6,.26),.2))
    if i%4==1: # a tally stick marks what was sown
        with at(x+.3,z+.28,rnd.uniform(-.3,.3),.22): slab('wood_fine',[(-.022,0),(.022,0),(.022,.3),(0,.325),(-.022,.3)],(0,0,0),E1,E2,.009,(.95,.8,.6),.002,dens=.8); [scratch([(-.016,.2+.022*q),(.016,.205+.022*q)],.0035,z=.0105) for q in range(1+i%5)]
# ---------------------------------------------------------------- the walls
LIMEW=lambda s:weathered((1.,.95,.85),s,2.4,.45,(.56,.5,.34),.4)
SH_=lambda s:holes_in([(lambda r:(r.uniform(0,1)*q[1]+q[0],r.uniform(.15,1.9),r.uniform(.35,.95),r.uniform(.2,.5)))(random.Random(s*31+i)) for i,q in enumerate([((67,37) if s in(1,2) else (79,20))]*(9 if s in(1,2) else 5))],s)
GAP=(88,89.3)
for axis,f,sg,a0,a1,s,o in (('x',100.,-1,X0,X1,1,None),('x',100.5,1,66,105.5,2,None),('z',66.5,1,Z0,Z1,3,None),('z',105.,-1,Z0,Z1,4,None),('z',66.,-1,Z0,100.5,5,None),('z',105.5,1,Z0,100.5,6,None)):
    H_=[(88,89.3,-.4,2.1)] if axis=='z' else []; outer=s in (2,5,6); shedding=(lambda s:lambda a,y:(fbm(a,y*.8,2.,s)-.47)*4.6+(y-1.1)*.55-.7*math.exp(-((y-.15)/.4)**2))(s+50) if outer else SH_(s)
    skin(axis,f,sg,a0-(0 if not outer else .02*(axis=='x')),a1+(0 if not outer else .02),-.4 if outer else -.05,2.42,LIMEW(s),shedding,size=(lambda a,y:1.25) if outer else (lambda a,y:.86),holes=H_,seed=s,dens=.4 if outer else .72,least=.45 if outer else .22)
HW=limes((1,.95,.85),(.56,.46,.32),.35,61,5.4,.55,dirt=.42)
skin('x',78.5,1,64,110.1,-.3,5.46,HW,holes_in([(68.2,3.6,.9,.6),(80.5,.5,1.3,.5),(87.5,2.7,1.,.8),(97.2,.6,1.,.45),(104.,3.9,.9,.7),(90.8,4.6,.8,.4),(75.,4.3,.5,.4)],9),size=lambda a,y:.85 if y<3. else 1.5,seed=60,dens=.6)
eave('x',78.5,1,64,110.1,5.45,.5,.38,.6)
for a0,a1,s,h in ((72,73.2,1.5,3.3),(76.4,77.6,1.5,3.3),(93.2,94.1,1.9,2.9),(100,101.5,1.2,3.4)): # the house windows from outside: a sill of brick, a lintel of oak
    slabrow('x',a0-.12,a1+.12,78.3,78.62,s-.09,s,1.4,seed=int(a0)); timber((a0-.22,h+.075,78.47),(a1+.22,h+.075,78.47),.14,.17,OAKW,'oldwood',.012,segs=2); [box('brick',(a0-.0+q,s-.15,78.45),(a0+q+.09,s-.09,78.56),.005,vary((.95,.8,.7),.12),0,('-z',),dens=.5) for q in lines(0,a1-a0-.1,.3)]
for e,o_ in ((107.2,-1),(108.5,1)): jambstones('x',78.5,1,e,o_,0,2.4,deep=.1) # the garden door at the end of the terrace walk
timber((106.94,2.49,78.53),(108.76,2.49,78.53),.12,.18,OAKW,'oldwood',.014,segs=2); doorstones((107.2,.021,78.02),(108.5,.021,78.56))
coping('x',65.95,105.55,100,100.5,2.4); coping('z',78.5,99.93,66,66.5,2.4); coping('z',78.5,99.93,105,105.5,2.4)
for x0,s in ((66.,-1),(105.,1)): # the two gates
    reveal('z',88,89.3,x0,x0+.5,0,2.1,tint=(.88,.8,.64)); [jambstones('z',f,sg,a,o,0,2.1,deep=.16) for f,sg in ((x0,-1),(x0+.5,1)) for a,o in ((88,-1),(89.3,1))]; [timber((f,2.19,87.72),(f,2.19,89.58),.1,.18,vary(OAKW,.1),'oldwood',.012,segs=2,up=E2) for f in (x0+.03,x0+.47)]
    doorstones((x0,0,88.),(x0+.5,0,89.3))
for x in lines(66.6,105,.8): rnd.random()<.4 and tuft(x+rnd.uniform(-.3,.3),100.56,rnd.randint(7,14),rnd.uniform(.12,.3),.07,vary((.52,.6,.28),.2)); rnd.random()<.4 and tuft(x,78.56,rnd.randint(5,9),rnd.uniform(.08,.18),.05,vary((.52,.6,.28),.2))
# ---------------------------------------------------------------- fruit trained flat against the walls: pegs, cords, poles, five tiers of arms
def espalier(axis,f,sg,c,w,seed,h=2.02,fruit=(1.15,.85,.3),leaves=205):
    r=random.Random(seed); W=(lambda a,y,o=0.:(a,y,f+sg*(.03+o))) if axis=='x' else (lambda a,y,o=0.:(f+sg*(.03+o),y,a)); tiers=[.52,.86,1.2,1.54,1.88]; ch=speck(.5,.5); B=lambda:vary((.72,.63,.52),.14)
    for y in tiers:
        L=[(c-w/2-.12+(w+.24)*i/4,y+r.uniform(-.012,.012)-.012*(i%2)) for i in range(5)]; tube('sacking',[W(a,q,.05) for a,q in L],.0042,(.8,.66,.46),4,.4,caps=False); [tube('wood_fine',[W(a,q,-.05),W(a,q+.01,.07)],[.011,.009],(.7,.55,.42),5,.4) for a,q in L[::2]]
    for a in (c-w*.36,c-w*.12,c+w*.12,c+w*.36): tube('straw',[W(a+r.uniform(-.02,.02),.3,.06),W(a,1.2,.064),W(a+r.uniform(-.02,.02),h+r.uniform(-.02,.06),.06)],[.009,.008,.006],vary((1.05,.88,.62),.15),5,.4)
    T=[(c+r.uniform(-.01,.01)*i,y) for i,y in enumerate([-.05,.2]+tiers)]; tube('bark',[W(a,y,.085) for a,y in T],[.05,.043,.038,.032,.026,.02,.014],B(),8,.8); stems=[]
    for i,y in enumerate(tiers):
        for s in (-1,1):
            l=w/2*(1.-.07*i)*r.uniform(.86,1.02); P=[(c,y-.09),(c+s*l*.12,y-.015)]+[(c+s*l*q,y+r.uniform(-.012,.018)) for q in (.35,.6,.82)]+[(c+s*l,y+.09)]; tube('bark',[W(a,q,.085-.02*(k_>0)) for k_,(a,q) in enumerate(P)],[.022-.002*i,.019-.0018*i,.015,.012,.009,.005],B(),4,.6); stems+=[(P[k_][0]+(P[k_+1][0]-P[k_][0])*q,P[k_][1]+(P[k_+1][1]-P[k_][1])*q) for k_ in range(1,5) for q in (0,.33,.66)]
            for q in range(2): k_=r.randrange(2,5); a,b=P[k_]; e=(a+r.uniform(-.06,.06),b+r.uniform(.07,.17)); tube('bark',[W(a,b,.07),W(*e,.09+r.uniform(0,.04))],[.006,.003],B(),3,.3,caps=False); stems+=[e,e]
            a,b=P[2+(i+s)%3]; (i+s)%2 and tube('straw',[W(a+.004*q,b+.018*math.cos(t),.066+.018*math.sin(t)) for q,t in ((-1,0),(0,1.6),(1,3.1),(0,4.7),(-1,6.2))],.0045,(1.1,.8,.5),3,.3,caps=False) # tied with willow
    for _ in range(leaves):
        a,y=r.choice(stems); a+=r.gauss(0,.06); y+=r.gauss(.035,.075); o=.05+r.random()*.14; b=r.uniform(-2.4,2.4); s=r.uniform(.065,.105); d=(math.sin(b),-.35-math.cos(b)*.3,r.uniform(.1,.6)); D3=lambda v:(v[0],v[1],sg*v[2]) if axis=='x' else (sg*v[2],v[1],v[0]); u=N(D3(d)); n=N(D3((r.uniform(-.5,.5),.5,1))); v=N(X(u,n)); n=X(v,u); p=W(a,y,o); tt=vary(r.choice(PEAR),.2)
        O=[(0,0),(.27,.3),(.3,.6),(0,1.05),(-.3,.6),(-.27,.3)]; Q=[V(p,V(V(K(u,q*s),K(v,e*s)),K(n,-(abs(e)*-.35+.2*q*q)*s))) for e,q in O]
        for sd in (1,): [lib.k.poly(Z,'linen',[Q[k_] for k_ in I],[(.1*k_,.1) for k_ in range(4)],[(ch,.2,.2)]*4,tt if sd>0 else mul(tt,1.15),K(n,sd),True,True) for I in ((0,1,2,3),(3,4,5,0))]
    for _ in range(5 if fruit else 0): # quinces and late pears
        a,y=r.choice(stems); rr=r.uniform(.026,.036); p=W(a,y-.045,.1); lathe('stucco',[(0,-rr*1.0),(rr*.62,-rr*.9),(rr*.97,-rr*.2),(rr*.74,rr*.6),(rr*.24,rr*1.35),(0,rr*1.45)],p,7,vary(fruit,.14),dens=.4); tube('bark',[V(p,(0,rr*1.3,0)),V(p,(0,rr*1.3+.04,0))],.002,(.6,.5,.4),3,.2,caps=False)
QU,PR=(1.15,.92,.3),(.86,.78,.34)
for i,(c,w) in enumerate(((70.3,2.9),(74.,2.9),(77.7,2.9),(81.4,2.9),(85.1,2.9),(88.6,2.7),(99.2,2.9),(102.2,2.4))): espalier('x',100.,-1,c,w,i+1,fruit=(QU,PR,None)[i%3])
for i,(c,w) in enumerate(((80.7,2.9),(84.2,2.9),(91.7,2.9),(95.2,2.9),(98.2,2.2))): espalier('z',66.5,1,c,w,i+20,fruit=(PR,QU,None)[i%3])
for i,(c,w) in enumerate(((80.7,2.9),(84.2,2.9),(91.7,2.9),(95.2,2.9))): espalier('z',105.,-1,c,w,i+30,fruit=(None,PR,QU)[i%3])
# ---------------------------------------------------------------- the dipping basin
for w,h,d,p in each('dipbasin'):
    t=.2; f=(.86,.78,.66)
    for i in range(4):
        with here(0,0,i*math.pi/2):
            skin('x',w/2,1,-w/2-.012,w/2+.012,-.05,h-.08,limes((1,.92,.78),(.5,.46,.32),.35,70+i,.55,.5,dirt=.45),holes_in([(rnd.uniform(-.5,.5),rnd.uniform(.05,.4),.3,.16)],i) if i<3 else None,size=lambda a,y:.3,holes=[],seed=i,dens=.9)
            a0,a1=-w/2-.03,w/2+.03-t-.03; stonebox((a0,h-.085,w/2-t),(a1-.004,h+(.004 if i%2 else -.006),w/2+.03),vary(f,.08),.02,(),.006,dens=1.) # rim of four slabs, each lapping the next
            zi=w/2-t+.015; ch=lib.k.chart(Z,2*zi,.55,.9); n=4 # lining of lime and crushed tile, a green line where the water stands
            for k_ in range(n):
                for y0,y1 in ((.03,.32),(.32,.42),(.42,h-.08)): u0,u1=-zi+2*zi*k_/n,-zi+2*zi*(k_+1)/n; q=[(u1,y0),(u0,y0),(u0,y1),(u1,y1)]; poly('stucco',[(u,y,zi) for u,y in q],[(u,y) for u,y in q],[(ch,u+zi,y) for u,y in q],[mix((.86,.6,.46),(.3,.36,.22),clamp(1.2-abs(y-.4)/.12)*.8) for u,y in q],(0,0,-1))
    flat('stucco',(-w/2+t,.03,d/2-t),E1,(0,0,-1),w-2*t,d-2*t,(0,0),(.3,.33,.22),dens=.6); ch=speck(.3,.3); X_,Z_=w/2-t+.012,d/2-t+.012; water([(-X_,-Z_),(X_,-Z_),(X_,Z_),(-X_,Z_)],.415,.45)
    for _ in range(34): # duckweed and two leaves
        a,b,s=rnd.uniform(-.5,.5),rnd.choice((-1,1))*(.52-abs(rnd.gauss(0,.12))),rnd.uniform(.004,.008); a,b=(a,b) if rnd.random()<.5 else (b,a); poly('linen',[(a+s*math.cos(q),.4175,b+s*math.sin(q)) for q in (0,1.05,2.1,3.14,4.2,5.2)],[(0,0)]*6,[(ch,.1,.1)]*6,vary((.45,.66,.24),.2),E2,False)
    with at(.66,-.62,.4,h): # the bucket: staves in two bands of twisted hazel
        lathe('oldwood',[(0,.012),(.115,.012),(.12,0),(.128,0),(.15,.27),(.138,.27),(.112,.03),(0,.03)],(0,0,0),18,(.86,.72,.55),lambda t,i:1+.014*math.cos(9*t),dens=.9); [coil(0,y,0,r_,turns=2,t=.0055,tint=(.7,.55,.38)) for y,r_ in ((.055,.134),(.2,.146))]; [box('oldwood',(s*.143-.012,.2,-.02),(s*.143+.012,.33,.02),.004,(.8,.66,.5),1,dens=.6) for s in (-1,1)]; tube('sacking',[(-.143,.31,0),(-.1,.36,.06),(0,.33,.13),(.1,.36,.06),(.143,.31,0)],.008,(.82,.68,.48),5,.5)
    tube('wood_fine',[(-1.12,.03,.98),(-.62,h+.035,.45),(.2,h+.32,-.42),(.75,h+.52,-1.02)],[.021,.02,.018,.015],(.84,.7,.52),7,.7) if 0 else tube('wood_fine',[(-.98,h+.022,.67),(-.1,h+.024,.655),(1.12,h+.02,.64)],[.021,.02,.016],(.84,.7,.52),7,.7); tube('bronze',[(1.1,h+.02,.64),(1.19,h+.02,.64),(1.225,h+.0,.64),(1.21,h-.035,.64),(1.18,h-.03,.64)],.007,STEEL,5,.4); coil(1.08,h+.02,.64,.018,turns=4,t=.004,axis=lambda p:(p[1]+0,p[0],p[2]) if 0 else p) if 0 else None
    pot('jug',-.68,h,-.62,.9,(1.,.84,.7)); [tuft(rnd.uniform(-.8,.8)*(1 if q%2 else 0)+(0 if q%2 else rnd.choice((-.83,.83))),(rnd.choice((-.83,.83)) if q%2 else rnd.uniform(-.8,.8)),9,.15,.06,(.36,.56,.2)) for q in range(10)]
# ---------------------------------------------------------------- the hives, facing the winter sunrise
for w,h,d,p in each('hives'):
    for x in (-w/2+.05,-w/6,w/6,w/2-.05):
        for z in (-d/2+.06,d/2-.08): timber((x,-.04,z),(x+rnd.uniform(-.006,.006),1.06 if z<0 else .97,z),.075,.07,vary(OAKW,.14),'oldwood',.01,up=E3,segs=2)
        timber((x,1.05,-d/2+.02),(x,.965,d/2-.02),.06,.05,vary(OAKW,.12),'oldwood',.008,segs=1); [tube('wood_fine',[(x,y,-d/2+.02),(x,y,d/2-.03)],.018,vary(OAKW,.14),6,.5) for y in (.265,.625)]
    for y in (.285,.645): boards(-w/2,w/2,-d/2+.03,d/2-.02,4,lambda a,b,t,y=y:(a,y+t,b),.03,.008,vary(OAKW,.1),uneven=.02)
    up=N((0,.1,-(d+.1)*.86)); tileslope((-w/2-.1,.995,d/2+.06),E1,up,w+.2,math.hypot(d+.1,.12),(.92,.88,.84),.33,.42,sides=6,ends=False); box('stucco',(-w/2-.1,1.07,-d/2-.02),(w/2+.1,1.185,-d/2+.06),.02,(.8,.72,.6),0,dens=.6); box('oldwood',(-w/2-.08,.955,d/2-.0),(w/2+.08,.992,d/2+.05),.006,vary(OAKW,.1),0,dens=.6); poly('planks',[(-w/2-.08,.985,d/2+.05),(w/2+.08,.985,d/2+.05),(w/2+.08,1.09,-d/2),(-w/2-.08,1.09,-d/2)],[(0,0),(2.8,0),(2.8,.45),(0,.45)],[(lib.k.chart(Z,w,d,.5),*q) for q in ((0,0),(w,0),(w,d),(0,d))],(.5,.42,.33),(0,-1,0),False)
    KINDS=['cork','wicker','cork','clay','wicker','cork','wicker','cork']; ech=speck(.2,.2)
    for i,k_ in enumerate(KINDS):
        x=-w/2+.62+(i%4)*(w-1.24)/3; y=(.318 if i<4 else .678)+.137; R=.137; A=lambda p,x=x,y=y:(x+p[0],y+p[2],p[1]); r=random.Random(i); zf=d/2-.12; zb=-d/2+.02
        n=9; pr=[(R*(1+.0*q),zb+(zf-zb)*q/n) for q in range(n+1)]; put=lambda q:pose(lambda p,x=x,y=y:(x+p[0],y+p[1],p[2]))
        if k_=='cork':
            lathe('bark',pr,(0,0,0),22,vary((.82,.66,.5),.12),lambda t,j,r_=r.random()*6:1+.05*math.sin(5*t+r_+j*.5)+.035*math.sin(11*t+j*1.7)-.04*(j in(0,n)),axis=A,dens=1.); seam=r.uniform(.6,2.4); [box('wood_fine',(x+R*1.02*math.cos(seam)-.006,y+R*1.02*math.sin(seam)-.012,z-.004),(x+R*1.02*math.cos(seam)+.006,y+R*1.02*math.sin(seam)+.012,z+.004),.002,(.9,.72,.5),0,dens=.3) for z in lines(zb+.05,zf-.05,.09)]
            for z in (zb+.1,zf-.09): tube('bark',[(x+R*1.055*math.cos(q),y+R*1.055*math.sin(q),z+.004*math.sin(3*q)) for q in [TAU*e/12 for e in range(12)]],.0075,(.7,.52,.36),4,.5,closed=True)
        elif k_=='wicker': # dung and clay smeared over hazel, fallen off at one end
            wk=(.92,.74,.52); [tube('straw',[(x+R*(.965+.03*((e+int(z*50))%2))*math.cos(q),y+R*(.965+.03*((e+int(z*50))%2))*math.sin(q),z) for e,q in [(e,TAU*e/14) for e in range(14)]],.0072,vary(wk,.2),4,.4,closed=True) for z in lines(zf-.13,zf-.004,.02)]
            lathe('clay',[(R*1.0,zb),(R*1.05,zb+.05),(R*1.06,zb+.2),(R*1.05,zf-.19),(R*1.03,zf-.14),(R*.96,zf-.125)],(0,0,0),22,vary((.86,.72,.54),.1),lambda t,j,r_=r.random()*6:1+.025*math.sin(3*t+r_+j)+.02*math.sin(7*t+j*2),axis=A,dens=1.)
        else: lathe('terracotta',[(R*.96,zb),(R,zb+.02),(R,zb+.2),(R*.985,zb+.21),(R,zb+.22),(R,zf-.05),(R*1.06,zf-.04),(R*1.06,zf),(R*.95,zf)],(0,0,0),24,(1.,.84,.7),axis=A,dens=1.)
        lathe('bark' if k_=='cork' else 'clay' if k_=='wicker' else 'terracotta',[(R*.97,zf-.012),(R*.5,zf-.008),(0,zf-.006)],(0,0,0),20,vary((.9,.74,.56),.1),axis=A,dens=1.)
        for e in range(5): # the flight holes, small enough to keep the lizards out; dark round them with wax
            a=x-.05+e*.025; b=y-.062+r.uniform(-.004,.004); [poly('stucco',[(a+q*1.0*math.cos(t),b+q*math.sin(t),zf+o) for t in [TAU*j/8 for j in range(8)]],[(0,0)]*8,[(ech,.1,.1)]*8,c,E3,False) for q,o,c in ((.0105,-.002,(.36,.24,.13)),(.0062,-.0005,(.02,.015,.01)))]
        plank((x-.11,y-R-.002,zf-.02),(x+.11,y-R+.014,zf+.105),(.86,.72,.54),0,'oldwood',.004); lump('fieldstone',x+r.uniform(-.05,.05),y+R*1.0,-.12+r.uniform(-.05,.05),.055,(.9,.84,.74),.05)
    with at(w/2+.16,.05): pot('bowl',0,0,0,1.3,(1,.86,.72)); flat('marble',(-.07,.05,.07),E1,(0,0,-1),.14,.14,(0,0),(.05,.07,.06),dens=.4); [lump('fieldstone',a,.045,b,.02,(.9,.86,.78),.02) for a,b in ((.02,.03),(-.03,-.01),(.03,-.035))] # water with stones for the bees to stand on
# ---------------------------------------------------------------- the tool rack under the kitchen window
for w,h,d,p in each('gardentools'):
    for x in (-w/2+.06,0.,w/2-.06): timber((x,-.03,-d/2+.06),(x,1.42,-d/2+.06),.08,.075,vary(OAKW,.12),'oldwood',.01,up=E3,segs=2)
    timber((-w/2,1.3,-d/2+.12),(w/2,1.3,-d/2+.12),.05,.11,vary(OAKW,.1),'oldwood',.008,segs=3); timber((-w/2,.42,-d/2+.12),(w/2,.42,-d/2+.12),.05,.1,vary(OAKW,.1),'oldwood',.008,segs=3); boards(-w/2+.05,w/2-.05,-d/2+.14,-d/2+.36,2,lambda a,b,t:(a,.12+t,b),.025,.006,vary(OAKW,.1)); [box('oldwood',(x-.03,.0,-d/2+.12),(x+.03,.12,-d/2+.36),.006,vary(OAKW,.1),1,('-y',),dens=.5) for x in (-w/2+.2,.1,w/2-.2)]
    pegs=[-1.25,-1.02,-.8,-.56,-.3,-.06,.2,.46,.72,.98,1.24]; [tube('wood_fine',[(x,1.3,-d/2+.13),(x,1.325,-d/2+.235)],[.012,.01],(.8,.62,.45),6,.5) for x in pegs]; zt=-d/2+.2
    for x,f in ((-1.14,lambda:spade(1.32)),(-.68,lambda:spade(1.2)),(-.18,lambda:mattock(1.15)),(.33,lambda:mattock(1.25,False)),(.85,lambda:woodrake(1.62))):
        with at(x,zt+.14,rnd.uniform(-.12,.12),.145):
            with lean(.085): f()
    for x,L in ((-.43,.3),(-.42+.09,.26)): # dibbers on loops
        tube('wood_fine',[(x,1.32,zt),(x,1.29,zt+.01)],.003,(.7,.55,.4),4); tube('wood_fine',[(x,1.27,zt+.01),(x,1.1,zt+.012),(x,1.27-L,zt+.012)],[.017,.019,.004],(.78,.58,.4),8,.7); tube('wood_fine',[(x-.05,1.262,zt+.01),(x+.05,1.258,zt+.01)],.012,(.76,.56,.38),6,.6)
    with moved(.07,1.05,zt+.02): # spring shears: one strip of iron bent on itself
        tube('sacking',[(0,.27,0),(0,.2,0)],.003,(.8,.66,.48),4); tube('bronze',[(-.05,.02,0),(-.055,.1,0),(-.045,.165,0),(-.02,.2,0),(.02,.2,0),(.045,.165,0),(.055,.1,0),(.05,.02,0)],.0055,STEEL,5,.4); [slab('bronze',[(e*.058,.03),(e*.03,.02),(-e*.004,-.17),(e*.012,-.15)][::e],(0,0,-.002+e*.003),E1,E2,.004,STEEL,.0006,dens=.6) for e in (-1,1)]
    with moved(1.13,.98,zt+.01): sickle()
    with moved(.6,1.31,zt+.04): coil(0,-.13,0,.11,turns=4,t=.006,axis=lambda p:(p[0],p[2]-.13,p[1]+.13)) # a hank of line
    for x,e in ((-1.0,0),(-.92,.0)): lathe('wood_fine',[(0,0),(.006,.02),(.014,.1),(.014,.3),(0,.31)],(x,.145,-d/2+.3),8,(.82,.66,.48),dens=.6); 
    tube('sacking',[(-1.0,.3,-d/2+.315)]+[(-.96+(.045 if q%2 else -.045),.3+.004*q,-d/2+.3+.016*(1 if q%4<2 else -1)) for q in range(14)],.0035,(.92,.78,.56),4,.4)
    basket(.15,.17,1.12,.145,.06); basket(.13,.13,.62,.145,.06); [lathe('stucco',[(0,-.02),(.02,-.018),(.026,0),(.018,.02),(.005,.034),(0,.05)],(1.12+a,.3+b,.06+c),8,vary((1.05,.62,.34),.12),dens=.4) for a,b,c in ((0,0,0),(.05,.005,.03),(-.05,.0,.03),(.02,.01,-.05),(-.04,.0,-.04),(.0,.03,.02))]
    with at(-.05,.08,0,.145): folded(.32,.2,3,0,((1.,.9,.74),(.86,.74,.56)),('sacking',),.04)
# pots with holes in their sides, for cuttings and for young trees: root breaks through them
def olla(x,z,s=1.,y=0,rot=0,down=False): 
    with here(x,z,rot,y):
        with pose((lambda p:(p[0],.2*s-p[1],-p[2])) if down else (lambda p:p)): lathe('terracotta',[(0,.0),(.055*s,0),(.085*s,.03*s),(.1*s,.09*s),(.09*s,.15*s),(.078*s,.17*s),(.092*s,.195*s),(.092*s,.2*s),(.08*s,.2*s),(.07*s,.17*s),(.08*s,.1*s),(0,.06*s)],(0,0,0),11,vary((1.,.8,.64),.14),dens=.7); och=speck(.1,.1); [poly('stucco',[(math.cos(a+e*.11)*.1015*s,(.09+.011*f)*s,math.sin(a+e*.11)*.1015*s) for e,f in ((-1,0),(0,-1),(1,0),(0,1))],[(0,0)]*4,[(och,.05,.05)]*4,(.05,.035,.025),(math.cos(a),0,math.sin(a)),False) for a in (.4,2.5,4.6)]
r=random.Random(5)
for i in range(11): olla(78.45+i*.235+r.uniform(-.015,.015),78.69+r.uniform(-.01,.02),r.uniform(.95,1.12),rot=r.random()*6)
for i in range(6): olla(78.56+i*.235+r.uniform(-.02,.02),78.69,r.uniform(.9,1.02),.2,r.random()*6,i%3==1)
for i in range(4): olla(82.05+.24*i,78.72+r.uniform(-.02,.05),1.05,rot=i); lathe('loam',[(.08,0),(0,.012)],(82.05+.24*i,.165,78.73),10,(.9,.85,.78),dens=.4); tuft(82.05+.24*i,78.74,9,.16,.03,(.42,.6,.26),.17)
with at(84.6,78.64): # canes for the beans, and stakes, leaning
    for i in range(18): a=r.uniform(-.28,.28); tube('straw' if i%3 else 'wood_fine',[(a,0,.24+r.uniform(-.06,.05)),(a*.7+r.uniform(-.05,.05),1.2,.1),(a*.8+r.uniform(-.1,.1),2.2+r.uniform(-.3,.25),.0+r.uniform(0,.04))],[.011,.01,.006],vary((1.08,.92,.64),.18),5,.4)
    coil(0,.9,.13,.25,turns=2,t=.007,axis=lambda p:(p[0]*.95,p[1],.13+(p[2]-.13)*.35))
with wall(88.4,78.5,'+z',2.15): # onions and garlic hung to dry under the eave, herbs, three trays of figs
    pegrail(3.,8);
    for i,x in enumerate((-1.3,-.93,-.56,-.19,.19,.56,.93)):
        with moved(x,-.05,.09): (onions(10,.72) if i in (0,4) else onions(9,.55,'garlic') if i in (2,) else herbs(.36,((.52,.55,.34),(.5,.46,.3),(.62,.58,.4))[i%3],12))
for i in range(3): # reed trays
    with at(90.95+i*.07,78.74+i*.06,0,0):
        with lean(.16+.02*i): 
            for a in (-.42,0,.42): tube('wood_fine',[(a,.0,0),(a,1.15,0)],.011,vary((.8,.65,.48),.12),6,.5)
            for q in lines(.05,1.12,.045): tube('straw',[(-.47,q,.016),(.47,q+rnd.uniform(-.004,.004),.016)],.0085,vary((1.08,.92,.64),.16),4,.4)
with at(96.3,78.78,.3): basket(.24,.26); [lathe('stucco',[(0,-.035),(.04,-.03),(.052,0),(.036,.03),(.012,.045),(0,.045)],(a*.09,.22+(.045 if a==b==0 else 0),b*.09),10,vary((.62,.76,.4),.16),dens=.5) for a in (-1,0,1) for b in (-1,0,1)]
with at(97.6,78.84): lathe('terracotta',[(0,0),(.1,0),(.17,.1),(.18,.2),(.12,.3),(.06,.34),(.055,.38),(.07,.4),(.05,.4),(.045,.34)],(0,0,0),20,(.98,.8,.64),dens=.8); tube('terracotta',[(.05,.37,0),(.13,.38,0),(.17,.3,0),(.165,.2,0)],.013,(.98,.8,.64),6,.5); tube('terracotta',[(-.15,.2,0),(-.25,.3,0),(-.3,.37,0)],[.026,.02,.03],(.98,.8,.64),8,.5) # the watering pot
# ---------------------------------------------------------------- compost in its corner
for w,h,d,p in each('compost'):
    for s in (-1,1):
        for z in (-d/2+.05,0,d/2-.05): tube('bark',[(s*(w/2-.03),-.05,z),(s*(w/2-.03)+rnd.uniform(-.01,.01),h+rnd.uniform(.02,.09),z)],[.03,.025],vary(OAKW,.15),7,.6)
        n=9; wickerwall([(s*(w/2-.03),-.02,-d/2+.05+(d-.1)*i/(n-1)) for i in range(n)],h,20 if s<0 else 9,.0135,(.82,.66,.48),closed=False,stakes=False)
    n=9; wickerwall([(-w/2+.03+(w-.06)*i/(n-1),-.02,-s_*(d/2-.05)) for s_ in (-1,) for i in range(n)],h,9,.0135,(.8,.64,.46),closed=False,stakes=True); wickerwall([(-w/2+.03+(w-.06)*i/(n-1),-.02,-d/2+.05) for i in range(n)],h*.62,13,.0135,(.8,.64,.46),closed=False,stakes=True)
    H_=lambda x,z:(.4+.12*math.exp(-((x-.1)**2+(z-.15)**2)/.3)+.09*(fbm(x+50,z,.35,5)-.5))*(1-.3*clamp((-z-.35)/.5)); m=9; ch=lib.k.chart(Z,w,d,1.); 
    for i in range(m):
        for j in range(m): a,b=-w/2+.05,-d/2+.06; q=[(a+(w-.1)*u/m,b+(d-.12)*v/m) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]; mat='duff' if noise(i*1.,j*1.,2.2,3)>.36 else 'loam'; poly(mat,[(u,H_(u,v),v) for u,v in q],[(u/1.1,v/1.1) for u,v in q],[(ch,u-a,v-b) for u,v in q],[mul((.95,.88,.76),.7+.5*noise(u,v,.3,6)) for u,v in q],E2)
    blades([(x,H_(x,z)+.01,z) for x,z in [(rnd.uniform(-w/2+.1,w/2-.1),rnd.uniform(-d/2+.1,d/2-.1)) for _ in range(170)]],(.08,.3),lift=.05,tilt=.5); lch=speck(.3,.3)
    for _ in range(90): x,z=rnd.uniform(-w/2+.12,w/2-.12),rnd.uniform(-d/2+.12,d/2-.12); b=rnd.uniform(0,6.28); leaf((x,H_(x,z)+.012,z),N((math.cos(b),rnd.uniform(-.2,.35),math.sin(b))),N((-math.sin(b),rnd.uniform(-.3,.3),math.cos(b))),rnd.uniform(.05,.12),vary(rnd.choice(((.5,.6,.24),(.72,.6,.24),(.6,.42,.2),(.42,.34,.18))),.2),(lch,.1,.1))
    with at(-.25,.1,.5,.3):
        with lean(.14,.1): hayfork(1.6)
for x,z,a in ((76.05,87.0,.3),(95.0,90.5,1.2)): # what was pulled this morning, a hoe laid down beside it
    with at(x,z,a):
        basket(.21,.2); r=random.Random(int(x))
        for i in range(11): q=r.uniform(0,6.3); e=.14*r.random()**.5; c=(e*math.cos(q),.18+r.uniform(0,.05),e*math.sin(q)); d=N((math.cos(q+1),r.uniform(-.1,.3),math.sin(q+1))); u=N(X(d,E2)); v=X(u,d); lathe('stucco',[(0,-.05),(.006,-.035),(.026,-.012),(.034,.008),(.02,.026),(.008,.032),(0,.034)],(0,0,0),8,vary(((1.05,.9,.86),(1.02,1.,.86))[i%2],.1),axis=lambda p,c=c,d=d,u=u,v=v:V(c,V(K(u,p[0]),V(K(d,p[1]),K(v,p[2])))),dens=.5); [tube('straw',[V(c,K(d,.03)),V(c,V(K(d,.1),(0,.03,0))),V(c,V(K(d,.17),(r.uniform(-.04,.04),r.uniform(-.03,.03),r.uniform(-.04,.04))))],[.004,.006,.001],vary((.44,.62,.24),.2),4,.3,caps=False) for _ in range(3)]
        with at(.42,.12,.5):
            with pose(lambda p:(p[1]-.6,.022+p[2]*.4-min(0,p[0])*.0,p[0])): mattock(1.2,False)
for x,z,k_ in ((86.55,88.05,'jar'),(86.5,89.05,'jug')): pot(k_,x,0,z,1.3 if k_=='jar' else 1.5,(1.,.85,.7),seg=20)
lantern(66.53,2.12,87.35,'+x',.3); lantern(104.97,2.12,89.95,'-x',.3); lantern(82.4,2.35,78.53,'+z',.34); lantern(98.3,2.35,78.53,'+z',.34)
finish()
