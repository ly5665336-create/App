"""Round 3: shade with people in it. Every mark is a dict of colour-key -> outlined path."""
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

# ---- lettering
def line_word():
    w=25
    p=curve([(352,-52),(372,-20,392,-104,452,-104),(508,-104,520,-12,440,-12),(400,-12),
        (330,-12,262,-20,250,-130),(243,-200,262,-246,284,-240),(312,-232,268,-60,236,-30),(222,-12,196,-12,184,-12),
        (150,-12,146,-40,140,-84),(134,-40,126,-12,92,-12),(40,-12,14,-60,14,-130),(14,-170,18,-206,28,-238)],w)
    return {"main":union(p,damma(455,-204,26,11),shadda(296,-276,20,11)),"accent":union(dot(455,-152,17),dot(140,-134,17))}
def round_word(w):   # geometric, round-ended
    b=-w/2; t=-236+w/2
    p=union(line([(470,b,46),(470,-118,46),(350,-118,46),(350,b,0)],w,closed=True),
        curve([(420,b),(60,b),(34,b,w/2,b-24,w/2,b-52),(w/2,t)],w),curve([(350,b),(350,-142)],w),
        curve([(242,b),(242,t)],w),curve([(130,b),(130,-96)],w),
        damma(412,-226-w*.35,27,w*.32),shadda(242,-262-w*.1,22,w*.32))
    return {"main":p,"accent":union(dot(412,-148-w*.45,w*.56),dot(130,-126-w*.5,w*.56))}

# ---- people and shade
def person(cx,base,w,h,r):
    """Head and shoulders: returns one path."""
    top=base-h
    return union(fill([(cx-w/2,base),(cx-w/2,top,w/2-.05),(cx+w/2,top,w/2-.05),(cx+w/2,base)]),dot(cx,top-r-9,r))

def rakuba():
    """Flat straw roof with a cut-straw fringe, resting on two forked posts."""
    roof=[fill([(0,0,16),(340,0,16),(340,50,8),(0,50,8)])]
    for i in range(9):                                   # straw ends: crisp, evenly spaced, two lengths
        x=84.5+i*19.5; roof.append(fill([(x,40),(x+15,40),(x+15,82 if i%2 else 70,2),(x,82 if i%2 else 70,2)]))
    def post(x): return union(curve([(x,170),(x,297)],24),curve([(x-26,40),(x-26,84),(x-26,130,x,122,x,172)],19),curve([(x+26,40),(x+26,84),(x+26,130,x,122,x,172)],19))
    return {"main":union(*roof,post(44),post(296)),"p1":person(236,309,58,74,25),"p2":person(170,309,60,100,28),"p3":person(104,309,58,58,25)}

def trunk(cx,top,base,w,foot):
    p=Path(); h=base-top
    p.moveTo(cx-w*.62,top); p.lineTo(cx+w*.62,top); p.cubicTo(cx+w*.42,top+h*.3,cx+w*.38,top+h*.7,cx+foot/2,base)
    p.lineTo(cx-foot/2,base); p.cubicTo(cx-w*.38,top+h*.7,cx-w*.42,top+h*.3,cx-w*.62,top); p.close(); return p

def tree():
    """Acacia: wide, flat, layered crown. The people are inside it."""
    crown=union(fill([(72,0),(282,0),(282,104),(72,104)],51.9),fill([(0,64),(340,64),(340,172),(0,172)],53.9),fill([(28,120),(318,120),(318,226),(28,226)],52.9))
    return {"main":union(crown,trunk(171,215,330,58,96)),"p1":person(171,204,74,88,30),"p2":person(255,204,62,62,25),"p3":person(87,204,62,62,25)}

def gathering():
    """Everyone sitting around the trunk, under one crown."""
    crown=union(fill([(0,40),(340,40),(340,146),(0,146)],52.9),fill([(48,0),(262,0),(262,100),(48,100)],49.9),fill([(150,14),(312,14),(312,110),(150,110)],47.9))
    return {"main":union(crown,trunk(170,130,310,46,60)),"p1":person(236,310,68,76,28),"p2":person(104,310,68,76,28),"p3":union(person(307,310,58,48,23),person(33,310,58,48,23))}

def stacked(icon,word):   # main logo: shade above, name below
    a0,b0,a1,b1=bounds(word); x0,y0,x1,y1=bounds(icon); s=(a1-a0)*.74/(x1-x0)
    i=place(icon,(a0+a1)/2-(x0+x1)/2*s,b0-46-y1*s,s)
    return {k:union(*[l[k] for l in (i,word) if k in l]) for k in {**i,**word}}

L1=dict(main="#0E3B4F",accent="#E4572E",p1="#E4572E",p2="#F2A33A",p3="#1F9A8A"); D1=dict(main="#FFF4E3",accent="#F2A33A",p1="#F2653C",p2="#F9B24A",p3="#3FC4B1")
L2=dict(main="#1E5A3C",accent="#E8912D",p1="#FFC857",p2="#FFF6E0",p3="#FFF6E0"); D2=dict(main="#8FD19E",accent="#FFC857",p1="#12351F",p2="#12351F",p3="#12351F")
L3=dict(main="#7A1F3D",accent="#E9682B",p1="#E9682B",p2="#E3A02C",p3="#C2476B"); D3=dict(main="#FFEFE3",accent="#FFB03B",p1="#FF8248",p2="#FFB03B",p3="#F2A0B4")
CONCEPTS=[("1-rakuba",rakuba(),wordmark(round_word(30),11,48),"#0E3B4F","#F2A33A","#FFF6E9",L1,D1,("#0E3B4F",D1),("#FFF6E9",L1)),
 ("2-tree",tree(),wordmark(line_word(),9,46),"#12351F","#FFC857","#F6F3E4",L2,D2,("#FFC857",dict(L2,p1="#FFC857",p2="#FFC857",p3="#FFC857")),("#12351F",D2)),
 ("3-gathering",gathering(),wordmark(round_word(38),14,48),"#7A1F3D","#FFB03B","#FFF3EA",L3,D3,("#7A1F3D",D3),("#FFF3EA",L3))]
