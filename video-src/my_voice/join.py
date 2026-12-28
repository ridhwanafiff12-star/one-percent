import sys,numpy as np,soundfile as sf
SR=24000; out=[]
def trim(x):
    h=240; e=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)]); k=np.where(e>.012*e.max()/.2)[0]; a=max(0,k[0]*h-700); b=min(len(x),k[-1]*h+2200); y=x[a:b].copy(); n=240; y[:n]*=np.linspace(0,1,n); y[-1200:]*=np.linspace(1,0,1200); return y
for f,g in zip(sys.argv[2:],(.18,.55,.6,.3)):
    x=trim(sf.read(f)[0]); x*=.09/np.sqrt(np.mean(x[abs(x)>.01]**2)); out+=[x,np.zeros(int(g*SR))]
sf.write(sys.argv[1],np.concatenate(out),SR)
