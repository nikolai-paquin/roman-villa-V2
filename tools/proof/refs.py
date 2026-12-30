from PIL import Image
import os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sources/fresco')); Image.MAX_IMAGE_PIXELS=None
for n in ('247014_0','247015_0','247016_0','247017_4'): i=Image.open(f'../met/{n}.jpg').convert('RGB'); i.thumbnail((2048,2048)); i.save(f'ref_{n}.jpg',quality=92)
a=[Image.open(f'layout_{n}.png') for n in ('atrium','garden','upper')]; s=Image.new('RGB',(2100,900),'white'); x=0
for i in a: j=i.copy(); j.thumbnail((690,880)); s.paste(j,(x,0)); x+=700
s.save('/tmp/villa-lay.jpg')
