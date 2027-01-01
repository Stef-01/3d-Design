"""Glue test piece: a small copy of the wall plate's back (same 5.6 mm channels, same plastic) with a hook, to glue to a spare tile and hang a full 2 litre bottle from."""
import build123d as bd
from print3d_kit import on_bed
L = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
p = bd.extrude(bd.RectangleRounded(50, 60, 6), 5)
for x in (-9, 9): p -= bd.Pos(x, 0, 0)*bd.extrude(bd.SlotOverall(50, 5.6, rotation=90), 1.5)
hook = bd.make_face(bd.Polyline((-15, 4), (4, 4), (4, 13), (9, 18), (9, 22), (-10, 22), (-15, 12), close=True)); p += bd.extrude(bd.Plane(origin=(-8, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))*hook, 16, dir=(1, 0, 0))
for x, y in ((-20, -24), (20, 24)): p -= bd.Pos(x, y, 0)*bd.Cylinder(2.3, 20)          # for two of the spacer feet
result = on_bed(p); NAME = 'glue_test_piece'
