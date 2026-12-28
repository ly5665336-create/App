"""Rebuilds every SVG/PNG and the comparison page:  python3 build.py  (needs skia-pathops, node + playwright)"""
import json, os, subprocess, tempfile
from marks import *
import page
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); jobs=[]
def svg(l,colors,size=None,bg=None,pad=0,fit=1):
    x0,y0,x1,y1=bounds(l)
    if size: s=size*fit/max(x1-x0,y1-y0); l=place(l,size/2-(x0+x1)/2*s,size/2-(y0+y1)/2*s,s); W=H=size
    else: l=place(l,pad-x0,pad-y0); W,H=round(x1-x0+2*pad,2),round(y1-y0+2*pad,2)
    r=f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="ضُلّنا DULLNA"><title>ضُلّنا | DULLNA</title>{r}'+"".join(f'<path fill="{colors[k]}" d="{d(p)}"/>' for k,p in l.items())+'</svg>',W,H
def save(path,s,width):
    f=f"{ROOT}/{path}"; os.makedirs(os.path.dirname(f),exist_ok=True); open(f+".svg","w").write(s[0])
    jobs.append([f+".svg",f+".png",width,round(width*s[2]/s[1])])
INLINE={}
def ink(l,n):
    """One ink. In the tree the people are cut out of the crown; elsewhere they are solid."""
    P=[l[k] for k in ("p1","p2","p3") if k in l]; rest=union(*[v for k,v in l.items() if k[0]!="p"])
    if n[0]=="2" and P: return {"main":minus(rest,union(*P))}
    return {"main":union(rest,*P)}
for n,I,W,m,a,bg,cl,cd,t1,t2 in CONCEPTS:
    L=lockup(I,W); G=stacked(I,W)
    one=lambda c,l: {"main":c}
    for kind,l,px in (("logo",G,2000),("wordmark",W,2000),("lockup",L,2800),("symbol",I,1500)):
        x0,_,x1,_=bounds(l)
        for v,c,b in (("on-light",cl,bg),("on-dark",cd,m),("color-transparent",cl,None),("reversed-transparent",cd,None),("mono-black",one("#000",l),None),("mono-white",one("#fff",l),None)):
            l2=ink(l,n) if v.startswith("mono") else l
            save(f"{n}/{kind}/{kind}-{v}",svg(l2,c,bg=b,pad=(x1-x0)*.2 if b else 0),px)
    A=I; fit=.72
    tiles=[svg(A,c,1024,b,fit=fit) for b,c in (t1,t2)]
    save(f"{n}/app-icon/app-icon",tiles[0],1024); save(f"{n}/app-icon/app-icon-alternate",tiles[1],1024)
    os.makedirs(f"{ROOT}/{n}/app-icon/sizes",exist_ok=True)
    for z in (180,120,60,29): jobs.append([f"{ROOT}/{n}/app-icon/app-icon.svg",f"{ROOT}/{n}/app-icon/sizes/app-icon-{z}.png",z,z])
    INLINE[n]=dict(word=svg(G,cl)[0],wordd=svg(G,cd)[0],lock=svg(L,cl)[0],icon=tiles[0][0],icon2=tiles[1][0],mb=svg(ink(G,n),one("#000",W))[0],mw=svg(ink(G,n),one("#fff",W))[0])
open(f"{ROOT}/index.html","w").write(page.render(INLINE,CONCEPTS))
with tempfile.NamedTemporaryFile("w",suffix=".json") as f:
    json.dump(jobs,f); f.flush(); subprocess.run(["node",os.path.join(ROOT,"source/export.js"),f.name],check=True,timeout=100)
print(len(jobs),"PNG files")
