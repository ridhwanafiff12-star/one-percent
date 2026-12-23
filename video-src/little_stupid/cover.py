"vertical cover 1080x1920: python3 cover.py render | text"
import sys,os
if sys.argv[1]=='render':
    sys.argv=['x','none']; from render import *
    w,u,a,b,tb=build(16); u(1.30); w.look((0,-64.2,1.55),(-1.0,60,36),56); r=w.s.render; r.resolution_x,r.resolution_y=1080,1920; w.s.cycles.samples=20; r.threads_mode='FIXED'; r.threads=2; r.filepath=S+'cover_bg.png'; bpy.ops.render.render(write_still=True)
else:
    from post import *
    x=cv2.imread(S+'cover_bg.png').astype(np.float32); x*=VIG; x=255*np.clip(x/255,0,1)**.94; m=x.mean(2,keepdims=True); x=m+(x-m)*1.18
    over(x,textlayer([[('WHY SMART',0)],[('PEOPLE WATCH',0)]],104,330,1.06,16)); over(x,textlayer([[('STUPID',1)],[('VIDEOS',1)]],176,630,1.0,20))
    cv2.imwrite(H+'/../../videos/little_stupid_cover.jpg',np.clip(x,0,255).astype(np.uint8),[1,93])
