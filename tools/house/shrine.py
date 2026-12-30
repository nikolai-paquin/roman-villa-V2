"""Paints the household shrine: the genius of the master between two dancing Lares under a garland, and below them two crested snakes that come to an altar. After the painted shrines of Pompeii, by a hand of the house, not by a master.
Run: python3 tools/house/shrine.py  -> sources/fresco/gen_shrine.png. The upper picture is the top .61 of the height, the snakes the rest."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
W,H=2048,2440; M=W/.52; r=random.Random(7); g=np.random.default_rng(7)
def hexc(c): return np.array([int(c[i:i+2],16)/255 for i in (1,3,5)],np.float32)
def noise(s,seed,o=1): n=nd.gaussian_filter(np.random.default_rng(seed).normal(0,1,(H//4,W//4)).astype(np.float32),(s*o/4,s/4)); n/=n.std(); return nd.zoom(n,4,order=1)[:H,:W]
P=lambda x,y:(x*M,H-y*M)
A=np.zeros((H,W,3),np.float32); A[:]=hexc('#e9dcbd'); A*=(1+.03*noise(60,1)+.02*noise(9,2))[...,None]
brush=noise(3,3,5)*.5+noise(3,4,1)*.3; wob=(noise(14,5)*2.2,noise(14,6)*2.2)
def smooth(p,closed=True,n=10):
    """A flowing line through the points."""
    q=[]; m=len(p); get=(lambda i:p[i%m]) if closed else (lambda i:p[min(m-1,max(0,i))])
    for i in range(m if closed else m-1):
        a,b,c,d=get(i-1),get(i),get(i+1),get(i+2)
        for k in range(n): t=k/n; q.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0,1)))
    return q if closed else q+[p[-1]]
def lay(draw,col,alpha=1.,soft=1.2,shade=0.,light=(-1,1),wide=.006,dab=.05):
    """Lays one colour down: draw(d) paints the shape white. shade darkens its far side and its edge."""
    im=Image.new('L',(W,H)); draw(ImageDraw.Draw(im)); bb=im.getbbox()
    if not bb: return
    e=40; x0,y0,x1,y1=max(0,bb[0]-e),max(0,bb[1]-e),min(W,bb[2]+e),min(H,bb[3]+e); m=np.asarray(im)[y0:y1,x0:x1].astype(np.float32)/255; yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    m=nd.map_coordinates(m,[yy-y0+wob[0][y0:y1,x0:x1],xx-x0+wob[1][y0:y1,x0:x1]],order=1); m=nd.gaussian_filter(m,soft); c=hexc(col)*(1+dab*brush[y0:y1,x0:x1])[...,None]
    if shade: f=nd.gaussian_filter(m,wide*M); s=m-np.roll(np.roll(f,round(light[0]*-wide*M*.8),1),round(light[1]*wide*M*.8),0); c=c*np.clip(1+shade*.62*(-s*1.7+.35),.5,1.3)[...,None]
    a=np.clip(m*alpha*(1+.12*brush[y0:y1,x0:x1]),0,1)[...,None]; A[y0:y1,x0:x1]=A[y0:y1,x0:x1]*(1-a)+c*a
def shape(p,col,**o): q=[P(*v) for v in smooth(p)]; lay(lambda d:d.polygon(q,fill=255),col,**o)
def flatp(p,col,**o): q=[P(*v) for v in p]; lay(lambda d:d.polygon(q,fill=255),col,**o)
def stroke(p,w,col,n=10,**o):
    q=smooth(p,False,n); f=w if callable(w) else (lambda t:w)
    def draw(d):
        for i,(a,b) in enumerate(zip(q,q[1:])):
            for k in range(4): t=(i+k/4)/len(q); x,y=P(a[0]+(b[0]-a[0])*k/4,a[1]+(b[1]-a[1])*k/4); e=max(.6,f(t)*M); d.ellipse([x-e,y-e,x+e,y+e],fill=255)
    lay(draw,col,**o)
def disc(x,y,a,b,col,**o): (u,v)=P(x,y); lay(lambda d:d.ellipse([u-a*M,v-b*M,u+a*M,v+b*M],fill=255),col,**o)
RED,YEL,GRN,BLU,SKIN,DARK,CREAM='#8f2d1d','#c9912f','#5f6e3c','#57747a','#b26f47','#4b2a1c','#f2e8cf'
def frame(y0,y1):
    for a,b,c,d in ((0,y0,.52,y0+.009),(0,y1-.009,.52,y1),(0,y0,.009,y1),(.511,y0,.52,y1)): flatp([(a,b),(c,b),(c,d),(a,d)],RED)
    for a,b,c,d in ((.013,y0+.013,.507,y0+.0148),(.013,y1-.0148,.507,y1-.013),(.013,y0+.013,.0148,y1-.013),(.5052,y0+.013,.507,y1-.013)): flatp([(a,b),(c,b),(c,d),(a,d)],YEL)
def leafy(p,n,size,cols,flower=0):
    q=smooth(p,False,24)
    for i in range(n):
        t=(i+r.random())/n; k=min(len(q)-2,int(t*(len(q)-1))); x,y=q[k]; a=math.atan2(q[k+1][1]-y,q[k+1][0]-x)+r.choice((-1,1))*r.uniform(.5,1.2); l=size*r.uniform(.7,1.25); u,v=math.cos(a),math.sin(a); flatp([(x,y),(x+u*l*.5-v*l*.17,y+v*l*.5+u*l*.17),(x+u*l,y+v*l),(x+u*l*.5+v*l*.17,y+v*l*.5-u*l*.17)],r.choice(cols),soft=.9,dab=.12)
    for i in range(flower): x,y=q[int((i+.5)/flower*(len(q)-1))]; x+=r.gauss(0,.002); y+=r.gauss(0,.002); disc(x,y,.0042,.004,r.choice((RED,'#b4482c',YEL)),shade=.6,wide=.002); disc(x-.0008,y+.0008,.0013,.0012,CREAM,alpha=.8)
def face(x,y,s,to,skin=SKIN,hair='#3b2116',veil=None):
    """A head turned three quarters towards `to` (-1 left, 1 right)."""
    if veil: shape([(x-.95*s,y-1.5*s),(x-1.12*s,y+.1*s),(x-.55*s,y+1.25*s),(x+.45*s,y+1.25*s),(x+1.05*s,y+.2*s),(x+.95*s,y-1.5*s)],veil,shade=.5)
    else: disc(x-.12*s*to,y+.18*s,.98*s,1.05*s,hair,dab=.2)
    shape([(x-.62*s,y+.5*s),(x+.05*s,y+.85*s),(x+.66*s,y+.45*s),(x+.6*s,y-.35*s),(x+.12*s*to,y-1.0*s),(x-.55*s,y-.4*s)],skin,shade=.7,wide=.004)
    for e in (-.18,.38): disc(x+(e+.02)*s*to,y+.1*s,.1*s,.075*s,'#2a1710',soft=.7); stroke([(x+(e-.17)*s*to,y+.29*s),(x+e*s*to,y+.35*s),(x+(e+.17)*s*to,y+.28*s)],.028*s,'#4a2616',soft=.7,n=4)
    stroke([(x+.17*s*to,y+.2*s),(x+.27*s*to,y-.17*s),(x+.13*s*to,y-.22*s)],.03*s,'#7a4024',soft=.8,n=4); stroke([(x-.06*s*to,y-.5*s),(x+.12*s*to,y-.53*s),(x+.3*s*to,y-.48*s)],.045*s,'#7d2c1e',soft=.8,n=4); disc(x-.3*s*to,y-.12*s,.17*s,.15*s,'#c07a55',alpha=.55,soft=4)
def lar(cx,y,s,to,tunic,sash):
    """A young Lar on his toes: a short tunic that flies out, a drinking horn held high, a pail for the wine that falls from it. `to` = the side he turns to."""
    T=lambda p:[(cx+a*s*to,y+b*s) for a,b in p]; L=lambda p,w,c,**o:stroke(T(p),(lambda t:s*(w[0]+(w[1]-w[0])*t)),c,**o)
    disc(cx+.1*s*to,y+.0*s,.34*s,.022*s,'#b9a578',alpha=.7,soft=5)
    for p in ([(-.1,.52),(-.13,.3),(-.2,.16),(-.25,.03)],[(.06,.52),(.13,.32),(.1,.16),(.13,.02)]): L(p,(.062,.034),SKIN,shade=.7,wide=.004); L([(p[-2][0],p[-2][1]-.02),(p[-1][0],p[-1][1]+.01),(p[-1][0]+.075,p[-1][1]-.012)],(.04,.02),'#5b2f1c')
    shape(T([(-.17,.92),(-.2,.72),(-.33,.5),(-.4,.39),(-.27,.42),(-.17,.36),(-.05,.42),(.07,.37),(.18,.43),(.33,.4),(.24,.55),(.15,.73),(.16,.92),(.0,.97)]),tunic,shade=.9,wide=.009)
    for a,b in ((-.13,-.31),(-.07,-.16),(0,-.03),(.06,.1),(.11,.24)): L([(a*.8,.72),((a+b)/2,.56),(b,.43)],(.006,.016),DARK,alpha=.42,soft=2); L([(a*.8+.022,.72),((a+b)/2+.026,.56),(b+.03,.44)],(.004,.012),CREAM,alpha=.38,soft=2)
    L([(-.15,.72),(0,.695),(.15,.73)],(.028,.028),sash,shade=.5,wide=.004); shape(T([(-.14,.71),(-.3,.68),(-.45,.58),(-.4,.67),(-.27,.74)]),sash,shade=.6)
    L([(-.12,.88),(-.02,.8),(.1,.74)],(.018,.018),sash,alpha=.9)
    L([(-.14,.88),(-.27,.76),(-.25,.62),(-.34,.54)],(.05,.03),SKIN,shade=.7,wide=.004) # the arm with the pail
    shape(T([(-.42,.52),(-.27,.52),(-.29,.4),(-.4,.4)]),YEL,shade=.9,wide=.004); L([(-.42,.52),(-.35,.6),(-.27,.52)],(.008,.008),'#7a5520'); L([(-.42,.515),(-.27,.515)],(.012,.012),'#7a5520')
    L([(.13,.88),(.25,.98),(.27,1.14),(.2,1.3)],(.05,.03),SKIN,shade=.7,wide=.004) # and the one with the horn
    L([(.23,1.24),(.2,1.34),(.1,1.42),(-.03,1.44)],(.016,.05),YEL,shade=.8,wide=.004); L([(-.02,1.49),(-.04,1.39)],(.014,.014),'#7a5520')
    q=[(.235,1.25),(.05,1.33),(-.18,1.16),(-.3,.86),(-.345,.54)]; L(q,(.007,.012),'#7b2036',alpha=.85) # the wine
    L([(0,.93),(.01,1.0)],(.05,.045),SKIN); face(cx+.02*s*to,y+1.1*s,.098*s,to)
    for k in range(7): a=.5+k*.36; X,Y=.02-.0+.115*math.cos(a),1.13+.1*math.sin(a); p=T([(X,Y),(X+.045*math.cos(a+.9),Y+.045*math.sin(a+.9)),(X+.02*math.cos(a+.2),Y+.02*math.sin(a+.2))]); flatp(p,GRN,soft=.9)
def altar(x,y,w,h,egg=False):
    q=lambda p,c,**o:flatp([(x+a*w,y+b*h) for a,b in p],c,**o)
    q([(-.62,0),(.62,0),(.62,.1),(.5,.16),(-.5,.16),(-.62,.1)],'#c9a673',shade=.8); q([(-.42,.16),(.42,.16),(.42,.78),(-.42,.78)],'#d7b98a',shade=1.,wide=.01); q([(-.5,.78),(.5,.78),(.64,.88),(.64,.97),(-.64,.97),(-.64,.88)],'#c9a673',shade=.8)
    for b in (.17,.77,.88): stroke([(x-.46*w,y+b*h),(x+.46*w,y+b*h)],.0009,'#7d5a34',alpha=.7,n=2)
    for a,b in ((-.3,-.12),(.02,.2),(.3,.1)): stroke([(x+a*w,y+.7*h),(x+(a+b)*.6*w,y+.45*h),(x+a*w,y+.25*h)],.0009,RED,alpha=.35,n=6)
    leafy([(x-.36*w,y+.66*h),(x,y+.5*h),(x+.36*w,y+.66*h)],12,.008,(GRN,'#76834a'),3)
    if egg:
        for a in (-.3,.3): disc(x+a*w,y+1.05*h,.12*w,.13*h*.9,CREAM,shade=.7,wide=.003)
        shape([(x-.13*w,y+.97*h),(x-.15*w,y+1.12*h),(x,y+1.4*h),(x+.15*w,y+1.12*h),(x+.13*w,y+.97*h)],'#8a5a2c',shade=.9,wide=.004)
        for i in range(5):
            for j in range(-1,2): stroke([(x+(j*.07-.03)*w,y+(1.03+i*.065)*h),(x+j*.07*w,y+(1.01+i*.065)*h),(x+(j*.07+.03)*w,y+(1.03+i*.065)*h)],.0007,'#4e2f16',alpha=.7,n=3)
    else:
        for a,h_ in ((-.2,.3),(0,.46),(.2,.28)): shape([(x+(a-.12)*w,y+.98*h),(x+(a-.09)*w,y+(.98+h_*.5)*h),(x+(a+.02)*w,y+(.98+h_)*h),(x+(a+.1)*w,y+(.98+h_*.45)*h),(x+(a+.12)*w,y+.98*h)],'#c4552a',alpha=.95); shape([(x+(a-.06)*w,y+.98*h),(x+(a-.03)*w,y+(.98+h_*.35)*h),(x+(a+.01)*w,y+(.98+h_*.62)*h),(x+(a+.05)*w,y+(.98+h_*.3)*h),(x+(a+.06)*w,y+.98*h)],'#e8b04a')
def genius(cx,y,s):
    """The master's own spirit, his toga drawn over his head, a horn of plenty on one arm, pouring from a dish onto the fire."""
    T=lambda p:[(cx+a*s,y+b*s) for a,b in p]; L=lambda p,w,c,**o:stroke(T(p),(lambda t:s*(w[0]+(w[1]-w[0])*t)),c,**o); TG='#d3c6a8'
    disc(cx,y,.3*s,.024*s,'#b9a578',alpha=.7,soft=5)
    for a in (-.1,.1): L([(a,.1),(a,.03),(a-.06,.0)],(.04,.028),'#6b3a22')
    shape(T([(-.2,.09),(-.24,.5),(-.21,.86),(-.12,1.02),(.13,1.02),(.23,.85),(.27,.5),(.2,.09),(0,.05)]),TG,shade=1.,wide=.011)
    shape(T([(-.21,.86),(-.05,.66),(.2,.5),(.26,.62),(.12,.84),(-.1,.98)]),'#d8cbb0',shade=.9,wide=.007)
    for k in range(7): a=-.16+k*.052; L([(-.15+k*.05,.88-.05*k),(a+.05,.55),(a+.03,.13)],(.004,.009),'#6d5a48',alpha=.55,soft=1.8)
    for k in range(5): L([(-.18+.02*k,.84-.04*k),(.02+.02*k,.66-.045*k),(.23,.56-.05*k)],(.004,.008),'#6d5a48',alpha=.5,soft=1.6)
    L([(-.17,.09),(0,.055),(.17,.09)],(.011,.011),'#7a2136',alpha=.8); L([(-.17,.87),(-.02,.68),(.2,.52)],(.01,.01),'#7a2136',alpha=.75) # the purple edge
    L([(-.17,.86),(-.29,.72),(-.4,.7)],(.05,.028),SKIN,shade=.7,wide=.004); shape(T([(-.53,.72),(-.36,.72),(-.4,.67),(-.49,.67)]),YEL,shade=.8,wide=.003); L([(-.5,.68),(-.53,.56)],(.006,.008),'#7b2036',alpha=.8)
    L([(.2,.8),(.27,.62),(.2,.55)],(.05,.03),SKIN,shade=.6,wide=.004); shape(T([(.17,.42),(.2,.62),(.22,.86),(.19,1.04),(.37,1.08),(.33,.8),(.26,.55)]),'#b98232',shade=.9,wide=.006)
    for a,b,c in ((.2,1.08,RED),(.26,1.13,GRN),(.33,1.1,'#7b2036'),(.29,1.06,YEL),(.23,1.13,'#b4482c'),(.35,1.15,GRN)): disc(cx+a*s,y+b*s,.036*s,.034*s,c,shade=.7,wide=.002)
    L([(0,.97),(0,1.05)],(.05,.045),SKIN); face(cx-.005*s,y+1.165*s,.1*s,-1,veil=TG); L([(-.11,1.0),(-.13,1.18),(-.06,1.3),(.05,1.3),(.12,1.18),(.11,1.0)],(.007,.007),'#8a7862',alpha=.6)
def snake(to,x0,x1,y,col,back,crest):
    """A crested, bearded snake that comes from x0 to x1 in long coils, its head raised over the altar."""
    n=9; C=[(x0+(x1-x0)*i/n*.93,y+.021*math.sin(i*2.05+.6)*(1.15-.5*i/n)+.008*i/n) for i in range(n+1)]; C[-1]=(x1-.026*to,y+.03); C+=[(x1-.034*to,y+.066),(x1-.012*to,y+.088),(x1+.012*to,y+.083)]; w=lambda t:.0022+.0088*min(1,t*2.6)**.8*(1-.33*max(0,t-.55)/.45)
    stroke([(a+.002*to,b-.0045) for a,b in C],lambda t:w(t)*1.05,'#a08a5c',alpha=.45,soft=6); stroke(C,w,back,shade=.9,wide=.006); stroke([(a+.0008,b-.0034) for a,b in C],lambda t:w(t)*.5,col,alpha=.9,soft=1.6)
    q=smooth(C,False,26)
    for i in range(6,len(q)-12,4): # scales
        a,b=q[i],q[i+1]; l=math.dist(a,b) or 1; nx,ny=-(b[1]-a[1])/l,(b[0]-a[0])/l; k=w(i/len(q)); s=1 if ny>0 else -1; nx,ny=nx*s,ny*s; stroke([(a[0]+nx*k*.8,a[1]+ny*k*.8),(a[0]+(b[0]-a[0])*3+nx*k*.35,a[1]+(b[1]-a[1])*3+ny*k*.35),(a[0]-nx*k*.05,a[1]-ny*k*.05)],.0006,'#33260f',alpha=.75,soft=.8,n=4)
    hx,hy=x1+.01*to,y+.084; shape([(hx-.014*to,hy-.008),(hx-.014*to,hy+.008),(hx+.002*to,hy+.0105),(hx+.017*to,hy+.001),(hx+.004*to,hy-.007)],back,shade=.8,wide=.003); disc(hx+.002*to,hy+.0035,.0019,.0019,CREAM,soft=.7); disc(hx+.0024*to,hy+.0035,.001,.001,'#1a100a',soft=.6)
    shape([(hx-.012*to,hy+.008),(hx-.014*to,hy+.019),(hx-.007*to,hy+.0145),(hx-.003*to,hy+.021),(hx+.001*to,hy+.0145),(hx+.006*to,hy+.016),(hx+.004*to,hy+.008)],crest); flatp([(hx-.004*to,hy-.007),(hx-.007*to,hy-.02),(hx+.003*to,hy-.0075)],crest)
    stroke([(hx+.016*to,hy+.0),(hx+.023*to,hy+.0005),(hx+.028*to,hy+.0035)],.0006,crest,n=4); stroke([(hx+.022*to,hy+.0003),(hx+.028*to,hy-.002)],.0006,crest,n=4)
def plant(x,y,h,n=9,cols=(GRN,'#7c8a4a','#4c5a33')):
    for i in range(n): a=(i-(n-1)/2)/n*1.7+r.uniform(-.08,.08); l=h*r.uniform(.7,1.1); stroke([(x+a*.004,y),(x+math.sin(a)*l*.45,y+math.cos(a)*l*.6),(x+math.sin(a)*l*.95,y+math.cos(a)*l*(.95-.25*abs(a)))],lambda t:.0024*(1-t)**.7+.0002,r.choice(cols),soft=.9,n=8)
def paint():
    CUT=H/M*.39
    flatp([(0,0),(.52,0),(.52,CUT),(0,CUT)],'#ddc793'); lay(lambda d:d.rectangle([0,P(0,.055)[1],W,H],fill=255),'#b08a4e',soft=26,alpha=.85) # the ground they crawl on
    for x in (.045,.095,.15,.375,.43,.478): plant(x+r.uniform(-.008,.008),.026,r.uniform(.055,.1))
    for x in (.065,.125,.4,.455): plant(x,.022,.075,5,('#7c8a4a','#8f8a48')); [disc(x+r.gauss(0,.011),.022+r.uniform(.055,.085),.0032,.003,r.choice((RED,'#b4482c')),shade=.5,wide=.002) for _ in range(5)]
    snake(1,.03,.205,.066,'#d9b65e','#7d6a2b',RED); snake(-1,.49,.315,.066,'#d6a765','#6a4a26',RED); altar(.26,.026,.06,.085,True)
    for x in (.23,.29): plant(x,.022,.03,5)
    frame(0,CUT+.0045); G=CUT+.026
    lay(lambda d:d.rectangle([0,P(0,G+.012)[1],W,P(0,CUT+.004)[1]],fill=255),'#a8894f',soft=16,alpha=.75)
    for x in (.035,.175,.35,.487): plant(x,G-.006,.04,7)
    lar(.098,G,.176,1,'#6f7d45',RED); lar(.422,G,.176,-1,'#94382a',YEL); altar(.196,G,.044,.066); genius(.274,G+.002,.196)
    T=H/M
    for x0,x1 in ((.03,.19),(.19,.33),(.33,.49)): leafy([(x0,T-.03),((x0*3+x1)/4,T-.056),((x0+x1)/2,T-.066),((x0+x1*3)/4,T-.056),(x1,T-.03)],64,.0135,(GRN,'#77864a','#4c5a33','#8d9150'),7)
    for x in (.03,.19,.33,.49):
        stroke([(x,T-.027),(x+.004,T-.05),(x-.003,T-.074),(x+.003,T-.092)],.0022,RED,shade=.4,wide=.002); stroke([(x,T-.027),(x-.005,T-.045),(x-.002,T-.062)],.0019,'#b4482c'); disc(x,T-.026,.0048,.0045,YEL,shade=.6,wide=.002)
    for x in np.arange(.05,.48,.036): a=r.uniform(-.8,.8); y=G+r.uniform(.03,.22); disc(x,y,.0028,.0022,r.choice((RED,'#b4482c','#8b3a4c')),alpha=.75) # petals strewn over the ground of the picture
    frame(CUT+.0045,T)
def finish():
    """Years of lamp smoke and washing: the paint thin in places, soot from below, hairline cracks."""
    global A
    thin=np.clip(noise(26,41)*.5+noise(5,42)*.35-1.05,0,1)*.55; A=A*(1-thin[...,None])+hexc('#e2d4b2')*thin[...,None]; y=np.linspace(1,0,H,dtype=np.float32)[:,None]; soot=np.exp(-((np.linspace(0,1,W)[None]-.12)/.16)**2)*np.exp(-y*2.6)*.28*(1+.3*noise(40,43)); A*=(1-np.clip(soot,0,.6))[...,None]*(1+.035*noise(80,44)+.025*noise(2,45))[...,None]
    l=A@np.array([.3,.59,.11],np.float32); A=l[...,None]+(A-l[...,None])*.74; A=A*np.array([1.03,.985,.9],np.float32)*.93+.02; A*=(1+.05*noise(2,48,4)*noise(60,49)*.5)[...,None]
if __name__=='__main__':
    paint(); finish(); O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sources/fresco/gen_shrine.png'); Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).resize((1024,1220),Image.LANCZOS).save(O); print('shrine painted')
