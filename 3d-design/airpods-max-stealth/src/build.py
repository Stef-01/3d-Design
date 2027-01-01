"""AirPods Max ear-cup covers in a faceted stealth-jet style, made to be chrome painted.
Parametric: cup size lives in params.json. Run with /opt/3d/venv/bin/python build.py
Coordinates: x = front/back across the cup (+x = toward your face on the LEFT cup), y = up/down, z = outward.
z = 0 is the flat outer face of the aluminium ear cup."""
import json, os, sys, numpy as np, trimesh, manifold3d as mf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
P = json.load(open(os.path.join(HERE, 'params.json')))
W, H, R = P['cup_w'], P['cup_h'], P['cup_r']
C, WALL, DOME, RIDGE, SKIRT = P['clearance'], P['wall'], P['dome'], P['ridge'], P['skirt']
a, b = W / 2, H / 2
SEG = 96
Round = mf.JoinType.Round


def rrect(w, h, r):
    r = min(r, w / 2 - 0.01, h / 2 - 0.01)
    return mf.CrossSection.square((w - 2 * r, h - 2 * r), center=True).offset(r, Round, 2.0, SEG)


def cup_xs(off=0.0):
    """Cup outline grown by `off` mm (negative shrinks)."""
    return rrect(W + 2 * off, H + 2 * off, R + off)


def prism(pts, z0, z1):
    return mf.CrossSection([np.asarray(pts, float)]).extrude(z1 - z0).translate((0, 0, z0))


def faceted_outline(off, steps=2):
    """Rounded-rect outline swapped for flat facets that are tangent to it (circumscribed),
    so the wall is exactly `off` on the flats and never thinner at the corners."""
    rr = R + off
    hx, hy = a - R, b - R
    half = np.radians(90 / steps / 2)
    pts = []
    for cx, cy, a0 in [(hx, hy, 0), (-hx, hy, 90), (-hx, -hy, 180), (hx, -hy, 270)]:
        for j in range(steps):
            t = np.radians(a0) + (2 * j + 1) * half
            pts.append((cx + rr / np.cos(half) * np.cos(t), cy + rr / np.cos(half) * np.sin(t)))
    return np.array(pts)


def to_tm(M):
    g = M.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=True)


def build_cover():
    # ---------- outer hull: chine band + delta plateau + spine ridge ----------
    chine = faceted_outline(C + WALL, steps=2)
    CHINE_TOP = 1.0
    pts = [(x, y, z) for x, y in chine for z in (-SKIRT, CHINE_TOP)]
    # delta planform: sharp nose toward the front edge, wide swept shoulders, cropped tail
    plateau = [(0.74 * a, 0), (-0.18 * a, 0.60 * b), (-0.62 * a, 0.46 * b), (-0.70 * a, 0.16 * b),
               (-0.70 * a, -0.16 * b), (-0.62 * a, -0.46 * b), (-0.18 * a, -0.60 * b)]
    pts += [(x, y, DOME) for x, y in plateau]
    pts += [(0.50 * a, 0, RIDGE), (-0.58 * a, 0, RIDGE)]
    outer = mf.Manifold.hull_points(np.array(pts, float))

    # surface skin of a given vertical depth, used to cut recesses that follow the facets
    def skin(d):
        return outer - outer.translate((0, 0, -d))

    body = outer

    # ---------- hero motif: recessed turret disc with concentric ribs and a hex hub ----------
    dx, dr = -0.30 * a, 15.5
    floor = DOME - 1.0
    body = body - mf.Manifold.cylinder(30, dr, dr, SEG).translate((dx, 0, floor))
    rings = None
    for r0, r1 in [(6.4, 7.6), (9.4, 10.6), (12.4, 13.6)]:
        ring = mf.Manifold.cylinder(0.9, r1, r1, SEG) - mf.Manifold.cylinder(2, r0, r0, SEG).translate((0, 0, -0.5))
        rings = ring if rings is None else rings + ring
    hexhub = mf.Manifold.cylinder(1.3, 4.8, 4.8, 6).rotate((0, 0, 30))
    dimple = mf.Manifold.cylinder(1.0, 1.6, 1.6, 6).rotate((0, 0, 30)).translate((0, 0, 0.7))
    body = body + (rings + (hexhub - dimple)).translate((dx, 0, floor))

    # ---------- canopy: angular two-pane recess with a centre frame ----------
    canopy = [(0.56 * a, 0), (0.34 * a, 0.20 * b), (0.14 * a, 0.17 * b), (0.14 * a, -0.17 * b), (0.34 * a, -0.20 * b)]
    mullion = prism([(0.53 * a, -0.6), (0.53 * a, 0.6), (0.12 * a, 0.6), (0.12 * a, -0.6)], -5, 30)
    body = body - ((prism(canopy, -5, 30) - mullion) ^ skin(1.0))

    # ---------- intake vents: three slats each side, crossing from the top onto the side facets ----------
    vents = None
    for s in (1, -1):
        for k in range(3):
            y0 = s * (0.36 * b + 2.6 * k)
            slot = prism([(-0.16 * a, y0 - 0.6), (0.04 * a, y0 - 0.6), (0.04 * a, y0 + 0.6), (-0.16 * a, y0 + 0.6)], -5, 30)
            vents = slot if vents is None else vents + slot
    body = body - (vents ^ skin(1.0))

    # ---------- panel lines: leading-edge seams from the canopy corners out to the chine ----------
    def groove(p0, p1, w=0.9):
        p0, p1 = np.array(p0), np.array(p1)
        n = np.array([-(p1 - p0)[1], (p1 - p0)[0]]); n = n / np.linalg.norm(n) * w / 2
        return prism([p0 + n, p1 + n, p1 - n, p0 - n], -5, 30)
    seams = groove((0.34 * a, 0.20 * b + 1.2), (0.84 * a, 1.10 * b)) + groove((0.34 * a, -0.20 * b - 1.2), (0.84 * a, -1.10 * b))
    body = body - (seams ^ skin(0.6))

    # ---------- inside: cup pocket with a lead-in for the cup's rounded edge ----------
    pocket_lo = cup_xs(C).extrude(SKIRT + 2).translate((0, 0, -SKIRT - 1 - 3))
    pocket_top = mf.Manifold.batch_hull([cup_xs(C).extrude(0.01).translate((0, 0, -3)),
                                         cup_xs(C - P['roundover']).extrude(0.01).translate((0, 0, -0.01))])
    body = body - pocket_lo - pocket_top

    # ---------- skirt: keep only two flexing clips on the front and back edges ----------
    fw = P['finger_w']
    keep = mf.Manifold.cube((W + 40, fw, SKIRT + 5)).translate((-(W + 40) / 2, -fw / 2, -SKIRT - 4))
    xmid = mf.Manifold.cube((W - 2 * 6, H + 40, SKIRT + 5)).translate((-(W - 12) / 2, -(H + 40) / 2, -SKIRT - 4))
    keep = keep - xmid
    cutter = mf.Manifold.cube((W + 60, H + 60, SKIRT + 5)).translate((-(W + 60) / 2, -(H + 60) / 2, -SKIRT - 5 - 1.5))
    body = body - (cutter - keep)
    # thin the clips from the inside so they flex (outer chrome face untouched)
    thin_off = C + WALL - P['finger_t']
    thin = (cup_xs(thin_off).extrude(SKIRT - 2.0).translate((0, 0, -SKIRT - 0.5)) - xmid) ^ keep
    body = body - thin
    # grip ridge near the clip tip: a rounded bead whose inner edge sits `grip` mm inside the cup side
    face = a + thin_off                      # inner face of the thinned clip (x, positive side)
    for s in (1, -1):
        L = fw - 4
        cyl = mf.Manifold.cylinder(L, 0.9, 0.9, 24).rotate((90, 0, 0)).translate((a - P['grip'] + 0.9, L / 2, -SKIRT + 2.2))
        pad = mf.Manifold.cube((0.1, L, 1.8)).translate((face + 0.2, -L / 2, -SKIRT + 2.2 - 0.9))
        bead = mf.Manifold.batch_hull([cyl, pad])
        body = body + (bead if s > 0 else bead.mirror((1, 0, 0)))
    return body


GAUGE_STEPS = (-1.75, 0.0, 1.75)   # nested rings, printed together in ~15 min
def gauge_set():
    """Three nested fit rings. Inner edge of each = the cover's pocket grown by its step.
    Notches on the top edge: 1 = small (-1.75 mm), 2 = as designed, 3 = large (+1.75 mm)."""
    rings = []
    for k, dw in enumerate(GAUGE_STEPS, 1):
        g = (cup_xs(C + dw + 1.2) - cup_xs(C + dw)).extrude(3.0)
        for n in range(k):
            g = g - mf.Manifold.cube((1.0, 3.0, 1.2)).translate((-k * 1.5 + n * 3.0, b + C + dw - 0.5, 1.9))
        rings.append((dw, g))
    return rings


if __name__ == '__main__':
    os.makedirs(os.path.join(OUT, 'stl'), exist_ok=True)
    L = build_cover()
    Rt = L.mirror((1, 0, 0))
    rep = {}
    for name, M in [('left', L), ('right', Rt)]:
        t = to_tm(M)
        t.apply_translation([0, 0, -t.bounds[0, 2]])  # clip tips on the bed
        t.export(os.path.join(OUT, 'stl', f'AirPodsMax_stealth_cover_{name}.stl'))
        rep[name] = dict(size_mm=np.round(t.extents, 1).tolist(), watertight=bool(t.is_watertight),
                         volume_cm3=round(t.volume / 1000, 2), tris=len(t.faces), genus=M.genus())
    gs = gauge_set()
    G = None
    for dw, g in gs:
        G = g if G is None else G + g
    to_tm(G).export(os.path.join(OUT, 'stl', 'AirPodsMax_fit_gauge_rings_x3.stl'))
    rep['gauges'] = {f'{dw:+.2f}': list(np.round(to_tm(g).extents, 1)) for dw, g in gs}
    rep['params'] = P
    json.dump(rep, open(os.path.join(HERE, 'report.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))
