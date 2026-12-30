#!/bin/zsh
# drape.sh <id>: tunic dropped over this person's own body, belted, mended (12 mm grid)
D="${0:A:h}"; R="${D:h:h:h}"; T="${D:h}"; export WHO="$1"; export PERSON_SRC="$R/sources/person/cast/$1"
"$T/run.sh" 04a_drape.py .012 self | grep "still\|stretch\|Error\|^130" && "$T/run.sh" 04b_belt.py .012 self | tee "$PERSON_SRC/belt.log" | grep "waist\|gather\|stretch\|Error\|^210" && python3 "$T/04c_mend.py" 2>&1 | grep "slit\|stretch\|Error"
rm -f "$PERSON_SRC"/*.mdd
