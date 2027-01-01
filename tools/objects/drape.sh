#!/bin/zsh
# Throws a hide over furniture: drape.sh <flat> <furniture> <name> x z turn [scale]   e.g. drape.sh leopardflat bed leopardthrow .1 0 90
R=${0:A:h:h:h}; T=$(mktemp -d); O=$R/sources/objects; node $R/tools/objects/shape.mjs near $T/s.json $2 && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $R/tools/objects/drape.py -- $O/$1.glb $T/s.json $2 $O/$3.glb "${@:4}" 2>&1 | grep -E "DRAPE|Error|Traceback|line"
