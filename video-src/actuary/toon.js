// 2D ink-cartoon drawing (host, bolt mascot, faces) on canvas, used as cards and decals in the 3D world
export const INK='#1d1222';
const C=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
export {C as mk};
export function rr(g,x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function path(g,p,close){g.beginPath();p.forEach((q,i)=>q.length==2?(i?g.lineTo(...q):g.moveTo(...q)):q.length==4?g.quadraticCurveTo(...q):g.bezierCurveTo(...q));close&&g.closePath()}

// ---- faces: centred at 0,0, unit = eye distance about 120 ----
export function face(g,k,o={}){
  const L=o.lw||13;g.save();g.lineCap='round';g.lineJoin='round';g.strokeStyle=g.fillStyle=o.ink||INK;g.lineWidth=L;const e=o.e||62;
  const dot=(x,y,r=15)=>{g.beginPath();g.ellipse(x,y,r,r*1.25,0,0,7);g.fill()},arc=(x,up)=>{g.beginPath();up?g.arc(x,8,26,Math.PI*1.12,Math.PI*1.88):g.arc(x,-10,26,Math.PI*.12,Math.PI*.88);g.stroke()};
  const mouth=(w,h)=>{const mp=()=>path(g,[[-w,58],[0,66,w,54],[w*.86,58+h*1.35,0,58+h*1.35],[-w*.9,58+h*1.2,-w,58]],1);mp();g.fillStyle='#6d1420';g.fill();g.save();g.clip();g.fillStyle='#fff';g.fillRect(-w,48,2*w,h*.32+8);g.fillStyle='#e2606a';g.beginPath();g.ellipse(0,64+h*1.25,w*.6,h*.42,0,0,7);g.fill();g.restore();mp();g.lineWidth=L*.8;g.stroke();g.fillStyle=g.strokeStyle};
  const line=(a)=>{path(g,a);g.stroke()};
  if(k=='happy'){arc(-e,1);arc(e,1);mouth(44,34)}
  if(k=='smile'){arc(-e,1);arc(e,1);line([[-30,58],[0,82,30,58]])}
  if(k=='talk'){dot(-e,0);dot(e,0);mouth(30,24)}
  if(k=='neutral'){dot(-e,0);dot(e,0);line([[-24,64],[0,76,24,64]])}
  if(k=='blink'){line([[-e-20,2],[-e,10,-e+20,2]]);line([[e-20,2],[e,10,e+20,2]]);line([[-24,64],[0,76,24,64]])}
  if(k=='think'){dot(-e+8,-8);dot(e+8,-8);line([[-20,70],[4,58,28,66]]);line([[-e-26,-48],[-e,-58,-e+24,-46]]);line([[e-20,-58],[e+6,-74,e+34,-58]])}
  if(k=='wow'){for(const s of[-1,1]){g.beginPath();g.arc(s*e,-4,34,0,7);g.fillStyle='#fff';g.fill();g.lineWidth=L*.8;g.stroke();g.fillStyle=INK;dot(s*e,-4,11)}g.beginPath();g.ellipse(0,78,24,32,0,0,7);g.fillStyle='#6d1420';g.fill();g.stroke()}
  if(k=='cool'){g.fillStyle='#16121d';for(const s of[-1,1]){path(g,[[s*8,-28],[s*(e+44),-34],[s*(e+38),24,s*e,26],[s*18,24,s*8,-28]],1);g.fill()}line([[-e-44,-30],[e+44,-30]]);g.fillStyle='rgba(255,255,255,.75)';g.fillRect(-e-20,-22,20,8);g.fillRect(e-20,-22,20,8);g.strokeStyle=o.ink||INK;line([[-26,62],[8,78,36,52]])}
  if(k=='sleep'){line([[-e-24,2],[-e,16,-e+24,2]]);line([[e-24,2],[e,16,e+24,2]]);g.beginPath();g.ellipse(4,68,14,18,0,0,7);g.fillStyle='#6d1420';g.fill();g.stroke()}
  if(k=='worry'){dot(-e,4,12);dot(e,4,12);line([[-e-26,-34],[-e+20,-50]]);line([[e+26,-34],[e-20,-50]]);line([[-34,70],[-22,58,-11,70],[0,82,11,70],[22,58,34,70]]);g.fillStyle='#8fdcff';path(g,[[e+62,-60],[e+92,-14,e+62,-10],[e+34,-14,e+62,-60]],1);g.fill();g.lineWidth=5;g.stroke()}
  if(k=='bored'){for(const s of[-1,1]){g.beginPath();g.arc(s*e,-2,18,0,Math.PI);g.fill();line([[s*e-28,-4],[s*e+28,-4]])}line([[-26,68],[26,68]])}
  if(k=='strain'){for(const s of[-1,1]){line([[s*(e+24),-20],[s*(e-18),0],[s*(e+24),18]])}rr(g,-38,50,76,34,10);g.fillStyle='#fff';g.fill();g.lineWidth=L*.7;g.stroke();line([[-13,50],[-13,84]]);line([[13,50],[13,84]])}
  if(k=='strict'){dot(-e,6);dot(e,6);line([[-e-30,-46],[-e+26,-24]]);line([[e+30,-46],[e-26,-24]]);line([[-22,72],[0,62,22,72]])}
  g.restore()}

// ---- the host: teal shirt, bean head, brown hair (same person as the Dunning-Kruger and octopus episodes) ----
export function host(g,{f='smile',L=[118,760],R=[482,760],tilt=0,bob=0,hold=null,legs=1}={}){ // canvas 600x1000, soles at 975
  g.clearRect(0,0,600,1000);g.save();g.lineCap='round';g.lineJoin='round';g.translate(0,bob);
  if(legs){for(const s of[-1,1]){g.strokeStyle=INK;g.lineWidth=20;path(g,[[300+s*48,820],[300+s*54,948-bob]]);g.stroke();g.fillStyle=INK;g.beginPath();g.ellipse(300+s*66,958-bob,36,17,0,0,7);g.fill()}}
  const arm=(s,h)=>{const x=300+s*96,y=560,mx=(x+h[0])/2+s*26,my=(y+h[1])/2+24;for(const[c,w]of[[INK,40],['#0f7276',18]]){g.strokeStyle=c;g.lineWidth=w;path(g,[[x,y],[mx,my,h[0],h[1]]]);g.stroke()}g.fillStyle=INK;g.beginPath();g.arc(h[0],h[1],27,0,7);g.fill();g.fillStyle='#f3c391';g.beginPath();g.arc(h[0],h[1],15,0,7);g.fill()};
  arm(-1,L);
  const b=()=>path(g,[[232,470],[190,640,176,740],[180,848,300,850],[420,848,424,740],[410,640,368,470]],1);b();let q=g.createLinearGradient(180,0,430,0);q.addColorStop(0,'#17989a');q.addColorStop(.55,'#0f8084');q.addColorStop(1,'#084d57');g.fillStyle=q;g.fill();g.lineWidth=20;g.strokeStyle=INK;g.stroke();
  for(const y of[560,640,720]){g.fillStyle='#ffe9b0';g.beginPath();g.arc(300,y,11,0,7);g.fill();g.lineWidth=4;g.stroke()}
  arm(1,R);if(hold)hold(g,R);
  g.strokeStyle=INK;g.save();g.translate(300,440);g.rotate(tilt);g.translate(-300,-440);
  const h=()=>path(g,[[300,96],[470,96,492,230,484,310],[474,440,386,484,300,484],[214,484,126,440,116,310],[108,230,130,96,300,96]],1);h();q=g.createRadialGradient(250,290,40,310,300,230);q.addColorStop(0,'#ffe0b8');q.addColorStop(.62,'#f8c892');q.addColorStop(1,'#d39a62');g.fillStyle=q;g.fill();
  g.save();h();g.clip();path(g,[[90,60],[510,60],[510,270],[478,282],[440,238],[392,266],[340,230],[286,262],[232,234],[182,272],[142,250],[90,290]],1);g.fillStyle='#38211a';g.fill();g.fillStyle='#54342a';path(g,[[170,150],[240,112,330,124],[250,134,182,182]],1);g.fill();g.restore();
  path(g,[[122,272],[142,250],[182,272],[232,234],[286,262],[340,230],[392,266],[440,238],[478,276]]);g.lineWidth=9;g.stroke();h();g.lineWidth=22;g.stroke();
  g.save();g.translate(300,338);g.scale(.98,.98);face(g,f);g.restore();g.restore();g.restore()}

// ---- lightning mascot, canvas 400x500 ----
export function bolt(g,{f='happy',p=0,arms=1,col='#ffd21f'}={}){
  g.clearRect(0,0,400,500);g.save();g.lineCap=g.lineJoin='round';g.strokeStyle=INK;const s=Math.sin(p*6.283);
  g.lineWidth=17;for(const k of[-1,1]){path(g,[[200+k*18,360],[200+k*(26+18*s*k),410,200+k*(30+34*s*k),452-Math.max(0,s*k)*22]]);g.stroke();g.beginPath();g.ellipse(212+k*(30+34*s*k),458-Math.max(0,s*k)*22,24,12,0,0,7);g.fillStyle=INK;g.fill()}
  if(arms)for(const k of[-1,1]){path(g,[[200+k*78,215],[200+k*130,215+30*s*k,200+k*138,170-34*s*k]]);g.stroke();g.beginPath();g.arc(200+k*138,170-34*s*k,16,0,7);g.fill()}
  const b=()=>path(g,[[238,24],[84,244],[178,244],[136,404],[320,168],[222,168],[286,24]],1);b();const q=g.createLinearGradient(90,20,320,380);q.addColorStop(0,'#fff39a');q.addColorStop(.45,col);q.addColorStop(1,'#ff9d14');g.fillStyle=q;g.fill();g.lineWidth=17;g.stroke();
  g.translate(200,192);g.scale(.62,.62);face(g,f,{e:44,lw:15});g.restore()}

// ---- phone screen, 540x1080 ----
export function screen(g,{p=50,f='smile',ch=1,t=0,col,dim=0}={}){
  const q=g.createLinearGradient(0,0,0,1080);q.addColorStop(0,'#16224f');q.addColorStop(1,'#2a1550');g.fillStyle=q;g.fillRect(0,0,540,1080);col=col||(p<15?'#ff4b4b':p<50?'#ffc42e':'#3fe07c');
  g.save();g.translate(270,300);rr(g,-46,-172,92,40,12);g.fillStyle='#e9eef8';g.fill();rr(g,-130,-140,260,400,44);g.fillStyle='#0a0f24';g.fill();g.save();g.clip();const h=4*p;g.fillStyle=col;g.beginPath();g.moveTo(-130,260);for(let x=-130;x<=130;x+=10)g.lineTo(x,260-h+Math.sin(x*.05+t*6)*(p<99?6:0));g.lineTo(130,260);g.fill();g.restore();g.lineWidth=18;g.strokeStyle='#e9eef8';rr(g,-130,-140,260,400,44);g.stroke();
  if(ch){g.fillStyle='#fff6b8';g.strokeStyle=INK;g.lineWidth=10;g.lineJoin='round';path(g,[[24,-50],[-54,78],[-6,78],[-26,186],[58,42],[8,42],[42,-50]],1);g.globalAlpha=.75+.25*Math.sin(t*9);g.stroke();g.fill()}g.restore();
  g.textAlign='center';g.fillStyle='#fff';g.font='900 150px Inter';g.fillText(Math.round(p)+'%',270,740);
  g.save();g.translate(270,870);g.scale(1.25,1.25);face(g,f,{ink:'#ffffff',lw:13});g.restore();if(dim){g.fillStyle=`rgba(4,4,16,${dim})`;g.fillRect(0,0,540,1080)}}

// ================= actuary episode: more people, coin and risk mascots =================
const SK={a:['#ffe0b8','#f8c892','#d39a62'],b:['#f2c79a','#dca36b','#a96f3e'],c:['#d9a273','#b97a49','#7f4d2a'],d:['#ffe9d2','#ffd3ae','#d9a07a']};
export const LOOK={
  act:{hair:'tudung',tc:['#ffc15a','#f0982a','#b8641a'],sh:['#5560c8','#3a4199','#23285f'],sk:SK.a,gl:1,tie:'pen'},
  abang:{hair:'short',hc:['#1d1a22','#3b3644'],sh:['#ff8a5c','#e0572e','#96331a'],sk:SK.b},
  kakak:{hair:'long',hc:['#2a1712','#4d2c20'],sh:['#ff8fb4','#e0588a','#97325c'],sk:SK.d},
  pakcik:{hair:'short',hc:['#c9ccd6','#eef0f6'],sh:['#86c06a','#559a45','#32632c'],sk:SK.b,mu:'#d9dce6',gl:1},
  makcik:{hair:'tudung',tc:['#d3a2ff','#a56ce0','#6b3fa0'],sh:['#ffd98a','#e8b04a','#a87520'],sk:SK.b},
  uncle:{hair:'bald',hc:['#2a2026','#4a3c46'],sh:['#6fb7ff','#3a86dc','#1f5296'],sk:SK.c,mu:'#2a2026'},
  lady:{hair:'bun',hc:['#17131c','#38303f'],sh:['#b9e36a','#86b936','#527a1c'],sk:SK.a},
  lad:{hair:'short',hc:['#4a2418','#7a4430'],sh:['#c79bff','#8f5fe0','#573696'],sk:SK.c},
  hero:{hair:'short',hc:['#38211a','#54342a'],sh:['#17989a','#0f8084','#084d57'],sk:SK.a,host:1}};
export function person(g,o={}){ // canvas 600x1000, soles at 975
  const {f='smile',L=[118,760],R=[482,760],tilt=0,bob=0,hold=null,holdL=null,sh,sk,hair,hc,tc,gl,mu,tie,walk=0}=o;
  g.clearRect(0,0,600,1000);g.save();g.lineCap=g.lineJoin='round';g.translate(0,bob);
  if(hair=='long'){path(g,[[300,80],[520,86,516,300,506,520],[430,570,170,570,94,520],[84,300,80,86,300,80]],1);g.fillStyle=hc[0];g.fill();g.lineWidth=20;g.strokeStyle=INK;g.stroke()}
  for(const s of[-1,1]){const w=walk*s;g.strokeStyle=INK;g.lineWidth=20;path(g,[[300+s*48,820],[300+s*54+w*46,948-bob-max0(w)*26]]);g.stroke();g.fillStyle=INK;g.beginPath();g.ellipse(300+s*66+w*46,958-bob-max0(w)*26,36,17,0,0,7);g.fill()}
  const arm=(s,h)=>{const x=300+s*96,y=560,mx=(x+h[0])/2+s*26,my=(y+h[1])/2+24;for(const[c,w]of[[INK,40],[sh[1],18]]){g.strokeStyle=c;g.lineWidth=w;path(g,[[x,y],[mx,my,h[0],h[1]]]);g.stroke()}g.fillStyle=INK;g.beginPath();g.arc(h[0],h[1],27,0,7);g.fill();g.fillStyle=sk[1];g.beginPath();g.arc(h[0],h[1],15,0,7);g.fill()};
  arm(-1,L);if(holdL)holdL(g,L);
  path(g,[[232,470],[190,640,176,740],[180,848,300,850],[420,848,424,740],[410,640,368,470]],1);let q=g.createLinearGradient(180,0,430,0);q.addColorStop(0,sh[0]);q.addColorStop(.55,sh[1]);q.addColorStop(1,sh[2]);g.fillStyle=q;g.fill();g.lineWidth=20;g.strokeStyle=INK;g.stroke();
  if(tie=='pen'){g.fillStyle='#fff8ec';path(g,[[262,480],[338,480],[300,660]],1);g.fill();g.lineWidth=9;g.stroke();g.fillStyle='#ffd21f';rr(g,362,640,14,74,5);g.fill();g.lineWidth=6;g.stroke()}else for(const y of[560,640,720]){g.fillStyle='#ffe9b0';g.beginPath();g.arc(300,y,11,0,7);g.fill();g.lineWidth=4;g.stroke()}
  g.strokeStyle=INK;g.save();g.translate(300,440);g.rotate(tilt);g.translate(-300,-440);
  if(hair=='bun'){g.fillStyle=hc[0];g.beginPath();g.arc(300,78,62,0,7);g.fill();g.lineWidth=18;g.stroke()}
  if(hair=='tudung'){path(g,[[300,66],[496,66,514,230,504,350],[506,470,470,560,300,628],[130,560,94,470,96,350],[86,230,104,66,300,66]],1);q=g.createLinearGradient(100,60,500,600);q.addColorStop(0,tc[0]);q.addColorStop(.55,tc[1]);q.addColorStop(1,tc[2]);g.fillStyle=q;g.fill();g.lineWidth=22;g.stroke();g.lineWidth=8;path(g,[[190,520],[300,580,430,480]]);g.stroke();path(g,[[240,560],[330,590,440,530]]);g.stroke();
    g.beginPath();g.ellipse(300,318,158,164,0,0,7);q=g.createRadialGradient(255,280,40,310,310,200);q.addColorStop(0,sk[0]);q.addColorStop(.62,sk[1]);q.addColorStop(1,sk[2]);g.fillStyle=q;g.fill();g.save();g.clip();path(g,[[130,140],[470,140],[470,214],[300,160,130,214]],1);g.fillStyle=tc[2];g.fill();g.restore();g.beginPath();g.ellipse(300,318,158,164,0,0,7);g.lineWidth=16;g.stroke()}
  else{const h=()=>path(g,[[300,96],[470,96,492,230,484,310],[474,440,386,484,300,484],[214,484,126,440,116,310],[108,230,130,96,300,96]],1);h();q=g.createRadialGradient(250,290,40,310,300,230);q.addColorStop(0,sk[0]);q.addColorStop(.62,sk[1]);q.addColorStop(1,sk[2]);g.fillStyle=q;g.fill();g.save();h();g.clip();g.fillStyle=hc[0];
    if(hair=='bald'){path(g,[[90,230],[150,220,150,330],[90,340]],1);g.fill();path(g,[[510,230],[450,220,450,330],[510,340]],1);g.fill();g.fillStyle='rgba(255,255,255,.35)';g.beginPath();g.ellipse(240,150,50,18,-.3,0,7);g.fill()}
    else if(hair=='long'||hair=='bun'){path(g,[[90,60],[510,60],[510,330],[470,230,330,190],[200,230,90,330]],1);g.fill();g.lineWidth=9;path(g,[[104,322],[200,236,330,190],[460,236,496,322]]);g.stroke()}
    else{path(g,[[90,60],[510,60],[510,270],[478,282],[440,238],[392,266],[340,230],[286,262],[232,234],[182,272],[142,250],[90,290]],1);g.fill();g.fillStyle=hc[1];path(g,[[170,150],[240,112,330,124],[250,134,182,182]],1);g.fill();path(g,[[122,272],[142,250],[182,272],[232,234],[286,262],[340,230],[392,266],[440,238],[478,276]]);g.lineWidth=9;g.stroke()}
    g.restore();h();g.lineWidth=22;g.stroke()}
  g.save();g.translate(300,hair=='tudung'?326:338);g.scale(.98,.98);face(g,f);
  if(gl&&f!='cool'){g.lineWidth=11;g.strokeStyle=INK;for(const s of[-1,1]){g.beginPath();g.arc(s*62,-2,50,0,7);g.fillStyle='rgba(190,235,255,.22)';g.fill();g.stroke()}g.beginPath();g.moveTo(-12,-8);g.quadraticCurveTo(0,-18,12,-8);g.stroke()}
  if(mu){g.fillStyle=mu;path(g,[[0,34],[40,24,62,50],[30,52,0,46],[-30,52,-62,50],[-40,24,0,34]],1);g.fill();g.lineWidth=6;g.stroke()}
  g.restore();g.restore();arm(1,R);if(hold)hold(g,R);g.restore()}
const max0=x=>Math.max(0,x);
// hand-held props for person()
export const sign=(txt,c='#e0342e')=>(g,h)=>{g.save();g.translate(h[0],h[1]);g.lineWidth=16;g.strokeStyle=INK;g.beginPath();g.moveTo(0,10);g.lineTo(0,-70);g.stroke();rr(g,-140,-206,280,136,26);g.fillStyle='#fff8e8';g.fill();g.lineWidth=16;g.stroke();g.fillStyle=c;g.font='900 72px Inter';g.textAlign='center';g.textBaseline='middle';g.fillText(txt,0,-134);g.restore()};
export const calcP=(g,h)=>{g.save();g.translate(h[0],h[1]-60);g.rotate(.12);rr(g,-62,-88,124,176,18);g.fillStyle='#2c3254';g.fill();g.lineWidth=14;g.strokeStyle=INK;g.stroke();rr(g,-44,-70,88,42,8);g.fillStyle='#b9f5c8';g.fill();for(let i=0;i<9;i++){g.fillStyle=i==8?'#ff8a5c':'#fff';rr(g,-44+(i%3)*32,-14+floorD(i)*30,24,22,6);g.fill()}g.restore()};const floorD=i=>Math.floor(i/3);
export const lens=(g,h)=>{g.save();g.translate(h[0],h[1]);g.rotate(-.5);g.strokeStyle=INK;g.lineWidth=34;g.beginPath();g.moveTo(0,20);g.lineTo(0,-60);g.stroke();g.beginPath();g.arc(0,-128,66,0,7);g.fillStyle='rgba(170,230,255,.55)';g.fill();g.lineWidth=30;g.stroke();g.lineWidth=10;g.strokeStyle='#ffd21f';g.stroke();g.restore()};
export const phoneP=(g,h)=>{g.save();g.translate(h[0],h[1]-50);g.rotate(-.1);rr(g,-44,-80,88,160,16);g.fillStyle='#1d2350';g.fill();g.lineWidth=14;g.strokeStyle=INK;g.stroke();rr(g,-30,-62,60,120,8);g.fillStyle='#58f0d0';g.fill();g.fillStyle='#0a3a35';g.font='900 34px Inter';g.textAlign='center';g.fillText('RM',0,10);g.restore()};
// coin mascot 400x500
export function coin(g,{f='happy',p=0}={}){g.clearRect(0,0,400,500);g.save();g.lineCap=g.lineJoin='round';g.strokeStyle=INK;const s=Math.sin(p*6.283);g.lineWidth=17;
  for(const k of[-1,1]){path(g,[[200+k*40,340],[200+k*(44+18*s*k),410,200+k*(46+34*s*k),452-max0(s*k)*22]]);g.stroke();g.beginPath();g.ellipse(212+k*(46+34*s*k),458-max0(s*k)*22,26,13,0,0,7);g.fillStyle=INK;g.fill();path(g,[[200+k*140,230],[200+k*178,230+26*s*k,200+k*176,180-34*s*k]]);g.stroke();g.beginPath();g.arc(200+k*176,180-34*s*k,16,0,7);g.fill()}
  g.beginPath();g.arc(200,215,150,0,7);const q=g.createLinearGradient(80,70,320,360);q.addColorStop(0,'#fff3a0');q.addColorStop(.45,'#ffd21f');q.addColorStop(1,'#f0920e');g.fillStyle=q;g.fill();g.lineWidth=18;g.stroke();g.beginPath();g.arc(200,215,122,0,7);g.lineWidth=7;g.strokeStyle='#c9780a';g.stroke();g.fillStyle='#b5660a';g.font='900 50px Inter';g.textAlign='center';g.fillText('RM',200,152);g.translate(200,225);g.scale(.78,.78);face(g,f,{e:52,lw:15});g.restore()}
// risk mascot 600x620
export function risk(g,{f='strict',w=0}={}){g.clearRect(0,0,600,620);g.save();g.lineCap=g.lineJoin='round';g.strokeStyle=INK;g.lineWidth=20;const a=Math.sin(w*6.283)*20;
  for(const s of[-1,1]){path(g,[[300+s*170,330],[300+s*250,320+a*s,300+s*252,230-a*s]]);g.lineWidth=44;g.stroke();g.lineWidth=20;g.strokeStyle='#8f3fd6';g.stroke();g.strokeStyle=INK;path(g,[[300+s*90,150],[300+s*110,60,300+s*176,34],[300+s*190,110,300+s*160,190]],1);g.fillStyle='#ffd8a0';g.fill();g.lineWidth=18;g.stroke();g.beginPath();g.ellipse(300+s*82,584,62,24,0,0,7);g.fillStyle=INK;g.fill()}
  path(g,[[300,110],[480,110,506,300,500,420],[506,520,440,590,300,590],[160,590,94,520,100,420],[94,300,120,110,300,110]],1);const q=g.createRadialGradient(230,240,40,300,340,300);q.addColorStop(0,'#e08aff');q.addColorStop(.5,'#a448e8');q.addColorStop(1,'#5a1f9c');g.fillStyle=q;g.fill();g.lineWidth=22;g.stroke();g.save();g.translate(300,330);g.scale(1.45,1.45);face(g,f,{lw:12});g.restore();
  g.fillStyle='#fff';g.lineWidth=9;for(const s of[-1,1]){path(g,[[300+s*52,452],[300+s*20,452],[300+s*36,496]],1);if(f=='strict'){g.fill();g.stroke()}}g.restore()}
