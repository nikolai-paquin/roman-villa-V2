#!/bin/zsh
# Builds a zone and lays its test pictures out on one sheet: tools/house/look.sh <zone> <step> <out.png> x,z,yaw,pitch[,fov[,exposure]] ...   (NOBUILD=1 keeps the last model)
cd "$(dirname "$0")/../.."; B=/Applications/Blender.app/Contents/MacOS/Blender; Z=$1; T=$2; O=$3; shift 3; D=$(mktemp -d)
[[ -n $NOBUILD ]] || { node tools/house/export-shell.ts $Z | tail -1; $B --background --python tools/house/room.py -- $Z 2>&1 | grep -E "light points|triangles|Error|error|File \"|do not fit" }
SPP=${SPP:-40} RES=${RES:-900x560} $B --background --python tools/house/preview.py -- $Z $D $T $@ 2>&1 | grep -E "Error|error|File \""
python3 - $D $O <<'P'
import sys,glob
from PIL import Image
F=sorted(glob.glob(sys.argv[1]+'/*.png'),key=lambda f:int(f.split('_')[-1][:-4])); I=[Image.open(f).convert('RGB') for f in F]; w,h=I[0].size; c=1 if len(I)==1 else 2; W=Image.new('RGB',(c*(w+4),-(-len(I)//c)*(h+4)))
for i,a in enumerate(I): W.paste(a,((i%c)*(w+4),(i//c)*(h+4)))
W.save(sys.argv[2])
P
rm -rf $D
