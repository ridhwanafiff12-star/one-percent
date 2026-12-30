"""Blanket draped over the sleeper: relaxes a cloth sheet over the height map in body.json -> cloth.json"""
import json,numpy as np
from scipy.ndimage import gaussian_filter,maximum_filter,zoom
b=json.load(open('body.json')); top=np.array(b['top']).reshape(b['nx'],b['nz']); d=b['d']; REST=.75
xs=np.arange(-.6,10.9,d); zs=np.arange(-7.6,6.21,d); Z0,Z1=-5.5,4.1
t=np.full((len(xs),len(zs)),-9.); ix=np.round((xs-b['x0'])/d).astype(int); iz=np.round((zs-b['z0'])/d).astype(int); ok=np.ix_((ix>=0)&(ix<b['nx']),(iz>=0)&(iz<b['nz'])); t[ok]=top[np.ix_(ix[(ix>=0)&(ix<b['nx'])],iz[(iz>=0)&(iz<b['nz'])])]
t=maximum_filter(np.maximum(t,REST),3)+.10; h=t.copy()
for i in range(700):
    p=np.pad(h,1,mode='edge'); h=np.maximum(t,(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2])/4-.010)
r=np.random.default_rng(4); X,Zm=np.meshgrid(xs,zs,indexing='ij'); w=gaussian_filter(r.normal(size=h.shape),(7,2.2))*1+gaussian_filter(r.normal(size=h.shape),(2.5,6)); w/=w.std(); lift=np.clip((h-t)/.25,0,1)
h=gaussian_filter(h,1.6)+.05+.045*np.abs(w)*(.5+lift)+.05*np.maximum(0,np.sin(X*2.1+Zm*.9+np.sin(Zm*1.3)))*np.exp(-((X+.2)/.5)**2)
json.dump(dict(x0=float(xs[0]),z0=float(zs[0]),d=d,nx=len(xs),nz=len(zs),h=np.round(h.ravel(),3).tolist()),open('cloth.json','w'),separators=(',',':'))
