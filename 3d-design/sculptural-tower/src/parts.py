"""Every part of the sculptural tower. z = 0 is the seam plane of a joint. Units mm. Each function returns a manifold solid as it sits in the tower;
PRINT says how to lay it on the bed. Joint: 45 degree cone seam that follows the ribs, three twist lugs, soft tube seal below them."""
import numpy as np, trimesh, manifold3d as m3, hashlib, os
from manifold3d import Manifold as M, CrossSection as CS
from math import pi, sin, cos, tan, radians, degrees, sqrt, hypot
import skin as sk
P = sk.P; H = P['H']; NS = 240
J = dict(cone=87., male=80., bore=81.2, inner=77.1, tip=-23.7, ledge=-28., ledge_r=75.4, lug=83.6, slot=84.2, lug_w=8.5, turn=20., lift=1.2, gap=.1)
T = dict(L=308., H=226., R=18., wall=2.52, floor=2.44, lid=5., open=142.8, gus=165., screw=126., hatch=128.)
def rev(pts, a0=0., a1=360., n=NS):
    s = CS([pts]); s = s if s.area() > 0 else CS([pts[::-1]])
    r = s.revolve(n, a1-a0); return r.rotate((0, 0, a0))
def cyl(r, h, z=0., r2=None, n=NS): return M.cylinder(h, r, r if r2 is None else r2, n).translate((0, 0, z))
def tube(ro, ri, h, z=0., n=NS): return cyl(ro, h, z, n=n)-cyl(ri, h+2, z-1, n=n)
def box(x, y, z, c=(0, 0, 0)): return M.cube((x, y, z), True).translate(c)
def add(*a): return M.batch_boolean(list(a), m3.OpType.Add)
def rsq(L, R, n=64): return CS.square((L-2*R, L-2*R), True).offset(R, m3.JoinType.Round, 2., n)
def tm(m):
    q = m.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)
def clean(m):                     # the mesh as a file will hold it (4 decimals, merged corners) must still be one closed solid
    for tol in (0, .008, .012, .016, .02, .025, .03):
        t = tm(m.simplify(tol) if tol else m); q = trimesh.Trimesh(np.round(t.vertices.astype(np.float32), 4), t.faces, process=True); _, c = np.unique(np.sort(q.edges, 1), axis=0, return_counts=True)
        if (c == 2).all():
            try:
                r = mf(q)
                if r.num_tri() and abs(r.volume()/m.volume()-1) < 1e-3: return q
            except Exception: pass
    raise SystemExit('no clean mesh')
def mf(t): return M(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
CACHE = os.environ.get('SKINCACHE', '/home/user/w/skin'); STEP = float(os.environ.get('STEP', .75))
def skin_solid(azs, a0=0.):
    os.makedirs(CACHE, exist_ok=True); key = hashlib.md5((repr(P)+repr(azs)+repr(STEP)+os.environ.get('TOL', '')+open(sk.__file__).read()).encode()).hexdigest()[:12]; f = f'{CACHE}/{key}.npz'
    if os.path.exists(f): d = np.load(f); v, t = d['v'], d['f']
    else:
        v, t = sk.skin(H, azs, step=STEP); s = mf(trimesh.Trimesh(v, t)); assert s.num_tri() > 0, s.status()
        s = s.simplify(float(os.environ.get('TOL', .05))); s = max(s.decompose(), key=lambda q: q.volume()); q = tm(s); v, t = q.vertices, q.faces; np.savez(f, v=v, f=t)
    return mf(trimesh.Trimesh(v, t))
# ---------- the joint ----------
def male():
    c, r, i, t = J['cone'], J['male'], J['inner'], J['tip']
    ring = rev([(i, t), (r, t), (r, r-c), (c-.1, -.1), (c-.1, 4), (P['Rv']-P['t']-.4, 4), (P['Rv']-P['t']-.4, P['Rv']-P['t']-.4-c+3.5), (i, i-c+3.5)])
    w = J['lug_w']; lug = [rev([(r-.6, -21.6), (r, -21), (J['lug'], -21+J['lug']-r), (J['lug'], -11.8-(J['lug']-r)), (r-.6, -11.2)], a-w, a+w) for a in (60, 180, 300)]
    return add(ring, *lug)
def catches(lock):                # what a socket needs inside it: a sloped catch over each lug, a stop, and a small click that holds the lock
    out = []; w = J['lug_w']; s = J['slot']+.6; b = J['bore']; g = J['slot']; c = J['cone']
    for a in lock:
        for q in np.arange(-w-.4, w+.4, 1.6):
            k = J['gap']+J['lift']*max(0., min(1., (q+w-6.)/(w+4.)))                                          # lead-in: turning pulls the joint 1.2 mm tighter
            out.append(rev([(b, b-c), (s, s-c), (s, -11.8-(s-80)+k), (b, -11.8-(b-80)+k)], a+q, a+q+1.65))
        out.append(rev([(b, b-c), (s, s-c), (s, -24.5), (g, -24.), (b, -24.+g-b)], a-w-3.4, a-w-.3))          # stop
        out.append(rev([(83.25, -11.), (s, -9.), (s, -23.6), (83.25, -22.)], a+w+.9, a+w+1.9))                # click
    return add(*out)
def filled(azs=(0., 120., 240.)):  # the column as if it were solid just behind its outside surface; tells a shelf where the wall really is, also where it swells out round a pocket
    key = hashlib.md5((repr(P)+repr(azs)+'filled'+repr(STEP)+open(sk.__file__).read()).encode()).hexdigest()[:12]; f = f'{CACHE}/{key}.npz'; os.makedirs(CACHE, exist_ok=True)
    if os.path.exists(f): d = np.load(f); v, t = d['v'], d['f']
    else: v, t = sk.skin(H, list(azs), p={**P, 't': 13., 'bore': 1.}, step=STEP); q = tm(mf(trimesh.Trimesh(v, t)).simplify(.06)); v, t = q.vertices, q.faces; np.savez(f, v=v, f=t)
    return mf(trimesh.Trimesh(v, t))
FOOT = 95.
def foot():                       # carries the 45 degree underside of the socket on outwards until it meets the wall, so its edge never starts in the air beside a pocket
    a, z = J['ledge_r'], J['ledge']-1.6; f = rev([(86.5, z-(86.5-a)), (FOOT, z-(FOOT-a)), (FOOT, z-(FOOT-a)+2.6), (86.5, z-(86.5-a)+2.6)]).translate((0, 0, H)) ^ filled()
    z0 = H+z-(FOOT-a)-.3; w = np.linspace(0, 2*pi, 180, False); e = lambda h, R: [(P['pc']+h-P['pz']+R*sqrt(2)*cos(q), R*sin(q), h) for q in w]
    return f-add(*[M.hull_points(e(z0, 43.6)+e(z0+3.8, 39.2)).rotate((0, 0, q)) for q in (0, 120, 240)])          # inside a pocket its lowest end creeps in from the pocket's wall, a third of a millimetre a layer
def arch():                       # a slightly pointed top for the opening behind each pocket: two leaning sides meet instead of one flat span
    r = B['seat']; p = CS([[(-r+.6, -7.), (-r-2.1, 0.), (-r+.6, 7.), (0., 7.), (0., -7.)][::-1]]); p = p if p.area() > 0 else CS([[(-r+.6, -7.), (-r-2.1, 0.), (-r+.6, 7.), (0., 7.), (0., -7.)]])
    return add(*[pocket_frame(p.extrude(32).translate((0, 0, -42)), q) for q in (0, 120, 240)])
def bore_cut(): c, g = J['cone'], J['slot']; return add(rev([(0, g-c), (g, g-c), (c+8, 8), (0, 8)]), cyl(g, 60, -60))
LOCK = (0., 120., 240.)           # in the lower part's own angles: the part above sits turned by 60 degrees
def cone_under(): c = J['cone']; return rev([(J['male'], J['male']-c), (c+12, 12), (c+12, -60), (J['male'], -60)])
def socket_ring(ledge=True):      # thick wall for the socket, with the shelf and groove for the soft tube seal
    o = 86.9; g = J['slot']; l, lr = (J['ledge'] if ledge else -23.8), J['ledge_r']; q = 87.7
    r = rev([(o, 4), (g-.3, 4), (g-.3, l), (q, l-(q-g+.3)), (q, -20), (o, -14)])
    if not ledge: return r
    return add(r, rev([(q, l), (lr, l), (lr, l-1.6), (q, l-1.6-(q-lr))]))
def pocket_frame(m, az): t = P['tilt']; return m.rotate((0, 90-t, 0)).translate((P['pc'], 0, P['pz'])).rotate((0, 0, az))       # local +z = out of the mouth
B = dict(lip=42.9, seat=39.6, body=33., foot=26.5, depth=66., hole=30.5, wall=.9)
def segment(pockets=True):
    s = skin_solid([0., 120., 240.] if pockets else [])-cone_under(); up = lambda m: m.translate((0, 0, H))
    s = s-up(add(rev([(0, J['slot']-J['cone']), (J['slot'], J['slot']-J['cone']), (J['cone']+8, 8), (0, 8)]), cyl(J['slot'], 26, -27.9)))
    s = add(s, up(socket_ring(pockets)-bore_cut().trim_by_plane((0, 0, 1), J['ledge']+.001 if pockets else -60)), male())
    if pockets:
        s = s+foot()
        for az in (0, 120, 240): s = s+pocket_frame(rev([(44.3, -1.), (B['lip']+.1, -1.), (B['seat'], -1.-(B['lip']+.1-B['seat'])), (B['seat'], -5.2), (P['bore']+.25, -5.2-(P['bore']+.25-B['seat'])*3.75), (44.3, -5.2-(P['bore']+.25-B['seat'])*3.75)]), az)   # seat for the basket lip
        s = s-add(*[pocket_frame(cyl(B['seat'], 46, -42), az) for az in (0, 120, 240)])-arch()      # keeps the socket's foot out of the pocket
        s = add(s, up(rev([(83.5, J['ledge']-1), (81.3, J['ledge']-1), (81.3, J['ledge']+3.6), (82.6, J['ledge']+3.6), (84.6, J['ledge']+1.6)])), up(catches(LOCK)))
    else: s = add(s, up(catches(LOCK)))
    s = s-up(rev([(J['cone']-.0, 0), (J['cone']+12, 12), (0, 12), (0, 0)]))
    return max(s.decompose(), key=lambda k: k.volume())
def deburr(m, h=.07):             # shaves off loose inside burrs under 1 mm2, left where a rib's sharp groove meets the mesh grid. Seen on Dec 26 at one spot of a plant level, 0.4 mm across
    b = m.bounding_box(); cuts = []
    for z in np.arange(b[2]+h, b[5]-3., h):
        for p in m.slice(z).decompose():
            q = p.bounds()
            if p.area() < 1. and 88 < hypot((q[0]+q[2])/2, (q[1]+q[3])/2) < 100: cuts.append(p.offset(.03, m3.JoinType.Miter).extrude(h*1.1).translate((0, 0, z-h*.55)))
    return max((m-add(*cuts)).decompose(), key=lambda q: q.volume()) if cuts else m
def tier(): return deburr(segment(True))
def crown(): return deburr(segment(False))
# ---------- top ----------
CAP = 12.                         # cap height above the seam
def top_lid(mount=False):         # flat cap, same twist lock. z = 0 seam
    R = P['Rv']+P['amp']+.35; c = J['cone']; k = CAP; ri = R-3.4
    m = rev([(0, k), (R-1.2, k), (R, k-1.2), (R, R-c), (J['male'], J['male']-c), (J['male'], J['tip']), (J['inner'], J['tip']), (J['inner'], J['inner']-c+3.6), (ri, ri-c+3.6), (ri, k-3), (0, k-3)])
    w = J['lug_w']; r = J['male']; m = add(m, *[rev([(r-.6, -21.6), (r, -21), (J['lug'], -21+J['lug']-r), (J['lug'], -11.8-(J['lug']-r)), (r-.6, -11.2)], a-w, a+w) for a in (60, 180, 300)])
    if mount:
        m = add(m, cyl(12, k+37, -38), *[M.hull(box(70, 3, 1, (46, 0, k-3))+box(2, 3, 34, (11, 0, -12))).rotate((0, 0, a)) for a in (0, 120, 240)])-cyl(8.2, 60, -34.)
    return m
def bush(d):                      # fits a thinner lamp pole into the 16.4 mm sleeve; split so it grips
    return cyl(8.1, 40, 0)-cyl(d/2+.15, 60, -1)-box(1.6, 20, 60, (0, 10, 20))+rev([(d/2+.15, 40), (11, 40), (11, 42), (d/2+.15, 42)])-box(1.6, 30, 60, (0, 15, 30))
D = dict(bot=-9., wall=74.5, h=34., pipe=11.1, hub=13.6, hub_h=37., snap=8.8, holes=48, d=4.8, r=(63.5, 69.5), arc=(-19.25, -13.75, -8.25, -2.75, 2.75, 8.25, 13.75, 19.25))
def shower():                     # drops in from the top of the crown, rests on six tabs; water that cannot leave by the holes spills over its rim, still inside
    b = D['bot']; w = D['wall']
    m = rev([(0, b), (w, b), (w, b+D['h']), (w-1.7, b+D['h']), (w-1.7, b+2.4), (56, b+2.4), (15, b+5.), (0, b+5.)]); u, q = D['hub'], b+D['snap']
    m = add(m, rev([(0, b), (u, b), (u, q-3.5), (u+3.5, q), (u, q+3.5), (u, b+D['hub_h']-.8), (u-.8, b+D['hub_h']), (0, b+D['hub_h'])]), *[rev([(w-1, b), (w, b), (80.5, b+80.5-w), (80.5, b+80.5-w+3), (w-1, b+80.5-w+3)], a-7, a+7) for a in range(30, 360, 60)])
    h = [cyl(D['d']/2, 10, b-1, n=32).translate((D['r'][i % 2]*cos(radians(a+o)), D['r'][i % 2]*sin(radians(a+o)), 0)) for a in range(0, 360, 60) for i, o in enumerate(D['arc'])]
    return m-cyl(D['pipe'], 60, b-5)-add(*h)
def hole_xy(): return np.array([(D['r'][i % 2]*cos(radians(a+o)), D['r'][i % 2]*sin(radians(a+o))) for a in range(0, 360, 60) for i, o in enumerate(D['arc'])])
def cap():                        # turns the jet from the riser back down into the dish. Its six legs click under a bead on the hub, because a strong jet would lift a loose cap
    b = D['bot']+4.9; u = D['hub']; ri, ro, top = 18.6, 20.4, D['bot']+D['hub_h']+11.; q = D['bot']+D['snap']; k = u+3.
    m = rev([(0, top+2.2), (ro-1, top+2.2), (ro, top+1.2), (ro, b), (ri, b), (ri, q-.7-(ri-k)), (k, q-.7), (ri, q-.7+(ri-k)), (ri, top), (0, top)])
    m = m-add(*[M.hull(box(60, 15, .1, (0, 0, b-.1))+box(60, 15, .1, (0, 0, q+10))+box(60, .8, .1, (0, 0, q+17.2))).rotate((0, 0, a)) for a in range(0, 180, 60)])      # water leaves through pointed windows between the legs
    fin_p = [(ri+.6, q+17.), (u+.2, q+23.), (u+.2, top+.3), (ri+.6, top+.3)]; fin = CS([fin_p]); f = M.extrude(fin if fin.area() > 0 else CS([fin_p[::-1]]), 2.4).rotate((90, 0, 0)).translate((0, 1.2, 0))
    return m+add(*[f.rotate((0, 0, a+30)) for a in range(0, 360, 60)])
# ---------- plants ----------
def basket():                     # local z = 0 is the pocket mouth, +z outwards. Prints standing on its foot: the lip flares at 45 degrees and sits in a matching cone
    L, R1, R2, d, w = B['lip']-.35, B['body'], B['foot'], B['depth'], B['wall']; hr = B['hole']
    m = rev([(hr, 0), (L-.6, 0), (L, -.6), (L, -1.), (R1, -1.-(L-R1)), (R2, -d), (0, -d), (0, -d+w), (R2-w, -d+w), (R1-w, -1.-(L-R1)-1.5), (R1-w, -4.7), (hr-1.6, -2.0), (hr-1.6, -1.5), (hr, -1.5)])
    fins = [M.hull(box(4, 2.1, 1, (37, 0, -7))+box(4, 2.1, .6, (37, 0, -36))+box(1, 2.1, .6, (R2+1., 0, -54))+box(1, 2.1, .6, (R1-1.4, 0, -12))).rotate((0, 0, a)) for a in (30, 150, 270)]      # keep the basket square in its pocket
    m = add(m, *fins)-rev([(0, 1), (hr-1.6, 1), (hr-1.6, -2.), (R1-w, -4.7), (R1-w, -1.-(L-R1)-1.5), (R2-w, -d+w), (0, -d+w)])
    sl = [M.hull(box(30, 9, .2, (30, 0, -d+5))+box(30, 9, .2, (30, 0, -29))+box(30, .8, .2, (30, 0, -24.9))).rotate((0, 0, a)) for a in range(0, 360, 60)]      # tall windows, pointed tops so nothing has to bridge
    fl = [box(15, 3.6, 10, (15.5, 0, -d)).rotate((0, 0, a+15)) for a in range(0, 360, 36)]           # star floor, like the picture
    return m-add(*sl)-add(*fl)
def blank():                      # closes a pocket that has no plant
    L = B['lip']-.35; return rev([(0, 0), (L-.6, 0), (L, -.6), (L, -1.), (39.1, -1.-(L-39.1)), (38.6, -12), (36.8, -12), (36.8, -2.2), (0, -2.2)])
def collar():                     # keeps light off the basket: a disc with a stem hole and a slit
    return rev([(9, -1.4), (B['hole']-.3, -1.4), (B['hole']-.3, 0), (9, 0)])-box(40, 2.4, 10, (20, 0, 0))
# ---------- tank ----------
def tank():
    L, HH, R, w, f = T['L'], T['H'], T['R'], T['wall'], T['floor']; e = lambda l, r, h, z: rsq(l, r).extrude(h).translate((0, 0, z))
    m = add(M.hull(e(L-3, R-1.5, .2, 0)+e(L, R, .2, 1.5)), e(L, R, HH-1.5, 1.5))
    li, ri = L-2*w, R-w; cav = add(M.hull(e(li-10, ri-3, .1, f)+e(li-3, ri-1, .1, f+1.5)+e(li, ri, .1, f+5)), e(li, ri, HH-14.2-f-5, f+5), M.hull(e(li, ri, .1, HH-14.2)+e(2*T['open'], 6.8, .1, HH-14.2+ (li/2-T['open'])))); m = m-cav-e(2*T['open'], 6.8, 40, HH-10)
    g = T['gus']
    for a in (90, 180, 270):
        k = CS([[(151, g*sqrt(2)-151), (151, 151), (g*sqrt(2)-151, 151)]]); far = 214.
        gus = M.hull(k.extrude(6.).translate((0, 0, HH-6))+M.sphere(.1, 8).translate((150.5, 150.5, HH-6-(far-g)*.98)))
        c = T['screw']
        m = m+(gus ^ e(L-1, R-.5, HH, 0)).rotate((0, 0, a))-cyl(2.8, 9, HH-8.5, n=32).translate((c, c, 0)).rotate((0, 0, a))-box(40, 8.3, 4.4, (-20+4.2, 0, HH-8.)).rotate((0, 0, 45)).translate((c, c, 0)).rotate((0, 0, a))
    x = L/2-w; mk = lambda z: M.hull(box(.6, 46, 2.4, (x+.3, 70, z))+box(2.4, 46, .4, (x-.6, 70, z+1)))
    return m+mk(f+LOW)+mk(f+FULL-6)+mk(f+FULL)          # one line = lowest water (the pump is 120 mm tall), two lines = full, 12 mm under the lid's socket
NAME_Z = T['H']/2                 # middle of the tank wall
def on_front(m, z=NAME_Z):        # lettering's own frame -> the tank's front wall (-y), the side opposite the cable slot and between two of the lowest pockets
    return m.rotate((90, 0, 0)).translate((0, -T['L']/2, z))
def tank_name(): import lettering as lt; return on_front(lt.raised(lt.nameplate(), lt.NAME['D']))
def _hatch_cut(off):               # everything beyond the 45 degree bevelled diagonal
    d = T['hatch']+off; p = M.extrude(CS([[(d+40, -40.), (d+300, -40.), (d+300, 0.), (d, 0.)]]), 600).rotate((90, 0, 0)).translate((0, 300, 0)); return p.rotate((0, 0, 45))
def lid_blank(): L = T['L']; return add(rsq(L-1.6, T['R']-.8).extrude(.1).translate((0, 0, -.1)), M.hull(rsq(L-1.6, T['R']-.8).extrude(.1).translate((0, 0, -.1))+rsq(L, T['R']).extrude(T['lid']-.8).translate((0, 0, -T['lid']))))
LOW, FULL = 122., 190.
LROT = 105.                       # first tier's pockets point to 105, 225 and 345 degrees, clear of the hatch corner (45)
def tank_lid():                   # top face at z = 0, which is also the seam plane of the first joint
    t = T['lid']; c = J['cone']; so = 87.6; m = lid_blank(); hi = T['open']-.5
    lip = (rsq(2*hi, 9.5).extrude(6).translate((0, 0, -t-6)))-(rsq(2*hi-6, 7).extrude(8).translate((0, 0, -t-7)))
    ribs = []
    for a in (0, 90, 180, 270):
        for o in (-26, 26): ribs.append(M.hull(box(hi-so+6, 3.2, 1, ((hi+so-6)/2, o, -t+.4))+box(4, 3.2, 1, (so-4, o, -26))+box(4, 3.2, 1, (hi-2, o, -14))).rotate((0, 0, a)))
    for a in (45, 135, 225, 315): ribs.append(M.hull(box(4, 3.2, 1, (so-1, 0, -t+.4))+box(4, 3.2, 1, (so-1, 0, -26))+box(4, 3.2, 1, ((T['hatch']-14 if a == 45 else 158), 0, -t+.4))+box(4, 3.2, 1, ((T['hatch']-14 if a == 45 else 158), 0, -12))).rotate((0, 0, a)))
    ribs.append(M.hull(box(3.2, 168, 1, (T['hatch']-12, 0, -t+.4))+box(3.2, 164, 1, (T['hatch']-12, 0, -13))).rotate((0, 0, 45)))
    far = add(*[M.extrude(CS([[(164.4, -90), (300, -90), (300, 90), (164.4, 90)]]), 40).translate((0, 0, -45)).rotate((0, 0, a)) for a in (135, 225, 315)])       # room for the tank's screw corners
    m = add(m, cyl(so, 26, -26), lip-far, *[r-far for r in ribs])
    m = m-_hatch_cut(0)-bore_cut()+catches(tuple(q+LROT for q in (60, 180, 300)))
    n = M.hull(cyl(5.5, 40, -30, n=48).translate((-70, 154-20, 0))+cyl(5.5, 40, -30, n=48).translate((-70, 170, 0))); m = m-n          # cable slot, back edge
    for a in (90, 180, 270): s = T['screw']; m = m-add(cyl(2.8, 20, -15, n=48), cyl(2.8, 2.9, -2.9, 5.7, n=48), cyl(5.7, 1, 0, n=48)).translate((s, s, 0)).rotate((0, 0, a))
    return m
def hatch():
    m = (lid_blank() ^ _hatch_cut(.45)); hi = T['open']-.5
    lip = (rsq(2*hi, 9.5).extrude(5).translate((0, 0, -T['lid']-5)))-(rsq(2*hi-6, 7).extrude(7).translate((0, 0, -T['lid']-6))); m = m+(lip ^ _hatch_cut(12))
    k = CS([[(-3.8, .01), (0, -3.8), (3.8, .01)]]).extrude(56).rotate((90, 0, 0)).translate((T['hatch']+13, 28, 0)).rotate((0, 0, 45)); return m-k          # finger groove, 45 degree sides
PRINT = dict(tank_name=None, tier='up', crown='up', tank='up', shower='up', top_lid='flip', top_lid_lamp='flip', cap='flip', basket='up', blank='flip', collar='up', tank_lid='flip', hatch='flip')
def on_bed(m, how):
    if how is None: return m
    if how == 'flip': m = m.rotate((180, 0, 0))
    return m.translate((0, 0, -m.bounding_box()[2]))
MAKE = dict(tier=tier, crown=crown, tank=tank, tank_name=tank_name, tank_lid=tank_lid, hatch=hatch, top_lid=top_lid, top_lid_lamp=lambda: top_lid(True), shower=shower, cap=cap, basket=basket, blank=blank, collar=collar)
if __name__ == '__main__':
    import sys, time
    for n in sys.argv[2:] or MAKE:
        t0 = time.time(); m = MAKE[n](); b = m.bounding_box(); p = on_bed(m, PRINT[n]); t = clean(p); t.export(f'{sys.argv[1]}/{n}.stl')
        print(f'{n:13s} {m.volume()/1000:7.1f} cm3 {m.num_tri():8d} tri  bodies {len(m.decompose())}  size {b[3]-b[0]:.1f} x {b[4]-b[1]:.1f} x {b[5]-b[2]:.1f}  watertight {t.is_watertight}  {time.time()-t0:.0f}s', flush=True)
