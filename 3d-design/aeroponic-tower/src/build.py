"""Exports every part in its print orientation, packs plates for the Bambu Lab A2L (330 x 320 mm) and writes STL + 3MF."""
import os, sys, json, numpy as np, trimesh, shapely.geometry as sg, shapely.ops as so
from scipy.ndimage import binary_dilation
from scipy.signal import fftconvolve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cad import *
from write3mf import write_plate
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ZIP = os.environ.get('ZIPDIR', os.path.dirname(os.path.abspath(__file__))+'/zip_parts')
def drop(m): return m.translate((0, 0, -m.bounding_box()[2]))
def zl(n): return from_tm(trimesh.load(f'{ZIP}/{n}.stl'))
def rx(m, a): return m.rotate((a, 0, 0))
PARTS = dict(
 tier=lambda: tier(), cup=lambda: cup(), plug=port_plug, cap=lambda: rx(cap(), 180), cap_inlay=lambda: rx(cap(True), 180), tray=tray, hub=hub,
 arm=lambda: rx(arm(), 90), rim_clamp=rim_clamp, cover=cover, cover_service=lambda: cover(True), root_basket=basket, pump_guard=pump_guard, pump_guard_lid=pump_guard_lid,
 float_valve_bracket=lambda: rx(float_bracket(), -90), cord_gasket_TPU=gasket, mist_clip=mist_clip,
 pipe_foot=pipe_foot, pipe_cap=pipe_cap, pipe_tray=pipe_tray, pipe_saddle=lambda: pipe_saddle().rotate((0, 180-P['port_tilt'], 0)),
 zip_foot=lambda: zip_foot(trimesh.load(f'{ZIP}/module_spacer_120mm.stl')), zip_gasket_TPU=zip_gasket, zip_3way_open=lambda: zip_open_floor(trimesh.load(f'{ZIP}/3-way_planting_module_custom.stl')), zip_cup=lambda: cup(58, 26., 6.),
 z_3way=lambda: zl('3-way_planting_module_custom'), z_dispenser=lambda: zl('dispenser_module_custom'), z_lid=lambda: rx(zl('lid_no_holes_custom'), 0), z_pot=lambda: rx(zl('standard_pot_customized'), 180),
 z_bucketlid=lambda: zl('hydro_tower_-_bucket_adapter'), z_watercap=lambda: zl('hydro_tower_-_water_cap_for_bucket'), z_streambreaker=lambda: zl('stream_breaker'))
BASE = dict(hub=1, arm=4, rim_clamp=4, cover=3, cover_service=1, root_basket=1, pump_guard=1, pump_guard_lid=1, float_valve_bracket=1)
SETS = dict(
 A=dict(z_3way=8, z_pot=24, z_dispenser=1, z_streambreaker=1, z_lid=1, z_bucketlid=1, z_watercap=1),
 B=dict(zip_3way_open=8, zip_cup=24, z_dispenser=1, z_streambreaker=1, z_lid=1, zip_foot=1, zip_gasket_TPU=8, **BASE),
 C=dict(tier=6, cup=24, cap=1, tray=1, plug=6, cord_gasket_TPU=0, **BASE),
 D=dict(pipe_saddle=24, cup=24, pipe_foot=1, pipe_cap=1, pipe_tray=1, plug=6, **BASE),
 E=dict(tier=6, cup=24, cap=1, mist_clip=6, plug=6, **BASE))
BX, BY = 330., 320.; G = 2.0
_c = {}
def part(n):
    if n not in _c: m = drop(PARTS[n]()); b = m.bounding_box(); _c[n] = m.translate((-(b[0]+b[3])/2, -(b[1]+b[4])/2, 0))
    return _c[n]
def mask(m, a, gap=2):
    t = to_tm(m.rotate((0, 0, a))); b = t.bounds; nx, ny = [int(np.ceil((b[1][i]-b[0][i])/G))+1+2*gap for i in (0, 1)]; g = np.zeros((nx, ny), bool)
    from PIL import Image, ImageDraw
    im = Image.new('1', (nx, ny)); d = ImageDraw.Draw(im); v = (t.vertices[:, :2]-b[0][:2])/G+gap
    for f in t.faces: d.polygon([tuple(p) for p in v[f]], fill=1, outline=1)
    g = np.array(im).T; return binary_dilation(g, iterations=gap), b[0][:2]-gap*G
def pack(items, edge=4):
    """greedy bottom-left on a 2 mm raster, biggest first; returns list of plates [(name, angle, x, y)]"""
    NX, NY = int(BX/G), int(BY/G); plates = []
    order = sorted(items, key=lambda n: -np.prod(to_tm(part(n)).extents[:2])); cache = {}
    for n in order:
        done = False
        for pl in plates+[None]:
            if pl is None: pl = dict(occ=np.zeros((NX, NY), bool), it=[]); e = edge//2; pl['occ'][:e] = pl['occ'][-e:] = True; pl['occ'][:, :e] = pl['occ'][:, -e:] = True; new = True
            else: new = False
            best = None
            for a in ((0, 90, 45, 180, 30, 60, 210) if n not in ('z_bucketlid',) else (0,)):
                if (n, a) not in cache: cache[n, a] = mask(part(n), a, 1)
                mk, off = cache[n, a]
                if mk.shape[0] > NX or mk.shape[1] > NY: continue
                cv = fftconvolve(pl['occ'].astype(float), mk[::-1, ::-1].astype(float), mode='valid') < .5
                w = np.argwhere(cv)
                if len(w): s = (w[:, 0]+w[:, 1]*1.02); k = s.argmin(); cand = (s[k], a, w[k])
                else: continue
                if best is None or cand[0] < best[0]: best = cand
            if best:
                _, a, (i, j) = best; mk, off = cache[n, a]; pl['occ'][i:i+mk.shape[0], j:j+mk.shape[1]] |= mk
                pl['it'].append((n, a, i*G-off[0], j*G-off[1])); done = True
                if new: plates.append(pl)
                break
            if new: break
        if not done and n == 'z_bucketlid': plates.append(dict(occ=np.ones((NX, NY), bool), it=[(n, 0, BX/2, BY/2)])); done = True
        assert done, n
    return [p['it'] for p in plates]
DARK = ('cup', 'plug', 'zip_cup', 'z_pot', 'cover', 'cover_service', 'tray', 'pipe_tray', 'root_basket')     # second colour goes on whole parts, so no swaps
GROUPS = lambda n: 'tpu' if 'TPU' in n else 'dark' if n in DARK else 'tier' if n in ('tier', 'z_3way', 'zip_3way_open') else 'cap' if n == 'cap' else 'light'
def centre(pl):
    """move a packed plate to the middle of the bed"""
    b = [to_tm(part(n).rotate((0, 0, a)).translate((x, y, 0))).bounds for n, a, x, y in pl]; lo = np.min([q[0] for q in b], 0); hi = np.max([q[1] for q in b], 0); dx, dy = BX/2-(lo[0]+hi[0])/2, BY/2-(lo[1]+hi[1])/2
    return [(n, a, float(x+dx), float(y+dy)) for n, a, x, y in pl]
if __name__ == '__main__':
    which = sys.argv[1:] or list('ABCDE'); W = os.environ.get('WORK', '/tmp/w/plates'); os.makedirs(W, exist_ok=True)
    for k in which:
        items = {}; layout = {}
        for n, q in SETS[k].items(): items.setdefault(GROUPS(n), []).extend([n]*q)
        for g, L in items.items():
            pls = [centre(pl) for pl in pack(L)]; seen = {}
            for pl in pls: seen.setdefault(json.dumps(sorted((n, a, round(x), round(y)) for n, a, x, y in pl)), []).append(pl)
            for i, (key, same) in enumerate(seen.items()):
                nm = f'{k}_{g}_{i+1}'; layout[nm] = dict(copies=len(same), items=same[0])
                to_tm(M.batch_boolean([part(n).rotate((0, 0, a)).translate((x, y, 0)) for n, a, x, y in same[0]], mf.OpType.Add)).export(f'{W}/{nm}.stl')
        json.dump(layout, open(f'{W}/{k}.json', 'w'), indent=0)
        for nm, v in layout.items(): c = {}; [c.__setitem__(p[0], c.get(p[0], 0)+1) for p in v['items']]; print(nm, 'x', v['copies'], c, flush=True)
