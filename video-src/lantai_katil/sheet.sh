# sheet.sh out.jpg cols t1,t2,...   contact sheet (WD = tile width), 4 browsers at once
D=$(mktemp -d $S/shXXXX); python3 - "$3" 4 <<'P' > $D/l
import sys
t=sys.argv[1].split(','); n=int(sys.argv[2]); print('\n'.join(','.join(t[i::n]) for i in range(n) if t[i::n]))
P
while read l; do node $(dirname $0)/render.mjs still $D/f $l | grep -v '^N ' & done < $D/l; wait
python3 - $D/f $1 $2 ${WD:-270} <<'P'
import sys,glob
from PIL import Image,ImageDraw
F=sorted(glob.glob(sys.argv[1]+'/*.jpg')); c=int(sys.argv[3]); w=int(sys.argv[4]); h=w*16//9; r=-(-len(F)//c); o=Image.new('RGB',(c*w,r*h))
for i,f in enumerate(F): o.paste(Image.open(f).resize((w,h)),(i%c*w,i//c*h)); ImageDraw.Draw(o).text((i%c*w+4,i//c*h+3),f[-11:-4],fill=(255,255,0))
o.save(sys.argv[2],quality=90)
P
