import sherpa_onnx as so,soundfile as sf,numpy as np,sys,glob
from scipy.signal import resample_poly
d='../asrm/sherpa-onnx-whisper-turbo/turbo-'
r=so.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='ms',num_threads=2)
E=so.SpeakerEmbeddingExtractor(so.SpeakerEmbeddingExtractorConfig(model='spk.onnx',num_threads=2))
def emb(x):
    s=E.create_stream(); s.accept_waveform(16000,x); s.input_finished(); v=np.array(E.compute(s)); return v/np.linalg.norm(v)
def rd(f):
    x,sr=sf.read(f,dtype='float32'); return resample_poly(x,16000,sr).astype('f4') if sr!=16000 else x
R=rd('../bmv/r16.wav'); c=[(30.3,43),(56,66),(88,101),(108,118),(123,135)]; ref=[emb(R[int(a*16000):int(b*16000)]) for a,b in c]; m=np.mean(ref,0); m/=np.linalg.norm(m)
print('real-vs-real',[round(float(e@m),2) for e in ref], 'short real 3s',round(float(emb(R[int(49.8*16000):int(52.9*16000)])@m),2))
for f in sorted(sys.argv[1:]):
    x=rd(f); s=r.create_stream(); s.accept_waveform(16000,np.pad(x,8000)); r.decode_stream(s); print(f,round(len(x)/16000,1),'sim',round(float(emb(x)@m),2),s.result.text)
