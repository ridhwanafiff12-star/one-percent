"""in-between frames, grade, captions, end card, encode.
python3 post.py enc <k> <n>   encode part k of n   |  python3 post.py mux n  |  python3 post.py still <frame,...>"""
import cv2,json,os,re,subprocess,sys,numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1); S='/tmp/claude-0/s/127974121083/scratchpad/'; H=os.path.dirname(os.path.abspath(__file__)); FPS=24; W,HT=1080,1920
V=json.load(open(os.environ.get('LS_VOICE') or H+'/voice.json')); L=V['lines']; TOTAL=int(V['duration']*FPS); ST=json.load(open(S+'starts.json')); F=S+'fr/'
KEY=set('''eight complicated serious important home bed two hours random fall swimming pool congratulations strangest brain interesting not lazy exhausted information emotions problems decisions battery mental fatigue real decision think last another simple predictable cat cucumber evening more every second recovery detachment disconnect exactly universe thirty questionable catch endlessly scrolling same ten minutes three disappear keep watching habit even forgotten productive intelligent successful permission exist achieving human being machine worth day sometimes stupid'''.split())
SKIP={(7,'interesting'),(24,'evening'),(1,'serious'),(22,'something')}
if os.environ.get('LS_BM'):
    KEY=set('''lapan rumit serius penting baring katil dua jatuh kolam renang tahniah pelik otak manusia menariknya malas penat maklumat emosi masalah keputusan bateri mental wujud decision fatigue keletihan beban susah baik fikir terakhir simple dijangka kucing timun best menarik produktif pulih kerja berehat psychological detachment hiburan alam semesta tiga puluh berehat scroll youtube sepuluh hilang bertukar tabiat lupa bijak berjaya izinkan ingat mesin nilai sehari kadangkadang bengong sekejap'''.split()); SKIP={(6,'manusia'),(19,'fikir'),(17,'keputusan'),(23,'fikir'),(20,'keputusan'),(31,'keputusan'),(3,'baring'),(39,'berjaya'),(7,'dua')}
FB='/usr/share/fonts/opentype/inter/Inter-Black.otf'; FONT=lambda s:ImageFont.truetype(FB,s)
def chunks():
    out=[]
    for i,l in enumerate(L):
        w=l['words']; cur=[]; g=[]
        for k,(x,a,b) in enumerate(w):
            cur.append((x,a,b)); n=sum(len(q[0])+1 for q in cur); rest=len(w)-k-1; nx=len(w[k+1][0]) if rest else 0
            if re.search(r'[,.?!;:]$',x) or len(cur)>=4 or n+nx>19 and len(cur)>=2 or n+nx>24:
                g.append(cur); cur=[]
        if cur: g.append(cur)
        # no orphan single short words
        j=1
        while j<len(g):
            if len(g[j])==1 and len(g[j][0][0])<9 and len(g[j-1])<=3 and not re.search(r'[,.?!]$',g[j-1][-1][0]): g[j-1]+=g.pop(j)
            else: j+=1
        for q in g: out.append([i,q])
    C=[]
    for k,(i,q) in enumerate(out):
        a=q[0][1]; e=q[-1][2]; nx=out[k+1][1][0][1] if k+1<len(out) else 1e9; C.append((a-.04,min(nx-.04,e+.45),[(x.rstrip(',;:').replace('...','…' if x.endswith('...') else ''),re.sub(r"[^\w']",'',x).lower() in KEY and (i,re.sub(r'\W','',x).lower()) not in SKIP) for x,_,_ in q]))
    return C
CH=chunks()
YC={9:225,10:900}  # shots where the usual caption height would hide the subject
def textlayer(lines,size,yc,lh=1.10,blur=10):
    "lines=[[(word,yellow)]] -> premultiplied rgb, alpha (full frame rows only)"
    f=FONT(size); sp=size*.25; im=Image.new('L',(W,HT),0); col=Image.new('RGB',(W,HT),(255,255,255)); d=ImageDraw.Draw(im); dc=ImageDraw.Draw(col); y=yc-size*lh*len(lines)/2; box=[]
    for ln in lines:
        ws=[f.getlength(w) for w,_ in ln]; x=(W-sum(ws)-sp*(len(ln)-1))/2; assert x>=70,(ln,x)
        for (w,k),q in zip(ln,ws):
            if k: dc.rectangle((x-4,y,x+q+4,y+size*lh),fill=(255,206,38))
            d.text((x,y),w,font=f,fill=255); x+=q+sp
        y+=size*lh
    y0,y1=int(yc-size*lh*len(lines)/2-40),int(y+50); a=np.asarray(im,np.float32)[y0:y1]/255; k=np.ones((9,9),np.uint8); o=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),(0,0),1.4); sh=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))),(0,0),blur)
    da=np.maximum(o*.72,np.clip(sh*.62,0,1)); al=a+(1-a)*da; rgb=np.asarray(col,np.float32)[y0:y1][:,:,::-1]*a[...,None]+np.array([10,14,20],np.float32)*((1-a)*da)[...,None]; return y0,y1,rgb,al[...,None]
@lru_cache(8)
def cap(j):
    ws=[(w.upper(),k) for w,k in CH[j][2]]; size=80; f=FONT(size); wd=lambda q:sum(f.getlength(w) for w,_ in q)+size*.25*(len(q)-1)
    if wd(ws)<=880: ls=[ws]
    else: b=min(range(1,len(ws)),key=lambda i:max(wd(ws[:i]),wd(ws[i:]))) if len(ws)>1 else 0; ls=[ws[:b],ws[b:]] if b else [ws]
    m=max(wd(q) for q in ls); size=int(size*min(1,900/m)); i=int(np.searchsorted(ST,(CH[j][0]+.1)*FPS,'right')); return textlayer(ls,size,YC.get(i,1400))  # i = shot number, from 1
@lru_cache(1)
def endcard(): return textlayer([[('BILA KALI',0)],[('TERAKHIR',0)],[('KORANG TAK BUAT',1)],[('APA-APA?',1)]],88,520,1.12,16) if os.environ.get('LS_BM') else textlayer([[('WHEN DID YOU',0)],[('LAST DO',0)],[('ABSOLUTELY',1)],[('NOTHING?',1)]],104,520,1.08,16)
def shotof(f): i=int(np.searchsorted(ST,f,'right'))-1; return ST[i],ST[i+1]
@lru_cache(6)
def raw(f): x=cv2.imread(F+f'{f:05d}.png'); assert x is not None,f; return x
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); GX,GY=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(HT,dtype=np.float32))
def frame(f):
    if os.path.exists(F+f'{f:05d}.png'): return raw(f).astype(np.float32)
    a,b=shotof(f); p,q=f-1,f+1
    while not os.path.exists(F+f'{p:05d}.png') and p>=a: p-=1
    while not os.path.exists(F+f'{q:05d}.png') and q<b: q+=1
    assert a<=p and q<b and q-p==2,f'frame {f}: neighbours {p},{q} not rendered yet'
    A,B=raw(p),raw(q); t=(f-p)/(q-p); g=lambda x:cv2.cvtColor(cv2.resize(x,(W//2,HT//2),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); ga,gb=g(A),g(B); up=lambda u:cv2.resize(u,(W,HT),interpolation=cv2.INTER_LINEAR)*2
    u,v=up(DIS.calc(ga,gb,None)),up(DIS.calc(gb,ga,None)); x=cv2.remap(A,GX+v[...,0]*t,GY+v[...,1]*t,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); y=cv2.remap(B,GX+u[...,0]*(1-t),GY+u[...,1]*(1-t),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); return x*(1-t)+y*t
YY,XX=np.mgrid[0:HT,0:W].astype(np.float32); VIG=(1-.24*np.clip((np.hypot((XX-W/2)/(W*.78),(YY-HT*.46)/(HT*.66))-.42),0,1)**1.6)[...,None]; NR=np.random.default_rng(3); GR=[cv2.GaussianBlur(NR.standard_normal((HT,W)).astype(np.float32),(0,0),.75)*2.0 for _ in range(7)]
def over(im,lay,al=1.0,dy=0):
    y0,y1,rgb,a=lay; im[y0+dy:y1+dy]=im[y0+dy:y1+dy]*(1-a*al)+rgb*al
def finish(f):
    x=frame(f); t=f/FPS; s=cv2.resize(x,(W//6,HT//6),interpolation=cv2.INTER_AREA); hi=np.clip(s-150,0,None)*1.1; b=cv2.GaussianBlur(hi,(0,0),9)*.6+cv2.GaussianBlur(hi,(0,0),26)*.7; b=cv2.resize(b,(W,HT),interpolation=cv2.INTER_LINEAR); x=255-(255-x)*(255-b*.20)/255
    x=x*VIG; lum=x.mean(2,keepdims=True)/255; x=x*np.array([1.0,1.0,1.015],np.float32)+GR[f%7][...,None]*(1.9*(1-.55*lum)); 
    fi=min(1,(f+1)/7) if t<.4 else 1; fo=np.clip((TOTAL-1-f)/9,0,1); x=x*min(fi,fo)
    for j,(a,e,_) in enumerate(CH):
        if a<=t<e: al=min(1,(t-a+.5/FPS)/.11); over(x,cap(j),al,int(round(10*(1-al)))); break
    if t>=L[46]['t1']+.30: al=min(1,(t-L[46]['t1']-.30)/.45)*fo; over(x,endcard(),float(al),int(round(14*(1-min(1,al)))))
    return np.clip(x+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':
        for f in map(int,sys.argv[2].split(',')): cv2.imwrite(S+f'o_{f:05d}.png',finish(f))
    if m=='caps':
        for a,e,w in CH: print(round(a,2),round(e-a,2),' '.join(('*' if k else '')+x for x,k in w))
    if m=='enc':
        k,n=int(sys.argv[2]),int(sys.argv[3]); a,b=TOTAL*k//n,TOTAL*(k+1)//n; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{HT}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-maxrate','16M','-bufsize','24M','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',S+f'part{k}.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(finish(f).tobytes())
        p.stdin.close(); sys.exit(p.wait())
    if m=='mux':
        n=int(sys.argv[2]); open(S+'parts.txt','w').write(''.join(f"file 'part{k}.mp4'\n" for k in range(n))); o=os.path.normpath(H+'/../../videos/little_stupid.mp4')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',S+'parts.txt','-i',S+'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-t',str(TOTAL/FPS),'-movflags','+faststart',o],check=True); print(o,os.path.getsize(o)/1e6)
