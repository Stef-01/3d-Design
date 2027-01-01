"""The dune skincare station: one smooth pebble, ribbed outside, worn into seats. mm, x along, y front(-) to back(+), z up.   python dune.py OUTDIR [grid]
The body is shaped as a distance field (true soft blends), then every seat, magnet pocket and the steel room is cut to its exact size."""
from flow import *
import station2 as s2, trimesh, functools
from skimage.measure import marching_cubes
from station import rrect, FONT
SG, SW, SF = .3, 1.7, 4.2                                                             # sleeve: air to the bottle's nominal size, wall, floor (holds the magnets)
MR = 21.6                                                                             # the mist's seat; its plain ring takes up the rest
MAG = dict(d=6.15, h=3.1, cap_d=7.4, cap=.6, off=11.0)                                # pocket for a 6 x 3 disc and its cap; two per sleeve, +-off along x
def rin(k): return dict(mist=MR, small=SMALL['d']/2+SG+SW)[k]
# (x, y), height of the seat floor, kind. The bottle stands SF higher where a sleeve sits
IT = {'Glycolic acid': ((-104.6, 35.5), 28.0, 'mist'), 'Toner': ((-59.3, 35), 28, 'small'), 'Face cream': ((-13.7, 35), 29, 'small'), 'Body cream': ((62.4, 42), 32.0, 'big'), 'Sunscreen': ((102.7, -37), 25, 'small')}
RJ, RT = 35.4, 29.0; JAR, TUB = ((-78, -37.6), 6), ((12.3, -41), 6)
BACK = ('Glycolic acid', 'Toner', 'Face cream', 'Body cream'); WT = 5.2; RIB, PITCH = 1.0, 4.8
CREST = PchipInterpolator([-140, -104, -58, -12, 40, 90, 140], [76, 77, 79, 82, 87, 89, 87]); LIP = 22.5
ZB, ZF, CAP, RAISE = 64.0, 11.4, 5.8, .85                                             # name lines: back row, front row; letter height; how far they stand out
stand = lambda n: IT[n][1]+(SF if IT[n][2] != 'mist' else 0)                          # where the bottle's foot is
def outline(it, g=0.0): (x, y), z, k = it; return st.stadium(x, y, BIG['W'], BIG['D'], SG+SW+g) if k == 'big' else Point(x, y).buffer(rin(k)+g, quad_segs=64)
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k/4
def smax(a, b, k): return -smin(-a, -b, k)
def disc(X, Y, c, r): return np.hypot(X-c[0], Y-c[1])-r
def pdist(poly, X, Y): p = shapely.points(X.ravel(), Y.ravel()); d = shapely.distance(poly.exterior, p); return np.where(shapely.contains(poly, p), -d, d).reshape(X.shape)
@functools.lru_cache(None)
def base():
    bow = lambda a, b, h, n=24: [(a[0]+(b[0]-a[0])*t+h[0]*4*t*(1-t), a[1]+(b[1]-a[1])*t+h[1]*4*t*(1-t)) for t in np.linspace(0, 1, n)]
    q = [outline(IT['Glycolic acid'], WT+1.4), outline(IT['Body cream'], WT+2.5), outline(IT['Sunscreen'], WT+1.0), Point(*JAR[0]).buffer(RJ+WT), Point(109.5, -58).buffer(20, quad_segs=48)]
    q += [Polygon(bow((-84, -78), (109, -78), (0, -1.6))+[(0, 0)]), Polygon(bow((-104, 63.3), (90, 79.2), (0, 3.0))+[(0, 0)])]; return unary_union(q).convex_hull.buffer(-16, quad_segs=48).buffer(16, quad_segs=48)
@functools.lru_cache(None)
def crest_line(): return unary_union([shapely.affinity.translate(outline(IT[n], WT+.2), dx, dy) for n in BACK for dx, dy in ((0, 0), (-1.4, 1.4), (0, 2.5), (1.4, 2.2))]+[Point(-121, 18.2).buffer(10.2, quad_segs=48)]).convex_hull.buffer(30, quad_segs=48).buffer(-30, quad_segs=48).intersection(base().buffer(1))
AT = {n: (IT[n][0][0], ZB) for n in BACK}; AT.update({"Kiehl's": (JAR[0][0], ZF), 'Vaseline': (TUB[0][0], ZF), 'Sunscreen': (IT['Sunscreen'][0][0], ZF)})
LABEL = {}                                                                             # other words for a raised name, if ever wanted
@functools.lru_cache(None)
def word2d(n):
    """a name as a flat shape, middle at 0, 0: one font, one height, the same extra .2 mm between all letters"""
    n = LABEL.get(n, n); g = Polygon(); x = 0; H1 = st.text('H', 0, 0, CAP).bounds; hw = H1[2]-H1[0]
    pos = lambda s: (lambda b: b[2]-b[0])(st.text(s, 0, 0, CAP).bounds)
    for i, c in enumerate(n):
        if c != ' ': q = st.text(c, 0, CAP/2, CAP) if c not in 'gyp' else st.text(c, 0, CAP/2, CAP); b = q.bounds; left = pos(n[:i+1])-(b[2]-b[0])+.2*i; g = g.union(shapely.affinity.translate(q, left-b[0]))
    b = g.bounds; return shapely.affinity.translate(g, -(b[0]+b[2])/2, -CAP/2)
def field(X, Y, Z):
    x, y = X[:, :, 0], Y[:, :, 0]; e = lambda q: q[..., None]; B = base(); pb = e(pdist(B, x, y)); cr = e(CREST(x)); z = Z
    pr = e(pdist(crest_line(), x, y)); ridge = smax(pr-.4-.06*np.maximum(cr-z, 0), z-cr, 6)
    s = e(disc(x, y, IT['Sunscreen'][0], rin('small')+WT)); hs = 58+.25*e(y+37); swell = smax(s-3.0-.08*np.maximum(58-z, 0), z-hs, 6)
    low = z-(LIP-4.5*smooth((-pb-6)/16)); d = smin(smin(ridge, swell, 26), low, 26)
    # ribs: even waves along the outline, cut inwards; they die out in a soft patch under each front name and in the rim's own rounding
    r = shapely.orient_polygons(B, exterior_cw=False).exterior; L = r.length; S = shapely.line_locate_point(r, shapely.points(x.ravel(), y.ravel())).reshape(x.shape); w = e(.5-.5*np.cos(2*np.pi*round(L/PITCH)*S/L)); keep = 1.0
    for n, (cx, cz) in AT.items():
        if n in BACK: continue
        b = word2d(n).bounds; q = np.hypot(np.maximum(np.abs(x-cx)-b[2]-2.0, 0)[..., None], np.maximum(np.abs(z-cz-.3)-4.6, 0)); keep = keep*np.where(e(y) < -30, smooth((q-1.0)/5.0), 1)
    top = np.maximum(LIP+(cr-LIP)*smooth((26-pr)/26), LIP+(hs-LIP)*smooth((26-s)/26))                          # the rim's height here, so the ribs end just under it
    d = smax(d, pb+.9*smooth(z/95)+RIB*w*keep*smooth((top-z-6)/8)+np.maximum(1.2-z, 0), 6)
    h = smax(e(pdist(crest_line().buffer(-6.5), x, y)), cr-8-z, 6)                      # one shared shell-like hollow along the crest, the seats sink from its floor
    for n, it in IT.items(): c, zf, k = it; h = smin(h, smax(e(pdist(outline(it, -.5), x, y)), zf+1-z, 2), 4.5)
    for (c, zf), r_ in ((JAR, RJ), (TUB, RT)): h = smin(h, smax(e(disc(x, y, c, r_-.5)), zf+1-z, 2), .01)
    for n, (dx, dy, ze) in DRAIN.items():                                                # a small worn hole lets every pump seat run out into the front hollow
        (cx, cy), zf, k = IT[n]; A = np.array([cx, cy, zf+2.4]); Bp = np.array([cx+dx, cy+dy, ze]); w_ = Bp-A; t = np.clip(((X-A[0])*w_[0]+(Y-A[1])*w_[1]+(Z-A[2])*w_[2])/(w_@w_), 0, 1); hh, dv = np.hypot(X-A[0]-t*w_[0], Y-A[1]-t*w_[1]), Z-A[2]-t*w_[2]; h = smin(h, np.where(dv > hh, (hh+dv)/2**.5, np.hypot(hh, dv))-2.6, .8)       # pointed at the top, so it prints without support
    return smax(d, -h, 5)
DRAIN = {'Glycolic acid': (14, -46, 23.5), 'Toner': (-4, -44, 23.5), 'Face cream': (16, -46, 24), 'Body cream': (-40, -53, 24), 'Sunscreen': (-42, 6, 22)}
def surface(h=1.0, levels=(0.0,)):
    gx, gy, gz = np.arange(-136, 136+h, h), np.arange(-86, 88, h), np.arange(-2*h-.01, 97, h); D = []
    for a in np.array_split(np.arange(len(gx)), 8): X, Y, Z = np.meshgrid(gx[a], gy, gz, indexing='ij', sparse=False); D.append(field(X, Y, Z).astype(np.float32))
    D = np.concatenate(D); D[:, :, 0] = 5; out = []                                     # closed below the bed, cut flat later
    for l in levels:
        v, f, _, _ = marching_cubes(D, l+1.7e-4, spacing=(h, h, h), allow_degenerate=True); v = v+np.array([gx[0], gy[0], gz[0]]); t = trimesh.Trimesh(v, f, process=False)
        if t.volume < 0: f = f[:, ::-1]
        m = Manifold(Mesh(v.astype(np.float32), f.astype(np.uint32))); out.append(max(m.decompose(), key=lambda q: q.volume()))
    return out
# ---------------------------------------------------------------- steel under the body cream: filled from below, a lid under lugs, silicone round it
BCX, BCY = IT['Body cream'][0]; LS = 11.0; LX = {1: (-28, -3, 22), 2: (-48, -22, 4, 30), 3: (-28, 22)}
ROOMS = {1: (BCX-41, BCX+38, 22.0, BCY+21), 2: (-108.0, 12.5, 14.6, 55.0), 3: (BCX-41, BCX+38, -8.5, 18.5)}      # under the body cream; under the mist, toner and face cream; low one below the front hollow
def lugs(k, dx=0, g=0.0): x0, x1, y0, y1 = ROOMS[k]; cx = (x0+x1)/2; return unary_union([box(cx+v+dx-5-g, a, cx+v+dx+5+g, b) for v in LX[k] for a, b in ((y0-1, y0+2.8+g), (y1-2.8-g, y1+1))])
def steps(a, b, z0, z1, n=9): return add([mk(b.intersection(a.buffer((z1-z0)*(i+1)/n+.02)), z0+(z1-z0)*i/n-.01, z0+(z1-z0)*(i+1)/n) for i in range(n)])
def roof(xs, y0, y1, top, r=4.6, w=.9): return add([st.cs([(x-w-r-.02, top+.02), (x+w+r+.02, top+.02), (x+w, top-r), (x-w, top-r)]).extrude(y1-y0).rotate((90, 0, 0)).translate((0, y1, 0)) for x in xs])
def ribs_in(k, xs):
    """thin walls that carry the ceiling. Each springs from both long sides as a 45 degree pointed arch, so it never starts in mid air"""
    x0, x1, y0, y1 = ROOMS[k]; ym = (y0+y1)/2; p = [(-300, 4.7), (y0, 4.7), (ym, 4.7+ym-y0), (y1, 4.7), (300, 4.7), (300, 99), (-300, 99)]; return add([st.cs(p).extrude(1.8).rotate((90, 0, 90)).translate((x-.9, 0, 0)) for x in xs])
def room(k):
    """hollow for the steel. Every bay closes in at 45 degrees to a flat 5 mm, so nothing hangs"""
    x0, x1, y0, y1 = ROOMS[k]; q = rrect(x0, y0, x1, y1, 2, 16)
    if k == 1: top = IT['Body cream'][1]-4.6; e0, e1 = x0-6.6, x1+8.0; w = outline(IT['Body cream'], .4).intersection(box(e0, BCY-30, e1, BCY+30)); m = mk(q, -1, 7)+steps(q, w, 6.9, 17.0)+mk(w, 16.9, top)-mk(box(-300, -300, 300, 20.6), -2, 15.3); xs = np.linspace(e0, e1, 7)
    else: top = 23.4 if k == 2 else 13.5; m = mk(q, -1, top); xs = np.linspace(x0, x1, 10 if k == 2 else 7)
    return m-ribs_in(k, xs[1:-1])-roof(xs, -300, 300, top)-mk(lugs(k), -2, 1.6)
def lid(k, open_=False):
    x0, x1, y0, y1 = ROOMS[k]; f = rrect(x0+.3, y0+.3, x1-LS-.3, y1-.3, 2, 16).difference(lugs(k, -LS, .5)); m = mk(f, 1.8, 4.4)+mk(rrect(x0+4.5, y0+4.2, x1-LS-4.5, y1-4.2, 2, 16), .2, 1.9); return m.translate((LS, 0, 0)) if open_ else m
def key(k): x0, x1, y0, y1 = ROOMS[k]; return mk(rrect(x1-LS+.1, y0+.3, x1-.3, y1-.3, 1.5, 12), .2, 4.4)
def feet():
    """seven stick-on bumpers, as far out as the outline allows"""
    r = np.array(base().buffer(-9.0).exterior.coords); return [tuple(r[np.argmax(r @ np.array(v))]) for v in ((-.80, .6), (-.05, 1), (.06, 1), (.9, .5), (.8, -.6), (0.02, -1), (-.62, -.78))]
# ---------------------------------------------------------------- lift-out sleeves
def pockets(c, z, up=True): return add([Manifold.cylinder(MAG['h']+MAG['cap'], MAG['d']/2, MAG['d']/2, 48).translate((c[0]+s*MAG['off'], c[1], z-MAG['h']-MAG['cap']))+Manifold.cylinder(MAG['cap']+1, MAG['cap_d']/2, MAG['cap_d']/2, 48).translate((c[0]+s*MAG['off'], c[1], z-MAG['cap'])) for s in (-1, 1)])
SH = dict(small=36.0, big=38.0, mist=30.0); NIP = .75; FING = lambda h: 21.0                       # sleeve heights over the seat floor, finger length, how far the finger pads lean in
def sleeve(n):
    """a cup with springy fingers that grip the bottle; two magnets in its floor. It drops into its seat with .2 mm air"""
    it = IT[n]; (x, y), z, k = it; o = outline(it, -.2); i = outline(it, -SW); h = SH[k] if n != 'Sunscreen' else 29.0
    if k == 'mist': i = Point(x, y).buffer(s2.SPR['d']/2+.35, quad_segs=64); return mk(o.difference(i), z, z+h)
    m = mk(o, z, z+h)-mk(i, z+SF, z+h+3); r = shapely.orient_polygons(i, exterior_cw=False).exterior; L = r.length; nf = 6; a0 = .5
    if k == 'small': at = [(j+a0)*L/nf for j in range(nf)]
    else: at = [r.project(Point(x+u, y+s*BIG['D'])) for u in (-17, 0, 17) for s in (-1, 1)]
    zt = z+h; cut2 = []; pads = []
    for s in at:
        p = np.array(r.interpolate(s).coords[0]); q = np.array(r.interpolate((s+.5) % L).coords[0])-np.array(r.interpolate((s-.5) % L).coords[0]); q /= np.linalg.norm(q); N = np.array([q[1], -q[0]]); A = np.degrees(np.arctan2(N[1], N[0]))
        T = lambda u: u.rotate((0, 0, A)).translate((p[0], p[1], 0))                       # local x = outwards, y = along the wall
        F = lambda g: shapely.affinity.translate(shapely.affinity.rotate(g, A, origin=(0, 0)), p[0], p[1])
        cut2 += [F(box(-4, sy*6-.5, 4, sy*6+.5)) for sy in (-1, 1)]+[F(box(.95, -5.7, 5, 5.7))]          # slits, and room behind each finger to move outwards
        pad = CrossSec([(0.3, zt-9), (-NIP, zt-6.5), (-NIP, zt-4), (.3, zt-.4)]) ; pads.append(T(pad.extrude(8).rotate((90, 0, 0)).translate((0, 4, 0))))
    m = m-mk(shapely.union_all(cut2), zt-FING(h), zt+2)+add(pads)
    dr = {'big': (28, 0)}.get(k, (0, 0)); m -= Manifold.cylinder(SF+1, 3.2, 3.2, 32).translate((x+dr[0], y+dr[1], z-.5))
    if k == 'big': m -= Manifold.cylinder(SF+1, 3.2, 3.2, 32).translate((x-dr[0], y, z-.5))
    return (m-pockets((x, y), z+SF)).simplify(.01)
def CrossSec(p): return st.cs(p)
def jar_ring(): return mk(Point(*JAR[0]).buffer(RJ-.2, quad_segs=64).difference(Point(*JAR[0]).buffer(s2.JAR['d']/2+.6, quad_segs=64)), JAR[1], JAR[1]+11)
def cap(): return mk(Point(0, 0).buffer(MAG['cap_d']/2-.12, quad_segs=24), 0, MAG['cap'])
def cap_card():
    """the 16 magnet caps held together by thin links, so no tiny loose disc can come off the bed. Snip or snap them apart"""
    p = 9.2; from shapely.geometry import LineString; from shapely.ops import unary_union
    r = cap().bounding_box()[3]; g = [Point(p*i, p*j).buffer(r, 48) for i in range(4) for j in range(4)]
    g += [LineString([(0, p*j), (3*p, p*j)]).buffer(.4, cap_style=2) for j in range(4)]+[LineString([(p*i, 0), (p*i, 3*p)]).buffer(.4, cap_style=2) for i in range(4)]
    return mk(unary_union(g).simplify(.005), 0, cap().bounding_box()[5])
def letters(b, inner):
    """each name pushed straight back on to the surface, so from the front it reads undistorted and stays centred on its item"""
    out = {}
    for n, (x, z) in AT.items(): y0 = 24 if n in BACK else -74.5; out[n] = (mk(word2d(n), 0, 22).rotate((90, 0, 0)).translate((x, y0, z)) ^ b)-inner-add([mk(outline(q, 1.2), 30, 99) for q in IT.values()]); out[n] = add([q for q in out[n].decompose() if q.bounding_box()[4] < 16 and q.volume() > .15])
    return out
@functools.lru_cache(None)
def parts(h=.7):
    a, b, c = surface(h, (0.0, RAISE, -.5)); cuts = [mk(outline(it), it[1], 300) for it in IT.values()]+[Manifold.cylinder(200, r, r, 180).translate((*c_, zf)) for (c_, zf), r in ((JAR, RJ), (TUB, RT))]
    cuts += [pockets(it[0], it[1]) for it in IT.values() if it[2] != 'mist']+[room(k) for k in ROOMS]+[mk(Point(*f).buffer(5.4), -1, .8) for f in feet()]; a = a.trim_by_plane((0, 0, 1), 0); T = letters(b, c)
    for q in cuts: a -= q
    for q in T.values(): a -= q
    a = max(a.decompose(), key=lambda q: q.volume()).simplify(.01); P = dict(body=a, lid=lid(1), key=key(1), lid2=lid(2), key2=key(2), lid3=lid(3), key3=key(3), jar_ring=jar_ring()); P.update({'sleeve_'+n: sleeve(n) for n in IT}); return P, T
def build(h=.9):
    P, T = parts(h); return P['body']+P['jar_ring']+add([P['sleeve_'+n] for n in IT])+P['lid']+P['key']+P['lid2']+P['key2']+P['lid3']+P['key3'], add(T.values()), {}
import shapely.affinity
GRAMS = 430.0  # everything that stays on the station: 443 g for the one-colour slice, less brims, caps and margin
if __name__ == '__main__':
    P, T = parts(float(sys.argv[2]) if len(sys.argv) > 2 else .9); os.makedirs(sys.argv[1], exist_ok=True)
    for n, q in {**P, 'letters': add(T.values())}.items(): t = st.tm(q); t.export(f'{sys.argv[1]}/{n.replace(" ", "_")}.stl'); print(n, np.round(t.extents, 1), 'bodies', len(q.decompose()), 'cm3', round(q.volume()/1000, 1), t.is_watertight, len(t.faces), flush=True)
    print('steel room ml', [round(room(k).volume()/1000) for k in ROOMS], 'feet', np.round(feet()).tolist(), 'outline', np.round(base().bounds, 1)); print({n: [round(v, 1) for v in word2d(n).bounds] for n in AT})
