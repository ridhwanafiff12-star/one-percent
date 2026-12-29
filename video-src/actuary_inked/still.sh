#!/bin/bash
# one still per shot (at 66% through), 4 at a time -> contact sheets
S=/tmp/claude-0/s/127974121083/scratchpad; export FC_NM=$S/fcweb/node_modules NODE_PATH=$(npm root -g); rm -rf $S/zl/st $S/zl/sh_*; cd "$(dirname "$0")"
for l in $(python3 -c "
import json;q=json.load(open('q.json'))+[105.4]
L=[round(a+(b-a)*${1:-.66},2) for a,b in zip(q,q[1:])]
for i in range(4): print(','.join(map(str,L[i::4])))"); do node render.mjs still $S/zl/st $l & done; wait
python3 $S/fsh.py $S/zl/st $S/zl/sh_ 330 6 ${2:-18}; ls $S/zl/sh_*
