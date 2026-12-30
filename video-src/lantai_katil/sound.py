"Lantai vs Katil: original night-time documentary score (soft keys, pads, slow pulse) + SFX, ducked under the voice. S=<scratch> python3 sound.py -> $S/lkmix.wav (instruments come from ../fast_charging/sound.py)"
import json,os,subprocess,importlib.util,numpy as np,soundfile as sf
from scipy.signal import fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); S=os.environ.get('S','/tmp'); sp=importlib.util.spec_from_file_location('kit',H+'/../fast_charging/sound.py'); K=importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
from types import SimpleNamespace as NS
SR=48000; V=json.load(open(H+'/voice.json')); D=V['duration']; N=K.N=int(D*SR); R=np.random.default_rng(11); t_=NS(**json.load(open(H+'/shots.json'))['T']); T,hz,filt,env,noise=K.T,K.hz,K.filt,K.env,K.noise
def soft(m,d=.7,c=1400): t=T(d); f=hz(m); return filt(sum(np.sign(np.sin(2*np.pi*f*q*t+q))*.3 for q in(1,1.004)),'low',c)*np.exp(-t*5)*env(len(t),.004,.08)
def bell(m,d=1.4): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t*3.2)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*7)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*14))*env(len(t),.002,.1)
def pad(m,d): t=T(d); f=hz(m); x=np.stack([sum(((f*q*t+p)%1*2-1) for q,p in((1,.1),(1.003,.4),(.997,.7)))*.33 for _ in range(1)]*2,1); x[:,1]=np.roll(x[:,1],400); return filt(x,'low',900)*env(len(t),.9,1.1)[:,None]
def sub(m,d): t=T(d); return np.sin(2*np.pi*hz(m)*t)*env(len(t),.02,.12)+.25*np.sin(4*np.pi*hz(m)*t)*env(len(t),.02,.12)
def boom(d=2.2): t=T(d); return np.sin(2*np.pi*(34*t+3.2*(1-np.exp(-t*12))))*np.exp(-t*2.2)+.4*noise(d,'low',500)*np.exp(-t*7)
def swell(d): t=T(d); return noise(d,'band',[400,6000])*(t/d)**3*env(len(t),.05,.03)
def fly(d,lo=180,hi=1900): t=T(d); n=R.standard_normal(len(t)); u=np.sin(np.pi*t/d)**2; return (filt(n,'band',[lo,hi*.45])*(1-u*.4)+.7*filt(n,'band',[hi*.45,hi*2])*u)*u
def tk(f=3000,d=.035): t=T(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.51*t))*np.exp(-t*150)
def knock(p=190): t=T(.18); return np.sin(2*np.pi*(p*t+.6*(1-np.exp(-t*60))))*np.exp(-t*30)+.35*noise(.18,'band',[900,5000])*np.exp(-t*70)
def ice(): t=T(.35); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in((2900,22),(4270,30),(6130,40)))*.4
M,E,DR=K.Bus(),K.Bus(),K.Bus(); B=60/76
def key(m,d=2.2,b=1.): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t+1.1*b*np.exp(-t*5)*np.sin(2*np.pi*f*2*t))*np.exp(-t*1.9)+.18*np.sin(2*np.pi*f*4*t)*np.exp(-t*7))*env(len(t),.004,.2)
def thump(d=.5): t=T(d); return np.sin(2*np.pi*(48*t+2.2*(1-np.exp(-t*30))))*np.exp(-t*9)+.25*noise(d,'low',900)*np.exp(-t*24)
def cloth(d=.6): t=T(d); return noise(d,'band',[500,4200])*np.sin(np.pi*t/d)**2*(.6+.4*np.sin(2*np.pi*7*t))
def heart(): t=T(.28); return np.sin(2*np.pi*(52*t+1.1*(1-np.exp(-t*40))))*np.exp(-t*16)
night=[[45,60,64,67,71],[41,60,64,67,69],[48,59,64,67,72],[43,59,62,67,69]]; dark=[[45,57,60,64,67],[41,56,60,65,68],[38,57,60,65,69],[40,56,59,64,68]]; dawn=[[48,60,64,67,71],[43,59,62,67,74],[45,60,64,69,72],[41,60,65,69,72]]
t=0.; bar=0
while t<D-1:
    inb=t_.tul-.6<t<t_.bil; am=t>t_.eso-1.2; c=(dawn if am else dark if t_.lem-1.5<t<t_.oto else night)[bar%4]; lv=0 if t<t_.bad-.5 else 2 if inb else 1 if t<t_.eso-1 else 3
    for m in c[1:]: M.add(pad(m,B*4+1.4),t,.022 if lv<3 else .030)
    M.add(sub(c[0]-(12 if c[0]>45 else 0),B*3.7),t,.15)
    for k in range(8):
        n=c[1:][[0,2,1,3,2,3,1,2][k]]+(12 if k%4==3 else 0)
        if lv or k%2==0: M.add(key(n+(12 if lv==3 else 0),1.8,.5+.25*lv),t+k*B/2,.045+.008*lv,.45*np.sin(k*1.7+bar))
    if lv>=2:
        for k in range(4):
            DR.add(K.kick(),t+k*B,.13 if k%2==0 else .06)
            if k%2: DR.add(K.clap(),t+k*B,.022)
            for j in(.5,.75): DR.add(K.hat(),t+(k+j)*B,.028,.3)
    t+=B*4; bar+=1
for m in(48,60,64,67,72,76): M.add(key(m,3.6,.6),t_.tm2+.55,.08)
def ok(x,g=1): [E.add(bell(m,.9),x+.09*i,.07*g) for i,m in enumerate((79,84,88))]
# night room, crickets, the bed frame sinks, the mattress lands
cr=np.zeros(int(9.8*SR)); q=T(9.8); cr=np.sin(2*np.pi*4300*q)*(np.sin(2*np.pi*31*q)>0)*(np.sin(2*np.pi*1.15*q)>.35)*np.minimum(1,(9.8-q)/1.5); E.add(filt(cr,'band',[3000,6000]),0,.010,.6)
E.add(fly(2.4,120,1100),0,.10); E.add(fly(1.0,90,700),t_.st2-.4,.20); [E.add(knock(120-12*i),t_.st2-.15+i*.16,.16) for i in range(4)]; E.add(swell(.7),t_.lan-.78,.06); E.add(thump(.9),t_.lan-.05,.85); E.add(cloth(.7),t_.lan-.02,.13); E.add(thump(.4),t_.lan+.40,.22)
def split(x): E.add(fly(.8,250,2600),x,.12); E.add(bell(76,.9),x+.5,.05)
split(t_.bad-.05); E.add(fly(.9,250,2400),t_.mul-.45,.10)
def sweep(x,d,g=.12): t=T(d); f=np.linspace(300,1500,len(t)); E.add(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)*.25+noise(d,'band',[1500,7000])*np.sin(np.pi*t/d)**2*.5,x,g)
sweep(t_.mul+.15,t_.ram-t_.mul-.3); E.add(fly(2.2,110,1200),t_.mul+.3,.14)
for i in range(24): E.add(tk(1500+90*i),t_.tul+.35+i*.045,.035,(i-12)/20)
E.add(knock(150),t_.ker,.32); E.add(K.rise(.9,64,76),t_.len-.2,.045); ok(t_.len+.55,.6); E.add(fly(1.4,140,1500),t_.ti2,.10); ok(t_.iku+.55,.7)
E.add(cloth(.8),t_.lem-.1,.16); E.add(fly(.7,60,420),t_.lem,.24); E.add(K.beep(50,.22),t_.ten,.05); E.add(knock(105),t_.ke2-.02,.48); E.add(thump(.4),t_.ke2,.35); E.add(K.beep(52,.22),t_.pin,.05)
for x in np.arange(t_.sak-.1,t_.lep,.42): E.add(heart(),x,.34)
# pressure map
E.add(fly(1.7,130,1500),t_.lep-.25,.14); [(E.add(K.pop(p),x-.04,.15),E.add(bell(p+12,.8),x,.05)) for x,p in((t_.bah,65),(t_.pi3,69))]
for x in np.arange(t_.sit,t_.ti3,.667): E.add(heart(),x,.22); 
E.add(knock(100),t_.ke3,.45); E.add(K.rise(1.2,45,52),t_.tek-.3,.05)
for x in np.arange(t_.tek,t_.oto-.3,.55): E.add(heart(),x,.30)
# muscles
E.add(fly(1.8,130,1300),t_.oto-.35,.13); [E.add(K.pluck(57+[0,3,5,7,10,12][i%6],.6,.5),t_.oto+.1+i*.11,.035,(i%5-2)*.2) for i in range(14)]
E.add(K.rise(1.3,57,64),t_.leh,.05); E.add(noise(1.3,'band',[180,900])*np.sin(np.pi*T(1.3)/1.3)**2,t_.teg-.5,.09); [E.add(heart(),x,.28) for x in np.arange(t_.teg,t_.ta4,.38)]; E.add(fly(1.,150,1200),t_.ta4,.09)
for x,p in((t_.ban,67),(t_.car,71),(t_.dud,74)): E.add(K.pop(p),x-.08,.17); E.add(cloth(.35),x-.05,.08)
E.add(fly(.9,250,2600),t_.pun-.05,.14); sweep(t_.pun+.25,1.4,.10)
# restless night
E.add(fly(1.6,120,1200),t_.bil-.1,.09)
for i,x in enumerate(np.arange(t_.pus,t_.ban5-.2,.19)): E.add(tk(2300 if i%2 else 1800),x,.075,.35)
for x in(t_.ki1-.1,t_.kan-.1,t_.ki2-.1,t_.tid+.35,t_.sed-.55,t_.se5+.15): E.add(cloth(.65),x,.20); E.add(thump(.3),x+.45,.16)
for x in(t_.ki1+.2,t_.kan+.2,t_.ki2+.15,t_.tid+.6): E.add(K.beep(83,.05),x,.025); E.add(K.beep(78,.05),x+.08,.025)
E.add(bell(72,1.6),t_.lap+.55,.07); E.add(bell(72,1.6),t_.lap+.95,.05); E.add(fly(1.3,130,1100),t_.lap,.10); t=T(1.1); E.add(noise(1.1,'band',[300,1500])*np.sin(np.pi*t/1.1)**2*(1-t/1.6),t_.pen+.15,.05)
# which one is better
E.add(fly(1.6,120,1300),t_.jad-.2,.12); split(t_.jad+.4); sweep(t_.set+.25,t_.buk-t_.set+.3,.09); ok(t_.buk+.75,.7); E.add(fly(1.6,130,1500),t_.ka7-.1,.13); [E.add(heart(),x,.24) for x in np.arange(t_.ba6,t_.ti6-.2,.5)]
E.add(K.rise(1.3,60,76),t_.ti6,.055); [E.add(bell(72+[0,4,7,11,12,16][i],1.),t_.ti6+.15+i*.16,.04,(i-2.5)*.2) for i in range(6)]; ok(t_.dar+.35,.7)
# morning
E.add(fly(1.7,130,1500),t_.sng,.13); sweep(t_.sng+.2,1.4,.07); E.add(swell(1.2),t_.bgn-1.08,.10); E.add(bell(84,2.),t_.bgn+.12,.09); E.add(cloth(.7),t_.bgn+.1,.14)
def bird(x,f,p):
    for k in range(3): d=.10; q=T(d); E.add(np.sin(2*np.pi*(f*q+f*.9*(q**2)*(1 if k%2 else -1)))*np.sin(np.pi*q/d)**2,x+k*.13,.028,p)
for x,f,p in((t_.eso+.2,3300,-.5),(t_.bgn+.8,3700,.5),(t_.ba7+.5,3100,-.3),(t_.tm2+1.2,3500,.4),(t_.tm2+2.3,3200,-.5)): bird(x,f,p)
E.add(cloth(.8),t_.ba7+.35,.09); split(t_.kor); [(E.add(K.pop(p),x-.05,.17),E.add(bell(p+12,1.),x,.06)) for x,p in((t_.tm1,67),(t_.tm2,72))]
ir=R.standard_normal((int(1.6*SR),2))*np.exp(-T(1.6)*4)[:,None]; ir=filt(ir,'band',[250,6500]); ir/=np.sqrt((ir**2).sum(0)); wet=lambda x,g:x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
mu=wet(M.b,.30)[:N]+DR.b[:N]; ef=wet(E.b,.20)[:N]; v=sf.read(H+'/voice.wav')[0][:N]; v=filt(v,'high',75); r=np.sqrt(np.mean(v[abs(v)>.02]**2)); v=np.tanh(v*(.17/r)*1.1)/1.05
e=np.sqrt(np.maximum(1e-9,filt(v**2,'low',5,1))); mu*=(1-.66*np.clip(e/.09,0,1))[:,None]; ef*=(1-.52*np.clip(e/.09,0,1))[:,None]
x=v[:,None]+mu*.95+ef*.9; k=int(.5*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; sf.write(S+'/lkraw.wav',x*.5,SR,subtype='FLOAT')
o=subprocess.run(['ffmpeg','-hide_banner','-i',S+'/lkraw.wav','-af','loudnorm=I=-14.5:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; g=-14.6-float(json.loads(o[o.rindex('{'):])['input_i'])
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',S+'/lkraw.wav','-af',f'volume={g}dB,alimiter=limit=.80:attack=3:release=60:level=0','-ar','48000',S+'/lkmix.wav'],check=True)
act=e>.05; q=mu*.95+ef*.9; rms=lambda z:np.sqrt(np.mean(z**2)); print('voice over bed dB overall',round(20*np.log10(rms(v[act])/rms(q[act])),1))
w=SR*2; L=[(i/SR,round(20*np.log10(rms(v[i:i+w])/rms(q[i:i+w])),1)) for i in range(0,N-w,w) if act[i:i+w].mean()>.5]; print('weakest 2 s windows',sorted(L,key=lambda z:z[1])[:6])
print(subprocess.run(['ffmpeg','-hide_banner','-i',S+'/lkmix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-330:])
