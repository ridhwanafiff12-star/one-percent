"QR Code: original electronic documentary score + SFX, ducked under the voice. S=<scratch> python3 sound.py -> $S/qrmix.wav (instruments come from ../fast_charging/sound.py)"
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
M,E,DR=K.Bus(),K.Bus(),K.Bus(); B=60/100
prog=[[38,57,62,65],[34,58,62,65],[41,57,60,65],[36,55,60,64]]; home=[[41,57,60,65],[36,55,60,64],[38,57,62,65],[34,58,62,65]]
t=0.; bar=0
while t<D-1:
    hold=t_.pau-.4<t<t_.jd6-.5; lv=0 if t<t_.mac-.5 else 1 if t<t_.kos else 2 if t<t_.jar-1 else 3 if t<t_.ni-.4 else 1 if t<t_.se5 else 2 if t<t_.pau-.6 else 0 if hold else 2
    c=(home if t>t_.jd6-1 or t<t_.mac-1 else prog)[bar%4]
    for m in c[1:]: M.add(pad(m,B*4+1.3),t,.018 if hold else .030 if lv<3 else .040)
    if not hold:
        M.add(sub(c[0],B*3.6),t,.15 if lv<3 else .21)
        for k in range(16):
            if lv==0 and k%2: continue
            n=(c[1:]+[c[1]+12,c[2]+12])[[0,2,1,3,4,2,3,1][k%8]]+12; M.add(soft(n,.45,1100+500*lv+400*np.sin((t+k)*.4)),t+k*B/4,.030+.006*lv,.5*np.sin(k*1.9))
        for k in range(4):
            if lv>=2: DR.add(K.kick(),t+k*B,.20 if lv==2 else .30)
            if lv>=2 and k%2: DR.add(K.clap(),t+k*B,.035 if lv==2 else .06)
            if lv>=2:
                for j in(.5,): DR.add(K.hat(),t+(k+j)*B,.05,.25)
    else:
        for k in range(4): DR.add(tk(1500 if k%2 else 1900),t+k*B,.10)
    t+=B*4; bar+=1
# --- phone and table
def ok(x,g=1): [E.add(bell(m,.8),x+.09*i,.075*g) for i,m in enumerate((84,91))]
for x in np.arange(.75,t_.kel-.3,.72): E.add(K.beep(88,.045),x,.03)
E.add(fly(1.1),0,.08); ok(t_.kel); E.add(fly(1.5,140,1500),t_.pad-.1,.16); E.add(fly(2.6,120,1300),t_.mac-.4,.15)
# blocks waking up
for i in range(110): x=t_.mac+.1+(t_.mak-t_.mac+.6)*np.sqrt(R.random()); E.add(tk(1500+3000*R.random()),x,.028,R.random()*1.4-.7)
E.add(swell(t_.kos-t_.mac-.8),t_.mac+.8,.05); E.add(boom(),t_.kos-.05,.34)
for i in range(70): E.add(K.pop(74+int(14*R.random())),t_.kos-.2+R.random()*1.1,.018,R.random()*1.4-.7)
# letters, flips, binary
for i in range(6): E.add(K.pop(67+[0,2,4,7,9,12][i]),t_.kom-.2+i*.09,.10,(i%3-1)*.5); E.add(tk(2200+200*i),t_.fah+.25+i*.09,.13,(i%3-1)*.5); E.add(fly(.35,500,3000),t_.fah+.1+i*.09,.03)
E.add(fly(1.2,200,2500),t_.bin-.2,.13)
for i in range(90): E.add(tk(1800+2600*R.random()),t_.bin+R.random()*1.3,.03,R.random()*1.4-.7)
E.add(knock(130),t_.hit-.03,.42); E.add(bell(74,.7),t_.hit,.05); E.add(knock(260),t_.put-.03,.34); E.add(bell(81,.7),t_.put,.05); E.add(fly(1.6),t_.put+.4,.12)
for j in range(8): E.add(K.pop([62,65,69,72,74,77,81,84][j]),t_.lap+.25+j*.07,.13,(j-3.5)*.15)
E.add(swell(.6),t_.huf-.62,.16); E.add(boom(1.4),t_.huf,.36); [E.add(bell(m,1.6),t_.huf+.03*i,.07) for i,m in enumerate((74,77,81,86))]
# orientation
E.add(fly(1.8,150,1600),t_.tap,.16); [E.add(fly(.9,200,1400),x,.07) for x in(t_.tap+1.1,t_.tap+2.2)]
for i in range(3): x=t_.tig-.02+i*.32; E.add(knock(110-10*i),x,.5); E.add(bell(69+[0,5,8][i],1.1),x+.02,.07)
E.add(fly(2.2),t_.pos-.6,.08); E.add(fly(1.8),t_.tg2+.6,.08); [E.add(K.beep(55,.12),t_.sat+.02+.2*k,.06) for k in(0,1)]
E.add(K.rise(.6,69,81),t_.dar,.05); E.add(K.beep(86,.08),t_.dar+.6,.05); E.add(K.pop(83),t_.men-.1,.14); [E.add(tk(2600),x,.2) for x in(t_.seb+.1,t_.seb+.25)]
E.add(fly(.8,250,2600),t_.sen-.4,.15); E.add(fly(.9,250,2600),t_.ter-.35,.17); ok(t_.jal,.9)
# information going in, bigger codes, the city
for i,x in enumerate((t_.lin,t_.tek,t_.nom)): E.add(K.pop(72+4*i),x-.08,.16); E.add(fly(.7,300,2600),x+.55,.10); E.add(knock(210+40*i),x+1.12,.22); E.add(bell(77+3*i,.8),x+1.13,.05)
def ripple(a,d,n,g): [E.add(tk(1100+2600*R.random(),.03),a+d*R.random(),g,R.random()*1.6-.8) for _ in range(n)]
ripple(t_.lag+.15,1.,110,.035); ripple(t_.lg2+.2,1.1,150,.035); E.add(fly(3.2,110,1100),t_.lag+.4,.18); ripple(t_.jar-.75,.6,40,.05); E.add(bell(74),t_.jar,.07); E.add(bell(81),t_.rap,.07)
E.add(swell(1.3),t_.bes-1.25,.13); E.add(boom(3),t_.bes+.05,.6); ripple(t_.bes-.2,1.4,240,.035); E.add(fly(3.6,90,1200),t_.bes-.2,.26); [M.add(K.pluck(m,2.2,.6),t_.t7,.09) for m in(50,57,62,65,69,74)]; ripple(t_.t7,2.0,120,.03)
# damage, scan, spare data, repair
E.add(fly(1.6,140,1500),t_.ni-.5,.14); E.add(boom(1.3),t_.koy,.42); E.add(noise(.5,'band',[700,6000])*np.exp(-T(.5)*9),t_.koy,.16)
for i in range(34): E.add(knock(240+500*R.random()),t_.koy+.02+R.random()**1.5*1.0,.09,R.random())
E.add(K.beep(76,.08),t_.mas,.06); E.add(K.rise(.45,72,79),t_.mas,.03); ok(t_.sc5+.05,1.0); E.add(fly(1.7),t_.se5+.3,.10)
for i in range(60): E.add(bell(74+[0,3,5,7,10,12][int(R.random()*6)],.4),t_.se5+.5+R.random()*.9,.014,R.random()*1.4-.7)
E.add(K.rise(1.2,50,62),t_.se5+.5,.05); E.add(boom(1.6),t_.err,.30); [E.add(bell(m,1.5),t_.err+.04*i,.06) for i,m in enumerate((70,74,77))]
E.add(fly(1.3,160,1700),t_.bah+.0,.12); [E.add(knock(330+300*R.random()),t_.kir-.2+.9*R.random(),.075,.4+.4*R.random()) for _ in range(26)]; [E.add(bell(74+[0,3,7,12][i%4],.5),t_.kir-.15+i*.11,.03,.4) for i in range(8)]
E.add(fly(1.7,130,1500),t_.kir+.15,.15); ripple(t_.per-.05,.7,30,.05); E.add(K.beep(81,.1),t_.pau,.05); E.add(K.beep(81,.1),t_.pau+.16,.05)
# back at the kopitiam
E.add(fly(1.8,130,1300),t_.jd6-.5,.15); E.add(knock(95),t_.teh-.25,.5); [E.add(ice(),t_.teh-.18+x,.12,.5) for x in(0,.11,.27,.62)]
E.add(fly(1.2),t_.teh-.1,.08); E.add(K.beep(88,.05),t_.ing+.25,.04); ripple(t_.ph6,t_.mat-t_.ph6,170,.028); E.add(K.rise(t_.mat-t_.bac,57,81),t_.bac,.035); ok(t_.mat,1.2); E.add(fly(2.0,120,1200),t_.ben-.1,.14); [E.add(ice(),x,.07,.5) for x in(t_.las+.9,t_.apa+.75)]
for m in(41,53,60,65,69,72): M.add(K.pluck(m,2.8,.6),t_.apa+.45,.10)
ir=R.standard_normal((int(1.6*SR),2))*np.exp(-T(1.6)*4)[:,None]; ir=filt(ir,'band',[250,6500]); ir/=np.sqrt((ir**2).sum(0)); wet=lambda x,g:x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
mu=wet(M.b,.30)[:N]+DR.b[:N]; ef=wet(E.b,.20)[:N]; v=sf.read(H+'/voice.wav')[0][:N]; v=filt(v,'high',75); r=np.sqrt(np.mean(v[abs(v)>.02]**2)); v=np.tanh(v*(.17/r)*1.1)/1.05
e=np.sqrt(np.maximum(1e-9,filt(v**2,'low',5,1))); mu*=(1-.66*np.clip(e/.09,0,1))[:,None]; ef*=(1-.52*np.clip(e/.09,0,1))[:,None]
x=v[:,None]+mu*.95+ef*.9; k=int(.5*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; sf.write(S+'/qrraw.wav',x*.5,SR,subtype='FLOAT')
o=subprocess.run(['ffmpeg','-hide_banner','-i',S+'/qrraw.wav','-af','loudnorm=I=-14.5:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; g=-14.6-float(json.loads(o[o.rindex('{'):])['input_i'])
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',S+'/qrraw.wav','-af',f'volume={g}dB,alimiter=limit=.80:attack=3:release=60:level=0','-ar','48000',S+'/qrmix.wav'],check=True)
act=e>.05; q=mu*.95+ef*.9; rms=lambda z:np.sqrt(np.mean(z**2)); print('voice over bed dB overall',round(20*np.log10(rms(v[act])/rms(q[act])),1))
w=SR*2; L=[(i/SR,round(20*np.log10(rms(v[i:i+w])/rms(q[i:i+w])),1)) for i in range(0,N-w,w) if act[i:i+w].mean()>.5]; print('weakest 2 s windows',sorted(L,key=lambda z:z[1])[:6])
print(subprocess.run(['ffmpeg','-hide_banner','-i',S+'/qrmix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-330:])
