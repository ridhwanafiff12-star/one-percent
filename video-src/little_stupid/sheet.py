import cv2,glob,sys,numpy as np
S='/tmp/claude-0/s/127974121083/scratchpad/'
def sheet(ids,out,frac=None,h=640,cols=7):
    T=[]
    for i in ids:
        for p in sorted(glob.glob(S+f'st/{i:02d}_{frac or "*"}.png')): a=cv2.imread(p); a=cv2.resize(a,(h*9//16,h),interpolation=cv2.INTER_AREA); cv2.putText(a,p.split('/')[-1][:-4],(8,24),0,.7,(255,255,255),2); T.append(a)
    while len(T)%cols: T.append(np.zeros_like(T[0]))
    cv2.imwrite(S+out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[1,88])
a=sys.argv; sheet(range(int(a[1]),int(a[2])+1),a[3],a[4] if len(a)>4 else None)
