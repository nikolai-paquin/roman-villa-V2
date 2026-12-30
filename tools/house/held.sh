#!/bin/zsh
# Models and packs everything people hold in their hands.
cd "$(dirname "$0")/../.."; B=/Applications/Blender.app/Contents/MacOS/Blender
node -e "const fs=require('fs'); fs.writeFileSync('sources/house/held/shell.json',JSON.stringify({...JSON.parse(fs.readFileSync('sources/house/dine/shell.json')),zone:'held',quads:[],heroProps:[]}))"
$B --background --python tools/house/room.py -- held 2>&1 | grep -E "triangles|Error|File \"|line"; $B --background --python tools/house/export.py -- held 2>&1 | grep -E "triangles|Error|File \""; node tools/house/pack.mjs held --mesh-only
