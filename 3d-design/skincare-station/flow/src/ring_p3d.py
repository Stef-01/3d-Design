import build123d as bd
from print3d_kit import on_bed
L = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN); result = on_bed(bd.Cylinder(35.2, 11, align=L)-bd.Pos(0, 0, -1)*bd.Cylinder(33.6, 13, align=L)); NAME = 'jar_ring'
