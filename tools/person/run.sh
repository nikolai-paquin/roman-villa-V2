#!/bin/zsh
# Runs one build script in an isolated Blender: run.sh 01_base.py [args]
# The user's own Blender settings are never read or written.
D="${0:A:h}"; R="${D:h:h}"
export BLENDER_USER_RESOURCES="$R/sources/person/blender-home"
export BLENDER_USER_EXTENSIONS="$R/sources/person/blender-home/extensions"
B="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
s="$1"; shift
exec "$B" --threads "${THREADS:-6}" --background --factory-startup --python-exit-code 1 --python "$D/$s" -- "$@"
