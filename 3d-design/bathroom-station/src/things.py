"""Plain stand-ins for the ten things, for pictures and clearance checks only. Each is a list of (solid, colour|finish) standing on z=0."""
import os, numpy as np, trimesh
from shapes import *
from bath import ITEMS as I, C, yb, HB, BACK, TL, LEAF
def hull(m): return m.hull()
def ball(p, r): return Manifold.sphere(r, 24).translate(tuple(p))
def rod(ps, rs): return add([hull(ball(a, ra)+ball(b, rb)) for a, b, ra, rb in zip(ps[:-1], ps[1:], rs[:-1], rs[1:])])
def blob(prof):
    """list of (z, W, D, y offset) ellipses"""
    f = lambda z, w, d, y: mk(aff.translate(aff.scale(Point(0, 0).buffer(1, quad_segs=24), w/2, d/2), 0, y), z, z+.05)
    return add([hull(f(*a)+f(*b)) for a, b in zip(prof[:-1], prof[1:])])
def pump_head(z0, H, tip, travel, col, stem=4.2, rh=14.8):
    zh = H-18; h = Manifold.cylinder(zh-z0+6, stem).translate((0, 0, z0-3))+lathe([(zh, rh-.6), (zh+1, rh), (H-2, rh), (H, rh-1.8)])
    return [(h+hull(Manifold.cylinder(6.5, 4.4).translate((0, -12, H-10))+Manifold.cylinder(5.5, 3.0).translate((0, -tip+3, H-11.8))), col)]
def bottle(kind, liquid, dark):
    b = I[kind]; r = b['W']/2; z = b['body']; p = [(0, r-3), (1.5, r-.6), (4, r), (z-16, r), (z-10, r-2.2), (z-4, r-8), (z, r-17), (z+2, 12)]
    q = [(1.5, r-3), (4, r-1.5), (z-26, r-1.5)]; return [(lathe(p), '#FFFFFF|clear'), (lathe(q), liquid+'|clear'), (lathe([(z+1, 13.5), (z+17, 13), (z+18, 8)]), dark+'|gloss')]+pump_head(z+18, b['total'], b['tip'], 10, dark+'|gloss', 3.6, 11.5)
def mouth(): return bottle('mouth', '#2FA39A', '#26211E')
def soap(): return bottle('soap', '#E8B45A', '#26211E')
def brush(col):
    L = I['brush']['L']; h = rod([(0, 0, 5), (0, .5, 45), (0, 1.2, 95), (0, 0, 130), (0, 0, L-28)], [4.6, 6.0, 5.2, 3.4, 2.6]); hd = hull(rod([(0, 0, L-28), (0, 0, L-7)], [3.0, 5.0]).scale((1.15, .55, 1)))
    br = mk(rrect(-5, -12.5, 5, -1.5, 2), L-28, L-4); return [(h+hd, col+'|gloss'), (br, '#FFFFFF|print')]
def paste(which='full', key=None):
    """the soft tube as tube_sim.py left it, standing on its cap in the groove. Coordinates of the cradle: rest line at x=0, y=0"""
    z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tube_shapes.npz')); g = lambda k: z[f'{which}_{k}']; P, T, S = g('P')*1e3, g('T'), g('S')*1e3; P = P-[0, 22.8, 0]; out = []
    m = trimesh.Trimesh(P, T, process=False); V, F, S = P, T, S
    for _ in range(2): A = trimesh.remesh.subdivide(np.c_[V], F, vertex_attributes=dict(S=S[:, None])); V, F, S = A[0], A[1], A[2]['S'][:, 0]
    V = trimesh.smoothing.filter_taubin(trimesh.Trimesh(V, F, process=False), iterations=6).vertices; m = trimesh.Trimesh(V, F, process=False); f = S[F].mean(1)
    for lo, hi, c in ((-1, 62, '#FBFBFB|gloss'), (62, 96, '#C8262E|gloss'), (96, 999, '#FBFBFB|gloss')):
        q = m.submesh([np.where((f >= lo) & (f < hi))[0]], append=True); out.append((q, c))
    X, R, r, h = g('X')*1e3, g('R'), float(g('capR'))*1e3, float(g('capH'))*1e3; cap = lathe([(-h, r-.8), (-h+1, r), (-6, r), (-5.5, 18.6), (0, 18.9)]) if g('mode') == 1 else lathe([(0, 18.9), (5.5, 18.6), (6, r), (h-1, r), (h, r-.8)]); t = tm(cap); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = X-[0, 22.8, 0]; t.apply_transform(M); return out+[(t, '#C8262E|gloss')]
def floss():
    f = I['floss']; return [(mk(rrect(-28, -8, 28, 8, 5), 0, f['H']-13), '#EDF3F6|gloss'), (mk(rrect(-28, -8, 28, 8, 5), f['H']-12.4, f['H']), '#2C6FA8|gloss')]
COMB = 4.0                                                                    # thickness of the drawn comb
def can(d=None):
    """195 g gel can: 52.8 across, steel ring at the foot, cap a hair wider, total height 3.48 x the width"""
    r = (d or 52.8)/2; L = I['can']['L']; zc = L-32.6; return [(lathe([(4.2, r), (zc-5, r), (zc-1, r-1.2), (zc, r-3)]), '#F4F6F7|gloss'), (lathe([(0, r-1.4), (.8, r-.4), (3.6, r-.4), (4.3, r-1)]), '#B9BEC2|gloss'), (lathe([(zc-.6, r+.3), (L-4, r+.3), (L-1, r-1.2), (L, r-4)]), '#16265C|gloss'), (lathe([(4.25, r+.05), (26, r+.05)]), '#5E9E4B|gloss')]
def gillette():
    """a Mach3-sized razor standing on the end of its handle, blades to the front. Widths from the photo on the inch mat, depths estimated"""
    z = I['razor']; L = z['L']; h = blob([(0, 6, 6.5, 0), (1.5, 9.2, 10, 0), (5, z['end'], 11.6, 0), (22, 10.7, 12, 0), (50, z['grip'], 12, -.3), (76, 11.7, 11.8, -.6), (88, 10.4, 10.8, -.6), (97, z['waist'], 10, -.4), (103, 11.5, 9.8, 0), (109, 16.8, 9.6, .4), (114, z['neck'], 9, .4), (118, 18, 8, 0)])
    fork = hull(mk(rrect(-9, -3.6, 9, 3.6, 2), 116, 118)+mk(rrect(-13, -3, 13, 3, 2), 124, 127)); w = z['head']/2; hd = hull(mk(rrect(-w, -4, w, 4, 3), 0, 9)+mk(rrect(-w+1, -3, w-1, 3, 2.5), -2, 11)).rotate((-20, 0, 0)).translate((0, -2, L-10.6))
    strip = hull(mk(rrect(-w+3.5, -5, w-3.5, -3.6, .5), .5, 8.5)).rotate((-20, 0, 0)).translate((0, -2, L-10.6)); band = lambda zz: h ^ along_x([(-9, zz), (9, zz-10), (9, zz-19), (-9, zz-9)], -9, 9)
    bands = add([band(v) for v in (92, 74, 56)]).scale((1.03, 1.03, 1)); return [(h, '#B4B9BD|gloss'), (hd+fork, '#1C1D1F|gloss'), (strip, '#C9D3DA|gloss'), (bands, '#1C1D1F|print')]
def straight():
    b = I['blade']; L = b['L']; s = add([mk(rrect(-10, y-1.3, 10, y+1.3, 1.2), 0, L) for y in (-3.4, 3.4)]); s = s ^ hull(rod([(-2, 0, 9), (2, 0, L-9)], [9.5, 9.0])); t = hull(ball((0, 0, L-8), 2.2)+ball((14, 0, L+3), 1.6)); bl = mk(box(-6, -.8, 9, .8), 12, L-10)
    return [(s, '#1B1B1C|gloss'), (t+bl, '#D5DADD|gloss')]
def comb(t=None, w=30.0, L=None):
    t = t or COMB; L = L or 178.0; h = w/2; q = t/2; m = mk(box(-q, h-8, q, h), 0, L)+add([mk(box(-q+.3, -h, q-.3, h-7), z, z+1.9) for z in np.arange(4, L-3, 3.1)])+mk(box(-q, -h, q, h), 0, 3)+mk(box(-q, -h, q, h), L-3, L); return [(m, '#4A2A1A|gloss')]
def clipper(k):
    b = I['clip'][k]; W, T, L = b['W']*.7, b['T'], b['L']; a = add([hull(mk(box(-W/2, y-1, W/2, y+1), 0, 6)+mk(box(-W/2, y*2.2-1, W/2, y*2.2+1), L-6, L)) for y in (-2.2, 2.2)]); lv = hull(mk(box(-W/2, -T/2, W/2, -T/2+1.5), 4, 8)+mk(box(-W/2, -5, W/2, -3.6), L-14, L-10))
    return [(a+lv, '#C9CED2|gloss')]
def turn(m, a, d):
    """tip back a degrees and move, for solids and for plain meshes"""
    if isinstance(m, trimesh.Trimesh): q = m.copy(); q.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-a), [1, 0, 0])); q.apply_translation(d); return q
    return m.rotate((-a, 0, 0)).translate(tuple(float(k) for k in d))
def settle(L, x, z, H, y0, lean=C['lean']):
    """tip the thing back and slide it towards the backrest until it touches: that is where its weight leaves it"""
    m = add([q for q, _ in L]).rotate((-lean, 0, 0)); z = z-m.bounding_box()[2]+.03; near = H ^ mk(box(x-32, -60, x+32, 60), 0, 400); hit = lambda c: (near ^ m.translate((x, c, z))).volume() > .02; c = y0+14
    while hit(c) and c > y0-20: c -= 1
    if c <= y0-20: print('settle: no free place at x', x)
    lo, hi = c, c+1
    for _ in range(4): c = (lo+hi)/2; lo, hi = (lo, c) if hit(c) else (c, hi)
    return [(turn(q, lean, (x, lo, z)), c) for q, c in L]
def leafbox(x):
    """the spring itself, so a comb can be placed as if the spring had already given way"""
    import bath; return bath.leaf(x)
def placed(u, at, H, tube='full'):
    """name -> (list of solids in place). H = the holder"""
    p = C['ridge']+.02; mv = lambda L, d, rot=0: [(m.rotate((0, 0, rot)).translate(tuple(d)), c) for m, c in L]; spin = lambda L, r: [(m.rotate((0, 0, r)), c) for m, c in L]; b0 = yb(C['ridge'])
    if u == 'teeth':
        d = {f'brush{i}': settle(brush(c), x, p, H, b0-12) for i, (x, c) in enumerate(zip(at['brush'], ['#3E7CB1', '#D9785F', '#7FA37A']))}
        return d | dict(paste=[(turn(m, C['lean'], (at['paste'], b0-.3, p)), c) for m, c in paste(tube)], floss=settle(spin(floss(), 90), at['floss'], at['floss_z']+.1, H, yb(at['floss_z'])-31), mouth=mv(mouth(), (*at['mouth'], p)))
    bz = C['tower']; d = dict(soap=mv(soap(), (*at['soap'], p)), can=settle(can(), at['can'], p, H, b0-28), blade=settle(spin(straight(), 90), at['blade'], p, H, yb(C['ridge'], bz)-16), comb=settle(comb(), at['comb']-LEAF['slot']/2+COMB/2+.03, p, H-leafbox(at['comb']), b0-18))
    d['razor'] = settle(spin(gillette(), 180), at['razor'], p, H, b0-13)
    return d | {f'clip{i}': settle(clipper(i), at['clip'], at['clip_z'][i]+.1, H, yb(at['clip_z'][i])+at['clip_y'][i]-14) for i in (0, 1)}
