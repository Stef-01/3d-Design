"""Shared shapes for the two flow concepts: a ribbed ribbon with a sweeping rim, cloud plinths with drip mats, names that follow a curve. mm; x along, y back, z up. Own geometry."""
import sys, os, numpy as np; sys.path.insert(0, '/mnt/project-files/3d-design/bathroom-station/src')
from shapes import *; import bath, things
from scipy.interpolate import CubicSpline, PchipInterpolator
def resample(P, step=.6, closed=False):
    P = np.asarray(P, float); Q = np.r_[P, P[:1]] if closed else P; d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; n = max(8, int(d[-1]/step)); s = np.linspace(0, d[-1], n+1); s = s[:-1] if closed else s
    return np.c_[np.interp(s, d, Q[:, 0]), np.interp(s, d, Q[:, 1])], s, d[-1]
def spline(pts, closed=False, n=1200):
    p = np.asarray(pts, float); p = np.r_[p, p[:1]] if closed else p; t = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T)**.5)]; c = CubicSpline(t, p, bc_type='periodic' if closed else 'natural'); return c(np.linspace(0, t[-1], n))[:-1 if closed else None]
def smooth(v, k, closed): 
    if k < 2: return v
    w = np.hanning(k+2)[1:-1]; w /= w.sum(); q = np.pad(v, (k, k), mode='wrap' if closed else 'edge'); return np.convolve(q, w, 'same')[k:-k]
def ribbon(path, top, bot=0.0, th=5.0, rib=.9, pitch=4.6, lean=None, closed=False, step=.6, z_rib0=None):
    """wall that follows a line, with its own top and bottom height at every point. top, bot, th, rib, lean = number or function of (x, y, s/L); lean = y shift per mm of height. Fully rounded rim"""
    P, s, L = resample(path, step, closed); n = len(P); ev = lambda f: np.broadcast_to(np.asarray(f(P[:, 0], P[:, 1], s/L) if callable(f) else f, float), (n,)).copy()
    T, B, W, R = ev(top), ev(bot), ev(th), ev(rib); K = ev(lean if lean is not None else 0.0); k = int(6/step)
    t = (np.roll(P, -1, 0)-np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; N = np.c_[-t[:, 1], t[:, 0]]; m = max(1, round(L/pitch)); wv = R*(.5-.5*np.cos(2*np.pi*m*s/L)); r = W/2; T = np.maximum(T, B+r+7.2)
    rows = [(B, r+wv, 1), (T-r-6, r+wv, 1), (T-r-1, r, 1)]+[(T-r+r*np.sin(a), r*np.cos(a), 1) for a in np.linspace(0, np.pi, 9)]+[(T-r-1, -r, 1), (T-r-6, -r-wv, 1), (B, -r-wv, 1)]
    V = np.stack([np.c_[P+N*np.broadcast_to(o, (n,))[:, None]+np.c_[np.zeros(n), K*z], z] for z, o, _ in rows], 1); q = len(rows); idx = np.arange(n*q).reshape(n, q); F = []
    a = idx; b = np.roll(idx, -1, 0); a_, b_ = (a, b) if closed else (a[:-1], b[:-1])
    for j in range(q): j2 = (j+1) % q; F += [np.c_[a_[:, j], b_[:, j], b_[:, j2]], np.c_[a_[:, j], b_[:, j2], a_[:, j2]]]
    if not closed:
        for e, fl in ((idx[0], False), (idx[-1], True)): c = np.array([[e[0], e[i], e[i+1]] for i in range(1, q-1)]); F.append(c[:, ::-1] if fl else c)
    F = np.vstack(F); vv = V.reshape(-1, 3); M = m3.Mesh(vv.astype(np.float32), F.astype(np.uint32)); o = Manifold(M)
    if o.volume() < 0: o = Manifold(m3.Mesh(vv.astype(np.float32), F[:, ::-1].astype(np.uint32)))
    return o
def cloud(lobes, waist=14.0):
    """round lobes (x, y, rx, ry) that meet in soft waists"""
    u = unary_union([aff.scale(Point(x, y).buffer(1, quad_segs=48), a, b) for x, y, a, b in lobes]); return u.buffer(waist, quad_segs=32).buffer(-2*waist, quad_segs=32).buffer(waist, quad_segs=32) if False else u.buffer(waist, quad_segs=32).buffer(-waist, quad_segs=32)
def dome(p, z0, z1, r=2.5, n=7): return mk(p, z0, z1-r)+stack(lambda z: p.buffer(-(r-(max(0, r*r-(z-z1+r)**2))**.5)), z1-r, z1, n)
def pool(p, z1, depth, r=4.0):
    """what to cut away for a dished pool"""
    z0 = z1-depth; return stack(lambda z: p.buffer(-(r-(max(0, r*r-(r-(z-z0))**2))**.5) if z < z0+r else 0), z0, min(z0+r, z1), 9)+(mk(p, z0+r-.01, z1+2) if z0+r < z1 else Manifold())+mk(p, z1-.01, z1+30)
def mat(p, z0, h=2.6, bar=2.6, pitch=5.6, ang=0.0, edge=2.4):
    """lift-out drip mat: bars in a rim"""
    q = p.buffer(-.8); b = q.bounds; c = q.centroid; L = 400; bars = unary_union([box(c.x-L, c.y+i*pitch-bar/2, c.x+L, c.y+i*pitch+bar/2) for i in range(-40, 41)]); bars = aff.rotate(bars, 90+ang, origin=(c.x, c.y)); g = unary_union([bars.intersection(q), q.difference(q.buffer(-edge))]); return dome(g, z0, z0+h, .8, 3)
def wrap(word, ring, at, z, cap=6.6, out=1.0, grow=1.0):
    """raised letters round a curved front. ring = outline polygon, at = (x, y) near the middle of the word"""
    e = shapely.orient_polygons(ring, exterior_cw=False).exterior; L = e.length; s0 = e.project(Point(at)); g = text(word, 0, 0, cap); parts = []; ks = np.array(e.coords)
    from shapely.strtree import STRtree
    for q in getattr(g, 'geoms', [g]):
        cx = (q.bounds[0]+q.bounds[2])/2; s = (s0+cx*grow) % L; a = np.array(e.interpolate((s-.8) % L).coords[0]); b = np.array(e.interpolate((s+.8) % L).coords[0]); p = np.array(e.interpolate(s).coords[0]); t = (b-a)/np.hypot(*(b-a)); n = np.array([t[1], -t[0]]); m = mk(aff.translate(q, -cx, 0), 0, out+1.6)
        # local x -> t, local y -> z, local z -> n
        parts.append(m.transform(np.array([[t[0], 0, n[0], p[0]-n[0]*1.6], [t[1], 0, n[1], p[1]-n[1]*1.6], [0, 1, .95, z-1.52]], float)))   # undersides slope 45 degrees, so they print on an upright wall
    return add(parts)
def ell(cx, cy, rx, ry, a0=0, a1=360, n=200): a = np.radians(np.linspace(a0, a1, n)); return np.c_[cx+rx*np.cos(a), cy+ry*np.sin(a)]
def pch(xs, ys): return PchipInterpolator(xs, ys, extrapolate=True)
def bump(x, c, w): return np.exp(-((x-c)/w)**2)
