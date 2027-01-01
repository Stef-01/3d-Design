"""Places the parts and the six bottles and writes scene files for render.py. scene.py WORKDIR"""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import station as st, trimesh
W = sys.argv[1]; os.makedirs(W, exist_ok=True)
CREAM, ACC = os.environ.get('BODY', '#F4F2EE'), os.environ.get('ACCENT', '#4F2C1D')
DECK = os.environ.get('DECK', CREAM)
L, P = st.build(); seen = {}
def put(name, m, mat, d=(0, 0, 0), rot=0, sharp=28):
    f = f'{W}/{name}.stl'
    if m is not None: st.tm(m.rotate((0, 0, rot)).translate(d)).export(f)
    return dict(stl=f, mat=mat, sharp=sharp)
def station(dy=0, dz=0, tdy=0, tag='', tub=True):  # tag o = bar slid out
    r = [put('cradle', P['cradle'], CREAM+'|print'), put('deck'+tag, P['deck'], DECK+'|print', (0, dy, dz)), put('tray'+tag, P['tray'], CREAM+'|print', (0, tdy, 0)), put('grid'+tag, P['grid'], ACC+'|print', (0, tdy, 0))]
    r += [put('cup', P['tubcup'], CREAM+'|print')]
    for n in 'ab': r += [put('strip'+n, P['strip_'+n], CREAM+'|print'), put('let'+n, P['letters_'+n], ACC+'|print')]
    if tub: a, b = st.tub(); r += [put('tub', a, '#F2E9C8|gloss', (*L['tub'], st.C['floor']+5.0)), put('tublid', b, '#1F3F8F|gloss', (*L['tub'], st.C['floor']+5.0))]
    return r
LOT = ['#F4EFE2', '#F3D9C9', '#E9EFE6', '#F6E9BE']
def bottles(press=None, lift=0):
    r = []
    for i, x in enumerate(L['big']):
        a = st.big_bottle(st.BIG['travel'] if press == ('big', i) else 0); col = ['#6B2636', '#E3B9B6'][i]
        for k, m in zip('bch', a): r.append(put(f'B{i}{k}{press}', m, col+'|gloss', (x, 0, L['z_big'])))
    for i, x in enumerate(L['small']):
        a = st.small_bottle(st.SMALL['travel'] if press == ('small', i) else 0)
        for k, m in zip('bch', a): r.append(put(f'S{i}{k}{press}', m, '#F7F7F5|gloss' if k != 'b' else '#FFFFFF|clear', (x, st.C['y_small'], L['z_small']), 0, 40))
        lot = st.lathe([(z+1.5 if z == 0 else z, rr-1.2) for z, rr in st.SMALL['prof'] if z < 75]+[([78, 60, 70, 52][i], 18.3)])
        r.append(put(f'S{i}l', lot, LOT[i]+'|lotion', (x, st.C['y_small'], L['z_small'])))
    return r
def rot(m, ax, deg): m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(deg), ax)); return m
def hands(x, ytip, yhead, zt, ztop):
    """a real-sized hand (MakeHuman, CC0, 175 mm wrist to fingertip), once palm up under the nozzle and once pressing"""
    h = trimesh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hand_makehuman_cc0.stl'))
    a = rot(rot(h.copy(), [0, 1, 0], 180), [1, 0, 0], 4); a.apply_translation([x-2, ytip+16, zt-14])
    b = rot(rot(h.copy(), [1, 0, 0], -38), [0, 0, 1], -16); b.apply_translation([x+4, yhead+4, ztop+9])
    return a, b
cx = (L['x0']+L['x1'])/2+34
def write(n, parts, cam, **k): json.dump(dict(parts=parts, cam=cam, **k), open(f'{W}/{n}.json', 'w'))
if __name__ == '__main__':
    full = station()+bottles()
    write('hero', full, {'from': [cx-330, -900, 430], 'at': [cx, -12, 82], 'fov': 28}, res=[1500, 1000])
    write('front', full, {'from': [cx, -1400, 170], 'at': [cx, 0, 88], 'fov': 20}, res=[1500, 760])
    write('bare', station(tub=False), {'from': [cx-330, -900, 560], 'at': [cx, -12, 55], 'fov': 28}, res=[1500, 1000])
    for tag, i, ex in (('reach', 1, 30), ('reachbig', 1, 0)):
        big = tag == 'reachbig'; B = st.BIG if big else st.SMALL; x = L['big' if big else 'small'][i]; y = 0 if big else st.C['y_small']; zb = L['z_big' if big else 'z_small']
        zt = zb+B['tip_z']-B['travel']; ztop = zb+B['total']-B['travel']
        hs = hands(x, y-B['tip'], y, zt, ztop); P2 = [put(f'{tag}{k}', None, '#B97F5E|skin', sharp=70) for k in 'ab']
        for k, h in zip('ab', hs): h.export(f'{W}/{tag}{k}.stl')
        write(tag, station()+bottles(('big' if big else 'small', i))+P2, {'from': [x-560, -720, 470], 'at': [x-10, -70, 105], 'fov': 27}, res=[1300, 1000])
    write('eye', full, {'from': [cx, -1000, 75], 'at': [cx, 0, 88], 'fov': 27}, res=[1600, 760])
    if os.environ.get('CMP'):                      # the other place for the labels: a deeper front edge on the lock bar
        yb = st.C['bar_front']; ap = st.mk(st.box(L['x0']+8, yb, L['x1']-8, yb+2.6), 112, L['deck1']); I = st.Manifold()
        for w, x in zip(st.LABELS, L['big']+L['small']): I += st.mk(st.text(w, x, 122.4, 7.0), 0, 1).rotate((90, 0, 0)).translate((0, yb, 0))
        o = [p for p in full if not any(k in p['stl'] for k in ('/stripa', '/leta'))]
        fill = st.mk(st.box(L['big'][0]-23, -31.0, L['small'][3]+20, -30.0), 24, 43)
        write('eyeA', o+[put('ap', ap, DECK+'|print'), put('apl', I, ACC+'|print'), put('fil', fill, CREAM+'|print')], {'from': [cx, -1000, 75], 'at': [cx, 0, 88], 'fov': 27}, res=[1600, 760])
    write('standing', full, {'from': [cx, -560, 830], 'at': [cx, -25, 90], 'fov': 34}, res=[1500, 800])
    write('back', station(dy=-95, tag='o')+bottles(), {'from': [cx-330, -900, 640], 'at': [cx, -40, 70], 'fov': 27}, res=[1500, 1000], floor='#D9D4CC')
    # taken apart for cleaning, seen from the front and above
    ap = [put('cradlex', P['cradle'], CREAM+'|print', (0, 95, 0)), put('deckx', P['deck'], DECK+'|print', (0, -110, -L['deck0'])), put('gridx', P['grid'], ACC+'|print', (0, -110, -st.C['lip']+st.C['grid_t']+.4)), put('trayx', P['tray'], CREAM+'|print', (0, -170, -st.C['floor']-.2)), put('cupx', P['tubcup'], CREAM+'|print', (38, -60, 0))]
    ap += [put('stripa1', P['strip_a'], CREAM+'|print', (0, 95, 0)), put('leta1', P['letters_a'], ACC+'|print', (0, 95, 0)), put('stripb1', P['strip_b'], CREAM+'|print', (38, -60, 0)), put('letb1', P['letters_b'], ACC+'|print', (38, -60, 0))]
    write('apart', ap, {'from': [cx, -960, 1010], 'at': [cx, -62, 22], 'fov': 31}, res=[1500, 1160])
    # cut in half through a big and a small pocket, where the drops fall
    for tag, x, B, y, zb in (('cutbig', L['big'][1], st.BIG, 0, L['z_big']), ('cutsmall', L['small'][1], st.SMALL, st.C['y_small'], L['z_small'])):
        half = st.mk(st.box(x-600, -300, x, 300), -5, 400); r = []
        for n, col in (('cradle', CREAM), ('deck', '#C9B79E'), ('tray', '#E3DDD2'), ('grid', ACC)): r.append(put(n+tag, P[n] ^ (half if n != 'grid' else st.mk(st.box(x-600, -300, x-2, 300), -5, 400)), col+'|print'))
        bt = (st.big_bottle if B is st.BIG else st.small_bottle)(0)
        for k, m, c in zip('bch', bt, ('#E3B9B6', '#E3B9B6', '#E3B9B6') if B is st.BIG else ('#DFE6E2', '#FFFFFF', '#FFFFFF')): r.append(put(tag+k, m.translate((x, y, zb)) ^ half, c+'|gloss'))
        yt = y-B['tip']+3; z1 = zb+B['tip_z']-B['travel']-4; z0 = st.C['lip']; dr = st.Manifold()
        for z in np.arange(z1, z0+4, -13.0): dr += st.hull(st.Manifold.sphere(1.7, 24)+st.Manifold.sphere(.3, 12).translate((0, 0, 4.2))).translate((x+4, yt, z))
        r.append(put('drop'+tag, dr, '#2E86C1|gloss'))
        write(tag, r, {'from': [x+900, -17, 92], 'at': [x, -17, 92], 'ortho': 215}, res=[900, 1000], floor=None, amb=1.0)
