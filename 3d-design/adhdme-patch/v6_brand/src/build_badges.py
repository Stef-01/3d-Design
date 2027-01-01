"""Build the ADHDme badge family as A2L project files (Bambu Studio 3MF with the A2L's own presets saved in it).
  build_badges.py OUTDIR [colourway]
Every badge: a flat base in the face colour with a rounded top edge and a chamfered bottom, then 0.4 mm of raised colour
(border, letters, butterfly). Only the top two layers change colour. Slots are the same in every file:
  1 custard face   2 lilac face   3 plum (letters, border)   4 purple (butterfly)"""
import sys, os, json, numpy as np, trimesh, manifold3d as mf, shapely
from shapely.geometry import box, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, '/mnt/project-files/skills/3d-design/_check')
import family, brand, a2l_project

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SLOT = {'custard': 1, 'lilac': 2, 'ink': 3, 'purple': 4}          # the same in every file, so the AMS Lite stays loaded
HEX = [family.FILAMENT[k][1] for k in sorted(SLOT, key=SLOT.get)]
RELIEF = 0.4

def cs(g):
    out = []
    for p in (g.geoms if hasattr(g, 'geoms') else [g]):
        if p.is_empty or p.area < 1e-4: continue
        p = orient(p, 1.0); out.append(np.asarray(p.exterior.coords)[:-1]); out += [np.asarray(i.coords)[:-1] for i in p.interiors]
    return mf.CrossSection(out)
def ext(g, z0, t): return mf.Manifold.extrude(cs(g), t).translate((0, 0, z0))
def tm(M): m_ = M.to_mesh(); t = trimesh.Trimesh(np.asarray(m_.vert_properties)[:, :3], np.asarray(m_.tri_verts), process=True); return t
def clean(g): return shapely.set_precision(g, 0.002).buffer(0) if g is not None and not g.is_empty else None

def base_solid(outline, T):
    """flat base: chamfered bottom, straight side, quarter-round top edge made of 4 fine steps (finer than a 0.2 mm layer)"""
    R = 0.8 if T >= 1.2 else 0.6; CH = 0.3 if T >= 1.2 else 0.2
    M = ext(outline.buffer(-CH, quad_segs=32), 0, CH) + ext(outline, CH, T - R - CH)
    steps = 4
    for i in range(steps):
        a0, a1 = np.pi / 2 * i / steps, np.pi / 2 * (i + 1) / steps
        inset = R * (1 - np.cos(a1)); z0 = T - R + R * np.sin(a0); z1 = T - R + R * np.sin(a1)
        M = M + ext(outline.buffer(-inset, quad_segs=32), z0, z1 - z0)
    return M

def parts_of(d, way):
    roles = dict(family.COLOURWAYS[way]); roles.update({k: family.COLOURWAYS[way][v] for k, v in d['roles'].items()})
    T = d['base_t']; outline = clean(d['outline'])
    parts = {roles['face']: base_solid(outline, T)}; taken = None
    for role in ('border', 'letters', 'mark'):
        g = clean(d[role]) if d[role] is not None else None
        if g is None: continue
        M = ext(g, T, RELIEF)
        if taken is not None: M = M - taken
        taken = M if taken is None else taken + M
        key = roles[role]; parts[key] = parts[key] + M if key in parts and key != roles['face'] else (M if key not in parts else parts[key] + M)
    return parts

def thin_report(d):
    """share of each raised colour lost when only whole 0.42 mm print lines fit (opening by half a line)"""
    rep = {}
    for role in ('border', 'letters', 'mark'):
        g = d[role]
        if g is None or g.is_empty: continue
        kept = g.buffer(-0.21).buffer(0.21); rep[role] = round(100 * (1 - kept.area / g.area), 2)
    return rep

def place(meshes, x, y):
    b = np.vstack([m.bounds for m in meshes.values()]); lo = b.min(0)
    return {k: m.copy().apply_translation([x - lo[0], y - lo[1], 0]) for k, m in meshes.items()}

def items_for(placed):
    return [[(m, SLOT[k]) for k, m in sorted(p.items(), key=lambda kv: SLOT[kv[0]])] for p in placed]

def save(name, placed, note=''):
    S = a2l_project.settings(HEX, 'Bambu PLA Basic @BBL A2L 0.4 nozzle')
    path = os.path.join(OUT, name); os.makedirs(os.path.dirname(path), exist_ok=True); a2l_project.write(path, items_for(placed), S); print('wrote', name, note); return path

# ---------------- the designs ----------------
FAM = {d['name']: d for d in family.family()}
FAM['dog220'] = family.dog_capsule(220.0, 72.0); FAM['dog220']['name'] = 'dog220'
MESH = {}; REPORT = {}
for way in ('custard', 'lilac'):
    for n, d in FAM.items():
        P = {k: tm(M) for k, M in parts_of(d, way).items()}; key = f'{n}_{way}'
        MESH[key] = P
        if way == 'custard': REPORT[n] = {**family.report(d), 'thin_lost_percent': thin_report(d), 'thickness_mm': d['base_t'] + RELIEF}
        REPORT.setdefault(n, {})[f'parts_{way}'] = {k: {'watertight': bool(m.is_watertight), 'volume_mm3': round(float(m.volume), 1)} for k, m in P.items()}

# ---------------- test pieces (custard; the swatch has both faces) ----------------
def capsule_test(name, W, H, art, border=2.5, base_t=1.2, roles=None, outline=None):
    return family._design(name, outline if outline is not None else family.capsule(W, H), border, art, name, roles=roles, base_t=base_t)
tag = FAM['tagline']; rl = FAM['round']
# T0: colour swatch. Two 36 mm discs, one per face colour, each with the plum rim and the purple butterfly, to hold beside the site
sw = capsule_test('test_swatch', 0, 0, {'mark': affinity.translate(brand.butterfly(16), 10, 10)}, outline=family.disc(36))
# T1: the smallest lettering in the set ("fits you." at 6 mm capitals, the round badge's ADHD) and the round badge's butterfly
fy = tag['letters'].intersection(box(*(lambda b: (b[0] + (b[2] - b[0]) * 0.40, b[1] - 1, b[2] + 1, b[1] + (b[3] - b[1]) * 0.45))(tag['letters'].bounds)))
adhd = rl['letters'].intersection(box(*(lambda b: (b[0] - 1, b[1] + (b[3] - b[1]) * 0.62, b[2] + 1, b[3] + 1))(rl['letters'].bounds)))
fyb = fy.bounds; ab = adhd.bounds; mk = rl['mark']; mb = mk.bounds
fy = affinity.translate(fy, -fyb[0], -fyb[1]); adhd = affinity.translate(adhd, -ab[0], (fyb[3] - fyb[1]) + 3.0 - ab[1])
mk = affinity.translate(mk, max(fyb[2] - fyb[0], ab[2] - ab[0]) + 3.0 - mb[0], 0.5 - mb[1])
T1 = capsule_test('test_lettering', 74, 34, {'letters': unary_union([fy, adhd]), 'mark': mk})
# T3: the dog badge's thickness, border and letters, to bend and to glue to the hook tape
dg = FAM['dog']; dl = dg['letters']; db = dl.bounds; d3 = dl.intersection(box(db[0] - 1, db[1] - 1, db[0] + (db[2] - db[0]) * 0.30, db[3] + 1))
T3 = capsule_test('test_dog_flex', 110, 50, {'letters': d3, 'mark': None}, border=3.0, base_t=1.0)
for d, ways in ((sw, ('custard', 'lilac')), (T1, ('custard',)), (T3, ('custard',))):
    for way in ways:
        MESH[f"{d['name']}_{way}"] = {k: tm(M) for k, M in parts_of(d, way).items()}
    REPORT[d['name']] = {**family.report(d), 'thin_lost_percent': thin_report(d), 'thickness_mm': d['base_t'] + RELIEF}

# ---------------- files ----------------
names = {'round': 'round_88mm', 'capsule': 'capsule_100x34', 'butterfly': 'butterfly_44mm', 'tagline': 'tagline_round_76mm',
         'pill': 'adhdme-au_pill_78x24', 'big_round': 'big_round_120mm', 'dog': 'DOG_vest_300x98', 'dog220': 'DOG_vest_220x72'}
FILES = {}
def dims(P): b = np.vstack([m.bounds for m in P.values()]); return (b.max(0) - b.min(0))[:2]
for way in ('custard', 'lilac'):
    for n, fn in names.items():
        P = MESH[f'{n}_{way}']; w, h = dims(P)
        FILES[f'{n}_{way}'] = save(f'{way}/ADHDme_{fn}_{way}_A2L.3mf', [place(P, 165 - w / 2 - (0 if w > 250 else 30), 160 - h / 2)])
    L = [('big_round', 12, 12), ('round', 142, 12), ('tagline', 240, 12), ('capsule', 142, 112), ('pill', 250, 112), ('butterfly', 12, 145)]
    FILES[f'set_{way}'] = save(f'{way}/ADHDme_SET_one_of_each_{way}_A2L.3mf', [place(MESH[f'{n}_{way}'], x, y) for n, x, y in L])
# one plate with both colours, to measure what mixing costs in purge
LM = [('round_custard', 12, 12), ('round_lilac', 110, 12), ('capsule_custard', 12, 112), ('capsule_lilac', 122, 112), ('pill_custard', 12, 160), ('pill_lilac', 100, 160)]
FILES['mixed'] = save('mixed/ADHDme_MIXED_custard_and_lilac_A2L.3mf', [place(MESH[n], x, y) for n, x, y in LM])
FILES['tests'] = save('ADHDme_TESTS_print_first_A2L.3mf', [place(MESH['test_swatch_custard'], 12, 12), place(MESH['test_swatch_lilac'], 56, 12), place(MESH['test_lettering_custard'], 100, 12), place(MESH['test_dog_flex_custard'], 12, 60)])
os.makedirs(f'{OUT}/stl', exist_ok=True)
for n, P in MESH.items():
    for k, m in P.items(): m.export(f'{OUT}/stl/{n}__{k}.stl')
json.dump({'slots': SLOT, 'filaments': {k: family.FILAMENT[k] for k in SLOT}, 'designs': REPORT, 'files': {k: os.path.relpath(v, OUT) for k, v in FILES.items()}}, open(f'{OUT}/build_report.json', 'w'), indent=1)
print(json.dumps({n: {k: v for k, v in r.items() if k in ('size_mm', 'margins_mm', 'closest_to_edge_mm', 'thin_lost_percent', 'thickness_mm')} for n, r in REPORT.items()}, indent=0))
