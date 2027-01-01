"""The lower lock bar and the spray sleeve as exact solids (STEP), for the strength study and the exact checks.
The bar's outline is the printed part's own (bar_outline.json); chamfers, name recesses and drip dips are left out.   cad run src/bar_exact.py"""
import json, os; H = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(f'{H}/bar_outline.json'))
import build123d as bd
from cad import model
LOW = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
@model
def bar_front():
    f = bd.make_face(bd.Polyline(*[tuple(p) for p in J['bar']], close=True)); p = bd.extrude(f, J['t']); p.label = 'bar_front'; p.color = '#f4f2ee'; return p
@model
def spray_sleeve():
    s = J['sleeve']; p = bd.chamfer(bd.Cylinder(s['r'], s['h'], align=LOW).edges().sort_by(bd.Axis.Z)[0], 2.4); p -= bd.Pos(0, 0, s['lift'])*bd.Cylinder(s['ri'], s['h'], align=LOW); p -= bd.Cylinder(13, s['h'], align=LOW); p.label = 'spray_sleeve'; return p
if __name__ == '__main__': bar_front(); spray_sleeve()
