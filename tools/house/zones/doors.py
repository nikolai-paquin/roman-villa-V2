"""Every size of door leaf the first download does not have: panelled ones in the same joinery, and plank doors for the farm. Run: tools/house/doors.sh"""
from lib import *
import os, sys
src=open(os.path.dirname(os.path.abspath(sys.modules['kit'].__file__))+'/room.py').read(); a=src.index('def leaf(name,w,h):'); exec(src[a:src.index('seen=set()')])
IRONT=(.27,.25,.24)
def planks(name,w,h,pair,F):
    """Upright boards of split oak, silvered by the weather, nailed to crossbars behind and held by iron straps in front. F = -1: front and back changed over. It laps over the hole it closes."""
    IN=-.05
    g=loose(name); r=random.Random(name[-9:]); A='D'; big=h>3; h=h+.035; W=w+(0 if pair else .022); n=max(4,round(w/(.25 if big else .17))); cut_=[IN]+[IN+(i+r.uniform(-.14,.14))/n*(W-IN) for i in range(1,n)]+[W];
    def bx(mat,lo,hi,*a,**k_): z0,z1=sorted((lo[2]*F,hi[2]*F)); g.box(A,mat,(lo[0],lo[1],z0),(hi[0],hi[1],z1),*a,**k_)
    def sl(mat,ol,o,u,v,th_,*a): g.slab(A,mat,ol,(o[0],o[1],o[2] if F>0 else -o[2]-th_),u,v,th_,*a)
    T=(.78,.66,.52) if big else (.86,.77,.65); q=[]
    for i in range(n):
        a,b=cut_[i]+.0016,cut_[i+1]-.0016; dz=r.uniform(-.0022,.0022); lo=.003+r.uniform(0,.01); bx('oldwood',(a,lo,-.012+dz),(b,h-r.uniform(0,.007),.013+dz),.0035,g.vary(T,.2),1,uv0=(r.random()*3,r.random()*3)); q.append(((a+b)/2,b-a,dz))
    bars=[(.17,.1),(h*.5,.1),(h-.2,.1)] if not big else [(.24,.15),(h*.36,.14),(h*.66,.14),(h-.26,.15)]; th=.034 if big else .026
    for y,d in bars: bx('oldwood',(.0,y-d/2,-.012-th),(w-.03,y+d/2,-.0125),.006,g.vary((.7,.58,.45),.12),0,uv0=(r.random()*3,r.random()*3))
    for (y0,d0),(y1,d1) in zip(bars,bars[1:]): # a brace from the hinge side up to the free side
        a,b=(.09,y0+d0/2),(w-.12,y1-d1/2); l=math.dist(a,b); u=((b[0]-a[0])/l,(b[1]-a[1])/l,0); sl('oldwood',[(.0,-.045),(l,-.045),(l,.045),(0,.045)],(a[0],a[1],-.012-th+.004),u,(-u[1],u[0],0),th-.006,g.vary((.68,.56,.44),.12),.006)
    head=lambda x,y,z,s,R:g.lathe(A,'bronze',[(0,R*.5),(R*.55,R*.42),(R,0)],(0,0,0),7 if R<.012 else 9,g.vary(IRONT,.2),axis=lambda p:(x+p[0],y+p[2],F*(z+s*p[1])))
    for y,d in bars:
        for i,(x,wd,dz) in enumerate(q):
            for k_ in (-1,1): head(x+k_*wd*.27+r.uniform(-.006,.006),y+k_*(1 if i%2 else -1)*d*.22+r.uniform(-.005,.005),.0125+dz,1,.021 if big else .0095)
    for y,d in (bars[0],bars[-1]) if not big else (bars[0],bars[2],bars[-1]): # iron straps from the hinge
        L=w*.62; hh=.03 if big else .021; sl('bronze',[(-.004,-hh),(L*.86,-hh*.62),(L*.93,-hh*1.25),(L,0),(L*.93,hh*1.25),(L*.86,hh*.62),(-.004,hh)],(0,y,.0152),(1,0,0),(0,1,0),.005,IRONT,.0015)
        for t in (.08,.3,.52,.74,.93): head(L*t,y,.0195,1,.011 if big else .0085)
    for s in (1,-1): # a ring to pull, on a round plate
        z=.0155 if s>0 else -.0135; X_=w-.075; g.lathe(A,'bronze',[(0,.006),(.03,.005),(.036,0)],(0,0,0),16,IRONT,axis=lambda p,s=s,z=z:(X_+p[0],1.05+p[2],F*(z+s*p[1]))); g.lathe(A,'bronze',[(.044,-.005),(.049,0),(.044,.005),(.039,0),(.044,-.005)],(0,0,0),20,IRONT,axis=lambda p,s=s,z=z:(X_+p[0],1.01+p[2],F*(z+s*(.013+p[1])))); head(X_,1.055,z+s*.004,s,.013)
for w,h,make,pair in SH['leaves']: leaf(f'leaf_{w:.2f}_{h:.2f}',w,h) if make=='leaf' else planks(f'{make}_{w:.2f}_{h:.2f}',w,h,pair>1,1 if make=='plank' else -1)
SH["openings"]=[]; finish()
