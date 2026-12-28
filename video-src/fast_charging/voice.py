"""Fast Charging narration (ElevenLabs Liam, BM): tighten pauses, small tempo lift, word timings -> voice.json, voice.wav
python3 voice.py <folder with p1..6.wav/json from the API> [tempo]"""
import json,re,subprocess,sys,numpy as np,soundfile as sf
I=sys.argv[1]; SR=48000; TEMPO=float(sys.argv[2]) if len(sys.argv)>2 else 1.06; KEEP=.30; LEAD=.35; GAP=.38; GAP1=GAP+0.0047; TAIL=2.9
SHOW=[('lima puluh peratus','50%'),('enam peratus','6%'),('dua puluh peratus','20%'),('enam puluh lima watt','65 watt'),('enam puluh lima','65'),('empat puluh lima','45'),('lima belas','15'),('lima watt','5 watt'),('lapan puluh','80'),('dua puluh','20'),('seratus','100'),('sifar','0')]; ST=lambda x:x.lower().strip('.,?!')
out=[np.zeros(int(LEAD*SR))]; pos=LEAD; W=[]; SC=[]
for i in range(6):
    x,_=sf.read(f'{I}/p{i+1}.wav'); h=480; e=np.sqrt(np.array([np.mean(x[k:k+h]**2) for k in range(0,len(x)-h,h)])); q=e<.04*np.percentile(e,95); keep=np.ones(len(x),bool); k=0
    while k<len(q):
        if q[k]:
            j=k
            while j<len(q) and q[j]: j+=1
            n=(j-k)*.01; m=.05 if k==0 or j==len(q) else KEEP
            if n>m+.04: keep[int((k*.01+(m*.6 if k else 0))*SR):int((j*.01-(m*.4 if j<len(q) else 0))*SR)]=False
            k=j
        else: k+=1
    cum=np.concatenate([[0],np.cumsum(keep)])/SR/TEMPO; M=lambda t:float(cum[min(len(x),max(0,int(t*SR)))])
    y=x[keep]; n=240; y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n); sf.write(I+'/_a.wav',y,SR); subprocess.run(['ffmpeg','-loglevel','error','-y','-i',I+'/_a.wav','-af',f'atempo={TEMPO}',I+'/_b.wav'],check=True); y=sf.read(I+'/_b.wav')[0]
    a=json.load(open(f'{I}/p{i+1}.json')); t=''.join(a['c']); w=[[m[0],round(pos+M(a['s'][m.start()]),3),round(pos+M(a['e'][m.end()-1]),3)] for m in re.finditer(r'\S+',t)]; k=0
    while k<len(w):
        for s,d in SHOW:
            z=s.split(); n=len(z)
            if [ST(v[0]) for v in w[k:k+n]]==z: q=w[k+n-1][0]; w[k:k+n]=[[d+q[len(q.rstrip('.,?!')):],w[k][1],w[k+n-1][2]]]; break
        k+=1
    SC.append([w[0][1],w[-1][2]]); W+=[v+[i+1] for v in w]; g=int((GAP if i else GAP1)*SR); out+=[y,np.zeros(g)]; pos+=len(y)/SR+g/SR
D=round(W[-1][2]+TAIL,3); v=np.concatenate(out); v=np.pad(v,(0,max(0,int(D*SR)-len(v))))[:int(D*SR)]; sf.write('voice.wav',v/abs(v).max()*.89,SR,subtype='PCM_16'); json.dump(dict(duration=D,scenes=SC,words=W),open('voice.json','w'),ensure_ascii=False); print('duration',D); print(SC)
print(' '.join(f'{a}@{b:.2f}' for a,b,c,d in W))
