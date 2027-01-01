"""Does a real-sized hand get under and onto every pump? Hand model 175 mm wrist to fingertip, CC0. Prints how deep it would have to go into anything solid."""
import sys, os, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import station as st, station2 as s2
from scipy.spatial.transform import Rotation as Ro
D, P = s2.build(); H = trimesh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand_makehuman_cc0.stl')); V = np.unique(H.vertices.round(1), axis=0)
SM = [(x, D['ys'] if i == 0 else D['yb'], D['zb']) for i, x in enumerate(D['xb'])]+[(x, D['yf'], D['zf']) for x in D['xf']]; N = len(SM); names = s2.BACK+s2.FRONT+['Body cream']
def body(i, press):
    if i == 0 and s2.SPRAY: return [m.translate((SM[0][0], SM[0][1], SM[0][2]+s2.SPR['lift'])) for m in s2.spray_bottle()]
    p = SM[i] if i < N else (D['xB'], D['yB'], D['zB']); return [m.translate(p) for m in (st.small_bottle(press) if i < N else st.big_bottle(press))]
from manifold3d import Manifold
ST = [st.tm(P[k]) for k in ('cradle', 'bar_front', 'bar_back')]
B = [[trimesh.util.concatenate([st.tm(m) for m in body(i, p)]) for p in (0, (st.SMALL if i < N else st.BIG)['travel'])] for i in range(N+1)]
parts = [[body(i, p) for p in (0, (st.SMALL if i < N else st.BIG)['travel'])] for i in range(N+1)]
def depth(pts, others):
    """how many hand points are inside something, and which"""
    out = {}
    for n, ms in others:
        for m in ms:
            b = m.bounding_box(); q = pts[np.all((pts > np.array(b[:3])-.1) & (pts < np.array(b[3:])+.1), 1)]
            if not len(q): continue
            t = st.tm(m); c = t.contains(q)
            if c.any(): d = trimesh.proximity.signed_distance(t, q[c]).max(); out[n] = max(out.get(n, 0), round(float(d), 1))
    return out
def pose(v, ops, at): 
    for ax, a in ops: v = v @ Ro.from_euler(ax, a, degrees=True).as_matrix().T
    return v+np.array(at)
bad = 0
for i, n in list(enumerate(names))[int(s2.SPRAY):]:
    S = st.SMALL if i < N else st.BIG; x, y, z = SM[i] if i < N else (D['xB'], D['yB'], D['zB']); tip = z+S['tip_z']-S['travel']; top = z+S['total']-S['travel']; res = {}
    oth = [('station', [P[k] for k in ('cradle', 'bar_front', 'bar_back')])]+[(names[j], parts[j][0]) for j in range(N+1) if j != i]+[('its own bottle', parts[i][1][:2])]
    for what, ops0, spots in (('palm under', [('y', 180)], [(rx, rz, dx, dy, dz) for rx in (4, -8, -20) for rz in (0, 20, -20) for dx in (-2,) for dy in (10, 18) for dz in (-14, -20)]),
                              ('finger on top', [], [(rx, rz, dx, dy, dz) for rx in (-25, -38, -50) for rz in (-16, 0, 16) for dx in (0, 4) for dy in (4, 0) for dz in (9,)])):
        best = None
        for rx, rz, dx, dy, dz in spots:
            yy = (y-S['tip']+dy) if what == 'palm under' else y+dy; zz = (tip if what == 'palm under' else top)+dz
            r = depth(pose(V, ops0+[('x', rx), ('z', rz)], (x+dx, yy, zz)), oth); w = max(r.values(), default=0)
            if best is None or w < best[0]: best = (w, r, (rx, rz, dx, dy, dz))
            if w == 0: break
        ok = best[0] <= 2; bad += not ok; print('PASS' if ok else 'FAIL', f'{n}, {what}:', 'touches nothing' if best[0] == 0 else f'presses {best[1]} mm in', 'pose', best[2], flush=True)
print('ALL PASS' if not bad else f'{bad} FAILED')
