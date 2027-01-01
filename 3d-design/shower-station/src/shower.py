"""Shower station: three big pumps, one small pump, two hooks and a drying arch, on one wall plate. All mm.
x along the wall, y out of the wall is MINUS (tile face at y = 40), z up, 0 = underside of the shelf.   python shower.py OUTDIR
Bottle sizes come from station.py (listing and photo, none measured yet). Shapes are our own."""
import sys, os, numpy as np, shapely
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import station as st
from station import BIG, SMALL, mk, rrect, stadium, ribbed, cone_stack, cs, hull, text, tm, big_bottle, small_bottle, lathe
from manifold3d import Manifold
from shapely.geometry import box, Point, Polygon, LineString
from shapely.ops import unary_union
F = 1e3
def _now(op):
    """work each step out at once: left to itself this version of manifold3d can stack up steps and count overlapping plastic twice"""
    f = getattr(Manifold, op)
    if getattr(f, 'now', 0): return
    def g(x, y): r = f(x, y); r.num_tri(); return r
    g.now = 1; setattr(Manifold, op, g)
for _o in ('__add__', '__sub__', '__xor__'): _now(_o)
NAMES = ['Shampoo', 'Conditioner', 'Body wash', 'Face cleanser']
# Medicube Red Acne Body Wash, 400 g, its own pump. 68 x 69 x 185 is one shop's listing (desertcart); the split between body, cap and pump and the
# short nozzle are read off W Cosmetics' photo. ESTIMATE until the fit test: the 3.0 bottle may differ from the 2.0.
MED = dict(d=69.0, total=185.0, body=147.0, cap_d=30.0, cap_h=20.0, tip=35.0, tip_z=172.0, travel=14.0)
F0 = -36.0                                                              # one line that every bottle's front stands on
XB = [0.0, 104.0]; YB = F0+BIG['D']/2; XM = 193.2; YM = F0+MED['d']/2; XS = 259.4; YS = F0+SMALL['d']/2
S = dict(gap=.8, wall=3.2, lip=40.0, z_big=9.0, z_med=8.0, z_small=28.0, front=9.0, back_in=F0+MED['d']+1.0, top=144.5, floor_f=3.0, floor_b=5.8, cap=8.2, raise_=1.0)
S['back_out'] = S['back_in']+4; S['x0'] = -50-S['gap']-S['wall']; S['x1'] = XS+SMALL['d']/2+S['gap']+S['wall']+8.5; S['y0'] = F0-S['front']
Z0 = S['z_big']+BIG['body']+S['gap']                                    # underside of the lock bar
B = dict(z0=Z0, zf=Z0+13.6, zr=Z0+15.2, yf=S['y0'], yr=S['back_in']-.7, yn=2.0, arm=3.0, gap=.5, slit=2.6, root=S['y0']+27)
P = dict(x0=-30.0, x1=282.0, y0=S['back_out']+3, y1=S['back_out']+8, z0=-66.0, z1=140.0)      # wall plate; its back face is the tile
HK = [20.0, 104.0, 262.0]; HKW = 12.0; HKZ = 96.0                       # hooks that carry the shelf: x, width, height of their seat
TB = [(52.0, 20.0), (139.0, 20.0), (236.3, 9.0)]; TBZ = (Z0+4.2, Z0+11.8)      # fingers that lock the bar, and with it everything else
H = dict(x=368.0, w=80.0, top=172.0, arm=-54.0, y0=2.0, y1=28.0, t=5.5, yk=P['y0']-.4)     # drying arch
NOTCH = box(P['x0']-9, 110.0, P['x0']+18.5, 200)                             # hidden corner cut out of the wall plate, so the arch prints beside it on one plate
G = dict(hair=0.0, body=XM, z=-46.0)
smooth = lambda t: (lambda u: u*u*(3-2*u))(np.clip(t, 0, 1))
def along_x(p, a, b): return cs(p).extrude(b-a).rotate((90, 0, 90)).translate((a, 0, 0))          # outline in y, z
def along_y(q, a, b): return mk(q, 0, b-a).rotate((90, 0, 0)).translate((0, b, 0))               # shapely outline in x, z
def outline():
    f = rrect(S['x0'], S['y0'], S['x1'], S['back_out']+90, 24.0, 48); b = rrect(S['x0'], S['y0']-90, S['x1'], S['back_out'], 7.0, 32); return f.intersection(b)
def pockets(g=0): return unary_union([stadium(x, YB, BIG['W'], BIG['D'], S['gap']+g) for x in XB]+[Point(XS, YS).buffer(SMALL['d']/2+S['gap']+g, quad_segs=64), med_hole(S['gap']+g)])
def med_hole(g=1.0):
    """round behind, straight 45 degree sides in front: leaves a gap ahead of the bottle, so a drop from its short nozzle falls behind the name, not on it"""
    r = MED['d']/2+g; return Point(XM, YM).buffer(r, quad_segs=64).union(peak(XM, YM, r, 10.0))
def big_neck(x): 
    r = BIG['collar']/2+.8; return LineString([(x, YB), (x, YB+120)]).buffer(r, quad_segs=48).union(peak(x, YB, r))
def peak(x, y, r, h=4.5):
    """the front of the neck slot runs to a short 9 mm bridge, so the bar prints standing up without support"""
    a = r*np.sqrt(.5); t = r*np.sqrt(2)-h; return Polygon([(x-a, y-a), (x-h, y-t), (x+h, y-t), (x+a, y-a), (x, y)])
def shelf():
    O = outline(); Or = ribbed(O, 1.2, 10.0); inn = O.buffer(-S['wall']); pk = pockets()
    low = box(-F, -F, F, 18); O2 = Or.intersection(low).union(O)
    lz = O.difference(pk).difference(box(-F, -10, F, S['back_in'])).buffer(-1.5).buffer(1.5).union(O2.difference(inn)); b = mk(O2, 0, 2.5)+mk(lz, 2, S['lip'])
    ysc = O.intersection(box(-F, S['back_in'], F, F))
    ring = O2.difference(inn).union(ysc)                                  # ends and back wall, swooping down to the lip
    ys = np.linspace(-23, 17, 60); zt = S['lip']+(S['top']-S['lip'])*smooth((ys+23)/40)
    pro = along_x(np.vstack([[(90, 0)], [(-23, 0)], np.c_[ys, zt], [(90, S['top'])]]), -300, 600)
    rs = O.difference(inn).union(ysc); b += (mk(ring, 0, 112)+cone_stack(lambda z: ribbed(O, 1.2*(1-(z-112)/7), 10.0).intersection(low).union(O).difference(inn).union(ysc), 112, 119, 5)+mk(rs, 119, S['top'])) ^ pro
    b -= mk(inn.intersection(box(-F, -F, F, S['back_in'])).intersection(pk.union(box(-F, -10, F, F))), 2, 60) ^ mk(box(-F, -F, F, F), S['floor_b']+30, 60)
    # floor: flat below, falls to the front above, one long gap along the front lets everything out
    fl = along_x([(-46, 0), (38, 0), (38, S['floor_b']), (-46, S['floor_f'])], S['x0'], S['x1']) ^ mk(O, 0, 30); b += fl
    for x, h in [(x, 35.0) for x in XB]: b -= mk(rrect(x-h, F0-.6, x+h, F0+6.4, 3.4), -1, 12)
    b -= mk(rrect(XS-9, F0-.6, XS+9, F0+6.4, 3.4), -1, 24); b -= mk(rrect(XM-13, F0-5.6, XM+13, F0+3.6, 3.4), -1, 24)
    for x in (52.0, 157.5, 231.5, 284.5): b -= mk(rrect(x-4, -9.7, x+4, -1.5, 3), -1, 12)            # and one behind each corner between two bottles
    r = lambda xs, z, y0, y1, w: Manifold.batch_boolean([along_y(LineString([(x, 0), (x, z-w/2)]).buffer(w/2, quad_segs=12).intersection(box(-F, 0, F, F)), y0, y1) for x in xs], st.m3.OpType.Add)
    b += r([x+s*27 for x in XB for s in (-1, 1)], S['z_big'], F0+7.5, S['back_in']+.5, 4.0)
    b += r([XM-17, XM+17], S['z_med'], F0+7.5, S['back_in']+.5, 4.0)
    b += r([XS-10.5, XS+10.5], S['z_small'], F0+7.5, S['back_in']+.5, 3.6)
    # soft rim where the bottles go in
    b -= cone_stack(lambda z: pk.buffer(max(0, z-(S['lip']-1.4))), S['lip']-1.4, S['lip']+.2, 5) ^ mk(box(S['x0']+1, S['y0']+1, S['x1']-1, 6), 0, 60)
    # corbels: the bar rests on them, and they push it against the wall plate's fingers if anyone lifts the shelf
    yb = S['back_in']
    for x, w in TB: b += along_x([(yb+.5, Z0-.4), (yb-8, Z0-.4), (yb-8, Z0-2.5), (yb+.5, Z0-11)], x-w/2, x+w/2)
    for x in HK:                                                          # windows for the plate's hooks
        b -= mk(box(x-HKW/2-.6, yb-2, x+HKW/2+.6, yb+20), HKZ-15, HKZ)
        b -= along_x([(yb-.1, HKZ-.1), (yb-.1, HKZ+1.2), (yb+1.2, HKZ-.1)], x-HKW/2-.6, x+HKW/2+.6)
    for x, w in TB: b -= mk(box(x-w/2-.6, yb-1, x+w/2+.6, yb+20), TBZ[0]-7.0, TBZ[1]+.5)-mk(box(x-w, yb-20, x+w, yb), 0, Z0-.4)
    for s, x in ((-1, S['x0']), (1, S['x1'])): b -= mk(box(x-5, 17.4, x+5, 23.6), Z0+2.6, Z0+11.6)       # the bar's ends click in here
    return b
def bar():
    O = outline(); a = B['arm']; g = B['gap']; out = O.buffer(g+a, quad_segs=48); w = S['wall']; yr, yn = B['yr'], B['yn']
    deck = out.intersection(box(-F, B['yf']-20, F, yn)).union(O.buffer(-w-g).intersection(box(-F, 0, F, yr)))
    x0, x1 = S['x0'], S['x1']; ends = []
    full = rrect(x0-g-a, B['yf'], x1+g+a, 120, 8.0, 48); deck = full.intersection(box(-F, -F, F, yn)).union(rrect(x0+w+g, -40, x1-w-g, yr, 4.5, 16))
    sl = unary_union([box(x0-g, B['root'], x0-g+B['slit'], yn+.1), box(x1+g-B['slit'], B['root'], x1+g, yn+.1), Point(x0-g+B['slit']/2, B['root']).buffer(B['slit']/2), Point(x1+g-B['slit']/2, B['root']).buffer(B['slit']/2)])
    p = deck.difference(sl)
    for s, x in ((-1, x0-g), (1, x1+g)):                                  # springy ends with a tail to pull
        p = p.union(box(min(x, x+s*a), 0, max(x, x+s*a), 27)); p = p.union(Polygon([(x, 22), (x+s*a, 21), (x+s*(a+3.5), 26), (x+s*(a+3.5), yr), (x+s*2.2, yr), (x, 28)]))
    nk = unary_union([big_neck(x) for x in XB]+[LineString([(XS, YS), (XS, 90)]).buffer(SMALL['collar']/2+.8, quad_segs=48).union(peak(XS, YS, SMALL['collar']/2+.8)), med_hole(1.2), box(XM-MED['d']/2-1.2, YM, XM+MED['d']/2+1.2, 90)])
    prof = [(yr, B['z0']), (B['yf']+.8, B['z0']), (B['yf'], B['z0']+.8), (B['yf'], B['zf']-1.6), (B['yf']+.5, B['zf']-.5), (B['yf']+1.6, B['zf']), (yr, B['zr'])]
    m = along_x(prof, -200, 500) ^ mk(p, 0, 300)
    m -= mk(nk, 0, 300)
    zs = S['z_small']; m -= cone_stack(lambda z: (lambda r: LineString([(XS, YS), (XS, 90)]).buffer(r, quad_segs=48).union(peak(XS, YS, r)))(max(st.small_r(z-zs)+.8, 1)), B['z0']-.1, zs+SMALL['neck_z'], 10)
    for x, w in TB: m -= mk(box(x-w/2-.5, S['back_in']-13.5, x+w/2+.5, 90), TBZ[0]-.35, TBZ[1]+.35)
    for s, x in ((-1, x0-g), (1, x1+g)): m += mk(Polygon([(x+s*.2, 16.7), (x-s*2.0, 18.0), (x-s*2.0, 19.6), (x+s*.2, 22.4)]), Z0+3.2, Z0+11.0)
    I = Manifold(); h = S['raise_']
    for n, x in zip(NAMES, XB+[XM, XS-3.0]):
        k = text(n, x, (B['z0']+B['zf'])/2+.5, S['cap']); up = mk(k, 0, h-.3)+cone_stack(lambda z: k.buffer(-max(0, z-(h-.3))*.7), h-.3, h, 3); I += up.rotate((90, 0, 0)).translate((0, B['yf'], 0))
    return m, I
def tongue(x, z, L, w, t0, t1, up=18.0, tp=14.0):
    """flat hook, leaning up, round all over: it goes through a narrow hand slot, and its width stops the scrubber swinging"""
    y = P['y0']+1; a = np.radians(up); d = np.array([0, -np.cos(a), np.sin(a)]); c = np.array([x, y, z]); e = lambda t, r: [Manifold.sphere(r, 40).translate(tuple(c+d*t+np.array([s*(w/2-r), 0, 0]))) for s in (-1, 1)]
    m = Manifold()
    for (ta, ra), (tb, rb) in zip([(0, t0/2), (tp, t1/2)], [(tp, t1/2), (L, t1/2)]): m += hull(sum(e(ta, ra)+e(tb, rb), Manifold()))
    return m+hull(along_y(rrect(x-w/2-4, z-t0/2-4, x+w/2+4, z+t0/2+4, t0/2+3), P['y0']-.2, P['y0']+1)+sum(e(5, t0/2-.6), Manifold()))
GLUE = [(x, w, a, 104.0 if x < -20 else b) for x, w in ((-23, 10), (21, 14), (105, 14), (183, 10), (258, 14)) for a, b in ((P['z0']+6, P['z1']-6),)]+[(x, 14, a, b) for x in (62, 149, 215) for a, b in ((P['z0']+6, 22), (88, P['z1']-6))]+[(0, 14, P['z0']+6, 22)]
def plate():
    q = rrect(P['x0'], P['z0'], P['x1'], P['z1'], 14.0); q = q.union(rrect(P['x1']-36, P['z0'], P['x1'], H['arm']+15, 5.0)); q = q.difference(NOTCH).buffer(-5).buffer(10).buffer(-5)
    m = along_y(q, P['y0'], P['y1']); e = cone_stack(lambda z: q.buffer(-max(0, 1.2-z)), 0, 1.2, 5).rotate((90, 0, 0)).translate((0, P['y0']+1.2, 0)); m = (m ^ mk(box(-F, P['y0']+1.2, F, 99), -300, 300))+e
    hol = [(-16, 6), (36, 88), (122, 176), (190, 240)]                       # hidden openings behind the shelf save plastic and time
    for a, b in hol: m -= along_y(rrect(a, 28, b, 82, 10), 0, 60)
    for x in (-22, 28.5, 95, 112.5, 184, 248): m += along_y(rrect(x-2, 6, x+2, 100 if x < -20 else 118, 1.9), S['back_out']+.35, P['y0']+.5)
    for x in HK:                                                                            # seat for the shelf: flat on top, lip leaning in at 45 degrees
        q = S['back_in']; m += along_x([(q+8, HKZ-13), (q+4, HKZ-8.4), (q-4.2, HKZ-8.4), (q-5.0, HKZ-7.6), (q-5.0, HKZ+3.4), (q-4.0, HKZ+3.8), (q, HKZ-.05), (q+8, HKZ-.05)], x-HKW/2, x+HKW/2)
    for x, w in TB: q = S['back_in']; m += along_x([(q+8, TBZ[0]), (q-11.4, TBZ[0]), (q-12.6, TBZ[0]+1), (q-12.6, TBZ[1]-1), (q-11.4, TBZ[1]), (q+8, TBZ[1])], x-w/2, x+w/2)+along_x([(P['y0']+.5, TBZ[0]-6), (P['y0']+.5, TBZ[1]+4.6), (P['y0']-2.6, TBZ[1]), (P['y0']-2.6, TBZ[0])], x-w/2-4, x+w/2+4)
    for x, z in holes(): m -= lathe([(-1, 2.3), (P['y1']-P['y0']-2.6, 2.3), (P['y1']-P['y0']+.01, 5.0), (30, 5.0)], 48).rotate((90, 0, 0)).translate((x, P['y1'], z))
    m += tongue(G['hair'], G['z'], 64.0, 23.0, 23.5, 11.0, tp=38.0)+tongue(G['body'], G['z'], 32.0, 26.0, 13.0, 6.6, tp=11.0)
    for x, w, a, b in GLUE:
        for u in ((x-4, x+4) if w > 10 else (x,)): m -= along_y(rrect(u-2.8, a, u+2.8, b, 2.7), P['y1']-1.5, P['y1']+1)      # channels for vertical beads of glue
    # dock for the arch: a dovetail groove, open at the front
    bx = P['x1']; z = H['arm']; k = rrect(bx-34, z-11, bx+6, z+15, 5.0).intersection(box(-F, -F, bx, F)); d_ = hull(along_y(k, H['y0']+1.0, P['y0']+.5)+along_y(k.buffer(-1), H['y0'], H['y0']+.1)); m += d_-along_y(dove(.18), -50, P['y0'])-along_y(notch(.12), KY-1.0, KY+1.0)
    return m ^ mk(box(-F, -F, F, P['y1']), -300, 300)                  # nothing sticks out behind: the back sits flat on the tiles
KY = 26.0                                                               # where the arch clicks
def notch(g=0.0): x = P['x1']-6.5; z = H['arm']+2; return box(x-.62-g, z-5-g, x+.5, z+5+g)
def dove(g=0.0):
    x = P['x1']; z = H['arm']+2; a, b, d = 5.0+g, 10.0+g, 6.5+g; return Polygon([(x+1, z-a), (x-.0, z-a), (x-d, z-b), (x-d, z+b), (x, z+a), (x+1, z+a)])
def holes(): return [(x, 96 if (x, z) == (-23, 114) else z) for x in (-23, 62, 149, 258) for z in (16, 114)]
def arch_line():
    x, w, t = H['x'], H['w'], H['t']; r = 31.0; zt = H['top']; zc = zt-r; zb = H['arm']
    a = np.radians(np.linspace(180, 0, 60)); top = [(x+(r-t/2)*np.cos(u), zc-t/2+(r-t/2)*np.sin(u)+t/2) for u in a]
    return [(x-w/2+t/2, zb)]+[(x-w/2+t/2, zb+50)]+top+[(x+w/2-t/2, zb+50), (x+w/2-t/2, zb)]
def arch_face():
    ln = arch_line(); loop = LineString(ln).buffer(H['t']/2, join_style='round', cap_style='flat'); x0, x1 = H['x']-H['w']/2, H['x']+H['w']/2; z = H['arm']
    foot = Polygon([(P['x1']+.4, z+15), (P['x1']+.4, z-11), (P['x1']+8, z-11), (x0-6, z-9), (x1-3, z-11), (x1, z-7.5), (x1, z), (x0+4, z+1.5), (x0-6, z+3), (P['x1']+9, z+14)])
    f = loop.union(foot).buffer(5).buffer(-10).buffer(5) if False else loop.union(foot); f = f.buffer(4.0, quad_segs=24).buffer(-4.0, quad_segs=24)
    return f
def arch():
    f = arch_face(); y0, y1 = H['y0'], H['y1']; e = 1.2
    m = along_y(f, y0+e, y1-e)+cone_stack(lambda q: f.buffer(-(e-q)), 0, e, 5).rotate((90, 0, 0)).scale((1, -1, 1)).translate((0, y0, 0))+cone_stack(lambda q: f.buffer(-(e-q)), 0, e, 5).rotate((90, 0, 0)).translate((0, y1, 0))
    # inner side stays light: the ribbon is thin, only its two edges touch the cloth
    m += along_y(dove(), y0, H['yk']); xk = P['x1']-6.5; zk = H['arm']+2
    m -= along_y(box(xk+1.5, zk-14, xk+3.1, zk+14), KY-13, KY+11)              # a thin leaf that gives, so the ridge on it can click
    m += hull(along_y(box(xk-.01, zk-5, xk+.3, zk+5), KY-1.4, KY+1.4)+along_y(box(xk-.5, zk-5, xk+.3, zk+5), KY-.35, KY+.35))
    return m
def build():
    b, l = bar(); return {k: m.as_original().simplify(.0015) for k, m in dict(shelf=shelf(), bar=b, letters=l, plate=plate(), arch=arch()).items()}      # slivers under 0.0015 mm merged
# ------------------------------------------------------------ things that hang on it, for pictures and clearance only
def medicube(press=0.0):
    """white cylinder, red cap, its own white pump. No logo drawn"""
    r, h, H_ = MED['d']/2, MED['body'], MED['total']-press; b = lathe([(0, r-3), (.8, r-1.2), (3, r), (h-3.5, r), (h-1, r-1.2), (h, r-4)]); zc = h+MED['cap_h']
    c = lathe([(h-.2, MED['cap_d']/2), (zc, MED['cap_d']/2)]); w = Manifold.cylinder(H_-zc-4, 4.0).translate((0, 0, zc-2))+lathe([(zc-.1, 9.5), (zc+4.5, 9.5)])+Manifold.cylinder(9, 6.0).translate((0, 0, H_-12))
    pts = [(0, -4.6+4, H_-4), (0, -14, H_-3.2), (0, -25, H_-6), (0, -MED['tip']+2.4, H_-11)]; w += hull(Manifold.sphere(1, 24).scale((9, 13, 4)).translate((0, 2, H_-4)))
    for p, q, a, d in zip(pts[:-1], pts[1:], (6, 5, 4), (5, 4, 2.6)): w += hull(Manifold.sphere(1, 24).scale((a, 2, 3.2)).translate(p)+Manifold.sphere(1, 24).scale((d, 2, 2.6)).translate(q))
    return b, c, w
def hair_brush():
    """common round scalp brush with an arched handle, 90 across and 80 high (NOAH, Firsthand: 9 x 9 x 8 cm)"""
    b = lathe([(0, 40), (3, 43), (10, 44), (18, 34), (22, 20), (23, 0.5)]).translate((0, 0, 18)); r = 26; a = np.radians(np.linspace(-8, 188, 40))
    ln = LineString([(r*np.cos(u), 52+20*np.sin(u)) for u in a]).buffer(4.0); h = along_y(ln, -13, 13).rotate((0, 0, 0)); t = Manifold()
    for ra, n in ((10, 5), (22, 11), (34, 17)):
        for i in range(n): t += Manifold.cylinder(18.5, 1.2, 3.6, 16).translate((ra*np.cos(2*np.pi*i/n), ra*np.sin(2*np.pi*i/n), 0))
    return b+h, t
def body_brush():
    """flat silicone scrubber 125 x 115 x 10 with a hand slot (Soko and Co listing)"""
    x = [(-34, 0), (34, 0), (62.5, -57.5), (34, -115), (-34, -115), (-62.5, -57.5)]; h = Polygon(x).buffer(-6).buffer(6).difference(Polygon([(-27, -7), (27, -7), (27, -13), (0, -31), (-27, -13)]).buffer(-2).buffer(2))
    m = along_y(h, 0, 6); d = [Manifold.cylinder(5, 1.0, .7, 8).rotate((90, 0, 0)).translate((a, .5, c)) for a in np.arange(-60, 61, 5.0) for c in np.arange(-112, -8, 5.0) if h.buffer(-4).contains(Point(a, c))]
    return m, Manifold.batch_boolean(d, st.m3.OpType.Add)
def mitt():
    """exfoliating mitt 215 high, 145 wide when flat (Kmart OXX listing), held open by the arch"""
    ln = Polygon(arch_line()).buffer(H['t']/2+.6); zt = H['top']+1.5; x = H['x']; w = lambda z: 0
    sec = []; zt = H['top']+7.0
    for z in np.linspace(zt-215, zt-.5, 60):
        u = zt-z; hw = 36*np.sqrt(max(0, 1-(1-min(u, 34)/34)**2))+22*min(1, max(0, (u-20)/170))+1.0*np.sin(z/15.0); hd = 6+11*min(1, u/5)+1.0*np.sin(z/10.0+1)
        sec.append((z, max(hw, 9), max(hd, 7)))
    out = Manifold(); ym = (H['y0']+H['y1'])/2
    rr = lambda hw, hd, z: np.c_[shapely.get_coordinates(box(x-hw+6, ym-hd+6, x+hw-6, ym+hd-6).buffer(6, quad_segs=8).exterior)[:-1], np.full(32+4, z)]
    for (z0, a0, b0), (z1, a1, b1) in zip(sec[:-1], sec[1:]): out += Manifold.hull_points(np.vstack([rr(a0, max(b0, 7), z0), rr(a1, max(b1, 7), z1+.01)]))
    inner = Manifold()
    for (z0, a0, b0), (z1, a1, b1) in list(zip(sec[:-1], sec[1:]))[:52]: inner += Manifold.hull_points(np.vstack([rr(a0-1.6, max(b0, 7)-1.2, z0-.01), rr(a1-1.6, max(b1, 7)-1.2, z1+.01)]))
    cuff = Manifold()
    return out-inner
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); Q = build()
    for k, m in Q.items(): t = tm(m); t.export(f'{sys.argv[1]}/{k}.stl'); print(k, m.status(), np.round(t.bounds, 1).tolist(), 'bodies', len(m.decompose()), 'cm3', round(m.volume()/1000, 1), t.is_watertight)
    ks = ['shelf', 'bar', 'plate', 'arch']
    for i, a in enumerate(ks):
        for c in ks[i+1:]: print(a, c, 'overlap mm3', round((Q[a] ^ Q[c]).volume(), 2))
    print('medicube', [round((sum(medicube(), Manifold()).translate((XM, YM, S['z_med'])) ^ Q[k]).volume(), 1) for k in ks])
    for i, x in enumerate(XB):
        w = sum(big_bottle(), Manifold()).translate((x, YB, S['z_big'])); print('big', i, [round((w ^ Q[k]).volume(), 1) for k in ks])
    w = sum(small_bottle(), Manifold()).translate((XS, YS, S['z_small'])); print('small', [round((w ^ Q[k]).volume(), 1) for k in ks])
