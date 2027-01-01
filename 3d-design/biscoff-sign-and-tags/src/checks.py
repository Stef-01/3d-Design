"""Checks the general checker does not make: smallest coloured detail, halves fitting together, feet, slots in the files, digits on the back."""
import sys, json, zipfile, glob, numpy as np, trimesh, build as b, pack; from parts2d import *
D, phone = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ''
def lost(g, w=.42):                                  # share of an area narrower than one 0.42 mm line
    o = g.buffer(-w/2+.005).buffer(w/2+.01); d = g.difference(o); return sum(q.area for q in getattr(d, 'geoms', [d]) if q.area > .03), g.area
po, ph, pads = paw_tag(); bo, bh = bone_tag(); ba, _ = b.bone_art(); front, edge = b.paw_front(pads); pb = b.paw_back(phone); white, _, _, back, _ = sign2d(); k = json.load(open(D+'/layout.json'))['k']
body = po.difference(ph); bb = bo.difference(bh); S = lambda g: scale(g, k, k, origin=(0, 0))
for n, g in (('paw back, white digits', pb), ('paw back, pink round them', body.difference(pb)), ('paw front, white pads', front[0][1]), ('paw front, pink rim round the name', edge.difference(front[2][1])), ('paw front, white name', front[2][1]),
             ('bone, white letters, paw and dog', ba), ('bone, red round them', bb.difference(ba)), ('sign, white', S(white)), ('sign, red', S(back.difference(white)))):
    l, a = lost(g); print(f'{n}: {l:.2f} of {a:.0f} mm2 narrower than one 0.42 mm line')
sg, _ = b.sign(json.load(open(D+'/layout.json'))['k']); U = lambda d: b.m3.Manifold.batch_boolean(list(d.values()), b.m3.OpType.Add)
L, R = U(sg['left']), U(sg['right']); print('halves overlap when assembled:', round((L ^ R).volume(), 4), 'mm3')
print('overlap while sliding in from behind:', [round((L ^ R.translate((0, 0, -d))).volume(), 4) for d in (.4, 1, 2, 3)]); print('pulled apart, the keys catch after', next(d for d in np.arange(.02, 3, .02) if (L ^ R.translate((float(d), 0, 0))).volume() > .01).round(2), 'mm')
for f in sorted(glob.glob(D+'/*.3mf')):
    z = zipfile.ZipFile(f); c = z.read('Metadata/model_settings.config').decode(); import re
    print(f.split('/')[-1], json.loads(z.read('Metadata/project_settings.config'))['filament_colour'], re.findall(r'<metadata key="name" value="([^"]*, \w+)"/>\s*<metadata key="matrix"[^>]*/>\s*<metadata key="extruder" value="(\d)"', c))
