"""One X2D plate with everything for v4: two jets (left, right) and two straps (on their sides)."""
import os, numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); S = os.path.join(OUT, 'stl')
L = trimesh.load(os.path.join(S, 'AirPodsMax_v4_jet_left.stl')); R = trimesh.load(os.path.join(S, 'AirPodsMax_v4_jet_right.stl'))
st = trimesh.load(os.path.join(S, 'AirPodsMax_v4_strap_print_on_side.stl'))
BED, gap = 256.0, 8.0
items = []
def put(m, x, y):
    q = m.copy(); b = q.bounds; q.apply_translation([x - b[0, 0], y - b[0, 1], -b[0, 2]]); items.append(q); return q
x0 = (BED - (L.extents[0] + R.extents[0] + gap)) / 2
put(L, x0, 20); put(R, x0 + L.extents[0] + gap, 20)
ys = 20 + max(L.extents[1], R.extents[1]) + gap
put(st, (BED - st.extents[0]) / 2, ys); put(st, (BED - st.extents[0]) / 2, ys + st.extents[1] + gap)
allb = np.vstack([q.bounds for q in items])
fits = bool(allb[:, :2].min() >= 0 and allb[:, :2].max() <= BED)
sc = trimesh.Scene()
for i, q in enumerate(items): sc.add_geometry(q, node_name=f'part_{i}', geom_name=f'part_{i}')
sc.export(os.path.join(OUT, 'AirPodsMax_v4_all_parts_X2D_plate.3mf'))
trimesh.util.concatenate(items).export('/tmp/v4_plate.stl')
print('fits bed:', fits, 'footprint', np.round(allb[:, :2].max(0) - allb[:, :2].min(0), 1))
