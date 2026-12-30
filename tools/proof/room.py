"""Models the finished rooms. Run: Blender --background --python tools/proof/room.py"""
import bpy, json, math, os, sys, random, time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from kit import *
ROOT=os.path.join(HERE,'../..'); SH=json.load(open(ROOT+'/sources/proof/shell.json')); OUT=ROOT+'/sources/proof'; rnd=random.Random(3)
E1,E2,E3=(1,0,0),(0,1,0),(0,0,1)
CREAM=(1,.98,.94); STONE=(.97,.95,.9); RED=(.52,.13,.09); OAK=(.62,.5,.4); DARK=(.36,.27,.21); BLUE=(.2,.34,.4); GILT=(.95,.66,.27); GREEN=(.34,.47,.4)
rooms=SH['rooms']; Rk={k:rooms[k]['rect'] for k in rooms}; ATLAS={'entry':'A','atrium':'A','tablinum':'A','peristyle':'B'}
def room_of(x,z):
    for q,r in Rk.items():
        if r[0]<x<r[0]+r[2] and r[1]<z<r[1]+r[3]: return q
k=Kit()
ring_in=lambda x0,z0,x1,z1,y:[(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0)]   # mouldings face the middle
ring_out=lambda *a:ring_in(*a)[::-1]                                       # mouldings face away

# ---------------------------------------------------------------- painted walls, exactly where the walkable walls are
planes={}; skirt={}
def upv(room,axis,c,y,right):
    r=Rk[room]; s=right
    if room=='atrium': u=(s*(c-r[0])/4.1+.25) if axis=='x' else s*(c-56.05)/4.1+.5; return u
    if room=='entry': return s*(c-(66.7 if axis=='x' else 56.05))/4.1+.5
    if room=='tablinum': return s*(c-(89.55 if axis=='x' else 56.05))/4.1+.5
    return s*(c-(99.25 if axis=='x' else 56.05))/4.2+.5
def bands(room):
    if room=='atrium': return [(-1,0,'marble',None),(0,4.85,'fresco_atrium',lambda y:y/5.125),(4.85,7.7,'fresco_upper',lambda y:max(.004,min(.996,(y-4.97)/2.733)))]
    if room=='entry': return [(0,4.3,'fresco_atrium',lambda y:y/4.3*4.75/5.125)]
    if room=='tablinum': return [(0,5,'fresco_study',lambda y:y/5.125)]
    return [(-1,0,'marble',None),(0,4.2,'fresco_garden',lambda y:min(.998,y/4.2))]
for q in SH['quads']:
    n,p,room=q['n'],q['p'],q['room']; ys=[a[1] for a in p]; y0,y1=min(ys),max(ys)
    if abs(n[1])>.5:
        if room!='way': continue
        xs=[a[0] for a in p]; zs=[a[2] for a in p]; cx,cz=sum(xs)/4,sum(zs)/4; at='B' if cx>92.9 else 'A'
        if n[1]>0: k.box(at,'marble',(min(xs),y0-.05,min(zs)),(max(xs),y0+.005,max(zs)),.0012,STONE,0,('-y',),(cx,cz))
        else: k.flat(at,'wood_boards',(min(xs),y0,min(zs)),E1,E3,max(xs)-min(xs),max(zs)-min(zs),(cx,cz),DARK)
        continue
    axis='z' if abs(n[0])>.5 else 'x'; ai=2 if axis=='z' else 0; fixed=p[0][2-ai if ai==2 else 2]; a0,a1=min(a[ai] for a in p),max(a[ai] for a in p); right=X(K(tuple(n),-1),E2); rs=right[ai]
    if room=='way':
        ch=k.chart('B' if p[0][0]>92.9 else 'A',a1-a0,y1-y0); u=E1 if axis=='x' else E3; pts=[tuple(a) for a in p]; k.poly('B' if p[0][0]>92.9 else 'A','stucco',pts,[(a[ai]/1.5,a[1]/1.5) for a in p],[(ch,a[ai]-a0,a[1]-y0) for a in p],(.95,.86,.74),tuple(n)); continue
    if room=='peristyle' and (y0>=4.19 or (y0>=0 and y1<.6)): continue
    if room=='atrium' and y0>=7.69: continue
    planes.setdefault((room,axis,tuple(n),round(fixed,3)),[]).append((a0,a1,y0,y1))
for (room,axis,n,fixed),L in planes.items():
    A,B=min(l[0] for l in L),max(l[1] for l in L); Y0,Y1=min(l[2] for l in L),max(l[3] for l in L); at=ATLAS[room]; ch=k.chart(at,B-A,Y1-Y0); ai=0 if axis=='x' else 2; right=X(K(n,-1),E2)[ai]
    for (a0,a1,y0,y1) in L:
        if y0<=.001 and y1>.3: skirt.setdefault((room,axis,n,fixed),[]).append((a0,a1))
        for (b0,b1,mat,f) in bands(room):
            lo,hi=max(y0,b0),min(y1,b1)
            if hi-lo<1e-4: continue
            q=[(a0,lo),(a1,lo),(a1,hi),(a0,hi)]; P=lambda a,y:(a,y,fixed) if axis=='x' else (fixed,y,a)
            k.poly(at,mat,[P(*c) for c in q],[(upv(room,axis,a,y,right),f(y)) if f else (a/1.6,y/1.6) for a,y in q],[(ch,a-A,y-Y0) for a,y in q],(1,1,1) if f else STONE,n)
# marble skirting wherever a painted wall meets the floor
for (room,axis,n,fixed),L in skirt.items():
    L=sorted(L); M=[list(L[0])]
    for a,b in L[1:]:
        if a<=M[-1][1]+1e-3: M[-1][1]=max(b,M[-1][1])
        else: M.append([a,b])
    for a,b in M:
        P=(lambda c:(c,0,fixed)) if axis=='x' else (lambda c:(fixed,0,c)); d=[P(a),P(b)]; dv=N(S(d[1],d[0])); 
        if D((dv[2],0,-dv[0]),n)<0: d=d[::-1]
        k.sweep(ATLAS[room],'marble',d,[(.028,0),(.028,.13),(.02,.15),(.008,.165),(0,.17)],tint=(.62,.57,.52),ends=True)

# ---------------------------------------------------------------- door frames, piers and lintels
def frame(at,mat,o,u,n,w,h,prof,tint):
    """A moulding up one side of a doorway, across the top and down the other."""
    su,sv=SCALE[mat]; L=[0]
    for a,b in zip(prof,prof[1:]): L.append(L[-1]+math.dist(a,b))
    ch=k.chart(at,2*h+w+.8,L[-1]); P=lambda a,b,t:V(o,V(V(K(u,a),(0,b,0)),K(n,t)))
    for i in range(len(prof)-1):
        (a,ta),(b,tb)=prof[i],prof[i+1]; nn=V(K((1,0,0),0),(0,0,0))
        for side,(p0,p1,q0,q1,run,axis2) in enumerate((((-a,0),(-a,h+a),(-b,0),(-b,h+b),0,K(u,-1)),((-a,h+a),(w+a,h+a),(-b,h+b),(w+b,h+b),h,(0,1,0)),((w+a,h+a),(w+a,0),(w+b,h+b),(w+b,0),h+w,u))):
            pts=[P(*p0,ta),P(*p1,ta),P(*q1,tb),P(*q0,tb)]; l1=math.dist(p0,p1); nn=V(K(n,b-a),K(axis2,-(tb-ta))) # turn (across,out) through 90 degrees
            uv=[(run/su,L[i]/sv),((run+l1)/su,L[i]/sv),((run+l1)/su,L[i+1]/sv),(run/su,L[i+1]/sv)]; k.poly(at,mat,pts,uv,[(ch,run,L[i]),(ch,run+l1,L[i]),(ch,run+l1,L[i+1]),(ch,run,L[i+1])],tint,nn)
ARCH=[(0,-.01),(0,.022),(.055,.022),(.06,.036),(.12,.036),(.126,.05),(.165,.05),(.175,.066),(.2,.066),(.2,0)]
CAPP=[(0,0),(.075,0),(.08,.025),(.1,.05),(.13,.062),(.13,.09),(.14,.1),(.15,.12),(0,.125)]
for op in SH['openings']:
    x,z,w,d=op['rect']; 
    if op['sill']>0: continue
    thinx=w<d; faces=[(x,-1),(x+w,1)] if thinx else [(z,-1),(z+d,1)]
    for f,sg in faces:
        px,pz=(f+sg*.05,z+d/2) if thinx else (x+w/2,f+sg*.05); room=room_of(px,pz)
        if not room: continue
        n=(sg,0,0) if thinx else (0,0,sg); at=ATLAS[room]; u=E3 if thinx else E1; o=(f,0,z) if thinx else (x,0,f); W=d if thinx else w; H=op['head']
        if W<1.6:
            tint=(1,.97,.9) if room!='peristyle' else (.93,.9,.84); frame(at,'marble',o,u,n,W,H,ARCH,tint)
            a,b=V(o,V(K(u,-.2),(0,H+.2,0))),V(o,V(K(u,W+.2),(0,H+.2,0))); pp=[a,b]; dv=N(S(b,a)); 
            if D((dv[2],0,-dv[0]),n)<0: pp=pp[::-1]
            k.sweep(at,'marble',pp,CAPP,tint=tint,ends=True)
        else:
            pw=.36; tint=(.98,.93,.84)
            for e in (-pw,W):
                T=lambda p,o=o,u=u,n=n:V(o,V(V(K(u,p[0]),(0,p[1],0)),K(n,p[2])))
                B=lambda lo,hi,b=.006,t=tint,m='stucco':k.box(at,m,lo,hi,b,t,1,(),turn=T)
                B((e,.3,0),(e+pw,H-.3,.05)); 
                for j in range(4): pass
                B((e-.04,0,0),(e+pw+.04,.16,.1),.01,STONE,'marble'); B((e-.025,.16,0),(e+pw+.025,.23,.08),.03,STONE,'marble'); B((e-.01,.23,0),(e+pw+.01,.3,.062),.02,STONE,'marble')
                B((e-.008,H-.3,0),(e+pw+.008,H-.26,.06),.01); B((e,H-.26,0),(e+pw,H-.17,.05),.002,GREEN); B((e-.02,H-.17,0),(e+pw+.02,H-.11,.075),.024); B((e-.045,H-.11,0),(e+pw+.045,H,.1),.012)
            if H<4.6 and room!='peristyle': # flat lintel band
                T=lambda p,o=o,u=u,n=n:V(o,V(V(K(u,p[0]),(0,p[1],0)),K(n,p[2]))); k.box(at,'stucco',(-pw-.045,H,0),(W+pw+.045,H+.13,.07),.006,tint,0,('-z',),turn=T); k.box(at,'stucco',(-pw-.06,H+.13,0),(W+pw+.06,H+.2,.12),.025,tint,0,('-z',),turn=T)

# ---------------------------------------------------------------- atrium
x0,z0,w,d=Rk['atrium']; x1,z1=x0+w,z0+d; CE=7.7
CORN=[(0,0),(.03,0),(.03,.03),(.045,.045),(.05,.07),(.075,.082),(.115,.105),(.145,.125),(.145,.17),(.155,.18),(.165,.205),(.185,.225),(.19,.25),(.19,.262),(0,.27)]
k.sweep('A','stucco',ring_in(x0,z0,x1,z1,4.74),CORN,True,CREAM)
CROWN=[(0,0),(.025,0),(.025,.05),(.04,.06),(.04,.17),(.11,.17),(.12,.19),(.16,.215),(.2,.235),(.2,.29),(.215,.3),(.24,.33),(.255,.37),(.255,.42)]
k.sweep('A','stucco',ring_in(x0,z0,x1,z1,7.05),CROWN,True,(.93,.88,.8))
def dentils(at,rect,y,out,size,step,tint,mat='stucco',depth=.06):
    a0,b0,a1,b1=rect
    for (ax,lo,hi,f,sg) in (('x',a0,a1,b0,1),('x',a0,a1,b1,-1),('z',b0,b1,a0,1),('z',b0,b1,a1,-1)):
        m=int((hi-lo-2*out)/step); off=(hi-lo-m*step)/2
        for i in range(m+1):
            c=lo+off+i*step; q0,q1=sorted((f+sg*out,f+sg*(out+depth)))
            lm=None
            if ax=='x': k.box(at,mat,(c-size/2,y,q0),(c+size/2,y+size*1.25,q1),.004,tint,0,('+y','-z' if sg>0 else '+z'),dens=.35)
            else: k.box(at,mat,(q0,y,c-size/2),(q1,y+size*1.25,c+size/2),.004,tint,2,('+y','-x' if sg>0 else '+x'),dens=.35)
dentils('A',(x0,z0,x1,z1),7.122,.04,.072,.135,(.93,.88,.8))
SKY=SH['sky'][0]; sx0,sz0,sx1,sz1=SKY[0],SKY[1],SKY[0]+SKY[2],SKY[1]+SKY[3]; G=.4
def beam(lo,hi,al,t=DARK,b=.014,mat='wood_beam'): k.box('A',mat,lo,hi,b,k.vary(t,.16),al,('+y',))
for gx in (sx0-G,sx1): beam((gx,7.08,z0),(gx+G,CE+.2,z1),2)
for gz in (sz0-G,sz1): beam((sx0,7.14,gz),(sx1,CE+.2,gz+G),0)
COF=[(0,0),(.012,.012),(.012,.045),(.045,.045),(.055,.055),(.06,.085),(.06,.1),(.1,.1),(.112,.112),(.118,.14),(.118,.19)]
def coffers(a0,a1,nx,b0,b1,nz):
    bw=.15; cx,cz=(a1-a0)/nx,(b1-b0)/nz; top=CE; bot=CE-.19
    for i in range(1,nx): beam((a0+i*cx-bw/2,bot-.03,b0),(a0+i*cx+bw/2,top,b1),2,(.42,.31,.24),.01)
    for i in range(nx):
        for j in range(1,nz): beam((a0+i*cx+(bw/2 if i else 0),bot-.012,b0+j*cz-bw/2),(a0+(i+1)*cx-(bw/2 if i<nx-1 else 0),top,b0+j*cz+bw/2),0,(.42,.31,.24),.01)
        for j in range(nz):
            c0,c1=a0+i*cx+(bw/2 if i else 0),a0+(i+1)*cx-(bw/2 if i<nx-1 else 0); e0,e1=b0+j*cz+(bw/2 if j else 0),b0+(j+1)*cz-(bw/2 if j<nz-1 else 0)
            t=k.vary((.45,.33,.25),.1); k.sweep('A','wood_fine',ring_in(c0,e0,c1,e1,bot),COF,True,t,dens=.55)
            k.flat('A','stucco',(c0+.118,top-.002,e0+.118),E1,E3,c1-c0-.236,e1-e0-.236,(rnd.uniform(0,2),rnd.uniform(0,2)),k.vary(BLUE if (i+j)%2 else (.42,.13,.09),.12),dens=.6)
            m=((c0+c1)/2,top,(e0+e1)/2); k.lathe('A','bronze',[(.0,-.055),(.022,-.05),(.032,-.034),(.04,-.024),(.075,-.04),(.108,-.026),(.12,-.008),(.122,0)],m,16,(1.25,1.0,.62),lambda t,i:1+(.16*abs(math.cos(4*t))-.08 if i>=4 else 0),dens=.25)
WB=.3
for lo,hi,al in (((x0,7.46,z0),(x0+WB,CE,z1),2),((x1-WB,7.46,z0),(x1,CE,z1),2),((x0,7.46,z0),(x1,CE,z0+WB),0),((x0,7.46,z1-WB),(x1,CE,z1),0)): beam(lo,hi,al,(.42,.31,.24),.01)
coffers(x0+WB,sx0-G,5,z0+WB,z1-WB,9); coffers(sx1+G,x1-WB,5,z0+WB,z1-WB,9); coffers(sx0,sx1,4,z0+WB,sz0-G,3); coffers(sx0,sx1,4,sz1+G,z1-WB,3)
# roof opening: boarded sides, rafter ends, terracotta gutter with spouts and tile ends
k.sweep('A','wood_boards',ring_in(sx0,sz0,sx1,sz1,CE-.03),[(0,0),(.03,0),(.035,.03),(.035,.2),(.05,.22),(.05,.46)],True,DARK)
ex0,ez0,ex1,ez1=76.0,55.0,79.5,57.5; EY=8.25
for i in range(1,12):
    t=sx0+(sx1-sx0)*i/12
    if ex0<t<ex1: beam((t-.04,EY-.2,sz0+.02),(t+.04,EY-.09,ez0+.04),2,OAK,.006); beam((t-.04,EY-.2,ez1-.04),(t+.04,EY-.09,sz1-.02),2,OAK,.006)
for i in range(1,9):
    t=sz0+(sz1-sz0)*i/9
    if ez0<t<ez1: beam((sx0+.02,EY-.2,t-.04),(ex0+.04,EY-.09,t+.04),0,OAK,.006); beam((ex1-.04,EY-.2,t-.04),(sx1-.02,EY-.09,t+.04),0,OAK,.006)
for (a0,b0,a1,b1) in ((sx0,sz0,sx1,ez0),(sx0,ez1,sx1,sz1),(sx0,ez0,ex0,ez1),(ex1,ez0,sx1,ez1)): k.flat('A','wood_boards',(a0,EY-.088,b0),E1,E3,a1-a0,b1-b0,(a0,b0),DARK)
SIMA=[(-.03,-.09),(.0,-.09),(.02,-.07),(.045,-.02),(.05,.03),(.065,.05),(.065,.075),(.04,.08),(-.03,.04)]
def eaves(at,rect,y,slope,tint=(1,1,1)):
    a0,b0,a1,b1=rect; k.sweep(at,'terracotta',ring_in(a0,b0,a1,b1,y),SIMA,True,tint)
    st=.31; L=.62
    for (ax,lo,hi,f,sg) in (('x',a0,a1,b0,-1),('x',a0,a1,b1,1),('z',b0,b1,a0,-1),('z',b0,b1,a1,1)):
        m=round((hi-lo)/st); s=(hi-lo)/m
        for i in range(m+1):
            c=lo+i*s
            for row in range(2):
                t=k.vary(tint,.17); base=y+.07+row*.0
                def T(p,c=c,row=row): # p: (across, along the slope, up)
                    al=p[1]+row*(L-.07); yy=base+al*slope+p[2]+row*.012; o=f+sg*(al-.05); return (c+p[0],yy,o) if ax=='x' else (o,yy,c+p[0])
                R0,R1=.088,.074; n=8; su=.6; ch=k.chart(at,.3,L,.5)
                for j in range(n): # cover tile, slightly tapered
                    g0,g1=math.pi*j/n,math.pi*(j+1)/n; q=[(R0*math.cos(g0),0,R0*math.sin(g0)),(R0*math.cos(g1),0,R0*math.sin(g1)),(R1*math.cos(g1),L,R1*math.sin(g1)),(R1*math.cos(g0),L,R1*math.sin(g0))]; mid=(math.cos((g0+g1)/2),0,math.sin((g0+g1)/2)); nn=S(T(mid),T((0,0,0)))
                    k.poly(at,'terracotta',[T(p) for p in q],[(i*.37+j*.03,row*.4),(i*.37+(j+1)*.03,row*.4),(i*.37+(j+1)*.03,row*.4+1),(i*.37+j*.03,row*.4+1)],[(ch,.3*j/n,0),(ch,.3*(j+1)/n,0),(ch,.3*(j+1)/n,L),(ch,.3*j/n,L)],t,nn)
                if row==0: # upright palmette closing the end of each row
                    pal=[(-.085,-.02)]
                    for g in range(0,33):
                        h=math.pi*(1-g/32); r=.105*(1+.16*abs(math.cos(3.5*(h-math.pi/2)))) if 0<g<32 else .09; pal.append((r*.92*math.cos(h),.03+r*1.25*math.sin(h)))
                    pal.append((.085,-.02)); u=E1 if ax=='x' else E3; nout=(0,0,-sg) if ax=='x' else (-sg,0,0); oo=T((0,-.03,0)); vv=E2; uu=u if D(X(u,vv),nout)>0 else K(u,-1); k.slab(at,'terracotta',pal,oo,uu,vv,.028,t,.006,.35)
                    for leaf in range(-3,4): # raised ribs
                        an=math.pi/2+leaf*.42; tip=(.098*math.cos(an),.035+.118*math.sin(an)); bs=(.02*math.cos(an),.012+.02*math.sin(an)); pr=(-math.sin(an)*.011,math.cos(an)*.011); q=[(bs[0]-pr[0]*.4,bs[1]-pr[1]*.4),(bs[0]+pr[0]*.4,bs[1]+pr[1]*.4),(tip[0]+pr[0],tip[1]+pr[1]),(tip[0]*1.05,tip[1]*1.05),(tip[0]-pr[0],tip[1]-pr[1])]; ct=(sum(a for a,_ in q)/5,sum(b for _,b in q)/5); W=lambda a,b,h:V(oo,V(V(K(uu,a),K(vv,b)),K(nout,h))); c2=k.chart(at,.05,.1,.3)
                        for a in range(5): b=(a+1)%5; k.poly(at,'terracotta',[W(*q[a],.028),W(*q[b],.028),W(*ct,.042)],[(q[a][0],q[a][1]),(q[b][0],q[b][1]),ct],[(c2,.01,.01),(c2,.04,.01),(c2,.02,.08)],t,nout)
            if i<m: # pan tile between two covers
                for row in range(2):
                    t=k.vary(tint,.14); q=[(c+.03,row*(L-.07)-.06),(c+s-.03,row*(L-.07)-.06),(c+s-.03,row*(L-.07)+L),(c+.03,row*(L-.07)+L)]; ch=k.chart(at,s,L,.5)
                    pt=[((a,y+.055+b*slope+row*.012,f+sg*(b-.0)) if ax=='x' else (f+sg*b,y+.055+b*slope+row*.012,a)) for a,b in q]; k.poly(at,'terracotta',pt,[(a/.6,b/.6) for a,b in q],[(ch,0,0),(ch,s-.06,0),(ch,s-.06,L),(ch,0,L)],t,E2)
eaves('A',(ex0,ez0,ex1,ez1),EY-.02,.3)
for (cx,cz,dx,dz) in [(ex0+.02,z,1,0) for z in (55.6,56.25,56.9)]+[(ex1-.02,z,-1,0) for z in (55.6,56.25,56.9)]+[(x,ez0+.02,0,1) for x in (76.6,77.75,78.9)]+[(x,ez1-.02,0,-1) for x in (76.6,77.75,78.9)]:
    T=lambda p,cx=cx,cz=cz,dx=dx,dz=dz:(cx+dx*p[2]+dz*p[0],EY-.03+p[1]-p[2]*.25,cz+dz*p[2]-dx*p[0]) # trough spouts
    for lo,hi in (((-.055,-.06,0),(.055,-.035,.26)),((-.065,-.06,0),(-.045,.03,.26)),((.045,-.06,0),(.065,.03,.26))): k.box('A','terracotta',lo,hi,.006,(.95,.95,.95),2,turn=T,dens=.4)

# floor: white field, coloured key border, plain edge, marble kerb round the basin
px0,pz0,pw,pd=SH['patches'][0]['rect']; px1,pz1=px0+pw,pz0+pd
def ringfloor(at,mat,o,i,y,uvf,tint=(1,1,1)):
    """A flat border between two rectangles with mitred corners. uvf(run, across, side) -> uv."""
    (ox0,oz0,ox1,oz1),(ix0,iz0,ix1,iz1)=o,i
    for side,(a,b,c,e) in enumerate((((ox0,oz0),(ox1,oz0),(ix1,iz0),(ix0,iz0)),((ox1,oz0),(ox1,oz1),(ix1,iz1),(ix1,iz0)),((ox1,oz1),(ox0,oz1),(ix0,iz1),(ix1,iz1)),((ox0,oz1),(ox0,oz0),(ix0,iz0),(ix0,iz1)))):
        ln=math.dist(a,b); dr=((b[0]-a[0])/ln,(b[1]-a[1])/ln); nr=(-dr[1],dr[0]); f=lambda p:((p[0]-a[0])*dr[0]+(p[1]-a[1])*dr[1],(p[0]-a[0])*nr[0]+(p[1]-a[1])*nr[1]); ch=k.chart(at,ln,abs(f(c)[1])); q=[a,b,c,e]
        k.poly(at,mat,[(p[0],y,p[1]) for p in q],[uvf(*f(p),ln) for p in q],[(ch,f(p)[0],f(p)[1]) for p in q],tint,E2)
grow=lambda r,m:(r[0]-m,r[1]-m,r[2]+m,r[3]+m)
OR=(x0,z0,x1,z1); mw=lambda r,a,ln:((r)/1.45,a/1.45); key=lambda r,a,ln:(r/ln*round(ln/.375)*.25,1-a/.75) ; EDGE=.42
ringfloor('A','mosaic_white',OR,grow(OR,-EDGE),0,mw); ringfloor('A','mosaic_border',grow(OR,-EDGE),grow(OR,-EDGE-.75),0,key)
IN=grow(OR,-EDGE-.75); PR=(px0,pz0,px1,pz1); KB=grow(PR,.3); BD=grow(KB,.13)
for a in ((IN[0],IN[1],BD[0],IN[3]),(BD[2],IN[1],IN[2],IN[3]),(BD[0],IN[1],BD[2],BD[1]),(BD[0],BD[3],BD[2],IN[3])): k.flat('A','mosaic_white',(a[0],0,a[3]),E1,(0,0,-1),a[2]-a[0],a[3]-a[1],(a[0],-a[3]))
ringfloor('A','mosaic_border',BD,KB,0,lambda r,a,ln:(r/1.5,1-(a+.03)/.75))
k.sweep('A','marble',ring_out(px0,pz0,px1,pz1,0),[(-.035,-.05),(-.035,.045),(-.02,.06),(.0,.068),(.05,.068),(.065,.055),(.2,.05),(.24,.035),(.27,.03),(.3,.0)][::-1],True,STONE)
k.flat('A','marble',(px0,-.35,pz1),E1,(0,0,-1),pw,pd,(0,0),(.82,.8,.74))
STN=[(.62,.24,.17),(.83,.62,.32),(.37,.48,.4),(.2,.2,.21),(.4,.24,.3),(.72,.66,.56),(.45,.5,.55)]
placed=[]
while len(placed)<170: # pieces of coloured marble let into the white floor
    cx,cz,r=rnd.uniform(IN[0]+.1,IN[2]-.1),rnd.uniform(IN[1]+.1,IN[3]-.1),rnd.uniform(.02,.062)
    if BD[0]-r-.05<cx<BD[2]+r+.05 and BD[1]-r-.05<cz<BD[3]+r+.05: continue
    if any(math.hypot(cx-a,cz-b)<r+c+.12 for a,b,c in placed): continue
    placed.append((cx,cz,r)); m=rnd.choice((4,4,5,5,6)); t0=rnd.uniform(0,6.28); pts=[(cx+r*rnd.uniform(.75,1.15)*math.cos(t0+i/m*6.283),cz+r*rnd.uniform(.7,1.1)*math.sin(t0+i/m*6.283)) for i in range(m)]; ch=k.chart('A',2.4*r,2.4*r); t=k.vary(rnd.choice(STN),.12)
    k.poly('A','marble',[(a,.0016,b) for a,b in pts],[(a/.8+cx,b/.8) for a,b in pts],[(ch,a-cx+1.2*r,b-cz+1.2*r) for a,b in pts],t,E2)

# a bed just below each floor, so no crack between pieces can show daylight
for at,mat,r,t in [('A','mosaic_white',(x0,z0,px0,z1),(1,1,1)),('A','mosaic_white',(px1,z0,x1,z1),(1,1,1)),('A','mosaic_white',(px0,z0,px1,pz0),(1,1,1)),('A','mosaic_white',(px0,pz1,px1,z1),(1,1,1))]+[('A','mosaic_white',(q[0],q[1],q[0]+q[2],q[1]+q[3]),(1,1,1)) for q in (Rk['entry'],Rk['tablinum'])]: k.flat(at,mat,(r[0]-.1,-.004,r[3]+.1),E1,(0,0,-1),r[2]-r[0]+(.2 if mat else 0),r[3]-r[1]+.2,(r[0],-r[3]),t,dens=.4)
# marble table on two carved uprights
tx,tz=82.3,56.05
k.box('A','marble',(tx-.75,.79,tz-.375),(tx+.75,.85,tz+.375),.012,CREAM,0); k.box('A','marble',(tx-.72,.755,tz-.345),(tx+.72,.79,tz+.345),.012,CREAM,0)
SUP=[(-.3,0),(-.3,.05),(-.27,.07),(-.285,.1),(-.27,.14),(-.225,.19),(-.2,.27),(-.205,.37),(-.235,.46),(-.28,.54),(-.31,.62),(-.315,.69),(-.295,.735),(-.25,.755),(.25,.755),(.295,.735),(.315,.69),(.31,.62),(.28,.54),(.235,.46),(.205,.37),(.2,.27),(.225,.19),(.27,.14),(.285,.1),(.27,.07),(.3,.05),(.3,0)]
for sx in (-.56,.44):
    k.slab('A','marble',SUP,(tx+sx,0,tz),(0,0,-1),E2,.12,CREAM,.012)
    for off,nx in ((-.006,-1),(.126,1)): # volutes and a central leaf on each face
        for zz,yy,r in ((-.245,.655,.062),(.245,.655,.062),(-.235,.095,.04),(.235,.095,.04)): k.lathe('A','marble',[(0,.022),(.35*r,.02),(.42*r,.008),(.6*r,.007),(.72*r,.018),(.95*r,.014),(r,0)],(0,0,0),20,CREAM,axis=lambda p,zz=zz,yy=yy,off=off,nx=nx:(tx+sx+off+nx*(p[1]-.006),yy+p[0],tz+zz+p[2]),dens=.6)
        for q in range(5): # a fan of carved leaves
            a=(q-2)*.4; ln=.4-.035*abs(q-2); wd=.034; LEAF=[(0,0),(wd*.45,ln*.12),(wd,ln*.42),(wd*1.02,ln*.62),(wd*.7,ln*.84),(0,ln),(-wd*.7,ln*.84),(-wd*1.02,ln*.62),(-wd,ln*.42),(-wd*.45,ln*.12)]
            uu=(0,-math.sin(a)*nx,math.cos(a)*nx); vv=(0,math.cos(a),math.sin(a)); uu=(0,-math.sin(a),math.cos(a)); 
            if X(uu,vv)[0]*nx<0: LEAF=[(-x_,y_) for x_,y_ in LEAF]; uu=K(uu,-1)
            k.slab('A','marble',LEAF,V((tx+sx+off,.2,tz),K(vv,.05)),uu,vv,.024,CREAM,.011,.6)
# two iron-bound money chests
def chest(cx,cz):
    lo,hi=(cx-.35,.08,cz-.65),(cx+.35,.6,cz+.65); W=(.5,.33,.23); k.box('A','wood_fine',lo,hi,.01,W,2); k.box('A','wood_fine',(lo[0]-.02,.6,lo[2]-.02),(hi[0]+.02,.75,hi[2]+.02),.03,(.46,.3,.21),2)
    for z in (lo[2]+.09,cz-.24,cz+.24,hi[2]-.09): 
        k.box('A','bronze',(hi[0]-.002,.08,z-.03),(hi[0]+.012,.6,z+.03),.004,(.8,.8,.8),1,('-x',)); k.box('A','bronze',(lo[0]-.02,.752,z-.03),(hi[0]+.034,.763,z+.03),.004,(.8,.8,.8),0,('-y',)); k.box('A','bronze',(hi[0]+.02,.6,z-.03),(hi[0]+.034,.76,z+.03),.004,(.8,.8,.8),1)
    for y in (.1,.545): k.box('A','bronze',(hi[0]-.002,y,lo[2]),(hi[0]+.01,y+.045,hi[2]),.004,(.75,.75,.75),2,('-x',))
    stud=lambda y,z,r=.014,x=.012:k.lathe('A','bronze',[(0,r*.75),(r*.55,r*.62),(r*.9,r*.3),(r,0)],(0,0,0),10,(1.1,1.05,.95),axis=lambda p:(hi[0]+x+p[1],y+p[0],z+p[2]),dens=.2)
    for z in (lo[2]+.09,cz-.24,cz+.24,hi[2]-.09):
        for y in (.17,.25,.33,.41,.49): stud(y,z)
    for i in range(16): stud(.1225,lo[2]+.045+i*(hi[2]-lo[2]-.09)/15,.009,.01); stud(.5675,lo[2]+.045+i*(hi[2]-lo[2]-.09)/15,.009,.01)
    k.box('A','bronze',(hi[0]+.0,.3,cz-.085),(hi[0]+.02,.5,cz+.085),.005,(1.1,1,.85),1,('-x',)); k.lathe('A','bronze',[(0,.012),(.02,.012),(.022,.02),(.05,.026),(.06,.012),(.062,0)],(0,0,0),20,(1.1,1,.85),axis=lambda p:(hi[0]+.02+p[1],.4+p[0],cz+p[2]),dens=.3)
    for z in (cz-.4,cz+.4): k.lathe('A','bronze',[(.07,-.006),(.078,0),(.07,.006),(.062,0),(.07,-.006)],(0,0,0),20,(1,1,.9),axis=lambda p:(hi[0]+.022+p[1]+.01,.36+p[0],z+p[2]),dens=.2)
    for a in (lo[0]+.05,hi[0]-.05):
        for b in (lo[2]+.06,hi[2]-.06): k.box('A','bronze',(a-.045,0,b-.045),(a+.045,.085,b+.045),.02,(.7,.7,.7),1,('+y',),dens=.5)
chest(70.1,52.5); chest(70.1,59.7)
def lampstand(cx,cz,at='A'):
    k.lathe(at,'bronze',[(.028,.13),(.03,.17),(.018,.19),(.013,.24),(.011,.7),(.012,1.18),(.02,1.2),(.014,1.225),(.026,1.25),(.03,1.27),(.02,1.29),(.035,1.32),(.09,1.345),(.125,1.355),(.13,1.365),(.12,1.372),(.0,1.366)],(cx,0,cz),16,(1,1,1),dens=.8)
    for j in range(3):
        a=j*2.0944+.5; c,s=math.cos(a),math.sin(a)
        path=[(.02,.15,.014),(.06,.155,.013),(.1,.12,.012),(.125,.07,.011),(.135,.03,.013),(.15,.014,.018),(.17,.012,.015)]
        for (r0,y0,t0),(r1,y1,t1) in zip(path,path[1:]):
            P=lambda r,y,t,i:(cx+c*r-s*t*[-1,1,1,-1][i],y+t*[-1,-1,1,1][i]*.8,cz+s*r+c*t*[-1,1,1,-1][i])
            ch=k.chart(at,.1,.06,.4)
            for i in range(4): i2=(i+1)%4; pts=[P(r0,y0,t0,i),P(r0,y0,t0,i2),P(r1,y1,t1,i2),P(r1,y1,t1,i)]; m=K(V(V(pts[0],pts[1]),V(pts[2],pts[3])),.25); ax=(cx+c*(r0+r1)/2,(y0+y1)/2,cz+s*(r0+r1)/2); k.poly(at,'bronze',pts,[(0,0),(.05,0),(.05,.1),(0,.1)],[(ch,.025*i,0),(ch,.025*i+.025,0),(ch,.025*i+.025,.05),(ch,.025*i,.05)],(1,1,1),S(m,ax))
        P=lambda i:(cx+c*.171-s*.015*[-1,1,1,-1][i],.012+.015*[-1,-1,1,1][i]*.8,cz+s*.171+c*.015*[-1,1,1,-1][i]); ch=k.chart(at,.05,.05,.3); k.poly(at,'bronze',[P(i) for i in range(4)],[(0,0),(.05,0),(.05,.05),(0,.05)],[(ch,0,0),(ch,.03,0),(ch,.03,.03),(ch,0,.03)],(1,1,1),(c,0,s))
    # an open clay lamp with a nozzle
    k.lathe(at,'terracotta',[(.0,1.372),(.034,1.372),(.05,1.385),(.052,1.4),(.04,1.414),(.03,1.412),(.012,1.405),(.0,1.402)],(cx,0,cz),18,(1,.95,.88),lambda t,i:1+.62*max(0,math.cos(t))**14,dens=.8)
LAMPS=[(p['at'][0],p['at'][2]) for p in SH['heroProps'] if p['shape']=='cyl' and abs(p['size'][1]-1.5)<.01]
for a,b in LAMPS: lampstand(a,b)

# ---------------------------------------------------------------- entry
ex,ez,ew,ed=Rk['entry']; OE=(ex,ez,ex+ew,ez+ed)
ringfloor('A','mosaic_white',OE,grow(OE,-.2),0,mw); ringfloor('A','mosaic_border',grow(OE,-.2),grow(OE,-.33),0,lambda r,a,ln:(r/1.5,1-(a+.03)/.75)); q=grow(OE,-.33); k.flat('A','mosaic_white',(q[0],0,q[3]),E1,(0,0,-1),q[2]-q[0],q[3]-q[1],(q[0],-q[3]))
k.flat('A','wood_boards',(ex,4.3,ez),E1,E3,ew,ed,(0,0),(.5,.4,.32))
for i in range(6): beam((ex+.35+i*.78,4.08,ez),(ex+.51+i*.78,4.3,ez+ed),2,DARK)
k.sweep('A','stucco',ring_in(*OE,4.02),[(0,0),(.03,.0),(.03,.03),(.05,.05),(.09,.075),(.1,.1),(.1,.13),(0,.135)],True,CREAM)

# ---------------------------------------------------------------- study
bx,bz,bw_,bd_=Rk['tablinum']; OT=(bx,bz,bx+bw_,bz+bd_)
ringfloor('A','mosaic_white',OT,grow(OT,-.55),0,mw); ringfloor('A','mosaic_border',grow(OT,-.55),grow(OT,-.68),0,lambda r,a,ln:(r/1.5,1-(a+.03)/.75)); q=grow(OT,-.68); k.flat('A','floor_cubes',(q[0],0,q[3]),E1,(0,0,-1),q[2]-q[0],q[3]-q[1])
k.flat('A','wood_boards',(bx,5,bz),E1,E3,bw_,bd_,(0,0),(.5,.4,.32))
for i in range(8): beam((bx+.4+i*.8,4.72,bz),(bx+.58+i*.8,5,bz+bd_),2,DARK)
k.sweep('A','stucco',ring_in(*OT,4.73),CORN,True,CREAM)
def table(cx,cz,w,h,d): # writing table on turned legs
    T=(.55,.38,.27); k.box('A','wood_fine',(cx-w/2,h-.045,cz-d/2),(cx+w/2,h,cz+d/2),.01,T,0); k.box('A','wood_fine',(cx-w/2+.07,h-.14,cz-d/2+.06),(cx+w/2-.07,h-.045,cz+d/2-.06),.006,(.5,.34,.24),0)
    for a in (-1,1):
        for b in (-1,1): k.lathe('A','wood_fine',[(.03,0),(.042,.02),(.042,.06),(.026,.08),(.024,.11),(.04,.15),(.046,.24),(.036,.38),(.026,.46),(.024,.49),(.038,.51),(.038,.54),(.028,.56),(.034,.6),(.034,h-.14)],(cx+a*(w/2-.11),0,cz+b*(d/2-.1)),16,T,dens=.8)
        k.box('A','wood_fine',(cx+a*(w/2-.11)-.02,.17,cz-d/2+.12),(cx+a*(w/2-.11)+.02,.21,cz+d/2-.12),.006,T,2)
    k.box('A','wood_fine',(cx-w/2+.11,.175,cz-.025),(cx+w/2-.11,.205,cz+.025),.006,T,0)
table(89.4,54.1,2,.78,.9)
def cabinet(cx,cz,w,h,d): # doors face -x
    T=(.5,.34,.25); L,R_=cx-w/2,cx+w/2; k.box('A','wood_fine',(L+.02,.1,cz-d/2),(R_,h-.08,cz+d/2),.006,T,1); k.box('A','wood_fine',(L-.03,h-.08,cz-d/2-.04),(R_,h-.03,cz+d/2+.04),.018,T,2); k.box('A','wood_fine',(L-.05,h-.03,cz-d/2-.06),(R_,h,cz+d/2+.06),.008,T,2); k.box('A','wood_fine',(L,0,cz-d/2-.02),(R_,.1,cz+d/2+.02),.012,(.45,.3,.22),2)
    for s in (-1,1):
        a,b=(cz-d/2+.03,cz-.004) if s<0 else (cz+.004,cz+d/2-.03); y0,y1=.13,h-.11
        for lo,hi,al in (((L-.005,y0,a),(L+.03,y1,a+.085),1),((L-.005,y0,b-.085),(L+.03,y1,b),1),((L-.005,y0,a+.085),(L+.03,y0+.1,b-.085),2),((L-.005,y1-.1,a+.085),(L+.03,y1,b-.085),2),((L-.005,(y0+y1)/2-.05,a+.085),(L+.03,(y0+y1)/2+.05,b-.085),2)): k.box('A','wood_fine',lo,hi,.005,k.vary(T,.08),al,('+x',))
        for y2,y3 in ((y0+.12,(y0+y1)/2-.07),((y0+y1)/2+.07,y1-.12)): k.box('A','wood_fine',(L+.004,y2,a+.105),(L+.03,y3,b-.105),.018,k.vary(T,.08),1,('+x',))
        k.lathe('A','bronze',[(0,.02),(.012,.018),(.016,.008),(.012,.004),(.024,.002),(.025,0)],(0,0,0),14,(1,1,1),axis=lambda p,b=b,a=a,s=s:(L-.005-p[1],1.0+p[0],(b-.04 if s<0 else a+.04)+p[2]),dens=.3)
cabinet(92.2,58.4,.6,1.9,1.4)
def curtain(x,za,zb,y0,y1,tint): # hangs from a rod, gathered to the side and tied
    n,m=90,26; W=1.35; ch=k.chart('A',W,y1-y0,1); P={}
    for i in range(n+1):
        s=i/n
        for j in range(m+1):
            t=j/m; y=y1-(y1-y0)*t; tie=math.exp(-((t-.6)/.13)**2); wd=(zb-za)*(1-.5*tie+.08*t); z=za+s*wd+ (zb-za)*.0; ph=s*6.283*7.3+.5*math.sin(3*t)+.35*math.sin(s*23); am=.05*(1-.45*tie)*(1+.35*math.sin(s*31+1))*(.55+.45*min(1,t*5)); P[i,j]=(x+am*math.sin(ph)+.012*math.sin(ph*2.3+t*5),y,z+.012*math.cos(ph)*(1+t))
    for i in range(n):
        for j in range(m):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; k.poly('A','linen',[P[a] for a in q],[(a/n*W/.35,-(y1-y0)*b/m/.35) for a,b in q],[(ch,a/n*W,(y1-y0)*(1-b/m)) for a,b in q],tint)
curtain(86.44,53.32,53.98,.03,4.42,(.46,.12,.09)); curtain(86.44,58.78,58.12,.03,4.42,(.46,.12,.09))
k.box('A','bronze',(86.42,4.42,53.2),(86.46,4.46,58.9),.012,(1,1,1),2,dens=.4)

# ---------------------------------------------------------------- inner garden
rx,rz,rw,rd=Rk['peristyle']; x0,z0,x1,z1=rx,rz,rx+rw,rz+rd; gx0,gz0,gx1,gz1=95.75,50,102.75,62; pr=SH['patches'][2]['rect']; qx0,qz0,qx1,qz1=pr[0],pr[1],pr[0]+pr[2],pr[1]+pr[3]
for a in ((x0,z0,x1,gz0),(x0,gz1,x1,z1),(x0,gz0,gx0,gz1),(gx1,gz0,x1,gz1)):
    k.flat('B','cocciopesto',(a[0],0,a[3]),E1,(0,0,-1),a[2]-a[0],a[3]-a[1],(a[0],-a[3])); k.flat('B','wood_boards',(a[0],4.2,a[1]),E1,E3,a[2]-a[0],a[3]-a[1],(a[0],a[1]),(.6,.5,.42))
KQ=grow((qx0,qz0,qx1,qz1),.34)
for a in ((x0-.1,z0-.1,gx0+.05,z1+.1),(gx1-.05,z0-.1,x1+.1,z1+.1),(gx0,z0-.1,gx1,gz0+.05),(gx0,gz1-.05,gx1,z1+.1)): k.flat('B','cocciopesto',(a[0],-.004,a[3]),E1,(0,0,-1),a[2]-a[0],a[3]-a[1],(a[0],-a[3]),dens=.4)
for a in ((gx0,gz0,KQ[0],gz1),(KQ[2],gz0,gx1,gz1),(KQ[0],gz0,KQ[2],KQ[1]),(KQ[0],KQ[3],KQ[2],gz1)): k.flat('B','gravel',(a[0],.0,a[3]),E1,(0,0,-1),a[2]-a[0],a[3]-a[1],(a[0],-a[3]),(1.25,1.1,.88))
k.sweep('B','marble',ring_out(qx0,qz0,qx1,qz1,0),[(-.03,-.06),(-.03,.05),(-.015,.066),(.0,.075),(.24,.075),(.262,.062),(.27,.03),(.34,.028),(.34,-.01)][::-1],True,STONE)
k.flat('B','marble',(qx0,-.45,qz1),E1,(0,0,-1),qx1-qx0,qz1-qz0,(0,0),(.6,.68,.64))
def walkbeam(lo,hi,al): k.box('B','wood_beam',lo,hi,.012,k.vary((.5,.39,.31),.14),al,('+y',))
for i in range(13): c=z0+.5+i*1.5; walkbeam((x0,3.99,c-.075),(gx0,4.2,c+.075),0); walkbeam((gx1,3.99,c-.075),(x1,4.2,c+.075),0)
for i in range(5): c=gx0+.7+i*1.4; walkbeam((c-.075,3.99,z0),(c+.075,4.2,gz0),2); walkbeam((c-.075,3.99,gz1),(c+.075,4.2,z1),2)
k.sweep('B','stucco',ring_in(x0,z0,x1,z1,4.02),[(0,0),(.022,.0),(.022,.025),(.04,.04),(.075,.06),(.085,.085),(.085,.12),(.0,.125)],True,CREAM)
RI=(gx0+.3,gz0+.3,gx1-.3,gz1-.3)
k.sweep('B','stucco',ring_in(*RI,4.2),[(-.62,.0),(0,0),(0,.1),(.018,.105),(.018,.23),(.04,.235),(.04,.36),(.06,.375),(.075,.4),(.075,.43),(0,.44)],True,CREAM)
k.sweep('B','stucco',ring_in(*RI,4.64),[(0,0),(0,.4)],True,(.36,.5,.45))
k.sweep('B','stucco',ring_in(*RI,5.04),[(0,0),(.03,.0),(.03,.035),(.045,.04),(.045,.13),(.1,.13),(.12,.15),(.12,.2),(.135,.215),(.15,.25),(.15,.28),(-.3,.29)],True,CREAM)
dentils('B',RI,5.085,.045,.06,.115,CREAM,depth=.05)
eaves('B',(96.5,50.5,102.0,61.5),5.43,.38)
for a in ((96.0,50.25,102.5,50.62),(96.0,61.38,102.5,61.75),(96.0,50.62,96.62,61.38),(101.88,50.62,102.5,61.38)): k.flat('B','wood_boards',(a[0],5.345,a[1]),E1,E3,a[2]-a[0],a[3]-a[1],(a[0],a[1]),(.6,.5,.42)) # boards under the eaves
# the piece of ceiling and wall top between column line and architrave
for a in ((gx0-.32,gz0-.32,gx1+.32,gz0+.3),(gx0-.32,gz1-.3,gx1+.32,gz1+.32),(gx0-.32,gz0+.3,gx0+.3,gz1-.3),(gx1-.3,gz0+.3,gx1+.32,gz1-.3)): k.box('B','stucco',(a[0],4.17,a[1]),(a[2],4.2,a[3]),.004,CREAM,0 if a[2]-a[0]>1 else 2,('+y',))
FL=20
def column(cx,cz):
    H=4.17; k.box('B','marble',(cx-.325,0,cz-.325),(cx+.325,.12,cz+.325),.014,(.86,.83,.76),0,('-y',))
    BASE=[(.3,.12)]+[(.285+.035*math.cos(a),.155+.035*math.sin(a)) for a in [math.pi*(-.5+i/8) for i in range(9)]]+[(.272,.192),(.272,.2),(.262,.212),(.258,.225),(.262,.24),(.272,.25),(.272,.257)]+[(.258+.026*math.cos(a),.283+.026*math.sin(a)) for a in [math.pi*(-.5+i/8) for i in range(9)]]+[(.25,.31),(.25,.318),(.243,.33)]
    k.lathe('B','stucco',BASE,(cx,0,cz),40,CREAM)
    ys=[.33,.8,1.3,1.42,1.44,1.47,2.0,2.6,3.2,3.72,3.76,3.78]; R=lambda y:.243-.04*((y-.33)/3.45)**1.5; prof=[(R(y),y) for y in ys]
    fl=lambda t,i:(1-.085*(math.sin(math.pi*((t*FL/6.28318)%1)))**.75) if 5<=i<=9 else 1
    k.lathe('B','stucco',prof,(cx,0,cz),FL*4,CREAM,fl,tints=[(.5,.14,.1)]*3+[CREAM]*20)
    CAP=[(.2,3.78),(.212,3.785),(.215,3.795),(.212,3.805),(.203,3.81),(.203,3.9),(.21,3.905),(.21,3.915),(.216,3.92),(.216,3.93),(.222,3.935),(.25,3.965),(.272,3.995),(.28,4.02),(.276,4.04)]
    k.lathe('B','stucco',CAP,(cx,0,cz),40,CREAM); k.box('B','stucco',(cx-.3,4.04,cz-.3),(cx+.3,H,cz+.3),.014,CREAM,0,('+y',))
COLS=[(p['at'][0],p['at'][2]) for p in SH['heroProps'] if p['shape']=='cyl' and abs(p['size'][1]-4.2)<.01]
for c in COLS: column(*c)
TROUGHS=[]
for wl in SH['walls']: # low planted wall between the columns
    a,b,c,d=wl['rect']
    if room_of(a+c/2,b+d/2)!='peristyle': continue
    al=0 if c>d else 2; k.box('B','stucco',(a+.05,0,b+.05),(a+c-.05,.5,b+d-.05),.008,(.62,.2,.14),al,('-y',)); TROUGHS.append((a,b,c,d))
    for lo,hi,ax_ in (((a,.5,b),(a+c,.555,b+.11),0),((a,.5,b+d-.11),(a+c,.555,b+d),0),((a,.5,b+.11),(a+.11,.555,b+d-.11),2),((a+c-.11,.5,b+.11),(a+c,.555,b+d-.11),2)): k.box('B','marble',lo,hi,.01,(.95,.92,.85),ax_)
    k.flat('B','soil',(a+.1,.518,b+d-.1),E1,(0,0,-1),c-.2,d-.2,(a,-b),(.8,.74,.68))

# ---------------------------------------------------------------- loose pieces: doors, a crate, a stool. Built round their own origin.
LOOSE={}
def loose(name): g=Kit(); g.rng=random.Random(hash(name)%999); LOOSE[name]=g; return g
def leaf(name,w,h):
    g=loose(name); T=(.5,.34,.25); st=min(.12,w*.16); n=3 if h>2.9 else 2; A='D'; t=.026
    g.box(A,'wood_fine',(.01,.01,-.011),(w-.0,h,.011),.002,(.44,.3,.22),1)
    for a in (0,w-st): g.box(A,'wood_fine',(a,.012,-t),(a+st,h,t),.005,g.vary(T,.08),1)
    ys=[.012]+[h*(i/n)-(.06 if i<n else .13) for i in range(1,n+1)]
    rails=[(.012,.2)]+[(h*i/n-.065,h*i/n+.065) for i in range(1,n)]+[(h-.14,h)]
    for a,b in rails: g.box(A,'wood_fine',(st,a,-t),(w-st,b,t),.005,g.vary(T,.08),0)
    for (a,b),(c,d) in zip(rails,rails[1:]):
        for s in (1,-1): z0,z1=sorted((s*.008,s*.021)); g.box(A,'wood_fine',(st+.03,b+.03,z0),(w-st-.03,c-.03,z1),.012,g.vary(T,.08),1)
    for a,b in rails:
        for xx in (st/2,w-st/2):
            for s in (1,-1): g.lathe(A,'bronze',[(0,.02),(.012,.018),(.021,.009),(.024,0)],(0,0,0),14,(1,1,1),axis=lambda p,s=s,xx=xx,a=a,b=b:(xx+p[0],(a+b)/2+p[2],s*(t+p[1])))
    for s in (1,-1): g.lathe(A,'bronze',[(.045,-.006),(.051,0),(.045,.006),(.039,0),(.045,-.006)],(0,0,0),22,(1.1,1.05,.95),axis=lambda p,s=s:(w-st/2+p[0],1.02+p[2],s*(t+.014+p[1]))); g.lathe(A,'bronze',[(0,.024),(.012,.022),(.016,.01),(.03,.004),(.032,0)],(0,0,0),16,(1,1,1),axis=lambda p,s=s:(w-st/2+p[0],1.065+p[2],s*(t+p[1])))
seen=set()
for dr in SH['doors']:
    for l in dr['leaves']:
        nm=f"leaf_{l['width']:.2f}_{dr['height']:.2f}"
        if nm not in seen: seen.add(nm); leaf(nm,l['width'],dr['height'])
def crate():
    g=loose('crate'); s=.42; W,H,Dp=s*1.25,s,s; T=(.85,.68,.5)
    for i in range(4):
        y=.02+i*.1; 
        for sz in (-1,1): g.box('D','wood_boards',(-W/2,y,sz*(Dp/2-.018)-.009),(W/2,y+.092,sz*(Dp/2-.018)+.009),.003,g.vary(T,.14),0)
        for sx in (-1,1): g.box('D','wood_boards',(sx*(W/2-.012)-.009,y,-Dp/2+.03),(sx*(W/2-.012)+.009,y+.092,Dp/2-.03),.003,g.vary(T,.14),2)
    for a in (-1,1):
        for b in (-1,1): g.box('D','wood_boards',(a*(W/2-.04)-.02,.0,b*(Dp/2-.045)-.018),(a*(W/2-.04)+.02,H-.02,b*(Dp/2-.045)+.018),.003,T,1)
    for i in range(5): zc=-Dp/2+.042+i*.084; g.box('D','wood_boards',(-W/2,H-.022,zc-.039),(W/2,H,zc+.039),.003,g.vary(T,.14),0)
crate()
def stool():
    g=loose('stool'); T=(.62,.42,.3); g.box('D','wood_fine',(-.23,.415,-.18),(.23,.46,.18),.012,T,0)
    for a in (-1,1):
        for b in (-1,1): g.lathe('D','wood_fine',[(.014,0),(.02,.01),(.022,.04),(.013,.06),(.013,.075),(.021,.1),(.024,.18),(.018,.28),(.012,.33),(.012,.345),(.021,.36),(.021,.385),(.016,.415)],(a*.185,0,b*.14),14,T)
        g.box('D','wood_fine',(a*.185-.011,.15,-.14),(a*.185+.011,.172,.14),.004,T,2)
    g.box('D','wood_fine',(-.185,.155,-.011),(.185,.175,.011),.004,T,0)
stool()

# ---------------------------------------------------------------- pack the light map and hand everything to Blender
SIZE=2048; PAD=3; LEAST=2.2
def pack(at):
    idx=[i for i,c in enumerate(k.charts) if c[0]==at]; lo,hi=5.,80.; best=None
    def attempt(D_):
        items=sorted(((max(3,math.ceil(k.charts[i][2]*D_*k.charts[i][3]))+PAD,max(3,math.ceil(k.charts[i][1]*D_*k.charts[i][3]))+PAD,i) for i in idx),key=lambda q:(-min(q[0],q[1]) if False else -min(q[0],q[1]),-max(q[0],q[1]))); pos={}; x=y=row=0
        for h,w,i in items:
            rot=h>w; W,H=(h,w) if rot else (w,h)
            if W>SIZE: return None
            if x+W>SIZE: x=0; y+=row; row=0
            if y+H>SIZE: return None
            pos[i]=(x,y,rot,D_*k.charts[i][3]); RECT[at][i]=(x,y,W,H); x+=W; row=max(row,H)
        return pos
    for _ in range(22):
        m=(lo+hi)/2; p=attempt(m)
        if p: best=(m,p); lo=m; keep=dict(RECT[at])
        else: hi=m
    print(f'light map {at}: {len(idx)} pieces at {best[0]:.1f} points per metre'); RECT[at]=keep; return best[1]
RECT={'A':{},'B':{}}; POS={a:pack(a) for a in 'AB'}
import numpy as np
for a in 'AB': np.save(OUT+f'/charts_{a}.npy',np.array([(*RECT[a][i],) for i in POS[a]],np.int32))
def lmuv(at,c,s,t):
    x,y,rot,D_=POS[at][c]; _,cw,chh,_=k.charts[c]; s,t=s*max(D_,LEAST/cw)+PAD/2,t*max(D_,LEAST/chh)+PAD/2 # even the thinnest face spans two whole light samples
    if rot: s,t=t,s
    return ((x+s)/SIZE,(y+t)/SIZE)
bl=lambda p:(p[0],-p[2],p[1])
def make(name,g,at,mat,uv2=True):
    me=bpy.data.meshes.new(name); me.from_pydata([bl(p) for p in g['p']],[],g['f']); u=me.uv_layers.new(name='UVMap'); 
    order=[v for f in g['f'] for v in f]; import numpy as np
    u.data.foreach_set('uv',np.array([g['uv'][v] for v in order],np.float32).ravel())
    if uv2: q=me.uv_layers.new(name='Light'); q.data.foreach_set('uv',np.array([lmuv(at,*g['lm'][v]) for v in order],np.float32).ravel())
    c=me.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER'); c.data.foreach_set('color',np.array([(*g['c'][v],1) for v in order],np.float32).ravel())
    m=bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(m)
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-6); bm.to_mesh(me); bm.free()
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(33)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
bpy.ops.wm.read_factory_settings(use_empty=True); tri=0; made=[]
for (at,mat,bake,sm),g in sorted(k.groups.items(),key=lambda q:str(q[0])):
    made.append(make(f'{at}_{mat}',g,at,mat)); tri+=sum(len(f)-2 for f in g['f'])
print('room triangles',tri,'objects',len(made))
for name,g in LOOSE.items():
    for (at,mat,b_,s_),q in g.groups.items(): o=make(f'loose_{name}__{mat}',q,None,mat,False); made.append(o); 
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/room.blend'); print('loose',list(LOOSE))
json.dump(dict(troughs=TROUGHS,columns=COLS,lamps=LAMPS,loose=list(LOOSE)),open(OUT+'/room.json','w'))
