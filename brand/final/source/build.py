"""Rebuilds every SVG/PNG and the preview page:  python3 build.py  (needs skia-pathops, fonttools, node + playwright)"""
import json, os, re, subprocess, sys, tempfile
from marks import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); jobs=[]
sys.path.append(os.path.join(ROOT,"../round-3/source"))
def svg(p,ink,bg=None,pad=0,size=None,fit=.74,radius=0):
    x0,y0,x1,y1=p.bounds
    if size: s=size*fit/max(x1-x0,y1-y0); p=move(p,size/2-(x0+x1)/2*s,size/2-(y0+y1)/2*s,s); W=H=size
    else: p=move(p,pad-x0,pad-y0); W,H=round(x1-x0+2*pad,2),round(y1-y0+2*pad,2)
    r=f'<rect width="{W}" height="{H}" rx="{radius}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="ضُلّنا DULLNA"><title>ضُلّنا | DULLNA</title>{r}<path fill="{ink}" d="{d(p)}"/></svg>',W,H
def save(path,s,width):
    f=f"{ROOT}/{path}"; os.makedirs(os.path.dirname(f),exist_ok=True); open(f+".svg","w").write(s[0])
    jobs.append([f+".svg",f+".png",width,round(width*s[2]/s[1])])
def family(folder,kind,p,px):
    x0,_,x1,_=p.bounds
    for v,c,b in (("on-light",GREEN,PAPER),("on-dark",CREAM,GREEN),("green-transparent",GREEN,None),("cream-transparent",CREAM,None),("mono-black","#000",None),("mono-white","#fff",None)):
        save(f"{folder}/{kind}/{kind}-{v}",svg(p,c,b,(x1-x0)*.16 if b else 0),px)
for folder,c in (("A-as-sent",0),("B-clear-reading",1)):
    family(folder,"logo",stacked(c),2000); family(folder,"lockup",lockup(c),2800); family(folder,"wordmark",word(c),2000)
    save(f"{folder}/badge/badge",svg(stacked(c),CREAM,GREEN,size=1024,fit=.84,radius=230),2048)
family(".","symbol",SYMBOL,2000)
save("app-icon/app-icon",svg(SYMBOL,CREAM,GREEN,size=1024),1024); save("app-icon/app-icon-light",svg(SYMBOL,GREEN,CREAM,size=1024),1024)
os.makedirs(f"{ROOT}/app-icon/sizes",exist_ok=True)
for z in (180,120,60,29): jobs.append([f"{ROOT}/app-icon/app-icon.svg",f"{ROOT}/app-icon/sizes/app-icon-{z}.png",z,z])

# primary logo: the icon tile with the name below it
def primary(name_ink,latin_ink,tile_ink,sym_ink,bg):
    W,T=1500,1000; w=word(1); x0,y0,x1,y1=w.bounds; s=760/(x1-x0); H=round(150+T+80+(y1-y0)*s+150)
    t=svg(SYMBOL,sym_ink,size=T,fit=.735)[0].split("</title>")[1].replace("</svg>","")
    at=lambda p:d(move(p,W/2-(x0+x1)/2*s,150+T+80-y0*s,s)); r=f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="ضُلّنا DULLNA"><title>ضُلّنا | DULLNA</title>{r}<g transform="translate(250 150)"><rect width="{T}" height="{T}" rx="225" fill="{tile_ink}"/>{t}</g><path fill="{name_ink}" d="{at(arabic(1))}"/><path fill="{latin_ink}" d="{at(LATIN)}"/></svg>',W,H
for v,a in (("on-light",(GREEN,CLAY,GREEN,CREAM,PAPER)),("on-dark",(CREAM,AMBER,CREAM,GREEN,GREEN)),("light-transparent",(GREEN,CLAY,GREEN,CREAM,None)),("dark-transparent",(CREAM,AMBER,CREAM,GREEN,None))): save(f"primary/primary-{v}",primary(*a),2000)

import page as old          # phone mock-up and base styles
ic=svg(SYMBOL,CREAM,GREEN,size=1024)[0]; il=svg(SYMBOL,GREEN,CREAM,size=1024)[0]
S=lambda p,c: svg(p,c)[0]
sizes="".join(f'<figure><div style="width:{z}px">{ic}</div><figcaption>{z}</figcaption></figure>' for z in (120,60,29,16))
pal="".join(f'<div style="background:{c};color:{t}"><strong>{n}</strong><span dir="ltr">{c}</span></div>' for n,c,t in (("ضُل",GREEN,CREAM),("رملي",CREAM,GREEN),("ورق",PAPER,GREEN)))
html=f'''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>شعار ضُلّنا</title>
<meta name="claude:search" content="Logo presentation for DULLNA (ضُلّنا): three people sitting under one shade, in deep green and cream. Compares two versions of the Arabic lettering and shows light and dark versions, app icon on a phone, small sizes, one-colour versions and the palette. Arabic brand board.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alexandria:wght@400;700&display=swap">
<style>{old.CSS}
body,.type{{font-family:Alexandria,Tahoma,sans-serif}}body{{--c:{GREEN};--l:{PAPER};--x:{CREAM}}}
.hero{{background:{GREEN};color:{CREAM};display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:32px 7vw;align-items:center;padding:clamp(32px,5vw,72px) max(5vw,16px)}}.hero p{{font-size:18px;margin-top:12px}}.hero svg{{max-width:460px;margin:auto}}
.two{{background:{PAPER};color:{GREEN};padding:clamp(32px,5vw,72px) max(5vw,16px)}}.two>div{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px 7vw;margin-top:32px}}.two svg{{max-width:420px;margin-bottom:20px}}.two h3{{font-size:20px}}
.pair>div{{padding:clamp(40px,6vw,90px) clamp(28px,6vw,90px)}}.sw{{grid-auto-flow:column}}@media(max-width:700px){{.hero,.two>div{{grid-template-columns:minmax(0,1fr)}}.pair>div{{padding:48px 12vw}}.sw div,.sw div:nth-child(n+4){{grid-column:auto}}.sw{{grid-template-columns:repeat(3,minmax(0,1fr))}}}}
.phone .screen{{background:linear-gradient(160deg,{PAPER},#d9c7a6)}}.phone.dk .screen{{background:linear-gradient(160deg,#1c5a4d,#061f1a)}}</style></head><body>
<section class="hero"><div><h1>شعار ضُلّنا</h1><p>تلات أشخاص قاعدين مع بعض تحت ضُل واحد. مرسوم من جديد من الصورة اللي بعتّها، بمنحنيات نضيفة تتكبّر لأي مقاس.</p></div>{S(stacked(1),CREAM)}</section>
<section class="two"><h2>نسختين للاسم</h2><div><div>{S(word(1),GREEN)}<h3>ب. قراءة أوضح (ترشيحي)</h3><p>اللام بطول الألف والضمة موجودة، فالكلمة بتتقري «ضُلّنا» من أول نظرة.</p></div>
<div>{S(word(0),GREEN)}<h3>أ. زي صورتك</h3><p>اللام قصيرة، فممكن تتشاف سِنّة زي النون. ومفيش ضمة على الضاد.</p></div></div></section>
<div class="pair"><div class="lt">{S(lockup(1),GREEN)}</div><div class="dk">{S(lockup(1),CREAM)}</div></div>
<div class="use"><div class="phones">{old.phone(ic,0,0)}{old.phone(il,0,1)}</div><div class="spec"><h3>الأيقونة من 120 لحد 16 بكسل</h3><div class="sizes">{sizes}</div><p>الأيقونة فيها الرمز بس، لأن الاسم بيتكتب تحتها على الشاشة، وجواها مش هيتقري.</p>
<h3>أبيض وأسود</h3><div class="mono"><div>{S(stacked(1),"#000")}</div><div>{S(stacked(1),"#fff")}</div></div></div></div>
<div class="sw">{pal}</div>
<div class="type"><p class="big">اتفضّل، المكان مكانك</p><div><h3>خط الواجهة: <span dir="ltr">Alexandria</span></h3><p>خط عربي ولاتيني حديث، مجاني ومفتوح المصدر، وسُمكه وشكله قريبين من حروف الشعار.</p></div></div>
</body></html>'''
open(f"{ROOT}/index.html","w").write(html)
with tempfile.NamedTemporaryFile("w",suffix=".json") as f:
    json.dump(jobs,f); f.flush(); subprocess.run(["node",os.path.join(ROOT,"source/export.js"),f.name],check=True,timeout=100)
print(len(jobs),"PNG files")
