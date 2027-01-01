"""Trial slices: can the parts be printed without supports?  python trial.py OUTDIR"""
import sys; from flow import *; import wave, line; sys.path.insert(0, '/mnt/project-files/skills/3d-design/_check'); import a2l_project as a2
FIL = 'Bambu PETG Basic @BBL A2L 0.4 nozzle'; o = sys.argv[1]; os.makedirs(o, exist_ok=True); F = 1e3; B = wave.build()['body'] if len(sys.argv) < 3 else None; c = lambda x0, x1, z0, z1, m=B: max((m ^ mk(box(x0, -200, x1, 0), z0, z1)).decompose(), key=lambda q: q.volume())
def put(ms, name, cols, **e):
    items = []; x = 8; y = 8; row = 0
    for m, up in ms:
        m = m.rotate(up); b = m.bounding_box(); w, d = b[3]-b[0], b[4]-b[1]
        if x+w > 322: x = 8; y += row+8; row = 0
        items.append([(tm(m.translate((x-b[0], y-b[1], -b[2]))), 1)]); x += w+8; row = max(row, d)
    print(name, 'uses', round(y+row), 'mm of 320'); a2.write(f'{o}/{name}.3mf', items, a2.settings(cols, FIL, {**dict(enable_support='0', brim_type='outer_only', brim_width='4', wall_loops='4' if len(sys.argv) < 3 else '3', sparse_infill_density='15%' if len(sys.argv) < 3 else '10%', seam_position='back'), **e}))
if len(sys.argv) > 2:
    import dune; A = dune.build(1.5)['body']; post = mk(box(330, -200, 470, 0), 62, 400); A = A-post
    for nm, x0, x1 in (('left', -200, 178), ('right', 178.1, 600)): put([(max((A ^ mk(box(x0, -200, x1, 0), -200, 400)).decompose(), key=lambda q: q.volume()), (90, 0, 0))], 'dune_'+nm, ['#FFFFFF'], sparse_infill_pattern='gyroid')
    sys.exit()
seam = [65.0, 193.5, 295.0]; lv = {n: z for n, k, x, y, z, f in wave.W}
wells = [(c(-90, seam[0]-.1, lv['Shampoo']-5.2, 400), (0, 0, 0)), (c(seam[0]+.1, seam[1]-.1, -5.2, 400), (0, 0, 0)), (c(seam[1]+.1, seam[2]-.1, lv['Body wash']-5.2, 400), (0, 0, 0)), (c(seam[2]+.1, 362, lv['Face cleanser']-5.2, 400), (0, 0, 0)), (c(376, 480, -16.1, 400), (0, 0, 0))]
put(wells, 'A_wells', ['#FFFFFF'])
Q = line.build(); R = Q['ribbon']; top = max((R ^ mk(box(-200, -200, 400, 0), 150, 600)).decompose(), key=lambda q: q.volume()); low = R ^ mk(box(-200, -200, 200, 0), -200, 149.8)
put([(R ^ mk(box(-300, -200, 400, 0), -200, 190), (-90, 0, 0))], 'B_line_low', ['#5B3526'])
put([(t, (0, 0, 0)) for t in Q['trays'].decompose()], 'B_trays', ['#FFFFFF'])
