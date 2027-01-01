"""Finds what a slicer calls floating: any patch of a layer with nothing within REACH mm below it. tests_overhang.py PART.stl [layer height]"""
import sys, trimesh, numpy as np, shapely
from shapely.ops import unary_union
def layers(t, h):
    zs = np.arange(h*.5, t.bounds[1, 2]-t.bounds[0, 2], h)+t.bounds[0, 2]; res = t.section_multiplane((0, 0, 0), (0, 0, 1), zs); return zs, [(unary_union([p.buffer(0) for p in s.polygons_full]) if s is not None else shapely.Polygon()) for s in res], [None if s is None else s.metadata.get('to_3D') for s in res]
def scan(t, h=.24, reach=.5):
    zs, L, _ = layers(t, h); out = []
    for i in range(1, len(L)):
        d = L[i].difference(L[i-1].buffer(reach)); g = [q for q in getattr(d, 'geoms', [d]) if q.area > .3]
        for q in g:
            isl = not any(p.intersects(q) and p.intersects(L[i-1]) for p in getattr(L[i], 'geoms', [L[i]])); out.append((round(float(zs[i]-t.bounds[0, 2]), 2), round(q.area, 1), [round(float(c), 1) for c in q.centroid.coords[0]], 'STARTS IN MID AIR' if isl else ''))
    return out
if __name__ == '__main__':
    t = trimesh.load(sys.argv[1]); r = scan(t, float(sys.argv[2]) if len(sys.argv) > 2 else .24); print(sys.argv[1], len(r), 'patches'); [print('  z %.2f  %.1f mm2 at %s %s' % (a, b, c, d)) for a, b, c, d in sorted(r, key=lambda q: -q[1])[:14]]
