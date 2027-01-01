#!/bin/zsh
# gear.sh: the guards' helmets, swords, shield, spear, greaves, sticks -> public/house/people/gear.glb
D="${0:A:h}"; R="${D:h:h:h}"; cd "$R" || exit 1; node tools/person/cast/gear.mjs plain && python3 tools/person/cast/gear.py shape && /Applications/Blender.app/Contents/MacOS/Blender --threads 4 --background --factory-startup --python-exit-code 1 --python tools/person/cast/b_gear.py -- helmet crested 2>&1 | grep "BAKED\|thinned\|rror"; python3 tools/person/cast/gear.py && node tools/person/cast/gear.mjs pack 2>&1 | grep "KB:\|GEAR\|rror"
