"""Bathroom stations: a teeth unit and a shaving unit, one each side of the basin. All sizes in mm. x = along it, y = front(-) to back(+), z = up.
Ribs, lip, grid and letters follow the skincare station. Nothing sits under a pump but the grid.
Long thin things LEAN: each pocket tips back 8 degrees into a V-shaped groove that runs up a backrest, so weight pulls the thing to the same place whatever its size. The toothpaste stands on its cap in the same kind of groove (tube_sim.py).
The shaving can leans in a wide rounded groove, so 49 to 55 mm cans all touch on two lines. The comb slot has a printed leaf spring. Pump bottles stand upright in close round pockets. The base has a closed room for steel nuts and sand under the draining BOARD, so the units stand on an open counter.
Parts: BASE, BOARD (sealed in with silicone over the weight), HOLDER (every pocket open at the bottom, clicks in), and GRID on its TRAY (one lift).
Change the numbers in ITEMS after measuring the real things, then run: python bath.py OUTDIR"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import *
# ------------------------------------------------------------ the ten things and where each number came from
ITEMS = dict(
    soap  = dict(W=62.0, D=62.0, R=31.0, body=118.0, tip=40.0, total=162.0),                   # 300 ml clear PET Boston pump bottle, needsupplies.com.au; pump reach ESTIMATED. Other bottles: W, D and corner radius R, e.g. W=100, D=55, R=12
    mouth = dict(W=62.0, D=62.0, R=31.0, body=118.0, tip=40.0, total=162.0),                   # the same bottle
    brush = dict(d=16.0, n=2, L=190.0),                                        # largest handle; 9 to 16 across settles in the V. Electric handles: set d=31
    paste = dict(d=40.0, L=175.0),                                             # largest tube. Tubes of 28 to 40 across settle in the same groove
    floss = dict(W=56.0, T=17.0, H=55.0),                                      # ESTIMATE; the Oral-B 50 m box is under 17 thick
    can   = dict(d=53.0, big=55.0, L=184.0),                                    # Gillette can measured 52.8 (makerworld 702327), 53 (561532), 52 (ebay.de); 195 g photo is 3.48 x as tall as wide. big = largest that goes in
    razor = dict(W=14.0, T=14.0, L=137.0, end=10.5, grip=11.8, waist=9.4, neck=18.6, head=41.5),   # Gillette Mach3: scaled off an inch mat in toolsofmen.com's photo, 5.4 in long. Thickness (about 12) ESTIMATED; W = largest handle that goes in
    blade = dict(W=28.0, T=12.0, L=161.6, edge=77.0),                          # closed 161.6 x 23.7 x 10.5 in a museum record; Boker closed 159, edge 77
    comb  = dict(W=41.0, T=5.5, thin=2.5, L=185.0),                            # combs found: 3 to 5.25 thick, 23 to 40 wide, 112 to 200 long. The spring takes up the difference
    clip  = [dict(W=20.0, T=19.0, L=87.5), dict(W=17.8, T=17.0, L=63.9)])      # Kmart OXX clipper set
C = dict(wall=3.2, gap=0.8, rib=1.2, pitch=10.0, floor=2.8, lip=23.4, y_front=-73.5, y_back=48.0, R_front=55.0, R_back=24.0, top=118.0, hb=115.4, tower=129.4, lean=8.0, lean_f=8.0, face=9.0,
         play=0.4, hw=2.6, web=2.6, split=0.5, front=4.0, front_pump=2.8,                                  # holder: play to the base, outer wall, walls between pockets, front wall
         mid=87.4, collar=13.5, raise_=1.0, cap=6.6,
         ridge=22.4, back_v=20.8, front_v=18.2, ridge_w=3.6, cove=3.0, rest=19.6, tooth_z=23.8, lap=3.4, bead=0.75, room=14.8, cell=25.0, cw=2.4,
         grid_t=3.4, grid_bar=3.6)
IN = C['y_back']-C['wall']; BACK = IN-C['play']; HB = BACK-C['hw']               # base's back wall inside, holder's back face, deepest point of the grooves
SIDE = C['wall']+C['play']+C['hw']; EDGE = 8.4                                  # first pocket starts here; draining board runs this far past the holder
TL, TF = np.tan(np.radians(C['lean'])), np.tan(np.radians(C['lean_f']))
def yb(z, top=None): return HB+(z-(top or C['hb']))*TL                           # the line every leaning thing rests its back on
def outline(W):
    a = rrect(0, C['y_front'], W, C['y_back']+80, C['R_front'], 64); b = rrect(0, C['y_front']-80, W, C['y_back'], C['R_back'], 48); return a.intersection(b)
def biggest(p): return max(p.geoms, key=lambda g: g.area) if p.geom_type != 'Polygon' else p
def bars(W, every=1): xs = np.arange(-20, 21)*C['pitch']+W/2; return xs[::every]
# ------------------------------------------------------------ base, tray, grid
def trough(W, H):
    """plan of the front channel; H = plan of the holder with its ribs"""
    p = outline(W).buffer(-C['wall']).difference(H.buffer(EDGE)).intersection(box(-1e3, -1e3, 1e3, 0)); return biggest(p.buffer(-3.5).buffer(3.5, quad_segs=24))
def base(W, H, beads):
    O = outline(W); Or = ribbed(O, C['rib'], C['pitch']); I = O.buffer(-C['wall'], quad_segs=32); lip, top, yb = C['lip'], C['top'], C['y_back']; T = trough(W, H)
    ys = np.linspace(-2, 40, 57); t = (ys+2)/42; zt = lip+(top-lip)*(t**2*(3-2*t))
    cut = along_x(np.vstack([[(yb+20, 0)], [(-90, 0)], [(-90, lip)], np.c_[ys, zt], [(yb+20, top)]]), -30, W+30)
    B = (mk(Or.difference(I), 0, top) ^ cut)+mk(Or, 0, C['floor']); yE = T.bounds[3]
    # draining board: level ridges, valleys that fall towards the front
    D = I.buffer(.5).difference(T); y9 = yE+C['lap']; sl = lambda y: C['front_v']+(C['back_v']-C['front_v'])*(y-y9)/(IN-y9)
    B += mk(D, C['floor']-.5, 60) ^ along_x([(-90, 0), (70, 0), (70, sl(70)), (-90, sl(-90))], -10, W+10)
    lz = C['front_v']-C['lap']; over = D.buffer(-.6).buffer(.6).union(T).buffer(.05).buffer(-.05); B -= stack(lambda z: T.buffer(max(.001, z-lz)).intersection(over), lz, C['front_v']+.05, 14)                                     # 45 degree edge that the tray laps over
    hold = H.buffer(2.7); shelf = H.buffer(EDGE-C['lap']); rd = []
    for i, x in enumerate(bars(W)):
        r = box(x-C['ridge_w']/2, -90, x+C['ridge_w']/2, 60).intersection(D)
        if r.is_empty: continue
        rd += [mk(r.intersection(shelf), C['room']+.1, C['rest']), mk(r.intersection(hold), C['rest']-.1, C['ridge'])]
        if (i-5) % 3 == 0: rd += [mk(r.intersection(hold).difference(H.buffer(C['play']+.1)).intersection(box(-1e3, -1e3, 1e3, 0)), C['ridge']-.1, C['tooth_z'])]          # raised ends stop the holder sliding forward
    B += add(rd)
    # rounded inside corners, 3 on the board and 2.5 in the channel
    r = C['cove']; cove = lambda P, z0, r: stack(lambda z: P.buffer(.3).difference(P.buffer(-max(.001, r-(max(0, r*r-(r-(z-z0))**2))**.5), quad_segs=24)), z0, z0+r, 9)
    B += (cove(I, C['front_v']-1, r+3) ^ mk(D, 0, 60)) ^ mk(box(-9, -90, W+9, 70), 0, C['back_v']-.4); ch = T; B += cove(ch, C['floor']-.01, 2.5) ^ mk(I.difference(H.buffer(EDGE+3)), 0, 9)
    for x in beads: b = C['bead']+C['play']; z = C['hb']-1.05; B += along_x([(IN+.1, z-b*0), (IN-b, z+b), (IN-b, z+b+.6), (IN+.1, z+2.2*b+.6)], x-12, x+12)     # two soft beads the holder clicks under
    for p in feet(W): B -= mk(Point(p).buffer(6.4), -1, .8)
    # the weight room: everything of the draining board above C['room'] is a separate plate; below it, cells one steel nut wide
    zr = C['room']; Din = D.intersection(I.buffer(-.3)).buffer(-.01); up = mk(Din.union(T).intersection(I.buffer(-.3)), zr, C['back_v']+7); board = biggest3(B ^ up); keep = mk(I.difference(T.buffer(-.01)).intersection(I.buffer(-.01)), zr-.01, C['back_v']+7); wallpart = mk(O.buffer(9).difference(I), 0, 300)
    B = (B-(keep-wallpart))
    cav = biggest(D.buffer(-C['cw']).difference(T.buffer(C['cw']+.8)).buffer(-3).buffer(3)); n = max(2, round((W-2*C['wall'])/C['cell'])); xs = np.linspace(cav.bounds[0]-C['cw']/2, cav.bounds[2]+C['cw']/2, n+1)[1:-1]; ribs = unary_union([box(x-C['cw']/2, -200, x+C['cw']/2, 200) for x in xs])
    cells = cav.difference(ribs); cells = unary_union([g.buffer(-1.5).buffer(1.5) for g in cells.geoms]); B -= mk(cells, C['floor'], zr+.1)
    tabs = [box(x-1.2, y-6, x+1.2, y+6) for x in (xs[0], xs[-1]) for y in (0, 26)]; B += mk(unary_union(tabs), zr-.5, zr+1.6); board -= mk(unary_union([t.buffer(.3, join_style=2) for t in tabs]), zr-1, zr+1.8)
    beads_ = [q for q in (B.decompose())]; B = max(beads_, key=lambda q: q.volume())
    return B, T, board, cells
def feet(W): return [(12, 24), (W-12, 24), (24, -49), (W-24, -49), (W/2-22, -64.5), (W/2+22, -64.5), (34, 39), (W-34, 39)]
def tray(T, W, hx):
    """rounded inside, 45 degree back wall that lies over the edge of the draining board, so every drip lands inside; lifts straight up"""
    g = .45; I = outline(W).buffer(-C['wall']-.5); lz = C['front_v']-C['lap']+g; z0 = C['floor']+.2; t = 1.0; zb = C['front_v']-.35; zr = C['lip']-.4-C['grid_t']
    out = lambda z: T.buffer(-.5 if z <= lz-.5 else min(-.5+(z-lz+.5), 3.0)).intersection(I); p0 = out(0); wall = 1.6
    S = stack(lambda z: p0.buffer(-max(0, 2.4-(z-z0))), z0, z0+2.4, 8)+stack(out, z0+2.39, zb, 16)+mk(out(99).difference(out(zb).buffer(0).difference(p0)), zb-.01, zr)
    ins = lambda z: out(z).buffer(-wall if z <= lz-.5 else -wall-.3); r = 3.0; f = lambda z: r-(max(0, r*r-(r-(z-z0-t))**2))**.5
    S -= stack(lambda z: ins(0).buffer(-f(z)) if z < z0+t+r else ins(z), z0+t, zr+.1, 30)
    back = T.buffer(6).difference(T.buffer(-.5-wall-.8)).intersection(box(-1e3, T.bounds[3]-7, 1e3, 1e3)); S = S-mk(back, zb, 60)
    ch = out(0).buffer(-.8).intersection(box(hx-4.5, -200, hx+4.5, 200)).bounds; y0, y1 = ch[1], ch[3]; zg = C['lip']-.4; q = 4.2                               # bar across the middle: one finger under it lifts tray and grid together
    S += along_x([(y0, zr-3-6), (y0+6, zr-.4), (y1-6, zr-.4), (y1, zr-3-6), (y1, zr-.05), (y1-q, zr-.05), (y1-q, zg-.6), (y1-q-.6, zg), (y0+q+.6, zg), (y0+q, zg-.6), (y0+q, zr-.05), (y0, zr-.05)], hx-4.5, hx+4.5); return max(S.decompose(), key=lambda q: q.volume())
def grid(T, W, H, hole):
    p = outline(W).buffer(-C['wall']-.5).difference(H.buffer(2.7+.5)).intersection(box(-1e3, -1e3, 1e3, T.bounds[3]+C['lap']+2.2)); p = biggest(p.buffer(-3).buffer(3, quad_segs=16))
    z1 = C['lip']-.4; z0 = z1-C['grid_t']; q = p.buffer(-3.0); xs = bars(W); br = unary_union([box(x-C['grid_bar']/2, -1e3, x+C['grid_bar']/2, 1e3) for x in xs]).intersection(p)
    h = q.intersection(box(hole-22, -200, hole+22, 200)).buffer(-6).buffer(6, quad_segs=16); g = p.difference(q).union(br).difference(h).union(h.buffer(2.6).difference(h).intersection(p))
    return mk(g, z0, z1-.5)+stack(lambda z: g.buffer(-max(0, z-(z1-.5))*.8), z1-.5, z1, 2)
# ------------------------------------------------------------ holder
def plan(W, x0, x1, yf, r):
    """plan of one cup block: ribs where it faces out, plain where it meets the base"""
    I = outline(W).buffer(-C['wall']-C['play'], quad_segs=32); q = rrect(x0, yf, x1, BACK+60, r, 48).intersection(I); return q
def body(W, parts, lim=None, z0=None):
    """parts = [(plan, rim)]: ribs up to a smooth collar that carries the raised name"""
    lim = lim or outline(W).buffer(-C['wall']-C['play'], quad_segs=32); d = C['rib']; e = .8; out = []; z0 = z0 or C['ridge']+.1; tot = unary_union([q for q, _ in parts]); R = ribbed(biggest(tot), d, C['pitch']).intersection(lim)
    for q, z in parts:
        far = tot.difference(q).buffer(.02); mine = lambda g: g.difference(far); rib = mine(R).intersection(q.buffer(d+.1)); col = mine(q.buffer(d, quad_segs=24).intersection(lim)); zc = z-C['collar']
        out += [stack(lambda s: rib.buffer(-max(0, 1.0-(s-z0))), z0, z0+1.0, 5), mk(rib, z0+.99, zc-11.99), mk(mine(q), zc-12, z-e), stack(lambda s: mine(ribbed(biggest(tot), d, C['pitch'], np.clip((s-zc+12)/12, 0, 1)).intersection(lim)).intersection(q.buffer(d+.1)), zc-12, zc, 14), mk(col, zc-.01, z-e), stack(lambda s: col.buffer(-(s-(z-e))), z-e, z, 4)]
    return add(out), R.union(tot)
def through(q, z, z0=None):
    """a pocket open at both ends, both edges eased"""
    e = .8; z0 = z0 or C['ridge']; return mk(q, z0-1, z+80)+stack(lambda s: q.buffer(max(0, s-(z-e))), z-e, z+.3, 5)+stack(lambda s: q.buffer(max(0, e-(s-z0))), z0-.1, z0+e, 4)
def name(word, x, z, y):
    """raised letters on an upright face at y; pushed up at 45 degrees so their undersides print without support"""
    return mk(text(word, 0, 0, C['cap']), 0, C['raise_']+.4).transform(np.array([[1, 0, 0, x], [0, 0, -1, y+.4], [0, 1, 1, z-C['cap']/2-.4]], float))
def backrest(q):
    """slanted wall above the pockets that the grooves run up"""
    m, h, f = C['mid'], C['hb'], C['face']; e = 1.0; g = lambda z: yb(z)-f; prof = [(g(m-3), m-3), (g(h-e), h-e), (g(h)+e, h), (BACK-e, h), (BACK, h-e), (BACK, m-3)]; return along_x(prof, -20, 400) ^ mk(q, m-4, h+1)
def vee(half, a, front, r=1.6, rf=6.0):
    """plan of a leaning pocket: a V (each side a degrees off straight back) that opens to 2*half wide, tip at y=0, front edge at -front"""
    d = half/np.tan(np.radians(a)); p = Polygon([(0, 0), (half, -d), (half, -front), (-half, -front), (-half, -d)]); p = p.buffer(-r, join_style=2).buffer(r, quad_segs=12)
    rf = min(rf, half-.1, (front-d)-.1); return p.union(box(-half, -front, half, -front+rf+1)).difference(box(-half-1, -front-1, half+1, -front+rf)).union(rrect(-half, -front, half, -front+2*rf+.01, rf, 24)).buffer(.01).buffer(-.01) if rf > 1 else p
def lean_at(q, x, z, top=None):
    """a leaning pocket's plan at height z: its back follows the rest line, lean_f below lean would open its front, but then thin things could fall forward and stay there"""
    e = max(0, z-C['ridge'])*(TL-TF)*(top is None); c = -max(6, -q.bounds[1]*.55); f = shapely.transform(q, lambda v: np.c_[v[:, 0], v[:, 1]-np.where(v[:, 1] < c, e, 0)]); return aff.translate(f, x, yb(z, top))
def leaning(q, x, rim, top=None):
    z0, z1 = C['ridge']-1, 220; h = (mk(lean_at(q, x, z0, top), z0, z0+.01)+mk(lean_at(q, x, z1, top), z1-.01, z1)).hull(); e = .8; cut = mk(box(x-90, -200, x+90, yb(rim)-C['face']-.4), 0, 300) if top is None else Manifold.cube((900, 900, 900), True)
    return h+(stack(lambda s: lean_at(q, x, s, top).buffer(max(0, s-(rim-e))), rim-e, rim+.3, 5) ^ cut)+stack(lambda s: lean_at(q, x, s, top).buffer(max(0, e-(s-C['ridge']))), C['ridge']-.1, C['ridge']+e, 4)
# ------------------------------------------------------------ the two units
def pocket(b, x, back): g = C['gap']; return rrect(x-b['W']/2-g, back-b['D']-2*g, x+b['W']/2+g, back, min(b['R']+g, b['W']/2+g-.01, b['D']/2+g-.01), 64)
def fins(x0, x1, ys, top, y0):
    """thin upright walls across a pocket, stepped to the lean: a short thing stands on them so it can be pinched, water runs past. top is the height at y0"""
    out = []
    for y in ys: t = top+(y0-y)*TL; out += [mk(box(x0-.6, y-1.4, x1+.6, y+1.4), C['ridge']+.1, t-1), stack(lambda z: box(x0-.6, y-1.4+(z-t+1), x1+.6, y+1.4-(z-t+1)), t-1, t, 4)]
    return add(out)
def columns(ws):
    x = SIDE; out = []
    for w in ws: out.append(x+w/2); x += w+C['web']
    return out, x-C['web']+SIDE
CELLS = {}
def flat(m, z):
    """flat cut through a solid"""
    a = lambda q: np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]); p = m.slice(z).to_polygons(); return unary_union([Polygon(q).buffer(0) for q in p if a(q) > 0]).difference(unary_union([Polygon(q).buffer(0) for q in p if a(q) < 0]))
def no_slivers(m, z0, z1, n):
    """takes off anything thinner than one printed line between two heights"""
    far = Manifold.cube((900, 900, 900), True); keep = stack(lambda z: flat(m, z).buffer(-.27).buffer(.32), z0, z1, n); return m ^ (keep+far.trim_by_plane((0, 0, -1), -z0)+far.trim_by_plane((0, 0, 1), z1))
def filling(cells):
    """M12 steel nuts (18 across, 10.8 tall, 17 g) in a row down each cell, dry sand poured round them -> nuts, grams of sand, centre"""
    g = list(cells.geoms) if hasattr(cells, 'geoms') else [cells]; n = [int((q.bounds[3]-q.bounds[1]-1)//18.6) if q.bounds[2]-q.bounds[0] > 18.6 else 0 for q in g]; h = C['room']-C['floor']; ml = cells.area*h/1000-sum(n)*17/7.85
    return sum(n), ml*1.5*.9, (cells.centroid.x, cells.centroid.y, C['floor']+h/2)
def finish(W, H, P_, ink, beads, hx):
    B, T, bd, cells = base(W, P_, beads); CELLS[W] = cells; bd = biggest3(no_slivers(bd, C['back_v']-.4, bd.bounding_box()[5]+.1, 14)); t = tray(T, W, hx); g = grid(T, W, P_, hx)
    crop = mk(box(-9, -99, W+9, 0), 0, 27); near = (B+bd) ^ crop; grow = add([near.translate(v) for v in ((0, 0, 0), (.4, 0, 0), (-.4, 0, 0), (0, .4, 0), (0, -.4, 0), (0, 0, -.5), (0, 0, -1), (0, 0, -2), (0, 0, -4))])      # 0.4 of air all round the tray
    return dict(base=B, board=bd, holder=H, ink=add(ink)-H, tray=biggest3(t-grow), grid=biggest3(g-grow))
def biggest3(m): return max(m.decompose(), key=lambda q: q.volume())
def zlab(): return C['mid']-C['collar']/2+.9
def paste_plan(): return vee(22.0, 60, 45.6, 2.0, 16.0)
def round_plan(d): return vee(d/2+.8, 45, d*1.207+.9, 1.6, d/2-1)
def flat_plan(T, W): return rrect(-T/2, -W, T/2, 0, min(T/2-.05, 4.0), 24)
def can_plan(d, r=20.0):
    """wide V, 60 degrees each side, its tip rounded so it takes less depth; y=0 is the back of the rounded tip"""
    k = r*(1/np.sin(np.radians(60))-1); return aff.translate(vee(d/2+1.3, 60, d/2*(1+1/np.sin(np.radians(60)))+1.9, r, d/2-1.5), 0, k)
def blade_plan(T, W): return Polygon([(3.5, 0), (T/2, -(T/2-3.5)*2), (T/2, -W), (-T/2, -W), (-T/2, -(T/2-3.5)*2), (-3.5, 0)]).buffer(-1, join_style=2).buffer(1, quad_segs=12)      # narrows at the back, so the closed razor centres itself
LEAF = dict(slot=7.0, t=.84, root=36.0, tip=9.0, h=38.0, air=.66)              # comb slot width; leaf 2 printed lines thick, tied to the wall 36 from the back, free end 9 from the back, 38 tall
def leaf_line(p):
    """centre line of the leaf in plan when its free end stands p in from the wall it grows from (the +x wall)"""
    L = LEAF; t = np.linspace(0, 1, 25); x = L['slot']/2-L['t']/2-p*(t**2*(3-t)/2); y = -L['root']+t*(L['root']-L['tip']); return LineString(np.c_[x, y])
def leaf_plan(p):
    L = LEAF; w = L['slot']/2; root = Polygon([(w+.5, -L['root']-3), (w-L['t'], -L['root']), (w-L['t'], -L['root']+1.2), (w, -L['root']+4), (w+.5, -L['root']+4)]); return leaf_line(p).buffer(L['t']/2, cap_style=1).union(root)
PRESS = None                                                                  # thickness of a comb that is in the slot, for pictures and clearance checks; None = the leaf as printed
def leaf(x):
    """the spring that presses a comb against the far wall. At rest it leaves room for the thinnest one; the top 9 mm ease back towards the wall so a comb drops in"""
    L = LEAF; I = ITEMS['comb']; z0 = C['ridge']; h = L['h']; p1 = L['slot']-I['thin']-L['t']+.3; p0 = L['slot']-I['T']-L['t']-.05; at = lambda s: p1-(p1-p0)*np.clip((s-(h-9))/9, 0, 1)
    if PRESS: q = L['slot']-PRESS-L['t']-.06; at = lambda s: min(q, p1-(p1-p0)*np.clip((s-(h-9))/9, 0, 1)); p1_ = min(p1, q)
    else: p1_ = p1
    m = mk(leaf_plan(p1_), 0, h-9)+stack(lambda s: leaf_plan(at(s)), h-9.001, h, 18); sh = np.array([[1, 0, 0, x], [0, 1, TL, yb(z0)], [0, 0, 1, z0]], float); return m.transform(sh)
def clip_plan(c): h = c['W']/2+1.2; return vee(h, 60, h/np.tan(np.radians(60))+c['T']+.8, 1.2, 4.0)
def teeth():
    d, mid = C['rib'], C['mid']; I = ITEMS; b, t, fl, m = (I[k] for k in ('brush', 'paste', 'floss', 'mouth')); bw = b['d']+1.6; n = b['n']; fT = fl['T']+1.0
    (xB, xF, xP, xM), W = columns([n*bw+(n-1)*C['web'], fT, 44.0, m['W']+2*C['gap']]); e = 1.5; xB, xF, xP, xM, W = xB+e, xF+e, xP+e, xM+e, W+e; bM = HB-8-(0 if m['D'] >= 60 else (60-m['D'])/2)
    yB = bM-max(m['D'], 60)-2*C['gap']-C['front_pump']; Q = plan(W, -30, W+30, yB, 9); H, P_ = body(W, [(Q, mid)]); H += backrest(Q)
    bx = [xB+(i-(n-1)/2)*(bw+C['web']) for i in range(n)]
    for x in bx: H -= leaning(round_plan(b['d']), x, mid)
    pM = pocket(m, xM, bM); H -= through(pM, mid)+leaning(paste_plan(), xP, mid)+leaning(flat_plan(fT, fl['W']+1.2), xF, mid)
    zF = mid+20-fl['H']; yF = yb(zF); H += fins(xF-fT/2, xF+fT/2, [yF-8, yF-28, yF-48], zF, yF)
    dz = zlab(); ink = [name('Brushes', xB, dz, yB-d), name('Toothpaste', xP, dz, yB-d), name('Floss', xF, dz, yB-d), name('Mouthwash', xM, dz, yB-d)]
    P = finish(W, H, P_, ink, [xB, xM], W/2)
    return W, dict(brush=bx, paste=xP, floss=xF, floss_z=zF, mouth=(xM, pM.centroid.y), front=yB-d), P
def shave():
    d, mid = C['rib'], C['mid']; I = ITEMS; s, can, rz, bl, co, cl = (I[k] for k in ('soap', 'can', 'razor', 'blade', 'comb', 'clip')); rC = can['big']/2+1.3; tw = 30.0; tt = C['tower']
    (xS, xC, xO, xR, xK, xG), W = columns([s['W']+2*C['gap'], 33.0, 18.0, tw, 2*rC, 44.0]); xG += 9; W += 9                  # 9 more between the can and the razor's head, for fingers
    bS = HB-8-(0 if s['D'] >= 60 else (60-s['D'])/2); yB = bS-max(s['D'], 60)-2*C['gap']-C['front_pump']
    Q = plan(W, -30, W+30, yB, 9); H, P_ = body(W, [(Q, mid)]); H += backrest(Q)
    # tower for the folded straight razor, edge-on and leaning; slot down its back lets a brush in and not a finger
    ty = yb(mid, tt)-bl['W']-5.0-3.0; tq = rrect(xR-tw/2, ty, xR+tw/2, BACK, 2.0); H += mk(tq, C['ridge']+.1, tt-.8)+stack(lambda z: tq.buffer(-(z-tt+.8)), tt-.8, tt, 4)
    H -= leaning(blade_plan(bl['T'], bl['W']+5.0), xR, tt, tt)+mk(box(xR-3.5, 20, xR+3.5, BACK+9), 0, 220)
    pS = pocket(s, xS, bS); H -= through(pS, mid)+leaning(can_plan(can['big']), xK, mid)+leaning(round_plan(rz['W']), xG, mid)+leaning(rrect(-LEAF['slot']/2, -co['W']-2.0, LEAF['slot']/2, 0, 1.2, 16), xO, mid); H += leaf(xO)
    zC = mid+24-cl[1]['L']; p0, p1 = clip_plan(cl[0]), clip_plan(cl[1]); y1 = p0.bounds[1]-C['web']; H -= leaning(p0, xC, mid)+leaning(aff.translate(p1, 0, y1), xC, mid); h1 = cl[1]['W']/2+1.2
    y1c = yb(zC)+y1-h1/np.tan(np.radians(60)); H += fins(xC-h1, xC+h1, [y1c-3.5, y1c-13], zC, y1c)
    dz = zlab(); zt = tt-10; ink = [name('Hand soap', xS, dz, yB-d), name('Clippers', xC, dz, yB-d), name('Comb', xO, dz, yB-d), name('Straight', xR, zt, ty), name('razor', xR, zt-10, ty), name('Shaving cream', xK, dz, yB-d), name('Razor', xG, dz, yB-d)]
    return W, dict(soap=(xS, pS.centroid.y), clip=xC, clip_y=[0, y1], clip_z=[C['ridge'], zC], comb=xO, blade=xR, can=xK, razor=xG, front=yB-d), finish(W, H, P_, ink, [xS, xK], W/2)
UNITS = dict(teeth=teeth, shave=shave)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for u, f in UNITS.items():
        W, at, P = f(); print(u, 'width', round(W, 1), 'depth', C['y_back']-C['y_front'], {k: np.round(v, 1).tolist() for k, v in at.items()})
        for k, m in P.items(): t = tm(m); t.export(f'{out}/{u}_{k}.stl'); print(f'  {k:8s} size {np.round(t.extents, 1)} bodies {len(m.decompose())} cm3 {m.volume()/1000:.1f} closed {t.is_watertight}')
