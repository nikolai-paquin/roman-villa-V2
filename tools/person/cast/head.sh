#!/bin/zsh
# head.sh <id>: paints skin, builds eyes, brows, lashes, teeth, hair and beard on the canonical head, then fits them to the person
D="${0:A:h}"; R="${D:h:h:h}"; T="${D:h}"; export WHO="$1"; export PERSON_SRC="$R/sources/person/cast/$1"; mkdir -p "$PERSON_SRC/tex" "$PERSON_SRC/parts" "$PERSON_SRC/renders"
for l in blender-home mh clips atlas.npz mhparts.npz; do [ -e "$PERSON_SRC/$l" ] || ln -s "$R/sources/person/$l" "$PERSON_SRC/$l"; done
for s in head limbs; do [ -e "$PERSON_SRC/tex/raster_${s}_2048.npz" ] || ln -s "$R/sources/person/tex/raster_${s}_2048.npz" "$PERSON_SRC/tex/raster_${s}_2048.npz"; done
cd "$PERSON_SRC/parts" && CANON=1 python3 "$T/06_head.py" || exit 1
[ "$1" = hairdresser -o "$1" = lady -o "$1" = picker -o "$1" = vilica -o "$1" = birdkeeper -o "$1" = picker3 -o "$1" = neighbourwife -o "$1" = lyrist ] && { CANON=1 python3 "$D/hairdo.py" || exit 1; }
for p in head limbs face_detail hair hairdo scarf eyeballs; do [ -e $p.pkl ] && mv $p.pkl c_$p.pkl; done
[ "$2" = noskin ] || { CANON=1 python3 "$T/05_skin.py" head 2048 && CANON=1 python3 "$T/05_skin.py" limbs ${LIMBS:-1024} } || exit 1
python3 "$D/warp.py"
