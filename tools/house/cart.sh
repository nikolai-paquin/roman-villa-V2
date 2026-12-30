#!/bin/zsh
# Models and packs the ox cart, its wheel and the picking baskets.   (SHOW=<picture.png> only takes a test picture of them)
cd "$(dirname "$0")/../.."; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p sources/house/cart public/house/cart
node -e "const fs=require('fs'); fs.writeFileSync('sources/house/cart/shell.json',JSON.stringify({...JSON.parse(fs.readFileSync('sources/house/'+(process.env.SHOW?'yard':'dine')+'/shell.json')),zone:'cart',quads:[],heroProps:[]}))"
$B --background --python tools/house/room.py -- cart 2>&1 | grep -E "triangles|Error|File \"|line"
if [[ -n $SHOW ]]; then NOBUILD=1 tools/house/look.sh cart ${STEP:-3} $SHOW $@; exit; fi
$B --background --python tools/house/export.py -- cart 2>&1 | grep -E "triangles|Error|File \""; node tools/house/pack.mjs cart --mesh-only
