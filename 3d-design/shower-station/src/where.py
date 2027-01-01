"""Turns a point and a push on the hanging station into the coordinates of a print file, for check_design's --hold and --push."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, shower as sh, plates as pl
from shower import *
Q = sh.build(); HOW = dict(plate=(165, 160, 0, 'back'), shelf=(165, 160, 45, None), bar=(165, 160, 45, 'back'), arch=(165, 160, 0, 'front'))
def frame(k):
    m = Q[k]; x, y, deg, up = HOW[k]; R = {None: (0, 0, 0), 'back': (-90, 0, 0), 'front': (90, 0, 0)}[up]; t = tm(m.rotate(R).rotate((0, 0, deg))); g = pl.at([m], x, y, deg, up)[0]; v = g.bounds[0]-t.bounds[0]
    M = np.array([tm(Manifold.cube((1, 1, 1)).rotate(R).rotate((0, 0, deg)).translate((0, 0, 0))).bounds]) if 0 else None
    from scipy.spatial.transform import Rotation as Ro
    A = Ro.from_euler('z', deg, degrees=True).as_matrix() @ Ro.from_euler('x', R[0], degrees=True).as_matrix(); return A, v
def at(k, p): A, v = frame(k); return A @ np.array(p, float)+v
def push(k, p, f): A, v = frame(k); return ','.join('%.2f' % c for c in A @ np.array(p, float)+v)+'>'+','.join('%.2f' % c for c in A @ np.array(f, float))
def hold(k, p, r): return ','.join('%.2f' % c for c in at(k, p))+f',{r}'
if __name__ == '__main__':
    y0 = P['y0']; b = S['back_in']
    # 200 N down and 60 N outwards on the shelf, shared by two of three hooks; 100 N on each scrubber hook; 100 N up on a locking finger; 50 N down and 30 N sideways on the arch through its groove
    print('plate', '--hold zmin', *['--push '+q for q in (push('plate', (HK[0], b+2, HKZ), (0, -20, -70)), push('plate', (HK[1], b+2, HKZ), (0, -20, -70)), push('plate', (0, y0-49, G['z']+22), (0, 0, -100)), push('plate', (XM, y0-22, G['z']+11), (0, 0, -100)), push('plate', (52, b-8, TBZ[1]), (0, 0, 60)), push('plate', (P['x1']-3, 12, H['arm']), (30, 0, -50)))])
    print('arch_down', *['--hold '+hold('arch', (P['x1']-3, y, H['arm']+2), 11) for y in (12, 26, 36)], '--push '+push('arch', (H['x'], 15, H['top']), (0, 0, -50)))
    print('arch_side', *['--hold '+hold('arch', (P['x1']-3, y, H['arm']+2), 11) for y in (12, 26, 36)], '--push '+push('arch', (H['x'], 15, H['top']-6), (15, -15, 0)))
    print('shelf', *['--hold '+hold('shelf', (x, b+2, HKZ), 9) for x in HK], *['--hold '+hold('shelf', (x, S['back_out'], 8), 6) for x in (28.5, 112.5, 248)], '--push '+push('shelf', (XB[0], YB, 9), (0, 0, -70)), '--push '+push('shelf', (XB[1], S['y0'], 38), (0, -20, -100)))
    print('bar', *['--hold '+hold('bar', (x, b-6, (TBZ[0]+TBZ[1])/2), 9) for x, _ in TB], '--push '+push('bar', (XB[0], S['y0']+2, B['z0']+2), (0, 0, 60)))
