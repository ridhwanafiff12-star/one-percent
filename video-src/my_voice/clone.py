"Reads Malay text in the voice of a short reference recording (ZipVoice, ONNX, Malay phonemes)."
import sys,re,time,numpy as np,onnxruntime as o,soundfile as sf,phonemizer,espeakng_loader
from scipy.signal import resample_poly
from phonemizer.backend.espeak.wrapper import EspeakWrapper as W
W.set_library(espeakng_loader.get_library_path()); W.set_data_path(espeakng_loader.get_data_path())
D=__import__('os').environ.get('ZD','sherpa-onnx-zipvoice-zh-en-emilia/'); SR=24000
def sess(f,n=4):
    q=o.SessionOptions(); q.intra_op_num_threads=n; return o.InferenceSession(f,q,providers=['CPUExecutionProvider'])
NT=int(__import__('os').environ.get('NT',4)); TE=sess(D+'text_encoder.onnx',NT); FM=sess(D+'fm_decoder.onnx',NT); VO=sess(D+'vocos_24khz.onnx',NT)
TOK={}
for l in open(D+'tokens.txt'):
    a,b=l.rstrip('\n').split('\t'); TOK[a]=int(b)
SAY={'meeting':'miting','serius':'sirius','random':'rendom','scroll':'skrol','YouTube':'yutub','simple':'simpel','enjoy':'enjoi','psychological':'saikolojikal','detachment':'ditacmen','decision':'disisyen','fatigue':'fatig','oktopus':'oktopus','mental':'mental','stres':'stres'}
FIX={'korang':'kˈoraŋ','dua':'dˈuwə','tahniah':'tˈahniˌah','semua':'səmˈuwə','tak':'tˈak'}
def word(w):
    if w.lower() in FIX: return FIX[w.lower()]
    p=re.sub(r'\([a-z-]+\)','',phonemizer.phonemize(SAY.get(w,SAY.get(w.lower(),w)),language='ms',backend='espeak',with_stress=True).strip()).replace('ɾr','r').replace('ɾ','r').replace('ʔ','k')
    e=re.search(r'([aeiou])[^aeiou]+$',w.lower()); q=re.search(r'[eo]([^aeiouəɔɛɪʊ]+)$',p)   # rumit, balik, jantung: keep the spelled vowel
    if e and q and e[1] in 'iu': p=p[:q.start()]+e[1]+q[1]
    return p
def phs(t): return re.sub(r"[^\W\d_]+",lambda m:word(m[0]),t.replace('-',' ').replace('...','.'))
def ph(t): return [TOK[c] for c in phs(t) if c in TOK]
def mel(x):
    x=np.pad(x,512,mode='reflect'); w=np.hanning(1025)[:-1]; n=1+(len(x)-1024)//256; F=np.abs(np.fft.rfft(np.stack([x[i*256:i*256+1024]*w for i in range(n)]),axis=1)); f=np.linspace(0,SR/2,513); m=np.linspace(0,2595*np.log10(1+SR/2/700),102); h=700*(10**(m/2595)-1); d=np.diff(h); s=h[None]-f[:,None]; fb=np.maximum(0,np.minimum(-s[:,:-2]/d[:-1],s[:,2:]/d[1:])); return np.log(np.maximum(F@fb,1e-7)).astype('f4')
def voc(M):
    g,x,y=VO.run(None,{'mels':M.T[None].astype('f4')}); Z=(g*(x+1j*y))[0].T; w=np.hanning(1025)[:-1]; n=len(Z); out=np.zeros(n*256+1024); nn=out.copy(); fr=np.fft.irfft(Z,axis=1)*w
    for i in range(n): out[i*256:i*256+1024]+=fr[i]; nn[i*256:i*256+1024]+=w*w
    return (out/np.maximum(nn,1e-3))[512:-512]
class Voice:
    def __init__(s,wav,a,b,text):
        x,sr=sf.read(wav); x=x[int(a*sr):int(b*sr)]; x=resample_poly(x,SR,sr) if sr!=SR else x; s.rms=np.sqrt(np.mean(x**2)); x=x*.1/s.rms; s.f=mel(x)*.1; s.t=np.array([ph(text)],'i8')
    def say(s,text,seed=0,steps=16,speed=1.0,g=1.0):
        T=np.array([ph(text)],'i8'); c=TE.run(None,{'tokens':T,'prompt_tokens':s.t,'prompt_features_len':np.array(len(s.f),'i8'),'speed':np.array(speed,'f4')})[0]; N=c.shape[1]; x=np.random.default_rng(seed).standard_normal((1,N,100)).astype('f4'); P=np.zeros((1,N,100),'f4'); P[0,:len(s.f)]=s.f; ts=np.linspace(0,1,steps+1); ts=.5*ts/(1-.5*ts)
        for i in range(steps): x=x+FM.run(None,{'t':np.array(ts[i],'f4'),'x':x,'text_condition':c,'speech_condition':P,'guidance_scale':np.array(g,'f4')})[0]*np.float32(ts[i+1]-ts[i])
        return voc(x[0,len(s.f):]/.1)
