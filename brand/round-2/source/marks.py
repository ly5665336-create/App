"""Round 2. Every mark is a dict of colour-key -> outlined path."""
from geometry import *
def curve(segs,w,cap="round"):
    p=Path(); p.moveTo(*segs[0])
    for s in segs[1:]: (p.lineTo if len(s)==2 else p.cubicTo)(*s)
    p.stroke(w,LineCap.ROUND_CAP if cap=="round" else LineCap.BUTT_CAP,LineJoin.ROUND_JOIN,4); p.convertConicsToQuads(.03); return union(p)
def bounds(l):
    b=[p.bounds for p in l.values()]
    return min(q[0] for q in b),min(q[1] for q in b),max(q[2] for q in b),max(q[3] for q in b)
def place(l,dx,dy,s=1): return {k:move(p,dx,dy,s) for k,p in l.items()}
def shadda(x,y,s,w): return curve([(x+s,y-s*.8),(x+s,y+s*.15,x+s*.04,y+s*.15,x,y-s*.6),(x-s*.04,y+s*.15,x-s,y+s*.15,x-s,y-s*.8)],w)
def damma(x,y,s,w):
    ring=line([(x+s*.5,y),(x+s*.5,y-s),(x-s*.5,y-s),(x-s*.5,y)],w,s*.499,closed=True)
    return union(ring,curve([(x+s*.5,y-s*.5),(x+s*.5,y+s*.3,x+s*.1,y+s*.6,x-s*.6,y+s*.6)],w))
def latin(w,h,gap):
    """Round-ended monoline capitals."""
    o=w/2; T=-h+o; B=-o; H=h-w; x=0; L=[]
    def add(p,W):
        nonlocal x; L.append(move(p,x)); x+=W+gap
    k=H/2*K; dw=h*.78; e=dw-o
    add(curve([(o,T),(e-H/2,T),(e-H/2+k,T,e,T+H/2-k,e,T+H/2),(e,B-H/2+k,e-H/2+k,B,e-H/2,B),(o,B),(o,T)],w),dw)
    uw=h*.74; r=uw/2-o; c=r*K; q=uw/2
    add(curve([(o,T),(o,B-r),(o,B-r+c,q-c,B,q,B),(q+c,B,uw-o,B-r+c,uw-o,B-r),(uw-o,T)],w),uw)
    for _ in "LL": add(curve([(o,T),(o,B),(h*.5-o,B)],w),h*.5)
    add(curve([(o,B),(o,T+r),(o,T+r-c,q-c,T,q,T),(q+c,T,uw-o,T+r-c,uw-o,T+r),(uw-o,B)],w),uw)
    aw=h*.84; add(union(curve([(o,B),(aw/2,T),(aw-o,B)],w),curve([(aw*.27,-h*.3),(aw*.73,-h*.3)],w)),aw)
    return union(*L),x-gap
def wordmark(l,w,h,key="main",drop=36):
    x0,_,x1,y1=bounds(l); _,a=latin(w,h,0); g=(x1-x0-a)/5; t,_=latin(w,h,g)
    l=dict(l); t=move(t,x0-t.bounds[0],y1+drop+h); l[key]=union(l[key],t) if key in l else t; return l
def lockup(icon,word):
    a0,b0,a1,b1=bounds(word); x0,y0,x1,y1=bounds(icon); s=(b1-b0)*.86/(y1-y0)
    i=place(icon,a1+70-x0*s,(b0+b1)/2-(y0+y1)/2*s,s)
    return {k:union(*[l[k] for l in (word,i) if k in l]) for k in {**word,**i}}

# 1 — One line: the whole name in a single unbroken stroke
def line_word():
    w=25
    p=curve([(352,-52),(372,-20,392,-104,452,-104),(508,-104,520,-12,440,-12),(400,-12),
        (330,-12,262,-20,250,-130),(243,-200,262,-246,284,-240),(312,-232,268,-60,236,-30),(222,-12,196,-12,184,-12),
        (150,-12,146,-40,140,-84),(134,-40,126,-12,92,-12),(40,-12,14,-60,14,-130),(14,-170,18,-206,28,-238)],w)
    return {"main":union(p,damma(455,-204,26,11),shadda(296,-276,20,11)),"accent":union(dot(455,-152,17),dot(140,-134,17))}
def line_icon():   # the first letter, Dad, drawn the same way
    p=curve([(28,-26),(52,-40,70,-104,132,-104),(204,-104,212,0,122,0),(34,0),(8,0,-4,-16,-10,-54),
        (0,20,-14,104,-92,104),(-160,104,-172,44,-154,-4)],42)
    return {"main":p,"accent":dot(134,-178,31)}

# 2 — Four voices: every letter is its own building block, joined on one ground
def blk(x0,x1,top,tl=0,tr=0,bl=0,br=0): return fill([(x0,0,bl),(x0,top,tl),(x1,top,tr),(x1,0,br)])
def four_word():
    G=-56
    dad=union(blk(329.5,520,G),fill([(374,0),(374,-128,64),(520,-128,64),(520,0,28)]),blk(329.5,376,-98))
    lam=union(blk(211.5,330,G),blk(270,330,-250,60))
    nun=union(blk(91.5,212,G),blk(152,212,-116,59))
    alf=union(fill([(0,0,56),(0,G-.1),(92,G),(92,0)]),fill([(0,-60),(0,-250,59),(60,-250),(60,-20),(30,-20)]))
    alf=union(alf,fill([(0,0,56),(0,-120),(60,-120),(60,0)]))
    return {"c1":union(dad,dot(447,-168,27),damma(447,-232,28,13)),"c2":union(lam,shadda(300,-278,24,13)),"c3":union(nun,dot(180,-158,27)),"c4":alf}
def four_icon():   # the same four letters, reduced to a 2x2 tray read right to left
    q=128; g=14; r=q+g
    dome=move(union(fill([(0,128),(0,54,63.9),(128,54,63.9),(128,128)]),dot(64,21,21)),r,0)
    lam=union(fill([(74,0,53),(128,0),(128,128),(0,128),(0,74),(74,74)]))
    nun=move(union(fill([(0,54),(128,54),(128,128,63.9),(0,128,63.9)]),dot(64,21,21)),r,r)
    alf=move(fill([(0,0),(128,0,127.9),(128,128),(0,128)]),0,r)
    return {"c1":dome,"c2":lam,"c3":nun,"c4":alf}

# 3 — Edge of shade: one straight edge turns sun into shade across everything
def split(p,x0,y0,x1,y1):
    dx,dy=x1-x0,y1-y0; a=(x0-3*dx,y0-3*dy); b=(x1+3*dx,y1+3*dy)
    low=fill([a,b,(b[0],9000),(a[0],9000)]); return minus(p,low), op(p,low,PathOp.INTERSECTION)
def edge_word():
    w=40; b=-20
    p=union(line([(468,b,42),(468,-122,42),(350,-122,42),(350,b,0)],w,closed=True),line([(420,b),(20,b,60),(20,-240)],w),
      line([(350,b),(350,-160)],w),line([(246,b),(246,-240)],w),line([(134,b),(134,-112)],w),
      dot(414,-202,23),dot(134,-160,23),damma(414,-262,28,12),shadda(246,-266,23,12))
    s,l=split(p,0,-10,350,-144); return {"sun":s,"main":l}
def edge_icon(r=0):
    sq=fill([(0,0),(300,0),(300,300),(0,300)],r) if r else fill([(0,0),(300,0),(300,300),(0,300)])
    c=dot(150,150,84); s,l=split(sq,0,235,300,65); cs,cl=split(c,0,235,300,65)
    return {"sun":union(minus(s,cs),cl),"main":union(minus(l,cl),cs)}

CONCEPTS=[  # name, symbol, wordmark, dark ground, accent, light ground, colours on light, colours on dark, (tile, colours) x2
 ("1-one-line",line_icon(),wordmark(line_word(),9,46),"#2B1A16","#F9BE35","#FFF3D1",dict(main="#2B1A16",accent="#D9480F"),dict(main="#FFF3D1",accent="#F9BE35"),
  ("#F9BE35",dict(main="#2B1A16",accent="#C93A0A")),("#2B1A16",dict(main="#FFF3D1",accent="#F9BE35"))),
 ("2-four-voices",four_icon(),wordmark(four_word(),15,48),"#241640","#FF6F57","#FBF7F2",dict(c1="#4B2E9A",c2="#F2553D",c3="#0E9384",c4="#F5A623",main="#241640"),dict(c1="#A98BF0",c2="#FF6F57",c3="#2FC2AF",c4="#FFC04D",main="#FBF7F2"),
  ("#241640",dict(c1="#A98BF0",c2="#FF6F57",c3="#2FC2AF",c4="#FFC04D")),("#FBF7F2",dict(c1="#4B2E9A",c2="#F2553D",c3="#0E9384",c4="#F5A623"))),
 ("3-edge",edge_icon(66),wordmark(edge_word(),12,48),"#3D1B5C","#FF7F45","#FBF4F8",dict(sun="#FF7F45",main="#3D1B5C"),dict(sun="#FF7F45",main="#EBDDF7"),
  (None,dict(sun="#FF7F45",main="#3D1B5C")),(None,dict(sun="#FF7F45",main="#EBDDF7")))]
