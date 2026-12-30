#!/bin/zsh
# The whole day in five parts at once: who stood still, took too long, or shared a place.
cd "$(dirname "$0")/.."; D=$(mktemp -d); for a in 4 8 12 16 20; do node tools/day.ts $a 4 > $D/$a.txt 2>&1 & done; wait
for a in 4 8 12 16 20; do echo "== $a to $((a+4))"; grep -v 'walked":\|RESULT' $D/$a.txt | cut -c1-200; grep 'walked":' $D/$a.txt | grep -v 'rerouted":[0-3],' | cut -c1-170; done; rm -r $D
