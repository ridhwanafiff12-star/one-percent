"Closed-eye versions of the characters. Z = folder with the cut-out drawings."
import os,numpy as np
from PIL import Image,ImageDraw
Z=os.environ.get('Z','/tmp/claude-0/s/127974121083/scratchpad/zl/'); A='art/'
def closed(n,eyes):
    a=np.array(Image.open(Z+n+'.png').convert('RGBA')); k=4
    for (cx,cy,rx,ry,skin,rot) in eyes:
        b=(cx-rx-14,cy-ry-14,cx+rx+14,cy+ry+14); W,H=(b[2]-b[0])*k,(b[3]-b[1])*k; c=(W/2,H/2)
        m=Image.new('L',(W,H)); ImageDraw.Draw(m).ellipse([c[0]-rx*k,c[1]-ry*k,c[0]+rx*k,c[1]+ry*k],fill=255)
        l=Image.new('L',(W,H)); d=ImageDraw.Draw(l); d.arc([c[0]-rx*k,c[1]-ry*k*.55,c[0]+rx*k,c[1]+ry*k*.8],8,172,fill=255,width=7*k)
        for i in(-.55,0,.55): d.line([c[0]+i*rx*k,c[1]+ry*k*(.76-.3*abs(i)),c[0]+i*rx*k*1.12,c[1]+ry*k*(1.02-.25*abs(i))],fill=255,width=4*k)
        f=lambda q:np.asarray(q.rotate(rot,resample=3).resize((W//k,H//k),3))[...,None]/255.
        m,l=f(m),f(l); y=np.linspace(1.03,.95,H//k)[:,None,None]
        R=a[b[1]:b[3],b[0]:b[2],:3].astype(float); R=R*(1-m)+np.clip(np.array(skin)*y,0,255)*m; R=R*(1-l)+np.array([18,18,24])*l; a[b[1]:b[3],b[0]:b[2],:3]=R
    Image.fromarray(a).save(A+n+'_c.png')
if __name__=='__main__':
    closed('hero',[(375,284,43,31,(232,146,92),-2),(510,309,39,29,(232,142,90),-6)])
    closed('explain',[(503,508,48,44,(250,138,86),6),(745,445,76,48,(250,138,86),16)])
    closed('stand',[(384,270,36,24,(250,140,92),-2),(501,238,42,27,(250,140,92),12)])
    im=np.array(Image.open(A+'desk.png')); im[:744]=0; Image.fromarray(im).save(A+'desk.png')
    o=Image.new('RGB',(1900,620),(240,120,110)); x=0
    for n,b in(('hero_c',(180,0,720,540)),('explain_c',(200,100,1000,900)),('stand_c',(250,60,750,560))):
        q=Image.open(A+n+'.png').crop(b).resize((620,620)); o.paste(q,(x,0),q); x+=630
    o.save(Z+'t.png')
