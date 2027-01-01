"""pictures: writes the scenes from out/*.stl.  see.py"""
import json, os, glob, trimesh; import dune as d; from flow import *; from render_lib import things_in
D = 'sc'; os.makedirs(D, exist_ok=True); parts = []; x0 = 0; info = {}; GAP = 80
for u in ('teeth', 'shave'):
    ms = {os.path.basename(f)[len(u)+1:-4]: trimesh.load(f, process=False) for f in glob.glob(f'out/{u}_*.stl')}; b = ms['body'].bounds; dx = x0-b[0, 0]; info[u] = dx; x0 += b[1, 0]-b[0, 0]+GAP
    for k, m in ms.items():
        if 'plug' in k: continue
        m.apply_translation((dx, 0, d.SOLE)); f = f'{D}/{u}_{k}.stl'; m.export(f); parts.append(dict(stl=f, mat=('#F4F2EE' if k in ('body',) else '#4F2C1D')+'|print', sharp=50 if k == 'body' else 30, unit=u, own=1))
    S = [Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))) for m in (trimesh.load(f'out/{u}_body.stl'),)]
    for n, L in things_in(u, S[0]).items():
        for i, (m, c) in enumerate(L): t = m.copy() if isinstance(m, trimesh.Trimesh) else tm(m); t.apply_translation((dx, 0, d.SOLE)); f = f'{D}/{u}_t_{n}_{i}.stl'; t.export(f); parts.append(dict(stl=f, mat=c, sharp=38, unit=u))
c = (x0-GAP)/2; sx = info['shave']; tx = info['teeth']
def write(n, p, cam, **k): json.dump(dict(parts=p, cam=cam, **k), open(f'{D}/{n}.json', 'w'))
write('front', parts, {'from': [c, -1800, 100], 'at': [c, 0, 100], 'ortho': 690}, res=[1700, 640]); write('three', parts, {'from': [c-430, -1500, 520], 'at': [c+2, -6, 92], 'fov': 25}, res=[1700, 950])
write('empty', [p for p in parts if p.get('own')], {'from': [c-400, -1300, 760], 'at': [c, -6, 70], 'fov': 26}, res=[1700, 950]); write('back', [p for p in parts if p.get('own')], {'from': [c+400, 1300, 560], 'at': [c, 0, 70], 'fov': 26}, res=[1700, 950], floor='')
write('teeth', [p for p in parts if p['unit'] == 'teeth'], {'from': [tx-60, -700, 330], 'at': [tx+121, 0, 85], 'fov': 26}, res=[1300, 1100])
ku = [p for p in parts if p['unit'] == 'teeth' and '_t_paste' not in p['stl'] and not p['stl'].endswith('teeth_key.stl')]          # the same unit with a half-used tube, wound up on its key
P0 = np.array([d.X_['paste'], 23.0-.3+4.2*d.TL-22.5, d.ZM]); tilt = lambda m: m.rotate((-8, 0, 0)).translate((float(P0[0]), float(P0[1]), float(P0[2]))); e_ = lambda z, a, b_: mk(aff.scale(Point(0, 0).buffer(1, quad_segs=32), a, b_), z, z+.2); prof = [(24, 17.5, 17.5), (31, 19, 19), (60, 19, 19), (80, 15, 22), (95, 8, 26), (104, 3, 29), (110, 1.2, 29.8)]
body_ = add([(e_(*p)+e_(*q)).hull() for p, q in zip(prof[:-1], prof[1:])]); kk = d.key().translate((-(d.KEY['head']+d.KEY['end']+d.KEY['slit']/2), 0, -5.5)).rotate((0, 0, 90)).translate((0, 0, 114)); roll = (mk(rrect(-7.6, -7.4, 7.6, 7.4, 5), -30, 30).rotate((90, 0, 0)).translate((0, 0, 114)))
for n, m, c_ in (('cap', lathe([(0, 15.7), (1, 16.5), (23, 16.5), (24, 15)]), '#C8262E|gloss'), ('body', (body_+roll)-kk, '#FBFBFB|gloss'), ('band', (body_ ^ mk(box(-30, -40, 30, 40), 52, 76)).scale((1.012, 1.012, 1)), '#C8262E|gloss'), ('key', kk, '#4F2C1D|print')): t_ = tm(tilt(m)); t_.apply_translation((tx, 0, d.SOLE)); f = f'{D}/used_{n}.stl'; t_.export(f); ku.append(dict(stl=f, mat=c_, sharp=35, unit='teeth'))
write('key', ku, {'from': [tx+330, -560, 330], 'at': [tx+135, 0, 85], 'fov': 24}, res=[1200, 1100])
write('razor', [p for p in parts if p['unit'] == 'shave'], {'from': [sx+120, -600, 300], 'at': [sx+246, 0, 118], 'fov': 24}, res=[1200, 1150])
