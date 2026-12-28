// node render3d.js <folder holding node_modules/three> [png|glb|live]   -> 3d/*.png and 3d/*.glb
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const out=path.join(__dirname,'../3d'),nm=process.argv[2];
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
try{const open=async(q,w,h)=>{const p=await b.newPage({viewport:{width:w,height:h}});p.setDefaultTimeout(40000);p.on('pageerror',e=>console.log('page:',e.message));
 await p.route('https://cdn.jsdelivr.net/npm/three@0.170.0/**',r=>r.fulfill({path:path.join(nm,'node_modules/three',new URL(r.request().url()).pathname.split('@0.170.0/')[1]),contentType:'text/javascript',headers:{'access-control-allow-origin':'*'}}));
 await p.route('https://fonts.googleapis.com/**',r=>r.abort());
 await p.route('http://logo.test/**',r=>r.fulfill({path:path.join(out,'index.html'),contentType:'text/html'}));
 await p.goto('http://logo.test/'+q);await p.waitForFunction('window.view');return p};
const grab=async(p,k,f)=>{await p.evaluate(k=>new Promise(r=>{view.show(k);view.draw();r()}),k);
 const u=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));fs.writeFileSync(path.join(out,f),Buffer.from(u.split(',')[1],'base64'))};
const job=process.argv[3],jobs={png:async()=>{const p=await open('?shot=scene',1600,1600);for(const k of ['name','icon','full','sign'])await grab(p,k,`dullna-3d-${k}.png`);
  const q=await open('?shot=clear',1600,1600);for(const k of ['name','icon'])await grab(q,k,`dullna-3d-${k}-transparent.png`)},
 glb:async()=>{const p=await open('?shot=scene',64,64);for(const k of ['name','icon','full','sign']){const a=await p.evaluate(async k=>{view.show(k);const {GLTFExporter}=await import('three/addons/exporters/GLTFExporter.js');const r=await new GLTFExporter().parseAsync(view.model,{binary:true});let s='';const u=new Uint8Array(r);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)},k);fs.writeFileSync(path.join(out,`dullna-3d-${k}.glb`),Buffer.from(a,'base64'))}},
 live:async()=>{const p=await open('',390,780);await p.mouse.move(200,350);await p.mouse.down();await p.mouse.move(120,340,{steps:3});await p.mouse.up();await p.waitForTimeout(800);await p.screenshot({path:path.join(nm,'phone.png')})}};
for(const k of job?[job]:Object.keys(jobs))await jobs[k]();
}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
