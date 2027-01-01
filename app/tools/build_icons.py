"""python build_icons.py : brand glyphs -> icons.js (ink path, ring path)"""
import sys,os,json
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../brand/source')
from geometry import *
o={k:[d(g,0,100,1,1),d(h,0,100,1,1)] for k,(g,h) in icons().items() if k in('mushaf','dua','tasbih','hilal','masjid','library','hadith','qisas','sira','sunan','julus','qiyam','sabah','masa')}
o['mark']=[d(lam(),66,110,1,1),d(sukun(),66,110,1,1)]
open(H+'/../icons.js','w').write('// generated from brand/source/geometry.py\nconst ICONS='+json.dumps(o)+';\n')
