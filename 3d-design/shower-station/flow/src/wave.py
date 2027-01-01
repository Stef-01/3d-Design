"""Concept A, the wave."""
from flow import *; from shapely import affinity as Af
T = 3.4; GAP = 1.0
#        name           kind    x      y     floor  front  
W = [('Shampoo',       'big',   0.0, -50.0,  58.0, 40.0), ('Conditioner', 'big', 130.0, -50.0, 0.0, 44.0), ('Body wash', 'med', 247.0, -55.0, 84.0, 46.0), ('Face cleanser', 'small', 328.0, -54.0, 30.0, 44.0)]
CH = dict(x=412.0, y=-52.0, a=33.0, b=15.0, lo=-16.0, hi=232.0)
HOOK = dict(hair=(8.0, 28.0), body=(247.0, 52.0))                                   # x, height of the seat
half = dict(big=50.0, med=34.5, small=19.5)
def track():
    """plan of the ribbon: round the front of each well, back to the wall between them"""
    o = GAP+T/2; pts = []; info = []; yb = -21.0
    prev = None
    for n, k, x, y, z, f in W:
        q = oval(k, o); x0, x1 = x-half[k]-o, x+half[k]+o; ring = shapely.get_coordinates(q.exterior); hy = 27.5 if k == 'big' else half[k]; fr = ring[(ring[:, 1] < min(yb-y+.01, hy*.45 if k != 'big' else 99))]; fr = np.unique(np.round(fr, 4), axis=0)
        a = np.arctan2(fr[:, 1]-4, fr[:, 0]); a = np.where(a > np.pi/2, a-2*np.pi, a); fr = fr[np.argsort(a)]+[x, y]                 # left side, front, right side
        if prev is not None: X0, X1 = prev, fr[0, 0]; r = (X1-X0)/2; c = (X0+X1)/2; u = np.radians(np.linspace(172, 8, 24)); pts += [(c+r*np.cos(v), yb+min(r, 13.0)*np.sin(v)) for v in u]
        info.append((len(pts), len(pts)+len(fr))); pts += fr.tolist(); prev = fr[-1, 0]
    x0 = prev; xc = CH['x']-CH['a']; pts += [(x0+3, -19), (x0+9, -9), (x0+18, -8.5), (x0+25, -17), (xc-3.5, -36), (xc-1, -46), (xc-.2, -52)]
    p = np.array(pts); q = LineString(p); p = shapely.get_coordinates(shapely.line_interpolate_point(q, np.arange(0, q.length, 1.0)))
    for _ in range(14): p[1:-1] = (p[:-2]+2*p[1:-1]+p[2:])/4
    return Path(p)
def build():
    R = track(); kt, kb = [], []; lab = []; names = []; floors = []; backs = []; yb = -21.0
    for i, (n, k, x, y, z, f) in enumerate(W):
        q = oval(k, GAP+T/2); fy = y-(27.5 if k == 'big' else half[k])-GAP-T/2; sc = R.near((x, fy)); sl = R.near((x-half[k]-3, y+4)); sr = R.near((x+half[k]+3, y+4)); w = 24 if k == 'big' else 10
        kt += [(sc, z+f)]+([(sl-2, z+f+34)] if i else [])+[(sr+2, z+f+34)]; kb += [(sc-w, z-5), (sc, z-5), (sc+w, z-5), (sl+4, z-5), (sr-4, z-5)]; lab.append((sc, z, n))
    for a_, b_, t, b in ((0, 1, 196.0, 92.0), (1, 2, 214.0, 112.0), (2, 3, 190.0, 112.0)):                       # between the wells: top, and where the opening under it ends
        xa, xb = W[a_][2]+half[W[a_][1]]+3, W[b_][2]-half[W[b_][1]]-3; s0, s1 = R.near((xa, -21)), R.near((xb, -21)); m = (s0+s1)/2; kt += [(m, t), (m-13, t-9), (m+13, t-9)]; kb += [(m, b), (m-13, b-8), (m+13, b-8)]
    kt += [(0, W[0][4]+W[0][5]+34)]; kb += [(0, W[0][4]-5)]
    q = R.near((W[3][2]+half['small']+16, -8.6)); kt += [(q-6, 66), (q+8, 30), (R.L-12, 14), (R.L, 14)]; kb += [(q-6, 10), (q+8, -10), (R.L-12, -16), (R.L, -16)]
    from scipy.ndimage import gaussian_filter1d as gf; q_ = np.arange(0, R.L, .5); hi, lo = [PchipInterpolator(q_, gf(key(*k_)(q_), g_/.5, mode='nearest')) for k_, g_ in ((kt, 9.0), (kb, 4.0))]
    def plain(s, w):                                                                         # the flutes stop for the name
        g = np.ones(np.broadcast(s, w).shape)
        for sc, z, n in lab: L = dict(zip(['Shampoo', 'Conditioner', 'Body wash', 'Face cleanser'], (24, 28.5, 24, 18)))[n]; g = g*(1-np.clip((L+3-np.abs(s-sc))/3, 0, 1)*np.clip(((25 if L != 18 else 33)-(w-z))/3, 0, 1)*np.clip((w-z-4)/3, 0, 1))
        return g
    side = 1; parts = [ribbon(R, lo, hi, T, side=side, plain=plain)]; names = [label(R, n, sc, z+13.5, side, T=T, cap=8.4) for sc, z, n in lab[:3]]+[label(R, t, lab[3][0], lab[3][1]+dz, side, T=T, cap=6.6) for t, dz in (('Face', 23.5), ('cleanser', 12.5))]
    for n, k, x, y, z, f in W:
        q = Af.translate(oval(k, GAP+T-.6), x, y); fl = mk(q, z-5, z-1.4); r = Af.translate(oval(k, -5), x, y); sl = unary_union([box(x+dx-2.2, y-60, x+dx+2.2, y+60) for dx in np.arange(-44, 45, 11.0)]).buffer(0); cut = r.intersection(sl).buffer(-1.0).buffer(1.0); fl -= mk(cut, z-9, z+3)
        rs = Af.translate(oval(k, -3), x, y); pads = U([mk(rs.intersection(box(x+dx-1.2, y-60, x+dx+1.2, y+60)), z-1.6, z) for dx in np.arange(-38.5, 40, 11.0)])       # the bottle stands on thin rails, water falls between them
        bk = Path([(px+x, py+y) for px, py in (lambda c, t: c[c[:, 1] > t][np.argsort(c[c[:, 1] > t][:, 0])])(shapely.get_coordinates(oval(k, GAP+T/2).segmentize(.8).exterior), 20.0 if k == 'big' else half[k]*.2)]); parts += [fl, pads, ribbon(bk, lambda s: z-5+0*s, key((0, z+f+30), (bk.L/2, z+f+44), (bk.L, z+f+30)), T-.8, rib=0)]
        pw = dict(big=60, med=40, small=26)[k]; parts.append(along_y(rr_(x-pw/2, z+2, x+pw/2, z+(102 if k != 'small' else 80), 9), y+(27.5 if k == 'big' else half[k])+2, 0))                    # stand-in for the hidden pad on the tiles
    # chimney: an empty lobe the mitt goes over, on a foot that reaches back to the tiles
    c = CH; ring = Path(shapely.get_coordinates(Af.scale(Point(0, 0).buffer(1, quad_segs=90), c['a'], c['b'])).tolist()[:-1], closed=True); ring.P = ring.P+[c['x'], c['y']]; L = ring.L; ang = lambda s: np.interp(s, ring.s, np.unwrap(np.arctan2(ring.P[:, 1]-c['y'], (ring.P[:, 0]-c['x'])*c['b']/c['a'])))
    out = 1 if np.dot(ring.N[0], ring.P[0]-[c['x'], c['y']]) > 0 else -1; tube = ribbon(ring, lambda s: c['lo']+0*s, lambda s: c['hi']-62*(1-np.sqrt(np.clip(1-(np.abs(np.interp(s, ring.s, ring.P[:, 0])-c['x'])/(c['a']+1.5))**2.4, 0, 1))), T-.4, side=out)
    win = [(c['x'], 34, 208, 20)]; arch = lambda x, a, b, w: LineString([(x, a+w), (x, b-w)]).buffer(w, quad_segs=24)
    for q in win: tube -= along_y(arch(*q), -90, -10)
    foot = hull(along_y(rr_(c['x']-15, c['lo']+2, c['x']+15, 12, 9), -40, -36)+along_y(rr_(c['x']-19, c['lo']-16, c['x']+19, 14, 12), -5, 0)); parts += [tube, foot]
    # hooks: two tiny empty lobes
    hooks = []
    for (x, z), d, dr in ((HOOK['hair'], 82.0, 19), (HOOK['body'], 64.0, 34)):
        r = 11.0; a = np.radians(np.linspace(180, 360, 40)); p = [(x-r, 0)]+[(x-r, -t) for t in np.linspace(2, d-r, 30)]+[(x+r*np.cos(u), -(d-r)+r*np.sin(u)) for u in a[1:-1]]+[(x+r, -t) for t in np.linspace(d-r, 2, 30)]+[(x+r, 0)]; P = Path(p); mid = P.L/2
        hooks.append(ribbon(P, key((0, z-dr), (mid*.5, z-9), (mid, z-4), (mid*1.5, z-9), (P.L, z-dr)), key((0, z+24), (mid*.24, z+4), (mid*.36, z), (mid*.66, z), (mid, z+8), (mid*1.34, z), (mid*1.64, z), (mid*1.76, z+4), (P.L, z+24)), 3.6, rib=.8, side=side)); hooks.append(along_y(rr_(x-17, z-dr-2, x+17, z+30, 10), -4, 0))
    return dict(body=U(parts+hooks) ^ mk(box(-900, -900, 900, 0), -500, 900), names=U(names))
MOVE = dict(mitt=(0, 0, 92))
def rr_(x0, z0, x1, z1, r): return box(x0+r, z0+r, x1-r, z1-r).buffer(r)
if __name__ == '__main__':
    Q = build(); print({k: (m.status(), np.round(m.bounding_box(), 1).tolist(), round(m.volume()/1000), len(m.decompose())) for k, m in Q.items()})
    for n, k, x, y, z, f in W: b = U(list(bottle(k))).translate((x, y, z)); print(n, 'hits', round((b ^ Q['body']).volume(), 1))
HY = dict(hair=-50, body=-38)
COL = dict(body='#F4F2EE', names='#4F2C1D'); MITT = ((CH['x'], CH['y'], CH['hi']+13), dict(hw=CH['a']+5, hd=CH['b']+9)); cx = 200
VIEWS = dict(front=('full', {'from': [cx, -1700, 150], 'at': [cx, 0, 92], 'fov': 19.5}, [1500, 1000]), three=('nomitt', {'from': [cx-760, -1150, 420], 'at': [cx+5, -20, 78], 'fov': 24}, [1500, 1050]), bare=('bare', {'from': [cx+620, -1200, 330], 'at': [cx+5, -20, 85], 'fov': 23}, [1500, 1050]), use=('use', {'from': [CH['x']+250, -820, 330], 'at': [CH['x']-52, -40, 122], 'fov': 30}, [1250, 1300]))
