"""Writes every vector + PNG brand asset from geometry.py. python build_assets.py <fonts_dir>"""
import os,sys,json
from geometry import *
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets')
INK,RED,DAWN,MILK='#26132F','#F0492E','#DDD4E6','#FBF8FC'
for p in ('logo','app-icon','icons','directions'): os.makedirs(f'{OUT}/{p}',exist_ok=True)
P=lambda g,f,ox=0,oy=0,s=1:f'<path fill="{f}" fill-rule="evenodd" d="{d(g,ox,oy,s)}"/>'
def save(path,w,h,body,bg=None):
    r=f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    open(f'{OUT}/{path}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{r}{body}</svg>')
def mark(ox,oy,s,a=INK,b=RED): return P(lam(),a,ox,oy,s)+P(sukun(),b,ox,oy,s)
W=word()
def wm(ox,oy,s,a=INK,b=RED): return ''.join(P(g,a,ox,oy,s) for g in W['ink'])+''.join(P(g,b,ox,oy,s) for g in W['rings'][:1])  # one ring only: the final sukun
f=instantiateVariableFont(TTFont(sys.argv[1]),{'wght':500}); gs=f.getGlyphSet(); cm=f.getBestCmap(); upm=f['head'].unitsPerEm
def latin(x,y,size,fill,track=.32):
    o='';k=size/upm
    for ch in 'ILZAM':
        g=gs[cm[ord(ch)]]; pen=SVGPathPen(gs,lambda v:f'{v:.2f}'); g.draw(TransformPen(pen,(k,0,0,-k,x,y))); o+=pen.getCommands(); x+=g.width*k+size*track
    return f'<path fill="{fill}" d="{o}"/>', x-size*track
for n,a,b in (('color',INK,RED),('on-dark',MILK,RED),('mono-ink',INK,INK),('mono-white','#ffffff','#ffffff')):
    save(f'logo/mark-{n}',132,176,mark(66,110,1,a,b))
    save(f'logo/wordmark-{n}',236,152,wm(32,108,1,a,b))
    la,end=latin(0,0,24,a)
    L=latin((236-end)/2,182,24,a)[0]
    save(f'logo/lockup-vertical-{n}',236,192,wm(32,108,1,a,b)+L)
    save(f'logo/lockup-horizontal-{n}',390,176,wm(32,122,.94,a,b)+mark(318,110,1,a,b))
# app icon: store 512, adaptive layers 108dp (mark inside the 66dp safe circle)
save('app-icon/play-store-512',512,512,mark(256,308,2.4),DAWN)
save('app-icon/adaptive-foreground',432,432,mark(216,248,1.45)); save('app-icon/adaptive-background',432,432,'',DAWN)
save('app-icon/adaptive-monochrome',432,432,mark(216,248,1.45,'#000','#000'))
vd=''.join(f'    <path android:fillColor="{c}" android:fillType="evenOdd" android:pathData="{d(g,216,248,1.45)}"/>\n' for g,c in ((lam(),INK),(sukun(),RED)))
open(f'{OUT}/app-icon/ic_launcher_foreground.xml','w').write(f'<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="432" android:viewportHeight="432">\n{vd}</vector>\n')
for k in ('qiyam','sujud','women','mushaf','dua','tasbih','masjid','hilal','hadith','qisas','sira','sunan','library'):
    g,h=icons()[k]
    for n,a,b in (('',INK,RED),('-on-dark',MILK,RED)): save(f'icons/{k}{n}',100,100,P(g,a,0,100)+P(h,b,0,100))
# flat marks of the other four directions
p,b=urwa(); s=''.join(P(g,'#F1E7D2',60,70) for g in p)
save('directions/2-urwa',120,140,''.join(P(box(-13,-62,13,66),'#FFFFFF',60,72) for _ in [0])+''.join(f'<path d="{d(g,60,72)}" fill="#1F47C7" stroke="#14307F" stroke-width="0"/>' for g in b),None)
save('directions/3-seven',120,160,''.join(P(g,'#B9F2CF',60,84) for g in seven()))
a,sh=shadow(); save('directions/4-zill',120,140,P(sh,'#1F3FD0',62,66)+P(a,'#FFB400',62,66))
x=0;o=''
for k,x in (('julus',34),('sujud',136),('ruku',244),('qiyam',304)): g,h=saff()[k]; o+=P(g,'#0B4A5C',x,104)+P(h,'#FFC93C',x,104)
save('directions/5-saff',330,112,o)
json.dump(dict(ink=INK,cinnabar=RED,ghalas=DAWN,milk=MILK),open(f'{OUT}/colors.json','w'),indent=1)
