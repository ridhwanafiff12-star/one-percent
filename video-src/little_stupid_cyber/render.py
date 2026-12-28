# still <n,..> [fracs] [pct] | full <worker> [order]
import sys,time; from shots import *
def build(i): a,b=STARTS[i],STARTS[i+1]; t=time.time(); w,u=SH[i][1]((b-a)/FPS); return w,u,a,b,time.time()-t
def kw(i): return dict(dof=FX[i]['dof']) if FX[i].get('dof') else {}
if sys.argv[1]=='still':
    os.makedirs(S+('csb' if BM else 'cs'),exist_ok=True); import traceback
    for i in map(int,sys.argv[2].split(',')):
        try:
            w,u,a,b,tb=build(i); w.s.render.resolution_percentage=int(sys.argv[4]) if len(sys.argv)>4 else 40; w.s.render.threads_mode='FIXED'; w.s.render.threads=1; cv2.setNumThreads(1)
            for f in(sys.argv[3] if len(sys.argv)>3 else '.6').split(','): t=time.time(); u((b-a)/FPS*float(f)); shoot(w,S+f'{"csb" if BM else "cs"}/{i+1:02d}_{f}.png',**kw(i)); print(f'STILL {i+1} build {tb:.1f} render {time.time()-t:.1f}',flush=True)
        except Exception as e: print('FAIL',i+1,traceback.format_exc()[-500:],flush=True)
if sys.argv[1]=='full':
    k=int(sys.argv[2]); F=S+('cfb/' if BM else 'cf/'); os.makedirs(F,exist_ok=True); order=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else list(range(len(SH)))
    for i in order:
        a,b=STARTS[i],STARTS[i+1]; todo=[f for f in range(a,b) if not os.path.exists(F+f'{f:05d}.png')]
        if not todo: continue
        lk=S+f'clk{"b" if BM else ""}_{i}'
        try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        w,u,a,b,tb=build(i); r=w.s.render; r.threads_mode='FIXED'; r.threads=1; cv2.setNumThreads(1); t=time.time()
        for f in todo: u((f-a)/FPS); shoot(w,S+f'ctmp{k}{"b" if BM else ""}.png',**kw(i)); os.replace(S+f'ctmp{k}{"b" if BM else ""}.png',F+f'{f:05d}.png')
        print('DONE',i+1,len(todo),round((time.time()-t)/len(todo),2),'s/frame',flush=True)
    print('WORKER END',k,flush=True)
