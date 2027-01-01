"""Bambu Studio's own support warning, redone outside Bambu Studio so that it says WHERE (after TreeSupport::detect_overhangs in Bambu Studio's source, 2.9.2).
'floating regions' = a printable patch with nothing under it. 'floating cantilever' = an overhang that reaches more than 3 mm from what carries it.
support_warning.py PART.stl [layer height] [line width]"""
import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from overhang_scan import *
G = lambda q: [p for p in getattr(q, 'geoms', [q]) if p.area > 0]
def warn(t, h=.24, ew=.42, first=.2):
    zs = np.r_[first/2, np.arange(first+h/2, np.ptp(t.bounds[:, 2]), h)]+t.bounds[0, 2]; S = t.section_multiplane((0, 0, 0), (0, 0, 1), zs); L = []
    for s in S:
        q = shapely.Polygon()
        if s is not None:
            for r in s.discrete:                                     # even-odd fill of every ring, so that one bad ring can't lose a layer
                if len(r) > 3: q = q.symmetric_difference(shapely.make_valid(shapely.Polygon(r)).buffer(0))
        if L and L[-1] is not None and s is not None and (q.area > 1.6*L[-1].area+50 or q.area < .6*L[-1].area-50): q = None      # a ring failed to close
        L.append(q)
    for i, q in enumerate(L):
        if q is None:                                                # cut again a hair higher
            s = t.section((0, 0, 1), (0, 0, zs[i]+.013)).to_2D(to_2D=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -zs[i]-.013], [0, 0, 0, 1.]]))[0]; L[i] = shapely.Polygon()
            for r in s.discrete: L[i] = L[i].symmetric_difference(shapely.make_valid(shapely.Polygon(r)).buffer(0))
    E = [q.intersection(q.buffer(-ew/2).buffer(ew)) for q in L]; w = h/np.tan(np.radians(30)); out = []
    for i in range(1, len(E)):
        low, zz = E[i-1], round(float(zs[i]-t.bounds[0, 2]), 2)
        for p in G(E[i]):
            if not p.buffer(.1*ew).intersects(low) and p.area < 100 and not p.buffer(-.1*ew).is_empty and not (i > 1 and p.buffer(.1*ew).intersects(E[i-2])): out.append(('floating region', zz, round(p.area, 2), 0., p.centroid.coords[0]))
        th, lo2 = low.buffer(ew), low.buffer(w+max(ew-w, 0)+.1)
        for p in G(E[i].difference(low.buffer(w))):
            rings = [np.array(r.coords) for r in (p.exterior, *p.interiors)]; fl = [r for r in rings if not shapely.contains_xy(th, r[:, 0], r[:, 1]).any()]
            if fl: d = max(th.distance(shapely.Point(q)) for q in fl[0]); out.append(('cantilever', zz, round(p.area, 2), round(d, 1), p.centroid.coords[0])); continue
            b = p.intersection(lo2)
            if b.is_empty: continue
            d = max(b.boundary.distance(shapely.Point(q)) for q in rings[0])
            if d > 2.5: out.append(('cantilever' if d > 3 else 'close to one', zz, round(p.area, 2), round(d, 1), p.centroid.coords[0]))
    return out
if __name__ == '__main__':
    a = [float(q) for q in sys.argv[2:]]; r = warn(trimesh.load(sys.argv[1]), *a); bad = [q for q in r if q[0] != 'close to one']; print(sys.argv[1], len(bad), 'warnings,', len(r)-len(bad), 'close')
    for q in sorted(r, key=lambda q: -q[3])[:int(24)]: print('  %-15s z %.2f  %.2f mm2  reach %.1f  at' % q[:4], [round(float(c), 1) for c in q[4]])
