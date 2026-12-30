#!/bin/zsh
# four looks at the neck and shoulders -> $1
cd "${0:A:h}"; ./run.sh look_glb.py person soft neck0:idle:0:0:.9:1.62:50:900x700:64 neck45:idle:4:45:.9:1.62:50:900x700:64 neck90:walk:.35:100:.9:1.62:50:900x700:64 neckm:walk:.9:-45:.9:1.62:50:900x700:64 2>&1 | grep -i "error\|line [0-9]"; cd ../../sources/person/renders; python3 -c "
from PIL import Image
L=[Image.open('p_%s_soft.jpg'%n) for n in ('neck0','neck45','neck90','neckm')]; o=Image.new('RGB',(1800,1400)); [o.paste(i,(900*(k%2),700*(k//2))) for k,i in enumerate(L)]; o.save('$1',quality=92)"
