"""Jet rain planter v2. A faceted jet flies over a planter; pour water into the cockpit and it runs down
three bores inside a tapering, twisting stream, then drips out of the stream's underside onto the plant.

v2 changes (from v1 stress tests): box and stream are one print (v1's box/column pin joint could not hold
the leaning column); the jet joint adds one hidden M3 screw (v1's jet tipped tail-down on its pins);
funnel ends in a cone so no water is trapped. Sleeker: tapered stream, flush inlaid droplets, chamfered
lifted base, blended stream foot, lower canopy and fan, no surface clutter.
Run: /opt/3d/venv/bin/python build.py   (meshes -> ./work, report -> report.json)"""
import json, math, os
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, JoinType, OpType

HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{HERE}/work', exist_ok=True)
P = dict(
    box_half=55.0, box_h=100.0, wall=3.2, floor=3.2, box_r=12.0, base_chamfer=2.0, foot_blend=8.0,
    ax=55.0, col_r=32.0, col_taper=0.80, col_fillet=1.6, col_h=137.0, twist=180.0,
    bore_r=2.0, bore_rho=16.0, bore_phis=[155.0, 180.0, 205.0],
    jet_origin=[40.0, 0.0],
    pin_big=[47.0, 13.0, 4.0], pin_small=[47.0, -13.0, 3.0], pin_h=4.0, pin_gap=0.20, socket_extra=0.5,
    screw_xy=[49.0, 0.0], screw_clear_r=1.7, screw_head_r=3.3, screw_len=16.0, jet_floor=6.0, pilot_r=1.25,
    tray_clear=1.0, tray_wall=2.0, tray_h=12.0, tray_floor=2.0,
    inlay_depth=0.8,
)
SEG = 180
AX, R, HB, HC = P['ax'], P['col_r'], P['box_h'], P['col_h']
JX, JY = P['jet_origin']; JZ = HB + HC
add = lambda ms: Manifold.batch_boolean(ms, OpType.Add)

def rrect(hw, hh, r):
    return CrossSection.square((2 * (hw - r), 2 * (hh - r)), center=True).offset(r, JoinType.Round, quality=SEG)
def half_disc(r, fillet):
    sq = CrossSection.square((r + 1, 2 * r + 2)).translate((0, -r - 1))
    hd = CrossSection.circle(r, SEG) ^ sq
    return hd.offset(-fillet, JoinType.Round, quality=SEG).offset(fillet, JoinType.Round, quality=SEG)
def prism(cs, z0, z1): return Manifold.extrude(cs, z1 - z0).translate((0, 0, z0))
def polar(rho, phi): return (AX + rho * math.cos(math.radians(phi)), rho * math.sin(math.radians(phi)))
def bores(z0, z1, dx=0.0, dy=0.0):
    return add([Manifold.cylinder(z1 - z0, P['bore_r'], quality=48).translate((x - dx, y - dy, z0))
                for x, y in (polar(P['bore_rho'], p) for p in P['bore_phis'])])
def to_tri(m):
    mm = m.to_mesh(); return trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts, process=True)
def save(m, name):
    t = to_tri(m); t.export(f'{HERE}/work/{name}.stl'); return t
def pins_cs(grow=0.0):
    (x1, y1, r1), (x2, y2, r2) = P['pin_big'], P['pin_small']
    return CrossSection.circle(r1 + grow, 64).translate((x1, y1)) + CrossSection.circle(r2 + grow, 64).translate((x2, y2))

# ---------------- planter: box + blended stream foot + twisting tapered stream, one print ----------------
stub = half_disc(R, P['col_fillet']).translate((AX, 0))
box_cs = rrect(P['box_half'], P['box_half'], P['box_r'])
b = P['foot_blend']
foot = (box_cs + stub).offset(b, JoinType.Round, quality=SEG).offset(-b, JoinType.Round, quality=SEG)   # fillets the inside corners
c = P['base_chamfer']
def chamfered(cs, ch, z1, step=0.2):
    # 45 deg base chamfer built in 0.2 mm layers (a hull would fill the blended inside corners)
    n = max(1, round(ch / step)); out = [prism(cs, ch, z1)]
    for i in range(n):
        out.append(prism(cs.offset(-ch + ch * (i + 0.5) / n, JoinType.Round, quality=SEG), i * ch / n, (i + 1) * ch / n + 0.001))
    return add(out)
body = chamfered(foot, c, HB)
inner = rrect(P['box_half'] - P['wall'], P['box_half'] - P['wall'], P['box_r'] - P['wall'])
body = body - prism(inner, P['floor'], HB + 1)
hw = P['box_half'] - P['wall']; s = (hw + 1.0) / hw
body = body - (Manifold.extrude(inner, 1.01, scale_top=(s, s)).translate((0, 0, HB - 1.0)) - prism(stub, HB - 2, HB + 1))
for x, y in [(0, 0), (28, 28), (-28, 28), (28, -28), (-28, -28)]:
    body = body - Manifold.cylinder(P['floor'] + 2, 3.5, quality=48).translate((x, y, -1))

cs = half_disc(R, P['col_fillet'])
def twisted(sec):
    return Manifold.extrude(sec, HC, n_divisions=int(HC * 2), twist_degrees=P['twist'],
                            scale_top=(P['col_taper'], P['col_taper'])).translate((AX, 0, HB))
stream = twisted(cs)
mid = stream.slice(HB + HC / 2).bounds(); SIGN = 1.0 if (mid[1] + mid[3]) / 2 > 0 else -1.0
planter_solid = body + stream
planter = planter_solid + prism(pins_cs(), JZ, JZ + P['pin_h'])
planter = planter - bores(HB - 5, JZ + P['pin_h'] + 2)

# hidden M3 screw: dropped in from the cockpit (under the canopy cap), through the jet floor into the stream top
sx, sy = P['screw_xy']
PILOT_DEPTH = P['screw_len'] - P['jet_floor'] + 2.0
planter = planter - Manifold.cylinder(PILOT_DEPTH + 1, P['pilot_r'], quality=32).translate((sx, sy, JZ - PILOT_DEPTH))

# flush inlaid rain droplets in four lanes that twist with the stream; they spread out toward the plant
def radius_at(zl): return R * (1 - (1 - P['col_taper']) * zl / HC)
def theta(zl): return SIGN * math.radians(P['twist'] * zl / HC)
rng = np.random.default_rng(11); placed = []
helix_lean = R * math.radians(P['twist']) / HC
for lane in [-50, -16, 18, 50]:
    zl = HC - 7 - rng.uniform(0, 7)
    gap = 6.0
    while zl > 12:
        a = 1.3 + 1.5 * (zl / HC)
        placed.append((zl, math.radians(lane + rng.uniform(-6, 6)), a))
        gap *= 1.22 + rng.uniform(0, 0.12)
        zl -= gap + 2.6 * a
drops = []
for zl, alpha, a in placed:
    psi = theta(zl) + alpha; rr = radius_at(zl)
    tail = np.array([0.0, SIGN * helix_lean, 1.0]); tail /= np.linalg.norm(tail)
    td = Manifold.batch_hull([Manifold.sphere(a, 40), Manifold.sphere(a * 0.18, 16).translate(tuple(tail * a * 2.6))])
    td = td.scale((1.2, 1.0, 1.0))
    cc, ss = math.cos(psi), math.sin(psi)
    drops.append(td.transform([[cc, -ss, 0, 0], [ss, cc, 0, 0], [0, 0, 1, 0]]).translate((AX + rr * cc, rr * ss, HB + zl)))
DROPS = add(drops)
shell_in = twisted(cs.offset(-P['inlay_depth'], JoinType.Round, quality=SEG))
inlay = ((DROPS ^ stream) - shell_in) ^ planter   # flush with the surface, 0.8 mm deep
planter_body = planter - inlay
planter_inlay = inlay

# ---------------- jet (own frame: cockpit at origin, flat underside z=0) ----------------
OUTL = [(82, 0), (-100, 80), (-80, 44), (-114, 20), (-98, 0), (-114, -20), (-80, -44), (-100, -80)]
planform = CrossSection([OUTL]); planform = planform if planform.area() > 0 else CrossSection([OUTL[::-1]])
EDGE = 2.6
pts = [(x, y, EDGE) for x, y in OUTL] + [(x, y, 0.0) for x, y in OUTL]
pts += [(66, 0, 6.0), (40, 0, 12.0), (10, 0, 18.0), (-25, 0, 20.5), (-65, 0, 19.5), (-98, 0, 13.0)]
for sgn in (1, -1):
    pts += [(25, 11 * sgn, 12.5), (-12, 22 * sgn, 15.0), (-58, 30 * sgn, 14.0), (-92, 28 * sgn, 9.5)]
jet = Manifold.hull_points(pts) ^ prism(planform, -1, 40)
jt = to_tri(jet)
def surf(x, y):
    loc, _, _ = jt.ray.intersects_location([[x, y, 80]], [[0, 0, -1]]); return float(loc[:, 2].max())

CANOPY = [(26, 0), (8, 12.5), (-16, 10), (-16, -10), (8, -12.5)]
can = CrossSection([CANOPY]); can = can if can.area() > 0 else CrossSection([CANOPY[::-1]])
FT = max(surf(x, y) for x, y in CANOPY + [(0, 0), (10, 0)]) + 0.8
jet = jet + Manifold.batch_hull([prism(can, 0, 0.01), prism(can.offset(-1.0, JoinType.Miter), FT - 0.01, FT)])

FX, FR = -44.0, 16.0
hz = max(surf(FX + FR * math.cos(t), FR * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48))
hz = max(hz, surf(FX, 0)) + 0.6
fan = Manifold.cylinder(hz - 0.6, FR + 0.6, quality=SEG) + Manifold.cylinder(0.6, FR + 0.6, FR, quality=SEG).translate((0, 0, hz - 0.6))
for r0 in (6.0, 11.0):
    fan = fan - (Manifold.cylinder(2, r0 + 0.7, quality=SEG) - Manifold.cylinder(2, r0, quality=SEG)).translate((0, 0, hz - 0.6))
jet = jet + fan.translate((FX, 0, 0))

IN1 = can.offset(-2.2, JoinType.Miter); IN2 = can.offset(-3.6, JoinType.Miter)
LEDGE = FT - 2.5
jet = jet - prism(IN1, LEDGE, 40)
cb = polar(P['bore_rho'], 180.0)
apex = Manifold.cylinder(0.01, 0.6, quality=16).translate((cb[0] - JX, cb[1] - JY, 3.0))
FUN = Manifold.batch_hull([prism(IN2, LEDGE - 0.01, LEDGE + 0.5), apex])
jet = jet - FUN
jet = jet - bores(-1, LEDGE, JX, JY)
jet = jet - prism(pins_cs(P['pin_gap']).translate((-JX, -JY)), -1, P['pin_h'] + P['socket_extra'])
lx, ly = sx - JX, sy - JY
jet = jet - Manifold.cylinder(P['jet_floor'] + 2, P['screw_clear_r'], quality=32).translate((lx, ly, -1))
jet = jet - Manifold.cylinder(LEDGE - P['jet_floor'] + 1, P['screw_head_r'], quality=48).translate((lx, ly, P['jet_floor']))
# drain from the screw-head pocket floor into the centre bore so nothing stands in it
jet = jet - Manifold.batch_hull([Manifold.sphere(1.2, 24).translate((lx, ly, P['jet_floor'] + 1.2)),
                                 Manifold.sphere(1.2, 24).translate((cb[0] - JX, cb[1] - JY, P['jet_floor'] - 0.6))])

CAPF = IN1.offset(-0.25, JoinType.Miter)
cap = prism(CAPF, 0, 2.5) + Manifold.batch_hull([prism(CAPF, 2.49, 2.5),
        Manifold.hull_points([(17, 0, 6.0), (-5, 0, 6.3), (-10, 4.0, 5.0), (-10, -4.0, 5.0), (5, 6.0, 5.3), (5, -6.0, 5.3)])])

# ---------------- drip tray ----------------
tin = foot.offset(P['tray_clear'], JoinType.Round, quality=SEG)
tout = tin.offset(P['tray_wall'], JoinType.Round, quality=SEG)
tray = chamfered(tout, 1.2, P['tray_h'])
tray = tray - prism(tin, P['tray_floor'], P['tray_h'] + 1)
for x, y in [(16, 16), (-16, 16), (16, -16), (-16, -16), (40, 0), (-40, 0), (0, 40), (0, -40), (72, 0)]:
    tray = tray + Manifold.cylinder(2.0, 3.5, quality=48).translate((x, y, P['tray_floor'] - 0.01))

# ---------------- export ----------------
parts = {'planter_body': save(planter_body, 'planter_body'), 'planter_inlay': save(planter_inlay, 'planter_inlay'),
         'jet': save(jet, 'jet'), 'canopy_cap': save(cap, 'canopy_cap'), 'tray': save(tray, 'tray')}
TRAY_Z = -(P['tray_floor'] + 2.0)
asm = {'planter_body': planter_body, 'planter_inlay': planter_inlay, 'jet': jet.translate((JX, JY, JZ)),
       'canopy_cap': cap.translate((JX, JY, JZ + LEDGE)), 'tray': tray.translate((0, 0, TRAY_Z))}
for k, m in asm.items(): save(m, f'asm_{k}')
for k, m in asm.items(): save(m.trim_by_plane((0, 1, 0), 0.0), f'cut_{k}')
fill = FUN - Manifold.cube((400, 400, 40)).translate((-200, -200, LEDGE - 3))
wat = (bores(HB - 5, JZ, 0, 0) ^ planter_solid) + (fill + bores(0, LEDGE - 3, JX, JY)).translate((JX, JY, JZ))
save(wat.trim_by_plane((0, 1, 0), -0.05), 'cut_water')
HEAD = Manifold.cylinder(LEDGE - P['jet_floor'], P['screw_head_r'] - 0.01, quality=48).translate((lx, ly, P['jet_floor'])) - \
       Manifold.cylinder(LEDGE, 2.75, quality=48).translate((lx, ly, P['jet_floor']))   # pocket minus an M3 socket head
DRAIN = Manifold.batch_hull([Manifold.sphere(1.19, 24).translate((lx, ly, P['jet_floor'] + 1.2)),
                             Manifold.sphere(1.19, 24).translate((cb[0] - JX, cb[1] - JY, P['jet_floor'] - 0.6))])
fluid = (FUN + HEAD + DRAIN + bores(-0.5, LEDGE, JX, JY)).translate((JX, JY, JZ)) + (bores(HB - 5, JZ + 0.5, 0, 0) ^ planter_solid)
save(fluid, 'fluid_domain')

rep = {k: dict(size_mm=[round(float(v), 1) for v in t.bounds[1] - t.bounds[0]], volume_cm3=round(t.volume / 1000, 2),
               watertight=bool(t.is_watertight), bodies=len(t.split(only_watertight=False)), tris=len(t.faces)) for k, t in parts.items()}
rep['_twist_sign'] = SIGN; rep['_drops'] = len(placed); rep['_FT'] = round(FT, 2); rep['_LEDGE'] = round(LEDGE, 2)
rep['_screw'] = dict(xy=[sx, sy], len=P['screw_len'], jet_floor=P['jet_floor'], pilot_depth_in_stream=round(PILOT_DEPTH, 1))
rep['_bore_exit_heights_mm_above_rim'] = [round(HC * ((phi - 90) if SIGN > 0 else (270 - phi)) / P['twist'], 1) for phi in P['bore_phis']]
json.dump(dict(params=P, report=rep, JZ=JZ, TRAY_Z=TRAY_Z, LEDGE=LEDGE), open(f'{HERE}/report.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
