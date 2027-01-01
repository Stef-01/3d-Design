import sys, numpy as np, trimesh
sys.path.insert(0, '/mnt/project-files/3d-design/adhdme-patch/src')
from render import render, label
from PIL import Image, ImageDraw
lay, single, out = sys.argv[1], sys.argv[2], sys.argv[3]
spec = {'base': '#F1BC31', 'ink': '#1A1C1C', 'dot': '#FF4D2E'}
plate = [(trimesh.load(f'{lay}/plate_{k}.stl'), c) for k, c in spec.items()]
bed = trimesh.creation.box((330, 320, 0.5)); bed.apply_translation((165, 160, -0.3))
tower = trimesh.creation.box((35, 30, 1.6)); tower.apply_translation((167.5, 287, 0.8))
p = label(render([(bed, '#3A3D40'), (tower, '#8A8A8A')] + plate, 270, 55, 1100, 900), '15-patch plate on the A2L bed (330 x 320 mm); grey block = purge tower area')
s = [(trimesh.load(f'{single}/part_{k}.stl'), c) for k, c in spec.items()]
q = label(render(s, 235, 30, 1100, 900), 'A2L patch: 1.6 mm thick, 0.4 mm relief = only 2 layers carry colour swaps')
sheet = Image.new('RGB', (2200, 900), (242, 242, 242)); sheet.paste(p, (0, 0)); sheet.paste(q, (1100, 0)); sheet.save(out)
