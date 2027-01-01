"""Stress simulation on the real solids (PETG, E 1.9 GPa, solid). tests_strength.py CASE EDGE_MM OUT.json
lid = 4-level tower on the tank lid, heavy plants, 25 N sideways push at the top.  tank = filled to the MAX line.  pocket = 0.6 kg wet plant hanging 100 mm out, times 3"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *; import fe
case, edge = sys.argv[1], float(sys.argv[2]); t0 = time.time(); rr = lambda x: np.hypot(x[0], x[1])
if case == 'lid':
    t = tm(tank_lid()); W, Mo = 9.81*(17.7-3.4-1.55-1.0), 23.5; c = J['cone']; fe.TW[0] = 3.25
    seat = lambda x: (x[2] < -.3) & (x[2] > -2.6) & (np.abs(x[2]-(rr(x)-c)) < .15)
    rim = lambda x, tol=0: (np.abs(x[2]+T['lid']) < .05+tol) & (np.maximum(abs(x[0]), abs(x[1])) > T['open']+.3-tol)
    r = fe.solve_fe(t, rim, [(seat, fe.moment_load(0, 0, 85.6, W, Mo))], edge, layer=(0, 0, 1))
elif case == 'tank':
    t = tm(tank()); hw = T['floor']+FULL; w = T['L']/2-T['wall']
    wet = lambda x: (x[2] < hw) & (x[2] > T['floor']+.02) & (np.maximum(abs(x[0]), abs(x[1])) < w+.05) | ((np.abs(x[2]-T['floor']) < .05))
    def press(x):
        p = 9.81e-6*np.maximum(hw-x[2], 0); fl = x[2] < T['floor']+.1; ax = np.abs(x[0]) > np.abs(x[1]); return (np.where(fl, 0, np.where(ax, np.sign(x[0])*p, 0)), np.where(fl, 0, np.where(~ax, np.sign(x[1])*p, 0)), np.where(fl, -p, 0))
    r = fe.solve_fe(t, lambda x, tol=0: x[2] < .02+tol*.3, [(wet, press)], edge)
elif case == 'pocket':
    t = tm(tier().simplify(.12)); a = P['tilt']; s = sin(radians(45))
    ax = lambda x: (x[0]-P['pc'])*s+(x[2]-P['pz'])*s
    r = fe.solve_fe(t, lambda x, tol=0: x[2] < J['tip']+.05+tol, [(lambda x: (ax(x) > -5) & (x[0] > 90) & (x[2] < P['pz']), (0, 0, -17.7))], edge)
d = dict(case=case, edge_mm=edge, **r[0], s=round(time.time()-t0)); print(json.dumps(d)); json.dump(d, open(sys.argv[3], 'w'))
