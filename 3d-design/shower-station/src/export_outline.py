"""Writes the drying arch's own outline and its groove for the exact rebuild.  python export_outline.py"""
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shower as sh; from shower import *
Q = sh.build(); f = sh.arch_face() ; g = lambda p: [[round(a, 3), round(b, 3)] for a, b in p.simplify(.02).exterior.coords[:-1]]; hs = [[[round(a, 3), round(b, 3)] for a, b in r.coords[:-1]] for r in f.simplify(.02).interiors]
json.dump(dict(arch=g(f), holes=hs, dove=g(dove()), groove=g(dove(.18)), y0=sh.H['y0'], y1=sh.H['y1'], yk=sh.H['yk'], x1=P['x1'], z=sh.H['arm'], py0=P['y0']), open(f'{HERE}/arch_outline.json', 'w'))
import plates as pl                                                           # the parts lying the way they print, for the checks
for k, up, deg in (('plate', 'back', 0), ('shelf', None, 45), ('bar', 'back', 45), ('arch', 'front', 0)): m = Q[k]; print(k, m.num_tri(), m.status()); pl.at([m], 165, 160, deg, up)[0].export(f'{HERE}/../stl/{k}.stl'); tm(Q[k]).export(f'{HERE}/../stl/{k}_on_the_wall.stl')
