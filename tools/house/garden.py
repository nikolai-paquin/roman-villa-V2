"""What the gardens and the farm outside share (zones aviary, terrace, kgarden, granary, fold): ground in patches, kerbs, tile roofs and copings, nets on ropes, flagstones, plain columns. `from garden import *` brings farm.py and gear.py with it.
Everything is drawn by hand over the blocks: handmade() switches the block shell off."""
from gear import *
TAU=6.283185307; LAND=SH.get('heights')
def handmade(): lib.shell=lambda:None # nothing of the plain block shell: every wall, floor and opening is drawn in the zone file
def lightmap(n): # a smaller light map than the usual 1024 points square; bake.py reads the file
    lib.SIZE=n; open(lib.OUT+'/lightsize','w').write(str(n))
def height(x,z):
    """The height of the land at a point, from world.terrain."""
    q=LAND; a=clamp((x-q['x'])/q['step'],0,q['nx']-1.001); b=clamp((z-q['z'])/q['step'],0,q['nz']-1.001); i,j=int(a),int(b); u,v=a-i,b-j; H=lambda i,j:q['h'][j*q['nx']+i]; return (H(i,j)*(1-u)+H(i+1,j)*u)*(1-v)+(H(i,j+1)*(1-u)+H(i+1,j+1)*u)*v
inside=lambda r,x,z,m=0:min(x-r[0],r[0]+r[2]-x,z-r[1],r[1]+r[3]-z)+m # how far inside a rectangle [x,z,w,d]
wob=lambda x,z,a=.12,s=.6,o=0:a*2*(fbm(x,z,s,o+20)-.5)
gentle=lambda x,z:.018*2*(fbm(x,z,3.1,71)-.5)+.007*2*(noise(x,z,.6,75)-.5) # the ground lies a finger's breadth up or down
# ---------------------------------------------------------------- ground
def ground(rect,layers,y=gentle,step=.55,dens=.7,least=None):
    """Ground cut into patches. layers = [(surface or None, f(x,z)>0 where it lies, tint(x,z))...], the first that claims a spot has it; f None = all the rest. least(x,z) = the longest a piece may be there."""
    x0,z0,w,d=rect; ch=lib.k.chart(Z,w,d,dens); nx,nz=max(1,round(w/step)),max(1,round(d/step))
    def cell(a,b,c,e):
        if least and max(c-a,e-b)>least((a+c)/2,(b+e)/2)*1.01: m,n=(a+c)/2,(b+e)/2; [cell(*q) for q in ((a,b,m,n),(m,b,c,n),(a,n,m,e),(m,n,c,e))]; return
        P=[(a,b),(c,b),(c,e),(a,e)]
        for mat,f,tint in layers:
            A,P=(P,[]) if f is None else cut(P,f)[:2]
            if len(A)>2 and mat: su,sv=SCALE[mat]; poly(mat,[(p,y(p,q),q) for p,q in A],[(p/su,-q/sv) for p,q in A],[(ch,p-x0,q-z0) for p,q in A],[tint(p,q) for p,q in A] if callable(tint) else tint,E2)
            if len(P)<3: break
    for i in range(nx):
        for j in range(nz): cell(x0+w*i/nx,z0+d*j/nz,x0+w*(i+1)/nx,z0+d*(j+1)/nz)
def edgetiles(P,h=.055,t=.034,L=.42,tint=(.84,.68,.55),y=lambda x,z:0,lean_=.12,gone=.03,mat='terracotta',seed=0):
    """A kerb of roof tiles set on edge along the points P=[(x,z)...], here and there one sunk, chipped or missing."""
    r=random.Random(seed+len(P)); ch=lib.k.chart(Z,1.2,.6,.8); su,sv=SCALE[mat]
    for (ax,az),(bx,bz) in zip(P,P[1:]):
        D_=math.dist((ax,az),(bx,bz)); n=max(1,round(D_/L)); ux,uz=(bx-ax)/D_,(bz-az)/D_
        for i in range(n):
            if r.random()<gone: continue
            a0,a1=D_*i/n+.004,D_*(i+1)/n-.004; hh=h*r.uniform(.7,1.12); q=r.uniform(-lean_,lean_)*h; o=r.uniform(-.006,.006); tt=vary(mix(tint,(.5,.5,.4),.55*r.random()**1.6),.2); hb=hh*r.uniform(.9,1.05); W=lambda a,s,v:(ax+ux*a-uz*(s+o+q*v/h),0,az+uz*a+ux*(s+o+q*v/h)); u0,v0=r.random(),r.random(); c0=r.uniform(.05,.75),r.uniform(.05,.4)
            def at_(a,s,v): x,_,z=W(a,s,v); return (x,y(x,z)+v,z)
            R=[(-t/2,-.03),(-t/2,-.007),(-t/2+.007,0),(t/2-.007,0),(t/2,-.007),(t/2,-.03)]
            for k_ in range(5):
                (s0,v0_),(s1,v1_)=R[k_],R[k_+1]; pt=[at_(a0,s0,hh+v0_ if k_ else -.02),at_(a1,s0,hb+v0_ if k_ else -.02),at_(a1,s1,hb+v1_ if k_<4 else -.02),at_(a0,s1,hh+v1_ if k_<4 else -.02)]; nn=(-uz*(k_-2),1.2-abs(k_-2)*.55,ux*(k_-2)); poly(mat,pt,[(u0+a0/su,v0+k_*.03),(u0+a1/su,v0+k_*.03),(u0+a1/su,v0+k_*.03+.03),(u0+a0/su,v0+k_*.03+.03)],[(ch,c0[0],c0[1]+k_*.03),(ch,c0[0]+.4,c0[1]+k_*.03),(ch,c0[0]+.4,c0[1]+k_*.03+.03),(ch,c0[0],c0[1]+k_*.03+.03)],tt if k_ in (1,2,3) else mul(tt,.72),nn,False)
            for a,sg in ((a0,-1),(a1,1)): poly(mat,[at_(a,-t/2,-.02),at_(a,t/2,-.02),at_(a,t/2,hh-.007),at_(a,-t/2,hh-.007)],[(0,0),(.05,0),(.05,.1),(0,.1)],[(ch,c0[0]+.02*q_,c0[1]) for q_ in range(4)],mul(tt,.8),(ux*sg,0,uz*sg),False)
STONES=((.80,.70,.56),(.70,.62,.51),(.86,.77,.63),(.62,.56,.48),(.76,.63,.48),(.83,.75,.64))
def flagstones(rect,row=.62,L=(.7,1.25),along='x',stones=STONES,mat='marble',y=.012,gap=.012,inside_=None,seed=0,dens=1.,worn=None,cell=.42):
    """Squared slabs laid in rows of unequal width with broken joints, their edges rubbed round, moss and earth in the joints; inside_(x,z)>0 = where they lie; worn(x,z) = how light the stone is there."""
    x0,z0,w,d=rect; r=random.Random(seed+int(x0*7+z0)); A,B=(w,d) if along=='x' else (d,w); m=max(1,round(B/row)); su,sv=SCALE[mat]; ch=lib.k.chart(Z,A,B,dens); bs=[0]
    for _ in range(m): bs.append(bs[-1]+r.uniform(.72,1.3))
    bs=[v*B/bs[-1] for v in bs]; X_=(lambda p,q:(x0+p,z0+q)) if along=='x' else (lambda p,q:(x0+q,z0+p)); n0=X_(0,0)
    for j in range(m):
        b0,b1=bs[j]+gap/2,bs[j+1]-gap/2; a=-r.uniform(0,.6)
        while a<A-.02:
            l=r.uniform(*L)*(.6 if r.random()<.16 else 1); a0,a1=max(0,a)+gap/2*r.uniform(.6,1.5),min(A,a+l)-gap/2*r.uniform(.6,1.5); a+=l
            if a1-a0<.05: continue
            P=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)]
            if r.random()<.22: c_=r.randrange(4); e1,e2=r.uniform(.03,.11),r.uniform(.03,.09); p0,p1,p2=P[c_],P[c_-1],P[(c_+1)%4]; t1,t2=e1/max(.12,math.dist(p0,p1)),e2/max(.12,math.dist(p0,p2)); t1,t2=min(.4,t1),min(.4,t2); P[c_:c_+1]=[(p0[0]+(p1[0]-p0[0])*t1,p0[1]+(p1[1]-p0[1])*t1),(p0[0]+(p2[0]-p0[0])*t2,p0[1]+(p2[1]-p0[1])*t2)] # a corner knocked off
            if inside_:
                P=cut(P,lambda p,q:inside_(*X_(p,q)))[0]
                if len(P)<3: continue
            cx,cy=sum(p for p,_ in P)/len(P),sum(q for _,q in P)/len(P); ins=lambda p,q,e=.014:(p+(cx-p)*min(.4,e/max(.03,abs(p-cx)))*(abs(p-cx)>.02),q+(cy-q)*min(.4,e/max(.03,abs(q-cy)))*(abs(q-cy)>.02)); I=[ins(p,q) for p,q in P]; ou,ov=r.random(),r.random(); t0=vary(r.choice(stones),.12); tx,ty,lift=r.uniform(-.006,.006),r.uniform(-.006,.006),r.uniform(-.003,.003); Y=lambda p,q:y+lift+(p-cx)*tx+(q-cy)*ty; H=lambda p,q,o:(lambda c:(c[0],Y(p,q)-o,c[1]))(X_(p,q))
            def T(p,q): g=X_(p,q); f=.72+.52*fbm(g[0],g[1],.75,81); e=clamp(1-min(p-a0,a1-p,q-b0,b1-q)/.07); c=mul(t0,f*(worn(*g) if worn else 1)); return mix(c,(.36,.36,.25),e*.45*clamp(noise(g[0],g[1],.5,83)*2-.5))
            na,nb=max(1,round((a1-a0)/cell)),max(1,round((b1-b0)/cell)); IA=[a0+.014+(a1-a0-.028)*i/na for i in range(na+1)]; IB=[b0+.014+(b1-b0-.028)*i/nb for i in range(nb+1)]; pieces=[I]
            for ax,vs in ((0,IA[1:-1]),(1,IB[1:-1])):
                for v in vs: pieces=[q for pc in pieces for q in cut(pc,lambda p,q,ax=ax,v=v:(p if ax==0 else q)-v)[:2] if len(q)>2]
            for pc in pieces: poly(mat,[H(p,q,0) for p,q in pc],[(p/su+ou,q/sv+ov) for p,q in pc],[(ch,p,q) for p,q in pc],[T(p,q) for p,q in pc],E2)
            for i in range(len(P)): p,q,pi,qi=P[i],P[(i+1)%len(P)],I[i],I[(i+1)%len(P)]; n=X_(p[0]+q[0]-2*cx,p[1]+q[1]-2*cy); poly(mat,[H(*pi,0),H(*qi,0),H(*q,.022),H(*p,.022)],[(e[0]/su+ou,e[1]/sv+ov) for e in (pi,qi,q,p)],[(ch,*e) for e in (pi,qi,q,p)],[T(*pi),T(*qi),mul(t0,.36),mul(t0,.36)],((n[0]-n0[0])*.8,1,(n[1]-n0[1])*.8))
# ---------------------------------------------------------------- roofs of real tiles
LICHEN=((1.,.9,.8),(1.04,.96,.84),(.86,.72,.6),(.95,.82,.7),(.74,.64,.54),(.9,.88,.7),(1.06,.9,.76))
def clayhue(t): return vary(mul3(rnd.choice(LICHEN),t),.12)
mul3=lambda a,b:tuple(x*y for x,y in zip(a,b))
def cover(P,up,out,L,r0=.088,r1=.07,tint=(1,1,1),sides=5,plug=True,ch=None):
    """One half-round tile from P upwards, wider at its foot so that it laps over the one below."""
    s=N(X(up,out)); ch=ch or lib.k.chart(Z,.28,L,.5); u0=rnd.random(); pt=lambda e,a:V(V(V(P,K(up,e*L)),K(s,math.cos(a)*(r1 if e else r0))),K(out,math.sin(a)*(r1 if e else r0)*.95+(0 if e else .012)))
    for j in range(sides):
        a,b=math.pi*j/sides,math.pi*(j+1)/sides; n=V(K(s,math.cos((a+b)/2)),K(out,math.sin((a+b)/2))); lib.k.poly(Z,'tiles',[pt(0,a),pt(1,a),pt(1,b),pt(0,b)],[(u0+j/sides*.3,.06),(u0+j/sides*.3,.94),(u0+(j+1)/sides*.3,.94),(u0+(j+1)/sides*.3,.06)],[(ch,.28*j/sides,0),(ch,.28*j/sides,L),(ch,.28*(j+1)/sides,L),(ch,.28*(j+1)/sides,0)],tint,n,True,True)
    if plug: poly('tiles',[pt(0,math.pi*j/sides) for j in range(sides+1)],[(.1+.02*j,.5) for j in range(sides+1)],[(ch,.28*j/sides,.02) for j in range(sides+1)],mul(tint,.5),K(up,-1),False)
def tileslope(P,u,up,W,L,tint=(1,1,1),row=.45,tile=.56,lo=lambda b:0.,hi=None,dens=.7,ends=True,sides=5,covers=True):
    """A slope of pan and cover tiles: P = its lower left corner, u along the eave, up along the slope. lo(b), hi(b) = where the slope begins and ends at b metres up (hips)."""
    n=N(X(up,u)) if D(X(up,u),E2)>0 else N(X(u,up)); hi=hi or (lambda b:W); m=max(1,round(L/tile)); k_=max(1,round(W/row)); row=W/k_; tl=L/m; ch=lib.k.chart(Z,W,L,dens); at_=lambda a,b,o:V(V(V(P,K(u,a)),K(up,b)),K(n,o))
    for j in range(m):
        b0,b1=j*tl,(j+1)*tl
        for i in range(k_):
            a0,a1=i*row,(i+1)*row; q=[(max(a0,lo(b0)),b0),(min(a1,hi(b0)),b0),(min(a1,hi(b1)),b1),(max(a0,lo(b1)),b1)]
            if q[1][0]-q[0][0]<.01: continue
            if q[2][0]<q[3][0]: e=(q[2][0]+q[3][0])/2; q[2]=(e,b1); q[3]=(e,b1)
            q=[q[0],q[1],q[2]]+([q[3]] if q[2][0]-q[3][0]>1e-3 else []); t=clayhue(tint); poly('tiles',[at_(a,b,.016 if b<b1-1e-6 else .002) for a,b in q],[((a+(i%2)*0)/(row*2),(b-b0)/tl*.98+.01) for a,b in q],[(ch,a,b) for a,b in q],t,n,False)
            poly('tiles',[at_(q[0][0],b0,.016),at_(q[1][0],b0,.016),at_(q[1][0],b0,-.012),at_(q[0][0],b0,-.012)],[(.1,.02),(.4,.02),(.4,.05),(.1,.05)],[(ch,q[0][0],b0),(ch,q[1][0],b0),(ch,q[1][0],b0+.02),(ch,q[0][0],b0+.02)],mul(t,.6),K(up,-1),False)
    if covers:
        for i in range(k_+1):
            for j in range(m):
                a=i*row; b0,b1=j*tl,(j+1)*tl; a=min(W-.02,max(.02,a))
                if a<lo(b0)+.03 or a>hi(b0)-.03: continue
                c1=b1 if lo(b1)<=a<=hi(b1) else next((b0+(b1-b0)*e/8 for e in range(8,0,-1) if lo(b0+(b1-b0)*e/8)<=a<=hi(b0+(b1-b0)*e/8)),b0)
                if c1-b0<.1: continue
                cover(at_(a+rnd.uniform(-.006,.006),b0-(.035 if j==0 else .02),.004),N(V(up,K(u,rnd.uniform(-.012,.012)))),n,c1-b0+.05,tint=clayhue(tint),sides=sides,plug=ends)
def ridge(p,q,out=E2,tint=(1,1,1),r=.12,L=.46,sides=6):
    """Big half-round tiles along a ridge or up a hip, bedded in mortar."""
    D_=math.dist(p,q); n=max(1,round(D_/L)); d=N(S(q,p)); o=N(S(out,K(d,D(out,d))))
    for i in range(n): cover(V(V(p,K(d,D_*i/n-.02)),K(o,-.03+rnd.uniform(-.004,.006))),N(V(d,K(X(d,o),rnd.uniform(-.015,.015)))),o,D_/n+.055,r,r*.84,clayhue(tint),sides)
def coping(axis,a0,a1,lo,hi,y,tint=(1,1,1),rise=.15,over=.07,row=.45,covers=True):
    """The tiled top of a garden wall: a small roof falling to both sides, half-round tiles over its ridge. lo..hi = the wall's thickness."""
    c=(lo+hi)/2; half=(hi-lo)/2+over; L=math.hypot(half,rise); W=(lambda a,yy,o:(a,yy,c+o)) if axis=='x' else (lambda a,yy,o:(c+o,yy,a)); u=E1 if axis=='x' else E3
    for sg in (-1,1):
        up=N(S(W(0,rise,0),W(0,0,sg*half))); tileslope(W(a0,y+.015,sg*half),u,up,a1-a0,L,tint,row,L,sides=4,covers=covers)
        su,sv=SCALE['limewash']; ch=lib.k.chart(Z,a1-a0,over+.03,.5); q=[(a0,half-.005),(a1,half-.005),(a1,half-over),(a0,half-over)]; lib.k.poly(Z,'terracotta',[W(a,y+(.002 if o>half-over+.01 else -.004),sg*o) for a,o in q],[(a/.6,o/.6) for a,o in q],[(ch,a-a0,half-o) for a,o in q],mul(tint,.7),(0,-1,0)) # its underside
    ridge(W(a0,y+rise,0),W(a1,y+rise,0),E2,tint,.1,.46,5)
    for a,s in ((a0,-1),(a1,1)): poly('stucco',[W(a,y,-half),W(a,y,half),W(a,y+rise+.02,0)],[(0,0),(.4,0),(.2,.15)],[(lib.k.chart(Z,.4,.2,.6),q,.05) for q in (.1,.3,.2)],(.85,.78,.66),S(W(s,0,0),W(0,0,0)))
def pyramid(cx,cz,half,y,slope,tint=(1,1,1),row=.45,tile=.5,sides=5):
    """A small square roof with four hips."""
    rise=half*slope; L=math.hypot(half,rise); up_=(half/L,rise/L)
    for a in range(4):
        c,s=math.cos(a*math.pi/2),math.sin(a*math.pi/2); o=(c,0,s); u=(-s,0,c); P=V((cx,y,cz),V(K(o,half),K(u,-half))); up=V(K(o,-up_[0]),(0,up_[1],0)); f=half/L; tileslope(P,u,up,2*half,L,tint,row,tile,lambda b:b*f,lambda b:2*half-b*f,sides=sides)
        h0=V((cx,y,cz),V(K(o,half),K(u,half))); ridge(V(h0,(0,.02,0)),(cx,y+rise+.02,cz),N(V(V(o,u),(0,2/slope,0))),tint,.1,.42,5)
def conetiles(cx,cz,r0,y0,y1,rows=40,tile=.55,tint=(1,1,1),top=.35):
    """A round roof: courses of pan tiles cut to the curve, cover tiles over every joint; near the top every other row stops."""
    slope=math.hypot(r0,y1-y0); m=round(slope*(1-top/r0)/tile); rr=lambda j:r0+(top-r0)*j/m; yy=lambda r:y0+(y1-y0)*(1-r/r0); P=lambda r,a,o=0.:(cx+r*math.cos(a),yy(r)+o,cz+r*math.sin(a)); ch=lib.k.chart(Z,2*r0,2*r0,.6); lm=lambda p:(ch,p[0]-cx+r0,p[2]-cz+r0)
    for j in range(m):
        ra,rb=rr(j),rr(j+1); n=rows
        while TAU*ra/n<.27: n//=2
        for i in range(n):
            a0,a1=TAU*i/n,TAU*(i+1)/n; am=(a0+a1)/2; nn=N((math.cos(am)*(y1-y0),r0,math.sin(am)*(y1-y0))); t=clayhue(tint); q=[P(ra,a0,.02),P(ra,a1,.02),P(rb,a1,.004),P(rb,a0,.004)]; w=min(.5,.5*TAU*ra/n/.45); u0=.5*(i%2); poly('tiles',q,[(u0,.01),(u0+w,.01),(u0+w*.5+w*.5*rb/ra,.98),(u0+w*.5-w*.5*rb/ra,.98)],[lm(p) for p in q],t,nn,False)
            q=[P(ra,a0,.02),P(ra,a1,.02),P(ra,a1,-.02),P(ra,a0,-.02)]; poly('tiles',q,[(.1,.02),(.4,.02),(.4,.05),(.1,.05)],[lm(p) for p in q],mul(t,.55),(math.cos(am),-.2,math.sin(am)),False)
            up=N(S(P(rb,a0),P(ra,a0))); w=.088*min(1,TAU*ra/n/.42); cover(V(P(ra,a0,.012),K(up,-.03)),up,N((math.cos(a0)*(y1-y0),r0,math.sin(a0)*(y1-y0))),math.dist(P(rb,a0),P(ra,a0))+.05,w,w*.8,clayhue(tint),5,ch=lib.k.chart(Z,.28,tile,.35))
# ---------------------------------------------------------------- nets
HEMP=(.96,.93,.86); GUT=(1.5,1.42,1.25)
def netsheet(P,W,H_,m=(6,8),scale=1.,tint=HEMP,n=None,dens=.35,uv0=None):
    """A piece of net: P(s,t) places it, s and t from 0 to 1; W and H_ = its size in metres along s and t."""
    ch=lib.k.chart(Z,W,H_,dens); q=.34*scale; u0,v0=uv0 or (rnd.random(),rnd.random()); a,b=m
    for i in range(a):
        for j in range(b):
            I=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; A=[P(c/a,d/b) for c,d in I]; lib.k.poly(Z,'net',A,[(u0+c/a*W/q,v0+d/b*H_/q) for c,d in I],[(ch,c/a*W,d/b*H_) for c,d in I],tint,n or N(X(S(A[1],A[0]),S(A[3],A[0]))),True,True)
def nethang(p,q,y0,y1,n,belly=.05,tie=.36,scale=1.,tint=HEMP,ropes=(1,1,1),cord=.0085,hooks=True,rtint=(.86,.72,.52),fine=2):
    """A net hung between two points (x,z) from a rope along the top to a rope along the foot, tied at every hook, its edges drawn in between them and its middle a little full. n = the side it bellies to. ropes = top, foot, sides."""
    W=math.dist(p,q); m=max(1,round(W/tie)); H_=y1-y0; d=((q[0]-p[0])/W,0,(q[1]-p[1])/W); ph=rnd.uniform(0,6); bel=lambda s,t:belly*(math.sin(math.pi*min(1,max(0,s)))**.6)*(math.sin(math.pi*t)**.8*(1.25-.5*t))+.006*math.sin(s*W*4.1+ph)*math.sin(math.pi*t); sc=lambda s:abs(math.sin(math.pi*s*m))
    def P(s,t): lo=y0+.022*sc(s); hi=y1-.028*sc(s); o=bel(s,t); dr=.012*math.sin(math.pi*t)*(1 if s<.5 else -1)*(s in (0,1)); return (p[0]+d[0]*(W*s+dr)+n[0]*o,lo+(hi-lo)*t,p[1]+d[2]*(W*s+dr)+n[2]*o)
    netsheet(P,W,H_,(m*fine,max(4,round(H_/.32))),scale,tint,n)
    for on_,t,sg in ((ropes[0],1,1),(ropes[1],0,-1)):
        if not on_: continue
        tube('sacking',[P(i/(m*2),t) for i in range(m*2+1)],cord,rtint,4,.3,caps=False)
        for i in range(m+1):
            c=P(i/m,t)
            if hooks: tube('sacking',[V(c,K(n,.012)),V(c,(0,sg*.03,0)),V(c,V((0,sg*.05,0),K(n,-.006))),V(c,V((0,sg*.012,0),K(n,-.014)))],cord*.6,mul(rtint,.9),3,.2,caps=False)
    if ropes[2]:
        for s in (0,1): tube('sacking',[P(s,j/8) for j in range(9)],cord*.8,rtint,4,.3,caps=False)
# ---------------------------------------------------------------- stone
def tuscan(x,z,h,r,y=0,tint=(.93,.88,.79),seg=20,mat='marble',plinth=True,square=None):
    """A plain column: square plinth, one round of base, a swelling shaft, a simple capital with its square slab."""
    q=square or r*1.35; b=r*.42
    with here(x,z,0,y):
        if plinth: box(mat,(-q,0,-q),(q,b,q),.012,mul(tint,.92),0,('-y',),dens=.7)
        b0=b if plinth else 0; T0=[(r*1.0,b0)]+[(r*(1.12+.2*math.cos(a)),b0+r*(.24+.22*math.sin(a))) for a in [math.pi*(-.5+i/6) for i in range(7)]]+[(r*1.1,b0+r*.52),(r*1.08,b0+r*.6),(r*1.0,b0+r*.72)]; s0=b0+r*.72; s1=h-r*1.02; sh=[(r*(1+.02*math.sin(math.pi*t)-.15*t**1.6),s0+(s1-s0)*t) for t in (.12,.3,.5,.7,.88,1)]; rt=r*.85
        cap=[(rt*1.1,s1+.004),(rt*1.13,s1+r*.05),(rt*1.1,s1+r*.1),(rt,s1+r*.12),(rt,s1+r*.36),(rt*1.08,s1+r*.38),(rt*1.1,s1+r*.44),(rt*1.32,s1+r*.62),(rt*1.4,s1+r*.7)]; lathe(mat,T0+sh+cap,(0,0,0),seg,tint,lambda t,i:1+.006*math.sin(2*t+i),dens=.9); box(mat,(-q*.95,s1+r*.7,-q*.95),(q*.95,h,q*.95),.01,tint,0,('+y',),dens=.7)
def reveal(axis,a,b,lo,hi,y0,y1,tint=(.9,.82,.68),mat='limewash',head='oldwood',htint=(.72,.6,.48),sill=None):
    """The two sides and the top of an opening through a wall. axis 'x': the wall runs along x, the opening from x=a to b, the wall from z=lo to hi."""
    W=(lambda u,y,t:(u,y,t)) if axis=='x' else (lambda u,y,t:(t,y,u)); su,sv=SCALE[mat]
    for u,s in ((a,1),(b,-1)): ch=lib.k.chart(Z,hi-lo,y1-y0); q=[(lo-.02,y0),(hi+.02,y0),(hi+.02,y1),(lo-.02,y1)]; poly(mat,[W(u,y,t) for t,y in q],[(t/su+u,y/sv) for t,y in q],[(ch,min(hi-lo,max(0,t-lo)),y-y0) for t,y in q],[mul(tint,.7),mul(tint,.7),tint,tint],S(W(s,0,0),W(0,0,0)),False)
    n=2 if hi-lo<.6 else 3
    for i in range(n): t0,t1=lo-.055+(hi-lo+.11)*i/n,lo-.055+(hi-lo+.11)*(i+1)/n-.008; c=(t0+t1)/2; timber(W(a-.28,y1+.085,c),W(b+.28,y1+.085,c),t1-t0,.17,vary(htint,.12),head,.014,segs=2,dens=.8)
    if sill: ch=1; lo_,hi_=W(a-.02,-.12,lo-.04),W(b+.02,.012,hi+.04); box(sill,lo_,hi_,.014,(.86,.8,.7),0 if axis=='x' else 2,('-y',))
def weathered(base=(1,.955,.87),seed=0,top=3.2,foot=.5,low=(.55,.5,.34),green=.35,**o):
    """Garden limewash: mud and green algae creeping up from the ground, long dark streaks from the coping."""
    f=limes(base,low,foot,seed,top,.5,0.,.36,**o)
    def t(a,y): c=f(a,y); g=clamp((fbm(a,y*.7,1.1,seed+31)*1.9-.72))*math.exp(-max(0,y)/1.1)*green*2; return mix(c,(.5,.55,.36),clamp(g))
    return t
def oscillum(x,y,z,rot,r=.13,top=.3,tint=(.98,.93,.85),kind=0): # a marble disc or shield hung to turn in the wind
    with here(x,z,rot,y):
        with upright(): lathe('marble',[(0,.018),(r*.4,.017),(r*.78,.012),(r*.84,.02),(r,.018),(r,-.018),(r*.84,-.02),(r*.78,-.012),(0,-.016)],(0,0,0),20,tint,dens=.9)
        for sg in (1,-1): # a simple head of leaves in relief
            for i in range(8): a=i/8*TAU; q=V((0,0,0),(math.cos(a)*r*.38,math.sin(a)*r*.38,sg*.018)); lathe('marble',[(0,0),(.022,.004),(.013,.013),(0,.016)],(0,0,0),6,tint,axis=lambda p,q=q,a=a,sg=sg:V(q,(p[0]*math.cos(a)*1.9-p[2]*math.sin(a),p[0]*math.sin(a)*1.9+p[2]*math.cos(a),sg*p[1])),dens=.2)
        rope((0,r-.01,0),(0,r+top,0),.003,seg=2,sides=4)

def turned(mat,prof,tint,seg=24,rfun=None,dens=.9,smooth=True):
    """A lathe whose colour is a function: tint(angle, height)."""
    su,sv=SCALE[mat]; L=[0]; [L.append(L[-1]+math.dist(a,b)) for a,b in zip(prof,prof[1:])]; R=max(p[0] for p in prof); W=TAU*R; ch=lib.k.chart(Z,W,L[-1],dens); rep=max(1,round(W/su)); rf=rfun or (lambda t,i:1); P=lambda j,i:(lambda t,r:(r*math.cos(t),prof[i][1],r*math.sin(t)))(j/seg*TAU,prof[i][0]*rf(j/seg*TAU,i)); u0=rnd.random()
    for i in range(len(prof)-1):
        for j in range(seg):
            I=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; Q=[P(*q) for q in I]; m=(j+.5)/seg*TAU; dr,dy=prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]; keep=[e for e in range(4) if math.dist(Q[e],Q[e-1])>1e-5]
            if len(keep)<3: continue
            poly(mat,[Q[e] for e in keep],[(u0+I[e][0]/seg*rep,L[I[e][1]]/sv) for e in keep],[(ch,I[e][0]/seg*W,L[I[e][1]]) for e in keep],[tint(I[e][0]/seg*TAU,prof[I[e][1]][1]) for e in keep],(math.cos(m)*dy,-dr,math.sin(m)*dy),smooth)
def aged(tint,seed=0,foot=.5,green=.5,shade=2.2): # stone out of doors: splashed foot, a green bloom on the side away from the sun, runs of dirt
    def t(a,y): c=mul(tint,.8+.36*fbm(math.cos(a)*.3+seed,y*.35+math.sin(a)*.3,.5,seed+7)); c=mix(c,mul(tint,.58),clamp(noise(a*2.2+seed,y*.12,.45,seed)*2.2-1.25)*.7); g=clamp((.5+.5*math.cos(a-shade))*fbm(a,y,.6,seed+3)*1.9-.55)*green*math.exp(-max(0,y)/1.6); c=mix(c,(.44,.48,.3),clamp(g)); return mix(c,(.5,.41,.3),clamp((.5+.7*noise(a*1.5,seed,.5,3))*math.exp(-max(0,y)/foot*2.4))*.75)
    return t
def pillar(x,z,h,r,y=0,tint=(.93,.88,.79),seed=0,flutes=20,square=None,low=None,mat='marble',shaft=None,rot=0,shade=2.2,green=.5):
    """A Tuscan column as they were really finished: plinth, round base, fluted shaft (low=(height, colour) = its lower part smooth and painted), capital with its square slab."""
    q=square or r*1.35; b=r*.42; sm=shaft or mat
    with here(x,z,rot,y):
        tt=aged(tint,seed,.4,green,shade); box(mat,(-q,0,-q),(q,b,q),.012,mul(tint,.74),0,('-y',),dens=.8); T0=[(r*1.0,b)]+[(r*(1.12+.2*math.cos(a)),b+r*(.24+.22*math.sin(a))) for a in [math.pi*(-.5+i/6) for i in range(7)]]+[(r*1.1,b+r*.52),(r*1.08,b+r*.6),(r*1.0,b+r*.72)]; turned(mat,T0,tt,24)
        s0,s1=b+r*.72,h-r*1.02; R=lambda y_:r*(1+.02*math.sin(math.pi*(y_-s0)/(s1-s0))-.15*((y_-s0)/(s1-s0))**1.6); hl=low[0] if low else s0; fl=lambda t,i:1-(.075 if round(t/TAU*flutes*3)%3 else 0)
        if low: lt=aged(low[1],seed+5,.35,green*.6,shade); turned(sm,[(R(v),v) for v in lines(s0,hl,.34)],lambda a,v:mix(lt(a,v),mul(tint,.8),clamp((fbm(a*1.3,v,.45,seed+9)-.6)*7)),27); turned(sm,[(R(hl),hl),(R(hl)*1.0,hl+.012)],lambda a,v:mul(tint,.7),27)
        ys=lines(hl+.012*bool(low),s1-.02,.62); prof=[(R(ys[0]),ys[0])]+[(R(v),v) for v in ys[1:]]; turned(sm,prof,tt,flutes*3,lambda t,i:fl(t,i) if 0<i<len(prof)-1 or low and i==0 else 1.)
        rt=r*.85; turned(mat,[(rt,s1-.02),(rt*1.1,s1+.004),(rt*1.13,s1+r*.05),(rt*1.1,s1+r*.1),(rt,s1+r*.12),(rt,s1+r*.36),(rt*1.08,s1+r*.38),(rt*1.1,s1+r*.44),(rt*1.32,s1+r*.62),(rt*1.4,s1+r*.7)],tt,24); box(mat,(-q*.95,s1+r*.7,-q*.95),(q*.95,h,q*.95),.01,mul(tint,.9),0,('+y',),dens=.8)
IVY=((.5,.68,.26),(.42,.6,.22),(.64,.72,.27),(.78,.66,.24),(.8,.42,.18))
def trellis(axis,f,sg,a0,a1,y0,y1,gap=.3,tint=(.95,.8,.6),climb=0,seed=0,hues=IVY,diamond=True):
    """Reeds tied crosswise against a wall in a frame of poles; climb = how many leaves of ivy or rose grow up it."""
    r=random.Random(seed+int(a0*10)); W=(lambda a,y,o=0.:(a,y,f+sg*(.05+o))) if axis=='x' else (lambda a,y,o=0.:(f+sg*(.05+o),y,a)); w,h=a1-a0,y1-y0; T=lambda:vary(tint,.2)
    for a in (a0,(a0+a1)/2,a1) if w>1.6 else (a0,a1): tube('bark' if r.random()<.5 else 'wood_fine',[W(a,-.05),W(a+r.uniform(-.01,.01),(y0+y1)/2,.004),W(a,y1+r.uniform(.04,.12))],[.021,.019,.016],T(),6,.5)
    for y in (y0+.06,y1-.03): tube('wood_fine',[W(a0-.07,y,.022),W(a1+.07,y+r.uniform(-.015,.015),.022)],.015,T(),6,.5)
    g=gap*1.414; L=[]; m=int((w+h)/g)+1
    for i in range(1,m):
        c=i*g; L.append(((min(c,w),max(0,c-w)),(max(0,c-h),min(c,h)),0)); c2=c-h; L.append(((max(0,c2),max(0,-c2)),(min(w,c2+h),min(h,w-c2)),1))
    for (p,q,k_) in L:
        if math.dist(p,q)<.12: continue
        j=lambda:r.uniform(-.012,.012); o=.03+.012*k_; tube('straw',[W(a0+p[0]+j(),y0+p[1]+j(),o),W(a0+(p[0]+q[0])/2+j(),y0+(p[1]+q[1])/2+j(),o+.004),W(a0+q[0]+j(),y0+q[1]+j(),o)],[.0075,.007,.0055],T(),5,.4,caps=False)
    if climb:
        ch=speck(.5,.5); n=max(1,round(w/.75)); stems=[]
        for i in range(n):
            a=a0+w*(i+.5)/n+r.uniform(-.1,.1); P=[W(a,-.03,.05)]; q=[(a,0)]
            for s in range(9): a=clamp(a+r.uniform(-.16,.16),a0-.05,a1+.05); q.append((a,y0*(s==0)+(h*.97)*(s+1)/9+r.uniform(-.05,.05))); P.append(W(*q[-1],.055))
            tube('bark',P,[.013*(1-.075*s) for s in range(10)],vary((.8,.7,.58),.2),5,.3); stems+=q
        for _ in range(climb):
            a,y=r.choice(stems); a+=r.gauss(0,.2); y+=r.gauss(0,.15); 
            if y<.12: continue
            s=r.uniform(.04,.075); b=r.uniform(-.7,.7); c,d=math.cos(b)*s,math.sin(b)*s; o=.06+r.random()*.055; tl=r.uniform(-.012,.02); L_=[(0,.42),(-.62,.72),(-.95,.05),(-.42,-.42),(0,-1.15),(.45,-.4),(.98,.08),(.6,.74)]; tt=vary(r.choice(hues),.22); nn=(r.uniform(-.4,.4),.5,sg) if axis=='x' else (sg,.5,r.uniform(-.4,.4)); Q=[W(a+u*c-v*d,y+u*d+v*c,o+.012*abs(u)+(.02+tl)*(v<-.9)) for u,v in L_]; poly('linen',Q,[(.1*u,.1*v) for u,v in L_],[(ch,clamp((a-a0)/w)*.45,clamp(y/y1)*.45)]*8,[mul(tt,.8 if q in (0,) else 1.05) for q in range(8)],nn)
def rubble(axis,f,sg,a0,a1,base,top,seed=0,cell=.9,tint=(.98,.9,.78),dens=.5,mat='fieldstone'):
    """A bare face of small fitted stones from the land up to a level top; base = a height or f(a)."""
    B=base if callable(base) else (lambda a:base); W=(lambda a,y,o:(a,y,f+sg*o)) if axis=='x' else (lambda a,y,o:(f+sg*o,y,a)); n=(0,0,sg) if axis=='x' else (sg,0,0); lo=min(B(a) for a in lines(a0,a1,1.)); ch=lib.k.chart(Z,a1-a0,top-lo,dens); su,sv=SCALE[mat]; L=lines(a0,a1,cell)
    def T(a,y): b=B(a); c=mul(tint,.74+.5*fbm(a,y,1.6,seed)); g=clamp(fbm(a,y*.6,.9,seed+4)*1.9-.7)*math.exp(-max(0,y-b)/1.2); c=mix(c,(.42,.46,.3),clamp(g*.9)); return mul(c,1-.4*clamp(noise(a,y*.1,.4,seed+2)*2-1.1)*clamp((y-top+1.6)/1.6))
    for a,b in zip(L,L[1:]):
        ya,yb=B(a),B(b); m=max(1,round((top-min(ya,yb))/cell))
        for j in range(m): q=[(a,ya+(top-ya)*j/m),(b,yb+(top-yb)*j/m),(b,yb+(top-yb)*(j+1)/m),(a,ya+(top-ya)*(j+1)/m)]; poly(mat,[W(p,y,.012*(noise(p,y,.8,seed+8)-.5)) for p,y in q],[(p/su+f*.3,y/sv) for p,y in q],[(ch,p-a0,y-lo) for p,y in q],[T(p,y) for p,y in q],n)
def slabrow(axis,a0,a1,lo,hi,y0,y1,L=1.05,tint=(.74,.67,.55),bev=.018,mat='marble',seed=0,dens=.7,skip=()):
    """Stone slabs end to end along a wall top."""
    r=random.Random(seed+int(a0*13)); m=max(1,round((a1-a0)/L)); c=[a0]+[a0+(a1-a0)*(i+r.uniform(-.14,.14))/m for i in range(1,m)]+[a1]
    for a,b in zip(c,c[1:]): d=r.uniform(-.004,.004); p,q=(a+.003,y0,lo+d),(b-.003,y1+r.uniform(-.003,.003),hi+d); box(mat,p if axis=='x' else (p[2],p[1],p[0]),q if axis=='x' else (q[2],q[1],q[0]),bev,vary(mul(tint,.86+.3*noise(a,lo,1.3,7)),.09),0 if axis=='x' else 2,skip,dens=dens)
def tilescreen(axis,f,sg,a0,a1,y0,y1,deep=.09,r=.09,tint=(.95,.8,.7),back=(.34,.27,.21)):
    """Openwork of half-round tiles stacked like fish scales in a framed opening."""
    W=(lambda a,y,o:(a,y,f+sg*o)) if axis=='x' else (lambda a,y,o:(f+sg*o,y,a)); n=(0,0,sg) if axis=='x' else (sg,0,0); w,h=a1-a0,y1-y0; m=max(1,round(w/(2*r))); r=w/m/2; k_=max(1,round(h/r)); hh=h/k_; ch=lib.k.chart(Z,w,h,.9); su,sv=SCALE['tiles']; L=lambda a,y:(ch,clamp(a-a0,0,w),clamp(y-y0,0,h)); t_=.017
    poly('stucco',[W(a0,y0,-deep),W(a1,y0,-deep),W(a1,y1,-deep),W(a0,y1,-deep)],[(0,0),(1,0),(1,.4),(0,.4)],[(lib.k.chart(Z,w,h,.4),*q) for q in ((0,0),(w,0),(w,h),(0,h))],back,n)
    for j in range(k_):
        for i in range(m+(j%2)):
            c=a0+r*(2*i+1-(j%2)); tt=clayhue(tint); A=[math.pi*q/7 for q in range(8)]
            for a,b in zip(A,A[1:]):
                P=[(c+R*math.cos(q),y0+j*hh+R*math.sin(q)*hh/r) for R,q in ((r-t_,a),(r,a),(r,b),(r-t_,b))]
                if max(p[0] for p in P)>a1+.002 or min(p[0] for p in P)<a0-.002: continue
                P=[(x,min(y,y1)) for x,y in P]; poly('tiles',[W(x,y,-.006) for x,y in P],[(x/su,y/sv) for x,y in P],[L(*p) for p in P],tt,n,False); I=(P[0],P[3]); m_=(a+b)/2; poly('tiles',[W(*I[0],-.006),W(*I[1],-.006),W(*I[1],-deep),W(*I[0],-deep)],[(0,0),(.05,0),(.05,.1),(0,.1)],[L(*I[0]),L(*I[1]),L(*I[1]),L(*I[0])],mul(tt,.62),W(-math.cos(m_),-math.sin(m_),0) if 0 else S(W(-math.cos(m_),-math.sin(m_),0),W(0,0,0)),False)
def twigs(x,z,w,h,d,seed=0): # the dark inside of a clipped hedge, seen between the leaves
    r=random.Random(seed+int(x*10+z)); long=w>d; L=max(w,d); t=.19; m=max(2,round(L/.55)); ch=lib.k.chart(Z,L,h*2+.4,.3); W=(lambda a,y,o:(x+a,y,z+o)) if long else (lambda a,y,o:(x+o,y,z+a)); prof=[(-t*.7,.03),(-t,.2),(-t,h-.12),(-t*.7,h),(t*.7,h),(t,h-.12),(t,.2),(t*.7,.03)]; J=[[(o*r.uniform(.75,1.08),y*r.uniform(.93,1.02)) for o,y in prof] for _ in range(m+1)]; run=[0]; [run.append(run[-1]+math.dist(a,b)) for a,b in zip(prof,prof[1:])]
    for i in range(m):
        for j in range(len(prof)-1): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; o0=(prof[j][0]+prof[j+1][0])/2; y0=(prof[j][1]+prof[j+1][1])/2-h/2; poly('duff',[W(-L/2+L*a/m,J[a][b][1],J[a][b][0]) for a,b in q],[(L*a/m/1.1,run[b]/1.1) for a,b in q],[(ch,L*a/m,run[b]) for a,b in q],vary((.2,.23,.13),.2),S(W(0,y0*(1 if abs(o0)<t*.6 else .1),o0),W(0,0,0)))
    for i in range(round(L/.3)): a=-L/2+.1+(L-.2)*r.random(); tube('bark',[W(a,-.02,r.uniform(-.06,.06)),W(a+r.uniform(-.08,.08),.24,r.uniform(-.1,.1))],[.014,.01],(.7,.6,.5),4,.2,caps=False)
def lattice(P,h=.5,step=.2,tint=(1.02,.84,.6),seed=0,closed=True):
    """The low reed fence of the painted gardens: crossed reeds between a foot rail and a top rail, along the points P=[(x,z)...]."""
    r=random.Random(seed); T=lambda:vary(tint,.2); Q=P+[P[0]] if closed else P
    for (ax,az),(bx,bz) in zip(Q,Q[1:]):
        D_=math.dist((ax,az),(bx,bz)); u=((bx-ax)/D_,(bz-az)/D_); n=(-u[1],u[0]); W=lambda a,y,o=0.:(ax+u[0]*a+n[0]*o,y,az+u[1]*a+n[1]*o); m=max(1,round(D_/1.1))
        for i in range(m): a=D_*i/m; tube('bark' if r.random()<.35 else 'wood_fine',[W(a,-.04),W(a+r.uniform(-.012,.012),h+r.uniform(.03,.08))],[.017,.014],T(),6,.5)
        for y in (.07,h): tube('straw',[W(a,y+r.uniform(-.008,.008),.014) for a in lines(0,D_,1.4)],.0095,T(),5,.5)
        k_=round(D_/step); s=(h-.06)
        for i in range(-2,k_):
            for d,o in ((1,.004),(-1,-.008)):
                a0,a1=(i*step,i*step+s) if d>0 else (i*step+s,i*step); y0,y1=.05,h; c0,c1=clamp(a0,0,D_),clamp(a1,0,D_)
                if abs(c1-c0)<.08: continue
                f=lambda c:y0+(y1-y0)*(c-a0)/(a1-a0); tube('straw',[W(c0,f(c0),o),W(c1,f(c1)+r.uniform(0,.02),o)],[.0068,.0056],T(),4,.4,caps=False)
def pinecone(x,y,z,h=.42,tint=(.9,.84,.72),mat='marble'):
    with here(x,z,0,y): turned(mat,[(.1,0),(.13,.0),(.13,.05),(.075,.07),(.07,.1)]+[(h*.36*math.sin(math.pi*(.16+.84*t))**.8,.1+(h-.1)*t) for t in [i/12 for i in range(13)]],aged(tint,int(x+z),.1,.3),18,lambda t,i:1+(.13*math.cos(9*t+(i%2)*math.pi) if 5<i<17 else 0),dens=.9,smooth=False)
def grainsack(w,h,tint=(1,.92,.78),seed=0): # standing, slumped into its own weight, gathered and tied at the neck
    r=random.Random(seed); a,b,c=(r.uniform(0,6) for _ in range(3)); lx,lz=r.uniform(-.05,.05),r.uniform(-.05,.05); m=25
    Q=[(.0,.0),(.36,.0),(.47,.03),(.53,.12),(.55,.26),(.52,.42),(.45,.56),(.35,.67),(.23,.745),(.125,.79),(.078,.82),(.075,.835),(.1,.865),(.15,.92),(.185,.985),(.17,.99),(.09,.9),(0,.86)]
    D=[0,.002,.004,.006,.008,.012,.022,.05,.11,.18,.2,.2,.24,.26,.3,.3,.2,0]; ch=lib.k.chart(Z,w*3.4,h*1.6,.8); su,sv=SCALE['sacking']
    def P(j,i):
        t=(j%m)/m*6.28318; q,y=Q[i]; k_=min(1,y/.8); f=1+D[i]*(math.cos(7*t+a+.6*math.sin(2*t+b))*.6+math.cos(12*t+c)*.4)+(.07*math.sin(2*t+a)+.05*math.sin(3*t+b+y*4))*(1-k_*.6); s_=math.sin
        return (w*(q*f*math.cos(t)*(1+.05*(1-k_)))+lx*k_*k_,h*(y+(.03*math.sin(t+c)*(i>11))),w*q*f*s_(t)+lz*k_*k_)
    for i in range(len(Q)-1):
        for j in range(m):
            I=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]; I=I[1:] if i==0 else I[:3] if i==len(Q)-2 else I; q=[P(*v) for v in I]; t=(j+.5)/m*6.28318; dy=Q[i+1][1]-Q[i][1]; dq=Q[i+1][0]-Q[i][0]; T=lambda v:mul(tint,(.78+.22*min(1,Q[v[1]][1]*3))*(1-.5*D[v[1]]*(1-math.cos(7*(v[0]%m)/m*6.28318+a)))*(.55 if v[1]>15 else 1))
            poly('sacking',q,[(v[0]/m*w*3.4/su,v[1]*h*.085/sv) for v in I],[(ch,v[0]/m*w*3.4,v[1]*h*.09) for v in I],[T(v) for v in I],(math.cos(t)*dy,-dq,math.sin(t)*dy))
    tube('sacking',[(w*.09*math.cos(t)+lx,h*.828+.004*math.sin(t*2),w*.09*math.sin(t)+lz) for t in [i*.5236 for i in range(12)]],.006,(.7,.55,.4),5,closed=True); tube('sacking',[(w*.09+lx,h*.828,lz),(w*.15+lx,h*.77,.01+lz),(w*.2+lx,h*.68,.015+lz)],.005,(.7,.55,.4),4)
def grainfield(w,d,y,seed=0,tint=(1,1,1),scale=1.,n=12,lift=.16,mat='grain',slope=0.):
    """Loose grain filling a box: slumped, higher where the last sack was tipped."""
    su=SCALE[mat][0]*scale; ch=lib.k.chart(Z,w,d,.9); r=random.Random(seed); bx,bz=r.uniform(-.2,.2)*w,r.uniform(-.25,.05)*d
    def Q(i,j): x,z=-w/2+w*i/n,-d/2+d*j/n; return (x,y+lift*math.exp(-((x-bx)**2+(z-bz)**2)/(.33*w)**2)+.05*(fbm(x,z,.7,seed)-.5)-slope*(z/d),z)
    for i in range(n):
        for j in range(n): I=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; A=[Q(*q) for q in I]; poly(mat,A,[(p[0]/su,p[2]/su) for p in A],[(ch,p[0]+w/2,p[2]+d/2) for p in A],[mul(tint,.85+.3*noise(p[0],p[2],.5,seed)) for p in A],E2)
def sieve(r=.27,h=.09,hang=True): # a hoop of bent ash with a bottom of crossed gut; lies flat, its mesh at y=0
    lathe('wood_fine',[(r-.008,0),(r,.0),(r,h),(r-.008,h),(r-.008,0)],(0,0,0),24,(.82,.64,.45),dens=.6); netsheet(lambda s,t:((s*2-1)*r*math.sqrt(max(0,1-(t*2-1)**2)),.008,(t*2-1)*r),2*r,2*r,(6,8),.3,(1.1,1.,.8),E2)
def shovel(L=1.35,tint=(.8,.62,.44)): # cut from one piece of beech
    haft(.3,L,.016,tint); tube('wood_fine',[(-.07,L,0),(.07,L,0)],.014,tint,6,.5); O=[(-.03,.36),(-.11,.3),(-.125,.1),(-.115,.0),(.115,.0),(.125,.1),(.11,.3),(.03,.36)]; slab('wood_fine',O,(0,0,-.009),E1,E2,.018,tint,.005,dens=.7); [slab('wood_fine',[(0,0),(.012,0),(.012,.24),(0,.28)],(s*.118-.006,.03,.0),E1,E2,.045,tint,.003,dens=.4) for s in (-1,1)]
def ladder(L=3.,w=.42,tint=(.72,.58,.44)): # stands in the pen, leaning is up to the pose
    [tube('bark' if s<0 else 'wood_beam',[(s*w/2*1.08,0,0),(s*w/2,L/2,.01*s),(s*w/2*.92,L,0)],[.032,.029,.025],vary(tint,.12),7,.6) for s in (-1,1)]
    for i in range(int(L/.32)): y=.25+i*.32; tube('wood_fine',[(-w/2-.04,y,0),(w/2+.04,y+rnd.uniform(-.012,.012),0)],.015,vary(tint,.14),6,.5)
def modius(r=.16,h=.2,tint=(.86,.72,.5),fill=None): # a corn measure of bronze: three feet, a bar across the rim
    lathe('bronze',[(0,.03),(r*1.02,.03),(r*1.03,.045),(r,.05),(r*.96,h-.015),(r*.99,h-.01),(r*.99,h),(r*.93,h),(r*.92,.06),(0,.055)],(0,0,0),24,tint,dens=.6); [box('bronze',(r*.8*math.cos(a)-.015,0,r*.8*math.sin(a)-.015),(r*.8*math.cos(a)+.015,.035,r*.8*math.sin(a)+.015),.004,tint,0,(),dens=.3) for a in (.5,2.6,4.7)]; box('bronze',(-r*.95,h-.01,-.008),(r*.95,h+.002,.008),.002,tint,0,(),dens=.3)
    if fill: lathe('grain',[(r*.92,0),(r*.5,.012),(0,.018)],(0,h-.04,0),14,fill,dens=.6)
def horn(x,y,z,top=3.96,always=True): # a closed lantern of bronze and thin horn on a cord: the only light allowed near dry corn, so it burns all day
    tube('sacking',[(x,top,z),(x,y+.3,z)],.006,(.7,.55,.4),5,.3); B=(.95,.82,.6); lathe('bronze',[(0,.3),(.012,.3),(.012,.25),(.05,.235),(.085,.195),(.088,.185),(0,.185)][::-1],(x,y,z),16,B,dens=.6); lathe('bronze',[(0,0),(.08,0),(.088,.01),(.088,.022),(0,.022)],(x,y,z),16,B,dens=.6)
    for i in range(6): a=i*TAU/6; tube('bronze',[(x+.08*math.cos(a),y+.02,z+.08*math.sin(a)),(x+.08*math.cos(a),y+.19,z+.08*math.sin(a))],.0045,B,5,.3)
    oillamp(x,y+.022,z,x,always=always)
def laidsack(L=.86,w=.5,h=.27,tint=(1,.92,.78),seed=0): # a full sack lying on its side, flattened by its own weight: one end a flat seam with two corners, the other gathered under a cord, towards +x; for stacks
    r=random.Random(seed); a,b,c_=(r.uniform(0,6) for _ in range(3)); m=16; su,sv=SCALE['sacking']; o=r.random(); droop=r.uniform(.3,.42)
    S_=[(-.5,.84,.05),(-.494,.9,.2),(-.47,.96,.47),(-.42,1.,.74),(-.33,1.02,.92),(-.17,1.03,1.01),(.06,1.02,1.03),(.17,1.,1.),(.26,.95,.94),(.33,.86,.85),(.38,.71,.71),(.413,.52,.55),(.434,.33,.4),(.446,.2,.27),(.462,.2,.27),(.482,.3,.37),(.508,.38,.42),(.523,.35,.36),(.515,.2,.2),(.48,.03,.04)]
    p_=lambda v,e:(1 if v>=0 else -1)*abs(v)**e
    def P(i,j):
        u,W_,H_=S_[i]; t=(j%m)/m*6.28318; g=clamp((u-.24)/.2)*(1 if i>8 else 0) # folds run from the shoulder into the cord and out again
        f=1+g*(.09*math.cos(5*t+a)+.05*math.cos(3*t+b))+(1-g)*(.022*math.sin(3*t+b+u*6)+.016*math.sin(2*t+c_-u*11)); e=.62+.38*clamp((1-H_)*1.5) if u>0 else .62
        y=h*(.5-(1-H_)*(droop if u>0 else .3))+h*.5*H_*p_(math.sin(t),e)*f-(.02*g*math.cos(t*2+c_)); return (u*L-(.018*L*abs(math.cos(t))**4 if u<-.46 else 0),max(0,y)+.012*math.sin(u*9+a),w*.5*W_*p_(math.cos(t),e+.1)*f+.03*g*math.sin(c_))
    R_=[[P(i,j) for j in range(m)] for i in range(len(S_))]; run=[0.]
    for A,B in zip(R_,R_[1:]): run.append(run[-1]+max(.004,sum(math.dist(A[j],B[j]) for j in range(0,m,4))/4)) # the weave follows the cloth, not the length of the sack
    ch=lib.k.chart(Z,run[-1],2*(w+h),.75); wide=2*(w+h)
    for i in range(len(S_)-1):
        for j in range(m):
            I=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]; A=[R_[p][q%m] for p,q in I]; n=K(V(V(A[0],A[1]),V(A[2],A[3])),.25)
            poly('sacking',A,[(run[p]/su+o,q*wide/m/sv+o) for p,q in I],[(ch,run[p],q*wide/m) for p,q in I],[mul(tint,{12:.72,13:.5,14:.55,17:.7,18:.35,19:.25}.get(p,1)*(.72+.28*clamp(R_[p][q%m][1]/(h*.6)))) for p,q in I],((-1 if i<2 else .3 if 8<i<13 else -.3 if 13<i<16 else .8 if i==16 else 0),n[1]-h*(.5-(1-S_[i][2])*(droop if S_[i][0]>0 else .3)),n[2]) if i<17 else (1,0,0))
    x=.454*L; y0=h*(.5-.73*droop); tube('sacking',[(x+.004*math.sin(q*.5),y0+h*.148*math.sin(q),w*.112*math.cos(q)+.03*math.sin(c_)) for q in [i*.8 for i in range(9)]],.008,(.62,.46,.3),4,.3)
def sackstack(w,d,h,seed=0,tint=(1.,.92,.78)): # sacks laid in courses, headers and stretchers, drawn in towards the top
    r=random.Random(seed); y=0; j=0
    while y+.2<h:
        s=.17*j; W_,D_=w-2*s,d-1.1*s
        if j%2==0: nx=max(2,round(W_/.49)); nz=max(1,round(D_/.86)); Q=[(-W_/2+W_*(i+.5)/nx,-D_/2+D_*(k_+.5)/nz,math.pi/2*(1 if k_>=nz/2 and nz>1 else -1)*(-1),.49) for i in range(nx) for k_ in range(nz)]
        else: nx=max(2,round(W_/.84)); nz=max(1,round(D_/.49)); Q=[(-W_/2+W_*(i+.5)/nx,-D_/2+D_*(k_+.5)/nz,0 if i>=nx/2 else math.pi,.49) for i in range(nx) for k_ in range(nz)]
        for i,(x,z,a,_) in enumerate(Q):
            if j>1 and r.random()<.12: continue
            with here(x+r.uniform(-.025,.025),z+r.uniform(-.025,.025),a+r.uniform(-.07,.07),y+r.uniform(-.006,.006)): laidsack(.88,.52,.285,vary(tint,.16),seed*50+j*20+i)
        y+=.245; j+=1
def opensack(w,h,fill,tint=(1,.92,.78)): # its mouth rolled down, to show what is in it: fill = (surface, tint)
    a=rnd.uniform(0,6); lathe('sacking',[(0,0),(w*.42,.01),(w*.53,h*.14),(w*.55,h*.45),(w*.5,h*.78),(w*.47,h*.86),(w*.55,h*.88),(w*.57,h*.94),(w*.5,h),(w*.43,h*.96),(w*.42,h*.8)],(0,0,0),20,vary(tint,.08),lambda t,i:1+.045*math.sin(t*3+a+i*.7)+.03*math.sin(t*7+i*1.3),dens=.7); lathe(fill[0],[(w*.45,h*.84),(w*.3,h*.9),(0,h*.95)],(0,0,0),14,fill[1],lambda t,i:1+.05*math.sin(t*2),dens=.5)
