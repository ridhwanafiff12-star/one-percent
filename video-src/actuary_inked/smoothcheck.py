"python3 smoothcheck.py a.mp4 [b.mp4 ..]: sudden cuts, still moments and repeated frames"
import sys,subprocess,numpy as np,concurrent.futures as cf
W,H=108,192
def run(f):
    fps=eval(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',f],text=True))
    n=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',f],text=True)); c=[n*i//4 for i in range(5)]
    part=lambda i:subprocess.run(['ffmpeg','-loglevel','error','-threads','1','-ss',str(max(0,(c[i]-.5)/fps)),'-i',f,'-frames:v',str(c[i+1]-c[i]),'-vf',f'scale={W}:{H}:flags=fast_bilinear,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    with cf.ThreadPoolExecutor(4) as e: b=b''.join(e.map(part,range(4)))
    a=np.frombuffer(b,np.uint8).reshape(-1,H,W).astype(np.int16); a=a[:,:int(H*.68)]          # leave the captions out
    d=np.abs(np.diff(a,axis=0)).mean((1,2)); k=int(round(fps*.25)); m=np.array([np.abs(a[i+k]-a[i]).mean() for i in range(0,len(a)-k,max(1,k//2))])
    med=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))]); cut=(d>18)&(d>4*med)
    return f"{f.split('/')[-1]}: {len(a)} frames at {fps:.0f} fps | hard cuts {cut.sum()} at {[float(round((i+1)/fps,2)) for i in np.where(cut)[0]][:60]} | biggest single-frame jump {d.max():.0f} | quarter-seconds with almost no movement {100*(m<1.5).mean():.0f}% | typical movement per 0.25 s {np.median(m):.1f}"
for f in sys.argv[1:]: print(run(f))
