import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, build123d as bd
from print3d_kit import on_bed
s = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bar_outline.json')))['sleeve']; L = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
p = bd.chamfer(bd.Cylinder(s['r'], s['h'], align=L).edges().sort_by(bd.Axis.Z)[0], 2.4); p -= bd.Pos(0, 0, s['lift'])*bd.Cylinder(s['ri'], s['h'], align=L); p -= bd.Cylinder(13, s['h'], align=L)
result = on_bed(p); NAME = 'spray_sleeve'
