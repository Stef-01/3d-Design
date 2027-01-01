"""Bends each loaded spot the way it is really held (small-cube sums from the checklist's hold_push.py), in its print direction.  python tests_strength.py [name]
Limits: PETG Basic, Bambu's data sheet: 39 MPa across the layers, 48 along; the sums below use 20 and 39, so x2 here is about x4 of the data sheet."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, '/mnt/project-files/skills/3d-design/_check']
import numpy as np, hold_push as hp, shower as sh
from shower import *
from concurrent.futures import ProcessPoolExecutor
UP = dict(plate=-90, shelf=0, bar=-90, arch=90)
def cut(m, x0, x1, y0, y1, z0, z1): return m ^ mk(box(x0, y0, x1, y1), z0, z1)
b = S['back_in']; y0 = P['y0']; zt = TBZ[1]
BEADS = lambda x0, x1, z0, z1: [((u, P['y1']-1.0, z), 4) for x, w, a, b_ in GLUE for u in ((x-4, x+4) if w > 10 else (x,)) if x0 < u < x1 for z in np.arange(max(a, z0)+4, min(b_, z1)-2, 7)]
CASES = {      # part, piece, held (point, radius) list, pushes (point, force)
 'plate hook, 100 N down and 40 N out': ('plate', (0, 40, -F, F, 74, 134), BEADS(0, 40, 74, 134), [((20, b+2, HKZ), (0, -40, -100))]),
 'hair hook, 100 N (10 kg) down at 49 mm': ('plate', (-30, 40, -F, F, -66, 26), BEADS(-30, 40, -66, 26), [((0, y0-49, G['z']+22), (0, 0, -100))]),
 'hair hook, 60 N sideways': ('plate', (-30, 40, -F, F, -66, 26), BEADS(-30, 40, -66, 26), [((9, y0-49, G['z']+16), (60, 0, 0))]),
 'body hook, 100 N down': ('plate', (170, 226, -F, F, -66, 26), BEADS(170, 226, -66, 26), [((XM, y0-22, G['z']+11), (0, 0, -100))]),
 'finger that locks everything, 100 N up': ('plate', (8, 80, -F, F, 84, 140), BEADS(8, 80, 84, 140), [((52, b-8, TBZ[0]), (0, 0, 100))]),
 'dock block, 50 N down at the arch (110 mm out)': ('plate', (205, F, -F, F, -66, 26), BEADS(205, 400, -66, 26), [((P['x1']-3, 14, H['arm']+12), (460, 0, 0)), ((P['x1']-3, 14, H['arm']-9), (-460, 0, -50))]),
 'arch, 50 N tug down': ('arch', (0, F, -F, F, -F, F), [((P['x1']-4, y, H['arm']+2), 9) for y in (10, 22, 34)], [((H['x'], 15, H['top']), (0, 0, -50))]),
 'arch, 20 N tug forward at the top': ('arch', (0, F, -F, F, -F, F), [((P['x1']-4, y, H['arm']+2), 9) for y in (10, 22, 34)], [((H['x'], 4, H['top']-4), (0, -20, 0))]),
 'arch, 20 N tug sideways at the top': ('arch', (0, F, -F, F, -F, F), [((P['x1']-4, y, H['arm']+2), 9) for y in (10, 22, 34)], [((H['x']+30, 15, H['top']-30), (20, 0, 0))]),
 'shelf round one hook window, 100 N': ('shelf', (-10, 50, 20, F, 60, 141), [((20-13, b+2, 64), 9), ((20+13, b+2, 64), 9)], [((20, b+2, HKZ), (0, 10, 100))]),
 'lifting the station by a full pump, 100 N up on the bar': ('bar', (8, 176, -F, F, 0, F), [((x+q, b-11, TBZ[0]-.8), 2.5) for x in (52, 139) for q in (-7, 0, 7)]+[((x+q, b-2, TBZ[1]+.8), 2.5) for x in (52, 139) for q in (-7, 0, 7)], [((XB[1]+q, 0, Z0+.5), (0, 0, 50)) for q in (-21, 21)]),
 'bar strip in front of the body wash, 60 N pull': ('bar', (XM-50, XM+50, -F, F, 0, F), [((XM-44, 0, Z0+7), 9), ((XM+42, 0, Z0+7), 9)], [((XM, S['y0'], Z0+7), (0, -60, 0))]),
}
def run(k):
    part, c, held, pushes = CASES[k]; m = cut(sh.build()[part], *c); m = max(m.decompose(), key=lambda q: q.volume()).rotate((UP[part], 0, 0)); A = tm(Manifold.cube((1, 1, 1))); a = np.radians(UP[part])
    R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); f = lambda p: R @ np.array(p, float); t = tm(m); t.merge_vertices()
    hold = ['zmin'] if held == 'wall' else [','.join('%.2f' % v for v in f(p))+f',{r}' for p, r in held]
    r = hp.solve([t], hold, [','.join('%.2f' % v for v in f(p))+'>'+','.join('%.2f' % v for v in f(q)) for p, q in pushes], E=1580, wall=dict(plate=2.5, arch=2.5).get(part, 1.26), infill=.25, limit=(20, 39)); 
    if 'at' in r: r['at'] = np.round(R.T @ np.array(r['at']), 0).tolist()
    return k, r
if __name__ == '__main__':
    ks = [k for k in CASES if len(sys.argv) < 2 or sys.argv[1] in k]
    with ProcessPoolExecutor(4) as ex:
        for k, r in ex.map(run, ks): print(k, {a: (round(v, 2) if isinstance(v, float) else v) for a, v in r.items()} if r else r, flush=True)
