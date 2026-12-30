#!/bin/zsh
# dress.sh <id>: game garment, belt and shoes, hidden skin removed, occlusion, cloth textures, export, packing
D="${0:A:h}"; R="${D:h:h:h}"; T="${D:h}"; export WHO="$1"; export PERSON_SRC="$R/sources/person/cast/$1"; cd "$T" || exit 1; W='grep -v Warn'
ck(){ "$@" 2>&1 | grep -v "Warning\|lambda\|^Blender\|^Fra\|^Saved\|^Read\|quit\|^Info\|bpy.ops\|^ *$\|o = obs" | cut -c1-260; [ ${pipestatus[1]} -eq 0 ] || { echo "FAILED $1 $2"; exit 1; }; }
[ "$1" = steward ] || ck python3 cast/unfold.py; ck python3 cast/lay.py; ck python3 cast/tunic_fit.py; ck python3 09_leather.py; ck python3 cut.py; ck cast/go.sh "$1" b_settle.py; ck python3 cast/extras.py; ck python3 cast/belt.py; ck python3 cast/even.py; grep -q "\"$1\".*feast=" cast/garb.py && ck python3 cast/feast.py; grep -q "\"$1\".*cloak" cast/garb.py && { ck python3 cast/cloak.py prep; ck cast/go.sh "$1" b_cloak.py; ck python3 cast/cloak.py post; }; ck cast/go.sh "$1" b_layer.py
lim=6800; grep -A0 "\"$1\"" cast/garb.py | grep -q 'shoes="bare"' && lim=8800; ck ./run.sh reduce.py limbs_cut $lim limbs_house; ck ./run.sh bake_ao.py; ck python3 11_cloth_tex.py garment
ck python3 cast/export.py "$1"; (cd "$R" && node tools/person/cast/pack_cast.mjs "$1" 2>&1 | grep "PACKED\|KB:\|Error" | cut -c1-700); python3 cast/people.py
