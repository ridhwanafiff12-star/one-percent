# Cyberpunk-anime toolkit on top of ../little_stupid/lib.py: cel shading, neon city, wet streets, holograms, anime character, ink + bloom finish.
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','little_stupid'))
import lib; from lib import *
import cv2; from PIL import Image,ImageDraw,ImageFont,ImageFilter
CY=(.02,.75,1.0); MG=(1.0,.03,.42); YL=(1.0,.72,.02); VI=(.32,.05,.95); GR=(.10,1.0,.32); OR=(1.0,.25,.03); WH=(.9,.95,1.0); RD=(1.0,.03,.04)
# scene-linear palettes: zen/mid/hor = sky, haze = distance fog, key = light colour, amb = shadow tint, r1/r2 = rims
MOODS={
 'neon':  dict(zen=(.010,.008,.060),mid=(.075,.016,.200),hor=(.72,.050,.34),haze=(.20,.030,.24),key=(1.0,.80,.92),amb=(.24,.17,.52),r1=MG,r2=CY,el=42,L=420,cloud=(.20,.035,.30),moon=(1.0,.86,.95)),
 'teal':  dict(zen=(.004,.022,.050),mid=(.010,.085,.150),hor=(.04,.50,.52),haze=(.020,.150,.200),key=(.80,1.0,.96),amb=(.14,.27,.50),r1=MG,r2=CY,el=45,L=420,cloud=(.02,.16,.22),moon=(.80,1,.95)),
 'red':   dict(zen=(.020,.004,.030),mid=(.150,.010,.050),hor=(.95,.085,.040),haze=(.26,.022,.050),key=(1.0,.72,.60),amb=(.36,.12,.32),r1=RD,r2=OR,el=38,L=380,cloud=(.32,.025,.05),moon=(1,.55,.32)),
 'violet':dict(zen=(.012,.006,.080),mid=(.070,.025,.300),hor=(.30,.10,.80),haze=(.085,.035,.300),key=(.86,.84,1.0),amb=(.20,.17,.56),r1=MG,r2=CY,el=48,L=360,cloud=(.12,.05,.42),moon=(.85,.85,1)),
 'dawn':  dict(zen=(.050,.110,.420),mid=(.46,.24,.56),hor=(1.0,.52,.24),haze=(.62,.32,.40),key=(1.0,.88,.70),amb=(.44,.30,.60),r1=(1,.42,.16),r2=(.35,.65,1),el=26,L=700,cloud=(1.0,.50,.46),moon=(1,.92,.70)),
}
def rgb(h): h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
# ---------- anime person ----------
def _anime(o,res,wind):
    "0 jacket 1 skin 2 trousers 3 shoes 4 shirt 5 hair 6 neon trim"
    J=joints(o); J['hd']=J['hd']+J['hu']*.020; [J.__setitem__(k+n,J[k+n]-np.array([1.,0,0])*sg*.020) for n,sg in(('L',-1),('R',1)) for k in 'seh']; pts=np.array([J[k] for k in('pel','hL','hR','fL','fR','kL','kR','eL','eR','nk')]); W=np.array([wind[0],wind[1],0.]); lo=pts.min(0)-.24; hi=pts.max(0)+.24; P,ax=grid(lo,hi,res)
    up,fw=J['up'],J['fw']; X=np.array([1.,0,0]); A=(X,fw,up); pel=J['pel']; dot=lambda v,c:(P[0]-c[0])*v[0]+(P[1]-c[1])*v[1]+(P[2]-c[2])*v[2]
    tor=sun_([ell(P,J['ch'],(.150,.100,.21),A),caps(P,pel+up*.06,J['ch'],.105,.118),caps(P,J['sL']*.93+J['sR']*.07,J['sR']*.93+J['sL']*.07,.054)],.06); jk=tor-.018
    for n in'LR':
        s=J['s'+n]; e=J['e'+n]; h=J['h'+n]; d=(h-e)/np.linalg.norm(h-e); jk=smin(jk,caps(P,s,e,.056,.053),.03); jk=smin(jk,np.maximum(caps(P,e,h+d*.05,.058,.066),dot(d,h)+.020),.02)
    hemz=dot(up,pel); sk=np.maximum(caps(P,pel-up*.16,pel+up*.12,.148,.122),-(hemz+.055)); jk=smin(jk,sk,.03); jk=np.maximum(jk,-(hemz+.055)); jk=jk+.0035*np.sin(P[2]*46+P[0]*16+2*np.sin(P[1]*18))
    q=[P[i]-J['nk'][i] for i in range(3)]; al=q[0]*up[0]+q[1]*up[1]+q[2]*up[2]; rd=np.sqrt(np.maximum(q[0]**2+q[1]**2+q[2]**2-al**2,0)); fl=q[0]*fw[0]+q[1]*fw[1]+q[2]*fw[2]
    col=np.maximum(np.abs(rd-.082+.05*al)-.013,np.abs(al+.004+.22*fl)-.060); jk=smin(jk,col,.012); opn=np.maximum(np.abs(dot(X,pel))-.030-.09*np.clip((dot(up,pel)-.20)/.36,0,1),-dot(fw,J['ch'])); jk=np.maximum(jk,-opn)
    shirt=np.minimum(tor,np.maximum(np.abs(rd-.056)-.007,np.abs(al+.010+.12*fl)-.034)); shirt=np.maximum(shirt,-(hemz+.03))
    trs=np.minimum(*[smin(caps(P,J['i'+n],J['k'+n],.080,.058),caps(P,J['k'+n],J['f'+n],.058,.050),.03) for n in'LR']); trs=smin(trs,caps(P,pel-X*.05,pel+X*.05,.098),.03); trs=trs+.003*np.sin(P[2]*50+P[0]*30); sh=[]; sole=[]
    for n in'LR':
        f=J['f'+n]; t=J['ft'+n]; dr=np.array([0,math.cos(t),math.sin(t)]); u=np.array([0,-math.sin(t),math.cos(t)]); b=smin(caps(P,f-u*.022-dr*.03,f-u*.036+dr*.16,.050,.040),caps(P,f+u*.03,f-u*.02,.058),.03); b=np.maximum(b,-(dot(u,f)+.072)); sh.append(b); sole.append(np.maximum(b-.006,np.abs(dot(u,f)+.060)-.010))
    hds=[]
    for n in'LR':
        hd=J['hd'+n]; w0=J['h'+n]; cr=np.cross(hd,X); cr=cr if cr[1]>0 else -cr; hds.append(sun_([ell(P,w0+hd*.035,(.022,.036,.050),(X,cr,hd)),caps(P,w0+hd*.07+cr*.012,w0+hd*.135+cr*.016,.014,.008),caps(P,w0+hd*.07-cr*.014,w0+hd*.13-cr*.012,.014,.008),caps(P,w0+hd*.01+cr*.02,w0+hd*.065+cr*.055,.012,.008)],.012))
    hh=J['hu']; hf=np.cross(hh,X); hf=-hf if hf@fw<0 else hf; HA=(X,hf,hh); c=J['hd']; skin=np.minimum(np.minimum(*hds),caps(P,J['nk']-up*.06,c-hh*.05-hf*.012,.041,.038))
    trim=np.minimum(*[np.maximum(jk-.004,np.abs(np.sqrt(np.maximum(dot(X,J['s'+n])**2+dot(up,J['s'+n])**2,0))-.0)-.0+9) for n in'LR'])*0+9
    trim=np.minimum(np.minimum(*sole),np.maximum(jk-.004,np.abs(hemz+.030)-.007))
    for n in'LR': s=J['s'+n]; e=J['e'+n]; d=(e-s)/np.linalg.norm(e-s); trim=np.minimum(trim,np.maximum(jk-.004,np.abs(dot(d,s)-.17)-.007)*1.0+np.where(np.abs(dot(d,s))<.3,0,9)+np.where(np.sqrt((P[0]-s[0]-d[0]*.17)**2+(P[1]-s[1]-d[1]*.17)**2+(P[2]-s[2]-d[2]*.17)**2)<.11,0,9))
    VV,FF,MI,UV=[],[],[],[]; k=0
    def add(d,a,r,i,uv=None):
        nonlocal k
        if d.min()>=0: return
        d=np.pad(d,1,constant_values=.05); v,f=surf(d,[q[:1]-r for q in a],r); VV.append(v); FF.append(f+k); MI.append(np.full(len(f),i)); UV.append(uv(v) if uv else np.full((len(v),2),-1.)); k+=len(v)
    for i,d in((0,jk),(1,skin),(2,trs),(3,np.minimum(*sh)),(4,shirt),(6,trim),(7,caps(P,J['nk']+fw*.066-up*.002,J['nk']+fw*.078-up*.040,.021,.013))): add(d,ax,res,i)
    # head on its own finer grid
    r=min(res*.62,.0085); P,ax=grid(c-.27,c+.27,r); e=lambda a,b:ell(P,c+X*a[0]+hf*a[1]+hh*a[2],b,HA); pt=lambda a:c+X*a[0]+hf*a[1]+hh*a[2]; dot=lambda v,cc:(P[0]-cc[0])*v[0]+(P[1]-cc[1])*v[1]+(P[2]-cc[2])*v[2]
    head=sun_([e((0,-.006,.030),(.094,.104,.098)),e((0,.026,-.040),(.069,.074,.068)),e((0,.052,-.094),(.022,.026,.022))],.050); head=smin(head,e((0,.101,-.034),(.006,.012,.009)),.014)
    for s in(-1,1): head=smin(head,e((.093*s,-.006,-.016),(.010,.020,.030)),.008)
    zf=dot(hh,c); yf=dot(hf,c); xf=dot(X,c); cap=e((0,-.014,.034),(.110,.122,.116)); hair=np.maximum(cap,-np.maximum(np.maximum(yf-.020+.35*np.abs(xf),0-zf*0),zf*0-1)*0+np.where(True,np.minimum(yf-.012-.55*np.clip(zf-.045,0,1),.066-zf),0))
    sp=[]
    def spike(b_,m_,t_,r): sp.append(np.minimum(caps(P,pt(b_),pt(m_),r,r*.72),caps(P,pt(m_),pt(t_),r*.72,.0015)))
    # fringe: overlapping wedges swept to one side
    for x0,x1,zt,rr in((-.080,-.108,-.030,.030),(-.058,-.070,.020,.032),(-.030,-.036,.004,.031),(.000,.006,.022,.032),(.030,.046,.000,.031),(.058,.080,.018,.031),(.082,.110,-.036,.030)): y=.100*math.sqrt(max(0,1-(x0/.115)**2)); spike((x0*.75,y*.60,.112),(x0*1.0,y*1.02,.074),(x1,y*1.12+.004,zt),rr)
    # crown: big swept spikes
    for x,y,z,X1,Y1,Z1,rr in((-.055,.030,.095,-.120,.050,.200,.050),(-.015,.045,.108,-.030,.075,.232,.052),(.030,.040,.106,.070,.070,.222,.052),(.065,.015,.090,.150,.030,.182,.048),(-.075,-.020,.075,-.175,-.030,.150,.050),(.080,-.030,.070,.185,-.050,.120,.050),(-.030,-.040,.105,-.070,-.090,.225,.056),(.030,-.050,.100,.075,-.115,.205,.056),(0,-.085,.070,.010,-.190,.140,.060)): spike((x*.6,y*.6,z*.7),((x+X1)*.5,(y+Y1)*.5,(z+Z1)*.5-.006),(X1,Y1,Z1),rr)
    # sides and nape
    for a,l in((78,.085),(104,.135),(132,.125),(160,.140),(188,.130),(214,.142),(240,.125),(256,.132),(282,.085)): x=.104*math.sin(rad(a)); y=.110*math.cos(rad(a)); spike((x*.75,y*.75,.040),(x*1.08,y*1.06,-.035),(x*1.20,y*1.16-.006,-l),.040)
    hair=smin(hair,sun_(sp,.004),.010); HS=1.12; k0=len(VV); add(hair,ax,r,5)
    def fuv(v): q=v-c; x=q@X; y=q@hf; z=q@hh; u=np.stack([x/.24+.5,z/.24+.5],1); u[y<.02]=-1; return u
    add(head,ax,r,1,fuv); ear=np.minimum(*[np.maximum(np.sqrt((yf+.004)**2+(zf+.012)**2)-.026,np.abs(xf-.104*s)-.010) for s in(-1,1)]); add(ear,ax,r,6); VV[k0:]=[c+(v-c)*HS for v in VV[k0:]]
    return [np.concatenate(q) for q in(VV,FF,MI,UV)]+[J]
import hashlib,inspect
def animemesh(o,res=.012,wind=(0,0)):
    k=hashlib.md5((repr(sorted(o.items()))+f'{res}{tuple(round(float(x),3) for x in wind)}'+inspect.getsource(_anime)+inspect.getsource(joints)).encode()).hexdigest(); p=S+f'cache/a_{k}.npz'; os.makedirs(S+'cache',exist_ok=True)
    if not os.path.exists(p): V,F,M,U,J=_anime(o,res,wind); q=p+f'.{os.getpid()}.npz'; np.savez(q,V=V.astype(np.float32),F=F.astype(np.int32),M=M.astype(np.int8),U=U.astype(np.float32),n=J['nk']+J['fw']*.058+J['up']*.016,fw=J['fw'],up=J['up'],hd=J['hd'],hu=J['hu'],hL=J['hL'],hR=J['hR']); os.replace(q,p)
    z=np.load(p); me=mesh('person',z['V'],z['F'],mi=z['M'],uv=z['U'])
    for a,b in(('neck','n'),('fw','fw'),('up','up'),('hd','hd'),('hu','hu'),('hL','hL'),('hR','hR')): me[a]=z[b].tolist()
    return me
def facetex(kind):
    "original anime face, drawn big and used as a decal"
    p=S+f'face5_{kind}.png'
    if os.path.exists(p): return p
    n=2048; im=Image.new('RGBA',(n,n),(210,140,130,0)); d=ImageDraw.Draw(im); C=lambda x,z:((x/.24+.5)*n,(.5-z/.24)*n); K=(26,14,38,255); sc=n/.24
    def poly(pts,f): d.polygon([C(*p) for p in pts],fill=f)
    def line(pts,w,f=K): d.line([C(*p) for p in pts],fill=f,width=int(w*sc),joint='curve'); [d.ellipse((C(*p)[0]-w*sc/2,C(*p)[1]-w*sc/2,C(*p)[0]+w*sc/2,C(*p)[1]+w*sc/2),fill=f) for p in(pts[0],pts[-1])]
    def arc(cx,cz,rx,rz,a,b,k=24): return [(cx+rx*math.cos(rad(t)),cz+rz*math.sin(rad(t))) for t in np.linspace(a,b,k)]
    for s in(-1,1):
        cx,cz=.0375*s,-.010
        if kind in('open','tired','shock'):
            h={'open':.0215,'tired':.0135,'shock':.0245}[kind]; w=.0205; top=arc(cx,cz,w,h,180,0); bot=arc(cx,cz,w*.92,.0185,0,-180); m=Image.new('L',(n,n),0); md=ImageDraw.Draw(m); md.polygon([C(*p) for p in top+bot],fill=255); e=Image.new('RGBA',(n,n),(250,250,255,255)); ed=ImageDraw.Draw(e); r=.0165 if kind!='shock' else .0095; ix=cx-.0012*s; el=lambda x,z,a,b,f:ed.ellipse((*C(x-a,z+b),*C(x+a,z-b)),fill=f)
            el(ix,cz,r,r*1.22,(18,30,70,255)); el(ix,cz-.003,r*.86,r*1.0,(10,120,190,255)); el(ix,cz-.007,r*.66,r*.62,(60,235,240,255)); el(ix,cz+.001,r*.40,r*.55,(12,12,40,255)); el(ix-.0055,cz+.0075,r*.34,r*.34,(255,255,255,255)); el(ix+.006,cz-.009,r*.18,r*.18,(255,190,240,255)); ed.polygon([C(*p) for p in arc(cx,cz+.002,w,h,180,0)+arc(cx,cz-.004,w,h,0,180)],fill=(120,120,175,110)) if 0 else None
            im.paste(e,(0,0),m); line(arc(cx,cz,w,h,176,4),.0046); line([(cx+s*w*.98,cz+.003),(cx+s*(w+.007),cz+.0085)],.0030); line(arc(cx,cz,w*.80,.0185,-55,-125),.0016,(90,40,70,255))
            if kind=='tired': line(arc(cx,cz-.024,w*.75,.004,200,340),.0016,(170,95,120,255)); line(arc(cx,cz+.018,w*.95,.004,160,20),.0014,(120,60,80,255))
            by=cz+{'open':.034,'tired':.033,'shock':.041}[kind]; t=-.004 if kind=='tired' else .002; line([(cx-s*.016,by+t*-1),(cx+s*.002,by+.0035),(cx+s*.019,by-.002+t)],.0036)
        if kind=='smile': line(arc(cx,cz-.006,.0195,.0145,168,12),.0046); line([(cx-s*.015,cz+.029),(cx+s*.002,cz+.034),(cx+s*.018,cz+.029)],.0034); d.ellipse((*C(cx+s*.008-.012,cz-.0215),*C(cx+s*.008+.012,cz-.0315)),fill=(255,120,130,130))
        if kind=='dizzy':
            q=[(cx+(.003+.0145*t)*math.cos(t*15.5*s),cz+(.003+.0145*t)*math.sin(t*15.5*s)) for t in np.linspace(0,1,90)]; line(q,.0030); line([(cx-s*.016,cz+.032),(cx+s*.016,cz+.026)],.0034)
    mz=-.066
    if kind in('open','tired'): line([(-.009,mz),(0,mz+(.0012 if kind=='open' else .0022)),(.009,mz-(.0 if kind=='open' else .001))],.0022)
    if kind=='smile': line(arc(0,mz+.008,.017,.0125,202,338),.0026)
    if kind=='shock': d.ellipse((*C(-.0075,mz+.010),*C(.0075,mz-.011)),fill=(120,25,50,255),outline=K,width=int(.0022*sc))
    if kind=='dizzy': line([(-.017+i*.0068,mz+(.0032 if i%2 else -.0032)) for i in range(6)],.0024)
    line([(.0015,-.038),(.0045,-.044)],.0016,(170,80,90,255)); im=im.filter(ImageFilter.GaussianBlur(1.2)); im.save(p+f'{os.getpid()}.png'); os.replace(p+f'{os.getpid()}.png',p); return p
# ---------- neon sign atlas ----------
SIGNS=['NOODLE','眠り','24H','夢','RELAX','脳','PIXEL','休憩','HOTEL','ラーメン','ZZZ','ネコ','電気','NEON','お茶','SCROLL']
def signs():
    p=S+'signs4.png'
    if os.path.exists(p): return p
    c=[(255,40,140),(0,225,255),(255,215,0),(150,80,255),(60,255,130),(255,110,30)]; im=Image.new('RGB',(16*192,1024),(8,4,20)); d=ImageDraw.Draw(im); B='/usr/share/fonts/opentype/inter/Inter-Black.otf'
    for i,t in enumerate(SIGNS):
        x=i*192; a,b=c[i%6],c[(i+2)%6]; inv=i%3==0; d.rectangle((x+6,6,x+185,1017),fill=a if inv else (14,8,34),outline=b if inv else a,width=9); q=t.replace(' ',''); h=min(150,980//len(q)); f=ImageFont.truetype(B if ord(q[0])<256 else '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf',int(h*(.98 if ord(q[0])<256 else 1.12)))
        for k,ch in enumerate(q): d.text((x+96,512+(k-(len(q)-1)/2)*h),ch,font=f,fill=(14,6,30) if inv else a,anchor='mm',stroke_width=0 if ord(q[0])<256 else 4,stroke_fill=(14,6,30) if inv else a)
    im.save(p+f'{os.getpid()}.png'); os.replace(p+f'{os.getpid()}.png',p); return p
def skybake():
    p=S+'skynoise.exr'
    if os.path.exists(p): return p
    import subprocess
    code='''
import bpy,sys,math; sys.path.insert(0,sys.argv[1]); from lib import NT; import addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=1; s.cycles.use_denoising=False; s.view_settings.view_transform='Raw'; s.cycles.pixel_filter_type='BOX'
W=bpy.data.worlds.new('W'); s.world=W; W.use_nodes=True; N=NT(W.node_tree); N.n.clear(); d=N.v('NORMALIZE',N.new('ShaderNodeTexCoord').outputs['Generated']); P=N.v('MULTIPLY',d,(2.6,2.6,9.5)); c=N.new('ShaderNodeCombineXYZ'); N.put(c.inputs[0],N.noise(P,1.7,5,.52)); N.put(c.inputs[1],N.noise(N.v('ADD',P,(0,0,.22)),1.7,5,.52)); N.put(c.inputs[2],N.noise(d,9,3,.5))
o=N.new('ShaderNodeOutputWorld'); b=N.new('ShaderNodeBackground'); N.put(b.inputs[0],c.outputs[0]); N.l.new(b.outputs[0],o.inputs[0]); cd=bpy.data.cameras.new('c'); cd.type='PANO'; cd.panorama_type='EQUIRECTANGULAR'; ob=bpy.data.objects.new('c',cd); s.collection.objects.link(ob); s.camera=ob; ob.rotation_euler=(math.pi/2,0,-math.pi/2)
r=s.render; r.resolution_x,r.resolution_y=6144,3072; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.filepath=sys.argv[2]; bpy.ops.render.render(write_still=True)
'''
    subprocess.run([sys.executable,'-c',code,os.path.dirname(lib.__file__),S+'skynoise_tmp.exr'],check=True,stdout=subprocess.DEVNULL); os.replace(S+'skynoise_tmp.exr',p); return p
class Cyber(World):
    def __init__(w,mood='neon',az=0,seed=1,moon=0,moon_az=None,moon_el=14,samples=2,res=(1080,1920),stars=.8,rain=0,**over):
        bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); w.s=s=bpy.context.scene; w.M=dict(MOODS[mood],**over); w.az=az; w.rng=np.random.default_rng(seed); w.seed=seed; w.mats={}; w.cars=[]; w.veils=[]; w.rain=rain; w.blink=[]; w.h=lambda x,y:(0. if np.ndim(x)==0 and np.ndim(y)==0 else np.zeros(np.broadcast(x,y).shape))
        s.render.engine='CYCLES'; c=s.cycles; c.samples=samples; c.use_adaptive_sampling=False; c.use_denoising=False; c.max_bounces=2; c.diffuse_bounces=0; c.glossy_bounces=1; c.transmission_bounces=0; c.transparent_max_bounces=10; c.use_light_tree=False; c.light_sampling_threshold=0; c.caustics_reflective=c.caustics_refractive=False; c.pixel_filter_type='BLACKMAN_HARRIS'; c.filter_width=1.3
        r=s.render; r.use_persistent_data=True; r.resolution_x,r.resolution_y=res; r.resolution_percentage=100; r.use_compositing=False; r.use_sequencer=False; r.film_transparent=False; s.view_settings.view_transform='Raw'; r.image_settings.media_type='MULTI_LAYER_IMAGE'; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='NONE'; vl=s.view_layers[0]; vl.use_pass_z=True; vl.use_pass_normal=True
        el,a=rad(w.M['el']),rad(az); w.sd=Vector((math.sin(a)*math.cos(el),math.cos(a)*math.cos(el),math.sin(el))); L=bpy.data.lights.new('sun','SUN'); L.energy=5.35; L.color=w.M['key']; L.angle=0; w.sun=w.add('sun',L); w.sun.rotation_euler=w.sd.to_track_quat('Z','Y').to_euler()
        ma=rad(az if moon_az is None else moon_az); me=rad(moon_el); w.md=(math.sin(ma)*math.cos(me),math.cos(ma)*math.cos(me),math.sin(me)); w._sky(moon,stars); s.world.cycles.sampling_method='NONE'; cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_end=30000; cd.clip_start=.02; w.cam=w.add('cam',cd); s.camera=w.cam
    def skycol(w,N,z): return N.mix(N.sm(.0,.13,z),w.M['hor'],N.mix(N.sm(.10,.55,z),w.M['mid'],w.M['zen']))
    def skytex(w,N,d):
        "cloud and moon noise baked once to a panorama (thresholds stay in the shader, so edges stay sharp)"
        if getattr(w,'_st',None): return w._st
        t=N.new('ShaderNodeTexEnvironment'); t.image=bpy.data.images.load(skybake(),check_existing=True); t.image.colorspace_settings.name='Non-Color'; t.interpolation='Cubic'; N.l.new(d,t.inputs[0]); w._st=t.outputs[0]; return w._st
    def _sky(w,moon,stars):
        W=bpy.data.worlds.new('W'); w.s.world=W; W.use_nodes=True; N=NT(W.node_tree); N.n.clear(); d=N.v('NORMALIZE',N.new('ShaderNodeTexCoord').outputs['Generated']); z=N.xyz(d)[2]; c=w.skycol(N,z); w.WV=N.new('ShaderNodeValue')
        w.stars=stars
        if 0: v=N.new('ShaderNodeTexVoronoi'); N.put(v.inputs['Vector'],d); v.inputs['Scale'].default_value=150; r=N.xyz(v.outputs['Color']); c=N.mix(1.0,c,N.mix(N.m('MULTIPLY',N.m('LESS_THAN',v.outputs['Distance'],N.m('MULTIPLY',.12,N.m('POWER',r[0],2.5))),N.sm(.12,.4,z)),(0,0,0),(1.4*stars,1.3*stars,1.7*stars)),'ADD')
        if moon:
            k=N.v('DOT_PRODUCT',d,w.md); R=math.cos(rad(moon)); e=N.sm(R-.00035,R+.00005,k); mc=tuple(1.5*x for x in w.M['moon']); q=N.xyz(w.skytex(N,d))[2]; mc=N.mix(N.m('MULTIPLY',N.sm(.53,.56,q),.35),mc,tuple(.62*x for x in w.M['hor'])); mz=N.xyz(d)[2]; lo=math.sin(rad(0)); c=N.mix(N.m('MULTIPLY',N.sm(math.cos(rad(moon*2.3)),R,k),.42),c,w.M['hor']); c=N.mix(e,c,mc)
        P=N.v('MULTIPLY',d,(2.6,2.6,9.5)); ct=N.xyz(w.skytex(N,d)); n,n2=ct[0],ct[1]; a=N.m('MULTIPLY',N.sm(.555,.575,n),N.sm(.02,.12,z)); cc=N.mix(N.sm(.555,.575,n2),tuple(1.55*x for x in w.M['cloud']),w.M['cloud']); c=N.mix(N.m('MULTIPLY',a,.92),c,cc)
        c=N.mix(w.WV.outputs[0],c,N.mix(N.sm(0,.5,z),(1.0,.62,.42),(.16,.42,.95)))
        o=N.new('ShaderNodeOutputWorld'); b=N.new('ShaderNodeBackground'); N.put(b.inputs[0],c); N.l.new(b.outputs[0],o.inputs[0])
    def air(w,N,sh):
        "distance fog into the city glow, stronger near the ground"
        g=N.new('ShaderNodeNewGeometry'); z=N.xyz(g.outputs['Position'])[2]; dist=N.new('ShaderNodeCameraData').outputs['View Distance']; f=N.m('SUBTRACT',1,N.m('EXPONENT',N.m('MULTIPLY',dist,-1/w.M['L']))); f=N.m('MULTIPLY',f,N.new('ShaderNodeMapRange').outputs[0]) if 0 else f
        hc=N.mix(N.sm(0,190,z),w.M['haze'],w.M['mid']); return N.shmix(N.m('MULTIPLY',f,.96),sh,N.emit(hc))
    def mat(w,name,build,avg=None):
        if name in w.mats: return w.mats[name]
        m=bpy.data.materials.new(name); m.use_nodes=True; N=NT(m.node_tree); N.n.clear(); sh=w.air(N,build(N)); o=N.new('ShaderNodeOutputMaterial'); N.l.new(sh,o.inputs[0]); m.cycles.emission_sampling='NONE'; w.mats[name]=m; m['k']=name; return m
    def celnodes(w,N,col,rim=1.0,spec=0,shade=None,glow=0):
        "flat shadow tone + hard-edged key light (casts shadows) + magenta/cyan rims"
        col=col if isinstance(col,bpy.types.NodeSocket) else tuple(col); tint=N.new('ShaderNodeObjectInfo').outputs['Color']; col=N.mix(1.0,col,tint,'MULTIPLY'); sh=N.mix(1.0,col,shade or w.M['amb'],'MULTIPLY'); g=N.new('ShaderNodeNewGeometry'); Nn=g.outputs['Normal']; I=g.outputs['Incoming']
        t=N.new('ShaderNodeBsdfToon'); t.inputs['Size'].default_value=.86; t.inputs['Smooth'].default_value=.02; N.put(t.inputs[0],N.mix(1.0,col,sh,'SUBTRACT')); fc=N.m('SUBTRACT',1,N.m('ABSOLUTE',N.v('DOT_PRODUCT',Nn,I))); cr=w.cam_right=getattr(w,'cam_right',None); 
        vx=N.new('ShaderNodeVectorTransform'); vx.vector_type='NORMAL'; vx.convert_from='WORLD'; vx.convert_to='CAMERA'; N.put(vx.inputs[0],Nn); x=N.xyz(vx.outputs[0])[0]
        e=sh; ed=N.sm(.60,.64,fc); e=N.mix(1.0,e,N.mix(N.m('MULTIPLY',ed,N.sm(-.42,-.52,x)),(0,0,0),tuple(rim*v for v in w.M['r1'])),'ADD'); e=N.mix(1.0,e,N.mix(N.m('MULTIPLY',ed,N.sm(.42,.52,x)),(0,0,0),tuple(rim*v for v in w.M['r2'])),'ADD')
        if spec: h=N.v('NORMALIZE',N.v('ADD',I,tuple(w.sd))); e=N.mix(1.0,e,N.mix(N.sm(.965,.975,N.v('DOT_PRODUCT',Nn,h)),(0,0,0),(spec,spec,spec)),'ADD')
        if glow: e=N.mix(1.0,e,N.mix(1.0,col,(glow,glow,glow),'MULTIPLY'),'ADD')
        a=N.new('ShaderNodeAddShader'); N.l.new(t.outputs[0],a.inputs[0]); N.l.new(N.emit(e),a.inputs[1]); return a.outputs[0]
    def cel(w,name,col,**k): return w.mat(name,lambda N:w.celnodes(N,col,**k))
    def pbr(w,name,col,rough=.6,metal=0,emit=None,es=0,bump=None,spec=.3,coat=0): return w.cel('foam',(.85,.95,1.0),glow=.5) if name=='foam' else w.neon(name,emit,es*4) if emit else w.cel(name,tuple(min(1,1.15*c+.004) for c in col),spec=.5 if rough<.35 else 0)
    def stone(w,name='stone',col=(.30,.235,.17),scale=.05,seam=6.0,dark=.55): return w.panel(name,(.085,.070,.180))
    def panel(w,name,col,cell=5.0,line=None):
        def b(N):
            g=N.new('ShaderNodeNewGeometry'); P=N.xyz(g.outputs['Position']); n=N.xyz(g.outputs['Normal']); sw=N.m('GREATER_THAN',N.m('ABSOLUTE',n[0]),.5); u=N.m('ADD',N.m('MULTIPLY',P[1],sw),N.m('MULTIPLY',P[0],N.m('SUBTRACT',1,sw))); fr=lambda x,c:N.m('ABSOLUTE',N.m('SUBTRACT',N.m('FRACT',N.m('DIVIDE',x,c)),.5)); l=N.m('MAXIMUM',N.m('GREATER_THAN',fr(u,cell),.492),N.m('GREATER_THAN',fr(P[2],cell*.8),.490)); return w.celnodes(N,N.mix(l,tuple(col),line or tuple(.35*c for c in col)),rim=.35)
        return w.mat(name,b)
    def neon(w,name,col,st=3.0):
        def b(N): t=N.new('ShaderNodeObjectInfo').outputs['Color']; return N.emit(N.mix(1.0,tuple(col),t,'MULTIPLY'),st)
        return w.mat(name,b)
    def holo(w,name,col,st=1.6,lines=.35,alpha=.34):
        "translucent hologram: fresnel edge, scan lines, dark side still visible"
        def b(N):
            g=N.new('ShaderNodeNewGeometry'); f=N.m('SUBTRACT',1,N.m('ABSOLUTE',N.v('DOT_PRODUCT',g.outputs['Normal'],g.outputs['Incoming']))); z=N.xyz(g.outputs['Position'])[2]; sc=N.m('GREATER_THAN',N.m('FRACT',N.m('DIVIDE',z,lines)),.55); a=N.m('ADD',N.m('MULTIPLY',N.sm(.35,.95,f),.9),N.m('MULTIPLY',sc,alpha),clamp=True); t=N.new('ShaderNodeObjectInfo').outputs['Color']; return N.shmix(a,N.new('ShaderNodeBsdfTransparent').outputs[0],N.emit(N.mix(1.0,tuple(col),t,'MULTIPLY'),st))
        return w.mat(name,b)
    # ---- ground ----
    def dunes(w,*a,**k): return w.h
    def terrain(w,*a,**k): return w.street()
    def dust(w,*a,**k): return None
    def street(w,kind='street',size=1600,z=0,c=(0,0),line=CY,gap=4.0,refl=.55):
        def b(N):
            g=N.new('ShaderNodeNewGeometry'); P=g.outputs['Position']; x=N.xyz(P if kind!='grid' else N.v('ADD',P,(gap/2,0,0))); n=N.noise(N.v('MULTIPLY',P,(1,1,0)),.16,2,.5); pud=N.sm(.47,.50,n); base=N.mix(pud,(.030,.022,.070),(.014,.010,.044)); fr=lambda v,c:N.m('ABSOLUTE',N.m('SUBTRACT',N.m('FRACT',N.m('DIVIDE',v,c)),.5)); dist=N.new('ShaderNodeCameraData').outputs['View Distance']
            if kind=='street': # lane dashes
                ln=N.m('MULTIPLY',N.m('LESS_THAN',N.m('ABSOLUTE',N.m('SUBTRACT',N.m('ABSOLUTE',x[0]),3.6)),.09),N.m('LESS_THAN',N.m('FRACT',N.m('DIVIDE',x[1],5)),.55)); base=N.mix(ln,base,(.55,.50,.62))
            if kind=='water': base=N.mix(N.sm(.44,.60,n),(.012,.020,.080),(.020,.045,.130))
            if kind in('grid','deck'):
                wd=N.m('ADD',.012 if kind=='grid' else .010,N.m('MULTIPLY',dist,.00035)); l=N.m('MAXIMUM',N.m('GREATER_THAN',fr(x[0],gap),N.m('SUBTRACT',.5,wd)),N.m('GREATER_THAN',fr(x[1],gap),N.m('SUBTRACT',.5,wd))); base=N.mix(l,base,tuple(1.5*v for v in line) if kind=='grid' else (.075,.060,.150))
            gl=N.new('ShaderNodeBsdfAnisotropic') if 0 else N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.0; k=N.m('ADD',N.m('MULTIPLY',pud,refl*.62),refl*.38); N.put(gl.inputs[0],N.mix(k,(0,0,0),(.9,.88,1.0))); bn=N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=.045; bn.inputs['Distance'].default_value=.05; N.put(bn.inputs['Height'],N.noise(N.v('MULTIPLY',P,(1,.22,1)),3.2,1)); N.l.new(bn.outputs[0],gl.inputs['Normal'])
            a=N.new('ShaderNodeAddShader'); N.l.new(gl.outputs[0],a.inputs[0]); N.l.new(N.emit(base),a.inputs[1]); return a.outputs[0]
        h=size/2; me=mesh('ground',np.array([[-h,-h,0],[h,-h,0],[h,h,0],[-h,h,0]],float)+np.array([c[0],c[1],z]),np.array([[0,1,2,3]]),smooth=False); return w.add('terrain',me,mat=w.mat('ground_'+kind,b))
    # ---- city ----
    def winmat(w,name,cu,cv,dens,base=(.040,.028,.105),shop=False):
        def b(N):
            g=N.new('ShaderNodeNewGeometry'); P=N.xyz(g.outputs['Position']); n=N.xyz(g.outputs['Normal']); at=N.new('ShaderNodeAttribute'); at.attribute_name='bid'; r=at.outputs['Fac']; sw=N.m('GREATER_THAN',N.m('ABSOLUTE',n[0]),.5); u=N.m('ADD',N.m('MULTIPLY',P[1],sw),N.m('MULTIPLY',P[0],N.m('SUBTRACT',1,sw))); u=N.m('DIVIDE',u,cu); v=N.m('DIVIDE',P[2],cv)
            cx=N.new('ShaderNodeCombineXYZ'); N.put(cx.inputs[0],N.m('FLOOR',u)); N.put(cx.inputs[1],N.m('FLOOR',v)); N.put(cx.inputs[2],N.m('FLOOR',N.m('MULTIPLY',r,997))); wn=N.new('ShaderNodeTexWhiteNoise'); N.put(wn.inputs['Vector'],cx.outputs[0]); q=N.xyz(wn.outputs['Color'])
            ins=N.m('MULTIPLY',N.m('LESS_THAN',N.m('ABSOLUTE',N.m('SUBTRACT',N.m('FRACT',u),.5)),.36),N.m('LESS_THAN',N.m('ABSOLUTE',N.m('SUBTRACT',N.m('FRACT',v),.5)),.27)); ins=N.m('MULTIPLY',ins,N.m('LESS_THAN',N.m('ABSOLUTE',n[2]),.5)); on=N.m('LESS_THAN',q[0],N.m('ADD',dens*.45,N.m('MULTIPLY',r,dens)))
            wc=N.mix(N.m('GREATER_THAN',q[1],.52),(1.0,.60,.20),N.mix(N.m('GREATER_THAN',q[1],.80),(.10,.70,1.0),(1.0,.10,.50))); wc=N.mix(1.0,wc,N.mix(q[2],(.45,.45,.45),(1.5,1.5,1.5)),'MULTIPLY'); lft=N.sm(-.1,.1,N.m('MULTIPLY',n[0],1)); face=N.mix(lft,tuple(1.9*x for x in base),base); face=N.mix(1.0,face,N.mix(r,(.75,.8,1.1),(1.5,.9,1.25)),'MULTIPLY'); up=N.sm(130,0,P[2]); face=N.mix(1.0,face,N.mix(up,(0,0,0),tuple(.13*x for x in w.M['hor'])),'ADD')
            fl=N.m('GREATER_THAN',N.m('ABSOLUTE',N.m('SUBTRACT',N.m('FRACT',v),.5)),.465); face=N.mix(N.m('MULTIPLY',fl,.55),face,tuple(.35*x for x in base)); bar=N.m('LESS_THAN',N.m('ABSOLUTE',N.m('SUBTRACT',N.m('FRACT',u),.5)),.028); wc=N.mix(N.m('MULTIPLY',bar,.7),wc,tuple(.6*x for x in base))
            c=N.mix(ins,face,N.mix(on,tuple(.45*x for x in base),wc))
            if shop and not getattr(w,'noshop',0): su=N.m('ABSOLUTE',N.m('SUBTRACT',N.m('FRACT',N.m('DIVIDE',u,2.2)),.5)); sc=N.mix(N.m('GREATER_THAN',r,.35),(1.0,.42,.12),N.mix(N.m('GREATER_THAN',r,.68),(.95,.06,.42),(.05,.62,.90))); gl=N.m('MULTIPLY',N.m('MULTIPLY',N.m('LESS_THAN',su,.46),N.m('LESS_THAN',N.m('ABSOLUTE',N.m('SUBTRACT',P[2],1.75)),1.25)),N.m('LESS_THAN',N.m('ABSOLUTE',n[2]),.5)); c=N.mix(gl,c,N.mix(N.sm(.4,3.0,P[2]),tuple(.25*x for x in (1,.5,.8)),sc)); c=N.mix(N.m('MULTIPLY',N.m('LESS_THAN',N.m('ABSOLUTE',N.m('SUBTRACT',P[2],3.45)),.30),N.m('LESS_THAN',N.m('ABSOLUTE',n[2]),.5)),c,N.mix(1.0,sc,(1.5,1.5,1.5),'MULTIPLY'))
            return N.emit(c)
        return w.mat(name,b)
    def city(w,items,sign=.5,seed=3,far=False):
        "items=[(x,y,wx,wy,h)] -> one mesh; neon edges + signs facing -Y and the street"
        R=np.random.default_rng(seed); B=[]; ids=[]; Q=[]; UV=[]; sm=[MG,CY,YL,VI,OR]
        w.noshop=getattr(w,'noshop',0) or any(len(i)>5 and i[5]<-20 for i in items)
        for it in items:
            x,y,a,b,h=it[:5]; z0=it[5] if len(it)>5 else 0; nb=len(B); nq=len(Q)
            r=R.random(); dd=math.hypot(x,y); far_=dd>260; wm=9 if dd<34 else 0 if dd<150 else 1 if dd<420 else 8; B.append(((a,b,h),(x,y,h/2-.5),wm)); ids.append(r); q=R.random(); e=R.integers(5)
            if q<.42: # corner tube
                sx=-1 if x>0 else 1; B.append(((.5,.5,h*.9),(x+sx*a/2,y-b/2,h*.46),2+e)); ids.append(r)
            elif q<.70:
                for z in np.arange(h*.55,h,max(9,h*.14)): B.append(((a+.5,b+.5,.55),(x,y,z),2+e)); ids.append(r)
            if q>.55: B.append(((a*.55,b*.55,h*.16),(x,y,h*1.07),wm)); ids.append(r); B.append(((.4,.4,h*.20),(x,y,h*1.22),2+RDX)); ids.append(r)
            if R.random()<sign:
                H=min(h*.42,R.uniform(9,26) if not far_ else R.uniform(24,46)); W_=H*192/1024; z=R.uniform(6,max(7,h*.6-H)); k=R.integers(16); s=-1 if x>0 else 1
                if R.random()<.6: X=x+s*(a/2+W_/2+.3); c=[(X-W_/2,z),(X+W_/2,z),(X+W_/2,z+H),(X-W_/2,z+H)]; Q.append([(p[0],y-b/2+1.0,p[1]) for p in c])
                else: c=[(-W_/2,z),(W_/2,z),(W_/2,z+H),(-W_/2,z+H)]; Q.append([(x+p[0]+R.uniform(-.0,.0),y-b/2-.35,p[1]) for p in c])
                UV+= [(k/16,0),((k+1)/16,0),((k+1)/16,1),(k/16,1)]
            if z0: B[nb:]=[(q_[0],(q_[1][0],q_[1][1],q_[1][2]+z0),q_[2]) for q_ in B[nb:]]; Q[nq:]=[[(p[0],p[1],p[2]+z0) for p in q_] for q_ in Q[nq:]]
        me=boxes(B); at=me.attributes.new('bid','FLOAT','POINT'); at.data.foreach_set('value',np.repeat(np.array(ids,np.float32),8))
        for m in(w.winmat('win',2.0,3.0,.50,shop=True),w.winmat('winm',3.0,4.0,.46),w.neon('nM',MG,2.6),w.neon('nC',CY,2.4),w.neon('nY',YL,2.2),w.neon('nV',VI,3.2),w.neon('nO',OR,2.4),w.neon('nR',RD,3),w.winmat('winf',5.0,6.2,.42),w.winmat('winn',1.5,2.5,.46,shop=True)): me.materials.append(m)
        w.add('city',me)
        if Q:
            n=len(Q); V_=np.array(Q,float).reshape(-1,3); F_=np.arange(4*n).reshape(-1,4)
            def b(N): u=N.new('ShaderNodeUVMap'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(signs(),check_existing=True); N.l.new(u.outputs[0],t.inputs[0]); return N.emit(t.outputs[0],2.0)
            w.add('signs',mesh('signs',V_,F_,smooth=False,uv=np.array(UV)),mat=w.mat('signm',b))
    def skyline(w,c=(0,0),az=0,r0=230,r1=1100,span=42,n=90,seed=5,hmin=45,hmax=250,gap=0,sign=.35,z0=0):
        "ring of far towers, optional clear gap (deg) in the middle"
        R=np.random.default_rng(seed); I=[]
        for i in range(n):
            a=az+R.uniform(gap,span)*(1 if i%2 else -1); r=r0*(r1/r0)**R.random(); W_=R.uniform(16,40)*(1+r/900); I.append((c[0]+r*math.sin(rad(a)),c[1]+r*math.cos(rad(a)),W_,W_*R.uniform(.7,1.1),R.uniform(hmin,hmax)*(.55+r/900)-z0,z0))
        w.city(I,sign,seed,far=True)
    def canyon(w,x0=11,y0=-6,y1=420,seed=2,hmin=28,hmax=120,sign=.85,side=(-1,1),jit=5):
        "two walls of buildings along +Y"
        R=np.random.default_rng(seed); I=[]
        for s in side:
            y=y0
            while y<y1: d=R.uniform(9,20)*(1+y/300); W_=R.uniform(12,22); I.append((s*(x0+R.uniform(0,jit)+W_/2),y+d/2,W_,d-.6,R.uniform(hmin,hmax)*(1+y/420))); y+=d
        w.city(I,sign,seed)
    def traffic(w,n=14,y=(60,260),z=(18,75),span=160,seed=1,speed=26,size=1.0):
        R=np.random.default_rng(seed); body=w.cel('carb',(.05,.045,.11),rim=.6); me=withm(boxes([((4.4,1.8,.9),(0,0,0),0),((2.2,1.6,.7),(-.2,0,.7),0),((.15,1.5,.25),(2.2,0,0),1),((.15,1.6,.25),(-2.2,0,.05),2),((9,.22,.12),(-6.7,.6,.05),2),((9,.22,.12),(-6.7,-.6,.05),2),((3.6,.9,.12),(0,0,-.55),3)]),body,w.neon('hl',WH,6),w.neon('tl',RD,3.5),w.neon('ug',CY,3))
        for i in range(n): s=R.choice([-1,1]); o=w.add('car',me,(0,0,0),(0,0,0 if s>0 else math.pi),size); w.cars.append((o,R.uniform(-span,span),R.uniform(*y),R.uniform(*z),s*speed*R.uniform(.7,1.3),span))
    def tick(w,t):
        for o,x,y,z,v,sp in w.cars: o.location=((x+v*t+sp)%(2*sp)-sp,y,z+.4*math.sin(t*2+x))
    def look(w,*a,**k): super().look(*a,**k)
    # ---- people ----
    def dress(w,me,face='tired'):
        if len(me.materials): return
        def skin(N):
            u=N.new('ShaderNodeUVMap'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(facetex(face),check_existing=True); t.extension='CLIP'; N.l.new(u.outputs[0],t.inputs[0]); c=N.mix(t.outputs[1],(.93,.60,.46),t.outputs[0]); return w.celnodes(N,c,shade=(.62,.34,.52),rim=.75)
        def hair(N):
            g=N.new('ShaderNodeNewGeometry'); I=g.outputs['Incoming']; up=N.xyz(N.v('NORMALIZE',N.v('ADD',g.outputs['Normal'],N.v('SCALE',I,scale=.55))))[2]; n=N.noise(N.v('MULTIPLY',N.new('ShaderNodeTexCoord').outputs['Object'],(1,1,.05)),42,1); k=N.m('ADD',up,N.m('MULTIPLY',N.m('SUBTRACT',n,.5),.16)); band=N.m('MULTIPLY',N.sm(.56,.58,k),N.sm(.70,.68,k)); return w.celnodes(N,N.mix(band,(.030,.030,.095),(.16,.42,.85)),rim=1.0)
        for m in(w.cel('jack',(.075,.085,.21),rim=1.0),w.mat('skin_'+face,skin),w.cel('trs',(.050,.045,.095),rim=.8),w.cel('shoe',(.80,.80,.86),rim=.6),w.cel('shirt',(.88,.88,.95),rim=.3),w.mat('hair',hair),w.neon('trim',CY,3.2),w.cel('tiem',(.95,.030,.060),rim=.4,glow=.35)): me.materials.append(m)
    def clone(w,me):
        "corporate extras: grey suit, glowing visor"
        if len(me.materials): return
        def skin(N):
            u=N.xyz(N.new('ShaderNodeUVMap').outputs[0]); v=N.m('MULTIPLY',N.m('GREATER_THAN',u[0],0),N.m('LESS_THAN',N.m('ABSOLUTE',N.m('SUBTRACT',u[1],.455)),.050)); a=w.celnodes(N,(.42,.40,.58),rim=.6); return N.shmix(v,a,N.emit(RD,3.0))
        for m in(w.cel('cj',(.085,.075,.150),rim=.8),w.mat('cskin',skin),w.cel('ct',(.055,.050,.100),rim=.6),w.cel('csh',(.03,.03,.05)),w.cel('cs',(.55,.52,.68)),w.cel('ch',(.035,.030,.070),rim=.8),w.neon('ctr',RD,2.0),w.cel('ctie',(.45,.03,.10))): me.materials.append(m)
    def tie(w,name='tie'): me=bpy.data.meshes.new(name); me.materials.append(w.cel('tiem',(.95,.030,.060),rim=.4,glow=.35)); return w.add(name,me)
RDX=5
# ---------- finish: EXR -> inked, bloomed anime frame ----------
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,12.92*x,1.055*np.power(np.maximum(x,1e-8),1/2.4)-.055)
_ST=np.random.default_rng(77).standard_normal((2600,3)); _ST/=np.linalg.norm(_ST,axis=1,keepdims=True); _SB=np.random.default_rng(78).random(2600)
def starlayer(w,H,W):
    "stars drawn in screen space from fixed directions"
    M=np.array(w.cam.matrix_world.to_3x3()); d=_ST@M; f=w.cam.data.lens/36*H; k=(d[:,2]<-.2)&(_ST[:,2]>.12); d,b,e=d[k],_SB[k],_ST[k,2]; x=W/2+f*d[:,0]/-d[:,2]; y=H/2-f*d[:,1]/-d[:,2]; L=np.zeros((H,W),np.float32); s=W/1080
    for a,c,q,z in zip(x,y,b,e):
        if 3<a<W-3 and 3<c<H-3: cv2.circle(L,(int(a*16),int(c*16)),int(16*s*(.8+1.9*q**4)),float((.35+.65*q)*min(1,(z-.1)*5)),-1,cv2.LINE_AA,4)
    return L*w.stars
def finish_exr(p,ink=1.0,inkfar=260.,bloom=1.0,dof=None,w=None):
    import OpenEXR
    with OpenEXR.File(p) as f: ch={k.split('.',1)[1]:np.array(v.pixels,np.float32) for q in f.parts for k,v in q.channels.items()}
    c=ch['Combined'][...,:3]; z=ch['Depth.Z']; n=np.stack([ch['Normal.'+k] for k in 'XYZ'],-1)
    H,W=z.shape; sky=~(np.isfinite(z)&(z<9e3))
    if w is not None and w.stars and sky.any(): c=c+(starlayer(w,H,W)*sky*(1-ss(.16,.34,c.max(-1))))[...,None]*np.array([1.25,1.2,1.5],np.float32)
    z=np.where(np.isfinite(z)&(z<9e3),z,9e3); s=W/1080.
    lz=np.log(z+.3); lap=np.zeros_like(lz); nd=np.zeros_like(lz)
    for dx,dy in((1,0),(0,1)):
        a=np.roll(lz,1,1 if dx else 0); b=np.roll(lz,-1,1 if dx else 0); lap=np.maximum(lap,np.abs(a+b-2*lz)); na=np.roll(n,1,1 if dx else 0); nb=np.roll(n,-1,1 if dx else 0); nd=np.maximum(nd,1-np.clip((na*nb).sum(-1),-1,1)*1.0*((np.abs(na).sum(-1)>0)&(np.abs(nb).sum(-1)>0))-(((np.abs(na).sum(-1)==0)|(np.abs(nb).sum(-1)==0))*1.0))
    e=np.maximum(ss(.035,.10,lap),ss(.42,.75,nd)*.85); e[:2]=e[-2:]=0; e[:,:2]=e[:,-2:]=0; near=z.copy(); near=cv2.erode(near,np.ones((3,3))); fade=np.exp(-near/inkfar); k=max(1,int(round(2.6*s))); e2=cv2.dilate(e.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k+1,k+1))); e=np.where(near<22,e2,e); e=cv2.GaussianBlur(e.astype(np.float32),(0,0),.65*max(s,.6))*fade*ink; lum=c.max(-1)
    e=e*(1-ss(1.0,1.9,cv2.GaussianBlur(np.minimum(lum,4),(0,0),1.2)))
    x=np.minimum(c,8.); hot=np.maximum(x-.80,0); q=cv2.resize(hot,(W//4,H//4),interpolation=cv2.INTER_AREA); bl=sum(a*cv2.GaussianBlur(q,(0,0),r*s) for a,r in((.30,2.2),(.26,8),(.24,26),(.10,60))); x=x*(1-.94*e[...,None])+np.array([.010,.004,.030],np.float32)*(.94*e[...,None]); x=x+cv2.resize(bl,(W,H),interpolation=cv2.INTER_LINEAR)*.85*bloom
    if dof: # soft neon background behind a close-up
        q=cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA); a=ss(dof,dof*2.2,z).astype(np.float32); aq=cv2.resize(a,(W//2,H//2)); q=cv2.GaussianBlur(q*aq[...,None],(0,0),7*s)/(cv2.GaussianBlur(aq,(0,0),7*s)[...,None]+1e-3); a=cv2.GaussianBlur(a,(0,0),1.2)[...,None]; x=x*(1-a)+cv2.resize(q,(W,H))*a
    m=x.max(-1,keepdims=True); t=np.where(m>.72,.72+.28*(1-np.exp(-(m-.72)/.75)),m); y=x*(t/np.maximum(m,1e-6)); y=srgb(y+(1-y)*np.clip((m-1.6)/7,0,.65)).astype(np.float32); g=cv2.GaussianBlur(y,(0,0),.75*max(s,.5)); lm=y.mean(-1); k=np.ones((3,3),np.uint8); ct=cv2.dilate(lm,k)-cv2.erode(lm,k); y=y+(g-y)*(.8*ss(.10,.30,ct))[...,None]; return (y*255+.5).astype(np.uint8)[:,:,::-1]
def shoot(w,out,**k):
    if len(w.s.objects)!=getattr(w,'nob',0):
        for o in w.s.objects:
            if o.type!='LIGHT': o.visible_diffuse=False
        w.s.world.cycles_visibility.diffuse=False; w.nob=len(w.s.objects)
    e=out+'.exr'; w.s.render.filepath=e; bpy.ops.render.render(write_still=True); im=finish_exr(e,w=w,**k); os.remove(e); cv2.imwrite(out,im); return im

# ---------- sets ----------
def slab(w,items,mats): return w.add('slab',withm(boxes(items),*mats))
def row(w,y,x0=-70,x1=70,seed=4,h=(14,46),d=16,sign=.8):
    "buildings side by side, facing the camera"
    R=np.random.default_rng(seed); I=[]; x=x0
    while x<x1: a=R.uniform(8,17); I.append((x+a/2,y+d/2,a-.4,d,R.uniform(*h))); x+=a
    w.city(I,sign,seed)
def room(w,seed=1):
    "tiny apartment with a wall-sized window over the city"
    wl=w.panel('wall',(.075,.060,.165),1.6); fr=w.cel('frame',(.03,.028,.07)); fl=w.cel('floor',(.060,.045,.120)); n1,n2=w.neon('nM',MG,2.6),w.neon('nC',CY,2.4); wd=w.cel('shelf',(.16,.085,.20))
    slab(w,[((13,.3,1.0),(0,3.4,.5),0),((13,.3,1.6),(0,3.4,5.0),0),((2.6,.3,4),(-5.4,3.4,2.4),0),((2.6,.3,4),(5.4,3.4,2.4),0),((.3,14,6),(-6.4,-3,3),0),((.3,14,6),(6.4,-3,3),0),((13,14,.2),(0,-3,-.12),2),((8.4,.36,.12),(0,3.38,1.0),1),((8.4,.36,.12),(0,3.38,4.2),1),((.12,.36,3.2),(0,3.38,2.6),1),((.10,.36,3.2),(-2.6,3.38,2.6),1),((.10,.36,3.2),(2.6,3.38,2.6),1),((12.5,.08,.08),(0,3.2,5.4),3),((.08,13,.08),(-6.2,-3,5.4),4),((2.2,.45,.08),(-5.0,3.0,2.1),5),((2.2,.45,.08),(-5.0,3.0,3.0),5),((1.6,.8,.75),(4.9,2.6,.38),5),((1.0,.10,.62),(4.9,2.75,1.15),1),((.94,.02,.56),(4.9,2.69,1.15),4)]+[((.16+.05*(i%3),.3,.4+.1*(i%2)),(-5.9+i*.24,3.0,2.36+.05*(i%2)+(.9 if i>4 else 0)),[3,4,5,0,1][i%5]) for i in range(8)],[wl,fr,fl,n1,n2,wd])
    c=w.cel('cup',(.92,.30,.10)); c2=w.cel('cup2',(.9,.9,.95))
    for i,(x,y) in enumerate(((2.0,-.6),(2.25,-.2),(1.8,.1),(-1.9,-1.6))): w.add('cup',cyl(.075,.17),(x,y,.09),mat=c if i%2 else c2)
    w.street('plain',z=-60); w.skyline(r0=52,r1=700,span=34,n=110,hmin=6,hmax=70,seed=seed,sign=.8,z0=-60); w.traffic(8,(30,90),(4,26),70,seed)
    return w
def rooftop_pool(w,yr=22,L=0):
    "rooftop pool, neon coping, stone springboard"
    dk=w.panel('deckp',(.085,.070,.185),2.4,line=(.030,.024,.080)); n1,n2=w.neon('nM',MG,2.8),w.neon('nC',CY,2.6); k=w.cel('board',(.80,.80,.95))
    slab(w,[((50,30,1),(0,-15.4,-.5),0),((50,40,1),(0,yr+20.4,-.5),0),((20,yr+.8,1),(-15.4,yr/2,-.5),0),((20,yr+.8,1),(15.4,yr/2,-.5),0),((11.2,.16,.10),(0,-.42,.05),1),((11.2,.16,.10),(0,yr+.42,.05),1),((.16,yr+.9,.10),(-5.45,yr/2,.05),1),((.16,yr+.9,.10),(5.45,yr/2,.05),1),((2.2,3.4,4.6),(8.2,yr*.5,2.2),0),((7.2,1.1,.28),(5.9,yr*.5,4.6),3),((7.2,.08,.10),(5.9,yr*.5-.58,4.6),2),((7.2,.08,.10),(5.9,yr*.5+.58,4.6),2),((50,.12,.12),(0,yr+40,1.6),2),((.3,.3,1.6),(-25,yr+40,.8),0)],[dk,n1,n2,k])
    def b(N):
        P=N.new('ShaderNodeNewGeometry').outputs['Position']; w.tv=N.new('ShaderNodeValue'); q=N.v('ADD',P,N.v('SCALE',(.35,.2,.5),scale=w.tv.outputs[0])); nn=N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=.8; N.put(nn.inputs['Vector'],q); vo=N.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=.85; N.put(vo.inputs['Vector'],N.v('ADD',q,N.v('SCALE',nn.outputs[1],scale=1.5))); e=N.sm(.075,.060,vo.outputs['Distance']); x=N.xyz(P)[1]
        return N.emit(N.mix(e,N.mix(N.sm(yr,0,x),(.015,.20,.62),(.010,.52,.66)),(.45,1.0,1.0)),1.15)
    w.box((10.8,yr+.7,.02),(0,yr/2,-.18),mat=w.mat('water',b)); w.street('plain',z=-60); return w

def brainmesh():
    "clean cartoon brain: side profile with lobes, cerebellum and stem; groove depth kept in the UV map"
    p=S+'cache/cybrain2.npz'
    if not os.path.exists(p):
        r=.0125; P,ax=grid((-.95,-1.25,-.62),(.95,1.2,1.15),r); sh=P[0].shape; g1,g2=field(sh,5.2,5),field(sh,8.6,5); f=g1*g1.std()-g2*.62; f=f/f.std(); warp=field(sh,16,2)*.018; H=[]
        for q in(-1,1): H.append(sun_([ell(P,(.36*q,-.10,.47),(.42,.92,.52)),ell(P,(.33*q,.52,.36),(.36,.50,.42)),ell(P,(.46*q,.16,.06),(.29,.60,.25)),ell(P,(.33*q,-.66,.36),(.34,.42,.40))],.07))
        d=np.minimum(*H)+warp; gr=np.exp(-(f/.30)**2); d=d+.050*gr-.012; cb=ell(P,(0,-.74,-.10),(.50,.36,.25)); cg=ss(.55,.95,np.sin((P[2]+.12*P[1])*58)); cb=cb+.020*cg; st=caps(P,(0,-.42,-.05),(0,-.52,-.60),.15,.11); a=np.minimum(d,smin(cb,st,.04)); G=np.where(d<cb,np.maximum(gr,ss(.05,.0,np.abs(P[0]))*(P[2]>.2)),cg*(cb<st)); V,F=surf(gaussian_filter(a.astype(np.float32),.7),ax,r); i=((V-np.array([q[0] for q in ax]))/r).T if len(ax[0])>1 else None; g=map_coordinates(G.astype(np.float32),i,order=1); np.savez(p+f'.{os.getpid()}.npz',V=V.astype(np.float32),F=F.astype(np.int32),g=g); os.replace(p+f'.{os.getpid()}.npz',p)
    z=np.load(p); return mesh('cybrain',z['V'],z['F'],uv=np.stack([z['g'],z['g']],1))
def brainmat(w,glow=.22):
    def b(N): g=N.xyz(N.new('ShaderNodeUVMap').outputs[0])[0]; return w.celnodes(N,N.mix(N.sm(.50,.60,g),(1.0,.30,.50),(.42,.030,.22)),rim=1.0,glow=glow)
    return w.mat('br',b)
