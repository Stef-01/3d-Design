"""Multi-material build for the A2L stand-in profile (PrusaSlicer 2.7, single nozzle + AMS-style swaps + wipe tower).
args: out3mf ini gcode parts_json mode(single|plate)
Purge per swap is a stated assumption modelled on Bambu Studio's colour-based flush defaults (it can't run here):
light->dark is cheap, dark->light is expensive. Swap time = A2L profile load 11 s + unload 12 s (+ purge extrusion)."""
import sys, json, re, subprocess, zipfile, numpy as np, trimesh
out3mf, ini, gcode, parts, mode = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4]), sys.argv[5]
FLUSH = {('yellow','black'):150, ('yellow','dot'):200, ('black','yellow'):600, ('black','dot'):500, ('dot','yellow'):400, ('dot','black'):150}
names = [n for _, n, _ in parts]; N = len(parts)
meshes = [trimesh.load(p) for p, _, _ in parts]
allv = np.vstack([m.vertices for m in meshes]); lo, hi = allv.min(0), allv.max(0)
if mode == 'single':
    off = -np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]]); item = '165 130 0'
else:
    off = -np.array([(lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]]); item = f'{(lo[0]+hi[0])/2:.3f} {(lo[1]+hi[1])/2:.3f} 0'
V, F, ranges, vo, fo = [], [], [], 0, 0
for m in meshes:
    V.append(m.vertices + off); F.append(m.faces + vo); ranges.append((fo, fo + len(m.faces) - 1)); vo += len(m.vertices); fo += len(m.faces)
V, F = np.vstack(V), np.vstack(F)
model = ['<?xml version="1.0" encoding="UTF-8"?>', '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">',
         ' <metadata name="slic3rpe:Version3mf">1</metadata>', ' <resources>', '  <object id="1" type="model">', '   <mesh>', '    <vertices>']
model += [f'     <vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>' for x, y, z in V] + ['    </vertices>', '    <triangles>']
model += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in F] + ['    </triangles>', '   </mesh>', '  </object>', ' </resources>', ' <build>', f'  <item objectid="1" transform="1 0 0 0 1 0 0 0 1 {item}" printable="1"/>', ' </build>', '</model>']
vols = '\n'.join(f'  <volume firstid="{a}" lastid="{b}">\n   <metadata type="volume" key="name" value="{n}"/>\n   <metadata type="volume" key="extruder" value="{i+1}"/>\n  </volume>' for i, ((a, b), n) in enumerate(zip(ranges, names)))
with zipfile.ZipFile(out3mf, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
    z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    z.writestr('3D/3dmodel.model', '\n'.join(model))
    z.writestr('Metadata/Slic3r_PE_model.config', f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n <object id="1" instances_count="1">\n  <metadata type="object" key="name" value="patch"/>\n{vols}\n </object>\n</config>\n')
rep = lambda v: ','.join([v] * N)
matrix = ','.join(str(0 if a == b else FLUSH[(a, b)]) for a in names for b in names)
args = ['prusa-slicer', '--export-gcode', '--load', ini, '--nozzle-diameter', rep('0.4'), '--single-extruder-multi-material', '--wipe-tower', '--wipe-tower-width', '35',
        '--wipe-tower-x', '150' if mode == 'plate' else '230', '--wipe-tower-y', '272' if mode == 'plate' else '200', '--wiping-volumes-matrix', matrix, '--wiping-volumes-extruders', rep('70,70'),
        '--filament-diameter', rep('1.75'), '--temperature', rep('220'), '--first-layer-temperature', rep('220'), '--retract-length', rep('0.8'),
        '--filament-density', rep('1.26'), '--filament-cost', rep('15.99'), '--filament-load-time', rep('11'), '--filament-unload-time', rep('12'),
        '--extruder-colour', ','.join(h for _, _, h in parts), '--dont-arrange', '-o', gcode, out3mf]
r = subprocess.run(args, capture_output=True, text=True)
res = {'slice_ok': r.returncode == 0}
if r.returncode != 0: res['error'] = (r.stderr or r.stdout)[-300:]
else:
    g = open(gcode).read()
    res['layers'] = g.count(';LAYER_CHANGE')
    tl = re.findall(r'^T(\d+)\s*$', g, re.M); res['tool_changes'] = len(tl) - 1
    # which layers carry a swap
    layers = g.split(';LAYER_CHANGE'); res['layers_with_swaps'] = sum(1 for L in layers[1:] if re.search(r'^T\d+\s*$', L, re.M))
    fg = re.search(r'; filament used \[g\] = (.*)', g); res['grams_per_colour_incl_purge'] = dict(zip(names, [float(x) for x in fg.group(1).split(',')]))
    res['grams_total'] = float(re.search(r'; total filament used \[g\] = (.*)', g).group(1))
    res['time'] = re.search(r'; estimated printing time \(normal mode\) = (.*)', g).group(1)
    res['wipe_tower_grams'] = round(sum(float(x) for x in re.findall(r'; total filament used for wipe tower \[g\] = (.*)', g)), 2) if 'used for wipe tower' in g else None
print(json.dumps(res))
