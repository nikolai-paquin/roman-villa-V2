#!/bin/zsh
# one.sh <id> [skin]: one person's head out of their portrait: shape, movements, skin. Pictures to check go to sources/person/portrait/<id>/see-*.jpg. skin: only the last step.
cd "${0:A:h}"; n="$1"; O="../../../sources/person/portrait/$n"; mkdir -p "$O"
{ [ "$2" = skin ] || { nice python3 new.py "$n" "$O/see-fit.jpg" && nice python3 build.py "$n" "$O/see-moves.jpg"; } && nice python3 skin.py "$n" "$O/see-skin.jpg" && { python3 -c "from who import WHO; import sys; sys.exit(not WHO['$n'].get('shaved'))" && nice python3 crown.py "$n" || true; }; } > "$O/log.txt" 2>&1 && echo "HEAD $n ready" || { echo "HEAD $n FAILED"; tail -3 "$O/log.txt"; }
