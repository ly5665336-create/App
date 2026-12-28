"""Builds ../index.html from app.html with the approved logo paths, then exports every screen as PNG."""
import os,sys,subprocess
H=os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(H,"../../brand/final/source"))
from marks import *
s=open(H+"/app.html").read().replace("__SYMBOL__",d(SYMBOL,1)).replace("__WORD__",d(arabic(1),1))
open(H+"/../index.html","w").write(s)
subprocess.run(["node",H+"/export.js"],check=True,timeout=80)
