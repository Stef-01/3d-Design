"""Lays the two-row station on A2L plates and writes Bambu Studio projects. plates2.py OUTDIR"""
import sys, os, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../../skills/3d-design/_check')]
import station as st, station2 as s2, a2l_project as a2
from shapely.geometry import box, Point
WHITE, BROWN = '#FFFFFF', '#4F2C1D'; FIL = 'Bambu PETG Basic @BBL A2L 0.4 nozzle'; BX, BY = 330, 320
BASE = dict(enable_support='0', brim_type='no_brim', wall_loops='3', sparse_infill_pattern='grid', seam_position='back', outer_wall_speed=['120'], ironing_type='no ironing')
def T(m, at=(BX/2, BY/2), deg=0):
    t = st.tm(m.rotate((0, 0, deg))); b = t.bounds; t.apply_translation([at[0]-(b[0][0]+b[1][0])/2, at[1]-(b[0][1]+b[1][1])/2, -b[0][2]]); return t
def make(out):
    D, P = s2.build(); C = s2.C; B, S = st.BIG, st.SMALL; os.makedirs(out, exist_ok=True)
    def save(name, items, cols, **e): a2.write(f'{out}/{name}.3mf', items, a2.settings(cols, FIL, {**BASE, **e})); print(name, [np.round(m.extents, 1).tolist() for o in items for m, _ in o])
    ring = lambda p, g: st.mk(p(g+2).difference(p(g)), 0, 8)
    big = ring(lambda g: st.stadium(0, 0, B['W'], B['D'], g), C['gap_big']); sm = ring(lambda g: Point(0, 0).buffer(S['d']/2+g, quad_segs=48), C['gap_small']); tub = ring(lambda g: Point(0, 0).buffer(s2.D['tr']+g, quad_segs=48), 0)
    cut = lambda x0, y0, x1, y1, z0, z1: st.mk(box(x0, y0, x1, y1), z0, z1)
    wall = P['cradle'] ^ cut(D['xs']-22, 28, D['xs'], 90, D['b0']-8, 300); latch = P['bar_back'] ^ cut(D['xs']-55, -100, 300, 100, 0, 300); collar = P['bar_front'] ^ cut(-26, -100, 26, 100, 0, 300)
    save('0_fit_test_print_first', [[(T(big, (165, 235)), 1)], [(T(sm, (165, 235)), 1)], [(T(tub, (70, 235)), 1)], [(T(P['jar_ring'], (265, 235)), 1)], [(T(P['spray_sleeve'], (70, 150)), 1)], [(T(wall, (120, 130)), 1)], [(T(latch, (180, 130)), 1)], [(T(collar, (250, 130)), 1)]], [WHITE], sparse_infill_density='15%')
    save('1_station', [[(T(P['cradle']), 1)]], [WHITE], sparse_infill_density='10%', sparse_infill_pattern='lightning', layer_height='0.24', inner_wall_speed=['200'], seam_position='aligned')
    save('2_bars_tray', [[(T(P['bar_front'], (165, 230)), 1)], [(T(P['bar_back'], (165, 155)), 1)], [(T(P['tray'], (165, 95)), 1)], [(T(P['weight_lid'].rotate((180, 0, 0)), (165, 45)), 1)], [(T(P['weight_key'], (300, 155)), 1)]], [WHITE], sparse_infill_density='20%')
    save('3_grid', [[(T(P['grid']), 1)]], [BROWN])
    pairs = []
    for i, (n, x, y) in enumerate((c, 135+60*(j % 2), 200-20*(j//2)) for j, c in enumerate('abcdefg')):
        q, l = (P[k+n].rotate((-90, 0, 0)) for k in ('strip_', 'letters_')); l = l-q; assert len(s2.plates()) == 7; ts, ti = st.tm(q), st.tm(l); b = ts.bounds; v = [x-(b[0][0]+b[1][0])/2, y-(b[0][1]+b[1][1])/2, -b[0][2]]; ts.apply_translation(v); ti.apply_translation(v); pairs.append([(ts, 1), (ti, 2)])
    save('4_names', pairs, [WHITE, BROWN])
if __name__ == '__main__': make(sys.argv[1])
