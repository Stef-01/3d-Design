"""Parametric screw-mount cable clip, sized for a Bambu Lab X2D (0.4 mm nozzle, PLA).
Built with the parametric-3d-printing (flowful-ai/cad-skill) workflow."""
import cadquery as cq

# ============================================================
# PARAMETERS (mm)
# ============================================================
cable_d     = 6.0    # cable outer diameter
clearance   = 0.4    # FDM fit allowance for the cable
wall        = 2.4    # ring wall (6 perimeters at 0.4 mm)
width       = 10.0   # clip width along the cable (Z on the bed)
gap_ratio   = 0.75   # snap-in opening as a fraction of cable diameter
tab_len     = 14.0   # screw tab length
tab_thick   = 3.0
screw_d     = 3.4    # M3 clearance hole
head_d      = 6.2    # countersink top diameter (M3 flat head)

# ============================================================
# DERIVED
# ============================================================
r_in  = (cable_d + clearance) / 2
r_out = r_in + wall
gap   = cable_d * gap_ratio

# Part is drawn in XY and extruded along Z, so it prints flat with no supports.
# Tab runs along X with its back (y=0) against the wall; the ring sits on top of it,
# its bore starting exactly at the tab's top face so the tab never intrudes on the cable.
ring_cy = tab_thick + r_in
ring = (cq.Workplane("XY").circle(r_out).circle(r_in).extrude(width)
        .translate((0, ring_cy, 0)))
# Snap-in opening at the top of the ring
opening = (cq.Workplane("XY").center(0, ring_cy + r_in + wall / 2)
           .rect(gap, wall + 2).extrude(width))
x0, x1 = -r_out, r_out + tab_len
tab = (cq.Workplane("XY").center((x0 + x1) / 2, tab_thick / 2)
       .rect(x1 - x0, tab_thick).extrude(width))
part = tab.union(ring).cut(opening)

# M3 countersunk hole through the tab (along Y, from top face down)
hole_x = r_out + tab_len / 2
hole = (cq.Workplane("XZ").center(hole_x, width / 2).circle(screw_d / 2)
        .extrude(-tab_thick - 1).translate((0, -0.5, 0)))
csk = (cq.Workplane("XZ").workplane(offset=-tab_thick).center(hole_x, width / 2)
       .circle(head_d / 2).workplane(offset=(head_d - screw_d) / 2)
       .circle(screw_d / 2).loft())
part = part.cut(hole).cut(csk)

# Soften the outer edges parallel to Z
result = part.edges("|Z and >X").fillet(1.0)  # round the tab end corners

cq.exporters.export(result, "cable_clip.stl")
cq.exporters.export(result, "cable_clip.step")
cq.exporters.export(result, "cable_clip.3mf")
