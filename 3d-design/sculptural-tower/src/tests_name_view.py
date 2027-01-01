"""How much of the name on the tank can be seen past full-grown plants. Leaves come from the simulation (harvest-day weights), rays go from the eye to 700 points on the letters.
tests_name_view.py plants.json OUT.json   eye heights: seated 1.2 m, standing 1.65 m; tower on a 750 mm table or on the floor"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *; import lettering as lt, shapely
from assemble import sites
def leaves(D, grow=1.):           # -> triangles in tower millimetres
    V = np.array(D['V'], float).reshape(-1, 3)*100; F = np.array(D['F']).reshape(-1, 3); K = np.array([k[0] for k in D['K']]); out = []; S = sites(4)
    for n, (a, x, y, z, lv) in enumerate(D['PL']):
        s = [q for q in S if q['level'] == lv][n % 3]; f = F[K == n]; f = f[np.isfinite(V[f]).all((1, 2))]; p = V[f.ravel()]-np.array([x, y, z])*100; p = np.c_[p[:, 0], -p[:, 2], p[:, 1]]*grow
        az0 = np.arctan2(-cos(a), sin(a)); r = radians(s['az'])-az0; R = np.array([[cos(r), -sin(r), 0], [sin(r), cos(r), 0], [0, 0, 1]]); out.append(p@R.T+[s['r']*cos(radians(s['az'])), s['r']*sin(radians(s['az'])), s['z']])
    v = np.vstack(out); return trimesh.Trimesh(v, np.arange(len(v)).reshape(-1, 3), process=False)
def points(n=700, dz=0.):
    s = lt.nameplate(); rng = np.random.default_rng(1); P = []
    while len(P) < n:
        q = rng.uniform(s.bounds[:2], s.bounds[2:]); P += [q] if s.contains(shapely.Point(q)) else []
    P = np.array(P); return np.c_[P[:, 0], np.full(len(P), -T['L']/2-lt.NAME['D']-.05), NAME_Z+dz+P[:, 1]]
VIEWS = [(f'{w}, tower on {t}, {d/1000:g} m away', h, d) for w, e in (('seated', 1200), ('standing', 1650)) for t, b in (('a table', 750), ('the floor', 0)) for d in (1000, 2000) for h in (e-b,)]
if __name__ == '__main__':
    J = json.load(open(sys.argv[1])); P = points(); res = {}
    for c in J:
        for g in (1., 1.25):
            m = leaves(J[c], g)
            for name, h, d in VIEWS:
                for side in (0, 35):
                    eye = np.array([d*sin(radians(side)), -T['L']/2-d*cos(radians(side)), h]); v = P-eye; L = np.linalg.norm(v, axis=1); u = v/L[:, None]
                    res[f'{c}|{g}|{name}|{side}'] = round(1-float(m.ray.intersects_any(np.tile(eye, (len(P), 1)), u).mean()), 3)
            w = {k: x for k, x in res.items() if k.startswith(f'{c}|{g}')}; lo = min(w, key=w.get); print(f'{c:11s} x{g}: lowest leaf {m.bounds[0, 2]:.0f} mm, worst view {w[lo]*100:.0f}% ({lo.split("|", 2)[2]}), front-on table views {[round(100*w[f"{c}|{g}|{n}|0"]) for n, _, _ in VIEWS]}', flush=True)
    json.dump(res, open(sys.argv[2], 'w'), indent=0)
