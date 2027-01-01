"""The smooth ledge as ONE Bambu Studio project for the A2L.  python ledge_file.py OUT.3mf [LAYOUT.png]
Plate 1: what to try first, with the mitt post, pins and feet. Plate 2: both halves on their flat backs; the names are its only colour change."""
import sys; from flow import *; import ledge as L; sys.path[:0] = ['/mnt/project-files/3d-design/shower-station/src', '/mnt/project-files/skills/3d-design/_check']
import plates as pl, one_file as of; from shapely import affinity as Af; import trimesh
LH = .24; pl.BASE.update(layer_height=str(LH), initial_layer_print_height=str(LH), wall_loops='3', sparse_infill_pattern='adaptivecubic', sparse_infill_density='8%', top_shell_layers='4', bottom_shell_layers='3', top_shell_thickness='0.9', bottom_shell_thickness='0.7', brim_type='no_brim', seam_position='back', enable_support='0')
def lay(ms, x, y, deg=0, flat=True):
    """back on the bed (or as it stands), turned, its corner put at x, y; parts in ms stay together"""
    ts = [tm(m.rotate((-90, 0, 0)) if flat else m) for m in ms]
    if deg: [t.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), (0, 0, 1))) for t in ts]
    lo = ts[0].bounds[0]; [t.apply_translation([x-lo[0], y-lo[1], -lo[2]]) for t in ts]; return ts
def layout():
    Q = L.build(fins=True); O = lambda **k: k; B = dict(brim_type='outer_only', brim_width=4); c = lambda m, *q: max((m ^ mk(box(q[0], q[2], q[1], q[3]), q[4], q[5])).decompose(), key=lambda p: p.volume())
    ring = lambda k: mk(L.seat(k, L.GAP+2.4).difference(L.seat(k, L.GAP)), 0, 6); foot = pl.FOOT; px = L.CH['x']; n = [q for q in Q['names'].decompose()]
    P1 = [('Mitt post', lay([Q['post']], 6, 8), dict(sparse_infill_density='15%', sparse_infill_pattern='cubic', layer_height='0.16')), ('Ring - shampoo and conditioner', lay([ring('big')], 95, 250, 0, False), B), ('Ring - body wash', lay([ring('med')], 210, 235, 0, False), B), ('Ring - face cleanser', lay([ring('small')], 100, 195, 0, False), B),
          ('Cleanser seat, a real slice', lay([c(Q['right'], 288, 336, -200, -22, -8, 70)], 95, 15), {}), ('Post socket, a real slice', lay([c(Q['right'], px-26, px+26, -52, -28.4, 18, 66)], 165, 15), {}), ('Pin hole, a real slice', lay([c(Q['left'], 165, 185, -72, -50, 8, 32)], 165, 85), {}), ('Glue test piece', lay([pl.GT()], 240, 15, 0, False), B),
          ('Shampoo seat front, a real slice', lay([c(Q['left'], -56, 56, -200, -57, -6, 60)], 165, 124), {})]
    P1 += [(f'Pin {i+1}', lay([L.alongx(L.PIN(0), 0, 24)], 196, 84+12*i), B) for i in range(3)]+[(f'Foot {i+1}', lay([foot], 290+17*(i % 2), 90+18*(i//2), 0, False), B) for i in range(len(L.FEET)+2)]
    a, b = Q['left'].rotate((-90, 0, 0)), Q['right'].rotate((-90, 0, 0)); T = [tm(a), tm(b), tm(Q['names'].rotate((-90, 0, 0)))]; bz = T[0].bounds[0][2]
    side = lambda s: U([m for m in Q['names'].rotate((-90, 0, 0)).decompose() if (m.bounding_box()[0] < L.JOINT) == s])
    G = [[tm(a), tm(side(True))], [tm(b), tm(side(False))]]; [t.apply_translation([0, 0, -bz]) for g in G for t in g]
    sh = [of.shadow([g[0]]).buffer(0).simplify(.15) for g in G]; best = None
    for dx in np.arange(-40, 41, 2.5):                                                    # nest the two curved outlines, 5 mm apart
        p = Af.translate(sh[0], -sh[0].bounds[0], -sh[0].bounds[1]); q0 = Af.translate(sh[1], -sh[1].bounds[0]+dx, -sh[1].bounds[1]); lo, hi = 0, 200
        for _ in range(12): mid = (lo+hi)/2; lo, hi = (lo, mid) if p.distance(Af.translate(q0, 0, mid)) >= 5 else (mid, hi)
        u = unary_union([p, Af.translate(q0, 0, hi)]).bounds; s = max((u[2]-u[0])/322, (u[3]-u[1])/312); best = min(best or (9,), (s, dx, hi, u[2]-u[0], u[3]-u[1], u[0]))
    _, dx, dy, w, h, x0 = best; ox, oy = 165-w/2-x0, 160-h/2
    [t.apply_translation([ox-sh[0].bounds[0], oy-sh[0].bounds[1], 0]) for t in G[0]]; [t.apply_translation([ox-sh[1].bounds[0]+dx, oy-sh[1].bounds[1]+dy, 0]) for t in G[1]]
    P2 = [('Left half', G[0], {}), ('Right half', G[1], {})]
    return [('1 Fit test - print first', [(n_, [(m, i+1) for i, m in enumerate(ms)], o) for n_, ms, o in P1]), ('2 The ledge', [(n_, [(m, i+1) for i, m in enumerate(ms)], o) for n_, ms, o in P2])]
def finer(path, ranges):
    """finer layers where the surface slopes gently, so the steps between layers are small.  ranges = {object number in the file: [(from, to, layer height), ...]}"""
    import zipfile; x = '<?xml version="1.0" encoding="utf-8"?>\n<objects>\n'+''.join(f'<object id="{i}">\n'+''.join(f'<range min_z="{a}" max_z="{b}">\n<option opt_key="extruder">0</option>\n<option opt_key="layer_height">{h}</option>\n</range>\n' for a, b, h in r)+'</object>\n' for i, r in ranges.items())+'</objects>\n'
    with zipfile.ZipFile(path, 'a', zipfile.ZIP_DEFLATED) as z: z.writestr('Metadata/layer_config_ranges.xml', x)
FINE = json.loads(os.environ.get('FINE', 'null')) or [(1, 22, .16), (78, 90, .12)]
if __name__ == '__main__':
    X = layout(); of.TOWER = (12, 12); of.write(sys.argv[1], X); n_ = len(X[0][1]); finer(sys.argv[1], {n_+1: FINE, n_+2: FINE})
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as mp; fig, ax = mp.subplots(1, 2, figsize=(13, 6.9), facecolor='#F7F6F3'); C_ = {1: '#EFEAE0', 2: '#5B3526'}
    for a_, (n, items) in zip(ax, X):
        ob = [of.shadow([m for m, _ in ps[:1]]) for _, ps, _ in items]; u = unary_union(ob); print(n, 'edge margin', np.round([u.bounds[0], u.bounds[1], 330-u.bounds[2], 320-u.bounds[3]], 1), 'closest pair %.1f mm' % min(p.distance(q) for i, p in enumerate(ob) for q in ob[:i]), 'triangles', sum(len(m.faces) for _, ps, _ in items for m, _ in ps))
        a_.add_patch(mp.Rectangle((0, 0), 330, 320, fc='white', ec='#999', lw=1)); a_.set_title(n, fontsize=14, pad=10); a_.set_aspect('equal'); a_.axis('off'); a_.set_xlim(-6, 336); a_.set_ylim(-6, 326)
        for p, (lab, ps, _) in zip(ob, items):
            for g in getattr(p, 'geoms', [p]): a_.fill(*g.exterior.xy, fc=C_[1], ec='#444', lw=.8); [a_.fill(*h.xy, fc='white', ec='#444', lw=.6) for h in g.interiors if Polygon(h).area > 40]
            if len(ps) > 1: nm = of.shadow([ps[1][0]]); [(a_.fill(*g.exterior.xy, fc=C_[2]), [a_.fill(*h.xy, fc=C_[1]) for h in g.interiors]) for g in getattr(nm, 'geoms', [nm])]
            if p.area > 700 or 'Pin h' in lab: w = p.centroid; a_.annotate(lab.replace(' - ', '\n').replace(', a real slice', '\n(real slice)'), (w.x, w.y-(22 if len(ps) > 1 else 0)), ha='center', va='center', fontsize=11 if len(ps) > 1 else 7.5, rotation=90 if 'post' in lab else 0, color='#333')
    if len(sys.argv) > 2: fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110)
