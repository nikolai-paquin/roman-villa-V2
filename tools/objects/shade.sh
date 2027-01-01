#!/bin/zsh
# Writes the simple shapes of all finished objects that the light bakes use. Run again after intake.mjs, before tools/house/make.sh: tools/objects/shade.sh
cd "${0:A:h}/../.."; l=(public/house/objects/*.glb(N:t:r) public/proof/objects/*.glb(N:t:r)); node tools/objects/shape.mjs far sources/objects/shade.json ${l:#guard*}; ls -la sources/objects/shade.json | awk '{print $5, "bytes"}'
