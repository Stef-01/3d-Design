"""Lower lock bar, spray sleeve and the bottle necks that pass through them, where they sit in the station (STEP), for the overlap check.   cad run src/assembly.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build123d as bd
from cad import model
LOW = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN); H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/step/'
@model
def station_parts():
    bar = bd.Pos(0, 0, 125.8)*bd.import_step(H+'bar_front.step'); sl = bd.Pos(-26, 57.5, 91)*bd.import_step(H+'spray_sleeve.step'); bar.label, sl.label = 'bar_front', 'spray_sleeve'; r = [bar, sl]
    for n, x, y, z, d, h in (('body_cream_collar', 0, 0, 125.0, 33.2, 24), ('sunscreen_collar', 74.5, -8, 129, 27, 20), ('mist_bottle', -26, 57.5, 103, 40, 112)):
        c = bd.Pos(x, y, z)*bd.Cylinder(d/2, h, align=LOW); c.label = n; r.append(c)
    a = bd.Compound(children=r); a.label = 'station_parts'; return a
if __name__ == '__main__': station_parts()
