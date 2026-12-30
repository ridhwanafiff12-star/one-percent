"""Porcelain right hand holding a phone (2.3 x 4.9 x .24, centred at 0, screen +z), sculpted as a distance field -> hand.bin (float32 pos+normal, uint32 index)"""
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
st=.055; lo=np.array([-2.0,-4.3,-1.75]); hi=np.array([2.5,2.2,1.05]); ax=[np.arange(a,b,st,dtype=np.float32) for a,b in zip(lo,hi)]
P=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
def cap(a,b,ra,rb):
    a,b=np.array(a,np.float32),np.array(b,np.float32); ab=b-a; h=np.clip(((P-a)@ab)/(ab@ab),0,1); return np.linalg.norm(P-a-h[...,None]*ab,axis=-1)-(ra+(rb-ra)*h)
def sm(d,e,k): h=np.clip(.5+.5*(e-d)/k,0,1); return e*(1-h)+d*h-k*h*(1-h)
def chain(p,r,k=.05):
    d=None
    for i in range(len(p)-1): c=cap(p[i],p[i+1],r[i],r[i+1]); d=c if d is None else sm(d,c,k)
    return d
# palm behind the phone
palm=sm(sm(cap((.55,-2.5,-.78),(.15,-.7,-.72),.62,.50),cap((.95,-2.3,-.72),(.75,-.9,-.68),.52,.45),.3),cap((-.1,-2.2,-.75),(-.35,-.8,-.7),.45,.42),.3)
d=palm
# four fingers: go left behind the phone, wrap round the left edge, tips rest on the front
for i,(y,r,l) in enumerate([(.42,.205,1.0),(-.16,.215,1.04),(-.74,.205,1.0),(-1.28,.18,.93)]):
    f=chain([(-.05,y-.25,-.66),(-.95,y+.02,-.55),(-1.40*l-.02,y+.10,-.22),(-1.34*l,y+.13,.16),(-1.06*l,y+.12,.30)],[r*1.18,r*1.1,r,r*.93,r*.82]); d=sm(d,f,.10 if i else .14)
# thumb: up the right edge and over the front
d=sm(d,chain([(.95,-2.1,-.6),(1.42,-1.25,-.28),(1.45,-.45,.13),(1.12,.12,.33)],[.44,.31,.255,.205],.12),.22)
# wrist
d=sm(d,cap((.55,-2.7,-.8),(1.05,-4.6,-.95),.60,.56),.35)
v,f,n,_=marching_cubes(gaussian_filter(d,.7),0,spacing=(st,)*3,gradient_direction='ascent'); v=v+lo
T=v[f]; vol=np.sum(T[:,0]*np.cross(T[:,1],T[:,2]))/6
if vol<0: f=f[:,::-1]
T=v[f]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n=np.zeros_like(v); [np.add.at(n,f[:,k],fn) for k in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
g=np.hstack([v,n]).astype('<f4'); open('hand.bin','wb').write(np.array([len(v),f.size],'<u4').tobytes()+g.tobytes()+f.astype('<u4').tobytes()); print(len(v),len(f))
