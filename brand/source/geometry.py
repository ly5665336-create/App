"""ILZAM master geometry. All marks are constructed, not typeset. y is up."""
import math
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity as A

def arc(cx,cy,r,a0,a1,n=64):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def stroke(pts,w,cap='flat',join='round'):
    return LineString(pts).buffer(w/2,quad_segs=48,cap_style=cap,join_style=join)
def ring(cx,cy,ro,ri): return Point(cx,cy).buffer(ro,quad_segs=64).difference(Point(cx,cy).buffer(ri,quad_segs=64))
def ellipse(cx,cy,rx,ry,rot=0): return A.translate(A.rotate(A.scale(Point(0,0).buffer(1,quad_segs=64),rx,ry),rot),cx,cy)

# ---- 1. SUKUN: the letter lam embracing its own sukun -----------------
def lam(H=98,R=54,t=23.5,end=14,rise=30,slope=.3,drop=5):
    """Stem on the right; the bowl swells below and thins as it rises on the left,
    the way a reed pen draws a real lam. Both terminals share one nib angle."""
    ri=(2*R-t-end)/2; cx=(-(R-end)+(R-t))/2      # inner circle sits off-centre -> modulation
    outer=[(R,H-t*slope),(R,0)]+arc(0,0,R,0,-180)+[(-R,rise)]
    inner=[(-R+end,rise-end*slope)]+arc(cx,0,ri,180,360)+[(R-t,H)]
    return Polygon(outer+inner)
def sukun(cx=-4.8,cy=4,ro=23,ri=10): return ring(cx,cy,ro,ri)

# ---- wordmark: alif, lam+zay, mim and the two rings ------------------
def word(t=17,H=100):
    cut=6
    def stem(x,y0,h): return Polygon([(x-t/2,y0),(x+t/2,y0),(x+t/2,h-cut),(x-t/2,h)])
    alif=stem(188,0,H)
    R=26
    lz=[stem(150,28,H)]
    # lam foot flows along the baseline into zay, which drops below it
    path=[(150,30)]+arc(150-21.5,30,21.5,0,-90)+[(86,8.5)]
    lz.append(stroke(path,t))
    z=[(82,37)]+[(82,8)]+arc(82-34,8,34,0,-82)
    lz.append(stroke(z,t))
    lz=unary_union(lz)
    dot=Point(82,57).buffer(9.6,quad_segs=48)
    mx,my,mr=6,22,21.9
    mim=unary_union([ring(mx,my,mr+t/2,mr-t/2), stroke([(mx-mr,my),(mx-mr,-36)],t)])
    s2=ring(mx,84,13.6,6.2); s1=ring(115,84,13.6,6.2)
    return dict(ink=[alif,lz,dot,mim],rings=[s2,s1])

# ---- 2. URWA: a cord wound five times round a post -------------------
def urwa():
    post=[box(-13,-62,13,66)]
    bands=[]
    for i in range(5):
        y=36-i*18
        bands.append(stroke([(-22,y-7),(22,y+7)],12.5,'round'))
    tail=stroke([(-22,-43)]+[(-30,-47)]+arc(-30,-54,7,90,90)+[(-46,-52)],12.5,'round')
    return post,bands
# ---- 3. SEVEN: the seven bones of sujud, seen from above -------------
def seven():
    return [ellipse(0,58,15,17.5), ellipse(-36,46,10,16.5,14), ellipse(36,46,10,16.5,-14),
            ellipse(-17,-10,13.5,17), ellipse(17,-10,13.5,17),
            ellipse(-15,-60,8,11,-6), ellipse(15,-60,8,11,6)]
# ---- 4. SHADOW: alif as gnomon ---------------------------------------
def shadow(dx=-62,dy=-34,w=19,H=74):
    x0,y0=30,-30
    alif=box(x0-w/2,y0,x0+w/2,y0+H)
    sh=Polygon([(x0-w/2,y0),(x0+w/2,y0),(x0+w/2+dx,y0+dy),(x0-w/2+dx,y0+dy)])
    return alif,sh
# ---- 5. SAFF: the postures of salah. One body, one ring for the head ----
def hull(*cs): return unary_union([Point(x,y).buffer(r,quad_segs=32) for x,y,r in cs]).convex_hull
def saff(ro=13,ri=5.4):
    H=lambda x,y: ring(x,y,ro,ri); arm=lambda *p: stroke(p,8.5,'round'); gap=lambda *p: stroke(p,14,'round')
    u=unary_union
    q=u([hull((0,59,10.5),(-9,4,4),(11,4,4)),hull((-9,4,4),(-16,3.4,3.4))]).difference(gap((6,51),(-13,42))); q=u([q,arm((6,51),(-15,42))])
    r=u([hull((6,54,13),(-8,4,4),(15,4,4)),hull((6,56,11),(-34,50,11))]).difference(gap((-32,46),(-9,24))); r=u([r,arm((-32,46),(-11,25))])
    s_=u([hull((7,38,11),(-5,9,8.5)),hull((-5,7.5,7.5),(34,6,6)),hull((7,38,11),(-33,22,8)),arm((-34,20),(-31,4.4),(-42,4.3))])
    j=u([hull((26,7,7),(-25,7.5,7.5)),hull((15,15,11),(-22,11,8)),hull((14,17,12),(3,56,9.5))]).difference(gap((3,54),(-18,31))); j=u([j,arm((3,54),(-20,30))])
    return dict(qiyam=(q,H(-1,86)),ruku=(r,H(-60,46)),sujud=(s_,H(-57,13.4)),julus=(j,H(0,83)))

# ---- ICON SET: every glyph is ink strokes + exactly one ring, 100-unit box
def icons(w=9.5):
    R=lambda x,y,ro=12,ri=5: ring(x,y,ro,ri); st=lambda *p: stroke(list(p),w,'round'); u=unary_union
    f=saff(); o={}
    def place(k,dx,dy,s=.86): 
        g,h=f[k]; return tuple(A.translate(A.scale(x,s,s,origin=(0,0)),dx,dy) for x in (g,h))
    o['qiyam']=place('qiyam',52,6); o['ruku']=place('ruku',74,12); o['sujud']=place('sujud',58,20,.8); o['julus']=place('julus',50,8)
    cloak=u([hull((50,70,21),(84,27,4),(26,27,4)),hull((30,40,6),(50,70,21))])
    cloak=u([cloak,hull((22,15,6.5),(82,15,6.5)) ]).difference(stroke([(0,23.5),(100,23.5)],0.01))
    o['women']=(cloak.difference(Point(44,69).buffer(17,quad_segs=40)),R(44,69,12.5,5.2))
    pg=lambda k: Polygon([(50+k*3,40),(50+k*41,52),(50+k*41,72),(50+k*3,60)]).buffer(2.5,quad_segs=12)
    o['mushaf']=(u([pg(-1),pg(1),st((26,9),(66,32)),st((74,9),(34,32))]),R(50,84,11.5,4.8))
    o['dua']=(u([stroke([(14,64),(14,44)]+arc(50,44,36,180,360)+[(86,64)],w,'round'),stroke([(33,56),(33,44)]+arc(50,44,17,180,360)+[(67,56)],w,'round')]),R(50,78))
    o['tasbih']=(u([Point(50+34*math.cos(math.radians(a)),58+31*math.sin(math.radians(a))).buffer(6.6) for a in range(-52,233,23)]+[st((50,10),(50,-0))]),R(50,24,10.5,4.4))
    o['masjid']=(u([st((12,10),(88,10)),stroke([(24,10),(24,34)]+arc(45,34,21,180,0)+[(66,10)],w,'round'),st((84,10),(84,74))]),R(45,75,11,4.6))
    o['kaaba']=(u([stroke([(50,88),(88,70),(88,28),(50,10),(12,28),(12,70),(50,88)],w,'round'),st((12,54),(50,36),(88,54))]).difference(Point(50,13).buffer(18)),R(50,13,12,5))
    big=Point(46,48).buffer(39,quad_segs=64).difference(Point(59,57).buffer(31,quad_segs=64))
    o['hilal']=(big,R(66,62,12,5))
    o['sajjadah']=(u([stroke([(20,8),(80,8),(80,92),(20,92),(20,8)],w,'round'),stroke([(36,22),(36,52),(50,66),(64,52),(64,22)],w*.8,'round')]),R(50,42,9.5,4))
    o['sadaqah']=(u([stroke([(10,36),(28,44)]+[(28+30*i/10,44-6*math.sin(i/10*math.pi/2)) for i in range(11)],w,'round'),stroke([(10,14),(30,10),(58,14),(90,40)],w,'round')]),R(56,70,14,6))
    o['hadith']=(u([stroke([(46,26),(20,26),(12,34),(12,80),(20,88),(80,88),(88,80),(88,34),(80,26),(66,26),(46,8),(46,26)],w,'round'),st((28,57),(50,57))]),R(68,57,10.5,4.5))
    hull_=Polygon([(4,60),(20,48),(80,48),(96,60),(82,24),(18,24)]).buffer(-2).buffer(4,quad_segs=12)
    wave=stroke([(6+i*2.2,9+4*math.sin(i/40*6*math.pi)) for i in range(41)],7.5,'round')
    o['qisas']=(u([hull_,wave,Polygon([(33,55),(67,55),(67,66),(50,76),(33,66)]).buffer(1.5)]),R(50,91,9,3.8))
    o['sira']=(u([stroke([(22,12),(62,12)]+arc(62,28,16,-90,90)+[(38,44)]+arc(38,58,14,270,90)+[(54,72)],w,'round'),Point(22,12).buffer(10.5)]),R(74,74,15,6.5))
    o['sunan']=(u([st((18,18),(60,60)),stroke([(18,18),(54,54)],15,'round')]+[stroke([(58,58),p],4.6,'round') for p in ((66,86),(75,82),(82,75),(86,66))]),R(76,26,12,5))
    rays=[stroke([(50+27*math.cos(math.radians(a)),46+27*math.sin(math.radians(a))),(50+39*math.cos(math.radians(a)),46+39*math.sin(math.radians(a)))],8,'round') for a in (12,51,90,129,168)]
    o['sabah']=(u([st((10,18),(90,18))]+rays),R(50,46,15,6.4))
    o['masa']=(u([st((8,40),(20,40)),st((80,40),(92,40)),st((24,20),(76,20)),st((40,2),(60,2))]),R(50,52,22,9.5))
    o['library']=(u([stroke([(12,12),(12,86),(32,86),(32,12),(12,12)],w,'round'),stroke([(32,12),(32,74),(52,74),(52,12)],w,'round'),stroke([(52,12),(88,12)],w,'round'),A.rotate(stroke([(61,16),(61,80),(79,80),(79,16),(61,16)],w,'round'),14,origin=(70,16))]),R(77,40,1,.4))
    o['library']=(o['library'][0].difference(Point(22,66).buffer(12.5)),R(22,66,9.5,4))
    o['sajjadah']=tuple(A.scale(x,.86,.86,origin=(50,50)) for x in o['sajjadah'])
    return o

def d(geom,ox=0,oy=0,s=1,nd=2):
    """shapely -> svg path data, y flipped"""
    gs=getattr(geom,'geoms',[geom]); o=[]
    for g in gs:
        for r in [g.exterior,*g.interiors]:
            c=list(r.coords)[:-1]
            o.append('M'+'L'.join(f'{round(ox+x*s,nd)} {round(oy-y*s,nd)}' for x,y in c)+'Z')
    return ''.join(o)
