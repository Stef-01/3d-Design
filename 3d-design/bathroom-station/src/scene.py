"""Places the parts and the ten things and writes scene files for render.py. scene.py WORKDIR"""
import sys, json, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import *; import bath, things, trimesh
D = sys.argv[1]; os.makedirs(D, exist_ok=True); WHITE, DARK = os.environ.get('BODY', '#F4F2EE'), os.environ.get('ACCENT', '#4F2C1D')
bath.PRESS = things.COMB; U = {u: f() for u, f in bath.UNITS.items()}; C = bath.C; GAP = 60; X = dict(teeth=0, shave=U['teeth'][0]+GAP); LEN = X['shave']+U['shave'][0]; dark = lambda k: k in ('ink', 'grid')
def put(name, m, mat, d=(0, 0, 0), sharp=28): f = f'{D}/{name}_{d[0]:.0f}_{d[1]:.0f}_{d[2]:.0f}.stl'; (m.copy().apply_translation(d) if isinstance(m, trimesh.Trimesh) else tm(m.translate(tuple(d)))).export(f); return dict(stl=f, mat=mat, sharp=sharp)
def unit(u, full=True, off={}, x=None):
    x = X[u] if x is None else x; W, at, P = U[u]; r = [put(f'{u}_{k}', m, (DARK if dark(k) else WHITE)+'|print', np.add(off.get(k, (0, 0, 0)), (x, 0, 0))) for k, m in P.items()]
    if full:
        for n, L in things.placed(u, at, P['holder']).items(): r += [put(f'{u}_{n}_{i}', m, c, (x, 0, 0), 38) for i, (m, c) in enumerate(L)]
    return r
def hand(name, pitch, yaw, roll, tip, mirror=1):
    T = trimesh.transformations; h = trimesh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand_makehuman_cc0.stl')); h.apply_transform(np.diag([mirror, 1, 1, 1]))
    for a, ax in ((roll, [0, 1, 0]), (pitch, [1, 0, 0]), (yaw, [0, 0, 1])): h.apply_transform(T.rotation_matrix(np.radians(a), ax))
    h.apply_translation(tip); h.fix_normals(); f = f'{D}/{name}.stl'; h.export(f); return dict(stl=f, mat='#C98F6F|skin', sharp=70)
def write(n, parts, cam, **k): json.dump(dict(parts=parts, cam=cam, **k), open(f'{D}/{n}.json', 'w'))
if __name__ == '__main__':
    both = unit('teeth')+unit('shave'); c = LEN/2
    write('front', both, {'from': [c, -1700, 150], 'at': [c, 0, 96], 'fov': 18.5}, res=[1700, 850])
    write('above', both, {'from': [c, -520, 1080], 'at': [c, 6, 40], 'fov': 28.5}, res=[1700, 850])
    write('hero', both, {'from': [c-420, -1150, 560], 'at': [c, -10, 78], 'fov': 26}, res=[1700, 950])
    x, y = U['shave'][1]['soap']; x += X['shave']; b = bath.ITEMS['soap']
    write('reach', both+[hand('palm', 8, 0, 180, (x-4, y-b['tip']+34, C['ridge']+b['total']-42))], {'from': [x+330, -640, 460], 'at': [x+20, -40, 100], 'fov': 32}, res=[1400, 1050])
    off = dict(holder=(0, 0, 150), ink=(0, 0, 150), board=(0, 0, 45), tray=(0, -120, 0), grid=(0, -90, 34)); write('apart', unit('teeth', False, off)+unit('shave', False, off), {'from': [c-420, -1300, 900], 'at': [c, -40, 90], 'fov': 27}, res=[1700, 1050])
    x = U['teeth'][1]['paste']; write('tube', unit('teeth'), {'from': [x-230, -560, 330], 'at': [x+6, 0, 112], 'fov': 24}, res=[1200, 1200])
    write('empty', unit('teeth', False)+unit('shave', False), {'from': [c-300, -820, 900], 'at': [c, 0, 60], 'fov': 27}, res=[1700, 950])

    S = U['shave'][1]; near = unit('shave', x=0)
    write('c_razor', near, {'from': [S['razor']+250, -520, 330], 'at': [S['razor']-4, 4, 108], 'fov': 19}, res=[900, 1100])
    write('c_comb', near, {'from': [S['comb']-120, -430, 420], 'at': [S['comb'], 6, 98], 'fov': 19}, res=[900, 1100])
    write('c_can', near, {'from': [S['can']+60, -600, 330], 'at': [S['can'], 0, 112], 'fov': 21}, res=[900, 1100])
    bare = [p for p in unit('shave', x=0) if not any(k in p['stl'] for k in ('shave_can', 'shave_razor', 'shave_comb'))]
    write('c_seats', bare, {'from': [S['can']-30, -330, 520], 'at': [(S['comb']+S['razor'])/2, 4, 88], 'fov': 24}, res=[1500, 1000])
