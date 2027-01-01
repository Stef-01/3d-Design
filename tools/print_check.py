"""Check printable STL/3MF parts against the measurable rules in docs/printing-playbook.md.

    tools/py tools/print_check.py part.stl [more.3mf ...] [--build 330x320x325] [--max-overhang 45] [--pieces] [--json]

Each file must hold one part, in millimetres, already in its print orientation (Z up).
Use --pieces for a file that holds several parts on purpose, such as a split baseplate. Each is checked alone.
FAIL (exit 1): the mesh is broken or does not fit the printer.
WARN (exit 0): something to confirm in the slicer preview. Warnings cite the playbook tip.
This reads geometry only. It knows nothing about the slicer profile, filament or loads.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union

BED_EPS = 0.05        # mm, faces this close to the lowest point count as touching the bed
FLAT = 85.0           # degrees from vertical, steeper than this is a ceiling
IGNORE_AREA = 3.0     # mm2, smaller unsupported patches are noise
IGNORE_SPAN = 1.5     # mm, a few extrusion widths hold themselves
SMALL_HOLE = 6.0      # mm, round side holes up to about this size print acceptably [57]
BRIDGE_OK = 10.0      # mm, conservative span before asking for a bridge test [24]


def narrow_span(poly):
    """Short side of the tightest rectangle around a patch: the shortest way across it."""
    if poly.is_empty:
        return 0.0
    with np.errstate(all="ignore"):      # shapely warns on slivers, which the callers ignore anyway
        rect = poly.minimum_rotated_rectangle
    if rect.geom_type != "Polygon":
        return 0.0
    p = np.array(rect.exterior.coords)
    return float(min(np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[2] - p[1])))


def patches(mesh, mask):
    """Group the masked faces into connected patches."""
    adj = mesh.face_adjacency
    return trimesh.graph.connected_components(adj[mask[adj].all(axis=1)], nodes=np.flatnonzero(mask), min_len=1)


def outline(mesh, faces):
    """Patch seen from above, without rims thinner than 0.2 mm, which no nozzle can lay down."""
    tris = [Polygon(t[:, :2]) for t in mesh.triangles[faces]]
    return unary_union([t.buffer(1e-4) for t in tris if t.area > 1e-9]).buffer(-0.1).buffer(0.1)


def solid_bodies(mesh):
    """Separate parts in the mesh. Enclosed voids have negative volume and do not count."""
    return [b for b in mesh.split(only_watertight=False) if b.volume > 0]


def overhang_warnings(mesh, angle, height, steep, max_overhang):
    for faces in patches(mesh, steep):
        area = float(mesh.area_faces[faces].sum())
        if area < IGNORE_AREA:
            continue
        poly = outline(mesh, faces)
        span, flat = narrow_span(poly), angle[faces] > FLAT
        if span < IGNORE_SPAN:
            continue
        where = f"at Z {height[faces].min():.1f} mm"
        curved = np.ptp(angle[faces]) > 15
        if curved and height[faces].min() < 0.5:
            yield f"{area:.0f} mm2 of rounded bottom edge; start it with a 45-degree chamfer [41, 42]"
        elif flat.all():
            rings = [r for g in getattr(poly, "geoms", [poly]) for r in g.interiors if Polygon(r).area > 1]
            if rings:
                yield f"ceiling with a hole in it {where}; add two one-layer bridging steps [58]"
            elif span > BRIDGE_OK:
                yield f"flat ceiling {where}, {span:.0f} mm across the short way; confirm it bridges or support it [24, 55]"
        elif curved:
            d = span / np.cos(np.radians(max_overhang))     # only the top of a round roof is steep; recover the full width
            if d > SMALL_HOLE:
                yield f"curved roof {where}, about {d:.0f} mm diameter if round; use a teardrop [57]"
        else:
            yield f"{area:.0f} mm2 overhang {where} at {angle[faces].max():.0f} degrees from vertical; reorient or support [55]"


def check(mesh, name, build=(330, 320, 325), max_overhang=45.0):
    fails, warns = [], []
    if not mesh.is_volume:
        fails.append("mesh is not a closed solid")
    else:
        bodies = len(solid_bodies(mesh))
        if bodies != 1:
            fails.append(f"{bodies} separate bodies; split them into one file each, or use --pieces [19]")
    x, y, z = mesh.extents
    if z > build[2] or not ((x <= build[0] and y <= build[1]) or (y <= build[0] and x <= build[1])):
        fails.append(f"{x:.1f} x {y:.1f} x {z:.1f} mm exceeds the {build[0]:g} x {build[1]:g} x {build[2]:g} mm build volume; split it [20]")

    zs = mesh.triangles[:, :, 2] - mesh.bounds[0, 2]
    lo, hi = zs.min(axis=1), zs.max(axis=1)
    angle = np.degrees(np.arcsin(np.clip(-mesh.face_normals[:, 2], 0, 1)))      # 0 = vertical wall, 90 = ceiling
    on_bed = (hi < BED_EPS) & (angle > FLAT)
    contact = float(mesh.area_faces[on_bed].sum())
    if contact < 25 or z / contact ** 0.5 > 5:
        warns.append(f"only {contact:.0f} mm2 touches the bed for {z:.0f} mm of height; use a brim [31]")
    elif max(x, y) > 150:
        warns.append(f"{max(x, y):.0f} mm long; watch for lifting corners, add brim ears if they lift [32]")

    # Half a degree of slack keeps exact 45-degree chamfers from tripping on float noise.
    steep = ~on_bed & (angle > max_overhang + 0.5)
    warns += sorted(set(overhang_warnings(mesh, angle, lo, steep, max_overhang)))
    return dict(file=name, ok=not fails, size_mm=[round(float(v), 2) for v in mesh.extents],
                volume_cm3=round(abs(float(mesh.volume)) / 1000, 2), bed_contact_mm2=round(contact, 1), fails=fails, warnings=warns)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--build", default="330x320x325", help="build volume in mm, default is the Bambu Lab A2L")
    ap.add_argument("--max-overhang", type=float, default=45.0, help="degrees from vertical")
    ap.add_argument("--pieces", action="store_true", help="check each separate body in a file on its own")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    parts = []
    for f in a.files:
        mesh, name = trimesh.load(f, force="mesh"), Path(f).name
        parts += [(b, f"{name} piece {i}") for i, b in enumerate(solid_bodies(mesh), 1)] if a.pieces else [(mesh, name)]
    results = [check(m, name, [float(v) for v in a.build.split("x")], a.max_overhang) for m, name in parts]
    if a.json:
        print(json.dumps(results, indent=1))
    else:
        for r in results:
            word = "FAIL" if r["fails"] else "WARN" if r["warnings"] else "PASS"
            print(f"{word}  {r['file']}  {' x '.join(map(str, r['size_mm']))} mm, {r['volume_cm3']} cm3")
            for kind, key in (("fail", "fails"), ("warn", "warnings")):
                for m in r[key]:
                    print(f"   {kind}: {m}")
    sys.exit(0 if all(r["ok"] for r in results) else 1)


if __name__ == "__main__":
    main()
