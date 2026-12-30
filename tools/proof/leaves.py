"""Leaf picture sheet: the oleander's own sheet on the left, single cut-out leaves for the hedge on the right."""
import os, numpy as np
from PIL import Image
from scipy import ndimage as nd
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sources/'); A=Image.new('RGBA',(2048,1024),(40,52,24,255))
A.paste(Image.open(R+'polyhaven/shrub_02/textures/shrub_02_diff_1k.jpg').convert('RGBA'),(0,0))
P=np.asarray(Image.open(R+'polyhaven/periwinkle_plant/textures/periwinkle_plant_diff_1k.jpg').convert('RGB')).astype(np.float32); m=nd.binary_opening(P.sum(-1)>60,iterations=2); L,n=nd.label(m); box=nd.find_objects(L); k=0
for i,b in enumerate(box):
    a=(L[b]==i+1); h,w=a.shape; c=P[b][a].mean(0)
    if not 2500<a.sum()<16000 or c[1]<c[0]*1.05 or c[2]>c[1]*.75 or k>=4: continue
    ys,xs=np.nonzero(a); q=np.cov(xs,ys); an=np.degrees(.5*np.arctan2(2*q[0,1],q[0,0]-q[1,1])); col=P[b].copy(); idx=nd.distance_transform_edt(~nd.binary_erosion(a,iterations=2),return_distances=False,return_indices=True); col=col[idx[0],idx[1]]
    pad=40; im=np.zeros((h+2*pad,w+2*pad,4),np.uint8); im[...,:3]=np.pad(col,((pad,pad),(pad,pad),(0,0)),mode='edge'); im[pad:-pad,pad:-pad,3]=a*255
    r=Image.fromarray(im).rotate(an-90,Image.BICUBIC,expand=True); bb=r.getchannel('A').point(lambda v:255 if v>127 else 0).getbbox(); r=r.crop(bb).resize((120,248),Image.LANCZOS); cell=Image.new('RGBA',(128,256),tuple(int(v) for v in c)+(0,)); cell.paste(r,(4,4)); bg=np.asarray(cell).copy(); mm=bg[...,3]>100; ix=nd.distance_transform_edt(~mm,return_distances=False,return_indices=True); bg[...,:3]=bg[ix[0],ix[1],:3]; A.paste(Image.fromarray(bg),(1024+128*k,0)); k+=1
print(k,'leaves cut out'); A.save(R+'proof/pack/leaves.png'); np.asarray(A)[::-1].tofile(R+'proof/pack/leaves_c.rgba')
A.convert('RGB').crop((900,0,1700,300)).save('/tmp/villa-leaf.png'); Image.merge('RGB',[A.getchannel('A')]*3).crop((900,0,1700,300)).save('/tmp/villa-leafa.png')
