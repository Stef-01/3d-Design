"""v4 (minimal): no cover shell. The jet floats on the cup, held by one slim strap that runs across the
cup face and wraps over its front and back edges into two thin clips. Most of the aluminium cup stays bare.
- Strap: 10 mm wide, 1.4 mm over the face, 1.2 mm clips, printed ON ITS SIDE: no supports, and the clip
  bending runs along the layers (the strong direction).
- Jet: v3's jet, a little lower, printed belly-down with no supports. A 0.5 mm channel in its belly drops
  over the strap so it self-locates; glue it there.
Run: /opt/3d/venv/bin/python build_v4.py"""
import os, sys, json, numpy as np, trimesh, manifold3d as mf

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
ROOT = os.path.dirname(OUT)
sys.path.insert(0, os.path.join(ROOT, 'v3_sleek', 'src'))
import build_v3 as v3
v1 = v3.v1
a, b, C, R = v1.a, v1.b, v1.C, v1.R
SKIRT, BEAD = v3.SKIRT, v3.BEAD_FROM_TIP
GRIP, T_CLIP = 0.3, 1.2   # in-layer clip bending allows a firmer grip than v3
STRAP_W, STRAP_T = 10.0, 1.4
CHANNEL_D, CHANNEL_GAP = 0.5, 0.15
JZ4 = 1.0               # jet height scale (v3 used 1.10)


def strap():
    outer = mf.Manifold.batch_hull([
        v1.cup_xs(C + T_CLIP).extrude(SKIRT - 1.0).translate((0, 0, -SKIRT)),
        v1.cup_xs(C + T_CLIP - 1.2).extrude(0.01).translate((0, 0, STRAP_T - 0.01))])   # chamfered shoulder over the edge
    pocket = v1.cup_xs(C).extrude(SKIRT + 2).translate((0, 0, -SKIRT - 1 - 3))
    lead = mf.Manifold.batch_hull([v1.cup_xs(C).extrude(0.01).translate((0, 0, -3)),
                                   v1.cup_xs(C - v1.P['roundover']).extrude(0.01).translate((0, 0, -0.01))])
    band = mf.Manifold.cube((v1.W + 40, STRAP_W, 60)).translate((-(v1.W + 40) / 2, -STRAP_W / 2, -SKIRT - 10))
    s = (outer - pocket - lead) ^ band
    # grip beads near the clip tips, pressing GRIP mm into the cup sides
    for sgn in (1, -1):
        cyl = mf.Manifold.cylinder(STRAP_W, 0.9, 0.9, 24).rotate((90, 0, 0)).translate((a - GRIP + 0.9, STRAP_W / 2, -SKIRT + BEAD))
        pad = mf.Manifold.cube((0.1, STRAP_W, 1.8)).translate((a + C + 0.2, -STRAP_W / 2, -SKIRT + BEAD - 0.9))
        bead = mf.Manifold.batch_hull([cyl, pad])
        s = s + (bead if sgn > 0 else bead.mirror((1, 0, 0)))
    return s


def jet_on_strap():
    """v3 jet, placed as before, belly resting on the strap with a locating channel."""
    J = v3.jet().scale((1, 1, JZ4)).rotate((0, 0, 68.0)).translate((0.0, -0.20 * b, 0))
    belly_z = STRAP_T - CHANNEL_D
    J = J.translate((0, 0, belly_z))
    w = STRAP_W + 2 * CHANNEL_GAP
    chan = mf.Manifold.cube((v1.W + 80, w, CHANNEL_D + 1.0)).translate((-(v1.W + 80) / 2, -w / 2, belly_z - 1.0))
    return J - chan


def to_tm(M): return v1.to_tm(M)


if __name__ == '__main__':
    S_ = os.path.join(OUT, 'stl'); os.makedirs(S_, exist_ok=True)
    rep = {}
    st, jt = strap(), jet_on_strap()
    # assembled, as worn (cup face at z = 0), for renders and checks
    to_tm(st).export(os.path.join(HERE, 'assembled_strap.stl'))
    to_tm(jt).export(os.path.join(HERE, 'assembled_jet.stl'))
    # print orientation: strap on its side (band face on the bed), jet on its belly
    sp = to_tm(st.rotate((90, 0, 0))); sp.apply_translation([0, 0, -sp.bounds[0, 2]])
    sp.export(os.path.join(S_, 'AirPodsMax_v4_strap_print_on_side.stl'))
    jp = to_tm(jt); jp.apply_translation([0, 0, -jp.bounds[0, 2]])
    jp.export(os.path.join(S_, 'AirPodsMax_v4_jet_left.stl'))
    jr = to_tm(jt.mirror((1, 0, 0))); jr.apply_translation([0, 0, -jr.bounds[0, 2]])
    jr.export(os.path.join(S_, 'AirPodsMax_v4_jet_right.stl'))
    for k, m in [('strap', sp), ('jet_left', jp), ('jet_right', jr)]:
        rep[k] = dict(size_mm=np.round(m.extents, 1).tolist(), watertight=bool(m.is_watertight),
                      bodies=len(m.split(only_watertight=False)), volume_cm3=round(m.volume / 1000, 2))
    # footprint on the cup face: how much of the cup the parts cover, seen face-on
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    def plan(m):
        sec = m.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=[0.3])[0]
        return unary_union([Polygon(p) for p in sec.polygons_full]) if sec is not None else Polygon()
    cup = Polygon(np.asarray(v1.cup_xs(0).to_polygons()[0]))
    touch = plan(to_tm(st)).intersection(cup)
    rep['strap_touches_cup_face_pct'] = round(100 * touch.area / cup.area, 1)
    ja = to_tm(jt); edge_y = b + C + T_CLIP; edge_x = a + C + T_CLIP
    rep['tail_past_bottom_edge_mm'] = round(float(-ja.bounds[0, 1] - edge_y), 1)
    rep['jet_height_above_cup_mm'] = round(float(ja.bounds[1, 2]), 1)
    rep['jet_gap_over_cup_face_mm'] = round(STRAP_T - CHANNEL_D, 1)
    json.dump(rep, open(os.path.join(HERE, 'report.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))
