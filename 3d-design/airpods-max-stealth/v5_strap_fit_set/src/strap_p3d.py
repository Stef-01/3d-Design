import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_shape import strap
from print3d_kit import on_bed
result = on_bed(strap(r_in=0, r_out=0, old=True, grip=.45)); NAME = 'strap'
