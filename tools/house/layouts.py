"""Flat wall layouts, in metres, that the paintings of the other rooms are made over. Run: python3 tools/house/layouts.py"""
from PIL import Image, ImageDraw
import math, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sources/fresco')
RED='#a8322a'; DRED='#7d221e'; OCH='#d6a03c'; DOCH='#a87324'; PUR='#4a2a30'; GRN='#7fa08c'; DGRN='#54776a'; CRM='#e6d9b8'; BRN='#6a4a34'; WHT='#efe6cf'; BLK='#1f1a1c'; SKY='#9fc0c4'; SEA='#2f5f6e'; LEAF='#4f6b3a'; ROSE='#c98a72'
class L:
    def __init__(s,w,h,bg,S=400): s.w,s.h,s.S=w,h,S; s.im=Image.new('RGB',(round(w*S),round(h*S)),bg); s.d=ImageDraw.Draw(s.im)
    def R(s,x,y0,ww,y1,c):
        for k in (-s.w,0,s.w): s.d.rectangle([round((x+k)*s.S),round((s.h-y1)*s.S),round((x+ww+k)*s.S)-1,round((s.h-y0)*s.S)-1],fill=c)
    def E(s,x,y,a,b,c):
        for k in (-s.w,0,s.w): s.d.ellipse([(x+k-a)*s.S,(s.h-y-b)*s.S,(x+k+a)*s.S,(s.h-y+b)*s.S],fill=c)
    def P(s,pts,c):
        for k in (-s.w,0,s.w): s.d.polygon([((x+k)*s.S,(s.h-y)*s.S) for x,y in pts],fill=c)
    def line(s,pts,c,t):
        for k in (-s.w,0,s.w): s.d.line([((x+k)*s.S,(s.h-y)*s.S) for x,y in pts],fill=c,width=max(2,round(t*s.S)),joint='curve')
    def garland(s,x0,x1,y,drop,c=LEAF,t=.07):
        n=28; s.line([(x0+(x1-x0)*i/n,y-drop*math.sin(math.pi*i/n)) for i in range(n+1)],c,t)
        for i in range(2,n-1,3): a=i/n; s.E(x0+(x1-x0)*a,y-drop*math.sin(math.pi*a),.035,.035,(OCH,RED,PUR)[i%3])
    def column(s,x,y0,y1,w,c=OCH,dk=DOCH,cap=CRM):
        s.R(x-w*.75,y0,w*1.5,y0+.05,cap); s.R(x-w*.62,y0+.05,w*1.24,y0+.11,dk); s.R(x-w/2,y0+.11,w,y1-.24,c)
        for i in range(5): s.R(x-w/2+w*(i+.6)/5.4,y0+.13,w*.05,y1-.26,dk)
        s.P([(x-w/2,y1-.24),(x+w/2,y1-.24),(x+w*.8,y1-.05),(x-w*.8,y1-.05)],c); s.R(x-w*.85,y1-.05,w*1.7,y1,cap); s.R(x+w/2-w*.12,y0+.11,w*.12,y1-.24,dk)
    def meander(s,y,n,c,bh=.18):
        p=s.w/n; a=bh*.15
        for i in range(n): x=i*p; s.R(x,y,p,y+a,c); s.R(x+.01,y,a,y+bh,c); s.R(x+.01,y+bh-a,p*.72,y+bh,c); s.R(x+p*.72-a+.01,y+bh*.33,a,y+bh,c); s.R(x+p*.36,y+bh*.33,p*.36,y+bh*.33+a,c)
    def save(s,n): s.im.save(f'{OUT}/layout_{n}.png'); print(n,s.im.size)
def cornice(l,y): # painted brackets under a shelf
    l.R(0,y,l.w,y+.06,CRM); l.R(0,y+.06,l.w,y+.17,DRED)
    for i in range(20): x=(i+.5)*l.w/20; l.R(x-.045,y+.07,.09,y+.16,OCH)
    l.R(0,y+.17,l.w,y+.25,CRM)
def dining():
    l=L(4,4,DRED); l.R(0,0,4,.13,BLK); l.R(0,.13,4,.8,PUR)
    for i in range(4): l.R(i+.06,.2,.88,.73,('#6d3a34','#5f6f4c')[i%2]); l.R(i+.12,.26,.76,.67,('#7f4a3e','#74845c')[i%2])
    l.R(0,.8,4,.86,CRM); l.R(0,.86,4,1.0,OCH); l.R(0,.96,4,1.02,CRM)
    l.R(.2,1.02,1.6,3.25,RED); l.R(.32,1.14,1.36,3.05,'#b33c30')                                    # a red screen
    l.garland(.3,1.7,2.95,.55); l.E(1,2.3,.13,.16,CRM); l.E(.95,2.33,.02,.02,BLK); l.E(1.05,2.33,.02,.02,BLK); l.E(1,2.23,.035,.02,BLK)
    l.R(2.2,1.02,1.6,3.25,SKY); l.R(2.2,1.02,1.6,1.55,ROSE); l.R(2.2,1.5,1.6,1.56,CRM)            # an open view over a low wall
    l.R(2.5,1.56,1.0,1.7,CRM)
    for i in range(6): l.R(2.55+i*.17,1.7,.06,2.35,WHT)
    l.R(2.48,2.35,1.04,2.45,CRM); l.P([(2.45,2.45),(3.55,2.45),(3,2.72)],ROSE); l.E(2.32,1.95,.14,.42,LEAF); l.E(3.7,1.95,.13,.45,LEAF)
    l.E(1.0,1.2,.2,.05,GRN); l.R(.82,1.02,.36,1.18,GRN)
    for dx,c in ((-.1,OCH),(0,PUR),(.1,RED),(-.05,LEAF),(.06,OCH)): l.E(1+dx,1.26,.06,.06,c)
    l.E(3.35,1.12,.16,.07,SEA); l.E(3.5,1.2,.05,.05,SEA)                                             # a bird on the ledge
    for x in (0,2): l.column(x,1.02,3.3,.24)
    l.R(0,3.3,4,3.36,CRM); l.R(0,3.36,4,3.56,GRN); l.meander(3.37,20,CRM); cornice(l,3.56); l.R(0,3.81,4,4,WHT); l.save('dining')
def library():
    l=L(4,4,PUR); l.R(0,0,4,.14,BLK); l.R(0,.14,4,.9,'#3c2429')
    for c in (1,3): l.R(c-.85,.24,1.7,.8,'#5a2f2c'); l.R(c-.78,.31,1.56,.73,'#6b3a30')
    l.R(0,.9,4,.96,CRM); l.R(0,.96,4,1.06,DGRN)
    for c in (1,3): l.R(c-.76,1.12,1.52,3.0,OCH); l.R(c-.72,1.16,1.44,2.96,DOCH); l.R(c-.69,1.19,1.38,2.93,'#dbab4a')
    l.R(1-.36,1.75,.72,2.4,CRM); l.R(1-.33,1.78,.66,2.37,'#c98f3a'); l.R(1-.33,1.78,.66,1.95,'#a8742b'); l.R(.86,1.93,.12,2.2,CRM); l.P([(.82,2.2),(1.02,2.2),(.92,2.28)],CRM); l.E(1.2,2.08,.08,.16,'#7d5a22')
    l.R(3-.36,1.75,.72,2.4,CRM); l.R(3-.33,1.78,.66,2.37,'#c98f3a'); l.R(3-.33,1.78,.66,1.92,'#8a6a3a'); l.P([(2.8,1.95),(3.2,1.95),(3.13,1.86),(2.87,1.86)],BRN); l.P([(3,1.98),(3,2.25),(3.17,1.98)],CRM)
    for c in (0,2): # tall candelabra between the panels
        l.R(c-.012,1.1,.024,2.95,OCH)
        for y,a in ((1.14,.12),(1.45,.07),(1.8,.1),(2.15,.06),(2.5,.09),(2.8,.05)): l.E(c,y,a,.035,OCH); l.E(c,y+.05,a*.5,.03,GRN)
    l.R(0,3.05,4,3.12,CRM); l.R(0,3.12,4,3.52,DRED)
    for i in range(4): # an attic shelf with rolls, a mask, a jug
        x=i+.5; l.R(x-.42,3.15,.84,3.49,BLK); l.R(x-.42,3.15,.84,3.19,BRN)
    for i in range(5): l.E(.3+i*.1,3.24,.045,.045,CRM); l.E(2.3+i*.1,3.24,.045,.045,CRM)
    l.E(1.5,3.32,.1,.13,CRM); l.R(3.42,3.19,.16,3.4,GRN); l.E(3.5,3.42,.05,.05,GRN); cornice(l,3.54); l.R(0,3.79,4,4,WHT); l.save('library')
def lady():
    l=L(4,4,SKY); l.R(0,0,4,.12,PUR); l.R(0,.12,4,.85,'#c9b27e')
    for i in range(4): l.R(i+.05,.18,.9,.79,('#b98f5e','#9fb09a','#c9a57c','#8fa39a')[i]); l.E(i+.35,.5,.2,.1,'#d9c79a'); l.E(i+.65,.42,.16,.12,'#a8825a')
    l.R(0,.85,4,.92,CRM); l.R(0,.92,4,1.02,RED)
    B=[(.35,1.02,.45,2.0,'#d9b98a'),(.75,1.02,.5,2.45,'#c98a72'),(1.2,1.02,.45,2.15,'#e6d3a8'),(.45,1.95,.5,2.85,'#c9a878'),(.95,2.3,.6,3.0,'#e2cfa6'),(1.35,1.9,.35,2.7,'#b8745c')] # a hill town
    for x,y0,w,y1,c in B: l.R(x,y0,w,y1,c); l.P([(x-.05,y1),(x+w+.05,y1),(x+w/2,y1+.14)],'#a4553c'); l.R(x+w*.2,y0+(y1-y0)*.5,w*.2,y0+(y1-y0)*.72,PUR); l.R(x+w*.6,y0+(y1-y0)*.2,w*.18,y0+(y1-y0)*.45,PUR); l.R(x+w*.05,y0+(y1-y0)*.47,w*.9,y0+(y1-y0)*.5,CRM)
    l.R(.2,1.02,1.6,1.5,ROSE); l.R(.72,1.02,.56,1.95,DRED); l.R(.78,1.06,.44,1.88,OCH); l.R(.99,1.06,.02,1.88,DRED)
    l.R(2.2,1.02,1.6,3.2,'#8fb0a0'); l.R(2.2,1.02,1.6,1.65,'#b8503a'); l.R(2.2,1.6,1.6,1.68,CRM)              # a grotto garden with a round shrine
    l.E(2.35,2.0,.18,.5,LEAF); l.E(3.68,2.0,.16,.5,LEAF); l.R(2.62,1.68,.76,1.78,CRM)
    for i in range(5): l.R(2.66+i*.16,1.78,.05,2.4,WHT)
    l.R(2.6,2.4,.8,2.5,OCH); l.P([(2.55,2.5),(3.45,2.5),(3,2.85)],'#c98a72'); l.R(2.96,1.78,.08,2.2,GRN); l.garland(2.25,3.75,3.1,.3)
    for x in (0,2):
        l.column(x,1.02,3.25,.24,RED,DRED); 
        for k in range(9): l.E(x+(.09 if k%2 else -.09),1.3+k*.21,.05,.05,OCH)
    l.R(0,3.25,4,3.32,CRM); l.R(0,3.32,4,3.52,OCH); l.meander(3.335,16,DRED,.17); cornice(l,3.52); l.R(0,3.77,4,4,WHT); l.save('lady')
def owner():
    l=L(4,4,BLK); l.R(0,0,4,.14,BLK); l.R(0,.14,4,.88,'#5b2a2c'); 
    for i in range(3): l.R(i*4/3+.05,.22,4/3-.1,.8,'#6f3532')
    l.R(0,.88,4,.94,CRM); l.R(0,.94,4,1.04,DGRN)
    for c,f in ((1,'#241d20'),(3,'#241d20')): l.R(c-.72,1.1,1.44,3.05,RED); l.R(c-.66,1.16,1.32,2.99,f); l.R(c-.63,1.19,1.26,2.96,BLK)
    for c in (1,3): # a gold tripod stand with leaves, a small swan above
        l.R(c-.01,1.25,.02,2.4,OCH); l.E(c,2.42,.14,.03,OCH); l.E(c,1.7,.09,.02,OCH); l.P([(c-.2,1.22),(c-.17,1.22),(c,1.6)],OCH); l.P([(c+.2,1.22),(c+.17,1.22),(c,1.6)],OCH); l.E(c,2.62,.11,.05,CRM); l.line([(c+.08,2.62),(c+.13,2.72),(c+.09,2.78)],CRM,.02); l.garland(c-.6,c+.6,2.93,.16,DGRN,.03)
    for c in (0,2): l.column(c,1.04,3.12,.2,OCH,DOCH)
    l.R(0,3.12,4,3.18,CRM); l.R(0,3.18,4,3.52,RED)
    for i in range(5): x=i*.8+.4; l.E(x-.17,3.33,.12,.06,OCH); l.E(x+.17,3.33,.12,.06,OCH); l.R(x-.02,3.22,.04,3.46,CRM)
    cornice(l,3.52); l.R(0,3.77,4,4,WHT); l.save('owner')
def children():
    l=L(4,4,WHT); l.R(0,0,4,.12,DRED); l.R(0,.12,4,.8,'#c9803a')
    for i in range(4): l.R(i+.06,.19,.88,.73,OCH); l.E(i+.5,.36,.16,.08,BRN if i%2 else CRM); l.E(i+.66,.45,.06,.06,BRN if i%2 else CRM); l.R(i+.2,.24,.6,.27,LEAF)
    l.R(0,.8,4,.86,CRM); l.R(0,.86,4,.95,RED)
    for i in range(4): c=i+.5; l.R(i+.1,1.02,.8,2.7,'#e3bf6a' if i%2 else '#a9c3ae'); l.R(i+.15,1.07,.7,2.65,'#eac97a' if i%2 else '#b6cdb8'); l.garland(i+.14,i+.86,2.55,.22,LEAF,.05); l.E(c,1.75,.09,.055,SEA if i%2 else RED); l.E(c+.1,1.82,.035,.035,SEA if i%2 else RED); l.line([(c-.25,1.68),(c+.25,1.69)],BRN,.02); l.E(c-.17,1.65,.03,.03,RED); l.E(c-.12,1.64,.03,.03,RED); l.R(c-.13,1.1,.26,1.28,DOCH); l.E(c,1.3,.13,.06,(PUR,RED)[i%2])
    for i in range(4): l.R(i-.03,.95,.06,2.78,RED); l.E(i,2.78,.08,.05,OCH)
    l.R(0,2.8,4,2.86,CRM); l.R(0,2.86,4,3.3,'#b6cdb8')
    for i in range(8): x=(i+.5)*.5; l.E(x,3.08,.13,.13,RED if i%2 else OCH); l.E(x,3.08,.07,.07,CRM)
    cornice(l,3.32); l.R(0,3.57,4,4,WHT); l.save('children')
def bath():
    l=L(4,3,SEA); l.R(0,0,4,.12,'#16303c'); l.R(0,.12,4,.95,'#1f4756')
    for i in range(8): x=.25+i*.5; y=.35+(i*37%5)*.09; l.E(x,y,.14,.05,('#d9c79a','#c98a72','#9fb09a')[i%3]); l.P([(x-.13,y),(x-.21,y+.06),(x-.21,y-.06)],('#d9c79a','#c98a72','#9fb09a')[i%3])
    l.R(0,.95,4,1.02,CRM); l.R(0,1.02,4,1.1,DRED)
    for c in (1,3): l.R(c-.86,1.18,1.72,2.35,CRM); l.R(c-.82,1.22,1.64,2.31,'#7fb0b0'); l.R(c-.82,1.22,1.64,1.7,'#3f7c86'); 
    l.P([(.6,1.62),(1.4,1.62),(1.25,1.48),(.75,1.48)],BRN); l.P([(1,1.64),(1,2.15),(1.32,1.66)],WHT); l.R(2.5,1.7,.35,1.95,'#e6d3a8'); l.R(2.95,1.7,.5,1.85,'#d9b98a'); l.P([(2.95,1.85),(3.45,1.85),(3.2,1.97)],'#a4553c'); l.E(3.65,1.82,.08,.2,LEAF)
    for c in (0,2): l.R(c-.07,1.1,.14,2.42,WHT); l.R(c-.1,2.42,.2,2.48,OCH); l.R(c-.1,1.1,.2,1.16,OCH)
    l.R(0,2.45,4,2.52,CRM); l.R(0,2.52,4,2.74,SEA)
    for i in range(16): x=(i+.5)*.25; l.E(x,2.63,.1,.075,CRM); l.E(x+.03,2.61,.06,.05,SEA)
    l.R(0,2.74,4,2.8,DRED); l.R(0,2.8,4,3,WHT); l.save('bath')
def court():
    l=L(7.45,3.2,'#8fb4b4',480); l.R(0,0,7.45,.16,PUR); l.R(0,.16,7.45,.5,'#6b8050')
    for i in range(30): x=i*.2483; l.line([(x,.2),(x+.25,.62)],OCH,.022); l.line([(x,.62),(x+.25,.2)],OCH,.022)
    l.R(0,.6,7.45,.66,OCH); l.R(0,.66,7.45,1.2,'#5d7a4a')
    for i in range(15): x=.25+i*.5; l.E(x,1.05+(i%3)*.07,.3,.32,(LEAF,'#41603a','#6b8a4c')[i%3])
    for i in range(12): l.E(.3+i*.62,1.0+(i*7%5)*.08,.05,.05,('#d98a9a',WHT,'#c9403a')[i%3])
    for x,h_ in ((.95,2.5),(2.8,2.35),(4.7,2.55),(6.5,2.4)): l.R(x-.03,.9,.06,h_-.3,BRN); l.E(x,h_-.1,.48,.44,'#4f7040'); [l.E(x+dx,h_+dy,.05,.05,OCH) for dx,dy in ((-.2,.1),(.15,-.2),(.25,.12),(-.1,-.3),(.02,.2))]
    l.R(3.62,.66,.16,1.25,CRM); l.E(3.7,1.32,.36,.1,CRM); l.E(3.7,1.36,.31,.05,SEA); l.E(3.45,1.47,.08,.05,CRM); l.E(1.9,2.3,.09,.045,SEA); l.E(5.6,2.5,.09,.045,'#c98a4a')
    l.R(0,2.95,7.45,3.0,DRED); l.R(0,3.0,7.45,3.14,OCH); l.R(0,3.14,7.45,3.2,DRED); l.save('court')
def hall():
    l=L(4,4,RED); l.R(0,0,4,.13,BLK); l.R(0,.13,4,.88,DGRN)
    for i in range(4): l.R(i+.04,.2,.92,.8,('#3f5c4c','#6d3a34')[i%2]); l.R(i+.12,.28,.76,.72,('#4d6e5a','#7f463c')[i%2])
    l.R(0,.88,4,.93,CRM); l.R(0,.93,4,1.0,'#3f5c4c'); l.R(0,1.0,4,2.95,RED)
    l.R(0,2.95,4,3.0,CRM); l.R(0,3.0,4,3.2,GRN); l.meander(3.01,18,CRM,.17); l.R(0,3.2,4,3.26,DRED)
    for i in range(8): l.R(i*.5+.02,3.28,.46,3.6,('#c9a24a','#8d3a30','#5f7f6c','#b98f5e')[i%4])
    cornice(l,3.62); l.R(0,3.87,4,4,WHT); l.save('hall')
for f in (dining,library,lady,owner,children,bath,court,hall): f()
