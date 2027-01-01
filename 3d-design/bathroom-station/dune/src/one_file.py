"""Both units as ONE Bambu Studio project for the A2L.  one_file.py OUT.3mf [LAYOUT.png]   reads out/*.stl (t1.py writes them)
Plate 1, all brown: fit tests, soles, mats, comb spring, magnet plugs. Plate 2: both bodies side by side, so all the names share the same few layers."""
import sys, os, glob, importlib.util, trimesh; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import dune as d; from flow import *
sp = importlib.util.spec_from_file_location('old_one', '/mnt/project-files/3d-design/bathroom-station/src/one_file.py'); a = importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
W, K = 1, 2; X = d.X_; load = lambda u, k: (lambda t: Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))))(trimesh.load(f'{HERE}/out/{u}_{k}.stl'))
P1 = f'{HERE}/plate1_parts'                                                 # plate 1 is cut from the parts of Dec 28 11:08pm, so it stays the same print
load1 = lambda u, k: (lambda t: Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))))(trimesh.load(f'{P1}/{u}_{k}.stl'))
def ring(p, t=2.0, h=5.0): return mk(p.buffer(t).difference(p), 0, h)
def layout():
    S, T = load1('shave', 'body'), load1('teeth', 'body'); w = lambda n, m, x, y, deg=0, **o: (n, [(a.put([m], x, y, deg)[0], K)], o); sS, sT = d.seats('shave'), d.seats('teeth'); lt = dict(sparse_infill_density='10%', wall_loops='2')
    peak = S ^ mk(box(X['razor']-20, -70, X['razor']+20, 70), 140, 230); comb = S ^ mk(box(X['comb']-24.5, 8, X['comb']+24.5, 36.5), 9.4, 62)
    p1 = [w('Fit test: razor peak with its magnet hole', peak, 8, 225, 0, **lt), w('Fit test: comb slot', comb, 60, 225, 0, **lt)]
    x = 118; lab = dict(soap='hand soap and mouthwash', can='gel can', blade='straight razor', paste='toothpaste cap', floss='floss')
    for k, q, px, py in (('soap', sS['soap'][0], 118, 225), ('can', sS['can'][0], 192, 225), ('paste', sT['paste'][0], 258, 225), ('blade', sS['blade'][0], 60, 262)): p1.append(w(f'Fit test ring: {lab[k]}', ring(q), px, py))
    p1.append(w('Toothpaste key: try it first', d.key(), 0, 0, 0, wall_loops='4', sparse_infill_density='40%'))
    p1 += [w('Sole, shaving unit', load1('shave', 'sole'), 5, 5), w('Sole, teeth unit', load1('teeth', 'sole'), 5, 111)]
    p1 += [w(f'Comb spring {n} of 2 (stands on its side, so it bends along the lines)', d.spring(sd).rotate((0, -90*sd, 0)), 60, 283, 0, wall_loops='2', brim_type='outer_only', brim_width='3') for n, sd in ((1, 1), (2, -1))]
    p1 += [w('Magnet plug, razor', load1('shave', 'plug_razor').rotate((90, 0, 0)), 100, 290)]+[w(f'Magnet plug, clippers {i+1}', load1('shave', f'plug_clip{i}'), 116+i*14, 302) for i in (0, 1)]
    m = {k: (load1(u, 'mat_'+k).rotate((180, 0, 0))) for u, k in (('teeth', 'mouth'), ('teeth', 'paste'), ('shave', 'soap'), ('shave', 'can'))}
    p1 += [w('Mat, mouthwash', m['mouth'], 252, 113, **lt), w('Mat, hand soap', m['soap'], 252, 178-1, **lt), w('Mat, teeth unit, brushes', load1('teeth', 'mat_drip').rotate((180, 0, 0)), 150, 292-1, **lt), w('Mat, razor', load1('shave', 'mat_drip').rotate((180, 0, 0)), 8, 276, **lt), w('Mat, gel can', m['can'], 0, 0, **lt), w('Mat, toothpaste', m['paste'], 0, 0, **lt)]
    both = lambda n, u, x, y: (n, [(a.put([load(u, 'body')], x, y)[0], W)], {}); p2 = [both('Shaving unit', 'shave', 9, 8), both('Teeth unit', 'teeth', 9, 126)]
    return [('1 Fit test first, with the brown parts', p1), ('2 Both units', p2)]
a.TOWER = (276, 150); a.BASE.update(layer_height='0.24', wall_loops='2', sparse_infill_density='10%', sparse_infill_pattern='grid', seam_position='back')
ORD = {}
def pack(items, W_=330, H_=320, gap=5):
    """drops the small parts into free room; the big soles keep their place"""
    from shapely import prepared; fixed = [it for it in items if it[0].startswith('Sole')]; rest = sorted([it for it in items if not it[0].startswith('Sole')], key=lambda it: -a.shadow([m for m, _ in it[1]]).convex_hull.area*ORD.get(it[0], 1)); occ = [a.shadow([m for m, _ in it[1]]).convex_hull.simplify(.2) for it in fixed]; out = list(fixed)
    for n, ps, o in rest:
        s0 = a.shadow([m for m, _ in ps]); s0 = s0.simplify(.15) if 'ring' in n else s0.convex_hull.simplify(.15); best = None
        for deg in (0, 90):
            s = aff.rotate(s0, deg, origin=(0, 0)); b = s.bounds; s = aff.translate(s, -b[0], -b[1]); w, h = b[2]-b[0], b[3]-b[1]; u = unary_union(occ).buffer(gap); pu = prepared.prep(u)
            for y in np.arange(5, H_-h-4, 3):
                if best and y+h*.0 > best[0]: break
                x = next((x for x in np.arange(5, W_-w-4, 3) if not pu.intersects(aff.translate(s, x, y))), None)
                if x is not None: best = min(best, (y, x, deg)) if best else (y, x, deg); break
        assert best, 'no room for '+n; y, x, deg = best; ts = []
        for m, c in ps: t = m.copy(); t.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), [0, 0, 1])); ts.append(t)
        lo = np.min([t.bounds[0] for t in ts], 0); [t.apply_translation([x-lo[0], y-lo[1], 0]) for t in ts]; occ.append(a.shadow(ts) if 'ring' in n else a.shadow(ts).convex_hull); out.append((n, list(zip(ts, [c for _, c in ps])), o))
    order = {n: i for i, (n, _, _) in enumerate(items)}; return sorted(out, key=lambda it: order[it[0]])
if __name__ == '__main__':
    L = layout(); rng = np.random.default_rng(int(os.environ.get('SEED', 1))); done = None
    for k in range(int(os.environ.get('TRIES', 14))):
        ORD.clear(); ORD.update({it[0]: (rng.uniform(.35, 1.8) if k else 1) for it in L[0][1]})
        try: done = pack(L[0][1]); break
        except AssertionError as e: print('try', k, e, flush=True)
    assert done, 'plate 1 is full'; L[0] = (L[0][0], done); a.write(sys.argv[1], L)
    for n, items in L:
        ob = [a.shadow([m for m, _ in ps]) for _, ps, _ in items]; u = unary_union(ob); print(n, 'edge margin', np.round([u.bounds[0], u.bounds[1], 330-u.bounds[2], 320-u.bounds[3]], 1), 'closest pair %.1f mm' % min(p.distance(q) for i, p in enumerate(ob) for q in ob[:i]))
    if len(sys.argv) > 2:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as mp; fig, ax = mp.subplots(1, len(L), figsize=(6.6*len(L), 7), facecolor='#F7F6F3'); col = {1: '#EDE9E1', 2: '#5B3526'}
        for a_, (n, items) in zip(ax, L):
            a_.add_patch(mp.Rectangle((0, 0), 330, 320, fc='white', ec='#999', lw=1)); a_.set_title('Plate '+n, fontsize=14, pad=10, color='#333'); a_.set_aspect('equal'); a_.axis('off'); a_.set_xlim(-6, 336); a_.set_ylim(-6, 326)
            for lab, ps, _ in items:
                p = a.shadow([m for m, _ in ps])
                for g in getattr(p, 'geoms', [p]): a_.fill(*g.exterior.xy, fc=col[ps[0][1]], ec='#444', lw=.6); [a_.fill(*h.xy, fc='white', ec='#444', lw=.6) for h in g.interiors if Polygon(h).area > 60]
        fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110)
