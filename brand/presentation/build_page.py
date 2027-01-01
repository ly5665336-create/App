"""Builds index.html for the brand presentation."""
import os
H=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(H,'..','assets')
def svg(p,cls=''):
    s=open(f'{A}/{p}.svg').read(); return s.replace('<svg ',f'<svg aria-hidden="true" class="{cls}" ',1)
dirs=[('sukun','السكون','logo/mark-color','#DDD4E6','#26132F','«اِلزمْ» فعل أمر <b>مبنيّ على السكون</b>. جملة إعراب يعرفها كل طالب عربي، وهي نفسها وعد التطبيق. لامٌ تحتضن سكونها: خط واحد وحلقة واحدة.','هادئة، ذكية، لا تحتاج شرحاً طويلاً.'),
('urwa','العُروة','directions/2-urwa','#F1E7D2','#14234F','من «العروة الوثقى» (البقرة ٢٥٦). حبل يلتف حول عمود ثابت خمس لفّات، بعدد الصلوات. الالتزام هنا شيء تمسكه بيدك.','دافئة، ملموسة، قوية.'),
('seven','الأثر','directions/3-seven','#0E6B52','#FFFFFF','سبع بصمات في سجادة: الجبهة واليدان والركبتان والقدمان، من حديث «أُمرتُ أن أسجد على سبعة أعظم» (متفق عليه). لا ترى المصلّي، بل ترى أثره.','مؤثرة وصامتة.'),
('zill','الظل','directions/4-zill','#EFE6F1','#14234F','ألفٌ قائمة تحت الشمس، وظلّها هو ساعة الصلاة كما عرفها المسلمون قروناً. شعار حيّ يطول ظله ويقصر مع اليوم.','مضيئة، دقيقة، متحركة.'),
('saff','الصفّ','directions/5-saff','#F6BFC6','#0B3A48','القيام والركوع والسجود والجلوس، مرسومة بجسد واحد وحلقة للرأس. استلهمتُه من مراجعك لهيئات المصلّين، بأشكال جديدة وبلا ملامح.','إنسانية، واضحة، قريبة.')]
crit=[('الأصالة','Originality'),('الهوية البصرية','Visual identity'),('التعرّف على العلامة','Brand recognition'),('سهولة التذكّر','Memorability'),('العمل بكل المقاسات','Scalability'),('الارتباط العاطفي','Emotional connection'),('الانسجام البصري','Visual harmony')]
sc=dict(sukun=[9,9,9,9,10,8,10],urwa=[8,8,8,8,6,8,8],seven=[10,8,6,8,7,10,7],zill=[8,8,7,8,8,7,9],saff=[6,8,7,7,6,9,8])
names=[x[1] for x in dirs]
band=''.join(f'''<section class="dir" style="--g:{g};--i:{i}"><img src="img/{k}.jpg" alt="{t}: تصيير ثلاثي الأبعاد للاتجاه" width="1600" height="1200"{' loading="lazy"' if n else ''}><div>{svg(m,'mk')}<h3>{t}</h3><p>{p}</p><p class="per">{q}</p></div></section>''' for n,(k,t,m,g,i,p,q) in enumerate(dirs))
best=[max(sc[k][r] for k in sc) for r in range(7)]
rows=''.join(f'<tr><th scope="row">{a}<small lang="en">{e}</small></th>'+''.join(f'<td{" class=top" if sc[k][r]==best[r] else ""}>{sc[k][r]}</td>' for k in sc)+'</tr>' for r,(a,e) in enumerate(crit))
tot='<tr class="tot"><th scope="row">المجموع من ٧٠</th>'+''.join(f'<td>{sum(sc[k])}</td>' for k in sc)+'</tr>'
icons=[('qiyam','القيام'),('sujud','السجود'),('women','المصلّية'),('mushaf','القرآن'),('dua','الدعاء'),('tasbih','الأذكار'),('masjid','المسجد'),('hilal','الهلال')]
ic=''.join(f'<li>{svg("icons/"+k)}<span>{t}</span></li>' for k,t in icons)
live=open(f'{A}/logo/mark-color.svg').read().replace('<path fill="#F0492E"','<path class="fall" fill="#F0492E"').replace('<svg ','<svg aria-hidden="true" ',1)
apps=''.join(f'<figure><img src="img/app-{k}.jpg" width="720" height="1600" loading="lazy" alt="شاشة {t}"><figcaption><b>{t}</b>{c}</figcaption></figure>' for k,t,c in (('home','الرئيسية','ماذا بقي من يومي؟'),('quran-read','القراءة','أين توقفت؟'),('quran-listen','الاستماع','من يقرأ الآن؟'),('library','المكتبة','ماذا أتعلم اليوم؟')))
html=f'''<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>هوية الزم</title>
<meta name="claude:search" content="Brand identity presentation in Arabic for an Islamic habit app. Shows five rendered logo directions, a scored comparison, the recommended minimal mark (an Arabic letter lam holding a red ring), colours, typeface, icon set, and phone, app store, splash and four app screen mockups on a pale lilac ground.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alexandria:wght@300;400;500;600&display=swap">
<style>
:root{{color-scheme:light;--ink:#26132F;--red:#F0492E;--dawn:#DDD4E6;--milk:#FBF8FC}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--milk);color:var(--ink);font:400 17px/1.8 Alexandria,"Noto Sans Arabic",Tahoma,sans-serif;overflow-x:clip}}
img{{display:block;max-width:100%;height:auto}}h1,h2,h3,p{{margin:0}}h2{{font-weight:600;font-size:clamp(30px,4.4vw,48px);line-height:1.3}}
.band{{padding:clamp(56px,8vw,112px) max(5vw,20px)}}.in{{max-width:1180px;margin:auto}}.lead{{max-width:62ch;margin-top:18px}}
.hero{{background:#DDD4E6;position:relative}}.hero img{{width:100%;height:min(88vh,780px);object-fit:cover}}
.hero div{{padding:36px max(5vw,20px) 56px;display:flex;flex-wrap:wrap;gap:24px 56px;align-items:center}}.hero svg{{width:clamp(150px,18vw,220px);height:auto;flex:none}}.hero p{{font-size:clamp(20px,2.4vw,28px);line-height:1.6;max-width:30ch}}
.dir{{display:grid;grid-template-columns:3fr 2fr;background:var(--g);color:var(--i)}}.dir img{{width:100%;height:100%;object-fit:cover}}.dir>div{{padding:clamp(28px,5vw,72px);align-self:center}}
.dir:nth-of-type(even) img{{order:2}}.mk{{height:92px;width:auto;max-width:100%;display:block;margin-bottom:26px}}h3{{font-size:clamp(28px,3.2vw,40px);font-weight:600;line-height:1.4}}.dir p{{margin-top:10px}}.dir .per{{font-weight:600}}
.scroll{{overflow-x:auto;margin-top:36px}}table{{border-collapse:collapse;width:100%}}th,td{{padding:12px 8px;border-bottom:1px solid #26132F22;text-align:center;font-weight:400}}thead th{{font-weight:600}}th[scope=row]{{text-align:start;line-height:1.5}}small{{display:block;font-size:13px;opacity:.72;direction:ltr;text-align:right}}td{{font-size:19px}}
td:nth-child(2),thead th:nth-child(2){{background:var(--dawn)}}.top{{font-weight:600;color:#B3270F}}.tot th,.tot td{{font-weight:600;border:0;font-size:20px}}
.pick{{background:var(--ink);color:var(--milk)}}.two{{display:grid;grid-template-columns:1fr 1fr;gap:clamp(28px,6vw,88px);align-items:center}}.live{{background:var(--dawn);border-radius:28px;display:grid;place-items:center;padding:48px 20px 24px}}.live svg{{height:300px;width:auto;overflow:visible}}
button{{font:500 16px Alexandria,sans-serif;min-height:44px;padding:0 20px;margin-top:22px;border:0;border-radius:22px;background:var(--ink);color:var(--milk);cursor:pointer}}button:focus-visible{{outline:3px solid var(--red);outline-offset:3px}}
@keyframes fall{{0%{{transform:translateY(-130px);opacity:0}}25%{{opacity:1}}70%{{transform:translateY(5px)}}100%{{transform:none}}}}.fall{{animation:fall 1.5s cubic-bezier(.3,0,.2,1)}}@media(prefers-reduced-motion:reduce){{.fall{{animation:none}}}}
.sw{{display:grid;grid-template-columns:5fr 3fr 1fr;height:210px;margin-top:36px}}.sw div{{padding:16px;display:flex;flex-direction:column;justify-content:flex-end;line-height:1.5}}.sw code{{font:400 14px/1.5 Alexandria,sans-serif;direction:ltr;text-align:right}}
.ty{{margin-top:56px;font-size:clamp(40px,8vw,92px);line-height:1.4;font-weight:600}}
ul{{list-style:none;padding:0;margin:40px 0 0;display:grid;grid-template-columns:repeat(8,1fr);gap:28px 20px;text-align:center}}li svg{{width:100%;max-width:84px;height:auto;display:block;margin:0 auto 8px}}li{{font-size:14px;line-height:1.5}}
.sz{{display:flex;flex-wrap:wrap;gap:28px;align-items:end;margin-top:56px}}.sz img{{border-radius:24%}}.full img{{width:100%}}.cap{{padding-top:22px}}
.apps{{display:grid;grid-template-columns:repeat(4,1fr);gap:clamp(14px,2.2vw,28px);margin-top:40px}}figure{{margin:0}}figure img{{border-radius:22px;width:100%;outline:1px solid #26132F1f}}figcaption{{margin-top:14px;font-size:15px;line-height:1.6}}figcaption b{{display:block;font-size:17px;font-weight:600}}
@media(max-width:760px){{.apps{{grid-template-columns:1fr 1fr;gap:28px 14px}}.dir,.two{{grid-template-columns:1fr}}.dir:nth-of-type(even) img{{order:0}}ul{{grid-template-columns:repeat(4,1fr)}}th,td{{padding:10px 3px;font-size:14px}}td{{font-size:16px}}.sw{{grid-template-columns:3fr 2fr 2fr}}.hero img{{height:62vh}}}}
</style></head><body>
<header class="hero"><img src="img/sukun_wide.jpg" alt="حرف لام يحتضن حلقة السكون الحمراء" width="2400" height="1200"><div>{svg('logo/lockup-vertical-color')}<h1 style="font-size:clamp(20px,2.4vw,28px);line-height:1.6;font-weight:400;max-width:30ch">الزمْ: فعل أمر مبنيّ على السكون. من هذه الجملة بدأت الهوية.</h1></div></header>
<section class="band"><div class="in"><h2>خمسة اتجاهات</h2><p class="lead">كل اتجاه يجيب عن سؤال واحد بطريقة مختلفة: كيف يبدو الالتزام؟ ولا يعتمد أي شعار منها على قبة أو فانوس أو زخرفة ذهبية.</p></div></section>
<main>{band}
<section class="band"><div class="in"><h2>ترشيحي: السكون</h2><p class="lead">هو الأقوى في خمسة معايير من سبعة. «الأثر» أجرأ فكرةً وأعمق عاطفةً، لكنه يفقد معناه عند مقاس الأيقونة، ويحتاج شرحاً لمن يراه أول مرة.</p>
<div class="scroll"><table><thead><tr><td></td>{"".join(f'<th scope="col">{n}</th>' for n in names)}</tr></thead><tbody>{rows}{tot}</tbody></table></div><p style="font-size:14px;margin-top:14px">الدرجات من ١٠، وهي تقديري المهني وليست نتيجة اختبار مع مستخدمين.</p></div></section>
<section class="band pick"><div class="in two"><div><h2>خط واحد. حلقة واحدة.</h2><p class="lead">اللام هي أول حرف في جذر «لزم»، مرسومة بقطّة قلم القصب. وفي حضنها السكون، حيث يوضع فعلاً في الكتابة.</p><p class="lead"><b>ما هذه الحلقة؟</b> هي علامة السكون ( ـْ ) وليست نقطة. النقطة مصمتة والسكون دائرة مفرغة، واسمه من السكينة.</p><p class="lead">والحلقة حمراء لأن علامات الضبط في المصاحف المبكرة كُتبت بحبر يخالف لون الحروف، وكان الأحمر أشهرها.</p><p class="lead">عند فتح التطبيق تنزل الحلقة وتستقر. هذه هي الحركة الوحيدة في الهوية.</p></div>
<div class="live" id="live" style="color:var(--ink)">{live}<button id="again" type="button">أعد الحركة</button></div></div></section>
<section class="band"><div class="in"><h2>ثلاثة ألوان، وخط واحد، وقاعدة واحدة للرموز</h2>
<div class="sw"><div style="background:var(--dawn)"><b>غَلَس</b>ضوء ما قبل الفجر<code>#DDD4E6</code></div><div style="background:var(--ink);color:#fff"><b>حِبر</b>للحروف والنص<code>#26132F</code></div><div style="background:var(--red)"><b>زنجفر</b><code>#F0492E</code></div></div>
<p class="ty">قليلٌ دائم</p><p>خط Alexandria للعربية واللاتينية، مفتوح المصدر. الشعار نفسه مرسوم يدوياً وليس من خط جاهز.</p>
<ul>{ic}</ul><p class="lead">كل رمز يتبع قاعدة الشعار: حبر وحلقة واحدة. الحلقة رأسٌ للمصلّي، وشاهدٌ للسبحة، وهلالٌ للقبة.</p>
<div class="sz">{"".join(f'<img src="img/icon.svg" width="{s}" height="{s}" alt="أيقونة التطبيق بمقاس {s} بكسل">' for s in (192,96,48,24))}</div></div></section>
<section class="full" style="background:var(--dawn)"><div class="band in"><h2>شاشة الافتتاح</h2><p class="lead">على Galaxy A73، بأبعاد الجهاز وشاشته.</p></div><img src="img/phone_hero.jpg" alt="هاتف Galaxy A73 يعرض شاشة افتتاح الزم" width="1600" height="1600" loading="lazy"></section>
<section class="full" style="background:#3A1B47;color:#fff"><div class="band in"><h2>في الهاتف وفي المتجر</h2><p class="lead">من اليمين: الشاشة الرئيسية، الأيقونة بين التطبيقات، وصفحة Google Play. الصفحة تصوّر افتراضي والبيانات للعرض فقط.</p></div><img src="img/phone_trio.jpg" alt="ثلاثة هواتف: شاشة التطبيق الرئيسية، والأيقونة بين التطبيقات، وصفحة المتجر" width="2400" height="1500" loading="lazy"></section>
<section class="band"><div class="in"><h2>شاشات التطبيق</h2><p class="lead">لكل شاشة سؤال واحد تجيب عنه. حلقة الصلاة وأشرطة التقدّم الحمراء تُظهر ما أنجزته، والأزرار بالحبر. البيانات للعرض فقط.</p><div class="apps">{apps}</div></div></section>
</main><script>{{const f=document.querySelector('.fall');document.getElementById('again').addEventListener('click',()=>{{f.style.animation='none';f.getBoundingClientRect();f.style.animation=''}})}}</script></body></html>'''
open(f'{H}/index.html','w').write(html)
