#!/bin/zsh
# dress.sh <id> [cloth|fit]: game garment, belt and shoes, hidden skin removed, occlusion, cloth textures, export, packing. cloth: only up to the finished layers; fit: only from there on (after new movements); wool: a guard's mail, sleeves and skirt again
D="${0:A:h}"; R="${D:h:h:h}"; T="${D:h}"; export WHO="$1"; export PERSON_SRC="$R/sources/person/cast/$1"; cd "$T" || exit 1; W='grep -v Warn'
ck(){ "$@" 2>&1 | grep -v "Warning\|lambda\|^Blender\|^Fra\|^Saved\|^Read\|quit\|^Info\|bpy.ops\|^ *$\|o = obs" | cut -c1-260; [ ${pipestatus[1]} -eq 0 ] || { echo "FAILED $1 $2"; exit 1; }; }
if [ "$2" != fit ] && [ "$2" != wool ]; then
[ "$1" = steward ] || ck python3 cast/unfold.py; ck python3 cast/lay.py; ck python3 cast/tunic_fit.py; ck python3 09_leather.py; ck python3 cut.py; ck cast/go.sh "$1" b_settle.py; ck python3 cast/extras.py; ck python3 cast/belt.py; ck python3 cast/even.py; grep -q "\"$1\".*feast=" cast/garb.py && ck python3 cast/feast.py; grep -q "\"$1\".*GUARD" cast/garb.py && { ck python3 cast/mail.py; if grep -q "\"$1\".*medals=True" cast/garb.py; then ck python3 cast/medals.py; fi; }; grep -q "\"$1\".*cloak" cast/garb.py && { ck python3 cast/cloak.py prep; ck cast/go.sh "$1" b_cloak.py; ck python3 cast/cloak.py post; };
fi
[ "$2" = cloth ] && exit 0
only=(); grep -q "\"$1\".*GUARD" cast/garb.py && only=(idle walk turn_left turn_right listen talk_a talk_b sit sit_down sit_eat sit_talk sit_sew get_on lie_down sleep arms stick guard command drill)      # a guard is fitted to what guards do
if [ "$2" = wool ]; then ck python3 cast/mail.py; grep -q "\"$1\".*medals=True" cast/garb.py && ck python3 cast/medals.py; fi; [ ${#only} -gt 0 ] && ck python3 cast/wool.py
ck cast/go.sh "$1" b_layer.py $only
lim=6800; grep -A0 "\"$1\"" cast/garb.py | grep -q 'shoes="bare"' && lim=8800; hands=(); [ ${#only} -gt 0 ] && { lim=3000; hands=(hands=2000); }      # a guard's hands are seen from near, round a spear or a shield's edge: they keep two thirds of their triangles
ck ./run.sh reduce.py limbs_cut $lim limbs_house $hands; [ "$2" = wool ] || ck ./run.sh bake_ao.py; [ ${#hands} -gt 0 ] && ck python3 cast/hands.py; ck python3 11_cloth_tex.py garment
ck python3 cast/export.py "$1"; (cd "$R" && node tools/person/cast/pack_cast.mjs "$1" 2>&1 | grep "PACKED\|KB:\|Error" | cut -c1-700); python3 cast/people.py
