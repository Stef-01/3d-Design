"""Cheaper pumps on this tower: flow at the top of the riser. Only the maker's two numbers are known for these (flow at no lift, lift at no flow), so the curve between them is a straight line: a cautious guess.
Pump in the tank -> 300 mm of 13 mm hose -> 13 mm barb (10 mm bore) -> 15 mm elbow on the tank floor -> 15 mm PVC pipe -> top. Units SI."""
import math, json, sys
g = 9.81; z0, H = .231, .160; ID = .0173; HOSE = .013; BARB = .010
P = {'Reefe RP1500LV (for comparison)': (1500, 2.0), 'PPH 1300, 240 V': (1300, 2.25), 'Sensen HJ1542, 240 V': (1400, 2.0), '12 V kit, 1,100 L/h, 5 m': (1100, 5.0), '12 V pump only, 800 L/h, 5 m': (800, 5.0), 'PondMAX PVL1200, 24 V': (1150, 1.3), 'PondMAX PVL1600, 24 V': (1600, 1.6), 'PondMAX PVL800, 12 V': (760, 1.55), 'Aqua One / HP550 class': (550, .95)}
vel = lambda q, d: q/(math.pi*d*d/4); fr = lambda v, d: .316/max(v*d/1e-6, 1)**.25
def need(Q, n, water):
    q = Q/3.6e6; top = z0+n*H+.028; v, h, b = vel(q, ID), vel(q, HOSE), vel(q, BARB)
    if DIRECT: t = vel(q, .013); return top-water+(fr(v, ID)*top/ID+1.5)*v*v/2/g+1.*t*t/2/g   # pipe screwed straight onto the pump's thread, 13 mm bore guessed
    return top-water+(fr(v, ID)*top/ID+1.5)*v*v/2/g+(fr(h, HOSE)*.3/HOSE)*h*h/2/g+1.5*b*b/2/g
def flow(p, n, water):
    lo, hi = 0., p[0]
    if need(0, n, water) >= p[1]: return 0
    for _ in range(60): Q = (lo+hi)/2; lo, hi = (Q, hi) if p[1]*(1-Q/p[0]) > need(Q, n, water) else (lo, Q)
    return round(Q)
dish = lambda Q: round(1000*(Q/3.6e6/(48*math.pi*.0024**2*.6))**2/2/g, 1); R = {}
for k, p in P.items():
    DIRECT = k.startswith('12 V')
    R[k] = {f'{n} levels': dict(low_line_L_h=flow(p, n, .125), full_line_L_h=flow(p, n, .193), per_plant=round(flow(p, n, .125)/3/n), dish_mm=dish(flow(p, n, .125))) for n in (2, 4)}; print(k, R[k])
for n in (2, 4): top = z0+n*H+.028-.003; print(n, 'levels, air lift: share of the pipe that is under water', [round((w-.003)/top, 2) for w in (.125, .193)])
for d in (.0048, .0042, .004, .0035): print('hole', d*1000, 'mm: water needed to push the first drop through', round(1000*4*.072/(1000*g*d), 1), 'mm')
json.dump(R, open(sys.argv[1], 'w'), indent=1)
