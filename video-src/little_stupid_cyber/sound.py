"original dark-synthwave score + cyberpunk SFX for Little Stupid. python3 sound.py -> $S/cmix.wav"
import importlib.util,os; H=os.path.dirname(os.path.abspath(__file__)); _s=importlib.util.spec_from_file_location('osound',H+'/../little_stupid/sound.py'); O=importlib.util.module_from_spec(_s); _s.loader.exec_module(O); globals().update({k:v for k,v in vars(O).items() if not k.startswith('__')}); H=os.path.dirname(os.path.abspath(__file__))
BM=bool(os.environ.get('LS_BM')); X='b' if BM else ''
_E=json.load(open(H+'/../little_stupid/voice.json')); _a=[0]+[l['t0'] for l in _E['lines']]+[_E['lines'][-1]['t1'],_E['duration']]; _b=[0]+list(L)+[V['lines'][-1]['t1'],D]
w=lambda t: float(np.interp(t,_a,_b)) if BM else t   # English cue time -> time in this version
BT=60/90; G16=BT/4
def saw(m,d,det=.006,n=5,bright=3000,a=.01,r=.1,stereo=True):
    t=T(d); o=np.zeros((len(t),2))
    for q in range(n):
        f=hz(m)*(1+det*(q-(n-1)/2)/max(1,n-1)*2); s=osc(2*np.pi*f*t+R.random()*6.28,min(40,int(16000/f)),1.0); p=(q/(n-1)-.5)*1.4 if n>1 else 0; o+=np.stack([s*(1-p)/2,s*(1+p)/2],1)
    return filt(o/n,'low',min(bright,20000))*env(len(t),a,r)[:,None]
def bass(m,d,cut): t=T(d); f=hz(m); s=osc(2*np.pi*f*t,30,1.0)+.7*np.sign(np.sin(2*np.pi*f*1.004*t))*.5; lo=filt(s,'low',cut); hi=filt(s,'low',cut*3.2)*np.exp(-t*16); return np.tanh((lo+hi*.8+.8*np.sin(2*np.pi*f*t))*.8)*env(len(t),.004,.03)
def kick(): t=T(.42); ph=2*np.pi*(46*t+150*.030*(1-np.exp(-t/.030))); return np.tanh(2*np.sin(ph)*np.exp(-t*8))*env(len(t),.001,.05)+noise(.42,(1500,6000))*np.exp(-t*220)*.4
def snare(): t=T(.45); b=noise(.45,(700,8500))*np.exp(-t*5)*(t<.21)*np.clip((.225-t)/.02,0,1); return b*1.1+np.sin(2*np.pi*(188*t+.8*(1-np.exp(-t*40))))*np.exp(-t*22)*.8
def hat(o=0): d=.22 if o else .06; t=T(d); return noise(d,7500,'high')*np.exp(-t*(16 if o else 70))
def slead(m,d): # glide-free analogue lead with slow vibrato
    t=T(d); f=hz(m)*(1+.006*np.sin(2*np.pi*5.2*t)*np.clip(t*2-.4,0,1)); ph=2*np.pi*np.cumsum(f)/SR; s=osc(ph,24,1.0)+.6*osc(ph*1.005+1,24,1.0); return filt(s,'low',2600)*env(len(t),.03,.35)*.45
def zap(a,b,d,sq=1): t=T(d); ph=2*np.pi*np.cumsum(np.geomspace(a,b,len(t)))/SR; s=np.sin(ph); return (np.sign(s)*.35+s*.65 if sq else s)*np.exp(-t*4/d)*env(len(t),.002,.02)
def crush(y,n=9,q=7): z=np.repeat(y[::n],n)[:len(y)]; return np.round(z*q)/q
def car(d=2.2,p=1): t=T(d); f=95*(1.16-.32/(1+np.exp(-(t-d/2)*5))); ph=2*np.pi*np.cumsum(f)/SR; y=(osc(ph,20,1.0)*.35+noise(d,(300,1800))*.8)*np.exp(-((t-d/2)/(d*.20))**2); a=np.clip(t/d,0,1)*2-1; a=a*p; return np.stack([y*(1-a)/2,y*(1+a)/2],1)*1.4
def buzz(d): t=T(d); return np.sign(np.sin(2*np.pi*100*t))*.3*filt(np.ones(len(t)),'low',3000)+noise(d,(2500,7000))*.35*(np.sin(2*np.pi*100*t)>.6)
if __name__=='__main__':
    M,E,W_,DR=Bus(),Bus(),Bus(),Bus(); s10=L[10]
    ch=[(0,[38,50,57,62]),(5.7,[38,53,57,65]),(10,[34,50,53,62]),(13.9,[36,52,55,64]),(18.8,[38,50,57,62]),(23.6,[36,51,55,63]),(28.3,[34,49,53,61]),(31.1,[33,48,52,60]),(39.5,[38,53,57,60]),(45.3,[38,50,57,65]),(49.8,[34,50,58,65]),(53,[36,52,55,64]),(56.3,[31,50,55,62]),(59.5,[34,50,53,62]),(62.7,[33,49,52,61]),(66.2,[38,53,57,64]),(70.6,[36,52,55,62]),(79,[34,53,58,62]),
        (84.7,[41,53,60,65]),(89.5,[36,55,60,64]),(93.1,[38,53,57,65]),(96.8,[34,53,57,62,69]),(99.3,[36,52,60,67]),(102,[38,53,57,65]),(104.4,[38,50,57,60]),(107.5,[34,50,53,60]),(110.7,[34,49,53,58]),(113.8,[33,49,52,58]),(116.7,[36,51,55,60]),(119.6,[31,50,55,58]),(123,[33,49,52,61]),(126.3,[38,53,57]),(130,[34,53,58,65]),(133,[36,52,55,64]),(135.6,[41,57,60,65]),(140.6,[36,55,60,67]),(144.6,[34,53,62,65,69]),(148.7,[36,55,64,67]),(153.1,[38,54,57,62,66]),(156.4,[43,55,59,62,66]),(158.6,[38,54,57,62,66]),(D+2,[])]
    stp=L[26]+2.75; q=lambda t: round(t/(BT/2))*(BT/2); C=[(q(w(a) if a<D+1 else a),n) for a,n in ch]
    EN=[(0,1),(5.7,2),(18.8,3),(31.1,2),(45.3,4),(62.7,1),(66.2,3),(73.75,2.6),(79,3.4),(stp,.4),(84.7,1),(99.3,4),(104.4,3),(119.6,4),(125.7,0),(126.3,3),(135.6,1),(144.6,2.4),(153.1,4),(D-1.2,0)]
    EN=[(w(a) if a not in(stp,D-1.2) else a,e) for a,e in EN]
    def en(t): return [e for a,e in EN if a<=t+.02][-1]
    for (a,n),(b,_) in zip(C,C[1:]):
        if not n: continue
        d=b-a+.9; e=en(a+.1); M.add(np.sum([saw(m,d,.009,5,900+520*e,.35 if a else 1.4,1.0) for m in n if m>45],0),a-.12 if a else 0,.20)
        M.add(np.sum([saw(m-12,d,.006,3,600,.4,1.) for m in n[1:3]],0),max(a-.1,0),.14)
        t=a; k=int(round(a/G16)); tones=[m for m in n if m>45]; arp=tones+[m+12 for m in tones]
        while t<b-.01:
            e=en(t)
            if k%2==0 and e>=2: r=n[0]-(12 if n[0]>40 else 0); M.add(bass(r+(12 if (k//2)%4==3 and e>=3 else 0),BT/2*.92,240+110*e),t,.30)
            if e>=1: x=arp[(k*3)%len(arp)] if e>=2.4 else arp[(k//2)%len(arp)]; (k%2==0 or e>=2.4) and M.add(pluck(x+(12 if x<62 else 0),.7),t,(.055+.012*e),(-1)**k*.5)
            t+=G16; k+=1
    for i in range(int(D/(BT/2))):
        t=i*BT/2; e=en(t); b8=i%8; ph=i%16
        if e>=2.4 and (b8 in(0,5) or (e>=4 and b8==3)): DR.add(kick(),t,.62)
        if 2<=e<2.4 and b8==0: DR.add(kick(),t,.45)
        if e>=3.3 and e<3.6 and i%2==0: DR.add(kick(),t,.5)
        if e>=2.6 and b8 in(2,6): DR.add(snare(),t,.34 if e<4 else .42)
        if e>=2.4: DR.add(hat(ph==15),t,.13 if i%2 else .20,.3); e>=4 and DR.add(hat(),t+BT/4,.09,-.3)
    for a in(18.8,45.3,66.2,99.3,119.6,126.3,144.6,153.1): a=q(w(a)); DR.add(noise(3,(2200,12000))*np.exp(-T(3)*1.7),a,.20); DR.add(drum(40),a,.6)
    for a,d in((45.3,2.0),(66.2,1.6),(99.3,1.4),(126.3,1.2),(153.1,2.0)): DR.add(riser(d),q(w(a))-d,.13)
    for a,m,d in((1.9,74,1.7),(3.4,77,1.2),(4.4,76,1.4),(19.6,81,1.4),(21,79,.9),(21.8,77,1.8),(86.8,81,1.8),(88.5,84,1.0),(89.7,83,2.6),(94,81,1.4),(95.4,77,1.6),(97.2,81,2),(136.2,81,1.6),(137.7,84,1.4),(139,86,2.0),(144.9,89,1.7),(146.5,88,1.2),(147.6,84,2),(150,88,1.5),(151.5,91,1.4),(156.6,86,1.2),(157.7,90,2.4)): M.add(slead(m-12,d),q(w(a)),.13,.12)
    # ---- SFX ----
    fxs=json.load(open(S+'cstarts'+X+'.json')); st=[x/24 for x in fxs['st']]; hum=filt(R.standard_normal((N,2)),'band',(70,260)); W_.add(hum,0,.10)
    for i,f in enumerate(fxs['fx']):
        if f.get('rain'): d=st[i+1]-st[i]+.5; rn=filt(R.standard_normal((int(d*SR),2)),'band',(1400,9000)); dr=(R.random((int(d*SR),2))>.9994)*R.uniform(.2,1,(int(d*SR),2)); W_.add((rn*.16+filt(dr,'band',(1800,6000))*3.0)*env(int(d*SR),.2,.35)[:,None],st[i]-.1,.55*f['rain'])
    for a,p,g in((.5,1,.22),(3.2,-1,.2),(20,1,.2),(29.4,-1,.12),(46.4,1,.18),(48.6,-1,.18),(66.8,1,.16),(71,-1,.16),(127,1,.2),(129,-1,.18),(142,1,.10)): E.add(car(2.4,p),w(a),g)
    def steps(a,b,g=.2,st_=.55): [E.add(noise(.20,(500,3200))*np.exp(-T(.20)*28)*g*R.uniform(.7,1.1)+np.pad(noise(.1,(3000,9000))*np.exp(-T(.1)*30)*g*.5,(int(.02*SR),0))[:int(.2*SR)] if 0 else noise(.20,(500,3200))*np.exp(-T(.20)*28)*g*R.uniform(.7,1.1),t,.8,(-1)**i*.15) for i,t in enumerate(np.arange(w(a),w(b),st_))]
    steps(.4,5.4,.16); steps(19.2,23.2,.2); steps(50,56,.10); steps(56.4,62.5,.24); steps(66.4,73,.22); steps(86.9,92.8,.24); steps(116.6,119.2,.20); steps(126.4,129.8,.18,.28); steps(130.1,135.2,.10,.33)
    s4=L[4]+1.55; dS=st[4]; E.add(whoosh(1.4),dS-2.1,.4); E.add(splash(),dS-.62,.75); E.add(thud(48,1),dS-.63,.7)
    E.add(thud(40,1),L[5]-.10,.6); E.add(zap(300,1900,.35),L[5]-.05,.16); [E.add(np.sin(2*np.pi*hz(m)*T(.5))*np.exp(-T(.5)*9),L[5]+.10+i*.07,.10) for i,m in enumerate((74,78,81,86))]
    for i in range(16): a=L[9]+.55+i*.13+R.uniform(0,.05); E.add(crush(noise(.09,(300,6000))*np.exp(-T(.09)*20)+zap(R.uniform(200,1500),R.uniform(80,900),.09)*.7),a,.13,R.uniform(-.6,.6))
    E.add(zap(420,45,1.9,1),L[9]+.6,.20)
    for a in(L[10]+2.35,L[11]+.62,L[12]+.55,L[13]+.55): a-=.03; E.add(whoosh(.55,150,1400),a-.45,.40); E.add(thud(46,1.2),a,.95); E.add(metal(150,1.4)*np.exp(-T(1.4)*3),a,.30); E.add(buzz(.35)*np.exp(-T(.35)*8),a+.03,.12)
    for i in range(3): [E.add(crush(np.sin(2*np.pi*f*T(.16))*env(int(.16*SR),.004,.03),5,9),w(39.55)+i*1.25+k*.19,.15) for k,f in enumerate((880,880))]
    E.add(whoosh(.6,200,1800),st[10]+1.0,.35); E.add(thud(58,1.1),st[10]+1.62,.85); E.add(splash(.5)[:int(1.2*SR)]*np.exp(-T(1.2)*3),st[10]+1.62,.35)
    for a,d in((45.42,.10),(45.62,.06),(45.80,.16),(46.05,.09),(46.3,.12),(48.25,.09),(48.5,.08)): E.add(buzz(d),a-45.4+st[11]+.05,.20)
    E.add(buzz(4.3)*env(int(4.3*SR),.1,.3),st[11]+.05,.035)
    for i in range(26): a=st[14]+(1.35+.085*i); E.add(thud(84,.35)[:int(.5*SR)],a+.2,.28,R.uniform(-.7,.7)); E.add(zap(500+40*i,1100+60*i,.09),a+.2,.09,R.uniform(-.7,.7))
    def ticks(a,b,per,off,g=.2):
        a,b=w(a),w(b)
        for t in np.arange(a+off,b,per): E.add(whoosh(.2,900,5200),t-.03,g*.8); n=int(.08*SR); E.add(np.sin(2*np.pi*np.linspace(1400,900,n)*np.arange(n)/SR)*np.exp(-np.arange(n)/SR*50),t+.05,g*.8)
    ticks(66.27,73.6,1.9,1.7,.26); ticks(104.36,110.6,1.5,1.5,.22); ticks(110.72,113.8,1.05,.5,.26); ticks(113.9,116.4,.13,.05,.10); ticks(116.55,119.4,.8,.5,.24); ticks(119.6,126,1.3,1.3,.18)
    for k in range(9): a=st[16]+.2875+k*.575; E.add(whoosh(.28,200,1500),a-.2,.38,-.3); E.add(thud(70,.6)[:int(.6*SR)],a+.02,.42,.35); E.add(zap(900,300,.12),a+.02,.10,.35)
    g0=st[17]
    E.add(grind(stp-g0)*np.linspace(1,.6,int((stp-g0)*SR)),g0-.05,.34); [E.add(metal(520,.7)*np.exp(-T(.7)*9),t,.09,R.uniform(-.4,.4)) for t in np.arange(g0+.1,stp-.6,.25)]; E.add(zap(700,30,1.6),stp-1.3,.25); E.add(thud(38,1.3),stp,.9); E.add(metal(92,4),stp,.30)
    [E.add(np.sin(2*np.pi*hz(m)*T(1.8))*np.exp(-T(1.8)*2.8),w(93.4)+i*.7,.06,(-1)**i*.5) for i,m in enumerate((81,84,79,88))]
    d5=st[23]-st[22]; E.add(noise(d5,(500,3800))*env(int(d5*SR),.2,.4)*(1+.4*np.sin(2*np.pi*.57*T(d5)-1)),st[22],.24); E.add(metal(310,5)*0+0,99.3,0); [E.add(noise(.12,(3000,9000))*np.exp(-T(.12)*30),a,.12,R.uniform(-.5,.5)) for a in np.arange(st[22]+.2,st[23]-.1,.11)]
    E.add(riser(2.7),w(113.75),.30); E.add(riser(2.8),w(116.6),.24)
    tb=st[34]+2.05; E.add(whoosh(1.5),tb-1.35,.35); E.add(splash(1.25),tb,.85); E.add(thud(46,1.2),tb,.7); [E.add(noise(3,(200,900))*env(int(3*SR),1,1)*(1+.6*np.sin(2*np.pi*.5*T(3))),w(156.3)+i*1.6,.10,(-1)**i*.4) for i in range(3)]
    for a in st[1:-1]: E.add(crush(noise(.07,(800,9000)),7,6)*np.exp(-T(.07)*30),a-.01,.05)
    # ---- mix ----
    v,_=sf.read(H+('/voice_bm.wav' if BM else '/../little_stupid/voice.wav')); v=v if v.ndim==1 else v[:,0]; v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=filt(v,'high',75); vb=sosfiltfilt(butter(2,(180,420),'band',fs=SR,output='sos'),v); v=v+.12*vb; e=np.sqrt(smooth(v**2,.012)); th=.10; v=v*np.minimum(1,(np.maximum(e,1e-6)/th)**(-.35))
    al=lambda x:x[:N]; t=np.arange(N)/SR; kk=np.ones(N+SR*12)  # kick sidechain pump
    for i in range(int(D/(BT/2))):
        tt=i*BT/2; e_=en(tt); b8=i%8
        if e_>=2.4 and b8 in(0,5): a=int(tt*SR); n=int(.30*SR); kk[a:a+n]*=.55+.45*np.linspace(0,1,n)**.7
    m=M.x*kk[:,None]; m=m+rev(m,2.6,.02,5000)*.35; d8=int(BT*.75*SR); m[d8:]+=.16*m[:-d8,::-1]; m=m/np.sqrt((m**2).mean())+DR.x/np.sqrt((DR.x[:N]**2).mean())*.62+rev(DR.x,1.2,.01,6000,8)/np.sqrt((DR.x[:N]**2).mean())*.10; m=filt(m,'high',30); fx=E.x+rev(E.x,2.2,seed=3)*.22
    ve=np.sqrt(smooth(v**2,.09)); act=np.clip(smooth(np.clip(ve/.035,0,1),.10),0,1); hold=1-act*.62
    m,fx,wd=al(m),al(fx),al(W_.x); mr=lambda x:np.sqrt((x**2).mean()); m*=.064/mr(m); m=np.tanh(m*1.6)/1.6; b_=filt(m,'band',(900,3600)); m=m-b_*(.38*act)[:,None]; fx=np.tanh(fx*.80*1.2)/1.2; v*=.115/mr(v[np.abs(ve)>.01]); vr=rev(np.stack([v,v],1),1.2,.02,4000,5)*.04
    dip=np.ones(N)
    for a,b in((L[17]-.45,L[17]-.05),(w(125.75),w(126.2))): dip*=1-.8*np.clip((t-a+.12)/.12,0,1)*np.clip((b+.05-t)/.05,0,1)
    out=np.stack([v,v],1)+vr+m*(hold*dip)[:,None]+fx*(1-act*.32)[:,None]+wd*.35*(dip*(1-.45*act))[:,None]; f=np.ones(N); k=int(1.6*SR); f[-k:]=np.cos(np.linspace(0,np.pi/2,k))**1.3; k=int(.15*SR); f[:k]=np.linspace(0,1,k); out*=f[:,None]
    sf.write(S+'cpre'+X+'.wav',out/max(1,np.abs(out).max()/.98),SR,subtype='FLOAT'); sf.write(S+'stem_music'+X+'.wav',m*(hold*dip)[:,None],SR); sf.write(S+'stem_fx'+X+'.wav',fx,SR); sf.write(S+'stem_voice'+X+'.wav',v,SR)
    j=subprocess.run(['ffmpeg','-hide_banner','-i',S+'cpre'+X+'.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; qq=json.loads(j[j.rindex('{'):]); g=-15-float(qq['input_i'])
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',S+'cpre'+X+'.wav','-af',f'volume={g:.2f}dB,alimiter=limit=0.80:attack=4:release=90:level=disabled','-ar','48000','-c:a','pcm_s24le',S+'cmix'+X+'.wav'],check=True); print('gain',round(g,2),qq['input_i'],qq['input_tp'])
