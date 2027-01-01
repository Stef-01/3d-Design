"""The ADHDme badge family in the live brand (Dec 28 2026). Every design returns roles, not colours:
    outline  the badge's silhouette          face    the top surface inside the border
    border   the raised rim (None = no rim)  letters the logo words / text      mark  the butterfly
A colourway (COLOURWAYS) maps roles to filament keys. Sizes are parameters, so the dog badge can follow the vest.
Centring: the art's box is centred on the face, then checked against its visual weight (reported, nudged only when stated)."""
import math
from shapely.geometry import Point, box
from shapely.ops import unary_union
from shapely import affinity
import brand

EDGE_R = 0.8          # rounded top edge band (must match the builder)
BORDER = 2.5

COLOURWAYS = {   # role -> filament key. Stefan, Dec 28: "Make Adhdme ones all custard and lilac patches/dispalys"
    'custard': {'face': 'custard', 'border': 'ink', 'letters': 'ink', 'mark': 'purple', 'pill_face': 'custard', 'pill_text': 'ink'},
    'lilac':   {'face': 'lilac', 'border': 'ink', 'letters': 'ink', 'mark': 'purple', 'pill_face': 'lilac', 'pill_text': 'ink', 'mark_ring': 'custard'},
    'night':   {'face': 'ink', 'border': 'white', 'letters': 'white', 'mark': 'lilac', 'pill_face': 'ink', 'pill_text': 'white'},
}
# closest filaments to the brand colours. Jan 1 2027: picked on MEASURED colour where a measured swatch exists
# (filamentcolors.xyz, printed swatch read with a CHNSpec DS-220 colorimeter; deltaE 2000 as that site reports it).
# Figures marked maker are the seller's own hex, which can be well off (Bambu Lilac Purple: maker 10.5, measured 15.7).
FILAMENT = {
    'custard': ('Siddament Matte Pastel Yellow PLA', '#FFFFBA', 5.4, '#fff0b5'),        # maker hex, no measured swatch exists
    'custard_bambu': ('Bambu PLA Matte Desert Tan', '#E8DBB7', 7.0, '#fff0b5'),          # maker hex, no measured swatch
    'custard_cotton': ('Siddament Matte Cotton White PLA', '#E5E0C2', 9.3, '#fff0b5'),   # measured
    'lilac':   ('Siddament Matte Pastel Purple PLA', '#CAA7DD', 7.8, '#d4bcff'),          # measured (maker hex E0BAFF, 3.1)
    'lilac_fillamentum': ('Fillamentum Lilac PLA', '#A99FCF', 9.5, '#d4bcff'),           # measured
    'lilac_bambu': ('Bambu PLA Matte Lilac Purple', '#9389C2', 15.7, '#d4bcff'),          # measured (maker hex AE96D4, 10.5)
    'ink':     ('Bambu PLA Basic Indigo Purple', '#482960', 8.3, '#2b193d'),              # maker hex, no measured swatch; nothing measured comes closer than 8.7
    'purple':  ('Siddament Matte Purple PLA', '#6A50A3', 6.5, '#7137b4'),                 # measured (maker hex 694482, 10.1)
    'purple_bambu': ('Bambu PLA Basic Purple', '#6B6FB2', 17.2, '#7137b4'),               # measured (maker hex 5E43B7, 4.7): the two disagree
    'white':   ('Bambu PLA Basic Jade White', '#FFFFFF', 2.5, '#fffdf8'),
}

def capsule(W, H): return box(H / 2, H / 2, W - H / 2, H / 2).buffer(H / 2, quad_segs=96)
def squircle(W, H, n=4.0, pts=720):
    """superellipse |x/a|^n + |y/b|^n = 1: the curve runs smoothly into the sides (no corner arcs). n=2 is an ellipse, higher n is squarer."""
    from shapely.geometry import Polygon
    t = [2 * math.pi * i / pts for i in range(pts)]; a, b = W / 2, H / 2
    sg = lambda v: (1 if v >= 0 else -1)
    return Polygon([(a + a * sg(math.cos(q)) * abs(math.cos(q)) ** (2 / n), b + b * sg(math.sin(q)) * abs(math.sin(q)) ** (2 / n)) for q in t])
def disc(D): return Point(D / 2, D / 2).buffer(D / 2, quad_segs=128)

def _inner(outline, border):
    return outline.buffer(-EDGE_R - (border or 0), quad_segs=48)

def _ring(outline, border):
    return outline.buffer(-EDGE_R).difference(outline.buffer(-EDGE_R - border)) if border else None

def _centre(art, inner, nudge=(0.0, 0.0)):
    u = unary_union([g for g in art.values() if g is not None and not g.is_empty]); b = u.bounds; ib = inner.bounds
    dx = (ib[0] + ib[2]) / 2 - (b[0] + b[2]) / 2 + nudge[0]; dy = (ib[1] + ib[3]) / 2 - (b[1] + b[3]) / 2 + nudge[1]
    return {k: (affinity.translate(g, dx, dy) if g is not None else None) for k, g in art.items()}

def _design(name, outline, border, art, label, nudge=(0.0, 0.0), roles=None, base_t=1.2):
    inner = _inner(outline, border)
    if nudge == 'half':     # stacked logos: box-centre, then move half way toward balancing the visual weight
        a0 = _centre(art, inner); u = unary_union([g for g in a0.values() if g is not None]); c = u.centroid; ib = inner.bounds
        nudge = (round(-0.5 * (c.x - (ib[0] + ib[2]) / 2), 2), round(-0.5 * (c.y - (ib[1] + ib[3]) / 2), 2))
    art = _centre(art, inner, nudge)
    ring = None
    if art.get('mark') is not None:
        ring = art['mark'].buffer(0.8, quad_segs=24).difference(art['mark'].buffer(-0.15))   # overlaps the butterfly; the builder cuts the butterfly out of it, so the two share one exact wall
        if art.get('letters') is not None: ring = ring.difference(art['letters'].buffer(MIN_GAP))
        if border: ring = ring.difference(_ring(outline, border).buffer(MIN_GAP))      # keep a full line of face colour between ring and rim
        ring = ring.buffer(-0.38).buffer(0.38)                                               # no slivers under one line
    return {'mark_ring': ring, 'name': name, 'label': label, 'outline': outline, 'border': _ring(outline, border), 'border_w': border,
            'letters': art.get('letters'), 'mark': art.get('mark'), 'roles': roles or {}, 'nudge': nudge, 'base_t': base_t}

def round_logo(D=88.0, logo_w=62.0, nudge='half'):
    lg = brand.logo('stacked', logo_w / 2.0); u = unary_union(list(lg.values())); k = logo_w / (u.bounds[2] - u.bounds[0])
    lg = {c: affinity.scale(g, k, k, origin=(0, 0)) for c, g in lg.items()}
    return _design('round', disc(D), BORDER, {'letters': lg['ink'], 'mark': lg['purple']}, f'Round badge, {D:.0f} mm', nudge)

MIN_GAP = 0.9   # smallest gap that prints as a clean line of face colour (FFF design rules, Louisville AMIST)

def open_gap(lg, gap=MIN_GAP):
    """The site's one-line logo has the butterfly 0.26 units from the e (of a 10-unit-tall logo). At badge size that is
    under one print line, so the e and the butterfly would print as one blob. Move the butterfly straight away from the
    e just enough to leave a clean gap; nothing else changes."""
    from shapely.ops import nearest_points
    d = lg['purple'].distance(lg['ink'])
    if d >= gap: return lg, 0.0
    a, b = nearest_points(lg['ink'], lg['purple']); v = (b.x - a.x, b.y - a.y); n = math.hypot(*v) or 1.0
    step = gap - d + 0.05
    return {**lg, 'purple': affinity.translate(lg['purple'], v[0] / n * step, v[1] / n * step)}, round(step, 2)

def capsule_logo(W=100.0, H=34.0, logo_w=80.0, border=BORDER, name='capsule', label=None, nudge=(0.0, 0.0), base_t=1.2):
    lg = brand.logo('line', 10); u = unary_union(list(lg.values())); k = logo_w / (u.bounds[2] - u.bounds[0])
    lg = {c: affinity.scale(g, k, k, origin=(0, 0)) for c, g in lg.items()}; lg, moved = open_gap(lg)
    return _design(name, capsule(W, H), border, {'letters': lg['ink'], 'mark': lg['purple']}, label or f'Capsule, {W:.0f} x {H:.0f} mm', nudge, base_t=base_t)

def butterfly_cut(w=46.0, rim=4.0, mark_w=None):
    m = brand.butterfly(mark_w or (w - 2 * (rim + BORDER + EDGE_R) - 2))
    out = m.buffer(rim + BORDER + EDGE_R + 9.0, quad_segs=48).buffer(-9.0, quad_segs=48)     # smooth contour, no thin necks
    b = out.bounds; out = affinity.translate(out, -b[0], -b[1]); m = affinity.translate(m, -b[0], -b[1])
    d = _design('butterfly', out, BORDER, {'mark': m}, 'Butterfly, %.0f x %.0f mm' % (out.bounds[2], out.bounds[3]))
    return d

def tagline_round(D=76.0, cap=6.0):
    l1 = brand.text('ADHD care', cap, 800); l2a = brand.text('that fits', cap, 800)
    you = brand.text('you.', cap * 1.12, 700, face='newsreader-italic-700.ttf')
    w2a = l2a.bounds[2] + cap * 0.32; you = affinity.translate(you, w2a - you.bounds[0], 0); l2 = unary_union([l2a, you])
    lead = cap * 1.55
    l1 = affinity.translate(l1, -(l1.bounds[0] + l1.bounds[2]) / 2, lead); l2 = affinity.translate(l2, -(l2.bounds[0] + l2.bounds[2]) / 2, 0)
    bf = brand.butterfly(cap * 2.6); bb = bf.bounds
    bf = affinity.translate(bf, -(bb[0] + bb[2]) / 2, -cap * 1.3 - (bb[3] - bb[1]))
    return _design('tagline', disc(D), BORDER, {'letters': unary_union([l1, l2]), 'mark': bf}, f'"ADHD care that fits you." round, {D:.0f} mm')

def site_pill(W=78.0, H=24.0, cap=7.0):
    t = brand.text('adhdme.au', cap, 700)
    d = _design('pill', capsule(W, H), None, {'letters': t}, f'adhdme.au pill, {W:.0f} x {H:.0f} mm', roles={'face': 'pill_face', 'letters': 'pill_text'})
    return d

def big_round(D=120.0, logo_w=86.0, url_cap=7.0, nudge='half'):
    lg = brand.logo('stacked', logo_w / 2.0); u = unary_union(list(lg.values())); k = logo_w / (u.bounds[2] - u.bounds[0])
    lg = {c: affinity.scale(g, k, k, origin=(0, 0)) for c, g in lg.items()}; lb = unary_union(list(lg.values())).bounds
    url = brand.text('adhdme.au', url_cap, 700); ub = url.bounds
    url = affinity.translate(url, (lb[0] + lb[2]) / 2 - (ub[0] + ub[2]) / 2, lb[1] - 5.5 - ub[3])
    return _design('big_round', disc(D), 3.0, {'letters': unary_union([lg['ink'], url]), 'mark': lg['purple']}, f'Big round, {D:.0f} mm', nudge)

def dog_capsule(W=300.0, H=98.0, logo_frac=1.0, base_t=1.0):
    """Big badge for a dog's Velcro vest. Thin (1.0 mm base + 0.4 mm relief) so it bends with the ribcage."""
    return capsule_logo(W, H, logo_w=(W - H * 0.55) * logo_frac + 0.0, border=3.0, name='dog', label=f'Dog vest badge, {W:.0f} x {H:.0f} mm', base_t=base_t)

def dog_squircle(W=160.0, H=160.0, kind='stacked', n=4.0, frac=None, base_t=1.0, border=3.0):
    """Stefan, Dec 28: \"Make it a squircle too instead\" \"For the badge on dog\". Thin (1.0 + 0.4 mm) so it bends with the ribs."""
    out = squircle(W, H, n)
    if kind in ('stacked', 'stacked_url'):
        lg = brand.logo('stacked', 10); u = unary_union(list(lg.values())); w = (frac or 0.74) * W; k = w / (u.bounds[2] - u.bounds[0])
        lg = {c: affinity.scale(g, k, k, origin=(0, 0)) for c, g in lg.items()}; nudge = 'half'
        if kind == 'stacked_url':     # the site address under the logo fills the square's lower band
            lb = unary_union(list(lg.values())).bounds; url = brand.text('adhdme.au', 0.075 * W, 700); ub = url.bounds
            url = affinity.translate(url, (lb[0] + lb[2]) / 2 - (ub[0] + ub[2]) / 2, lb[1] - 0.06 * W - ub[3]); lg = {**lg, 'ink': unary_union([lg['ink'], url])}
    else:
        lg = brand.logo('line', 10); u = unary_union(list(lg.values())); w = (frac or 0.80) * W; k = w / (u.bounds[2] - u.bounds[0])
        lg = {c: affinity.scale(g, k, k, origin=(0, 0)) for c, g in lg.items()}; lg, _ = open_gap(lg); nudge = (0.0, 0.0)
    return _design(f'dog_sq_{kind}', out, border, {'letters': lg['ink'], 'mark': lg['purple']}, f'Dog badge squircle {W:.0f} x {H:.0f} mm', nudge, base_t=base_t)

def family(dog=(220.0, 150.0)):
    return [round_logo(), capsule_logo(), butterfly_cut(), tagline_round(), site_pill(), big_round(), dog_squircle(dog[0], dog[1], 'stacked', 4.0, frac=0.80)]

def report(d):
    inner = _inner(d['outline'], d['border_w']); parts = [g for g in (d['letters'], d['mark']) if g is not None]
    u = unary_union(parts); b = u.bounds; ib = inner.bounds; c = u.centroid
    return {'size_mm': [round(d['outline'].bounds[2] - d['outline'].bounds[0], 1), round(d['outline'].bounds[3] - d['outline'].bounds[1], 1)],
            'margins_mm': {'left': round(b[0] - ib[0], 2), 'right': round(ib[2] - b[2], 2), 'top': round(ib[3] - b[3], 2), 'bottom': round(b[1] - ib[1], 2)},
            'closest_to_edge_mm': round(inner.exterior.distance(u), 2),
            'weight_offset_mm': [round(c.x - (ib[0] + ib[2]) / 2, 2), round(c.y - (ib[1] + ib[3]) / 2, 2)], 'nudge_mm': list(d['nudge'])}

if __name__ == '__main__':
    import json
    for d in family(): print(d['name'], json.dumps(report(d)))
