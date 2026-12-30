#!/bin/bash
# sheet.sh out.jpg columns t1,t2,...  -> contact sheet of those moments (4 browsers at once). Needs FC_NM and NODE_PATH
D=$(mktemp -d); IFS=, read -ra A <<< "$3"; H=$(dirname "$(readlink -f "$0")")
for k in 0 1 2 3; do L=(); for ((i=k;i<${#A[@]};i+=4)); do L+=("${A[i]}"); done; [ ${#L[@]} -gt 0 ] && (node "$H/render.mjs" still "$D" "$(IFS=,; echo "${L[*]}")" | grep -v '^N' ) & done; wait
python3 - "$D" "$1" "$2" "${WD:-300}" <<'PY'
import sys,glob,os
from PIL import Image,ImageDraw
d,o,c,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=sorted(glob.glob(d+'/s_*.jpg')); h=w*16//9; S=Image.new('RGB',(c*w,-(-len(F)//c)*h))
for i,f in enumerate(F): S.paste(Image.open(f).resize((w,h)),(i%c*w,i//c*h)); ImageDraw.Draw(S).text((i%c*w+5,i//c*h+4),os.path.basename(f)[2:-4],fill=(255,255,0))
S.save(o,quality=90)
PY
