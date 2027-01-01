"""Small test kit to print before the 8-hour planter: pin/screw fit gauge and a real drip section.
Run after build.py: /opt/3d/venv/bin/python test_kit.py  -> ../test-kit/*.stl"""
import os, json, math, numpy as np, trimesh
from manifold3d import Manifold, CrossSection, JoinType, OpType, Mesh

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), 'test-kit'); os.makedirs(OUT, exist_ok=True)
RJ = json.load(open(f'{HERE}/report.json')); P = RJ['params']; HB = P['box_h']; JZ = RJ['JZ']
add = lambda ms: Manifold.batch_boolean(ms, OpType.Add)
def prism(cs, z0, z1): return Manifold.extrude(cs, z1 - z0).translate((0, 0, z0))
def save(m, name):
    mm = m.to_mesh(); t = trimesh.Trimesh(mm.vert_properties[:, :3], mm.tri_verts, process=True)
    t.export(f'{OUT}/{name}.stl'); return t
def man(t): return Manifold(Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))

(x1, y1, r1), (x2, y2, r2) = P['pin_big'], P['pin_small']; sx, sy = P['screw_xy']
cx, cy = (x1 + x2 + sx) / 3, (y1 + y2 + sy) / 3
def pins(grow=0.0):
    return CrossSection.circle(r1 + grow, 64).translate((x1 - cx, y1 - cy)) + CrossSection.circle(r2 + grow, 64).translate((x2 - cx, y2 - cy))
plate = CrossSection.square((22, 40), center=True).offset(3, JoinType.Round, quality=64)

# male: same pins and M3 pilot as the top of the stream
TH = P['screw_len'] - P['jet_floor'] + 4.0
male = prism(plate, 0, TH) + prism(pins(), TH, TH + P['pin_h'])
male = male - Manifold.cylinder(TH, P['pilot_r'], quality=32).translate((sx - cx, sy - cy, TH + P['pin_h'] - (P['screw_len'] - P['jet_floor'] + 2.0)))
save(male, 'kit_A_pins_male')

# female: five sockets plates, clearance 0.10 to 0.30 mm, printed socket-down like the jet; notches = 1..5
outs = []
for i, g in enumerate([0.15, 0.20, 0.25]):
    f = prism(plate, 0, P['jet_floor'] + 2.0)
    f = f - prism(pins(g), -1, P['pin_h'] + P['socket_extra'])
    f = f - Manifold.cylinder(20, P['screw_clear_r'], quality=32).translate((sx - cx, sy - cy, -1))
    for k in range(i + 1):
        f = f - Manifold.cube((1.6, 3, 20)).rotate((0, 0, 45)).translate((-10 + k * 4.0, 23.0 - 0.6, -1))
    outs.append(f.translate((i * 32.0, 0, 0)))
save(add(outs), 'kit_B_sockets_0p15_0p20_0p25')

# drip section: 50 mm of the real stream (all three outlets) with a small cup on top
pb = man(trimesh.load(f'{HERE}/work/asm_planter_body.stl'))
z0, z1 = HB + 50.0, HB + 100.0
sec = pb ^ Manifold.cube((200, 200, z1 - z0)).translate((-100 + P['ax'], -100, z0))
top = pb.slice(z1 - 0.01)
cup = prism(top - top.offset(-2.4, JoinType.Round), z1 - 0.01, z1 + 14)
drip = (sec + cup).translate((-P['ax'], 0, -z0))
t = save(drip, 'kit_C_drip_section')
kit = dict(A=dict(size=[round(float(v), 1) for v in trimesh.load(f'{OUT}/kit_A_pins_male.stl').extents]),
           B=dict(clearances_mm=[0.15, 0.20, 0.25], notches='1 notch = 0.15, 2 = 0.20 (the planter), 3 = 0.25'),
           C=dict(size=[round(float(v), 1) for v in t.extents], watertight=bool(t.is_watertight), cup_ml=round(float(top.offset(-2.4).area()) * 14 / 1000, 1)))
json.dump(kit, open(f'{OUT}/kit.json', 'w'), indent=1); print(kit)
