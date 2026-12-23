# Desert-epic toolkit for Blender (bpy, Cycles CPU): dunes, aerial haze, SDF people, monuments.
import bpy, math, numpy as np, os
from mathutils import Vector, Matrix
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.measure import marching_cubes
import addon_utils
S='/tmp/claude-0/s/127974121083/scratchpad/'
rad=math.radians; SAMP='NONE'
def ss(a,b,x):
    u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u

# ---------- node helper ----------
class NT:
    def __init__(s,tree): s.t=tree; s.n=tree.nodes; s.l=tree.links
    def new(s,typ,**k):
        n=s.n.new(typ)
        for a,b in k.items(): setattr(n,a,b)
        return n
    def put(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.l.new(v,sock)
        elif isinstance(v,(tuple,list)) and sock.type=='RGBA' and len(v)==3: sock.default_value=(*v,1)
        else: sock.default_value=v
    def m(s,op,a,b=None,c=None,clamp=False):
        n=s.new('ShaderNodeMath',operation=op); n.use_clamp=clamp; s.put(n.inputs[0],a)
        if b is not None: s.put(n.inputs[1],b)
        if c is not None: s.put(n.inputs[2],c)
        return n.outputs[0]
    def v(s,op,a,b=None,scale=None):
        n=s.new('ShaderNodeVectorMath',operation=op); s.put(n.inputs[0],a)
        if b is not None: s.put(n.inputs[1],b)
        if scale is not None: s.put(n.inputs['Scale'],scale)
        return n.outputs['Value'] if op in('DOT_PRODUCT','LENGTH','DISTANCE') else n.outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        n=s.new('ShaderNodeMix',data_type='RGBA',blend_type=blend); s.put(n.inputs[0],f); s.put(n.inputs[6],a); s.put(n.inputs[7],b); return n.outputs[2]
    def sm(s,a,b,x):
        n=s.new('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.put(n.inputs[0],x); s.put(n.inputs[1],a); s.put(n.inputs[2],b); return n.outputs[0]
    def xyz(s,v):
        n=s.new('ShaderNodeSeparateXYZ'); s.put(n.inputs[0],v); return n.outputs
    def noise(s,vec,scale,detail=2,rough=.5,w=None,dist=0):
        n=s.new('ShaderNodeTexNoise',noise_dimensions='4D' if w is not None else '3D'); s.put(n.inputs['Vector'],vec)
        for k,v in dict(Scale=scale,Detail=detail,Roughness=rough,Distortion=dist).items(): s.put(n.inputs[k],v)
        if w is not None: s.put(n.inputs['W'],w)
        return n.outputs[0]
    def shmix(s,f,a,b):
        n=s.new('ShaderNodeMixShader'); s.put(n.inputs[0],f); s.l.new(a,n.inputs[1]); s.l.new(b,n.inputs[2]); return n.outputs[0]
    def emit(s,c,st=1.0):
        n=s.new('ShaderNodeEmission'); s.put(n.inputs[0],c); s.put(n.inputs[1],st); return n.outputs[0]

# ---------- light moods (scene-linear) ----------
MOOD={ # az,el: sun direction; haze: horizon colour away from / towards the sun; zen: zenith
 'noon': dict(el=38,sun=(1,.86,.66),sp=5.2,amb=.55,haze=(.62,.46,.31),hs=(1.0,.78,.52),zen=(.36,.33,.29),L=900,H=120),
 'gold': dict(el=9, sun=(1,.60,.29),sp=5.0,amb=.42,haze=(.44,.26,.155),hs=(1.25,.66,.27),zen=(.17,.135,.13),L=750,H=110),
 'ember':dict(el=5, sun=(1,.42,.15),sp=4.2,amb=.30,haze=(.27,.115,.06),hs=(1.0,.36,.09),zen=(.06,.035,.035),L=650,H=130),
 'storm':dict(el=30,sun=(1,.80,.60),sp=2.2,amb=.75,haze=(.40,.295,.205),hs=(.60,.44,.30),zen=(.25,.19,.14),L=300,H=160),
 'ash':  dict(el=22,sun=(.95,.95,1),sp=3.2,amb=.45,haze=(.33,.33,.34),hs=(.52,.51,.50),zen=(.13,.135,.15),L=700,H=140),
 'dusk': dict(el=7, sun=(.72,.62,.85),sp=1.0,amb=.42,haze=(.21,.135,.15),hs=(.62,.27,.16),zen=(.025,.033,.075),L=800,H=110),
 'night':dict(el=30,sun=(.50,.64,1),sp=.85,amb=.30,haze=(.045,.06,.10),hs=(.075,.095,.15),zen=(.006,.010,.024),L=900,H=100),
}
class World:
    def __init__(w,mood,az=0,seed=1,samples=16,res=(720,1280),disc=0,disc_col=None,stars=0,**over):
        bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles')
        w.s=s=bpy.context.scene; w.M=dict(MOOD[mood],**over); w.az=az; w.rng=np.random.default_rng(seed); w.seed=seed
        s.render.engine='CYCLES'; c=s.cycles; c.samples=samples; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
        c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=12; c.caustics_reflective=c.caustics_refractive=False
        try: c.denoising_prefilter='FAST'
        except Exception: pass
        c.sample_clamp_indirect=3; c.use_light_tree=False; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100
        s.render.film_transparent=False; s.render.use_compositing=False; s.render.use_sequencer=False; s.view_settings.view_transform='AgX'
        try: s.view_settings.look='AgX - Medium High Contrast'
        except Exception: pass
        s.render.image_settings.file_format='PNG'; s.render.image_settings.compression=15
        el,a=rad(w.M['el']),rad(az); w.sd=Vector((math.sin(a)*math.cos(el),math.cos(a)*math.cos(el),math.sin(el)))  # az 0 = +Y
        L=bpy.data.lights.new('sun','SUN'); L.energy=w.M['sp']; L.color=w.M['sun']; L.angle=rad(w.M.get('ang',.8)); w.sun=w.add('sun',L); w.sun.rotation_euler=w.sd.to_track_quat('Z','Y').to_euler()
        w._world(disc,disc_col,stars); s.world.cycles.sampling_method=SAMP; w.mats={}
        cd=bpy.data.cameras.new('cam'); cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_end=30000; cd.clip_start=.02; w.cam=w.add('cam',cd); s.camera=w.cam
    def add(w,name,data,loc=(0,0,0),rot=(0,0,0),sc=1,mat=None):
        o=bpy.data.objects.new(name,data); w.s.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3 if np.isscalar(sc) else sc
        if mat and data and hasattr(data,'materials') and not data.materials: data.materials.append(mat)
        return o
    def haze(w,N,d,near=False):
        "horizon colour for view direction d (unit vector socket)"
        k=N.m('MAXIMUM',N.v('DOT_PRODUCT',d,tuple(w.sd)),0); g=N.m('ADD',N.m('MULTIPLY',N.m('POWER',k,5),.62),N.m('MULTIPLY',N.m('POWER',k,60),.5),clamp=True)
        return N.mix(g,w.M['haze'],w.M['hs'])
    def _world(w,disc,dc,stars):
        W=bpy.data.worlds.new('W'); w.s.world=W
        try: W.use_nodes=True
        except Exception: pass
        N=NT(W.node_tree); N.n.clear(); d=N.v('NORMALIZE',N.new('ShaderNodeTexCoord').outputs['Generated']); z=N.xyz(d)[2]
        c=N.mix(N.m('POWER',N.sm(-.02,w.M.get('ztop',.75),z),.8),w.haze(N,d),w.M['zen'])
        # thin high dust streaks
        n=N.noise(N.v('MULTIPLY',d,(2.2,2.2,11)),1.6,4,.55); c=N.mix(N.m('MULTIPLY',N.sm(.45,.75,n),N.m('MULTIPLY',.22,N.sm(.0,.25,z))),c,w.M['hs'])
        if stars:
            v=N.new('ShaderNodeTexVoronoi'); N.put(v.inputs['Vector'],d); v.inputs['Scale'].default_value=170; r=N.xyz(v.outputs['Color'])
            st=N.m('MULTIPLY',N.m('LESS_THAN',v.outputs['Distance'],N.m('MULTIPLY',.13,N.m('POWER',r[0],3))),N.m('MULTIPLY',2.2*stars,N.sm(.02,.3,z)))
            band=N.m('ABSOLUTE',N.v('DOT_PRODUCT',d,(.62,-.35,.55))); mw=N.m('MULTIPLY',N.sm(.34,.0,band),N.sm(.32,.78,N.noise(d,3.2,7,.62)))
            c=N.mix(1.0,c,N.mix(N.m('MULTIPLY',mw,.55*stars),(0,0,0),(.36,.40,.62)),'ADD'); c=N.mix(1.0,c,N.mix(st,(0,0,0),(1,.95,.88)),'ADD')
        k=N.v('DOT_PRODUCT',d,tuple(w.sd))
        if disc:
            R=math.cos(rad(disc)); e=N.sm(R-.00012*disc,R+.00012*disc,k); c=N.mix(e,c,dc or tuple(3.2*x for x in w.M['hs']))
        lp=N.new('ShaderNodeLightPath'); bg=N.new('ShaderNodeBackground'); N.put(bg.inputs[0],c); N.put(bg.inputs[1],N.m('ADD',N.m('MULTIPLY',lp.outputs['Is Camera Ray'],1-w.M['amb']),w.M['amb']))
        c2=N.mix(N.m('POWER',N.sm(-.02,w.M.get('ztop',.75),z),.8),w.haze(N,d),w.M['zen']); b2=N.new('ShaderNodeBackground'); N.put(b2.inputs[0],c2); b2.inputs[1].default_value=w.M['amb']; bg.inputs[1].default_value=1
        for l in list(bg.inputs[1].links): N.l.remove(l)
        o=N.new('ShaderNodeOutputWorld'); N.l.new(N.shmix(lp.outputs['Is Camera Ray'],b2.outputs[0],bg.outputs[0]),o.inputs[0]); w.WN=N
    def air(w,N,sh,alpha=None):
        "aerial perspective: blend any shader into the haze with distance, thinner with height"
        cd=N.new('ShaderNodeCameraData'); g=N.new('ShaderNodeNewGeometry'); d=N.v('SCALE',g.outputs['Incoming'],scale=-1.0)
        z=N.m('DIVIDE',N.m('MAXIMUM',N.xyz(g.outputs['Position'])[2],.5),w.M['H']); hf=N.m('DIVIDE',N.m('SUBTRACT',1,N.m('EXPONENT',N.m('MULTIPLY',z,-1))),z)
        f=N.m('SUBTRACT',1,N.m('EXPONENT',N.m('MULTIPLY',N.m('MULTIPLY',cd.outputs['View Distance'],-1/w.M['L']),hf)))
        f=N.m('MULTIPLY',f,N.new('ShaderNodeLightPath').outputs['Is Camera Ray']); return N.shmix(f,sh,N.emit(w.haze(N,d)))
    def mat(w,name,build,avg=None):
        if name in w.mats: return w.mats[name]
        m=bpy.data.materials.new(name)
        try: m.use_nodes=True
        except Exception: pass
        N=NT(m.node_tree); N.n.clear(); sh=w.air(N,build(N))
        if avg: # bounced rays only need the average colour, not the noise
            q=N.new('ShaderNodeBsdfDiffuse'); N.put(q.inputs[0],avg); sh=N.shmix(N.new('ShaderNodeLightPath').outputs['Is Camera Ray'],q.outputs[0],sh)
        o=N.new('ShaderNodeOutputMaterial'); N.l.new(sh,o.inputs[0]); m.cycles.emission_sampling='NONE'; w.mats[name]=m; m['k']=name; return m
    def pbr(w,name,col,rough=.6,metal=0,emit=None,es=0,bump=None,spec=.3,coat=0):
        def b(N):
            p=N.new('ShaderNodeBsdfPrincipled'); N.put(p.inputs['Base Color'],col); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; p.inputs['Specular IOR Level'].default_value=spec; p.inputs['Coat Weight'].default_value=coat
            if emit: N.put(p.inputs['Emission Color'],emit); p.inputs['Emission Strength'].default_value=es
            if bump:
                bn=N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=bump[1]; bn.inputs['Distance'].default_value=bump[2]; N.put(bn.inputs['Height'],N.noise(N.new('ShaderNodeTexCoord').outputs['Object'],bump[0],4,.6)); N.l.new(bn.outputs[0],p.inputs['Normal'])
            return p.outputs[0]
        return w.mat(name,b)
    def stone(w,name='stone',col=(.30,.235,.17),scale=.05,seam=6.0,dark=.55):
        "cast concrete / weathered sandstone, seams every `seam` metres, sand-stained foot"
        def b(N):
            P=N.new('ShaderNodeNewGeometry').outputs['Position']; z=N.xyz(P)[2]; n=N.noise(P,scale,7,.62); n2=N.noise(N.v('MULTIPLY',P,(1,1,.12)),scale*9,5,.6)
            c=N.mix(N.sm(.3,.72,n),tuple(dark*x for x in col),col); c=N.mix(N.m('MULTIPLY',N.sm(.45,.8,n2),.35),c,tuple(.45*x for x in col))
            h=N.m('MULTIPLY',n2,.35)
            if seam:
                fr=N.m('ABSOLUTE',N.m('SUBTRACT',N.m('FRACT',N.m('DIVIDE',z,seam)),.5)); l=N.sm(.488,.499,fr); c=N.mix(N.m('MULTIPLY',l,.6),c,(.03,.024,.02)); h=N.m('SUBTRACT',h,l)
            p=N.new('ShaderNodeBsdfDiffuse'); N.put(p.inputs[0],c); bn=N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=.55; bn.inputs['Distance'].default_value=.25; N.put(bn.inputs['Height'],h); N.l.new(bn.outputs[0],p.inputs['Normal']); return p.outputs[0]
        return w.mat(name,b,tuple(.72*x for x in col))
    def sand(w,col=(.46,.30,.17),col2=(.36,.215,.115),wind=20,rip=1.0):
        def b(N):
            P=N.new('ShaderNodeNewGeometry').outputs['Position']; dist=N.new('ShaderNodeCameraData').outputs['View Distance']; x=N.xyz(P)
            c=N.mix(N.sm(.3,.7,N.noise(P,.012,5,.6)),col,col2); a=rad(wind); u=N.m('ADD',N.m('MULTIPLY',x[0],math.cos(a)),N.m('MULTIPLY',x[1],math.sin(a)))
            def r(lam,wn,ws,fade,am):
                q=N.m('ADD',u,N.m('MULTIPLY',N.noise(P,wn,2,.5),ws)); y=N.m('SINE',N.m('MULTIPLY',q,2*math.pi/lam)); y=N.m('SUBTRACT',1,N.m('ABSOLUTE',N.m('MULTIPLY',N.m('ADD',y,.3),.75)))
                return N.m('MULTIPLY',N.m('MULTIPLY',y,am),N.m('EXPONENT',N.m('DIVIDE',dist,-fade)))
            h=N.m('ADD',r(.16,1.1,.5,7,.012),N.m('ADD',r(1.3,.16,4,60,.055),r(9,.03,22,420,.26)))
            bn=N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=min(rip,1); bn.inputs['Distance'].default_value=1.0*max(rip,1); N.put(bn.inputs['Height'],h)
            p=N.new('ShaderNodeBsdfDiffuse'); N.put(p.inputs[0],c); p.inputs[1].default_value=.5; N.l.new(bn.outputs[0],p.inputs['Normal']); return p.outputs[0]
        return w.mat('sand',b,tuple((p+q)/2 for p,q in zip(col,col2)))
    # ---------- terrain ----------
    def dunes(w,amp=16,lam=170,wind=20,flat=(),seed=None,base=0,carve=None):
        "returns h(x,y); flat=[(x,y,r_inner,r_outer,z)]"
        R=np.random.default_rng(seed if seed is not None else w.seed); G=[gaussian_filter(R.standard_normal((256,256)),s,mode='wrap') for s in(5,3,2)]; G=[g/g.std() for g in G]
        def nz(k,x,y,L): return map_coordinates(G[k],[np.asarray(x)/L*8,np.asarray(y)/L*8],order=3,mode='grid-wrap')
        a=rad(wind)
        def prof(p):
            t=p-np.floor(p); return np.where(t<.72,ss(0,1,t/.72)*.35+.65*(t/.72)**1.3,(1-(t-.72)/.28))
        def h(x,y):
            sc=np.ndim(x)==0 and np.ndim(y)==0; x,y=np.broadcast_arrays(np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(y,float))); u=x*math.cos(a)+y*math.sin(a)
            A=np.clip(.62+.42*nz(0,x,y,900),.08,1.5); z=amp*A*prof((u+lam*.55*nz(1,x+500,y,520))/lam)
            z=z+amp*.16*prof((u*.8+(y*math.cos(a)-x*math.sin(a))*.5+lam*.2*nz(2,x,y,200))/(lam*.27))*np.clip(.5+.5*nz(0,y,x,500),0,1)+amp*.35*nz(0,x+99,y+7,1600)+base
            for fx,fy,r0,r1,fz in flat:
                k=1-ss(r0,r1,np.hypot(x-fx,y-fy)); z=z*(1-k)+(fz+.12*nz(2,x,y,40))*k
            if carve: z=carve(x,y,z)
            return float(z[0]) if sc else z
        w.h=h; return h
    def terrain(w,h,c=(0,0),az=0,span=80,nr=760,na=620,rmin=.25,rmax=7000,mat=None):
        r=np.concatenate([[0],np.geomspace(rmin,rmax,nr)]); u=np.linspace(-1,1,na); th=rad(az)+rad(span)*(u*.6+.4*u**3)
        X=c[0]+r[:,None]*np.sin(th); Y=c[1]+r[:,None]*np.cos(th); Z=h(X,Y); V=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(nr)[:,None]*na+np.arange(na-1); i=i.ravel()
        F=np.stack([i,i+na,i+na+1,i+1],-1); return w.add('terrain',mesh('terrain',V,F),mat=mat or w.sand())
    # ---------- shapes ----------
    def box(w,size,loc=(0,0,0),rot=(0,0,0),mat=None,bev=.0):
        return w.add('box',boxmesh(size,bev),loc,rot,1,mat or w.stone())
    def dust(w,loc,width,height,face=0,dens=.6,scale=1.0,speed=4.0,col=None,seed=0.0):
        "wind-blown sand veil: a standing card, alpha from drifting noise"
        V=np.array([[-width/2,0,0],[width/2,0,0],[width/2,0,height],[-width/2,0,height]]); me=mesh('veil',V,np.array([[0,1,2,3]]),smooth=False); m=bpy.data.materials.new('veil')
        try: m.use_nodes=True
        except Exception: pass
        N=NT(m.node_tree); N.n.clear(); P=N.new('ShaderNodeTexCoord').outputs['Object']; x=N.xyz(P); oi=N.new('ShaderNodeObjectInfo'); tv=N.new('ShaderNodeMath'); tv.operation='MULTIPLY'; N.l.new(N.xyz(oi.outputs['Color'])[0],tv.inputs[0]); tv.inputs[1].default_value=100; cx=N.new('ShaderNodeCombineXYZ')
        N.put(cx.inputs[0],N.m('ADD',N.m('DIVIDE',x[0],height*1.6/scale),N.m('MULTIPLY',tv.outputs[0],-speed/(height*1.6/scale)))); N.put(cx.inputs[2],N.m('DIVIDE',x[2],height*.55/scale)); cx.inputs[1].default_value=seed
        n=N.noise(cx.outputs[0],1.7,5,.58,w=N.m('MULTIPLY',tv.outputs[0],.22),dist=.4); v=N.m('DIVIDE',x[2],height)
        a=N.m('MULTIPLY',N.sm(.34,.78,n),N.m('MULTIPLY',N.m('POWER',N.m('SUBTRACT',1,v,clamp=True),1.7),N.sm(0,.05,v))); a=N.m('MULTIPLY',a,N.sm(1,.6,N.m('ABSOLUTE',N.m('DIVIDE',x[0],width/2))))
        lp=N.new('ShaderNodeLightPath'); a=N.m('MULTIPLY',N.m('MULTIPLY',a,dens),lp.outputs['Is Camera Ray']); g=N.new('ShaderNodeNewGeometry'); hz=col or N.mix(.25,w.haze(N,N.v('SCALE',g.outputs['Incoming'],scale=-1.0)),w.M['hs'])
        o=N.new('ShaderNodeOutputMaterial'); N.l.new(N.shmix(a,N.new('ShaderNodeBsdfTransparent').outputs[0],N.emit(hz)),o.inputs[0]); m.cycles.emission_sampling='NONE'; ob=w.add('veil',me,loc,(0,0,rad(-face)),1,m); ob.visible_shadow=False; ob.visible_diffuse=False
        w.veils=getattr(w,'veils',[])+[ob]; return ob
    def tick(w,t):
        for v in getattr(w,'veils',[]): v.color=(t/100,0,0,1)
    def look(w,p,tgt,fov=40,roll=0,focus=None,fstop=None):
        p=Vector(p); q=(Vector(tgt)-p).to_track_quat('-Z','Y'); w.cam.location=p; w.cam.rotation_mode='QUATERNION'; w.cam.rotation_quaternion=q@Matrix.Rotation(rad(roll),4,'Z').to_quaternion(); d=w.cam.data; d.angle=rad(fov)
        if focus is not None: d.dof.use_dof=True; d.dof.focus_distance=(Vector(focus)-p).length; d.dof.aperture_fstop=fstop or 1.4
        else: d.dof.use_dof=False
    def point(w,loc,e,col=(1,1,1),r=.3,area=None,rot=(0,0,0)):
        L=bpy.data.lights.new('p','AREA' if area else 'POINT'); L.energy=e; L.color=col
        if area: L.shape='RECTANGLE'; L.size,L.size_y=area
        else: L.shadow_soft_size=r
        return w.add('p',L,loc,rot)
    # ---------- people ----------
    def person(w,pose,loc=(0,0,0),yaw=0,res=.013,sc=1,wind=(0,0),mats=None,name=None):
        me=personmesh(pose,res,wind); ob=w.add('person',me,loc,(0,0,rad(yaw)),sc); w.dress(me); return ob
    def dress(w,me):
        if len(me.materials): return
        for m in(w.pbr('coat',(.022,.021,.024),.85,bump=(60,.25,.01)),w.pbr('skin',(.74,.70,.64),.38,spec=.5),w.pbr('trs',(.030,.029,.034),.8),w.pbr('shoe',(.012,.010,.009),.25,spec=.6),w.pbr('shirt',(.70,.68,.64),.8)): me.materials.append(m)
    def tie(w,name='tie'):
        me=bpy.data.meshes.new(name); me.materials.append(w.pbr('tiem',(.42,.030,.018),.6)); return w.add(name,me)

def mesh(name,V,F,smooth=True,mi=None,uv=None):
    me=bpy.data.meshes.new(name); V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); k=F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32))
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if uv is not None: l=me.uv_layers.new(name='uv'); l.data.foreach_set('uv',np.asarray(uv,np.float32)[F.ravel()].ravel())
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); return me
def setverts(ob,V,F,mats=True):
    old=ob.data; me=mesh('dyn',V,F)
    for m in old.materials: me.materials.append(m)
    ob.data=me; bpy.data.meshes.remove(old)
def boxmesh(size,bev=0):
    import bmesh
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=size,verts=b.verts)
    if bev: bmesh.ops.bevel(b,geom=b.edges[:]+b.verts[:],offset=bev,segments=3,affect='EDGES',profile=.5)
    me=bpy.data.meshes.new('box'); b.to_mesh(me); b.free()
    if bev: me.polygons.foreach_set('use_smooth',np.zeros(len(me.polygons),bool))
    return me
def cyl(r,h,n=64,r2=None):
    import bmesh
    b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h); me=bpy.data.meshes.new('cyl'); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    return me
def ball(r,n=4):
    import bmesh
    b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=n,radius=r); me=bpy.data.meshes.new('ball'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); return me
def roundrect(wd,ht,r,depth,n=10):
    "rounded slab standing in XZ, thickness along Y, origin at foot centre"
    a=np.linspace(0,math.pi/2,n); q=[]
    for cx,cz,o in((wd/2-r,ht-r,0),(-wd/2+r,ht-r,1),(-wd/2+r,r,2),(wd/2-r,r,3)): q+=[(cx+r*math.cos(t+o*math.pi/2),cz+r*math.sin(t+o*math.pi/2)) for t in a]
    import bmesh
    b=bmesh.new(); f=[b.verts.new((x,-depth/2,z)) for x,z in q]; k=[b.verts.new((x,depth/2,z)) for x,z in q]; b.faces.new(f); b.faces.new(k[::-1]); m=len(q)
    for i in range(m): b.faces.new((f[(i+1)%m],f[i],k[i],k[(i+1)%m]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new('rr'); b.to_mesh(me); b.free(); return me

# ---------- signed distance modelling ----------
def grid(lo,hi,res):
    ax=[np.arange(a,b+res,res,dtype=np.float32) for a,b in zip(lo,hi)]; return np.meshgrid(*ax,indexing='ij'),ax
def caps(P,a,b,r1,r2=None):
    r2=r1 if r2 is None else r2; a=np.asarray(a,float); b=np.asarray(b,float); ab=b-a; L=max(ab@ab,1e-9)
    t=np.clip(((P[0]-a[0])*ab[0]+(P[1]-a[1])*ab[1]+(P[2]-a[2])*ab[2])/L,0,1); return np.sqrt((P[0]-a[0]-t*ab[0])**2+(P[1]-a[1]-t*ab[1])**2+(P[2]-a[2]-t*ab[2])**2)-(r1+(r2-r1)*t)
def ell(P,c,r,ax=None):
    q=[P[i]-c[i] for i in range(3)]
    if ax is not None: q=[q[0]*ax[i][0]+q[1]*ax[i][1]+q[2]*ax[i][2] for i in range(3)]
    k0=np.sqrt(sum((q[i]/r[i])**2 for i in range(3))); k1=np.sqrt(sum((q[i]/r[i]**2)**2 for i in range(3)))+1e-9; return k0*(k0-1)/k1
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def sun_(ds,k):
    d=ds[0]
    for e in ds[1:]: d=smin(d,e,k)
    return d
def surf(d,ax,res,lab=None):
    V,F,_,_=marching_cubes(d,0,spacing=(res,)*3); V=V+np.array([a[0] for a in ax]); return V,F[:,::-1]

def limb(p,ab,side): return np.array([math.sin(ab)*side,math.sin(p)*math.cos(ab),-math.cos(p)*math.cos(ab)])
def joints(o):
    g=lambda k,d: o.get(k,d); J={}; le=rad(g('lean',0)); up=np.array([math.sin(rad(g('side',0))),math.sin(le),math.cos(le)*math.cos(rad(g('side',0)))]); up/=np.linalg.norm(up); fw=np.cross(up,[1,0,0]); fw=-fw if fw[1]<0 and abs(le)<1.6 else fw; rt=np.array([1.,0,0])
    J['pel']=np.zeros(3); J['ch']=up*.36; J['sh']=up*.50; J['nk']=up*.56; J['up'],J['fw']=up,fw
    hp=rad(g('head',0)); hd=up*math.cos(hp)+fw*math.sin(hp); J['hd']=J['nk']+hd*.17+fw*.012; J['hu']=hd
    for s,n in((-1,'L'),(1,'R')):
        p,a,e=[rad(v) for v in g('arm'+n,(4,8,12))]; J['s'+n]=J['sh']+rt*.185*s-up*.02; J['e'+n]=J['s'+n]+limb(p,a,s)*.29; J['h'+n]=J['e'+n]+limb(p+e,a*.55,s)*.27; J['hd'+n]=limb(p+e,a*.4,s)
        p,a,k=[rad(v) for v in g('leg'+n,(0,3,0))]; J['i'+n]=rt*.095*s; J['k'+n]=J['i'+n]+limb(p,a,s)*.43; J['f'+n]=J['k'+n]+limb(p-k,a*.6,s)*.43; J['ft'+n]=rad(g('foot'+n,0))
    lo=min(J['fL'][2],J['fR'][2])-.075; off=np.array([0,0,(-lo if g('ground',1) else g('z',0))])
    for k in J:
        if k not in('up','fw','hu','hdL','hdR','ftL','ftR'): J[k]=J[k]+off
    return J
def personmesh(o,res=.013,wind=(0,0)):
    "disk cache around _person"
    import hashlib,inspect
    k=hashlib.md5((repr(sorted(o.items()))+f'{res}{tuple(round(float(x),4) for x in wind)}'+inspect.getsource(_person)+inspect.getsource(joints)).encode()).hexdigest(); p=S+f'cache/p_{k}.npz'; os.makedirs(S+'cache',exist_ok=True)
    if not os.path.exists(p): V,F,M,J=_person(o,res,wind); q=p+f'.{os.getpid()}.npz'; np.savez(q,V=V.astype(np.float32),F=F.astype(np.int32),M=M.astype(np.int8),n=J['nk']+J['fw']*.074-J['up']*.012,fw=J['fw'],up=J['up']); os.replace(q,p)
    z=np.load(p); me=mesh('person',z['V'],z['F'],mi=z['M']); me['neck']=z['n'].tolist(); me['fw']=z['fw'].tolist(); me['up']=z['up'].tolist(); return me
def _person(o,res,wind):
    "tailored long coat over a suit; one clean surface per material"
    J=joints(o); pts=np.array([J[k] for k in('pel','hd','hL','hR','fL','fR','kL','kR','eL','eR')]); W=np.array([wind[0],wind[1],0.]); lo=pts.min(0)-.24+np.minimum(W,0); hi=pts.max(0)+.24+np.maximum(W,0); P,ax=grid(lo,hi,res)
    up,fw=J['up'],J['fw']; X=np.array([1.,0,0]); A=(X,fw,up); pel=J['pel']
    tor=sun_([ell(P,J['ch']+up*.0,(.168,.112,.21),A),caps(P,pel+up*.08,J['ch'],.118,.13),caps(P,J['sL']+up*.005,J['sR']+up*.005,.062)],.06)
    slv=[]
    for n in'LR':
        h=J['h'+n]; e=J['e'+n]; d=(h-e)/np.linalg.norm(h-e); fo=np.maximum(caps(P,e,h+d*.06,.050,.046),(P[0]-h[0])*d[0]+(P[1]-h[1])*d[1]+(P[2]-h[2])*d[2]+.012); slv.append(smin(caps(P,J['s'+n],e,.060,.048),fo,.02))
    body=tor
    for q in slv: body=smin(body,q,.028)
    sk=[]; hem=o.get('hem',.93)
    for n in'LR':
        i=J['i'+n]; k=J['k'+n]; d=(k-i)/np.linalg.norm(k-i); e=i+d*.43*hem+W*.5; dd=(e-i)/np.linalg.norm(e-i); sk.append((caps(P,i+up*.05,e+dd*.14,.108,.150),(P[0]-e[0])*dd[0]+(P[1]-e[1])*dd[1]+(P[2]-e[2])*dd[2]))
    m=(J['kL']+J['kR'])/2; e=pel+(m-pel)*hem-fw*.05+W; dd=(e-pel)/np.linalg.norm(e-pel); sk.append((caps(P,pel-fw*.01,e+dd*.14,.112,.150),(P[0]-e[0])*dd[0]+(P[1]-e[1])*dd[1]+(P[2]-e[2])*dd[2]))
    skirt=np.maximum(sun_([a for a,_ in sk],.09),np.minimum.reduce([b for _,b in sk])); th=np.arctan2(P[1]-pel[1],P[0]-pel[0]); zz=ss(pel[2]+.05,pel[2]-.35,P[2]) if o.get('ground',1) else .4
    skirt=skirt+.013*np.sin(th*9+2.2*np.sin(P[2]*7+th))*zz; coat=smin(body,skirt,.05)+.0028*np.sin(P[2]*34+P[0]*20+2*np.sin(P[1]*17))
    belt=np.maximum(np.abs((P[0]-pel[0])*up[0]+(P[1]-pel[1])*up[1]+(P[2]-pel[2])*up[2]-.105)-.022,coat-.006); coat=np.minimum(coat,belt)
    q=[P[i]-J['nk'][i] for i in range(3)]; al=q[0]*up[0]+q[1]*up[1]+q[2]*up[2]; rd=np.sqrt(np.maximum(q[0]**2+q[1]**2+q[2]**2-al**2,0)); fl=(q[0]*fw[0]+q[1]*fw[1]+q[2]*fw[2]); col=np.maximum(np.abs(rd-.074+.10*al)-.012,np.abs(al+.012+.10*fl)-.052); coat=smin(coat,col,.012)
    vcut=caps(P,J['nk']+fw*.085+up*.02,J['ch']+fw*.15-up*.02,.052,.004); lap=np.maximum(np.abs(vcut-.012)-.013,np.abs(body)-.011); coat=np.minimum(np.maximum(coat,-vcut),lap); shirt=np.maximum(tor+.006,vcut-.03); shirt=np.minimum(shirt,np.maximum(np.abs(rd-.060)-.006,np.abs(al-.004+.10*fl)-.045))
    hh=J['hu']; hf=np.cross(hh,X); hf=-hf if hf@fw<0 else hf; HA=(X,hf,hh); c=J['hd']-hh*.012; e=lambda o_,r:ell(P,c+X*o_[0]+hf*o_[1]+hh*o_[2],r,HA)
    head=sun_([e((0,-.012,.028),(.074,.094,.088)),e((0,.022,-.050),(.053,.062,.066)),e((0,.055,-.088),(.026,.026,.022))],.045); head=smin(head,sun_([caps(P,c+hf*.086+hh*.018,c+hf*.106-hh*.022,.008,.013)],.01),.022)
    for s in(-1,1): head=-smin(-head,e((.031*s,.104,.022),(.020,.020,.013)),.018); head=smin(head,e((.074*s,-.004,-.008),(.009,.018,.028)),.008)
    head=smin(head,e((0,.082,-.056),(.022,.012,.007)),.012); skin=smin(head,caps(P,J['nk']-up*.06,c-hh*.05,.050,.046),.025); hds=[]
    for n in'LR':
        hd=J['hd'+n]; w0=J['h'+n]; cr=np.cross(hd,X); cr=cr if cr[1]>0 else -cr; hds.append(sun_([ell(P,w0+hd*.035,(.022,.038,.052),(X,cr,hd)),caps(P,w0+hd*.07+cr*.012,w0+hd*.135+cr*.016,.015,.009),caps(P,w0+hd*.07-cr*.014,w0+hd*.13-cr*.012,.015,.009),caps(P,w0+hd*.01+cr*.02,w0+hd*.065+cr*.055,.012,.009)],.014))
    skin=np.minimum(skin,np.minimum(*hds)); trs=np.minimum(*[smin(caps(P,J['i'+n],J['k'+n],.078,.058),caps(P,J['k'+n],J['f'+n],.058,.050),.03) for n in'LR'])+.002*np.sin(P[2]*40+P[0]*30); sh=[]
    for n in'LR':
        f=J['f'+n]; t=J['ft'+n]; dr=np.array([0,math.cos(t),math.sin(t)]); u=np.array([0,-math.sin(t),math.cos(t)]); sh.append(smin(caps(P,f-u*.028-dr*.03,f-u*.040+dr*.15,.040,.032),caps(P,f,f-u*.02,.045),.03))
    VV,FF,MI=[],[],[]; k=0
    for i,d in enumerate((coat,skin,trs,np.minimum(*sh),shirt)):
        d=np.pad(d,1,constant_values=.05); v,f=surf(d,[a[:1]-res for a in ax],res); VV.append(v); FF.append(f+k); MI.append(np.full(len(f),i)); k+=len(v)
    return np.concatenate(VV),np.concatenate(FF),np.concatenate(MI),J
def tiegeo(neck,fw,up,wind,t,amt=.8,L=.62,n=18):
    "ribbon that hangs from the neck and streams in the wind (all in the person's local space)"
    p=np.array(neck,float); fw=np.array(fw); dn=-np.array(up); W=np.array([*wind,0.]); wl=np.linalg.norm(W); W=W/wl if wl>1e-6 else np.zeros(3); V=[]; side=np.cross(dn,fw); side/=np.linalg.norm(side)
    for i in range(n):
        s=i/(n-1); k=amt*ss(.18,.6,s) if wl>1e-6 else 0; d=dn*(1-k)+W*k+np.array([0,0,.35*math.sin(6.5*s-9*t)+.12*math.sin(11*s-15*t+1)])*k+np.array([.3*math.sin(5*s-7*t),.2*math.cos(4*s-8*t),0])*k; d/=np.linalg.norm(d); p=p+d*L/(n-1); b=(p-np.array(neck))@fw; p=p-fw*min(0,b)  # never sinks into the coat
        wd=(.020+.026*s) if i<n-2 else (.03 if i==n-2 else .004); wv=side*(1-.5*k)+np.array([0,0,.5*k]); wv/=np.linalg.norm(wv); q=p+fw*(.022+.070*ss(0,.22,s)); V+=[q-wv*wd,q+wv*wd]
    V=np.array(V); F=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(n-1)]; return V,np.array(F)
def walkpose(ph,lean=6,arms=1,brief=False):
    a=2*math.pi*ph; sL,sR=math.sin(a),math.sin(a+math.pi); kn=lambda s,p: 6+46*max(0,math.sin(p+1.9))**2
    return dict(lean=lean,head=6,legL=(24*sL+2,3,kn(sL,a)),legR=(24*sR+2,3,kn(sR,a+math.pi)),footL=-18*max(0,-sL)+10*max(0,sL),footR=-18*max(0,-sR)+10*max(0,sR),armL=(-20*sL*arms,8,14),armR=((-4 if brief else -20*sR*arms),7,8 if brief else 14))
STAND=dict(lean=0,head=0); 
SIT=dict(lean=-4,head=6,legL=(88,8,72),legR=(80,8,58),armL=(34,12,30),armR=(34,12,30),ground=0)
LIE=dict(lean=0,head=18,legL=(4,5,4),legR=(12,6,30),armL=(58,-17,58),armR=(58,-17,58),ground=0)
FALL=dict(lean=18,head=-24,legL=(-20,14,55),legR=(46,16,30),armL=(150,38,18),armR=(172,46,-10),ground=0)
STAR=dict(lean=0,head=-6,legL=(4,22,8),legR=(-2,24,4),armL=(12,82,6),armR=(8,86,4),ground=0)
def cachedmesh(key,fn):
    p=S+'cache/'+key+'.npz'; os.makedirs(S+'cache',exist_ok=True)
    if not os.path.exists(p): V,F=fn(); np.savez(p+f'.{os.getpid()}.npz',V=V.astype(np.float32),F=F.astype(np.int32)); os.replace(p+f'.{os.getpid()}.npz',p)
    z=np.load(p); return mesh(key,z['V'],z['F'])
def field(shape,s,seed):
    g=gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32),s); return g/g.std()
def brain():
    "unit brain, ~2 long (Y), 1.6 wide, 1.45 tall, foot of the cortex near z=0"
    def fn():
        r=.0105; P,ax=grid((-1,-1.2,-.55),(1,1.2,1.1),r); sh=P[0].shape; hs=[]
        for s in(-1,1): hs.append(sun_([ell(P,(.36*s,-.05,.42),(.44,.98,.56)),ell(P,(.40*s,.12,.10),(.36,.62,.32))],.1))
        w=[field(sh,14,k)*.05 for k in(1,2)]; f=field(sh,3.5,5); ridge=1-np.exp(-np.abs(f)/.40); d=np.minimum(*hs); shell=np.exp(-(np.clip(-d,0,1)/.2)); d=np.minimum(hs[0]+.0,hs[1]+.0)-.035+.085*(1-ridge)
        cb=ell(P,(0,-.78,-.10),(.52,.36,.27))+.022*np.sin(P[2]*62+4*w[0]/.05*.3); st=caps(P,(0,-.42,-.1),(0,-.52,-.6),.17,.12); d=gaussian_filter(np.minimum(d,smin(cb,st,.05)).astype(np.float32),.8); return surf(d,ax,r)
    return cachedmesh('brain5',fn)
def tube(P,pts,rad_,k=.02,n=22):
    "smooth tapered tube through points (Catmull-Rom)"
    p=np.array(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); m=len(pts)-1; q=[]
    for u in np.linspace(0,m-1e-6,n+1): i=int(u); f=u-i; a,b,c,d=p[i:i+4]; q.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    r=np.interp(np.linspace(0,1,n+1),np.linspace(0,1,len(rad_)),rad_); D=np.full(P[0].shape,9.,np.float32)
    for i in range(n): D=np.minimum(D,caps(P,q[i],q[i+1],r[i],r[i+1]))
    return D
def cat(part):
    "boxing cat, unit = 1 tall (paws separate, pivot at the shoulder)"
    def body():
        r=.0075; P,ax=grid((-.45,-.42,-.03),(.45,.62,1.18),r)
        tor=sun_([ell(P,(0,-.05,.30),(.185,.19,.22)),ell(P,(0,.0,.52),(.145,.135,.20)),ell(P,(0,.02,.66),(.13,.11,.10))],.10)
        hl=[sun_([ell(P,(.13*s,.0,.17),(.085,.145,.135)),caps(P,(.13*s,-.03,.09),(.135*s,.03,.045),.05),caps(P,(.135*s,-.02,.035),(.14*s,.15,.032),.042,.045)],.05) for s in(-1,1)]
        H=(0,.075,.845); hd=sun_([ell(P,H,(.140,.120,.115)),ell(P,(0,.165,.812),(.062,.055,.045)),ell(P,(.055,.13,.80),(.05,.05,.04)),ell(P,(-.055,.13,.80),(.05,.05,.04))],.035); hd=smin(hd,ell(P,(0,.214,.832),(.016,.013,.011)),.012)
        ea=[]
        for s in(-1,1): e=caps(P,(.084*s,.055,.925),(.128*s,.045,1.085),.060,.005); e=np.maximum(e,-caps(P,(.088*s,.122,.93),(.126*s,.080,1.05),.040,.004)); ea.append(e)
        ey=[ell(P,(.058*s,.190,.866),(.034,.030,.026)) for s in(-1,1)]; d=sun_([tor]+hl,.05); d=smin(d,sun_([hd]+ea,.02),.06); d=np.maximum(d,-np.minimum(*ey)); tl=[]; q=[(0,-.2,.12),(.10,-.32,.08),(.24,-.34,.14),(.32,-.30,.30),(.29,-.27,.46),(.33,-.26,.60)]
        d=smin(d,tube(P,q,(.052,.046,.044,.042,.036)),.05); f=field(d.shape,5,3); return surf(gaussian_filter((d+.0012*f).astype(np.float32),.8),ax,r)
    def eyes():
        r=.0035; P,ax=grid((-.12,.10,.78),(.12,.26,.92),r); return surf(np.minimum(np.minimum(*[ell(P,(.056*s,.178,.868),(.030,.026,.030)) for s in(-1,1)]),ell(P,(0,.214,.834),(.019,.016,.013))),ax,r)
    def paw():
        r=.006; P,ax=grid((-.12,-.12,-.14),(.12,.50,.16),r); d=smin(tube(P,[(0,0,0),(0,.10,-.036),(0,.21,-.045),(0,.31,-.005),(0,.385,.05)],(.064,.058,.052,.047,.046)),ell(P,(0,.388,.05),(.062,.056,.06)),.03)
        for x in(-.034,0,.034): d=smin(d,ell(P,(x,.428,.068),(.021,.024,.026)),.008)
        return surf(d,ax,r)
    return cachedmesh('cat5_'+part,dict(body=body,paw=paw,eyes=eyes)[part])
def cucumber():
    def fn():
        r=.006; P,ax=grid((-.2,-.2,-.06),(.2,.24,1.08),r); q=[(0,0,.1),(0,.015,.35),(0,.02,.6),(0,.0,.9)]; d=sun_([caps(P,a,b,.118,.112) for a,b in zip(q[:-1],q[1:])],.02); th=np.arctan2(P[1],P[0]); d=d+.004*np.cos(th*9); g=field(d.shape,4.2,8); d=d-.013*np.clip(g-1.35,0,.6)/.6; d=smin(d,caps(P,(0,0,1.0),(.01,-.02,1.05),.022),.03); return surf(d,ax,r)
    return cachedmesh('cuke2',fn)

# ---------- props ----------
def boxes(L):
    "one mesh from [(size,loc,mat_index[,rotz])]"
    V=[];F=[];M=[];C=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); Q=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
    for i,b in enumerate(L):
        v=C*np.array(b[0]); 
        if len(b)>3: a=rad(b[3]); v=v@np.array([[math.cos(a),math.sin(a),0],[-math.sin(a),math.cos(a),0],[0,0,1]])
        V.append(v+np.array(b[1])); F.append(Q+8*i); M+=[b[2]]*6
    return mesh('boxes',np.concatenate(V),np.concatenate(F),smooth=False,mi=M)
def withm(me,*m):
    for x in m: me.materials.append(x)
    return me
def octa(P,r):
    "tiny droplets / grains at points P (n,3) with radii r"
    O=np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],float); T=np.array([[0,2,4],[2,1,4],[1,3,4],[3,0,4],[2,0,5],[1,2,5],[3,1,5],[0,3,5]]); n=len(P); V=(P[:,None]+O[None]*np.asarray(r).reshape(-1,1,1)).reshape(-1,3); return V,(T[None]+6*np.arange(n)[:,None,None]).reshape(-1,3)
class Burst:
    def __init__(b,w,pos,n,vh,vz,r,mat,seed=0,g=9.8,spread=.4,drift=(0,0),floor=None):
        R=np.random.default_rng(seed); a=R.uniform(0,2*math.pi,n); q=R.uniform(.25,1,n)**.7; b.p=np.array(pos)+np.stack([np.cos(a),np.sin(a),0*a],1)*spread*R.uniform(.3,1,n)[:,None]; b.v=np.stack([np.cos(a)*vh*q+drift[0],np.sin(a)*vh*q+drift[1],vz*R.uniform(.25,1,n)**1.4],1); b.r=r*R.uniform(.3,1,n)**2; b.g=g; b.f=pos[2] if floor is None else floor; me=bpy.data.meshes.new('b'); me.materials.append(mat); b.o=w.add('burst',me)
    def at(b,t):
        if t<=0: V,F=octa(np.array([[0,0,-900.]]),[.001])
        else:
            p=b.p+b.v*t; p[:,2]-=.5*b.g*t*t; k=p[:,2]>b.f-.05; p=p[k]; V,F=octa(p,b.r[k]) if len(p) else octa(np.array([[0,0,-900.]]),[.001])
        setverts(b.o,V,F)
def thumbmesh():
    def fn():
        r=.0085; P,ax=grid((-.42,-.36,-.02),(.42,.36,1.12),r); d=smin(ell(P,(0,0,.34),(.235,.17,.25)),ell(P,(.05,-.05,.35),(.20,.135,.23)),.05); 
        for i in range(4): z=.52-.115*i; d=smin(d,caps(P,(-.17,-.13,z),(.12,-.185,z-.004),.066,.060),.022); d=smin(d,caps(P,(.13,-.18,z-.004),(.17,-.05,z-.004),.056,.06),.02)
        d=smin(d,sun_([caps(P,(-.10,.02,.48),(-.13,-.02,.70),.105,.080),caps(P,(-.13,-.02,.70),(-.105,.015,.96),.078,.068)],.03),.05); d=smin(d,caps(P,(.0,.03,.16),(.02,.04,-.2),.17,.15),.05); return surf(gaussian_filter(d.astype(np.float32),.7),ax,r)
    return cachedmesh('thumb4',fn)
def pillowmesh(sx,sy,sz,seed=1):
    def fn():
        n=60; u=np.linspace(-1,1,n); X,Y=np.meshgrid(u,u,indexing='ij'); e=np.clip((1-X**8)*(1-Y**8),0,1)**.42; f=gaussian_filter(np.random.default_rng(seed).standard_normal((n,n)),4); f=f/f.std()*.10; Z=e*(1+f); V=np.concatenate([np.stack([X*sx/2,Y*sy/2,Z*sz/2],-1).reshape(-1,3),np.stack([X*sx/2,Y*sy/2,-Z*sz/2],-1).reshape(-1,3)]); i=(np.arange(n-1)[:,None]*n+np.arange(n-1)).ravel(); F=np.stack([i,i+n,i+n+1,i+1],-1); return V,np.concatenate([F,F[:,::-1]+n*n])
    return cachedmesh(f'pil_{sx}_{sy}_{sz}_{seed}',fn)
def feed():
    "original scrolling feed strip (no real app, no real clips)"
    p=S+'feed.png'
    if os.path.exists(p): return p
    from PIL import Image,ImageDraw
    W,H=540,1120*5; im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im); cols=[((22,150,170),(120,225,225)),((235,120,50),(255,205,110)),((95,60,190),(240,120,190)),((30,120,70),(170,220,90)),((200,45,60),(255,150,90))]
    for i,(a,b) in enumerate(cols):
        y0=i*1120
        for y in range(1120): u=y/1120; d.line([(0,y0+y),(W,y0+y)],fill=tuple(int(a[k]+(b[k]-a[k])*u) for k in range(3)))
        cx,cy=270,y0+500; w=(255,255,255); k=(25,20,30)
        if i==0: d.rectangle((40,cy+90,500,cy+300),fill=(10,90,200)); d.ellipse((180,cy-170,250,cy-100),fill=w); d.line([(225,cy-105),(300,cy+20)],fill=w,width=46); d.line([(300,cy+20),(390,cy-40)],fill=w,width=26); d.line([(300,cy+20),(370,cy+80)],fill=w,width=26); d.line([(240,cy-70),(150,cy-10)],fill=w,width=22); d.line([(245,cy-60),(330,cy-110)],fill=w,width=22)
        if i==1: d.ellipse((150,cy-130,390,cy+90),fill=k); d.polygon([(160,cy-60),(170,cy-210),(255,cy-120)],fill=k); d.polygon([(380,cy-60),(370,cy-210),(285,cy-120)],fill=k); [d.ellipse((x,cy-55,x+48,cy+5),fill=(250,230,60)) for x in(195,297)]; [d.ellipse((x+17,cy-52,x+31,cy+2),fill=k) for x in(195,297)]; d.rounded_rectangle((120,cy+130,420,cy+220),45,fill=(50,160,50))
        if i==2: d.polygon([(200,cy-130),(200,cy+130),(400,cy)],fill=w)
        if i==3: d.rounded_rectangle((190,cy-60,350,cy+60),20,fill=k); d.rounded_rectangle((180,cy-220,215,cy+60),15,fill=k); d.line([(270,cy+60),(270,cy+150)],fill=k,width=18); d.line([(180,cy+170),(360,cy+150)],fill=k,width=18); d.ellipse((230,cy-190,300,cy-120),fill=w); d.line([(262,cy-120),(270,cy)],fill=w,width=44)
        if i==4: [d.ellipse((x,cy-120,x+170,cy+50),fill=w) for x in(110,260)]; d.polygon([(122,cy+5),(418,cy+5),(270,cy+190)],fill=w)
        for j in range(3): d.ellipse((455,y0+620+j*110,515,y0+680+j*110),fill=(255,255,255))
        d.rounded_rectangle((36,y0+980,330,y0+1006),12,fill=w); d.rounded_rectangle((36,y0+1026,240,y0+1046),10,fill=(235,235,235))
    im.save(p+'.tmp.png'); os.replace(p+'.tmp.png',p); return p
class Phone:
    def __init__(b,w,ht,loc,yaw=0,st=1.3,sink=0,name=None):
        wd=ht*.48; b.w=w; root=w.add('ph',None,(loc[0],loc[1],loc[2]-sink),(0,0,rad(yaw))); b.root=root; o=w.add('phone',roundrect(wd,ht,ht*.055,ht*.045),mat=w.pbr('phoneb',(.012,.012,.014),.22,spec=.6)); o.parent=root; b.v=None
        if 'screen' in w.mats: m=w.mats['screen']; b.v=w.scr
        else:
            def bd(N):
                uv=N.new('ShaderNodeUVMap'); x=N.xyz(uv.outputs[0]); v=N.new('ShaderNodeValue'); b.v=w.scr=v; c=N.new('ShaderNodeCombineXYZ'); N.put(c.inputs[0],x[0]); N.put(c.inputs[1],N.m('ADD',N.m('DIVIDE',x[1],5),v.outputs[0])); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(feed()); t.extension='REPEAT'; N.l.new(c.outputs[0],t.inputs[0]); e=N.new('ShaderNodeValue'); e.outputs[0].default_value=st; w.scre=e; return N.emit(t.outputs[0],e.outputs[0])
            m=w.mat('screen',bd)
        me=roundrect(wd*.93,ht*.96,ht*.042,ht*.002); q=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',q); q=q.reshape(-1,3); ly=me.uv_layers.new(name='uv'); li=np.zeros(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); ly.data.foreach_set('uv',np.stack([q[li,0]/(wd*.93)+.5,q[li,2]/(ht*.96)],1).astype(np.float32).ravel()); sc=w.add('screen',me,(0,-ht*.0236,ht*.02),mat=m); sc.parent=root; b.ht=ht; b.wd=wd
    def scroll(b,t,per=1.4,snap=.35): k=math.floor(t/per); f=(t/per-k)*per; b.v.outputs[0].default_value=(-(k+float(ss(0,snap,f))))/5
    def glow(b,e,col=(.75,.85,1),dist=None): L=b.w.point((0,-b.ht*.05,b.ht*.5),e,col,area=(b.wd,b.ht),rot=(rad(-90),0,0)); L.parent=b.root; L.data.spread=rad(150); L.visible_camera=False; return L
def bed(w,loc,yaw=0):
    r=w.add('bed',None,loc,(0,0,rad(yaw))); wd=w.pbr('wood',(.10,.055,.03),.5,bump=(20,.3,.004)); lin=w.pbr('linen',(.62,.58,.52),.9); bl=w.pbr('blank',(.16,.05,.035),.95,bump=(30,.4,.01))
    for o in(w.add('f',withm(boxes([((1.7,2.2,.14),(0,0,.34),0),((1.7,.07,1.05),(0,-1.1,.62),0),((1.7,.07,.62),(0,1.1,.42),0)]+[((.09,.09,.4),(x,y,.15),0) for x in(-.8,.8) for y in(-1.05,1.05)]),wd)),w.add('m',pillowmesh(1.62,2.1,.34,3),(0,0,.52),mat=lin),w.add('p',pillowmesh(.95,.5,.24,5),(0,-.74,.76),(rad(14),0,0),mat=lin),w.add('b',pillowmesh(1.72,1.05,.20,8),(0,.56,.70),mat=bl)): o.parent=r
    return r
def chair(w,loc=(0,0,0)):
    r=w.add('chair',None,loc); k=w.pbr('plast',(.02,.02,.022),.45); f=w.pbr('fab',(.05,.06,.08),.95); me=w.pbr('chrome',(.55,.55,.56),.25,1)
    L=[w.add('s',pillowmesh(.52,.52,.14,2),(0,0,.50),mat=f),w.add('bk',pillowmesh(.48,.62,.12,4),(0,-.27,.86),(rad(82),0,0),mat=f),w.add('po',cyl(.028,.3),(0,0,.30),mat=me)]
    for i in range(5): a=i*2*math.pi/5; L.append(w.add('lg',boxmesh((.30,.045,.035)),(.15*math.cos(a),.15*math.sin(a),.13),(0,0,a),mat=k)); L.append(w.add('wh',ball(.045,2),(.30*math.cos(a),.30*math.sin(a),.05),mat=k))
    L.append(w.add('sp',boxmesh((.05,.05,.35)),(0,-.29,.62),mat=k))
    for o in L: o.parent=r
    return r
def briefcase(w,loc=(0,0,0),rot=(0,0,0)):
    r=w.add('case',None,loc,rot); le=w.pbr('leath',(.11,.045,.02),.45,bump=(90,.3,.002)); br=w.pbr('brass',(.60,.42,.16),.3,1)
    for o in(w.add('c',boxmesh((.46,.12,.32),.02),(0,0,.16),mat=le),w.add('st',withm(boxes([((.03,.126,.325),(x,0,.16),0) for x in(-.13,.13)]+[((.14,.022,.022),(0,0,.375),0),((.018,.022,.06),(-.07,0,.345),0),((.018,.022,.06),(.07,0,.345),0)]),w.pbr('leath2',(.05,.02,.01),.5))),w.add('l',withm(boxes([((.035,.01,.03),(x,s*.066,.27),0) for x in(-.13,.13) for s in(-1,1)]),br))): o.parent=r
    return r
def doormesh(): return boxes([((.12,.16,2.3),(-.56,0,1.1),0),((.12,.16,2.3),(.56,0,1.1),0),((1.24,.16,.12),(0,0,2.25),0),((1.0,.06,2.2),(0,0,1.09),1)]+[((.36,.075,.62),(x,0,z),2) for x in(-.22,.22) for z in(.55,1.55)]+[((.05,.18,.05),(.40,0,1.05),3)])
def text3d(w,txt,size,depth,mat,loc,rot=(0,0,0),font='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',al='CENTER',bev=0):
    c=bpy.data.curves.new('t','FONT'); c.body=txt; c.size=size; c.extrude=depth/2; c.bevel_depth=bev; c.align_x=al; c.align_y='BOTTOM'; c.font=bpy.data.fonts.load(font,check_existing=True); return w.add('txt',c,loc,(rad(90)+rot[0],rot[1],rot[2]),1,mat)
