"""Scenes of a concept for render.py.   pics.py lily|ribbon WORKDIR"""
import sys, os, json, importlib
from flow import *; import station2 as s2
C = importlib.import_module(sys.argv[1]); W = sys.argv[2]; os.makedirs(W, exist_ok=True); CREAM, ACC = '#E9E3D8', '#4F2C1D'
def put(n, m, mat, d=(0, 0, 0), sharp=30): f = f'{W}/{n}.stl'; st.tm(m.translate(tuple(d))).export(f); return dict(stl=f, mat=mat, sharp=sharp)
m, T, col = C.build(); body = [put('body', m, CREAM+'|print'), put('tags', T, ACC+'|print')]
LOT = {'Toner': ('#E9EFE6', 72), 'Face cream': ('#F3D9C9', 60), 'Sunscreen': ('#F8F0D8', 70)}
def cols(off={}): r = []; [r.extend([put('col'+n[:3]+str(len(off)), c, CREAM+'|print', off.get(n, (0, 0, 0))), put('let'+n[:3]+str(len(off)), t, ACC+'|print', off.get(n, (0, 0, 0)))]) for n, (c, t) in col.items()]; return r
def bottles(off={}, press=None):
    r = []; g = str(len(off))+str(press)[:3]
    for n, ((x, y), z, k) in C.IT.items():
        o = np.array(off.get(n, (0, 0, 0)), float)+[x, y, z]
        if hasattr(C, 'stand'): o = o+[0, 0, C.stand(n)-z]
        if k == 'mist':
            for q, b in zip('bch', s2.spray_bottle()): r.append(put(f'M{q}{g}', b, {'b': '#FFFFFF|clear', 'c': '#F7F7F5|gloss', 'h': '#FFFFFF|clear'}[q], o, 40))
            r += [put('Mn'+g, st.lathe([(131.2, 7.5), (142, 7.0), (147, 6.5)]), '#F7F7F5|gloss', o, 40), put('Ml'+g, st.lathe([(1.5, 18.6), (102, 18.6)]), '#F1F3F0|lotion', o)]
        elif k == 'big':
            for q, b in zip('bch', st.big_bottle(BIG['travel'] if press == n else 0)): r.append(put(f'B{q}{g}', b, '#E3B9B6|gloss', o))
        else:
            for q, b in zip('bch', st.small_bottle(SMALL['travel'] if press == n else 0)): r.append(put(f'{n[:3]}{q}{g}', b, '#F7F7F5|gloss' if q != 'b' else '#FFFFFF|clear', o, 40))
            r.append(put(n[:3]+'l'+g, st.lathe([(zz+1.5 if zz == 0 else zz, rr-1.2) for zz, rr in SMALL['prof'] if zz < 60]+[(LOT[n][1], 18.3)]), LOT[n][0]+'|lotion', o))
    (jx, jy), jz = C.JAR; (tx, ty), tz = C.TUB; q = s2.JAR; a, b = st.tub()
    r += [put('jar', st.lathe([(0, q['d']/2-2), (2, q['d']/2-.5), (30, q['d']/2-.5)]), '#F4F4F1|gloss', (jx, jy, jz)), put('jarlid', st.lathe([(30.3, q['d']/2), (q['h']-1.5, q['d']/2), (q['h'], q['d']/2-1.5)]), '#C9CED2|gloss', (jx, jy, jz)), put('tub', a, '#F2E9C8|gloss', (tx, ty, tz)), put('tublid', b, '#1F3F8F|gloss', (tx, ty, tz))]
    return r
def write(n, parts, cam, **k): k.setdefault('amb', .16); json.dump(dict(parts=parts, cam=cam, **k), open(f'{W}/{n}.json', 'w'))
if __name__ == '__main__':
    full = body+cols()+bottles(); R = [1200, 1130]
    write('straight', full, {'from': [0, -2600, 118], 'at': [0, 0, 104], 'fov': 7.0}, res=R)
    write('names', full, {'from': [0, -2600, 60], 'at': [0, 0, 47], 'fov': 5.9}, res=[1500, 640])
    write('front', full, {'from': [0, -1050, 210], 'at': [0, 0, 128], 'fov': 19.5}, res=R)
    write('three', full, {'from': [-430, -760, 430], 'at': [0, 0, 112], 'fov': 22}, res=R)
    write('right', full, {'from': [560, -700, 520], 'at': [0, 0, 105], 'fov': 22}, res=R)
    if sys.argv[1] == 'drift':
        write('close', body+cols()+[q for q in bottles() if '/jar' not in q['stl'] and '/tub' not in q['stl']], {'from': [-120, -640, 190], 'at': [-30, 10, 92], 'fov': 21}, res=[1200, 1050])
    else:
        n = 'Sunscreen'; (x, y), z, k = C.IT[n]
        write('close', body+cols({n: (0, -30, 0)})+bottles(), {'from': [x-300, -520, 380], 'at': [x-6, 0, z+92], 'fov': 19}, res=[1200, 1050])
    write('bare', body+cols(), {'from': [-380, -720, 560], 'at': [0, 0, 85], 'fov': 21}, res=R)
    write('side', full, {'from': [900, 420, 330], 'at': [10, 0, 100], 'fov': 19}, res=R, rear=1)
    write('back', full, {'from': [330, 850, 380], 'at': [0, 0, 112], 'fov': 21.5}, res=R, rear=1)
