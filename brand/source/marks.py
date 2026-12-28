"""The three DULLNA directions. Each returns layers: {'main': path, 'accent': path}."""
from geometry import *

def damma(x, y, s, w):   # small waw: ring + tail
    return union(line([(x+s*.5,y),(x+s*.5,y-s),(x-s*.5,y-s),(x-s*.5,y)],w,s*.499,closed=True),
                 line([(x+s*.5,y-s*.5),(x+s*.5,y+s*.62,s*.8),(x-s*.6,y+s*.62)],w))
def shadda(x, y, s, w, cap="butt"):
    r=s*.32
    return union(line([(x+s,y-s*.75),(x+s,y),(x,y),(x,y-s*.65)],w,r,cap), line([(x,y-s*.65),(x,y),(x-s,y),(x-s,y-s*.75)],w,r,cap))

def latin(w, h, r, cap="butt", gap=26, style="round"):
    H=h-w; o=w/2; x=0; L=[]; T=-h+o; B=-o
    def adv(p, width):
        nonlocal x; L.append(move(p, x)); x+=width+gap
    e = 0 if cap=="butt" else o
    dw=h*.82; adv(line([(o,T),(dw-o,T,min(r*1.6,H/2)),(dw-o,B,min(r*1.6,H/2)),(o,B)],w,0,closed=True),dw)
    r=min(r,(h*.76-w)/2-.01)
    uw=h*.76; adv(line([(o,-h+e),(o,B,r),(uw-o,B,r),(uw-o,-h+e)],w,0,cap),uw)
    for _ in 'LL':
        lw=h*.54; adv(line([(o,-h+e),(o,B,r*.55),(lw-e,B)],w,0,cap),lw)
    x+=gap*.1
    nw=h*.76; adv(line([(o,-e),(o,T,r),(nw-o,T,r),(nw-o,-e)],w,0,cap),nw)
    aw=h*.8; adv(union(line([(o,-e),(o,T,min(r*1.35,h*.8-w-r*.3-.5,H*.6)),(aw-o,T,0 if style!='round' else r*.3),(aw-o,-e)],w,0,cap), line([(o,-h*.34),(aw-o,-h*.34)],w*.92)),aw)
    return union(*L), x-gap

# 1 — Dad: the solid dome of the letter is the shade, its dot is the sun
def dad_icon():
    w=44
    p=Path(); p.moveTo(-22,22); p.lineTo(24,-14); p.cubicTo(44,-40,44,-118,102,-118)
    p.cubicTo(146,-118,178,-82,178,-38); p.lineTo(178,2); p.cubicTo(178,13,169,22,158,22); p.close()
    bowl=line([(0,-66),(0,112,77.9),(-156,112,78),(-156,16)],w)
    return {"main":union(p,bowl),"accent":dot(101,-172,31)}
def dad_word():
    w=34; b=-17
    p=Path(); p.moveTo(300,0); p.lineTo(300,-34); p.cubicTo(326,-34,332,-104,392,-104)
    p.cubicTo(426,-104,452,-78,452,-44); p.lineTo(452,-14); p.cubicTo(452,-6,446,0,438,0); p.close()
    base=line([(400,b),(17,b,40),(17,-214)],w)
    lam=line([(214,b),(214,-214)],w); tooth=line([(304,b),(304,-70)],w); noon=line([(118,b),(118,-88)],w)
    m=union(p,base,lam,tooth,noon,damma(392,-196,26,11),shadda(214,-238,21,11))
    return {"main":m,"accent":union(dot(392,-146,20),dot(118,-128,20))}

# 2 — Rakuba: final alef bends over the noon's dot (from "na" = us)
def rak_icon():
    return {"main":line([(-90,120),(-90,-110,100),(110,-110,100),(110,14)],62),"accent":dot(15,74,46)}
def rak_word():
    w=26; b=-13
    base=line([(470,b,33),(470,-83,33),(330,-83,33),(330,b,0)],w,closed=True)
    m=union(base,line([(440,b),(13,b)],w),line([(330,b),(330,-118)],w),line([(262,b),(262,-222)],w),
            line([(108,b),(108,-84)],w),line([(13,0),(13,-209,82),(190,-209,82),(190,-116)],w),
            damma(400,-190,24,9),shadda(262,-244,19,9))
    return {"main":m,"accent":union(dot(400,-134,16),dot(108,-126,19))}

# 3 — Lana ("ours"): the last three letters of the name, sliced by one 45-degree light
def lana_icon():
    def cut(x,top): return fill([(x-27,0),(x-27,top+54),(x+27,top),(x+27,0)])
    base=fill([(0,0),(0,-54),(270,-54),(270,0,44)])
    return {"main":union(base,cut(27,-250),cut(135,-122),cut(243,-250)),"accent":dot(135,-184,33)}
def lana_word():
    w=48; b=-24
    def cut(x,top): # stem with 45-degree sliced top
        return fill([(x-24,0),(x-24,top+48),(x+24,top),(x+24,0)])
    loop=line([(490,b,22),(490,-104,40),(348,-104,40),(348,b,0)],w,closed=True)
    m=union(loop,line([(470,b),(24,b)],w),cut(348,-150),cut(256,-236),cut(140,-118),cut(24,-236),
            damma(424,-238,28,13),shadda(256,-262,23,13))
    q=lambda x,y,s:fill([(x-s,y+s*.5),(x+s*.5,y-s),(x+s,y-s*.5),(x-s*.5,y+s)])
    return {"main":m,"accent":union(dot(424,-172,25),dot(140,-168,25))}

# ---- lockup: symbol + Arabic + Latin set to the exact width of the Arabic
def bounds(l):
    b=[p.bounds for p in l.values()]
    return min(q[0] for q in b),min(q[1] for q in b),max(q[2] for q in b),max(q[3] for q in b)
def place(l,dx,dy,s=1): return {k:move(p,dx,dy,s) for k,p in l.items()}
def merge(*ls): return {k:union(*[l[k] for l in ls if k in l]) for k in ("main","accent")}
def wordmark(word,lat):
    l=word(); x0,_,x1,_=bounds(l); w,h,r=lat; W=x1-x0
    _,a=latin(w,h,r,gap=0); _,c=latin(w,h,r,gap=10); g=(W-a)/((c-a)/10)
    t,_=latin(w,h,r,gap=g); t=move(t,x0-t.bounds[0],38+h)
    return merge(l,{"main":t})
def lockup(icon,word,lat):
    t=wordmark(word,lat); i=icon(); tx0,ty0,tx1,ty1=bounds(t); x0,y0,x1,y1=bounds(i)
    s=(ty1-ty0)*.94/(y1-y0)
    # Arabic reads right to left, so the symbol opens the line on the right
    return merge(t,place(i,tx1+78-x0*s,(ty0+ty1)/2-(y0+y1)/2*s,s))
CONCEPTS=[("1-dad",dad_icon,dad_word,(12,50,18),"#5B1230","#F0603A","#FBF1EC"),
          ("2-rakuba",rak_icon,rak_word,(9,50,18),"#1D2B5E","#E8765A","#F1F2F8"),
          ("3-lana",lana_icon,lana_word,(15,52,10),"#0F3D3A","#F0A07F","#EEF4EF")]
