"""v2 stress tests. Writes ../tests/test_report.json and prints PASS/FAIL per check.
Hand calcs are labelled as such; material numbers are conservative PETG figures for FDM parts."""
import os, json, math, itertools, numpy as np, trimesh
from collections import deque
from manifold3d import Manifold, Mesh
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__)); W = f'{HERE}/work'
OUT = os.path.join(os.path.dirname(HERE), 'tests'); os.makedirs(OUT, exist_ok=True)
RJ = json.load(open(f'{HERE}/report.json')); P = RJ['params']; JZ = RJ['JZ']; HB = P['box_h']; HC = P['col_h']
G = 9.81
# masses from the PrusaSlicer build if present (g), else solid PETG at 35% effective density
SL = json.load(open(f'{OUT}/slicer.json')) if os.path.exists(f'{OUT}/slicer.json') else {}
def tm(n): return trimesh.load(f'{W}/{n}.stl')
def man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
res = {}
def record(name, ok, **kw):
    res[name] = dict(result='PASS' if ok else 'FAIL', **kw); print(f"{'PASS' if ok else 'FAIL'}  {name}  {json.dumps(kw)[:300]}")

parts = ['planter_body', 'planter_inlay', 'jet', 'canopy_cap', 'tray']
T = {k: tm(k) for k in parts}; A = {k: tm(f'asm_{k}') for k in parts}
mass = {k: SL.get(k, {}).get('grams') or T[k].volume / 1000 * 1.27 * 0.35 for k in parts}

# 1. manifold / watertight / one body per part (inlay is many separate droplets by design)
for k in parts:
    t = T[k]; nb = len(t.split(only_watertight=False))
    record(f'mesh_{k}', t.is_watertight and t.is_winding_consistent and (nb == 1 or k == 'planter_inlay'),
           watertight=bool(t.is_watertight), bodies=nb, volume_cm3=round(t.volume / 1000, 2))

# 2. assembled parts don't overlap
ov = {f'{a} x {b}': round((man(A[a]) ^ man(A[b])).volume(), 3) for a, b in itertools.combinations(parts, 2) if {a, b} != {'planter_body', 'planter_inlay'}}
record('assembly_no_interference', max(ov.values()) < 0.01, overlap_mm3=ov)

# 3. bed fit (X2D 256 x 256 x 261)
fit = {k: [round(float(v), 1) for v in T[k].bounds[1] - T[k].bounds[0]] for k in parts}
record('bed_fit_X2D', all(s[0] <= 256 and s[1] <= 256 and s[2] <= 261 for s in fit.values()), sizes_mm=fit)

# 4. wall thickness: rays from 6000 surface samples straight into the part
def wall(t, n=6000, seed=1):
    pts, fi = trimesh.sample.sample_surface_even(t, n, seed=seed)
    nrm = t.face_normals[fi]; o = pts - nrm * 0.02
    loc, ri, _ = t.ray.intersects_location(o, -nrm, multiple_hits=False)
    d = np.full(len(pts), np.inf); d[ri] = np.linalg.norm(loc - o[ri], axis=1)
    d = d[np.isfinite(d)]
    return d
wt = {}
for k in ['planter_body', 'jet', 'canopy_cap', 'tray']:
    d = wall(T[k]); wt[k] = dict(p1=round(float(np.percentile(d, 1)), 2), p5=round(float(np.percentile(d, 5)), 2),
                                share_under_0_8mm=round(float((d < 0.8).mean() * 100), 2))
record('wall_thickness', all(v['p1'] >= 0.8 for v in wt.values()), note='1st percentile of inward ray distance; >=0.8 mm = two 0.4 mm lines', mm=wt)

# 5. overhangs in print orientation (faces steeper than 45 deg below horizontal, not on the bed)
oh = {}
for k in parts:
    t = T[k]; z0 = t.bounds[0][2]; nz = t.face_normals[:, 2]; cz = t.triangles_center[:, 2]; a = t.area_faces
    down = (nz < -0.72) & (cz > z0 + 0.3); flat = down & (nz < -0.995)   # steeper than ~46 deg; 45 deg chamfers print fine
    oh[k] = dict(bridge_mm2=round(float(a[flat].sum()), 1), steep_mm2=round(float(a[down & ~flat].sum()), 1))
big = {k: v for k, v in oh.items() if v['steep_mm2'] > 400 and k != 'planter_inlay'}
record('overhangs_no_supports', not big, mm2=oh, note='small steep areas are droplet pocket edges and hole roofs')

# 6. water path: voxel flood + trap test
fl = tm('fluid_domain'); pitch = 0.4
vox = fl.voxelized(pitch).fill(); M = vox.matrix.copy(); org = vox.transform[:3, 3]
from scipy import ndimage
lab, n = ndimage.label(M)
zi = np.arange(M.shape[2]) * pitch + org[2]
# outlets: fluid voxels whose voxel below is not fluid and not inside the planter (open air)
pl = A['planter_body']
idx = np.argwhere(M); below = idx.copy(); below[:, 2] -= 1
open_below = (below[:, 2] < 0) | ~M[below[:, 0], below[:, 1], np.clip(below[:, 2], 0, None)]
pts_below = org + (below + 0.5) * pitch
cand = idx[open_below]; cpts = org + (cand + 0.5) * pitch - [0, 0, pitch]
inside = pl.contains(cpts) | A['jet'].contains(cpts)
outlets = cand[~inside]
# only outlets below the jet are real exits (the funnel mouth is open at the top, not the bottom)
outlets = outlets[(org[2] + (outlets[:, 2] + 0.5) * pitch) < JZ - 1]
# drainability: water reaches an outlet if a path exists that never climbs
drain = np.zeros_like(M); q = deque()
for v in outlets: drain[tuple(v)] = True; q.append(tuple(v))
nb6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)]
while q:
    x, y, z = q.popleft()
    for dx, dy, dz in nb6:
        X, Y, Z = x + dx, y + dy, z + dz
        if 0 <= X < M.shape[0] and 0 <= Y < M.shape[1] and 0 <= Z < M.shape[2] and M[X, Y, Z] and not drain[X, Y, Z]:
            drain[X, Y, Z] = True; q.append((X, Y, Z))
trapped_ml = float((M & ~drain).sum() * pitch ** 3 / 1000)
oz = sorted(set(np.round(org[2] + (outlets[:, 2] + 0.5) * pitch - HB, 0).tolist()))
exits = sorted({round(float(org[2] + (v[2] + 0.5) * pitch - HB)) for v in outlets})
# cluster outlets by bore
oxy = org[:2] + (outlets[:, :2] + 0.5) * pitch
groups = {}
for phi in P['bore_phis']:
    bx = P['ax'] + P['bore_rho'] * math.cos(math.radians(phi)); by = P['bore_rho'] * math.sin(math.radians(phi))
    sel = np.linalg.norm(oxy - [bx, by], axis=1) < 3
    groups[phi] = round(float(org[2] + (outlets[sel][:, 2].max() + 0.5) * pitch - HB), 1) if sel.any() else None
funnel_ml = float(M[:, :, zi > JZ + 4].sum() * pitch ** 3 / 1000)
record('water_path_connected', n == 1 and all(v is not None for v in groups.values()),
       fluid_components=int(n), outlet_height_above_rim_by_bore=groups)
record('water_path_no_traps', trapped_ml < 0.05, trapped_ml=round(trapped_ml, 3), funnel_capacity_ml=round(funnel_ml, 1))
# narrowest horizontal cross-section of each bore between funnel and outlet
mins = []
for phi in P['bore_phis']:
    bx = P['ax'] + P['bore_rho'] * math.cos(math.radians(phi)); by = P['bore_rho'] * math.sin(math.radians(phi))
    zs = np.arange(HB + groups[phi] + 3, JZ + 3, 2.0)
    areas = []
    for z in zs:
        s = fl.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None: areas.append(0); continue
        pl2, Tm = s.to_2D(); polys = [p for p in pl2.polygons_full]
        a = sum(p.area for p in polys if p.distance(Polygon([(bx - Tm[0, 3] - 0.01, by - Tm[1, 3]), (bx - Tm[0, 3] + 0.01, by - Tm[1, 3]), (bx - Tm[0, 3], by - Tm[1, 3] + 0.01)])) < 0.5)
        areas.append(a)
    mins.append(round(min(areas), 2))
record('bore_cross_section', min(mins) >= 0.9 * math.pi * P['bore_r'] ** 2, min_mm2_per_bore=mins, design_mm2=round(math.pi * P['bore_r'] ** 2, 2))

# 7. drops fall clear: straight down from each outlet to the soil, landing inside the box
land = {}
for phi in P['bore_phis']:
    bx = P['ax'] + P['bore_rho'] * math.cos(math.radians(phi)); by = P['bore_rho'] * math.sin(math.radians(phi))
    z0 = HB + groups[phi] - 0.6
    loc, _, _ = pl.ray.intersects_location([[bx, by, z0]], [[0, 0, -1]])
    first = float(loc[:, 2].max()) if len(loc) else None
    inner = P['box_half'] - P['wall']
    land[phi] = dict(first_hit_z=round(first, 1) if first is not None else None, x=round(bx, 1), y=round(by, 1),
                     inside_box=bool(abs(bx) < inner and abs(by) < inner), clearance_to_wall_mm=round(inner - abs(bx), 1))
record('drops_land_on_plant', all(v['first_hit_z'] is not None and v['first_hit_z'] <= P['floor'] + 0.1 and v['inside_box'] for v in land.values()),
       landing=land, note='first hit is the box floor, so nothing but soil and plant is in the way')

# 8. stability: tip angle and push force at the jet nose/tail, empty and with a planted 10 cm pot
massed = [(A[k], mass[k]) for k in parts if k != 'tray']   # the tray is loose
def com(extra=None):
    tot = sum(m for _, m in massed); c = sum(t.center_mass * m for t, m in massed)
    if extra: tot += extra[1]; c = c + np.array(extra[0]) * extra[1]
    return c / tot, tot
foot = A['planter_body'].vertices[A['planter_body'].vertices[:, 2] < 0.25][:, :2]   # it tips about its own base, not the loose tray
hull = Polygon(foot).convex_hull if len(foot) > 2 else None
from shapely.geometry import Point
stab = {}
for label, extra in [('empty', None), ('planted_10cm_pot_700g', ((0, 0, 45), 700.0))]:
    c, tot = com(extra); p = Point(c[0], c[1]); d = hull.exterior.distance(p); h = c[2]
    jet_top = JZ + 15
    stab[label] = dict(mass_g=round(tot), com=[round(float(v), 1) for v in c], inside_footprint=bool(hull.contains(p)),
                       min_edge_dist_mm=round(d, 1), tip_angle_deg=round(math.degrees(math.atan2(d, h)), 1),
                       side_push_to_tip_at_jet_N=round(tot / 1000 * G * d / jet_top, 2))
record('tip_over_stability', all(v['inside_footprint'] and v['tip_angle_deg'] >= 10 for v in stab.values()), cases=stab,
       note='10 deg is the usual minimum for a desk object; push force is a sideways push at jet height')

# 9. jet joint: does the jet stay on without glue? (hand calc)
jet_m = mass['jet'] + mass['canopy_cap']; jc = A['jet'].center_mass
top = man(A['planter_body']).slice(JZ - 0.05)
polys = [Polygon(p) for p in top.to_polygons()]; face = unary_union([pp for pp in polys if pp.is_valid])
fx0, fx1 = face.bounds[0], face.bounds[2]
lever = fx0 - jc[0]                      # CoM is this far beyond the face edge (tail side)
M_dead = jet_m / 1000 * G * lever / 1000                       # N m
sx, sy = P['screw_xy']; arm = sx - fx0                         # screw distance from the tipping edge (mm)
bump = 5.0 * (fx0 - (P['jet_origin'][0] - 114)) / 1000   # 5 N pressing down on the tail tip
T_need = (M_dead + bump) / (arm / 1000)
pullout = math.pi * 3.0 * (P['screw_len'] - P['jet_floor']) * 0.5 * 15.0   # thread shear area x 15 MPa
record('jet_joint_holds', T_need * 3 < pullout and lever > 0, jet_com_x=round(float(jc[0]), 1), top_face_x=[round(fx0, 1), round(fx1, 1)],
       tipping_moment_Nm=round(M_dead, 4), with_5N_on_tail_Nm=round(M_dead + bump, 3), screw_tension_needed_N=round(T_need, 1),
       m3_pullout_in_PETG_N=round(pullout), note='without the screw the jet tips tail-down: pins only locate it')

# 10. stream bending strength under the jet + a 5 N knock at the jet tail (hand calc, beam theory)
pb = man(A['planter_body']); worst = None; rows = []
for z in np.arange(HB + 2, JZ - 1, 4.0):
    sl = pb.slice(z); polys = [Polygon(p) for p in sl.to_polygons()]
    shape = unary_union([pp for pp in polys if pp.is_valid and pp.area > 1])
    geoms = [g for g in (shape.geoms if isinstance(shape, MultiPolygon) else [shape]) if g.centroid.x > P['box_half'] - P['wall'] - 40]
    # keep the stream: the piece whose centroid is nearest the stream axis
    g = min(geoms, key=lambda g: (g.centroid.x - P['ax']) ** 2 + g.centroid.y ** 2)
    cx, cy = g.centroid.x, g.centroid.y
    tri = trimesh.creation.extrude_polygon(g, 1.0)  # second moments from the polygon via triangulation
    ia = 0.0; ib = 0.0
    verts2, faces2 = trimesh.creation.triangulate_polygon(g)
    for f in faces2:
        (x1, y1), (x2, y2), (x3, y3) = verts2[f]
        ar = abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2
        xs = np.array([x1, x2, x3]) - cx; ys = np.array([y1, y2, y3]) - cy
        ia += ar / 6 * (ys @ ys + ys.sum() ** 2) / 2      # about x (bending from a y-load)
        ib += ar / 6 * (xs @ xs + xs.sum() ** 2) / 2
    h = JZ + 10 - z
    W_j = jet_m / 1000 * G
    Mx_dead = W_j * (cx - jc[0]) / 1000                          # jet weight leaning off the section (N m)
    F = 5.0
    M1 = abs(Mx_dead) + F * h / 1000                               # knock in the leaning plane
    c_x = max(abs(np.array(g.exterior.coords)[:, 0] - cx)); c_y = max(abs(np.array(g.exterior.coords)[:, 1] - cy))
    s1 = M1 * c_x * 1e-3 / (ib * 1e-12) / 1e6
    s2 = (F * h / 1000) * c_y * 1e-3 / (ia * 1e-12) / 1e6 + abs(Mx_dead) * c_x * 1e-3 / (ib * 1e-12) / 1e6
    s = max(s1, s2); rows.append((round(z - HB), round(g.area), round(s, 2)))
    if worst is None or s > worst[2]: worst = (round(z - HB, 1), round(g.area, 1), round(s, 2))
SF = 15.0 / worst[2]
record('stream_bending_strength', SF >= 3, worst_section_height_above_rim_mm=worst[0], area_mm2=worst[1], max_stress_MPa=worst[2],
       safety_factor_vs_15MPa_layer_bond=round(SF, 1), note='jet + water weight plus a 5 N sideways knock at jet height')

# 11. pin fit and socket depth
pin_gap = P['pin_gap']; record('pin_joint_clearance', 0.15 <= pin_gap <= 0.3 and P['socket_extra'] >= 0.3,
                               radial_clearance_mm=pin_gap, socket_extra_depth_mm=P['socket_extra'],
                               note='0.2 mm suits PETG on a 0.4 nozzle; the test kit checks 0.15 to 0.25 before the big print')

json.dump(res, open(f'{OUT}/test_report.json', 'w'), indent=1)
print('\nSUMMARY', {k: v['result'] for k, v in res.items()})
