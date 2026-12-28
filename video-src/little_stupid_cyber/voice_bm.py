"""Malay narration (ElevenLabs Liam, eleven_v3): tighten pauses, tempo, line and word timings -> voice_bm.json + voice_bm.wav
Inputs: p1..6.wav (48 kHz) and p1..6.json (character timings) from the API, parts.json (script scenes)."""
import json,subprocess,sys,numpy as np,soundfile as sf
I=sys.argv[1]; SR=48000; TEMPO=float(sys.argv[2]) if len(sys.argv)>2 else 1.0; KEEP=.42; P=json.load(open(I+'/parts.json')); out=[np.zeros(int(1.2*SR))]; pos=1.2; LN=[]
PAUSE={5:.9}  # extra beat after a line (0-based): let the 'Tahniah' joke land
for i,p in enumerate(P):
    x,_=sf.read(f'{I}/p{i+1}.wav'); h=480; e=np.sqrt(np.array([np.mean(x[k:k+h]**2) for k in range(0,len(x)-h,h)])); q=e<.02*np.percentile(e,95)*2; keep=np.ones(len(x),bool); k=0
    while k<len(q):
        if q[k]:
            j=k
            while j<len(q) and q[j]: j+=1
            n=(j-k)*.01; m=.06 if k==0 or j==len(q) else KEEP
            if n>m+.04: a=int((k*.01+(m*.6 if k else 0))*SR); b=int((j*.01-(m*.4 if j<len(q) else 0))*SR); keep[a:b]=False
            k=j
        else: k+=1
    cum=np.concatenate([[0],np.cumsum(keep)])/SR/TEMPO; M=lambda t:float(cum[min(len(x),max(0,int(t*SR)))])
    y=x[keep]; n=240; y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); sf.write(I+'/_a.wav',y,SR); subprocess.run(['ffmpeg','-loglevel','error','-y','-i',I+'/_a.wav','-af',f'atempo={TEMPO}',I+'/_b.wav'],check=True); y=sf.read(I+'/_b.wav')[0]
    a=json.load(open(f'{I}/p{i+1}.json')); t=''.join(a['c']); c=0
    for l in p.split('\n'):
        w=[]
        for s in l.split():
            j=t.index(s,c); c=j+len(s); w.append([s,round(pos+M(a['s'][j]),3),round(pos+M(a['e'][c-1]),3)])
        LN.append(dict(t0=w[0][1],t1=w[-1][2],text=l,words=w))
    for k,g in PAUSE.items():
        if k<len(LN)-1 and len(LN)-len(p.split('\n'))<=k:
            c=int(((LN[k]['t1']+LN[k+1]['t0'])/2-pos)*SR); r=y[c-2400:c+2400]; c=c-2400+int(np.argmin(np.convolve(r**2,np.ones(480),'same'))); y=np.concatenate([y[:c],np.zeros(int(g*SR)),y[c:]])
            for l in LN[k+1:]: l['t0']=round(l['t0']+g,3); l['t1']=round(l['t1']+g,3); l['words']=[[a,round(b+g,3),round(d+g,3)] for a,b,d in l['words']]
    out+=[y,np.zeros(int(.55*SR))]; pos+=len(y)/SR+int(.55*SR)/SR
v=np.concatenate(out); D=round(LN[-1]['t1']+4.5,3); v=np.pad(v,(0,max(0,int(D*SR)-len(v))))[:int(D*SR)]; sf.write('voice_bm.wav',v/abs(v).max()*.89,SR,subtype='PCM_16'); json.dump(dict(duration=D,lines=LN),open('voice_bm.json','w'),ensure_ascii=False)
print('duration',D,'lines',len(LN))
