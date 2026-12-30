#!/bin/zsh
# go.sh <id> <script> [args]: runs a cast script for one person. b_*.py scripts run inside the isolated Blender, the others in plain python.
D="${0:A:h}"; R="${D:h:h:h}"; who="$1"; f="$2"; shift 2
export WHO="$who"; # the steward's own folder is the accepted original; HOUSE=1 works on his copy for the household instead
[ "$who" = steward -a -z "$HOUSE" ] || export PERSON_SRC="$R/sources/person/cast/$who"
if [ -n "$PERSON_SRC" ] && [ ! -d "$PERSON_SRC" ]; then mkdir -p "$PERSON_SRC/tex" "$PERSON_SRC/parts" "$PERSON_SRC/renders"; for l in blender-home mh clips atlas.npz; do ln -s "$R/sources/person/$l" "$PERSON_SRC/$l"; done; fi
if [[ "$f" == b_* ]]; then
  export BLENDER_USER_RESOURCES="$R/sources/person/blender-home" BLENDER_USER_EXTENSIONS="$R/sources/person/blender-home/extensions"
  exec "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" --threads "${THREADS:-6}" --background --factory-startup --python-exit-code 1 --python "$D/$f" -- "$@"
fi
exec python3 "$D/$f" "$@"
