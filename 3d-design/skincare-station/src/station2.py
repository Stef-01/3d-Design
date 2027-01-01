"""Two-row skincare pump station: read top row first, then the front row, in the order things go on, Vaseline seat built in. All mm.
Bottle sizes come from station.py (BIG, SMALL); JAR is the Kiehl's jar, size assumed until measured. x along, y front(-) to back(+), z up.   python station2.py OUTDIR"""
import sys, os, numpy as np, shapely
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import station as st
from station import BIG, SMALL, mk, rrect, stadium, ribbed, cone_stack, house, cs, basin, rails, hull, strip, recess, bumps, text, tm, big_bottle, small_bottle, tub, lathe
from manifold3d import Manifold
from shapely.geometry import box, Point, Polygon, LineString
from shapely.ops import unary_union
SPRAY = True                                                                     # the first top spot holds a bottle that lifts out by hand
BACK, FRONT = ['Glycolic acid', 'Toner', 'Face cream'], ['Sunscreen']       # Stefan's order; body cream sits in the big pump, left of sunscreen
JAR = dict(d=66.0, h=50.0, bore=72.6)      # a drop-in ring takes the jar from 66 up to the 72.6 bore, so another jar only needs a new ring
# VT Glycolic Reedle Shot Head to Toe Mist, 120 ml. No maker or shop gives its size: worked out from Stefan's picture and the 120 ml fill (about 40 wide, 156 tall). Measure it!
# bore: the hole in the station. A swap-in sleeve takes the bottle from 40 up to the 45.2 bore, so a wrong guess costs a 14 g sleeve, not a station
SPR = dict(d=40.0, body=112.0, collar=25.6, collar_top=131.0, cap=(20.4, 17.8), total=156.0, lift=12.0, bore=45.2)
C = dict(st.C); C.update(cap=6.1, deck_t=12.0, small_floor=26.8)
P_ = SMALL['d']+2*C['gap_small']+C['web']; RS = SMALL['d']/2+C['gap_small']; W = C['wall']
D = dict(xB=0.0, yB=0.0, zB=12.0, xf=[74.5], yf=-8.0, zf=31.0, xb=[-26.0, 33.0, 92.0], yb=55.0, zb=91.0,
         ys=57.5, y0=-65.5, y1=91.0, Rf=20.0, Rb=26.0, rim=52.0, face=28.8, terrace=5.6, slot=.25, tr=29.0)
D['x0'] = -BIG['W']/2-C['gap_big']-W-3.2; D['xs'] = 124.4                 # xs: right side of the pump half
D['jar'] = (D['xs']+JAR['bore']/2, 45.0); D['x1'] = D['jar'][0]+JAR['bore']/2+W; D['tub'] = (D['jar'][0], D['y0']+W+D['tr'])
D['jz'] = 46.0; D['jt'] = 68.0; D['jy'] = D['jar'][1]-JAR['bore']/2-W                     # jar seat: floor, rim, front face
D['f0'] = D['zB']+BIG['body']+C['deck_gap']; D['f1'] = D['f0']+C['deck_t']; D['ft'] = D['f1']+D['terrace']        # front bar, and the wall top beside it
D['b0'] = D['f0']+D['zb']-D['zf']; D['b1'] = D['b0']+C['deck_t']; D['bt'] = D['b1']+D['terrace']
def outline(): 
    f = rrect(D['x0'], D['y0'], D['x1'], D['y1']+90, D['Rf'], 48); b = rrect(D['x0'], D['y0']-90, D['x1'], D['y1'], D['Rb'], 48); return f.intersection(b)
def smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def bigpocket(g=0): return stadium(D['xB'], D['yB'], BIG['W'], BIG['D'], C['gap_big']+g)
YF = D['yf']-RS-W; XE = D['xs']                                           # front face and right end of the lower tier
BF = -33.4                                                                       # front face of the front bar
def lower(): return rrect(D['x0']-90, YF, XE, 300, 4.0, 48).intersection(outline()).intersection(box(-1e3, -1e3, 1e3, D['face']+1))
def tubseat():
    x, y = D['tub']; return Point(x, y).buffer(D['tr']+W, quad_segs=64).union(box(XE-2, y, 1e3, D['jy']+3)).buffer(-7).buffer(7, quad_segs=24).intersection(outline())
def tabs_front(): y = D['face']; return [(-37, 13, y, y+3.4), (26, 11, y, y+3.4), (51, 13, y, y+4.8), (107, 13, y, y+4.8)]
def tabs_back(): y = D['yb']+11; ye = 80.4; return [(3.5, 13, y, ye), (62.5, 13, y, ye), (110.8, 9, y, ye)]
def hooks():
    """(which bar, x of the wall's inner face, side, y of the hook, y of the arm's root)"""
    a, b = D['x0']+W, D['xs']-W; return [('f', a, -1, 22.0, -4.0), ('f', b, 1, 22.0, -4.0), ('b', a, -1, 53.0, 34.0), ('b', b, 1, 53.0, 34.0)]
def hook(h, g=0.0):
    _, x, s, yh, _ = h; xi = x-s*.55; o = x+s*(1.5+g)
    if g: return box(*sorted((xi, o))[:1], yh-3.4-g, sorted((xi, o))[1], yh+4+3*g)
    return Polygon([(xi-s*.3, yh-3.2), (o, yh-3.2), (o, yh-.9), (xi, yh+3.2), (xi-s*.3, yh+3.2)])
def plan(which):
    O = outline().buffer(-W-.55).intersection(box(-1e3, -1e3, D['xs']-W-.55, 1e3))
    if which == 'f': return O.intersection(box(-1e3, BF, 1e3, D['face']-.4))
    return O.intersection(box(-1e3, D['yb']-25.4, 1e3, D['yb']+10.6))
def necks(which):
    r = [(x, D['yf'], SMALL['collar']) for x in D['xf']]+[(D['xB'], D['yB'], BIG['collar'])] if which == 'f' else [(x, D['yb'], SMALL['collar']) for x in D['xb']]
    return unary_union([LineString([(x, y), (x, y+90)]).buffer(d/2+C['gap_collar'], quad_segs=48) for x, y, d in r if not (SPRAY and which == 'b' and x == D['xb'][0])]+([LineString([(D['xb'][0], D['ys']), (D['xb'][0], D['ys']+90)]).buffer(SPR['bore']/2-.3, quad_segs=48)] if SPRAY and which == 'b' else []))
def dish(x, d1):
    """soft dip under a top nozzle, clear of the slots for the lower pumps, so a drip stays put until you wipe it"""
    a, b = x-13, x+13; y = D['yb']-SMALL['tip']
    for q, d in [(D['xB'], BIG['collar'])]+[(v, SMALL['collar']) for v in D['xf']]:
        r = d/2+C['gap_collar']+1.6
        if q < x: a = max(a, q+r)
        else: b = min(b, q-r)
    q = rrect(a, y-9, b, D['face']-2.0, 4.0); return cone_stack(lambda z: q.buffer(-max(0, 1.8-(z-(d1-1.8)))*1.4), d1-1.8, d1+.1, 9)
def arms(which): return [h for h in hooks() if h[0] == which]
def bar(which):
    d0, d1 = (D['f0'], D['f1']) if which == 'f' else (D['b0'], D['b1']); T = tabs_front() if which == 'f' else tabs_back()
    p = plan(which).difference(necks(which)).buffer(-1.5, quad_segs=16).buffer(1.5, quad_segs=16); p = max(p.geoms, key=lambda g: g.area) if p.geom_type != 'Polygon' else p
    for h in arms(which):
        _, x, s, yh, yr = h; xi = x-s*.55; a, b = sorted((xi-s*2.6, xi-s*5.0)); slit = box(a, yr, b, 1e3).union(Point((a+b)/2, yr).buffer(1.6)); p = p.difference(slit)
        p = p.difference(box(*sorted((xi-s*2.7, xi+s*9))[:1], yh+3.2, sorted((xi-s*2.7, xi+s*9))[1], 1e3)).union(box(min(xi, xi-s*2.6), yr-4, max(xi, xi-s*2.6), yh+3.2)).union(hook(h))
    if SPRAY and which == 'b': p = p.difference(box(D['x0']+W+5.4, D['ys']-12, D['xb'][0], 1e3))          # no thin sliver between the latch arm and the spray opening
    p = p.buffer(.01).buffer(-.01); p = max(p.geoms, key=lambda g: g.area) if p.geom_type != 'Polygon' else p
    m = cone_stack(lambda z: p.buffer(-max(0, z-(d1-1))), d1-1, d1, 5)+mk(p, d0, d1-1)
    for x, w, y0, y1 in T: m += house(x, w, d0, d0+9, y0-4, y1-1.2)+hull(house(x, w, d0, d0+9, y1-1.3, y1-1.2)+house(x, w-1.6, d0+.8, d0+8.2, y1-.1, y1))
    m -= mk(necks(which), d0-1, d1+1)
    for x, y, z in ([(x, D['yf'], D['zf']) for x in D['xf']] if which == 'f' else [(x, D['yb'], D['zb']) for x in D['xb']]):
        m -= cone_stack(lambda q: LineString([(x, y), (x, y+90)]).buffer(max(st.small_r(q-z)+C['deck_gap'], 1), quad_segs=48), d0-.1, z+SMALL['neck_z']-1, 10)
    m = bar_ends(m, which, d1)
    if which == 'f':                                                            # shallow dishes between the front collars catch what the top row drips
        for x in D['xb'][SPRAY:]: m -= dish(x, d1)
    for q in plates(which): m = m-recess(q, C, False)+bumps(q, C)
    return m
def plates(which=None):
    z = lambda d: (d+1.7, d+11.0); r = {}
    def one(w, x, z0, z1, y): e = text(w, 0, 0, C['cap']).bounds; h = (e[2]-e[0])/2+3.0; return (x-h, x+h, z0, z1, y, [(w, x)])
    r['b'] = [one(w, x, *z(D['b0']), D['yb']-25.4) for w, x in zip(BACK, D['xb'])]
    r['f'] = [one(w, x, *z(D['f0']), BF) for w, x in [('Body cream', D['xB'])]+list(zip(FRONT, D['xf']))]
    r['v'] = [one('Vaseline', D['tub'][0], 5.0, 14.3, D['y0']), one("Kiehl's", D['tub'][0], D['jt']-12.6, D['jt']-3.3, D['jy'])]
    return r[which] if which else r['b']+r['f']+r['v']
def wall_jar(y): return C['lip']+(D['jt']-C['lip'])*smooth((y+42)/42)
def wall_top(y): return C['lip']+(D['ft']-C['lip'])*smooth((y+55)/30)+(D['bt']-D['ft'])*smooth((y-11)/19)
LIP = dict(f=(-23.0, -10.0), b=(31.5, 38.6))                                     # where the side walls hold the bar's ends
def prism(pts, x, sd, y0, y1): return cs([(x-sd*u, z) for u, z in pts]).extrude(y1-y0).rotate((90, 0, 0)).translate((0, y1, 0))
def rail(x, sd, d0, d1, w):
    """a ledge under each end of the bar and a sloping lip over it: the bar can't sag, lift or rattle. u = distance from the wall"""
    y0, y1 = LIP[w]; return prism([(-.5, d0-.1), (3.0, d0-.1), (3.0, d0-.9), (-.5, d0-4.4)], x, sd, y0, y1)+prism([(-.5, d1-2.75), (2.6, d1+.35), (2.6, d1+1.4), (-.5, d1+4.5)], x, sd, y0, y1)
def bar_ends(m, w, d1):
    for sd, x in ((-1, D['x0']+W), (1, D['xs']-W)): m -= prism([(-9, d1-11.6), (4, d1+1.4), (-9, d1+1.4)], x, sd, -99, 99)
    return m
def cradle():
    O = outline(); Or = ribbed(O, C['rib'], C['pitch']); inn = O.buffer(-W); far = 1e3
    flat = box(D['tub'][0]-18, -far, D['tub'][0]+14, 0); Os = Or.difference(flat).union(O)
    b = mk(Os, 0, C['floor'])+mk(Os.difference(inn), 0, C['lip'])
    low = lower(); rl = ribbed(rrect(D['x0']-20, YF, XE, 200, 4.0, 48), C['rib'], C['pitch']).intersection(Or).intersection(box(-far, -far, far, D['face']+1)).union(low); b += mk(rl, 0, D['rim'])
    xs = D['xs']; up = box(-far, D['face'], xs, far).intersection(O); b += mk(up, 0, D['ft'])           # upper tier, plain face
    b += mk(box(-far, D['yb']+11, xs, far).intersection(O), 0, D['bt'])                                # back wall, solid between the bottles where the bar's tabs go in
    def side(region, top, end):
        ys = np.linspace(-54, 60, 180); pro = cs(np.vstack([[(far, 0)], [(-far, 0)], [(-far, top(-54))], np.c_[ys, [top(v) for v in ys]], [(far, end)]])).extrude(800).rotate((90, 0, 90)).translate((-300, 0, 0)); return mk(region, 0, end) ^ pro
    ring = Or.difference(inn).intersection(box(-far, -54, far, far)); b += side(ring.intersection(box(-far, -far, xs-.01, far)), wall_top, D['bt'])+side(ring.intersection(box(xs-.02, -far, far, far)), wall_jar, D['jt'])
    b += side(box(xs-W, YF+1.5, xs, D['y1']-.5), lambda y: max(D['rim'], D['rim']+(D['ft']-D['rim'])*float(smooth((y-YF-1)/6))+(D['bt']-D['ft'])*float(smooth((y-11)/19))), D['bt'])      # the wall between pumps and jars
    jb = box(xs-1, D['jy'], far, far).buffer(-6).buffer(6).union(box(xs-1, D['jy'], xs+8, far)).intersection(O); b += mk(jb, 0, D['jt']-.8)+cone_stack(lambda z: jb.buffer(-(z-D['jt']+.8)), D['jt']-.8, D['jt'], 3)
    # pockets
    q = bigpocket(); b -= basin(q, C['big_floor'], D['yB']-BIG['D']/2, 400, C); b += rails(q, (D['xB']-27, D['xB']+27), C['big_floor']-1, D['zB'], C)
    y0 = D['yB']-BIG['D']/2-C['gap_big']; x = D['xB']
    b -= cs([(x-11, 7.25), (x+11, 7.25), (x+11, 8.7), (x+.4, 19.3), (x-.4, 19.3), (x-11, 8.7)]).extrude(14).rotate((90, 0, 0)).translate((0, y0+8, 0))
    for x in D['xf']:
        q = Point(x, D['yf']).buffer(RS, quad_segs=48); y0 = D['yf']-RS
        b -= basin(q, C['small_floor'], y0, 400, C); b += rails(q, (x-10.5, x+10.5), C['small_floor']-1, D['zf'], C)
        d = np.array([0, 10.3, 20.0]); p0 = np.array([x, y0-3.8, 9.5]); b -= hull(Manifold.sphere(4.5, 40).translate(tuple(p0+d*1.06))+Manifold.sphere(4.5, 40).translate(tuple(p0-d*.6))) ^ mk(box(-far, -far, far, far), 7.2, C['small_floor']+7)
    for i, x in enumerate(D['xb']):
        yc, r_ = (D['ys'], SPR['bore']/2) if i == 0 else (D['yb'], RS); q = Point(x, yc).buffer(r_, quad_segs=48); y0 = yc-r_; zf = D['zb']-4.2
        b -= basin(q, zf, y0, 400, C); b += rails(q, (x-10.5, x+10.5), zf-1, D['zb'], C)
        x = {92.0: 82.0}.get(x, x)              # its mouth hides behind the bottle in front
        b -= cs([(x-3, zf+.1), (x+3, zf+.1), (x+3, zf+3), (x, zf+6), (x-3, zf+3)]).extrude(19).rotate((90, 0, 0)).translate((0, y0+10, 0))      # straight way out at the front
    # soft top edges where a bottle goes in
    for q, z in [(bigpocket(), D['rim'])]+[(Point(x, D['yf']).buffer(RS, quad_segs=48), D['rim']) for x in D['xf']]+[(Point(x, D['yb']).buffer(RS, quad_segs=48), D['ft']) for x in D['xb'][1:]]:
        b -= cone_stack(lambda h: q.buffer(max(0, h-(z-1.4))), z-1.4, z+.2, 5) ^ mk(box(-far, -far, far, q.bounds[3]-8), 0, 400)
    # Vaseline seat, part of the corner
    b += mk(box(D['tub'][0], -far, far, D['jy']+3).intersection(O), 0, C['lip']-.02); s = tubseat(); b += cone_stack(lambda z: s.buffer(-max(0, z-24.8)), 24.8, 26, 4)+mk(s, 0, 24.8); c = Point(*D['tub']); b -= basin(c.buffer(D['tr'], quad_segs=64), 3.4, D['tub'][1]-D['tr'], 60, C); b += rails(c.buffer(D['tr']), (D['tub'][0]-13, D['tub'][0]+13), 3.0, 8.0, C)
    c = Point(*D['jar']); b -= basin(c.buffer(JAR['bore']/2, quad_segs=64), D['jz'], D['jar'][1]-JAR['bore']/2, 400, C)
    # bars: slots and room
    for w, T, d0, d1, t in (('f', tabs_front(), D['f0'], D['f1'], D['ft']), ('b', tabs_back(), D['b0'], D['b1'], D['bt'])):
        b -= mk(plan(w).buffer(.35), d0-.15, d1+.35)
        for x, wd, y0, y1 in T:
            b -= house(x, wd, d0, d0+9, y0-9, y1+.4, D['slot'])                   # blind: nothing shows at the back
            b -= hull(house(x, wd, d0, d0+9, y0-.4, y0-.3, .95)+house(x, wd, d0, d0+9, y0+1.4, y0+1.5, D['slot']))
        for h in arms(w):
            _, x, sd, yh, yr = h; b -= mk(hook(h, .35), d0-.15, 400)+mk(box(min(x-sd*9, x), max(yr, yh-14), max(x-sd*9, x), yh+5), d0-.15, 400)
        for sd, x in ((-1, D['x0']+W), (1, D['xs']-W)): b += rail(x, sd, d0, d1, w)
    for q in plates('v'): b = b-recess(q, C, False)+bumps(q, C)
    b -= weight_room()
    for x, y in feet(): b -= mk(Point(x, y).buffer(6.4), -1, .8)
    return b
WY = (32.0, 72.0); WO = (-49.6, 192.6, 32.0, 69.0); LS = 12.0                    # weight room: front and back; its opening underneath; how far the lid slides to lock
LUGX = [-34.0, 13.0, 60.0, 107.0, 154.0]
def lug_boxes(dx=0, g=0.0, d=3.0):
    x0, x1, y0, y1 = WO; return unary_union([box(x+dx-5-g, a, x+dx+5+g, b) for x in LUGX for a, b in ((y0-1, y0+d+g), (y1-d-g, y1+1))])
def gable(x0, x1, top):
    a, b = WY; h = (b-a)/2-.6; e = WO[3]; return cs([(a, 3), (e, 3), (e, 7.6), (b, 7.6+b-e), (b, top-h), ((a+b)/2+.6, top), ((a+b)/2-.6, top), (a, top-h)]).extrude(x1-x0).rotate((90, 0, 90)).translate((x0, 0, 0))
def weight_room():
    """closed room low in the base for steel and sand, filled from underneath. Sloped roof, so it prints without supports; no link to any drain.
    The lid goes in past ten lugs and slides 12 mm, so the lugs carry it; silicone fills the channel round it flush"""
    x0, x1, y0, y1 = WO; xs = D['xs']; q = rrect(x0, y0, x1, y1, 2.0, 16); w = rrect(x0, y0, x1, WY[1], 2.0, 16)
    m = ((gable(-300, xs-W-2, D['zb']-8.6)+gable(xs-W-4, 400, D['jz']-4.2)) ^ mk(w, 0, 300))+mk(q, -1, 4)-mk(lug_boxes(), -2, 1.6)
    for x in [v+22 for v in LUGX]:                                              # small sloped stops the lid rests against when it is pushed in
        for a, sg in ((y0, 1), (y1, -1)): m -= hull(mk(box(x-5, min(a-sg*.5, a+sg*.1), x+5, max(a-sg*.5, a+sg*.1)), 4.7, 7.4)+mk(box(x-5, min(a-sg*.5, a+sg*1.4), x+5, max(a-sg*.5, a+sg*1.4)), 6.1, 6.2))
    return m
def weight_lid(open_=False):
    """drawn locked, as it sits in the station. open_: moved to where it goes in"""
    x0, x1, y0, y1 = WO; f = rrect(x0+.3, y0+.3, x1-LS-.3, y1-.3, 2.0, 16).difference(lug_boxes(-LS, .5)); pad = rrect(x0+5, y0+4.4, x1-LS-5, y1-4.4, 2.0, 16)
    m = mk(f, 1.8, 4.6)+mk(pad, .2, 1.9); return m.translate((LS, 0, 0)) if open_ else m
def weight_key():
    """fills the gap the lid slid out of, so it can't slide back"""
    x0, x1, y0, y1 = WO; return mk(rrect(x1-LS+.1, y0+.3, x1-.3, y1-.3, 1.5, 12).difference(lug_boxes(0, .5)), .2, 4.6)
def feet():
    a, b, m = D['x0'], D['x1'], (D['x0']+D['x1'])/2; y0, y1 = D['y0'], D['y1']
    return [(a+12.5, y0+12.5), (b-12.5, y0+12.5), (m-42, y0+8), (m+42, y0+8), (a+16, y1-12), (b-16, y1-12), (a+56, y1-7.5), (b-56, y1-7.5), (m, y1-7.5)]
def trough():
    s = outline().buffer(-W-.5).intersection(box(-1e3, -1e3, 1e3, YF-C['rib']-.6)).difference(tubseat().buffer(.5)).buffer(-3).buffer(3, quad_segs=24); return max(s.geoms, key=lambda g: g.area) if s.geom_type != 'Polygon' else s
XM = 32.0                                                                        # middle of the tray: finger opening
def tray():
    p = trough(); z0 = C['floor']+.2; top = C['lip']-.4; zg = top-C['grid_t']; w0 = 3.2; R = 4.0; t = 1.4; inn = p.buffer(-w0)
    T = mk(p, z0, top)-mk(p.buffer(-1.4), zg, 60)-mk(inn, z0+t+R, 60)-cone_stack(lambda z: inn.buffer(-(R-np.sqrt(max(0, R*R-(R-(z-z0-t))**2)))), z0+t, z0+t+R, 10)
    for x, w in [(x, 15) for x in D['xf']]+[(D['xB'], 26)]: T -= mk(box(x-w/2, YF-6.6, x+w/2, YF+6), C['big_floor']-.5, 60)
    xm = XM; q = p.intersection(box(xm-1, -1e3, xm+1, 1e3)); ya, yb = q.bounds[1], q.bounds[3]; H = 8.0
    T += cs([(ya, zg-3.4), (ya, zg-3.4-H), (ya+w0, zg-3.4-H), (ya+w0+H, zg-3.4), (yb-w0-H, zg-3.4), (yb-w0, zg-3.4-H), (yb, zg-3.4-H), (yb, zg-.2), (ya, zg-.2)]).extrude(9).rotate((90, 0, 90)).translate((xm-4.5, 0, 0)) ^ mk(p, 0, 60)
    return T
def grid():
    p = trough(); z1 = C['lip']-.4; z0 = z1-C['grid_t']; g = p.buffer(-1.75); q = g.buffer(-3.4); xm = XM
    bars = unary_union([box(xm+i*10-1.8, -1e3, xm+i*10+1.8, 1e3) for i in range(-30, 31)]).intersection(g); s = p.intersection(box(xm-1, -1e3, xm+1, 1e3)).bounds; yc = (s[1]+s[3])/2; hole = rrect(xm-24, yc-9.0, xm+24, yc+9.0, 8.9)
    k = g.difference(q).union(bars).difference(hole).union(hole.buffer(3).difference(hole).intersection(g)); k = k.buffer(-.6).buffer(1.2).buffer(-.6)
    return mk(k, z0, z1-.6)+cone_stack(lambda z: k.buffer(-max(0, z-(z1-.6))*.9), z1-.6, z1, 3)
def jar_ring():
    z0 = D['jz']+6.6; z1 = D['jt']-1.0; c = Point(*D['jar']); o = c.buffer(JAR['bore']/2-.3, quad_segs=64); r = JAR['d']/2+.6
    return mk(o, z0, z1)-mk(c.buffer(r, quad_segs=64), z0-1, z1+1)-cone_stack(lambda z: c.buffer(r+max(0, z-(z1-1.6)), quad_segs=64), z1-1.6, z1+.01, 5)
def sleeve():
    """the spray's seat: drops into the station, holds the bottle upright, and stands it 12 mm higher so there is plenty to take hold of"""
    c = Point(D['xb'][0], D['ys']); z = D['zb']; o = c.buffer(SPR['bore']/2-.3, quad_segs=64); r = SPR['d']/2+.7; b = C['fillet']
    m = mk(o, z+2.5, D['ft'])+cone_stack(lambda q: o.buffer(-(z+2.5-q)), z, z+2.5, 8); m -= mk(c.buffer(r, quad_segs=64), z+SPR['lift'], 300)+mk(c.buffer(13, quad_segs=48), 0, 300)
    return m-cone_stack(lambda q: c.buffer(r+max(0, q-(D['ft']-1.0)), quad_segs=64), D['ft']-1.0, D['ft']+.01, 4)
def spray_bottle():
    q = SPR; b = lathe([(0, q['d']/2-1.5), (1.5, q['d']/2), (q['body']-1.5, q['d']/2), (q['body'], q['d']/2-1.5)]); c = lathe([(q['body']-.5, q['collar']/2), (q['collar_top'], q['collar']/2)])
    return b, c, lathe([(q['collar_top'], q['cap'][0]/2), (q['total']-1.5, q['cap'][1]/2), (q['total'], q['cap'][1]/2-1.5)])
def build():
    out = dict(cradle=cradle(), bar_front=bar('f'), bar_back=bar('b'), tray=tray(), grid=grid(), jar_ring=jar_ring())
    out['spray_sleeve'] = sleeve(); out['weight_lid'] = weight_lid(); out['weight_key'] = weight_key()
    for n, q in zip('abcdefgh', plates()): out['strip_'+n], out['letters_'+n] = strip(q, C)
    return D, out
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); d, P = build(); print({k: np.round(v, 1).tolist() for k, v in d.items()})
    for k, m in P.items(): t = tm(m); t.export(f'{sys.argv[1]}/{k}.stl'); print(k, m.status(), np.round(t.extents, 1), 'bodies', len(m.decompose()), 'cm3', round(m.volume()/1000, 1), t.is_watertight)
