"""Flowing fluted walls: a ribbon along any line in plan, with its own top and bottom line. Our own shapes; mm."""
import sys, os, numpy as np, shapely
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../src')]
import station as st
from station import mk, BIG, SMALL
import manifold3d as m3
from manifold3d import Manifold, Mesh
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
from scipy.interpolate import splprep, splev, PchipInterpolator
add = lambda a: Manifold.batch_boolean(list(a), m3.OpType.Add)
def resample(p, closed, d=.7):
    p = np.asarray(p, float); q = np.vstack([p, p[:1]]) if closed else p; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(L[-1]/d); s = np.linspace(0, L[-1], n+1)[:-1] if closed else np.linspace(0, L[-1], n+1)
    return np.c_[np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1])], s, L[-1]
def spline(pts, closed=False, n=1200, k=3): t, _ = splprep(np.array(pts, float).T, s=0, k=k, per=closed); return np.array(splev(np.linspace(0, 1, n), t)).T
def ribbon(path, top, bot=0, t=3.0, rib=(1.0, 0.0), pitch=5.0, closed=False, soft=1.4):
    """top, bot: number or f(xy, s, L). rib = depth on the left side, on the right side (left of the walking direction)"""
    p, s, L = resample(path, closed); n = len(p)
    if closed: d = np.roll(p, -1, 0)-np.roll(p, 1, 0)
    else: d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]; nr = np.c_[-d[:, 1], d[:, 0]]; m = max(1, round(L/pitch)); w = .5+.5*np.cos(2*np.pi*m*s/L); f = lambda v: np.broadcast_to(np.asarray(v(p, s, L) if callable(v) else v, float), n).copy()
    zt, zb = f(top), f(bot); zt = np.maximum(zt, zb+2*soft+.6); a = t/2+f(rib[0])*w; b = -(t/2+f(rib[1])*w); an = np.linspace(0, np.pi/2, 5)
    prof = [(a, zb)]+[(a-soft*(1-np.cos(q)), zt-soft*(1-np.sin(q))) for q in an]+[(b+soft*(1-np.cos(q)), zt-soft*(1-np.sin(q))) for q in an[::-1]]+[(b, zb)]
    K = len(prof); V = np.array([np.c_[p+nr*o[:, None], z] for o, z in prof]).transpose(1, 0, 2).reshape(-1, 3); T = []
    I = np.arange(n if closed else n-1); J = (I+1) % n
    for k in range(K): l = (k+1) % K; A, B_, C_, D_ = I*K+k, J*K+k, J*K+l, I*K+l; T += [np.c_[A, B_, C_], np.c_[A, C_, D_]]
    if not closed:
        for e, rev in ((0, True), (n-1, False)): c = [(e*K, e*K+i, e*K+i+1) for i in range(1, K-1)]; T.append(np.array([x[::-1] if not rev else x for x in c]))
    T = np.vstack(T); M = Manifold(Mesh(V.astype(np.float32), T.astype(np.uint32)))
    if M.status() != m3.Error.NoError or M.volume() < 0: M = Manifold(Mesh(V.astype(np.float32), T[:, ::-1].astype(np.uint32)))
    assert M.status() == m3.Error.NoError, M.status()
    if not closed: M += add([Manifold.cylinder(float(zt[e]-zb[e]-soft), t/2+.02, t/2+.02, 32).translate((*p[e], float(zb[e]))) for e in (0, n-1)])
    return M
def circle(c, r, a0=0, n=360): a = np.linspace(0, 2*np.pi, n, endpoint=False)+a0; return np.c_[c[0]+r*np.cos(a), c[1]+r*np.sin(a)]
def smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def knots(k, v): k, v = np.array(k, float), np.array(v, float); return PchipInterpolator(k, v)
def stack(poly_at, z0, z1, n): return st.cone_stack(poly_at, z0, z1, n)
def flute(poly, d=1.0, pitch=5.0): return st.ribbed(poly, d, pitch)
def cloud(shapes, join): u = unary_union(shapes).buffer(join, quad_segs=32).buffer(-join, quad_segs=32); return u.buffer(-4).buffer(4)
def loft(ring_at, zs):
    """one clean skin through rings that all have the same number of points, walked anticlockwise"""
    R = [np.asarray(ring_at(z)) for z in zs]; n = len(R[0]); V = np.vstack([np.c_[r, np.full(n, z)] for r, z in zip(R, zs)]+[[[*R[0].mean(0), zs[0]]], [[*R[-1].mean(0), zs[-1]]]]); I = np.arange(n); J = (I+1) % n; T = []
    for k in range(len(zs)-1): a = k*n; T += [np.c_[a+I, a+J, a+n+J], np.c_[a+I, a+n+J, a+n+I]]
    b, t = len(zs)*n, len(zs)*n+1; e = (len(zs)-1)*n; T += [np.c_[np.full(n, b), J, I], np.c_[np.full(n, t), e+I, e+J]]; M = Manifold(Mesh(V.astype(np.float32), np.vstack(T).astype(np.uint32))); assert M.status() == m3.Error.NoError; return M
