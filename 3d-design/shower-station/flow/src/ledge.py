"""The smooth ledge, build version.  One soft body along the wall, printed on its flat back.
Shaped as a distance field so every join is a true blend; seats, sockets, names and joints are then cut to exact size.
Everything that faces the front ends at the same height above the bed, so all four names need one colour change.
  python ledge.py      sizes, and the name spacing check"""
import sys; from flow import *; from skimage.measure import marching_cubes; from shapely import affinity as Af
from scipy.ndimage import gaussian_filter1d as gf
RIBS = os.environ.get('RIBS') == '1'                                                        # plain by default (Stefan, Dec 29: smooth, for cleaning); the plain skin runs along the tops of the old ribs
GAP = 1.0; FRONT = -77.5; D = 85.0; BAND = -86.4; NZ = 20.0; CAP = 8.4; UPN = 1.2 if RIBS else .72                       # inside of the front wall, depth of the ribs, depth of the calm band, height of the middle of the names, letter height, how far letters stand out
half = dict(big=50.0, med=34.5, small=19.5); hdep = dict(big=27.5, med=34.5, small=19.5); Y_ = lambda k: FRONT+hdep[k]+GAP
W = [(n, k, x, Y_(k), z) for n, k, x, z in (('Shampoo', 'big', 0.0, 0.0), ('Conditioner', 'big', 124.0, 5.0), ('Body wash', 'med', 230.0, 12.0), ('Face cleanser', 'small', 312.0, 20.0))]
CH = dict(x=397.0, y=-40.0, hi=272.0, cut=66.0, back=-33.0); HOOK = dict(hair=(62.0, -45.0), body=(226.0, -37.0)); HY = dict(hair=-52, body=-40); JOINT = 185.0; PITCH = 6.6; DEEP = 1.3; SKIN = 92.0
def line(*kv): k, v = zip(*kv); f = PchipInterpolator(k, v, extrapolate=True); q = np.linspace(-120, 480, 1201); return PchipInterpolator(q, gf(f(np.clip(q, k[0], k[-1])), 26, mode='nearest'))
lip = line((-70, 47), (0, 52), (124, 52), (230, 54), (312, 56), (355, 38), (397, 22), (450, 18))
bot = line((-70, -8), (0, -11), (124, -8), (230, -2), (312, 4), (397, 0), (450, 0))
bak = line((-70, 50), (0, 66), (124, 78), (230, 87), (312, 76), (355, 44), (397, 22), (450, 14)) if RIBS else line((-70, 50), (0, 66), (124, 78), (230, 84), (290, 78), (318, 66), (340, 44), (360, 34), (397, 22), (450, 14))
low = line((-70, -34), (0, -52), (62, -62), (124, -62), (226, -56), (312, -36), (397, -18), (450, -8))
def smin(a, b, k): h = np.clip(k-np.abs(a-b), 0, None)/k; return np.minimum(a, b)-h*h*h*k/6
def smax(a, b, k): return -smin(-a, -b, k)
def rbox(y, z, y0, y1, z0, z1, r, e=16.0):
    sa = lambda q, m, h: np.sqrt((q-m)**2+e*e)-np.sqrt((h-r)**2+e*e)
    a = sa(y, (y0+y1)/2, (y1-y0)/2); b = sa(z, (z0+z1)/2, (z1-z0)/2); return np.hypot(np.maximum(a, 0), np.maximum(b, 0))+np.minimum(smax(a, b, 34.0), 0)-r
def seg(X, Y, Z, p, q, r0, r1): p, q = np.array(p, float), np.array(q, float); d = q-p; t = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1]+(Z-p[2])*d[2])/(d@d), 0, 1); return np.sqrt((X-p[0]-t*d[0])**2+(Y-p[1]-t*d[1])**2+(Z-p[2]-t*d[2])**2)-(r0+(r1-r0)*t)
def seat(kind, g):
    """seat outline: true to the bottle at the back, sides and front; the front corners are cut at 45 so it prints on its back"""
    q = oval(kind, g); x1 = half[kind]+g; r = hdep[kind]+g; t = r*np.tan(np.pi/8); s = x1-r; return unary_union([q, Polygon([(-x1, 0), (-x1, -t), (-s-t, -r), (s+t, -r), (x1, -t), (x1, 0)])])
def oval_sd(kind, X, Y, g): a = 22.5 if kind == 'big' else 0; return np.hypot(np.maximum(np.abs(X)-a, 0), Y)-(hdep[kind]+g)
DRAIN = dict(big=((-22.0, 16.0), (22.0, 16.0)), med=((0.0, 17.0),), small=((0.0, 9.5),))
def ribs(X, Y, Z, m):
    """fine ribs, even along the body and running straight up from the bed as it prints; at both ends they fan out from one point like a shell. A valley falls on the joint"""
    x0, x1 = NAME['x0']+13, CH['x']+32; x0 = JOINT-PITCH*round((JOINT-x0)/PITCH); x1 = JOINT+PITCH*round((x1-JOINT)/PITCH); R = PITCH*np.array([12, 5])/(np.pi/2); u = np.broadcast_to(X, m.shape).copy(); f = np.ones_like(m)
    for c, s, r in ((x0, -1, R[0]), (x1, 1, R[1])):
        a = s*(X-c); b = np.abs(Z-NZ+(6 if s > 0 else 0)); on_ = np.broadcast_to(a > 0, m.shape); phi = np.arctan2(np.maximum(a, 0), b+1e-6); d = np.hypot(np.maximum(a, 0), b); u = np.where(on_, c+s*r*phi, u); f = np.where(on_, f*np.clip((d-(16 if s < 0 else 9))/12, 0, 1), f)
    return DEEP*m*f*(np.abs(np.sin(np.pi*(u-JOINT)/PITCH))**.8-1)
def drains(X, Y, Z, k, x, y, z):
    """chutes under a seat: the back slopes forward at 45 so water leaves under the front, the front comes to a point so it prints unsupported"""
    yf = FRONT+10.0; yb = y+(14 if k == 'big' else 10 if k == 'med' else 6); sl = 1.0 if k != 'small' else .6; r = []
    for dx, hw in DRAIN[k]: a = np.abs(X-x-dx); r.append(np.maximum(np.maximum(a-hw, yf+.9*np.minimum(Z-z, 0)+np.maximum(a-1.5, 0)-Y), np.maximum(Y-yb-sl*np.minimum(Z-z, 0), Z-z-3)))
    return r
def shape(h, x0=-88.0, x1=450.0, z0=-80.0, z1=276.0):
    xs, ys, zs = [np.arange(a, b, h, dtype=np.float32) for a, b in ((x0, x1), (-94.0, 3*h), (z0, z1))]; X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij', sparse=True); L, B, K, S = [f(xs).astype(np.float32)[:, None, None] for f in (lip, bot, bak, low)]
    F = rbox(Y, Z, -D+1.5 if RIBS else -SKIN, 60, B, L, np.minimum(20.0, (L-B)/2-3)); F = smin(F, rbox(Y, Z, -14.0, 60, S, K, 11.0), 70.0)
    for n, k, x, y, z in W: F = smin(F, smax(oval_sd(k, X-x, Y-y, GAP+6.5), np.sqrt((Z-(z+14))**2+64)-24, 26.0), 30.0)
    q = ((np.abs(X-181.5)/268.5)**3.6+(np.abs(Y)/(118 if RIBS else 124))**3.6+(np.abs(Z-2-.04*X)/112)**3.6)**(1/3.6); F = smax(F, (q-1)*105, 40.0); F = smax(F, -D-Y, 7.0) if RIBS else F
    c = CH; u = X-c['x']; lo, hi = 24.0, c['hi']-31; w = np.clip((Z-lo)/(hi-lo), 0, 1); q = np.hypot(u, Z-np.clip(Z, lo, hi))-(31.0+8.0*(1-w)**2); t = np.abs(Y-c['y'])-1.5; p = np.hypot(np.maximum(q+9, 0), np.maximum(t, 0))+np.minimum(np.maximum(q+9, t), 0)-9.0
    p = smax(p, 13.0-np.hypot(u, Z-np.clip(Z, 90.0, c['hi']-32)), 11.0); F = smin(F, p, 34.0)
    wedge = np.maximum(np.maximum((Z-34+Y)*.7071, np.abs(u)-(35 if RIBS else 25)), np.maximum(-44-Y, np.abs(Z-46)-32)); F = smin(F, wedge, 18.0)                     # the wall side of the post's foot rises at 45, so it prints without supports
    pegs = np.full(F.shape, 99.0, np.float32)
    for (x, z), tip, r in ((HOOK['hair'], -77, 7.8), (HOOK['body'], -60, 7.0)): pegs = np.minimum(pegs, smin(seg(X, Y, Z, (x, 6, z-r-7), (x, tip+11, z-r), r+7, r), seg(X, Y, Z, (x, tip+11, z-r), (x, tip, z-r+4.5), r, r-1.4), 6.0))
    F = smax(smin(F, pegs, 26.0), -D-Y, 5.0) if RIBS else smin(F, pegs, 26.0)
    m = np.ones_like(F)
    for n, k, x, y, z in W: m = np.minimum(m, np.where(Z > z-4, np.clip((oval_sd(k, X-x, Y-y, GAP)-3.0)/3.5, 0, 1), 1))                               # the ribs stop just short of the rims
    for n, k, x, y, z in W:
        for q in drains(X, Y, Z, k, x, y, z): m = np.minimum(m, np.clip((q-1.0)/6, 0, 1))
    m = m*np.clip((-Y+2)/6, .0, 1)*np.clip((pegs-3)/9, 0, 1); F = F-(ribs(X, Y, Z, m) if RIBS else 0)-DEEP*.35
    b = np.hypot(X-np.clip(X, NAME['x0']+13, NAME['x1']-13), Z-NZ)-13.0; F = smin(F, np.maximum(np.maximum(b, BAND-Y), Y+70), 2.0) if RIBS else smax(smin(F, np.maximum(np.maximum(b+3, -SKIN-3-Y), Y+70), 22.0), BAND-.3-Y, 5.0)                     # the calm band for the names, flat, so letters lie on one height
    for n, k, x, y, z in W:
        F = smax(F, -np.maximum(oval_sd(k, X-x, Y-y, GAP-(.8 if RIBS else 1.3)), z+.5-Z), 6.0); pass
        w, z1 = rim(k, x); up = np.maximum(np.abs(X-x)-w, 0)**2/26+np.maximum(Y-FRONT, 0)*.7                                                                # each front rim dips in a soft scoop, with a 45 degree lead-in that guides the bottle
        F = smax(F, np.minimum(.7071*(Z-z1-up+np.minimum(Y-FRONT, 0)), np.minimum(half[k]+14-np.abs(X-x), -45-Y)), 5.0)
        for q in drains(X, Y, Z, k, x, y, z): F = smax(F, -q, 4.0)
    return xs, ys, zs, F
def mesh(xs, ys, zs, F, iso=0.0):
    v, f, *_ = marching_cubes(np.pad(F, 1, constant_values=50.0), iso); h = xs[1]-xs[0]; v = (v-1)*h+[xs[0], ys[0], zs[0]]; m = M(m3.Mesh(v.astype(np.float32), f[:, ::-1].astype(np.uint32)))
    if m.volume() < 0: m = M(m3.Mesh(v.astype(np.float32), f.astype(np.uint32)))
    assert m.status() == m3.Error.NoError, m.status(); return m
def word(n, x): q = text(n, 0, 0, CAP); a = q.bounds; c = text('H', 0, 0, CAP).bounds; return Af.translate(q, x-(a[0]+a[2])/2, NZ-(c[1]+c[3])/2)
NAME = dict(words=[word(n, x) for n, k, x, y, z in W]); NAME['x0'] = NAME['words'][0].bounds[0]-15; NAME['x1'] = NAME['words'][-1].bounds[2]+15
c_ = CH['x']; TENON = lambda g: Polygon([(c_-17-g, CH['back']+g), (c_-17-g, -39.0), (c_-11-g*.5, -45.0-g), (c_+11+g*.5, -45.0-g), (c_+17+g, -39.0), (c_+17+g, CH['back']+g)])
PIN = lambda g: Polygon([(-3-g, -1.8), (-1.8, -3-g), (1.8, -3-g), (3+g, -1.8), (3+g, 1.8), (1.8, 3+g), (-1.8, 3+g), (-3-g, 1.8)]); PINS = ((-60.0, 20.0), (-11.0, 58.0), (-11.0, -38.0)); alongx = lambda q, a, b: mk(q, a, b).rotate((0, 90, 0))      # eight-sided pins line the halves up
SCREW = [(0.0, 53.0), (124.0, 60.0), (230.0, 72.0), (312.0, 65.0 if RIBS else 60.0)]; FEET = [(-50, 20), (0, -30), (62, 58), (124, -38), (172, 24), (230, -38), (274, 58), (312, -18), (413, 6)]
BEADS = []; _x = -76.0                                                                    # upright glue lines, 12 wide with at least 6 between them so water runs out, clear of the feet and screw holes
while _x < 440:
    _c = [c for c, _ in SCREW+FEET if abs(c-_x) < 12]
    if _c: _x = max(_c)+12.0; continue
    if not 176 < _x < 194: BEADS.append(_x); _x += 18.0
    else: _x = 194.0
def bead(x): q = np.array([x-6, x, x+6]); return float(low(q).max())+(7 if RIBS else 4.5), float(bak(q).min())-(7 if RIBS else 4.5)                                                           # each glue line stops short of the edges
def snap_out(k, x, y, z):
    """a thin H that props the wide front wall of a seat while it prints, right up to the rim; it stands on a foot one line wide and snaps out afterwards"""
    b, f, t = y+hdep[k]+GAP, FRONT, .45; s = dict(big=11.5, med=5.0)[k]; a, c = z+1.6, float(rim(k, x)[1])-2.2
    H_ = lambda t: unary_union([box(x-s-t, a, x-s+t, c), box(x+s-t, a, x+s+t, c), box(x-s, (a+c)/2-t, x+s, (a+c)/2+t)])                          # the foot is one line wide where it stands, so it snaps off
    return along_y(H_(t), f+.22, b-.72)+along_y(H_(.23), b-.75, b+.1)
def rim(k, x): r_ = hdep[k]+GAP; w = half[k]+GAP-r_+r_*np.tan(np.pi/8); return w, float(min(lip(x-w), lip(x+w), lip(x)))-LEAD                 # half the straight front of a seat, and the height where its lead-in starts
def leadin(A, k, x, z):
    """cuts each front rim dead straight across the flat of its seat, so the printer bridges it cleanly; both ends run out into the soft scoop"""
    w, _ = rim(k, x); e = FRONT+.02; q = (A ^ mk(box(x-w-3, e-.2, x+w+3, e-.1), z+4, z+90)).rotate((90, 0, 0)).project(); P = unary_union([Polygon(p) for p in q.to_polygons()]); P = P if P.centroid.y > 0 else Af.scale(P, 1, -1, origin=(0, 0))
    top = lambda u: P.intersection(LineString([(u, 0), (u, 200)])).bounds[3]; t = min(top(u) for u in np.linspace(x-w, x+w, 41))-1.5; up = {s: float(np.clip(top(x+s*(w+2))-t+.4, .6, 5)) for s in (-1, 1)}; pts = [(e+12, t), (e, t)]+([(e-2.4, t+2.1), (e-5.0, t+2.1), (e-8, t-.6), (e-14, t-.6), (e-14, t+60)] if RIBS else [(e-14, t+14), (e-14, t+60)])+[(e+12, t+60)]
    sec = m3.CrossSection([pts]); sec = sec if sec.area() > 0 else m3.CrossSection([pts[::-1]]); lay = lambda L_: M.extrude(sec, L_).rotate((90, 0, 90))
    def rise(p): d = np.abs(p[:, 0]-x)-w; v = np.clip(d/10, 0, 1); return np.c_[p[:, 0], p[:, 1], p[:, 2]+np.maximum(d, 0)**2/26+np.where(p[:, 0] > x, up[1], up[-1])*v*v*(3-2*v)+np.maximum(p[:, 1]-e, 0)*.7]                                     # past the straight part it runs out into the soft scoop
    side = [lay(16.0).translate((x0, 0, 0)).refine_to_length(1.0).warp_batch(rise) for x0 in (x-w-15.99, x+w-.01)]; reach = mk(box(x-half[k]-GAP-2, -200, x+half[k]+GAP+2, e+11.9), 0, 200)
    return U([lay(2*w).translate((x-w, 0, 0))]+[q ^ reach for q in side])
LEAD = 4.5
def build(h=None, fins=False):
    h = h or float(os.environ.get('H', 1.5)); G = shape(h); F_ = 900.0; A = mesh(*G); A = max(A.decompose(), key=lambda q: q.volume()).simplify(.02) ^ mk(box(-F_, -F_, F_, 0), -F_, F_); zc = CH['cut']
    band = shapely.LineString([(NAME['x0']+13, NZ), (NAME['x1']-13, NZ)]).buffer(13, quad_segs=48); A = (A ^ mk(box(-F_, BAND+1.0, F_, 0), -F_, F_))+along_y(band, BAND, -80) if RIBS else A ^ mk(box(-F_, BAND, F_, 0), -F_, F_)          # the calm band, exactly flat
    A -= U([mk(Af.translate(seat(k, GAP), x, y), z+(0 if RIBS else 1.0), z+400) for n, k, x, y, z in W])
    if not RIBS: A -= U([mk(Af.translate(seat(k, GAP-1+np.sqrt(1-(1-i*.2-.1)**2)), x, y), z+i*.2, z+i*.2+.21) for n, k, x, y, z in W for i in range(5)])       # a 1 mm rounded corner round each seat floor, so nothing collects there; it fits in the play round the bottle
    A -= U([leadin(A, k, x, z) for n, k, x, y, z in W])
    wl = 60 if RIBS else 50; post = (A ^ mk(box(c_-wl, -F_, c_+60, CH['back']), zc, F_)); post = max(post.decompose(), key=lambda q: q.volume())+mk(TENON(0), zc-40, zc+.5)
    A -= mk(box(c_-wl, -F_, c_+60, F_), zc-.0, F_); A = max(A.decompose(), key=lambda q: q.volume())
    drop = Polygon([(c_-4, -34), (c_-4, -38), (c_, -42), (c_+4, -38), (c_+4, -34)]); A -= mk(TENON(.25), zc-41, zc+5)+mk(drop, -60, zc-40)             # socket for the post, with a drain below it
    back = [alongx(PIN(.15), JOINT-12.3, JOINT+12.3).translate((0, y, z)) for y, z in PINS]+[M.cylinder(6, 2.4).rotate((90, 0, 0)).translate((x, .5, z)) for x, z in FEET]
    back += [along_y(box(x-6, bead(x)[0], x+6, bead(x)[1]), -1.0, 1) for x in BEADS if bead(x)[1]-bead(x)[0] > 15]                                                                                   # shallow upright channels show where the glue goes
    if not RIBS:                                                                                 # the screw holes stop 1.6 mm short of the seat, so there's no hole to hold soap; drill through only if you use screws
        cyl = lambda x, z, r0, r1, a, b: M.cylinder(a-b, r0, r1).rotate((90, 0, 0)).translate((x, a, z))
        for (x, z), (n, k, x_, y, z_) in zip(SCREW, W): e = y+hdep[k]+GAP+1.6; back += [cyl(x, z, 2.3, 2.3, 1, max(e, -8))]+([cyl(x, z, 2.3, 4.8, -5.0, -7.6), cyl(x, z, 4.8, 4.8, -7.5, e)] if e < -9 else [])
    for x, z in SCREW if RIBS else (): back += [M.cylinder(90, 2.3).rotate((90, 0, 0)).translate((x, 1, z)), M.cylinder(80, 4.8).rotate((90, 0, 0)).translate((x, -7.5, z)), M.cylinder(2.6, 2.3, 4.8).rotate((90, 0, 0)).translate((x, -5.0, z))]
    A = A-U(back)+(U([snap_out(k, x, y, z) for n, k, x, y, z in W if k != 'small']) if fins else Manifold()); T_ = U([along_y(q, BAND-UPN, BAND+.0) for q in NAME['words']])
    left = max((A ^ mk(box(-F_, -F_, JOINT, F_), -F_, F_)).decompose(), key=lambda q: q.volume()); right = max((A ^ mk(box(JOINT+(.1 if RIBS else 0), -F_, F_, F_), -F_, F_)).decompose(), key=lambda q: q.volume())
    if not RIBS:                                                                                 # a shallow groove inside the joint takes the sealant, so the outer edges close up tight and flush
        q = (right ^ mk(box(JOINT-1, -F_, JOINT+1.5, F_), -F_, F_)).rotate((0, -90, 0)).slice(JOINT+.2); g = q.offset(-3.0, m3.JoinType.Round)-q.offset(-8.0, m3.JoinType.Round); right -= M.extrude(g, .7).translate((0, 0, JOINT-.1)).rotate((0, 90, 0))
    key_ = [alongx(PIN(0), JOINT-12, JOINT+12).translate((0, y, z)) for y, z in PINS]
    return dict(left=left, right=right, post=post, names=T_, keys=U(key_))
COL = dict(left='#F1EDE4', right='#F1EDE4', post='#F1EDE4', names='#4F2C1D', keys='#F1EDE4'); MITT = ((CH['x'], CH['y'], CH['hi']+6), dict(hw=41.5, hd=19.0)); MOVE = dict(mitt=(0, 0, 92)); cx = 180
VIEWS = dict(front=('full', {'from': [cx, -7000, 60], 'at': [cx, 0, 72], 'fov': 5.3}, [1600, 1080]), three=('nomitt', {'from': [cx-640, -1240, 420], 'at': [cx+6, -20, 76], 'fov': 26}, [1500, 1080]))
def names_check():
    b = [q.bounds for q in NAME['words']]; print('name centre minus bottle centre, mm:', [round((q[0]+q[2])/2-w[2], 2) for q, w in zip(b, W)]); print('clear gap between names:', [round(q[0]-p[2], 1) for p, q in zip(b, b[1:])], ' margin to the band ends:', round(b[0][0]-NAME['x0'], 1), round(NAME['x1']-b[-1][2], 1), ' above and below the capitals:', round(13-CAP/2, 1), round(13-CAP/2, 1))
if __name__ == '__main__':
    names_check(); Q = build(); print({k: (np.round(m.bounding_box(), 1).tolist(), round(m.volume()/1000), len(m.decompose()), m.num_tri()) for k, m in Q.items()})
