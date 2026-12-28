"original score + synthesized SFX for Little Stupid. python3 sound.py -> $S/mix.wav"
import numpy as np,json,os,soundfile as sf,subprocess,re
from scipy.signal import butter,sosfilt,fftconvolve,sosfiltfilt
from scipy.ndimage import gaussian_filter1d
S='/tmp/claude-0/s/127974121083/scratchpad/'; H=os.path.dirname(os.path.abspath(__file__)); SR=48000; V=json.load(open(os.environ.get('LS_VOICE') or H+'/voice.json')); L=[l['t0'] for l in V['lines']]; D=V['duration']; N=int(D*SR); R=np.random.default_rng(7)
def word(i,w):
    for x,a,b in V['lines'][i]['words']:
        if re.sub(r'\W','',x).lower()==w: return a
    raise KeyError((i,w))
def filt(x,k,f,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def T(d): return np.arange(int(d*SR))/SR
def env(n,a,r): e=np.ones(n); i=min(int(a*SR),n); e[:i]=np.sin(np.linspace(0,np.pi/2,i))**2; j=min(int(r*SR),n); e[-j:]*=np.cos(np.linspace(0,np.pi/2,j))**2; return e
def smooth(x,sec): return np.maximum(sosfiltfilt(butter(1,.16/sec,'low',fs=SR,output='sos'),x),0)
TAB={}
def osc(ph,h,p):
    if (h,p) not in TAB: q=np.arange(8192)/8192*2*np.pi; TAB[h,p]=sum(np.sin(k*q)/k**p for k in range(1,h)).astype(np.float32)
    return TAB[h,p][(ph*(8192/(2*np.pi))).astype(np.int64)&8191]
def hz(m): return 440*2**((m-69)/12)
class Bus:
    def __init__(b): b.x=np.zeros((N+SR*12,2))
    def add(b,y,t,g=1,p=0):
        if y.ndim==1: y=np.stack([y*np.cos((p+1)*np.pi/4),y*np.sin((p+1)*np.pi/4)],1)*1.2
        i=int(max(t,0)*SR); n=min(len(y),len(b.x)-i); b.x[i:i+n]+=y[:n]*g
def rev(x,rt=4.5,pre=.03,hi=4500,seed=1):
    r=np.random.default_rng(seed); t=T(rt*1.2); ir=r.standard_normal((len(t),2))*np.exp(-6.9*t/rt)[:,None]; ir=filt(filt(ir,'low',hi),'high',140); ir/=np.sqrt((ir**2).sum(0)); ir=np.vstack([np.zeros((int(pre*SR),2)),ir]); return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
# ---- instruments ----
def pad(ms,d,a=1.6,r=2.2,bright=900,choir=.5):
    t=T(d); out=np.zeros((len(t),2))
    for m in ms:
        for c in(0,1):
            for q in range(4):
                f=hz(m)*(1+R.normal(0,.0028)); ph=2*np.pi*(f*t+.0016*f*np.sin(2*np.pi*(4.4+R.random())*t+R.random()*6)/5)+R.random()*6.28; s=osc(ph,9,1.25); out[:,c]+=s
    out/=len(ms)*4; lo=filt(out,'low',bright); ch=sum(g*filt(out,'band',(f*.86,f*1.16)) for f,g in((640,1.),(1080,.7),(2500,.22))); return (lo*(1-choir)+ch*choir*1.8)*env(len(t),a,r)[:,None]*(1+.10*np.sin(2*np.pi*.23*t+R.random()*6))[:,None]
def drone(m,d,a=3,r=3):
    t=T(d); o=np.zeros((len(t),2))
    for c in(0,1):
        for k,g in((1,1),(2,.5),(3,.28),(4,.12),(6.02,.05)): o[:,c]+=g*np.sin(2*np.pi*hz(m)*k*(1+R.normal(0,.001))*t+R.random()*6)*(1+.35*np.sin(2*np.pi*(.05+.09*R.random())*t+R.random()*6))
    n=filt(R.standard_normal((len(t),2)),'band',(hz(m)*3,hz(m)*3.6)); return (np.tanh(o*.8)+n*.8)*env(len(t),a,r)[:,None]*.5
def drum(f=46,d=2.4,noise=.5): t=T(d); ph=2*np.pi*(f*t+f*1.4*.045*(1-np.exp(-t/.045))); s=np.sin(ph)*np.exp(-t*2.6)+.4*np.sin(1.52*ph)*np.exp(-t*6); k=filt(R.standard_normal(len(t)),'low',900)*np.exp(-t*28)*noise*2; return np.tanh(1.5*(s+k))*env(len(t),.001,.3)
def metal(f=180,d=6): t=T(d); return sum(g*np.sin(2*np.pi*f*r*t+R.random()*6)*np.exp(-t*k) for r,g,k in((1,1,.7),(1.51,.6,.9),(2.34,.5,1.3),(3.17,.34,1.9),(4.83,.2,2.8),(6.71,.12,4)))*env(len(t),.004,.5)*.5
def bow(m,d,a=.25,r=.5): t=T(d); f=hz(m)*(1+.004*np.sin(2*np.pi*5.1*t)*np.clip(t*2,0,1)); ph=2*np.pi*np.cumsum(f)/SR; s=osc(ph,14,1.0); return filt(s,'low',1800)*env(len(t),a,r)*.5
def pluck(m,d=1.6): t=T(d); f=hz(m); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(2.4+1.6*k))/k**1.1 for k in range(1,7))*env(len(t),.003,.2)
def lead(m,d): # breathy lonely flute, no quotation of any score
    t=T(d); f=hz(m)*(1+.007*np.sin(2*np.pi*4.7*t)*np.clip(t-.25,0,1)); ph=2*np.pi*np.cumsum(f)/SR; n=filt(R.standard_normal(len(t)),'band',(hz(m)*.93,hz(m)*1.07)); return (np.sin(ph)+.25*np.sin(2*ph)+.08*np.sin(3*ph)+n*1.6)*env(len(t),.18,.5)*.6
def wind(d,lo=250,hi=900,g=1): t=T(d); n=R.standard_normal((len(t),2)); a=filt(n,'band',(lo,hi)); b=filt(n,'band',(hi,hi*2.6)); m=gaussian_filter1d(R.standard_normal(len(t)//4800+3),4); m=np.interp(t*10,np.arange(len(m)),m/np.abs(m).max()); return (a*(.65+.5*m)[:,None]+b*.35*(.5+.9*np.clip(m,0,1))[:,None])*g
def noise(d,f,k='band'): return filt(R.standard_normal(int(d*SR)),k,f)
def splash(s=1): t=T(2.8); a=noise(2.8,(300,5200))*np.exp(-t*3.2)*np.clip(t/.012,0,1); b=noise(2.8,220,'low')*np.exp(-t*7)*3; dr=np.zeros(len(t)); [dr.__setitem__(slice(i,i+int(.05*SR)),dr[i:i+int(.05*SR)]+.35*np.sin(2*np.pi*np.linspace(f,f*1.8,int(.05*SR))*T(.05))*np.exp(-T(.05)*60)) for i,f in zip(R.integers(int(.35*SR),int(2.4*SR),26),R.uniform(500,1500,26))]; return (a+b+dr)*s
def thud(f=52,g=1): t=T(1.4); return (np.sin(2*np.pi*(f*t+3*(1-np.exp(-t*30))))*np.exp(-t*6)+noise(1.4,1100,'low')*np.exp(-t*24)*1.4)*g
def whoosh(d=.7,lo=300,hi=2600): t=T(d); return noise(d,(lo,hi))*np.sin(np.pi*t/d)**2
def riser(d): t=T(d); return (noise(d,(500,4200))*(t/d)**2.6*.7+np.sin(2*np.pi*(70*t+55*t*t/d))*(t/d)**2*.5)
def grind(d): t=T(d); return noise(d,(60,420))*(.6+.4*np.sin(2*np.pi*3.1*t))*env(len(t),.5,.5)+np.sin(2*np.pi*31*t)*.4*env(len(t),.5,.5)
def sand(d): t=T(d); return noise(d,(1800,7500))*env(len(t),.3,.7)*(.7+.3*np.sin(2*np.pi*.8*t))
if __name__=='__main__':
    M,E,W=Bus(),Bus(),Bus(); A=[a for a in L]
    # ---- score: (start, notes) ----
    ch=[(0,[38,50,57,62],.8),(5.7,[38,53,57,65],.85),(10,[34,50,53,62],.8),(13.9,[36,52,55,64],.75),(18.8,[38,50,57,62],.9),(23.6,[36,51,55,63],.8),(28.3,[34,49,53,61],.95),
        (31.1,[33,48,52,60],.7),(39.5,[38,53,57,60],.9),(45.3,[38,50,57,65],1),(49.8,[34,50,58,65],.9),(56.3,[31,50,55,62],.9),(62.7,[33,49,52,61],.95),(66.2,[38,53,57,64],.9),(70.6,[36,52,55,62],.7),(79,[34,53,58,62],.9),
        (84.7,[41,53,60,65],.8),(89.5,[36,55,60,64],.8),(93.1,[38,53,57,65],.7),(96.8,[34,53,57,62,69],.95),(99.3,[36,52,60,67],.7),(104.4,[38,50,57,60],.9),(110.7,[34,49,53,58],.9),(113.8,[33,49,52,58],1),(119.6,[31,50,55,58],1),
        (126.3,[38,53,57],.7),(130,[34,53,58,65],.75),(135.6,[41,57,60,65],.8),(140.6,[36,55,60,67],.85),(144.6,[34,53,62,65,69],.95),(148.7,[36,55,64,67],.85),(153.1,[38,54,57,62,66],.95),(D+2,[],0)]
    for (a,n,g),(b,_,_) in zip(ch,ch[1:]):
        if n: d=b-a+2.4; M.add(pad([x for x in n if x>45],d,1.5 if a else 2.2,2.4),a-.5 if a else 0,.62*g); M.add(drone(n[0]-(12 if n[0]>36 else 0) if n[0]-12>=21 else n[0],d,1.2,2.4),max(a-.4,0),.36*g)
    for a,m,d,g in((1.9,62,1.7,.5),(3.4,65,1.2,.5),(4.4,64,2.2,.5),(19.6,69,1.6,.45),(21,67,.9,.45),(21.8,65,2.4,.45),(86.8,69,1.8,.4),(88.5,72,1.3,.4),(89.7,71,2.8,.4),(136.2,69,1.6,.5),(137.7,72,1.4,.5),(139,74,2.6,.5),(144.9,77,1.7,.55),(146.5,76,1.2,.55),(147.6,72,2,.5),(156.6,74,1.2,.5),(157.7,78,2.6,.5)): M.add(lead(m,d),a,g*.42,.15)
    for a,g in((5.72,.9),(18.85,1),(23.6,.5),(39.5,.8),(45.35,1.1),(49.7,.8),(56.2,.8),(66.15,1),(73.75,.7),(79,.9),(86.7,.5),(96.75,.7),(104.3,.9),(113.85,.7),(119.6,1),(126.2,.6),(130,.6),(135.55,.5),(144.55,1.0)): M.add(drum(44),a,.62*g); M.add(drum(66,1.5,.8),a+.03,.25*g)
    for a in(0.05,28.35,45.4,62.75,110.7,126.25): M.add(metal(R.choice([146.8,110,98])),a,.20,R.uniform(-.5,.5))
    # slow ostinato under the pressure passages
    def pulse(a,b,step,root,g):
        k=0; t=a
        while t<b: u=(t-a)/(b-a); M.add(drum(58,.8,.35),t,.20*g*(.5+.5*u)*(1.3 if k%4==0 else .75)); M.add(bow(root+[0,0,7,3][k%4],step*.95,.03,.12),t,.10*g*(.5+.5*u),(-1)**k*.3); k+=1; t+=step
    pulse(49.9,66,.67,38,1); pulse(79.1,L[26]+2.7,.5,38,1); pulse(104.5,119.3,.6,38,1.1); pulse(130,135.3,.67,41,.7)
    for i,m in enumerate([62,65,69,65,62,65,70,69,62,65]): M.add(pluck(m-12),73.95+i*.5,.22,(-1)**i*.35)
    for i,m in enumerate([65,69,72,77,76,72,69,72]): M.add(pluck(m),144.8+i*.48,.17,(-1)**i*.4)
    for i,m in enumerate([62,66,69,74,78,74,69,66,74,78,81]): M.add(pluck(m),153.3+i*.62,.18,(-1)**i*.4)
    # ---- SFX ----
    W.add(wind(D+2),0,.30); [W.add(wind(6,400,1400),a,.16) for a in(0,45.5,79,113.8,126.2)]
    def steps(a,b,g=.2,st=.55): [E.add(noise(.22,(900,5200))*np.exp(-T(.22)*22)*g*R.uniform(.7,1.1),t,.6,(-1)**i*.15) for i,t in enumerate(np.arange(a,b,st))]
    steps(.4,5.4,.16); steps(19.2,23.2,.2); steps(50,56,.13); steps(56.4,62.5,.26); steps(66.4,73,.24); steps(86.9,92.8,.24); steps(116.6,119.2,.22); steps(126.4,129.8,.2,.28); steps(130.1,135.2,.13,.33)
    s4=(L[4]+1.55); d4=16.96-s4; E.add(whoosh(1.3),s4+1.0,.35); E.add(splash(),s4+3.083-.62,.75)
    E.add(thud(40,1),18.86,.6)
    E.add(sand(3.2),28.3,.20); E.add(grind(3),28.3,.28)
    s0=L[10]-.15
    for a in(L[10]+2.2,L[11]+.47,L[12]+.40,L[13]+.40): E.add(whoosh(.55,120,900),a-.45,.45); E.add(thud(46,1.2),a+.0,.95); E.add(noise(.5,(200,1800))*np.exp(-T(.5)*12),a,.3); E.add(sand(.9),a+.1,.10)
    for i in range(3): E.add(np.sin(2*np.pi*392*T(.35))*env(int(.35*SR),.01,.25)*.5+np.sin(2*np.pi*784*T(.35))*env(int(.35*SR),.01,.25)*.12,39.55+i*1.25,.26)
    E.add(whoosh(.5,200,1200),43.75,.35); E.add(thud(62,1),42.65+1.62,.75); E.add(sand(1.3),44.3,.22)
    E.add(grind(1.6),45.4,.25); 
    for i in range(26): a=62.75+.0+(1.35+.085*i); E.add(thud(84,.35)[:int(.5*SR)],a+.2,.35,R.uniform(-.7,.7))
    E.add(grind(2.4),63.9,.24)
    def ticks(a,b,per,off,g=.2):
        for q in np.arange(a+off,b,per): E.add(whoosh(.2,900,5200),q-.03,g*.9); n=int(.07*SR); E.add(np.sin(2*np.pi*np.linspace(1250,820,n)*T(.07)[:n])*np.exp(-T(.07)[:n]*55),q+.05,g*.8)
    ticks(66.27,73.6,1.9,1.7,.26); ticks(104.36,110.6,1.5,1.5,.22); ticks(110.72,113.8,1.05,.5,.26); ticks(113.9,116.4,.42/3.2*1.0+.0,.05,.10); ticks(116.55,119.4,.8,.5,.24); ticks(119.6,126,1.3,1.3,.18)
    for k in range(9):
        a=73.75+.29+k*.575; E.add(whoosh(.28,150,1100),a-.2,.38,-.3); E.add(thud(70,.6)[:int(.6*SR)],a+.02,.42,.35)
    stp=L[26]+2.75; E.add(grind(stp-79.0)*np.linspace(1,.7,int((stp-79.0)*SR)),78.95,.42); [E.add(metal(520,.7)*np.exp(-T(.7)*9),q,.10,R.uniform(-.4,.4)) for q in np.arange(79.1,stp-.6,.25)]; E.add(thud(38,1.3),stp,.9); E.add(metal(92,4),stp,.35)
    E.add(thud(70,.5),86.8,.45); 
    [E.add(np.sin(2*np.pi*hz(m)*T(1.6))*np.exp(-T(1.6)*3.2),93.4+i*.9,.05) for i,m in enumerate((81,84,79))]
    E.add(noise(5.1,(500,3800))*env(int(5.1*SR),.2,.4)*(1+.4*np.sin(2*np.pi*.57*T(5.1)-1)),99.3,.24)
    E.add(riser(2.7),113.75,.35); E.add(riser(2.8),116.6,.28); E.add(grind(5),119.7,.2)
    E.add(whoosh(1.5),153.08+1.0,.32); E.add(splash(1.25),153.08+2.05,.85); [E.add(noise(3,(200,900))*env(int(3*SR),1,1)*(1+.6*np.sin(2*np.pi*.5*T(3))),156.3+i*1.6,.10,(-1)**i*.4) for i in range(3)]
    # ---- mix ----
    v,_=sf.read(H+'/voice.wav'); v=v if v.ndim==1 else v[:,0]; v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=filt(v,'high',75); vb=sosfiltfilt(butter(2,(180,420),'band',fs=SR,output='sos'),v); v=v+.12*vb; e=np.sqrt(smooth(v**2,.012)); th=.10; v=v*np.minimum(1,(np.maximum(e,1e-6)/th)**(-.35))
    m=M.x*.5; m=m+rev(m,5.5)*.55; m=filt(m,'high',28); fx=E.x+rev(E.x,3.2,seed=3)*.30; al=lambda x:x[:N]
    ve=np.sqrt(smooth(v**2,.09)); act=np.clip(ve/.035,0,1); act=np.clip(smooth(act,.10),0,1); hold=1-act*.60
    m,fx,wd=al(m),al(fx),al(W.x); mr=lambda x:np.sqrt((x**2).mean()); m*=.066/mr(m); m=np.tanh(m*1.4)/1.4; fx=np.tanh(fx*.80*1.2)/1.2; v*=.115/mr(v[np.abs(ve)>.01]); vr=rev(np.stack([v,v],1),1.6,.02,3500,5)*.05
    # half a beat of silence before the stamp and before the turn into scene 6
    t=np.arange(N)/SR; dip=np.ones(N)
    for a,b in((L[17]-.55,L[17]-.05),(stp-.02,stp+.0),(125.75,126.2)): dip*=1-.8*np.clip((t-a+.12)/.12,0,1)*np.clip((b+.05-t)/.05,0,1)
    out=np.stack([v,v],1)*1.0+vr+(m*(hold*dip)[:,None])*1.0+fx*(1-act*.30)[:,None]+wd*.12*dip[:,None]
    f=np.ones(N); k=int(1.6*SR); f[-k:]=np.cos(np.linspace(0,np.pi/2,k))**1.3; k=int(.25*SR); f[:k]=np.linspace(0,1,k); out*=f[:,None]
    sf.write(S+'pre.wav',out/max(1,np.abs(out).max()/.98),SR,subtype='FLOAT'); sf.write(S+'stem_music.wav',m*(hold*dip)[:,None],SR); sf.write(S+'stem_fx.wav',fx,SR)
    j=subprocess.run(['ffmpeg','-hide_banner','-i',S+'pre.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; q=json.loads(j[j.rindex('{'):]); g=-15-float(q['input_i'])
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',S+'pre.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.80:attack=4:release=90:level=disabled','-ar','48000','-c:a','pcm_s24le',S+'mix.wav'],check=True); print('gain',round(g,2),q['input_i'],q['input_tp'])
