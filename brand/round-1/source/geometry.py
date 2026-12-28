"""Small vector kit: rounded polylines -> stroked -> clean outlined paths (y grows downward)."""
import math
from pathops import Path, LineCap, LineJoin, op, PathOp, PathVerb

CAPS = {"butt": LineCap.BUTT_CAP, "round": LineCap.ROUND_CAP}
K = 0.5522847498

def line(pts, w, r=0, cap="butt", closed=False):
    """Stroke a polyline. Points are (x, y) or (x, y, radius)."""
    p = Path(); n = len(pts)
    P = [(q[0], q[1], q[2] if len(q) > 2 else r) for q in pts]
    def corner(i):
        (ax, ay, _), (bx, by, rad), (cx, cy, _) = P[i-1], P[i], P[(i+1) % n]
        la, lc = math.hypot(ax-bx, ay-by), math.hypot(cx-bx, cy-by)
        ua, uc = ((ax-bx)/la, (ay-by)/la), ((cx-bx)/lc, (cy-by)/lc)
        th = math.acos(max(-1, min(1, ua[0]*uc[0]+ua[1]*uc[1])))
        d = rad/math.tan(th/2); h = 4/3*math.tan((math.pi-th)/4)*rad
        s = (bx+ua[0]*d, by+ua[1]*d); e = (bx+uc[0]*d, by+uc[1]*d)
        return s, (s[0]-ua[0]*h, s[1]-ua[1]*h), (e[0]-uc[0]*h, e[1]-uc[1]*h), e, rad
    for i in range(n):
        if (i in (0, n-1)) and not closed:
            (p.moveTo if i == 0 else p.lineTo)(*P[i][:2]); continue
        s, c1, c2, e, rad = corner(i)
        (p.moveTo if i == 0 else p.lineTo)(*s)
        if rad: p.cubicTo(*c1, *c2, *e)
    if closed: p.close()
    p.stroke(w, CAPS[cap], LineJoin.MITER_JOIN, 8)
    return p

def fill(pts, r=0):
    """Filled polygon with rounded corners."""
    n = len(pts); p = Path(); P = [(q[0], q[1], q[2] if len(q) > 2 else r) for q in pts]
    for i in range(n):
        (ax, ay, _), (bx, by, rad), (cx, cy, _) = P[i-1], P[i], P[(i+1) % n]
        la, lc = math.hypot(ax-bx, ay-by), math.hypot(cx-bx, cy-by)
        ua, uc = ((ax-bx)/la, (ay-by)/la), ((cx-bx)/lc, (cy-by)/lc)
        th = math.acos(max(-1, min(1, ua[0]*uc[0]+ua[1]*uc[1])))
        d = rad/math.tan(th/2); h = 4/3*math.tan((math.pi-th)/4)*rad
        s = (bx+ua[0]*d, by+ua[1]*d); e = (bx+uc[0]*d, by+uc[1]*d)
        (p.moveTo if i == 0 else p.lineTo)(*s)
        if rad: p.cubicTo(s[0]-ua[0]*h, s[1]-ua[1]*h, e[0]-uc[0]*h, e[1]-uc[1]*h, *e)
    p.close(); return p

def dot(cx, cy, r):
    p = Path(); k = K*r
    p.moveTo(cx+r, cy)
    p.cubicTo(cx+r, cy+k, cx+k, cy+r, cx, cy+r); p.cubicTo(cx-k, cy+r, cx-r, cy+k, cx-r, cy)
    p.cubicTo(cx-r, cy-k, cx-k, cy-r, cx, cy-r); p.cubicTo(cx+k, cy-r, cx+r, cy-k, cx+r, cy)
    p.close(); return p

def union(*ps):
    out = Path()
    for p in ps: out = op(out, p, PathOp.UNION)
    return out
def minus(a, b): return op(a, b, PathOp.DIFFERENCE)
def move(p, dx=0, dy=0, s=1): return p.transform(s, 0, 0, s, dx, dy)

def d(p, nd=2):
    f = lambda v: f"{v:.{nd}f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < .005 else f"{v:.{nd}f}".rstrip("0").rstrip(".")
    q = Path(p); q.convertConicsToQuads(.05); out = []
    for v, pts in q:
        a = " ".join(f(c) for pt in pts for c in pt)
        out.append({PathVerb.MOVE: "M", PathVerb.LINE: "L", PathVerb.QUAD: "Q", PathVerb.CUBIC: "C", PathVerb.CLOSE: "Z"}[v]+a)
    return "".join(out)
