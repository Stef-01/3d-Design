"""All 2D outlines, drawn from scratch: letters are fat strokes along hand-set centre lines, no font and no traced logo.
Units: x-height = 100. Nothing here is mirrored; build.py does the flipping for the back faces."""
import json, math, os, numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from shapely.affinity import translate, scale, rotate
HERE = os.path.dirname(os.path.abspath(__file__))
R = 13.0                                      # half the stroke width (26% of x-height)
def bez(*p, n=40):
    t = np.linspace(0, 1, n)[:, None]; a, b, c, d = map(np.array, p)
    return (1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d
def path(*segs): return LineString(np.vstack([s if i == 0 else s[1:] for i, s in enumerate(segs)]))
def arc(cx, cy, rx, ry, a0, a1, n=90):
    a = np.radians(np.linspace(a0, a1, n)); return np.c_[cx + rx*np.cos(a), cy + ry*np.sin(a)]
fat = lambda line, r=R: line.buffer(r, quad_segs=48)
def soft(g, r): return g.buffer(-r, quad_segs=32).buffer(2*r, quad_segs=32).buffer(-r, quad_segs=32)
def smooth(pts, n=24):
    """closed Catmull-Rom curve through the points"""
    P = np.array(pts, float); out = []
    for i in range(len(P)):
        a, b, c, d = P[i-1], P[i], P[(i+1) % len(P)], P[(i+2) % len(P)]; t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5*((2*b) + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3))
    return Polygon(np.vstack(out)).buffer(0)

ASC = 152
def B():
    top, bot, mid, x = ASC - R, R, 79, 13
    up = path(np.array([[x, top], [40, top]]), bez((40, top), (64, top), (74, 122), (74, 109)), bez((74, 109), (74, 94), (62, mid), (44, mid)), np.array([[44, mid], [x, mid]]))
    lo = path(np.array([[x, mid], [46, mid]]), bez((46, mid), (71, mid), (84, 65), (84, 46)), bez((84, 46), (84, 26), (69, bot), (46, bot)), np.array([[46, bot], [x, bot]]))
    g = unary_union([fat(LineString([(x, bot), (x, top)])), fat(up), fat(lo)]); return g.buffer(4, quad_segs=32).buffer(-4, quad_segs=32)
def i(dot='paw'):
    s = fat(LineString([(13, R), (13, 73)]))
    return s, (paw(50) if dot == 'paw' else Point(13, 126).buffer(16, quad_segs=48))
def s():
    return fat(path(bez((66, 73), (60, 83), (50, 88), (39, 88)), bez((39, 88), (23, 88), (13, 81), (13, 70)), bez((13, 70), (13, 56), (26, 53), (40, 50)),
                    bez((40, 50), (55, 47), (68, 43), (68, 30)), bez((68, 30), (68, 18), (56, 12), (41, 12)), bez((41, 12), (28, 12), (17, 17), (11, 27))), 12.6)
def c(): return fat(LineString(arc(51, 50, 38, 38, 47, 313)))
def o_ring(): return fat(LineString(arc(51, 50, 38, 38, 0, 360))).buffer(0)
def ff():
    def one(x, h, r, end): return fat(path(np.array([[x, R], [x, h-r]]), arc(x+r, h-r, r, r, 180, end)))
    return unary_union([one(31, 131, 23, 62), one(94, ASC - R, 28, 52), fat(LineString([(13, 85), (118, 85)]), 12)])

ART = json.load(open(os.path.join(HERE, 'dog_art.json')))      # Stefan's own dog face and paw, see trace.py
def paw(w): return translate(unary_union([scale(Polygon(q).buffer(0), w, w, origin=(0, 0)) for q in ART['paw']]), 13, 117)
def face(r, grow=0, muzzle=0):
    """the dog from his picture inside a disc of radius r -> (head, white details inside it). grow thickens the fine white marks for small prints"""
    P = lambda q: scale(Polygon(q).buffer(0), r, r, origin=(0, 0)); f = ART['face']
    marks = unary_union([P(q).buffer(grow) for q in f['marks']]); m = P(f['muzzle']).buffer(muzzle).difference(P(f['nose'])); return P(f['head']), unary_union([marks, m])

def word(dot='paw', gap=9.5, faced=True):
    """-> dict name -> polygon, laid out on the baseline from x=0"""
    out = {}; x = 0
    def put(n, g, pull=0):
        nonlocal x
        g0 = g if not isinstance(g, tuple) else g[0]; dx = x - g0.bounds[0] - pull
        out[n] = translate(g0, dx, 0)
        if isinstance(g, tuple): out['dot'] = translate(g[1], dx, 0)
        x = out[n].bounds[2] + gap
    put('B', B()); put('i', i(dot)); put('s', s()); put('c', c())
    if faced: put('o', Point(0, 53).buffer(53, quad_segs=96), 3)
    else: put('o', o_ring(), 2)
    put('ff', ff(), 4)
    return out

def text(s, font, width=None, height=None):
    """font outline centred on 0,0"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    rings = [Polygon(p) for p in TextPath((0, 0), s, size=100, prop=FontProperties(fname=os.path.join(HERE, font))).to_polygons(closed_only=True) if len(p) > 3]
    g = Polygon()
    for q in sorted(rings, key=lambda q: -q.area): g = g.symmetric_difference(q.buffer(0)) if False else (g.difference(q.buffer(0)) if g.contains(q.representative_point()) and not _solid(q, rings) else g.union(q.buffer(0)))
    b = g.bounds; k = min([v for v in (width and width/(b[2]-b[0]), height and height/(b[3]-b[1])) if v])
    return scale(translate(g, -(b[0]+b[2])/2, -(b[1]+b[3])/2), k, k, origin=(0, 0))
def _solid(q, rings):
    """same winding as the outer rings = solid (joined script letters overlap), opposite = a counter"""
    big = max(rings, key=lambda r: r.area); return q.exterior.is_ccw == big.exterior.is_ccw

def script_word(bold=1.2, disc=1.62):
    """The name in a flowing script (Pacifico, OFL), with Stefan's paw as the dot of the i and his dog as the o. x-height = 100, baseline y = 0.
    -> name (white, without the o), disc polygon, head, white marks in the head, paw"""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen; from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    f = TTFont(os.path.join(HERE, 'Pacifico.ttf')); adv = lambda ch: f['hmtx'][f.getBestCmap()[ord(ch)]][0]/f['head'].unitsPerEm*100; fp = FontProperties(fname=os.path.join(HERE, 'Pacifico.ttf'))
    def glyph(ch):
        r = [Polygon(p) for p in TextPath((0, 0), ch, size=100, prop=fp).to_polygons(closed_only=True) if len(p) > 3]; g = Polygon()
        for q in sorted(r, key=lambda q: -q.area): g = g.union(q.buffer(0)) if _solid(q, r) else g.difference(q.buffer(0))
        return g
    s = 100/glyph('x').bounds[3]; x = 0; out = {}
    for n, ch in enumerate('Biscoff'):
        g = scale(glyph(ch), s, s, origin=(0, 0)); w = adv(ch)*s
        if ch == 'i': parts = sorted(g.geoms, key=lambda q: q.bounds[1]); g, dot = parts[0], parts[-1]; out['dot'] = (x+dot.centroid.x, dot.centroid.y)
        if ch == 'o': R = 50*disc; cx = x+R+9; out['o'] = Point(cx, 50).buffer(R, quad_segs=96); x += 2*R+4; continue
        out[f'{n}{ch}'] = translate(g, x, 0); x += w
    letters = unary_union([v for k, v in out.items() if k[0].isdigit()]).buffer(bold, quad_segs=24); d = out['o']; c = d.centroid; head, det = (translate(g, c.x, c.y) for g in face(50*disc))
    letters = letters.difference(d.buffer(7, quad_segs=48))
    p = translate(unary_union([scale(Polygon(q).buffer(0), 78, 78, origin=(0, 0)) for q in ART['paw']]), out['dot'][0]+16, 166)
    return letters, d, head, det, p, out
