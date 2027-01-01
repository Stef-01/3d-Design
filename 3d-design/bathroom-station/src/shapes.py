"""Shared shape helpers. Copied from the skincare station's station.py (Dec 28 2026) so the two stations match; change the style there first."""
import os, numpy as np, shapely, trimesh, manifold3d as m3
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely import affinity as aff
from manifold3d import Manifold, CrossSection
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts/BarlowCondensed-SemiBold.ttf')
def cs(points):
    p = np.array(points, float); a = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])
    return CrossSection(p if a > 0 else p[::-1])
def mk(poly, z0, z1):
    """flat shape -> solid between two heights"""
    if poly.is_empty: return Manifold()
    poly = shapely.set_precision(poly, .004); z0, z1 = round(z0, 3), round(z1, 3)                 # a fine grid, so the finished mesh has no hair-thin slivers
    polys = [g for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]) if g.geom_type == 'Polygon' and g.area > 1e-3]; out = []
    for p in polys:
        p = shapely.orient_polygons(p, exterior_cw=False)
        out.append(CrossSection([np.array(p.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in p.interiors]).extrude(z1-z0).translate((0, 0, z0)))
    return Manifold.batch_boolean(out, m3.OpType.Add) if out else Manifold()
def add(ms): return Manifold.batch_boolean([m for m in ms], m3.OpType.Add)
def stadium(cx, cy, W, D, grow=0.0):
    r = D/2; h = W/2-r; return LineString([(cx-h, cy), (cx+h, cy)]).buffer(r+grow, quad_segs=48)
def rrect(x0, y0, x1, y1, r, seg=32): return box(x0+r, y0+r, x1-r, y1-r).buffer(r, quad_segs=seg)
def ribbed(poly, depth, pitch, full=0.0):
    """soft waves around the outline, a whole number of them, no sharp valley, so a cloth follows them; full=1 is the smooth band the waves melt into"""
    ring = shapely.orient_polygons(poly, exterior_cw=False).exterior; L = ring.length; n = int(round(L/pitch)); k = 16
    s = np.arange(n*k)/(n*k)*L; p = shapely.get_coordinates(ring.interpolate(s)); e = .05
    a = shapely.get_coordinates(ring.interpolate((s-e) % L)); b = shapely.get_coordinates(ring.interpolate((s+e) % L))
    t = b-a; t /= np.linalg.norm(t, axis=1)[:, None]; nrm = np.c_[t[:, 1], -t[:, 0]]; h = depth*(1-(1-full)*(.5-.5*np.cos(2*np.pi*np.arange(n*k)/k)))
    q = Polygon(p+nrm*h[:, None]).buffer(0); return q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda g: g.area)
def stack(poly_at, z0, z1, n):
    zs = np.linspace(z0, z1, n+1); return add([mk(poly_at((a+b)/2), a, b) for a, b in zip(zs[:-1], zs[1:])])
def along_y(points, y0, y1):
    """outline drawn in x, z -> bar from y0 to y1"""
    return cs(points).extrude(y1-y0).rotate((90, 0, 0)).translate((0, y1, 0))
def along_x(points, x0, x1):
    """outline drawn in y, z -> bar from x0 to x1"""
    return cs(points).extrude(x1-x0).rotate((90, 0, 90)).translate((x0, 0, 0))
def drain(x, z, y0, y1, w=3.2, h=2.8):
    a = w/2; return along_y([(x-a, z), (x+a, z), (x+a, z+h), (x, z+h+a*1.2), (x-a, z+h)], y0, y1)
def text(word, x, y, cap):
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    fp = FontProperties(fname=FONT); H = TextPath((0, 0), 'H', size=100, prop=fp).get_extents().height; g = Polygon()
    for q in TextPath((0, 0), word, size=100*cap/H, prop=fp).to_polygons(closed_only=True):
        if len(q) > 3: g = g.symmetric_difference(Polygon(q).buffer(0))
    e = g.bounds; return aff.translate(g, x-(e[0]+e[2])/2, y-cap/2)
def lathe(prof, seg=96): return cs([(0, prof[0][0])]+[(r, z) for z, r in prof]+[(0, prof[-1][0])]).revolve(seg)
def tm(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=False)
