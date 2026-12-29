#!/bin/bash
# strip.sh out.jpg cols t1,t2,.. : frames at exact times on one sheet (4 at a time)
S=/tmp/claude-0/s/127974121083/scratchpad; export FC_NM=$S/fcweb/node_modules NODE_PATH=$(npm root -g); D=$(mktemp -d -p $S); cd "$(dirname "$0")"
python3 -c "
import sys;L=sys.argv[1].split(',')
for i in range(4): print(','.join(L[i::4]))" $3 | while read l; do [ -n "$l" ] && node render.mjs still $D $l 2>&1 | grep -v -E "GL Driver|^N " & wait -n 2>/dev/null; done & wait
sleep .1; python3 - $D $1 $2 <<'P'
import sys,glob
from PIL import Image,ImageDraw
F=sorted(glob.glob(sys.argv[1]+'/s_*.jpg')); c=int(sys.argv[3]); w=1980//c; h=w*16//9; o=Image.new('RGB',(w*c,h*((len(F)+c-1)//c)))
for i,f in enumerate(F): o.paste(Image.open(f).resize((w,h)),(i%c*w,i//c*h)); ImageDraw.Draw(o).text((i%c*w+4,i//c*h+4),f[-10:-4],fill=(255,255,0))
o.save(sys.argv[2],quality=88)
P
