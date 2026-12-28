const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch();try{const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2}),u='file://'+path.join(__dirname,'../index.html');
const p0=await c.newPage();p0.setDefaultTimeout(15000);await p0.goto(u+'?screen=home');const names=await p0.evaluate(()=>S.map(s=>s[0]));let bad=0;
await Promise.all([0,1,2,3].map(async k=>{const p=await c.newPage();p.setDefaultTimeout(15000);p.on('pageerror',e=>{bad=1;console.log(e.message)});
for(let i=k;i<names.length;i+=4){await p.goto(u+'?screen='+names[i]);
const o=await p.evaluate(()=>{const r=document.querySelector('.scr');return [...r.querySelectorAll('*')].filter(e=>!e.closest('.x,svg')&&(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline')).map(e=>e.className+':'+e.textContent.slice(0,30))});if(o.length)console.log(names[i],'overflow',o);
await p.screenshot({path:path.join(__dirname,'../screens',String(i+1).padStart(2,'0')+'-'+names[i]+'.png')})}}));
console.log(names.length,'screens');process.exitCode=bad}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
