"Cut arms free from the character drawings. Edges follow the ink lines (watershed); what was hidden is painted back in."
import numpy as np,cv2,json
from PIL import Image
from scipy import ndimage as N
K=.75
def ws(g,mk):
    # flood on darkness so the boundary settles in the middle of the ink line
    d=(255-cv2.GaussianBlur(g,(0,0),1.6)); return cv2.watershed(cv2.merge([d]*3),mk.astype(np.int32).copy())
def cut(im,poly,band=16):
    H,W=im.shape[:2]; m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(poly,np.int32)],1); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*band+1,)*2)
    mk=np.zeros((H,W),np.int32); mk[cv2.erode(m,k)>0]=1; mk[cv2.dilate(m,k)==0]=2
    rgb=im[...,:3].astype(np.float32); a=im[...,3:]/255.; flat=(rgb*a+255*(1-a)).astype(np.uint8); L=ws(cv2.cvtColor(flat,cv2.COLOR_RGB2GRAY),mk); return N.binary_dilation(L==1,iterations=2)&(im[...,3]>0)
def split(n,parts,keep):
    im=np.array(Image.open(f'art/{n}.webp').convert('RGBA')); body=im.copy(); hole=np.zeros(im.shape[:2],bool)
    for name,poly in parts.items():
        m=cut(im,poly); lb,k=N.label(m); sz=N.sum(m,lb,range(k+1)); m=lb==np.argmax(sz); soft=cv2.GaussianBlur(m.astype(np.float32),(0,0),.9); p=im.copy(); p[...,3]=(im[...,3]*np.clip(soft*1.6-.3,0,1)).astype(np.uint8); save(p,f'{n}_{name}'); hole|=N.binary_dilation(m,iterations=5)
    # body: the part of the hole that lies inside `keep` is repainted, the rest becomes empty
    kp=np.zeros(im.shape[:2],np.uint8); [cv2.fillPoly(kp,[np.array(q,np.int32)],1) for q in keep]; fill=hole&(kp>0)
    s=4; sm=cv2.resize(body[...,:3],None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA); al=cv2.resize(body[...,3],None,fx=1/s,fy=1/s,interpolation=cv2.INTER_AREA); hm=cv2.resize(hole.astype(np.uint8),(sm.shape[1],sm.shape[0]),interpolation=cv2.INTER_NEAREST)
    bad=N.binary_dilation((hm>0)|(al<250)|(sm.max(2)<62),iterations=2); f=cv2.inpaint(sm,bad.astype(np.uint8),7,cv2.INPAINT_TELEA); f=cv2.resize(cv2.GaussianBlur(f,(0,0),3),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
    J=im[1650:1900,900:1000,:3] if n=='explain' else im[700:900,300:380,:3]; J=J.reshape(-1,3); J=J[(J[:,2]>110)]; f=f*0+np.median(J,0).astype(np.uint8); print(n,np.median(J,0))
    r=np.random.default_rng(4); tex=cv2.GaussianBlur(r.normal(0,1,im.shape[:2]).astype(np.float32),(0,0),2.5)*16+cv2.GaussianBlur(r.normal(0,1,im.shape[:2]).astype(np.float32),(0,0),14)*60; f=np.clip(f+tex[...,None],0,255).astype(np.uint8)
    body[...,3][hole]=0; body[fill,:3]=f[fill]; body[fill,3]=255
    edge=fill&N.binary_dilation(body[...,3]==0,iterations=8); body[edge,:3]=(16,18,28); save(body,n+'_body')
def save(a,n): i=Image.fromarray(a); i.resize((round(i.width*K),round(i.height*K)),Image.LANCZOS).save(f'art/{n}.webp',quality=92,method=4)
split('explain',{'arm':[(200,695),(245,725),(330,985),(395,920),(432,950),(440,1180),(385,1400),(372,1520),(345,1650),(400,1640),(425,1700),(330,1960),(260,2080),(160,2110),(40,1990),(20,1850),(70,1700),(150,1560),(200,1430),(240,1260),(180,1170),(180,1050),(250,980)],
 'calc':[(1165,1155),(1480,1220),(1505,1290),(1490,1390),(1540,1440),(1530,1800),(1400,1900),(1330,1990),(1290,2000),(1165,1985),(1170,1760),(1005,1690),(1035,1360)]},
 [[(120,1300),(200,1150),(470,1150),(470,2150),(60,2060),(30,1800)],[(990,1140),(1500,1140),(1520,1500),(1540,2000),(1150,2050),(990,1750)]])
split('stand',{'arm':[(10,420),(195,388),(262,655),(150,700),(160,760),(262,900),(258,1010),(190,1050),(130,1030),(70,880),(70,800),(95,750),(0,620)]},[[(200,600),(270,560),(300,1060),(200,1060),(150,900)]])
for n in('hero','shock'): save(np.array(Image.open(f'art/{n}.webp').convert('RGBA')),n+'_s')
