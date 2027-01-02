#!/bin/zsh
# far.sh [id ...]: the light figures for the distance, from the finished people in sources/person/build/house, packed as far_tunic.glb and far_dress.glb
D="${0:A:h}"; R="${D:h:h:h}"; cd "${D:h}" || exit 1; [ $# -gt 0 ] || set -- steward owner lady hairdresser cook overseer picker shepherd doorkeeper watchman carter treader1 treader2 presser1 presser2 vilica gardener birdkeeper picker2 picker3 neighbour neighbourwife lyrist piper escort captain guard1 guard2 guard3 guard4 guard5
export D; one() { export FAR="_$1"; cd "${D:h}"; python3 cast/far_one.py prep $1 && ./run.sh cast/b_far.py 2>&1 | grep "rror" ; python3 cast/far_one.py post $1 && rm -f ../../sources/person/build/house/far_[ab]_$1.npz || { echo "FAILED far $1"; return 1; } }
n=0; for w in "$@"; do one $w & (( ++n % 4 )) || wait; done; wait      # four at a time
python3 cast/far.py && cd "$R" && node tools/person/cast/pack_cast.mjs far_tunic far_dress && cd "${D:h}" && python3 cast/people.py
