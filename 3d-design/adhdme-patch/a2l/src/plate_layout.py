"""Lay out N patches (rotated 90 deg) on the A2L plate and write one merged STL per colour + positions."""
import sys, json, numpy as np, trimesh
src, out, cols, rows, gap = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
parts = {k: trimesh.load(f'{src}/part_{k}.stl') for k in ['base', 'ink', 'dot']}
R = trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1])
for m in parts.values(): m.apply_transform(R)
b = np.vstack([m.bounds for m in parts.values()]); lo, hi = b.min(0), b.max(0); w, d = (hi - lo)[:2]
for m in parts.values(): m.apply_translation([-lo[0], -lo[1], 0])
X0, Y0 = (330 - (cols * w + (cols - 1) * gap)) / 2, 12.0
pos = [(X0 + c * (w + gap), Y0 + r * (d + gap)) for r in range(rows) for c in range(cols)]
for k, m in parts.items():
    trimesh.util.concatenate([m.copy().apply_translation([x, y, 0]) for x, y in pos]).export(f'{out}/plate_{k}.stl')
json.dump({'count': len(pos), 'patch_footprint_mm': [round(w, 1), round(d, 1)], 'used_xy_mm': [round(cols * w + (cols - 1) * gap, 1), round(Y0 + rows * d + (rows - 1) * gap, 1)], 'positions': pos}, open(f'{out}/plate.json', 'w'), indent=1)
print(open(f'{out}/plate.json').read()[:300])
