"""SmartFarm aeroponic tower: parametric CAD (manifold3d + trimesh). Units mm.
Every size that matters is in P. Run build.py to regenerate all parts."""
import numpy as np, manifold3d as mf, trimesh
from math import sin, cos, radians, pi, sqrt, tan
M, CS = mf.Manifold, mf.CrossSection
P = dict(bore=180., wall=1.74, pitch=210., flutes=36, flute=1.0, band=4.6, seat=0.8, spigot=10., socket_gap=0.5,
         rod_r=99., rod_hole=6.8, lug=14.5,
         port_tilt=40., port_r=117., port_id=55., port_wall=1.8, port_z=(80., 170.), port_az=((45, 225), (135, 315)),
         cord=2.5, cord_groove=2.2, riser_od=26.8, hub_h=42., arm_w=26., rim_r=(140., 200.))

def rev(pts, n=240):
    a = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, list(pts[1:])+[pts[0]]))
    return M.revolve(CS([pts if a > 0 else pts[::-1]]), n)
def cyl(r, h, z=0, r2=None, n=96): return M.cylinder(h, r, r if r2 is None else r2, n).translate((0, 0, z))
def tube(ro, ri, h, z=0, n=240): return cyl(ro, h, z, n=n) - cyl(ri, h+2, z-1, n=n)
def box(x0, x1, y0, y1, z0, z1): return M.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))
def ring4(m, off=0): return M.batch_boolean([m.rotate((0, 0, a+off)) for a in (0, 90, 180, 270)], mf.OpType.Add)
def add(*a): return M.batch_boolean([x for x in a if x is not None], mf.OpType.Add)
def to_tm(m):
    g = m.to_mesh(); t = trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts, process=False); t.merge_vertices(); return t
def from_tm(t): return M(mf.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
def rounded_plate(poly_cs, h, z=0): return M.extrude(poly_cs, h).translate((0, 0, z))

RI = P['bore']/2; RO = RI+P['wall']; RS = RO+P['seat']+.2     # RS: radius where the 45 deg seat begins
RB = RS+P['band']; H = P['pitch']

def fluted(z0, z1, off=0.):
    """Reeded wall: inner and outer face move together, so it is always four 0.4 mm lines thick."""
    n = P['flutes']*16; a = np.linspace(0, 2*pi, n, endpoint=False)
    r = RI+off+P['flute']*(0.5+0.5*np.cos(P['flutes']*a))
    return M.extrude(CS([np.c_[r*np.cos(a), r*np.sin(a)].tolist()]), z1-z0).translate((0, 0, z0))

def seat_cut_above(z):   # everything above the 45 deg cone whose base circle RS is at height z
    return rev([(RS, z), (RS+60, z+60), (RS+60, z+140), (0, z+140), (0, z), ])
def seat_cut_below(z):
    return rev([(RS, z), (RS+60, z+60), (RS+60, z-80), (RS, z-80)])

def lugs(z0, z1, up=0., down=0.):
    """Four ears for the tie rods, only at the joints. up/down: 45 deg fairing length above/below."""
    R, d = P['rod_r'], P['lug']; base = box(RI+1, RO, -14, 14, z0, z1)
    m = M.hull(cyl(d/2, z1-z0, z0, n=48).translate((R, 0, 0)) + base)
    if up: m = M.hull(m + box(RI+1, RO, -9, 9, z1, z1+up))
    if down: m = M.hull(m + box(RI+1, RO, -9, 9, z0-down, z0))
    return ring4(m)

def interface_bottom():  # male, pointing down: water always drips to the inside (a roof-tile lap)
    s = P['spigot']; bd = P['band']
    return rev([(RI, -s), (RO-.5, -s), (RO, -s+.8), (RO, 0), (RS, 0), (RB, bd), (RB, bd+2), (RO-.2, bd+2+(RB-RO+.2)*1.3), (RI, bd+2+(RB-RO+.2)*1.3)])
def interface_top(z):
    g = RO+P['socket_gap']; s = P['spigot']+1.5
    return rev([(RI, z-s-(g-RI)-1.2), (RO, z-s-(g-RI)-1.2), (RO, z-s-4.), (RB, z-s+2.4), (RB, z+P['band']), (RS, z), (g, z), (g, z-s), (RI, z-s-(g-RI))])
def cord_groove(z):      # for 2.5 mm silicone cord: about 0.2 mm squeeze once the seats touch
    return rev([(RS+.8, z-.35), (RS+3.6, z-.35), (RS+3.6, z+20), (RS+.8, z+20)])

def port_frame(m, az, zc): # local +z = port axis (up and out)
    return m.rotate((0, P['port_tilt'], 0)).translate((P['port_r'], 0, zc)).rotate((0, 0, az))
def port_shell(az, zc, inner=False):
    """Pocket that grows out of the wall. The hollow is the same shape 1.8 mm smaller, so the wall is even."""
    w = 0 if not inner else P['port_wall']
    R = P['port_id']/2+P['port_wall']-w; t = P['port_tilt']; Ro_ = P['port_id']/2+P['port_wall']
    rim = cyl(R, 6, -6, n=96).rotate((0, t, 0)).translate((P['port_r'], 0, zc))
    low = -(Ro_*sin(radians(t))+(P['port_r']+Ro_*cos(radians(t))-RO)*1.21)+w*1.5
    a = np.linspace(0, 2*pi, 80, endpoint=False); top = 19-w*5.6      # inside, the roof of the mouth is the tilted bore itself, 50 deg from level: prints without support
    e = CS([np.c_[(low+top)/2+(top-low)/2*np.cos(a), (Ro_+1.5-w)*np.sin(a)].tolist()])
    patch = M.extrude(e, 2.7 if inner else 12.).rotate((0, -90, 0)).translate((RO+.5, 0, zc))   # reaches well inside the curved wall, so no gap beside the pocket
    m = M.hull(rim+patch)
    if inner:
        m += M.hull(patch + patch.translate((-14, 0, 0)))
        m += (cyl(P['port_id']/2, 8, -6, n=96) + cyl(P['port_id']/2, 2.4, -1.2, r2=P['port_id']/2+.7)).rotate((0, t, 0)).translate((P['port_r'], 0, zc))
    return m.rotate((0, 0, az))
def port_outer(az, zc): return port_shell(az, zc)

def tier(ports=True):
    pl = [(a, z) for z, azs in zip(P['port_z'], P['port_az']) for a in azs] if ports else []
    body = add(fluted(0, H+2, P['wall']), *[port_outer(a, z) for a, z in pl]) - fluted(-50, H+50)
    body += lugs(-8, 14, up=13) + lugs(H-9, H+22, down=18)
    body = body - seat_cut_above(H) - seat_cut_below(0)
    body = (body ^ rev([(0, 0), (260, 0), (260, H+40), (0, H+40)])) + interface_bottom() + interface_top(H)
    g = RO+P['socket_gap']; s = P['spigot']+1.5
    body -= rev([(0, H-s-(g-RI)), (RI, H-s-(g-RI)), (g, H-s), (g, H+20), (0, H+20)])
    if pl: body -= add(*[port_shell(a, z, True) for a, z in pl]) - cyl(300, 30, -20) - cyl(300, 60, H-s-(g-RI)-1.2)
    body -= ring4(cyl(P['rod_hole']/2, 400, -60, n=32).translate((P['rod_r'], 0, 0)))
    return body - cord_groove(H)

def cup(L=58., rt=None, flange=3.8):
    """Net cup: wide flat ribs, not thin rods. Prints upright, no supports. Shoulder rests on the port rim."""
    Rt = rt or P['port_id']/2-.9; Rb = 18.5; w = 2.2
    def shell(o): return rev([(0, 0), (Rb-o, 0), (Rt-o, L), (Rt-o, L+.01), (0, L+.01)], 96)
    fl = rev([(Rt-2, L-5), (Rt, L-1.3), (Rt+flange, L-1.3+flange), (Rt+flange, L+4), (Rt+flange-.6, L+4.6), (Rt-w, L+4.6), (Rt-w, L-5)], 96)
    c = shell(0) - shell(w).translate((0, 0, 2.4)) + fl - cyl(Rt-w, 12, L-.5)
    n = 8; cuts = []
    for i in range(n):
        for z0, z1, s in ((7, 24, 7.5), (28, 45, 9.0)):
            q = M.hull(box(8, 40, -s/2, s/2, z0+s*.35, z1-s*.5) + box(8, 40, -.6, .6, z0, z1))
            cuts.append(q.rotate((0, 0, i*360/n+(22.5 if z0 > 20 else 0))))
    cuts += [cyl(2.6, 6, -1, n=24).translate((9.5*cos(i*pi/3), 9.5*sin(i*pi/3), 0)) for i in range(6)] + [cyl(2.6, 6, -1, n=24)]
    return c - add(*cuts)

def port_plug():
    """Opaque blank for an empty port."""
    Rt = P['port_id']/2-.6
    return rev([(0, 0), (Rt+3.6, 0), (Rt+3.6, 2.2), (Rt, 2.2), (Rt-.6, 12), (Rt-2.4, 12), (Rt-2.0, 2.4), (0, 2.4)], 96)

CAP_T = 17.
def sprout(z0, z1, k=1.):
    """Two-leaf mark for the colour inlay (own drawing)."""
    def leaf(L, w, deg, mir):
        a = np.linspace(0, pi, 40)
        p = np.r_[np.c_[L*(1-np.cos(a))/2, w*np.sin(a)**1.1], np.c_[L*(1+np.cos(a))/2, -w*.45*np.sin(a)**1.1][1:-1]]
        c, s_ = cos(radians(deg)), sin(radians(deg)); q = np.c_[p[:, 0]*c-p[:, 1]*s_, p[:, 0]*s_+p[:, 1]*c]
        if mir: q[:, 0] *= -1
        A = np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1])
        return M.extrude(CS([(q if A > 0 else q[::-1]).tolist()]), z1-z0)
    st = M.extrude(CS([[(-2.2*k, -36*k), (2.2*k, -36*k), (2.2*k, 4*k), (-2.2*k, 4*k)]]), z1-z0)
    return add(leaf(48*k, 15*k, 40, False).translate((0, 0, 0)), leaf(38*k, 12*k, 34, True).translate((0, -10*k, 0)), st).translate((0, 0, z0))
def cap(inlay=False):
    """Flat lid. Prints face down, so the top is as smooth as the plate and takes a colour inlay in the first layers."""
    t = CAP_T; bd = P['band']
    m = interface_bottom() ^ rev([(0, -8), (260, -8), (260, 4.5), (0, 4.5)])
    m += rev([(RI, 0), (RB-.01, 0) if False else (RS, 0), (RB, bd), (RB, t-3), (RB-3, t), (0, t), (0, t-2.4), (RI-4, t-2.4), (RI, t-6.4)])
    m += tube(RI-6, RI-7.6, 5, t-7)          # drip ring: water under the lid falls inside, never into the joint
    lg = ring4(M.hull(cyl(P['lug']/2, t+8, -8, n=48).translate((P['rod_r'], 0, 0)) + box(RI+1, RO, -14, 14, -8, t))) - seat_cut_below(0) - cyl(RI, 100, -50, n=240) - cyl(RS+.02, 30, -30, n=240)
    m += lg
    m -= ring4(cyl(P['rod_hole']/2, 100, -40, n=32).translate((P['rod_r'], 0, 0)))
    ink = sprout(t-.6, t+1, 1.25)
    return (m ^ ink) if inlay else (m - ink)

TRAY = dict(hole=4.2, off=(-14, -7, 0, 7, 14), stand=17., wall=22.)
def _tray(rflange, rwall, rhole, rstand):
    """Top shower. Water leaves four side holes in the feed pipe, fills the tray and falls through 20 holes set over the
    plant columns. If holes clog, the four tall standpipes send the overflow down the middle of the column, never outside."""
    rr = P['riser_od']/2+.3; T = TRAY
    t = rev([(0, 0), (rflange-2.4, 0), (rflange, 2.4), (0, 2.4)]) + tube(rwall, rwall-1.8, T['wall'], 0)
    t += cyl(rr+2., T['stand']+1.5, 0)
    t += ring4(cyl(8.2, 2.4+T['stand'], 0, n=48).translate((rstand, 0, 0)))
    t -= ring4(cyl(6.6, 60, -5, n=48).translate((rstand, 0, 0))) + cyl(rr, 60, -5)
    for a in (45, 135, 225, 315):
        for d in T['off']: t -= cyl(T['hole']/2, 10, -3, n=24).translate((rhole, 0, 0)).rotate((0, 0, a+d))
    return t
def tray(): return _tray(RO+.1, RI-1.5, 81., 48.)

def hub(top='column'):
    """Base ring. Same seat as a tier on top, four pockets underneath for the arms, ledge for the root basket."""
    h = P['hub_h']; w = P['arm_w']/2+6
    blk = ring4(M.hull(box(RI+2, 122, -w, w, 0, 26) + box(RI+2, 124, -w+2, w-2, 2, 24) + box(RI+2, 110, -w, w, 0, h-4)))
    b = tube(RO+1.5, 60, h) + blk + (lugs(0, h+30) - seat_cut_above(h))
    b = b - rev([(0, -50), (RI-7.5, -50), (RI-7.5, 12), (RI, 19.5), (RI, 200), (0, 200)])
    b = b + (interface_top(h) ^ cyl(300, 300, 0))
    g = RO+P['socket_gap']; s = P['spigot']+1.5
    b -= rev([(0, h-s-(g-RI)), (RI, h-s-(g-RI)), (g, h-s), (g, h+40), (0, h+40)])
    aw = P['arm_w']/2+.3; b -= ring4(M.extrude(CS([[(-aw, -1), (aw, -1), (aw, 13.4), (aw-4.8, 18.2), (-aw+4.8, 18.2), (-aw, 13.4)]]), 200-RI-4.5).rotate((90, 0, 90)).translate((RI+4.5, 0, 0)))      # chamfered ceiling: short bridge
    b -= ring4(cyl(P['rod_hole']/2, 400, -60, n=32).translate((P['rod_r'], 0, 0)))
    b -= cord_groove(h)
    return b

def arm():
    """Carries the tower to the tub rim. Prints on its side so the layers run along the arm."""
    w = P['arm_w']; r0, r1 = RI+5, P['rim_r'][1]+8
    prof = CS([[(r0, -14), (r1-6, 0-2), (r1, 2), (r1, 14), (r1-3, 18), (r0, 18)]])
    a = M.extrude(prof, w).rotate((90, 0, 0)).translate((0, w/2, 0))
    a = M.hull(box(r0, 126, -w/2, w/2, -14, 18) + box(r1-10, r1, -w/2, w/2, 0, 18)) + box(126, r1-4, -w/2, w/2, 0, 18)
    a -= M.hull(cyl(P['rod_hole']/2, 100, -50, n=32)+box(-.4, .4, 0, P['rod_hole']*.71, -50, 50)).translate((P['rod_r'], 0, 0))      # teardrop: the arm prints on its side
    x0, x1 = P['rim_r'][0]-4, P['rim_r'][1]-2; xm = (x0+x1)/2       # two bolt slots with a web between and peaked ends: only short bridges when printed on its side
    for u, v in ((x0, xm-3), (xm+3, x1)): a -= M.extrude(CS([[(u, -3.4), (v, -3.4), (v, 0), (v-3.4, 3.4), (u+3.4, 3.4), (u, 0)]]), 100).translate((0, 0, -50))
    a -= add(*[M.extrude(CS([[(k*(w/2-4.8), 18.1), (k*(w/2+.1), 13.2), (k*(w/2+9), 13.2), (k*(w/2+9), 18.1)][::k]]), 300).rotate((90, 0, 90)) for k in (1, -1)])
    # flat underside from the tub rim outwards
    a -= box(P['rim_r'][0]-12, 300, -30, 30, -50, 0)
    return a

def rim_clamp():
    """Hooks under the tub's rim; one M6 bolt through the arm slot."""
    c = box(-22, 16, -13, 13, 0, 12) + M.hull(box(-22, -10, -13, 13, 0, 24) + box(-22, -12, -13, 13, 0, 30))
    c = c - cyl(3.4, 60, -10, n=32).translate((3, 0, 0)) - cyl(5.9, 6.2, -1, n=6).translate((3, 0, 0))
    return c

def cover(service=False):
    """One quarter of the splash and light cover. Rests on two arms: no bucket lid to cut or weld."""
    R1 = 206.; r0 = RB+4
    a = np.linspace(radians(.6), radians(89.4), 80)
    out = np.r_[np.c_[R1*np.cos(a), R1*np.sin(a)], np.c_[r0*np.cos(a[::-1]), r0*np.sin(a[::-1])]]
    base = M.extrude(CS([out.tolist()]), 2.6)
    b = radians(.6); a2 = a
    lip = np.r_[np.c_[R1*np.cos(a2), R1*np.sin(a2)], np.c_[(R1-3)*np.cos(a2[::-1]), (R1-3)*np.sin(a2[::-1])]]
    base += M.extrude(CS([lip.tolist()]), 7.5)
    k = P['arm_w']/2+8
    notch = box(0, 128, -k, k, -5, 30) + box(-k, k, 0, 128, -5, 30)
    base -= notch
    for t in (1/3, 2/3):  # bolt heads in the arm slots stay reachable
        pass
    if service:
        base -= cyl(11, 20, -5, n=48).translate((165*cos(radians(28)), 165*sin(radians(28)), 0))
        base -= M.hull(cyl(8, 20, -5, n=48).translate((178*cos(radians(62)), 178*sin(radians(62)), 0)) + cyl(8, 20, -5, n=48).translate((215*cos(radians(62)), 215*sin(radians(62)), 0)))
    else:
        g = M.hull(cyl(9, 20, -5, n=48).translate((176*cos(radians(40)), 176*sin(radians(40)), 0)) + cyl(9, 20, -5, n=48).translate((176*cos(radians(50)), 176*sin(radians(50)), 0)))
        base += M.hull(cyl(13, 7.5, 0, n=48).translate((176*cos(radians(40)), 176*sin(radians(40)), 0)) + cyl(13, 7.5, 0, n=48).translate((176*cos(radians(50)), 176*sin(radians(50)), 0))) - g
        base += (M.hull(cyl(12, 1.6, 0, n=48).translate((176*cos(radians(40)), 176*sin(radians(40)), 0)) + cyl(12, 1.6, 0, n=48).translate((176*cos(radians(50)), 176*sin(radians(50)), 0))))
    return base

def basket():
    """Catches roots before the reservoir and centres the riser. Tall side windows are the built-in overflow."""
    Ro = RI-9; h = 52; rr = P['riser_od']/2+.5
    b = rev([(0, 0), (Ro-8, 0), (Ro, 8), (Ro, h-10), (RI-1, h-2), (RI-1, h), (Ro-2, h), (Ro-2, 8.8), (Ro-8.6, 2.4), (0, 2.4)])
    b += cyl(rr+2.6, 22, 0)
    cuts = []
    for ri, ro, n in ((22, 42, 12), (45, 69, 18)):
        for i in range(n):
            cuts.append(M.hull(box(ri+3, ro-3, -2.2, 2.2, -2, 6) + box(ri, ro, -.4, .4, -2, 6)).rotate((0, 0, (i+.5)*360/n)))
    for i in range(16):
        cuts.append(M.hull(box(Ro-6, Ro+4, -9, 9, 25, 30) + box(Ro-6, Ro+4, -.5, .5, 25, 38.5)).rotate((0, 0, i*22.5+11.25)))
        cuts.append(box(Ro-6, Ro+4, -2.2, 2.2, 11, 21).rotate((0, 0, i*22.5)))
        cuts.append(box(Ro-6, Ro+4, -2.2, 2.2, 11, 21).rotate((0, 0, i*22.5+11.25)))
    b -= cyl(rr, 60, -5)
    return b - add(*cuts)

def pump_guard(d=92., h=95.):
    g = rev([(0, 0), (d/2, 0), (d/2, h), (d/2-2, h), (d/2-2, 2.4), (0, 2.4)], 120)
    cuts = []
    for i in range(30):
        for z0, z1 in ((8, 34), (40, 66)):
            cuts.append(M.hull(box(d/2-6, d/2+4, -1.6, 1.6, z0, z1-1.5) + box(d/2-6, d/2+4, -.3, .3, z0, z1)).rotate((0, 0, i*12)))
    cuts.append(box(d/2-6, d/2+4, -7, 7, h-18, h+5))
    lid_lugs = None
    return g - add(*cuts)

def pump_guard_lid(d=92.):
    l = rev([(0, 0), (d/2+2.6, 0), (d/2+2.6, 9), (d/2+.5, 9), (d/2+.5, 2.4), (0, 2.4)], 120)
    return l - cyl(12, 20, -5) - M.hull(cyl(8, 20, -5).translate((d/2-7, 0, 0)) + cyl(8, 20, -5).translate((d/2+20, 0, 0)))

def float_bracket():
    b = box(-17, 17, -13, 13, 0, 5) + box(-17, 17, 9, 13, -72, 5) + M.hull(box(-17, -13, -13, 13, 0, 5) + box(-17, -13, 9, 13, -26, 5)) + M.hull(box(13, 17, -13, 13, 0, 5) + box(13, 17, 9, 13, -26, 5))
    b -= M.hull(cyl(3.4, 30, -10, n=32).translate((0, -4, 0)) + cyl(3.4, 30, -10, n=32).translate((0, 2, 0)))
    b -= cyl(10.75, 40, -20, n=64).rotate((90, 0, 0)).translate((0, 11, -50))
    return b

def mist_clip():
    """Snaps on the dry centre pipe and holds a 3/8 in (9.5 mm) mist line and its nozzle fittings upright."""
    r = P['riser_od']/2; h = 14
    c = cyl(r+3.2, h, 0) + ring4(M.hull(cyl(8, h, 0, n=48).translate((r+8.6, 0, 0)) + box(r-2, r+4, -8, 8, 0, h)), 0)
    c -= cyl(r-.1, 60, -5)
    c -= ring4(cyl(4.9, 60, -5, n=48).translate((r+8.6, 0, 0)) + box(r+8.6, r+30, -4.1, 4.1, -5, 60))
    c -= M.hull(box(5, 40, -5, 5, -5, 60) + box(5, 40, -5, 5, -5, 60)).rotate((0, 0, 45))
    return c

def gasket():  # TPU alternative to silicone cord, hex section
    d = P['cord']; r = RS+P['band']/2+.2+.6
    return rev([(r-d*.3, 0), (r+d*.3, 0), (r+d*.5, d*.42), (r+d*.3, d*.9), (r-d*.3, d*.9), (r-d*.5, d*.42)], 240)

# ---------------------------------------------------------------- candidate D: 150 mm DWV PVC pipe + printed ports
PIPE_OD, PIPE_ID = 160.2, 152.0
def pipe_foot():
    """Same seat as a tier underneath, socket for the pipe on top. Inner lip sends the wall film inside."""
    ro = PIPE_OD/2+.5; o = ro+4; z = 17.
    m = interface_bottom() ^ rev([(0, -20), (260, -20), (260, P['band']+2), (0, P['band']+2)])
    m += rev([(PIPE_ID/2-1, z), (RI, 0), (RS, 0), (RB, P['band']), (RB, 8), (o, 8+(RB-o)*1.2), (o, z+45), (ro, z+45), (ro, z+8), (PIPE_ID/2-1, z+8)])
    m += lugs(-8, 16) - seat_cut_below(0) - cyl(RI, 200, -100, n=240)
    m -= ring4(cyl(P['rod_hole']/2, 200, -60, n=32).translate((P['rod_r'], 0, 0)))
    for a in (45, 135, 225, 315): m -= cyl(2.2, 60, 60, n=24).rotate((0, 90, 0)).translate((0, 0, z+30)).rotate((0, 0, a))
    return m
def pipe_cap():
    ro = PIPE_OD/2+.5
    return rev([(0, 0), (ro+1, 0), (ro+3, 2), (ro+3, 40), (ro, 40), (ro, 2.4), (0, 2.4)]) + tube(PIPE_ID/2-5, PIPE_ID/2-6.8, 6, 2)
def pipe_tray(): return _tray(PIPE_OD/2-.6, PIPE_ID/2-1.2, 66., 40.)
def pipe_saddle():
    """Port for a pipe wall. A tongue passes through the cut-out, so drips land inside the pipe, not on the glue line."""
    global RO, RI
    ro_, ri_, pr = RO, RI, P['port_r']
    try:
        RO, RI, P['port_r'] = PIPE_OD/2+3, PIPE_OD/2, PIPE_OD/2+25
        outer = port_shell(0, 0); inner = port_shell(0, 0, True)
        t = radians(P['port_tilt']); r0 = PIPE_OD/2+.2
        fl = tube(r0+3, r0, 150, -106, n=360) ^ box(0, 200, -43, 43, -106, 44)
        # trim the flange where it would pass the rim plane, so the part sits flat on its rim
        ax = (sin(t), 0, cos(t)); off = P['port_r']*sin(t)
        body = outer + fl
        tongue = (M.hull(port_shell(0, 0) ^ box(40, r0+2, -60, 60, -300, 300)) ^ tube(r0+1, PIPE_ID/2-7, 300, -150, n=360) ^ box(0, 200, -27.3, 27.3, -84, -52))
        tongue = (tube(r0+1, PIPE_ID/2-7, 24, -78, n=360) ^ box(0, 200, -20, 20, -78, -54)) - rev([(0, -66), (PIPE_ID/2-7, -66), (r0+2, -66+(r0+9-PIPE_ID/2)*1.2), (r0+2, 0), (0, 0)])
        body = body - cyl(r0, 400, -200, n=360) + (tongue - (cyl(r0+.5, 100, -74.2, n=360)))
        body = body - (inner - cyl(PIPE_ID/2-20, 400, -200))
        body = body.trim_by_plane((-ax[0], 0, -ax[2]), -off)
        for y in (-36, 36):
            for z in (-96, -40): body -= cyl(2.2, 60, 60, n=24).rotate((0, 90, 0)).rotate((0, 0, degrees_(y/ r0))).translate((0, 0, z))
        return body
    finally: RO, RI, P['port_r'] = ro_, ri_, pr
def degrees_(x): return x*180/pi

# ---------------------------------------------------------------- candidate B: parts that strengthen the zip tower
def zip_foot(spacer_tm):
    """Our seat underneath, the zip tower's own twist-lock socket on top (cut from its 120 mm spacer, CC BY-NC 4.0, blove)."""
    sp = from_tm(spacer_tm).translate((-57.5, -57.5, 0)).trim_by_plane((0, 0, 1), 112.).translate((0, 0, -112+34))
    m = interface_bottom() ^ rev([(0, -20), (260, -20), (260, P['band']+2), (0, P['band']+2)])
    m += rev([(RI, 0), (RS, 0), (RB, P['band']), (RB, 8), (57.5, 8+(RB-57.5)*.95), (53.6, 8+(RB-57.5)*.95), (RI, 4)]) if False else rev([(RI, -.01), (RS, -.01), (RB, P['band']), (RB, 7), (62, 38), (57.5, 44), (53.5, 44), (53.5, 34), (RI-2, 2)])
    m += sp.translate((0, 0, 9.5))
    m += lugs(-8, 14, up=10) - seat_cut_below(0) - rev([(0, -50), (RI, -50), (RI, 2), (53.5, 36), (53.5, 100), (0, 100)])
    return m - ring4(cyl(P['rod_hole']/2, 200, -60, n=32).translate((P['rod_r'], 0, 0)))
def zip_gasket():
    """TPU washer for the zip tower's 45 deg shoulder: fills the 0.57 mm of free play measured in its joint."""
    t = .85*sqrt(2); return rev([(54.2, 0), (54.2+t, 0), (57.2, 3.0-t), (57.2, 3.0)], 180)      # flat foot, so the first layer sticks
def zip_open_floor(tm3):
    """3-way module with its sieve floor opened to three spokes, as builders asked for."""
    m = from_tm(tm3); cut = tube(46, 26.2, 4.2, -2)
    for a in (30, 150, 270): cut -= box(0, 60, -3.6, 3.6, -5, 10).rotate((0, 0, a))
    return add(m - cut, *[box(24.5, 48, -2, 2, 0, 6).rotate((0, 0, a)) for a in (30, 150, 270)])

# ---------------------------------------------------------------- test pieces
def joint_coupon():
    """The real tower joint at 60 mm bore. Lower half is a cup, upper half a short tube: fit the cord, press together,
    fill to the brim above the joint, wait 24 h on a paper towel."""
    global RI, RO, RS, RB
    keep = RI, RO, RS, RB
    try:
        RI = 30.; RO = RI+P['wall']; RS = RO+P['seat']+.2; RB = RS+P['band']
        z = 34.; lo = tube(RO, RI, z, 0) + cyl(RO, 2.4, 0) + interface_top(z)
        g = RO+P['socket_gap']; s = P['spigot']+1.5
        lo -= rev([(0, z-s-(g-RI)), (RI, z-s-(g-RI)), (g, z-s), (g, z+20), (0, z+20)]) + cord_groove(z)
        up = interface_bottom() + tube(RO, RI, 26, 4)
        return lo, up.translate((0, 0, P['spigot']))
    finally: RI, RO, RS, RB = keep
def fit_gauge():
    """Three riser collars (pipe +0.4, +0.6, +0.9 mm; one, two, three dots) and a light-leak step wedge: 1.0 / 1.74 / 2.6 mm."""
    m = box(0, 112, 0, 40, 0, 1.0) + box(37, 112, 0, 40, 0, 1.74) + box(75, 112, 0, 40, 0, 2.6)
    for i, d in enumerate((.4, .6, .9)):
        r = (P['riser_od']+d)/2; x = 18+i*37.5
        c = tube(r+2.2, r, 12, 0).translate((x, 60, 0))
        for k in range(i+1): c += cyl(1.3, 12.8, 0, n=24).translate((x+(k-i/2)*4, 60+r+1.6, 0))
        m += c + box(x-3, x+3, 38, 60-r-1, 0, 2)
    return m
def port_coupon():
    """One real plant pocket cut out of a tier: checks the overhang on your printer and the cup's seat."""
    w = M.extrude(CS([[(0, 0), (260*cos(radians(17)), 260*sin(radians(17))), (260, 260), (260*sin(radians(17)), 260*cos(radians(17)))]]), 118)
    foot = (tube(138, 62, 1.6, 0) ^ w)          # throw-away foot, so the thin slice cannot tip on the moving bed
    zb = (tier() ^ w).bounding_box()[2]; return (tier() ^ w) + foot.translate((0, 0, zb))
