# python3 cover.py render [pct] | text
import sys; import shots as Q  # before kit: kit puts ../little_stupid first on the path
from kit import *
if sys.argv[1]=='render':
    w=Cyber('neon',az=118,seed=5,el=34,moon=9,moon_az=2,moon_el=20,samples=5); w.street(z=-14); R=np.random.default_rng(8); I=[]
    for _ in range(150):
        x,y=R.uniform(-75,75),R.uniform(-25,190)
        if (abs(x+13)<16 and 38<y<84) or (abs(x-15)<9 and 45<y<74) or (y<34 and abs(x)<22): continue
        I.append((x,y,R.uniform(6,11),R.uniform(6,11),R.uniform(8,17)+(max(0,y-90)*.25),-14))
    w.city(I,.5,3); w.skyline(r0=260,r1=900,gap=8,seed=6); a0=-122; C,PW=Q.catobj(w,(-19,60,-9),a0,46); w.add('cuke',cucumber(),(19.5,58,-10),(0,rad(8),0),44,w.cel('cuke',(.10,.80,.12),rim=1.1,spec=.8,glow=.10)); R_=Matrix.Rotation(rad(a0),3,'Z')
    for (o,s),k in zip(PW,(0,1)): o.location=Vector((-19,60,-9))+R_@Vector((s*5.5,3.7+2.6*k,31)); o.rotation_euler=(rad(22-34*k),0,rad(a0+22-s*8))
    for i in range(3): Burst(w,(10,50,26),140,16,14,.32,w.neon('spk',YL,3),i,g=18,spread=1.5,floor=-99).at(.35+.1*i)
    P=dict(STAND,head=6,armL=(34,-4,96),armR=(4,8,12)); m=Q.Man(w,P,.10,-57,176,res=.008,wind=(1,.1),amt=.6,face='tired'); J=joints(P); HL=J['hL']+J['hdL']*.10; a=rad(176); hp=Vector((.10+HL[0]*math.cos(a)-HL[1]*math.sin(a),-57+HL[0]*math.sin(a)+HL[1]*math.cos(a),HL[2]-.02)); ph=w.add('ph',roundrect(.088,.17,.011,.011),hp,mat=w.cel('pb',(.05,.05,.10),rim=1)); ph.rotation_mode='QUATERNION'; ph.rotation_quaternion=(hp-Vector((.10,-57,1.62))).to_track_quat('Y','Z')
    m.at(1); w.look((.02,-59.9,1.05),(.02,-57,1.98),42); w.s.render.resolution_percentage=int(sys.argv[2]) if len(sys.argv)>2 else 100; shoot(w,S+'ccover.png')
else:
    im=Image.open(S+'ccover.png').convert('RGB').resize((1080,1920),Image.LANCZOS); B='/usr/share/fonts/opentype/inter/Inter-Black.otf'; y=120
    for t,s,c in((('KENAPA ORANG',112,(255,255,255)),('PANDAI TENGOK',106,(255,255,255)),('VIDEO',196,(255,214,30)),('BENGONG',182,(255,214,30))) if os.environ.get('LS_BM') else (('WHY SMART',128,(255,255,255)),('PEOPLE WATCH',108,(255,255,255)),('STUPID',196,(255,214,30)),('VIDEOS',196,(255,214,30)))):
        f=ImageFont.truetype(B,s); L=Image.new('L',im.size,0); ImageDraw.Draw(L).text((540,y),t,font=f,fill=255,anchor='ma'); 
        sh=L.filter(ImageFilter.MaxFilter(15)); im.paste((18,6,34),(0,0),sh)
        for dx,k in((-9,(20,215,255)),(9,(255,30,140))): im.paste(k,(0,0),Image.composite(L.transform(L.size,Image.AFFINE,(1,0,-dx,0,1,0)),Image.new('L',im.size,0),sh.transform(L.size,Image.AFFINE,(1,0,0,0,1,0))))
        im.paste(c,(0,0),L); y+=int(s*.98)
    im.save(H if 0 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../videos/little_stupid'+('_bm' if os.environ.get('LS_BM') else '')+'_cover.jpg'),quality=93)
