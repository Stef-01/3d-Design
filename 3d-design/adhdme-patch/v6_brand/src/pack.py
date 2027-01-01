"""ADHDme promo pack: every badge in custard and lilac, nested as tightly as the A2L's bed allows, in one Bambu Studio project.
Stefan, Dec 28: "Create promotional creation pack with all the custard lilac options" / "This is a flat 3d tray that maximises a2l print volume".

  pack.py OUTDIR [A|B]      A = body in the face colour (as the singles); B = plum body, face colour only in the top 0.6 mm

Plates: 1 test piece (print first), 2 the pack, 3 the dog badges with small pieces round them.
Nesting is true-shape: each outline is drawn on a 0.5 mm grid, grown by half the gap, and placed at the lowest, then leftmost,
free spot (FFT correlation), largest first, at 0 or 90 degrees. Then gaps are filled with small pieces, alternating colours."""
import sys, os, json, numpy as np, trimesh, zipfile
from scipy.signal import fftconvolve
from shapely.geometry import box, Point
from shapely.ops import unary_union
from shapely import affinity
import shapely
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, '/mnt/project-files/skills/3d-design/_check')
import family, brand, a2l_project
import geom as BB             # base_solid, ext, tm, clean: the same as build_badges.py

MODE = 'A'
SLOT = {'custard': 1, 'lilac': 2, 'ink': 3, 'purple': 4}
HEX = [family.FILAMENT[k][1] for k in sorted(SLOT, key=SLOT.get)]
RELIEF, FACE_T = 0.4, 0.6
BED = (330.0, 320.0); EDGE = 4.0; GAP = 4.0; RES = 0.5
TOWER = box(279, 214, 324, 258)          # prime tower (x 285, y 220): sliced at x 285-318, y 220-252 on these plates; kept clear with a margin
TOWER_XY = (285, 220)

# ---------- meshes ----------
def parts(d, way, mode=None):
    mode = mode or MODE
    roles = dict(family.COLOURWAYS[way]); roles.update({k: family.COLOURWAYS[way][v] for k, v in d['roles'].items()})
    T = d['base_t']; outline = BB.clean(d['outline']); base = BB.base_solid(outline, T); P = {}
    if mode == 'A': P[roles['face']] = base
    else:
        slab = BB.ext(outline.buffer(1), T - FACE_T, FACE_T + 1)
        P['ink'] = base - slab; P[roles['face']] = base ^ slab
    taken = None
    for role in ('border', 'letters', 'mark', 'mark_ring'):
        g = d.get(role)
        if g is None or g.is_empty or (role == 'mark_ring' and not roles.get('mark_ring')): continue
        g = BB.clean(g)
        if g is None or g.is_empty: continue
        M = BB.ext(g, T, RELIEF)
        if taken is not None: M = M - taken
        taken = M if taken is None else taken + M
        k = roles[role]; P[k] = P[k] + M if k in P else M
    return {k: BB.tm(M) for k, M in P.items() if not M.is_empty()}

# ---------- nesting ----------
def raster(poly, res=RES):
    b = poly.bounds; w = int(np.ceil((b[2] - b[0]) / res)) + 1; h = int(np.ceil((b[3] - b[1]) / res)) + 1
    xs = b[0] + (np.arange(w) + 0.5) * res; ys = b[1] + (np.arange(h) + 0.5) * res
    X, Y = np.meshgrid(xs, ys); m = shapely.contains_xy(poly, X, Y); return m.astype(np.float32), b
class Bed:
    def __init__(self, keep_out=()):
        self.W, self.H = int(BED[0] / RES), int(BED[1] / RES); self.occ = np.zeros((self.H, self.W), np.float32)
        free = box(EDGE, EDGE, BED[0] - EDGE, BED[1] - EDGE).difference(unary_union([TOWER, *keep_out]).buffer(GAP / 2))
        m, b = raster(box(0, 0, *BED)); X, Y = np.meshgrid((np.arange(self.W) + 0.5) * RES, (np.arange(self.H) + 0.5) * RES)
        self.occ[~shapely.contains_xy(free.buffer(-0.01), X, Y)] = 1; self.free = free; self.placed = []
    def put(self, d, angle=(0, 90)):
        best = None
        for a in angle:
            o = affinity.rotate(d['outline'], a, origin=(0, 0)); m, b = raster(o.buffer(GAP / 2 + RES * 0.75))
            hit = fftconvolve(self.occ, m[::-1, ::-1], mode='valid') > 0.5
            ok = np.argwhere(~hit)
            if not len(ok): continue
            iy, ix = ok[np.lexsort((ok[:, 1], ok[:, 0]))][0]
            cand = (iy, ix, a, m, b)
            if best is None or (iy, ix) < best[:2]: best = cand
        if best is None: return None
        iy, ix, a, m, b = best; self.occ[iy:iy + m.shape[0], ix:ix + m.shape[1]] = np.maximum(self.occ[iy:iy + m.shape[0], ix:ix + m.shape[1]], m)
        dx, dy = ix * RES - b[0], iy * RES - b[1]; self.placed.append((d, a, dx, dy)); return a, dx, dy
    def outlines(self): return [affinity.translate(affinity.rotate(d['outline'], a, origin=(0, 0)), dx, dy) for d, a, dx, dy in self.placed]
    def check(self):
        o = self.outlines(); gaps = [o[i].distance(o[j]) for i in range(len(o)) for j in range(i + 1, len(o)) if o[i].distance(o[j]) < GAP + 2]
        inside = all(self.free.buffer(GAP / 2 + 0.05).contains(p) for p in o)
        return dict(pieces=len(o), closest_gap_mm=round(min(gaps), 2) if gaps else None, all_inside=inside, tower_clear=all(p.distance(TOWER) >= GAP / 2 - 0.05 for p in o),
                    filled_percent=round(100 * sum(p.area for p in o) / box(EDGE, EDGE, BED[0] - EDGE, BED[1] - EDGE).difference(TOWER).area, 1))

def shelf_count(designs):
    """the simple way, for comparison: boxes in rows, left to right, in the same order"""
    x = y = EDGE; row = 0; n = 0; area = 0
    for d in designs:
        b = d['outline'].bounds; w, h = b[2] - b[0], b[3] - b[1]
        if x + w > BED[0] - EDGE: x = EDGE; y += row + GAP; row = 0
        if y + h > BED[1] - EDGE or box(x, y, x + w, y + h).intersects(TOWER):
            if box(x, y, x + w, y + h).intersects(TOWER) and y + h <= BED[1] - EDGE: x += w + GAP; continue
            continue
        x += w + GAP; row = max(row, h); n += 1; area += d['outline'].area
    return n, round(100 * area / box(EDGE, EDGE, BED[0] - EDGE, BED[1] - EDGE).difference(TOWER).area, 1)

# ---------- the set ----------
F = {('dog' if d['name'].startswith('dog') else d['name']): d for d in family.family()}
SMALL = ['round', 'tagline', 'capsule', 'pill', 'butterfly']          # the filler order: biggest first
def tagged(n, way): return {**F[n], 'way': way, 'kind': n}

def pack_main(trials=120, seed=7):
    """many orders, keep the fullest plate: the 12 required pieces in a shuffled order (big rounds always first), then the gaps"""
    rng = np.random.default_rng(seed); best = None
    req = [tagged(n, w) for n in ('big_round', 'round', 'tagline', 'capsule', 'pill', 'butterfly') for w in ('custard', 'lilac')]
    for t in range(trials):
        big = [d for d in req if d['kind'] == 'big_round']; rest = [d for d in req if d['kind'] != 'big_round']
        order = big + (sorted(rest, key=lambda d: -d['outline'].area) if t == 0 else list(rng.permutation(np.array(rest, dtype=object))))
        angs = (0, 90) if t % 2 == 0 else (0, 90, 180, 270)
        bed = Bed()
        if not all(bed.put(d, angs) for d in order): continue
        way, misses = ('custard', 0)
        while misses < 2:
            if any(bed.put(tagged(n, way), angs) for n in SMALL): misses = 0
            else: misses += 1
            way = 'lilac' if way == 'custard' else 'custard'
        a = sum(p.area for p in bed.outlines())
        if best is None or a > best[0]: best = (a, bed)
    return best[1], req

def pack_dog():
    bed = Bed(); dog = F['dog']
    for way in ('custard', 'lilac'): assert bed.put({**dog, 'way': way, 'kind': 'dog'}, angle=(0,)), 'dog'
    way = 'custard'
    while True:
        if not any(bed.put(tagged(n, way)) for n in SMALL): break
        way = 'lilac' if way == 'custard' else 'custard'
    return bed

def test_bed():
    """swatch in both faces, the smallest lettering, and a strip of the dog badge to bend"""
    sw = family._design('test_swatch', family.disc(36), 2.5, {'mark': affinity.translate(brand.butterfly(16), 10, 10)}, 'swatch')
    tag, rl, dg = F['tagline'], F['round'], F['dog']
    geoms = lambda g: list(getattr(g, 'geoms', [g]))
    caps = lambda g: unary_union([q for q in geoms(g) if (q.bounds[3] - q.bounds[1]) < 0.5 * (g.bounds[3] - g.bounds[1])])   # ADHD over the big "me"
    mid = (tag['letters'].bounds[1] + tag['letters'].bounds[3]) / 2
    fy = unary_union([q for q in geoms(tag['letters']) if q.centroid.y < mid])          # "that fits you.": the smallest letters in the set
    ad = caps(rl['letters']); mk = rl['mark']
    fb, ab, mb = fy.bounds, ad.bounds, mk.bounds
    fy = affinity.translate(fy, -fb[0], -fb[1]); ad = affinity.translate(ad, -ab[0], (fb[3] - fb[1]) + 3 - ab[1])
    mk = affinity.translate(mk, max(fb[2] - fb[0], ab[2] - ab[0]) + 3 - mb[0], (fb[3] - fb[1]) + 3 - mb[1])
    lt = family._design('test_lettering', family.capsule(100, 42), 2.5, {'letters': unary_union([fy, ad]), 'mark': mk}, 'lettering')
    d3 = caps(dg['letters'])                                                              # the dog badge's ADHD, full size
    fx = family._design('test_dog_flex', family.squircle(150, 46, 4.0), 3.0, {'letters': d3, 'mark': None}, 'dog strip', base_t=1.0)
    bed = Bed()
    for d, way in ((fx, 'custard'), (lt, 'custard'), (lt, 'lilac'), (sw, 'custard'), (sw, 'lilac')): assert bed.put({**d, 'way': way, 'kind': d['name']}, angle=(0,))
    return bed, (sw, lt, fx)

# ---------- project ----------
STEP_X, STEP_Y = 330 * 1.2, 320 * 1.2
def write(path, plates):
    """plates = [(name, [[(mesh in plate mm, slot)]])], one project, plates in Bambu Studio's grid"""
    X, NS, rels = a2l_project.X, a2l_project.NS, a2l_project.rels
    res, bld, cfg, files, plt = [], [], [], {}, []; cols = int(np.ceil(np.sqrt(len(plates)))); i = 0; N = sum(len(p) for _, p in plates)
    num = lambda a, t: '\n'.join(t % tuple(q) for q in a)
    for k, (name, items) in enumerate(plates):
        off = np.array([k % cols * STEP_X, -(k // cols) * STEP_Y, 0]); ins = []
        for ps in items:
            i += 1; nid = N + i; b = np.vstack([q[0].bounds for q in ps]); c = (b.min(0) + b.max(0)) / 2; f = f'3D/Objects/object_{nid}.model'; ids = [10000 * i + j for j in range(1, len(ps) + 1)]
            files[f] = X + f'<model unit="millimeter" xml:lang="en-US" {NS}><metadata name="BambuStudio:3mfVersion">1</metadata><resources>' + ''.join(f'<object id="{j}" p:UUID="{j:08d}-81cb-4c03-9d28-80fed5dfa1dc" type="model"><mesh><vertices>' + num(m.vertices - c, '<vertex x="%.4f" y="%.4f" z="%.4f"/>') + '</vertices><triangles>' + num(m.faces, '<triangle v1="%d" v2="%d" v3="%d"/>') + '</triangles></mesh></object>' for j, (m, *_) in zip(ids, ps)) + '</resources><build/></model>'
            res.append(f'<object id="{nid}" p:UUID="{nid:08d}-61cb-4c03-9d28-80fed5dfa1dc" type="model"><components>' + ''.join(f'<component p:path="/{f}" objectid="{j}" p:UUID="{j:08d}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' for j in ids) + '</components></object>')
            cc = c + off; bld.append(f'<item objectid="{nid}" p:UUID="{nid:08d}-b1ec-4553-aec9-835e5b724bb4" transform="1 0 0 0 1 0 0 0 1 {cc[0]:.4f} {cc[1]:.4f} {cc[2]:.4f}" printable="1"/>')
            cfg.append(f'<object id="{nid}"><metadata key="name" value="{ps[0][2] if len(ps[0]) > 2 else "badge"} {i}"/><metadata key="extruder" value="{ps[0][1]}"/>' + ''.join(f'<part id="{j}" subtype="normal_part"><metadata key="name" value="part {j}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{q[1]}"/></part>' for j, q in zip(ids, ps)) + '</object>')
            ins.append(f'<model_instance><metadata key="object_id" value="{nid}"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="{1000 + i}"/></model_instance>')
        plt.append(f'<plate><metadata key="plater_id" value="{k + 1}"/><metadata key="plater_name" value="{name}"/><metadata key="locked" value="false"/>' + ''.join(ins) + '</plate>')
    S = a2l_project.settings(HEX, 'Bambu PLA Basic @BBL A2L 0.4 nozzle', extra={'wipe_tower_x': [str(TOWER_XY[0])] * len(plates), 'wipe_tower_y': [str(TOWER_XY[1])] * len(plates)})
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', X + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', rels(['/3D/3dmodel.model'])); z.writestr('3D/_rels/3dmodel.model.rels', rels(['/' + f for f in files]))
        z.writestr('3D/3dmodel.model', X + f'<model unit="millimeter" xml:lang="en-US" {NS}><metadata name="Application">BambuStudio-{a2l_project.VERSION}</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><resources>' + ''.join(res) + '</resources><build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">' + ''.join(bld) + '</build></model>')
        for f, x in files.items(): z.writestr(f, x)
        z.writestr('Metadata/model_settings.config', X + '<config>' + ''.join(cfg) + ''.join(plt) + '</config>'); z.writestr('Metadata/project_settings.config', json.dumps(S, indent=1))
    return S

CACHE = {}
def meshes_for(bed):
    items = []
    for d, a, dx, dy in bed.placed:
        key = (d['name'], d['way'])
        if key not in CACHE: CACHE[key] = parts(d, d['way'])
        ps = []
        for k, m in sorted(CACHE[key].items(), key=lambda kv: SLOT[kv[0]]):
            m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(a), (0, 0, 1))); m.apply_translation((dx, dy, 0)); ps.append((m, SLOT[k], d['kind']))
        items.append(ps)
    return items

if __name__ == '__main__':
    OUT = sys.argv[1]; MODE = (sys.argv[2] if len(sys.argv) > 2 else 'A'); os.makedirs(OUT, exist_ok=True)
    tb, tests = test_bed(); main, want = pack_main(); dogb = pack_dog()
    summary = {'mode': MODE, 'gap_mm': GAP, 'edge_mm': EDGE, 'tower_keepout': list(TOWER.bounds)}
    for nm, b in (('test', tb), ('pack', main), ('dog', dogb)):
        cnt = {}
        for d, *_ in b.placed: cnt[f"{d['kind']} {d['way']}"] = cnt.get(f"{d['kind']} {d['way']}", 0) + 1
        summary[nm] = {**b.check(), 'count': cnt}
    seq = []
    for n in ('big_round', 'round', 'tagline', 'capsule', 'pill', 'butterfly'): seq += [F[n], F[n]]
    for n in SMALL * 6: seq.append(F[n])
    summary['simple_rows_for_comparison'] = dict(zip(('pieces', 'filled_percent'), shelf_count(seq)))
    path = os.path.join(OUT, f'ADHDme_PROMO_PACK_custard_lilac_{MODE}_A2L.3mf')
    write(path, [('1 Test piece - print first', meshes_for(tb)), ('2 Promo pack', meshes_for(main)), ('3 Dog badges', meshes_for(dogb))])
    json.dump({**summary, 'placed': {nm: [(d['kind'], d['way'], a, round(dx, 2), round(dy, 2)) for d, a, dx, dy in b.placed] for nm, b in (('test', tb), ('pack', main), ('dog', dogb))}}, open(os.path.join(OUT, f'pack_{MODE}.json'), 'w'), indent=1)
    print(json.dumps(summary, indent=1)); print('wrote', path)
