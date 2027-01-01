"""Three AirPods Max straps with one, two or three ribs on a clip. Only the grip differs, so one short print shows which size fits. Run with: cad run src/fit_set.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build123d as bd
from cad import model
from v4_shape import strap, CUP_W, CLEAR, T_CLIP, WIDTH
GRIPS = (0.15, 0.30, 0.45); RIB = 0.5      # mm each bead presses into the cup, and how far a rib stands out
def marked(n):
    x = CUP_W / 2 + CLEAR + T_CLIP; s = strap(r_in=0, r_out=0, old=True, grip=GRIPS[n - 1])
    p = s + [bd.Pos(x, 4 + 2 * i, 0) * bd.extrude(bd.Circle(RIB), WIDTH) for i in range(n)]; p.label = f'strap_{n}'; p.color = '#9aa3ad'; return p
@model
def strap_1(): return marked(1)
@model
def strap_2(): return marked(2)
@model
def strap_3(): return marked(3)
@model
def strap_v4(): return strap(r_in=0, r_out=0, old=True)
if __name__ == '__main__': strap_1(); strap_2(); strap_3(); strap_v4()
