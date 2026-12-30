#!/bin/zsh
# Models, lights and packs zones, one after another: tools/house/make.sh <zone> ...   (SPP=samples; STEPS=... to bake only some)
cd "$(dirname "$0")/../.."; B=/Applications/Blender.app/Contents/MacOS/Blender
# Only one light bake at a time on this machine: whoever comes second waits here.
L=sources/house/.bake.lock; free(){ [[ -f $L/pid && $(cat $L/pid) == $$ ]] && rm -rf $L; }; trap free EXIT; trap 'free; exit 1' INT TERM
while ! mkdir $L 2>/dev/null; do P=$(cat $L/pid 2>/dev/null); [[ -n $P ]] && ! kill -0 $P 2>/dev/null && rm -rf $L; sleep 3; done; echo $$ > $L/pid
for Z in $@; do node tools/house/export-shell.ts $Z | tail -1; $B --background --python tools/house/room.py -- $Z 2>&1 | grep -E "light points|triangles,|Error|File \""
  [[ sources/house/$Z/room.blend -nt sources/house/$Z/shell.json ]] || { echo "$Z: the model was NOT rebuilt (see the error above); nothing baked"; exit 1; }
  $B --background --python tools/house/export.py -- $Z 2>&1 | grep -E "Error|File \"" ; node tools/house/pack.mjs $Z --mesh-only
  $B --background --python tools/house/bake.py -- $Z ${SPP:-384} ${STEPS:-0,1,2,3,4,5,6,7,night,lamps} 2>&1 | grep -E "baked|Error|File \""; python3 tools/house/pack.py $Z 2>&1 | grep -v Warn | tail -1; node tools/house/pack.mjs $Z --light-only; du -sh public/house/$Z | cut -f1; done
