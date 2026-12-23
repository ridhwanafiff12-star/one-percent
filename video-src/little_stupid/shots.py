from lib import *
import json
V=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/voice.json')); L0=[l['t0'] for l in V['lines']]; END=V['duration']
SH=[] # (start, fn, step)
def shot(a,step=2):
    def d(f): SH.append((a,f,step)); return f
    return d
class Man:
    "the office worker: pose meshes + the red tie"
    def __init__(m,w,pose=None,x=0,y=0,yaw=0,z=None,wind=(-1,-.25),amt=.75,res=.013,walk=False,brief=False,v=1.38,bw=(0,0),tie=True):
        m.w=w; m.yaw=yaw; m.x,m.y=x,y; m.z=z; a=rad(yaw); c,s=math.cos(-a),math.sin(-a); m.lw=(wind[0]*c-wind[1]*s,wind[0]*s+wind[1]*c); m.amt=amt; m.walk=walk; m.v=v; bl=(bw[0]*c-bw[1]*s,bw[0]*s+bw[1]*c)
        m.ms=[personmesh(walkpose(i/16,brief=brief),res,bl) for i in range(16)] if walk else [personmesh(pose or STAND,res,bl)]
        for q in m.ms: w.dress(q)
        m.o=w.add('man',m.ms[0]); m.t=w.tie() if tie else None; m.b=briefcase(w) if brief else None; m.at(0)
    def at(m,t,x=None,y=None,z=None,rot=None):
        if m.walk: a=rad(m.yaw); x=m.x-math.sin(a)*m.v*t; y=m.y+math.cos(a)*m.v*t; ph=(t*m.v/1.45)%1; m.o.data=m.ms[int(ph*16)%16]
        else: x=m.x if x is None else x; y=m.y if y is None else y
        z=z if z is not None else (m.z if m.z is not None else m.w.h(x,y)-.02); m.o.location=(x,y,z); m.o.rotation_euler=rot or (0,0,rad(m.yaw)); m.p=Vector((x,y,z))
        if m.t:
            d=m.o.data; v,f=tiegeo(d['neck'],d['fw'],d['up'],m.lw,t,m.amt); setverts(m.t,v,f); m.t.location=m.o.location; m.t.rotation_euler=m.o.rotation_euler
        if m.b: a=rad(m.yaw); q=.24; s=math.sin(2*math.pi*(t*m.v/1.45))*-.05; m.b.location=(x+math.cos(a)*q-math.sin(a)*s,y+math.sin(a)*q+math.cos(a)*s,z+.41); m.b.rotation_euler=(0,0,a+rad(90))
def cam(w,a,b,D,e=.35,cl=.4):
    "a,b=(pos,target,fov); near-constant drift with soft ends"
    def f(t,**k):
        u=t/D; u=lerp(u,float(ss(0,1,u)),e); p,q=(lerp(np.array(a[i],float),np.array(b[i],float),u) for i in(0,1)); g=(w.h(p[0],p[1])+cl)-p[2]; p[2]+=max(0,g); w.look(p,q,lerp(a[2],b[2],u),**k)
    return f
def ridge(yc,H,s1=.42,s2=.62,wob=5):
    def c(x,y,z): q=y-yc-wob*np.sin(x/38)-wob*.4*np.sin(x/13+1); return np.maximum(z,H+1.6*np.sin(x/45+.6)-np.where(q<0,-q*s2,q*s1))
    return c
def poolset(w,yr=22,cat_=False,L=600):
    def cv(x,y,z): return np.where((np.abs(x)<5.05)&(y>-.05)&(y<yr+.05),-3,z)
    h=w.dunes(amp=11,flat=[(0,yr/2,20,70,0)],carve=cv); w.terrain(h,(0,-14),0,nr=820,na=800); st=w.stone('rim',(.46,.37,.27),.6,0)
    for sz,lo in(((11.6,.8,1.5),(0,-.4,-.55)),((11.6,.8,1.5),(0,yr+.4,-.55)),((.8,yr,1.5),(-5.4,yr/2,-.55)),((.8,yr,1.5),(5.4,yr/2,-.55))): w.box(sz,lo,mat=st,bev=.05)
    tv=[]
    def b(N):
        P=N.new('ShaderNodeNewGeometry').outputs['Position']; v=N.new('ShaderNodeValue'); tv.append(v); q=N.v('ADD',P,N.v('SCALE',(.35,.2,.5),scale=v.outputs[0])); n=N.noise(q,.9,3,.55); vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=.85; nn=N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=.8; N.put(nn.inputs['Vector'],q); N.put(vo.inputs['Vector'],N.v('ADD',q,N.v('SCALE',nn.outputs[1],scale=1.5))); c=N.mix(N.m('POWER',N.sm(.17,.0,vo.outputs['Distance']),2.4),N.mix(N.sm(.3,.7,n),(.010,.25,.30),(.020,.36,.39)),(.13,.66,.66))
        p=N.new('ShaderNodeBsdfPrincipled'); N.put(p.inputs['Base Color'],c); p.inputs['Roughness'].default_value=.06; p.inputs['Specular IOR Level'].default_value=.5; N.put(p.inputs['Emission Color'],c); p.inputs['Emission Strength'].default_value=.16; bn=N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=.35; bn.inputs['Distance'].default_value=.12; N.put(bn.inputs['Height'],n); N.l.new(bn.outputs[0],p.inputs['Normal']); return p.outputs[0]
    w.box((10.2,yr+.2,.02),(0,yr/2,-.18),mat=w.mat('water',b)); w.tv=tv[0]
    # springboard: a brutal stone cantilever
    w.box((2.2,3.4,4.6),(8.2,yr*.5,2.2),mat=st,bev=.06); w.box((7.2,1.1,.28),(5.9,yr*.5,4.6),mat=st,bev=.03); return h
def splash(w,x,y,t0,s=1,seed=1):
    m=w.pbr('foam',(.80,.90,.90),.25,emit=(.7,.9,.9),es=.12); B=[Burst(w,(x,y,-.15),1500,2.6*s,7.5*s,.045,m,seed,spread=.6*s),Burst(w,(x,y,-.15),900,5.2*s,4.2*s,.035,m,seed+1,spread=.9*s),Burst(w,(x,y,-.15),260,1.2*s,9.5*s,.085,m,seed+2,spread=.3)]
    n=72; cr=w.add('crown',withm(bpy.data.meshes.new('c'),m))
    def f(t):
        u=t-t0
        for b in B: b.at(u)
        if 0<u<.95:
            R=.35+2.1*u*s; H=max(0,2.6*s*u*4*(1-u/.95)*.42); a=np.arange(n)*2*math.pi/n; k=1+.35*np.sin(a*9+1)+.2*np.sin(a*17); V=[]; 
            for j,(q,z) in enumerate(((1,0),(1.05,.45),(1.16,.8),(1.3,1))): V.append(np.stack([x+R*q*np.cos(a),y+R*q*np.sin(a),-.17+H*z*(k if j>1 else 0*a+1)],1))
            V=np.concatenate(V); F=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(3) for i in range(n)]; setverts(cr,V,np.array(F))
        else: setverts(cr,*octa(np.array([[0,0,-900.]]),[.001]))
    return f

# ================= SCENE 1 =================
@shot(0,1)
def s01(D):
    w=World('gold',az=0,seed=4,disc=4.6,disc_col=(3.2,1.75,.75),el=8.9,L=800); w.dunes(amp=9,carve=ridge(70,15)); w.terrain(w.h,(0,-30),0,span=50); m=Man(w,x=-3.6,y=70,yaw=-90,walk=True,brief=True,wind=(-1,.1),res=.016,v=1.25); w.dust((0,66,9),120,9,dens=.55,seed=1,speed=7); w.dust((0,20,-3),120,16,dens=.35,seed=2,speed=5)
    c=cam(w,((0,-30,3.4),(0,70,18.3),19),((0,-26,3.6),(0,70,18.0),16.5),D)
    def u(t):
        m.at(t); y=70+5*math.sin(m.p.x/38)+2*math.sin(m.p.x/13+1); m.at(t); m.o.location.y=y; z=w.h(m.p.x,y)-.02; d=Vector((0,y-70,z-m.p.z))
        for o in(m.o,m.t,m.b): o.location.z+=d.z
        for o in(m.t,m.b): o.location.y+=d.y
        w.tick(t); c(t)
    return w,u
@shot(L0[1]-.1)
def s02(D):
    w=World('storm',az=25,seed=6,L=170,el=34,sp=3.4); w.dunes(amp=3,flat=[(0,30,60,140,0)]); w.terrain(w.h,(0,-12),0); st=w.stone('st',(.30,.24,.175),.08,5)
    for i in range(7):
        for s in(-1,1): w.box((4.5,4.5,60),(s*15,4+i*15,28),mat=st,bev=.15)
    w.box((3.4,44,.5),(0,26,1.0),mat=st,bev=.05); w.box((2.0,42,.9),(0,26,.4),mat=st); g=w.pbr('ringm',(.10,.075,.05),.6)
    import bpy as B; B.ops.mesh.primitive_torus_add(major_radius=13,minor_radius=1.5,major_segments=128,minor_segments=24,location=(0,115,27),rotation=(rad(90),0,0)); r=B.context.object; r.data.materials.append(g)
    P=[personmesh(dict(STAND,head=a,lean=b,armL=(20,6,52),armR=(20,6,52)),.02) for a,b in((22,4),(30,8),(12,2))]; [w.dress(q) for q in P]
    for i in range(15):
        for s in(-1,1): w.add('p',P[(i*7+s)%3],(s*2.35,7+i*2.7,0),(0,0,rad(s*90)))
    m=Man(w,STAND,0,2.1,0,wind=(-1,0),amt=.35); w.dust((0,60,0),90,20,dens=.55,seed=3,speed=3); c=cam(w,((0,-7.5,3.1),(0,30,7.6),52),((0,-4.8,2.9),(0,30,7.2),52),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
def bedscene(D,mood,a,b,night=0,PH2=34,**k):
    w=World(mood,az=k.pop('az',-35),seed=8,stars=night,**k); w.dunes(amp=15,flat=[(0,0,5,38,0)]); w.terrain(w.h,(a[0][0],a[0][1]),k.get('face',0)); bed(w,(0,0,-.08),200); me=personmesh(LIE,.012); w.dress(me); o=w.add('lie',me,(0,0,.86),(rad(90),0,rad(200))); ph=w.add('ph',roundrect(.20,.105,.012,.012),(0,0,0),mat=w.pbr('pb',(.01,.01,.01),.3)); sc=w.add('sc',roundrect(.186,.092,.008,.002),(0,-.0072,.006),mat=w.mat('scm',lambda N:N.emit((.55,.78,1),4.0))); sc.parent=ph; J=joints(LIE); h=(J['hL']+J['hR'])/2+J['hdL']*.085+np.array([0,.0,-.05]); M=Matrix.Translation((0,0,.86))@Matrix.Rotation(rad(200),4,'Z')@Matrix.Rotation(rad(90),4,'X'); p=M@Vector(h); hd=M@Vector(J['hd']); ph.location=p; ph.rotation_mode='QUATERNION'; ph.rotation_quaternion=(p-hd).to_track_quat('Y','Z'); q=p.lerp(hd,.14); L=w.point(q,7,(.55,.78,1),r=.05); L2=w.point(p+Vector((0,0,.55)),PH2,(.62,.80,1),r=.35); c=cam(w,a,b,D)
    def u(t): L.data.energy=7*(1+.35*math.sin(t*9)*math.sin(t*3.7)); w.tick(t); c(t)
    return w,u
@shot(L0[3]-.15)
def s03(D): return bedscene(D,'dusk',((5.2,-9.5,2.7),(-.2,2,.75),46),((4.3,-7.6,2.3),(-.2,2,.55),46),az=-75,el=14,sp=4.2,amb=1.0,PH2=60,night=.35)
@shot(L0[4]+1.55,1)
def s04(D):
    w=World('noon',az=-120,seed=9,el=42); h=poolset(w); m=Man(w,FALL,wind=(.2,1),amt=.9,z=0); t0=D-.62; f=splash(w,0,10.5,t0,1.0); c=cam(w,((-1.5,-7.2,2.0),(1.3,11,3.1),50),((-1.1,-6.4,1.8),(.6,11,2.3),50),D)
    def u(t):
        k=t/t0; x=3.4-3.4*k; z=4.6+1.4*k*1.6-(6.4)*k*k*1.0; 
        if t<t0+.05: m.at(t,x,10.5,z,(rad(-60-150*k),rad(15*math.sin(3*k)),rad(90)))
        else: m.at(t,0,10.5,-9)
        w.tv.outputs[0].default_value=t; f(t); w.tick(t); c(t)
    return w,u
@shot(L0[5]-.12)
def s05(D):
    w=World('gold',az=-122,seed=11,el=22,disc=0,L=700); w.dunes(amp=8,flat=[(0,95,40,120,0)]); w.terrain(w.h,(0,-12),0); w.add('th',thumbmesh(),(0,95,-4),(0,0,0),62,w.stone('th',(.34,.26,.18),.06,0)); m=Man(w,STAND,0,6,0,wind=(-1,0),res=.016); w.dust((0,80,-1),160,26,dens=.7,seed=4); c=cam(w,((0,-12,1.5),(0,95,31),46),((0,-9.5,1.4),(0,95,32),45),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[6]-.12)
def s06(D):
    w=World('gold',az=-105,seed=12,el=15,L=650); w.dunes(amp=12,flat=[(0,140,50,130,0)]); w.terrain(w.h,(0,-10),0); w.add('br',brain(),(0,140,1),(0,0,rad(62)),44,w.stone('br',(.42,.32,.23),.05,0)); m=Man(w,x=1.2,y=4,yaw=2,walk=True,brief=True,wind=(-1,-.1),res=.016); w.dust((0,110,-2),220,24,dens=.6,seed=5); c=cam(w,((.4,-6.5,1.6),(0,140,33),45),((0,-5.5,4.2),(0,140,31),42),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
# ================= SCENE 2 =================
@shot(L0[7]-.12)
def s07(D):
    w=World('gold',az=-118,seed=13,el=16,L=420); w.dunes(amp=15); w.terrain(w.h,(0,-2),0); z=w.h(0,0); m=Man(w,dict(STAND,head=12,lean=2),0,0,146,res=.0075,wind=(1,.15),amt=.8); w.dust((0,26,z-4),70,15,dens=.5,seed=6,speed=5); c=cam(w,((-1.05,-1.75,z+1.72),(.10,.2,z+1.60),30),((-.55,-1.95,z+1.70),(.10,.2,z+1.60),29),D)
    def u(t): m.at(t); w.tick(t); c(t,focus=(0,0,z+1.65),fstop=1.6)
    return w,u
@shot(L0[9]-.12)
def s08(D):
    w=World('ember',az=-112,seed=14,el=10,L=480,sp=6); w.dunes(amp=10,flat=[(0,110,45,120,0)]); w.terrain(w.h,(0,-10),0); o=w.add('br',brain(),(0,110,1),(0,0,rad(118)),44,w.stone('br',(.42,.31,.22),.05,0)); w.dust((0,72,-2),170,34,dens=.9,seed=7,speed=3); c=cam(w,((0,-10,3),(0,110,31),44),((0,2,3.5),(0,110,27),42),D)
    def u(t): k=float(ss(.3,D,t)); o.location.z=1-6.5*k; o.rotation_euler=(rad(-4*k),rad(6*k),rad(118)); w.tick(t); c(t)
    return w,u
@shot(L0[10]-.15,1)
def s09(D):
    w=World('storm',az=-138,seed=15,el=32,sp=3.8,L=420); w.dunes(amp=8,flat=[(0,0,6,40,0)]); w.terrain(w.h,(0,-10),0); st=w.stone('bl',(.36,.28,.20),.5,0); tx=w.pbr('tx',(.035,.026,.02),.9); s0=L0[10]-.15; T=[L0[10]+2.35-s0,L0[11]+.62-s0,L0[12]+.55-s0,L0[13]+.55-s0]; H=1.75; B=[]
    for i,n in enumerate(('INFORMATION','EMOTIONS','PROBLEMS','DECISIONS')):
        r=w.add('r',None); b=w.box((4.2,2.4,H),(0,0,H/2),mat=st,bev=.05); b.parent=r; q=text3d(w,n,.62 if i else .55,.05,tx,(0,-1.215,.60)); q.parent=r; B.append(r)
    ps=[dict(lean=0,head=0),*[dict(lean=a,head=-6,legL=(k,8,2*k),legR=(k,8,2*k),footL=0,footR=0) for a,k in((2,10),(4,20),(5,31),(6,42))]]
    for i,p in enumerate(ps): p['armL']=p['armR']=(172-3*i,14,8+6*i) if i else (4,8,12)
    m=Man(w,ps[0],0,0,180,wind=(-1,0),amt=.6,res=.011); ms=[m.ms[0]]+[personmesh(p,.011) for p in ps[1:]]; [w.dress(q) for q in ms]; tops=[joints(p)['hL'][2]+.10 for p in ps]; G=[Burst(w,(0,0,.02),260,1.6,1.1,.018,w.pbr('gr',(.42,.28,.16),1),i,spread=.5) for i in range(4)]; w.dust((0,24,-1),80,14,dens=.5,seed=8)
    c=cam(w,((0,-7.0,1.4),(0,0,2.0),44),((1.0,-15.5,1.6),(0,0,4.7),44),D-1)
    def u(t):
        n=sum(t>=a for a in T); f=0
        if n: a=t-T[n-1]; f=float(ss(0,.12,a)); 
        m.o.data=ms[n]; m.at(t); z=tops[n] if n else 0
        for i,b in enumerate(B):
            if i<n: b.location=(0,0,z+i*(H+.03)-.03*math.exp(-(t-T[n-1])*6)*math.sin((t-T[n-1])*30)); b.rotation_euler=(0,0,rad((-3,4,-5,3)[i]))
            else: d=T[i]-t; b.location=(0,0,tops[i+1]+i*(H+.03)+max(0,min(60,.5*26*d*d+1.5*d))); b.rotation_euler=(0,0,rad((-3,4,-5,3)[i]))
        for g,a in zip(G,T): g.at(t-a)
        sh=0
        if n: a=t-T[n-1]; sh=.05*math.exp(-a*7)*math.sin(a*55)
        w.tick(t); c(min(t,D-1)); w.cam.location.z+=sh
    return w,u
@shot(L0[14]-.15)
def s10(D):
    w=World('ember',az=30,seed=16,el=7,L=420,sp=3.2); w.dunes(amp=8,flat=[(0,80,40,120,0)]); w.terrain(w.h,(0,-12),0); st=w.stone('bt',(.20,.16,.125),.06,0); k=w.pbr('inn',(.012,.010,.010),.5); W,Hh=30,56
    for sz,lo in(((W,12,4),(0,80,0)),((W,12,4),(0,80,Hh)),((4,12,Hh),(-W/2+2,80,Hh/2)),((4,12,Hh),(W/2-2,80,Hh/2)),((12,9,5),(0,80,Hh+4.5))): w.box(sz,lo,mat=st,bev=.5)
    w.box((W-7,4,Hh-3),(0,84,Hh/2),mat=k); v=[]
    def b(N): x=N.new('ShaderNodeValue'); v.append(x); return N.emit((1,.02,.004),x.outputs[0])
    w.box((W-11,3,8),(0,79.5,7.6),mat=w.mat('red',b),bev=.3)
    for i in range(1,5): w.box((W-11,2.5,8),(0,80.2,7.6+i*10),mat=w.pbr('dead',(.035,.028,.024),.7),bev=.3)
    L=w.point((0,72,8),1,(1,.10,.03),area=(19,8),rot=(rad(-90),0,0)); L.visible_camera=False; m=Man(w,dict(STAND,head=-14),0,9,0,wind=(-1,0),res=.016); w.dust((0,62,-1),150,20,dens=.6,seed=9); c=cam(w,((0,-9,1.6),(0,80,24),49),((0,-5,1.6),(0,80,25),49),D)
    def u(t): q=.25+.75*(.5+.5*math.cos(t*2*math.pi/1.25))**1.5; v[0].outputs[0].default_value=1.7*q; L.data.energy=90000*q; m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[15]-.12,1)
def s11(D):
    w=World('gold',az=-150,seed=17,el=24,L=500); w.dunes(amp=12,flat=[(0,0,4,30,0)]); w.terrain(w.h,(0,-5),0); m=Man(w,dict(STAND,head=4),-.85,0,-90,wind=(.3,1),amt=.4,res=.010); t0=1.62; G=[Burst(w,(x,0,.03),420,1.9,1.5,.020,w.pbr('gr',(.45,.30,.17),1),i,spread=.35) for i,x in enumerate((-.4,.3,.9))]; c=cam(w,((.06,-7.4,1.2),(.06,0,1.0),38),((.06,-6.9,1.05),(.06,0,.9),38),D)
    def u(t):
        k=max(0,min(1,(t-.35)/(t0-.35))); a=90*k**3.2; b=0
        if t>t0: b=3.5*math.exp(-(t-t0)*8)*abs(math.sin((t-t0)*16))
        m.at(t,z=w.h(-.85,0)-.02+.10*k**3,rot=(rad(-(a-b)*.985),0,rad(-90)))
        for g in G: g.at(t-t0)
        w.tick(t); c(t); w.cam.location.z+=.03*math.exp(-max(0,t-t0)*7)*math.sin((t-t0)*50)*(t>t0)
    return w,u
# ================= SCENE 3 =================
@shot(L0[16]-.4)
def s12(D):
    w=World('gold',az=-128,seed=18,el=15,L=750); w.dunes(amp=8,flat=[(0,60,34,90,0)]); w.terrain(w.h,(0,-14),0); st=w.stone('tt',(.44,.34,.24),.12,0); A='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
    text3d(w,'DECISION',9.6,7,st,(0,60,8.0),(0,0,rad(-3)),bev=.06); text3d(w,'FATIGUE',10.6,7,st,(0,60,-.6),(0,0,rad(3)),bev=.06); m=Man(w,x=-2.6,y=22,yaw=-14,walk=True,wind=(-1,0),res=.016); w.dust((0,50,-1),120,13,dens=.6,seed=10); c=cam(w,((-5,-26,2.0),(0,60,13.5),46),((4,-22,2.0),(0,60,12.8),45),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
def doorm(w): return withm(doormesh(),w.pbr('dfr',(.13,.075,.04),.6),w.pbr('dsl',(.34,.20,.10),.55),w.pbr('dpn',(.24,.13,.065),.55),w.pbr('dkn',(.7,.5,.2),.25,1))
@shot(L0[17]-.12)
def s13(D):
    w=World('gold',az=-58,seed=19,el=17,L=520); w.dunes(amp=9,lam=120); w.terrain(w.h,(0,-26),0); d=doorm(w); R=np.random.default_rng(2)
    for i in range(-15,16):
        for j in range(44):
            x=i*4.6+R.normal(0,.7); y=j*5.2+R.normal(0,.8)
            if abs(x)<3.4 and -1<y<17: continue
            w.add('d',d,(x,y,w.h(x,y)-.1),(R.normal(0,.03),R.normal(0,.03),R.normal(0,.35)))
    m=Man(w,x=0,y=7,yaw=0,walk=True,brief=True,v=1.0,wind=(-1,0),res=.018); w.dust((0,120,0),300,18,dens=.5,seed=11); c=cam(w,((-7,-14,12.5),(0,34,1.5),44),((6,-9,17),(0,38,1),44),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[18]-.12,1)
def s14(D):
    w=World('gold',az=14,seed=20,el=12,L=170); w.dunes(amp=2.5,lam=140); w.terrain(w.h,(0,-3),0); d=doorm(w); R=np.random.default_rng(5)
    for j in range(70):
        for s in(-1,1):
            for q in(0,1,2): x=s*(1.75+q*2.1+R.normal(0,.1)); y=j*2.3+q*.8+R.normal(0,.1); w.add('d',d,(x,y,w.h(x,y)-.06),(0,0,rad(s*(58+R.normal(0,7)))))
    m=Man(w,x=0,y=4.2,yaw=0,walk=True,brief=True,wind=(-.4,-1),res=.012,v=1.35); w.dust((0,40,-.5),40,9,dens=.6,seed=12); 
    def u(t): m.at(t); w.tick(t); y=1.35*t; z=w.h(0,y); w.look((.25*math.sin(t*.4),y-.6+.25*t*.4,z+1.55+.05*t),(0,y+14,z+2.5),50)
    return w,u
@shot(L0[20]-.15,1)
def s15(D):
    w=World('storm',az=-65,seed=21,el=28,sp=3.8,L=380); w.dunes(amp=9,flat=[(0,8,14,50,0)]); w.terrain(w.h,(0,-8),0); d=doorm(w); s0=L0[20]-.15; pos=[(-1.7,6.5,-1,14),(1.7,6.5,-1,-14)]; R=np.random.default_rng(1)
    for i in range(24): a=1.35+.085*i; r=1+i//6; pos.append((((i%6)-2.5)*(2.5+.5*r)+R.normal(0,.3),8.5+3.6*r+R.normal(0,.4),a,R.normal(0,16)))
    O=[(w.add('d',d,(x,y,-3),(0,0,rad(z))),a,G) for x,y,a,z in pos for G in[None]]; P=[STAND,dict(lean=9,head=42,legL=(6,3,12),legR=(6,3,12),armL=(0,3,5),armR=(0,3,5))]; m=Man(w,P[0],0,0,0,wind=(-1,0),res=.011); b=personmesh(P[1],.011); w.dress(b); a0=m.ms[0]; w.dust((0,26,-1),70,10,dens=.6,seed=13); c=cam(w,((.35,-5.6,1.8),(0,7,2.2),46),((-.1,-6.6,2.2),(0,7,2.6),46),D)
    def u(t):
        m.o.data=b if t>2.3 else a0; m.at(t)
        for o,a,_ in O: k=max(0,min(1,(t-a)/.5)) if a>=0 else 1; e=1-(1-k)**3; o.location.z=-2.6+2.55*e
        w.tick(t); c(t)
    return w,u
@shot(L0[21]-.2,1)
def s16(D):
    w=World('dusk',az=0,seed=22,el=3,L=480,stars=.6); w.dunes(amp=9,flat=[(0,120,30,100,0)]); w.terrain(w.h,(0,-8),0); p=Phone(w,78,(0,120,0),sink=5,st=1.5); g=p.glow(900000); m=Man(w,x=0,y=0,yaw=0,walk=True,wind=(-1,0),res=.012); w.dust((0,88,-2),170,20,dens=.55,seed=14,col=(.20,.24,.34)); s0=L0[21]-.2
    def u(t): m.at(t); p.scroll(t+.2,1.9,.5); w.tick(t); y=m.p.y; z=w.h(0,y); w.look((.55-.06*t,y-4.2-.12*t,z+1.35),(0,120,30.5),46)
    return w,u
@shot(L0[24]-.2)
def s17(D):
    w=World('storm',az=125,seed=5,L=640,el=26,sp=4.2,haze=(.44,.32,.22)); w.dunes(amp=6,flat=[(0,60,80,200,0)]); w.terrain(w.h,(0,-66),0); st=w.stone('cat',(.44,.32,.22),.12,0); a0=-122; C=w.add('cat',cat('body'),(-14,60,-1),(0,0,rad(a0)),42,st); ey=w.add('eyes',cat('eyes'),mat=w.pbr('obs',(.012,.010,.009),.12,spec=.7)); ey.parent=C; M0=Matrix.Rotation(rad(a0),3,'Z'); PW=[(w.add('paw',cat('paw'),(0,0,0),(0,0,0),42,st),s) for s in(-1,1)]
    def cg(N):
        P=N.new('ShaderNodeTexCoord').outputs['Object']; p=N.new('ShaderNodeBsdfPrincipled'); N.put(p.inputs[0],N.mix(N.sm(.35,.7,N.noise(N.v('MULTIPLY',P,(1,1,.15)),14,3)),(.030,.105,.016),(.085,.20,.040))); p.inputs['Roughness'].default_value=.42; return p.outputs[0]
    K=w.add('cuke',cucumber(),(15.5,58,-2),(0,0,0),43,w.mat('cuke',cg)); ch=chair(w,(0,-57,w.h(0,-57))); ch.rotation_euler=(0,0,0); m=Man(w,dict(SIT,legL=(86,8,84),legR=(86,8,84),armL=(28,8,52),armR=(28,8,52)),0,-57,0,z=w.h(0,-57)+.62,wind=(-1,0),res=.012); w.dust((0,40,-2),190,17,dens=.75,seed=15,speed=6); c=cam(w,((0,-62.4,1.75),(0,60,22),43),((0,-61.4,1.7),(0,60,23),42),D)
    def u(t):
        sw=[max(0,math.sin(2*math.pi*(t/1.15+f)))**3 for f in(0,.5)]; ln=5*max(sw); C.rotation_euler=(0,rad(0),rad(a0+4*(sw[0]-sw[1]))); R=Matrix.Rotation(rad(a0+4*(sw[0]-sw[1])),3,'Z')
        for (o,s),k in zip(PW,sw): o.location=Vector((-14,60,-1))+R@Vector((s*5.0,3.4+2.2*k,28.5)); o.rotation_euler=(rad(22-34*k),0,rad(a0+22-s*8))
        hit=max(0,sw[0]*1.0,sw[1])**2; K.rotation_euler=(0,rad(3+7*hit),rad(3*math.sin(t*5))); m.at(t); w.tick(t); c(t)
    return w,u
# ================= SCENE 4 =================
@shot(L0[25]-.3)
def s18(D):
    w=World('ash',az=-118,seed=24,el=26,L=520,haze=(.38,.33,.28),hs=(.60,.50,.40),zen=(.17,.15,.145),sun=(1,.88,.74)); w.dunes(amp=6,flat=[(0,100,40,120,0)]); w.terrain(w.h,(0,-12),0); g=w.stone('gear',(.21,.205,.20),.08,0); w.box((26,16,14),(0,104,3),mat=g,bev=.4); rt=[]
    for i,(R,r,n) in enumerate(((31,2.6,40),(22.5,2.4,30),(14,2.2,20))):
        o=w.add('ax',None,(0,100,40)); bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=160,minor_segments=4,rotation=(rad(90),0,0)); q=bpy.context.object; q.data.materials.append(g); q.parent=o
        for k in range(n): a=k*2*math.pi/n; b=w.box((r*2.1,r*1.5,r*1.3),((R+r*.9)*math.cos(a),0,(R+r*.9)*math.sin(a)),(0,-a,0),mat=g,bev=.12); b.parent=o
        rt.append((o,(26,-40,62)[i]))
    w.add('hub',ball(5.2,4),(0,100,40),mat=w.pbr('hub',(.5,.33,.13),.35,1)); m=Man(w,STAND,0,8,0,wind=(-1,0),res=.016); w.dust((0,80,-1),180,20,dens=.6,seed=16); stp=L0[26]+2.75-(L0[25]-.3); c=cam(w,((0,-10,1.4),(0,100,34),49),((0,-7,1.3),(0,100,36),49),D)
    def u(t):
        q=min(t,stp); a=q-.0 if q<stp-1.2 else (stp-1.2)+1.2*(1-(1-(q-stp+1.2)/1.2)**3)/3
        jr=1.2*math.exp(-(t-stp)*6)*math.sin((t-stp)*28) if t>stp else 0
        for o,v in rt: o.rotation_euler=(0,rad(v*a+jr),0)
        m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[27]-.2)
def s19(D):
    w=World('dusk',az=6,seed=25,el=4,L=700,stars=.8,amb=.8); w.dunes(amp=11,flat=[(0,60,120,230,-2.0)]); w.terrain(w.h,(0,-20),0); w.add('br',brain(),(0,120,-5),(0,0,rad(65)),40,w.stone('br',(.36,.28,.24),.05,0))
    def b(N):
        P=N.new('ShaderNodeNewGeometry').outputs['Position']; p=N.new('ShaderNodeBsdfGlossy'); N.put(p.inputs[0],(.62,.66,.74)); p.inputs[1].default_value=.03; bn=N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=.05; bn.inputs['Distance'].default_value=.2; N.put(bn.inputs['Height'],N.noise(N.v('MULTIPLY',P,(.5,2,1)),.9,3)); N.l.new(bn.outputs[0],p.inputs['Normal']); return p.outputs[0]
    w.box((420,420,.01),(0,100,-.4),mat=w.mat('lake',b)); L=w.point((-90,40,60),2.2e6,(1,.62,.42),r=20); m=Man(w,SIT,0,2,0,z=.35,res=.014,wind=(-1,0),amt=.25); w.box((3.2,1.6,.9),(0,1.9,-.25),mat=w.stone('rk',(.3,.24,.2),.6,0),bev=.2); c=cam(w,((0,-7,2.6),(0,120,18),46),((0,-6,2.4),(0,120,19),45),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[28]-.2,1)
def s20(D):
    w=World('gold',az=18,seed=26,el=10,L=480,disc=2.4); w.dunes(amp=7,lam=230,flat=[(0,30,45,150,0)]); w.terrain(w.h,(0,-2.2),0,nr=900); b=briefcase(w,(-.17,.1,-.04),(rad(-9),rad(5),rad(24))); b.scale=(1,1,1); m=Man(w,x=.12,y=1.6,yaw=-3,walk=True,wind=(-1,0),res=.010,v=1.15); w.dust((0,30,-2),90,12,dens=.55,seed=17); c=cam(w,((.05,-1.55,.60),(0,6,.72),42),((.16,-1.85,.70),(0,6,.95),42),D)
    def u(t): m.at(t); w.tick(t); f=float(ss(1.2,2.8,t)); c(t,focus=(0,lerp(0,m.p.y,f),.3),fstop=2.2)
    return w,u
@shot(L0[29]-.2)
def s21(D): return bedscene(D,'night',((3.0,1.0,2.0),(.1,.35,1.12),46),((2.7,.35,1.85),(.1,.35,1.12),44),az=120,sp=1.8,amb=.8,PH2=26,night=1.0)
@shot(L0[30]-.2)
def s22(D):
    w=World('night',az=-60,seed=28,stars=1.3,L=1500); w.dunes(amp=9,lam=260,flat=[(0,-8,30,95,0)]); w.terrain(w.h,(0,-24),0); bed(w,(0,0,-.08),180); me=personmesh(LIE,.02); w.dress(me); w.add('l',me,(0,0,.86),(rad(90),0,rad(180))); w.point((0,.3,1.5),14,(.55,.78,1),r=.1)
    def pl(N):
        P=N.new('ShaderNodeTexCoord').outputs['Object']; n=N.noise(N.v('MULTIPLY',P,(.0006,.0006,.006)),1,6,.6,dist=.6); p=N.new('ShaderNodeBsdfDiffuse'); N.put(p.inputs[0],N.mix(N.sm(.3,.7,n),(1.3,.72,.42),(2.9,2.2,1.6))); return p.outputs[0]
    m=bpy.data.materials.new('pl'); m.use_nodes=True; m.cycles.emission_sampling='NONE'; N=NT(m.node_tree); N.n.clear(); o=N.new('ShaderNodeOutputMaterial'); N.l.new(pl(N),o.inputs[0]); pr=w.add('planet',ball(2300,6),(500,9000,4700),(rad(20),rad(-24),0),1,m); pr.visible_shadow=False
    def rg(N): P=N.new('ShaderNodeTexCoord').outputs['Object']; r=N.v('LENGTH',P); a=N.m('MULTIPLY',N.sm(.30,.62,N.noise(N.v('SCALE',(1,0,0),scale=N.m('MULTIPLY',r,.004)),1,5,.7)),.8); return N.shmix(a,N.new('ShaderNodeBsdfTransparent').outputs[0],N.emit((.62,.48,.36),.55))
    n=160; a=np.arange(n)*2*math.pi/n; V=np.concatenate([np.stack([R*np.cos(a),R*np.sin(a),0*a],1) for R in(3000,4900)]); F=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]; m2=bpy.data.materials.new('rg'); m2.use_nodes=True; m2.cycles.emission_sampling='NONE'; N=NT(m2.node_tree); N.n.clear(); o=N.new('ShaderNodeOutputMaterial'); N.l.new(rg(N),o.inputs[0]); q=w.add('ring',mesh('ring',V,np.array(F)),(500,9000,4700),(rad(20),rad(-24),0),1,m2); q.visible_shadow=False; c=cam(w,((0,-17,2.0),(0,60,23),54),((0,-19,2.8),(0,60,24.5),54),D)
    def u(t): w.tick(t); c(t)
    return w,u
@shot(L0[31]-.2,1)
def s23(D):
    sl=.52
    w=World('noon',az=-115,seed=29,el=36); w.dunes(amp=5,carve=lambda x,y,z:np.where(True,.25*z-sl*x,0)+.05*np.sin(y*1.1+x*.4)); w.terrain(w.h,(6,-9),0,span=85); ch=chair(w); mm=dict(SIT,lean=-10,head=-12,legL=(74,16,34),legR=(82,18,20),armL=(158,34,14),armR=(150,42,22)); m=Man(w,mm,wind=(-1,0),amt=1,res=.011); g=w.pbr('gr',(.55,.37,.21),1); B=[Burst(w,(0,0,0),70,1.3,2.4,.026,g,i,spread=.2,drift=(-2.2,0),floor=-99) for i in range(46)]; P0=[b.p.copy() for b in B]; v=5.2; x0=-9
    def pos(t): x=x0+v*t+.35*t*t; return x,0
    for i,b in enumerate(B): tt=i*.09; x,y=pos(tt); b.p=P0[i]+np.array([x-.2,0,w.h(x-.2,0)+.05]); b.t=tt; b.v[:,0]+=v*.55; b.v[:,2]-=0
    tl=rad(math.degrees(math.atan(sl))*.80)
    def u(t):
        x,y=pos(t); hop=.38*max(0,math.sin(t*3.6))**2; z=w.h(x,0)+hop; yaw=-90+52*math.sin(t*1.3)+(0 if t<3 else 90*(t-3)); R=Matrix.Rotation(tl+rad(5*math.sin(t*9)),4,'Y')@Matrix.Rotation(rad(yaw),4,'Z'); e=R.to_euler(); ch.location=(x,0,z); ch.rotation_euler=e; q=R@Vector((0,-.02,.60)); m.at(t,x+q.x,q.y,z+q.z,tuple(e))
        for b in B: b.at(t-b.t if t-b.t<1.1 else -1)
        w.tick(t); cx=x+.9+.5*math.sin(t*.8); w.look((cx-1.2,-7.4,w.h(cx,-7.4)+1.5),(x+.35,0,w.h(x,0)+1.15),36,roll=-7)
    return w,u
# ================= SCENE 5 =================
@shot(L0[32]-.3)
def s24(D):
    w=World('storm',az=-85,seed=30,el=16,sp=4.4,L=330); w.dunes(amp=7,flat=[(0,30,26,90,0)]); w.terrain(w.h,(0,-10),0); r=bed(w,(-2.7,15,-.05),158); r.scale=(1.25,)*3; p=Phone(w,34,(7.2,62,0),yaw=-6,sink=2,st=1.4); p.glow(26000); m=Man(w,STAND,0,0,0,wind=(-1,0),res=.012); w.dust((0,60,-1),120,18,dens=.8,seed=18); c=cam(w,((0,-6.8,2.1),(.3,30,6.6),50),((0,-5.2,2.0),(.6,30,6.9),50),D)
    def u(t): m.at(t); p.scroll(t,1.5); w.tick(t); c(t)
    return w,u
@shot(L0[34]-.2)
def s25(D):
    w=World('night',az=160,seed=31,L=300,stars=1.0,amb=.6); w.dunes(amp=9,flat=[(0,0,6,40,0)]); w.terrain(w.h,(1.6,2.6),215); g=w.point((2.2,4.1,2.6),260,(1,1,1),area=(4,6)); g.rotation_euler=(Vector((2.2,4.1,2.6))-Vector((0,0,1.4))).to_track_quat('Z','Y').to_euler(); g.visible_camera=False; m=Man(w,dict(STAND,head=-6,armL=(26,8,88),armR=(4,8,12)),0,0,-28,wind=(-1,-.2),amt=.3,res=.0075); c=cam(w,((1.75,1.95,1.42),(-.05,0,1.52),33),((1.45,1.62,1.45),(-.05,0,1.54),33),D); C=[(1,.35,.32),(.45,.95,.45),(.75,.45,1),(1,.62,.28),(.35,.95,1)]
    def u(t): q=(t+.55)/1.05; k=math.floor(q); f=float(ss(0,.28,q-k)); g.data.color=lerp(np.array(C[(k-1)%5]),np.array(C[k%5]),f); m.at(t); w.tick(t); c(t,focus=(0,0,1.6),fstop=2.0)
    return w,u
@shot(L0[35]-.1,1)
def s26(D):
    w=World('storm',az=0,seed=32,L=420,sp=5,amb=.5); w.dunes(amp=7,flat=[(0,6,14,60,0)]); w.terrain(w.h,(4,-6),-25); p=Phone(w,9,(-1.2,6.2,0),yaw=0,sink=.4,st=1.3); g=p.glow(900); m=Man(w,dict(STAND,head=-8),0,0,8,wind=(-1,0),amt=.7,res=.012); T=w.s.objects['terrain']; c=cam(w,((3.9,-5.4,1.9),(-.4,3,2.5),48),((3.4,-5.0,2.0),(-.4,3,2.5),48),D); w.dust((-6,20,-1),60,9,dens=.6,seed=19,speed=22)
    def u(t):
        k=float(ss(0,D-.35,t)); a=k*3*2*math.pi; el=math.sin(a*1.0+.6); d=Vector((math.cos(a+.6),-.45,max(.10,abs(el))*1.0)).normalized(); w.sun.rotation_euler=d.to_track_quat('Z','Y').to_euler(); dy=float(ss(-.15,.35,el)); w.sun.data.energy=.35+5.2*dy; w.sun.data.color=lerp(np.array((.45,.55,1)),np.array((1,.78,.55)),dy); T.location.z=.98*k; m.at(t*5); p.scroll(t*3.2,.42,.2); w.tick(t); c(t)
    return w,u
@shot(L0[36]-.15)
def s27(D):
    w=World('ember',az=0,seed=33,L=150,el=4,disc=0,sp=2); w.dunes(amp=.6,lam=60); w.terrain(w.h,(0,-6),0); s=[]
    for j in range(16):
        for q in(-1,1): s.append(Phone(w,15,(q*7.2,4+j*8.5,0),yaw=-q*52,sink=.6,st=1.25))
    for j in range(4): [w.point((q*4.6,4+j*8.5,6),900,(.9,.75,.85),r=2) for q in(-1,1)]
    m=Man(w,x=0,y=3.5,yaw=0,walk=True,wind=(-.4,-1),res=.013); w.dust((0,46,-.5),40,10,dens=.5,seed=20)
    def u(t): m.at(t); s[0].scroll(t+.3,.8,.25); w.tick(t); y=1.38*t; w.look((0,y-3.4-.1*t,1.5),(0,y+40,6.4),52)
    return w,u
@shot(L0[37]-.2)
def s28(D):
    w=World('dusk',az=0,seed=34,el=2,L=330,stars=.3,haze=(.16,.11,.13)); w.dunes(amp=2.2,lam=90,flat=[(0,60,30,120,0)]); w.terrain(w.h,(0,-20),0,nr=820); p=Phone(w,70,(0,120,0),sink=3,st=1.5); p.glow(4.2e5,(.78,.72,1)); P=[personmesh(dict(STAND,head=a,armL=(28,6,60),armR=(28,6,60)),.02) for a in(-8,-2,10)]; [w.dress(q) for q in P]; R=np.random.default_rng(3)
    for j in range(24):
        for i in range(-13,14):
            x=i*2.5+(j%2)*1.25+R.normal(0,.12); y=2.6*j+R.normal(0,.12)
            if j==0 and i==0: continue
            w.add('c',P[R.integers(3)],(x,y,w.h(x,y)-R.uniform(.72,1.06)),(0,0,R.normal(0,.05)))
    m=Man(w,dict(STAND,head=4),0,0,0,z=w.h(0,0)-.95,wind=(-1,0),amt=.6,res=.011); w.dust((0,70,-1),130,14,dens=.5,seed=21,col=(.20,.22,.30))
    def u(t): k=float(ss(0,D*1.15,t)); m.at(t); p.scroll(t,1.3); w.tick(t); w.look((0,lerp(-2.5,-17,k),lerp(1.35,9.5,k)),(0,lerp(60,95,k),lerp(17,20,k)),lerp(44,47,k))
    return w,u
# ================= SCENE 6 =================
@shot(L0[38]-.35)
def s29(D):
    w=World('storm',az=20,seed=35,el=20,sp=3.4,L=300,haze=(.46,.33,.22)); w.dunes(amp=5,flat=[(0,80,60,200,0)]); w.terrain(w.h,(0,-12),0); st=w.stone('ct',(.27,.215,.16),.05,4); R=np.random.default_rng(9)
    for i in range(46):
        s=1 if i%2 else -1; y=30+i*9; x=s*(20+R.uniform(0,34)+i*.5); W=R.uniform(12,24); H=R.uniform(45,150); d=R.uniform(12,24); w.box((W,d,H),(x,y,H/2-2),mat=st,bev=.3)
        if R.random()<.7: w.box((W*.6,d*1.25,H*.8),(x-s*W*.3,y,H*.4),mat=st,bev=.3)
        if R.random()<.5: w.box((W*1.7,d*.5,5),(x-s*W*.5,y,H*R.uniform(.45,.8)),mat=st,bev=.2)
    cyc=[personmesh(walkpose(i/16,brief=True),.024) for i in range(16)]; [w.dress(q) for q in cyc]; F=[]
    for j in range(60):
        for q in(-1,0,1): F.append((w.add('w',cyc[0]),q*2.3+R.normal(0,.15),-2+j*2.6+R.normal(0,.3),R.uniform(0,16)))
    w.dust((0,60,-1),90,22,dens=.75,seed=22,speed=2.5); c=cam(w,((0,-15,6.0),(0,80,30),50),((0,-12,5.0),(0,80,33),50),D)
    def u(t):
        for o,x,y,f in F: yy=y+1.3*t; o.location=(x,yy,w.h(x,yy)); o.data=cyc[int(f+t*1.3/1.45*16)%16]
        w.tick(t); c(t)
    return w,u
@shot(L0[39]-.2)
def s30(D):
    w=World('gold',az=16,seed=36,el=20,L=430,disc=0); w.dunes(amp=8,flat=[(0,30,30,100,0)]); w.terrain(w.h,(0,-14),0); st=w.stone('sr',(.40,.31,.22),.2,0); n=170; rs,rn=.42,.62; W=7.0
    B=[((W,rn+.02,rs*(1+min(i,5))),(0,20+i*rn,rs*(i+.5)-rs*min(i,5)/2),0) for i in range(n)]; w.add('st',withm(boxes(B),st)); w.box((W*.7,3,60),(0,20+n*rn*.42,rs*n*.42-31),mat=st); w.box((W*.7,3,90),(0,20+n*rn*.8,rs*n*.8-46.5),mat=st)
    cl=[]; 
    for i in range(16): a=2*math.pi*i/16; f=lambda p:(24+30*math.sin(p),3,28+34*max(0,math.sin(p+1.2))); cl.append(personmesh(dict(lean=12,head=4,legL=f(a),legR=f(a+math.pi),armL=(-18*math.sin(a),7,16),armR=(18*math.sin(a),7,16)),.02))
    [w.dress(q) for q in cl]; R=np.random.default_rng(4); F=[(w.add('c',cl[0]),R.uniform(-2.7,2.7),R.uniform(0,n-6),R.uniform(0,16)) for _ in range(130)]; w.dust((0,50,-1),130,18,dens=.55,seed=23); c=cam(w,((-6.5,-6,2.0),(-.5,60,27),52),((-3.0,-2,2.6),(-.3,60,31),52),D)
    def u(t):
        for o,x,i,f in F: q=(i+1.55*t)%(n-4); k=math.floor(q); e=q-k; o.location=(x,20+q*rn-.1,rs*(k+1)+rs*float(ss(.35,1,e))-.02); o.data=cl[int(f+t*1.55/2*16)%16]
        w.tick(t); c(t)
    return w,u
def sitscene(D,a,b,mood='gold',brn=False,res=.012,**k):
    w=World(mood,az=k.pop('az',0),seed=37,**k); w.dunes(amp=8,carve=ridge(0,14,.45,.6,2)); w.terrain(w.h,(0,min(a[0][1],b[0][1])),0,nr=820); z=w.h(0,0)
    if brn: w.add('br',brain(),(-95,420,-4),(0,0,rad(40)),40,w.stone('br',(.40,.30,.22),.05,0))
    m=Man(w,dict(lean=-9,head=-2,legL=(72,12,62),legR=(64,10,50),armL=(-34,16,4),armR=(-34,16,4),ground=0),0,-.05,0,z=z+.10,wind=(-1,.05),amt=.7,res=res); w.dust((0,60,6),240,16,dens=.45,seed=24,speed=5); c=cam(w,a,b,D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[40]-.2)
def s31(D): return sitscene(D,((1.6,-4.3,14.9),(.38,.6,15.35),42),((1.3,-5.0,15.2),(.35,.6,15.5),42),az=-7,el=11,disc=3.2,disc_col=(3.2,1.8,.8),L=620)
@shot(L0[41]-.25)
def s32(D):
    w=World('gold',az=72,seed=38,el=13,L=420,disc=0,amb=.75); w.dunes(amp=14); w.terrain(w.h,(-1.5,-1.2),50); z=w.h(0,0); m=Man(w,dict(STAND,head=-10),0,0,-116,wind=(-.5,-1),amt=.8,res=.0065); w.dust((22,22,z-3),70,11,face=45,dens=.45,seed=25); c=cam(w,((-.62,-1.50,z+1.66),(.13,.10,z+1.63),30),((-.88,-1.22,z+1.68),(.13,.12,z+1.64),27),D)
    def u(t): m.at(t); w.tick(t); c(t,focus=(-.02,-.05,z+1.68),fstop=1.6)
    return w,u
@shot(L0[43]-.2)
def s33(D): return sitscene(D,((0,-34,8.5),(0,40,20.6),25),((0,-31,9.0),(0,40,20.3),23),el=9.5,disc=6.2,disc_col=(3.4,1.75,.7),L=640,brn=True,res=.016)
@shot(L0[44]-.35)
def s34(D):
    w=World('gold',az=-125,seed=9,el=27,L=700); poolset(w); st=w.stone('cat',(.44,.33,.23),.12,0); C=w.add('cat',cat('body'),(-5,82,-1),(0,0,rad(168)),42,st); ey=w.add('eyes',cat('eyes'),mat=w.pbr('obs',(.012,.010,.009),.12,spec=.7)); ey.parent=C; R=Matrix.Rotation(rad(168),3,'Z')
    for s in(-1,1): w.add('paw',cat('paw'),Vector((-5,82,-1))+R@Vector((s*5,3.4,28.5)),(rad(-38),0,rad(168-s*8)),42,st)
    m=Man(w,dict(STAR,ground=1,head=2,legL=(2,6,3),legR=(0,7,2),armL=(6,74,6),armR=(6,78,4)),2.7,11,90,z=4.74,wind=(-1,-.2),amt=.8,res=.012); c=cam(w,((-3.0,-9.5,1.6),(.9,20,8.4),54),((-2.0,-8.0,1.6),(1.0,20,8.0),52),D)
    def u(t): m.at(t); w.tv.outputs[0].default_value=t; w.tick(t); c(t)
    return w,u
@shot(L0[46]-.3,1)
def s35(D):
    w=World('gold',az=-125,seed=9,el=27,L=700); poolset(w); m=Man(w,dict(STAR,armL=(6,86,4),armR=(4,88,4),legL=(-4,26,10),legR=(-6,28,6)),wind=(0,0),amt=.0,res=.011); t0=2.05; f=splash(w,-.6,11,t0,1.25,5); c=cam(w,((-1.6,-5.6,1.5),(.9,11,4.2),52),((-1.3,-5.0,1.3),(-.3,11,2.0),52),D)
    def u(t):
        k=max(0,(t-.25))/(t0-.25); x=2.7-3.3*k; z=5.67+2.3*k*1.2-(5.75+2.76)*k*k if t>.25 else 5.67; a=-float(ss(0,.75,k))*88
        if t<t0+.04: m.at(t,x,11,z+.0,(rad(a),0,rad(90)))
        else: m.at(t,0,11,-9)
        w.tv.outputs[0].default_value=t; f(t); w.tick(t); c(t)
    return w,u
@shot(L0[46]+2.85)
def s36(D):
    w=World('gold',az=-125,seed=9,el=38,L=1500); poolset(w); me=personmesh(dict(STAR,armL=(6,80,8),armR=(4,84,10),legL=(4,22,8),legR=(-2,26,4)),.011); w.dress(me); o=w.add('fl',me); bpy.ops.mesh.primitive_torus_add(major_radius=.47,minor_radius=.17,major_segments=64,minor_segments=24); r=bpy.context.object; bpy.ops.object.shade_smooth()
    def b(N): P=N.xyz(N.new('ShaderNodeTexCoord').outputs['Object']); a=N.m('ARCTAN2',P[1],P[0]); s=N.sm(-.1,.1,N.m('SINE',N.m('MULTIPLY',a,6))); p=N.new('ShaderNodeBsdfPrincipled'); N.put(p.inputs[0],N.mix(s,(.85,.10,.06),(.85,.82,.76))); p.inputs['Roughness'].default_value=.3; return p.outputs[0]
    r.data.materials.append(w.mat('float',b)); tm=w.tie()
    def u(t):
        k=float(ss(0,D,t*.92+.1)); a=rad(24+9*t); bob=.02*math.sin(t*2); q=Matrix.Translation((0,11,.12+bob))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(rad(90),4,'X'); o.matrix_world=Matrix.Translation((0,0,.14))@q; r.location=(0,11,-.02+bob); r.rotation_euler=(0,0,a); v,f=tiegeo(me['neck'],me['fw'],me['up'],(0,0),t,0); setverts(tm,v,f); tm.matrix_world=o.matrix_world
        w.tv.outputs[0].default_value=t; H=lerp(8.5,42,k**1.5); w.look((0,11-.02*H,H),(0,11+.045*H,0),46); w.tick(t)
    return w,u
SH.sort(key=lambda q:q[0]); FPS=24; TOTAL=int(END*FPS)
STARTS=[round(a*FPS) for a,_,_ in SH]+[TOTAL]
