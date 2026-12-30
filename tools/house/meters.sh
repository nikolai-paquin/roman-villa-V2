#!/bin/zsh
# Light meters for the whole house. Run again when rooms or lamps have changed: tools/house/meters.sh [samples]
cd "$(dirname "$0")/../.."; node tools/house/export-shell.ts all | tail -1; node tools/house/rooms-of-meters.ts
/Applications/Blender.app/Contents/MacOS/Blender --background --python tools/house/meters.py -- all ${1:-512} 2>&1 | grep -E "finished|meters|lamps|baked|Error|File \"|line"; python3 tools/house/meters.py pack
