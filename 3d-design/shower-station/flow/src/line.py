"""Concept B, one line: a brown ribbon drawn on the wall, white trays that lift off it"""
from flow import *; from shapely import affinity as Af
T = 5.0
#        name           kind   x      y     tray floor (top of the ribbon + 3)
R1, R2 = 262.0, 0.0                                                                    # the two shelf levels
W = [('Shampoo', 'big', -14.0, -45.0, R1+24+5.5), ('Conditioner', 'big', 104.0, -45.0, R1+5.5), ('Body wash', 'med', 34.0, -48.0, R2+5.5), ('Face cleanser', 'small', 108.0, -46.0, R2+26+5.5)]
half = dict(big=50.0, med=34.5, small=19.5)
LOOP = dict(x=240.0, r=34.0, top=250.0)
def track():
    """one line in the plane of the wall (x, z): curl, top shelf, big turn, low shelf, loop for the mitt, tail"""
    L = LOOP; k = R1; a = lambda c, r, t0, t1, n=24, rz=None: [(c[0]+r*np.cos(t), c[1]+(rz or r)*np.sin(t)) for t in np.radians(np.linspace(t0, t1, n))]
    top = a((156, k+18), 18, 75, -90, 40)+[(130, k), (78, k), (60, k)]+[(50, k+3), (44, k+12), (38, k+21), (28, k+24)]+[(0, k+24), (-30, k+24)]
    turn = [(-34+58*np.sign(np.cos(t))*abs(np.cos(t))**.72, (k+24)/2+(k+24)/2*np.sign(np.sin(t))*abs(np.sin(t))**.72) for t in np.radians(np.linspace(92, 268, 80))]
    low = [(10, 0), (40, 0), (66, 0)]+[(74, 3), (79, 13), (84, 23), (93, 26)]+[(110, 26), (128, 26)]+[(144, 23), (158, 10), (170, -2)]+a((L['x']-L['r']-10, 8), 14, -115, -15, 10)[2:]
    loop = [(L['x']-L['r'], 34), (L['x']-L['r'], L['top']-L['r']-10)]+a((L['x'], L['top']-L['r']), L['r'], 180, 0, 40, rz=L['r'])[1:]+[(L['x']+L['r'], 30)]
    tail = a((L['x']+L['r']-56, 14), 56, -4, -90, 30)+[(170, -42), (112, -42), (58, -38), (4, -42)]+a((4, -54), 12, 95, 175, 14)
    p = np.array(top+turn+low+loop+tail, float); q = LineString(p); p = shapely.get_coordinates(shapely.line_interpolate_point(q, np.arange(0, q.length, 1.0)))
    for _ in range(46): p[1:-1] = (p[:-2]+2*p[1:-1]+p[2:])/4
    return Path(p)
CURL = [(112.0, -54.0, 7.5), (4.0, -54.0, 8.0)]                                           # scrolls under the tail: body scrubber, hair scrubber
HOOK = dict(hair=(4.0, CURL[1][1]+10.5), body=(112.0, CURL[0][1]+9.5)); HY = dict(hair=-52, body=-45)
flat = lambda m: m.rotate((90, 0, 0))                                                      # (x, z', y) with w = distance from the tiles
def build():
    R = track(); near = R.near; L = LOOP; parts = []
    sh1, sh2, tu, lo1, lo2 = near((150, R1)), near((-30, R1+24)), near((-92, 140)), near((0, 0)), near((130, 26)); l0, l1, l2 = near((L['x']-L['r'], 60)), near((L['x'], L['top'])), near((L['x']+L['r'], 60)); t0 = near((150, -44))
    hi = key((0, 26), (28, 34), (sh1, 70), ((sh1+sh2)/2, 74), (sh2, 70), (tu, 34), (lo1, 72), ((lo1+lo2)/2, 74), (lo2, 66), (l0, 44), (l1, 42), (l2, 44), (near((232, -40)), 26), (R.L, 24))
    lo = key((0, 0), (lo2+6, 0), (l0-10, 14), (l1, 16), (l2+10, 14), (l2+60, 0), (R.L, 0))
    parts.append(ribbon(R, lo, hi, T, rib=.9, side=1))
    for (x, z, r), e in zip(CURL, (62, 82)):
        c = Path((np.c_[np.cos(a := np.linspace(0, 2*np.pi, 160, endpoint=False)), np.sin(a)]*r+[x, z]).tolist(), closed=True); out = 1 if np.dot(c.N[0], c.P[0]-[x, z]) > 0 else -1
        parts.append(ribbon(c, lambda s: 0*s, lambda s: e+0*s, T-1, rib=.6, side=out)); lip = Path((np.c_[np.cos(a), np.sin(a)]*(r+.5)+[x, z]).tolist(), closed=True); parts.append(ribbon(lip, lambda s: e-6+0*s, lambda s: e+1.5+0*s, 6.5, rib=0, side=out))
    # pebbles: rounded pads that hide behind the bottles, where the glue goes
    peb = [mk(rr_(x-w/2, z-6, x+w/2, z+h, 22), 0, 5) for x, w, z, h in ((-14, 84, R1+24, 96), (104, 84, R1, 96), (34, 56, 0, 110), (112, 46, -76, 40), (4, 46, -62, 26))]
    ar = R.P[(R.s > l2+0) & (R.P[:, 0] > 214)]; stem = [mk(Polygon(ar).buffer(1), 0, 5)]
    rb = flat(U(parts+peb+stem))
    trays, names, slots = [], [], []
    for n, k, x, y, z in W:
        o = 1.0+1.7; ring = Path((shapely.get_coordinates(oval(k, o).segmentize(.8).exterior)[:-1]+[x, y]).tolist(), closed=True); out = 1 if np.dot(ring.N[0], ring.P[0]-[x, y]) > 0 else -1; fy = y-(27.5 if k == 'big' else half[k])-o; sc = near_ = ring.near((x, fy)); yy = np.interp(ring.s, ring.s, ring.P[:, 1]); h0, h1 = dict(big=(21, 34), med=(21, 40), small=(27, 40))[k]
        d = {'Shampoo': 24, 'Conditioner': 28.5, 'Body wash': 24, 'Face cleanser': 17}[n]; ds = lambda s: np.minimum(np.abs(s-sc), ring.L-np.abs(s-sc)); plain = lambda s, w: 1-np.clip((d+4-ds(s))/3, 0, 1)*np.clip((w-z-0)/2, 0, 1)
        trays.append(ribbon(ring, lambda s: z-3+0*s, lambda s: z+h0+(h1-h0)*np.clip((np.interp(s, ring.s, ring.P[:, 1])-fy)/60, 0, 1)**1.3*1.0, 3.4, side=out, plain=plain))
        q = Af.translate(oval(k, o), x, y); r = Af.translate(oval(k, -4), x, y); sl = unary_union([box(x+dx-2.2, y-60, x+dx+2.2, y+60) for dx in np.arange(-44, 45, 11.0)]); trays.append(mk(q, z-3, z)-mk(r.intersection(sl).buffer(-1).buffer(1), z-9, z+3))
        fl = out == -1; lab = lambda t, zz, c: names.append(label(ring, t, sc, zz, side=out, cap=c, flip=ring_flip(ring, sc), T=3.4))
        if k == 'small': lab('Face', z+16.8, 6.4); lab('cleanser', z+7.2, 6.4)
        else: lab(n, z+9.5, 8.4)
    slot = U([along_box(x, y, z) for x, y, z in [(x+dx, -40, z) for n, k, x, y, z in W for dx in ((-33, -11, 11, 33) if k == 'big' else (-11, 11) if k == 'med' else (0,))]])
    global SEP; SEP = {n: (trays[2*i:2*i+2], names[i] if i < 3 else None) for i, (n, *_) in enumerate(W)}
    return dict(ribbon=(rb-slot) ^ mk(box(-900, -900, 900, 0), -500, 900), trays=U(trays), names=U(names))
def along_box(x, y, z): return mk(rr_(x-2.4, -64, x+2.4, -14, 2.3), z-16, z-2.5)
def ring_flip(ring, s): i = np.searchsorted(ring.s, s); return ring.P[min(i+3, len(ring.P)-1), 0] < ring.P[i-3, 0]
def rr_(x0, z0, x1, z1, r): return box(x0+r, z0+r, x1-r, z1-r).buffer(r)
COL = dict(ribbon='#5B3526', trays='#F4F2EE', names='#4F2C1D'); MITT = ((LOOP['x'], -29, LOOP['top']+9), dict(hw=LOOP['r']+9.5, hd=26, spread=12)); cx, cz = 92, 165
VIEWS = dict(front=('full', {'from': [cx, -1900, 240], 'at': [cx, 0, cz-14], 'fov': 20}, [1250, 1500]), three=('nomitt', {'from': [cx-820, -1300, 520], 'at': [cx+0, -20, cz-14], 'fov': 24}, [1250, 1400]), bare=('bare', {'from': [cx+760, -1350, 420], 'at': [cx, -20, cz-10], 'fov': 22}, [1250, 1400]), use=('use', {'from': [-420, -820, 330], 'at': [58, -60, 105], 'fov': 24}, [1250, 1300]))
MOVE = dict(tray=('Body wash', (0, -62, 34)))
if __name__ == '__main__':
    Q = build(); print({k: (m.status(), np.round(m.bounding_box(), 1).tolist(), round(m.volume()/1000), len(m.decompose())) for k, m in Q.items()}); A_ = U(list(Q.values()))
    for n, k, x, y, z in W: b = U(list(bottle(k))).translate((x, y, z)); print(n, 'hits', round((b ^ A_).volume(), 1))
