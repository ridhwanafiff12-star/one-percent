"Actuary: original playful money-and-maths score + SFX, ducked under the voice. python3 sound.py -> $S/acmix.wav"
import json,os,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); S=os.environ.get('S','/tmp'); SR=48000; V=json.load(open(H+'/voice.json')); Q=json.load(open(H+'/shots.json')); D=V['duration']; N=int(D*SR); R=np.random.default_rng(11)
def W(w,sc,k=0): return [x[1] for x in V['words'] if x[3]==sc and ''.join(c for c in x[0].lower() if c.isalnum() or c=='%')==w][k]
T=lambda d:np.arange(int(d*SR))/SR; hz=lambda m:440*2**((m-69)/12)
def filt(x,k,f,o=2): return sosfilt(butter(o,np.array(f)/(SR/2),k,output='sos'),x,axis=0)
def env(n,a,r): e=np.ones(n); a=max(1,int(a*SR)); r=max(1,int(r*SR)); a=min(a,n); r=min(r,n); e[:a]*=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r)**1.5; return e
noise=lambda d,k,f:filt(R.standard_normal(int(d*SR)),k,f)
class Bus:
    def __init__(s): s.b=np.zeros((N+SR*4,2))
    def add(s,x,t,g=1,p=0):
        i=int(t*SR)
        if i<0 or i>=N: return
        if x.ndim==1: x=np.stack([x*min(1,1-p),x*min(1,1+p)],1)
        s.b[i:i+len(x)]+=x[:len(s.b)-i]*g
def pluck(m,d=.5,b=1): t=T(d); f=hz(m); return sum(np.sin(2*np.pi*f*k*t+k)*np.exp(-t*(5+4*k))/k**1.3*b**(k-1) for k in range(1,7))*env(len(t),.002,.05)
def mar(m,d=.45): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t*8)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*26))*env(len(t),.001,.05)
def pad(m,d): t=T(d); f=hz(m); return np.stack([sum(np.sin(2*np.pi*f*k*(1+q)*t+k*q*900)/k**1.8 for k in(1,2,3,4))*(.75+.25*np.sin(2*np.pi*.23*t)) for q in(.0016,-.0018)],1)*env(len(t),.5,.9)[:,None]
def bass(m,d): t=T(d); f=hz(m); return np.tanh(1.5*(np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.18*np.sin(6*np.pi*f*t)))*np.exp(-t*2.4)*env(len(t),.004,.05)
def kick(): t=T(.3); return np.sin(2*np.pi*(48*t+3.4*(1-np.exp(-t*34))))*np.exp(-t*11)*env(len(t),.001,.04)
def clap(): t=T(.2); return noise(.2,'band',[900,5200])*np.exp(-t*24)
def hat(): t=T(.05); return noise(.05,'high',7500)*np.exp(-t*80)
def whoosh(d=.45): t=T(d); n=R.standard_normal(len(t)); a=filt(n,'band',[250,1100]); b=filt(n,'band',[1100,5200]); u=t/d; return (a*(1-u)+b*u)*np.sin(np.pi*u)**2
def pop(m=76): t=T(.12); return np.sin(2*np.pi*np.cumsum(hz(m)*(1+.7*np.exp(-t*60)))/SR)*np.exp(-t*34)*env(len(t),.001,.02)
def beep(m,d=.09): t=T(d); return (np.sin(2*np.pi*hz(m)*t)+.25*np.sin(6*np.pi*hz(m)*t))*env(len(t),.004,.03)
def zap(d=.25): t=T(d); g=(R.random(len(t)//400+1)>.4).repeat(400)[:len(t)]; return (noise(d,'band',[1800,8000])*g+.35*np.sign(np.sin(2*np.pi*110*t)))*np.exp(-t*7/d*.5)*env(len(t),.002,.05)
def buzz(d): t=T(d); return filt(np.sign(np.sin(2*np.pi*100*t))*.4+.3*np.sin(2*np.pi*200*t),'low',1500)*env(len(t),.1,.2)
def thud(): t=T(.8); return np.sin(2*np.pi*(38*t+2.6*(1-np.exp(-t*20))))*np.exp(-t*5)+noise(.8,'low',900)*np.exp(-t*16)*.6
def clunk(): t=T(.16); return noise(.16,'band',[300,2600])*np.exp(-t*50)+.8*np.sin(2*np.pi*170*t)*np.exp(-t*34)
def tick(f=2400): t=T(.03); return np.sin(2*np.pi*f*t)*np.exp(-t*170)
def step(): t=T(.05); return noise(.05,'band',[1200,3800])*np.exp(-t*90)
def rise(d,a,b): t=T(d); f=np.geomspace(hz(a),hz(b),len(t)); p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.3*np.sin(2*p))*env(len(t),.05,.05)*(.4+.6*t/d)
def coin(m=88,d=.35): t=T(d); f=hz(m); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,.7,11),(2.76,.5,16),(5.4,.3,26)))*env(len(t),.001,.04)
def bell(m,d=1.2): t=T(d); f=hz(m); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in((1,1,3.2),(2,.4,5),(3.01,.25,8)))*env(len(t),.002,.1)
def slide(d,a,b): t=T(d); return np.sin(2*np.pi*np.cumsum(np.geomspace(a,b,len(t)))/SR)*env(len(t),.02,.12)
def growl(d): t=T(d); return filt(np.sign(np.sin(2*np.pi*(62*t+2*np.sin(2*np.pi*5*t))))*.5+noise(d,'band',[60,320]),'low',420)*env(len(t),.12,.3)
if __name__=='__main__':
    M,E,DR=Bus(),Bus(),Bus(); B=60/106; end=Q[49]; reveal=W('aktuari',1)-.08; h650=W('rm650ribu',3); h65=W('rm65',3); ngam=W('ngamngam',5); dic=W('dicari',6)
    major=[[41,53,57,60],[48,52,55,60],[50,53,57,62],[46,53,58,62]]; minor=[[50,53,57,62],[46,53,58,62],[43,50,55,58],[45,52,57,61]]; lift=[[46,53,58,62],[48,52,55,60],[41,53,57,60],[50,53,57,62]]
    # level per part: 0 light plucks, 1 groove, 2 full, .4 held breath
    lev=[(0,0),(Q[3],1),(Q[5],.4),(reveal,2),(Q[7],1),(Q[9],2),(Q[10],1),(Q[13],2),(Q[20],.4),(Q[21],1),(Q[23],.4),(Q[27],1),(Q[28],.4),(Q[29],1),(Q[30],.4),(Q[31],1),(ngam-.1,2),(Q[42],1),(dic,2),(Q[44],1),(Q[46],.4),(W('betulbetul',7),2)]
    pr=lambda t:minor if Q[7]<=t<Q[9] or Q[23]<=t<Q[29] or Q[30]<=t<Q[34] else lift if t>=Q[44] or Q[13]<=t<Q[20] else major
    bar=0; t=0.
    while t<D-1.2:
        lvl=[l for a,l in lev if a<=t+.3][-1]; c=pr(t+.1)[bar%4]; F0=c[0] if c[0]<=43 else c[0]-12
        for m in c[1:]: M.add(pad(m,B*4+.8),t,.030)
        if lvl!=.4:
            for st in ((0,3,4,7) if bar%2 else (0,3,6)): M.add(bass(F0 if F0>=36 else F0+12,B*.8),t+st*B/2,.17)
            pat=[0,2,1,3,2,3,1,2] if bar%2 else [3,1,2,0,3,2,1,2]
            for k in range(8):
                if lvl==0 and k%2: continue
                n=(c[1:]+[c[1]+12])[pat[k]]+12; M.add(mar(n) if k%2 or lvl<2 else pluck(n,.5,.7),t+k*B/2,.09,.35*(-1)**k)
        else: M.add(mar(c[1]+12),t,.07,-.2); M.add(mar(c[2]+12),t+B*2,.06,.2)
        for k in range(4):
            if lvl>=1 or (lvl==0 and k%2==0): DR.add(kick(),t+k*B,.30 if lvl==2 else .2)
            if lvl>=1 and k%2: DR.add(clap(),t+k*B,.10 if lvl==2 else .06)
            if lvl==2:
                for j in(0,.5): DR.add(hat(),t+(k+j)*B,.07 if j else .04,.2)
        t+=B*4; bar+=1
    for m in(53,60,65,69,72): M.add(pluck(m,2.4,.6),end+.05,.13); M.add(pad(m,2.5),end,.03)
    for q in Q[1:]: E.add(whoosh(),q-.24,.14)
    P=lambda n,x,g=.15,p=0:E.add(pop(n),x,g,p); C=lambda x,g=.09,p=0:E.add(coin(R.choice([86,88,91,93])),x,g,p)
    def run(a,b,r,g):
        x=a
        while x<b: E.add(step(),x,g*(.7+.6*R.random()),R.random()*1.2-.6); x+=1/r*(.85+.3*R.random())
    # 1 hook
    P(79,W('rm50',1)-.1,.18); [C(W('rm50',1)+.1+k*.16,.07,(-1)**k*.4) for k in range(7)]
    x=W('rm100',1); E.add(slide(.33,1500,300),x-.35,.05); E.add(thud(),x,.6); P(55,x+.02,.2)
    P(76,W('siapa',1),.16); E.add(slide(.5,300,420),W('tu',1),.04)
    a,b=W('main',1),W('tak',1,1)-.05; x=a; g=.045
    while x<b: E.add(tick(1500),x,.22); x+=g; g*=1.11
    E.add(clunk(),b,.5); E.add(beep(46,.32),b,.16); E.add(beep(45,.32),b+.02,.12)
    [E.add(beep(R.integers(74,90),.05),Q[5]+.2+k*.21,.035,R.random()-.5) for k in range(int((Q[6]-Q[5])/.21))]
    E.add(rise(reveal-Q[5]-.6,48,72),Q[5]+.6,.035); E.add(thud(),reveal,.5); [E.add(bell(m,1.4),reveal+k*.05,.07) for k,m in enumerate((65,69,72,77))]
    # 2 risk
    x=W('risiko',2); P(60,x-.05,.22); E.add(growl(.7),x,.14)
    a,b=Q[8],W('meninggal',2); [E.add(tick(1100),a+.1+k/14,.09) for k in range(int((b-a-.1)*14))]; E.add(bell(58,1.4),b,.10)
    a,b=Q[9]+.4,Q[10]-.3; [P(R.choice([72,76,79,81,84]),a+(b-a)*(k/60)**.6,.05,R.random()*1.6-.8) for k in range(60)]; E.add(rise(b-a,50,74),a,.03)
    a,b=W('dia',2,3),W('ramai',2)+.1; E.add(rise(b-a,60,81),a,.035); [E.add(beep(72+k,.05),a+(b-a)*k/12,.05) for k in range(12)]; E.add(bell(84,.7),b,.06)
    x=W('claim',2); [E.add(clunk(),x+.12+k*.16,.3,(k-1)*.4) for k in range(3)]; [E.add(noise(.12,'band',[1800,7000])*np.exp(-T(.12)*22),x+.6+k*.23,.07,R.random()-.5) for k in range(5)]
    [P(67+4*k,W('sebab',2)+.02+k*.12,.12) for k in range(4)]; [E.add(coin(84+3*k),W('harga',2)+k*.13,.09) for k in range(4)]
    # 3 sum
    [E.add(tick(1900+300*(k%3)),Q[13]+.15+k*.11,.14) for k in range(9)]
    a=W('10000',3); b=W('orang',3); [P(70+k//3,a+(b-a)*(k/36),.055,R.random()*1.4-.7) for k in range(36)]; E.add(rise(b-a,55,79),a,.04); E.add(bell(79,.9),b,.09)
    for x,g in((W('claim',3)+.12,.85),(W('kos',3)+.12,.6)): E.add(slide(.3,900,220),x-.3,.05); E.add(thud(),x,g); E.add(clunk(),x,.4)
    [C(W('claim',3)+.2+k*.07,.06,R.random()-.5) for k in range(8)]; E.add(thud(),h650,.4); [E.add(bell(m,1.2),h650+k*.04,.07) for k,m in enumerate((65,70,74,77))]
    x=W('10000',3,1); E.add(rise(x-Q[18]-.1,48,70),Q[18]+.1,.06); E.add(thud(),x,.7); [C(x+.05+1.3*(k/34)**1.2,.06,R.random()*1.6-.8) for k in range(34)]
    E.add(slide(.3,1500,350),h65-.3,.05); E.add(thud(),h65,.6); [E.add(bell(m,1.3),h65+k*.05,.08) for k,m in enumerate((72,76,79,84))]
    E.add(slide(.9,500,260)*(1+.3*np.sin(2*np.pi*7*T(.9))),W('rumit',3)-.3,.045); [E.add(tick(1500),Q[20]+.2+k*.13,.08) for k in range(12)]; E.add(bell(77,.9),W('asas',3),.08)
    # 4 cover
    run(Q[22],W('habis',4),8,.14); P(74,W('habis',4)-.25,.2); E.add(noise(.18,'band',[500,2500])*np.exp(-T(.18)*16),W('habis',4),.12)
    def rain(a,b,g): n=int((b-a)*SR); E.add(noise((b-a),'band',[1500,9000])*env(n,.12,.12),a,g); [E.add(tick(R.uniform(900,2600)),a+R.random()*(b-a),.05*R.random(),R.random()*1.6-.8) for _ in range(int((b-a)*26))]
    rain(Q[23],Q[24],.045); rain(Q[27],Q[29],.045); rain(Q[46],Q[47],.04)
    x=W('cover',4)-.05; E.add(noise(.2,'band',[200,1500])*np.exp(-T(.2)*18),x,.5); P(62,x,.2)
    for w,m in(('meninggal',58),('hilang',62),('sakit',65)): E.add(bell(m,1.0),W(w,4)-.03,.12); P(m+12,W(w,4),.1)
    x=W('sakit',4); [E.add(beep(81,.08),x+.25+k*.33,.06) for k in range(3)]
    E.add(rise(1.0,55,72),Q[27]+.25,.035); [P(74+3*k,Q[27]+.3+k*.22,.1) for k in range(3)]
    x=W('lagi',4,1); E.add(growl(1.35),x,.26); E.add(rise(1.1,30,44),x,.10); [E.add(thud(),x+.1+k*.36,.28+.12*k) for k in range(3)]
    a=W('so',4)+.1; b=W('ikut',4)+.15; [C(a+(b-a)*k/7,.08) for k in range(7)]; E.add(rise(b-a,55,79),a,.04)
    # 5 wrong
    x=W('salah',5); [E.add(beep(70 if k%2 else 64,.16),x+k*.2,.10) for k in range(5)]; E.add(zap(.4),x,.12)
    run(Q[31],Q[31]+.75,22,.12); E.add(bell(84,.6),W('murah',5),.09)
    a,b=Q[32],W('cukup',5); [C(a+(b+.5-a)*k/16,.065,R.random()*1.4-.7) for k in range(16)]; E.add(slide(1.2,700,160),b+.05,.07); E.add(thud(),b+.2,.35)
    x=W('mahal',5); E.add(thud(),x,.55); E.add(beep(52,.25),x,.1); run(W('orang',5)-.1,Q[34]-.2,14,.12)
    a=Q[34]; [E.add(noise(.3,'band',[300,900])*np.sin(np.pi*T(.3)/.3)*(1+np.sin(2*np.pi*34*T(.3))),a+.1+k*.42,.06,(-1)**k*.4) for k in range(3)]; [E.add(bell(m,1.5),ngam+k*.05,.10) for k,m in enumerate((72,77,81,84))]; [C(ngam+.1+k*.07,.05) for k in range(6)]
    # 6 other places
    for w,k,m in(('bank',0,72),('dana',0,74),('syarikat',1,76)): E.add(bell(m,.8),W(w,6,k),.08); P(m,W(w,6,k),.12)
    x=W('tak',6); [E.add(beep(58,.12),x+k*.18,.09) for k in range(2)]
    a=Q[39]; [C(a+.1+k*.17,.06,.3+.3*R.random()) for k in range(int((Q[40]-a-.2)/.17))]; E.add(bell(81,.8),W('cukup',6),.07)
    x=W('medical',6); [P(76+2*k,x-.2+k*.2,.08) for k in range(6)]
    run(Q[42]+.15,W('risiko',6)-.05,9,.13)
    C(W('duit',6,1),.16); P(79,W('duit',6,1),.12); P(60,W('risiko',6),.18); E.add(growl(.4),W('risiko',6),.08)
    E.add(thud(),dic,.65); E.add(clunk(),dic,.45); [E.add(bell(m,1.0),dic+.08+k*.05,.06) for k,m in enumerate((65,69,72))]
    # 7 close
    x=W('bayar',7); E.add(beep(84,.07),x-.05,.09); E.add(beep(89,.12),x+.05,.09); [C(x+.1+k*.1,.07,.3) for k in range(7)]
    x=W('siapsiap',7); E.add(bell(77,.8),x,.10); E.add(bell(84,.9),x+.1,.10)
    x=W('betulbetul',7); E.add(noise(.2,'band',[200,1500])*np.exp(-T(.2)*18),x,.5); [E.add(bell(m,1.5),x+.05+k*.06,.07) for k,m in enumerate((65,69,72,77))]
    a=Q[47]; [C(a+.05+k*.06,.055,R.random()*1.4-.7) for k in range(int((Q[48]-a)/.06))]
    P(79,W('sebulan',7),.18); E.add(thud(),end+.08,.4); P(76,end+.65,.16); P(83,end+.9,.16)
    ir=R.standard_normal((int(.9*SR),2))*np.exp(-T(.9)*6.5)[:,None]; ir=filt(ir,'band',[300,6500]); ir/=np.sqrt((ir**2).sum(0))
    wet=lambda x,g:x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
    mu=wet(M.b,.22)[:N]+DR.b[:N]; ef=wet(E.b,.10)[:N]; v=sf.read(H+'/voice.wav')[0]; v=filt(v,'high',75); r=np.sqrt(np.mean(v[abs(v)>.02]**2)); v=np.tanh(v*(.17/r)*1.1)/1.05
    e=np.sqrt(np.maximum(1e-9,filt(v**2,'low',5,1))); du=1-.55*np.clip(e/.09,0,1); mu*=du[:,None]; ef*=(1-.25*np.clip(e/.09,0,1))[:,None]
    x=v[:,None]*1.0+mu*.95+ef*.9; f=np.ones(N); k=int(.4*SR); f[-k:]=np.linspace(1,0,k); x*=f[:,None]; sf.write(S+'/acraw.wav',x*.5,SR,subtype='FLOAT')
    o=subprocess.run(['ffmpeg','-hide_banner','-i',S+'/acraw.wav','-af','loudnorm=I=-14.5:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(o[o.rindex('{'):]); g=-14.6-float(j['input_i'])
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',S+'/acraw.wav','-af',f'volume={g}dB,alimiter=limit=.80:attack=3:release=60:level=0','-ar','48000',S+'/acmix.wav'],check=True)
    act=e>.05; sn=20*np.log10(np.sqrt(np.mean(v[act]**2))/np.sqrt(np.mean((mu*.95+ef*.9)[act]**2))); print('gain',round(g,2),'voice over bed dB',round(sn,1)); print(subprocess.run(['ffmpeg','-hide_banner','-i',S+'/acmix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:])
