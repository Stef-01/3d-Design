"""Puts the three straps on one A2L plate, 0.20 mm Standard, Bambu PLA Basic. Printed on their sides."""
import sys, trimesh; sys.path.insert(0, '/mnt/project-files/skills/3d-design/_check'); import a2l_project as a
S = a.settings(['#808080'], 'Bambu PLA Basic @BBL A2L 0.4 nozzle'); items = []
for i in (1, 2, 3): m = trimesh.load(f'stl/strap_{i}.stl'); m.apply_translation([165, 135 + 22 * (i - 1), 0]); items.append([(m, 1)]); print(i, m.bounds.round(2).tolist())
a.write('AirPods_strap_fit_set_A2L.3mf', items, S)
