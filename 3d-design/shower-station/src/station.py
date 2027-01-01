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
C = dict(gap_big=0.8, gap_small=0.7, gap_collar=0.8, wall=3.2, web=3.2, rib=1.2, pitch=10.0, floor=2.8,
         big_floor=7.2, small_floor=26.8, z_big=12.0, z_small=31.0, slope=0.04, fillet=5.0, rim_big=66.0, rim_small=52.0, deck_t=9.0, deck_gap=0.8,
         y_small=-8.0, y_front=-73.5, y_back=40.0, R_back=40.0, lip=20.0, grid_t=3.4, grid_bar=3.6, slide=0.25, bar_front=-33.4, wall_f=3.8, parapet=5.6, cap=7.0, raise_=1.0, plate=1.8, band=(27.0, 42.0),
         tub_d=56.0, tub_h=42.0, tub_min=53.0)
HUG = 38.0      # the station's right end is smooth up to here, where the Vaseline cup hugs it
LABELS = ['Body cream', 'Face cream', 'Cleanser', 'Glycolic acid', 'Toner', 'Sunscreen']
FONT = 'fonts/BarlowCondensed-SemiBold.ttf'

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
    """shallow waves around the outline, a whole number of them, no seam"""
    ring = shapely.orient_polygons(poly, exterior_cw=False).exterior; L = ring.length; n = int(round(L/pitch)); k = 16
    s = (np.arange(n*k)+0.0)/(n*k)*L
    p = shapely.get_coordinates(ring.interpolate(s)); e = .05
    a = shapely.get_coordinates(ring.interpolate((s-e) % L)); b = shapely.get_coordinates(ring.interpolate((s+e) % L))
    t = b-a; t /= np.linalg.norm(t, axis=1)[:, None]; nrm = np.c_[t[:, 1], -t[:, 0]]
    h = depth*(.5+.5*np.cos(2*np.pi*np.arange(n*k)/k))                # soft wave: a cloth follows it, no sharp valley
    q = Polygon(p+nrm*h[:, None]).buffer(0)
    return q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda g: g.area)

def cone_stack(poly_at, z0, z1, n):
    """stack of thin slices: poly_at(z) -> polygon"""
    zs = np.linspace(z0, z1, n+1); out = []
    for a, b in zip(zs[:-1], zs[1:]): out.append(mk(poly_at((a+b)/2), a-.004, b))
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
    L['x0'] = -B['W']/2-gb-w-1.4; L['x1'] = L['small'][-1]+S['d']/2+gs+w+5.6
    # heights
    L['z_big'] = C['z_big']; L['z_small'] = C['z_small']
    L['deck0'] = L['z_big']+B['body']+C['deck_gap']; L['deck1'] = L['deck0']+C['deck_t']
    L['post'] = L['deck0']-0.15; L['top'] = L['deck1']+C['parapet']
    return L

def small_r(z, S=SMALL):
    p = np.array(S['prof']); return np.interp(z, p[:, 0], p[:, 1])

def outline(L, C=C):
    x0, x1, y0, y1 = L['x0'], L['x1'], C['y_front'], C['y_back']
    front = rrect(x0, y0, x1, y1+80, 55.0, 64); back = rrect(x0, y0-80, x1, y1, C['R_back'], 48)
    return front.intersection(back)

def tenons(L, C=C):
    """(x centre, width, y where its slot starts, y of its end): hidden tabs that slide under the thick top of the back wall"""
    B, S = L['big'], L['small']; ye = C['y_back']-2.4; yb, ys = back_faces(C)
    return [(B[0]-27, 14, yb, ye), (B[0]+28.4, 14, yb, ye), ((B[0]+B[1])/2, 14, yb, ye), (B[1]-28.4, 14, yb, ye), (S[0]-22.4, 10, ys, ye)]+[((S[i]+S[i+1])/2, 13, ys, ye) for i in range(3)]
def back_faces(C=C, B=BIG, S=SMALL):
    """front face of the solid back wall: behind the big bottles, behind the small ones"""
    return B['D']/2+C['gap_big']+.5, C['y_small']+S['d']/2+C['gap_small']+1.2
def latch(L, C=C): return dict(t=2.6, slit=2.4, y_root=-18.0, y_hook=21.0, out=2.0)

def house(xc, w, z0, z1, y0, y1, g=0.0, s=4.6):
    """a bar along y with 45 degree shoulders on top: the bar prints face down and its slot prints upright, both without support"""
    a = w/2+g; k = s-g*.4
    return cs([(xc-a, z0-g), (xc+a, z0-g), (xc+a, z1-s+g*.6), (xc+a-k, z1+g), (xc-a+k, z1+g), (xc-a, z1-s+g*.6)]).extrude(y1-y0).rotate((90, 0, 0)).translate((0, y1, 0))

def text(word, x, y, cap, C=C):
    """lettering as a flat shape, centred on x, y; cap = height of a capital in mm"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    import os
    fp = FontProperties(fname=os.path.join(os.path.dirname(os.path.abspath(__file__)), FONT))
    H = TextPath((0, 0), 'H', size=100, prop=fp).get_extents().height; t = TextPath((0, 0), word, size=100*cap/H, prop=fp)
    g = Polygon()
    for q in t.to_polygons(closed_only=True):
        if len(q) > 3: g = g.symmetric_difference(Polygon(q).buffer(0))
    e = g.bounds; return aff.translate(g, x-(e[0]+e[2])/2, y-cap/2)

def plates(L, C=C, B=BIG):
    """name strips: (x0, x1, z0, z1, y of the face, [(word, x)]). one for the station, one for the Vaseline cup"""
    y = -B['D']/2-C['gap_big']-C['wall_f']; z0, z1 = C['band']; xm = L['big'][1]+B['W']/2+C['gap_big']+C['web']/2
    p = [(L['big'][0]-23, L['small'][3]+20.6, z0, z1, y, list(zip(LABELS, L['big']+L['small'])))]
    if 'tub' in L: p.append((L['tub'][0]-17, L['tub'][0]+17, 4.0, 16.0, C['y_front'], [('Vaseline', L['tub'][0])]))
    return p

def recess(p, C=C, ribs=True):
    """cut for a strip in an upright front face. The bottom edge tucks under, the top edge clicks past small bumps; every roof slopes at 45 degrees"""
    x0, x1, z0, z1, y, _ = p; t = C['plate']+.1; r = C['rib']+.2
    m = cs([(y, z0), (y+t, z0-.9), (y+t, z1-t), (y, z1)]).extrude(x1-x0).rotate((90, 0, 90)).translate((x0, 0, 0))
    if ribs: m += cs([(y+.01, z0), (y+.01, z1), (y-r, z1+r), (y-r, z0-r)]).extrude(x1-x0).rotate((90, 0, 90)).translate((x0, 0, 0))
    return m

def bumps(p, C=C):
    x0, x1, z0, z1, y, _ = p; out = Manifold()
    for f in ((.05, .28, .5, .72, .95) if x1-x0 > 60 else (.5,)):
        x = x0+f*(x1-x0); out += cs([(y+.02, z1+.3), (y+.02, z1-.35), (y+.5, z1-.75), (y+1.0, z1-.7), (y+1.2, z1+.3)]).extrude(8).rotate((90, 0, 90)).translate((x-4, 0, 0))
    return out

def strip(p, C=C):
    """the strip and its raised letters, in place on the station"""
    x0, x1, z0, z1, y, words = p; t = C['plate']; g = .15
    S_ = cs([(y, z0+g), (y+t, z0-.9+g), (y+t, z1-t-g), (y, z1-g)]).extrude(x1-x0-2*g).rotate((90, 0, 90)).translate((x0+g, 0, 0))
    I = Manifold(); h = C['raise_']
    for w, x in words:
        k = text(w, x, (z0+z1)/2, C['cap'])
        up = mk(k, -.01, h-.3)+cone_stack(lambda z: k.buffer(-max(0, z-(h-.3))*.7), h-.3, h, 3)      # softened top edge
        I += up.rotate((90, 0, 0)).translate((0, y, 0))
    return S_, I

def basin(q, z0, y0, z1, C=C):
    """pocket with a rounded bottom edge and a floor that falls towards the front"""
    R = C['fillet']; k = C['slope']; pts = []
    for t in np.linspace(0, np.pi/2, 10):                       # every pocket is convex, so a hull of its rings is exact
        r = shapely.get_coordinates(q.buffer(-R*(1-np.sin(t)), quad_segs=32).exterior)[:-1]; z = R*(1-np.cos(t))
        pts.append(np.c_[r, z+z0+k*(r[:, 1]-y0)])
    r = shapely.get_coordinates(q.exterior)[:-1]; pts.append(np.c_[r, np.full(len(r), float(z1))])
    return Manifold.hull_points(np.vstack(pts))

def rails(q, xs, z0, ztop, C=C):
    """two soft ridges, front to back: the bottle stands on them, water runs between them"""
    out = Manifold(); y0, y1 = q.bounds[1]-1, q.bounds[3]+1; h = ztop-z0
    a = np.linspace(-np.pi/4, np.pi/4, 9); r = 3.0; top = [(r*np.sin(t), ztop-r+r*np.cos(t)) for t in a]; e = top[-1][0]+(top[-1][1]-z0)
    for x in xs: out += cs([(-e, z0)]+top+[(e, z0)]).extrude(y1-y0).rotate((90, 0, 0)).translate((x, y1, 0))
    return out ^ mk(q.buffer(1.5), 0, 100)

def cradle(L, B=BIG, S=SMALL, C=C):
    O = outline(L, C); Or = ribbed(O, C['rib'], C['pitch']); w = C['wall']; zp = L['post']
    yb = C['y_back']
    # plan pieces
    bigs = unary_union([stadium(x, 0, B['W'], B['D'], C['gap_big']) for x in L['big']])
    smalls = unary_union([Point(x, C['y_small']).buffer(S['d']/2+C['gap_small'], quad_segs=40) for x in L['small']])
    xm = L['big'][1]+B['W']/2+C['gap_big']+C['web']/2                 # line between the two cups
    yfc = -B['D']/2-C['gap_big']-C['wall_f']                                    # front face of both cups
    cupB = rrect(L['x0'], yfc, xm+C['web']/2+0.6, yb+60, B['D']/2+C['gap_big']+w, 48).intersection(O)
    cupB = cupB.union(box(L['big'][0], 4, xm, yb).intersection(O))
    cupS = rrect(xm-30, yfc, L['x1'], yb+60, 9.0, 48).intersection(O)
    cupBr = ribbed(cupB, C['rib'], C['pitch']).intersection(Or.union(cupB)); cupSr = ribbed(cupS, C['rib'], C['pitch']).intersection(Or.union(cupS))
    inner = O.buffer(-w)
    # 1 floor and low front wall
    hug = box(L['x1']-46, -1e3, 1e3, 14).difference(box(-1e3, yfc-3, L['x1']-3, 1e3)); Os = Or.difference(hug).union(O)                # no ribs where the Vaseline cup hugs the corner
    body = mk(Os, 0, C['floor']) + mk(Os.difference(inner), 0, C['lip'])
    # 2 the two ribbed cups
    z1 = C['band'][1]
    def fade(cup, top, right):
        out = [mk(cup, 0, z1+.5)]; zs = np.r_[np.linspace(z1+.5, z1+12, 24), top]; zs = zs[zs <= top]; zs = np.unique(np.r_[zs, top])
        for a, b in zip(zs[:-1], zs[1:]):
            t = min(1, ((a+b)/2-z1)/12); w_ = ribbed(cup, C['rib']*t*t*(3-2*t), C['pitch']).intersection(Or.union(cup)); out.append(mk(w_.union(cup), a-.004, b))
        return Manifold.batch_boolean(out, m3.OpType.Add)
    body += fade(cupB, C['rim_big'], 0) + fade(cupS, C['rim_small'], 1)
    # 3 back wall, swooping down to the front lip at both ends
    ring = Or.difference(O.buffer(-w)).intersection(box(-1e3, -60, 1e3, 1e3)); zt1 = L['top']
    ys = np.linspace(-16, 15, 57); t = (ys+16)/31; zt = C['lip']+(zt1-C['lip'])*(t**2*(3-2*t))
    pro = np.vstack([[(yb+20, 0)], [(-60, 0)], [(-60, C['lip'])], np.c_[ys, zt], [(yb+20, zt1)]])
    cut = cs(pro).extrude(L['x1']-L['x0']+60).rotate((90, 0, 90)).translate((L['x0']-30, 0, 0))
    # 4 solid back wall with a plain flat front; its thick top hides the bar's tabs
    fb, fs = back_faces(C); xs = L['small'][0]-S['d']/2-C['gap_small']-8.5
    back = box(-1e3, fb, 1e3, 1e3).union(rrect(xs, fs, 1e3, 1e3, 2.5)).intersection(O).difference(bigs.buffer(.01)).difference(smalls)
    slotroom = O.buffer(-w-.35).intersection(box(-1e3, -1e3, 1e3, 1e3))
    body += (mk(ring.intersection(Os), 0, HUG) + mk(ring, HUG, zt1) + mk(back, 0, zt1)) ^ cut
    # 5 pockets: round corners, floor sloping to the front, two smooth rails to stand on, one wide way out under the grid
    for x in L['big']:
        q = stadium(x, 0, B['W'], B['D'], C['gap_big']); y0 = -B['D']/2-C['gap_big']
        body -= basin(q, C['big_floor'], y0, zp+5, C)
        body -= cone_stack(lambda z, q=q: q.buffer(max(0, z-(C['rim_big']-1.6))), C['rim_big']-1.6, C['rim_big']+.3, 6) ^ mk(box(-1e3, -1e3, 1e3, 18), 0, 200)
        body += rails(q, (x-27, x+27), C['big_floor']-1, L['z_big'], C)
        body -= cs([(x-15, C['big_floor']+.05), (x+15, C['big_floor']+.05), (x+15, C['big_floor']+1.5), (x+7.5, C['big_floor']+9), (x-7.5, C['big_floor']+9), (x-15, C['big_floor']+1.5)]).extrude(14).rotate((90, 0, 0)).translate((0, y0+8, 0))
    for x in L['small']:
        q = Point(x, C['y_small']).buffer(S['d']/2+C['gap_small'], quad_segs=48); y0 = C['y_small']-S['d']/2-C['gap_small']
        body -= basin(q, C['small_floor'], y0, zp+5, C)
        body -= cone_stack(lambda z, q=q: q.buffer(max(0, z-(C['rim_small']-1.6)), quad_segs=48), C['rim_small']-1.6, C['rim_small']+.3, 6)
        body += rails(q, (x-10.5, x+10.5), C['small_floor']-1, L['z_small'], C)
        # straight steep chute, 9 mm wide, from the front of the pocket down behind the grid: a straw brush goes right through
        d = np.array([0, y0+6.5-(y0-3.8), 20.0]); p0 = np.array([x, y0-3.8, 9.5]); r = 4.5
        body -= hull(Manifold.sphere(r, 40).translate(tuple(p0+d*1.06))+Manifold.sphere(r, 40).translate(tuple(p0-d*.6))) ^ mk(box(-1e3, -1e3, 1e3, 1e3), 7.2, C['small_floor']+7)
    for q in plates({k: v for k, v in L.items() if k != 'tub'}, C): body = body-recess(q, C)+bumps(q, C)
    # 6 slots for the bar's tabs, open right through the wall so they rinse out
    for xc, wd, y0, y1 in tenons(L, C):
        body -= house(xc, wd, L['deck0'], L['deck1'], y0-8, y1+20, C['slide'])
        body -= hull(house(xc, wd, L['deck0'], L['deck1'], y0-.4, y0-.3, C['slide']+.7)+house(xc, wd, L['deck0'], L['deck1'], y0+1.4, y0+1.5, C['slide']))
    bp = bar_plan(L, C).buffer(.35); ends = box(-1e3, -1e3, L['big'][0]-35.6, 1e3).union(box(L['small'][3]+14.0, -1e3, 1e3, 1e3))
    body -= mk(bp, L['post'], L['deck1']+.35) + mk(bp.intersection(ends), L['post'], zt1+5)          # open above the squeeze arms: no roof to print, nothing to trap
    for side in (0, 1): body -= mk(hook_plan(L, C, side, .35), L['post'], zt1+5)
    # 7 groove for the Vaseline cup, blind at the bottom so lifting the station lifts the cup too
    body -= dock(L, C, C['slide'])
    # 8 feet: recesses for 12 mm stick-on bumpers
    for fx, fy in feet(L, C): body -= mk(Point(fx, fy).buffer(6.4), -1, 0.8)
    return body

def drain(x, z, y0, y1, w=3.2, h=9.0):
    """slim slot with a pointed top, so it prints without support"""
    a = w/2; return cs([(x-a, z), (x+a, z), (x+a, z+h), (x, z+h+a*1.2), (x-a, z+h)]).extrude(y1-y0).rotate((90, 0, 0)).translate((0, y1, 0))

def feet(L, C=C):
    x0, x1 = L['x0'], L['x1']; xm = (x0+x1)/2; yb = C['y_back']-7.4                  # the back ones sit right at the edge, against tipping
    return [(x0+34, -56), (x1-34, -56), (xm-55, -65), (xm+55, -65), (x0+46, yb), (x1-46, yb), (xm-50, yb), (xm+50, yb), (x0+12, -4), (x1-14, 6)]

def dock(L, C=C, g=0.0):
    """upright dovetail under the right-hand end: set the station down over the cup's tongue. A small bead clicks, so the cup comes along when the station is lifted"""
    x = L['x1']+.3; d = 4.6; y = -10.0; a, b_ = 5.0+g, 7.2+g; zt = 13.0+(g+.4 if g else 0)
    m = mk(Polygon([(x+.01, y-a), (x-.3, y-a), (x-d-g, y-b_), (x-d-g, y+b_), (x-.3, y+a), (x+.01, y+a)]), -1 if g else 0, zt)
    if g: m += cone_stack(lambda z: Polygon([(x+.01, y-a+(z-zt)), (x-d-g, y-b_+(z-zt)*1.0), (x-d-g, y+b_-(z-zt)), (x+.01, y+a-(z-zt))]), zt, zt+4.6, 23)      # peaked roof
    r = .55 if g else .5; bead = cs([(-r, 0), (0, r), (r, 0), (0, -r)]).extrude(8).rotate((90, 0, 0)).translate((x-d-(g if g else 0), y+4, 8.0)); return m+bead

def bar_plan(L, C=C):
    """everything of the bar that is not a tab"""
    fb, fs = back_faces(C); xs = L['small'][0]-SMALL['d']/2-C['gap_small']-8.5
    z = box(-1e3, C['bar_front'], xs-.4, fb-.4).union(box(xs-5, C['bar_front'], 1e3, fs-.4))
    e = box(-1e3, C['bar_front'], L['big'][0]-36, 27).union(box(L['small'][3]+14.4, C['bar_front'], 1e3, 27))       # the two ends run back beside the hooks
    return outline(L, C).buffer(-C['wall']-.55).intersection(z.union(e))

def hook_plan(L, C=C, side=0, g=0.0):
    """squeeze latch: a hook on the outside edge of a springy arm, one at each end of the bar"""
    la = latch(L); O = outline(L, C).buffer(-C['wall']-.55); yh = la['y_hook']
    band = O.buffer(la['out']+g).difference(O.buffer(-.3))
    q = band.intersection(Polygon([(-1e3, yh-3.2-g), (1e3, yh-3.2-g), (1e3, yh+4+g*3), (-1e3, yh+4+g*3)]))
    mid = (L['x0']+L['x1'])/2
    q = q.intersection(box(-1e3, -1e3, mid, 1e3) if side == 0 else box(mid, -1e3, 1e3, 1e3))
    if g == 0:                                                      # slope the leading (back) edge so it rides in by itself
        e = O.buffer(la['out']).difference(O); s_ = -1 if side == 0 else 1
        x = L['x0']+C['wall']+.55 if side == 0 else L['x1']-C['wall']-.55
        cutr = Polygon([(x+s_*8, yh-1.2), (x-s_*30, yh+12), (x-s_*30, yh+30), (x+s_*8, yh+30)])
        q = q.difference(cutr.difference(O))
    return q

def deck(L, B=BIG, S=SMALL, C=C):
    """the lock bar: slides in from the front, under the pump heads; """
    O = outline(L, C); d0, d1 = L['deck0'], L['deck1']; T = tenons(L, C); la = latch(L); inn = O.buffer(-C['wall']-.55)
    p = bar_plan(L, C)
    necks = unary_union([LineString([(x, y), (x, 80)]).buffer(d/2+C['gap_collar'], quad_segs=48) for x, y, d in [(x, 0, B['collar']) for x in L['big']]+[(x, C['y_small'], S['collar']) for x in L['small']]])
    p = p.difference(necks); p = p.buffer(-1.5, quad_segs=16).buffer(1.5, quad_segs=16); p = max(p.geoms, key=lambda g: g.area) if p.geom_type != 'Polygon' else p
    # squeeze arms: a slit just inside each end, open at the back
    yb = la['y_hook']+5.5; mid = (L['x0']+L['x1'])/2; arms = []
    for side, half in ((0, box(-1e3, -1e3, mid, 1e3)), (1, box(mid, -1e3, 1e3, 1e3))):
        slit = inn.buffer(-la['t']).difference(inn.buffer(-la['t']-la['slit'])).intersection(half).intersection(box(-1e3, la['y_root'], 1e3, 1e3)).intersection(box(-1e3, -1e3, L['big'][0]-30, 1e3).union(box(L['small'][3], -1e3, 1e3, 1e3)))
        end = Point(slit.bounds[0]+la['slit']/2 if side == 0 else slit.bounds[2]-la['slit']/2, la['y_root']).buffer(la['slit']/2+.4)
        arm = inn.difference(inn.buffer(-la['t'])).intersection(half).intersection(box(-1e3, la['y_root']-2, 1e3, yb))
        p = p.difference(slit).difference(end); p = p.union(arm).union(hook_plan(L, C, side))
    p = p.buffer(.01).buffer(-.01); p = max(p.geoms, key=lambda g: g.area) if p.geom_type != 'Polygon' else p
    ch = 1.0
    D = cone_stack(lambda z: p.buffer(-max(0, z-(d1-ch))), d1-ch, d1, 5) + mk(p, d0, d1-ch)
    for xc, wd, y0, y1 in T:
        D += house(xc, wd, d0, d1, y0-4, y1-1.5) + hull(house(xc, wd, d0, d1, y1-1.6, y1-1.5)+house(xc, wd-1.6, d0+.8, d1-.8, y1-.1, y1))
    D -= mk(necks, d0-1, d1+1)
    for x in L['small']:
        def seat(z, x=x):
            r = max(small_r(z-L['z_small'], S)+C['deck_gap'], 1)
            return LineString([(x, C['y_small']), (x, 80)]).buffer(r, quad_segs=48)
        D -= cone_stack(seat, d0-.1, min(d1, L['z_small']+S['neck_z']-1.0), 10)
    return D

def tubcup(L, C=C):
    """holder for a small Vaseline tub: same lip, ribs and rising back as the station"""
    R = C['tub_d']/2+1.0; w = 5.0; x0 = L['x1']+.3; cx = x0+R+3.4; y0 = C['y_front']; cy = y0+13.0+R; y1 = cy+R+w
    big = rrect(x0-90, y0, cx+R+w, y1, 18, 48); c = Point(cx, cy); top = 38.0; f0 = C['floor']
    keep = outline(L, C).buffer(.3).union(box(-1e3, -1e3, x0-46, 1e3)).union(box(-1e3, -19, L['x1'], 1e3))
    ribs = ribbed(big, C['rib'], C['pitch']).difference(box(cx-17.6, -1e3, cx+17.6, y0)).difference(keep); ribs = max(ribs.geoms, key=lambda g: g.area) if ribs.geom_type != 'Polygon' else ribs
    y1 = big.bounds[3]; out = big
    L['tub'] = (cx, cy)
    ys = np.linspace(cy-10, cy+18, 40); t = (ys-ys[0])/(ys[-1]-ys[0]); zt = C['lip']+(top-C['lip'])*(t**2*(3-2*t))
    cut = cs(np.vstack([[(y1+20, 0)], [(y0-20, 0)], [(y0-20, C['lip'])], np.c_[ys, zt], [(y1+20, top)]])).extrude(200).rotate((90, 0, 90)).translate((x0-20, 0, 0))
    well = c.buffer(R, quad_segs=64)
    T = (mk(ribs, 0, top) ^ cut) - basin(well, f0+.6, cy-R, 60, C)
    T += rails(well, (cx-13, cx+13), f0-.5, f0+5.0, C)
    T -= cone_stack(lambda z: c.buffer(R+max(0, z-(C['lip']-1.2)), quad_segs=64), C['lip']-1.2, C['lip']+.2, 4) ^ mk(box(-1e3, -1e3, 1e3, cy-12), 0, 90)
    T -= cs([(cx-15, 70), (cx-15, 31), (cx-8, 24), (cx+8, 24), (cx+15, 31), (cx+15, 70)]).extrude(40).rotate((90, 0, 0)).translate((0, y1+20, 0))   # finger scoop
    T += dock(L, C) + (mk(box(x0, -19, x0+4, -1), 0, 14) - basin(well, f0+.6, cy-R, 60, C))
    q = plates(L, C)[1]; return T-recess(q, C, False)+bumps(q, C)

def trough(L, C=C, B=BIG):
    """plan shape of the space in front of the cups"""
    yfc = -B['D']/2-C['gap_big']-C['wall_f']-C['rib']-0.5
    return outline(L, C).buffer(-C['wall']-0.5).intersection(box(-1e3, -1e3, 1e3, yfc)).buffer(-3).buffer(3, quad_segs=24), yfc

def tray(L, C=C, B=BIG):
    """drip tray with the grid sitting in its rim. One finger under the cross bar in the middle lifts both, level"""
    p, yfc = trough(L, C); z0 = C['floor']+.2; t = 1.4; top = C['lip']-.4; zg = top-C['grid_t']; w0, w1 = 3.2, 1.4; R = 4.0
    inn = p.buffer(-w0); T = mk(p, z0, top) - mk(p.buffer(-w1), zg, 60) - mk(inn, z0+t+R, 60)
    T -= cone_stack(lambda z: inn.buffer(-(R-np.sqrt(max(0, R*R-(R-(z-z0-t))**2)))), z0+t, z0+t+R, 10)
    for x, w in [(x, 34) for x in L['big']]+[(x, 15) for x in L['small']]:                   # where the pockets drain in
        T -= mk(rrect(x-w/2, yfc-w0-1, x+w/2, yfc+6, .5), C['big_floor']-.5, 60)
    xm = (L['x0']+L['x1'])/2; ya, yb = p.bounds[1], p.bounds[3]; H = 8.0                       # cross bar on 45 degree haunches
    T += (cs([(ya, zg-3.4), (ya, zg-3.4-H), (ya+w0, zg-3.4-H), (ya+w0+H, zg-3.4), (yb-w0-H, zg-3.4), (yb-w0, zg-3.4-H), (yb, zg-3.4-H), (yb, zg-.2), (ya, zg-.2)]).extrude(9).rotate((90, 0, 90)).translate((xm-4.5, 0, 0)) ^ mk(p, 0, 60))
    return T

def grid(L, C=C):
    """slim bars, front to back, same spacing as the waves outside, with a finger opening each side of the tray's cross bar"""
    p, _ = trough(L, C); z1 = C['lip']-.4; z0 = z1-C['grid_t']; g = p.buffer(-1.4-.35); q = g.buffer(-3.4)
    xm = (L['x0']+L['x1'])/2; xs = xm+np.arange(-22, 23)*C['pitch']; bars = unary_union([box(x-C['grid_bar']/2, -1e3, x+C['grid_bar']/2, 1e3) for x in xs]).intersection(g)
    yc = (p.bounds[1]+p.bounds[3])/2; hole = rrect(xm-24, yc-10.5, xm+24, yc+10.5, 10.4)
    k = g.difference(q).union(bars).difference(hole).union(hole.buffer(3.0).difference(hole).intersection(g)); k = k.buffer(-.6).buffer(1.2).buffer(-.6)
    e = .6; return mk(k, z0, z1-e)+cone_stack(lambda z: k.buffer(-max(0, z-(z1-e))*.9), z1-e, z1, 3)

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

def tub(C=C):
    return lathe([(0, C['tub_d']/2-2), (2, C['tub_d']/2-1), (25, C['tub_d']/2-1)]), lathe([(25.2, C['tub_d']/2), (C['tub_h']-1, C['tub_d']/2), (C['tub_h'], C['tub_d']/2-1)])

def build():
    L = layout(); T = tubcup(L); out = dict(cradle=cradle(L), deck=deck(L), tubcup=T, tray=tray(L), grid=grid(L))
    for n, q in zip(('a', 'b'), plates(L)): out['strip_'+n], out['letters_'+n] = strip(q)
    return L, out

if __name__ == '__main__':
    import os
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); L, P = build(); print({k: np.round(v, 1).tolist() for k, v in L.items()})
    for k, m in P.items():
        t = tm(m); t.export(f'{out}/{k}.stl'); print(k, 'status', m.status(), 'size', np.round(t.extents, 1), 'bodies', len(m.decompose()), 'cm3', round(m.volume()/1000, 1), 'closed', t.is_watertight)
