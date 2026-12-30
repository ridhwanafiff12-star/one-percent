"""Can the damaged code be scanned straight from the picture? python3 scancheck.py a.jpg b.jpg ... (full size, small, blurred, tilted, dim)"""
import sys,cv2,numpy as np,zxingcpp
W='KORANG MEMANG TERER'; tot={}
for f in sys.argv[1:]:
    I=cv2.imread(f); h,w=I.shape[:2]; P=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32([[90,60],[w-10,0],[w-120,h-40],[20,h]]))
    V=dict(full=I,half=cv2.resize(I,None,fx=.5,fy=.5,interpolation=3),phone_size=cv2.resize(I,None,fx=.33,fy=.33,interpolation=3),blurred=cv2.GaussianBlur(I,(0,0),4),tilted=cv2.warpPerspective(I,P,(w,h)),dim=(I*.45).astype('uint8'),upside=cv2.rotate(I,cv2.ROTATE_180))
    for k,x in V.items():
        a=[r.text for r in zxingcpp.read_barcodes(x)]==[W]; b=cv2.QRCodeDetector().detectAndDecode(x)[0]==W; t=tot.setdefault(k,[0,0,0]); t[0]+=a; t[1]+=b; t[2]+=1
print({k:f'reader A {a}/{n}, reader B {b}/{n}' for k,(a,b,n) in tot.items()})
