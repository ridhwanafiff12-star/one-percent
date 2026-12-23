# python3 render.py still <n[,n]> [frac]   |   python3 render.py shot <n>
import sys,time; from shots import *
def build(i):
    a,b=STARTS[i],STARTS[i+1]; t=time.time(); w,u=SH[i][1]((b-a)/FPS); return w,u,a,b,time.time()-t
if sys.argv[1]=='still':
    os.makedirs(S+'st',exist_ok=True)
    for i in map(int,sys.argv[2].split(',')):
        w,u,a,b,tb=build(i); r=w.s.render; r.resolution_percentage=50; w.s.cycles.samples=8
        for f in(sys.argv[3].split(',') if len(sys.argv)>3 else ['.55']):
            t=time.time(); u((b-a)/FPS*float(f)); r.filepath=S+f'st/{i+1:02d}_{f}.png'; bpy.ops.render.render(write_still=True); print(f'STILL {i+1} build {tb:.1f} render {time.time()-t:.1f}',flush=True)

if sys.argv[1]=='bench':
    w,u,a,b,tb=build(int(sys.argv[2])); r=w.s.render; print('BENCH build',round(tb,1),flush=True)
    for wd,sp in((720,8),(1080,6)):
        r.resolution_x,r.resolution_y=wd,wd*16//9; w.s.cycles.samples=sp
        for k in range(3): t=time.time(); u(.5+.1*k); t1=time.time(); r.filepath=S+f'b{wd}.png'; bpy.ops.render.render(write_still=True); print('BENCH',wd,sp,'update',round(t1-t,2),'render',round(time.time()-t1,2),flush=True)
