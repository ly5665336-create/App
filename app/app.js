'use strict';{
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),ar=n=>Number(n).toLocaleString('ar-EG',{useGrouping:false});
const view=$('#view'),KEY='ilzam-app';
const tz0=Intl.DateTimeFormat().resolvedOptions().timeZone,c0=CITIES.findIndex(c=>c[3]===tz0);
let S={city:c0<0?0:c0,prayed:{},page:1,read:{},goal:2,cnt:{},done:{},duas:[],draft:'',sunan:{},rec:0,size:27};
try{Object.assign(S,JSON.parse(localStorage.getItem(KEY)||'{}'))}catch{}if(!CITIES[S.city])S.city=0;
let saveErr=false;const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch{if(!saveErr){saveErr=true;toast('المتصفح يمنع الحفظ، فلن يبقى تقدّمك بعد الإغلاق')}}};
let tt;const toast=m=>{const t=$('#toast');t.textContent=m;t.className='on';clearTimeout(tt);tt=setTimeout(()=>t.className='',2600)};
const g=(k,z=46,fall)=>`<svg class="g" width="${z}" height="${z}" viewBox="${k==='mark'?'-22 0 176 176':'0 0 100 100'}" aria-hidden="true"><path fill="#26132F" fill-rule="evenodd" d="${ICONS[k][0]}"/><path ${fall?'class="fall"':''} fill="#F0492E" fill-rule="evenodd" d="${ICONS[k][1]}"/></svg>`;
const ln=(p,z=22,w=2)=>`<svg class="chev" width="${z}" height="${z}" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${p}"/></svg>`;
const CH=ln('M13.5 5 7.5 11l6 6',20),BACK=ln('M4 11h14M12 5l6 6-6 6',24);
// ---------- dates & prayer times, in the chosen city's own clock
const P=['fajr','dhuhr','asr','maghrib','isha'],PN=['الفجر','الظهر','العصر','المغرب','العشاء'];
const city=()=>CITIES[S.city];
function ymd(t=Date.now()){const p=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:city()[3],year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(t).map(x=>[x.type,x.value]));return`${p.year}-${p.month}-${p.day}`}
function times(off=0){const[y,m,d]=ymd().split('-').map(Number),c=city(),pr=adhan.CalculationMethod[c[4]]();const co=new adhan.Coordinates(c[1],c[2]);pr.highLatitudeRule=adhan.HighLatitudeRule.recommended(co);const t=new adhan.PrayerTimes(co,new Date(y,m-1,d+off),pr);return P.map(k=>t[k])}
const hm=t=>new Intl.DateTimeFormat('ar-EG',{timeZone:city()[3],hour:'numeric',minute:'2-digit'}).format(t);
function nextPrayer(){const n=Date.now(),t=times(),i=t.findIndex(x=>x>n);return i<0?{i:0,t:times(1)[0]}:{i,t:t[i]}}
function left(t){const m=Math.max(1,Math.ceil((t-Date.now())/6e4)),h=Math.floor(m/60),r=m%60,u=(n,a,b,c)=>n===1?a:n===2?b:n<11?ar(n)+' '+c:ar(n)+' '+a;const H=u(h,'ساعة','ساعتين','ساعات'),M=u(r,'دقيقة','دقيقتين','دقائق');return'بعد '+(h?H+(r?' و'+M:''):M)}
// ---------- mushaf
let Q=null,QP=null,IM=null;
const loadQ=()=>QP??=fetch('data/quran.json').then(r=>{if(!r.ok)throw 0;return r.json()}).then(j=>{Q=j;return j}).catch(e=>{QP=null;throw e});
const loadI=async()=>IM??=await fetch('data/search.json').then(r=>{if(!r.ok)throw 0;return r.json()});
const ayat=([s,a,b])=>Q.filter(x=>x[0]===s&&x[1]>=a&&x[1]<=b);
const qtext=r=>ayat(r).map(x=>x[4]+(r[1]===r[2]?'':' '+x[5])).join(' ');
const surahOf=p=>PAGE_SURAH[p-1]-1,firstAy=SURAHS.reduce((a,s)=>(a.push(a.at(-1)+s[2]),a),[0]);
const norm=t=>t.replace(/[\u064b-\u065f\u0670\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/\s+/g,' ').trim();
const wait=async(f)=>{if(!Q){view.innerHTML='<p style="padding:30vh 0;text-align:center">يُحمَّل المصحف</p>';try{await loadQ()}catch{view.innerHTML='<div class="ctr" style="justify-content:center;gap:16px"><p>تعذّر تحميل المصحف. تحقق من الاتصال.</p><button class="btn" data-a="render">أعد المحاولة</button></div>';return}}f()};
const readToday=()=>(S.read[ymd()]||[]).length,pages=n=>n===1?'صفحة':n===2?'صفحتان':n<11?ar(n)+' صفحات':ar(n)+' صفحة';
// ---------- shared bits
const head=(t,back,x='')=>`<header>${back?`<button class="ib" data-go="${back}" aria-label="رجوع">${BACK}</button>`:''}<h1>${t}</h1>${x}</header>`;
const isDone=id=>S.done[id]===ymd();
function adhkarNow(){const n=Date.now(),t=times();return n<t[0]?'nawm':n<t[1]?'sabah':n<t[2]?null:n<t[4]?'masa':'nawm'}
const setOf=id=>ADHKAR.find(x=>x.id===id);
// ---------- views
const V={
home(){
 const d=ymd(),pr=S.prayed[d]||[],nx=nextPrayer(),t=times(),now=Date.now(),z=city()[3];
 const arc=i=>{const a=-81+i*72,p=x=>`${(100+80*Math.cos(x*Math.PI/180)).toFixed(1)} ${(100+80*Math.sin(x*Math.PI/180)).toFixed(1)}`;return`<path d="M${p(a)}A80 80 0 0 1 ${p(a+54)}" stroke="${pr.includes(i)?'#F0492E':'#26132F26'}"/>`};
 const lab=PN.map((n,i)=>{const a=(-54+i*72)*Math.PI/180;return`<button class="pr ${i===nx.i?'nx':''}" aria-pressed="${pr.includes(i)}" data-a="pray" data-i="${i}" style="left:${(50-43*Math.cos(a)).toFixed(1)}%;top:${(138+119*Math.sin(a)).toFixed(0)}px">${n}<small>${hm(t[i])}</small></button>`}).join('');
 const k=pr.length,due=t.filter((x,i)=>x<=now&&!pr.includes(i)).length;
 const msg=k===5?'أتممت صلوات اليوم':due?(k?'':'المس اسم الصلاة بعد أدائها'):'';
 const words=['','صلاة واحدة','صلاتان','ثلاث صلوات','أربع صلوات'];
 const r=readToday(),w=r>=S.goal?'تمّ وِرد اليوم':'بقيت '+pages(S.goal-r)+' اليوم',an=adhkarNow(),as=an&&setOf(an),h=HADITH[dayN()%HADITH.length];
 const day=new Intl.DateTimeFormat('ar-EG',{weekday:'long',timeZone:z}).format(now);let hij='';try{hij=new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura',{day:'numeric',month:'long',year:'numeric',timeZone:z}).format(now)}catch{}
 view.innerHTML=`<header>${g('mark',42)}<h1>يوم ${day.replace(/^يوم /,'')}<span class="s" style="font-weight:400">${hij}</span></h1></header>
 <div class="ring"><svg viewBox="0 0 200 200" fill="none" stroke-width="20" stroke-linecap="round" aria-hidden="true">${P.map((_,i)=>arc(i)).join('')}</svg><div class="mid" style="pointer-events:none"><b>${PN[nx.i]}</b><span class="s">${left(nx.t)}</span></div>${lab}</div>
 <p style="text-align:center;min-height:27px">${k&&k<5?'صلّيت '+words[k].replace('صلاتان','صلاتين')+(msg?'. '+msg:''):msg}</p>
 <div class="cards"><button class="c" data-go="reader">${g('mushaf')}<b>القرآن</b><span class="s">${w}</span></button>
 <button class="c" data-go="${as&&!isDone(an)?'dhikr-'+an:'adhkar'}">${g('tasbih')}<b>الأذكار</b><span class="s">${!as?'سبّح متى شئت':isDone(an)?'تمّت أذكار '+as.t:'حان وقت أذكار '+as.t}</span></button>
 <button class="c" data-go="dua">${g('dua')}<b>الدعاء</b><span class="s">${S.duas.length?'لك فيه ما كتبته':'اكتب دعاءك'}</span></button>
 <button class="c" data-go="library">${g('library')}<b>المكتبة</b><span class="s">حديث وسيرة وسنن</span></button></div>
 <h2>حديث اليوم</h2><div class="c" style="padding:18px"><p style="font-size:18px;font-weight:500;line-height:1.8">${h[0]}</p><span class="s" style="margin-top:6px">${h[2]}</span></div>`},
quran(){
 const s=surahOf(S.page);
 view.innerHTML=head('القرآن الكريم')+tabs('quran')+`<button class="c" data-go="reader" style="display:block;width:100%;padding:16px;margin-top:12px"><span style="display:flex;align-items:center;gap:14px">${g('mushaf',44)}<span style="flex:1"><b style="font-size:18px">أكمل سورة ${SURAHS[s][0]}</b><span class="s">صفحة ${ar(S.page)} من ٦٠٤</span></span>${CH}</span><span class="bar" style="display:block"><i style="width:${S.page/6.04}%"></i></span></button>
 <input id="find" type="search" autocomplete="off" placeholder="ابحث عن سورة أو كلمة" aria-label="ابحث عن سورة أو كلمة" style="margin-top:12px"><div id="res"></div>`;
 const list=f=>{const r=SURAHS.map((x,i)=>[x,i]).filter(([x])=>norm(x[0]).includes(f));return r.length?`<h2>السور</h2><div class="c list">${r.map(([x,i])=>`<button class="row" data-go="page-${x[3]}" data-ay="${firstAy[i]}"><span class="n">${ar(i+1)}</span><span><b>${x[0]}</b><span class="s">${x[1]}، ${ayn(x[2])}</span></span>${CH}</button>`).join('')}</div>`:''};
 const res=$('#res');res.innerHTML=list('');let n=0;
 $('#find').oninput=async e=>{const f=norm(e.target.value),me=++n;let h=list(f);res.innerHTML=h||'<p style="padding:24px 0;text-align:center">لا توجد سورة بهذا الاسم</p>';if(f.length<3)return;
  try{await Promise.all([loadQ(),loadI()])}catch{return toast('تعذّر البحث. تحقق من الاتصال.')}if(me!==n)return;
  const hit=[];for(let i=0;i<IM.length;i++)if(norm(IM[i]).includes(f))hit.push(i);
  res.innerHTML=(h||'')+(hit.length?`<h2>في الآيات: ${ar(hit.length)}</h2><div class="c list">${hit.slice(0,40).map(i=>`<button class="row" data-go="page-${Q[i][2]}" data-ay="${i}"><span><span class="q" style="font-size:21px;line-height:1.9;display:block">${Q[i][4]}</span><span class="s">${SURAHS[Q[i][0]-1][0]} ${ar(Q[i][1])}</span></span></button>`).join('')}</div>${hit.length>40?'<p class="s" style="padding:12px;text-align:center">تظهر أول ٤٠ نتيجة</p>':''}`:h?'':'<p style="padding:24px 0;text-align:center">لا نتائج</p>')}},
listen(){
 view.innerHTML=head('القرآن الكريم')+tabs('listen')+`<h2>اختر القارئ</h2><div class="c list">${RECITERS.map((r,i)=>`<button class="row" data-a="rec" data-i="${i}" aria-pressed="${i===S.rec}"><span><b>${r}</b>${i===S.rec?'<span class="s">قارئك المختار</span>':''}</span><i class="ck ${i===S.rec?'on':''}"></i></button>`).join('')}</div>
 <div class="c" style="padding:18px;margin-top:12px"><b>الصوت غير متاح في هذا النموذج</b><span class="s">يحتاج تسجيلات مرخّصة من أصحابها. اختيارك محفوظ، ويمكنك الآن الاستماع خارج التطبيق.</span><a class="btn" style="display:grid;place-content:center;text-decoration:none;margin-top:14px" target="_blank" rel="noopener" href="https://quran.com/ar/${surahOf(S.page)+1}">استمع إلى سورة ${SURAHS[surahOf(S.page)][0]} في Quran.com</a></div>`},
reader(){wait(()=>{
 const p=S.page,a=Q.filter(x=>x[2]===p),s=surahOf(p),seen=(S.read[ymd()]||[]).includes(p);document.documentElement.style.setProperty('--qs',S.size+'px');
 let h='';for(const x of a){if(x[1]===1)h+=`<span class="sh">سورة ${SURAHS[x[0]-1][0]}</span>${x[0]===1||x[0]===9?'':`<span class="bsm">${Q[0][4]}</span>`}`;h+=`<span class="ay" role="button" tabindex="0" data-a="ayah" data-i="${Q.indexOf(x)}">${x[4]} ${x[5]}</span> `}
 view.innerHTML=head([...new Set(a.map(x=>x[0]))].map(n=>SURAHS[n-1][0]).join('، ')+`<span class="s" style="font-weight:400">صفحة ${ar(p)}، الجزء ${ar(a[0][3])}</span>`,'quran',`<button class="ib" data-a="size" style="font-size:15px;font-weight:500;width:auto;padding:0 12px;border-radius:23px;background:var(--milk)">حجم الخط</button>`)+`<div class="c mus q">${h}</div>
 <div class="pgbar"><button class="ib c" data-a="turn" data-d="-1" aria-label="الصفحة السابقة" ${p===1?'disabled':''}>${ln('M8.5 5l6 6-6 6')}</button><button class="btn" data-a="readpage">${seen?'قرأتها اليوم، التالية':'أتممت الصفحة'}</button><button class="ib c" data-a="turn" data-d="1" aria-label="الصفحة التالية" ${p===604?'disabled':''}>${ln('M13.5 5l-6 6 6 6')}</button></div>`;
 if(hi!=null){const e=view.querySelector(`[data-i="${hi}"]`);hi=null;if(e){if(Q[e.dataset.i][1]>1)e.classList.add('on');e.scrollIntoView({block:'center'})}}})},
adhkar(){const an=adhkarNow();view.innerHTML=head('الأذكار')+`<div style="display:grid;gap:12px;margin-top:12px">${ADHKAR.map(s=>`<button class="c row" data-go="dhikr-${s.id}" style="padding:20px;gap:18px;border:0">${g(s.icon,54)}<span><b style="font-size:19px">${s.free?s.t:'أذكار '+s.t}</b><span class="s">${!s.free&&isDone(s.id)?'تمّت اليوم':s.id===an?'هذا وقتها':adk(s.d.length)}</span></span>${CH}</button>`).join('')}</div>`},
dhikr(id){const s=setOf(id);if(!s)return go('adhkar');if(s.d.some(x=>x.q)&&!Q)return wait(()=>V.dhikr(id));counter(s)},
dua(){view.innerHTML=head('الدعاء','home')+`<form id="df" style="display:flex;gap:10px;margin-top:12px"><input id="dua-text" maxlength="400" placeholder="اكتب دعاءك" aria-label="اكتب دعاءك"><button class="btn">احفظ</button></form>
 ${S.duas.length?`<h2>أدعيتي</h2><div class="c list">${S.duas.map((x,i)=>`<div class="row"><span>${esc(x)}</span><button class="ib" data-a="deldua" data-i="${i}" aria-label="احذف الدعاء">${ln('M5 6h12M9 6V4h4v2M6.5 6l1 12h7l1-12')}</button></div>`).join('')}</div>`:''}<h2>أدعية مأثورة</h2><div class="c list" id="ml"></div>`;
 const i=$('#dua-text');i.value=S.draft;i.oninput=()=>{S.draft=i.value;save()};$('#df').onsubmit=e=>{e.preventDefault();const t=i.value.trim();if(!t)return i.focus();S.duas.unshift(t);S.draft='';save();V.dua();toast('حُفظ دعاؤك على هذا الجهاز')};
 const ml=()=>{const e=$('#ml');if(e)e.innerHTML=DUAS.map(x=>`<div class="row" style="padding:14px 0"><span>${x.q?(Q?`<span class="q" style="font-size:22px;line-height:1.9">${qtext(x.q)}</span>`:'...'):`<b style="font-weight:500;font-size:17px;line-height:1.8">${x[0]}</b>`}<span class="s">${x.q?x.s:x[1]}</span></span></div>`).join('')};ml();if(!Q)loadQ().then(ml).catch(()=>{})},
library(){view.innerHTML=head('المكتبة')+`<div style="display:grid;gap:12px;margin-top:12px">${[['hadith','الأحاديث','مع الراوي والمصدر'],['qisas','قصص الأنبياء','موجزة، مع موضعها في القرآن'],['sira','السيرة النبوية','مرتّبة حسب الأحداث'],['sunan','السنن اليومية',(S.sunan[ymd()]||[]).length?'طبّقت اليوم '+ar(S.sunan[ymd()].length)+' من '+ar(SUNAN.length):'سنّة صغيرة تبدأ بها']].map(([k,t,s])=>`<button class="c row" data-go="${k}" style="padding:22px 20px;gap:20px;border:0">${g(k,60)}<span><b style="font-size:19px">${t}</b><span class="s">${s}</span></span>${CH}</button>`).join('')}</div>`},
hadith(){const n=dayN()%HADITH.length;view.innerHTML=head('الأحاديث','library')+HADITH.map((_,i)=>HADITH[(n+i)%HADITH.length]).map((h,i)=>`${i===0?'<h2>حديث اليوم</h2>':i===1?'<h2>المزيد</h2>':''}<div class="c" style="padding:18px;margin-bottom:12px"><p style="font-size:${i?17:21}px;font-weight:600;line-height:1.8">${h[0]}</p><p style="margin-top:8px">${h[3]}</p><span class="s" style="margin-top:8px">عن ${h[1].replace(/^أبو /,'أبي ')}. ${h[2]}</span></div>`).join('')},
qisas(){view.innerHTML=head('قصص الأنبياء','library')+`<div style="display:grid;gap:12px;margin-top:12px">${QISAS.map(q=>`<div class="c" style="padding:18px"><b style="font-size:19px">${q[0]}</b><p style="margin:6px 0 14px">${q[1]}</p><button class="btn alt" style="background:var(--dawn)" data-a="verse" data-s="${q[2]}">اقرأها في ${q[3]}</button></div>`).join('')}</div>`},
sira(){view.innerHTML=head('السيرة النبوية','library')+`<ul class="tl">${SIRA.map(x=>`<li><b style="font-size:18px">${x[0]}</b><span class="s">${x[1]}</span><p>${x[2]}</p></li>`).join('')}</ul>`},
sunan(){const d=S.sunan[ymd()]||[];view.innerHTML=head('السنن اليومية','library')+`<p style="margin-top:6px">ابدأ بواحدة وداوم عليها.</p><div class="c list" style="margin-top:14px">${SUNAN.map((x,i)=>`<button class="row" data-a="sunna" data-i="${i}" aria-pressed="${d.includes(i)}"><span><b>${x[0]}</b><span class="s">${x[1]}. ${x[2]}</span></span><i class="ck ${d.includes(i)?'on':''}"></i></button>`).join('')}</div>`},
more(){const c=city(),q=Math.round(adhan.Qibla(new adhan.Coordinates(c[1],c[2])));
 view.innerHTML=head('المزيد')+`<h2 style="margin-top:12px"><label for="city">مدينتك</label></h2><select id="city">${CITIES.map((x,i)=>`<option value="${i}" ${i===S.city?'selected':''}>${x[0]}</option>`).join('')}</select><p class="s" style="margin-top:8px">المواقيت محسوبة فلكياً لمركز المدينة، وقد تختلف دقائق عن مسجدك.</p>
 <h2>القبلة</h2><div class="c" style="padding:18px;display:flex;gap:20px;align-items:center"><svg width="104" height="104" viewBox="-52 -52 104 104" aria-hidden="true"><circle r="46" fill="none" stroke="#26132F26" stroke-width="8"/><text y="-28" text-anchor="middle" font-size="13" fill="#26132F">ش</text>${S.city?`<g transform="rotate(${q})"><path d="M0 14V-24" stroke="#26132F" stroke-width="7" stroke-linecap="round"/><circle cy="-46" r="7" fill="#fbf8fc" stroke="#F0492E" stroke-width="6"/></g>`:''}</svg><span>${S.city?`<b style="font-size:22px">${ar(q)}°</b><span class="s">من الشمال باتجاه عقارب الساعة. استعن ببوصلة هاتفك.</span>`:'<b>أنت في مكة</b><span class="s">استقبل الكعبة من موضعك.</span>'}</span></div>
 <h2>وِرد القرآن كل يوم</h2><div class="c tabs" style="margin:0">${[1,2,4,10,20].map(n=>`<button data-a="goal" data-i="${n}" aria-pressed="${n===S.goal}">${ar(n)}</button>`).join('')}</div><p class="s" style="margin-top:8px">عدد الصفحات. ٢٠ صفحة تختم المصحف في شهر.</p>
 <h2>بياناتك</h2><p>كل ما تسجّله محفوظ في هذا المتصفح فقط.</p><button class="btn alt" data-a="wipe" style="margin-top:12px">امسح بياناتي</button>
 <h2>المصادر</h2><p class="s">نص المصحف وخطّه: مجمع الملك فهد لطباعة المصحف الشريف، عبر Quran.ws. المواقيت والقبلة: مكتبة adhan. الأذكار والأحاديث والقصص والسيرة تحتاج مراجعة شرعية قبل الإصدار.</p>`;
 $('#city').onchange=e=>{S.city=+e.target.value;save();V.more();$('#city').focus()}}
};
const ayn=n=>n<11?ar(n)+' آيات':(n%100>2&&n%100<11?ar(n)+' آيات':ar(n)+' آية'),adk=n=>n<11?ar(n)+' أذكار':ar(n)+' ذكراً';
const dayN=()=>Math.floor(Date.parse(ymd())/864e5);
const tabs=on=>`<div class="c tabs">${[['quran','القراءة'],['listen','الاستماع']].map(([k,t])=>`<button data-go="${k}" aria-pressed="${k===on}">${t}</button>`).join('')}</div>`;
// ---------- counter
let timer=0,hi=null;
function counter(s){
 const D=s.d,d=ymd();let o=S.cnt[s.id];
 if(!o||o.c.length!==D.length||o.d!==d||(s.free&&Date.now()-o.t>36e5))o={c:D.map(()=>0),i:0,d};
 const full=k=>o.c[k]>=D[k].n;if(D.every((_,k)=>full(k)))o={c:D.map(()=>0),i:0,d};
 const keep=()=>{o.t=Date.now();S.cnt[s.id]=o;save()},title=s.free?'أذكار بعد الصلاة':'أذكار '+s.t;
 const reset=()=>{stop();o={c:D.map(()=>0),i:0,d};keep();draw()};
 const next=()=>{timer=0;let k=D.findIndex((_,j)=>j>o.i&&!full(j));if(k<0)k=D.findIndex((_,j)=>!full(j));if(k<0)return end();o.i=k;keep();draw()};
 function end(){S.done[s.id]=d;S.cnt[s.id]=null;save();view.innerHTML=`<div class="ctr" style="justify-content:center;gap:12px">${g('mark',230,1)}<h1 style="flex:none">تقبّل الله</h1><p>أتممت ${title}</p><div class="acts"><button class="btn" data-go="home">إلى يومي</button><button class="btn alt" id="again">أعدها</button></div></div>`;$('#again').onclick=reset}
 function draw(focus){const x=D[o.i],c=o.c[o.i],t=x.q?qtext(x.q):x.t,z=x.q?(t.length>300?21:25):t.length>110?18:t.length>30?22:36;
  view.innerHTML=`<div class="ctr">${head(title,'adhkar')}<div class="steps">${D.map((y,k)=>`<button data-k="${k}" class="${full(k)?'ok ':''}${k===o.i?'now':''}" aria-label="الذكر ${ar(k+1)}${full(k)?'، تمّ':''}"><i></i></button>`).join('')}</div><p class="dt ${x.q?'q':''}" style="font-size:${z}px">${t}</p>
  <button class="tap" id="tap" aria-label="عُدّ. ${ar(c)} من ${ar(x.n)}"><svg viewBox="0 0 200 200" fill="none" stroke-width="20" aria-hidden="true"><circle cx="100" cy="100" r="86" stroke="#26132F22"/><circle class="arc" cx="100" cy="100" r="86" stroke="#F0492E" stroke-linecap="round" pathLength="100" stroke-dasharray="100 200" transform="rotate(-90 100 100)"/></svg><span class="mid"><b></b><span></span></span></button>
  <p class="s" style="margin-top:12px">${x.s}</p><div class="acts"><button class="btn alt" id="undo">تراجع</button><button class="btn alt" id="reset">من البداية</button></div></div>`;
  paint();$('#tap').onclick=tap;$('#undo').onclick=()=>{stop();if(o.c[o.i])o.c[o.i]--;keep();paint()};$('#reset').onclick=reset;view.querySelector('.steps').onclick=e=>{const b=e.target.closest('button');if(b){stop();o.i=+b.dataset.k;draw()}};if(focus)$('#tap').focus({preventScroll:true})}
 function paint(){const c=o.c[o.i],n=D[o.i].n,a=view.querySelector('.arc'),[b,l]=view.querySelector('.tap .mid').children;a.style.strokeDashoffset=100-c/n*100;a.style.opacity=c?1:0;b.textContent=c?ar(c):'ابدأ';b.style.fontSize=c?'':'34px';l.textContent=n===1?'مرة واحدة':'من '+ar(n);$('#tap').setAttribute('aria-label',`عُدّ. ${ar(c)} من ${ar(n)}`);$('#undo').disabled=!c;$('#reset').disabled=!o.c.some(x=>x);view.querySelectorAll('.steps button').forEach((e,k)=>e.className=(full(k)?'ok ':'')+(k===o.i?'now':''))}
 function tap(){if(timer){stop();next();if(!$('#tap'))return}if(full(o.i))return next();o.c[o.i]++;keep();paint();if(full(o.i))timer=setTimeout(next,650)}
 draw()}
const stop=()=>{clearTimeout(timer);timer=0};
// ---------- routing & actions
const TABS=[['home','الرئيسية','M3 10.5 11 3l8 7.5V19h-5.5v-5h-5v5H3z'],['quran','القرآن','M11 6C8.5 4 5.5 4 2.5 4.5V17c3-.5 6-.5 8.5 1.5 2.5-2 5.5-2 8.5-1.5V4.5C16.5 4 13.5 4 11 6zM11 6v12.5'],['adhkar','الأذكار','B'],['library','المكتبة','M4 3.5h4v15H4zM8 6.5h4v12H8zM13.5 5l3.6-1 3.6 14-3.6 1z'],['more','المزيد','D']];
const OF={listen:'quran',reader:'quran',page:'quran',dhikr:'adhkar',dua:'home',hadith:'library',qisas:'library',sira:'library',sunan:'library'};
const beads='<svg viewBox="0 0 22 22" fill="currentColor" aria-hidden="true">'+[...Array(10)].map((_,i)=>`<circle cx="${(11+7.3*Math.sin(i*.628)).toFixed(1)}" cy="${(9.3-7.3*Math.cos(i*.628)).toFixed(1)}" r="1.75"/>`).join('')+'<rect x="10.1" y="17" width="1.800" height="4.5" rx=".9"/></svg>',dots='<svg viewBox="0 0 22 22" fill="currentColor" aria-hidden="true"><circle cx="4" cy="11" r="2"/><circle cx="11" cy="11" r="2"/><circle cx="18" cy="11" r="2"/></svg>';
let cur='';
function render(){stop();closeSheet();$('#toast').className='';let[r,x]=(location.hash.slice(1)||'home').split('-');
 if(r==='page'){const p=+x;if(p>=1&&p<=604){S.page=p;save()}r='reader'}if(!V[r])r='home';
 const t=OF[r]||r;$('#nav').innerHTML=TABS.map(([k,n,p])=>`<button data-go="${k}" ${k===t?'aria-current="page"':''}>${p==='B'?beads:p==='D'?dots:ln(p)}${n}</button>`).join('');
 const nw=location.hash!==cur;cur=location.hash;V[r](x);if(nw&&hi==null)view.scrollTop=0}
const go=h=>{if(location.hash==='#'+h)render();else location.hash=h};
addEventListener('hashchange',()=>{render();view.focus({preventScroll:true})});
function closeSheet(){$('#sheet').hidden=true;view.querySelectorAll('.ay.on').forEach(e=>e.classList.remove('on'))}
const turn=d=>{const p=S.page+d;if(p<1||p>604)return;S.page=p;save();if(location.hash!=='#reader'){history.replaceState(null,'','#reader');cur='#reader'}V.reader();view.scrollTop=0};
const A={render,
 pray(e){const i=+e.dataset.i,d=ymd(),p=S.prayed[d]||[];if(!p.includes(i)&&times()[i]>Date.now())return toast('لم يدخل وقت '+PN[i]+' بعد');S.prayed[d]=p.includes(i)?p.filter(x=>x!==i):[...p,i];save();V.home();view.querySelector(`.pr[data-i="${i}"]`).focus({preventScroll:true})},
 rec(e){S.rec=+e.dataset.i;save();V.listen()},turn(e){turn(+e.dataset.d)},
 readpage(){const d=ymd(),r=S.read[d]||[];if(!r.includes(S.page)){S.read[d]=[...r,S.page];if(S.read[d].length===S.goal)toast('أتممت وِرد اليوم. تقبّل الله')}save();S.page===604?toast('ختمت المصحف. تقبّل الله منك'):turn(1)},
 size(){S.size={23:27,27:32,32:38,38:23}[S.size]||27;save();document.documentElement.style.setProperty('--qs',S.size+'px')},
 ayah(e){const x=Q[+e.dataset.i],n=SURAHS[x[0]-1][0]+' '+ar(x[1]);closeSheet();e.classList.add('on');const s=$('#sheet');s.hidden=false;s.innerHTML=`<div role="dialog" aria-label="${n}"><b style="font-size:19px">${n}</b><a class="btn" target="_blank" rel="noopener" href="https://quran.com/ar/${x[0]}:${x[1]}/tafsirs/ar-tafsir-muyassar">التفسير الميسّر في Quran.com</a><button class="btn alt" style="background:var(--dawn)" id="cp">انسخ الآية</button><button class="btn alt" id="cl">إغلاق</button></div>`;
  $('#cl').onclick=()=>{closeSheet();e.focus({preventScroll:true})};$('#cp').onclick=()=>navigator.clipboard.writeText(`${x[4]} (${n})`).then(()=>{closeSheet();toast('نُسخت الآية')},()=>toast('لم يسمح المتصفح بالنسخ'));s.querySelector('a').focus({preventScroll:true})},
 verse(e){const[s,a]=e.dataset.s.split(',').map(Number);loadQ().then(()=>{hi=Q.findIndex(x=>x[0]===s&&x[1]===a);go('page-'+Q[hi][2])}).catch(()=>toast('تعذّر تحميل المصحف'))},
 sunna(e){const i=+e.dataset.i,d=ymd(),p=S.sunan[d]||[];S.sunan[d]=p.includes(i)?p.filter(x=>x!==i):[...p,i];save();V.sunan();view.querySelector(`[data-i="${i}"]`).focus({preventScroll:true})},
 goal(e){S.goal=+e.dataset.i;save();const y=view.scrollTop;V.more();view.scrollTop=y},
 deldua(e){const i=+e.dataset.i,x=S.duas[i];S.duas.splice(i,1);save();V.dua();ask('حُذف الدعاء',`<button class="btn" id="ok">استرجعه</button>`,()=>{S.duas.splice(i,0,x);save();V.dua()})},
 wipe(){ask('هل تمسح صلواتك ووِردك وأدعيتك من هذا المتصفح؟','<button class="btn" id="ok">امسح</button>',()=>{try{localStorage.removeItem(KEY)}catch{}location.hash='home';location.reload()})}};
function ask(t,b,f){const s=$('#sheet');s.hidden=false;s.innerHTML=`<div role="dialog"><b style="font-size:18px">${t}</b>${b}<button class="btn alt" id="cl">إغلاق</button></div>`;$('#cl').onclick=closeSheet;$('#ok').onclick=()=>{closeSheet();f()};$('#ok').focus()}
document.addEventListener('click',e=>{if(e.target.id==='sheet')return closeSheet();const b=e.target.closest('[data-go],[data-a]');if(!b||b.disabled)return;if(b.dataset.ay)hi=+b.dataset.ay;if(b.dataset.go)go(b.dataset.go);else A[b.dataset.a](b)});
document.addEventListener('keydown',e=>{if(e.key==='Escape')closeSheet();if((e.key==='Enter'||e.key===' ')&&e.target.classList.contains('ay')){e.preventDefault();A.ayah(e.target)}});
setInterval(()=>{if(!document.hidden&&/^(#home)?$/.test(location.hash)&&!view.contains(document.activeElement))V.home()},30000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&/^(#home)?$/.test(location.hash))V.home()});
render();
}
