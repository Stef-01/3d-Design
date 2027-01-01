"""The whole skincare station as ONE Bambu Studio project with two plates: 1 = fit test, grid and names (dark brown, white name plates), 2 = everything white.
plates3.py OUT.3mf   Positions on plate 2 come from pack3.json (made by pack3.py)."""
import sys, os, re, json, zipfile, shutil, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../../skills/3d-design/_check')]
import station as st, station2 as s2, a2l_project as a2
from shapely.geometry import box, Point
WHITE, BROWN = '#FFFFFF', '#4F2C1D'; FIL = 'Bambu PETG Basic @BBL A2L 0.4 nozzle'; BX = 330; STEP = BX*1.2           # Bambu Studio sets plates 1.2 bed widths apart
BASE = dict(enable_support='0', brim_type='no_brim', wall_loops='3', sparse_infill_pattern='grid', sparse_infill_density='15%', seam_position='aligned', outer_wall_speed=['120'], ironing_type='no ironing')
def corner(m, at, deg=0): t = st.tm(m.rotate((0, 0, deg))); b = t.bounds; t.apply_translation([at[0]-b[0][0], at[1]-b[0][1], -b[0][2]]); return t
def mid(m, at, deg=0): t = st.tm(m.rotate((0, 0, deg))); b = t.bounds; t.apply_translation([at[0]-(b[0][0]+b[1][0])/2, at[1]-(b[0][1]+b[1][1])/2, -b[0][2]]); return t
def make(path):
    D, P = s2.build(); C = s2.C; B, S = st.BIG, st.SMALL; W_, K = 1, 2                                              # filament 1 white, 2 brown
    ring = lambda p, g, h=6: st.mk(p(g+2).difference(p(g)), 0, h); cut = lambda x0, y0, x1, y1, z0, z1: st.mk(box(x0, y0, x1, y1), z0, z1)
    big = ring(lambda g: st.stadium(0, 0, B['W'], B['D'], g), C['gap_big']); sm = ring(lambda g: Point(0, 0).buffer(S['d']/2+g, quad_segs=48), C['gap_small']); tub = ring(lambda g: Point(0, 0).buffer(D['tr']+g, quad_segs=48), 0)
    wall = P['cradle'] ^ cut(D['xs']-22, 28, D['xs'], 90, D['b0']-8, 300); latch = P['bar_back'] ^ cut(D['xs']-55, -100, 300, 100, 0, 300); collar = P['bar_front'] ^ cut(-26, -100, 26, 100, 0, 300)
    sl = P['spray_sleeve'] ^ cut(-300, -300, 300, 300, D['ft']-9, D['ft']+1); jr = P['jar_ring'] ^ cut(-300, -300, 300, 300, D['jt']-7, D['jt'])
    p1 = [(n, [(mid(m, at), K)], {}) for n, m, at in (('test: body cream pocket', big, (65, 270)), ('test: small pump pocket', sm, (65, 270)), ('test: Vaseline seat', tub, (165, 270)), ('test: mist sleeve', sl, (165, 270)), ("test: Kiehl's ring", jr, (255, 270)), ('test: latch wall', wall, (45, 185)), ('test: latch', latch, (110, 185)), ('test: bar and collar', collar, (190, 185)), ('grid', P['grid'], (165, 25)))]
    for j, (c, q) in enumerate(zip('abcdefg', s2.plates())):
        a, l = (P[k+c].rotate((-90, 0, 0)) for k in ('strip_', 'letters_')); l = l-a; ta, tl = st.tm(a), st.tm(l); b = ta.bounds; v = [60+70*(j % 3)-(b[0][0]+b[1][0])/2, 115-22*(j//3)-(b[0][1]+b[1][1])/2, -b[0][2]]
        ta.apply_translation(v); tl.apply_translation(v); p1.append(('name: '+q[5][0][0], [(ta, W_), (tl, K)], {}))
    lay = json.load(open(f'{H}/pack3.json')); M = dict(cradle=P['cradle'], bar_front=P['bar_front'], bar_back=P['bar_back'], lid=P['weight_lid'].rotate((180, 0, 0)), key=P['weight_key'], tray=P['tray'], jar_ring=P['jar_ring'], sleeve=P['spray_sleeve']); nm = dict(cradle='station', bar_front='lower lock bar', bar_back='upper lock bar', lid='base lid', key='base lid end piece', tray='tray', jar_ring="Kiehl's ring", sleeve='mist sleeve'); p2 = []; assert set(lay) == set(M)
    for k, (deg, y, x) in lay.items():
        o = dict(layer_height='0.24', sparse_infill_density='20%'); o.update(dict(sparse_infill_density='10%', sparse_infill_pattern='lightning', inner_wall_speed='200') if k == 'cradle' else {})
        t = corner(M[k], (x, y), deg); assert t.bounds[0][:2].min() > 2 and t.bounds[1][0] < 328.5 and t.bounds[1][1] < 318.5, k; t.apply_translation([STEP, 0, 0]); p2.append((nm[k], [(t, W_)], o))
    S_ = a2.settings([WHITE, BROWN], FIL, {**BASE, 'wipe_tower_x': ['275', '15'], 'wipe_tower_y': ['90', '15']}); al = p1+p2; tmp = path+'.tmp'; a2.write(tmp, [i for _, i, _ in al], S_); n = len(al)
    with zipfile.ZipFile(tmp) as a, zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as b:
        for i in a.infolist():
            d = a.read(i)
            if i.filename == 'Metadata/model_settings.config':
                x = d.decode(); 
                for i_, (name, _, o) in enumerate(al, 1): x = x.replace(f'<metadata key="name" value="item {i_}"/>', f'<metadata key="name" value="{name.replace(chr(39), "&apos;")}"/>'+''.join(f'<metadata key="{k}" value="{v}"/>' for k, v in o.items()), 1)
                ins = re.findall(r'<model_instance>.*?</model_instance>', x); head = x[:x.index('<plate>')]; pl = lambda k, t, q: f'<plate><metadata key="plater_id" value="{k}"/><metadata key="plater_name" value="{t}"/><metadata key="locked" value="false"/>'+''.join(q)+'</plate>'
                d = (head+pl(1, '1 Fit test, grid, names - print first', ins[:len(p1)])+pl(2, '2 Station and all white parts', ins[len(p1):])+'</config>').encode()
            b.writestr(i.filename, d)
    os.remove(tmp); print(path, len(p1), 'items on plate 1,', len(p2), 'on plate 2')
if __name__ == '__main__': make(sys.argv[1])
