"""Blanket grid and wrinkle noise -> cloth.json (scene code drapes it over the sleeper every frame)"""
import json,numpy as np
from scipy.ndimage import gaussian_filter,maximum_filter,zoom
b=json.load(open('body.json')); top=np.array(b['top']).reshape(b['nx'],b['nz']); d=b['d']; REST=.75
xs=np.arange(-.6,10.9,d); zs=np.arange(-7.6,6.21,d); Z0,Z1=-5.5,4.1
r=np.random.default_rng(4); X,Zm=np.meshgrid(xs,zs,indexing='ij'); w=gaussian_filter(r.normal(size=(len(xs),len(zs))),(7,2.2))*1+gaussian_filter(r.normal(size=(len(xs),len(zs))),(2.5,6)); w/=w.std(); 
json.dump(dict(x0=float(xs[0]),z0=float(zs[0]),d=d,nx=len(xs),nz=len(zs),w=np.round(w.ravel(),2).tolist()),open('cloth.json','w'),separators=(',',':'))
