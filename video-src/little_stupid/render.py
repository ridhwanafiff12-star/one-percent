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

if sys.argv[1]=='prev':
    os.makedirs(S+'pv',exist_ok=True)
    for i in map(int,sys.argv[2].split(',')):
        w,u,a,b,tb=build(i); r=w.s.render; r.resolution_x,r.resolution_y=288,512; w.s.cycles.samples=4; r.threads_mode='FIXED'; r.threads=1
        for f in(.03,.35,.68,.97): u((b-a)/FPS*f); r.filepath=S+f'pv/{i+1:02d}_{f:.2f}.png'; bpy.ops.render.render(write_still=True)
        print('PV',i+1,round(tb,1),flush=True)

if sys.argv[1]=='full': # resumable queue: each worker claims whole shots
    k=int(sys.argv[2]); F=S+'fr/'; os.makedirs(F,exist_ok=True); order=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else list(range(len(SH)))
    for i in order:
        a,b=STARTS[i],STARTS[i+1]; st=SH[i][2]; fr=sorted(set(range(a,b,st))|{b-1}); todo=[f for f in fr if not os.path.exists(F+f'{f:05d}.png')]
        if not todo: continue
        lk=S+f'lk_{i}'
        try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        w,u,a,b,tb=build(i); r=w.s.render; r.resolution_x,r.resolution_y=1080,1920; w.s.cycles.samples=3; w.s.cycles.denoising_quality='FAST'; r.threads_mode='FIXED'; r.threads=2; t=time.time()
        for f in todo: u((f-a)/FPS); r.filepath=S+f'tmp{k}.png'; bpy.ops.render.render(write_still=True); os.replace(S+f'tmp{k}.png',F+f'{f:05d}.png')
        print('DONE',i+1,len(todo),round((time.time()-t)/len(todo),2),'s/frame',flush=True)
    print('WORKER END',k,flush=True)
