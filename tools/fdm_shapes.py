"""Support-free FDM features as manifold3d solids. Millimetres, Z up, printed as modelled.

Every function returns a manifold3d.Manifold. The cut_* functions return the volume to subtract.
Numbers in brackets refer to the tips in docs/printing-playbook.md.
"""
import math
import manifold3d as md

M, CS = md.Manifold, md.CrossSection
SEG = 96


def rounded_rect(x, y, r):
    """Centred rectangle with corner radius r."""
    return CS.square([x - 2 * r, y - 2 * r], True).offset(r, md.JoinType.Round, 2.0, SEG)


def block(x, y, z, r=2.0, chamfer=0.6):
    """Plate centred on XY, resting on Z=0: vertical edges filleted, then top and bottom chamfered [41, 43, 44]."""
    c, thin = chamfer, 0.001
    outer = rounded_rect(x, y, r)
    if not c:
        return M.extrude(outer, z)
    inner = M.extrude(rounded_rect(x - 2 * c, y - 2 * c, max(r - c, 0.01)), thin)
    return M.batch_hull([inner, M.extrude(outer, z - 2 * c).translate((0, 0, c)), inner.translate((0, 0, z - thin))])


def cut_teardrop(d, length, overhang=45.0):
    """Horizontal hole along Y, centred on the origin, with a peaked roof instead of a round one [57].

    overhang is the roof's angle from vertical. The video uses 60. 45 is safe until this printer's own test says more.
    """
    r, a = d / 2, math.radians(overhang)
    tx, tz = r * math.cos(a), r * math.sin(a)
    profile = CS.circle(r, SEG) + CS([[(-tx, tz), (0, 0), (tx, tz), (0, r / math.sin(a))]])
    return M.extrude(profile, length).translate((0, 0, -length / 2)).rotate((90, 0, 0))


def cut_nut_pocket(af, depth, bolt_d, height, layer=0.2, bridged=True):
    """Hex pocket opening on Z=0 with a bolt hole above it, up to height. af is the size across the flats.

    bridged adds two one-layer steps so the first ring of the hole lands on plastic, not air [58].
    layer must equal the slicer's layer height.
    """
    hexagon = CS.circle(af / math.sqrt(3), 6)
    cut = M.extrude(hexagon, depth) + M.cylinder(height, bolt_d / 2, circular_segments=SEG)
    if bridged:
        # Each step sits a hair inside the last. Coincident or tangent faces would break the mesh.
        slot, square = bolt_d - 0.02, bolt_d - 0.04
        inner = CS.circle(af / math.sqrt(3) - 0.02, 6)
        cut += M.extrude(inner ^ CS.square([slot, 4 * af], True), depth + layer)
        cut += M.extrude(CS.square([square, square], True), depth + 2 * layer)
    return cut


def cut_side_nut(af, thickness):
    """Hex nut pocket entering a vertical face along Y, centred on the origin.

    Two flats stay vertical, so the roof is a self-supporting peak 60 degrees from vertical [bonus tip, 28:18].
    """
    hexagon = CS.circle(af / math.sqrt(3), 6).rotate(90)
    return M.extrude(hexagon, thickness).translate((0, 0, -thickness / 2)).rotate((90, 0, 0))


def to_trimesh(solid):
    import trimesh
    a = solid.to_mesh()
    return trimesh.Trimesh(a.vert_properties[:, :3], a.tri_verts, process=True)
