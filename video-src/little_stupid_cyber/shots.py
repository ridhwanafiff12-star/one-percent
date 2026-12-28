from kit import *
import json,lib
BM=bool(os.environ.get('LS_BM')); V=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),*(('voice_bm.json',) if BM else ('..','little_stupid','voice.json'))))); L0=[l['t0'] for l in V['lines']]; END=V['duration']
SH=[]; FXD={}
def shot(a,**fx):
    def d(f): SH.append((a,f)); FXD[f.__name__]=fx; return f
    return d
q12=lambda t: math.floor(t*12+1e-6)/12  # characters move on twos
class Man:
    def __init__(m,w,pose=None,x=0,y=0,yaw=0,z=None,wind=(-1,-.25),amt=.6,res=.011,walk=False,brief=False,v=1.38,face='tired',tie=True,clone=False,poses=None):
        m.w=w; m.yaw=yaw; m.x,m.y=x,y; m.z=z; a=rad(yaw); c,s=math.cos(-a),math.sin(-a); m.lw=(wind[0]*c-wind[1]*s,wind[0]*s+wind[1]*c); m.amt=amt; m.walk=walk; m.v=v
        m.ms=[animemesh(walkpose(i/12,brief=brief),res) for i in range(12)] if walk else [animemesh(p,res) for p in(poses or [pose or STAND])]
        for q in m.ms: (w.clone(q) if clone else w.dress(q,face))
        m.k=0; m.o=w.add('man',m.ms[0]); m.t=w.tie() if tie and not clone else None; m.b=briefcase(w) if brief else None; m.at(0)
    def at(m,t,x=None,y=None,z=None,rot=None):
        t=q12(t)
        if m.walk: a=rad(m.yaw); x=m.x-math.sin(a)*m.v*t; y=m.y+math.cos(a)*m.v*t; m.o.data=m.ms[int(((t*m.v/1.45)%1)*12)%12]
        else: x=m.x if x is None else x; y=m.y if y is None else y; m.o.data=m.ms[m.k]
        z=z if z is not None else (m.z if m.z is not None else 0.); m.o.location=(x,y,z); m.o.rotation_euler=rot or (0,0,rad(m.yaw)); m.p=Vector((x,y,z))
        if m.t: d=m.o.data; v,f=tiegeo(d['neck'],d['fw'],d['up'],m.lw,t,m.amt,L=.50); setverts(m.t,v,f); m.t.location=m.o.location; m.t.rotation_euler=m.o.rotation_euler
        if m.b: a=rad(m.yaw); q=.25; s=math.sin(2*math.pi*(t*m.v/1.45))*-.05; m.b.location=(x+math.cos(a)*q-math.sin(a)*s,y+math.sin(a)*q+math.cos(a)*s,z+.41); m.b.rotation_euler=(0,0,a+rad(90))
def cam(w,a,b,D,e=.35):
    def f(t,**k): u=t/D; u=lerp(u,float(ss(0,1,u)),e); p,q=(lerp(np.array(a[i],float),np.array(b[i],float),u) for i in(0,1)); w.look(p,q,lerp(a[2],b[2],u),**k)
    return f
def phone(w,ht,loc,yaw=0,sink=0):
    p=Phone(w,ht,loc,yaw=yaw,st=1.25,sink=sink); return p
def confetti(w,pos,n=260,s=1,seed=1,g=5): return [Burst(w,pos,n,7*s,13*s,.11*s,w.neon(k,c,1.6),seed+i,g=g,spread=1.2*s,floor=-99) for i,(k,c) in enumerate((('cM',MG),('cC',CY),('cY',YL)))]
def lying(w,res=.010,face='open',loc=(0,0,.88),yaw=200):
    me=animemesh(LIE,res); w.dress(me,face); o=w.add('lie',me,loc,(rad(90),0,rad(yaw))); M=Matrix.Translation(loc)@Matrix.Rotation(rad(yaw),4,'Z')@Matrix.Rotation(rad(90),4,'X'); J=joints(LIE); h=(J['hL']+J['hR'])/2+J['hdL']*.085+np.array([0,.0,-.05]); p=M@Vector(h); hd=M@Vector(J['hd'])
    ph=w.add('ph',roundrect(.20,.105,.012,.012),p,mat=w.cel('pb',(.02,.02,.04))); sc=w.add('sc',roundrect(.186,.092,.008,.002),(0,-.0072,.006),mat=w.neon('scm',(.45,.85,1.0),3.2)); sc.parent=ph; ph.rotation_mode='QUATERNION'; ph.rotation_quaternion=(p-hd).to_track_quat('Y','Z')
    v,f=tiegeo(me['neck'],me['fw'],me['up'],(0,0),0,0,L=.42); t=w.tie(); setverts(t,v,f); t.location=loc; t.rotation_euler=o.rotation_euler; return o,sc
def splash(w,x,y,t0,s=1,seed=1): return lib_splash(w,x,y,t0,s,seed)
def splash(w,x,y,t0,s=1,seed=1):
    "anime water: smooth crown with curling tongues, round droplets, foam rings"
    def wm(N):
        g=N.new('ShaderNodeNewGeometry'); n=g.outputs['Normal']; f=N.m('SUBTRACT',1,N.m('ABSOLUTE',N.v('DOT_PRODUCT',n,g.outputs['Incoming']))); z=N.xyz(g.outputs['Position'])[2]; lit=N.sm(.02,.06,N.v('DOT_PRODUCT',n,tuple(w.sd))); c=N.mix(lit,(.060,.42,.80),(.22,.80,.98)); c=N.mix(N.sm(.60,.66,f),c,(.95,1.0,1.0)); return N.emit(c,1.05)
    m=w.mat('splashm',wm); fo=w.neon('foamr',(.85,1,1),1.05); R=np.random.default_rng(seed); n=180; a=np.arange(n)*2*math.pi/n; ROW=14; cr=[w.add('crown',withm(bpy.data.meshes.new('c'),m)) for _ in range(2)]; pr=[]
    for q,N_ in enumerate((9,7)):
        ph=np.cumsum(R.uniform(.7,1.3,N_)); ph=ph/ph[-1]*2*math.pi; hh=R.uniform(.55,1.15,N_); wd=R.uniform(.13,.21,N_); d=np.abs((a[:,None]-ph[None]+math.pi)%(2*math.pi)-math.pi); pr.append(.30+(hh[None]*np.exp(-(d/wd[None])**2)).max(1))
    b=ball(1,2); BV=np.zeros(len(b.vertices)*3); b.vertices.foreach_get('co',BV); BV=BV.reshape(-1,3); BF=np.array([list(p.vertices) for p in b.polygons]); nd=150; an=R.uniform(0,2*math.pi,nd); vh=R.uniform(.5,3.6,nd)*s; vz=R.uniform(2.5,8.6,nd)*s**.5; rr=(.022+.085*R.random(nd)**2.2)*s; dr=w.add('drops',withm(bpy.data.meshes.new('d'),m)); rg=w.add('rings',withm(bpy.data.meshes.new('r'),fo)); hide=octa(np.array([[0,0,-900.]]),[.001])
    def sm(o): o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.data.update()
    def f(t):
        u=t-t0
        for q,o in enumerate(cr):
            T=(.95,.80)[q]
            if 0<u<T:
                k=u/T; H=(2.7,3.6)[q]*s*math.sin(math.pi*k**.72)*1.0; Rb=((.55,.25)[q]+(1.9,1.0)[q]*u)*s; V=[]
                for j in range(ROW): v=j/(ROW-1); h=H*pr[q]*v*(1-.10*v); r=Rb*(1+.10*v+.42*v**3*pr[q]*(.5+k)); V.append(np.stack([x+r*np.cos(a),y+r*np.sin(a),-.17+h],1))
                V=np.concatenate(V); F=[[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(ROW-1) for i in range(n)]; setverts(o,V,np.array(F)); sm(o)
            else: setverts(o,*hide)
        if u>0:
            p=np.stack([x+(.4*s+vh*u)*np.cos(an),y+(.4*s+vh*u)*np.sin(an),-.1+vz*u-4.9*u*u],1); k=p[:,2]>-.2; p,q=p[k],rr[k]
            if len(p): V=(BV[None]*q[:,None,None]*np.array([1,1,1.15])+p[:,None]).reshape(-1,3); F=(BF[None]+np.arange(len(p))[:,None,None]*len(BV)).reshape(-1,BF.shape[1]); setverts(dr,V,F); sm(dr)
            else: setverts(dr,*hide)
            V,F=[],[]; c=0
            for q in range(4):
                r=(.5+2.6*(u-q*.17))*s
                if u>q*.17: w_=.13*s*max(0,1-(u-q*.17)/1.5); wb=1+.05*np.sin(a*7+q*2+u*3); V+= [np.stack([x+(r+e)*wb*np.cos(a),y+(r+e)*wb*np.sin(a),0*a-.155],1) for e in(-w_,w_)]; F+=[[c+i,c+(i+1)%n,c+n+(i+1)%n,c+n+i] for i in range(n)]; c+=2*n
            V=np.concatenate(V); V[:,0]=np.clip(V[:,0],-5.3,5.3); setverts(rg,V,np.array(F))
        else: setverts(dr,*hide); setverts(rg,*hide)
    return f
def brainobj(w,loc,yaw,sc,glow=.22): return w.add('br',brainmesh(),loc,(0,0,rad(yaw)),sc,brainmat(w,glow))
def catobj(w,loc,yaw,sc):
    st=w.cel('cat',(1.0,.40,.07),rim=.9,glow=.10); C=w.add('cat',cat('body'),loc,(0,0,rad(yaw)),sc,st); e=w.add('eyes',cat('eyes'),mat=w.neon('cate',GR,2.6)); e.parent=C; return C,[(w.add('paw',cat('paw'),(0,0,0),(0,0,0),sc,st),s) for s in(-1,1)]
def sunrise(w): pass

# ================= SCENE 1 =================
@shot(0,rain=.6)
def s01(D):
    w=Cyber('neon',az=-60,seed=4,moon=6.2,moon_az=1.0,moon_el=9.2); w.street('plain'); w.skyline(r0=210,r1=1000,gap=9,hmin=20,hmax=130,seed=9,sign=.6); n=w.neon('nC',CY,3); k=w.cel('brd',(.05,.045,.13),rim=.4)
    slab(w,[((160,3,1.0),(0,40,11.5),0),((160,.12,.12),(0,38.45,11.75),1),((160,.08,.06),(0,38.5,13.05),0)]+[((.08,.08,1.1),(x*2.5,38.5,12.5),0) for x in range(-20,21)]+[((.5,.5,12),(x*14,40,5),0) for x in range(-5,6)],[k,n]); w.traffic(12,(70,220),(4,30),120,2); m=Man(w,x=-3.2,y=40,yaw=-90,walk=True,brief=True,z=12,wind=(-1,.1),v=1.25*min(1,5.75/D),amt=.8); c=cam(w,((-.4,0,9.4),(-.2,40,16.4),31),((.6,4,9.6),(.4,40,16.0),28),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[1]-.1)
def s02(D):
    w=Cyber('teal',az=25,seed=6); w.street('deck',gap=3); w.skyline(r0=170,r1=900,seed=3,hmin=30); st=w.panel('col',(.060,.070,.160),4); n=w.neon('nR',RD,2.6); I=[]
    for i in range(7):
        for s in(-1,1): I+=[((4.0,4.0,60),(s*14,4+i*14,28),0),((.14,.14,60),(s*11.95,1.95+i*14,28),1)]
    I+=[((3.4,44,.35),(0,26,1.0),0),((1.4,42,.9),(0,26,.4),0),((.10,44,.10),(-1.7,26,1.16),1),((.10,44,.10),(1.7,26,1.16),1)]; slab(w,I,[st,n]); bpy.ops.mesh.primitive_torus_add(major_radius=12,minor_radius=.45,major_segments=128,minor_segments=12,location=(0,95,25),rotation=(rad(90),0,0)); r=bpy.context.object; r.data.materials.append(n); hb=[w.box((1.5,.4,1),((i-3)*2.4,92,18),mat=w.holo('hC',CY,1.8,.5)) for i in range(7)]
    P=[animemesh(dict(STAND,head=a,lean=b,armL=(20,6,52),armR=(20,6,52)),.017) for a,b in((22,4),(30,8),(12,2))]; [w.clone(q) for q in P]
    for i in range(15):
        for s in(-1,1): w.add('p',P[(i*7+s)%3],(s*2.35,7+i*2.7,0),(0,0,rad(s*90)))
    m=Man(w,STAND,0,2.4,0,amt=.2); c=cam(w,((0,-6.4,3.0),(0,30,7.2),52),((0,-3.8,2.8),(0,30,6.9),52),D)
    def u(t):
        m.at(t); r.rotation_euler=(rad(90),0,0); 
        for i,b in enumerate(hb): h=3+4*(1+math.sin(i*1.7+q12(t)*4)); b.scale=(1,1,h); b.location.z=18+h/2
        c(t)
    return w,u
@shot(L0[3]-.15,rain=.0)
def s03(D):
    w=Cyber('neon',az=-150,seed=8,moon=5,moon_az=-7,moon_el=17); room(w,7); bed(w,(.75,.3,-.06),252); o,sc=lying(w,loc=(.75,.3,.88),yaw=252); c=cam(w,((1.7,-6.6,2.6),(.42,1,1.6),50),((1.25,-5.2,2.3),(.40,1,1.4),48),D)
    def u(t): w.tick(t); sc.color=(.7+.5*abs(math.sin(q12(t)*7)),)*3+(1,); c(t)
    return w,u
@shot(L0[4]+1.55,lines=(.9,2.46),hits=[2.46])
def s04(D):
    w=Cyber('teal',az=-140,seed=9,moon=5,moon_az=-9,moon_el=24); rooftop_pool(w); w.skyline(r0=130,r1=800,z0=-60,seed=12,hmin=20,hmax=90,sign=.6); w.traffic(8,(60,160),(8,50),110,4); m=Man(w,FALL,wind=(.2,1),amt=.9,z=0,face='shock'); t0=D-.62; f=splash(w,0,10.5,t0,1.1); c=cam(w,((-1.2,-1.6,1.5),(1.5,11,3.3),50),((-.8,-.6,1.4),(.5,11,2.3),50),D)
    def u(t):
        q=q12(t); k=q/t0; x=3.0-3.0*k; z=5.0+1.4*k*1.6-6.6*k*k
        m.at(t,x,10.5,z,(rad(-60-150*k),rad(15*math.sin(3*k)),rad(90))) if q<t0+.02 else m.at(t,0,10.5,-29)
        w.tv.outputs[0].default_value=q; f(q); w.tick(t); c(t)
    return w,u
@shot(L0[5]-.12,burst=True)
def s05(D):
    w=Cyber('violet',az=-122,seed=11); w.street(); w.canyon(x0=20,seed=5,hmax=90); w.skyline(r0=420,seed=2); w.add('th',thumbmesh(),(0,95,3),(0,0,0),58,w.cel('th',(1.0,.62,.05),rim=1.2,shade=(.85,.20,.45),glow=.12)); w.box((20,14,5),(0,95,1.5),mat=w.panel('ped',(.07,.06,.16),3)); w.box((20.6,14.6,.4),(0,95,4.0),mat=w.neon('nC',CY,3)); m=Man(w,STAND,0,6,0); C=confetti(w,(0,60,20),240,1.9); c=cam(w,((0,-9,1.6),(0,95,30),46),((0,-6.5,1.5),(0,95,31),45),D)
    def u(t): m.at(t); [b.at(q12(t)+.05) for b in C]; c(t)
    return w,u
@shot(L0[6]-.12,rain=1)
def s06(D):
    w=Cyber('neon',az=-115,seed=12); w.street(); w.canyon(x0=17,y1=95,seed=8,hmax=80); w.skyline(r0=420); b=brainobj(w,(0,140,24),72,28); w.box((40,40,9),(0,140,2),mat=w.panel('ped',(.07,.06,.16),3)); w.box((41,41,.5),(0,140,6.6),mat=w.neon('nC',CY,3)); w.traffic(10,(50,120),(12,44),60,3); m=Man(w,x=.2,y=4,yaw=1,walk=True,brief=True,wind=(-1,-.1)); c=cam(w,((.9,-5.2,1.5),(0,140,34),47),((.5,-4.0,2.6),(0,140,33),44),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
# ================= SCENE 2 =================
@shot(L0[7]-.12,rain=.8,dof=4)
def s07(D):
    w=Cyber('neon',az=150,seed=13,el=30); w.street(); w.canyon(x0=9,seed=21); w.skyline(r0=420); m=Man(w,dict(STAND,head=4),0,0,172,res=.008,wind=(1,.15),amt=.7,face='tired'); w.traffic(8,(30,120),(6,30),60,5); c=cam(w,((-.62,-1.75,1.50),(.02,0,1.56),30),((-.30,-1.72,1.52),(.02,0,1.585),28),D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[9]-.12,glitch=(.7,2.83))
def s08(D):
    w=Cyber('red',az=-112,seed=14); w.street(); w.canyon(x0=24,seed=8,hmax=60); b=brainobj(w,(0,110,17),108,24); m=Man(w,STAND,0,9,0); c=cam(w,((0,-5,2),(0,110,30),46),((0,0,2.0),(0,110,28),43),D)
    def u(t):
        k=float(ss(.3,D-.3,t)); f=1-.86*k; q=q12(t)
        if t>.4 and math.sin(q*61)*math.sin(q*23)>.25: f*=.45
        b.color=(f,f*.9,f*1.05,1); b.location.z=17-2*k; m.at(t); c(t)
    return w,u
@shot(L0[10]-.15,blocks=True)
def s09(D):
    w=Cyber('violet',az=-150,seed=15,el=36); w.street('grid',line=VI,gap=3); w.skyline(r0=120,r1=900,seed=4,hmin=20,hmax=120); st=w.panel('bl',(.085,.070,.21),1.4); s0=L0[10]-.15; T=[L0[10]+2.35-s0,L0[11]+.62-s0,L0[12]+.55-s0,L0[13]+.55-s0]; H=1.75; B=[]; cs=[CY,MG,YL,RD]
    for i,n in enumerate(('MAKLUMAT','EMOSI','MASALAH','KEPUTUSAN') if BM else ('INFORMATION','EMOTIONS','PROBLEMS','DECISIONS')):
        r=w.add('r',None); nm=w.neon(f'bt{i}',cs[i],3.0); b=slab(w,[((4.2,2.4,H),(0,0,H/2),0)]+[((4.26,.07,.07),(0,-1.2,z),1) for z in(.03,H-.03)]+[((.07,.07,H),(x,-1.2,H/2),1) for x in(-2.1,2.1)],[st,nm]); b.parent=r; q=text3d(w,n,.60 if i else .54,.05,nm,(0,-1.225,.62)); q.parent=r; B.append(r)
    ps=[dict(lean=0,head=0),*[dict(lean=a,head=-6,legL=(k,8,2*k),legR=(k,8,2*k),footL=0,footR=0) for a,k in((2,10),(4,20),(5,31),(6,42))]]
    for i,p in enumerate(ps): p['armL']=p['armR']=(172-3*i,14,8+6*i) if i else (4,8,12)
    m=Man(w,x=0,y=0,yaw=180,poses=ps,amt=.5,face='shock'); tops=[joints(p)['hL'][2]+.10 for p in ps]; G=[Burst(w,(0,0,.02),160,2.4,2.0,.022,w.neon('spk',YL,3),i,spread=.5) for i in range(4)]; c=cam(w,((0,-7.0,1.4),(0,0,2.0),44),((1.0,-15.5,1.6),(0,0,4.7),44),D-1)
    def u(t):
        q=q12(t+.001); n=sum(q>=a-.04 for a in T); m.k=n; m.at(t); z=tops[n] if n else 0
        for i,b in enumerate(B):
            if i<n: b.location=(0,0,z+i*(H+.03))
            else: d=T[i]-t; b.location=(0,0,tops[i+1]+i*(H+.03)+max(0,min(60,.5*26*d*d+1.5*d)))
            b.rotation_euler=(0,0,rad((-3,4,-5,3)[i]))
        for g,a in zip(G,T): g.at(q-a)
        c(min(t,D-1)); w.cam.location.z+=sum(.07*math.exp(-(t-a)*8)*math.sin((t-a)*60) for a in T if t>=a)
    return w,u
@shot(L0[14]-.15)
def s10(D):
    w=Cyber('red',az=30,seed=16); w.street(); w.canyon(x0=22,seed=11,hmax=70); st=w.panel('bt',(.085,.050,.12),4); W,Hh=30,56; dk=w.cel('dead',(.035,.020,.050)); rn=w.neon('red',RD,2.6); ed=w.neon('nO',OR,2.4)
    slab(w,[((W,12,4),(0,80,0),0),((W,12,4),(0,80,Hh),0),((4,12,Hh),(-W/2+2,80,Hh/2),0),((4,12,Hh),(W/2-2,80,Hh/2),0),((12,9,5),(0,80,Hh+4.5),0),((W-7,4,Hh-3),(0,84,Hh/2),1)]+[((W-11,2.5,8),(0,80.2,7.6+i*10),1) for i in range(1,5)]+[((.4,.4,Hh+4),(s*(W/2),73.9,Hh/2),2) for s in(-1,1)]+[((W+.4,.4,.4),(0,73.9,Hh+2),2)],[st,dk,ed]); bar=w.box((W-11,3,8),(0,79.5,7.6),mat=rn); ex=text3d(w,'1%',9,.6,rn,(0,77,24)); m=Man(w,dict(STAND,head=-14),0,9,0); c=cam(w,((0,-6,1.6),(0,80,25),50),((0,-2.5,1.6),(0,80,26),50),D)
    def u(t): q=1. if (q12(t)/1.25)%1<.55 else .16; bar.color=(q,q,q,1); ex.color=(q,q,q,1); m.at(t); c(t)
    return w,u
@shot(L0[15]-.12,rain=.8,lines=(1.0,1.62),hits=[1.64])
def s11(D):
    w=Cyber('neon',az=-150,seed=17,el=30); w.street(); row(w,13,seed=6); m=Man(w,dict(STAND,head=4),-.95,0,-90,wind=(.3,1),amt=.3,face='dizzy',res=.010); t0=1.62; f=[Burst(w,(x,0,.0),260,2.4,2.6,.022,w.pbr('foam',WH),i,spread=.35) for i,x in enumerate((-.4,.3,.9))]; c=cam(w,((.06,-6.6,1.05),(.06,0,1.15),40),((.06,-5.9,.95),(.06,0,.95),40),D)
    def u(t):
        q=q12(t); k=max(0,min(1,(q-.35)/(t0-.35))); a=90*k**3.2; b=3.5*math.exp(-(q-t0)*8)*abs(math.sin((q-t0)*16)) if q>t0 else 0; m.at(t,z=.07*k**3,rot=(rad(-(a-b)*.985),0,rad(-90)))
        for g in f: g.at(q-t0)
        c(t); w.cam.location.z+=.05*math.exp(-max(0,t-t0)*7)*math.sin((t-t0)*50)*(t>t0)
    return w,u
# ================= SCENE 3 =================
@shot(L0[16]-.4,rain=.8)
def s12(D):
    w=Cyber('neon',az=-128,seed=18); w.street(); w.canyon(x0=27,seed=14,hmax=90); w.skyline(r0=430); a=w.neon('dA',MG,2.8); b=w.neon('dB',CY,2.6); bk=w.cel('back',(.030,.022,.075),rim=.3); T1=text3d(w,'DECISION',8.6,.5,a,(0,58,16.0)); T2=text3d(w,'FATIGUE',9.6,.5,b,(0,58,5.2)); slab(w,[((47,1.2,22.5),(0,60,15),0),((.6,.6,8),(-20,60,2),0),((.6,.6,8),(20,60,2),0),((47.6,.3,.3),(0,59.2,26.4),1),((47.6,.3,.3),(0,59.2,3.7),2),((.3,.3,22.6),(-23.7,59.2,15),1),((.3,.3,22.6),(23.7,59.2,15),2)],[bk,w.neon('nY',YL,2.4),w.neon('nV',VI,3)]); w.traffic(8,(80,200),(28,60),110,7); m=Man(w,x=-1.8,y=8,yaw=-6,walk=True); c=cam(w,((-4,-20,2.0),(0,60,17),46),((3,-16,2.0),(0,60,16.5),45),D)
    def u(t):
        m.at(t); w.tick(t); q=q12(t); f=1 if t>1.0 or math.sin(q*47)>.2 else .12; T1.color=(f,f,f,1); g=1 if t>1.4 or math.sin(q*39+1)>.3 else .12; g*=.35 if 2.9<q<3.0 or 3.15<q<3.24 else 1; T2.color=(g,g,g,1); c(t)
    return w,u
def doorm(w,i=0): return withm(doormesh(),w.neon(f'df{i}',(CY,MG,YL,VI)[i],2.6),w.cel('dsl',(.12,.095,.27)),w.cel('dpn',(.075,.055,.18)),w.neon('dkn',YL,3))
@shot(L0[17]-.12)
def s13(D):
    w=Cyber('violet',az=-58,seed=19); w.street('grid',line=VI,gap=4.6); d=[doorm(w,i) for i in range(4)]; R=np.random.default_rng(2)
    for i in range(-15,16):
        for j in range(44):
            x=i*4.6+R.normal(0,.5); y=j*5.2+R.normal(0,.6)
            if abs(x)<3.4 and -1<y<17: continue
            w.add('d',d[R.integers(4)],(x,y,0),(0,0,R.normal(0,.35)))
    m=Man(w,x=0,y=7,yaw=0,walk=True,brief=True,v=1.0,res=.014); c=cam(w,((-6,-9,9.0),(0,30,1.5),44),((5,-5,13),(0,34,1),44),D)
    def u(t): m.at(t); c(t)
    return w,u
@shot(L0[18]-.12)
def s14(D):
    w=Cyber('violet',az=14,seed=20,L=150); w.street('grid',line=VI,gap=2.3); d=[doorm(w,i) for i in range(4)]; R=np.random.default_rng(5)
    for j in range(70):
        for s in(-1,1):
            for q in(0,1): w.add('d',d[(j+(s>0)*2+q)%4],(s*(1.9+q*2.3),j*2.6+q*.8,0),(0,0,rad(s*(56+R.normal(0,5)))))
    m=Man(w,x=0,y=4.0,yaw=0,walk=True,brief=True,wind=(-.4,-1),v=1.35)
    def u(t): m.at(t); y=1.35*t; w.look((.25*math.sin(t*.4),y-.4+.10*t,1.55+.03*t),(0,y+14,2.2),50)
    return w,u
@shot(L0[20]-.15,pops=True)
def s15(D):
    w=Cyber('red',az=-115,seed=21); w.street('grid',line=RD,gap=3); d=[doorm(w,i) for i in range(4)]; pos=[(-1.7,6.5,-1,14),(1.7,6.5,-1,-14)]; R=np.random.default_rng(1)
    for i in range(24): a=1.35+.085*i; r=1+i//6; pos.append((((i%6)-2.5)*(2.5+.5*r)+R.normal(0,.3),8.5+3.6*r+R.normal(0,.4),a,R.normal(0,16)))
    O=[(w.add('d',d[i%4],(x,y,-3),(0,0,rad(z))),a) for i,(x,y,a,z) in enumerate(pos)]; m=Man(w,x=0,y=0,yaw=0,poses=[STAND,dict(lean=9,head=42,legL=(6,3,12),legR=(6,3,12),armL=(0,3,5),armR=(0,3,5))],amt=.4); c=cam(w,((.35,-5.4,1.8),(0,7,2.0),46),((-.1,-6.4,2.2),(0,7,2.4),46),D)
    def u(t):
        m.k=int(t>2.3); m.at(t); q=q12(t)
        for o,a in O: k=max(0,min(1,(q-a)/.25)) if a>=0 else 1; o.location.z=-2.5*(1-k)+.12*math.sin(k*math.pi)
        c(t)
    return w,u
@shot(L0[21]-.2)
def s16(D):
    w=Cyber('neon',az=0,seed=22); w.street(); w.canyon(x0=23,seed=17,hmax=75); p=phone(w,70,(0,120,0),sink=2); m=Man(w,x=0,y=0,yaw=0,walk=True); w.traffic(8,(50,100),(10,40),60,6)
    def u(t): m.at(t); p.scroll(t+.2,1.9,.4); w.tick(t); y=m.p.y; w.look((.62-.06*t,y-4.0-.10*t,1.35),(0,120,28),47)
    return w,u
@shot(L0[24]-.2,cat=True)
def s17(D):
    w=Cyber('neon',az=118,seed=5,el=34,moon=7,moon_az=0,moon_el=17); w.street(z=-14); R=np.random.default_rng(8); I=[]
    for _ in range(150):
        x,y=R.uniform(-75,75),R.uniform(-25,190); 
        if (abs(x+14)<16 and 38<y<84) or (abs(x-15)<9 and 45<y<74) or (y<34 and abs(x)<18): continue
        I.append((x,y,R.uniform(6,11),R.uniform(6,11),R.uniform(10,21)+(max(0,y-90)*.25),-14))
    w.city(I,.5,3); w.skyline(r0=260,r1=900,gap=5,seed=6); a0=-122; C,PW=catobj(w,(-14,60,-13),a0,46); K=w.add('cuke',cucumber(),(15.5,58,-14),(0,0,0),48,w.cel('cuke',(.10,.80,.12),rim=1.1,spec=.8,glow=.10)); ch=chair(w,(0,-57,0)); slab(w,[((16,7,14),(0,-57,-7),0),((16.2,.14,.14),(0,-53.5,.0),1)],[w.panel('roof',(.075,.060,.16),2),w.neon('nC',CY,3)]); m=Man(w,dict(SIT,legL=(86,8,84),legR=(86,8,84),armL=(28,8,52),armR=(28,8,52)),0,-57,0,z=.62); P=[Burst(w,(9,50,22),140,16,14,.32,w.neon('spk',YL,3),i,g=18,spread=1.5,floor=-99) for i in range(5)]; c=cam(w,((0,-62.4,1.9),(0,60,22),43),((0,-61.4,1.8),(0,60,23),42),D)
    def u(t):
        q=q12(t); sw=[max(0,math.sin(2*math.pi*(q/1.15+f)))**3 for f in(0,.5)]; yw=a0+4*(sw[0]-sw[1]); C.rotation_euler=(0,0,rad(yw)); R_=Matrix.Rotation(rad(yw),3,'Z')
        for (o,s),k in zip(PW,sw): o.location=Vector((-14,60,-13))+R_@Vector((s*5.5,3.7+2.6*k,31)); o.rotation_euler=(rad(22-34*k),0,rad(a0+22-s*8))
        h=max(sw)**2; K.rotation_euler=(0,rad(3+9*h),rad(3*math.sin(q*5))); 
        for i,b in enumerate(P): b.at(q-.2875-i*1.15)
        m.at(t); w.tick(t); c(t)
    return w,u
# ================= SCENE 4 =================
@shot(L0[25]-.3)
def s18(D):
    w=Cyber('teal',az=-118,seed=24); w.street(); w.canyon(x0=36,seed=19,hmax=60); g=w.panel('gear',(.11,.10,.24),5); w.box((26,16,14),(0,104,3),mat=g); rt=[]; nc=[w.neon('nC',CY,2.8),w.neon('nM',MG,2.8),w.neon('nY',YL,2.4)]
    for i,(R,r,n) in enumerate(((31,2.6,40),(22.5,2.4,30),(14,2.2,20))):
        o=w.add('ax',None,(0,100,40)); bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=160,minor_segments=4,rotation=(rad(90),0,0)); q=bpy.context.object; q.data.materials.append(g); q.parent=o; bpy.ops.mesh.primitive_torus_add(major_radius=R-.1,minor_radius=.35,major_segments=160,minor_segments=6,rotation=(rad(90),0,0),location=(0,-r,0)); q=bpy.context.object; q.data.materials.append(nc[i]); q.parent=o
        for k in range(n): a=k*2*math.pi/n; b=w.box((r*2.1,r*1.5,r*1.3),((R+r*.9)*math.cos(a),0,(R+r*.9)*math.sin(a)),(0,-a,0),mat=nc[i] if k==0 else g); b.parent=o
        rt.append((o,(26,-40,62)[i]))
    w.add('hub',ball(5.2,4),(0,100,40),mat=w.neon('hub',OR,2.2)); H=w.s.objects['hub']; m=Man(w,STAND,0,8,0); stp=L0[26]+2.75-(L0[25]-.3); c=cam(w,((0,-6,1.5),(0,100,33),50),((0,-3,1.4),(0,100,35),50),D)
    def u(t):
        q=min(t,stp); a=q if q<stp-1.2 else (stp-1.2)+1.2*(1-(1-(q-stp+1.2)/1.2)**3)/3; jr=1.2*math.exp(-(t-stp)*6)*math.sin((t-stp)*28) if t>stp else 0
        for o,v in rt: o.rotation_euler=(0,rad(v*a+jr),0)
        f=1 if t<stp else (.25 if t>stp+.3 or math.sin(t*90)>0 else 1); H.color=(f,f,f,1); m.at(t); c(t)
    return w,u
@shot(L0[27]-.2)
def s19(D):
    w=Cyber('dawn',az=-110,seed=25,moon=0,el=30); w.street('water',refl=1.05); brainobj(w,(0,120,13),75,27,.12); w.skyline(r0=300,r1=1200,seed=7,hmin=20,hmax=110,sign=.1); m=Man(w,SIT,0,2,0,z=.35,amt=.2,face='smile'); w.box((3.2,1.6,.9),(0,1.9,-.25),mat=w.cel('rk',(.30,.24,.42))); c=cam(w,((0,-5.4,2.4),(0,120,19),46),((0,-4.6,2.2),(0,120,20),45),D)
    def u(t): m.at(t); c(t)
    return w,u
@shot(L0[28]-.2,rain=.5)
def s20(D):
    w=Cyber('neon',az=-150,seed=26,moon=5,moon_az=3,moon_el=15); w.street(); w.canyon(x0=9,seed=23,hmax=70); w.skyline(r0=420,gap=6); b=briefcase(w,(-.17,.1,-.02),(rad(-9),rad(5),rad(24))); m=Man(w,x=.12,y=1.6,yaw=-3,walk=True,v=1.15); c=cam(w,((.05,-1.55,.60),(0,6,.95),44),((.16,-1.85,.70),(0,6,1.15),44),D)
    def u(t): m.at(t); c(t)
    return w,u
@shot(L0[29]-.2)
def s21(D):
    w=Cyber('teal',az=165,seed=27,el=35); room(w,9); bed(w,(.9,.2,-.06),245); o,sc=lying(w,.008,'smile',(.9,.2,.88),yaw=245); c=cam(w,((1.15,-1.25,1.85),(.36,.46,1.14),40),((.95,-1.20,1.85),(.33,.46,1.14),38),D)
    def u(t): w.tick(t); q=(.7+.5*abs(math.sin(q12(t)*6)));sc.color=(q,q,q,1); o.color=(1,1,1,1); c(t)
    return w,u
@shot(L0[30]-.2)
def s22(D):
    w=Cyber('violet',az=-60,seed=28,stars=1.6,L=60000,hor=(.10,.05,.34)); w.street('grid',line=VI,gap=4); bed(w,(0,0,-.06),180); lying(w,.013,'open',(0,0,.88),180)
    def pl(N): P=N.new('ShaderNodeTexCoord').outputs['Object']; z=N.m('ADD',N.xyz(P)[2],N.m('MULTIPLY',N.noise(P,.0011,2),420)); f=N.m('FRACT',N.m('DIVIDE',z,900)); return w.celnodes(N,N.mix(N.m('GREATER_THAN',f,.55),(1.0,.22,.42),N.mix(N.m('GREATER_THAN',f,.30),(.42,.08,.62),(1.0,.50,.30))),rim=.7)
    C=(500,9000,4700); pr=w.add('planet',ball(2300,6),C,(rad(20),rad(-24),0),1,w.mat('pl',pl)); n=160; a=np.arange(n)*2*math.pi/n
    for r0,r1,cl in((3000,3700,CY),(3850,4100,MG),(4250,4900,VI)): V_=np.concatenate([np.stack([R*np.cos(a),R*np.sin(a),0*a],1) for R in(r0,r1)]); F=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]; w.add('ring',mesh('ring',V_,np.array(F)),C,(rad(20),rad(-24),0),1,w.neon(f'rg{r0}',cl,.75))
    c=cam(w,((0,-13,1.8),(0,60,20),54),((0,-15,2.5),(0,60,21.5),54),D)
    def u(t): c(t)
    return w,u
@shot(L0[31]-.2,lines=(0,9),rain=.4)
def s23(D):
    sl=.40; w=Cyber('neon',az=-150,seed=29,el=36); h=lambda x:-sl*x; g=mesh('slope',np.array([[-80,-30,h(-80)],[80,-30,h(80)],[80,9,h(80)],[-80,9,h(-80)]],float),np.array([[0,1,2,3]]),smooth=False)
    def rd_(N):
        P=N.xyz(N.new('ShaderNodeNewGeometry').outputs['Position']); ln=N.m('MULTIPLY',N.m('LESS_THAN',N.m('ABSOLUTE',N.m('ADD',N.m('ABSOLUTE',N.m('ADD',P[1],-.3)),-2.2)),.10),N.m('LESS_THAN',N.m('FRACT',N.m('DIVIDE',P[0],4)),.55)); pd=N.sm(.52,.54,N.noise(N.new('ShaderNodeNewGeometry').outputs['Position'],.5,2)); return N.emit(N.mix(ln,N.mix(pd,(.045,.030,.105),(.10,.030,.16)),(.95,.75,.10)),1)
    w.add('slope',g,mat=w.mat('road',rd_)); R=np.random.default_rng(3); I=[]; x=-60
    while x<70: a=R.uniform(7,13); I.append((x+a/2,16,a-.3,12,R.uniform(22,44),h(x+a)-8)); x+=a
    w.city(I,.95,6); ch=chair(w); mm=dict(SIT,lean=-10,head=-12,legL=(74,16,34),legR=(82,18,20),armL=(158,34,14),armR=(150,42,22)); m=Man(w,mm,amt=1,face='shock'); B=[Burst(w,(0,0,0),46,1.6,2.8,.022,w.neon('spk',OR,3.5),i,spread=.2,drift=(-2.2,0),floor=-99) for i in range(46)]; P0=[b.p.copy() for b in B]; v=5.6; x0=-10; X=lambda t:x0+v*t+.35*t*t
    for i,b in enumerate(B): b.t=i*.11; x=X(b.t); b.p=P0[i]+np.array([x-.2,0,h(x-.2)+.05]); b.v[:,0]+=v*.55
    tl=math.atan(sl)*.85
    def u(t):
        q=q12(t); x=X(q); hop=.38*max(0,math.sin(q*3.6))**2; z=h(x)+hop; yaw=-90+52*math.sin(q*1.3)+(0 if q<3 else 90*(q-3)); R_=Matrix.Rotation(tl+rad(5*math.sin(q*9)),4,'Y')@Matrix.Rotation(rad(yaw),4,'Z'); e=R_.to_euler(); ch.location=(x,0,z); ch.rotation_euler=e; p=R_@Vector((0,-.02,.60)); m.at(t,x+p.x,p.y,z+p.z,tuple(e))
        for b in B: b.at(q-b.t if q-b.t<.8 else -1)
        cx=X(t)+.5+.4*math.sin(t*.8); w.look((cx-1.0,-6.6,h(cx)+1.9),(X(t)+.30,0,h(X(t))+1.05),40,roll=-6)
    return w,u
# ================= SCENE 5 =================
@shot(L0[32]-.3)
def s24(D):
    w=Cyber('violet',az=-125,seed=30); w.street('grid',line=VI,gap=3); w.skyline(r0=130,r1=900,seed=8,hmin=20,hmax=120); r=bed(w,(-2.7,15,-.05),158); r.scale=(1.25,)*3; slab(w,[((4.4,5,.12),(-2.7,15,.0),0)],[w.neon('nY',YL,1.6)]); p=phone(w,32,(7.2,60,0),yaw=-6,sink=1); m=Man(w,STAND,0,0,0); c=cam(w,((0,-6.4,2.1),(.3,30,6.4),50),((0,-4.8,2.0),(.6,30,6.7),50),D)
    def u(t): m.at(t); p.scroll(t,1.5); c(t)
    return w,u
@shot(L0[34]-.2,dof=3)
def s25(D):
    w=Cyber('teal',az=150,seed=31,el=30,key=(1,1,1),r1=(.5,.5,.5),r2=(.5,.5,.5)); w.street(); w.canyon(x0=8,seed=31,hmax=60); m=Man(w,dict(STAND,head=10,armL=(30,-6,92),armR=(4,8,12)),0,0,176,amt=.2,res=.0075,face='open',tie=True); J=joints(dict(STAND,head=10,armL=(30,-6,92),armR=(4,8,12))); HL=J['hL']+J['hdL']*.10; a_=rad(176); hp=Vector((HL[0]*math.cos(a_)-HL[1]*math.sin(a_),HL[0]*math.sin(a_)+HL[1]*math.cos(a_),HL[2]+.03)); ph=w.add('ph',roundrect(.088,.17,.011,.011),hp,mat=w.cel('pb',(.05,.05,.10),rim=1)); ph.rotation_mode='QUATERNION'; ph.rotation_quaternion=(hp-Vector((0,0,1.62))).to_track_quat('Y','Z'); lg=w.add('lg',ball(.010,2),(0,.0065,.055),mat=w.neon('nW',WH,2)); lg.parent=ph; C=[(1,.30,.45),(.45,1,.55),(.70,.50,1.2),(1.1,.65,.25),(.35,1,1.15)]; c=cam(w,((.42,-1.62,1.42),(.0,0,1.52),31),((.24,-1.40,1.45),(.0,0,1.56),30),D)
    def u(t): q=(t+.55)/1.05; k=math.floor(q); f=float(ss(0,.22,q-k)); cl=lerp(np.array(C[(k-1)%5]),np.array(C[k%5]),f); m.o.color=(*cl,1); m.t.color=(*cl,1); m.at(t); c(t)
    return w,u
@shot(L0[35]-.1,lapse=True)
def s26(D):
    w=Cyber('neon',az=-120,seed=32); w.street(); w.skyline(r0=60,r1=800,seed=13,hmin=14,hmax=90,span=38); p=phone(w,9,(1.4,7.2,0),yaw=-6,sink=.4); m=Man(w,dict(lean=14,head=6,legL=(78,24,118),legR=(78,24,118),armL=(46,4,62),armR=(46,4,62),ground=0),.15,0,-14,z=.14,amt=.2); R=np.random.default_rng(4); K=[w.cel('cup',(.95,.28,.08)),w.cel('cup2',(.9,.9,.98)),w.cel('can',(.05,.65,.85))]; cups=[]
    for i in range(110):
        a=R.uniform(0,2*math.pi); r=.55+1.7*R.random()**.6; x,y=.15+r*math.cos(a),r*math.sin(a)*.8; lay=int(R.random()*(1+i/45)); cups.append((w.add('cup',cyl(.085,.19),(x,y,-3),(R.normal(0,.10),R.normal(0,.1),0),1,K[i%3]),.10+lay*.19,i/110))
    c=cam(w,((2.7,-5.6,1.6),(.1,3,2.4),48),((2.3,-5.2,1.7),(.1,3,2.4),48),D)
    def u(t):
        k=float(ss(0,D-.35,t)); a=k*3*2*math.pi; w.WV.outputs[0].default_value=float(ss(-.1,.5,math.sin(a-.6)))
        for o,z,g in cups: o.location.z=z if k>=g+.02 else -3
        m.at(t*3); p.scroll(t*3.2,.42,.2); c(t)
    return w,u
@shot(L0[36]-.15)
def s27(D):
    w=Cyber('neon',az=0,seed=33,L=150); w.street('grid',line=MG,gap=3); s=[]
    for j in range(16):
        for q in(-1,1): s.append(phone(w,15,(q*7.2,4+j*8.5,0),yaw=-q*52,sink=.6))
    m=Man(w,x=0,y=3.5,yaw=0,walk=True,wind=(-.4,-1))
    def u(t): m.at(t); s[0].scroll(t+.3,.8,.25); y=1.38*t; w.look((0,y-3.0-.1*t,1.5),(0,y+40,5.8),52)
    return w,u
@shot(L0[37]-.2)
def s28(D):
    w=Cyber('violet',az=0,seed=34); w.street(); w.canyon(x0=38,seed=29,hmax=60); p=phone(w,70,(0,120,0),sink=3); P=[animemesh(dict(STAND,head=a,armL=(34,-6,88),armR=(4,6,10)),.017) for a in(22,28,34)]; [w.clone(q) for q in P]; R=np.random.default_rng(3)
    for j in range(24):
        for i in range(-13,14):
            if j==0 and i==0: continue
            w.add('c',P[R.integers(3)],(i*2.3+(j%2)*1.15+R.normal(0,.12),2.5*j+R.normal(0,.12),0),(0,0,R.normal(0,.05)))
    m=Man(w,dict(STAND,head=24,armL=(34,-6,88)),0,0,0,amt=.4)
    def u(t): k=float(ss(0,D*1.15,t)); m.at(t); p.scroll(t,1.3); w.look((0,lerp(-3.4,-16,k),lerp(1.9,8.5,k)),(0,lerp(60,95,k),lerp(14,20,k)),lerp(46,48,k))
    return w,u
# ================= SCENE 6 =================
@shot(L0[38]-.35,rain=1)
def s29(D):
    w=Cyber('teal',az=20,seed=35,L=260); w.street(); w.canyon(x0=9,y0=0,seed=37,hmin=45,hmax=130,sign=1.0); w.skyline(r0=420); cyc=[animemesh(walkpose(i/12,brief=True),.018) for i in range(12)]; [w.clone(q) for q in cyc]; R=np.random.default_rng(9); F=[]
    for j in range(60):
        for q in(-1,0,1): F.append((w.add('w',cyc[0]),q*2.3+R.normal(0,.15),-2+j*2.6+R.normal(0,.3),R.uniform(0,12)))
    w.traffic(12,(40,160),(16,60),70,8); c=cam(w,((0,-12,5.2),(0,80,24),52),((0,-9,4.4),(0,80,26),52),D)
    def u(t):
        q=q12(t)
        for o,x,y,f in F: yy=y+1.3*q; o.location=(x,yy,0); o.data=cyc[int(f+q*1.3/1.45*12)%12]
        w.tick(t); c(t)
    return w,u
@shot(L0[39]-.2)
def s30(D):
    w=Cyber('neon',az=-150,seed=36,L=520); w.street('grid',line=VI,gap=5); w.skyline(r0=200,r1=900,seed=15,gap=4); st=w.cel('sr',(.10,.080,.22),rim=.2); ed=w.neon('nC',CY,2.0); n=170; rs,rn=.42,.62; W=7.0
    B=[((W,rn+.02,rs*(1+min(i,5))),(0,20+i*rn,rs*(i+.5)-rs*min(i,5)/2),0) for i in range(n)]+[((W,.05,.05),(0,20+i*rn-rn/2,rs*(i+1)),1) for i in range(n)]; w.add('st',withm(boxes(B),st,ed)); w.box((W*.7,3,60),(0,20+n*rn*.42,rs*n*.42-31),mat=st); w.box((W*.7,3,90),(0,20+n*rn*.8,rs*n*.8-46.5),mat=st); more=text3d(w,'LAGI' if BM else 'MORE',8,.8,w.neon('nM',MG,3),(0,20+n*rn+4,rs*n+3))
    cl=[]; 
    for i in range(12): a=2*math.pi*i/12; f=lambda p:(24+30*math.sin(p),3,28+34*max(0,math.sin(p+1.2))); cl.append(animemesh(dict(lean=12,head=4,legL=f(a),legR=f(a+math.pi),armL=(-18*math.sin(a),7,16),armR=(18*math.sin(a),7,16)),.017))
    [w.clone(q) for q in cl]; R=np.random.default_rng(4); F=[(w.add('c',cl[0]),R.uniform(-2.7,2.7),R.uniform(0,n-6),R.uniform(0,12)) for _ in range(130)]; c=cam(w,((-6.5,-6,2.0),(-.5,60,29),54),((-3.0,-2,2.6),(-.3,60,33),54),D)
    def u(t):
        tt=q12(t)
        for o,x,i,f in F: q=(i+1.55*tt)%(n-4); k=math.floor(q); e=q-k; o.location=(x,20+q*rn-.1,rs*(k+1)+rs*float(ss(.35,1,e))-.02); o.data=cl[int(f+tt*1.55/2*12)%12]
        c(t)
    return w,u
LEDGE=dict(lean=-9,head=-4,legL=(80,10,74),legR=(76,10,60),armL=(-34,16,4),armR=(-34,16,4),ground=0)
def sitscene(D,mood,a,b,face='open',**k):
    w=Cyber(mood,seed=37,**k); w.street('plain',z=-60); w.skyline(r0=110,r1=1000,z0=-60,seed=18,hmin=20,hmax=90,span=46,gap=k.get('gp',0),sign=.4); slab(w,[((60,12,60),(0,-5.75,-30),0),((60,.5,.35),(0,0.0,.17),0),((60,.08,.08),(0,.28,.30),1)],[w.panel('roof',(.080,.065,.17),2.4),w.neon('nM',MG,2.8)]); w.traffic(8,(50,150),(-12,24),110,9); m=Man(w,LEDGE,0,-.02,0,z=.45,wind=(-1,.05),amt=.7,face=face); c=cam(w,a,b,D)
    def u(t): m.at(t); w.tick(t); c(t)
    return w,u
@shot(L0[40]-.2)
def s31(D): return sitscene(D,'violet',((1.6,-4.3,1.35),(.38,.6,1.75),42),((1.3,-5.0,1.6),(.35,.6,1.9),42),az=-120,moon=4.2,moon_az=-8,moon_el=11)
@shot(L0[41]-.25,dof=4)
def s32(D):
    w=Cyber('dawn',az=-155,seed=38,el=26,moon=0); w.street('plain',z=-60); w.skyline(r0=90,r1=900,z0=-60,seed=22,hmin=10,hmax=70,span=48,sign=.3); m=Man(w,dict(STAND,head=-4),0,0,150,wind=(-1,.3),amt=.8,res=.0075,face='smile'); c=cam(w,((.10,-1.95,1.50),(.05,0,1.56),29),((-.12,-1.75,1.52),(.05,0,1.58),27),D)
    def u(t): m.at(t); c(t)
    return w,u
@shot(L0[43]-.2)
def s33(D): return sitscene(D,'dawn',((0,-15,2.6),(0,40,8.6),33),((0,-12.5,2.6),(0,40,8.2),32),face='smile',az=-130,moon=6.6,moon_az=0,moon_el=7.6,gp=6)
@shot(L0[44]-.35)
def s34(D):
    w=Cyber('dawn',az=-135,seed=9,el=30); rooftop_pool(w); w.skyline(r0=170,r1=900,z0=-60,seed=12,hmin=20,hmax=90,sign=.4); C,PW=catobj(w,(-7,84,-14),168,48); R=Matrix.Rotation(rad(168),3,'Z')
    for o,s in PW: o.location=Vector((-7,84,-14))+R@Vector((s*5.7,3.9,32.6)); o.rotation_euler=(rad(-38),0,rad(168-s*8))
    m=Man(w,dict(STAR,ground=1,head=2,legL=(2,6,3),legR=(0,7,2),armL=(6,74,6),armR=(6,78,4)),2.9,11,90,z=4.74,wind=(-1,-.2),amt=.8,face='smile'); c=cam(w,((-2.4,-5.0,1.6),(1.0,20,7.6),54),((-1.6,-3.6,1.6),(1.1,20,7.2),52),D)
    def u(t): m.at(t); w.tv.outputs[0].default_value=q12(t); c(t)
    return w,u
@shot(L0[46]-.3,lines=(.9,2.05),hits=[2.07])
def s35(D):
    w=Cyber('dawn',az=-135,seed=9,el=30); rooftop_pool(w); w.skyline(r0=170,r1=900,z0=-60,seed=12,hmin=20,hmax=90,sign=.4); m=Man(w,dict(STAR,armL=(6,86,4),armR=(4,88,4),legL=(-4,26,10),legR=(-6,28,6)),wind=(0,0),amt=0,face='smile'); t0=2.05; f=splash(w,-.6,11,t0,1.3,5); c=cam(w,((-1.6,-2.2,1.5),(1.0,11,4.0),52),((-1.3,-1.4,1.3),(-.1,11,2.2),52),D)
    def u(t):
        q=q12(t); k=max(0,(q-.25))/(t0-.25); x=2.9-3.5*k; z=5.67+2.3*k*1.2-(5.75+2.76)*k*k if q>.25 else 5.67; a=-float(ss(0,.75,k))*88
        m.at(t,x,11,z,(rad(a),0,rad(90))) if q<t0+.02 else m.at(t,0,11,-29)
        w.tv.outputs[0].default_value=q; f(q); c(t)
    return w,u
@shot(L0[46]+2.85)
def s36(D):
    w=Cyber('dawn',az=-135,seed=9,el=42); rooftop_pool(w); P=dict(STAR,armL=(6,80,8),armR=(4,84,10),legL=(4,22,8),legR=(-2,26,4)); me=animemesh(P,.010); w.dress(me,'smile'); o=w.add('fl',me); bpy.ops.mesh.primitive_torus_add(major_radius=.47,minor_radius=.17,major_segments=64,minor_segments=24); r=bpy.context.object; bpy.ops.object.shade_smooth()
    def b(N): p=N.xyz(N.new('ShaderNodeTexCoord').outputs['Object']); a=N.m('ARCTAN2',p[1],p[0]); s=N.sm(-.02,.02,N.m('SINE',N.m('MULTIPLY',a,6))); return w.celnodes(N,N.mix(s,(1.0,.06,.35),(.95,.95,1)),rim=.4)
    r.data.materials.append(w.mat('float',b)); tm=w.tie()
    def u(t):
        q=q12(t); k=float(ss(0,D,t*.92+.1)); a=rad(24+9*q); bob=.02*math.sin(q*2); M=Matrix.Translation((0,0,.14))@Matrix.Translation((0,11,.12+bob))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(rad(90),4,'X'); o.matrix_world=M@Matrix.Translation((0,0,-.16)); r.location=(0,11,-.02+bob); r.rotation_euler=(0,0,a); v,f=tiegeo(me['neck'],me['fw'],me['up'],(0,0),q,0,L=.5); setverts(tm,v,f); tm.matrix_world=o.matrix_world; w.tv.outputs[0].default_value=q; H=lerp(6.0,40,k**1.5); w.look((0,11-.02*H,H),(0,11+.045*H,0),46)
    return w,u
SH.sort(key=lambda q:q[0]); FPS=24; TOTAL=int(END*FPS); STARTS=[round(a*FPS) for a,_ in SH]+[TOTAL]; FX=[FXD[f.__name__] for _,f in SH]
