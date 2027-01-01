"""The arch sitting in its groove (STEP), for the overlap check.   cad run src/assembly.py"""
import os; S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/step/'
import build123d as bd
from cad import model
@model
def arch_in_dock():
    r = []
    for n in ('drying_arch', 'dock_groove'): p = bd.import_step(S+n+'.step'); p.label = n; r.append(p)
    c = bd.Compound(children=r); c.label = 'arch_in_dock'; return c
if __name__ == '__main__': arch_in_dock()
