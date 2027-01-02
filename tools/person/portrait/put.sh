#!/bin/zsh
# put.sh <id> ...: puts heads made by one.sh on their bodies and packs those people for the page (public/house/people/<id>.glb). About a minute each; clothes are not touched.
D="${0:A:h}"; R="${D:h:h:h}"; cd "${D:h}" || exit 1; export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
for w in "$@"; do
  export WHO="$w" HOUSE=1 PERSON_SRC="$R/sources/person/cast/$w"; L="$R/sources/person/portrait/$w/put.txt"
  { nice python3 -W ignore portrait/join.py "$w" && ONLY=skin_head THREADS=3 nice ./run.sh bake_ao.py && nice python3 -W ignore cast/export.py "$w" && (cd "$R" && nice node tools/person/cast/pack_cast.mjs "$w"); } > "$L" 2>&1 && grep "PACKED" "$L" || { echo "FAILED $w"; tail -5 "$L"; }
done
