"""Sleeper lying on the side, sculpted as distance fields -> body.bin + body.json. 1 unit = 10 cm. Head at -x, face to -z, back to +z, mattress rests near y=.95"""
import json,sys,numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,minimum_filter
SIT=len(sys.argv)>1 # python3 body.py sit -> sit.bin: same person sitting up, legs out in front (-z), arms as separate parts, stretched overhead
st=.075; lo=np.array([-9.2,-.9,-4.9]); hi=np.array([10.2,5.2,2.3])
if SIT: lo=np.array([-10.6,-1.8,-10.2]); hi=np.array([3.0,5.7,2.3])
ax=[np.arange(a,b,st,dtype=np.float32) for a,b in zip(lo,hi)]; X,Y,Z=np.meshgrid(*ax,indexing='ij'); P=np.stack([X,Y,Z],-1)
A=lambda *a:np.array(a,np.float32)
def cone(a,b,ra,rb): a,b=A(*a),A(*b); d=b-a; h=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
def ell(c,r,rz=0,ry=0):
    q=P-A(*c)
    if rz: s,k=np.sin(rz),np.cos(rz); q=np.stack([q[...,0]*k+q[...,1]*s,-q[...,0]*s+q[...,1]*k,q[...,2]],-1)
    if ry: s,k=np.sin(ry),np.cos(ry); q=np.stack([q[...,0]*k-q[...,2]*s,q[...,1],q[...,0]*s+q[...,2]*k],-1)
    r=A(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def sm(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def su(k,*d):
    r=d[0]
    for e in d[1:]: r=sm(r,e,k)
    return r
cut=lambda a,b,k:-sm(-a,b,k) # a minus b
# ---- body parts ----
hx,hy=-7.05,2.2
head=su(.35,ell((hx-.18,hy,.02),(1.2,.86,1.06)),ell((hx+.42,hy,-.32),(.92,.66,.70)),ell((hx+.98,hy,-.60),(.34,.36,.30)))
head=sm(head,cone((hx+.02,hy,-.98),(hx+.42,hy,-1.20),.10,.17),.14); head=sm(head,ell((hx+.42,hy,-1.10),(.12,.24,.14)),.10)
for s in(-1,1): head=cut(head,ell((hx+.02,hy+s*.36,-1.12),(.17,.24,.17)),.16); head=sm(head,ell((hx+.03,hy+s*.36,-.86),(.14,.19,.15)),.07)
head=sm(head,ell((hx+.74,hy,-1.0),(.075,.27,.10)),.06); head=sm(head,ell((hx+.88,hy,-.97),(.085,.22,.10)),.06)
for s in(-1,1): head=sm(head,ell((hx+.18,hy+s*.88,.16),(.33,.11,.20),ry=.25),.06)
neck=cone((-6.2,2.12,.12),(-4.9,2.05,.22),.56,.66)
torso=su(.75,ell((-3.5,2.02,.05),(2.0,1.62,1.12)),ell((-1.35,1.92,.05),(1.9,1.28,.98)),ell((.55,1.92,.12),(1.55,1.74,1.12)))
torso=su(.5,torso,ell((-4.55,3.35,.05),(.72,.72,.68)),ell((-4.45,.72,-.08),(.75,.70,.72)),ell((1.0,2.65,.62),(1.0,.85,.72)),ell((1.0,1.18,.62),(1.0,.85,.72))); torso=sm(torso,ell((-3.9,2.9,.72),(.95,.62,.42)),.4); torso=sm(torso,ell((-3.9,1.15,.72),(.95,.62,.42)),.4)
uarm=cone((-4.45,3.45,-.1),(-2.35,2.95,-1.35),.60,.42); ufore=cone((-2.35,2.95,-1.35),(-3.75,1.65,-2.95),.41,.27)
def hand(c,d,up):
    c,d,up=A(*c),A(*d),A(*up); d/=np.linalg.norm(d); s=np.cross(d,up); s/=np.linalg.norm(s); r=cone(c-d*.1,c+d*.42,.27,.27); r=sm(r,cone(c+s*.16,c+s*.26+d*.42,.2,.22),.1); r=sm(r,cone(c-s*.16,c-s*.26+d*.42,.2,.22),.1)
    for i in range(4): o=s*(-.42+.28*i); r=sm(r,su(.04,cone(c+o+d*.45,c+o*1.05+d*.85-up*.03,.15,.145),cone(c+o*1.05+d*.85-up*.03,c+o*1.05+d*(1.34-.09*abs(i-1.4))-up*.15,.145,.125)),.03)
    return sm(r,cone(c+s*.25+d*.05,c+s*.66+d*.55-up*.08,.16,.135),.1)
uh=hand((-3.95,1.42,-3.12),(-.75,-.12,-.55),(0,1,0)); larm=cone((-4.45,.85,-.3),(-4.75,1.05,-2.5),.56,.40); lfore=cone((-4.75,1.05,-2.5),(-6.4,1.35,-2.75),.39,.27); lh=hand((-6.65,1.38,-2.72),(-.95,.05,.25),(0,1,0))
uthigh=cone((.85,2.72,.0),(3.75,2.35,-2.35),.96,.62); ushin=su(.3,cone((3.75,2.35,-2.35),(7.45,1.62,-1.15),.55,.30),ell((5.0,2.1,-1.72),(1.35,.55,.58),rz=-.19)); lthigh=cone((.85,1.08,.0),(4.35,.98,-1.05),.95,.60); lshin=su(.3,cone((4.35,.98,-1.05),(8.25,.98,-.05),.54,.30),ell((5.7,1.0,-.5),(1.35,.55,.58)))
foot=lambda x,y,z:su(.22,ell((x+.1,y,z+.12),(.38,.32,.40)),cone((x+.18,y,z-.1),(x+.55,y-.02,z-1.15),.30,.24),ell((x+.6,y-.02,z-1.35),(.2,.30,.38)))
feet=np.minimum(foot(7.55,1.55,-1.05),foot(8.35,1.0,.05))
if SIT:
    uthigh=cone((.75,2.70,.0),(.95,2.95,-3.9),.98,.62); lthigh=cone((.75,1.14,.0),(.95,.90,-3.9),.98,.62)
    up_=lambda y:su(.3,cone((.95,y,-3.9),(1.15,y,-8.2),.55,.30),ell((1.15,y,-5.3),(.56,.55,1.35))); ushin=up_(2.95); lshin=up_(.90)
    ft=lambda y:su(.22,ell((1.2,y,-8.35),(.40,.32,.38)),cone((1.0,y,-8.45),(-.15,y,-8.95),.30,.22),ell((-.35,y,-9.05),(.38,.30,.2))); feet=np.minimum(ft(2.95),ft(.90))
    armU=[hand((-3.,2.,-2.),(-1,0,0),(0,0,1))]
arms=su(.22,uarm,ufore); arms=sm(arms,uh,.16); arml=sm(su(.22,larm,lfore),lh,.16); legs=np.minimum(sm(uthigh,ushin,.25),sm(lthigh,lshin,.25)); legs=sm(legs,feet,.2)
body=su(.38,torso,neck) if SIT else su(.38,torso,neck,arms,arml); body=sm(body,legs,.45); full=sm(body,head,.22)
# ---- clothes ----
wr=lambda f,a:a*(np.sin(X*f+Y*2.3+1.3*np.sin(Z*2.1+Y))*np.sin(Y*f*.7-Z*2.7+np.sin(X*1.7)))
slv=lambda a,b,ra,rb,e:np.maximum(cone(a,b,ra,rb),((P-A(*a))@(A(*b)-A(*a)))/np.linalg.norm(A(*b)-A(*a))-e*np.linalg.norm(A(*b)-A(*a)))
sa=su(.25,uarm-.05,slv((-2.35,2.95,-1.35),(-3.75,1.65,-2.95),.47,.40,.86)); sb=su(.25,larm-.05,slv((-4.75,1.05,-2.5),(-6.4,1.35,-2.75),.45,.38,.80))
shirt=su(.45,torso,legs)-.16 if SIT else su(.3,torso,sa,sb)-.09+wr(3.1,.035); shirt=np.maximum(shirt,-(X+5.2+.25*(Z<9)*np.clip(-Z,0,1))); shirt=np.maximum(np.maximum(shirt,X-1.05),-(Z+1.45)) if SIT else np.maximum(shirt,X-1.9)
pants=su(.4,torso,legs)-(.24 if SIT else .17)+wr(2.3,.05); pants=np.maximum(pants,-(X-(.75 if SIT else .35)-.1*np.sin(Y*2))); pants=np.maximum(pants,-(Z+7.6) if SIT else np.minimum(X-6.9,9)); pass
hair=su(.25,ell((hx-.26,hy,.14),(1.27,.97,1.10)),ell((hx-.75,hy,-.55),(.55,.72,.55)))+.035*np.sin(Y*17+3*np.sin(X*4+Z*3))*np.sin(X*5+Z*9); hair=np.maximum(hair,-(ell((hx+.42,hy,-1.05),(1.12,1.05,.92)))); hair=np.maximum(hair,X-(hx+.62)); hair=np.maximum(hair,-(ell((hx+.2,hy+.95,.12),(.40,.36,.36)))); hair=np.maximum(hair,-(ell((hx+.2,hy-.95,.12),(.40,.36,.36))))
# ---- bones that are easier to sculpt: skull, pelvis, shoulder blades ----
skull=su(.2,ell((hx-.2,hy,.05),(1.05,.72,.92)),ell((hx+.4,hy,-.5),(.5,.48,.4)),ell((hx+.86,hy,-.55),(.24,.34,.32)))
for s in(-1,1): skull=cut(skull,ell((hx+.05,hy+s*.31,-.95),(.22,.22,.28)),.06)
skull=cut(skull,ell((hx+.42,hy,-.95),(.17,.12,.2)),.05); skull=cut(skull,ell((hx+.62,hy+.62,-.2),(.45,.3,.4)),.1); skull=cut(skull,ell((hx+.62,hy-.62,-.2),(.45,.3,.4)),.1)
pel=None
for s in(-1,1):
    w=np.maximum(ell((.12,1.92+s*.80,.10),(1.02,.30,.86),rz=s*.42),-(ell((.02,1.92+s*.52,-.12),(.95,.30,.80),rz=s*.42))); w=cut(w,ell((-.02,1.92+s*1.35,.12),(.80,.34,.64),rz=s*.42),.06); w=np.maximum(w,np.abs(Z-.12)-(.86-.62*np.clip((X+.35)/1.25,0,1)**1.3)); w=sm(w,ell((1.02,1.92+s*.86,-.05),(.34,.24,.34)),.22); r=cone((1.05,1.92+s*.72,.12),(1.62,1.92+s*.50,.10),.17,.19); w=sm(w,r,.18); w=sm(w,cone((1.05,1.92+s*.80,-.22),(1.28,1.92+s*.10,-.62),.15,.13),.15); w=sm(w,cone((1.62,1.92+s*.50,.08),(1.32,1.92+s*.12,-.55),.13,.11),.12); pel=w if pel is None else np.minimum(pel,w)
sac=np.maximum(ell((.75,1.92,.62),(.85,.62,.2),ry=.25),np.abs(Y-1.92)-(.52-.36*np.clip((X-.15)/1.3,0,1))); pel=sm(pel,sac,.12)
scap=None
for s in(-1,1):
    c=1.98+s*.98; b=np.maximum(ell((-3.75,c,.80),(1.0,.62,.11),rz=s*.18),np.abs(Y-c-s*.12*(X+3.75))-(.52-.46*np.clip((X+4.45)/1.6,0,1))); b=sm(b,cone((-4.3,1.98+s*.52,.92),(-4.5,1.98+s*1.5,.55),.07,.12),.08); scap=b if scap is None else np.minimum(scap,b)
def mesh(d,s=.8):
    v,f,_,_=marching_cubes(gaussian_filter(d,s),0,spacing=(st,)*3); v=v+lo; T=v[f]
    if np.sum(T[:,0]*np.cross(T[:,1],T[:,2]))<0: f=f[:,::-1]
    T=v[f]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n=np.zeros_like(v); [np.add.at(n,f[:,k],fn) for k in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; return v.astype('<f4'),n.astype('<f4'),f.astype('<u4')
out=b''; idx={}
if SIT:
    P_=(('skin',full,.7),('shirt',shirt,.6),('pants',pants,.7),('hair',hair,.45),('hand',armU[0],.6))
    for name,d,s in P_: v,n,f=mesh(d,s); idx[name]=dict(o=len(out),nv=len(v),ni=f.size); out+=v.tobytes()+n.tobytes()+f.tobytes(); print(name,len(v))
    open('sit.bin','wb').write(out); json.dump(dict(parts=idx),open('sit.json','w')); sys.exit()
for name,d,s in(('skin',full,.7),('shirt',shirt,.6),('pants',pants,.7),('hair',hair,.45),('skull',skull,.6),('pelvis',pel,.6),('scapula',scap,.6)):
    v,n,f=mesh(d,s); idx[name]=dict(o=len(out),nv=len(v),ni=f.size); out+=v.tobytes()+n.tobytes()+f.tobytes(); print(name,len(v),len(f))
open('body.bin','wb').write(out)
# underside height (what the mattress must follow) and top height (what a blanket lies on), on an x/z grid
dress=np.minimum(np.minimum(full,shirt),np.minimum(pants,hair)); ins=dress<0; any_=ins.any(1); yy=ax[1]
und=np.where(any_,yy[ins.argmax(1)],9.); top=np.where(any_,yy[ins.shape[1]-1-ins[:,::-1].argmax(1)],-9.); k=2
json.dump(dict(parts=idx,x0=float(lo[0]),z0=float(lo[2]),d=st*k,nx=und[::k,::k].shape[0],nz=und[::k,::k].shape[1],under=np.round(und[::k,::k].ravel(),2).tolist(),top=np.round(top[::k,::k].ravel(),2).tolist()),open('body.json','w'),separators=(',',':'))
