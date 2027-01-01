"""Lays the shower station on A2L plates and writes Bambu Studio projects.  python plates.py OUTDIR [names...]"""
import sys, os, numpy as np, manifold3d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, '/mnt/project-files/skills/3d-design/_check']
import shower as sh, a2l_project as a2
from shower import *
WHITE, BROWN = '#FFFFFF', '#4F2C1D'; FIL = 'Bambu PETG Basic @BBL A2L 0.4 nozzle'
BASE = dict(enable_support='0', brim_type='no_brim', wall_loops='3', sparse_infill_pattern='grid', sparse_infill_density='15%', seam_position='back')
def at(ms, x, y, deg=0, up=None):
    """parts that belong together: up = which way the bed is ('back', 'front', None), turn, drop, centre"""
    R = {None: (0, 0, 0), 'back': (-90, 0, 0), 'front': (90, 0, 0)}[up]; ts = [tm(m.rotate(R).rotate((0, 0, deg))) for m in ms]
    b = np.array([t.bounds for t in ts]); lo, hi = b[:, 0].min(0), b[:, 1].max(0); v = [x-(lo[0]+hi[0])/2, y-(lo[1]+hi[1])/2, -lo[2]]
    for t in ts: t.apply_translation(v)
    return ts
def pieces(Q):
    c = lambda x0, x1, z0, z1, y0=-F, y1=F: mk(box(x0, y0, x1, y1), z0, z1); q = S['back_in']
    return dict(ring=Q['shelf'] ^ c(156, F, 31, 35),
                corner=(Q['shelf'] ^ c(226, F, 79, F, q-9))+(Q['shelf'] ^ c(272, F, 79, F, -4, 38)), hook=Q['plate'] ^ c(226, F, 79, F), bar_end=Q['bar'] ^ c(227, F, 0, F, -26),
                dock=Q['plate'] ^ c(255, F, -70, -36), arm=Q['arch'] ^ c(0, 296, -80, 0))
FOOT = lathe([(0, 4.7), (.3, 5.0), (1.5, 5.0), (1.5, 2.26), (4.6, 2.26), (5.0, 1.9)], 48)        # push-in foot: holds the plate 1.5 mm off the tiles, so the glue gets air and water runs away behind
def GT():
    import trimesh; t = trimesh.load(HERE+'/../stl/glue_test_piece.stl'); t.merge_vertices(); return Manifold(manifold3d.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
def make(out, only=()):
    os.makedirs(out, exist_ok=True); Q = sh.build()
    def save(name, items, cols, **e):
        if only and name not in only: return
        a2.write(f'{out}/{name}.3mf', items, a2.settings(cols, FIL, {**BASE, **e})); print(name, [np.round(m.extents, 1).tolist() for o in items for m, _ in o])
    one = lambda m, x, y, deg=0, up=None: [(at([m], x, y, deg, up)[0], 1)]; T = pieces(Q)
    save('0_fit_test_print_first', [one(T['ring'], 100, 260), one(T['corner'], 60, 170), one(T['hook'], 150, 160, 0, 'back'), one(T['bar_end'], 230, 190, 0, 'back'), one(GT(), 245, 70), *[one(FOOT, 70+18*i, 40+0*i) for i in range(6)], one(T['dock'], 130, 70, 0, 'back'), one(T['arm'], 190, 70, 0, 'front')], [WHITE], brim_type='outer_only', brim_width='4')
    save('1_wall_plate', [one(Q['plate'], 165, 160, 0, 'back')], [BROWN], sparse_infill_density='25%', wall_loops='6')
    save('2_shelf', [one(Q['shelf'], 165, 160, 45)], [WHITE], sparse_infill_density='10%', brim_type='outer_only', brim_width='4')
    save('3_name_bar', [list(zip(at([Q['bar'], Q['letters']], 165, 160, 45, 'back'), (1, 2)))], [WHITE, BROWN], sparse_infill_density='12%', brim_type='outer_only', brim_width='5', wipe_tower_x=['235'], wipe_tower_y=['60'])
    save('4_drying_arch', [one(Q['arch'], 165, 160, 0, 'front')], [BROWN], sparse_infill_density='25%', wall_loops='6')
if __name__ == '__main__': make(sys.argv[1], sys.argv[2:])
