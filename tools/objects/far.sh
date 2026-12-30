#!/bin/zsh
# A light version for an object of many loose pieces: far.sh <name> [triangles] [fineness]. Then: node tools/objects/intake.mjs <name>
R=${0:A:h:h:h}; T=$(mktemp -d); node $R/tools/objects/plain.mjs $R/sources/objects/$1.glb $T/$1.glb && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P $R/tools/objects/far.py -- $1 ${2:-1400} ${3:-100} $T/$1.glb 2>&1 | grep -E "^FAR|Error|Traceback"
