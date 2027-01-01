"""Skincare pump station, all sizes in mm. x = along the station, y = front(-) to back(+), z = up.
Change the bottle numbers in BIG and SMALL after measuring the real ones, then run: python station.py OUTDIR"""
import sys, json, numpy as np, shapely, trimesh
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely import affinity as aff
import manifold3d as m3
from manifold3d import Manifold, CrossSection

# ---------------------------------------------------------------- bottles (listing + photo; none measured by us)
BIG   = dict(W=100.0, D=55.0, body=113.0, collar=33.2, collar_h=23.0, head=29.6, tip=51.0, travel=13.0, total=168.0, tip_z=159.0)
SMALL = dict(d=39.0, neck_z=98.0, collar=27.0, collar_h=20.4, head=22.0, tip=34.5, travel=8.5, total=147.0, tip_z=140.0,
             # radius of the shoulder by height, read off Kmart's product photo
             prof=[(0,17.8),(2,19.0),(4,19.5),(81,19.5),(85.6,19.2),(87.8,18.9),(89.9,18.3),(92.1,17.4),(94.3,16.1),(96.2,14.4),(98.0,12.6)])
# ---------------------------------------------------------------- station
C = dict(gap_big=0.8, gap_small=0.7, gap_collar=0.8, wall=3.2, web=3.2, rib=1.5, pitch=6.6, floor=2.8,
         big_floor=7.0, pad=3.0, small_floor=26.0, rim_big=64.0, rim_small=50.0, deck_t=9.0, deck_gap=0.8,
         y_small=-8.0, y_front=-74.5, y_back=36.0, R_back=30.0, lip=18.0, slide=0.30)

def cs(points):
    """one closed outline, whichever way round it was drawn"""
    p = np.array(points, float); a = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1])
    return CrossSection(p if a > 0 else p[::-1])

def mk(cs_poly, z0, z1, top_scale=None):
    """shapely polygon -> solid between two heights"""
    cs_poly = shapely.orient_polygons(cs_poly, exterior_cw=False)
    polys = [cs_poly] if cs_poly.geom_type == 'Polygon' else list(cs_poly.geoms)
    out = Manifold()
    for p in polys:
        if p.is_empty or p.area < 1e-3: continue
        rings = [np.array(p.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in p.interiors]
        out += CrossSection(rings).extrude(z1 - z0).translate((0, 0, z0))
    return out

def stadium(cx, cy, W, D, grow=0.0):
    r = D/2; h = W/2 - r
    return LineString([(cx-h, cy), (cx+h, cy)]).buffer(r+grow, quad_segs=48)

def rrect(x0, y0, x1, y1, r, seg=32):
    return box(x0+r, y0+r, x1-r, y1-r).buffer(r, quad_segs=seg)

def ribbed(poly, depth, pitch):
    """round reeds around the outline, whole number of ribs, no seam"""
    ring = shapely.orient_polygons(poly, exterior_cw=False).exterior; L = ring.length; n = int(round(L/pitch)); k = 12
    s = (np.arange(n*k)+0.0)/(n*k)*L
    p = shapely.get_coordinates(ring.interpolate(s)); e = .05
    a = shapely.get_coordinates(ring.interpolate((s-e) % L)); b = shapely.get_coordinates(ring.interpolate((s+e) % L))
    t = b-a; t /= np.linalg.norm(t, axis=1)[:, None]; nrm = np.c_[t[:, 1], -t[:, 0]]
    u = (np.arange(n*k) % k)/k*2-1; h = depth*np.sqrt(np.clip(1-(u*.96)**2, 0, 1))
    q = Polygon(p+nrm*h[:, None]).buffer(0)
    return q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda g: g.area)

def cone_stack(poly_at, z0, z1, n):
    """stack of thin slices: poly_at(z) -> polygon"""
    zs = np.linspace(z0, z1, n+1); out = []
    for a, b in zip(zs[:-1], zs[1:]): out.append(mk(poly_at((a+b)/2), a, b+1e-4))
    return Manifold.batch_boolean(out, m3.OpType.Add)

def layout(B=BIG, S=SMALL, C=C):
    w = C['wall']; gb, gs = C['gap_big'], C['gap_small']
    L = {}
    pb = B['W']+2*gb+C['web']; ps = S['d']+2*gs+C['web']
    x = 0; L['big'] = [x, x+pb]
    x_right_big = L['big'][1]+B['W']/2+gb
    s0 = x_right_big+C['web']+gs+S['d']/2
    L['small'] = [s0+i*ps for i in range(4)]
    # outer edge: wall round the outer pockets
    L['x0'] = -B['W']/2-gb-w-1.4; L['x1'] = L['small'][-1]+S['d']/2+gs+w+3.0
    # heights
    L['z_big'] = C['big_floor']+C['pad']; L['z_small'] = C['small_floor']+C['pad']
    L['deck0'] = L['z_big']+B['body']+C['deck_gap']; L['deck1'] = L['deck0']+C['deck_t']
    L['post'] = L['deck0']-0.4
    return L

def small_r(z, S=SMALL):
    p = np.array(S['prof']); return np.interp(z, p[:, 0], p[:, 1])

def outline(L, C=C):
    x0, x1, y0, y1 = L['x0'], L['x1'], C['y_front'], C['y_back']
    front = rrect(x0, y0, x1, y1+80, 55.0, 64); back = rrect(x0, y0-80, x1, y1, C['R_back'], 48)
    return front.intersection(back)

def tongues(L, C=C):
    """(x centre, half width at the root, y front, y back) of each dovetail; the first two sit in the thick back wall behind the big bottles"""
    B, S = L['big'], L['small']; yb = C['y_back']+C['rib']
    return [(B[0], 17.0, 29.6, yb), ((B[0]+B[1])/2, 5.0, 21.5, yb), (B[1], 17.0, 29.6, yb),
            ((S[1]+S[2])/2+S_gapshift(L), 5.0, 14.0, yb), ((S[2]+S[3])/2+14, 5.0, 14.0, yb)]
def S_gapshift(L): return 6.0
def latch_x(L): return L['small'][0]+4.0

def dove(xc, half, y0, y1, z_top, h, grow=0.0, flare=3.0):
    """dovetail bar: narrow at the top (z_top), wider at the bottom"""
    a = half+grow; b = half+flare+grow; ztop = z_top+(0.01 if grow == 0 else 0.6)
    pts = [(xc-a, ztop), (xc+a, ztop), (xc+a, z_top), (xc+b, z_top-h-grow), (xc-b, z_top-h-grow), (xc-a, z_top)]
    s = cs(pts).extrude(y1-y0)      # along +z
    return s.rotate((90, 0, 0)).translate((0, y1, 0))                # local y -> z, extrude -> -y

def cradle(L, B=BIG, S=SMALL, C=C):
    O = outline(L, C); Or = ribbed(O, C['rib'], C['pitch']); w = C['wall']; zp = L['post']
    yb = C['y_back']
    # plan pieces
    bigs = unary_union([stadium(x, 0, B['W'], B['D'], C['gap_big']) for x in L['big']])
    smalls = unary_union([Point(x, C['y_small']).buffer(S['d']/2+C['gap_small'], quad_segs=40) for x in L['small']])
    xm = L['big'][1]+B['W']/2+C['gap_big']+C['web']/2                 # line between the two cups
    yfc = -B['D']/2-C['gap_big']-w                                    # front face of both cups
    cupB = rrect(L['x0'], yfc, xm+C['web']/2+0.6, yb+60, B['D']/2+C['gap_big']+w, 48).intersection(O)
    cupB = cupB.union(box(L['big'][0], yfc+10, xm, yb).intersection(O))
    cupS = rrect(xm-30, yfc, L['x1'], yb+60, S['d']/2+C['gap_small']+w, 48).intersection(O)
    cupBr = ribbed(cupB, C['rib'], C['pitch']).intersection(Or.union(cupB)); cupSr = ribbed(cupS, C['rib'], C['pitch']).intersection(Or.union(cupS))
    inner = O.buffer(-w)
    # 1 floor and low front wall
    body = mk(Or, 0, C['floor']) + mk(Or.difference(inner), 0, C['lip'])
    # 2 the two ribbed cups
    body += mk(cupBr, 0, C['rim_big']) + mk(cupSr, 0, C['rim_small'])
    # 3 back wall, swooping down to the front lip at both ends
    ring = Or.difference(O.buffer(-w)).intersection(box(-1e3, -60, 1e3, 1e3))
    ys = np.linspace(-32, 24, 57); t = np.clip((ys+32)/50, 0, 1)
    zt = C['lip']+(zp-C['lip'])*(3*t**2-2*t**3)
    pro = np.vstack([[(yb+20, 0)], [(-60, 0)], [(-60, C['lip'])], np.c_[ys, zt], [(yb+20, zp)]])
    cut = cs(pro).extrude(L['x1']-L['x0']+60).rotate((90, 0, 90)).translate((L['x0']-30, 0, 0))
    body += mk(ring, 0, zp) ^ cut
    # 4 posts that carry the lock bar
    posts = []
    for xc, half, y0, y1 in tongues(L, C):
        posts.append(rrect(xc-half-6.5, y0-3.0, xc+half+6.5, yb+30, 2.5))
    lx = latch_x(L); posts.append(rrect(lx-15, 26.0, lx+15, yb+30, 2.5))
    P = unary_union(posts).intersection(O)
    # posts behind the big bottles taper to nothing against the pocket
    body += mk(P.difference(bigs), 0, zp)
    # 5 pockets
    for x in L['big']:
        q = stadium(x, 0, B['W'], B['D'], C['gap_big'])
        body -= mk(q, C['big_floor'], zp+5)
        body -= cone_stack(lambda z, q=q: q.buffer(max(0, z-(C['rim_big']-1.6))), C['rim_big']-1.6, C['rim_big']+.3, 6) ^ mk(box(-1e3, -1e3, 1e3, 22), 0, 200)
        body -= drain(x, C['big_floor'], yfc-5, -B['D']/2+8)
    for x in L['small']:
        q = Point(x, C['y_small'])
        r = S['d']/2+C['gap_small']
        body -= mk(q.buffer(r, quad_segs=48), C['small_floor'], zp+5)
        body -= cone_stack(lambda z, q=q: q.buffer(r+max(0, z-(C['rim_small']-1.6)), quad_segs=48), C['rim_small']-1.6, C['rim_small']+.3, 6)
        body -= drain(x, C['small_floor'], yfc-5, C['y_small']-10)
    # 6 dovetail grooves, open at the back
    for xc, half, y0, y1 in tongues(L, C):
        body -= dove(xc, half, y0-C['slide'], yb+20, zp+.4, 6.6, grow=C['slide'])
    # 7 latch pocket: the click hook drops in here; finger scoop behind it
    body -= mk(box(lx-8.6, 29.4, lx+8.6, 33.4), zp-3.4, zp+2)
    # 8 feet: recesses for 12 mm stick-on bumpers
    for fx, fy in feet(L, C): body -= mk(Point(fx, fy).buffer(6.4), -1, 0.8)
    return body

def drain(x, z, y0, y1, w=3.2, h=9.0):
    """slim slot with a pointed top, so it prints without support"""
    a = w/2; return cs([(x-a, z), (x+a, z), (x+a, z+h), (x, z+h+a*1.2), (x-a, z+h)]).extrude(y1-y0).rotate((90, 0, 0)).translate((0, y1, 0))

def feet(L, C=C):
    x0, x1 = L['x0'], L['x1']; xm = (x0+x1)/2
    return [(x0+34, -56), (x1-34, -56), (xm-55, -65), (xm+55, -65), (x0+16, 18), (x1-16, 18), (xm-55, 26), (xm+55, 26)]

def deck(L, B=BIG, S=SMALL, C=C):
    """the lock bar"""
    O = outline(L, C); d0, d1 = L['deck0'], L['deck1']; yb = C['y_back']+C['rib']; yf = -24.0
    plan = O.buffer(C['rib']).intersection(box(L['x0']+2.0, yf, L['x1']-2.0, 1e3)).buffer(-5).buffer(5, quad_segs=24)
    cut = []
    for x in L['big']:
        r = B['collar']/2+C['gap_collar']; cut.append(LineString([(x, 0), (x, -80)]).buffer(r, quad_segs=48))
    for x in L['small']:
        r = S['collar']/2+C['gap_collar']; cut.append(LineString([(x, C['y_small']), (x, -80)]).buffer(r, quad_segs=48))
    p = plan.difference(unary_union(cut)).buffer(-4.5, quad_segs=24).buffer(4.5, quad_segs=24)
    ch = 1.0
    D = cone_stack(lambda z: p.buffer(-max(0, z-(d1-ch))), d1-ch, d1, 5) + cone_stack(lambda z: p.buffer(-max(0, d0+.6-z)), d0, d0+.6, 3) + mk(p, d0+.6, d1-ch)
    # shoulder seats under the small slots
    for x in L['small']:
        def seat(z, x=x):
            r = max(small_r(z-L['z_small'], S)+C['deck_gap'], 1)
            return LineString([(x, C['y_small']), (x, -80)]).buffer(r, quad_segs=48)
        D -= cone_stack(seat, d0-.1, min(d1, L['z_small']+S['neck_z']-1.0), 10)
    for xc, half, y0, y1 in tongues(L, C):
        y1 = yb-0.6
        D += dove(xc, half, y0, y1, d0, 6.0)
    # latch: a tongue cut free on three sides, hook underneath
    lx = latch_x(L); yr = 9.5; ta = 2.4
    u = box(lx-9.6, yr, lx+9.6, 60).difference(box(lx-8, yr-1, lx+8, 60))
    D -= mk(u, d0-10, d1+1)
    D -= mk(box(lx-9.6, yr, lx+9.6, 60), d0-10, d1-ta)
    D += cone_stack(lambda z: box(lx-8, yr-3+(d1-ta-z), lx+8, yr+max(0, 2.2-(d1-ta-z))), d1-ta-2.2, d1-ta, 6)  # fillet at the root
    hook = [(29.8, d1-ta+.01), (32.8, d1-ta+.01), (32.8, L['post']-2.6), (32.0, L['post']-2.6), (29.8, L['post']-0.2)]
    D += cs(hook).extrude(15.6).rotate((90, 0, 90)).translate((lx-7.8, 0, 0))
    return D

def tray(L, C=C, B=BIG):
    O = outline(L, C).buffer(-C['wall']-0.6)
    yfc = -B['D']/2-C['gap_big']-C['wall']-C['rib']-0.6
    p = O.intersection(box(-1e3, -1e3, 1e3, yfc)).buffer(-4).buffer(4, quad_segs=24)
    z0 = C['floor']+.2; t = 1.4
    inn = p.buffer(-1.6)
    T = mk(p, z0, C['lip']-2)
    T -= cone_stack(lambda z: inn.buffer(-max(0, 3-(z-z0-t))*.8), z0+t, z0+t+3, 10) + mk(inn, z0+t+3, 50)
    # low back edge, so drains from the cups run in
    T -= mk(box(-1e3, yfc-1.7, 1e3, 1e3).intersection(p.buffer(1)).difference(box(-1e3, -1e3, 1e3, yfc-1.7)), 6.6, 50)
    return T

def pad(kind, h, B=BIG, S=SMALL, C=C):
    q = stadium(0, 0, B['W'], B['D'], -1.2) if kind == 'big' else Point(0, 0).buffer(S['d']/2-.6, quad_segs=48)
    bars = unary_union([box(x-2, -60, x+2, 60) for x in np.arange(-54, 55, 9.0)])
    hole = unary_union([box(x-2, -60, x+2, 60) for x in np.arange(-49.5, 50, 9.0)]).intersection(q.buffer(-4))
    return mk(q.difference(hole), h-1.2, h) + mk(q.intersection(bars), 0, h-1.2)

# ---------------------------------------------------------------- bottles, for pictures and clearance tests only
def hull(m): return m.hull()
def lathe(prof, seg=96):
    p = [(0, prof[0][0])]+[(r, z) for z, r in prof]+[(0, prof[-1][0])]
    return cs(p).revolve(seg)
def big_bottle(press=0.0, B=BIG):
    b = mk(ribbed(stadium(0, 0, B['W']-1.0, B['D']-1.0), .5, 2.0), 0, B['body'])
    c = lathe([(B['body'], 16.6), (B['body']+B['collar_h']-1.5, 15.6), (B['body']+B['collar_h'], 14.2)])
    zc = B['body']+B['collar_h']; zh = zc+B['travel']-press; H = B['total']-press
    h = Manifold.cylinder(zh-zc+6, 4.2).translate((0, 0, zc-3)) + lathe([(zh, 14.2), (zh+1, 14.8), (H-2, 14.8), (H, 13)])
    n = hull(Manifold.cylinder(6.5, 4.4).translate((0, -12, H-10)) + Manifold.cylinder(5.5, 3.0).translate((0, -B['tip']+3, H-11.8)))
    return b, c, h+n
def small_bottle(press=0.0, S=SMALL):
    b = lathe(S['prof']); z = S['neck_z']; zc = z+S['collar_h']; H = S['total']-press
    c = lathe([(z-.5, 13.5), (z+15.5, 13.0), (z+15.6, 8.8), (zc, 8.6)])
    zh = zc+S['travel']-press
    h = Manifold.cylinder(zh-zc+6, 3.4).translate((0, 0, zc-3)) + lathe([(zh, 4.9), (zh+8, 6.0), (H-3.5, 6.2)])
    n = hull(Manifold.cylinder(7, 5.2).translate((0, 0, H-8)) + Manifold.cylinder(4.2, 2.6).translate((0, -S['tip']+2.8, H-7.8)))
    k = hull(Manifold.cylinder(3, 8.5).translate((0, 1, H-4.2)) + Manifold.cylinder(1.5, 5).translate((0, 6, H-1.5)))
    return b, c, h+n+k

def tm(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.array(g.vert_properties)[:, :3], np.array(g.tri_verts), process=False)

def build():
    L = layout(); return L, dict(cradle=cradle(L), deck=deck(L), tray=tray(L), pad_big=pad('big', C['pad']), pad_small=pad('small', C['pad']))

if __name__ == '__main__':
    import os
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); L, P = build(); print({k: np.round(v, 1).tolist() for k, v in L.items()})
    for k, m in P.items():
        t = tm(m); t.export(f'{out}/{k}.stl'); print(k, 'status', m.status(), 'size', np.round(t.extents, 1), 'bodies', len(m.decompose()), 'cm3', round(m.volume()/1000, 1), 'closed', t.is_watertight)
