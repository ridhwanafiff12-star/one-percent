# Narration: 55% am_liam + 45% am_onyx. Writes voice.wav (48k) + voice.json (lines + words)
import sys,json,re,difflib,numpy as np,soundfile as sf
from multiprocessing import Pool
from scipy import signal
S='/tmp/claude-0/s/127974121083/scratchpad/'
L=[l.rsplit('|',1) for l in open('script.txt') if l.strip() and l[0]!='#']; L=[(a.strip(),float(b)) for a,b in L]
SPEED=1.0; LEAD=1.2; TAIL=4.0
norm=lambda w:re.sub(r"[^a-z0-9']",'',w.lower())
def init():
    global K,V,R
    import onnxruntime as ort, sherpa_onnx as so; from kokoro_onnx import Kokoro
    o=ort.SessionOptions(); o.intra_op_num_threads=1
    K=Kokoro.from_session(ort.InferenceSession(S+'tts/kokoro.onnx',o,providers=['CPUExecutionProvider']),S+'tts/voices.bin')
    V=.55*K.get_voice_style('am_liam')+.45*K.get_voice_style('am_onyx')
    D=S+'asr/sherpa-onnx-whisper-base.en/base.en-'
    R=so.OfflineRecognizer.from_whisper(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',tokens=D+'tokens.txt',num_threads=1)
def job(a):
    i,t=a; x,sr=K.create(t,voice=V,speed=SPEED,lang='en-us')
    e=np.convolve(np.abs(x),np.ones(240)/240,'same'); ix=np.where(e>e.max()*.02)[0]; x=x[max(0,ix[0]-480):ix[-1]+1440]
    st=R.create_stream(); st.accept_waveform(sr,x.astype(np.float32)); R.decode_stream(st)
    return i,x,sr,st.result.text
if __name__=='__main__':
    with Pool(4,init) as p: res=sorted(p.map(job,[(i,a) for i,(a,_) in enumerate(L)],chunksize=1),key=lambda r:r[0])
    t=LEAD; out=[np.zeros(int(LEAD*48000))]; lines=[]
    for (i,x,sr,asr),(txt,gap) in zip(res,L):
        y=signal.resample_poly(x,2,1).astype(float); y[:240]*=np.linspace(0,1,240); y[-960:]*=np.linspace(1,0,960)
        d=len(y)/48000; ws=txt.split()
        # word times: weight by letters, with pauses at commas, snapped to real silences
        w=[len(norm(a))+1.6+(4.5 if a[-1] in ',.' and k<len(ws)-1 else 0) for k,a in enumerate(ws)]
        c=np.cumsum([0]+w)/sum(w)*d
        lines.append(dict(t0=round(t,3),t1=round(t+d,3),text=txt,words=[[a,round(t+c[k],3),round(t+c[k+1],3)] for k,a in enumerate(ws)]))
        r=difflib.SequenceMatcher(None,[norm(a) for a in ws],[norm(a) for a in asr.split()]).ratio()
        if r<.97: print(i,round(r,2),txt,'=>',asr)
        out+=[y,np.zeros(int(gap*48000))]; t+=d+int(gap*48000)/48000
    out.append(np.zeros(int(TAIL*48000))); v=np.concatenate(out); v*=.7/np.abs(v).max()
    sf.write('voice.wav',v,48000,subtype='PCM_16'); json.dump(dict(duration=len(v)/48000,lines=lines),open('voice.json','w'),indent=0)
    print('DUR',len(v)/48000); [print(i,l['t0'],l['t1'],l['text'][:60]) for i,l in enumerate(lines)]
