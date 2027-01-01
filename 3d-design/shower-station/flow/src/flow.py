"""Shower station, flow style: tools and two concepts.  Tiles are the plane y = 0, the room is y < 0, z is up, mm.
A 'wave': one fluted ribbon weaves round four wells at four heights; the empty lobes are the hooks and the drying chimney.
B 'one line': a single brown ribbon drawn on the wall carries lift-off trays, loops up to dry the mitt and curls into the hooks."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, shapely, manifold3d as m3
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator, splprep, splev
from station import *; import station as st
M = Manifold; ADD = m3.OpType.Add; U = lambda ms: M.batch_boolean([m for m in ms if m.volume() > 0], ADD)
MED = dict(d=69.0, total=185.0, body=147.0, cap_d=30.0, cap_h=20.0, tip=35.0, travel=14.0)
RIB = dict(a=1.25, p=5.4)
class Path:
    """a smooth line by arc length: point, sideways direction"""
    def __init__(s, pts, closed=False, step=.45):
        p = np.asarray(pts, float); q = LineString(np.vstack([p, p[:1]]) if closed else p); s.L = q.length; n = int(s.L/step); s.s = np.linspace(0, s.L, n+1); P = shapely.get_coordinates(shapely.line_interpolate_point(q, s.s)); s.closed = closed
        T = np.roll(P[:-1], -1, 0)-np.roll(P[:-1], 1, 0) if closed else np.gradient(P, axis=0)
        if closed: T = np.vstack([T, T[:1]])
        k = 7; ker = np.ones(k)/k; TT = np.pad(T, ((k//2, k//2), (0, 0)), mode='wrap' if False else 'edge'); T = np.c_[np.convolve(TT[:, 0], ker, 'valid'), np.convolve(TT[:, 1], ker, 'valid')]; T /= np.linalg.norm(T, axis=1)[:, None]; s.P, s.N = P, np.c_[T[:, 1], -T[:, 0]]          # N points to the right of travel
    def at(s, q): q = np.clip(q, 0, s.L); f = lambda A: np.c_[np.interp(q, s.s, A[:, 0]), np.interp(q, s.s, A[:, 1])]; return f(s.P), f(s.N)
    def near(s, xy): return s.s[np.argmin(np.hypot(*(s.P-np.asarray(xy)).T))]
def smooth(pts, n=900, closed=False, k=3):
    p = np.asarray(pts, float); p = np.vstack([p, p[:1]]) if closed else p; tck, _ = splprep(p.T, s=0, per=closed, k=k); return np.array(splev(np.linspace(0, 1, n), tck)).T[:-1 if closed else None]
def ribbon(path, lo, hi, T=4.0, rib=1.0, side=1, plain=None, ends=True, rim=1.0):
    """wall that follows path, from lo(s) to hi(s), with round flutes on one side and a smooth bead at both edges"""
    S_ = path.s; lo, hi = np.asarray(lo(S_), float)*np.ones_like(S_), np.asarray(hi(S_), float)*np.ones_like(S_); n = max(1, round(path.L/RIB['p'])); ph = np.pi*S_/path.L*n; f = RIB['a']*rib*np.abs(np.sin(ph))**.8
    H = hi-lo; r = T/2+rim*.45; J = []                                                      # section: (offset, height as edge+share, which edge)
    prof = [(-T/2, 0, 4), (-r, 0, 1.6), (-r*.72, 0, .45), (0, 0, 0), (r*.72, 0, .45), (r, 0, 1.6)]
    lv = [(k/9) for k in range(10)]
    V = []
    for a, _, h in prof: V.append((side*a*np.ones_like(S_), lo+h))
    for k in lv: w = lo+3.6+(H-7.2)*k; g = f*(1 if plain is None else plain(S_, w)); V.append((side*(T/2+g), w))
    for a, _, h in [(q, 0, h) for q, _, h in reversed(prof)]: V.append((side*a*np.ones_like(S_), hi-h))
    for k in lv[::-1][1:-1]: V.append((side*-T/2*np.ones_like(S_), lo+4+(H-8)*k))
    O = np.array([v[0] for v in V]).T; W = np.array([v[1] for v in V]).T; n_, j_ = O.shape
    if path.closed: O, W = O[:-1], W[:-1]; n_ -= 1
    P, N = path.P[:n_], path.N[:n_]; X = np.concatenate([(P[:, None, :]+O[:, :, None]*N[:, None, :]), W[:, :, None]], 2).reshape(-1, 3); idx = np.arange(n_*j_).reshape(n_, j_); a = idx if path.closed else idx[:-1]; b = np.roll(idx, -1, 0) if path.closed else idx[1:]
    a2, b2 = np.roll(a, -1, 1), np.roll(b, -1, 1); F = np.vstack([np.c_[a.ravel(), b.ravel(), b2.ravel()], np.c_[a.ravel(), b2.ravel(), a2.ravel()]])
    if not path.closed:
        X = np.vstack([X, X[idx[0]].mean(0), X[idx[-1]].mean(0)]); c0, c1 = len(X)-2, len(X)-1; i0, i1 = idx[0], idx[-1]; F = np.vstack([F, np.c_[np.full(j_, c0), i0, np.roll(i0, -1)], np.c_[np.full(j_, c1), np.roll(i1, -1), i1]])
    m = M(m3.Mesh(X.astype(np.float32), F.astype(np.uint32)))
    if m.volume() < 0: m = M(m3.Mesh(X.astype(np.float32), F[:, ::-1].astype(np.uint32)))
    assert m.status() == m3.Error.NoError, m.status(); return m
def on(path, m, s0, side=1, T=4.0):
    """bend a flat thing (x along the path, y up, z out) onto the wall"""
    m = m.refine_to_length(1.6)
    def w(p): P, N = path.at(s0+p[:, 0]); return np.c_[P+side*(T/2+p[:, 2])[:, None]*N, p[:, 1]]
    m = m.warp_batch(w)
    if m.volume() < 0: g = m.to_mesh(); m = M(m3.Mesh(np.array(g.vert_properties, np.float32)[:, :3], np.array(g.tri_verts, np.uint32)[:, ::-1]))
    return m
def label(path, word, s0, z, side=1, cap=8.4, flip=False, T=4.0, h=1.2):
    k = text(word, 0, 0, cap); k = shapely.affinity.scale(k, -1, 1, origin=(0, 0)) if flip else k; return on(path, mk(k, -.3, h), s0, side, T).translate((0, 0, z))
def key(*kv): kv = sorted(kv); return PchipInterpolator([k for k, _ in kv], [v for _, v in kv], extrapolate=True)
def medicube(press=0.0):
    r, h, H_ = MED['d']/2, MED['body'], MED['total']-press; b = lathe([(0, r-3), (.8, r-1.2), (3, r), (h-3.5, r), (h-1, r-1.2), (h, r-4)]); zc = h+MED['cap_h']
    c = lathe([(h-.2, 15), (zc, 15)]); w = U([M.cylinder(H_-zc-4, 4.0).translate((0, 0, zc-2)), lathe([(zc-.1, 9.5), (zc+4.5, 9.5)]), M.cylinder(9, 6.0).translate((0, 0, H_-12)), hull(M.sphere(1, 24).scale((9, 13, 4)).translate((0, 2, H_-4)))])
    pts = [(0, -.6, H_-4), (0, -14, H_-3.2), (0, -25, H_-6), (0, -MED['tip']+2.4, H_-11)]
    for p, q, a, d in zip(pts[:-1], pts[1:], (6, 5, 4), (5, 4, 2.6)): w += hull(M.sphere(1, 24).scale((a, 2, 3.2)).translate(p)+M.sphere(1, 24).scale((d, 2, 2.6)).translate(q))
    return b, c, w
along_y = lambda q, a, b: mk(q, 0, b-a).rotate((90, 0, 0)).translate((0, b, 0))                 # outline in x, z
def hair_brush():
    b = lathe([(0, 40), (3, 43), (10, 44), (18, 34), (22, 20), (23, 0.5)]).translate((0, 0, 18)); a = np.radians(np.linspace(0, 180, 40)); h = along_y(LineString([(26, 35)]+[(26*np.cos(u), 52+20*np.sin(u)) for u in a]+[(-26, 35)]).buffer(4.0), -13, 13)
    t = U([M.cylinder(18.5, 1.2, 3.6, 16).translate((ra*np.cos(2*np.pi*i/n), ra*np.sin(2*np.pi*i/n), 0)) for ra, n in ((10, 5), (22, 11), (34, 17)) for i in range(n)]); return b+h, t      # under the arch of the handle: z 68
def body_brush():
    x = [(-34, 0), (34, 0), (62.5, -57.5), (34, -115), (-34, -115), (-62.5, -57.5)]; h = Polygon(x).buffer(-6).buffer(6).difference(Polygon([(-27, -7), (27, -7), (27, -20), (0, -36), (-27, -20)]).buffer(-2).buffer(2))
    d = [M.cylinder(5, 1.0, .7, 8).rotate((90, 0, 0)).translate((a, .5, c)) for a in np.arange(-60, 61, 5.0) for c in np.arange(-112, -8, 5.0) if h.buffer(-4).contains(Point(a, c))]; return along_y(h, 0, 6), U(d)      # top of the slot: z -7
def mitt(x, y, top, hw=40.0, hd=19.0, spread=14.0, L=212.0):
    """exfoliating mitt pulled over something: soft oval, a little wavy, open at the bottom"""
    P = []; F = []; n = 120; zs = np.r_[np.linspace(0, 1, 26)**2*34, np.linspace(40, L, 50)]; a = np.linspace(0, 2*np.pi, n, endpoint=False)
    for u in zs:
        k = np.sqrt(max(1e-4, 1-(1-min(u, 40)/40)**2.0)); w = (hw+spread*max(0, (u-40)/L))*max(k, .05)+1.2*np.sin(3*a+u/19)*min(1, u/30); d = (hd-3*u/L)*max(k, .08)+1.3*np.sin(2*a+u/23+1)*min(1, u/30)+.8*np.sin(7*a+u/40)*min(1, u/60)
        P.append(np.c_[x+w*np.sign(np.cos(a))*np.abs(np.cos(a))**.82, y+d*np.sin(a), np.full(n, top-u)+1.5*np.sin(2*a+.5)*(u/L)])
    P = np.array(P); m = len(zs); i = np.arange(m*n).reshape(m, n); A, B = i[:-1], i[1:]; A2, B2 = np.roll(A, -1, 1), np.roll(B, -1, 1); F = np.vstack([np.c_[A.ravel(), B.ravel(), B2.ravel()], np.c_[A.ravel(), B2.ravel(), A2.ravel()], np.c_[np.full(n, m*n), i[0], np.roll(i[0], -1)]]); V = np.vstack([P.reshape(-1, 3), [x, y, top+.2]])
    import trimesh; return trimesh.Trimesh(V, F, process=False)
def bottle(kind, press=0.0): return dict(big=lambda: big_bottle(13.0 if press else 0), med=lambda: medicube(14.0 if press else 0), small=lambda: small_bottle(8.5 if press else 0))[kind]()
def oval(kind, g=0.0): return dict(big=lambda: stadium(0, 0, 100, 55, g), med=lambda: Point(0, 0).buffer(34.5+g, quad_segs=64), small=lambda: Point(0, 0).buffer(19.5+g, quad_segs=48))[kind]()

def settle(A, m, x, y, z):
    """lets a scrubber down onto its hook: the lowest height where it only rests"""
    return next(round(float(d), 1) for d in np.r_[np.arange(0, 20, .4), 99] if d == 99 or (m.translate((x, y, z+d)) ^ A).volume() < 1) % 99
def comes_off(A, m, x, y, z):
    """smallest lift that lets it slide off forwards"""
    for u in range(0, 40, 2):
        if all((m.translate((x, y, z+q)) ^ A).volume() < 1 for q in range(0, u+1, 2)) and all((m.translate((x, y-t, z+u)) ^ A).volume() < 1 for t in range(0, 72, 6)): return u
    return None
