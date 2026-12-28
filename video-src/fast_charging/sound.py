"Fast Charging: original playful science-documentary score + SFX, ducked under the voice. python3 sound.py -> $S/fcmix.wav"
import json,os,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); S=os.environ.get('S','/tmp'); SR=48000; V=json.load(open(H+'/voice.json')); Q=json.load(open(H+'/shots.json')); D=V['duration']; N=int(D*SR); R=np.random.default_rng(5)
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
if __name__=='__main__':
    M,E,DR=Bus(),Bus(),Bus(); B=60/112; P=W('kuasa',3)-.05; s4=Q[14-1]; s5=Q[16]; s6=Q[21]; end=Q[-1]
    prog=[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]]; up=[[48,55,60,64],[43,55,59,62],[45,57,60,64],[41,53,57,60]]
    bar=0; t=0.
    while t<D-1.2:
        lvl=0 if t<Q[4] else 1 if t<Q[9]-.2 else .4 if t<P else 2 if t<s4 else 1 if t<s5 else 2 if t<Q[17] else .6 if t<s6 else 2; c=(up if P<=t<s4 or t>=s6 else prog)[bar%4]
        for m in c[1:]: M.add(pad(m,B*4+.8),t,.030)
        if lvl!=.4:
            for k,st in enumerate([0,3,4,6]): M.add(bass(c[0]-12 if c[0]>43 else c[0],B*.8),t+st*B/2,.17)
            pat=[0,1,2,3,2,1,3,2]
            for k in range(8): n=(c[1:]+[c[1]+12])[pat[k]]+12; M.add(mar(n) if k%2 or lvl<1 else pluck(n,.5,.7),t+k*B/2,.085 if lvl else .1,.35*(-1)**k)
        for k in range(4):
            if lvl>=1 or (lvl==0 and k%2==0): DR.add(kick(),t+k*B,.30 if lvl==2 else .2)
            if lvl>=1 and k%2: DR.add(clap(),t+k*B,.10 if lvl==2 else .06)
            if lvl==2:
                for j in(0,.5): DR.add(hat(),t+(k+j)*B,.07 if j else .04,.2)
        t+=B*4; bar+=1
    for m in(48,60,64,67,72): M.add(pluck(m,2.4,.6),end+.05,.13); M.add(pad(m,3.2),end,.03)
    for q in Q[1:]: E.add(whoosh(),q-.24,.16)
    a,b=W('0%',1),W('minit',1)+.25
    for k in range(16): E.add(tick(2100 if k%2 else 1700),a+(b-a)*k/16,.10)
    E.add(rise(b-a,57,76),a,.045); E.add(beep(83),b,.09); E.add(beep(88,.16),b+.1,.09)
    for k in range(3): E.add(pop(74),W('telefon',1)+.25*k*(k<2),.0 if k==2 else .14)
    for k in range(5): E.add(tick(900),Q[3]+.3+k*.55,.10)
    for k in(0,1): t=T(.8); E.add(noise(.8,'band',[180,700])*np.sin(np.pi*t/.8)**2*(1+.5*np.sin(2*np.pi*26*t)),Q[3]+.9+k*1.1,.10)
    e=W('elektrik',2); E.add(zap(.4),e-.03,.16); E.add(buzz(1.2),e,.035); E.add(pop(80),e+.05,.16)
    p=W('sambungkan',2)+.2; E.add(clunk(),p,.55); E.add(zap(.2),p+.03,.12); E.add(tick(1200),p+.15,.2); E.add(beep(76),p+.32,.10); E.add(beep(83,.15),p+.43,.10)
    def run(a,b,r,g):
        x=a
        while x<b: E.add(step(),x,g*(.7+.6*R.random()),R.random()*1.2-.6); x+=1/r*(.85+.3*R.random())
    run(Q[6],Q[7],15,.10); E.add(buzz(Q[7]-Q[6]),Q[6],.03); E.add(buzz(Q[8]-Q[7]),Q[7],.045)
    for k in range(6): E.add(clunk(),Q[7]+.1+k*.3,.12)
    for k in range(6): E.add(pop(70+2*k),Q[8]+.2+k*.24,.10)
    for i,w in((6,'tenaga'),(7,'perlu'),(8,'sesuai')): E.add(pop(79),W(w,2),.14)
    E.add(pop(64),Q[9]+.5,.12); E.add(rise(P-Q[10],45,69),Q[10],.05); E.add(thud(),P,.75); E.add(zap(.7),P,.24)
    for m in(48,60,64,67,72,76): M.add(pluck(m,1.6,.9),P,.12)
    t0=W('pengecas',3,1)
    for k in range(6): E.add(pop(62),Q[11]+.6+k*1.8,.07,-.6)
    x=t0+.2; i=0
    while x<s4-.3: E.add(pop([72,76,79,84,81,77][i%6]),x,.045,.55); x+=.13; i+=1
    E.add(rise(s4-.9-t0,52,76),t0,.022); E.add(pop(79),t0+.3,.14); E.add(pop(76),W('banyak',3),.14); E.add(pop(83),W('dibekalkan',3),.14)
    f=W('faham',4); run(s4,f,18,.12); E.add(thud(),f,.45); E.add(beep(52,.28),f,.12)
    for w,n in(('berkomunikasi',74),('menentukan',79),('boleh',74),('selamat',86)): E.add(pop(n),W(w,4)-(.1 if n==74 and w[1]=='e' else 0),.18); E.add(beep(n+5,.06),W(w,4)+.06,.06)
    for k in range(3): E.add(beep(81+k*3,.06),Q[15]+.3+k*.12,.06)
    E.add(pop(79),W('dikawal',4),.14); run(Q[15],Q[16],7,.07)
    E.add(rise(Q[17]-Q[16],50,74),Q[16],.045); run(Q[16],Q[17],14,.08)
    for k in range(9): E.add(clunk(),Q[17]+.15+k*.17,.07)
    m=W('memperlahankan',5); t=T(.8); E.add(np.sin(2*np.pi*np.cumsum(np.geomspace(700,170,len(t)))/SR)*env(len(t),.02,.2),m,.09); E.add(clunk(),m+.45,.3)
    for k in range(3): E.add(beep(84,.07),W('suhu',5)-.05+k*.16,.07)
    g=W('melindungi',5); E.add(thud(),g,.32)
    for k,n in enumerate((72,79,84)): E.add(pluck(n,.9,.8),g+.03+k*.05,.10)
    for k in range(int((Q[21]-Q[20])/.62)): E.add(tick(1300 if k%2 else 1000),Q[20]+.2+k*.62,.16)
    for k,wd in enumerate(('kejuruteraan','teknologi','sistem')): E.add(pop(72+4*k),W(wd,6),.22); E.add(pluck((72,76,79)[k],.8,.8),W(wd,6),.08)
    E.add(beep(84),Q[23]+.15,.08); E.add(beep(91,.2),Q[23]+.27,.08); E.add(thud(),end+.08,.38); E.add(pop(76),end+.6,.16); E.add(pop(83),end+.85,.16)
    ir=R.standard_normal((int(.9*SR),2))*np.exp(-T(.9)*6.5)[:,None]; ir=filt(ir,'band',[300,6500]); ir/=np.sqrt((ir**2).sum(0))
    wet=lambda x,g:x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
    mu=wet(M.b,.22)[:N]+DR.b[:N]; ef=wet(E.b,.10)[:N]; v=sf.read(H+'/voice.wav')[0]; v=filt(v,'high',75); r=np.sqrt(np.mean(v[abs(v)>.02]**2)); v=np.tanh(v*(.17/r)*1.1)/1.05
    e=np.sqrt(np.maximum(1e-9,filt(v**2,'low',5,1))); du=1-.55*np.clip(e/.09,0,1); mu*=du[:,None]; ef*=(1-.25*np.clip(e/.09,0,1))[:,None]
    x=v[:,None]*1.0+mu*.95+ef*.9; f=np.ones(N); k=int(.4*SR); f[-k:]=np.linspace(1,0,k); x*=f[:,None]; sf.write(S+'/fcraw.wav',x*.5,SR,subtype='FLOAT')
    o=subprocess.run(['ffmpeg','-hide_banner','-i',S+'/fcraw.wav','-af','loudnorm=I=-14.5:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(o[o.rindex('{'):]); g=-14.6-float(j['input_i'])
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',S+'/fcraw.wav','-af',f'volume={g}dB,alimiter=limit=.80:attack=3:release=60:level=0','-ar','48000',S+'/fcmix.wav'],check=True)
    act=e>.05; sn=20*np.log10(np.sqrt(np.mean(v[act]**2))/np.sqrt(np.mean((mu*.95+ef*.9)[act]**2))); print('gain',round(g,2),'voice over bed dB',round(sn,1)); print(subprocess.run(['ffmpeg','-hide_banner','-i',S+'/fcmix.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:])
