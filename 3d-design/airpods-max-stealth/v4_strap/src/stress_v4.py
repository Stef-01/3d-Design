"""v4 stress checks (beam theory, conservative FDM strengths, 20 N knock). Pass = safety factor >= 2.
The strap prints on its side, so its clips bend ALONG the layers (45 MPa), unlike v1-v3's upright clips."""
import os, sys, json, numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union, triangulate
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_v4 as v4
v1 = v4.v1
MAT = {'PLA': dict(E=3500, along=45), 'PETG': dict(E=2100, along=45)}
KNOCK = 20.0
out = {}
arm = (v4.SKIRT - 1.5) - v4.BEAD; t = v4.T_CLIP; w = v4.STRAP_W; d = v4.GRIP
for m, p in MAT.items():
    eps = 3 * t * d / (2 * arm ** 2); sig = p['E'] * eps
    out[f'clip_{m}'] = dict(arm_mm=round(arm, 1), grip_mm=d, stress_MPa=round(sig, 1), safety=round(p['along'] / sig, 2),
                            hold_force_per_clip_N=round(3 * p['E'] * (w * t ** 3 / 12) * d / arm ** 3, 1),
                            pass_=bool(p['along'] / sig >= 2))
# strap over the face, bent by the jet's knock: section 10 x 1.4
I = w * v4.STRAP_T ** 3 / 12
# glue joint: channel floor + walls where the jet crosses the strap
J = v1.to_tm(v4.jet_on_strap())
sec = J.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=[v4.STRAP_T - v4.CHANNEL_D + 0.55])[0]
belly = unary_union([Polygon(p) for p in sec.polygons_full])
patch = belly.intersection(box(-200, -v4.STRAP_W / 2, 200, v4.STRAP_W / 2))
tail_tip = -J.bounds[0, 1]
lever = tail_tip - v4.STRAP_W / 2
cy = patch.centroid.y
Ig = sum(tr.area * (lambda y: (y[0]**2 + y[1]**2 + y[2]**2 + y[0]*y[1] + y[1]*y[2] + y[0]*y[2]) / 6)(np.array(tr.exterior.coords)[:3, 1] - cy)
         for tr in triangulate(patch) if tr.centroid.within(patch.buffer(1e-6)))
c = max(patch.bounds[3] - cy, cy - patch.bounds[1])
peel = KNOCK * lever * c / Ig
out['glue_joint'] = dict(glue_area_mm2=round(patch.area, 0), lever_mm=round(lever, 1), peel_stress_MPa=round(peel, 2),
                         safety_vs_3MPa_CA=round(3 / peel, 1), pass_=bool(3 / peel >= 2))
# the strap itself resisting the same knock as a twist: treat as two clip-ends sharing the moment through friction
mom = KNOCK * lever
fric = 0.3 * 2 * out['clip_PLA']['hold_force_per_clip_N'] * (v1.W / 2)
out['knock_rotates_mount'] = dict(knock_moment_Nmm=round(mom, 0), friction_moment_PLA_Nmm=round(fric, 0),
    note='a hard knock on the tail can twist the strap on the cup before anything breaks; that is the safe failure')
json.dump(out, open(os.path.join(HERE, 'stress_report.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
