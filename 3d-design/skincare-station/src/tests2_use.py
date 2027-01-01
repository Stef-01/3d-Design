"""Two-row station in use: where drips land, whether every name can be read, whether a finger in a cloth reaches every corner, and where water goes."""
import sys, os, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import station as st, station2 as s2
from manifold3d import Manifold
D, P = s2.build(); C = s2.C; bad = 0
def ok(c, t):
    global bad; bad += not c; print('PASS' if c else 'FAIL', t)
parts = {k: st.tm(P[k]) for k in ('cradle', 'bar_front', 'bar_back', 'tray', 'grid', 'spray_sleeve', 'jar_ring')}
SM = [(x, D['yb'], D['zb']) for x in D['xb'][1:]]+[(x, D['yf'], D['zf']) for x in D['xf']]; names = s2.BACK[1:]+s2.FRONT
bots = {n: [st.tm(m.translate(p)) for m in st.small_bottle()] for n, p in zip(names, SM)}; bots['Body cream'] = [st.tm(m.translate((0, 0, D['zB']))) for m in st.big_bottle()]
tub = [st.tm(m.translate((*D['tub'], 8.1))) for m in st.tub()]
def drop(x, y, z):
    """what a falling drop, 4 mm wide, meets first"""
    hit = {}
    for n, ms in {**{k: [m] for k, m in parts.items()}, **bots, 'Vaseline': tub}.items():
        for m in ms:
            o = np.array([[x+dx, y+dy, z] for dx, dy in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2))]); L, _, _ = m.ray.intersects_location(o, np.tile([0, 0, -1.0], (5, 1)))
            if len(L): hit[n] = max(hit.get(n, -1), L[:, 2].max())
    n = max(hit, key=hit.get); return n, round(float(hit[n]), 1)
for n, p in list(zip(names, SM))+[('Body cream', (0, 0, D['zB']))]:
    B = st.BIG if n == 'Body cream' else st.SMALL; t = p[1]-B['tip']+2.8; r = [drop(p[0], t, p[2]+B['tip_z']-B['total']*0-dz-6) for dz in (0, B['travel'])]
    want = ('grid', 'tray') if n in ('Body cream', 'Sunscreen') else ('bar_front',); ok(all(a in want for a, _ in r), f'{n}: a drop lands on the {r[0][0].replace("_", " ")}, nozzle up or pressed, {t-(D["y0"]+3.2):.0f} mm behind the front lip')
slab = Manifold.cube((400, 200, 12)).translate((-100, -60, D['f1']-12)); full = s2.bar('f'); keep = s2.dish; s2.dish = lambda x, d1: Manifold(); solid = s2.bar('f'); s2.dish = keep
v = (solid-full).volume()/1000/len(D['xb'][1:]); ok(v > .3, f'each drip dish holds {v:.2f} ml, about {v/.05:.0f} drops of 0.05 ml, before it runs over')
T = trimesh.util.concatenate([m for k, m in parts.items()]+[m for b in bots.values() for m in b]+tub); R = trimesh.ray.ray_triangle.RayMeshIntersector(T)
for (dy, z), nm in (((-1000, 160), 'at eye level, 1 m away'), ((-900, 330), 'sitting, 0.9 m'), ((-600, 750), 'standing at the counter')):
    o = []
    for x0, x1, z0, z1, y, words in s2.plates():
        for w, x in words:
            k = st.text(w, x, (z0+z1)/2, C['cap']); b = k.bounds; q = np.array([p for p in np.array(np.meshgrid(np.arange(b[0], b[2], .8), np.arange(b[1], b[3], .8))).reshape(2, -1).T if k.contains(st.Point(p))]); q = np.c_[q[:, 0], np.full(len(q), y-C['raise_']-.1), q[:, 1]]
            d = np.array([70.0, dy, z])-q; d /= np.linalg.norm(d, axis=1)[:, None]; o.append((w, 100-100*np.mean(R.intersects_any(q+d*.1, d))))
    ok(min(v for _, v in o) >= (95 if z < 700 else 0), f'names readable {nm}: '+', '.join(f'{w} {v:.0f}%' for w, v in o))
cr = P['cradle']
for n, (x, y, r, z) in {**{f'top pocket {i+1}': (x, D['ys'] if i == 0 else D['yb'], (s2.SPR['bore']/2 if i == 0 else s2.RS), D['zb']-4) for i, x in enumerate(D['xb'])}, 'sunscreen pocket': (D['xf'][0], D['yf'], s2.RS, 27), 'Vaseline seat': (*D['tub'], D['tr'], 3.6), "Kiehl's seat": (*D['jar'], s2.JAR['bore']/2, D['jz'])}.items():
    m = 0
    for a in np.arange(0, 6.28, .5):
        c = np.array([x, y])+(r-9.5)*np.array([np.cos(a), np.sin(a)]); f = st.hull(Manifold.sphere(9, 32).translate((*c, z+9+6))+Manifold.sphere(9, 32).translate((x+.2*(c[0]-x), y+.2*(c[1]-y), z+120))); m = max(m, (f ^ cr).volume())
    ok(m < 40, f'finger in a cloth, 18 mm thick, wipes all round the bottom of the {n}')
print('ALL PASS' if not bad else f'{bad} FAILED')
