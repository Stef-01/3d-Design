"""Trial slices of one part with different insides.  python ltrial.py OUTDIR"""
import sys; from flow import *; import ledge as L; sys.path.insert(0, '/mnt/project-files/skills/3d-design/_check'); import a2l_project as a2
o = sys.argv[1]; os.makedirs(o, exist_ok=True); Q = L.build(fins=True); FIL = 'Bambu PETG Basic @BBL A2L 0.4 nozzle'
def put(name, m, **e): m = m.rotate((-90, 0, 0)); b = m.bounding_box(); a2.write(f'{o}/{name}.3mf', [[(tm(m.translate((165-(b[0]+b[3])/2, 160-(b[1]+b[4])/2, -b[2]))), 1)]], a2.settings(['#FFFFFF'], FIL, {**dict(enable_support='0', brim_type='no_brim', wall_loops='3', seam_position='back', sparse_infill_density='10%', sparse_infill_pattern='gyroid'), **e}))
C = dict(sparse_infill_pattern='adaptivecubic', sparse_infill_density='10%', layer_height='0.24', initial_layer_print_height='0.24')
if len(sys.argv) > 2:
    for k in ('left', 'right'): put(k+'0.24', Q[k], **C)
    for n, k, a, b in (('cA', 'left', -100, -20), ('cB', 'left', 40, 90), ('cC', 'left', 90, 170), ('cD', 'right', 200, 262), ('cE', 'right', 285, 345), ('cF', 'right', 345, 460), ('cG', 'right', 180, 200)): put(n, Q[k] ^ mk(box(a, -200, b, 1), -200, 300), **C)
else:
    print('writing')
    for k in ('left', 'right'): put(k+'0.24', Q[k], **C)
