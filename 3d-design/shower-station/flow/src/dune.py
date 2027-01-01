"""The dune: one smooth body along the wall.  Shaped as a distance field, so every join is a true blend; the seats are then cut to exact size.
Printed on its flat back, so pegs point straight up and the front needs no supports."""
import sys; from flow import *; from skimage.measure import marching_cubes; from shapely import affinity as Af
GAP = 1.0
#      name           kind     x      y     floor
W = [('Shampoo', 'big', 0.0, -39.0, 0.0), ('Conditioner', 'big', 124.0, -39.0, 7.0), ('Body wash', 'med', 230.0, -44.0, 19.0), ('Face cleanser', 'small', 307.0, -45.0, 32.0)]
half = dict(big=50.0, med=34.5, small=19.5); hdep = dict(big=27.5, med=34.5, small=19.5)
CH = dict(x=392.0, y=-40.0, hi=276.0); HOOK = dict(hair=(62.0, -46.0), body=(226.0, -32.0)); HY = dict(hair=-52, body=-40)
from scipy.interpolate import CubicSpline
def line(*kv): k, v = zip(*kv); f = PchipInterpolator(k, v, extrapolate=True); q = np.linspace(-120, 480, 1201); from scipy.ndimage import gaussian_filter1d as gf; return PchipInterpolator(q, gf(f(np.clip(q, k[0], k[-1])), 26, mode='nearest'))
lip = line((-70, 30), (0, 34), (124, 44), (230, 57), (307, 63), (350, 41), (392, 20), (450, 18))                 # top of the front
bot = line((-70, -4), (0, -7), (124, -1), (230, 10), (307, 16), (392, 2), (450, 0))                           # underside of the ledge
dep = line((-70, 62), (0, 74), (124, 76), (215, 84), (240, 84), (307, 73), (392, 54), (450, 44))                 # how far it stands off the tiles
bak = line((-70, 52), (0, 74), (124, 92), (230, 108), (307, 90), (350, 44), (392, 18), (450, 12))               # crest behind the bottles
low = line((-70, -34), (0, -58), (62, -70), (124, -73), (226, -62), (307, -40), (392, -18), (450, -8))            # bottom edge on the tiles
def smin(a, b, k): h = np.clip(k-np.abs(a-b), 0, None)/k; return np.minimum(a, b)-h*h*h*k/6
def smax(a, b, k): return -smin(-a, -b, k)
def rbox(y, z, y0, y1, z0, z1, r, e=16.0):
    sa = lambda q, m, h: np.sqrt((q-m)**2+e*e)-np.sqrt((h-r)**2+e*e)                                              # rounded so no crease shows where the ends taper
    a = sa(y, (y0+y1)/2, (y1-y0)/2); b = sa(z, (z0+z1)/2, (z1-z0)/2); return np.hypot(np.maximum(a, 0), np.maximum(b, 0))+np.minimum(smax(a, b, 34.0), 0)-r
def seg(X, Y, Z, p, q, r0, r1): p, q = np.array(p, float), np.array(q, float); d = q-p; t = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1]+(Z-p[2])*d[2])/(d@d), 0, 1); return np.sqrt((X-p[0]-t*d[0])**2+(Y-p[1]-t*d[1])**2+(Z-p[2]-t*d[2])**2)-(r0+(r1-r0)*t)
def oct_(kind, g):                                                                                                # seat outline: exact at back, sides and front, corners cut at 45 so it prints on its back unsupported
    q = oval(kind, g); x0, y0, x1, y1 = q.bounds; c = shapely.convex_hull(unary_union([q, Af.scale(q, 1, 1)])); r = y1; t = r*np.tan(np.pi/8); s = x1-r; front = Polygon([(-x1, 0), (-x1, -t), (-s-t, -r), (s+t, -r), (x1, -t), (x1, 0)]); return unary_union([q, front])
def oval_sd(kind, X, Y, g):
    a = (22.5 if kind == 'big' else 0); r = hdep[kind]+g; dx = np.maximum(np.abs(X)-a, 0); return np.hypot(dx, Y)-r
def field(h):
    xs, ys, zs = np.arange(-84, 446, h, np.float32), np.arange(-104, 3*h, h, np.float32), np.arange(-92, 288, h, np.float32); X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij', sparse=False)
    g = lambda f: f(xs).astype(np.float32)[:, None, None]; L, B, D, K, S = map(g, (lip, bot, dep, bak, low))
    F = rbox(Y, Z, -D, 60, B, L, np.minimum(22.0, (L-B)/2-3)); back = rbox(Y, Z, -15.0, 60, S, K, 11.0); F = smin(F, back, 78.0)
    for n, k, x, y, z in W: F = smin(F, smax(oval_sd(k, X-x, Y-y, GAP+7.0), np.sqrt((Z-(z+16))**2+64)-24, 26.0), 34.0)       # a soft swell round each bottle
    end = lambda e, s, k: smax(F, (X-e)*s, k)
    q = ((np.abs(X-179)/268)**3.6+(np.abs(Y)/116)**3.6+(np.abs(Z-2-.05*X)/118)**3.6)**(1/3.6); F = smax(F, (q-1)*110, 44.0)          # one big soft pebble trims the ends
    # post for the mitt: a standing stone with a hole worn through it
    c = CH; u = X-c['x']; zc0, zc1 = 24.0, c['hi']-33; w = np.clip((Z-zc0)/(zc1-zc0), 0, 1); hw = 33.0; q = np.hypot(u, Z-np.clip(Z, zc0, zc1))-(31.0+9.0*(1-w)**2); yy = c['y']+0*w
    st_ = np.hypot(np.maximum(q+9, 0), np.maximum(np.abs(Y-yy)-1.5, 0))+np.minimum(np.maximum(q+9, np.abs(Y-yy)-1.5), 0)-9.0; hole = 13.0-np.hypot(u, Z-np.clip(Z, 84.0, c['hi']-34)); st_ = smax(st_, hole, 12.0); F = smin(F, st_, 36.0)
    # fine ribs like a shell: strongest on the belly, gone before the names and the rim
    t = np.clip((Z-B)/(L-B), -1, 2); m = np.clip((.36-t)/.22, 0, 1)*np.clip((-Y-14)/26, 0, 1)*np.clip((400-X)/70, 0, 1)*np.clip((X+70)/50, 0, 1); m = m*m*(3-2*m); F = F-float(os.environ.get('RIB', 0))*m*(np.abs(np.sin(np.pi*X/7.6))**.8-.5)
    for (x, z), tip, r in ((HOOK['hair'], -69, 7.5), (HOOK['body'], -58, 6.5)): p = smin(seg(X, Y, Z, (x, 6, z-r-3), (x, tip+15, z-r), r+3, r), seg(X, Y, Z, (x, tip+15, z-r), (x, tip, z-r+7), r, r-1.2), 6.0); F = smin(F, p, 30.0)
    S0 = F.copy() if 0 else None
    for n, k, x, y, z in W:
        o = oval_sd(k, X-x, Y-y, GAP); F = smax(F, -np.maximum(o, z-Z), 9.0)                                      # the hollow, with a soft rim
        F = smax(F, -np.maximum(np.maximum(oval_sd(k, X-x, Y-y, -7.0 if k != 'small' else -5.5), Y-y-(6 if k != 'small' else 3)-(1.0 if k != 'small' else .45)*np.minimum(Z-z, 0)), Z-z-3), 5.0)              # and a wide hole under it: water falls straight through
    return xs, ys, zs, F
def mesh(xs, ys, zs, F, iso=0.0):
    P = np.pad(F, 1, constant_values=50.0); v, f, *_ = marching_cubes(P, iso); h = xs[1]-xs[0]; v = (v-1)*h+[xs[0], ys[0], zs[0]]; m = M(m3.Mesh(v.astype(np.float32), f[:, ::-1].astype(np.uint32)))
    if m.volume() < 0: m = M(m3.Mesh(v.astype(np.float32), f.astype(np.uint32)))
    assert m.status() == m3.Error.NoError, m.status(); return m
def build(h=None):
    h = h or float(os.environ.get('H', 1.25)); G = field(h); wall = mk(box(-900, -900, 900, 0), -500, 900); A = mesh(*G); A = max(A.decompose(), key=lambda q: q.volume()) ^ wall
    A -= U([mk(Af.translate(oct_(k, GAP), x, y), z, z+400) for n, k, x, y, z in W])
    skin = mesh(*G, iso=1.2); T_ = []
    for n, k, x, y, z in W:
        ws = n.split(); cap = 9.2 if len(ws) == 1 or k != 'small' else 6.4; ws = [n] if k != 'small' else ws; zc = float(lip(x))-(23 if k != 'small' else 21); sl = max(0, 1)*np.degrees(np.arctan((lip(x+20)-lip(x-20))/40)); sl = max(sl, 0)
        for i, w_ in enumerate(ws): q = Af.rotate(text(w_, 0, 0, cap), sl, origin=(0, 0)); T_.append(along_y(Af.translate(q, x, zc-cap/2-i*10.5), -130, y))
    return dict(body=A, names=(U(T_) ^ skin)-A)
COL = dict(body='#F1EDE4', names='#4F2C1D'); MITT = ((CH['x'], CH['y'], CH['hi']+5), dict(hw=39.0, hd=17.0)); MOVE = dict(mitt=(0, 0, 92)); cx = 186
VIEWS = dict(front=('full', {'from': [cx, -1750, 130], 'at': [cx, 0, 76], 'fov': 21}, [1500, 1080]), three=('nomitt', {'from': [cx-640, -1240, 420], 'at': [cx+6, -20, 80], 'fov': 26}, [1500, 1080]), bare=('bare', {'from': [cx-560, -1240, 420], 'at': [cx, -20, 52], 'fov': 24}, [1500, 1050]))
if __name__ == '__main__':
    Q = build(); print({k: (np.round(m.bounding_box(), 1).tolist(), round(m.volume()/1000), len(m.decompose())) for k, m in Q.items()})
