INFO={
"1-rakuba":dict(name="الراكوبة",line="سقف قش على عمدان بشُعبة، وتحته ناس",
 idea="راكوبة مرسومة ببساطة: سقف قش بأطراف نازلة، شايلاه عمودين متفرعين من فوق. وتحتها تلات أشخاص، كل واحد بلونه، زي المواهب المختلفة لما تتلم في مكان واحد.",
 color="كحلي مايل للأخضر، وألوان دافية للناس.",font="Readex Pro",
 good="الأكتر سودانية، وصعب تلاقي تطبيق تاني بنفس الشكل.",risk="تفاصيل القش بتختفي في أصغر المقاسات، بس السقف والناس بيفضلوا باينين."),
"2-tree":dict(name="الشجرة",line="الناس جوه الشجرة نفسها",
 idea="شجرة سُنط عريضة بطبقات، والأشخاص جوه ضلها. هم جزء من الشجرة مش واقفين جنبها. والاسم مكتوب بخط مرن زي خط الإيد.",
 color="أخضر عميق وأصفر دافي.",font="Alexandria",
 good="أقوى أيقونة: كتلة واحدة واضحة، وشغالة بلون واحد.",risk="رمز الشجرة منتشر، فالتميز هنا جاي من الناس اللي جواها."),
"3-gathering":dict(name="القعدة",line="كلنا حوالين جذع واحد",
 idea="شجرة كبيرة بترمي ضلها على قعدة: أربع أشخاص حوالين الجذع. دي صورة اللمّة تحت ضل الشجرة زي ما هي.",
 color="عنابي مع برتقالي وأصفر ووردي.",font="Rubik",
 good="أوضح تعبير عن اللمّة والمجتمع.",risk="فيها أشخاص أكتر، فبتزحم في المقاسات الصغيرة.")}
APPS=["الهاتف","الرسائل","الصور","الكاميرا","الخرائط","الموسيقى","الطقس","الساعة","الملفات","الملاحظات","المتصفح"]
GLYPH=['<path d="M8 5c-2 1-3 3-2 6 2 6 6 10 12 12 3 1 5 0 6-2l-5-4-3 2c-2-1-4-3-5-5l2-3z"/>','<path d="M5 7h20v13H14l-5 4v-4H5z"/>','<path d="M4 23l7-9 5 6 4-4 6 7z"/><circle cx="21" cy="9" r="3"/>','<path d="M4 9h6l2-3h6l2 3h6v14H4zM15 12a4 4 0 100 8 4 4 0 000-8z" fill-rule="evenodd"/>','<path d="M15 4a8 8 0 00-8 8c0 6 8 14 8 14s8-8 8-14a8 8 0 00-8-8zm0 5a3 3 0 110 6 3 3 0 010-6z" fill-rule="evenodd"/>','<path d="M11 6l13-3v16a4 3 0 11-3-3V9l-7 2v11a4 3 0 11-3-3z"/>','<path d="M9 22a5 5 0 010-10 7 7 0 0113 1 4.500 4.500 0 010 9z"/>','<path d="M15 4a11 11 0 100 22 11 11 0 000-22zm-1 4h2v7l4 3-1 2-5-4z" fill-rule="evenodd"/>','<path d="M4 7h8l3 3h11v13H4z"/>','<path d="M7 4h16v22H7zm3 5v2h10V9zm0 5v2h10v-2zm0 5v2h6v-2z" fill-rule="evenodd"/>','<path d="M15 4a11 11 0 100 22 11 11 0 000-22zm6 5l-4 8-8 4 4-8z" fill-rule="evenodd"/>']
def phone(icon,bg,dark):
    t="".join(f'<li><i><svg viewBox="0 0 30 30" aria-hidden="true">{g}</svg></i><span>{a}</span></li>' for a,g in zip(APPS,GLYPH))
    k=t.split("</li>"); k.insert(5,f'<li class="us"><i>{icon}</i><span>ضُلّنا</span>'); t="</li>".join(k)
    return f'<div class="phone {"dk" if dark else ""}"><div class="screen"><b>4:20</b><ul>{t}</ul></div></div>'
def render(S,C):
    out=""
    for n,_,_,m,a,bg,*_ in C:
        i=INFO[n]; s=S[n]
        sw="".join(f'<div style="background:{c};color:{t}"><strong>{x}</strong><span dir="ltr">{c}</span></div>' for x,c,t in PAL[n])
        sizes="".join(f'<figure><div style="width:{z}px">{s["icon"]}</div><figcaption>{z}</figcaption></figure>' for z in (120,60,29,16))
        out+=f'''<section id="{n}" style="--c:{m};--x:{a};--l:{bg};--f:'{i["font"]}'">
<div class="intro"><div><h2>{n[0]}. {i["name"]}</h2><p class="lead">{i["line"]}</p></div><p>{i["idea"]}</p></div>
<div class="pair"><div class="lt">{s["word"]}</div><div class="dk">{s["wordd"]}</div></div>
<div class="use"><div class="phones">{phone(s["icon"],bg,0)}{phone(s["icon2"],bg,1)}</div>
<div class="spec"><h3>الأيقونة من 120 لحد 16 بكسل</h3><div class="sizes">{sizes}</div>
<h3>الرمز مع الاسم</h3><div class="lock">{s["lock"]}</div>
<h3>أبيض وأسود</h3><div class="mono"><div>{s["mb"]}</div><div>{s["mw"]}</div></div></div></div>
<div class="sw">{sw}</div>
<div class="type"><p class="big">اتفضّل، المكان مكانك</p><div><h3>خط الواجهة: <span dir="ltr">{i["font"]}</span></h3><p>للعناوين والنصوص داخل التطبيق، مجاني ومفتوح المصدر. أما حروف الشعار فمرسومة خصيصًا.</p><p>{i["color"]}</p></div></div>
</section>'''
    top="".join(f'<a href="#{n}"><span>{S[n]["icon"]}</span><strong>{INFO[n]["name"]}</strong><em>{INFO[n]["line"]}</em></a>' for n,*_ in C)
    rows="".join(f'<div class="col" style="--m:{m};--a:{a};border-color:{m}"><div class="w">{S[n]["word"]}</div><h3>{INFO[n]["name"]}</h3><p><b>ميزته:</b> {INFO[n]["good"]}</p><p><b>خد بالك:</b> {INFO[n]["risk"]}</p></div>' for n,_,_,m,a,*_ in C)
    return f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>هوية ضُلّنا، راكوبة وشجرة</title>
<meta name="claude:search" content="Brand identity comparison for DULLNA (ضُلّنا), a social app for creative talent. Shows three logo directions showing people under a shelter or a tree, side by side with light and dark versions, app icons on a phone home screen, small sizes, colours and typefaces. Arabic right-to-left logo presentation, brand board.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alexandria:wght@400;700&family=Readex+Pro:wght@400;700&family=Rubik:wght@400;700&display=swap">
<style>{CSS}</style></head><body>
<header><h1>هوية ضُلّنا، راكوبة وشجرة</h1><p>تلات تصاميم، في كل واحد ضُل وناس.</p><nav>{top}</nav></header>
{out}
<section class="end"><h2>ترشيحي: الراكوبة</h2><p>هي الأكتر تميزًا والأقرب للسودان، والاسم والصورة فيها بيقولوا نفس الكلام. لو الأهم عندك وضوح الأيقونة الصغيرة، اختار الشجرة.</p><div class="cols">{rows}</div>
<p class="note">قبل الاعتماد النهائي: محتاجين رأي ناس سودانيين في الشكل والقراءة، وفحص للعلامات التجارية المسجلة. الفحص ده لسه ماتعملش.</p></section>
</body></html>'''
CSS='''
:root{color-scheme:light}*{box-sizing:border-box;min-width:0}
body{margin:0;background:#fff;color:#1b1719;font:16px/1.7 "Readex Pro",Tahoma,sans-serif;overflow-x:clip}
svg{display:block;width:100%;height:auto}h1,h2,h3,p,ul,figure{margin:0}h1{font-size:clamp(32px,5vw,52px);line-height:1.25}h2{font-size:clamp(30px,4vw,44px);line-height:1.25}h3{font-size:16px}
header,.intro,.use,.type,.end{padding:clamp(32px,5vw,72px) max(5vw,16px)}
header>p{margin-top:8px;font-size:18px}nav{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(12px,3vw,40px);margin-top:clamp(24px,4vw,48px)}
nav a{color:inherit;text-decoration:none}nav a:focus-visible{outline:3px solid;outline-offset:6px}nav span svg{border-radius:22.5%}nav strong{display:block;font-size:clamp(17px,2.4vw,24px);margin-top:12px}nav em{font-style:normal;font-size:15px;display:block}
.intro{background:var(--c);color:var(--l);font-family:var(--f),Tahoma,sans-serif;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 6vw;align-items:end}.intro .lead{font-size:19px;color:var(--x)}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.pair>div{padding:clamp(40px,6vw,90px) clamp(28px,10vw,160px)}
.lt{--m:var(--c);--a:var(--x);background:var(--l)}.pair .dk{--m:var(--l);--a:var(--x);background:var(--c);box-shadow:inset 0 1px 0 rgb(255 255 255/.16)}
.use{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:40px 5vw;align-items:center}
.phones{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.phone{background:#17151a;padding:7px;border-radius:38px;max-width:290px;width:100%;margin:auto}.screen{border-radius:31px;background:linear-gradient(160deg,var(--l),color-mix(in srgb,var(--x) 55%,var(--l)));padding:18px 14px 26px;aspect-ratio:9/18;color:#1b1719}
.phone.dk .screen{background:linear-gradient(160deg,color-mix(in srgb,var(--c) 80%,#000),color-mix(in srgb,var(--c) 35%,#000));color:#fff}
.screen b{display:block;font-size:14px;padding-inline:8px;margin-bottom:22px}.screen ul{list-style:none;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px 12px}
.screen li{text-align:center;font-size:13px;line-height:1.4;white-space:nowrap}.screen i{display:block;aspect-ratio:1;border-radius:23%;overflow:hidden;background:rgb(255 255 255/.62);color:#4b464c;margin-bottom:4px}.dk i{background:rgb(255 255 255/.16);color:#fff}.screen i svg{fill:currentColor;padding:20%}.us i svg{padding:0}.us{font-weight:700}
.spec{display:grid;gap:14px}.sizes{display:flex;gap:22px;align-items:end;flex-wrap:wrap;margin-bottom:12px}.sizes svg{border-radius:22.5%}figcaption{font-size:13px;text-align:center}.lock{--m:var(--c);--a:var(--x);max-width:420px;margin-bottom:12px}
.mono{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));max-width:420px;border:1px solid #1b1719}.mono div{padding:20px 28px}.mono div+div{background:#000;color:#fff}
.sw{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr)}.sw div{padding:20px max(2vw,12px);min-height:120px;display:flex;flex-direction:column;justify-content:end}.sw span{text-align:right;font-size:15px}
.type{background:var(--l);color:var(--c);font-family:var(--f),Tahoma,sans-serif;display:grid;grid-template-columns:1.4fr 1fr;gap:24px 5vw;align-items:center}.big{font-weight:700;font-size:clamp(32px,5vw,64px);line-height:1.35}
.end>p{max-width:62ch;margin-top:12px;font-size:17px}.cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px;margin-block:36px}.col{border-top:3px solid;padding-top:24px}.w{max-width:200px;margin-bottom:20px}.col p{margin-top:8px}
@media(max-width:820px){.use,.type,.intro{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){.sw{grid-auto-flow:row;grid-template-columns:repeat(6,minmax(0,1fr))}.sw div{grid-column:span 2;min-height:96px}.sw div:nth-child(n+4){grid-column:span 3}.sw span{font-size:14px}.cols,.phones{grid-template-columns:minmax(0,1fr)}nav em{display:none}.pair{grid-template-columns:minmax(0,1fr)}.pair>div{padding:48px 20vw}}
'''

K="#1b1416"
PAL={"1-rakuba":[("ليل","#0E3B4F","#fff"),("جمرة","#E4572E",K),("عصرية","#F2A33A",K),("نعناع","#1F9A8A",K),("قش","#FFF6E9",K)],
"2-tree":[("ضُل","#1E5A3C","#fff"),("ليل","#12351F","#fff"),("شمس","#FFC857",K),("ورق","#8FD19E",K),("رمل","#F6F3E4",K)],
"3-gathering":[("عنابي","#7A1F3D","#fff"),("برتقالي","#E9682B",K),("أصفر","#E3A02C",K),("وردي","#C2476B","#fff"),("كريمي","#FFF3EA",K)]}
