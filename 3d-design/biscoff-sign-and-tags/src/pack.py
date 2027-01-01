"""How big can the sign be? Raster packing (1 mm) of both sign halves, both tags, stand feet and the purge tower on 330 x 320."""
import sys, json, itertools; from parts2d import *; from scipy.signal import fftconvolve; from matplotlib.path import Path as P
GAP, EDGE, W, H = 5.0, 4, 330, 320
def ras(g):
    """dilated mask, origin offset"""
    g = Polygon(g.exterior).buffer(GAP/2) if g.geom_type == 'Polygon' else g.convex_hull.buffer(GAP/2)
    b = g.bounds; nx, ny = int(np.ceil(b[2]-b[0]))+1, int(np.ceil(b[3]-b[1]))+1; X, Y = np.meshgrid(np.arange(nx)+b[0]+.5, np.arange(ny)+b[1]+.5)
    return shapely.contains_xy(g.buffer(.5), X, Y), (b[0], b[1])
def feas(free, m):
    """map of offsets where mask fits"""
    if m.shape[0] > free.shape[0] or m.shape[1] > free.shape[1]: return None
    return fftconvolve((~free).astype('f4'), m[::-1, ::-1].astype('f4'), 'valid') < .5
def stamp(free, m, y, x): f = free.copy(); f[y:y+m.shape[0], x:x+m.shape[1]] &= ~m; return f
e = int(EDGE-GAP/2); FREE = np.ones((H-2*e, W-2*e), bool)     # dilation reaches GAP/2 past each part
def small(free, items, order):
    pos = {}
    for n in order:
        best = None
        for a in items[n][1]:
            m, off = ras(rotate(items[n][0], a, origin=(0, 0))); f = feas(free, m)
            if f is None or not f.any(): continue
            ys, xs = np.nonzero(f); cy, cx = ys+m.shape[0]/2, xs+m.shape[1]/2
            sc = np.minimum(cx, free.shape[1]-cx) + np.minimum(cy, free.shape[0]-cy) ; i = sc.argmin()
            if best is None or sc[i] < best[0]: best = (sc[i], ys[i], xs[i], m, off, a)
        if best is None: return None
        _, y, x, m, off, a = best; free = stamp(free, m, y, x); pos[n] = (a, float(x+e-off[0]), float(y+e-off[1]))
    return pos
KEYS = (-105, -35, 35, 105)                    # heights of the four joint keys, from the bone's axis
def halves():
    white, letters, disc, back, holes = sign2d(); s = seam2d(letters, disc); s = LineString([(s.coords[0][0], -999), *s.coords, (s.coords[-1][0], 999)])
    from shapely.ops import split; return sorted(split(back, s).geoms, key=lambda q: q.centroid.x)
def main(names=('paw', 'bone', 'tower', 'foot1', 'foot2'), k=.62):
    l, r = halves(); f = foot2d(); sx = l.bounds[2]
    it = {'paw': (paw_tag()[0], (0, 90, 180, 270)), 'bone': (bone_tag()[0], (0, 90)), 'tower': (box(0, 0, 41, 41), (0,)), 'foot1': (f, (0, 90, 180, 270)), 'foot2': (f, (0, 90, 180, 270))}
    orders = [('paw', 'bone', 'tower', 'foot1', 'foot2'), ('tower', 'paw', 'bone', 'foot1', 'foot2'), ('bone', 'paw', 'tower', 'foot1', 'foot2'), ('tower', 'bone', 'paw', 'foot1', 'foot2'), ('foot1', 'foot2', 'paw', 'bone', 'tower')]
    while k > .3:
        R = Polygon(unary_union([scale(r, k, k, origin=(0, 0)), *(box(sx*k-20, (AXIS+y)*k-13, sx*k+3, (AXIS+y)*k+13) for y in KEYS)]).exterior); L = scale(l, k, k, origin=(0, 0))
        for al, ar in ((0, 180), (0, 0), (90, 270), (90, 90)):
            (ml, ol), (mr, or_) = ras(rotate(L, al, origin=(0, 0))), ras(rotate(R, ar, origin=(0, 0)))
            if any(m.shape[i] > FREE.shape[i] for m in (ml, mr) for i in (0, 1)): continue
            for bx in sorted({0, FREE.shape[1]-ml.shape[1]}):
                f1 = stamp(FREE, ml, 0, bx); g = feas(f1, mr)
                if g is None or not g.any(): continue
                ys, xs = np.nonzero(g); cand = {(x, y) for x in {xs.min(), xs.max(), int(np.median(xs))} for y in (ys[xs == x].min(), ys[xs == x].max())} | {(xs[ys == y].min(), y) for y in {ys.min(), ys.max()}} | {(xs[ys == y].max(), y) for y in {ys.min(), ys.max()}}
                for x, y in cand:
                    f2 = stamp(f1, mr, y, x)
                    for order in orders:
                        p = small(f2, it, order)
                        if p: p.update(left=(al, float(bx+e-ol[0]), float(e-ol[1])), right=(ar, float(x+e-or_[0]), float(y+e-or_[1])), k=k); return p, (al, ar)
        k = round(k-.005, 4)
if __name__ == '__main__': print(main())
