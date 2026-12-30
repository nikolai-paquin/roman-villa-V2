#!/bin/zsh
# steward.sh: the household copy of the steward from his accepted parts: the family's cloth weights, whole fingertips, packed as public/house/people/steward.glb
D="${0:A:h}"; R="${D:h:h:h}"; cd "${D:h}" || exit 1; export HOUSE=1 WHO=steward PERSON_SRC="$R/sources/person/cast/steward"; H="$PERSON_SRC/parts"
for p in tunic limbs head head_cut belt sandals hair face_detail eyeballs; do cp "$R/sources/person/parts/$p.pkl" "$H/$p.pkl"; done
ck(){ "$@" 2>&1 | grep "LAID\|KEPT\|REDUCED\|new weights\|folded\|rror\|raw\|PACKED" | cut -c1-200; [ ${pipestatus[1]} -eq 0 ] || { echo "FAILED $*"; exit 1; }; }
# the same road as everybody else's: his doubled folds are opened and his tunic is fitted anew from the draped cloth (about 5 minutes)
ck python3 cast/unfold.py; ck python3 cast/lay.py; ck python3 cast/tunic_fit.py; ck python3 09_leather.py; ck python3 cut.py; ck cast/go.sh steward b_settle.py; ck python3 cast/extras.py; ck python3 cast/belt.py; ck python3 cast/even.py; ck cast/go.sh steward b_layer.py; ck ./run.sh reduce.py limbs_cut 6800 limbs_house; ck ./run.sh bake_ao.py; ck python3 11_cloth_tex.py garment; ck python3 cast/export.py steward; (cd "$R" && node tools/person/cast/pack_cast.mjs steward 2>&1 | grep PACKED); python3 cast/people.py | cut -c1-60
