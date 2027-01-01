"""Checks on the drawn parts.  tests.py [names fit razor spring range overhang]   PASS or FAIL per line"""
import sys, glob, os, json, trimesh; import dune as d; from flow import *; import render_lib as rl; sys.path.insert(0, '/mnt/project-files/skills/3d-design/_tools'); from fit_check import slide
what = sys.argv[1:] or ['fit', 'razor', 'spring', 'range', 'overhang']; bad = 0; X = d.X_
def say(ok, t): global bad; bad += not ok; print(('PASS ' if ok else 'FAIL ')+t, flush=True)
P = {u: {os.path.basename(f)[len(u)+1:-4]: trimesh.load(f) for f in glob.glob(f'out/{u}_*.stl')} for u in ('teeth', 'shave')}
man = lambda t: Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))); B = {u: man(P[u]['body']) for u in P}; sol = lambda L: add([m for m, _ in L if not isinstance(m, trimesh.Trimesh)]) if any(not isinstance(m, trimesh.Trimesh) for m, _ in L) else Manifold()
MT = {u: add([man(m) for k, m in P[u].items() if k.startswith('mat_')]) for u in P}; Ti = {u: rl.things_in(u, B[u]+MT[u]) for u in P}
if 'names' in what:
    for u in P:
        cs_ = P[u]['names'].split(only_watertight=False); cc = np.array([c.bounds.mean(0) for c in cs_]); N = d.names(u); rows = {}; bx = {}
        for w, x, z in N:
            t = text(w, x, z, d.CAP).bounds; m = [c.bounds for c, q in zip(cs_, cc) if t[0]-1 < q[0] < t[2]+1 and abs(q[2]-z) < 6]; lo, hi = np.min([q[0] for q in m], 0), np.max([q[1] for q in m], 0); bx[w] = (lo, hi); key = [k for k, v in X.items() if v == x][0]; off = (lo[0]+hi[0])/2-X[key]; rows.setdefault(z, []).append((lo[0], hi[0], w))
            say(abs(off) <= .5, f'{u}: "{w}" is centred on its item, {off:+.2f} mm off, {hi[1]-lo[1]:.1f} mm from its nearest to its farthest letter face')
        for z, r in rows.items():
            r.sort(); g = [round(float(b[0]-a[1]), 1) for a, b in zip(r[:-1], r[1:])]; sec = P[u]['body'].bounds; say(min(g+[99]) > 6 and r[0][0]-sec[0, 0] > 6 and sec[1, 0]-r[-1][1] > 6, f'{u}: row at z {z}: gaps between names {g} mm, to the ends {r[0][0]-sec[0,0]:.1f} and {sec[1,0]-r[-1][1]:.1f} mm; letters {d.CAP} mm high, all at one height')
if 'fit' in what:
    for u in P:
        for k in ('sole',)+(('spring', 'plug_razor', 'plug_clip0', 'plug_clip1') if u == 'shave' else ('key',)): v = (B[u] ^ man(P[u][k])).volume(); say(v < (3.0 if k == 'spring' else .5), f'{u}: {k} overlaps the body by {v:.2f} mm3')
        for n, L in Ti[u].items():
            m = sol(L)
            if m.is_empty(): continue
            H = B[u]+MT[u]; o = (H ^ m).volume(); say(o < 1, f'{u}: {n} sits in its seat, overlap {o:.2f} mm3')
            for k, K in Ti[u].items():
                if k > n and (sol(K) ^ m).volume() > 1: say(False, f'{u}: {n} touches {k}')
            if n == 'razor': continue
            lean = 0 if n in ('soap', 'mouth') or n.startswith('clip') else 8; dr = (0, np.sin(np.radians(lean)), np.cos(np.radians(lean))); r_, g = slide(tm(H+add([sol(K) for k, K in Ti[u].items() if k != n])), tm(m), dr, 190, .5); w = max(q[1] for q in r_); say(w < 1.5, f'{u}: {n} lifts straight out past everything else, worst catch {w:.2f} mm3')
        for k, m in P[u].items():
            if k.startswith('mat_'): r_, g = slide(tm(B[u]), m, (0, .1392, .9903) if k in ('mat_paste', 'mat_can') else (0, 0, 1), 170, .3); w = max(q[1] for q in r_); say(w < .5, f'{u}: {k} lifts straight out for rinsing, worst catch {w:.2f} mm3')
        if u == 'teeth':
            c, s_ = np.cos(d.KLEAN), np.sin(d.KLEAN); r_, g = slide(tm(B[u]+MT[u]+add([sol(K) for K in Ti[u].values()])), P[u]['key'], (0, -s_, c), 120, .3); w = max(q[1] for q in r_); say(w < .5, f'teeth: key pulls straight out past brushes, floss and tube, worst catch {w:.2f} mm3')
            b = tm(B[u]); near = tm(B[u] ^ mk(box(X['paste']-32, -40, X['paste']+32, 60), d.ZF, 110)); 
            for q, _ in Ti[u]['paste']: p = q.vertices[q.vertices[:, 2] < 105]; ins = p[near.contains(p)] if len(p) else p; dd = trimesh.proximity.closest_point(near, ins)[1].max() if len(ins) else 0; say(dd < 1.2, f'teeth: soft tube part presses into its wall at most {dd:.2f} mm')
            wall = {}
            for sx in (-24.5, 24.5): c = B[u] ^ mk(box(X['paste']+sx-.4, -15, X['paste']+sx+.4, 0), 0, 200); wall[sx] = c.bounding_box()[5]-d.ZM
            c = B[u] ^ mk(box(X['paste']-3, -34, X['paste']+3, -20), 0, 200); say(min(wall.values()) > 52, f'teeth: walls beside the toothpaste cap stand {min(wall.values()):.0f} and {max(wall.values()):.0f} mm above its floor, front {c.bounding_box()[5]-d.ZM:.0f}; the knock test needs 52')
if 'razor' in what:
    H = B['shave']; g0 = [(m.rotate((0, 0, 180)), c) for m, c in things.gillette()]
    for lab, sc in (('Mach3', (1, 1, 1)), ('0.4 mm wider handle', (1.035, 1.035, 1))):
        m = add([q for q, _ in g0]).scale(sc).translate((X['razor'], 19.2, rl.RZ)); z = 0
        while (H ^ m.translate((0, 0, z))).volume() > .3 and z < 6: z += .1
        m = m.translate((0, 0, z)); need = None
        for up in np.arange(0, 14, .5):
            if max((H ^ m.translate((0, -y_, up))).volume() for y_ in range(1, 60, 1)) < .5: need = up; break
        say(need is not None and need >= 3, f'{lab}: hangs at +{z:.1f} mm; must be lifted {need} mm before it comes forward, then slides out freely')
        for v, n in (((0, -1, 0), 'forward'), ((0, 1, 0), 'back'), ((1, 0, 0), 'right'), ((-1, 0, 0), 'left')):
            t = next((k for k in np.arange(.1, 8, .1) if (H ^ m.translate(tuple(k*np.array(v)))).volume() > .3), 9); print(f'      play {n}: {t:.1f} mm')
        # swing: handle end pushed forward, does the head stay in? turn about the rest
        for a in (5, 10, 15, 20, 30):
            q = m.translate((0, -19.2, -d.REST)).rotate((a, 0, 0)).translate((0, 19.2, d.REST)); 
            if (H ^ q).volume() > 1: print(f'      handle end can swing under {a} degrees back to front before it touches'); break
if 'spring' in what:
    t = .84; Lf = 46*.72; w = 39.1; I_ = w*t**3/12; E = 1700
    for c in (2.5, 3, 4, 5.25, 5.5):
        dl = max(0, c-2.2); F = 3*E*I_*dl/Lf**3; st = 1.5*t*dl/Lf**2*100; say(F > .05 and st < 1 and 7.0-t-c > .3, f'comb {c} mm thick: leaf bends {dl:.1f} mm, holds with {F:.2f} N, about {.6*F:.2f} N extra to pull out, strain {st:.2f}% (PETG yields near 4%), {7-t-c:.1f} mm left behind it')
if 'range' in what:
    H = B['shave']; tight = lambda x, w, y0=-60, z1=230: (lambda c: add([c.translate(v) for v in ((0, 0, 0), (.15, 0, 0), (-.15, 0, 0), (0, .15, 0), (0, -.15, 0), (.1, .1, 0), (-.1, .1, 0), (.1, -.1, 0), (-.1, -.1, 0))]))(H ^ mk(box(x-w, y0, x+w, 60), 5, z1))
    def seat(n, L, x, h, y0, z0): o = things.settle(L, x, z0, h, y0); m = add([q for q, _ in o]); v = (h ^ m).volume(); r_, _ = slide(tm(h), tm(m), (0, np.sin(np.radians(8)), np.cos(np.radians(8))), 120, .5); w = max(q[1] for q in r_); say(v < 1 and w < 1.5, f'{n}: goes in and out of a seat printed 0.15 mm tight (overlap {v:.2f}, worst catch {w:.2f} mm3)')
    for q in (49, 52.8, 55): seat(f'{q} mm can', things.can(q), X['can'], tight(X['can'], 34, z1=120), -14, d.ZM)
    h = tight(X['comb'], 26)
    for t, w, ln in ((3, 23, 125), (4, 31, 200), (5.25, 40, 185)): seat(f'comb {t} x {w} x {ln}', [(m.rotate((0, 0, 90)), c) for m, c in things.comb(t, w, ln)], X['comb'], h, 10, d.ZF+1.8)
    seat('straight razor', things.straight(), X['blade'], tight(X['blade'], 20), 8, d.ZF+.2)
    h = tight(X['razor'], 16, z1=230); m = add([q.rotate((0, 0, 180)) for q, _ in things.gillette()]).translate((X['razor'], 19.2, rl.RZ+.8)); best = min((h ^ m.translate((0, -y, 7))).volume() for y in (0,)); v = max((h ^ m.translate((0, -y, 8))).volume() for y in range(0, 60, 2)); say(v < 1, f'Mach3 through a slot printed 0.15 mm tight: worst catch {v:.2f} mm3')
if 'overhang' in what:
    for u in P:
        t_ = P[u]['body']; a = t_.area_faces; nz = t_.face_normals[:, 2]; c = t_.triangles_center; roofs = np.isclose(nz, -1, atol=1e-3); hid = roofs & (c[:, 2] > 1)
        for lim in (50, 60, 75): q = (nz < -np.sin(np.radians(lim))) & (c[:, 2] > .6) & ~roofs; print(f'      {u}: faces hanging more than {lim} degrees past upright {a[q].sum()/100:.1f} cm2', np.round(np.percentile(c[q], [5, 50, 95], axis=0)).tolist() if q.any() else '')
        print(f'      {u}: flat roofs of the sand rooms {a[hid].sum()/100:.0f} cm2'); say(len(t_.split(only_watertight=False)) == 1 and t_.is_watertight, f'{u}: body is one closed piece')
print('ALL PASS' if not bad else f'{bad} FAIL')
