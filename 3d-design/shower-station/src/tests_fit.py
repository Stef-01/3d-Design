"""Puts the station together in the order of the guide and looks for plastic passing through plastic.  python tests_fit.py"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shower import *; import shower as sh
Q = sh.build(); V = lambda a, b, d=(0, 0, 0): max(0, (a ^ b.translate(d)).volume()); L = 4.4
def way(name, fixed, moving, path, ok=.5):
    r = [(tuple(np.round(p, 1).tolist()), round(V(fixed, moving, tuple(float(v) for v in p)), 2)) for p in path]; w = max(r, key=lambda t: t[1]); print('PASS' if w[1] <= ok else 'FAIL', name, 'worst', w, 'home gap %.2f' % fixed.min_gap(moving, 5)); return r
y = lambda a: [(0, -t, 0) for t in np.r_[0, .3, 1, 2, 4, 6, 9, 12, 16, 20, 30, 45, 60, 80, a]]
way('shelf onto the wall plate', Q['plate'], Q['shelf'], [(0, 0, z) for z in np.linspace(0, L, 8)]+[(0, -t, L) for t in np.linspace(0, 70, 36)])
xk = P['x1']-6.5; ridge = Q['arch'] ^ mk(box(xk-.6, KY-3, xk+.02, KY+3), H['arm']-6, H['arm']+10)
way('arch into its groove, all but its click ridge', Q['plate']+Q['shelf'], Q['arch']-ridge, y(90)); way('arch with its click ridge (the leaf behind it flexes)', Q['plate']+Q['shelf'], Q['arch'], y(90), 6)
PS = Q['plate']+Q['shelf']; beads = mk(box(-F, 14, F, 26), 0, 300); tongue = Q['bar'] ^ mk(box(S['x0']-20, -20, S['x0']+3, 60).union(box(S['x1']-3, -20, S['x1']+20, 60)), 0, 300)
way('bar, all but its springy ends', PS, Q['bar']-tongue, y(100)); r = way('bar with its springy ends (they flex)', PS, Q['bar'], y(100), 200)
B = {'shampoo': (big_bottle, XB[0], YB, S['z_big']), 'conditioner': (big_bottle, XB[1], YB, S['z_big']), 'body wash': (medicube, XM, YM, S['z_med']), 'face cleanser': (small_bottle, XS, YS, S['z_small'])}
BT = {k: sum(f(), Manifold()).translate((x, a, z)) for k, (f, x, a, z) in B.items()}
for k, m in BT.items(): way(k+' down into the shelf, no bar', PS, m, [(0, 0, t) for t in np.linspace(0, 150, 26)])
way('body wash straight up, bar left on', PS+Q['bar'], BT['body wash'], [(0, 0, t) for t in np.linspace(0, 200, 30)])
way('bar on with every bottle standing in it', sum(BT.values(), Manifold()), Q['bar'], y(110))
for k, (f, x, a, z) in B.items():
    if k != 'body wash': up = [t for t in np.arange(0, 12, .1) if V(Q['bar'], BT[k], (0, 0, t)) > .5][:1]; print('  held:', k, 'can rise %.1f mm before the bar stops it' % (up[0] if up else 99))
up = [t for t in np.arange(0, 8, .1) if V(Q['plate'], Q['shelf']+Q['bar'], (0, 0, t)) > .5][:1]; print('  held: shelf and bar together can rise', up, 'mm; it must rise', L, 'to come off')
for d, n in (((0, -1, 0), 'forward'), ((1, 0, 0), 'right'), ((-1, 0, 0), 'left')): t = [q for q in np.arange(0, 8, .1) if V(Q['plate'], Q['shelf'], tuple(q*c for c in d)) > .5][:1]; print('  held: shelf', n, t, 'mm of play')
allp = PS+Q['bar']+Q['arch']; h, t = hair_brush(); hy = P['y0']-49; hz = G['z']-68+49*np.tan(np.radians(18))+10.9; print('hair brush against the station', V(allp, h+t, (G['hair'], hy, hz)), '| body scrubber', V(allp, sum(body_brush(), Manifold()), (XM, P['y0']-24, G['z']+18.8)), '| mitt over the arch only', round(V(Q['plate']+Q['shelf']+Q['bar'], mitt()), 1))
print('nozzle tips in front of the bar: Kmart big %.1f, small %.1f, Medicube %.1f mm (falls behind the names)' % (S['y0']-(YB-BIG['tip']), S['y0']-(YS-SMALL['tip']), S['y0']-(YM-MED['tip'])))
# does all water run out? every spot of the shelf floor against the front gap
print('Medicube drop at y', YM-MED['tip']+1, 'gap between bar and bottle from', round(F0-5.6, 1), 'to', F0, ': gap in the floor below', (F0-5.6, F0+3.6))
