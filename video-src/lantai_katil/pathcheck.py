"""How smooth is the camera? python3 pathcheck.py path.json -> on-screen speed (frame heights per second) and sudden changes"""
import json,sys,numpy as np
P=np.array(json.load(open(sys.argv[1]))); e,l,u=P[:,:3],P[:,3:6],P[:,6:9]; d=np.linalg.norm(l-e,axis=1); f=(l-e)/d[:,None]; u=u/np.linalg.norm(u,axis=1,keepdims=True)
H=2*np.tan(np.radians(P[:,9]/2))
turn=np.linalg.norm(np.diff(f,axis=0),axis=1)/H[1:]; move=np.linalg.norm(np.diff(e,axis=0),axis=1)/(d[1:]*H[1:]); roll=np.linalg.norm(np.diff(u,axis=0),axis=1)*.5
sp=np.maximum(move,np.maximum(turn,roll))*60; ac=abs(np.diff(sp))*60
k=30; print('speed: median %.2f, max %.2f screens/s'%(np.median(sp),sp.max())); 
top=sorted(((sp[i:i+k].max(),i/60) for i in range(0,len(sp),k)),reverse=True)[:9]; print('fastest',[(round(t,1),round(float(s),2)) for s,t in top])
top=sorted(((ac[i:i+k].max(),i/60) for i in range(0,len(ac),k)),reverse=True)[:9]; print('most sudden',[(round(t,1),round(float(s),1)) for s,t in top]); print('slowest half second %.3f at %.1f'%min((sp[i:i+30].mean(),i/60) for i in range(0,len(sp)-30,15)))
