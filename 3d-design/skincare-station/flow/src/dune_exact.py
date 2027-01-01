"""Three parts of the dune as exact solids (STEP), for the exact checks: the springy pump sleeve, the mist ring and the Kiehl's ring. Same sizes as dune.py.   cad run flow/src/dune_exact.py"""
import build123d as bd, math
from cad import model
LOW = (bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN); C = lambda r, h, z=0: bd.Pos(0, 0, z)*bd.Cylinder(r, h, align=LOW)
RI, WALL, H, SF, FING, NIP = 19.8, 1.5, 29.0, 4.2, 21.0, .75                             # the sunscreen's sleeve: the shortest, so its fingers bend the hardest
def pump_sleeve():
    p = C(RI+WALL, H)-C(RI, H, SF)-C(3.2, H, -1)
    for s in (-11, 11): p -= bd.Pos(s, 0, 0)*C(3.075, 3.7, SF-3.7); p -= bd.Pos(s, 0, 0)*C(3.7, 1, SF-.6)
    for j in range(6):
        a = 30+60*j; T = bd.Rot(0, 0, a)*bd.Pos(RI, 0, 0)
        for sy in (-6, 6): p -= T*bd.Pos(0, sy, H-FING)*bd.Box(8, 1, FING+1, align=LOW)
        p -= T*bd.Pos(.95, 0, H-FING)*bd.Box(4, 11.2, FING+1, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
        f = bd.make_face(bd.Polyline((.3, 0, H-9), (-NIP, 0, H-6.5), (-NIP, 0, H-4), (.3, 0, H-.4), close=True)); p += T*bd.Pos(0, 4, 0)*bd.extrude(f, 8, dir=(0, -1, 0))
    p = max(p.solids(), key=lambda s: s.volume); return p
@model
def sleeve_exact(): p = pump_sleeve(); p.label = 'sleeve_exact'; return p
@model
def rings_in_place():
    """the two plain rings round the things they hold"""
    a, b = C(21.4, 30)-C(20.35, 32, -1), bd.Pos(80, 0, 0)*(C(35.2, 11)-C(33.6, 13, -1)); m, j = C(20.0, 112), bd.Pos(80, 0, 0)*C(33.0, 50); r = [a, b, m, j]
    for q, n in zip(r, ('mist_ring', 'jar_ring', 'mist_bottle', 'jar')): q.label = n
    c = bd.Compound(children=r); c.label = 'rings_in_place'; return c
if __name__ == '__main__': sleeve_exact(); rings_in_place()
