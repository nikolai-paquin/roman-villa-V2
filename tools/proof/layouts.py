"""Draws the flat wall layouts (in metres) that the frescoes are painted over. Run: python3 tools/proof/layouts.py"""
from PIL import Image, ImageDraw
import math, os
S=400; OUT=os.path.join(os.path.dirname(__file__),'../../sources/fresco')
RED='#a8322a'; DRED='#7d221e'; OCH='#d6a03c'; DOCH='#a87324'; PUR='#4a2a30'; GRN='#7fa08c'; DGRN='#54776a'; CRM='#e6d9b8'; BRN='#6a4a34'; WHT='#efe6cf'
def canvas(w,h,bg): im=Image.new('RGB',(round(w*S),round(h*S)),bg); d=ImageDraw.Draw(im)
def mk(w,h,bg):
    im=Image.new('RGB',(round(w*S),round(h*S)),bg); d=ImageDraw.Draw(im)
    def R(x,y0,ww,y1,c):  # x from left, y from the floor up
        for k in (-w,0,w): d.rectangle([round((x+k)*S),round((h-y1)*S),round((x+ww+k)*S)-1,round((h-y0)*S)-1],fill=c)
    return im,d,R
def atrium():
    w,h=4.1,5.125; im,d,R=mk(w,h,WHT)
    R(0,0,w,.14,PUR); R(0,.14,w,.95,BRN); R(0,.9,w,.98,DGRN); R(0,.98,w,1.1,GRN)
    for i in range(4): R(i*w/4,1.1,w/4-.012,1.36,OCH)
    R(0,1.36,w,3.42,PUR)
    for c in (0,2.05):
        for k in (-1,0,1): x=c+k*.56; R(x-.25,1.42,.5,3.36,GRN); R(x-.222,1.448,.444,3.332,PUR); R(x-.21,1.46,.42,3.32,RED)
    R(0,3.42,w,3.5,CRM); R(0,3.5,w,3.6,DGRN)
    for i in range(82): R(i*w/82+.008,3.51,.034,3.59,CRM)
    R(0,3.6,w,3.86,GRN)
    n=20; p=w/n
    for i in range(n): # simple running meander
        x=i*p; a=.028
        R(x,3.64,p,3.64+a,CRM); R(x+.01,3.64,a,3.82,CRM); R(x+.01,3.82-a,p*.72,3.82,CRM); R(x+p*.72-a+.01,3.7,a,3.82,CRM); R(x+p*.36,3.7,p*.36,3.7+a,CRM)
    R(0,3.86,w,3.93,CRM); R(0,3.93,w,4.32,RED); R(0,4.11,w,4.125,DRED)
    for i in range(8): R(i*w/8-.007,3.93+(.19 if i%2 else 0),.014,4.125+(.19 if i%2 else 0),DRED)
    for c in (0,2.05): R(c-.09,4.03,.18,4.21,OCH)
    R(0,4.32,w,4.38,DOCH); R(0,4.38,w,4.56,DRED)
    for i in range(16): x=(i+.5)*w/16; R(x-.05,4.4,.1,4.54,OCH)
    R(0,4.56,w,4.62,CRM); R(0,4.62,w,4.75,OCH)
    for i in range(32): x=(i+.5)*w/32; R(x-.035,4.62,.07,4.69,DOCH)
    for c in (1.025,3.075):
        R(c-.27,.98,.54,1.1,PUR); R(c-.23,1.1,.46,1.17,'#7a4450'); R(c-.2,1.17,.4,1.24,PUR)
        R(c-.16,1.24,.32,4.05,OCH)
        for k in range(6): R(c-.14+k*.05,1.26,.016,4.03,DOCH)
        R(c+.16,1.24,.05,4.05,PUR)
        d.polygon([(round((c-.16)*S),round((h-4.05)*S)),(round((c+.16)*S),round((h-4.05)*S)),(round((c+.26)*S),round((h-4.36)*S)),(round((c-.26)*S),round((h-4.36)*S))],fill=OCH); R(c-.27,4.36,.54,4.42,CRM)
    im.save(f'{OUT}/layout_atrium.png')
def garden():
    w,h=4.2,4.2; im,d,R=mk(w,h,'#8fb3a6')
    R(0,0,w,.12,PUR); R(0,.12,w,.8,'#7c2a22'); R(0,.8,w,.86,CRM); R(0,.86,w,.93,PUR)
    for c in (0,2.1): R(c-.95,.2,1.9,.72,'#8f3529')
    for c in (1.05,3.15): R(c-.13,.93,.26,3.2,RED); R(c-.17,.93,.34,1.02,OCH); R(c-.18,3.1,.36,3.24,OCH)
    for k in range(-20,42): # low cane trellis
        x=k*.21; d.line([(x*S,(h-.95)*S),((x+.45)*S,(h-1.5)*S)],fill=OCH,width=8); d.line([(x*S,(h-1.5)*S),((x+.45)*S,(h-.95)*S)],fill=OCH,width=8)
    for c in (1.05,3.15): R(c-.13,.93,.26,3.2,RED)
    R(0,1.48,w,1.54,OCH); R(0,3.24,w,3.34,PUR); R(0,3.34,w,3.42,CRM); R(0,3.42,w,3.62,OCH); R(0,3.62,w,3.68,PUR); R(0,3.68,w,4.2,WHT)
    im.save(f'{OUT}/layout_garden.png')
def upper():
    w,h=4.1,2.733; im,d,R=mk(w,h,'#e8dcc0'); c=['#e6d6b2','#e9e0cb','#dcc79c','#cfd2bf','#e3cdb8']
    ch=.42
    for r in range(5):
        for i in range(5): x=i*w/5+(r%2)*w/10; y=.12+r*ch; R(x+.012,y+.012,w/5-.024,y+ch-.012,c[(i*3+r*2)%5]); R(x+.045,y+.045,w/5-.09,y+ch-.045,c[(i*3+r*2+1)%5])
    R(0,0,w,.12,DRED); R(0,2.22,w,2.28,DRED); R(0,2.28,w,2.5,OCH); R(0,2.5,w,2.55,PUR); R(0,2.55,w,2.733,WHT)
    im.save(f'{OUT}/layout_upper.png')
atrium(); garden(); upper()
