"""anime finishing: rain, speed lines, impact frames, glitch, captions, end card, encode.
python3 post.py still <frame,..> | enc <k> <n> | mux <n> [first last out]"""
import sys,os,json,importlib.util; X='b' if os.environ.get('LS_BM') else ''; H=os.path.dirname(os.path.abspath(__file__)); S='/tmp/claude-0/s/127974121083/scratchpad/'
_a=sys.argv; sys.argv=['x','none']; _s=importlib.util.spec_from_file_location('opost',H+'/../little_stupid/post.py'); O=importlib.util.module_from_spec(_s); _s.loader.exec_module(O); sys.argv=_a
import cv2,numpy as np,subprocess; from functools import lru_cache
J=json.load(open(S+'cstarts'+X+'.json')); ST,FX=J['st'],J['fx']; F=S+'cf'+X+'/'; W,HT,FPS,TOTAL,L=O.W,O.HT,O.FPS,O.TOTAL,O.L; assert ST[-1]==TOTAL
O.ST=ST; O.YC={2:1330,3:300,6:1210,9:165,10:1085,11:1640,12:400,13:1330,14:690,15:690,18:1370,21:1560,22:1250,23:1530,24:235,25:1520,26:1090,27:760,31:850}  # caption heights that keep faces and subjects clear
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
# ---- fx ----
def rain(x,f,g):
    r=np.random.default_rng(5); n=int(230*g); px,py=r.random(n)*1.3-.15,r.random(n); z=r.random(n); lay=np.zeros((HT//2,W//2),np.float32)
    for a,b,c in zip(px,py,z):
        sp=1.6+2.2*c; ln=int(26+74*c); y=((b+f/FPS*sp)%1.15)*HT/2-40; X=a*W/2-(y/HT)*60; cv2.line(lay,(int(X*8),int(y*8)),(int((X-ln*.10)*8),int((y+ln)*8)),float(.10+.30*c),1 if c<.75 else 2,cv2.LINE_AA,3)
    a=cv2.resize(lay,(W,HT),interpolation=cv2.INTER_LINEAR)[...,None]; return x+(np.array([255,225,205],np.float32)-x*.4)*a*.75
def lines(x,f,k,c=(540,860),hz=0,inv=0):
    "ink speed lines: radial focus lines, or streaks along the slope"
    r=np.random.default_rng(1000+f//2); lay=np.zeros((HT//2,W//2),np.float32)
    if hz:
        for _ in range(int(26*k)): y=r.random()*HT/2; X=r.random()*W/2-80; n=r.uniform(90,330); t=r.uniform(1,3.2); s=.50; cv2.fillPoly(lay,[np.array([[X,y],[X+n,y+n*s],[X+n*.5,y+n*.5*s+t]],np.int32)],float(r.uniform(.25,.7)),cv2.LINE_AA)
        a=cv2.resize(lay,(W,HT))[...,None]; return x*(1-a)+np.array([255,240,225],np.float32)*a
    for _ in range(int(120*k)):
        a=r.random()*6.283; R0=r.uniform(330,560); d=np.array([np.cos(a),np.sin(a)*1.5]); q=np.array([-d[1],d[0]])/np.hypot(*d); w=r.uniform(2,9); p=np.array(c)/2+d*R0; e=np.array(c)/2+d*1300; cv2.fillPoly(lay,[np.array([p,e+q*w,e-q*w],np.int32)],1.,cv2.LINE_AA)
    a=(cv2.resize(lay,(W,HT))*min(1,k))[...,None]; return x*(1-a)+(np.array([255,250,245],np.float32) if inv else np.array([34,8,18],np.float32))*a
def impact(x,k,c):
    g=x.mean(-1,keepdims=True); b=(g>118).astype(np.float32)
    if k==0: return lines((1-b)*255*np.array([1,1,1],np.float32),7,1.4,c,inv=1)
    if k==1: return lines(b*np.array([255,245,255],np.float32)+(1-b)*np.array([90,10,235],np.float32),9,1.4,c)
    return x
def shift(x,d):
    y=x.copy(); d=int(d)
    if d: y[:,d:,2]=x[:,:-d,2]; y[:,:-d,0]=x[:,d:,0]
    return y
def glitch(x,f,k):
    r=np.random.default_rng(f//2); y=shift(x,4+14*k*r.random())
    for _ in range(int(3+9*k)): a=r.integers(0,HT-90); h=r.integers(8,90); y[a:a+h]=np.roll(y[a:a+h],int(r.normal(0,70*k)),1)
    if r.random()<.35*k: a=r.integers(0,HT-300); y[a:a+r.integers(40,220)]*=np.array([1.5,.6,1.4],np.float32)
    return y
YY,XX=np.mgrid[0:HT,0:W].astype(np.float32); VIG=(1-.20*np.clip((np.hypot((XX-W/2)/(W*.80),(YY-HT*.48)/(HT*.68))-.45),0,1)**1.5)[...,None]
CENT={4:(560,1250),11:(560,1420),35:(500,1250)}; BL=[L[10]['t0']+2.35,L[11]['t0']+.62,L[12]['t0']+.55,L[13]['t0']+.55]
@lru_cache(8)
def cap(j):
    "caption with a cyan/magenta misprint edge"
    y0,y1,rgb,a=O.cap(j); al=a[...,0]; t=np.clip((rgb.max(-1)/255),0,1); pad=np.zeros_like(rgb); 
    for d,c in((-5,(255,215,20)),(5,(140,30,255))): m=np.roll(t,d,1)*(1-t); pad=np.maximum(pad,m[...,None]*np.array(c,np.float32))
    return y0,y1,np.maximum(rgb,pad),np.maximum(a,pad.max(-1,keepdims=True)/255)
def finish(f):
    i=int(np.searchsorted(ST,f,'right'))-1; fx=FX[i]; x=cv2.imread(F+f'{f:05d}.png'); assert x is not None,f; x=x.astype(np.float32); t=f/FPS; u=(f-ST[i])/FPS; n=i+1; D=(ST[i+1]-ST[i])/FPS
    if fx.get('lapse'): k=np.clip(np.sin(ss(0,D-.35,u)*3*6.283-.6)*1.4+.1,0,1); x=x*(1+k*np.array([-.12,.16,.42],np.float32))+k*np.array([26,34,48],np.float32)
    if fx.get('rain'): x=rain(x,f,fx['rain'])
    if fx.get('lines'):
        a,b=fx['lines']
        if a<=u<=b: x=lines(x,f,.55 if n==23 else ss(a,a+.5,u)*.9,CENT.get(n,(540,860)),hz=n==23)
    if n==9:
        for b in BL:
            if 0<=t-b<.17: x=lines(x,f,1.0*(1-(t-b)/.25),(540,900))
    if fx.get('burst') and u<.30: x=lines(x,f,1-u/.4,(540,900),inv=1)
    for h in fx.get('hits',[]):
        k=f-ST[i]-round(h*FPS)
        if 0<=k<2: x=impact(x,k,CENT.get(n,(540,860)))
    if fx.get('glitch'):
        a,b=fx['glitch']
        if a<=u<=b and np.random.default_rng(f//3).random()<.45: x=glitch(x,f,.5+.5*(u-a)/(b-a))
    ca=max(0,9*(1-(f-ST[i])/4)) if f>ST[0]+6 else 0
    if ca>=1: x=shift(x,ca)
    x=x*VIG; fi=min(1,(f+1)/5) if t<.4 else 1; fo=float(np.clip((TOTAL-1-f)/9,0,1)); x=x*min(fi,fo)
    for j,(a,e,_) in enumerate(O.CH):
        if a<=t<e: al=min(1,(t-a+.5/FPS)/.10); O.over(x,cap(j),al,int(round(12*(1-al)))); break
    if t>=L[46]['t1']+.30: al=min(1,(t-L[46]['t1']-.30)/.45)*fo; O.over(x,O.endcard(),float(al),int(round(14*(1-min(1,al)))))
    return np.clip(x+.5,0,255).astype(np.uint8)
def enc(a,b,o):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HT}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','19','-maxrate','11M','-bufsize','22M','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(finish(f).tobytes())
    p.stdin.close(); return p.wait()
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        for f in map(int,sys.argv[2].split(',')): cv2.imwrite(S+f'co{X}_{f:05d}.png',finish(f))
    if m=='enc':  # enc k n [first last]
        k,n=int(sys.argv[2]),int(sys.argv[3]); A,B=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>4 else (0,TOTAL); sys.exit(enc(A+(B-A)*k//n,A+(B-A)*(k+1)//n,S+f'cpart{X}{k}.mp4'))
    if m=='mux':  # mux n [first last out]
        n=int(sys.argv[2]); A,B=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>3 else (0,TOTAL); o=sys.argv[5] if len(sys.argv)>5 else os.path.normpath(H+'/../../videos/little_stupid'+('_bm' if X else '')+'.mp4'); open(S+'cparts.txt','w').write(''.join(f"file 'cpart{X}{k}.mp4'\n" for k in range(n)))
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',S+'cparts.txt','-ss',str(A/FPS),'-i',S+'cmix'+X+'.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-t',str((B-A)/FPS),'-movflags','+faststart',o],check=True); print(o,os.path.getsize(o)/1e6)
