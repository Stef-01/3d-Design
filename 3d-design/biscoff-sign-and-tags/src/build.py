"""Builds every print file. The back text is a build argument, never stored here:
   python build.py --phone "0400 ..."      (leave --phone out to put the name on both sides of the paw tag)
Slots: 1 red, 2 white, 3 hot pink (Bambu PETG Basic)."""
import argparse, json, sys, os, numpy as np, trimesh, manifold3d as m3
from parts2d import *
import pack, plate3mf
IN, BASE, TOP = .6, 3.4, 6.2                   # flush inlay on the back, body thickness of sign and tags, top of the sign letters
RED, WHT, PNK = 1, 2, 3
FONT_S, FONT_D = 'Pacifico.ttf', 'MPLUSRounded1c-ExtraBold.ttf'
def ext(g, z0, z1):
    out = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < .02: continue
        p = shapely.geometry.polygon.orient(p.simplify(.008)); rings = [np.array(r.coords)[:-1] for r in (p.exterior, *p.interiors)]
        out.append(m3.CrossSection(rings).extrude(z1-z0).translate((0, 0, z0)))
    return m3.Manifold.batch_boolean(out, m3.OpType.Add) if out else m3.Manifold()
def solid(slabs):
    m = m3.Manifold.batch_boolean([ext(*s) for s in slabs], m3.OpType.Add); return m
def mesh(m):
    q = m.to_mesh(); t = trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=True); return t
mirror = lambda g: scale(g, -1, 1, origin=(0, 0))

def tag(outline, hole, colour, back, front):
    """The back lies on the bed with its art set flush (mirrored here, so it reads right once the tag is turned over about the hanging axis).
    front: [(slot, polygon, z0, z1)] stands proud of the body, like the pictures. -> {slot: Manifold}"""
    parts = {colour: [], WHT: []}; art = mirror(back).difference(hole.buffer(1.4))
    for z0, z1, o, h in [(0, .2, .40, .35), (.2, .4, .18, .15), (.4, IN, 0, 0), (IN, BASE-.4, 0, 0), (BASE-.4, BASE-.2, .18, .15), (BASE-.2, BASE, .40, .35)]:
        body = outline.buffer(-o, quad_segs=32).difference(hole.buffer(h, quad_segs=32))
        if z1 <= IN+1e-9: parts[WHT].append((art, z0, z1)); body = body.difference(art)
        parts[colour].append((body, z0, z1))
    for sl, g, z0, z1 in front: parts.setdefault(sl, []).extend([(g, z0, z1-.2), (g.buffer(-.12), z1-.2, z1)])   # last layer drawn in a touch: soft edge
    return {k: solid(v) for k, v in parts.items()}

def bone_art():
    white = name_art(grow=2.2, muzzle=-1.0)[0]; k = 54.5/(white.bounds[2]-white.bounds[0]); cx = (white.bounds[0]+white.bounds[2])/2; cy = (white.bounds[1]+white.bounds[3])/2
    return translate(rotate(scale(translate(white, -cx, -cy), k, k, origin=(0, 0)), -90, origin=(0, 0)), 0, -5.2), k
def paw_front(pads):
    name = rotate(text('Biscoff', FONT_S, width=NAME_W), 7, origin=(0, 0)); name = translate(name, NAME_X, NAME_Y).buffer(.12, quad_segs=24)
    edge = name.buffer(1.5, quad_segs=32).buffer(1.2, quad_segs=32).buffer(-1.2, quad_segs=32); edge = unary_union([Polygon(p.exterior) for p in getattr(edge, 'geoms', [edge])])
    return [(WHT, pads.difference(edge), BASE, BASE+.6), (PNK, edge, BASE, BASE+1.2), (WHT, name, BASE+1.2, BASE+2.0)], edge
NAME_W, NAME_X, NAME_Y = 43., 0, -10.5
def paw_back(phone):
    a = phone.split(); lines = [('Call', 5.2), (a[0], 8.2), (' '.join(a[1:]), 8.2)]; d = [text(t, FONT_D, height=h) for t, h in lines]
    if d[2].bounds[2]*2 > 42: d[2] = text(lines[2][0], FONT_D, width=42)
    return unary_union([translate(d[0], 0, 13.5), translate(d[1], 0, 3.2), translate(d[2], 0, -8.2)]).buffer(.05)

def sign(k):
    white, letters, disc, back, holes = sign2d(); S = lambda g: scale(g, k, k, origin=(0, 0)); W = S(white); g = .1; seam = S(seam2d(letters, disc))
    cr = solid([(W, BASE, TOP-.6)] + [(W.buffer(-d, quad_segs=24), TOP-.6+.2*i, TOP-.4+.2*i) for i, d in enumerate((.12, .30, .62))])
    cut = solid([s for x, y in holes for s in ((Point(x*k, y*k).buffer(2.4, quad_segs=32), -.1, BASE+.1), (Point(x*k, y*k).buffer(3.4, quad_segs=32), BASE-1, BASE-.6), (Point(x*k, y*k).buffer(4.5, quad_segs=32), BASE-.6, BASE+.1))])
    base = lambda q: [(q.buffer(-.25), 0, .2), (q, .2, BASE-.4), (q.buffer(-.15), BASE-.4, BASE-.2), (q.buffer(-.4), BASE-.2, BASE)]
    l, r = (S(q).buffer(-g) for q in pack.halves()); keys = []                # four T keys on the right half slide into the left half from behind; 0.8 mm of red covers them
    for y in pack.KEYS:
        y = (AXIS+y)*k; x = seam.intersection(LineString([(-9999, y), (9999, y)])).centroid.x
        keys.append(Polygon([(x+1, y-9.2), (x-7, y-9.2), (x-10.5, y-12.5), (x-17, y-12.5), (x-17, y+12.5), (x-10.5, y+12.5), (x-7, y+9.2), (x+1, y+9.2)]).buffer(-.8).buffer(1.6).buffer(-.8))
    key = unary_union(keys); left = solid(base(l)) - solid([(key.buffer(.15, join_style=2), -.1, 2.6)]); right = solid(base(r) + [(key.buffer(-.15), 0, .2), (key, .2, 2.4)])
    c = np.array(seam.coords); side = m3.CrossSection([np.array([(-9999, -9999), (c[0][0], -9999), *map(tuple, c), (c[-1][0], 9999), (-9999, 9999)])]).extrude(20).translate((0, 0, -5))
    return {'left': {RED: left - cut, WHT: cr ^ side}, 'right': {RED: right - cut, WHT: cr - side}}, [(x*k, y*k) for x, y in holes]
def place(parts, a=0, x=0, y=0): return {s: mesh(m.rotate((0, 0, a)).translate((x, y, 0))) for s, m in parts.items()}

def tags(phone):
    po, ph, pads = paw_tag(); bo, bh = bone_tag(); front, edge = paw_front(pads); ba, _ = bone_art(); pb = paw_back(phone)
    for n, g, b, m in (('paw front', edge, po.difference(ph.buffer(1.4)), .5), ('paw back', pb, po.difference(ph.buffer(1.4)), 2), ('bone', ba, bo.difference(bh.buffer(1.4)), 1.8)): inside(g, b, m, n)
    return {'paw': tag(po, ph, PNK, pb, front), 'bone': tag(bo, bh, RED, ba, [(WHT, ba, BASE, BASE+.8)])}
def crop(parts, b, z=99): 
    c = m3.Manifold.cube((b[2]-b[0], b[3]-b[1], z)).translate((b[0], b[1], -1)); return {s: q for s, m in parts.items() if (q := m ^ c).volume() > .5}
COL = {RED: '#D6001C', WHT: '#FFFFFF', PNK: '#F277C6'}
NAMES = {'left': 'Sign, left half', 'right': 'Sign, right half', 'sign': 'Sign, one piece', 'paw': 'Paw tag', 'bone': 'Bone tag', 'foot1': 'Stand foot 1', 'foot2': 'Stand foot 2', 'paw_slice': 'Test: ring loop and lettering', 'bone_o': 'Test: bone face', 'joint_a': 'Test: sign joint A', 'joint_b': 'Test: sign joint B'}
SOLID = ('paw', 'bone', 'paw_slice', 'bone_o')

if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('--phone', default=''); A.add_argument('--out', default='/tmp/bis'); o = A.parse_args(); os.makedirs(o.out, exist_ok=True)
    tg = tags(o.phone); foot = {RED: solid([(foot2d().buffer(-.25), 0, .2), (foot2d(), .2, BASE)]), WHT: solid([(foot2d(), BASE, 14)])}   # same colour stack as the sign, so no extra colour changes
    pos, how = pack.main(); k = pos['k']; print('sign scale', k, how, pos)
    sg, keys = sign(k); P = lambda n, m: place(m, *pos[n]); full = {n: P(n, m) for n, m in {**sg, **tg, 'foot1': foot, 'foot2': foot}.items()}
    tower = pos['tower'][1:]; plate3mf.write(f'{o.out}/1_full_plate.3mf', full, COL, NAMES, SOLID, tower, 'Biscoff sign and tags')
    for i, n in ((2, 'bone'), (3, 'paw')): plate3mf.write(f'{o.out}/{i}_{n}_tag_only.3mf', {n: place(tg[n], 0, 165, 160)}, COL, NAMES, SOLID, (225, 140), f'Biscoff {n} tag')
    white, letters, disc, back, _ = sign2d(); ky = (AXIS+pack.KEYS[1])*k; sx = seam2d(letters, disc).intersection(LineString([(-999, ky/k), (9999, ky/k)])).centroid.x*k; jb = (sx-32, ky-16, sx+16, ky+16); yb = paw_tag()[0].bounds
    ba, bk = bone_art(); wb = white.bounds; oy = -5.2-(disc.centroid.x-(wb[0]+wb[2])/2)*bk; ob = (-13.2, oy-9, 13.2, oy+9)
    pk = lambda d: {PNK if s == RED else s: m for s, m in d.items()}
    tp = {'paw_slice': place(crop(tg['paw'], (-12.4, yb[1]-1, 12.4, yb[3]+1)), 0, 110, 160), 'bone_o': place(pk(crop(tg['bone'], ob)), 0, 140, 160-(ob[1]+ob[3])/2),
          'joint_a': place(pk(crop(sg['left'], jb)), 0, 195-sx, 178-ky), 'joint_b': place(pk(crop(sg['right'], jb)), 0, 195-sx, 140-ky)}
    plate3mf.write(f'{o.out}/0_test_piece.3mf', tp, COL, NAMES, SOLID, (240, 120), 'Biscoff test piece')
    json.dump(dict(pos=pos, k=k, keys=keys, sign_mm=[(back.bounds[2]-back.bounds[0])*k, (back.bounds[3]-back.bounds[1])*k], name_mm=[(wb[2]-wb[0])*k, (wb[3]-wb[1])*k]), open(f'{o.out}/layout.json', 'w'), indent=1)
    for n, d in full.items():
        for s, q in d.items(): q.export(f'{o.out}/{n}_{s}.stl'); assert q.is_watertight and q.volume > 0, (n, s)
    for n in ('paw', 'bone'):
        for s, q in place(tg[n]).items(): q.export(f'{o.out}/hang_{n}_{s}.stl')          # upright, hanging axis at x = 0
    for n, d in full.items(): b = np.vstack([q.bounds for q in d.values()]); print(n, (b.max(0)-b.min(0)).round(1), {s: round(q.volume/1000*1.28, 1) for s, q in d.items()})
