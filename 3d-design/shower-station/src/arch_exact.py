"""The drying arch and the groove it slides into, as exact solids (STEP), for the exact checks and a second stress study.
Same outline as the printed part (arch_outline.json); small edge chamfers and the click leaf are left out.   cad run src/arch_exact.py"""
import json, os; H = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(f'{H}/arch_outline.json'))
import build123d as bd
from cad import model
def slab(o, y0, y1, holes=()):
    f = bd.make_face(bd.Polyline(*[(a, b) for a, b in o], close=True))
    for h in holes: f -= bd.make_face(bd.Polyline(*[(a, b) for a, b in h], close=True))
    return bd.Pos(0, y1, 0)*bd.Rot(90, 0, 0)*bd.extrude(f, y1-y0)
@model
def drying_arch():
    p = slab(J['arch'], J['y0'], J['y1'], J['holes'])+slab(J['dove'], J['y0'], J['yk']); p.label = 'drying_arch'; return p
@model
def dock_groove():
    x, z = J['x1'], J['z']; p = slab([(x-34, z-11), (x, z-11), (x, z+15), (x-34, z+15)], J['y0'], J['py0']+5)-slab(J['groove'], -50, J['py0']); p.label = 'dock_groove'; return p
if __name__ == '__main__': drying_arch(); dock_groove()
