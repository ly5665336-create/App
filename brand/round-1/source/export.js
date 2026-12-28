const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const jobs=JSON.parse(fs.readFileSync(process.argv[2])),b=await chromium.launch();
try{await Promise.all([0,1,2,3].map(async k=>{const p=await b.newPage();p.setDefaultTimeout(15000);
for(let i=k;i<jobs.length;i+=4){const [s,o,w,h]=jobs[i];await p.setViewportSize({width:w,height:h});
await p.setContent('<style>body{margin:0;background:transparent}svg{display:block;width:100vw;height:100vh}</style>'+fs.readFileSync(s,'utf8'));
await p.screenshot({path:o,omitBackground:true})}}))}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)})
