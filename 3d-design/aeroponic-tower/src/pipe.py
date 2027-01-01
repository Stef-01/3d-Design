"""SmartFarm on a shop PVC pipe. Everything hooks or drops into plain round holes: no glue, no screws.
Pocket frame: pipe axis = z, hole centre at (Ro, 0, 0), +x points out of the pipe."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cad import *
PIPES = {   # outside diameter (max), wall: Vinidex VINTECH022 (DN100, DN150) and Iplex stormwater page (DN90, DN150 SN2)
 'DN90 stormwater SN4': (90.2, 2.5), 'DN100 DWV SN6': (110.4, 3.3), 'DN100 DWV SN10': (110.4, 3.9), 'DN150 stormwater SN2': (160.5, 3.2), 'DN150 DWV SN4': (160.5, 4.0), 'DN225 DWV SN4': (250.7, 7.4)}
Q = dict(od=110.4, wall=3.9, hole=70., play=.6, drop=6., gasket=1.2, squash=.3, flange=1.7, lip=2.2, relief=7., relief_from=-2., fl_relief=3.5, fl_from=12., lip_w=16., spare=1.5, margin=5., lip_up=10., tilt=45., bore=24.8, taper=0.11, cup_len=50., out=33., up=28., shell=1.3, pin=4.4,
         pitch=210., hose=16.)
def geo(**k): q = dict(Q, **k); q['Ro'] = q['od']/2; q['Ri'] = q['Ro']-q['wall']; q['Rh'] = q['hole']/2; return q
def xprism(poly, x0, x1):   # polygon in (y, z), extruded along x
    c = CS([poly]); c = c if c.area() > 0 else CS([poly[::-1]]); return M.extrude(c, x1-x0).rotate((90, 0, 90)).translate((x0, 0, 0))
def circ(r, dz=0., n=120): a = np.linspace(0, 2*pi, n, endpoint=False); return np.c_[r*np.cos(a), r*np.sin(a)+dz].tolist()
def shell(r0, r1, z=200.): return cyl(r1, 2*z, -z, n=360)-cyl(r0, 2*z+2, -z-1, n=360)
def cone_axis(q): t = radians(q['tilt']); return np.array([-sin(t), 0, -cos(t)]), np.array([q['Ro']+q['out'], 0, q['up']])
def along(m, q):            # local frame: z=0 mouth plane, -z down the axis
    return m.rotate((0, q['tilt'], 0)).translate(tuple(cone_axis(q)[1]))
def cavity(q, g=0., top=60.):
    """Mouth is a round cup seat; it flares to nearly the full hole at the pipe, so roots get the widest gap the hole allows."""
    r = q['Rh']-q['play']-2.2; dn = q['drop']; x = q['Ri']-q['lip']-.3; y = np.array(circ(r+g, -dn/2, 160)); y[:, 1] = np.clip(y[:, 1], -q['Rh']+5.5-g, .5*q['Rh']+g)
    if g < .01:                                                # side walls at least 1.6 mm where they meet the roof: thinner ones vanish in the slicer and restart in mid air
        rl = q['Rh']-q['play']-1.3; y[:, 0] = np.sign(y[:, 0])*np.minimum(np.abs(y[:, 0]), np.sqrt(np.clip(rl**2-(y[:, 1]+dn)**2, 0, None)))
    inner = xprism(y.tolist(), x-.1, x)
    m = M.hull(along(cyl(q['bore']+g, .1, -.1, n=120), q) + inner)
    cl = q['cup_len']+1+1.5*g; cup_way = along(cyl(q['bore']+g-q['taper']*cl, cl, -cl, r2=q['bore']+g, n=120), q)
    # drain groove: the pot's bottom corner sits lower than the pocket floor, so give that dip a way out
    d_, c0 = cone_axis(q); e = c0+d_*(q['cup_len']+1)+np.array([.7071, 0, -.7071])*(q['bore']-q['taper']*(q['cup_len']+1)-.3)
    v = lambda X0, zb: xprism([(-10.8-1.5*g, e[2]+2.2), (10.8+1.5*g, e[2]+2.2), (.15+g*.15, zb-g*1.25), (-.15-g*.15, zb-g*1.25)], X0, X0+.5)     # one wide V: its sides rise at 35 degrees or more, so no ridge starts in mid air
    gr = M.hull(v(e[0]+.4+g, e[2]-5.4) + v(x, e[2]-7.9)); cup_way = cup_way+gr
    return m + along(cyl(q['bore']+g, top, -.1, n=120), q) + xprism(y.tolist(), 0, x) + cup_way if top > 1 else m + xprism(y.tolist(), 15, x) + cup_way
def pod(q=None):
    q = q or geo(); Ro, Ri, Rh, p = q['Ro'], q['Ri'], q['Rh'], q['play']; dn = q['drop']; f0 = Ro+q['gasket']-q['squash']; f1 = f0+q['flange']; zt = Rh+q['lip_up']; mg = q['margin']; W = Rh+mg
    X = xprism
    # profiles seen from outside: hole = circle Rh; the neck also fits the hole when lifted by 'drop'
    hang = X(circ(Rh-p), 10, Ro+20) ^ X(circ(Rh-p, -dn), 10, Ro+20)
    low = X(circ(Rh-p, -dn+q['spare']), 10, Ro+20)
    c = .2                                                        # lip to pipe wall
    neck = hang ^ shell(Ri-c-q['lip'], f1)
    lipb = low ^ shell(Ri-c-q['lip'], Ri-c) ^ box(0, 200, -q['lip_w'], q['lip_w'], -100, -6)
    ramp = X([(-W, -Rh-dn), (W, -Rh-dn), (W, -Rh+4), (-W, -Rh+4)], 0, 200) ^ (cyl(Ri-c+.01, 60, -Rh-dn-1, n=360) - cyl(Ri-c-1.1, dn+5, -Rh-dn-.5, r2=Ri-c+.02, n=360))
    lipb -= ramp                                                  # wedge: the last millimetres of the drop pull the flange onto the gasket
    wt = q['lip_w']; lipt = X([(-wt, zt), (wt, zt), (wt, 0), (-wt, 0)], 0, 200) ^ shell(Ri-c-q['lip']-q['relief'], Ri-c)
    zr = Rh-q['relief_from']; hr = zt-zr; rl = q['relief']                       # hook leans away from the wall, so the pocket can tip in
    lipt = lipt ^ add(cyl(Ri-c, zr+200, -200, n=360), cyl(Ri-c, hr, zr-.001, r2=Ri-c-rl, n=360)) - cyl(Ri-c-q['lip'], zr+200, -200, n=360) - cyl(Ri-c-q['lip'], hr+.01, zr-.001, r2=Ri-c-q['lip']-rl, n=360)
    FL_ = 0
    fl = X([(-W*.62, zt), (W*.62, zt), (W, zt-W*.38), (W, -W*.42), (W*.42, -W), (-W*.42, -W), (-W, -W*.42), (-W, zt-W*.38)], 0, 200)
    fr = q['fl_relief']; zf = Rh-q['fl_from']; fl = fl ^ (add(cyl(f1, zf+200, -200, n=360), cyl(f1, zt-zf+.01, zf-.001, r2=f1+fr, n=360)) - cyl(f0, zf+200, -200, n=360) - cyl(f0, zt-zf+.02, zf-.002, r2=f0+fr, n=360))
    # wider ends on the hook and the flange: these stand on the print bed
    ft = 4.; w1 = 1.6; fo = f1+fr; fl += X([(-W*.6, zt), (W*.6, zt), (W*.6, zt-ft), (-W*.6, zt-ft)], 0, 200) ^ (cyl(fo-fr*ft/(zt-zf), ft, zt-ft, r2=fo+w1, n=360) - cyl(f0+fr*(1-ft/(zt-zf)), ft+.02, zt-ft-.01, r2=f0+fr, n=360))
    hi = Ri-c-q['lip']-rl; lipt += X([(-wt, zt), (wt, zt), (wt, zt-ft), (-wt, zt-ft)], 0, 200) ^ (cyl(hi+rl*ft/hr+q['lip'], ft, zt-ft, r2=hi+q['lip'], n=360) - cyl(hi+rl*ft/hr, ft+.02, zt-ft-.01, r2=hi-w1, n=360))
    out = cavity(q, q['shell'], .01) ^ (M.cube((400, 400, 400)).translate((0, -200, -200)) - cyl(f0+.4, 400, -200, n=360)) - along(box(-90, 90, -90, 90, 0, 90), q)
    m = add(neck, lipb, lipt, fl, out) - cavity(q)
    m -= X([(-.01, -Rh-dn-9), (.01, -Rh-dn-9), (4, -Rh-dn-9), (4, -Rh+6), (0, -Rh+10), (-4, -Rh+6), (-4, -Rh-dn-9)], Ri-c-9, Ro-1.0)      # weep slot: water that creeps to the hole's low point runs back in
    # saddle on top of the neck slopes inward: prints without a flat ceiling and sends water on it back into the pipe
    tn = tan(radians(31)); xa = f0+.3; yw = q['lip_w']+2.2; arc = [(y, sqrt((Rh-p)**2-y*y)-dn) for y in np.linspace(-yw, yw, 41)]
    c_ = CS([arc+[(yw, zt+9), (-yw, zt+9)]]); T = M.extrude(c_ if c_.area() > 0 else CS([(arc+[(yw, zt+9), (-yw, zt+9)])[::-1]]), 24, 48).rotate((90, 0, 90)).translate((Ro-18, 0, 0))
    def slope(v): v = np.array(v); v[:, 2] -= np.where(v[:, 2] < zt, tn*np.clip(xa-np.hypot(v[:, 0], v[:, 1]), 0, None), 0); return v
    m -= T.warp_batch(slope) ^ shell(Ri-c, f0)
    xi = Ri-c-q['lip']; zf_ = -Rh+5.5; m -= M.extrude(CS([[(xi-9, zf_-9*.75), (xi+3, zf_+.75*3), (xi+3, zf_+9), (xi-9, zf_+9)]]), 60, 0).rotate((90, 0, 0)).translate((0, 30, 0)) ^ box(0, xi+2.4, -30, 30, -60, 60)
    zp = pin_axis(q, cyl(.1, .1)).bounding_box()[2]; m -= shell(Ri-c, f0+.6) ^ box(0, 200, 17.8, 23.4, zp-2.6, zp+1)       # no sliver between the saddle and the pin hole
    # drain slots through the hook, down to the saddle: water running down the pipe wall, or creeping over the saddle, passes straight inside
    for y0 in (-9.5, 0, 9.5): zb = sqrt((Rh-p)**2-(abs(y0)+2)**2)-dn-tn*(xa-Ri+c)-.3; m -= X([(y0-2, zb), (y0+2, zb), (y0+2, zt+1), (y0-2, zt+1)], 0, 200) ^ cyl(Ri-c+.6, 200, -100, n=360)
    for yc in (-13.75, -4.75, 4.75, 13.75):      # each prong meets the wall in a peak, so water coming down the wall is led sideways into a slot
        zc = sqrt(Rh**2-yc**2)+1.6; m -= X([(yc, zc), (yc+4, zc-4.6), (yc+4, zt+1), (yc-4, zt+1), (yc-4, zc-4.6)], 0, 200) ^ shell(Ri-c-1.1, Ri-c+.3)
    m = m.trim_by_plane((0, 0, -1), -zt)
    m -= pin_axis(q, cyl(q['pin']/2+.15, 14, -2, n=32))      # lock pin hole, opens into the gap the drop leaves above the neck
    return m
def print_pose(m): return m.rotate((180, 0, 0))
def cup_at(q, c): return along(c.translate((0, 0, -q['cup_len']+1.05)), q)
def pipe_piece(q, z0, z1, holes=((0, 0),)):
    m = tube(q['Ro'], q['Ri'], z1-z0, z0, n=360)
    return m - add(*[cyl(q['Rh'], 60, q['Ro']-40, n=120).rotate((0, 90, 0)).translate((0, 0, z)).rotate((0, 0, a)) for a, z in holes])

PIN_Y = 21.
def pin_axis(q, m):         # local z = into the pipe, z=0 at the outer face of the flange
    dn, p = q['drop'], q['play']; r = q['Rh']-p; y = PIN_Y; z = (sqrt(q['Rh']**2-y*y)+sqrt(r*r-y*y)-dn)/2; x = sqrt((q['Ro']+q['gasket']-q['squash']+q['flange'])**2-y*y)
    return m.rotate((0, -90, 0)).translate((x, y, z))
def pin(q):                 # TPU: push in with a thumb, pull out by the head
    r = q['pin']/2; L = q['gasket']-q['squash']+q['flange']+q['wall']+1.2
    return cyl(r+2, 1.6, -1.6, n=32) + cyl(r+.15, L-1.5, 0, n=32) + cyl(r+.15, 1.5, L-1.5, r2=r-.9, n=32)
def gasket_flat(q, t=None, w=4.6):   # TPU ring printed flat; it bends round the pipe without stretching, because a cylinder unrolls flat
    t = t or q['gasket']; r = q['Ro']+t/2; f = lambda L: CS([[(r*np.arcsin(np.clip(y/r, -1, 1)), z) for y, z in L]])
    top = f(circ(q['Rh']+w)) ^ CS([[(-99, -99), (99, -99), (99, q['Rh']+3), (-99, q['Rh']+3)]]); return M.extrude(top-f(circ(q['Rh']-q['play']+.35)), t)
def cup_light(L=50., rt=24.5, fl=4.5, w=1.3, rb=19., n=8):
    """Net cup, three lines thick, wide ribs. Fits these pockets and the zip tower's own 45 degree arms; bought 50 mm net cups fit too."""
    sh = lambda o: rev([(0, 0), (rb-o, 0), (rt-o, L), (0, L)], 120)
    c = sh(0) - (sh(w)-cyl(99, 1.6, 0)) + (rev([(rt-1.2, L-3.5), (rt, L-1.3), (rt+fl, L-1.3+fl), (rt+fl, L+4), (rt-w, L+4), (rt-w, L-3.5)], 120))
    cuts = []
    for i in range(n):
        for z0, z1, s in ((5, 22, 8.5), (25, 42, 9.5)): cuts.append(M.hull(box(8, 40, -s/2, s/2, z0+s*.35, z1-s*.5)+box(8, 40, -.6, .6, z0, z1)).rotate((0, 0, i*360/n+(22.5 if z0 > 20 else 0))))
    cuts += [cyl(3., 6, -1, n=24).translate((11*cos(i*pi/3), 11*sin(i*pi/3), 0)) for i in range(6)]+[cyl(3., 6, -1, n=24)]
    return c - add(*cuts)
def blank(q):               # opaque stopper for an empty pocket
    r = q['bore']; return rev([(0, 0), (r+3, 0), (r+3, 1.8), (r-.3, 1.8), (r-1., 9), (r-2.3, 9), (r-1.8, 1.8), (0, 1.8)], 120)
# ---- ends of the pipe
def foot(q):
    """Stands on the floor of the tub and carries the whole tower, so the lid carries nothing. Slits all round let the water out and keep the roots in."""
    r = q['Ro']+.35; R = r+30; w = 2.4; f = cyl(r+w, 1.8, 0, n=240) + tube(r+w, r, 40, 0)
    f += add(*[box(r-10, r+.5, -1.2, 1.2, 0, 14.4).rotate((0, 0, i*30)) for i in range(12)])                 # ledges: the pipe's end rests on these
    leg = CS([[(r+.2, 0), (R, 0), (R, 3), (r+w, 36), (r+.2, 36)]])
    for i in range(6): f += M.extrude(leg, 2.8, 0).translate((0, 0, -1.4)).rotate((90, 0, 0)).rotate((0, 0, i*60))
    f += tube(R, R-8, 2.0, 0)
    return f - add(*[(box(r-1, r+w+1, -1.7, 1.7, 1.8, 10.5) + M.hull(box(r-1, r+w+1, -1.7, 1.7, 10.4, 10.5) + box(r-1, r+w+1, -.1, .1, 12.2, 12.3))).rotate((0, 0, i*7.5)) for i in range(48) if i % 8])
def collar(q):
    """Slides down the pipe onto the tub's lid: closes the gap round the pipe, sheds drips and steadies it. Carries no weight."""
    r = q['Ro']+.4; return rev([(r, 0), (r+20, 0), (r+20, 1.6), (r+6, 2.4), (r+1.8, 7), (r+1.8, 18), (r, 18)])
ZIP = os.environ.get('ZIPDIR', os.path.dirname(os.path.abspath(__file__))+'/zip_parts')
def zl(n): return from_tm(trimesh.load(f'{ZIP}/{n}.stl'))
SEAT = 11.3                 # the pipe's end sits this far above the bottom of the shower's neck
def zip_shower(q):
    """The zip tower's own dispenser, unchanged except that the three twist lugs are trimmed so its neck slots into 100 mm pipe."""
    return zl('dispenser_module_custom') - tube(70, 50.75, SEAT+5, -5)
def drill_guide(q):
    """Sleeve that slides along the pipe. Six pilot bushes set three holes per level and the 60 degree step to the next level, 100 mm up."""
    r = q['Ro']+.45; w = 1.8; L = 100.; dia = M.extrude(CS([[(-22, 0), (0, -38), (22, 0), (0, 38)]]), 99).rotate((90, 0, 90)).translate((20, 0, L/2+8))
    m = tube(r+w, r, L+16, 0)-add(*[dia.rotate((0, 0, a)) for a in range(30, 390, 60)])
    at = [(a, 8.) for a in (0, 120, 240)]+[(a, L+8) for a in (60, 180, 300)]; X_ = lambda c, a, z: c.rotate((0, 90, 0)).rotate((0, 0, a)).translate((0, 0, z))
    lo = lambda a, z: X_(cyl(.6, .6, r+.4, n=12), a, z-18) if z > 20 else box(r+.5, r+9.5, -7.9, 7.9, 0, z).rotate((0, 0, a))          # upper bushes grow out of the sleeve at 45 degrees, lower ones stand on the bed
    m += add(*[M.hull(X_(cyl(8, 9, r+.5, n=48), a, z) + lo(a, z)) for a, z in at]) - cyl(r, 200, -20, n=360); m -= add(*[M.hull(X_(cyl(3.3, 60, r-20, n=32) + box(-4.6, -4.5, -.1, .1, r-20, r+40), a, z)) for a, z in at])
    return m.trim_by_plane((0, 0, 1), 0)
def gauge(q):
    """Slide it on the pipe's cut end: the 3.3 slot or the 3.9 slot tells which seal to use; the arc checks the outside."""
    m = box(0, 60, 0, 26, 0, 4); a = [(5, 3.15), (17, 3.55), (29, 3.75), (41, 4.15)]
    m -= add(*[box(x, x+w, 12, 30, -1, 9) for x, w in a]); return m - add(*[cyl(1.4, 9, -1, n=24).translate((x+w/2+3.2*(j-(k-1)/2)*1., 6, 0)) for k, (x, w) in enumerate(a, 1) for j in range(k)])
def neck_ring(q): return zip_shower(q) ^ (cyl(80, 17, -1) - cyl(45, 40, -5))          # bottom slice of the shower, to try in the pipe's end before printing all of it
def shower_holes():         # centres of the zip shower's drip holes, read from the file at mid floor
    t = trimesh.load(f'{ZIP}/dispenser_module_custom.stl'); L = t.section(plane_origin=(0, 0, .8), plane_normal=(0, 0, 1)).discrete
    return np.array([e[:, :2].mean(0) for e in L if np.ptp(e[:, 0]) < 7 and np.hypot(*e[:, :2].mean(0)) > 12])

def gasket_fitted(q, w=4.6):   # the same ring as it sits on the pipe, squeezed
    r = q['Rh']; return (xprism(circ(r+w), 10, 200)-xprism(circ(r-q['play']+.35), 5, 210)) ^ shell(q['Ro']-.04, q['Ro']+q['gasket']-q['squash']+.04)
