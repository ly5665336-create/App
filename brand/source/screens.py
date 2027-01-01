"""Phone screens as HTML (360x800 css px @3 = 1080x2400, the A73 panel). python screens.py <outdir> <fonts_dir> <splash_bg.png>"""
import sys,os
out,F,bg=sys.argv[1:4]; A=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets'))
css=f'''@font-face{{font-family:Alx;src:url(file://{F}/alexandria-arabic-wght-normal.woff2);font-weight:100 900;unicode-range:U+0600-06FF,U+FB50-FEFF}}
@font-face{{font-family:Alx;src:url(file://{F}/alexandria-latin-wght-normal.woff2);font-weight:100 900;unicode-range:U+0000-00FF,U+2000-206F}}
*{{box-sizing:border-box;margin:0}}body{{width:360px;height:800px;font:400 14px/1.5 Alx;color:#26132F;background:#FBF8FC;overflow:hidden;position:relative;direction:rtl}}
.sb{{position:absolute;inset:0 0 auto;height:36px;padding:0 20px;display:flex;justify-content:space-between;align-items:center;font-size:12px;font-weight:500;direction:ltr;z-index:5}}
.nav{{position:absolute;bottom:8px;left:120px;width:120px;height:4px;border-radius:4px;background:currentColor;opacity:.75}}img{{display:block}}'''
BAT='<svg width="40" height="12" viewBox="0 0 40 12" fill="currentColor"><path d="M0 12 14 0v12z"/><rect x="21" y="1" width="17" height="10" rx="3"/><rect x="38.5" y="4" width="1.5" height="4" rx=".7"/></svg>'
SB=lambda:f'<div class="sb"><span>4:12</span>{BAT}</div>'
def page(n,body,x=''): open(f'{out}/{n}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{css}{x}</style><body>{SB()}{body}<i class="nav"></i>')
I=lambda k,s=24:f'<img src="file://{A}/icons/{k}.svg" width="{s}" height="{s}">'
os.makedirs(out,exist_ok=True)
page('splash',f'''<div style="position:absolute;inset:0;background:url(file://{os.path.abspath(bg)}) center/cover"></div>
<img style="position:absolute;left:94px;bottom:118px;width:172px" src="file://{A}/logo/lockup-vertical-color.svg">''')
# --- home: one ring for the day, three commitments, nothing else
import math
def arc_(i,done):
    a0=-90+i*72+9;a1=a0+54;p=lambda a:(100+80*math.cos(math.radians(a)),100+80*math.sin(math.radians(a)))
    (x0,y0),(x1,y1)=p(a0),p(a1); return f'<path d="M{x0:.1f} {y0:.1f}A80 80 0 0 1 {x1:.1f} {y1:.1f}" stroke="{"#F0492E" if done else "#26132F22"}"/>'
ringsvg='<svg width="232" height="232" viewBox="0 0 200 200" fill="none" stroke-width="22" stroke-linecap="round" style="transform:scaleX(-1);display:block;margin:auto">'+''.join(arc_(i,i<3) for i in range(5))+'</svg>'
rows=[('mushaf','ورد القرآن','صفحتان',1),('tasbih','أذكار المساء','٥ دقائق',0),('dua','دعاء','دقيقة',0)]
def row(k,t,s,ok):
    c='<svg width="26" height="26"><circle cx="13" cy="13" r="%s" fill="none" stroke="%s" stroke-width="%s"/></svg>'%(('8.5','#F0492E','7') if ok else ('11.5','#26132F44','1.6'))
    return f'<div style="display:flex;align-items:center;gap:14px;height:76px;border-bottom:1px solid #26132F1c">{I(k,32)}<div style="flex:1"><b style="font-weight:600;font-size:16px;display:block;line-height:1.5">{t}</b><span style="opacity:.68;font-size:13px">{s}</span></div>{c}</div>'
page('home',f'''<div style="position:absolute;inset:0 0 auto;height:452px;background:#DDD4E6"></div><div style="position:relative;padding:58px 24px 0">
<h1 style="font-size:26px;font-weight:600;line-height:1.3">يومُ الجمعة</h1>
<div style="position:relative;margin-top:34px">{ringsvg}<div style="position:absolute;inset:0;display:grid;place-content:center;text-align:center"><b style="font-size:30px;font-weight:600;line-height:1.3">المغرب</b><span style="font-size:15px">بعد ٤٨ دقيقة</span></div></div>
<p style="text-align:center;font-size:15px;margin-top:20px">ثلاث صلوات في وقتها. بقيت اثنتان.</p>
<div style="margin-top:52px">{"".join(row(*r) for r in rows)}</div></div>''')
# --- launcher: the icon among ordinary neighbours
cols=['#2F7D5B','#1E4E8C','#D9A441','#3C3C46','#5AA9E6','#7A8B99','#23806F','#B9C0CC','#31415E','#8C6BB1','#4B5563']
def ic(i): return f'<div style="width:58px;height:58px;border-radius:19px;background:{cols[i]};opacity:.92"></div>'
cells=[ic(0),ic(1),ic(2),ic(3),ic(4),f'<div><img src="file://{A}/app-icon/play-store-512.svg" width="58" height="58" style="border-radius:19px"><p style="font-size:12px;text-align:center;margin-top:5px;color:#fff">الزم</p></div>',ic(5),ic(6)]
page('launcher',f'''<div style="position:absolute;inset:0;background:linear-gradient(#6D5C86,#B79BB4 60%,#E8B9A8)"></div><div style="position:relative;color:#fff;text-align:center;padding-top:104px"><div style="font-size:72px;font-weight:300;line-height:1.1;direction:ltr">4:12</div><p style="font-size:15px">الجمعة، ١ يناير</p></div>
<div style="position:absolute;inset:auto 24px 150px;display:grid;grid-template-columns:repeat(4,58px);justify-content:space-between;row-gap:34px;align-items:start">{"".join(cells)}</div>
<div style="position:absolute;inset:auto 24px 42px;display:flex;justify-content:space-between">{ic(7)}{ic(8)}{ic(9)}{ic(10)}</div><style>.sb,.nav{{color:#fff}}</style>''')
# --- store listing (concept). No invented ratings or downloads.
shot=lambda t,body,bgc:f'<div style="flex:none;width:118px;height:236px;border-radius:12px;background:{bgc};padding:16px 12px;overflow:hidden;text-align:center"><b style="font-size:13px;font-weight:600;line-height:1.45;display:block;height:40px">{t}</b>{body}</div>'
mini=f'<svg width="92" height="92" viewBox="0 0 200 200" fill="none" stroke-width="24" stroke-linecap="round" style="transform:scaleX(-1);margin-top:36px">'+''.join(arc_(i,i<3) for i in range(5))+'</svg>'
page('store',f'''<div style="padding:50px 22px 0"><div style="display:flex;justify-content:space-between;font-size:20px;line-height:1"><svg width="22" height="22" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 11h14M12 5l6 6-6 6"/></svg><svg width="22" height="22" viewBox="0 0 22 22" fill="currentColor"><circle cx="11" cy="4" r="2"/><circle cx="11" cy="11" r="2"/><circle cx="11" cy="18" r="2"/></svg></div>
<div style="display:flex;gap:16px;margin-top:26px;align-items:center"><img src="file://{A}/app-icon/play-store-512.svg" width="76" height="76" style="border-radius:17px"><div><h1 style="font-size:20px;font-weight:600;line-height:1.35">الزم: صلاة وقرآن وأذكار</h1><p style="font-size:13px;color:#8C2413;font-weight:500">ILZAM</p></div></div>
<div style="display:flex;text-align:center;margin-top:22px;font-size:12px"><div style="flex:1"><b style="font-size:14px;font-weight:600;display:block">جديد</b>لا تقييمات بعد</div><div style="flex:1;border-inline:1px solid #26132F22"><b style="font-size:14px;font-weight:600;display:block">+3</b>للجميع</div></div>
<div style="margin-top:22px;height:44px;border-radius:22px;background:#26132F;color:#fff;display:grid;place-content:center;font-weight:600;font-size:15px">تثبيت</div>
<div style="margin:24px -22px 0;overflow:hidden"><div style="display:flex;gap:10px;padding-right:22px;width:394px">{shot("قليلٌ دائم",f'<img src="file://{A}/logo/mark-color.svg" width="84" style="margin:26px auto 0">',"#DDD4E6")}{shot("يومك حلقة واحدة",mini,"#F1EBF5")}{shot("وِردك في مكانه",f'<img src="file://{A}/icons/mushaf-on-dark.svg" width="84" style="margin:38px auto 0">',"#26132F;color:#fff")}</div></div>
<h2 style="font-size:16px;font-weight:600;margin-top:24px">عن هذا التطبيق</h2><p style="font-size:14px;margin-top:6px;line-height:1.75">يعينك على المداومة: صلاتك، وِردك، وأذكارك. التزامٌ صغير كل يوم، من غير ضجيج.</p>
<div style="display:flex;gap:8px;margin-top:16px;font-size:13px"><span style="border:1px solid #26132F44;border-radius:9px;padding:6px 12px">أسلوب حياة</span><span style="border:1px solid #26132F44;border-radius:9px;padding:6px 12px">عبادات</span></div></div>''')
