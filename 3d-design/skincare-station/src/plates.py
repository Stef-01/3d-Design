"""Lays the parts on A2L plates and writes Bambu Studio projects. plates.py OUTDIR"""
import sys, os, numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../../skills/3d-design/_check')]
import station as st, a2l_project as a2
from manifold3d import Manifold
from shapely.geometry import box, Point
from shapely import affinity
WHITE, BROWN = '#FFFFFF', '#4F2C1D'; FIL = 'Bambu PETG Basic @BBL A2L 0.4 nozzle'; BX, BY = 330, 320
BASE = dict(enable_support='0', brim_type='no_brim', wall_loops='3', sparse_infill_pattern='grid', seam_position='back', outer_wall_speed=['120'], ironing_type='no ironing')
def T(m, deg=0, at=None):
    """turn, drop to the plate, centre on `at`"""
    t = st.tm(m.rotate((0, 0, deg))); b = t.bounds; at = at or (BX/2, BY/2); t.apply_translation([at[0]-(b[0][0]+b[1][0])/2, at[1]-(b[0][1]+b[1][1])/2, -b[0][2]]); return t
def best_turn(m, spare=0):
    from scipy.spatial import ConvexHull
    p = np.array(m.to_mesh().vert_properties)[:, :2]; p = p[ConvexHull(p).vertices]; r = []
    for d in np.arange(0, 180, .5):
        c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); q = p @ np.array([[c, s], [-s, c]]); e = np.ptp(q, 0); r.append((min(BX-e[0], BY-e[1]), d))
    return max(r)
def lay(m): return m.rotate((-90, 0, 0))           # upright front face -> face up
def make(out):
    L, P = st.build(); C = st.C; os.makedirs(out, exist_ok=True); done = {}
    def save(name, items, cols, extra=None): a2.write(f'{out}/{name}.3mf', items, a2.settings(cols, FIL, {**BASE, **(extra or {})})); done[name] = items; print(name, [np.round(m.extents, 1).tolist() for o in items for m, _ in o][:8])
    # 0 fit test: real slices of the real parts
    big = st.mk(st.stadium(0, 0, st.BIG['W'], st.BIG['D'], C['gap_big']+2.0).difference(st.stadium(0, 0, st.BIG['W'], st.BIG['D'], C['gap_big'])), 0, 8)
    sm = st.mk(Point(0, 0).buffer(st.SMALL['d']/2+C['gap_small']+2.0, quad_segs=48).difference(Point(0, 0).buffer(st.SMALL['d']/2+C['gap_small'], quad_segs=48)), 0, 8)
    x0 = L['small'][3]-29.8; wallbit = P['cradle'] ^ st.mk(box(x0-2.5, 9.0, 400, 60), L['deck0']-8, 200); barbit = P['deck'] ^ st.mk(box(x0, -60, 400, 60), 0, 200)
    barbig = P['deck'] ^ st.mk(box(L['big'][1]-27, -60, L['big'][1]+27, 27), 0, 200)
    save('0_fit_test', [[(T(big, 0, (165, 215)), 1)], [(T(sm, 0, (165, 215)), 1)], [(T(wallbit, 0, (110, 130)), 1)], [(T(barbit, 0, (180, 130)), 1)], [(T(barbig, 0, (240, 130)), 1)]], [WHITE], dict(sparse_infill_density='15%'))
    sp, d = best_turn(P['cradle']); print('base turned', d, 'deg, spare', round(sp/2, 1), 'mm each side')
    save('1_base', [[(T(P['cradle'], d), 1)]], [WHITE], dict(sparse_infill_density='10%', sparse_infill_pattern='lightning', layer_height='0.24', inner_wall_speed=['200']))
    # bar and tray keep the places they have inside the base, 5 mm further apart, so together they fit the same diagonal
    pair = [st.tm(P['deck'].translate((0, 0, -L['deck0'])).rotate((0, 0, d))), st.tm(P['tray'].translate((0, -5, -C['floor']-.2)).rotate((0, 0, d)))]
    b = trimesh.util.concatenate(pair).bounds; v = [BX/2-(b[0][0]+b[1][0])/2, BY/2-(b[0][1]+b[1][1])/2, 0]
    for q in pair: q.apply_translation(v)
    save('2_lock_bar_tray_cup', [[(pair[0], 1)], [(pair[1], 1)], [(T(P['tubcup'], 0, (268, 62)), 1)]], [WHITE], dict(sparse_infill_density='20%', ironing_type='top'))
    save('3_grid', [[(T(P['grid'], d), 1)]], [BROWN], dict(ironing_type='top'))
    pairs = []
    for n, at, deg in (('a', (165, 160), 45), ('b', (235, 90), 0)):
        S_, I = lay(P['strip_'+n]).rotate((0, 0, deg)), lay(P['letters_'+n]).rotate((0, 0, deg)); ts, ti = st.tm(S_), st.tm(I); b = ts.bounds; v = [at[0]-(b[0][0]+b[1][0])/2, at[1]-(b[0][1]+b[1][1])/2, -b[0][2]]; ts.apply_translation(v); ti.apply_translation(v); pairs.append([(ts, 1), (ti, 2)])
    save('4_name_strips', pairs, [WHITE, BROWN]); return done
if __name__ == '__main__':
    d = make(sys.argv[1])
