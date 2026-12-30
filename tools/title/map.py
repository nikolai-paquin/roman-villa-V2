"""Puts the pictures of above.mjs together: each room as bright as the next, the walls it was cut through in plain ivory, and the open country as it is."""
import sys
import json,base64,numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
DIR=sys.argv[1]; W,H=2280,1344; m=json.load(open(f'{DIR}/plan-mask.json')); ids=np.frombuffer(base64.b64decode(m['data']),np.uint8).reshape(1120,1900); ids=np.array(Image.fromarray(ids).resize((W,H),Image.NEAREST)); names=m['names']
load=lambda n: np.asarray(Image.open(f'{DIR}/plan-{n}.jpg').convert('RGB')).astype(np.float32)/255
top=load('30_1'); E=['2.6_1','2.6_2.5','2.6_6','2.6_15']; cut=[load(e) for e in E]; L=lambda a:(a*[.2126,.7152,.0722]).sum(-1)
out=top.copy(); foot=nd.binary_closing(np.pad(ids>0,20),iterations=11)[20:-20,20:-20]
yy,xx=np.mgrid[0:H,0:W]; block=(xx/12>30.2)&(xx/12<105.7)&(yy/12>33.2)&(yy/12<78.4); wall=foot&(ids==0)&(block|(xx/12<54)&(yy/12<27)); lab,nn=nd.label(wall); size=nd.sum(wall,lab,range(1,nn+1)); keep=[i+1 for i,v in enumerate(size) if v>9000]; rest=foot&(ids==0)&block&~np.isin(lab,keep); wall=np.isin(lab,keep); out[rest]=cut[1][rest]
open_=[n for n in names if n in('terrace','aviary','kgarden','vegetables','stairs','garden')]
for k,n in enumerate(names):
    if not k: continue
    q=ids==k; 
    if q.sum()<30: continue
    if n in open_: out[q]=top[q]; continue
    med=[np.percentile(L(c[q]),60) for c in cut]; tgt=.40
    if med[0]>=tgt: a=cut[0][q]
    elif med[-1]<=tgt: a=cut[-1][q]
    else:
        i=next(i for i in range(3) if med[i+1]>=tgt); t=(tgt-med[i])/(med[i+1]-med[i]+1e-6); a=cut[i][q]*(1-t)+cut[i+1][q]*t
    lin=a**2.2; mean=lin.mean(0); g=(mean*[.2126,.7152,.0722]).sum(); wb=(g/np.maximum(mean,1e-4))**.42; wb/=(wb*[.2126,.7152,.0722]).sum(); a=np.clip(lin*wb,0,1)**(1/2.2); out[q]=a
im=out.copy(); im[wall]=np.array([232,219,192])/255
# soft shade inside rooms along the walls, so that the cut walls stand up
d=nd.distance_transform_edt(~wall); inside=foot&~wall; sh=np.clip(1-d/9,0,1)*.38; im[inside]*=(1-sh[inside])[:,None]
# and a thin shadow outside the house
pic=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); pic.save('public/title/plan.webp',quality=82,method=6); pic.resize((1140,672),Image.LANCZOS).save('public/title/plan-small.webp',quality=78,method=6)
