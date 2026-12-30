"""Real QR codes for the film -> qr.json. The hero code (version 2, level H) says KORANG MEMANG TERER; 'hole' is damage it survives. python3 qr.py"""
import segno,json,cv2,numpy as np,zxingcpp
MSG='KORANG MEMANG TERER'
mk=lambda m,v,e,k=None:np.array([[int(c) for c in r] for r in segno.make(m,version=v,error=e,boost_error=False,mask=k,micro=False).matrix])
def img(M,s=16,q=4): return cv2.resize(np.pad((255*(1-M)).astype(np.uint8),q,constant_values=255),None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST)
def dec(M):
    i=img(M); return cv2.QRCodeDetector().detectAndDecode(i)[0],[r.text for r in zxingcpp.read_barcodes(i)]
H=mk(MSG,2,'h',7); n=25
# codeword order (zigzag) for version 2: first 16 are data, next 28 are error correction
fn=np.zeros((n,n),bool); fn[:9,:9]=fn[:9,-8:]=fn[-8:,:9]=True; fn[6,:]=fn[:,6]=True; fn[16:21,16:21]=True
cw=-np.ones((n,n),int); k=0; c=n-1; up=True
while c>0:
    if c==6: c-=1
    for r in (range(n-1,-1,-1) if up else range(n)):
        for x in (c,c-1):
            if not fn[r,x]: cw[r,x]=k//8 if k<352 else -1; k+=1
    c-=2; up=not up
if __name__=='__main__':
    # ragged tear on the right-hand side, clear of the three big corner squares
    rng=np.random.default_rng(4); best=None
    for rad in np.arange(2.2,6,.2):
        ok=1; ho=np.zeros((n,n),bool)
        for r in range(n):
            for c in range(n):
                d=np.hypot((r-12.2)/1.0,(c-22.6)/1.15)+.55*np.sin(r*2.1+c*1.3); ho[r,c]=d<rad and not fn[r,c]
        D=H.copy(); D[ho]=0; a,b=dec(D); bad=len(set(cw[ho])-{-1}); print(round(rad,1),ho.sum(),'boxes gone,',bad,'of 44 codewords hit',repr(a),b)
        if a==MSG and b==[MSG] and bad<=11: best=(rad,ho.copy(),bad)
    print('chosen',best[0],best[1].sum(),best[2]); print('\n'.join(''.join('X' if best[1][r,c] else '#' if H[r,c] else '.' for c in range(n)) for r in range(n)))
    f=lambda M:[''.join(map(str,r)) for r in M.astype(int)]
    json.dump(dict(msg=MSG,H=f(H),hole=f(best[1]),ec=f(cw>=16),v1=f(mk('TEH AIS',1,'l')),v7=f(mk('Lagi banyak maklumat, lagi banyak kotak dia. '*3,7,'l')),v14=f(mk('Lagi banyak maklumat, lagi banyak kotak dia. '*9,14,'l')),v40=f(mk(('31415926535897932384626433832795'*300)[:7000],40,'l'))),open('qr.json','w'))
