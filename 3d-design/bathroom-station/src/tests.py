"""Fit, reach and balance tests on the drawn parts. tests.py [fit|items|hand|sums]   Prints PASS or FAIL per line."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/mnt/project-files/skills/3d-design/_tools')
from shapes import *; import bath, things, trimesh; from fit_check import slide
C, I = bath.C, bath.ITEMS; what = sys.argv[1:] or ['fit', 'items', 'hand', 'sums']; bad = 0
def say(ok, t): global bad; bad += not ok; print(('PASS ' if ok else 'FAIL ')+t, flush=True)
def go(n, A, m, d, reach=None, lim=.5):
    r, gap = slide(tm(add(A)), tm(m), d, reach, lim); w = max(r, key=lambda q: q[1]); say(w[1] <= lim, f'{n}: worst catch {w[1]:.2f} mm3 at {w[0]} mm, gap when home {gap} mm')
U = {u: f() for u, f in bath.UNITS.items() if u in os.environ.get('UNIT', 'teeth shave')}; UP = (0, 0, 1); OUT = (0, -1, 0); bath.PRESS = things.COMB; UP_ = {u: bath.UNITS[u]()[2]['holder'] for u in U}; bath.PRESS = None; HL = {u: UP_[u] for u in U}; place = lambda u, at, **k: things.placed(u, at, HL[u], **k); solid = lambda L: add([m for m, _ in L if not isinstance(m, trimesh.Trimesh)]) if any(not isinstance(m, trimesh.Trimesh) for m, _ in L) else Manifold(); hol = lambda P: add([P['holder'], P['ink']]); wind = lambda P: [P['board']]
if 'fit' in what:
    b0 = C['bead']; C['bead'] = -C['play']+.001; V = {u: f()[2]['base'] for u, f in bath.UNITS.items()}; C['bead'] = b0
    for u, (W, at, P) in U.items():
        h = hol(P); lift = add([P['tray'], P['grid']]); S = [P['base'], h]+wind(P)
        go(f'{u}: holder lifts straight up over the grid (click beads left out)', [V[u], P['grid'], P['tray']], h, UP, 60); c = (P['base'] ^ P['holder'].translate((0, 0, 1.8))).volume(); say(.5 < c < 60, f'{u}: click beads bite {c:.1f} mm3 on the way out')
        v = ((P['base']+P['board']) ^ h); say(v.volume() < .01, f'{u}: holder at rest overlaps nothing ({v.volume():.3f} mm3, {np.round(v.bounding_box(), 1).tolist() if v.volume() > .01 else ""})'); v = ((P['base']+P['board']) ^ P['holder'].translate((0, -.9, 0))).volume(); say(v > 1, f'{u}: stops keep the holder from sliding forward (bite {v:.0f} mm3 at 0.9 mm)')
        for k in ('tray', 'grid'): q = (add(S) ^ P[k]); v = q.volume(); say(v < .05, f'{u}: {k} at rest overlaps nothing ({v:.2f} mm3) {np.round(q.bounding_box(), 1).tolist() if v > .05 else ""}')
        say((P['tray'] ^ P['grid']).volume() < .05, f'{u}: tray and grid do not overlap'); up = C['lip']-C['floor']+.4
        go(f'{u}: tray and grid lift out together with the holder in place', S, lift, UP, up); go(f'{u}: then slide out to the front', S, lift.translate((0, 0, up)), OUT, 70); go(f'{u}: grid lifts off its tray', [P['tray']], P['grid'], UP, 20)
        d = P['grid'].translate((0, 0, -.3)); print('     ', u, 'grid rests on', round((P['tray'] ^ d).volume()/.3), 'mm2 of tray rim and', round((P['base'] ^ d).volume()/.3), 'mm2 of base')
    for u, (W, at, P) in U.items():
        bd = P['board']; go(f'{u}: draining board drops in from above over the weights', [P['base'].trim_by_plane((0, 0, -1), -(C['mid']-4))], bd, UP, 55); say((P['base'] ^ bd).volume() < .01, f'{u}: draining board rests without overlap'); d = bd.translate((0, 0, -.3)); r = (P['base'] ^ d).volume()/.3; say(r > 1500, f'{u}: board rests on {r:.0f} mm2 of wall tops')
        g = bd.translate((0, -1.2, 0)); say((P['base'] ^ g).volume() > 1, f'{u}: pegs stop the board sliding forward')
if 'items' in what:
    for u, (W, at, P) in U.items():
        S = [P['base'], UP_[u], P['ink'], P['grid'], P['tray']]+wind(P); pl = place(u, at)
        for n, L in pl.items():
            if n == 'paste': continue
            tilt = C['lean'] if n not in ('soap', 'mouth') else 0; m = solid(L); o = [solid(M) for k, M in pl.items() if k != n]; go(f'{u}: {n} slides out along its own lean with everything else in place', S+o, m, (0, np.sin(np.radians(tilt)), np.cos(np.radians(tilt))), 190)
        if u == 'teeth':                                                       # the real, soft tube shapes from tube_sim: how far do they press into the holder?
            z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tube_shapes.npz')); xq = at['paste']; near = tm(P['holder'] ^ mk(box(xq-32, -40, xq+32, 60), C['ridge'], C['hb']))
            for w in ('full', 'half', 'low'):
                p = trimesh.transform_points(z[f'{w}_P']*1e3-[0, 22.8, 0], trimesh.transformations.rotation_matrix(np.radians(-C['lean']), [1, 0, 0]))+[xq, bath.yb(C['ridge'])-.3, C['ridge']]; p = p[p[:, 2] < C['hb']]; ins = p[near.contains(p)]; dd = trimesh.proximity.closest_point(near, ins)[1].max() if len(ins) else 0; say(dd < 1.0, f'teeth: {w} soft tube rests in its groove, wall pressed in at most {dd:.2f} mm')
    if 'shave' in U:                                                           # the razor and the can, side by side: is there room for wet fingers?
        W, at, P = U['shave']; pl = place('shave', at); hd = np.array(solid(pl['razor'][1:]).bounding_box()); hn = np.array(solid(pl['razor'][:1]).bounding_box()); cn = np.array(solid(pl['can']).bounding_box()); bl = tm(pl['razor'][2][0]).bounds; bk = bl[:, 1].min()
        say(hd[0]-cn[3] > 12, f'razor head to shaving can: {hd[0]-cn[3]:.0f} mm of air'); say(hn[0]-cn[3] > 22, f'razor handle to shaving can: {hn[0]-cn[3]:.0f} mm, a wet finger is 18 to 20 thick'); say(bk > hn[1]+3, f'blade strip starts {bk-hn[1]:.0f} mm behind the front of the handle, facing away')
    b = I['blade']; ct = np.cos(np.radians(C['lean'])); ztop = C['ridge']+b['L']*ct; e1 = C['ridge']+(10+b['edge'])*ct; say(e1 < C['tower']-15, f'straight razor: the edge ends {C["tower"]-e1:.0f} mm below the tower top; {ztop-C["tower"]:.0f} mm of handle shows')
if 'palm' in what or 'hand' in what:
    Hd = trimesh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand_makehuman_cc0.stl')); T = trimesh.transformations; R = C['ridge']; cp = trimesh.proximity.closest_point
if 'hand' in what:
    W, at, P = U['shave']; pl = place('shave', at); bl = tm(pl['razor'][2][0]); rz = tm(pl['blade'][1][0])
    tops = {}
    for n, L in pl.items():
        if n != 'razor': bb = np.array(solid(L).bounding_box()); c = tm(solid(L)).vertices; c = c[c[:, 2] > bb[5]-6]; tops[n] = ((c[:, 0].mean(), c[:, 1].mean()), bb[5])
    for n, ((x, y), z) in tops.items():
        best = bz = 1e9
        for pitch in (35, 60):
            for mirror in (1, -1):
                h = Hd.copy(); h.apply_transform(np.diag([mirror, 1, 1, 1])); h.apply_transform(T.rotation_matrix(np.radians(-pitch), [1, 0, 0]))
                for back in (0, 20, 50): q = h.vertices+[x, y+(0 if n == 'soap' else 8), z-(0 if n == 'soap' else 18)+back]; best = min(best, cp(bl, q)[1].min()); bz = min(bz, cp(rz, q)[1].min())
        say(best > 12, f'hand reaching for the {n}: never nearer than {best:.0f} mm to the Gillette blades'+('' if n == 'blade' else f', {bz:.0f} mm to the folded straight razor'))
if 'palm' in what:                                                            # open palm up under the nozzle, coming in from the front: 600 points on the hand
    import trimesh.sample; pts = trimesh.sample.sample_surface(Hd, 600, seed=2)[0]; pts = pts[pts[:, 1] > -200]
    for u, n in (('shave', 'soap'), ('teeth', 'mouth')):
        W, at, P = U[u]; pl = place(u, at); full = [tm(m) for m in [P['base'], P['holder']]+wind(P)]+[m if isinstance(m, trimesh.Trimesh) else tm(m) for L in pl.values() for m, _ in L]; x, y = at[n]; tip = I[n]['tip']; zn = R+I[n]['total']-15; by = y-I[n]['D']/2; fr = at['front']
        for m in (1, -1):
            res = None
            for dy in (40, 25, 10, 0):
                for gap in (45, 35, 25, 15):
                    q = np.c_[-pts[:, 0]*m, pts[:, 1], -pts[:, 2]]; q = q+[x, y-tip+dy, zn-gap-q[:, 2].max()]; inside = sum(int(f.contains(q).sum()) for f in full if (f.bounds[1] > q.min(0)).all() and (f.bounds[0] < q.max(0)).all())
                    if inside == 0: res = (dy, gap); break
                if res: break
            say(res is not None and res[1] >= 25, f'{n} pump, {"right" if m > 0 else "left"} hand: open palm fits under the nozzle, fingertips {res and res[0]} mm past it and {res and res[1]} mm below it, touching nothing')
def arm(hull, c, u):
    """how far the weight sits inside the line of feet that a push along u tips it over, in mm"""
    q = np.array(shapely.orient_polygons(hull, exterior_cw=False).exterior.coords); best = 1e9
    for a, b in zip(q[:-1], q[1:]):
        e = b-a; L = np.hypot(*e)
        if L < 1e-6: continue
        n = np.array([e[1], -e[0]])/L; k = n @ np.array(u)
        if k > .05: best = min(best, float((a-np.array(c[:2])) @ n)/k)
    return best
if 'water' in what:
    """does water under every pocket have an open way to the drip tray? A flat cut 0.8 mm above the board's highest valley: the open space must join up from under each pocket to the front channel"""
    area2 = lambda q: np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1])
    for u, (W, at, P) in U.items():
        z = C['back_v']+.8; pol = (P['base']+P['board']+P['holder']).slice(z).to_polygons(); solid_ = unary_union([Polygon(q) for q in pol if area2(q) > 0]).difference(unary_union([Polygon(q) for q in pol if area2(q) < 0])); free = bath.outline(W).buffer(-C['wall']-.6).difference(solid_).buffer(-.5); parts = list(getattr(free, 'geoms', [free])); front = lambda g: g.bounds[1] < at['front']-8
        spots = dict(brushes=(at['brush'][0], 12), toothpaste=(at['paste'], 0), floss=(at['floss'], 5), mouthwash=at['mouth']) if u == 'teeth' else dict(soap=at['soap'], clippers=(at['clip'], 12), clippers2=(at['clip'], -17), comb=(at['comb'], 5), straight_razor=(at['blade'], 5), can=(at['can'], 0), razor=(at['razor'], 14))
        for n, (x, y) in spots.items():
            here = [g for g in parts if g.intersects(Point(x, y).buffer(7))]; ways = [g for g in here if front(g)]; say(len(ways) == len(here) > 0, f'{u}, under the {n}: {len(ways)} of {len(here)} valleys run open to the drip tray, {C["ridge"]-C["back_v"]:.1f} to {C["ridge"]-C["front_v"]:.1f} mm deep, falling to the front')
        for n in ('paste',) if u == 'teeth' else ():
            low = P['holder'].slice(C['ridge']+.9).to_polygons(); q = bath.lean_at(bath.paste_plan(), at['paste'], C['ridge']+1); print(f'      toothpaste seat is open right through the holder: {q.area/100:.0f} cm2, and the cap touches only the ridges, about {C["ridge_w"]/C["pitch"]*100:.0f}% of its face')
if 'lean' in what:
    """how far each thing can be rocked in its hole, first design against this one, and whether it comes back by itself. A thing falls back as long as it still leans back when it is pushed as far forward as the hole lets it"""
    dp = C['mid']-C['ridge']; ang = lambda p: np.degrees(np.arctan(p/dp)); sq = 2**.5
    old = dict(brush=lambda d: 20-d, razor=lambda d: 28-d, comb=lambda t: 9-t, floss=lambda t: 18.5-t, clip=lambda w: 22-w, blade=lambda t: 13-t)
    for n, sizes, front in (('brush', (9, 12, 16), I['brush']['d']*1.207+.9), ('razor', (10.5, 12, 13.5), I['razor']['W']*1.207+.9), ('toothpaste tube', (35, 38, 40), 45.6)):
        for d in sizes:
            k = d/2*(1+(sq if 'tube' not in n else 1/np.sin(np.radians(60)))); p = front-k; fwd = C['lean']-ang(p); o = '' if 'tube' in n else f'first design: rattles {ang(old[n](d)):.1f} degrees any way; '
            say(p >= .3 and fwd > -.3, f'{n} {d} mm: {o}now rests on two lines, can be pushed {ang(p):.1f} degrees forward and still leans {max(fwd, 0):.1f} back, so it falls home')
    for n, t, new in (('floss', 16, I['floss']['T']+1), ('blade', 10.5, I['blade']['T'])): say(new-t < old[n](t), f'{n}, {t} mm thick: side play {old[n](t):.1f} mm before, {new-t:.1f} mm now ({ang(old[n](t)):.1f} to {ang(new-t):.1f} degrees)')
    k60 = 1+1/np.sin(np.radians(60)); ed = 20*(k60-2); fr = I['can']['big']/2*k60+1.9-ed
    for d in (49, 50, 52, 52.8, 53, 55): p = fr-(d/2*k60-ed); fwd = C['lean']-ang(p); say(p >= .3 and fwd > 0 and d/2 > 20, f'can {d} mm: rests on two lines, {(I["can"]["big"]+2.6-d)/2:.1f} mm of air each side, can be pushed {ang(p):.1f} degrees forward and still leans {fwd:.1f} back, so it falls home')
    L = bath.LEAF; E = 1700; ln = L['root']-L['tip']; I2 = L['h']*L['t']**3/12; rest = I['comb']['thin']-.3
    for t in (2.5, 3, 4, 5.25, 5.5): dl = t-rest; F_ = 3*E*I2*dl/ln**3; st = 1.5*L['t']*dl/ln**2*100; say(.1 < F_ < 2.5 and st < 1.0 and L['slot']-L['t']-t > .3, f'comb {t} mm thick: spring bends {dl:.2f} mm and presses with {F_:.2f} N, so no side play; it takes about {2*.3*F_:.2f} N extra to pull out; strain {st:.2f}% (PETG yields near 4%), {L["slot"]-L["t"]-t:.2f} mm still open behind it for rinsing')
if 'range' in what:
    """real solids of the extremes, each pushed into its own seat after the seat has printed 0.15 mm tighter all round"""
    W, at, P = U['shave']; H = P['holder']; z0 = C['ridge']+.02
    def tight(h, x, w):
        c = h ^ mk(box(x-w, -60, x+w, 60), C['ridge'], C['hb']); return add([c.translate(v) for v in ((0, 0, 0), (.15, 0, 0), (-.15, 0, 0), (0, .15, 0), (0, -.15, 0), (.106, .106, 0), (-.106, .106, 0), (.106, -.106, 0), (-.106, -.106, 0))])
    def seat(n, L, x, h, y0, top=None):
        o = things.settle(L, x, z0, h, y0); m = add([q for q, _ in o]); v = (h ^ m).volume(); r, _ = slide(tm(h), tm(m), (0, np.sin(np.radians(C['lean'])), np.cos(np.radians(C['lean']))), 120, .5); w = max(q[1] for q in r); say(v < 1 and w < 1, f'{n}: sits and slides in and out of a seat printed 0.15 mm tight all round (overlap {v:.2f} mm3, worst catch {w:.2f} mm3)')
    b0 = bath.yb(C['ridge']); rz = [(m.rotate((0, 0, 180)), c) for m, c in things.gillette()]; seat('Mach3', rz, at['razor'], tight(H, at['razor'], 14), b0-13); seat('Mach3 with a 1.5 mm thicker handle', [(m.scale((1, 1.125, 1)), c) for m, c in rz], at['razor'], tight(H, at['razor'], 14), b0-13)
    for d in (49, 52.8, 55): seat(f'{d} mm can', things.can(d), at['can'], tight(H, at['can'], 34), b0-28)
    for t, w, ln in ((3, 23, 125), (3, 27, 112), (4, 31, 200), (5.25, 40, 185)):
        bath.PRESS = t+.3; h = bath.shave()[2]['holder']; bath.PRESS = None; seat(f'comb {t} x {w} x {ln}', things.comb(t, w, ln), at['comb']-bath.LEAF['slot']/2+.17+t/2, tight(h, at['comb'], 9), b0-18)
    bz = C['tower']; seat('straight razor', [(m.rotate((0, 0, 90)), c) for m, c in things.straight()], at['blade'], tight(H, at['blade'], 14), bath.yb(C['ridge'], bz)-16)
if 'sums' in what:
    g = 9.81
    F = dict(soap=(.36, .06), mouth=(.36, .06), can=(.26, .06), paste=(.17, .035), razor=(.05, .05), blade=(.045, .045), comb=(.015, .015), floss=(.03, .03), clip0=(.06, .06), clip1=(.03, .03), brush0=(.015, .015), brush1=(.015, .015)); gf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'grams.json'); grams = json.load(open(gf)) if os.path.exists(gf) else {}
    for u, (W, at, P) in U.items():
        k = 'soap' if u == 'shave' else 'mouth'; x, y = at[k]; print(f'      {k}: drips land {-(y-28)-(-at["front"]):.0f} to {-(y-50)-(-at["front"]):.0f} mm in front of the holder for pumps that reach 28 to 50 mm; under {y-at["front"]:.0f} mm they hit the holder'); say(y-I[k]['tip'] < at['front'], f'{k}: the drawn {I[k]["tip"]:.0f} mm pump drips past the holder onto the grid')
        wt = {q: grams.get(f'{u}_{q}', tm(m).volume/1000*1.27*(.95 if q in ('grid', 'tray', 'ink', 'board') else .36 if q == 'holder' else .8))/1000 for q, m in P.items()}; pl = place(u, at); com = lambda L: np.mean([(tm(m) if not isinstance(m, trimesh.Trimesh) else m).bounds.mean(0) for m, _ in L], 0); ft = Polygon(bath.feet(W)).convex_hull.buffer(5); nn, sand, cw = bath.filling(bath.CELLS[W]); print(f'      {u}: filling is {nn} M12 nuts ({nn*17} g) and {sand:.0f} g of dry sand; printed parts {sum(wt.values())*1000:.0f} g')
        for fill, fm in (('filled', (nn*17+sand)/1000), ('not filled', 0)):
            body = [(wt[q], tm(P[q]).center_mass) for q in wt]+[(fm, cw)]
            for s_ in (0, 1):
                it = [(F[q][s_], com(pl[q])) for q in pl]; M = sum(m for m, _ in body+it); c = sum(m*np.asarray(p) for m, p in body+it)/M; fw, bk, sd = arm(ft, c, (0, -1)), arm(ft, c, (0, 1)), min(arm(ft, c, (-1, 0)), arm(ft, c, (1, 0)))
                z = 190; Fp = 25; ang = np.radians(10); zp = C['ridge']+I[k]['total']; room = min(arm(ft, (x, y-dy, 0), (0, sg)) for dy, sg in ((0, 1), (12, -1))); push = min(((M*g*(bk if sg > 0 else fw)+Fp*np.cos(ang)*arm(ft, (x, y-dy), (0, sg)))/(Fp*np.sin(ang)*zp)) for dy, sg in ((0, 1), (12, -1)))
                txt = f'{u}, {fill}, things {"full" if not s_ else "nearly empty"}, {M:.2f} kg: tips back past {M*g*bk/z:.1f} N, forward {M*g*fw/z:.1f} N, sideways {M*g*sd/z:.1f} N, pushed 190 mm up; pressing the pump with 25 N, 10 degrees off straight: {push:.1f}x'
                if fm: say(push >= 1.5 and M*g*min(bk, fw, sd)/z > 1.65, txt)
                else: print('      '+txt)
    print('      for comparison, a 300 g ceramic toothbrush mug, 80 mm across and 110 tall, tips at 1.1 N at its rim')
    I_ = 60*C['wall']**3/12; Lb = C['hb']-C['ridge']; Fb = 3*1700*I_*C['bead']/Lb**3; print(f'      click: back wall gives {C["bead"]} mm, about {2*Fb*.7:.1f} N to lift each half')
    # pump press on the draining board: worst strip between two cell walls
    t = C['front_v']-C['room']; sp = C['cell']-C['cw']; s1 = 35*sp/4/(20*t*t/6); say(s1 < 12, f'draining board: 35 N on one ridge between cell walls gives {s1:.1f} MPa (PETG gives at about 45)')
    dz = C['back_v']-C['front_v']; print(f'      draining board falls {dz:.1f} mm to the front, about {np.degrees(np.arctan(dz/78)):.1f} degrees')
print('ALL PASS' if not bad else f'{bad} FAIL'); sys.exit(bool(bad))
