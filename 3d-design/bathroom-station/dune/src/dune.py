"""Dune: the teeth unit and the shaving unit for the Bambu Lab A2L. Each is one worn, ribbed body that climbs from the pump bottle to one swell. Shaped as a distance field (true blends), then every seat is cut to its exact size. mm; x along, y back, z up.
Parts per unit: BODY with its raised NAMES, a flat SOLE glued under it, lift-out drip MATS. Shaving also has a comb SPRING and magnet PLUGS. Cells under the body are filled with dry sand before the sole goes on.
Change a size in SPEC, seats() or ../../src/bath.py ITEMS, then run one_file.py."""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flow import *
from skimage.measure import marching_cubes, find_contours
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, distance_transform_edt, binary_opening
from scipy.spatial import cKDTree
TL = np.tan(np.radians(8)); ZF = 12.0; ZM = ZF+4.2; H_ = float(os.environ.get('GRID', 1.0)); CAP = 7.0; ZN = 9.0; BAND = 18.0
RIB, PITCH = float(os.environ.get('RIB', 1.1)), 4.8; SOLE = 2.0; LABELS = False                             # Stefan, Dec 28: no labels on any of the bathroom station
MAG = dict(d=10.0, h=3.0)                                                      # 10 x 3 mm neodymium discs
sm = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
def smax(a, b, k): return -smin(-a, -b, k)
def cr(x, xs, ys): return PchipInterpolator(xs, ys, extrapolate=True)(x)
X_ = dict(soap=41, can=109, clips=188, comb=159, blade=204, razor=263, br=(24, 56), brush=40, floss=97, paste=145, mouth=204)
SPEC = dict(
  shave=dict(L=(0, 312), crest=([-10, 0, 40, 84, 112, 150, 188, 220, 246, 263, 281, 300, 314], [46, 52, 64, 74, 82, 98, 122, 152, 182, 191, 183, 134, 92]), yc=([0, 120, 200, 248, 312], [26, 26, 20, 0, 0]),
    hole=(263, 102, 21, 53), low=[('Hand soap', 'soap'), ('Shaving cream', 'can'), ('Clippers', 'clips'), ('Razor', 'razor')], high=[('Comb', 'comb'), ('Straight razor', 'blade')], zhigh=60.0),
  teeth=dict(L=(0, 243), crest=([-8, 6, 22, 40, 66, 97, 128, 162, 204, 243, 253], [92, 118, 140, 146, 136, 114, 97, 82, 66, 52, 46]), yc=([0, 38, 80, 106, 145, 174, 206, 243], [16, 14, 14, 4, -16, 6, 26, 26]),
    hole=(40, 78, 22, 42), low=[('Brushes', 'brush'), ('Floss', 'floss'), ('Toothpaste', 'paste'), ('Mouthwash', 'mouth')], high=[], zhigh=0))
def names(u): s = SPEC[u]; return [] if not LABELS else [(w, X_[k], ZN) for w, k in s['low']]+[(w, X_[k], s['zhigh']) for w, k in s['high']]
def outline(u):
    """a long pebble: slow curves only"""
    a, b = SPEC[u]['L']; c = (a+b)/2; h = (b-a)/2; t = np.linspace(0, 2*np.pi, 721)[:-1]; n = np.where(np.sin(t) < 0, 6.0, 4.4); X = np.sign(np.cos(t))*np.abs(np.cos(t))**(2/n)*h+c; Y = np.sign(np.sin(t))*np.abs(np.sin(t))**(2/n); bulge = 3*np.sin((X-a)/(b-a)*2*np.pi+(0 if u == 'shave' else np.pi))
    return Polygon(np.c_[X, np.where(Y > 0, Y*50, Y*(57+bulge))])
def fan(O, a, b, x, y):
    """rib number at every (x, y): straight front to back along the middle, fanning round both ends, an even step along the outline all the way round"""
    R = 52.0; yc = -3.5; ring = shapely.orient_polygons(O, exterior_cw=False).exterior; q = np.array(ring.segmentize(.4).coords)[:-1]; XX, YY = np.meshgrid(x, y, indexing='ij'); p = (XX/PITCH).astype(np.float64); r = np.full(XX.shape, 99.)
    for xe, sg in ((a+R, -1), (b-R, 1)):
        m = (q[:, 0]-xe)*sg > 0; e = q[m]; th = np.arctan2(e[:, 1]-yc, (e[:, 0]-xe)*sg); o = np.argsort(th); e, th = e[o], th[o]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(e, axis=0).T))]; n = round(s[-1]/PITCH); w = (XX-xe)*sg > 0; t = np.arctan2(YY-yc, (XX-xe)*sg)
        p = np.where(w, xe/PITCH+np.interp(t, th, s/s[-1]*n), p); r = np.where(w, np.minimum(r, np.hypot(XX-xe, YY-yc)), np.minimum(r, np.hypot(np.abs(XX-xe), YY-yc)+np.abs(XX-xe)*3))
    return p.astype(np.float32), r.astype(np.float32)
def rbox(x, z, x0, z0, x1, z1, r): dx, dz = np.abs(x-(x0+x1)/2)-(x1-x0)/2+r, np.abs(z-(z0+z1)/2)-(z1-z0)/2+r; return np.hypot(np.maximum(dx, 0), np.maximum(dz, 0))+np.minimum(np.maximum(dx, dz), 0)-r
def patch(u):
    """smooth panel for the upper names: the same margin all round them"""
    N = [n for n in names(u) if n[2] != ZN]
    if not N: return None
    b = unary_union([text(w, x, z, CAP) for w, x, z in N]).bounds; return (b[0]-11, 15, b[2]+12, N[0][2]+CAP/2+9)          # the whole wall behind the clippers is calm: 9 mm clear above the names, and clear below, down to the clippers
def field(u, h=H_):
    s = SPEC[u]; O = outline(u); a, b = s['L']; x = np.arange(a-6, b+6+h, h, dtype=np.float32); y = np.arange(-66, 56+h, h, dtype=np.float32); z = np.arange(-4, max(s['crest'][1])+6, h, dtype=np.float32)
    XX, YY = np.meshgrid(x, y, indexing='ij'); pts = shapely.points(XX.ravel(), YY.ravel()); shapely.prepare(O); ins = shapely.contains(O, pts).reshape(XX.shape); ring = np.array(O.exterior.segmentize(.4).coords); d2 = cKDTree(ring).query(np.c_[XX.ravel(), YY.ravel()])[0].reshape(XX.shape); d2 = np.where(ins, -d2, d2).astype(np.float32)
    cre = cr(x, *s['crest']); yc = cr(x, *s['yc']); lip = 26.0; t = np.clip((y[None, :]+51)/(yc[:, None]+51), 0, 1); g = .35*sm(t)+.65*sm(t)**1.9; H = lip+(cre[:, None]-lip)*g; H = gaussian_filter(H, 3.0/h).astype(np.float32)
    gx, gy = np.gradient(H, h); sl = np.sqrt(1+np.minimum(gx**2+gy**2, 9)); Z = z[None, None, :]; top = (Z-H[:, :, None])/sl[:, :, None]; side = d2[:, :, None]+3.2*np.exp(-np.maximum(Z, 0)/5.5)+np.maximum(0, Z-40)*.02
    F = smax(side, top, 13.0); X, Y = x[:, None, None], y[None, :, None]
    M = None
    if RIB:
        p, r = fan(O, a, b, x, y); amp = RIB*sm((r-14)/22)*(.5-.5*np.cos(2*np.pi*p)); zb = BAND-26*sm((y+40)/30); low = sm((Z-zb[None, :, None])/3.0); M = low if LABELS else np.ones_like(low)
        if patch(u): M = M*np.maximum(sm(rbox(X, Z, *patch(u), 7.0)/3.0+.0), (Y > 6))
        if u == 'shave': M = M*np.maximum(sm((np.abs(X-X_['razor'])-15)/12), sm((158-Z)/14))          # calm round the razor's rest
        M = (amp[:, :, None]*M).astype(np.float32)
    F0 = F
    hx, hz, rx, rz = s['hole']; up = np.clip((Z-hz)/rz, 0, 1.3); rx_ = rx*(1-.88*np.minimum(up, 1.05)**1.5); q = (np.abs((X-hx)/rx_)**2.3+np.abs((Z-hz)/rz)**2.3)**(1/2.3); hole = (q-1)*rx*.95; flare = -.0045*np.maximum(0, np.abs(Y-26)-6)**2; F = smax(F, -(hole+np.maximum(flare, -7)), 9.0)
    return F, x, y, z, F0, M
def solid(F, x, y, z, cut0=False):
    F = np.where(np.abs(F) < 2e-3, 2e-3, F); F = F.copy(); F[[0, -1]] = 9; F[:, [0, -1]] = 9; F[:, :, [0, -1]] = 9; v, f, _, _ = marching_cubes(F.astype(np.float32), 0, allow_degenerate=False); h = float(x[1]-x[0]); v = v*h+[x[0], y[0], z[0]]
    for g in (f, f[:, ::-1]):
        q = m3.Mesh(v.astype(np.float32), np.ascontiguousarray(g).astype(np.uint32)); q.merge(); m = Manifold(q)
        if m.volume() > 0: m = max(m.decompose(), key=lambda q: q.volume()); return m.trim_by_plane((0, 0, 1), 0)
def sdf2(poly, x, y):
    X, Y = np.meshgrid(x, y, indexing='ij'); p = shapely.points(X.ravel(), Y.ravel()); d = shapely.distance(p, poly.exterior).reshape(X.shape); shapely.prepare(poly); return np.where(shapely.contains(poly, p).reshape(X.shape), -d, d).astype(np.float32)
def press(F, x, y, z, poly, at, z0, lean=0.0, k=6.0, extra=.35):
    """press a seat into the body with a soft rim. poly in its own frame, at = (x, y) at height z0"""
    b = poly.bounds; h = float(x[1]-x[0]); i0, i1 = np.searchsorted(x, [at[0]+b[0]-16, at[0]+b[2]+16]); xs = x[i0:i1]; yy = np.arange(b[1]-30, b[3]+30, h); P = sdf2(poly, xs-at[0], yy); out = F
    for i, zz in enumerate(z):
        if zz < z0-3: continue
        sh = at[1]+(zz-z0)*lean; col = np.clip((y-sh-yy[0])/h, 0, len(yy)-1.001); j = col.astype(int); f = col-j; d = P[:, j]*(1-f)+P[:, j+1]*f; d = d+extra
        if zz < z0+1: d = np.maximum(d, (z0-zz))
        out[i0:i1, :, i] = smax(out[i0:i1, :, i], -d, k)
    return out
def prism(poly, at, z0, lean, z1=230): return mk(poly, 0, z1-z0).transform(np.array([[1, 0, 0, at[0]], [0, 1, lean, at[1]], [0, 0, 1, z0]], float))
RY, REST, SLOT = 26.4, 178.0, 6.4                                                         # razor: back of its rest, height of its rest
def seats(u):
    """name -> (plan, (x, y) at its floor, floor height, lean, rim softness)"""
    ell_ = lambda a, b: aff.scale(Point(0, 0).buffer(1, quad_segs=48), a, b); pump = Point(0, 0).buffer(32.4, quad_segs=64)
    if u == 'shave':
        return dict(soap=(pump, (X_['soap'], 1), ZF, 0, 7), can=(bath.can_plan(55), (X_['can'], 22.5), ZF, TL, 7), comb=(rrect(-22, -7.0, 22, 0, 1.4, 12), (X_['comb'], 26.0), ZF, TL, 4), blade=(rrect(-15.5, -13.0, 15.5, 0, 3, 16), (X_['blade'], 26.0), ZF, TL, 4),
                    clips=(rrect(-46, -22, 46, 22, 14, 32), (X_['clips'], -20.5), 27, 0, 12), drip=(ell_(18.5, 21), (X_['razor'], -13), ZF, 0, 9), rest=(rrect(-10.6, -13.4, 10.6, 0, 4, 16), (X_['razor'], RY), REST, 0, 3))
    return dict(mouth=(pump, (X_['mouth'], 1), ZF, 0, 7), paste=(bath.paste_plan(), (X_['paste'], 23.0), ZF, TL, 6), floss=(rrect(-29.5, -18.6, 29.5, 0, 6, 16), (X_['floss'], -27.0), 18.0, TL, 6), drip=(ell_(27, 22), (X_['brush'], -12.5), ZF, 0, 9))
SHARP = ('soap', 'can', 'mouth', 'paste', 'comb', 'blade', 'floss', 'rest')
KEY = dict(slit=65.0, gap=1.5, w=11.4, h=11.0, end=4.5, head=12.5)              # toothpaste key: slit long enough for the flat end of a 40 mm tube
KLEAN, KPOS = np.radians(22), (X_['floss'], 21.0, 116.5)                        # its channel runs down and out through the back; KPOS = where the head's middle rests
def key():
    """a pebble on a stem with a slit: hook the flat end of the tube in, turn the pebble, leave it on. Drawn lying down as it prints: x along it, head at x=0"""
    k = KEY; L = k['head']+k['end']+k['slit']+k['end']; stem = rrect(4, -k['w']/2, L, k['w']/2, 3.0, 24); slit = rrect(k['head']+k['end'], -k['gap']/2, k['head']+k['end']+k['slit'], k['gap']/2, k['gap']/2-.01, 12)
    neck = unary_union([Point(0, 0).buffer(k['head'], quad_segs=64), stem]).buffer(5, quad_segs=24).buffer(-5, quad_segs=24); body = lambda q, r0, r1: stack(lambda z: q.buffer(-(r0-z)*.8), 0, r0, 5)+mk(q, r0-.01, k['h']-r1)+stack(lambda z: q.buffer(-(r1-(max(0, r1*r1-(z-k['h']+r1)**2))**.5)), k['h']-r1-.01, k['h'], 12)
    easy = stack(lambda z: slit.buffer(1.2-z), 0, 1.2, 4)+mk(slit, -1, 20)+stack(lambda z: slit.buffer(z-k['h']+1.6), k['h']-1.6, k['h']+.01, 5); return body(neck, 1.4, 4.0)-easy
def docked(m):
    """the key in its channel: stem down and back, flat side to the back"""
    c, s_ = np.cos(KLEAN), np.sin(KLEAN); m = m.translate((0, 0, -KEY['h']/2)); ax = np.array([0, s_, -c]); up = np.array([0, -c, -s_]); sd = np.cross(up, ax); return m.transform(np.array([[ax[i], sd[i], up[i], KPOS[i]] for i in range(3)], float))
def shape(u):
    F, x, y, z, F0, M = field(u); S = seats(u); cut = []; X, Y, Z = x[:, None, None], y[None, :, None], z[None, None, :]
    for n, (p, at, z0, ln, k) in S.items(): F = press(F, x, y, z, p, at, z0, ln, k); cut.append(prism(p, at, z0, ln) if n in SHARP else Manifold())
    if u == 'shave':
        rx = X_['razor']; ys = 24.6; d = np.maximum(np.maximum(np.abs(X-rx)-SLOT, Y-(ys+1.2)), 144-Z); F = smax(F, -(d+.3), 4.0); cut.append(mk(rrect(rx-SLOT, -90, rx+SLOT, ys+1.2, 2.5, 16), 144, 230))
        for k, w in (('comb', 14.0), ('blade', 9.0)):                          # openings low in the back: air, light and a cloth reach the bottom of both slots
            xc = X_[k]; uz = (Z-27.0)/np.where(Z > 27, 21.0, 13.0); wx = w*(1-.88*np.clip(uz, 0, 1.05)**1.5); q = ((np.abs((X-xc)/wx)**2.6+np.abs(uz)**2.6)**(1/2.6)-1)*w*.95; q = np.maximum(q, 21-Y); F = smax(F, -q, 5.0)
    else:
        for bx in X_['br']: g = bath.round_plan(16); F = press(F, x, y, z, g.union(box(-8.8, -70, 8.8, -10)), (bx, 10.0+(100-ZM)*TL), 100, TL, 6.0)
    if u == 'teeth':                                                           # the key's own place: a channel right through to the back, and a dish for its head
        c, s_ = np.cos(KLEAN), np.sin(KLEAN); dy, dz = Y-KPOS[1], Z-KPOS[2]; al = dy*s_-dz*c; ac = dy*c+dz*s_; q1 = np.maximum(np.abs(X-KPOS[0])-KEY['w']/2-.7, np.abs(ac)-KEY['h']/2-.7); hd = np.sqrt((X-KPOS[0])**2+al**2)-KEY['head']-.8; hd = np.maximum(hd, np.abs(ac)-KEY['h']/2-.8); hd = np.where(al > -30, hd, 9); F = smax(F, -np.minimum(q1, hd), 5.0)
        ch = rrect(-KEY['w']/2-.6, -KEY['h']/2-.6, KEY['w']/2+.6, KEY['h']/2+.6, 3, 16); cut.append(mk(ch, 0, 95).transform(np.array([[1, 0, 0, KPOS[0]], [0, c, s_, KPOS[1]], [0, s_, -c, KPOS[2]]], float)))
    for (px, py, pz), rr in ([((141, -34, 45), 17)] if u == 'shave' else [((174, -20, 88), 17)]): F = smax(F, -(np.sqrt((X-px)**2+((Y-py)*.7)**2+(Z-pz)**2)-rr), 9.0)          # wears down the thin ridge between two hollows
    if M is not None: F = F+M*(1-sm((F-F0)/.95))                                # the ribs die away softly before every rim, so rims, seats and drip areas stay smooth
    return F, x, y, z, cut, S
def cells(u, F, x, y, z, S, t=3.0, step=(21.4, 50.0), w=2.6, zmax=78.0):
    """upright rooms inside the body, open underneath, flat bridged roofs; filled with dry sand. -> [(plan, roof height)]"""
    h = float(x[1]-x[0]); sol = F < 0; k0 = int(np.searchsorted(z, .5)); s2 = np.concatenate([np.repeat(sol[:, :, k0:k0+1], 12, 2), sol[:, :, k0:]], 2); D = distance_transform_edt(s2, sampling=h)[:, :, 12:] > t+.3; zz = z[k0:]
    if u == 'shave':                                                           # keep the two magnet posts solid
        XX, YY = np.meshgrid(x, y, indexing='ij')
        for mx, my in CLIPMAG: D[np.hypot(XX-mx, YY-my) < 8.2] = False
    run = np.where(D.all(2), D.shape[2], np.argmin(D, 2)); T = np.minimum(run*h, zmax); out = []; a, b = SPEC[u]['L']; nx = round((b-a-6)/step[0]); ny = round(100/step[1]); xs = np.linspace(a+3, b-3, nx+1); ys = np.linspace(-54, 47, ny+1)
    for i in range(nx):
        for j in range(ny):
            m = (x > xs[i]+w/2) & (x < xs[i+1]-w/2); n = (y > ys[j]+w/2) & (y < ys[j+1]-w/2); q = T[np.ix_(m, n)]; best = (0, 0)
            for zt in np.arange(6, zmax+1, 1.0): A = (q >= zt).sum()*h*h; best = max(best, (A*zt, zt))
            if best[0] < 700: continue
            g = np.zeros(T.shape); g[np.ix_(m, n)] = q >= best[1]; g = binary_opening(g, iterations=max(1, int(2.5/h))); g = gaussian_filter(g.astype(float), 1.0/h)
            for c in find_contours(g, .5):
                p = Polygon(c*h+[x[0], y[0]]).buffer(0).simplify(.08)
                if p.area > 90: out.append((p, round(best[1]/.2)*.2))
    return out
CLIPMAG = [(X_['clips']-17, -18.0), (X_['clips']+17, -18.0)]
def letters(u, F, x, y, z):
    """names stand .9 proud and go .8 deep; undersides step in, so they need no support"""
    if not names(u): return Manifold()
    sk = lambda o: solid(F-o, x, y, z); core = sk(-.8); out = []; one = [(aff.translate(g, 0, 0), g.bounds) for n, cx, cz in names(u) for g in getattr(text(n, cx, cz, CAP), 'geoms', [text(n, cx, cz, CAP)])]; face = []
    for g, b in one:                                                           # where the front surface lies behind this letter
        i = int(round(((b[0]+b[2])/2-x[0])/(x[1]-x[0]))); k = int(round(((b[1]+b[3])/2-z[0])/(z[1]-z[0]))); face.append(float(y[np.argmax(F[i, :, k] < 0)]))
    for o, up in ((.3, 0), (.6, .3), (.9, .55)): out.append((add([mk(g if not up else g.intersection(aff.translate(g, 0, up)), 0, 11).transform(np.array([[1, 0, 0, 0], [0, 0, -1, f+6], [0, 1, 0, 0]], float)) for (g, _), f in zip(one, face)]) ^ sk(o))-core)
    return add([q for q in add(out).decompose() if q.volume() > .1])
def mats(S):
    out = {}
    for n, (p, at, z0, ln, k) in S.items():
        if n in ('soap', 'can', 'mouth', 'drip', 'paste'): out[n] = grid(aff.translate(p, *at).buffer(-1.2), z0)
    return out
def grid(p, z0):
    c = p.centroid; bars = unary_union([box(c.x-99, c.y+i*5.4-1.3, c.x+99, c.y+i*5.4+1.3) for i in range(-12, 13)]).intersection(p); legs = unary_union([box(c.x+j*22-1.3, c.y-99, c.x+j*22+1.3, c.y+99) for j in (-1, 0, 1)]).intersection(p).buffer(-.6).buffer(.6)
    g = unary_union([bars, p.difference(p.buffer(-2.2))]); return mk(g, z0+1.4, z0+3.72)+mk(g.buffer(-.35), z0+3.7, z0+4.2)+mk(legs, z0, z0+1.6)
def sole(u, C_):
    p = outline(u).buffer(-3.2-1.2); m = mk(p, 0, SOLE); big = sorted([c for c in C_ if c[0].area > 350], key=lambda c: c[0].centroid.x); pegs = [big[0][0], big[-1][0]]
    for q in pegs: b = q.buffer(-.35).buffer(-2).buffer(2); m += mk(b.difference(b.buffer(-1.6)), SOLE-.01, SOLE+4)
    return m.translate((0, 0, -SOLE))
def spring(side=1, press=None):
    """comb spring: a flat foot the comb stands on and a bowed leaf that presses it against the back. Drawn in the slot's own lean; printed on its side, so every bend runs along the printed lines"""
    t = .84; h = 46.0; gap = 2.2 if press is None else press; s = np.linspace(0, 1, 40); zc = 1.6+s*h; off = lambda q: 7.0-t-q-.05; bow = off(gap)*np.sin(np.pi*np.minimum(s/.72, 1)*.5)**2*np.where(s < .72, 1, np.cos((s-.72)/.28*np.pi/2*.93)**1)
    line = LineString(np.c_[-7.0+.05+t/2+bow, zc]).buffer(t/2, cap_style=1); foot = box(-6.95, 0, -.25, 1.6); g = unary_union([line, foot, box(-6.95, 0, -6.95+t, 2.4)]).buffer(.5).buffer(-.5); m = mk(g, -21.8, 21.8)        # profile in (y, z), 43.6 long
    m = m.transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float)) ^ mk(rrect(-21.85, -6.95, 21.85, -.1, 1.4, 12), -1, 60); sd = 1 if side > 0 else -1
    a, b = sorted((sd*2.3, sd*21.85)); c, e = sorted((sd*21, sd*22.35)); return (m ^ mk(box(a, -9, b, 1), -1, 60))+mk(box(c, -5, e, -2.5), 0, 1.6)                # half the slot each, so they print short and steady; a small nub grips the end of the slot
def in_slot(m): return m.transform(np.array([[1, 0, 0, X_['comb']], [0, 1, TL, 26.0], [0, 0, 1, ZF+.05]], float))
def bore(x0, y0, z0, d, r=MAG['d']/2+.15):
    """round hole with a pointed top, so it prints on its side without support: along +y from y0"""
    a = np.radians(np.r_[np.arange(-225, 46, 6), 45]); q = np.c_[r*np.cos(a), r*np.sin(a)]; q = np.vstack([q, [[0, r*1.4142]]]); return mk(Polygon(q).buffer(0), 0, d).transform(np.array([[1, 0, 0, x0], [0, 0, 1, y0], [0, 1, 0, z0]], float))
def build(u, parts='all'):
    F, x, y, z, cut, S = shape(u); B = solid(F, x, y, z)
    for c in cut: B -= c
    keep = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'rooms_{u}.json')          # the same sand rooms as the file of Dec 28 11:08pm, so its soles and plate 1 still fit
    C_ = [(Polygon(p), h) for p, h in json.load(open(keep))] if os.path.exists(keep) else cells(u, F, x, y, z, S); K = add([mk(p, -1, zt) for p, zt in C_]); P = dict()
    if u == 'teeth': P['key'] = docked(key())
    if u == 'shave':
        zm = 166.0; B -= bore(X_['razor'], 24.6+1.2+.9, zm, 60); P['plug_razor'] = Manifold.cylinder(15.0, 4.95).rotate((-90, 0, 0)).translate((X_['razor'], 24.6+1.2+.9+3.2, zm))
        for i, (mx, my) in enumerate(CLIPMAG): B -= Manifold.cylinder(27-1.4+1, 5.15).translate((mx, my, -1)); P[f'plug_clip{i}'] = Manifold.cylinder(27-1.4-3.2, 4.95).translate((mx, my, 0))
        P['spring'] = in_slot(spring(1))+in_slot(spring(-1))
    B -= K; N = letters(u, F, x, y, z); B -= N; B = max(B.decompose(), key=lambda q: q.volume()).simplify(.012); N = add([q for q in (N-B).decompose() if q.volume() > .1]) if names(u) else N; P.update(body=B, names=N, sole=sole(u, C_)); P.update({'mat_'+k: v-B for k, v in mats(S).items()}); P['_cells'] = C_; return P
