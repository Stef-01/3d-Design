"""Sign and tag outlines in mm. Tags hang from the origin's hole line: x = 0 is the hanging axis."""
from shapes import *
AXIS = 66.                                     # height of the bone's long axis in the lettering's own units (x-height 100)
def name_art(grow=0, muzzle=0):
    """everything white on the sign and the bone tag"""
    letters, disc, head, det, pw, out = script_word()
    if grow: c = disc.centroid; det = translate(face(disc.bounds[2]-c.x, grow=grow, muzzle=muzzle)[1], c.x, c.y)
    return unary_union([letters, pw, disc.difference(head), det]), letters, disc, pw
def bone_board(half=149., r=96., sp=90., over=16.):
    """bone-shaped board round the name; over = how far the knob centres sit outside the first and last letter"""
    w = name_art()[0].bounds; x0, x1 = w[0]-over, w[2]+over
    out = unary_union([box(x0, AXIS-half, x1, AXIS+half)] + [Point(x, AXIS+s*sp).buffer(r, quad_segs=96) for x in (x0, x1) for s in (1, -1)])
    out = out.buffer(26, quad_segs=64).buffer(-26, quad_segs=64); return Polygon(out.exterior), [(x0-26, AXIS+sp+14), (x1+26, AXIS+sp+14)]
def sign2d():
    white, letters, disc, pw = name_art(); board, holes = bone_board(); return white, letters, disc, board, holes
def seam2d(letters, disc):
    """line down the gap between the c and the dog"""
    c = letters.intersection(box(0, -20, disc.centroid.x, 125)); c = max(getattr(c, 'geoms', [c]), key=lambda q: q.bounds[2]); x0 = disc.bounds[0]-3.5; pts = []
    for y in np.linspace(AXIS-230, AXIS+230, 160):
        band = box(-99, y-5, 9999, y+5); l, r = c.intersection(band).bounds, disc.intersection(band).bounds; pts.append((np.clip(x0, (l[2] if l[2] == l[2] else 0)+2.5, (r[0] if r[0] == r[0] else 1e4)-2.5), y))
    a = np.array(pts); k = np.ones(9)/9; a[:, 0] = np.convolve(np.pad(a[:, 0], 4, 'edge'), k, 'valid'); return LineString(a)
HOLE = 5.6
def ell(x, y, rx, ry, a): return translate(rotate(scale(Point(0, 0).buffer(1, quad_segs=64), rx, ry), a, origin=(0, 0)), x, y)
def paw_tag(W=58.):
    """Luna style: wide toes, a big main pad for the name, round ring on top. -> outline, hole, pads"""
    k = W/525; half = [(0, 42), (58, 24), (112, -20), (172, -48), (192, -92), (180, -165), (142, -206), (70, -198)]
    pad = smooth(half + [(0, -186)] + [(-x, y) for x, y in half[:0:-1]]); toes = [ell(s*x, y, rx, ry, -s*a) for s in (-1, 1) for x, y, rx, ry, a in ((70, 128, 53, 68, 8), (167, 36, 51, 65, 17))]
    toes = [t.difference(pad.buffer(16)) for t in toes]; pads = scale(unary_union([pad, *toes]), k, k, origin=(0, 0))
    body = pads.buffer(4.3, quad_segs=64).buffer(4.5, quad_segs=64).buffer(-4.5, quad_segs=64); body = Polygon(body.exterior); top = body.intersection(box(-3, 0, 3, 99)).bounds[3]
    out = body.union(Point(0, top+4.6).buffer(7.7, quad_segs=64)).buffer(1.6, quad_segs=48).buffer(-1.6, quad_segs=48); return Polygon(out.exterior), Point(0, top+4.6).buffer(HOLE/2, quad_segs=48), pads
def bone_tag(L=82., r=11.4, sp=9.9, half=13.2):
    """Milo's chunky bone; the ring hole sits on the long axis instead of in one knob"""
    h = L/2-r; out = unary_union([box(-half, -h, half, h)] + [Point(sx*sp, sy*h).buffer(r, quad_segs=64) for sx in (1, -1) for sy in (1, -1)])
    out = out.buffer(1.2, quad_segs=48).buffer(-1.2, quad_segs=48); return Polygon(out.exterior), Point(0, h-1.6).buffer(HOLE/2, quad_segs=48)
def foot2d(slot=3.7):
    """side view of a stand foot, printed lying down: 62 deep, slot tipped back 4 degrees"""
    b = box(-24, 0, 38, 5).union(box(-6.5, 0, 6.5, 13)); b = b.buffer(5, quad_segs=32).buffer(-5, quad_segs=32).buffer(-1.5, quad_segs=16).buffer(1.5, quad_segs=16)
    return b.difference(rotate(box(-slot/2, 6, slot/2, 30), -4, origin=(0, 6)))

def inside(g, body, margin, what):
    """nothing readable may be cut by the edge of the tag"""
    lost = g.difference(body.buffer(-margin)).area; assert lost < .01, f'{what}: {lost:.2f} mm2 falls within {margin} mm of the edge'
