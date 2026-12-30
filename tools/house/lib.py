"""Shared pieces for modelling the house, one zone at a time. A zone file does `from lib import *`, says how each room is finished, adds its furniture, and calls finish().
Everything is in world metres: x along the house, y up, z right. `here(x,z,rot)` moves the pen: inside it, pieces are drawn round their own origin (rot as in the world file: a block's own +x turns towards -z)."""
import json, math, os, sys, random
from contextlib import contextmanager
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../proof')
from kit import *
Z=sys.argv[sys.argv.index('--')+1]; ROOT=HERE+'/../..'; OUT=f'{ROOT}/sources/house/{Z}'; SH=json.load(open(OUT+'/shell.json')); rnd=random.Random(sum(map(ord,Z)))
SCALE.update(limewash=(2.6,2.6),clay=(2.4,2.4),brick=(1.6,1.6),dirt=(2,2),herringbone=(1.3,1.3),wool=(.42,.42),sacking=(.45,.45),leather=(.8,.8),straw=(1.1,1.1),sectile=(1.2,1.2),mosaic_sea=(2.4,2.4),mosaic_wave=(1.2,.3),mud=(2.4,2.4),trackway=(2.6,2.6),fieldstone=(2.3,2.3),oldwood=(1.7,1.7),planks=(1.7,1.7),cobbles=(1.5,1.5),bark=(1.1,1.1),thatch=(1.5,1.5),must=(.9,.9),grapeskin=(.4,.4),grapes=(.3,.3),tiles=(.9,.6),net=(.34,.34),lawn=(2.4,2.4),loam=(2.,2.),duff=(2.2,2.2),walk=(1.5,1.5),grain=(.16,.16),winds=(1.9,1.9),fresco_aviary=(2.6625,3.2))
E1,E2,E3=(1,0,0),(0,1,0),(0,0,1)
CREAM=(1,.98,.94); STONE=(.97,.95,.9); RED=(.52,.13,.09); OAK=(.62,.5,.4); DARK=(.36,.27,.21); BLUE=(.2,.34,.4); GILT=(.95,.66,.27); GREEN=(.34,.47,.4); WALNUT=(.5,.34,.25); PINE=(.85,.68,.5); IRON=(.34,.33,.33); LIME=(1,.96,.88); OCHRE=(.86,.6,.3); OXBLOOD=(.5,.2,.14); SOOT=(.5,.45,.4)
rooms=SH['rooms']; Rk={i:r['rect'] for i,r in rooms.items()}; LAMPS=[]; LOOSE={};
LIVE=dict(waters=[],streams=[],fires=[]) # what moves by itself: see src/render/alive.ts
def room_of(x,z):
    for q,r in rooms.items():
        for a in [r['rect']]+(r.get('also') or []):
            if a[0]<x<a[0]+a[2] and a[1]<z<a[1]+a[3]: return q
class Pen(Kit):
    M=None
    def poly(k,atlas,mat,pts,uvs,lms,tint=(1,1,1),n=None,bake=True,smooth=False):
        if k.M:
            o=k.M((0,0,0)); 
            if n is not None: n=S(k.M(n),o)
            pts=[k.M(p) for p in pts]
        Kit.poly(k,atlas,mat,pts,uvs,lms,tint,n,bake,smooth)
k=Pen()
@contextmanager
def here(x=0,z=0,rot=0,y=0,g=None):
    g=g or k; c,s=math.cos(rot),math.sin(rot); old=g.M; m=lambda p:(x+p[0]*c+p[2]*s,y+p[1],z-p[0]*s+p[2]*c); g.M=(lambda p:old(m(p))) if old else m
    try: yield
    finally: g.M=old
def props(look): return [p for p in SH['heroProps'] if p.get('look')==look]
def each(look):
    """Runs over the blocks in the world file with this look, pen moved to each: `for w,h,d,p in each('bench'): ...` (w along the block's own x)."""
    for p in props(look):
        with here(p['at'][0],p['at'][2],p.get('rotY') or 0,p['at'][1]): yield (*p['size'],p)
# short names that fill in the zone
def box(mat,lo,hi,bev=.006,tint=(1,1,1),along=0,skip=(),**o): k.box(Z,mat,lo,hi,bev,tint,along,skip,**o)
def flat(mat,o,u,v,w,h,uv0=(0,0),tint=(1,1,1),**q): k.flat(Z,mat,o,u,v,w,h,uv0,tint,**q)
def lathe(mat,prof,c=(0,0,0),seg=20,tint=(1,1,1),rfun=None,**o): k.lathe(Z,mat,prof,c,seg,tint,rfun,**o)
def sweep(mat,path,prof,closed=False,tint=(1,1,1),**o): k.sweep(Z,mat,path,prof,closed,tint,**o)
def slab(mat,outline,o,u,v,thick,tint=(1,1,1),bev=.008,**q): k.slab(Z,mat,outline,o,u,v,thick,tint,bev,**q)
vary=k.vary
ring_in=lambda x0,z0,x1,z1,y:[(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0)]   # mouldings face the middle
ring_out=lambda *a:ring_in(*a)[::-1]                                       # mouldings face away
grow=lambda r,m:(r[0]-m,r[1]-m,r[2]+m,r[3]+m)
def edges(room): x,z,w,d=Rk[room]; return x,z,x+w,z+d

# ---------------------------------------------------------------- walls, floors and ceilings from the walkable shell
FIN={}
def finish_room(room,bands,floor='cocciopesto',floor_tint=(1,1,1),ceil='wood_boards',ceil_tint=(.55,.45,.36),period=4.,skirt=None,frame='wood',phase=.5,sill='marble',jamb=('stucco',(.95,.86,.74))):
    """bands: [(from, to, surface, v(y) or None, tint or tint(y))...] from the floor up. floor/ceil None = drawn by hand. frame: 'marble','wood','stucco' or None. period = metres one repeat of a wall painting covers."""
    FIN[room]=dict(bands=bands,floor=floor,floor_tint=floor_tint,ceil=ceil,ceil_tint=ceil_tint,period=period,skirt=skirt,frame=frame,phase=phase,sill=sill,jamb=jamb)
def painted(name,top=4.,above=CREAM): return [(-2,0,'marble',None,STONE),(0,top,'fresco_'+name,lambda y:max(.002,min(.998,y/4)),(1,1,1)),(top,20,'stucco',None,above)]
def plain(dado=OXBLOOD,h=1.1,tint=LIME,mat='limewash',smoke=0.,line=(.25,.14,.1),ceil=3.2):
    """A working room: a painted dado against knocks and dirt, a line, then limewash. smoke 0-1 darkens the wall towards the ceiling."""
    up=lambda y:tuple(c*(1-smoke*(.62,.68,.74)[i]*max(0,min(1,(y-1.2)/(ceil-1.2)))**1.3) for i,c in enumerate(tint)); foot=lambda y:tuple(c*(.78+.22*min(1,max(0,y)/.25)) for c in (dado or tint)); L=[(-3,0,mat,None,tint)]
    if dado: L+=[(0,.25,mat,None,foot),(.25,h,mat,None,dado),(h,h+.045,mat,None,line)]
    else: L+=[(0,.25,mat,None,foot)]
    y=h+.045 if dado else .25
    while y<ceil-.01: L.append((y,y+.55,mat,None,up)); y+=.55
    return L+[(y,20,mat,None,up(ceil))]
def shell():
    planes={}; feet={}
    for q in SH['quads']:
        n,p,room=q['n'],q['p'],q['room']; ys=[a[1] for a in p]; y0,y1=min(ys),max(ys); xs=[a[0] for a in p]; zs=[a[2] for a in p]
        if abs(n[1])>.5:
            if room!='way':
                f=FIN[room]; up=n[1]>0; mat,t=(f['floor'],f['floor_tint']) if up else (f['ceil'],f['ceil_tint'])
                if mat: planes.setdefault((room,'y',tuple(n),round(y0,3)),[]).append((min(xs),max(xs),min(zs),max(zs)))
                continue
            f=next((FIN[r] for r in (room_of(sum(xs)/4+a,sum(zs)/4+b) for a,b in ((.6,0),(-.6,0),(0,.6),(0,-.6))) if r),None) or dict(sill='marble',jamb=('stucco',(.95,.86,.74)))
            if n[1]>0: k.box(Z,f['sill'],(min(xs),y0-.05,min(zs)),(max(xs),y0+.005,max(zs)),.0012,STONE if f['sill']=='marble' else OAK if 'wood' in f['sill'] else (1,1,1),0,('-y',))
            else: k.flat(Z,'wood_boards',(min(xs),y0,min(zs)),E1,E3,max(xs)-min(xs),max(zs)-min(zs),(min(xs),min(zs)),DARK)
            continue
        axis='z' if abs(n[0])>.5 else 'x'; ai=2 if axis=='z' else 0; fixed=p[0][0 if ai==2 else 2]; a0,a1=min(a[ai] for a in p),max(a[ai] for a in p)
        if room=='way':
            f=next((FIN[r] for r in (room_of(sum(xs)/4+n[0]*a+b*(ai==0),sum(zs)/4+n[2]*a+b*(ai==2)) for a in (.1,) for b in (.6,-.6)) if r),None); 
            if not f: f=next((FIN[r] for r in (room_of(sum(xs)/4+b,sum(zs)/4+c) for b,c in ((.6,0),(-.6,0),(0,.6),(0,-.6))) if r),None) or dict(jamb=('stucco',(.95,.86,.74)))
            m,t=f['jamb']; su,sv=SCALE[m]; ch=k.chart(Z,a1-a0,y1-y0); k.poly(Z,m,[tuple(a) for a in p],[(a[ai]/su,a[1]/sv) for a in p],[(ch,a[ai]-a0,a[1]-y0) for a in p],t,tuple(n)); continue
        planes.setdefault((room,axis,tuple(n),round(fixed,3)),[]).append((a0,a1,y0,y1))
    for (room,axis,n,fixed),L in planes.items():
        f=FIN[room]
        if axis=='y':
            up=n[1]>0; mat,t=(f['floor'],f['floor_tint']) if up else (f['ceil'],f['ceil_tint']); su,sv=SCALE[mat]; x0,x1,z0,z1=min(l[0] for l in L),max(l[1] for l in L),min(l[2] for l in L),max(l[3] for l in L); ch=k.chart(Z,x1-x0,z1-z0)
            for a0,a1,b0,b1 in L: q=[(a0,b0),(a1,b0),(a1,b1),(a0,b1)]; k.poly(Z,mat,[(a,fixed,b) for a,b in q],[(a/su,-b/sv) for a,b in q],[(ch,a-x0,b-z0) for a,b in q],t,n)
            if up and fixed>-.01: flat(mat,(x0-.05,fixed-.004,z1+.05),E1,(0,0,-1),x1-x0+.1,z1-z0+.1,(x0,-z1),t,dens=.3) if len(L)<4 or not rooms[room].get('also') else None
            continue
        ai=0 if axis=='x' else 2; A,B=min(l[0] for l in L),max(l[1] for l in L); Y0,Y1=min(l[2] for l in L),max(l[3] for l in L); ch=k.chart(Z,B-A,Y1-Y0); right=X(K(n,-1),E2)[ai]; mid=Rk[room][0 if ai==0 else 1]+Rk[room][2 if ai==0 else 3]/2
        for (a0,a1,y0,y1) in L:
            if y0<=.001 and y1>.3: feet.setdefault((room,axis,n,fixed),[]).append((a0,a1))
            for (b0,b1,mat,v,tint) in f['bands']:
                lo,hi=max(y0,b0),min(y1,b1)
                if hi-lo<1e-4: continue
                su,sv=SCALE.get(mat,(1.6,1.6)); q=[(a0,lo),(a1,lo),(a1,hi),(a0,hi)]; P=lambda a,y:(a,y,fixed) if axis=='x' else (fixed,y,a); t=[tint(y) for a,y in q] if callable(tint) else tint
                if isinstance(t,list) and D(X(S(P(*q[1]),P(*q[0])),S(P(*q[2]),P(*q[0]))),n)<0: t=t[::-1]
                k.poly(Z,mat,[P(*c) for c in q],[(right*(a-mid)/f['period']+f['phase'],v(y)) if v else (a/su+fixed*.37,y/sv) for a,y in q],[(ch,a-A,y-Y0) for a,y in q],t,n)
    for (room,axis,n,fixed),L in feet.items():
        if not FIN[room]['skirt']: continue
        mat,tint=FIN[room]['skirt']; L=sorted(L); M=[list(L[0])]
        for a,b in L[1:]:
            if a<=M[-1][1]+1e-3: M[-1][1]=max(b,M[-1][1])
            else: M.append([a,b])
        for a,b in M:
            P=(lambda c:(c,0,fixed)) if axis=='x' else (lambda c:(fixed,0,c)); d=[P(a),P(b)]; dv=N(S(d[1],d[0]))
            if D((dv[2],0,-dv[0]),n)<0: d=d[::-1]
            sweep(mat,d,[(.028,0),(.028,.13),(.02,.15),(.008,.165),(0,.17)],tint=tint,ends=True)
    for op in SH['openings']: opening(op)
ARCH=[(0,-.01),(0,.022),(.055,.022),(.06,.036),(.12,.036),(.126,.05),(.165,.05),(.175,.066),(.2,.066),(.2,0)]
CAPP=[(0,0),(.075,0),(.08,.025),(.1,.05),(.13,.062),(.13,.09),(.14,.1),(.15,.12),(0,.125)]
def frame(mat,o,u,n,w,h,prof,tint,y0=0):
    """A moulding up one side of an opening, across the top and down the other."""
    su,sv=SCALE[mat]; L=[0]
    for a,b in zip(prof,prof[1:]): L.append(L[-1]+math.dist(a,b))
    ch=k.chart(Z,2*h+w+.8,L[-1]); P=lambda a,b,t:V(o,V(V(K(u,a),(0,b,0)),K(n,t)))
    for i in range(len(prof)-1):
        (a,ta),(b,tb)=prof[i],prof[i+1]
        for p0,p1,q0,q1,run,ax in (((-a,y0),(-a,h+a),(-b,y0),(-b,h+b),0,K(u,-1)),((-a,h+a),(w+a,h+a),(-b,h+b),(w+b,h+b),h,(0,1,0)),((w+a,h+a),(w+a,y0),(w+b,h+b),(w+b,y0),h+w,u)):
            l1=math.dist(p0,p1); nn=V(K(n,b-a),K(ax,-(tb-ta))); k.poly(Z,mat,[P(*p0,ta),P(*p1,ta),P(*q1,tb),P(*q0,tb)],[(run/su,L[i]/sv),((run+l1)/su,L[i]/sv),((run+l1)/su,L[i+1]/sv),(run/su,L[i+1]/sv)],[(ch,run,L[i]),(ch,run+l1,L[i]),(ch,run+l1,L[i+1]),(ch,run,L[i+1])],tint,nn)
def opening(op):
    x,z,w,d=op['rect']; thinx=w<d; sill,H=op.get('sill') or 0,op['head']
    for f,sg in ([(x,-1),(x+w,1)] if thinx else [(z,-1),(z+d,1)]):
        px,pz=(f+sg*.05,z+d/2) if thinx else (x+w/2,f+sg*.05); room=room_of(px,pz)
        if not room or not FIN[room]['frame']: continue
        kind=FIN[room]['frame']; n=(sg,0,0) if thinx else (0,0,sg); u=E3 if thinx else E1; o=(f,0,z) if thinx else (x,0,f); W=d if thinx else w; Tn=lambda p,o=o,u=u,n=n:V(o,V(V(K(u,p[0]),(0,p[1],0)),K(n,p[2])))
        if sill>0: window(op,Tn,W,sill,H,(w if thinx else d)); continue
        if W>=1.6 and kind in ('marble','stucco'):
            pw=.36; tint=(.98,.93,.84); B=lambda lo,hi,b=.006,t=tint,m='stucco':box(m,lo,hi,b,t,1,(),turn=Tn)
            for e in (-pw,W):
                B((e,.3,0),(e+pw,H-.3,.05)); B((e-.04,0,0),(e+pw+.04,.16,.1),.01,STONE,'marble'); B((e-.025,.16,0),(e+pw+.025,.23,.08),.03,STONE,'marble'); B((e-.01,.23,0),(e+pw+.01,.3,.062),.02,STONE,'marble')
                B((e-.008,H-.3,0),(e+pw+.008,H-.26,.06),.01); B((e,H-.26,0),(e+pw,H-.17,.05),.002,GREEN); B((e-.02,H-.17,0),(e+pw+.02,H-.11,.075),.024); B((e-.045,H-.11,0),(e+pw+.045,H,.1),.012)
            box('stucco',(-pw-.045,H,0),(W+pw+.045,H+.13,.07),.006,tint,0,('-z',),turn=Tn); box('stucco',(-pw-.06,H+.13,0),(W+pw+.06,H+.2,.12),.025,tint,0,('-z',),turn=Tn)
        elif kind=='wood':
            t=vary(OAK,.1); B=lambda lo,hi,al:box('wood_beam',lo,hi,.008,vary(t,.1),al,('-z',),turn=Tn); B((-.13,0,0),(0,H,.035),1); B((W,0,0),(W+.13,H,.035),1); B((-.2,H,0),(W+.2,H+.17,.05),0)
        else:
            tint=(1,.97,.9) if kind=='marble' else (.95,.88,.76); mat='marble' if kind=='marble' else 'stucco'; frame(mat,o,u,n,W,H,ARCH,tint); pp=[V(o,V(K(u,-.2),(0,H+.2,0))),V(o,V(K(u,W+.2),(0,H+.2,0)))]; dv=N(S(pp[1],pp[0]))
            if D((dv[2],0,-dv[0]),n)<0: pp=pp[::-1]
            sweep(mat,pp,CAPP,tint=tint,ends=True)
def window(op,Tn,W,s,H,deep):
    """No glass: a timber frame, an iron-hard oak grille and two shutters folded back on the wall."""
    B=lambda lo,hi,al,t=OAK,m='wood_beam',b=.006:box(m,lo,hi,b,vary(t,.1),al,(),turn=Tn); B((-.09,s-.09,0),(W+.09,s,.07),0); B((-.09,H,0),(W+.09,H+.1,.05),0); B((-.09,s,0),(0,H,.04),1); B((W,s,0),(W+.09,H,.04),1); zc=-deep*.55
    m=max(2,round(W/.17)); 
    for i in range(1,m): B((W*i/m-.014,s,zc-.014),(W*i/m+.014,H,zc+.014),1,DARK)
    r=max(1,round((H-s)/.4))
    for i in range(1,r): y=s+(H-s)*i/r; B((0,y-.016,zc-.022),(W,y+.016,zc+.022),0,DARK)
    if (op.get('shut') is not None): return
    lw=min(W/2,.75)
    for side in (-1,1):
        a=-.1-lw if side<0 else W+.1; B((a,s-.03,.012),(a+lw,H+.03,.034),1,WALNUT,'wood_boards',.004)
        for y in (s+.12,H-.18): B((a+.03,y,.034),(a+lw-.03,y+.075,.052),0,WALNUT,'wood_fine',.005)

# ---------------------------------------------------------------- mouldings, floors, ceilings, columns
CORN=[(0,0),(.03,0),(.03,.03),(.045,.045),(.05,.07),(.075,.082),(.115,.105),(.145,.125),(.145,.17),(.155,.18),(.165,.205),(.185,.225),(.19,.25),(.19,.262),(0,.27)]
CORN2=[(0,0),(.022,.0),(.022,.025),(.04,.04),(.075,.06),(.085,.085),(.085,.12),(.0,.125)]
CROWN=[(0,0),(.025,0),(.025,.05),(.04,.06),(.04,.17),(.11,.17),(.12,.19),(.16,.215),(.2,.235),(.2,.29),(.215,.3),(.24,.33),(.255,.37),(.255,.42)]
def cornice(room,y,prof=CORN2,tint=CREAM,mat='stucco'): x0,z0,x1,z1=edges(room); sweep(mat,ring_in(x0,z0,x1,z1,y),prof,True,tint)
def dentils(rect,y,out,size,step,tint,mat='stucco',depth=.06):
    a0,b0,a1,b1=rect
    for ax,lo,hi,f,sg in (('x',a0,a1,b0,1),('x',a0,a1,b1,-1),('z',b0,b1,a0,1),('z',b0,b1,a1,-1)):
        m=int((hi-lo-2*out)/step); off=(hi-lo-m*step)/2
        for i in range(m+1):
            c=lo+off+i*step; q0,q1=sorted((f+sg*out,f+sg*(out+depth)))
            if ax=='x': box(mat,(c-size/2,y,q0),(c+size/2,y+size*1.25,q1),.004,tint,0,('+y','-z' if sg>0 else '+z'),dens=.35)
            else: box(mat,(q0,y,c-size/2),(q1,y+size*1.25,c+size/2),.004,tint,2,('+y','-x' if sg>0 else '+x'),dens=.35)
def beams(rect,y,along='x',step=.6,w=.14,h=.2,tint=DARK,mat='wood_beam',rough=.012):
    """Ceiling beams: undersides at y, tops at y+h. rect x0,z0,x1,z1; along = the way they run."""
    x0,z0,x1,z1=rect; L=(z1-z0) if along=='x' else (x1-x0); m=max(1,round(L/step))
    for i in range(m):
        c=(z0 if along=='x' else x0)+L*(i+.5)/m
        if along=='x': box(mat,(x0,y,c-w/2),(x1,y+h,c+w/2),rough,vary(tint,.16),0,('+y',))
        else: box(mat,(c-w/2,y,z0),(c+w/2,y+h,z1),rough,vary(tint,.16),2,('+y',))
COF=[(0,0),(.012,.012),(.012,.045),(.045,.045),(.055,.055),(.06,.085),(.06,.1),(.1,.1),(.112,.112),(.118,.14),(.118,.19)]
def coffers(rect,nx,nz,top,panel=(BLUE,(.42,.13,.09)),wood=(.45,.33,.25),boss=True):
    a0,b0,a1,b1=rect; bw=.15; cx,cz=(a1-a0)/nx,(b1-b0)/nz; bot=top-.19; t0=tuple(c*.93 for c in wood)
    for i in range(nx+1): x=min(max(a0+i*cx,a0+bw/2),a1-bw/2); box('wood_beam',(x-bw/2,bot-.03,b0),(x+bw/2,top,b1),.01,vary(t0,.14),2,('+y',))
    for i in range(nx):
        c0,c1=a0+i*cx+(bw/2 if i else bw),a0+(i+1)*cx-(bw/2 if i<nx-1 else bw)
        for j in range(nz+1): z=min(max(b0+j*cz,b0+bw/2),b1-bw/2); box('wood_beam',(c0,bot-.012,z-bw/2),(c1,top,z+bw/2),.01,vary(t0,.14),0,('+y',))
        for j in range(nz):
            e0,e1=b0+j*cz+(bw/2 if j else bw),b0+(j+1)*cz-(bw/2 if j<nz-1 else bw); sweep('wood_fine',ring_in(c0,e0,c1,e1,bot),COF,True,vary(wood,.1),dens=.55)
            flat('stucco',(c0+.118,top-.002,e0+.118),E1,E3,c1-c0-.236,e1-e0-.236,(rnd.uniform(0,2),rnd.uniform(0,2)),vary(panel[(i+j)%2],.12),dens=.6)
            if boss: lathe('bronze',[(.0,-.055),(.022,-.05),(.032,-.034),(.04,-.024),(.075,-.04),(.108,-.026),(.12,-.008),(.122,0)],((c0+c1)/2,top,(e0+e1)/2),16,(1.25,1.0,.62),lambda t,i:1+(.16*abs(math.cos(4*t))-.08 if i>=4 else 0),dens=.25)
def vault(rect,y,rise,mat='stucco',tint=CREAM,along='x',ribs=0,seg=28,ribtint=None):
    """A barrel ceiling springing from height y. ribs = how many raised bands run along it."""
    x0,z0,x1,z1=rect; W=(z1-z0) if along=='x' else (x1-x0); L=(x1-x0) if along=='x' else (z1-z0); su,sv=SCALE[mat]; R=(rise*rise+W*W/4)/(2*rise); a=math.asin(min(1,W/2/R)); per=2*a*R; ch=k.chart(Z,L,per)
    P=lambda l,t,r=0:(lambda s,h:((x0+l,h,z0+W/2+s) if along=='x' else (x0+W/2+s,h,z0+l)))((R-r)*math.sin(t),y+rise-R+(R-r)*math.cos(t))
    for i in range(seg):
        t0,t1=-a+2*a*i/seg,-a+2*a*(i+1)/seg; tm=(t0+t1)/2; nn=S(P(0,tm,.1),P(0,tm)); q=[(0,t0),(L,t0),(L,t1),(0,t1)]; k.poly(Z,mat,[P(l,t) for l,t in q],[(l/su,(t+a)*R/sv) for l,t in q],[(ch,l,(t+a)*R) for l,t in q],tint,nn,True,True)
    for e,l in ((-1,0),(1,L)): # end walls above the springing
        pts=[P(l,-a+2*a*i/seg) for i in range(seg+1)]; c2=k.chart(Z,W,rise); f=lambda p:((p[2]-z0) if along=='x' else (p[0]-x0)); k.poly(Z,mat,pts,[(f(p)/su,p[1]/sv) for p in pts],[(c2,f(p),p[1]-y) for p in pts],tint,((-e,0,0) if along=='x' else (0,0,-e)))
    for i in range(ribs):
        tm=-a+2*a*(i+.5)/ribs; hw=.028/R; c3=k.chart(Z,L,.12,.6); S_=[(tm-hw,0),(tm-hw*.7,.022),(tm+hw*.7,.022),(tm+hw,0)]
        for (ta,ra),(tb,rb) in zip(S_,S_[1:]): q=[P(0,ta,ra),P(L,ta,ra),P(L,tb,rb),P(0,tb,rb)]; k.poly(Z,mat,q,[(0,0),(L/su,0),(L/su,.03),(0,.03)],[(c3,0,.02),(c3,L,.02),(c3,L,.08),(c3,0,.08)],ribtint or tint,S(P(0,tm,.1),P(0,tm)))
def ringfloor(mat,o,i,y,uvf,tint=(1,1,1)):
    """A flat border between two rectangles with mitred corners. uvf(run, across, length) -> uv."""
    (ox0,oz0,ox1,oz1),(ix0,iz0,ix1,iz1)=o,i
    for a,b,c,e in (((ox0,oz0),(ox1,oz0),(ix1,iz0),(ix0,iz0)),((ox1,oz0),(ox1,oz1),(ix1,iz1),(ix1,iz0)),((ox1,oz1),(ox0,oz1),(ix0,iz1),(ix1,iz1)),((ox0,oz1),(ox0,oz0),(ix0,iz0),(ix0,iz1))):
        ln=math.dist(a,b); dr=((b[0]-a[0])/ln,(b[1]-a[1])/ln); nr=(-dr[1],dr[0]); f=lambda p:((p[0]-a[0])*dr[0]+(p[1]-a[1])*dr[1],(p[0]-a[0])*nr[0]+(p[1]-a[1])*nr[1]); ch=k.chart(Z,ln,abs(f(c)[1])); q=[a,b,c,e]
        k.poly(Z,mat,[(p[0],y,p[1]) for p in q],[uvf(*f(p),ln) for p in q],[(ch,f(p)[0],f(p)[1]) for p in q],tint,E2)
mw=lambda r,a,ln:(r/1.45,a/1.45); key=lambda r,a,ln:(r/ln*round(ln/.375)*.25,1-a/.75); thin=lambda r,a,ln:(r/1.5,1-(a+.03)/.75); wave=lambda r,a,ln:(r/ln*round(ln/1.2),1-a/.3)
def pave(mat,r,y=0,tint=(1,1,1),**o): flat(mat,(r[0],y,r[3]),E1,(0,0,-1),r[2]-r[0],r[3]-r[1],(r[0],-r[3]),tint,**o)
def bed(mat,room,tint=(1,1,1)): pave(mat,grow(edges(room),.1),-.004,tint,dens=.3)   # just below a hand-laid floor, so no crack shows daylight
def carpet_floor(room,field,rim=.4,border=.75,tint=(1,1,1),edge='mosaic_border',f=key):
    """White edge, patterned border, then a field. Returns the field's rectangle."""
    O=edges(room); ringfloor('mosaic_white',O,grow(O,-rim),0,mw); ringfloor(edge,grow(O,-rim),grow(O,-rim-border),0,f); q=grow(O,-rim-border); bed('mosaic_white',room)
    if field: pave(field,q,0,tint)
    return q
def chips(rect,count,hole=None,size=(.006,.013)):
    """Pieces of coloured marble let into a floor."""
    STN=[(.56,.3,.22),(.76,.6,.38),(.42,.48,.42),(.26,.25,.25),(.42,.31,.33),(.72,.66,.56),(.48,.5,.52)]; placed=[]; tries=0
    while len(placed)<count and tries<count*40:
        tries+=1; cx,cz,r=rnd.uniform(rect[0]+.1,rect[2]-.1),rnd.uniform(rect[1]+.1,rect[3]-.1),rnd.uniform(*size)
        if (hole and hole[0]-r<cx<hole[2]+r and hole[1]-r<cz<hole[3]+r) or any(math.hypot(cx-a,cz-b)<r+c+.12 for a,b,c in placed): continue
        placed.append((cx,cz,r)); m=4; t0=rnd.uniform(-.2,.2); pts=[(cx+r*rnd.uniform(.88,1.1)*math.cos(t0+i/m*6.283),cz+r*rnd.uniform(.88,1.1)*math.sin(t0+i/m*6.283)) for i in range(m)]; ch=k.chart(Z,2.4*r,2.4*r)
        k.poly(Z,'marble',[(a,.003,b) for a,b in pts],[(a/.8+cx,b/.8) for a,b in pts],[(ch,a-cx+1.2*r,b-cz+1.2*r) for a,b in pts],vary(rnd.choice(STN),.12),E2)
def column(x,z,H,r=.243,foot=(.5,.14,.1),shaft=CREAM,FL=20,plinth=True):
    """Fluted stucco column with a smooth painted foot, as in the inner garden. H = where it meets the beam."""
    s=r/.243; q=lambda P:[(a*s,b) for a,b in P]
    with here(x,z):
        if plinth: box('marble',(-.325*s,0,-.325*s),(.325*s,.12,.325*s),.014,(.86,.83,.76),0,('-y',))
        BASE=[(.3,.12)]+[(.285+.035*math.cos(a),.155+.035*math.sin(a)) for a in [math.pi*(-.5+i/8) for i in range(9)]]+[(.272,.192),(.272,.2),(.262,.212),(.258,.225),(.262,.24),(.272,.25),(.272,.257)]+[(.258+.026*math.cos(a),.283+.026*math.sin(a)) for a in [math.pi*(-.5+i/8) for i in range(9)]]+[(.25,.31),(.25,.318),(.243,.33)]
        lathe('stucco',q(BASE),(0,0,0),32,shaft); d=H-4.17; ys=[.33,.8,1.3,1.42,1.44,1.47,2.0,2.6,3.2+d,3.72+d,3.76+d,3.78+d]; R=lambda y:.243-.04*(max(0,y-.33)/(3.45+d))**1.5
        lathe('stucco',q([(R(y),y) for y in ys]),(0,0,0),FL*4,shaft,lambda t,i:(1-.085*(math.sin(math.pi*((t*FL/6.28318)%1)))**.75) if 5<=i<=9 else 1,tints=[foot]*3+[shaft]*20)
        CAP=[(.2,3.78),(.212,3.785),(.215,3.795),(.212,3.805),(.203,3.81),(.203,3.9),(.21,3.905),(.21,3.915),(.216,3.92),(.216,3.93),(.222,3.935),(.25,3.965),(.272,3.995),(.28,4.02),(.276,4.04)]
        lathe('stucco',q([(a,b+d) for a,b in CAP]),(0,0,0),32,shaft); box('stucco',(-.3*s,4.04+d,-.3*s),(.3*s,H,.3*s),.014,shaft,0,('+y',))
SIMA=[(-.03,-.09),(.0,-.09),(.02,-.07),(.045,-.02),(.05,.03),(.065,.05),(.065,.075),(.04,.08),(-.03,.04)]
def eaves(rect,y,slope,tint=(1,1,1),palmettes=True):
    """Two rows of real roof tiles round an open court, seen from below: covers, pans and a leaf-shaped end on each row."""
    a0,b0,a1,b1=rect; sweep('terracotta',ring_in(a0,b0,a1,b1,y),SIMA,True,tint); st=.31; L=.62
    for ax,lo,hi,f,sg in (('x',a0,a1,b0,-1),('x',a0,a1,b1,1),('z',b0,b1,a0,-1),('z',b0,b1,a1,1)):
        m=round((hi-lo)/st); s=(hi-lo)/m
        for i in range(m+1):
            c=lo+i*s
            for row in range(2):
                t=vary(tint,.17); base=y+.07
                def T(p,c=c,row=row): al=p[1]+row*(L-.07); yy=base+al*slope+p[2]+row*.012; o=f+sg*(al-.05); return (c+p[0],yy,o) if ax=='x' else (o,yy,c+p[0])
                R0,R1=.088,.074; n=6; ch=k.chart(Z,.3,L,.5)
                for j in range(n):
                    g0,g1=math.pi*j/n,math.pi*(j+1)/n; q=[(R0*math.cos(g0),0,R0*math.sin(g0)),(R0*math.cos(g1),0,R0*math.sin(g1)),(R1*math.cos(g1),L,R1*math.sin(g1)),(R1*math.cos(g0),L,R1*math.sin(g0))]; nn=S(T((math.cos((g0+g1)/2),0,math.sin((g0+g1)/2))),T((0,0,0)))
                    k.poly(Z,'terracotta',[T(p) for p in q],[(i*.37+j*.04,row*.4),(i*.37+(j+1)*.04,row*.4),(i*.37+(j+1)*.04,row*.4+1),(i*.37+j*.04,row*.4+1)],[(ch,.3*j/n,0),(ch,.3*(j+1)/n,0),(ch,.3*(j+1)/n,L),(ch,.3*j/n,L)],t,nn)
                if row==0:
                    pal=[(-.085,-.02)]+[((.105*(1+.16*abs(math.cos(3.5*(h-math.pi/2)))) if 0<g<20 else .09)*.92*math.cos(h),.03+(.105*(1+.16*abs(math.cos(3.5*(h-math.pi/2)))) if 0<g<20 else .09)*1.25*math.sin(h)) for g in range(21) for h in (math.pi*(1-g/20),)]+[(.085,-.02)]; u=E1 if ax=='x' else E3; nout=(0,0,-sg) if ax=='x' else (-sg,0,0); oo=T((0,-.03,0)); uu=u if D(X(u,E2),nout)>0 else K(u,-1)
                    if palmettes: slab('terracotta',pal,oo,uu,E2,.028,t,.006,dens=.35)
            if i<m:
                for row in range(2):
                    q=[(c+.03,row*(L-.07)-.06),(c+s-.03,row*(L-.07)-.06),(c+s-.03,row*(L-.07)+L),(c+.03,row*(L-.07)+L)]; ch=k.chart(Z,s,L,.5); pt=[((a,y+.055+b*slope+row*.012,f+sg*b) if ax=='x' else (f+sg*b,y+.055+b*slope+row*.012,a)) for a,b in q]; k.poly(Z,'terracotta',pt,[(a/.6,b/.6) for a,b in q],[(ch,0,0),(ch,s-.06,0),(ch,s-.06,L),(ch,0,L)],vary(tint,.14),E2)

# ---------------------------------------------------------------- lamps
def put_(x,y,z): return [round(v,4) for v in (k.M((x,y,z)) if k.M else (x,y,z))]
def water(rim,y,deep=.2,drop=None):
    """Standing water, drawn by the page: rim = its edge as (x,z) points, deep = 0 clear and shallow, 1 dark; drop = (x,z,force) where something falls in. Model the basin under it."""
    R=[put_(a,y,b) for a,b in rim]; LIVE['waters'].append(dict(rim=[[q[0],q[2]] for q in R],y=R[0][1],deep=deep,**(dict(drop=[*(lambda q:(q[0],q[2]))(put_(drop[0],y,drop[1])),drop[2]]) if drop else {})))
def disc(r,cx=0,cz=0,n=36): return [(cx+r*math.cos(i/n*6.283185),cz+r*math.sin(i/n*6.283185)) for i in range(n)]
def stream(x,y,z,vx,vz,low,r=.006):
    """A thread of water that leaves a spout at x,y,z with this speed and falls to the height low, drawn by the page. Gives the place where it lands."""
    a=put_(x,y,z); b=put_(x+vx,y,z+vz); LIVE['streams'].append([*a,round(b[0]-a[0],4),round(b[2]-a[2],4),round(put_(x,low,z)[1],4),r]); t=math.sqrt((y-low)/4.9); return x+vx*t,z+vz*t
def fire(x,y,z,w,h,rx,rz,always=1,at=.45,hours=None):
    """An open fire, drawn by the page: its flames w wide and h tall over coals of half sizes rx,rz. It lights the room all day; one out of doors with hours=(from,to) burns only then and lights nothing."""
    LIVE['fires'].append([*put_(x,y,z),w,h,rx,rz,*(hours or ())])
    if not hours: LAMPS.append([*put_(x,y+h*at,z),round(float(always),2),1])
def flame(x,y,z,always=False): p=k.M((x,y,z)) if k.M else (x,y,z); LAMPS.append([round(v,4) for v in p]+[round(float(always),2)]) # always = burns all day, for rooms with hardly a window
def oillamp(x=0,y=0,z=0,rot=0,tint=(1,.95,.88),always=False):
    """An open clay lamp; its nozzle points along the piece's own +x."""
    with here(x,z,rot,y): lathe('terracotta',[(.0,.0),(.034,.0),(.05,.013),(.052,.028),(.04,.042),(.03,.04),(.012,.033),(.0,.03)],(0,0,0),16,tint,lambda t,i:1+.62*max(0,math.cos(t))**14,dens=.8); flame(.08,.036,0,always)
def lampstand(x,z):
    """The tall bronze stand of the atrium; matches a cylinder block 1.5 m tall."""
    with here(x,z):
        lathe('bronze',[(.028,.13),(.03,.17),(.018,.19),(.013,.24),(.011,.7),(.012,1.18),(.02,1.2),(.014,1.225),(.026,1.25),(.03,1.27),(.02,1.29),(.035,1.32),(.09,1.345),(.125,1.355),(.13,1.365),(.12,1.372),(.0,1.366)],(0,0,0),16,(1,1,1),dens=.8)
        for j in range(3):
            a=j*2.0944+.5; c,s=math.cos(a),math.sin(a); path=[(.02,.15,.014),(.06,.155,.013),(.1,.12,.012),(.125,.07,.011),(.135,.03,.013),(.15,.014,.018),(.17,.012,.015)]; Q=lambda r,y,t,i:(c*r-s*t*[-1,1,1,-1][i],y+t*[-1,-1,1,1][i]*.8,s*r+c*t*[-1,1,1,-1][i])
            for (r0,y0,t0),(r1,y1,t1) in zip(path,path[1:]):
                ch=k.chart(Z,.1,.06,.4)
                for i in range(4): i2=(i+1)%4; pts=[Q(r0,y0,t0,i),Q(r0,y0,t0,i2),Q(r1,y1,t1,i2),Q(r1,y1,t1,i)]; m=K(V(V(pts[0],pts[1]),V(pts[2],pts[3])),.25); k.poly(Z,'bronze',pts,[(0,0),(.05,0),(.05,.1),(0,.1)],[(ch,.025*i,0),(ch,.025*i+.025,0),(ch,.025*i+.025,.05),(ch,.025*i,.05)],(1,1,1),S(m,(c*(r0+r1)/2,(y0+y1)/2,s*(r0+r1)/2)))
        oillamp(0,1.372,0)
def bracket(x,y,z,face,always=True):
    """A clay lamp on a small wooden shelf fixed to a wall. face = the way the wall faces: '+x','-x','+z','-z'."""
    with here(x,z,{'+z':0,'+x':math.pi/2,'-z':math.pi,'-x':-math.pi/2}[face],y): box('wood_fine',(-.11,-.03,0),(.11,0,.17),.005,WALNUT,0); slab('wood_fine',[(0,-.03),(.14,-.03),(.03,-.16),(0,-.17)],(.0125,0,0),(0,0,1),E2,.025,WALNUT,.004); oillamp(0,0,.09,-math.pi/2,always=always)
def rope(p,q,r=.006,sag=0.,mat='sacking',tint=(.75,.65,.5),seg=8,sides=5):
    """A cord between two points, hanging by sag metres in the middle."""
    P=[V(V(p,K(S(q,p),i/seg)),(0,-sag*4*(i/seg)*(1-i/seg),0)) for i in range(seg+1)]; ch=k.chart(Z,math.dist(p,q),r*6,.3)
    for i in range(seg):
        d=N(S(P[i+1],P[i])); a=N(X(d,(0,1,0) if abs(d[1])<.9 else (1,0,0))); b=X(d,a)
        for j in range(sides):
            f=lambda e,g:V(P[i+e],V(K(a,r*math.cos(g/sides*6.283)),K(b,r*math.sin(g/sides*6.283)))); nn=V(K(a,math.cos((j+.5)/sides*6.283)),K(b,math.sin((j+.5)/sides*6.283))); k.poly(Z,mat,[f(0,j),f(1,j),f(1,j+1),f(0,j+1)],[(j*.02,i*.2),(j*.02,i*.2+.2),(j*.02+.02,i*.2+.2),(j*.02+.02,i*.2)],[(ch,0,0),(ch,.02,0),(ch,.02,.01),(ch,0,.01)],tint,nn,True,True)
def hanging_lamp(x,y,z,top,always=False): rope((x,y+.1,z),(x,top,z),.005); [rope((x+.05*math.cos(a),y+.03,z+.05*math.sin(a)),(x,y+.12,z),.003,seg=2) for a in (0,2.1,4.2)]; oillamp(x,y,z,.7,always=always)

# ---------------------------------------------------------------- furniture, drawn round the pen: width along x, front towards +z unless said
def table(w,h,d,tint=(.55,.38,.27)):
    """Fine table on turned legs."""
    box('wood_fine',(-w/2,h-.045,-d/2),(w/2,h,d/2),.01,tint,0); box('wood_fine',(-w/2+.07,h-.14,-d/2+.06),(w/2-.07,h-.045,d/2-.06),.006,tuple(c*.9 for c in tint),0)
    for a in (-1,1):
        for b in (-1,1): lathe('wood_fine',[(.03,0),(.042,.02),(.042,.06),(.026,.08),(.024,.11),(.04,.15),(.046,.24),(.036,.38),(.026,.46),(.024,.49),(.038,.51),(.038,.54),(.028,.56),(.034,.6),(.034,h-.14)],(a*(w/2-.11),0,b*(d/2-.1)),14,tint,dens=.8)
        box('wood_fine',(a*(w/2-.11)-.02,.17,-d/2+.12),(a*(w/2-.11)+.02,.21,d/2-.12),.006,tint,2)
    box('wood_fine',(-w/2+.11,.175,-.025),(w/2-.11,.205,.025),.006,tint,0)
def trestle(w,h,d,tint=OAK,planks=3):
    """Heavy work table: thick scrubbed planks on splayed board ends with a pegged stretcher."""
    for i in range(planks): a=-d/2+d*i/planks; box('wood_boards',(-w/2+rnd.uniform(0,.02),h-.06,a+.002),(w/2-rnd.uniform(0,.02),h,a+d/planks-.002),.007,vary(tint,.12),0)
    for s in (-1,1): x=s*(w/2-.28); slab('wood_boards',[(-d/2+.06,0),(-d/2+.2,0),(-.1,.16),(.1,.16),(d/2-.2,0),(d/2-.06,0),(d/2-.13,h-.06),(-d/2+.13,h-.06)],(x-.03,0,0),(0,0,-1),E2,.06,vary(tint,.1),.006)
    box('wood_beam',(-w/2+.16,.26,-.035),(w/2-.16,.36,.035),.008,vary(tint,.1),0)
def bench(w,h=.45,d=.36,tint=OAK):
    box('wood_boards',(-w/2,h-.05,-d/2),(w/2,h,d/2),.008,vary(tint,.1),0)
    for s in (-1,1): x=s*(w/2-.22); slab('wood_boards',[(-d/2+.02,0),(-.06,0),(0,.1),(.06,0),(d/2-.02,0),(d/2-.05,h-.05),(-d/2+.05,h-.05)],(x-.02,0,0),(0,0,-1),E2,.04,vary(tint,.1),.005)
def shelf(w,h,d,levels,tint=OAK,back=True,mat='wood_boards'):
    """Open shelving standing on the floor; back edge at -d/2. Returns the height of each board's top."""
    Y=[h*(i+.0)/(levels) +.1*(1-i/levels) for i in range(levels)]+[h]
    for s in (-1,1): box(mat,(s*(w/2-.02)-.02,0,-d/2),(s*(w/2-.02)+.02,h,d/2),.005,vary(tint,.1),1)
    m=round(w/1.6)
    for i in range(1,m): x=-w/2+w*i/m; box(mat,(x-.018,0,-d/2),(x+.018,h,d/2-.02),.005,vary(tint,.1),1)
    for y in Y: box(mat,(-w/2+.02,y-.03,-d/2),(w/2-.02,y,d/2),.005,vary(tint,.12),0)
    if back: box(mat,(-w/2+.02,.05,-d/2-.0),(w/2-.02,h,-d/2+.015),.002,tuple(c*.75 for c in tint),0)
    return Y
def cupboard(w,h,d,tint=WALNUT,knobs=(1,1,1)):
    """Panelled two-door press; doors face +z."""
    F=d/2; box('wood_fine',(-w/2,.1,-d/2),(w/2,h-.08,F-.02),.006,tint,1); box('wood_fine',(-w/2-.04,h-.08,-d/2),(w/2+.04,h-.03,F+.03),.018,tint,0); box('wood_fine',(-w/2-.06,h-.03,-d/2),(w/2+.06,h,F+.05),.008,tint,0); box('wood_fine',(-w/2-.02,0,-d/2),(w/2+.02,.1,F),.012,tuple(c*.9 for c in tint),0)
    for s in (-1,1):
        a,b=(-w/2+.03,-.004) if s<0 else (.004,w/2-.03); y0,y1=.13,h-.11
        for lo,hi,al in (((a,y0),(a+.085,y1),1),((b-.085,y0),(b,y1),1),((a+.085,y0),(b-.085,y0+.1),0),((a+.085,y1-.1),(b-.085,y1),0),((a+.085,(y0+y1)/2-.05),(b-.085,(y0+y1)/2+.05),0)): box('wood_fine',(*lo,F-.03),(*hi,F+.005),.005,vary(tint,.08),al,('-z',))
        for y2,y3 in ((y0+.12,(y0+y1)/2-.07),((y0+y1)/2+.07,y1-.12)): box('wood_fine',(a+.105,y2,F-.03),(b-.105,y3,F-.004),.018,vary(tint,.08),1,('-z',))
        c=b-.04 if s<0 else a+.04; lathe('bronze',[(0,.02),(.012,.018),(.016,.008),(.012,.004),(.024,.002),(.025,0)],(0,0,0),14,knobs,axis=lambda p,c=c:(c+p[0],min(1.0,h*.55)+p[2],F+.005+p[1]),dens=.3)
def chest(w,h,d,tint=WALNUT):
    """Storage chest with a board lid, front towards +z."""
    box('wood_fine',(-w/2,.05,-d/2),(w/2,h-.05,d/2),.008,tint,0); box('wood_fine',(-w/2-.02,h-.05,-d/2-.02),(w/2+.02,h,d/2+.02),.014,tuple(c*.92 for c in tint),0)
    for a in (-1,1):
        for b in (-1,1): box('wood_fine',(a*(w/2-.03)-.035,0,b*(d/2-.025)-.03),(a*(w/2-.03)+.035,h-.05,b*(d/2-.025)+.03),.006,vary(tint,.08),1)
    for x in (-w*.28,w*.28): box('bronze',(x-.02,h*.45,d/2-.002),(x+.02,h-.045,d/2+.008),.003,(.7,.7,.7),1,('-z',))
    box('bronze',(-.05,h*.52,d/2-.002),(.05,h*.74,d/2+.01),.004,(1,.95,.85),1,('-z',))
def cloth_top(w,d,y,over=.22,mat='wool',tint=(.6,.2,.15),fold=.012,n=(22,14),puff=0.):
    """A blanket laid over a bed or table and hanging down its sides."""
    W,L=w+2*over,d+2*over; ch=k.chart(Z,W,L); P={}
    for i in range(n[0]+1):
        for j in range(n[1]+1):
            a,b=-W/2+W*i/n[0],-L/2+L*j/n[1]; ox,oz=max(0,abs(a)-w/2),max(0,abs(b)-d/2); e=min(1,(w/2-min(w/2,abs(a)))*6)*min(1,(d/2-min(d/2,abs(b)))*6); wob=fold*(math.sin(a*17+b*5)+math.sin(b*21-a*4)); hx=(w/2+.012+wob*(ox>0)*1.4) if ox>0 else abs(a); hz=(d/2+.012+wob*(oz>0)*1.4) if oz>0 else abs(b)
            P[i,j]=(math.copysign(hx,a),y+.008+wob*.35*(ox+oz==0)+puff*e-max(ox,oz)*.97-(min(ox,oz)*.25),math.copysign(hz,b))
    for i in range(n[0]):
        for j in range(n[1]):
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; c=K(V(V(P[q[0]],P[q[1]]),V(P[q[2]],P[q[3]])),.25); nn=N((c[0]*(abs(c[0])>w/2),.4 if abs(c[0])<w/2 and abs(c[2])<d/2 else .02,c[2]*(abs(c[2])>d/2))); su,sv=SCALE.get(mat,(1,1)); k.poly(Z,mat,[P[a] for a in q],[(W*a/n[0]/su,L*b/n[1]/sv) for a,b in q],[(ch,W*a/n[0],L*b/n[1]) for a,b in q],tint,nn,True,True)
def pillow(w,h,d,y=0,mat='linen',tint=(1,.97,.9),n=10):
    """A stuffed cushion lying flat, w along x, d along z."""
    ch=k.chart(Z,w*2,d); su,sv=SCALE.get(mat,(1,1))
    f=lambda u,v:max(0,(1-abs(u)**3.2))**.5*max(0,(1-abs(v)**3.2))**.5
    for s in (1,-1):
        P=lambda i,j:(lambda u,v:(u*w/2*(1-.06*v*v),y+h/2+s*h/2*f(u,v)*(1+.05*math.sin(u*9+v*7)),v*d/2*(1-.06*u*u)))(-1+2*i/n,-1+2*j/n)
        for i in range(n):
            for j in range(n): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; k.poly(Z,mat,[P(*a) for a in q],[(a/n*w/su,b/n*d/sv) for a,b in q],[(ch,(a/n+(s<0))*w,b/n*d) for a,b in q],tint,(0,s,0),True,True)
def pallet(w,h,d,blanket=(.45,.4,.36),head=1):
    """A worker's bed: a low plank frame, a straw-filled sacking mattress, one blanket, a rolled pillow. Long side along z; head at -z or +z."""
    with here(rot=0):
        t=h-.14
        for a in (-1,1): box('wood_boards',(a*(w/2-.035)-.03,.08,-d/2),(a*(w/2-.035)+.03,t+.02,d/2),.006,vary(OAK,.1),2)
        for b in (-1,1): box('wood_boards',(-w/2+.01,.06,b*(d/2-.03)-.03),(w/2-.01,t+.05,b*(d/2-.03)+.03),.006,vary(OAK,.1),0)
        for a in (-1,1):
            for b in (-1,1): box('wood_boards',(a*(w/2-.05)-.035,0,b*(d/2-.06)-.035),(a*(w/2-.05)+.035,t+.07,b*(d/2-.06)+.035),.008,vary(OAK,.1),1)
        box('sacking',(-w/2+.05,t-.04,-d/2+.06),(w/2-.05,h,d/2-.06),.05,(.95,.9,.8),0)
        with here(0,-head*d*.12): cloth_top(w-.12,d*.7,h,.13,'wool',blanket,.014,(14,18))
        with here(0,head*(d/2-.2)): pillow(w*.62,.12,.26,h-.01,'sacking',(1,.95,.85))
def folded(w,d,n,y=0,tints=((1,.97,.9),(.62,.22,.16),(.35,.45,.42),(.9,.75,.45)),mats=('linen','wool'),h=.05):
    """A pile of folded cloth."""
    for i in range(n):
        t=rnd.choice(tints); m=rnd.choice(mats); a,b=w*rnd.uniform(.88,1),d*rnd.uniform(.88,1); hh=h*rnd.uniform(.75,1.2); box(m,(-a/2,y,-b/2),(a/2,y+hh*.48,b/2),hh*.22,vary(t,.06),0,dens=.6); box(m,(-a/2,y+hh*.5,-b/2),(a/2-.006,y+hh,b/2-.004),hh*.23,vary(t,.06),0,dens=.6); y+=hh
    return y
POTS={'bowl':[(.0,.004),(.035,0),(.036,.01),(.03,.016),(.07,.04),(.092,.07),(.096,.078),(.09,.078),(.066,.046),(.0,.022)],'dish':[(.0,.003),(.05,0),(.052,.008),(.11,.022),(.13,.036),(.134,.042),(.126,.041),(.1,.026),(0,.012)],'jug':[(0,.003),(.045,0),(.05,.008),(.08,.06),(.09,.11),(.078,.16),(.045,.195),(.036,.22),(.04,.245),(.052,.262),(.046,.262),(.032,.24),(0,.2)],
 'pot':[(0,.004),(.05,.01),(.1,.05),(.125,.1),(.12,.15),(.095,.18),(.09,.19),(.11,.205),(.112,.212),(.1,.212),(.08,.19),(0,.12)],'jar':[(0,.004),(.06,0),(.075,.02),(.13,.12),(.15,.22),(.14,.31),(.1,.38),(.085,.4),(.1,.42),(.105,.435),(.095,.435),(.075,.41),(0,.3)],'cup':[(0,.003),(.024,0),(.026,.006),(.014,.014),(.03,.03),(.042,.055),(.044,.07),(.04,.07),(.026,.034),(0,.024)],'flask':[(0,.002),(.02,0),(.03,.012),(.034,.035),(.022,.06),(.01,.075),(.009,.1),(.017,.112),(.014,.112),(.006,.1),(0,.09)]}
def pot(kind,x=0,y=0,z=0,s=1.,tint=(1,.95,.88),mat='terracotta',seg=16): lathe(mat,[(a*s,b*s) for a,b in POTS[kind]],(x,y,z),seg,vary(tint,.12),dens=.6)
def amphora(x=0,y=0,z=0,h=.95,lean=0.,turn=0.,tint=(1.05,.95,.85)):
    """Italian wine amphora: tall neck, long straight handles, spike foot. Leans by `lean` radians towards its own +x after turning."""
    with here(x,z,turn,y):
        c,s=math.cos(lean),math.sin(lean); A=lambda p:(p[0]*c+p[1]*s,p[1]*c-p[0]*s,p[2]); q=h/1.0; t=vary(tint,.1); lathe('terracotta',[(a*q,b*q) for a,b in [(0,0),(.022,.004),(.026,.05),(.03,.1),(.07,.18),(.12,.3),(.145,.45),(.147,.56),(.13,.63),(.075,.69),(.052,.72),(.046,.8),(.048,.9),(.062,.93),(.066,.99),(.056,1.0),(.044,.98),(0,.95)]],(0,0,0),20,t,axis=A,dens=.7)
        for sg in (-1,1):
            P=[(.05,.9),(.088,.905),(.1,.87),(.1,.74),(.098,.66)]; ch=k.chart(Z,.4,.06,.4)
            for i in range(4):
                (r0,y0),(r1,y1)=P[i],P[i+1]; dn=N((-(y1-y0),r1-r0,0)); hw=.016*q
                for off,(u,v) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):
                    f=lambda r,yy,a,b:A(((sg*(r*q+dn[0]*a*.011*q)),yy*q+dn[1]*a*.011*q,b*hw)); a0,b0,a1,b1=((1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1),(-1,-1,1,-1))[off]; nn=S(A((sg*dn[0]*u,dn[1]*u,v)),A((0,0,0))); k.poly(Z,'terracotta',[f(r0,y0,a0,b0),f(r1,y1,a0,b0),f(r1,y1,a1,b1),f(r0,y0,a1,b1)],[(0,i*.1),(0,i*.1+.1),(.05,i*.1+.1),(.05,i*.1)],[(ch,i*.1,off*.015),(ch,i*.1+.1,off*.015),(ch,i*.1+.1,off*.015+.015),(ch,i*.1,off*.015+.015)],t,nn,True,True)
def dolium(r,rise,lid=True,tint=(1,.92,.82)):
    """The shoulder and mouth of a great wine jar sunk in the ground."""
    lathe('terracotta',[(r*1.0,-.1),(r*.99,0),(r*.94,rise*.35),(r*.82,rise*.62),(r*.68,rise*.8),(r*.66,rise*.86),(r*.76,rise*.92),(r*.78,rise),(r*.7,rise*1.03),(r*.62,rise*.96),(r*.6,rise*.6),(0,rise*.55)],(0,0,0),32,vary(tint,.1))
    if lid: lathe('terracotta',[(0,rise*1.03+.052),(.045,rise*1.03+.05),(.05,rise*1.03+.02),(r*.4,rise*1.03+.034),(r*.7,rise*1.03+.026),(r*.72,rise*1.03+.01),(r*.7,rise*1.03),(0,rise*1.03)],(rnd.uniform(-.02,.02),0,rnd.uniform(-.02,.02)),28,vary((.92,.85,.78),.1))
def basket(r,h,x=0,y=0,z=0,tint=(.9,.75,.5)): lathe('sacking',[(0,.004),(r*.72,0),(r*.86,h*.3),(r*.97,h*.75),(r,h*.94),(r*1.05,h*.96),(r*1.05,h),(r*.96,h),(r*.92,h*.8),(r*.75,h*.16),(0,h*.12)],(x,y,z),22,vary(tint,.1),lambda t,i:1+.018*math.cos(t*22+i*3.14),dens=.7)
def sack(w,h,x=0,y=0,z=0,tint=(1,.94,.82)): lathe('sacking',[(0,0),(w*.42,.01),(w*.52,h*.12),(w*.54,h*.4),(w*.46,h*.68),(w*.26,h*.82),(w*.1,h*.86),(w*.13,h*.93),(w*.2,h),(w*.1,h*.97),(0,h*.93)],(x,y,z),18,vary(tint,.08),lambda t,i:1+.05*math.sin(t*3+i)+.03*math.sin(t*7+i*2),dens=.7)
def scroll(x,y,z,L=.27,r=.022,rot=0.,tint=(1,.93,.78)):
    with here(x,z,rot,y): lathe('linen',[(0,-L/2),(r*.5,-L/2+.003),(r,-L/2),(r,L/2),(r*.5,L/2-.003),(0,L/2)],(0,0,0),10,vary(tint,.1),axis=lambda p:(p[1],r+p[2],p[0]),dens=.4)
def bundle(x,y,z,L=.34,r=.05,tint=(.5,.55,.3)):
    """Herbs, garlic or onions tied up and hanging head down from y."""
    lathe('straw',[(0,0),(.008,-.005),(.012,-.06),(r*.45,-L*.4),(r,-L*.72),(r*.85,-L*.93),(0,-L)][::-1],(x,y,z),10,vary(tint,.2),lambda t,i:1+.2*math.sin(t*5+i*2),dens=.4); rope((x,y,z),(x,y+.06,z),.004,seg=1)
def curtain(x0,x1,y0,y1,tint=(.46,.12,.09),waves=7.3,tied=.5,depth=.05,mat='linen'):
    """Cloth hanging across the pen from x0 to x1; tied 0-1 gathers it at two fifths of its height."""
    n,m=64,20; W=abs(x1-x0)*2; ch=k.chart(Z,W,y1-y0,.8); P={}; su,sv=SCALE[mat]
    for i in range(n+1):
        s=i/n
        for j in range(m+1): t=j/m; tie=math.exp(-((t-.6)/.13)**2); ph=s*6.283*waves+.5*math.sin(3*t)+.35*math.sin(s*23); am=depth*(1-.45*tie*tied*2)*(1+.35*math.sin(s*31+1))*(.55+.45*min(1,t*5)); P[i,j]=(x0+s*(x1-x0)*(1-tied*tie+.08*t*tied),y1-(y1-y0)*t,am*math.sin(ph)+.012*math.sin(ph*2.3+t*5))
    for i in range(n):
        for j in range(m): q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; k.poly(Z,mat,[P[a] for a in q],[(a/n*W/su,-(y1-y0)*b/m/sv) for a,b in q],[(ch,a/n*W,(y1-y0)*(1-b/m)) for a,b in q],tint)
def rod(p,q,r=.012,mat='bronze',tint=(1,1,1)): rope(p,q,r,0,mat,tint,1,8)
def rug(x0,z0,x1,z1,tint=(.55,.2,.14),edge=(.85,.68,.4),y=.004):
    """A flat-woven floor cloth with a lighter end stripe."""
    ringfloor('wool',(x0,z0,x1,z1),grow((x0,z0,x1,z1),-.09),y,lambda r,a,l:(r/.42,a/.42),edge); pave('wool',grow((x0,z0,x1,z1),-.09),y,tint)
    ringfloor('wool',grow((x0,z0,x1,z1),-.13),grow((x0,z0,x1,z1),-.16),y+.005,lambda r,a,l:(r/.42,a/.42),edge) # closer than this and the two would flicker from across the room
def masonry(lo,hi,mat='limewash',tint=LIME,bev=.03,skip=('-y',)): box(mat,lo,hi,bev,tint,0,skip)

# ---------------------------------------------------------------- pack the light map and save the Blender file
SIZE=1024; PAD=3; LEAST=2.2
def loose(name): g=Pen(); g.rng=random.Random(sum(map(ord,name))); LOOSE[name]=g; return g
def finish():
    import bpy, bmesh, numpy as np
    shell(); idx=list(range(len(k.charts))); keep={}; best=None; lo,hi=2.,80.; C=k.charts
    def attempt(D_):
        items=sorted(((max(3,math.ceil(C[i][2]*D_*C[i][3]))+PAD,max(3,math.ceil(C[i][1]*D_*C[i][3]))+PAD,i) for i in idx),key=lambda q:(-min(q[0],q[1]),-max(q[0],q[1]))); pos={}; rect={}; x=y=row=0
        for h,w,i in items:
            rot=h>w; W,H=(h,w) if rot else (w,h)
            if W>SIZE: return None
            if x+W>SIZE: x=0; y+=row; row=0
            if y+H>SIZE: return None
            pos[i]=(x,y,rot,D_*C[i][3]); rect[i]=(x,y,W,H); x+=W; row=max(row,H)
        return pos,rect
    for _ in range(20):
        m=(lo+hi)/2; p=attempt(m)
        if p: best=(m,p[0]); keep=p[1]; lo=m
        else: hi=m
    if not best: raise SystemExit(f'{Z}: {len(idx)} pieces do not fit in a {SIZE} light map')
    print(f'{Z}: {len(idx)} pieces at {best[0]:.1f} light points per metre'); pos=best[1]; np.save(OUT+'/charts.npy',np.array([keep[i] for i in pos],np.int32))
    def lmuv(c,s,t):
        x,y,rot,D_=pos[c]; _,cw,chh,_=C[c]; s,t=s*max(D_,LEAST/cw)+PAD/2,t*max(D_,LEAST/chh)+PAD/2
        if rot: s,t=t,s
        return ((x+s)/SIZE,(y+t)/SIZE)
    bl=lambda p:(p[0],-p[2],p[1])
    def make(name,g,mat,uv2=True):
        me=bpy.data.meshes.new(name); me.from_pydata([bl(p) for p in g['p']],[],g['f']); u=me.uv_layers.new(name='UVMap'); order=[v for f in g['f'] for v in f]; u.data.foreach_set('uv',np.array([g['uv'][v] for v in order],np.float32).ravel())
        if uv2: q=me.uv_layers.new(name='Light'); q.data.foreach_set('uv',np.array([lmuv(*g['lm'][v]) for v in order],np.float32).ravel())
        c=me.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER'); c.data.foreach_set('color',np.array([(*g['c'][v],1) for v in order],np.float32).ravel()); m=bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(m)
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-6); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(33)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    bpy.ops.wm.read_factory_settings(use_empty=True); tri=0; per={}
    for (at,mat,bake,sm),g in sorted(k.groups.items(),key=lambda q:str(q[0])): make(f'{Z}_{mat}',g,mat); t=sum(len(f)-2 for f in g['f']); tri+=t; per[mat]=per.get(mat,0)+t
    for name,g in LOOSE.items():
        for (at,mat,b_,s_),q in g.groups.items(): make(f'loose_{name}__{mat}',q,mat,False)
    bpy.ops.wm.save_as_mainfile(filepath=OUT+'/room.blend'); json.dump(dict(lamps=LAMPS,loose=list(LOOSE),**{a:b for a,b in LIVE.items() if b}),open(OUT+'/room.json','w')); print(f'{Z}: {tri} triangles, {len(LAMPS)} lamps;',', '.join(f'{m} {t}' for m,t in sorted(per.items(),key=lambda q:-q[1])))
