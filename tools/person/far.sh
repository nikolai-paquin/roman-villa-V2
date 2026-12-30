#!/bin/zsh
# light model: every part collapsed to a share of about 6,500 triangles
D="${0:A:h}"; cd "$D"
./run.sh reduce.py head_cut 1500 head_far | grep "REDUCED\|Error"; ./run.sh reduce.py eyeballs 160 eyeballs_far | grep "REDUCED\|Error"; ./run.sh reduce.py limbs_cut 1900 limbs_far | grep "REDUCED\|Error"; ./run.sh reduce.py leather_all 700 leather_far | grep "REDUCED\|Error"
./run.sh reduce.py hair_shell 700 hair_far | grep 'REDUCED\|Error'
