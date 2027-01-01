#!/usr/bin/env python3
"""One pre-print check for the Bambu Lab A2L Combo (AMS Lite, 0.4 mm nozzle).
  check_design.py part.stl|plate.3mf [--material PLA] [--colours '#hex,#hex'] [--load z:10] [--load x:40]
                  [--supports] [--brim 5] [--test-piece coupon.3mf] [--printed "what happened"] [--looked "who: verdict"]
                  [--out DIR] [--no-render] [--slicer bambu|prusa]
                  [--plate 2] [--hold zmin|x,y,z,r --push x,y,z>fx,fy,fz] [--centred [mm]] [--picture reference.png]
Every line prints PASS, FAIL or NOT RUN. NOT RUN is never a pass. Exit 0 = nothing failed, 1 = something failed, 2 = the checker itself stopped.
An STL is taken as already lying the way it will print. --load axis:newtons = held at the low end, pushed sideways
at the high end (x- for the other way round). That is only right for posts. For anything else say where it is really held and pushed:
--hold a face or a ball of radius r, --push newtons at a point (both can be given more than once, in the file's own mm).
--centred checks that the raised colours sit in the middle of what they stand on. --picture puts the reference beside the render.
Times, grams and waste come from Bambu Studio run on this computer. A project file is sliced with the settings saved in it; anything
else with the A2L preset. Without Bambu Studio (install-tools.sh --slicers) PrusaSlicer gives a rough estimate, and the line says so."""
import argparse, json, math, os, re, subprocess, sys, tempfile, time, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, trimesh, shapely
from lxml import etree
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_check'); sys.path.insert(0, HERE)
import bambu_flush, bbl_profile, a2l_project as a2l, hold_push
BLENDER_PY = os.environ.get('BLENDER_PY', '/opt/3d/blender-venv/bin/python')
# strengths in MPa. 'layer' = lowest upright-bar result in Boehm & Buss 2024 (JMMP 8:295, table 2); 'flat' = PLA from Bambu's data
# sheet (39), PETG and TPU are our own cautious guesses. No filament of Stefan's has been pulled apart yet.
MAT = {'PLA': dict(p='Bambu PLA Basic @BBL A2L 0.4 nozzle', layer=14, flat=39), 'PETG': dict(p='Bambu PETG HF @BBL A2L', layer=19, flat=35)}
WALL, INFILL, SAFETY = 0.87, 0.15, 2.0            # 2 walls and 15% infill, the A2L "0.20mm Standard" preset
LINES = []
def line(n, name, status, text, tool): LINES.append(dict(n=n, name=name, status=status, text=text, tool=tool))

# ---------- reading ----------
def mat4(s):
    m = np.eye(4)
    if s: m[:3, :] = np.array([float(x) for x in s.split()]).reshape(4, 3).T
    return m
def read_3mf(path, plate=None):
    """-> [(mesh in plate mm, item index, slot or None, name)], {slot: '#hex'}, notes. Follows Bambu's split-model files."""
    z = zipfile.ZipFile(path); names = set(z.namelist()); notes = []
    cache, painted = {}, False
    def model(p):
        nonlocal painted
        if p in cache: return cache[p]
        ns = '{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'; objs = {}
        root = etree.fromstring(z.read(p), etree.XMLParser(huge_tree=True, resolve_entities=False, no_network=True))
        for o in root.iter(ns + 'object'):
            me = o.find(ns + 'mesh')
            if me is not None:
                v = np.array([[float(q.get(k)) for k in 'xyz'] for q in me.find(ns + 'vertices')])
                tr = me.find(ns + 'triangles'); f = np.array([[int(t.get(k)) for k in ('v1', 'v2', 'v3')] for t in tr])
                painted |= any(t.get('paint_color') for t in tr)
                objs[o.get('id')] = ('mesh', v, f, o.get('name'))
            else: objs[o.get('id')] = ('comp', [(next((c.get(k) for k in c.keys() if k.endswith('}path')), None), c.get('objectid'), mat4(c.get('transform'))) for c in o.iter(ns + 'component')])
        cache[p] = (root, objs, ns); return cache[p]
    root, _, ns = model('3D/3dmodel.model'); slots, colours = {}, {}
    if 'Metadata/model_settings.config' in names:
        for o in etree.fromstring(z.read('Metadata/model_settings.config')).iter('object'):
            base = next((m.get('value') for m in o.findall('metadata') if m.get('key') == 'extruder'), '1')
            for p in o.findall('part'):
                md = {m.get('key'): m.get('value') for m in p.findall('metadata')}; slots[o.get('id'), p.get('id')] = (int(md.get('extruder', base)), md.get('name'))
    if 'Metadata/filament_colours.json' in names: colours = {int(k): v['hex'] if isinstance(v, dict) else v for k, v in json.loads(z.read('Metadata/filament_colours.json')).items()}; colours = {k: v for k, v in colours.items() if re.fullmatch('#[0-9A-Fa-f]{6}.*', v)}
    if not colours and 'Metadata/project_settings.config' in names:      # also when the first file holds no readable colour
        colours = {i + 1: c[:7] for i, c in enumerate(json.loads(z.read('Metadata/project_settings.config')).get('filament_colour', []))}
    out = []
    def walk(p, oid, T, item, top):
        o = model(p)[1][oid]
        if o[0] == 'mesh':
            s, nm = slots.get((top, oid), (None, None)); m = trimesh.Trimesh(trimesh.transform_points(o[1], T), o[2], process=True)
            out.append((m, item, s, nm or o[3] or f'part {len(out) + 1}'))
        else:
            for cp, cid, cT in o[1]: walk((cp or p).lstrip('/'), cid, T @ cT, item, top)
    want, shift = None, np.eye(4)
    if plate:                                                      # one plate of a project: Bambu Studio lays them out in a grid, a fifth of a plate apart
        pl = list(etree.fromstring(z.read('Metadata/model_settings.config')).iter('plate')); val = lambda e, k: next(m.get('value') for m in e.findall('metadata') if m.get('key') == k)
        want = {(val(e, 'object_id'), int(val(e, 'instance_id'))) for q in pl if val(q, 'plater_id') == str(plate) for e in q.findall('model_instance')}; c = math.ceil(math.sqrt(len(pl))); shift[:2, 3] = -((plate - 1) % c) * 330 * 1.2, ((plate - 1) // c) * 320 * 1.2
    seen = {}
    for i, it in enumerate(root.iter(ns + 'item')):
        oid = it.get('objectid'); k = seen[oid] = seen.get(oid, -1) + 1
        if it.get('printable') != '0' and (want is None or (oid, k) in want): walk('3D/3dmodel.model', oid, shift @ mat4(it.get('transform')), i, oid)
    if painted: notes.append('has painted-on colours, which this script does not count')
    if len(out) > 1 and not slots: notes.append('has several parts but no filament slot on any of them, so Bambu Studio will open it as one colour')
    return out, colours, notes
def official_3mf(path):
    import lib3mf
    w = lib3mf.get_wrapper() if hasattr(lib3mf, 'get_wrapper') else lib3mf.Wrapper()
    r = w.CreateModel().QueryReader('3mf'); r.ReadFromFile(path); return r.GetWarningCount()

# ---------- geometry ----------
def crossing(m):
    """How much the solid's volume changes when manifold3d rebuilds it. Crossing faces that change nothing are harmless."""
    try: return abs(trimesh.boolean.union([m, trimesh.creation.box((1e-3,) * 3, trimesh.transformations.translation_matrix(m.bounds[0] - 5))], engine='manifold').volume / m.volume - 1)
    except Exception: return 1
def full(s):
    """The filled areas of one slice. A loop with no area (two shapes sharing a wall) can stop trimesh, so then they are put together from the loops themselves."""
    try: return [p.buffer(0) for p in s.polygons_full]
    except Exception:
        g = Polygon()
        for q in s.discrete:
            if len(q) > 3 and (a := Polygon(q[:, :2]).buffer(0)).area > 1e-6: g = g.symmetric_difference(a)
        return [g]
def polys(m, heights, normal=(0, 0, 1)):
    n = np.array(normal, float); o = n * 0
    res = m.section_multiplane(plane_origin=o, plane_normal=n, heights=np.asarray(heights))
    return [unary_union(full(s)) if s is not None else Polygon() for s in res]
def second_moment(poly, theta):
    """(I about the axis at angle theta through the section's own centre, distance to the far fibre)."""
    if poly.is_empty or poly.area < 1e-6: return 0, 1
    g = shapely.affinity.rotate(shapely.affinity.translate(poly, -poly.centroid.x, -poly.centroid.y), -math.degrees(theta), origin=(0, 0)); I = 0
    for q in getattr(g, 'geoms', [g]):
        for ring in [shapely.geometry.polygon.orient(q).exterior, *shapely.geometry.polygon.orient(q).interiors]:
            c = np.array(ring.coords); x, y = c[:, 0], c[:, 1]; k = x[:-1]*y[1:] - x[1:]*y[:-1]; I += (k * (y[:-1]**2 + y[:-1]*y[1:] + y[1:]**2)).sum() / 12
    return I, max(abs(g.bounds[1]), abs(g.bounds[3]))
def weakest(m, axis, newton, limit):
    """Cantilever: held at the low end of axis (add '-' for the high end), pushed sideways at the other end. The last 5% at each
    end is skipped because pointed tips are not where parts are held or loaded. Walls count in full, the inside at the infill share."""
    a, rev = 'xyz'.index(axis[0]), axis.endswith('-'); lo, hi = m.bounds[:, a]; L = hi - lo; n = np.eye(3)[a]
    if L < 1: return None
    hs = lo + L * np.linspace(.05, .95, 60 if len(m.faces) < 2e5 else 25); best = None
    for h, p in zip(hs, polys(m, hs, n)):
        if p.is_empty: return dict(sf=0, at=h - lo, stress=float('inf'))
        core = p.buffer(-WALL); arm = h - lo if rev else hi - h
        for th in np.arange(0, math.pi, math.pi / 8):
            I, c = second_moment(p, th); I -= (1 - INFILL) * second_moment(core, th)[0]; s = newton * arm * c / max(I, 1e-9)
            if best is None or s > best['stress']: best = dict(stress=s, at=h - lo, sf=limit / s if s else 99, area=p.area, full=p.area / p.convex_hull.area)
    return best
def overhangs(m):
    """Down-facing area flatter than 30 degrees from level (the A2L preset's support angle), off the plate.
    -> (sloped cm2 that needs support, widest flat ceiling to bridge in mm, its height)"""
    h = m.triangles_center[:, 2] - m.bounds[0, 2]; nz = m.face_normals[:, 2]; up = h > .3; flat = up & (nz < -.9995); slope = up & (nz < -math.cos(math.radians(30))) & ~flat
    wide = (0, 0)
    for z in np.unique(h[flat].round(1)):
        f = flat & (h.round(1) == z)
        for g in getattr(r := unary_union([Polygon(t[:, :2]).buffer(.01) for t in m.triangles[f]]), 'geoms', [r]):
            if g.area > 4: wide = max(wide, (2 * shapely.maximum_inscribed_circle(g).length, z))
    adj = m.face_adjacency[slope[m.face_adjacency].all(1)]; big = 0          # ignore specks (texture, rounded edges) under 10 mm2
    if slope.any():
        for g in trimesh.graph.connected_components(adj, nodes=np.flatnonzero(slope)): big += a if (a := m.area_faces[g].sum()) > 10 else 0
    return big / 100, wide
def thin(m):
    """Features under one 0.42 mm line that carry on for 0.6 mm of height or more, so they would vanish. -> [(mm2, height)]"""
    H = m.extents[2]; z0 = m.bounds[0, 2]; hs = z0 + np.linspace(.1, max(H - .75, .15), 40 if len(m.faces) < 2e5 else 20); hit = []
    lost = lambda p: p.simplify(.01).difference(p.simplify(.01).buffer(-.205).buffer(.225)) if not p.is_empty else p
    for h, p, q in zip(hs, polys(m, hs), polys(m, hs + .6)):
        both = lost(p).intersection(lost(q)); a = sum(g.area for g in getattr(both, 'geoms', [both]) if g.area > .4)
        if a: hit.append((a, h - z0))
    return hit

# ---------- slicing ----------
def write_prusa(path, parts, slot):
    V, F, rng, vo, fo = [], [], [], 0, 0
    for m, s in zip(parts, slot): V.append(m.vertices); F.append(m.faces + vo); rng.append((fo, fo + len(m.faces) - 1, s)); vo += len(m.vertices); fo += len(m.faces)
    V, F = np.vstack(V), np.vstack(F); c = np.r_[(V.min(0) + V.max(0))[:2] / 2, V[:, 2].min()]; V = V - c
    x = ['<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06"><metadata name="slic3rpe:Version3mf">1</metadata><resources><object id="1" type="model"><mesh><vertices>']
    x += [f'<vertex x="{a:.4f}" y="{b:.4f}" z="{d:.4f}"/>' for a, b, d in V] + ['</vertices><triangles>'] + [f'<triangle v1="{a}" v2="{b}" v3="{d}"/>' for a, b, d in F]
    x += [f'</triangles></mesh></object></resources><build><item objectid="1" transform="1 0 0 0 1 0 0 0 1 {c[0]:.3f} {c[1]:.3f} 0" printable="1"/></build></model>']
    vol = ''.join(f'<volume firstid="{a}" lastid="{b}"><metadata type="volume" key="extruder" value="{s}"/></volume>' for a, b, s in rng)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', '\n'.join(x)); z.writestr('Metadata/Slic3r_PE_model.config', f'<?xml version="1.0" encoding="UTF-8"?><config><object id="1" instances_count="1">{vol}</object></config>')
def seconds(t): return sum(int(n) * {'d': 86400, 'h': 3600, 'm': 60, 's': 1}[u] for n, u in re.findall(r'(\d+)([dhms])', t))
def saved_settings(path):
    if not path.lower().endswith('.3mf'): return None
    z = zipfile.ZipFile(path); return json.loads(z.read('Metadata/project_settings.config')) if 'Metadata/project_settings.config' in z.namelist() else None
def plate_config(path):
    if not path.lower().endswith('.3mf'): return ''
    z = zipfile.ZipFile(path); return z.read('Metadata/model_settings.config').decode('utf8', 'replace') if 'Metadata/model_settings.config' in z.namelist() else ''
def bambu_it(tmp, tag, path, own, raw, slot, hexes, fil, supports, brim, tower, one=False, plate=1):
    """Bambu Studio's own slice: of the file with its saved settings when those are for the A2L, else of a project built from the A2L preset."""
    f = f'{tmp}/{tag}_bambu.3mf'
    if own and own.get('printer_settings_id') == a2l.PRINTER: a2l.recopy(path, f, one)
    else:
        extra = {'wipe_tower_x': [f'{tower[0]:.0f}'], 'wipe_tower_y': [f'{tower[1]:.0f}']} if tower else {}
        if supports: extra.update(enable_support='1', support_type='tree(auto)')
        if brim: extra.update(brim_type='outer_only', brim_width=str(brim))
        cfg = plate_config(path)
        if cfg and not own and any(q[2] for q in raw):                  # a Bambu plate with no printer settings: add ours, keep what is set on the plate and its parts
            by = {q[2] or 1: hexes[s - 1] for q, s in zip(raw, slot)}; allh = [by.get(k, '#808080') for k in range(1, max(by) + 1)]
            if 'print_sequence" value="by object"' in cfg: extra['print_sequence'] = 'by object'
            a2l.recopy(path, f, one, a2l.settings(allh, fil['name'], extra))
        else:
            items = {}; [items.setdefault(q[1], []).append((q[0], 1 if one else s)) for q, s in zip(raw, slot)]
            a2l.write(f, list(items.values()), a2l.settings(hexes[:1] if one else hexes, fil['name'], extra))
    r = {}
    for _ in range(2):
        r = a2l.slice_file(f, f'{tmp}/{tag}_out', plate)
        if 'error' not in r: break
    return r
def slice_it(*a):
    for _ in range(4):                              # PrusaSlicer 2.7 now and then prints an overflowed time on colour prints: slice again
        r = _slice(*a)
        if r.get('seconds', 0) < 30 * 86400: return r
    return dict(error='PrusaSlicer kept giving an impossible print time')
def _slice(tmp, tag, parts, slot, hexes, fil, supports, brim, tower):
    f3, g = f'{tmp}/{tag}.3mf', f'{tmp}/{tag}.gcode'; write_prusa(f3, parts, slot); N = len(hexes); rep = lambda v: ','.join([str(v)] * N)
    T = fil['nozzle_temperature'][0]; bed = fil['textured_plate_temp'][0]
    a = ['prusa-slicer', '--export-gcode', '--load', f'{HERE}/a2l_0.20.ini', '--dont-arrange', '--bed-temperature', rep(bed), '--first-layer-bed-temperature', rep(bed), '--temperature', rep(T), '--first-layer-temperature', rep(T),
         '--nozzle-diameter', rep(.4), '--filament-diameter', rep(1.75), '--filament-density', rep(fil['filament_density'][0]), '--retract-length', rep(.8), '--filament-max-volumetric-speed', rep(fil['filament_max_volumetric_speed'][0]), '--brim-width', str(brim)]
    if supports: a += ['--support-material', '--support-material-auto', '--support-material-style', 'organic', '--support-material-threshold', '30']
    if N > 1: a += ['--single-extruder-multi-material', '--no-single-extruder-multi-material-priming', '--wipe-tower', '--wipe-tower-width', '35', '--wipe-tower-x', f'{tower[0]:.0f}', '--wipe-tower-y', f'{tower[1]:.0f}', '--extruder-colour', ','.join(hexes),
                    '--wiping-volumes-matrix', ','.join(str(bambu_flush.purge(p, q, ids=(fil['filament_id'],) * 2)) for p in hexes for q in hexes), '--wiping-volumes-extruders', ','.join(['70,70'] * N), '--filament-load-time', rep(11), '--filament-unload-time', rep(12)]
    r = subprocess.run(a + ['-o', g, f3], capture_output=True, text=True, timeout=420)
    log = r.stdout + r.stderr
    if r.returncode or not os.path.exists(g): return dict(error=log.strip()[-300:] or f'exit {r.returncode}')
    s = open(g).read(); seq = [int(t) for t in re.findall(r'^T(\d+)\s*$', s, re.M)]; pairs = [(p, q) for p, q in zip(seq, seq[1:]) if p != q]
    alerts = sorted(set(re.findall(r'(Floating object part|Floating bridge anchors|Loose extrusions|Low bed adhesion|Collapsing overhang|Long bridging extrusions|Thin fragile part|empty layer[^\n]*|outside of the print volume)', log, re.I)))
    wasted = sum(bambu_flush.purge(hexes[p], hexes[q], ids=(fil['filament_id'],) * 2) for p, q in pairs) * float(fil['filament_density'][0]) / 1000
    return dict(by='PrusaSlicer, an estimate', seconds=seconds(re.search(r'estimated printing time \(normal mode\) = (.*)', s).group(1)), grams=float(re.search(r'total filament used \[g\] = ([\d.]+)', s).group(1)), changes=len(pairs), layers=s.count(';LAYER_CHANGE'),
                swap_layers=sum(1 for L in s.split(';LAYER_CHANGE')[1:] if re.search(r'^T\d+\s*$', L, re.M)), wasted_g=wasted, alerts=alerts, ok=True)
hms = lambda s: f'{int(s // 3600)} h {int(s % 3600 // 60):02d} min' if s >= 3600 else f'{int(s // 60)} min'

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A = ap.add_argument
    A('file'); A('--material', type=str.upper); A('--colours', '--colors', default=''); A('--load', action='append', default=[]); A('--supports', action='store_true'); A('--brim', type=float, default=0)
    A('--test-piece'); A('--printed'); A('--looked'); A('--out'); A('--no-render', action='store_true'); A('--plate', type=int, default=0); A('--hold', action='append', default=[]); A('--push', action='append', default=[]); A('--centred', nargs='?', type=float, const=.5); A('--picture'); A('--slicer', choices=('bambu', 'prusa'), default='bambu' if a2l.have() else 'prusa'); o = ap.parse_args(); t0 = time.time()
    out = o.out or os.path.splitext(o.file)[0] + '_check'; os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp(); notes, colours = [], {}
    P = bbl_profile.load('machine', 'Bambu Lab A2L 0.4 nozzle'); Q = bbl_profile.load('process', '0.20mm Standard @BBL A2L')
    bed = np.array([330, 320, float(P['printable_height'])]); bed[:2] = np.array([[float(v) for v in c.split('x')] for c in P['printable_area']]).max(0)
    own = saved_settings(o.file); cfg = plate_config(o.file); np_ = cfg.count('<plate>')
    if np_ > 1 and not 1 <= o.plate <= np_: raise SystemExit(print(f'CHECKER STOPPED: this project has {np_} plates. Say which with --plate 1 to {np_}, or run check_all.py on it. Nothing here counts as a pass.') or 2)
    o.plate = o.plate if np_ > 1 else 0
    if own:                                                        # what is saved in the file is what will print
        kinds = [k.split('-')[0] for k in own.get('filament_type', [])]; sup = own.get('enable_support') == '1' or 'key="enable_support" value="1"' in cfg
        if o.supports and not sup: notes.append('has supports switched off in its own settings, so --supports was ignored')
        o.material = o.material or (kinds or ['PLA'])[0]; o.supports = sup; o.brim = float(own.get('brim_width', 0)) if own.get('brim_type') in ('outer_only', 'outer_and_inner') else 0
        global WALL, INFILL
        WALL = .42 + .45 * (int(own.get('wall_loops', 2)) - 1); INFILL = float(str(own.get('sparse_infill_density', '15%')).strip('%')) / 100
    home = np.zeros(3)                                              # where the file's own zero ends up on the plate
    o.material = o.material or 'PLA'
    if o.file.lower().endswith('.3mf'):
        raw, colours, more = read_3mf(o.file, o.plate); notes += more
        if not raw: raise SystemExit(print(f'CHECKER STOPPED: plate {o.plate} is empty. Nothing here counts as a pass.') or 2)
        if not any('model_settings' in n for n in zipfile.ZipFile(o.file).namelist()):          # not a Bambu plate: Bambu Studio centres it on opening
            b = np.vstack([r[0].bounds for r in raw]); b = np.array([b.min(0), b.max(0)])
            home = np.array([bed[0]/2 - b.mean(0)[0], bed[1]/2 - b.mean(0)[1], -b[0, 2]])
            for r in raw: r[0].apply_translation(home)
    else:
        m = trimesh.load(o.file, force='mesh'); b = m.bounds; home = np.array([bed[0]/2 - b.mean(0)[0], bed[1]/2 - b.mean(0)[1], -b[0, 2]]); m.apply_translation(home); raw = [(m, 0, 1, os.path.basename(o.file))]
    for i, c in enumerate(filter(None, o.colours.split(','))): colours[i + 1] = c
    parts = [r[0] for r in raw]; slot = [r[2] or 1 for r in raw]; used = sorted(set(slot)); hexes = [colours.get(s, '#808080') for s in used]; idx = [used.index(s) + 1 for s in slot]
    unknown = len(used) > 1 and any(s not in colours for s in used)
    items = {}; touch = lambda a, b: (a.bounds[0] < b.bounds[1] + .02).all() and (b.bounds[0] < a.bounds[1] + .02).all() and cKDTree(a.vertices).query(b.vertices, distance_upper_bound=.05)[0].min() < .05
    for m, it, *_ in raw:                                          # parts of one item, or items whose surfaces meet, are one body
        near = [k for k, v in items.items() if k == it or any(touch(m, q) for q in v)]
        items[it] = sum((items.pop(k) for k in near), []) + [m]
    bodies = [trimesh.util.concatenate(v) for v in items.values()]; allb = np.vstack([m.bounds for m in parts]); lo, hi = allb.min(0), allb.max(0); size = hi - lo

    # 1 fits
    if o.material not in MAT: line(1, 'Fits the A2L', 'FAIL', f'{o.material} is not set up here. The A2L is open and its bed stops at 80 C, so use PLA or PETG', 'Bambu A2L preset')
    mat = MAT.get(o.material, MAT['PLA']); fil = bbl_profile.load('filament', mat['p']); dens = float(fil['filament_density'][0]); tower = None; probs = []
    if (lo[:2] < -.01).any() or (hi[:2] > bed[:2] + .01).any() or size[2] > bed[2]: probs.append('goes past the plate' if (size <= bed).all() else 'is bigger than the printer')
    if lo[2] > .05 or lo[2] < -.05: probs.append(f'starts {lo[2]:.2f} mm from the plate')
    foot = [trimesh.path.polygons.projected(m, (0, 0, 1), apad=1e-3) if len(m.faces) < 5000 else shapely.MultiPoint(m.vertices[:, :2]).convex_hull for m in bodies]
    if len(used) > 1:
        need = np.interp(size[2], [5, 100, 250, 350], [5, 20, 40, 60]); w, d = 35 + 2 * 3, max(need, 35) + 2 * 3; blocked = unary_union([f.buffer(5 + o.brim) for f in foot])
        spots = [(x, y) for y in np.arange(bed[1] - d, -1, -5) for x in np.arange(0, bed[0] - w + 1, 5) if not blocked.intersects(box(x, y, x + w, y + d))]
        spots.sort(key=lambda s: -min(s[0], s[1], bed[0] - w - s[0], bed[1] - d - s[1], 20))      # up to 20 mm in from the edge where there is room: Bambu Studio refuses a tower that touches it
        if spots: tower = (spots[0][0] + 3, spots[0][1] + 3)
        else: probs.append(f'leaves no {w:.0f} x {d:.0f} mm space for the purge tower'); tower = (bed[0] - w, bed[1] - d)
    if o.material in MAT: line(1, 'Fits the A2L', 'FAIL' if probs else 'PASS', f'{size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} mm on {bed[0]:.0f} x {bed[1]:.0f} x {bed[2]:.0f}' + (', with room for the purge tower' if tower and not probs else '') + (': ' + '; '.join(probs) if probs else ''), 'Bambu A2L preset, shapely')

    # 2 mesh
    import pymeshlab
    probs = []
    for m, _, _, nm in raw:
        e = np.unique(m.edges_sorted, axis=0, return_counts=True)[1]; op, nmf = int((e == 1).sum()), int((e > 2).sum())
        ms = pymeshlab.MeshSet(); ms.add_mesh(pymeshlab.Mesh(m.vertices, m.faces)); ms.compute_selection_by_self_intersections_per_face(); si = ms.current_mesh().selected_face_number()
        q = [t for t in (op and f'{op} open edges', nmf and f'{nmf} edges shared by more than two faces', not m.is_winding_consistent and 'faces flipped against each other', m.is_watertight and m.volume < 0 and 'inside out', si and crossing(m) > .005 and f'{si} faces cutting through each other (the solid changes by {crossing(m):.1%} when rebuilt)') if t]
        if q: probs.append(f'{nm}: ' + ', '.join(q))
    for m, _, _, nm in raw:                                          # a skin that faces inwards is a closed hollow
        if len(m.faces) < 1e6 and m.is_watertight and (h := [b.volume for b in m.split(only_watertight=True) if b.volume < -20]): notes.append(f'has {len(h)} closed hollow{"s" if len(h) > 1 else ""} of {-sum(h) / 1000:.1f} cm3 inside {nm}: nobody can see it from outside, so check it is meant')
    if not probs and 1 < len(parts) <= 40:
        import itertools
        for (a, _, _, na), (b, _, _, nb) in itertools.combinations(raw, 2):
            if (a.bounds[0] < b.bounds[1]).all() and (b.bounds[0] < a.bounds[1]).all():
                v = trimesh.boolean.intersection([a, b], engine='manifold').volume
                if v > 1: probs.append(f'{na} and {nb} overlap by {v:.0f} mm3')
    if o.file.lower().endswith('.3mf'):
        try: official_3mf(o.file)
        except Exception as ex: probs.append(f'the official 3MF library cannot open it ({str(ex)[:80]})')
    line(2, 'Closed mesh', 'FAIL' if probs else 'PASS', '; '.join(probs[:4]) or f'{len(parts)} part{"s" if len(parts) > 1 else ""}, {sum(len(m.faces) for m in parts):,} faces, closed, no parts overlapping', 'trimesh, PyMeshLab, manifold3d' + (', lib3mf' if o.file.lower().endswith('.3mf') else '')); mesh_ok = not probs

    # slices and the picture run beside the geometry checks
    ex = ThreadPoolExecutor(4); parts_id = range(len(parts))
    if o.slicer == 'bambu':
        job = ex.submit(bambu_it, tmp, 'as_designed', o.file, own, raw, idx, hexes, fil, o.supports, o.brim, tower, False, o.plate or 1)
        mono = ex.submit(bambu_it, tmp, 'one_colour', o.file, own, raw, idx, hexes, fil, o.supports, o.brim, None, True, o.plate or 1) if len(used) > 1 else job
    else:
        job = ex.submit(slice_it, tmp, 'as_designed', parts, idx, hexes, fil, o.supports, o.brim, tower)
        mono = ex.submit(slice_it, tmp, 'one_colour', parts, [1] * len(parts), hexes[:1], fil, o.supports, o.brim, None) if len(used) > 1 else job
    SL = 'Bambu Studio ' + a2l.VERSION if o.slicer == 'bambu' else 'PrusaSlicer with A2L settings'
    def render():
        spec = []
        for i, m in enumerate(parts): m.export(f'{tmp}/r{i}.stl'); spec.append([f'{tmp}/r{i}.stl', colours.get(slot[i], '#8E9089')])
        r = subprocess.run([BLENDER_PY, f'{HERE}/look_sheet.py', json.dumps(spec), f'{out}/look.png'], capture_output=True, text=True, timeout=400); return os.path.exists(f'{out}/look.png') or r.stderr[-200:]
    pic = None if o.no_render else ex.submit(render)
    def coupon():
        r = read_3mf(o.test_piece)[0] if o.test_piece.lower().endswith('.3mf') else [(trimesh.load(o.test_piece, force='mesh'), 0, 1, '')]
        ms = [x[0] for x in r]; b = np.vstack([m.bounds for m in ms]); c = (b.min(0) + b.max(0)) / 2; [m.apply_translation([165 - c[0], 160 - c[1], -b[:, 2].min()]) for m in ms]
        if o.slicer == 'bambu': return bambu_it(tmp, 'coupon', o.test_piece, saved_settings(o.test_piece), r, [1] * len(ms), ['#808080'], fil, False, 0, None)
        return slice_it(tmp, 'coupon', ms, [1] * len(ms), ['#808080'], fil, False, 0, None)
    tp = ex.submit(coupon) if o.test_piece and os.path.exists(o.test_piece) else None

    # 3 walls and overhangs, 4 strength, 5 tipping (need a closed mesh)
    if not mesh_ok:
        for n, nm, tl in ((3, 'Walls and overhangs', 'shapely, ' + SL), (4, 'Strong at its weak point', 'section check'), (5, 'Stays up on the moving bed', 'Bambu A2L preset')): line(n, nm, 'NOT RUN', 'needs a closed mesh first', tl)
    J = job.result()
    if mesh_ok:
        def solid(ms):
            try: return trimesh.boolean.union(ms, engine='manifold') if len(ms) > 1 else ms[0]
            except Exception: return trimesh.util.concatenate(ms)
        solids = [solid(v) for v in items.values()]
        probs, info = [], []; tw = [t for m in solids for t in thin(m)]
        if tw: probs.append(f'{max(tw)[0]:.1f} mm2 at {max(tw)[1]:.1f} mm up is thinner than one 0.42 mm line and will not print')
        if len(used) > 1:                                            # a colour thinner than one line is dropped by the slicer although the body round it is solid
            sl = [(t[0], t[1], raw[i][3]) for i, m in enumerate(parts) if len(m.faces) < 2e5 for t in thin(m)]
            if sl and max(sl)[0] > 2: probs.append(f'{max(sl)[0]:.1f} mm2 of "{max(sl)[2]}" is thinner than one 0.42 mm line at {max(sl)[1]:.1f} mm up, so that colour will have gaps')
        oh = [overhangs(m) for m in solids]; area = sum(a for a, _ in oh); br, bz = max(w for _, w in oh); al = J.get('alerts', [])
        crit = [x for x in al if o.slicer == 'bambu' or re.search('object part|collapsing|low bed|empty layer|outside', x, re.I)]
        if o.slicer == 'bambu' and crit:                             # a warning Bambu Studio shows Stefan is a fault to fix, not a note. Say where
            wh = []
            for i, m in enumerate(solids[:0 if o.supports else 12]):   # with supports on, the first overhang is not the one they miss
                f = f'{tmp}/w{i}.stl'; m.export(f)
                try: wh += re.findall(r'^  (floating region|cantilever)\s+z ([\d.]+).*?at \[([-\d.]+), ([-\d.]+)\]', subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), '_tools/support_warning.py'), f, '0.2'], capture_output=True, text=True, timeout=60).stdout, re.M)
                except subprocess.TimeoutExpired: pass
            probs.append('Bambu Studio warns: ' + ', '.join(crit).lower() + (f'. Look {wh[0][1]} mm up at x {float(wh[0][2]):.0f}, y {float(wh[0][3]):.0f}' if wh else '. Open the preview to see where' if o.supports else ''))
        if set(al) - set(crit): info.append('look in the preview at: ' + ', '.join(sorted(set(al) - set(crit))).lower())
        if o.supports: info.append(f'{area:.1f} cm2 of steep overhang, sliced with supports')
        else:
            if area > 1: probs.append(f'{area:.1f} cm2 hangs flatter than 30 degrees: turn it, or rerun with --supports')
            if br > 20: probs.append(f'a {br:.0f} mm wide flat ceiling at {bz:.1f} mm up is too far to bridge')
            elif br > 5: info.append(f'bridges {br:.0f} mm at {bz:.1f} mm up')
            if crit and o.slicer != 'bambu': probs.append('the slicer warns: ' + ', '.join(crit).lower())
            if not probs and br <= 5: info.append('no supports needed')
        line(3, 'Walls and overhangs', 'NOT RUN' if 'error' in J and not probs else 'FAIL' if probs else 'PASS', '; '.join(probs + info), 'shapely, ' + SL)
        loads = [(l.split(':')[0], float(l.split(':')[1])) for l in o.load] or [('z', 10.0)]; res = []
        for ax, N in loads:
            for m in solids:
                b = weakest(m, ax, N, mat['layer'] if ax == 'z' else mat['flat'])
                if b: res.append((b['sf'], f"{N:.0f} N along {ax}: weakest {b['at']:.0f} mm in, {b['stress']:.1f} MPa, {min(b['sf'], 99):.1f}x margin" + (f". Only {b['area']:.0f} mm2 of plastic joins it there and {1 - b['full']:.0%} of that outline is empty: a hollow or crescent neck, so look inside" if b['sf'] < SAFETY and b.get('full', 1) < .7 else '')))
        s = min(res, default=None)
        if o.hold or o.push:
            mv = lambda q: ','.join(map(str, [*(np.array(q.split(',')[:3], float) + home), *q.split(',')[3:]]))
            h = hold_push.solve(solids, [q if ',' not in q else mv(q) for q in o.hold] or ['zmin'], [mv(q.split('>')[0]) + '>' + q.split('>')[1] for q in o.push], wall=WALL, infill=INFILL, limit=(mat['layer'], mat['flat'])) if o.push else dict(error='--hold needs a --push'); how = f"held at {' and '.join(o.hold or ['zmin'])}, pushed {' and '.join(o.push)} N"
            if 'error' in h: line(4, 'Strong at its weak point', 'FAIL', f"{how}: {h['error']}", 'small cubes, elastic')
            else: line(4, 'Strong at its weak point', 'PASS' if h['sf'] >= SAFETY else 'FAIL', f"{how}: {h['layer']:.1f} MPa pulling the layers apart and {h['flat']:.1f} MPa in all, worst at {h['at'][0] - home[0]:.0f}, {h['at'][1] - home[1]:.0f}, {h['at'][2] - home[2]:.0f}. {min(h['sf'], 99):.1f}x margin, moves {h['moves']:.1f} mm" + ('' if h['sf'] >= SAFETY else f', needs {SAFETY:.0f}x'), f"small cubes of {h['pitch']:.1f} mm, elastic, within about 15% on plain bars")
        elif s is None: line(4, 'Strong at its weak point', 'NOT RUN', 'under 1 mm tall, so a knock at the top means nothing: give the real load with --load x:N', 'beam sections')
        else: line(4, 'Strong at its weak point', 'PASS' if s[0] >= SAFETY else 'FAIL', s[1] + ('' if o.load else ' (assumed knock at the top: give the real load with --load)') + ('' if s[0] >= SAFETY else f', needs {SAFETY:.0f}x'), f'beam sections, {(WALL - .42) / .45 + 1:.0f} walls + {INFILL:.0%} infill')
        worst = None; total = J.get('grams', sum(m.volume for m in solids) * dens / 1000)
        for m in solids:
            first = next((p for p in polys(m, [m.bounds[0, 2] + .1])), Polygon()); hull = (shapely.MultiPoint(m.vertices[:, :2]).convex_hull if o.supports else first.convex_hull).buffer(o.brim)
            if hull.is_empty: worst = (99, 0, 0, False); break
            r = np.array(hull.minimum_rotated_rectangle.exterior.coords); wd = min(np.linalg.norm(r[1] - r[0]), np.linalg.norm(r[2] - r[1])); H = m.extents[2]
            inside = hull.buffer(-1).contains(shapely.Point(m.center_mass[:2])); k = (H / max(wd, .1), H, wd, inside)
            if worst is None or k[0] > worst[0] or not inside: worst = k
        acc = max(1000, 8000 - 7000 * min(worst[1], 225) / 225); bad = [t for t in (worst[0] > 4 and f'{worst[0]:.1f} times taller than its base is wide (limit 4): add --brim, lay it down or split it', not worst[3] and 'centre of weight is outside the base', total > float(P['machine_max_printed_mass']) and f'{total:.0f} g is over the 2,000 g the moving bed is set up for') if t]
        line(5, 'Stays up on the moving bed', 'FAIL' if bad else 'PASS', f'{worst[1]:.0f} mm tall on a {worst[2]:.0f} mm base{' with its supports' if o.supports else ''}, bed slows to {acc / 1000:.1f} m/s2 up there, {total:.0f} g' + (': ' + '; '.join(bad) if bad else ''), 'Bambu A2L preset, height rule')
    # 6 colour, time, waste
    M = mono.result()
    if 'error' in J: line(6, 'Colour, time and waste', 'FAIL', ('Bambu Studio' if o.slicer == 'bambu' else 'the slicer') + ' could not slice it: ' + J['error'][-160:], SL)
    else:
        if 'print_sequence" value="by object"' in cfg: notes.append('prints one object at a time, as its plate asks' + (': check Print sequence says By object when it opens' if not own else ''))
        txt = ('' if o.slicer == 'bambu' else 'rough estimate, can be over 10% off: ') + f"{hms(J['seconds'])}, {J['grams']:.0f} g, {J['layers']} layers"; probs = []
        if len(used) > 1:
            waste = J['wasted_g']; txt += f", {len(used)} colours, {J['changes']} changes on {J['swap_layers']} layers, {waste:.1f} g wasted on colour changes"
            if 'error' not in M: txt += f". One colour: {hms(M['seconds'])}, {M['grams']:.0f} g"; waste > .5 * M['grams'] and probs.append('waste is over half the weight of the part: print several at once or cut the colour layers')
            if len(used) > 4: probs.append('over the 4 spools an AMS Lite holds')
            if unknown: probs.append('no colour given for some slots: pass --colours')
        elif any('no filament slot' in n for n in notes): probs.append('it ' + next(n for n in notes if 'no filament slot' in n))
        line(6, 'Colour, time and waste', 'FAIL' if probs else 'PASS', txt + ('. ' + '; '.join(probs) if probs else ''), SL)
    # 7 look, 8 test piece: a person has to answer
    got = pic.result() if pic else 'skipped'
    line(7, 'Looks right (person)', 'PASS' if o.looked else 'NOT RUN', (f'{o.looked}' if o.looked else 'open look.png, judge it, then rerun with --looked') + ('' if got is True else f' [no picture: {got}]'), 'Blender Cycles picture + a person')
    c = tp.result() if tp else None
    line(8, 'Test piece printed (person)', 'PASS' if o.printed else 'NOT RUN', o.printed or (f"piece slices: {hms(c['seconds'])}, {c['grams']:.0f} g. Print it, then rerun with --printed" if c and 'error' not in c else 'the test piece does not slice' if c else 'make a small piece of the riskiest joint, clip or letter and pass it with --test-piece'), 'a real print')
    # 9 the printer named inside the file
    if own: bad = a2l.other_printer(own); line(9, 'Saved for the A2L', 'FAIL' if bad else 'PASS', 'the file names another printer: ' + '; '.join(bad[:4]) + '. Build it again from the A2L template' if bad else f"{own['printer_settings_id']}, {own.get('print_settings_id')}, {', '.join(dict.fromkeys(own.get('filament_settings_id', [])))}", "the file's own settings")
    else: line(9, 'Saved for the A2L', 'NOT RUN', 'holds shapes only, no printer settings: pick the A2L 0.4 nozzle and the filament when it opens', "the file's own settings")
    if o.centred is not None:                                        # 10 only when asked
        top = max(m.bounds[1, 2] for m in parts); base = max(parts, key=lambda m: np.prod(m.extents[:2])); B0 = base.bounds
        ink = [m for m, s in zip(parts, slot) if m is not base and (m.extents[:2] < .97 * base.extents[:2]).all() and (m.bounds[1, 2] > top - .05 or m.bounds[1, 2] >= B0[1, 2] - .05)]
        if not ink: line(10, 'Centred', 'NOT RUN', 'found no separate raised or coloured parts to measure', 'measured margins')
        else:
            a = np.min([m.bounds[0] for m in ink], 0); b = np.max([m.bounds[1] for m in ink], 0); L, R, D, U = a[0] - B0[0, 0], B0[1, 0] - b[0], a[1] - B0[0, 1], B0[1, 1] - b[1]; off = max(abs(L - R), abs(U - D)) / 2
            line(10, 'Centred', 'PASS' if off <= o.centred else 'FAIL', f'margins {L:.1f} left, {R:.1f} right, {U:.1f} top, {D:.1f} bottom: {off:.1f} mm off the middle' + ('' if off <= o.centred else f', limit {o.centred:g}'), 'measured margins')
    if o.picture and got is True:
        from PIL import Image
        a, b = Image.open(o.picture).convert('RGB'), Image.open(f'{out}/look.png').convert('RGB'); a = a.resize((max(1, round(a.width * b.height / a.height)), b.height)); s = Image.new('RGB', (a.width + b.width + 12, b.height), 'white'); s.paste(a, (0, 0)); s.paste(b, (a.width + 12, 0)); s.save(f'{out}/beside.png'); notes.append('has beside.png, the reference picture next to the render: judge line 7 on that')
    LINES.sort(key=lambda l: l['n']); fails = sum(l['status'] == 'FAIL' for l in LINES); nr = sum(l['status'] == 'NOT RUN' for l in LINES)
    head = f"{os.path.basename(o.file)}{f' plate {o.plate}' if o.plate else ''}: {len(LINES) - fails - nr} pass, {fails} fail, {nr} not run"
    print(head); [print(f"{l['status']:<8}{l['n']}. {l['name']}: {l['text']}") for l in LINES]; [print('note: this file ' + n) for n in notes]; print(f'({time.time() - t0:.0f} s, report in {out})')
    json.dump(dict(file=o.file, plate=o.plate, material=o.material, lines=LINES, notes=notes, slice=J, one_colour=M), open(f'{out}/report.json', 'w'), indent=1)
    open(f'{out}/report.md', 'w').write(f'# {head}\n\n| | Check | Result | Tool |\n|---|---|---|---|\n' + ''.join(f"| {l['status']} | {l['n']}. {l['name']} | {l['text']} | {l['tool']} |\n" for l in LINES) + ''.join(f'\nThis file {n}.\n' for n in notes))
    sys.exit(1 if fails else 0)
if __name__ == '__main__':
    try: main()
    except SystemExit: raise
    except Exception as e:
        import traceback; traceback.print_exc(); print(f'CHECKER STOPPED: {type(e).__name__}: {e}. Nothing here counts as a pass.'); sys.exit(2)
