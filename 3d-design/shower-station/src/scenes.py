"""Pictures of the shower station for render.py.  python scenes.py WORKDIR"""
import sys, os, json, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); W = sys.argv[1]; os.makedirs(W, exist_ok=True)
import shower as sh, station as st
from manifold3d import Manifold
Q = sh.build(); WHITE, BROWN = '#F4F2EE', '#4F2C1D'; COL = dict(shelf=WHITE, bar=WHITE, letters=BROWN, plate=BROWN, arch=BROWN); TILE = sh.P['y1']
def put(n, m, mat, d=(0, 0, 0), sharp=28): f = f'{W}/{n}.stl'; st.tm(m.translate(d)).export(f); return dict(stl=f, mat=mat, sharp=sharp)
def parts(off={}, tag=''): return [put(k+tag, m, COL[k]+'|print', off.get(k, (0, 0, 0))) for k, m in Q.items()]
def bottles(press=None):
    r = []
    for i, (x, c) in enumerate(zip(sh.XB, ('#6B2636', '#E3B9B6'))):
        for k, m in zip('bch', st.big_bottle(st.BIG['travel'] if press == i else 0)): r.append(put(f'B{i}{k}{press}', m, c+'|gloss', (x, sh.YB, sh.S['z_big'])))
    for k, m, c in zip('bch', sh.medicube(sh.MED['travel'] if press == 2 else 0), ('#F3F3F2', '#A3161C', '#F1F1EF')): r.append(put(f'M{k}{press}', m, c+'|gloss', (sh.XM, sh.YM, sh.S['z_med'])))
    p = (sh.XS, sh.YS, sh.S['z_small'])
    for k, m in zip('bch', st.small_bottle(st.SMALL['travel'] if press == 3 else 0)): r.append(put(f'S{k}{press}', m, '#F7F7F5|gloss' if k != 'b' else '#FFFFFF|clear', p, 40))
    r.append(put('Sl', st.lathe([(z+1.5 if z == 0 else z, rr-1.2) for z, rr in st.SMALL['prof'] if z < 75]+[(70, 18.3)]), '#E9EFE6|lotion', p)); return r
def tools(mitt=True):
    y = sh.P['y0']; b, t = sh.hair_brush(); hz = sh.G['z']-68+49*np.tan(np.radians(18))+10.9; hy = y-49
    r = [put('hb', b, '#E7E1D6|gloss', (sh.G['hair'], hy, hz)), put('ht', t, '#C9A48A|floor', (sh.G['hair'], hy, hz))]
    m, d = sh.body_brush(); r += [put('bb', m.translate((sh.XM, y-24, sh.G['z']+18.8)), '#6F7F78|floor'), put('bd', d.translate((sh.XM, y-24, sh.G['z']+18.8)), '#6F7F78|floor')]
    if mitt: r.append(put('mitt', sh.mitt(), '#B9A7CF|floor', (0, 0, 0), 60))
    return r
def rot(m, ax, deg): m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), ax)); return m
def hands(x, ytip, yhead, zt, ztop):
    """a real-sized hand (MakeHuman, CC0): palm up under the nozzle, and one pressing"""
    h = trimesh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand_makehuman_cc0.stl')); r = []
    a = rot(rot(h.copy(), [0, 1, 0], 180), [1, 0, 0], 4); a.apply_translation([x-2, 0, zt-13]); a.apply_translation([0, sh.B['yf']-2-a.bounds[1][1], 0]); b = rot(rot(h.copy(), [1, 0, 0], -38), [0, 0, 1], -16); b.apply_translation([x+4, yhead+4, ztop+9])
    for k, m in zip('ab', (a, b)): m.export(f'{W}/hand{k}.stl'); r.append(dict(stl=f'{W}/hand{k}.stl', mat='#B97F5E|skin', sharp=70))
    return r
def write(n, p, cam, **k): json.dump(dict(parts=p, cam=cam, floor=None, tiles=TILE, tx=150, tz=40, **k), open(f'{W}/{n}.json', 'w'))
if __name__ == '__main__':
    full = parts()+bottles()+tools(); cx = 172
    write('hero', full, {'from': [cx-620, -1150, 330], 'at': [cx-5, 0, 28], 'fov': 24}, res=[1500, 1150])
    write('front', full, {'from': [cx, -1500, 230], 'at': [cx, 0, 24], 'fov': 21}, res=[1500, 1050])
    B = st.BIG; z = sh.S['z_big']; pr = hands(sh.XB[0], sh.YB-B['tip'], sh.YB, z+B['tip_z']-B['travel'], z+B['total']-B['travel'])
    write('press', parts()+bottles(0)+tools()+pr, {'from': [-470, -760, 520], 'at': [45, -40, 118], 'fov': 21}, res=[1500, 1100])
    write('hang', full, {'from': [640, -1000, 60], 'at': [185, 0, 22], 'fov': 27}, res=[1500, 1150])
    write('bare', parts(), {'from': [cx-420, -1050, 520], 'at': [cx, 0, 45], 'fov': 26}, res=[1500, 1000])
    d = dict(shelf=(0, -150, 0), bar=(0, -230, 150), letters=(0, -230, 150), arch=(50, -110, 0))
    write('apart', parts(d, 'x'), {'from': [cx-520, -1500, 640], 'at': [cx+0, -130, 80], 'fov': 24}, res=[1500, 1150])
    write('below', parts(), {'from': [cx-330, -760, -560], 'at': [cx-60, 0, 40], 'fov': 22}, res=[1500, 1000])
