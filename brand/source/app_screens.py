"""Core app screens (360x800 css px @3). python app_screens.py <outdir> <fonts_dir>"""
import sys,os,math
out,F=sys.argv[1:3]; A=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')); os.makedirs(out,exist_ok=True)
css=f'''@font-face{{font-family:Alx;src:url(file://{F}/alexandria-arabic-wght-normal.woff2);font-weight:100 900;unicode-range:U+0600-06FF,U+FB50-FEFF}}
@font-face{{font-family:Alx;src:url(file://{F}/alexandria-latin-wght-normal.woff2);font-weight:100 900;unicode-range:U+0000-00FF,U+2000-206F}}
*{{box-sizing:border-box;margin:0}}body{{width:360px;height:800px;font:400 14px/1.5 Alx;color:#26132F;background:#DDD4E6;overflow:hidden;position:relative;direction:rtl}}img,svg{{display:block}}b{{font-weight:600}}
.sb{{height:36px;padding:0 20px;display:flex;justify-content:space-between;align-items:center;font-size:12px;font-weight:500;direction:ltr}}
main{{padding:10px 20px 0}}header{{display:flex;align-items:center;gap:12px;height:48px}}h1{{font-size:25px;font-weight:600;flex:1}}h2{{font-size:16px;font-weight:600;margin:20px 0 10px}}
.c{{background:#FBF8FC;border-radius:20px}}.s{{font-size:13px;opacity:.74}}
nav{{position:absolute;inset:auto 0 0;height:84px;background:#FBF8FC;display:flex;padding:9px 8px 0}}nav div{{flex:1;display:flex;flex-direction:column;align-items:center;gap:2px;font-size:12px;opacity:.7}}nav .on{{opacity:1;font-weight:600}}nav svg{{width:48px;height:28px;padding:3px 13px;border-radius:14px}}nav .on svg{{background:#DDD4E6}}
.h{{position:absolute;bottom:7px;left:120px;width:120px;height:4px;border-radius:4px;background:#26132F}}'''
BAT='<svg width="40" height="12" viewBox="0 0 40 12" fill="currentColor"><path d="M0 12 14 0v12z"/><rect x="21" y="1" width="17" height="10" rx="3"/><rect x="38.5" y="4" width="1.5" height="4" rx=".7"/></svg>'
def g(p,sw=2,sz=22,dot=''): return f'<svg width="{sz}" height="{sz}" viewBox="0 0 22 22" fill="none" stroke="#26132F" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"><path d="{p}"/>{dot}</svg>'
T=[('الرئيسية','M3 10.5 11 3l8 7.5V19h-5.500v-5h-5v5H3z'),('القرآن','M11 6C8.500 4 5.500 4 2.500 4.500V17c3-.5 6-.5 8.500 1.500 2.500-2 5.500-2 8.500-1.500V4.500C16.500 4 13.500 4 11 6zM11 6v12.500'),('الأذكار','BEADS'),('المكتبة','M4 3.500h4v15H4zM8 6.500h4v12H8zM13.500 5l3.600-1 3.600 14-3.600 1z'),('المزيد','DOTS')]
def tab(i,on):
    n,p=T[i]
    if p=='BEADS': s='<svg viewBox="0 0 22 22" fill="#26132F">'+''.join(f'<circle cx="{11+7.3*math.cos(math.radians(a)):.1f}" cy="{9.3+7.3*math.sin(math.radians(a)):.1f}" r="1.750"/>' for a in range(90,450,36))+'<rect x="10.1" y="17" width="1.800" height="4.500" rx=".9"/></svg>'
    elif p=='DOTS': s='<svg viewBox="0 0 22 22" fill="#26132F"><circle cx="4" cy="11" r="2"/><circle cx="11" cy="11" r="2"/><circle cx="18" cy="11" r="2"/></svg>'
    else: s=g(p)
    return f'<div class="{"on" if on else ""}">{s}{n}</div>'
def page(n,on,body): open(f'{out}/{n}.html','w').write(f'<!doctype html><meta charset=utf-8><style>{css}</style><body><div class="sb"><span>4:12</span>{BAT}</div><main>{body}</main><nav>{"".join(tab(i,i==on) for i in range(5))}</nav><i class="h"></i>')
I=lambda k,s: f'<img src="file://{A}/icons/{k}.svg" width="{s}" height="{s}">'
CH=g('M13.500 5 7.500 11l6 6',2,20)                          # forward = left in Arabic
SEARCH=g('M10 16.500a6.500 6.500 0 1 0 0-13 6.500 6.500 0 0 0 0 13zM15 15l4.500 4.500',2,24)
# ---- home
def seg(i,st):
    a0=-90+i*72+9;p=lambda a:f'{100+80*math.cos(math.radians(a)):.1f} {100+80*math.sin(math.radians(a)):.1f}'
    return f'<path d="M{p(a0)}A80 80 0 0 1 {p(a0+54)}" stroke="{"#F0492E" if st else "#26132F24"}"/>'
names=['الفجر','الظهر','العصر','المغرب','العشاء']
lab=''.join(f'<span style="position:absolute;left:{130-118*math.cos(math.radians(-90+i*72+36)):.0f}px;top:{106+104*math.sin(math.radians(-90+i*72+36)):.0f}px;transform:translate(-50%,-50%);font-size:13px;{"font-weight:600" if i==3 else "opacity:.74"}">{n}</span>' for i,n in enumerate(names))
ring=f'<div style="position:relative;width:260px;height:212px;margin:8px auto 0"><svg width="176" height="176" viewBox="0 0 200 200" fill="none" stroke-width="21" stroke-linecap="round" style="position:absolute;left:42px;top:18px;transform:scaleX(-1)">{"".join(seg(i,i<3) for i in range(5))}</svg>{lab}<div style="position:absolute;inset:0;display:grid;place-content:center;text-align:center"><b style="font-size:24px;line-height:1.35">المغرب</b><span style="font-size:13px">بعد ٤٨ دقيقة</span></div></div>'
card=lambda k,t,s:f'<div class="c" style="height:140px;padding:16px 16px 0">{I(k,46)}<b style="display:block;font-size:17px;margin-top:9px;line-height:1.5">{t}</b><span class="s">{s}</span></div>'
page('home',0,f'<header><img src="file://{A}/logo/mark-color.svg" height="38"><h1>يوم الجمعة</h1></header>{ring}<p style="text-align:center;margin-top:26px">صلّيت ثلاثاً، وبقيت اثنتان</p><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:20px">{card("mushaf","القرآن","بقيت صفحتان اليوم")}{card("tasbih","الأذكار","حان وقت المساء")}{card("dua","الدعاء","أدعيتك المحفوظة")}{card("library","المكتبة","حديث وسيرة وسنن")}</div>')
# ---- quran
def tabs(on): return '<div class="c" style="display:flex;padding:5px;margin-top:14px;border-radius:18px">'+''.join(f'<div style="flex:1;height:44px;display:grid;place-content:center;border-radius:14px;font-size:15px;{"background:#26132F;color:#fff;font-weight:600" if i==on else ""}">{t}</div>' for i,t in enumerate(('القراءة','الاستماع','التفسير')))+'</div>'
def li(items): return '<div class="c" style="padding:0 16px">'+''.join(f'<div style="display:flex;align-items:center;gap:14px;height:{h}px;{"border-top:1px solid #26132F1c" if i else ""}">{x}</div>' for i,(h,x) in enumerate(items))+'</div>'
H=f'<header><h1>القرآن الكريم</h1>{SEARCH}</header>'
cont=lambda k,t,s,pc,act:f'<div class="c" style="padding:16px;margin-top:14px"><div style="display:flex;align-items:center;gap:14px">{k}<div style="flex:1"><b style="font-size:17px;display:block">{t}</b><span class="s">{s}</span></div>{act}</div><div style="height:7px;border-radius:7px;background:#DDD4E6;margin-top:14px"><div style="width:{pc}%;height:7px;border-radius:7px;background:#F0492E"></div></div></div>'
su=[('١','الفاتحة','مكية، ٧ آيات'),('٢','البقرة','مدنية، ٢٨٦ آية'),('٣','آل عمران','مدنية، ٢٠٠ آية'),('٤','النساء','مدنية، ١٧٦ آية')]
page('quran-read',1,H+tabs(0)+cont(I('mushaf',44),'أكمل سورة البقرة','الآية ١٤٢ من ٢٨٦',50,CH)+'<h2>السور</h2>'+li([(66,f'<span style="width:26px;text-align:center;font-size:17px;font-weight:600">{n}</span><div style="flex:1"><b style="font-size:16px;display:block;line-height:1.45">{t}</b><span class="s">{s}</span></div>{CH}') for n,t,s in su]))
play=lambda p,z=40:f'<svg width="{z}" height="{z}" viewBox="0 0 40 40"><circle cx="20" cy="20" r="20" fill="#26132F"/>'+('<path d="M15 13v14M25 13v14" stroke="#fff" stroke-width="4" stroke-linecap="round"/>' if p else '<path d="M16 12.500v15l12-7.500z" fill="#fff" stroke="#fff" stroke-width="1.500" stroke-linejoin="round"/>')+'</svg>'
page('quran-listen',1,H+tabs(1)+cont('','سورة البقرة','مشاري العفاسي',36,play(1,46))+'<h2>القرّاء</h2>'+li([(66,f'<div style="flex:1"><b style="font-size:16px;display:block;line-height:1.45">{t}</b>{"<span class=s>القارئ الآن</span>" if not i else ""}</div>{play(0) if i else '<svg width="40" height="26"><circle cx="20" cy="13" r="8.500" fill="none" stroke="#F0492E" stroke-width="7"/></svg>'}') for i,t in enumerate(('مشاري العفاسي','عبد الباسط عبد الصمد','ماهر المعيقلي'))]))
# ---- library
L=[('hadith','الأحاديث','مع المصدر ودرجة الصحة'),('qisas','قصص الأنبياء','من آدم إلى محمد ﷺ'),('sira','السيرة النبوية','مرتّبة حسب الأحداث'),('sunan','السنن اليومية','سنّة صغيرة تبدأ بها')]
page('library',3,f'<header><h1>المكتبة</h1>{SEARCH}</header><div style="margin-top:14px;display:grid;gap:12px">'+''.join(f'<div class="c" style="height:128px;padding:0 20px;display:flex;align-items:center;gap:20px">{I(k,62)}<div style="flex:1"><b style="font-size:18px;display:block">{t}</b><span class="s">{s}</span></div>{CH}</div>' for k,t,s in L)+'</div>')
