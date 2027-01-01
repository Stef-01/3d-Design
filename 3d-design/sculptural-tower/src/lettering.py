"""Raised lettering that prints on an upright wall without supports. Font outlines (SIL Open Font Licence) become flat shapes; every
underside leans out at 45 degrees from the wall, the way cast nameplates taper, so no layer hangs in the air."""
import os, numpy as np, shapely, manifold3d as m3
from shapely.geometry import Polygon
from shapely.ops import unary_union
from manifold3d import Manifold as M, CrossSection as CS
FONTS = os.environ.get('TOWER_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'))
def glyphs(font):
    from fontTools.ttLib import TTFont; return TTFont(os.path.join(FONTS, font))
def text(s, font, cap, track=0.):
    """one line of capitals, cap height in mm, letters `track` mm further apart -> shapely shape, left edge and baseline at 0"""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = glyphs(font); gs, cm = f.getGlyphSet(), f.getBestCmap(); H = f['OS/2'].sCapHeight or 700; k = cap/H; x = 0; out = []
    kern = {}
    for ch in s:
        g = cm[ord(ch)]; pen = DecomposingRecordingPen(gs); gs[g].draw(pen); rings, cur = [], []
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur.append(a[0])
            elif op == 'qCurveTo':
                pts = list(a); p0 = cur[-1]
                for i, c in enumerate(pts[:-1]):
                    e = pts[-1] if i == len(pts)-2 else ((c[0]+pts[i+1][0])/2, (c[1]+pts[i+1][1])/2)
                    for t in np.linspace(0, 1, 13)[1:]: cur.append(((1-t)**2*p0[0]+2*t*(1-t)*c[0]+t*t*e[0], (1-t)**2*p0[1]+2*t*(1-t)*c[1]+t*t*e[1]))
                    p0 = e
            elif op == 'curveTo':
                p0 = cur[-1]; b, c, e = a
                for t in np.linspace(0, 1, 17)[1:]: cur.append(tuple((1-t)**3*p0[i]+3*t*(1-t)**2*b[i]+3*t*t*(1-t)*c[i]+t**3*e[i] for i in (0, 1)))
            elif op in ('closePath', 'endPath'): rings.append(cur)
        P = None
        for r in sorted((Polygon(q).buffer(0) for q in rings if len(q) > 2), key=lambda q: -q.area): P = r if P is None else (P.difference(r) if P.contains(r.representative_point()) else P.union(r))
        out.append(shapely.affinity.translate(shapely.affinity.scale(P, k, k, origin=(0, 0)), x, 0)); x += gs[g].width*k+track
    u = unary_union(out); return shapely.affinity.translate(u, -u.bounds[0], 0)
def fit(s, font, cap, width):     # letter spacing that makes the line exactly `width` wide
    a, b = text(s, font, cap, 0.).bounds[2], text(s, font, cap, 1.).bounds[2]; return text(s, font, cap, (width-a)/(b-a))
def raised(shape, D):             # local x along the wall, y up, z out of it. Front face = the shape, underside sloped 45 degrees back to the wall
    polys = list(getattr(shape, 'geoms', [shape])); rings = [np.array(shapely.geometry.polygon.orient(p).exterior.coords)[:-1] for p in polys]+[np.array(r.coords)[:-1] for p in polys for r in shapely.geometry.polygon.orient(p).interiors]
    out = [M.extrude(CS([r.tolist() for r in rings]), D)]
    for r in rings:
        for p, q in zip(r, np.roll(r, -1, 0)):
            if q[0]-p[0] < 1e-6: continue                    # counter-clockwise outside, clockwise holes: the material is above an edge that runs to +x
            out.append(M.hull_points([(p[0], p[1], D), (q[0], q[1], D), (p[0], p[1], 0), (q[0], q[1], 0), (p[0], p[1]-D, 0), (q[0], q[1]-D, 0)]))
    return M.batch_boolean(out, m3.OpType.Add)
NAME = dict(D=2.5, width=236., cap1=34., cap2=24., gap=12., f1='barlow-condensed-latin-700-normal.woff2', f2='barlow-condensed-latin-600-normal.woff2')
def nameplate(l1='THOTTUNKAL', l2='ENGINEERING', p=NAME):      # two lines of the same width, centred on 0, 0
    a, b = fit(l1, p['f1'], p['cap1'], p['width']), fit(l2, p['f2'], p['cap2'], p['width']); h = p['cap1']+p['gap']+p['cap2']
    s = unary_union([shapely.affinity.translate(b, -p['width']/2, -h/2), shapely.affinity.translate(a, -p['width']/2, -h/2+p['cap2']+p['gap'])]); return s
