"""ADHDme brand vectors in millimetres, from the live site's own SVG files (assets/brand/logo.svg, logo-line.svg)
and its font (Plus Jakarta Sans). Every shape is a shapely geometry with y pointing up.

    logo(kind, height_mm)  -> {'ink': geom, 'purple': geom}   kind = 'stacked' (logo.svg) or 'line' (logo-line.svg)
    butterfly(width_mm)    -> geom                            the mark alone, at the logo's -24 degree tilt
    text(s, cap_mm, weight)-> geom                            Plus Jakarta Sans, baseline at y=0
"""
import os, numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
import svgelements as se

HERE = os.path.dirname(os.path.abspath(__file__))
PALETTE = {'custard': '#fff0b5', 'lilac': '#d4bcff', 'peach': '#f4d1bc', 'purple': '#7137b4', 'ink': '#2b193d', 'paper': '#fffdf8'}

def _rings(path, step=0.15):
    """Sample every subpath of an svgelements Path into closed rings (user units)."""
    rings = []
    for sub in path.as_subpaths():
        sp = se.Path(sub)
        L = sp.length(error=1e-4)
        if L <= 0: continue
        n = max(24, int(L / step))
        pts = [sp.point(t) for t in np.linspace(0, 1, n, endpoint=False)]
        ring = [(p.x, p.y) for p in pts]
        if len(ring) >= 3: rings.append(ring)
    return rings

def _fill(rings, rule):
    polys = [Polygon(r).buffer(0) for r in rings]
    polys = [p for p in polys if not p.is_empty]
    if not polys: return Polygon()
    if rule == 'evenodd':
        g = polys[0]
        for p in polys[1:]: g = g.symmetric_difference(p)
        return g.buffer(0)
    # nonzero: signed area decides outer (same winding as the first ring) vs hole
    def sgn(r): a = 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1])); return 1 if a > 0 else -1
    s0 = sgn(rings[0]); outer = [p for p, r in zip(polys, rings) if sgn(r) == s0]; holes = [p for p, r in zip(polys, rings) if sgn(r) != s0]
    return unary_union(outer).difference(unary_union(holes)) if holes else unary_union(outer)

def _svg(name):
    doc = se.SVG.parse(os.path.join(HERE, name), reify=True)
    vb = doc.viewbox; out = {'ink': [], 'purple': []}
    for el in doc.elements():
        if not isinstance(el, se.Path): continue
        fill = el.fill.hex.lower() if el.fill is not None and el.fill.value is not None else None
        rule = (el.values.get('fill-rule') or el.values.get('fill_rule') or 'nonzero')
        key = 'purple' if fill and fill.startswith('#7137b4') else 'ink'
        out[key].append(_fill(_rings(el), rule))
    g = {k: unary_union(v) for k, v in out.items()}
    g = {k: affinity.scale(v, 1, -1, origin=(0, 0)) for k, v in g.items()}       # y up
    return g, (vb.width, vb.height)

_CACHE = {}
def logo(kind='stacked', height_mm=30.0):
    if kind not in _CACHE: _CACHE[kind] = _svg('logo.svg' if kind == 'stacked' else 'logo-line.svg')
    g, _ = _CACHE[kind]
    u = unary_union(list(g.values())); b = u.bounds; k = height_mm / (b[3] - b[1])
    return {c: affinity.scale(affinity.translate(v, -b[0], -b[1]), k, k, origin=(0, 0)) for c, v in g.items()}

def butterfly(width_mm=20.0):
    g = logo('stacked', 100)['purple']; b = g.bounds; k = width_mm / (b[2] - b[0])
    return affinity.scale(affinity.translate(g, -b[0], -b[1]), k, k, origin=(0, 0))

_FONT = {}
def _font(weight, face='plus-jakarta-sans.ttf'):
    if (face, weight) not in _FONT:
        from fontTools.ttLib import TTFont
        from fontTools.varLib import instancer
        f = TTFont(os.path.join(HERE, face))
        _FONT[(face, weight)] = instancer.instantiateVariableFont(f, {'wght': weight}) if 'fvar' in f else f
    return _FONT[(face, weight)]

def text(s, cap_mm=6.0, weight=700, tracking=0.0, face='plus-jakarta-sans.ttf'):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.basePen import BasePen
    f = _font(weight, face); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f['head'].unitsPerEm
    cap = getattr(f['OS/2'], 'sCapHeight', 0) or 0.7 * upm; k = cap_mm / cap
    class P(BasePen):
        def __init__(s_, gs_): super().__init__(gs_); s_.rings = []; s_.cur = []
        def _moveTo(s_, p): s_.cur = [p]
        def _lineTo(s_, p): s_.cur.append(p)
        def _curveToOne(s_, p1, p2, p3):
            p0 = s_.cur[-1]
            for t in np.linspace(0, 1, 12)[1:]:
                a = (1 - t) ** 3; b_ = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
                s_.cur.append((a * p0[0] + b_ * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b_ * p1[1] + c * p2[1] + d * p3[1]))
        def _qCurveToOne(s_, p1, p2):
            p0 = s_.cur[-1]
            for t in np.linspace(0, 1, 10)[1:]:
                s_.cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
        def _closePath(s_):
            if len(s_.cur) >= 3: s_.rings.append(s_.cur)
            s_.cur = []
        _endPath = _closePath
    x = 0.0; geoms = []; hm = f['hmtx']
    for ch in s:
        gn = cmap.get(ord(ch))
        if gn is None: x += 0.3 * upm; continue
        pen = P(gs); gs[gn].draw(pen)
        if pen.rings: geoms.append(affinity.translate(_fill(pen.rings, 'nonzero'), x, 0))
        x += hm[gn][0] + tracking * upm
    g = unary_union(geoms) if geoms else Polygon()
    return affinity.scale(g, k, k, origin=(0, 0))

def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

if __name__ == '__main__':
    for kind in ('stacked', 'line'):
        g = logo(kind, 30); u = unary_union(list(g.values())); b = u.bounds
        print(kind, 'size %.2f x %.2f mm' % (b[2] - b[0], b[3] - b[1]), {k: round(v.area, 1) for k, v in g.items()}, 'valid', all(v.is_valid for v in g.values()))
    t = text('adhdme.au', 5); print('text', [round(x, 2) for x in t.bounds], t.is_valid)
