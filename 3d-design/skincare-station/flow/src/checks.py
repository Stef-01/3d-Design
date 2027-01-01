"""Quick truth check of a concept: size, bottles against plastic and each other, a hand under every pump, tipping, grams.   checks.py lily|drift"""
import sys, importlib, trimesh, io, contextlib
from flow import *; import station2 as s2, scene as sh
C = importlib.import_module(sys.argv[1])
if hasattr(C, 'stand'): C.NIP = .2; ST_ = {n: (it[0], C.stand(n), it[2]) for n, it in C.IT.items()}         # finger pads pressed back, bottles on their sleeve floors
else: ST_ = C.IT
with contextlib.redirect_stdout(io.StringIO()): m, T, col = C.build(); C.IT = ST_
b = m.bounding_box(); print(sys.argv[1], 'size', [round(b[i+3]-b[i], 1) for i in range(3)], 'pieces', len(m.decompose())); g = 9.81
def bot(n, press=0):
    (x, y), z, k = C.IT[n]; q = s2.spray_bottle() if k == 'mist' else st.big_bottle(press) if k == 'big' else st.small_bottle(press); return add(q).translate((x, y, z+.3))
B = {n: bot(n) for n in C.IT}; q = s2.JAR; (jx, jy), jz = C.JAR; (tx, ty), tz = C.TUB
B["Kiehl's"] = Manifold.cylinder(q['h'], q['d']/2, q['d']/2, 96).translate((jx, jy, jz+.3)); B['Vaseline'] = add(st.tub()).translate((tx, ty, tz+.3)); K = list(B); cl = add([c for c, _ in col.values()]+[Manifold()])
for n in K: v = (B[n] ^ m).volume(); w = (B[n] ^ cl).volume(); o = [(k, round((B[n] ^ B[k]).volume())) for k in K if k != n and (B[n] ^ B[k]).volume() > .5]; print('PASS' if v < 1 and w < 1 and not o else 'FAIL', n, 'fits:', round(v, 1), 'mm3 in the body,', round(w, 1), 'in a collar', o)
for n in K:                                                    # straight up and out; a pump first loses its own collar
    own = add([c for k, (c, _) in col.items() if k != n or C.IT[n][2] == 'mist']+[Manifold()]); w = max((sum((B[n].translate((0, 0, z)) ^ f).volume() for f in [m, own]+[B[k] for k in K if k != n]), z) for z in (0, 4, 12, 25, 40, 60, 90, 130)); print('PASS' if w[0] < 1 else 'FAIL', n, 'lifts straight out', '' if w[0] < 1 else w)
for n, (c, _) in col.items(): w = max((sum((c.translate((0, -y, 0)) ^ f).volume() for f in [m]+[B[k] for k in K]+[a for k, (a, _) in col.items() if k != n]), y) for y in (0, 2, 5, 10, 18, 28, 38)); u = (c.translate((0, 0, 1.5)) ^ m).volume(); print('PASS' if w[0] < 1 else 'FAIL', n, 'collar slides out to the front', '' if w[0] < 1 else w)
# tipping, no wall, nothing in the base
tmf = st.tm(m); area = tmf.area; grams = getattr(C, 'GRAMS', min(.55*tmf.volume, 1.3*area+.12*tmf.volume)/1000*1.25); c = tmf.center_mass
foot = np.array((unary_union([Point(*f).buffer(5) for f in C.feet()]) if hasattr(C, 'stand') else C.base().buffer(-5)).convex_hull.exterior.coords)[:-1]
RM = st.tm(add([C.room(k) for k in C.ROOMS]).trim_by_plane((0, 0, 1), 4.4)) if hasattr(C, 'stand') else None; STEEL = RM.volume/1e6*4.4 if RM else .55; RC = RM.center_mass if RM else None
if RM: print('steel room', round(RM.volume/1000), 'ml, about', round(STEEL, 2), 'kg of small nuts and sand at 4.4 g/ml, centre', RC.round(1), 'feet', np.round(C.feet()).tolist())
ml = {'Glycolic acid': 120, 'Body cream': 360, "Kiehl's": 50, 'Vaseline': 50}; em = {'Glycolic acid': 25, 'Body cream': 90, "Kiehl's": 60, 'Vaseline': 15}
def load(f, drop=(), extra=0):
    W, R = [grams/1000, .04, extra], [c, [0, 0, 130], list(RC) if RM else [0, 0, 8]]
    for n in K:
        if n in drop: continue
        (x, y), z = C.IT[n][:2] if n in C.IT else (C.JAR if n[0] == 'K' else C.TUB); W += [em.get(n, 22)/1000, ml.get(n, 100)*f/1000]; R += [[x, y, z+70 if n in C.IT else z+20], [x, y, z+45*f]]
    W = np.array(W); return W.sum(), (W[:, None]*np.array(R)).sum(0)/W.sum()
def margin(P, F, Mm, cc):
    out = 99
    for a, d in zip(foot, np.roll(foot, -1, 0)):
        t = (d-a)/max(1e-9, np.linalg.norm(d-a)); nn = np.array([t[1], -t[0]]); nn = -nn if nn @ (foot.mean(0)-a) > 0 else nn; hold = Mm*g*(-(cc[:2]-a) @ nn); tip = 0
        for v in (-F[2]*((P[:2]-a) @ nn), (F[:2] @ nn)*P[2]): tip += max(v, 0); hold += max(-v, 0)
        if tip > 1e-6: out = min(out, hold/tip)
    return out
print('about', round(grams), 'g of plastic (estimate)')
for lab, f, ex in (('nearly empty', .05, 0), ('full', 1, 0), ('nearly empty, steel in the base', .05, STEEL)):
    Mm, cc = load(f, extra=ex); r = {}
    for n, ((x, y), z, k) in C.IT.items():
        if k == 'mist': continue
        N = 35 if k == 'big' else 25; H_ = z+(BIG if k == 'big' else SMALL)['total']; r[n] = round(min(margin(np.array([x, y+t, H_]), np.array([N*.17*np.cos(a), N*.17*np.sin(a), -N]), Mm, cc) for t in (0, -25) for a in np.arange(0, 6.28, .3)), 2)
    x, y = C.IT['Glycolic acid'][0]; tipf = [round(min(margin(np.array([x, y, 238.]), np.array([dx, dy, 0.]), Mm, cc), 99), 1) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))]; print(lab, round(Mm, 2), 'kg  press', r, ' push at the top that tips it, N: back, front, right, left', tipf)
if 'worst' in sys.argv:                                            # any mix: items out, pumps full or nearly empty, 0.5 kg in the base
    import itertools; w = (99,)
    for drop in itertools.chain.from_iterable(itertools.combinations(K, r) for r in (0, 1, 2, 6)):
        for f in (.05, 1):
            Mm, cc = load(f, drop, STEEL)
            for n, ((x, y), z, k) in C.IT.items():
                if k == 'mist' or n in drop: continue
                N = 35 if k == 'big' else 25; H_ = z+(BIG if k == 'big' else SMALL)['total']
                for t in (0, -25):
                    for a in np.arange(0, 6.28, .5): v = margin(np.array([x, y+t, H_]), np.array([N*.17*np.cos(a), N*.17*np.sin(a), -N]), Mm, cc); w = min(w, (round(float(v), 2), n, drop, f))
    print('worst mix', w); sys.exit()
from scipy.spatial.transform import Rotation as Ro
hd = trimesh.load(os.path.join(H, '../../src/hand_makehuman_cc0.stl')); V = np.unique(hd.vertices.round(1), axis=0)
sol = lambda n, p=0: [q.translate((*C.IT[n][0], C.IT[n][1])) for q in (s2.spray_bottle() if C.IT[n][2] == 'mist' else st.big_bottle(p) if C.IT[n][2] == 'big' else st.small_bottle(p))]
def depth(pts, others):
    out = {}
    for n, ms in others:
        for t in ms:
            q = pts[np.all((pts > t.bounds[0]-.1) & (pts < t.bounds[1]+.1), 1)]
            if len(q) and (c := t.contains(q)).any(): out[n] = max(out.get(n, 0), round(float(trimesh.proximity.signed_distance(t, q[c]).max()), 1))
    return out
ms_ = m.simplify(.12); print('mesh', m.num_tri(), '->', ms_.num_tri(), flush=True); ST = [st.tm(ms_)]+[st.tm(c) for c, _ in col.values()]; AL = {n: [st.tm(q) for q in sol(n)] for n in C.IT}; AL.update({"Kiehl's": [st.tm(B["Kiehl's"])], 'Vaseline': [st.tm(B['Vaseline'])]})
for n, ((x, y), z, k) in C.IT.items():
    if k == 'mist' or (len(sys.argv) > 2 and n not in sys.argv[2:]): continue
    S = BIG if k == 'big' else SMALL; tip = z+S['tip_z']-S['travel']; top = z+S['total']-S['travel']; oth = [('station', ST)]+[(a, b_) for a, b_ in AL.items() if a != n]+[('own bottle', AL[n][:2])]
    for what, o0, sp in (('palm under', [('y', 180)], [(rx, rz, dx, dy, dz) for rx in (4, -10, -22) for rz in (0, 22, -22) for dx in (-2, 10, -12) for dy in (10, 18) for dz in (-14, -22)]), ('finger on top', [], [(rx, rz, dx, dy, 9) for rx in (-25, -40) for rz in (-16, 0, 16) for dx in (0, 4) for dy in (4, 0)])):
        best = None
        for rx, rz, dx, dy, dz in sp:
            v = V
            for ax, a in o0+[('x', rx), ('z', rz)]: v = v @ Ro.from_euler(ax, a, degrees=True).as_matrix().T
            r = depth(v+np.array([x+dx, (y-S['tip']+dy) if what == 'palm under' else y+dy, (tip if what == 'palm under' else top)+dz]), oth); w = max(r.values(), default=0)
            if best is None or w < best[0]: best = (w, r, (rx, rz, dx, dy, dz))
            if w <= 1: break
        print('PASS' if best[0] <= 2 else 'FAIL', f'{n}, {what}:', best[1] or 'touches nothing', best[2], flush=True)
    # a drop from the nozzle
    pt = np.array([[x, y-S['tip']+2.8, z+S['tip_z']-8]]); L = [(ST[0].ray.intersects_location(pt, [[0, 0, -1.]])[0], 'tray')]+[(b_.ray.intersects_location(pt, [[0, 0, -1.]])[0], a) for a, bs in AL.items() for b_ in bs]; L = [(p_[:, 2].max(), a) for p_, a in L if len(p_)]; h = max(L, default=(0, 'THE COUNTER')); print('PASS' if h[1] == 'tray' else 'FAIL', f'{n}: a drop lands on {h[1]}, z {h[0]:.0f}')
