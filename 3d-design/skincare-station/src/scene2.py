"""Scenes of the two-row station for render.py. scene2.py WORKDIR"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); W = sys.argv[1]; os.makedirs(W, exist_ok=True)
import station as st, station2 as s2, trimesh
D, P = s2.build(); CREAM, ACC = '#F4F2EE', '#4F2C1D'; cx = (D['x0']+D['x1'])/2
def put(name, m, mat, d=(0, 0, 0), sharp=28):
    f = f'{W}/{name}.stl'
    if m is not None: st.tm(m.translate(d)).export(f)
    return dict(stl=f, mat=mat, sharp=sharp)
NB = len(s2.BACK); OWN = {k+n: ('bar_back' if i < NB else 'bar_front' if i < NB+1+len(s2.FRONT) else 'cradle') for i, n in enumerate('abcdefgh') for k in ('strip_', 'letters_')}
def station(tag='', off={}, tubs=True):
    r = []
    for n in P: r.append(put(n+tag, P[n], (ACC if n in ('grid',) or n[:3] == 'let' else CREAM)+'|print', off.get(OWN.get(n, n), (0, 0, 0))))
    if tubs: q = s2.JAR; r += [put('jar', st.lathe([(0, q['d']/2-2), (2, q['d']/2-.5), (30, q['d']/2-.5)]), '#F4F4F1|gloss', (*D['jar'], D['jz']+2.5)), put('jarlid', st.lathe([(30.3, q['d']/2), (q['h']-1.5, q['d']/2), (q['h'], q['d']/2-1.5)]), '#C9CED2|gloss', (*D['jar'], D['jz']+2.5))]
    if tubs: a, b = st.tub(); r += [put('tub', a, '#F2E9C8|gloss', (*D['tub'], 8.1)), put('tublid', b, '#1F3F8F|gloss', (*D['tub'], 8.1))]
    return r
LOT = ['#F6E9BE', '#E9EFE6', '#F3D9C9', '#EFE3EE', '#F8F0D8']
SM = [(x, D['ys'] if i == 0 else D['yb'], D['zb']) for i, x in enumerate(D['xb'])]+[(x, D['yf'], D['zf']) for x in D['xf']]
def bottles(press=None):
    r = []
    for k, m in zip('bch', st.big_bottle(st.BIG['travel'] if press == 'big' else 0)): r.append(put(f'B{k}{press}', m, '#E3B9B6|gloss', (D['xB'], D['yB'], D['zB'])))
    for i, p in enumerate(SM):
        if i == 0 and s2.SPRAY:
            p = (p[0], p[1], p[2]+s2.SPR['lift'])
            for k, m in zip('bch', s2.spray_bottle()): r.append(put(f'S{i}{k}{press}', m, {'b': '#FFFFFF|clear', 'c': '#F7F7F5|gloss', 'h': '#FFFFFF|clear'}[k], p, 40))
            r.append(put('S0n', st.lathe([(131.2, 7.5), (142, 7.0), (147, 6.5)]), '#F7F7F5|gloss', p, 40))
        else:
            for k, m in zip('bch', st.small_bottle(st.SMALL['travel'] if press == i else 0)): r.append(put(f'S{i}{k}{press}', m, '#F7F7F5|gloss' if k != 'b' else '#FFFFFF|clear', p, 40))
        r.append(put('S0l', st.lathe([(1.5, 18.6), (102, 18.6)]), '#F1F3F0|lotion', p) if i == 0 else put(f'S{i}l', st.lathe([(z+1.5 if z == 0 else z, rr-1.2) for z, rr in st.SMALL['prof'] if z < 75]+[([60, 72, 66, 74, 55][i], 18.3)]), LOT[i]+'|lotion', p))
    return r
def write(n, parts, cam, **k): json.dump(dict(parts=parts, cam=cam, **k), open(f'{W}/{n}.json', 'w'))
def hands(x, ytip, yhead, zt, ztop):
    import scene as sh; return sh.hands(x, ytip, yhead, zt, ztop)
if __name__ == '__main__':
    full = station()+bottles()
    write('hero2', full, {'from': [cx-290, -760, 420], 'at': [cx, 0, 108], 'fov': 26}, res=[1300, 1200])
    write('eye2', full, {'from': [cx, -1000, 165], 'at': [cx, 0, 117], 'fov': 19}, res=[1200, 1150])
    write('rear2', full, {'from': [cx+300, 800, 430], 'at': [cx, 10, 108], 'fov': 26}, res=[1300, 1200], rear=1)
    write('back2', station(tubs=False), {'from': [cx-290, -700, 620], 'at': [cx, 0, 90], 'fov': 26}, res=[1300, 1150])
    write('apart2', station('x', dict(bar_front=(292, 20, -D['f0']), bar_back=(292, 60, -D['b0']), tray=(318, -95, -3), grid=(318, -40, -16.2)), False), {'from': [cx+130, -1000, 900], 'at': [cx+130, 0, 60], 'fov': 29}, res=[1500, 1000])
    lifted = [dict(p) for p in bottles()]                    # the spray lifted out, everything else still locked in
    for p in lifted:
        k = os.path.basename(p['stl'])
        if k.startswith('S0'): m = trimesh.load(p['stl']); m.apply_translation([0, -18, 78]); p['stl'] = f'{W}/up_{k}'; m.export(p['stl'])
    write('lift2', station()+lifted, {'from': [cx-290, -760, 470], 'at': [cx, 0, 140], 'fov': 28}, res=[1200, 1250])
    i = 1; x, y, z = SM[i]; zt = z+st.SMALL['tip_z']-st.SMALL['travel']; ztop = z+st.SMALL['total']-st.SMALL['travel']; hs = hands(x, y-st.SMALL['tip'], y, zt, ztop)
    for k, h in zip('ab', hs): h.export(f'{W}/hand{k}.stl')
    write('reach2', station()+bottles(i)+[dict(stl=f'{W}/hand{k}.stl', mat='#B97F5E|skin', sharp=70) for k in 'ab'], {'from': [cx-560, -640, 470], 'at': [cx-15, -40, 135], 'fov': 27}, res=[1300, 1050])
