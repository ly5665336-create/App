"""Rebuilds every SVG/PNG and the comparison page:  python3 build.py  (needs skia-pathops, node + playwright)"""
import json, os, subprocess
from marks import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); jobs=[]
def svg(l,colors,size=None,bg=None,pad=0,fit=None,label="DULLNA"):
    x0,y0,x1,y1=bounds(l)
    if size:  # square tile; fit = share of the tile taken by the longer side
        s=size*fit/max(x1-x0,y1-y0); l=place(l,size/2-(x0+x1)/2*s,size/2-(y0+y1)/2*s,s); W=H=size
    else: l=place(l,pad-x0,pad-y0); W,H=round(x1-x0+2*pad,2),round(y1-y0+2*pad,2)
    r=f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="ضُلّنا DULLNA"><title>ضُلّنا | DULLNA</title>{r}<path fill="{colors[0]}" d="{d(l["main"])}"/><path fill="{colors[1]}" d="{d(l["accent"])}"/></svg>', W, H
def save(path,s,width):
    f=f"{ROOT}/{path}"; os.makedirs(os.path.dirname(f),exist_ok=True); open(f+".svg","w").write(s[0])
    jobs.append([f+".svg",f+".png",width,round(width*s[2]/s[1])])
INLINE={}
for n,ic,wd,lt,m,a,bg in CONCEPTS:
    W=wordmark(wd,lt); L=lockup(ic,wd,lt); I=ic()
    for kind,l,px in (("wordmark",W,2000),("lockup",L,2800),("symbol",I,1500)):
        for v,c,b in (("on-light",(m,a),bg),("on-dark",(bg,a),m),("color-transparent",(m,a),None),("reversed-transparent",(bg,a),None),("mono-black",("#000","#000"),None),("mono-white",("#fff","#fff"),None)):
            x0,_,x1,_=bounds(l); save(f"{n}/{kind}/{kind}-{v}",svg(l,c,bg=b,pad=(x1-x0)*.16 if b else 0),px)
    f=.62 if n[0]!="1" else .68
    save(f"{n}/app-icon/app-icon-dark",svg(I,(bg,a),1024,m,fit=f),1024)
    save(f"{n}/app-icon/app-icon-light",svg(I,(m,a),1024,bg,fit=f),1024)
    for z in (180,120,60,29): jobs.append([f"{ROOT}/{n}/app-icon/app-icon-dark.svg",f"{ROOT}/{n}/app-icon/sizes/app-icon-{z}.png",z,z])
    os.makedirs(f"{ROOT}/{n}/app-icon/sizes",exist_ok=True)
    INLINE[n]=dict(word=svg(W,("var(--m)","var(--a)"))[0],lock=svg(L,("var(--m)","var(--a)"))[0],icon=svg(I,(bg,a),1024,m,fit=f)[0],iconl=svg(I,(m,a),1024,bg,fit=f)[0],mono=svg(W,("currentColor","currentColor"))[0])
import page
open(f"{ROOT}/index.html","w").write(page.render(INLINE,CONCEPTS))
json.dump(jobs,open("/tmp/dullna-jobs.json","w"))
subprocess.run(["node",os.path.join(ROOT,"source/export.js"),"/tmp/dullna-jobs.json"],check=True,timeout=100)
print(len(jobs),"PNG files")
