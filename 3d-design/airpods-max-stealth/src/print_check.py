"""Print-readiness check without a slicer (Bambu Studio can't run on this cloud machine):
layer-by-layer slicing at 0.12 mm, thin-feature check, overhang/support areas, bed fit, mass estimate,
and measured pocket size. Then writes the X2D plates as 3MF. Run: /opt/3d/venv/bin/python print_check.py"""
import json, os, numpy as np, trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); STL = os.path.join(OUT, 'stl')
P = json.load(open(os.path.join(HERE, 'params.json')))
BED, BED_H, LAYER, NOZ = 256.0, 261.0, 0.12, 0.4
rep = {}


def layers(m, h=LAYER):
    zs = np.arange(h / 2, m.bounds[1, 2], h)
    secs = m.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=zs)
    out = []
    for z, s in zip(zs, secs):
        if s is None: out.append((z, None)); continue
        out.append((z, unary_union([Polygon(p.exterior, p.interiors) for p in s.polygons_full])))
    return out


def check(path):
    m = trimesh.load(path)
    r = dict(file=os.path.basename(path), size_mm=np.round(m.extents, 1).tolist(), watertight=bool(m.is_watertight),
             winding_ok=bool(m.is_winding_consistent), volume_cm3=round(m.volume / 1000, 2))
    L = layers(m)
    empty = [round(z, 2) for z, g in L if g is None or g.is_empty]
    invalid = [round(z, 2) for z, g in L if g is not None and not g.is_valid]
    # thin features: anything that vanishes under a half-nozzle inward offset can't be extruded as a line
    thin = []
    for z, g in L:
        if g is None or g.is_empty: continue
        lost = g.area - g.buffer(-NOZ / 2).buffer(NOZ / 2).area
        if lost > 0.5: thin.append((round(z, 2), round(lost, 2)))
    # print time & mass estimate: 3 walls + 4 top/bottom-ish solid, 15% gyroid elsewhere
    vol_walls = vol_inf = 0.0
    for z, g in L:
        if g is None or g.is_empty: continue
        per = g.length; a = g.area
        w = min(a, per * 3 * 0.42); vol_walls += w * LAYER; vol_inf += max(a - w, 0) * LAYER * 0.15
    grams = (vol_walls + vol_inf) / 1000 * 1.24
    # overhangs: faces pointing down steeper than 45 deg, not on the bed
    n = m.face_normals; c = m.triangles_center
    down = (n[:, 2] < -np.cos(np.radians(45))) & (c[:, 2] > 0.2)
    r.update(layers=len(L), empty_layers=empty[:5], invalid_layers=invalid[:5],
             thin_feature_layers=len(thin), thin_examples=thin[:4],
             support_area_cm2=round(m.area_faces[down].sum() / 100, 1),
             support_zones_z_mm=sorted(set(np.round(c[down][:, 2], 0).tolist()))[:12],
             est_filament_g=round(grams, 1))
    return m, r, L


for side in ('left', 'right'):
    m, r, L = check(os.path.join(STL, f'AirPodsMax_stealth_cover_{side}.stl'))
    # measure the pocket on the layer 2 mm below the cup face (cup face = z skirt)
    zc = P['skirt'] - 0.8
    g = min(L, key=lambda t: abs(t[0] - zc))[1]
    holes = [Polygon(i) for p in getattr(g, 'geoms', [g]) for i in p.interiors]
    if holes:
        hb = max(holes, key=lambda h: h.area).bounds
        r['pocket_0p8mm_below_cupface_mm'] = [round(hb[2] - hb[0], 2), round(hb[3] - hb[1], 2)]
        r['pocket_target_mm'] = [round(P['cup_w'] + 2 * P['clearance'], 2), round(P['cup_h'] + 2 * P['clearance'], 2)]
    # clip thickness near the tip
    gt = min(L, key=lambda t: abs(t[0] - 5.0))[1]
    clips = [round(p.bounds[2] - p.bounds[0], 2) for p in getattr(gt, 'geoms', [gt])]
    r['clip_x_extent_at_z5_mm'] = clips
    rep[side] = r
_, rg, _ = check(os.path.join(STL, 'AirPodsMax_fit_gauge_rings_x3.stl'))
rep['gauge'] = rg

# ---------- 3MF plates for the X2D (main nozzle area 256 x 256) ----------
def plate(meshes, name, gap=8.0):
    sc = trimesh.Scene(); total = sum(mm.extents[0] for mm in meshes) + gap * (len(meshes) - 1)
    x = BED / 2 - total / 2; fit = True
    for i, mm in enumerate(meshes):
        q = mm.copy(); bb = q.bounds
        q.apply_translation([x - bb[0, 0], BED / 2 - (bb[0, 1] + bb[1, 1]) / 2, -bb[0, 2]])
        fit &= bool(q.bounds[0, 0] >= 0 and q.bounds[1, 0] <= BED and q.bounds[0, 1] >= 0 and q.bounds[1, 1] <= BED and q.bounds[1, 2] <= BED_H)
        sc.add_geometry(q, node_name=f'{name}_{i}', geom_name=f'{name}_{i}'); x += mm.extents[0] + gap
    sc.export(os.path.join(OUT, name + '.3mf'))
    return fit
L_ = trimesh.load(os.path.join(STL, 'AirPodsMax_stealth_cover_left.stl'))
R_ = trimesh.load(os.path.join(STL, 'AirPodsMax_stealth_cover_right.stl'))
G_ = trimesh.load(os.path.join(STL, 'AirPodsMax_fit_gauge_rings_x3.stl'))
rep['plate_covers_fits_bed'] = plate([L_, R_], 'AirPodsMax_stealth_covers_X2D_plate')
rep['plate_gauge_fits_bed'] = plate([G_], 'AirPodsMax_fit_gauge_X2D_plate')
json.dump(rep, open(os.path.join(HERE, 'print_check.json'), 'w'), indent=1)
print(json.dumps(rep, indent=1))
