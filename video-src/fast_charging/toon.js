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
