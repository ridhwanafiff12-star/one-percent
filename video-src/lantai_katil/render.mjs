// node render.mjs still <outdir> t1,t2,..   |   node render.mjs full <outdir> <k> <n>  (resumable JPEG frames)
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';
const require=createRequire(import.meta.url),{chromium}=require('playwright');
const [,,mode,out,a,b]=process.argv,here=path.dirname(new URL(import.meta.url).pathname),NM=process.env.FC_NM;fs.mkdirSync(out,{recursive:true});
const T={'.js':'text/javascript','.html':'text/html','.json':'application/json','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]),f=u.startsWith('/nm/')?path.join(NM,u.slice(4)):path.join(here,u=='/'?'index.html':u);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);r.end();return}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0);
const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),pg=await br.newPage({viewport:{width:400,height:400}});
pg.on('console',m=>{if(m.type()=='error'||m.type()=='warning')m.text().includes('GL Driver')||console.log(m.text().slice(0,400))});pg.on('pageerror',e=>console.log('PAGEERR',e.message,(e.stack||'').slice(0,300)));
await pg.goto(`http://127.0.0.1:${srv.address().port}/`);await pg.waitForFunction('window.ready',null,{timeout:25000});
const N=await pg.evaluate('N'),save=async(n,f)=>{const[k,d]=await pg.evaluate(n=>grab(n),n);fs.writeFileSync(f+'.tmp',Buffer.from(d.slice(23),'base64'));fs.renameSync(f+'.tmp',f);return k};
fs.writeFileSync(here+'/shots.json',JSON.stringify(await pg.evaluate('({keys:SHOTS,T})')));if(mode=='path'){fs.writeFileSync(out+'/path.json',JSON.stringify(await pg.evaluate('[...Array(N)].map((_,i)=>camAt(i/60))')))}else if(mode=='cover'){fs.writeFileSync(out+'/cover.png',Buffer.from((await pg.evaluate('cover('+(a||'')+')')).slice(22),'base64'))}else if(mode=='still'){const L=a=='mid'?(await pg.evaluate('SHOTS.map((s,i)=>s+((SHOTS[i+1]||VEND)-s)*.62)'.replace('VEND',String(N/60)))):a.split(',').map(Number);const t0=Date.now();for(const t of L){const k=await save(Math.round(t*60),`${out}/s_${t.toFixed(3).padStart(7,'0')}.jpg`)}console.log('N',N,'ms/frame',Math.round((Date.now()-t0)/L.length))}
else{const k=+a,n=+b,c=48;let d=0;for(let i=0;i*c<N;i++){if(i%n!=k)continue;for(let f=i*c;f<Math.min(N,i*c+c);f++){const o=`${out}/${String(f).padStart(5,'0')}.jpg`;if(!fs.existsSync(o)){await save(f,o);d++}}}console.log('DONE',k,d)}
await br.close();srv.close();process.exit(0);
