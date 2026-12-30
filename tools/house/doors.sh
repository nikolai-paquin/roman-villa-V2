#!/bin/zsh
# Models and packs the door leaves that are not in the first download.
cd "$(dirname "$0")/../.."; B=/Applications/Blender.app/Contents/MacOS/Blender
node -e "
const fs=require('fs'); import('./worlds/roman-villa/estate.ts').then(({world})=>{ const had=new Set(JSON.parse(fs.readFileSync('public/proof/room/room.json')).loose), seen=new Map(); for(const d of world.doors) for(const l of d.leaves){ const k=(l.make??'leaf')+'_'+l.width.toFixed(2)+'_'+d.height.toFixed(2); if(!had.has(k)) seen.set(k,[l.width,d.height,l.make??'leaf',d.leaves.length]); }
fs.writeFileSync('sources/house/doors/shell.json',JSON.stringify({...JSON.parse(fs.readFileSync('sources/house/dine/shell.json')),zone:'doors',quads:[],heroProps:[],leaves:[...seen.values()]})); console.log([...seen.keys()].join(' ')); })"
$B --background --python tools/house/room.py -- doors 2>&1 | grep -E "triangles|Error|File \"|line"; $B --background --python tools/house/export.py -- doors 2>&1 | grep -E "triangles|Error|File \""; node tools/house/pack.mjs doors --mesh-only
