"""Layer by layer, in print direction: what starts in mid-air, and what sticks out more than 1.2 mm past the layer below.  python overhang.py [left right post]"""
import sys; from flow import *; import ledge as L
def layers(m, lh):
    for z in np.arange(lh/2, m.bounding_box()[5], lh):
        A = Polygon()
        for p in sorted([Polygon(q).buffer(0) for q in m.slice(float(z)).to_polygons() if len(q) > 2], key=lambda p: -p.area): A = A.symmetric_difference(p)
        yield z, A
def run(k, m, lh=.24):
    m = m.rotate((-90, 0, 0)); b = m.bounding_box(); m = m.translate((0, 0, -b[2])); prev = None; isl = []; out = []; cant = []
    for z, A in layers(m, lh):
        if prev is not None:
            for q in getattr(A.difference(prev.buffer(.2)), 'geoms', None) or [A.difference(prev.buffer(.2))]:                          # like Bambu Studio's own test: a corner of new material more than 3 mm from anything below
                if q.area > .5:
                    c = np.vstack([np.array(q.simplify(.03).exterior.coords)]); d = shapely.distance(shapely.points(c), prev); k = d.argmax()
                    if d[k] > 2.2: cant.append((round(z, 2), round(q.area), round(float(d[k]), 1), np.round(c[k]).tolist(), [round(v) for v in q.bounds]))
            far = A.difference(prev.buffer(1.2)); g = prev.buffer(.05)
            for p in getattr(A, 'geoms', [A]):
                if p.area > .3 and not p.intersects(g): isl.append((round(z, 1), round(p.area, 1), [round(v) for v in p.bounds]))
            for q in getattr(far, 'geoms', [far]):
                if q.area > 2: w = 2*q.area/q.length; out.append((round(z, 1), round(q.area), round(w, 1), [round(v) for v in q.bounds]))
        prev = A
    print(k, 'height', round(b[5]-b[2], 1), 'islands', len(isl), isl[:8]); [print('    free corner: height %s, %s mm2, %s mm out, at %s, in %s' % o) for o in cant[:24]]; [print('    past the edge: height %s, %s mm2, about %s wide, x y %s' % o) for o in sorted(out, key=lambda o: -o[1])[:14]]
if __name__ == '__main__':
    Q = L.build(fins=True)
    for k in sys.argv[1:] or ['left', 'right', 'post']: run(k, Q[k])
