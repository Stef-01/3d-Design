"""Print files for the drain pipe tower. export_pipe.py WORKDIR"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pipe import *; from write3mf import write_plate
sys.path.insert(0, os.environ.get('CHECKER', '/mnt/project-files/skills/3d-design')+'/_check'); import a2l_project as a2l
W = sys.argv[1]; OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); q = geo()
CO = {1: ('light stone PETG', '#E4E1D8'), 2: ('leaf green PETG', '#4E7A51'), 3: ('TPU 95A', '#1C1C1C')}
CR = 'Pocket layout and pot size after "Vertical Garden Tower parts for 100mm PVC DWV pipe" by John Tran (printables.com/model/406594), CC BY 4.0, changed. Shower and lid from "Modular Hydroponic Tower" by blove (printables.com/model/720081), CC BY-NC 4.0; shower trimmed. Personal use, not for sale.'
def ctr(m): m = m if isinstance(m, M) else from_tm(m); b = m.bounding_box(); return to_tm(m.translate((-(b[0]+b[3])/2, -(b[1]+b[4])/2, -b[2])))
G = {n: ctr(m) for n, m in dict(pocket=print_pose(pod(q)), shower=zip_shower(q), lid=from_tm(trimesh.load(f'{ZIP}/lid_no_holes_custom.stl')).rotate((180, 0, 0)), strainer_foot=foot(q), lid_collar=collar(q), drill_guide=drill_guide(q), net_cup=cup_light(), stopper=blank(q),
      seal_thick=gasket_flat(q, 1.8), seal_thin=gasket_flat(q, 1.2), lock_pin=pin(q).rotate((180, 0, 0)), wall_gauge=gauge(q), shower_neck_sample=neck_ring(q)).items()}
SL = lambda n: 3 if n in ('seal_thick', 'seal_thin', 'lock_pin') else 2 if n in ('pocket', 'stopper') else 1
grid = lambda n, nx, ny, dx, dy, x0=165., y0=160.: [(n, 0, x0+(i-(nx-1)/2)*dx, y0+(j-(ny-1)/2)*dy) for j in range(ny) for i in range(nx)]
pk = grid('pocket', 4, 3, 79, 90)
seals = lambda n: grid(n, 3, 4, 95, 78.5)+[('lock_pin', 0, x-7+14*k, y) for _, _, x, y in grid(n, 3, 4, 95, 78.5) for k in (0, 1)]
F = S = '5_pipe_tower_v2'            # v1 stays in 0_pipe_fit_test and 4_pvc_slot_in
PL = {F+'/00_FIT_TEST_PETG_print_first': [('pocket', 0, 90, 70), ('net_cup', 0, 180, 60), ('shower_neck_sample', 0, 90, 190), ('wall_gauge', 0, 190, 130), ('stopper', 0, 200, 190)],
      F+'/00_FIT_TEST_TPU_print_first': [('seal_thick', 0, 115, 160), ('seal_thin', 0, 215, 160), ('lock_pin', 0, 115, 160), ('lock_pin', 0, 215, 160)],
      S+'/01_pockets_print_2x': pk,
      S+'/02_shower_lid_foot_collar_print_1x': [('strainer_foot', 0, 90, 90), ('lid_collar', 0, 247, 235), ('shower', 0, 260, 63), ('lid', 0, 65, 250)],
      S+'/03_drill_guide_print_1x': [('drill_guide', 0, 165, 160)],
      S+'/04_TPU_seals_thick_for_3.3mm_wall_print_2x': seals('seal_thick'),
      S+'/04_TPU_seals_thin_for_3.9mm_wall_print_2x': seals('seal_thin'),
      S+'/05_optional_net_cups_print_1x': grid('net_cup', 5, 5, 61, 61)[:24]}
from shapely.geometry import MultiPoint, box as sbox
for f, it in PL.items():
    hull = [(n, sbox(*(G[n].bounds[:, :2].ravel()[[0, 1, 2, 3]]+np.array([x, y, x, y])))) if n not in ('strainer_foot', 'lid_collar', 'shower', 'lid') else (n, MultiPoint(G[n].vertices[:, :2]+[x, y]).convex_hull) for n, _, x, y in it]
    for i, (a, A_) in enumerate(hull):
        assert A_.bounds[0] > 3 and A_.bounds[1] > 3 and A_.bounds[2] < 327 and A_.bounds[3] < 317, (f, a, A_.bounds)
        for b, B_ in hull[:i]:
            if 'lock_pin' in (a, b): continue
            assert A_.distance(B_) > .9, (f, a, b, A_.distance(B_))
    os.makedirs(f'{OUT}/print_files/{os.path.dirname(f)}/single_parts_stl', exist_ok=True)
    tpu = 'TPU' in f; hx = CO[3][1] if tpu else CO[2][1] if 'pockets' in f else CO[1][1]          # one filament on every plate, always slot 1
    write_plate(f'{OUT}/print_files/{f}.3mf', os.path.basename(f).replace('_', ' '), {n: [(n.replace('_', ' '), G[n], 1)] for n in {i[0] for i in it}}, it, CO, CR, a2l.settings([hx], 'Bambu TPU 95A HF @BBL A2L' if tpu else 'Bambu PETG HF @BBL A2L'))
    trimesh.util.concatenate([G[n].copy().apply_translation((x, y, 0)) for n, _, x, y in it]).export(f'{W}/{os.path.basename(f)}.stl'); print(f, len(it))
    for n in {i[0] for i in it}: G[n].export(f'{OUT}/print_files/{os.path.dirname(f)}/single_parts_stl/{n}.stl')
