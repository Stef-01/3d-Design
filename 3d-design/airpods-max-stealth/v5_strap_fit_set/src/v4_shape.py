"""AirPods Max strap, one side profile pushed out 10 mm. Every number a person might change is at the top. y = 0 is the cup's face, clips run down +y."""
import build123d as bd
CUP_W = 83.0; CLEAR = 0.3; GRIP = 0.3; T_FACE = 1.4; T_CLIP = 1.2; DROP = 14.0; WIDTH = 10.0; ROUND = 2.0; BEAD_R = 0.9; BEAD_UP = 1.6; R_IN = 1.5; R_OUT = 2.6
def strap(r_in=R_IN, r_out=R_OUT, t_clip=T_CLIP, t_face=T_FACE, grip=GRIP, width=WIDTH, old=False):
    a = CUP_W / 2 + CLEAR; o = a + t_clip
    top = [(-o, DROP), (-o, 1.0), (-o + 1.2, -t_face), (o - 1.2, -t_face), (o, 1.0), (o, DROP)] if old else [(-o, DROP), (-o, -t_face), (o, -t_face), (o, DROP)]
    outer = bd.Polyline(*top, (a, DROP), (a, ROUND + 1), (a - ROUND, 0), (-a + ROUND, 0), (-a, ROUND + 1), (-a, DROP), (-o, DROP))
    f = bd.make_face(outer); v = f.vertices(); near = lambda x, y: min(v, key=lambda q: abs(q.X - x) + abs(q.Y - y))
    if r_out: f = bd.fillet([near(s * o, -t_face) for s in (1, -1)], r_out)
    if r_in: v = f.vertices(); f = bd.fillet([near(s * x, y) for s in (1, -1) for x, y in ((a, ROUND + 1), (a - ROUND, 0))], r_in)
    beads = bd.Sketch() + [bd.Pos(s * (CUP_W / 2 - grip + BEAD_R), DROP - BEAD_UP) * bd.Circle(BEAD_R) for s in (1, -1)]
    trim = bd.Pos(0, DROP / 2) * bd.Rectangle(2 * o, DROP + 10)
    p = bd.extrude(f + (beads & trim), width); p.label = 'strap'; p.color = '#9aa3ad'; return p
