"""A small modelling kit. Everything is written in world metres (x along the house, y up, z right). Each piece gets
texture coordinates, a colour tint and a place in the light map."""
import math, random
V=lambda a,b:(a[0]+b[0],a[1]+b[1],a[2]+b[2]); S=lambda a,b:(a[0]-b[0],a[1]-b[1],a[2]-b[2]); K=lambda a,k:(a[0]*k,a[1]*k,a[2]*k); D=lambda a,b:a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
X=lambda a,b:(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def N(a): l=math.sqrt(D(a,a)) or 1; return K(a,1/l)
# how many metres one repeat of each surface covers (u, v)
SCALE={'wood_beam':(2,2),'wood_boards':(1.8,1.8),'wood_fine':(1.1,1.1),'marble':(1.6,1.6),'stucco':(1.5,1.5),'terracotta':(.6,.6),'bronze':(.5,.5),'cocciopesto':(2,2),'floor_cubes':(1.2,1.2),'mosaic_white':(1.45,1.45),'gravel':(2,2),'soil':(1.3,1.3),'linen':(.35,.35),'grass':(2,2)}
class Kit:
    def __init__(k): k.groups={}; k.charts=[]; k.rng=random.Random(7)
    def chart(k,atlas,w,h,dens=1.): k.charts.append([atlas,max(w,.02),max(h,.02),dens]); return len(k.charts)-1
    def poly(k,atlas,mat,pts,uvs,lms,tint=(1,1,1),n=None,bake=True,smooth=False):
        """lms: (chart, s, t) per corner, in metres. n: which way it should face."""
        if n is not None:
            a=(0,0,0)
            for i in range(1,len(pts)-1): a=V(a,X(S(pts[i],pts[0]),S(pts[i+1],pts[0])))
            if D(a,n)<0: pts,uvs,lms=pts[::-1],uvs[::-1],lms[::-1]
        g=k.groups.setdefault((atlas,mat,bake,smooth),dict(p=[],uv=[],lm=[],c=[],f=[])); b=len(g['p']); g['p']+=pts; g['uv']+=uvs; g['lm']+=lms; g['c']+=[tint]*len(pts) if not isinstance(tint,list) else tint; g['f'].append(tuple(range(b,b+len(pts))))
    def vary(k,c,a=.06): q=1+k.rng.uniform(-a,a); return tuple(v*q for v in c)
    def flat(k,atlas,mat,o,u,v,w,h,uv0=(0,0),tint=(1,1,1),lm=None,bake=True,dens=1.,rot=False,div=1):
        """A rectangle from corner o along unit u (width w) and unit v (height h), facing u x v."""
        su,sv=SCALE.get(mat,(1,1)); ch=k.chart(atlas,w,h,dens) if lm is None else None; n=X(u,v)
        f=lambda a,b:(((b+uv0[1])/su,(a+uv0[0])/sv) if rot else ((a+uv0[0])/su,(b+uv0[1])/sv)); q=[(0,0),(w,0),(w,h),(0,h)]
        k.poly(atlas,mat,[V(o,V(K(u,a),K(v,b))) for a,b in q],[f(a,b) for a,b in q],[(ch,a,b) if lm is None else lm(a,b) for a,b in q],tint,n,bake)
    def box(k,atlas,mat,lo,hi,bev=.006,tint=(1,1,1),along=0,skip=(),uv0=None,lm=None,dens=1.,turn=None):
        """A box with rounded-off edges. along = the axis the grain follows. skip = faces that can never be seen, such as '-y'. turn = function applied to every point."""
        lo,hi=list(lo),list(hi); size=[hi[i]-lo[i] for i in range(3)]; bev=min(bev,min(size)*.45); uv0=uv0 or (k.rng.uniform(0,3),k.rng.uniform(0,3)); T=turn or (lambda p:p); names='xyz'; su,sv=SCALE.get(mat,(1,1)); ax=((1,0,0),(0,1,0),(0,0,1))
        TN=lambda n:S(T(V(n,(0,0,0))),T((0,0,0)))
        info={}
        for a in range(3):
            for sg in (1,-1):
                if ('+' if sg>0 else '-')+names[a] in skip: continue
                b,c=[i for i in range(3) if i!=a]; 
                if c==along: b,c=c,b
                ch=k.chart(atlas,size[b],size[c],dens) if lm is None else None; info[(a,sg)]=(b,c,ch)
                pts=[];uv=[];l=[]
                for eb,ec in ((0,0),(1,0),(1,1),(0,1)):
                    p=[0,0,0]; p[a]=hi[a] if sg>0 else lo[a]; p[b]=hi[b]-bev if eb else lo[b]+bev; p[c]=hi[c]-bev if ec else lo[c]+bev; pts.append(T(tuple(p))); s,t=p[b]-lo[b],p[c]-lo[c]; uv.append(((s+uv0[0])/su,(t+uv0[1]+a*.37)/sv)); l.append((ch,s,t) if lm is None else lm(tuple(p)))
                k.poly(atlas,mat,pts,uv,l,tint,TN(K(ax[a],sg)),lm is None)
        if bev<=0: return
        for a in range(3): # twelve edges
            b,c=(a+1)%3,(a+2)%3
            for sb in (1,-1):
                for sc in (1,-1):
                    F=info.get((b,sb)) or info.get((c,sc)); own=(b,sb) if (b,sb) in info else (c,sc)
                    if not F or ((b,sb) not in info and (c,sc) not in info): continue
                    pts=[];uv=[];l=[]
                    for e,w in ((0,0),(1,0),(1,1),(0,1)):
                        p=[0,0,0]; p[a]=hi[a]-bev if e else lo[a]+bev
                        if w==0: p[b]=hi[b] if sb>0 else lo[b]; p[c]=hi[c]-bev if sc>0 else lo[c]+bev
                        else: p[b]=hi[b]-bev if sb>0 else lo[b]+bev; p[c]=hi[c] if sc>0 else lo[c]
                        pts.append(T(tuple(p))); s=p[F[0]]-lo[F[0]]; t=p[F[1]]-lo[F[1]]; uv.append(((s+uv0[0])/su,(t+uv0[1]+own[0]*.37)/sv)); l.append((F[2],s,t) if lm is None else lm(tuple(p)))
                    nn=[0,0,0]; nn[b]=sb; nn[c]=sc; tt=tuple(min(1.3,v*1.1) for v in tint); k.poly(atlas,mat,pts,uv,l,tt,TN(tuple(nn)),lm is None)
        for sx in (1,-1): # eight corners
            for sy in (1,-1):
                for sz in (1,-1):
                    sg=(sx,sy,sz); own=next(((i,sg[i]) for i in range(3) if (i,sg[i]) in info),None)
                    if own is None or sum((i,sg[i]) in info for i in range(3))<2: continue
                    F=info[own]; pts=[];uv=[];l=[]
                    for i in range(3):
                        p=[(hi[j]-bev if sg[j]>0 else lo[j]+bev) for j in range(3)]; p[i]=hi[i] if sg[i]>0 else lo[i]; pts.append(T(tuple(p))); s=p[F[0]]-lo[F[0]]; t=p[F[1]]-lo[F[1]]; uv.append(((s+uv0[0])/su,(t+uv0[1])/sv)); l.append((F[2],s,t) if lm is None else lm(tuple(p)))
                    k.poly(atlas,mat,pts,uv,l,tint,TN(sg),lm is None)
    def sweep(k,atlas,mat,path,prof,closed=False,tint=(1,1,1),normals=None,smooth=False,uvr=False,ends=False,dens=1.):
        """Run a moulding along a wall. path: [(x,y,z)...] level points; prof: [(out, up)...]; out is to the left of travel seen from above unless normals are given."""
        n=len(path); seg=n if closed else n-1; su,sv=SCALE.get(mat,(1,1)); dirs=[N(S(path[(i+1)%n],path[i])) for i in range(seg)]; side=[(d[2],0,-d[0]) for d in dirs]
        if normals=='flip': side=[K(s,-1) for s in side]
        def out(i): # mitred outward vector at corner i
            a=side[(i-1)%seg] if (closed or i>0) else side[0]; b=side[i%seg] if (closed or i<seg) else side[-1]; m=V(a,b); q=1+D(a,b); return K(m,1/max(q,.2))
        L=[0]; 
        for a,b in zip(prof,prof[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
        run=0
        for i in range(seg):
            j=(i+1)%n; ln=math.dist(path[i],path[j]); ch=k.chart(atlas,ln,L[-1],dens); oi,oj=out(i),out(j if closed else i+1)
            P=lambda e,q:V((path[i] if e==0 else path[j]),V(K(oi if e==0 else oj,q[0]),(0,q[1],0)))
            for a in range(len(prof)-1):
                pts=[P(0,prof[a]),P(1,prof[a]),P(1,prof[a+1]),P(0,prof[a+1])]; du,dv=prof[a+1][0]-prof[a][0],prof[a+1][1]-prof[a][1]; nn=V(K(side[i],dv),(0,-du,0))
                f=lambda s,t:((t/su,s/sv) if uvr else (s/su,t/sv)); k.poly(atlas,mat,pts,[f(run,L[a]),f(run+ln,L[a]),f(run+ln,L[a+1]),f(run,L[a+1])],[(ch,0,L[a]),(ch,ln,L[a]),(ch,ln,L[a+1]),(ch,0,L[a+1])],tint,nn,True,smooth)
            if ends and not closed:
                for e in ((0,) if i==0 else ())+((1,) if i==seg-1 else ()):
                    base=[P(e,q) for q in prof]; k.poly(atlas,mat,base,[(q[0]/su,q[1]/sv) for q in prof],[(ch,0 if e==0 else ln,min(L[-1],q[1]-prof[0][1]) if q[1]>=prof[0][1] else 0) for q in prof],tint,K(dirs[i],-1 if e==0 else 1),False)
            run+=ln
    def lathe(k,atlas,mat,prof,c,seg=24,tint=(1,1,1),rfun=None,smooth=True,dens=1.,axis=None,uvk=None,tints=None):
        """Turn a profile [(radius, height)...] round an upright axis at c. rfun(angle, i) scales the radius."""
        if axis and prof[0][0]==0 and prof[0][1]>prof[-1][1]: prof=prof[::-1] # a cap listed from its crown down
        su,sv=SCALE.get(mat,(1,1)); L=[0]
        for a,b in zip(prof,prof[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
        R=max(p[0] for p in prof); W=2*math.pi*R; ch=k.chart(atlas,W,L[-1],dens); rep=max(1,round(W/su)) if uvk is None else uvk; rf=rfun or (lambda t,i:1); T=axis or (lambda p:p)
        def P(j,i): t=j/seg*2*math.pi; r=prof[i][0]*rf(t,i); return T((c[0]+r*math.cos(t),c[1]+prof[i][1],c[2]+r*math.sin(t)))
        for i in range(len(prof)-1):
            tt=tints[i] if tints else tint
            for j in range(seg):
                q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]; pts=[P(*a) for a in q]
                keep=[0]+[m for m in (1,2,3) if math.dist(pts[m],pts[m-1])>1e-5]; 
                if math.dist(pts[keep[-1]],pts[0])<1e-5: keep=keep[:-1]
                if len(keep)<3: continue
                tm=(j+.5)/seg*2*math.pi; dr,dh=prof[i+1][0]-prof[i][0],prof[i+1][1]-prof[i][1]; nn=(dh*math.cos(tm),-dr,dh*math.sin(tm)); 
                if axis: o=T((0,0,0)); nn=S(T(nn),o)
                k.poly(atlas,mat,[pts[m] for m in keep],[(q[m][0]/seg*rep,L[q[m][1]]/sv) for m in keep],[(ch,q[m][0]/seg*W,L[q[m][1]]) for m in keep],tt,nn,True,smooth)
    def slab(k,atlas,mat,outline,o,u,v,thick,tint=(1,1,1),bev=.008,dens=1.):
        """A cut-out shape: outline [(a,b)...] in the plane u,v at o, with thickness along u x v and a softened rim."""
        n=X(u,v); su,sv=SCALE.get(mat,(1,1)); w=max(a for a,_ in outline)-min(a for a,_ in outline); h=max(b for _,b in outline)-min(b for _,b in outline); a0=min(a for a,_ in outline); b0=min(b for _,b in outline); m=len(outline)
        area=sum(outline[i][0]*outline[(i+1)%m][1]-outline[(i+1)%m][0]*outline[i][1] for i in range(m)); ol=outline if area>0 else outline[::-1]
        def inset(d):
            r=[]
            for i in range(m):
                p,q,s=ol[i-1],ol[i],ol[(i+1)%m]; e1=(q[0]-p[0],q[1]-p[1]); e2=(s[0]-q[0],s[1]-q[1]); l1=math.hypot(*e1) or 1; l2=math.hypot(*e2) or 1; n1=(-e1[1]/l1,e1[0]/l1); n2=(-e2[1]/l2,e2[0]/l2); z=1+n1[0]*n2[0]+n1[1]*n2[1]; z=max(z,.35); r.append((q[0]+(n1[0]+n2[0])/z*d,q[1]+(n1[1]+n2[1])/z*d))
            return r
        inn=inset(bev); P=lambda q,t:V(o,V(V(K(u,q[0]),K(v,q[1])),K(n,t))); per=sum(math.dist(ol[i],ol[(i+1)%m]) for i in range(m))
        for t,sg in ((thick,1),(0,-1)):
            ch=k.chart(atlas,w,h,dens); k.poly(atlas,mat,[P(q,t) for q in inn],[(q[0]/su,q[1]/sv) for q in inn],[(ch,q[0]-a0,q[1]-b0) for q in inn],tint,K(n,sg))
        ce=k.chart(atlas,per,thick,dens); run=0
        for i in range(m):
            j=(i+1)%m; ln=math.dist(ol[i],ol[j]); e=N(V(K(u,ol[j][1]-ol[i][1]),K(v,-(ol[j][0]-ol[i][0]))))
            for (qa,ta),(qb,tb) in (((ol,bev),(ol,thick-bev)),((ol,thick-bev),(inn,thick)),((inn,0),(ol,bev))):
                k.poly(atlas,mat,[P(qa[i],ta),P(qa[j],ta),P(qb[j],tb),P(qb[i],tb)],[(run/su,ta/sv),((run+ln)/su,ta/sv),((run+ln)/su,tb/sv),(run/su,tb/sv)],[(ce,run,ta),(ce,run+ln,ta),(ce,run+ln,tb),(ce,run,tb)],tint,e)
            run+=ln
