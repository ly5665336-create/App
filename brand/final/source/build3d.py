"""Writes 3d/index.html: the logo as real geometry. Render PNG/GLB with render3d.js."""
import os
from marks import *
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
open(f"{ROOT}/3d/index.html","w").write(open(os.path.join(ROOT,"source/scene3d.html")).read().replace("__SYMBOL__",d(SYMBOL)).replace("__ARABIC__",d(move(arabic(1),50.5,1350+128))).replace("__LATIN__",d(move(LATIN,50.5,1350+128))))
