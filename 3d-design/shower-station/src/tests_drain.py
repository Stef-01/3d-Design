"""Rains on each part from above and lets the water run off: what is left standing?  python tests_drain.py [PICTURE_DIR]
A height map every 0.5 mm; water spills over its lowest edge (priority flood). Water film that clings to flat plastic is not counted."""
import sys, os, heapq, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shower as sh
from shower import *
def heights(m, h=.5):
    t = tm(m); lo, hi = t.bounds; xs = np.arange(lo[0]-1+.013, hi[0]+1, h); ys = np.arange(lo[1]-1+.017, hi[1]+1, h); X, Y = np.meshgrid(xs, ys, indexing='ij'); o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, hi[2]+5)]
    loc, ray, _ = t.ray.intersects_location(o, np.tile([0, 0, -1.], (len(o), 1)), multiple_hits=False); H_ = np.full(X.size, -np.inf); H_[ray] = loc[:, 2]; return H_.reshape(X.shape), xs, ys
def flood(H_):
    W = np.full(H_.shape, np.inf); q = []; nx, ny = H_.shape
    for i, j in np.argwhere(~np.isfinite(H_)): W[i, j] = -np.inf; heapq.heappush(q, (-np.inf, i, j))
    while q:
        w, i, j = heapq.heappop(q)
        if w > W[i, j]: continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k, l = i+a, j+b
            if 0 <= k < nx and 0 <= l < ny and (v := max(w, H_[k, l])) < W[k, l]-1e-9: W[k, l] = v; heapq.heappush(q, (v, k, l))
    d = W-H_; d[~np.isfinite(d)] = 0; return d
if __name__ == '__main__':
    Q = sh.build(); bad = 0
    for k in ('shelf', 'bar', 'plate', 'arch'):
        H_, xs, ys = heights(Q[k]); d = flood(H_); w = d > .15; v = d.sum()*.25/1000
        print('PASS' if d.max() < .6 and v < .3 else 'FAIL', f'{k}: water left {v:.2f} ml, deepest {d.max():.2f} mm, wet area over 0.15 mm deep {w.sum()*.25/100:.1f} cm2')
        if w.any():
            from scipy import ndimage as nd
            L, n = nd.label(w); s = nd.sum(d, L, range(1, n+1)); 
            for i in np.argsort(-s)[:6]: p = np.argwhere(L == i+1); a, b = p.min(0), p.max(0); print(f'    {s[i]*.25/1000:.3f} ml, {d[L == i+1].max():.2f} deep at x {xs[a[0]]:.0f}..{xs[b[0]]:.0f} y {ys[a[1]]:.0f}..{ys[b[1]]:.0f} z {H_[tuple(p[0])]:.0f}')
        if len(sys.argv) > 1 and k == 'shelf': np.savez(sys.argv[1]+'/shelf_water.npz', d=d, H=H_, xs=xs, ys=ys)
    holes_ = mk(box(-F, -F, F, F), 1.0, 1.05); fl = outline(); open_ = (mk(fl, 1.0, 1.05).volume()-(Q['shelf'] ^ holes_).volume())/.05; print('open gap in the shelf floor: %.1f cm2' % (open_/100))
