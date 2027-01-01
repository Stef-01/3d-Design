"""Hand calculation: tipping, joint load, and three pumps on the riser, for 2 to 6 plant levels. SI units. Plants: leafy 0.25 kg or heavy 0.6 kg each, wet, roots included."""
import json, math, sys
g = 9.81; H, z0 = .160, .231; half = .154; H_push = None
m_tank, m_lid, m_tier, m_crown, m_top, m_basket = 1.45, .43, .44, .35, .14, .028
HEADS = [0, .25, .5, .75, 1., 1.25, 1.5, 1.75, 2., 2.25, 2.4]      # metres; flows in L/h from the table Reefe prints for these pumps (read off the ASC Water Tanks page)
PUMPS = {'RP1100LV': [1100, 1075, 950, 825, 700, 650, 400, 200, 0, 0, 0], 'RP1500LV': [1500, 1350, 1200, 1000, 850, 700, 500, 250, 0, 0, 0], 'RP2400LV': [2300, 2200, 2000, 1750, 1600, 1350, 1150, 850, 600, 300, 0]}
ID = .0173                        # 15 mm class 18 PVC pressure pipe, 21.4 mm outside; the bore is my figure
def flow_at(hd, P):
    for a, b, p, q in zip(HEADS, HEADS[1:], P, P[1:]):
        if a <= hd <= b: return p+(q-p)*(hd-a)/(b-a)
    return 0.
def need(Q, n, water):            # lift from the water line to the top of the riser, pipe friction (Blasius), and 3 velocity heads for the thread, bend and exit
    top = z0+n*H-.009+.037; lift = top-water; q = Q/3.6e6; A = math.pi*ID**2/4; v = q/A; Re = v*ID/1e-6; f = .316/max(Re, 1)**.25; a = math.pi*.0065**2; vo = q/(math.pi*.0075**2)
    return lift+f*(top-.12)/ID*v*v/2/g+1.5*v*v/2/g+1.5*vo*vo/2/g
def flow(P, n, water):
    lo, hi = 0., P[0]*1.
    for _ in range(60): Q = (lo+hi)/2; lo, hi = (Q, hi) if flow_at(need(Q, n, water), P) > Q else (lo, Q)
    return Q
def dish(Q): return 1000*(Q/3.6e6/(48*math.pi*.0024**2*.6))**2/2/g      # mm of water over 48 holes of 4.8 mm
out = []
for n in range(2, 7):
    r = dict(levels=n, plants=3*n, height_mm=round(1000*(z0+n*H+H+.012)))
    for nm, mp, off in (('leafy', .25, .20), ('heavy', .6, .22)):
        for water, wn in ((3.0, 'nearly_empty'), (9.6, 'at_low_line'), (15.8, 'full')):
            parts = [(m_tank, .09), (water, .004+water/91.7/2), (1.0, .06), (m_lid, .21), (m_crown, z0+n*H+.08), (m_top, z0+n*H+.17), (.12, z0+n*H/2)]
            parts += [(m_tier+3*m_basket+.15+3*mp, z0+i*H+.1) for i in range(n)]
            M = sum(a for a, _ in parts); hc = sum(a*b for a, b in parts)/M; htop = z0+n*H+H
            tilt = math.degrees(math.atan(half/hc)); lop = 3*n/3*mp*off*.6        # a third of the plants missing on one side
            push = (M*g*half-lop*g)/htop; hit = (M*g*half-lop*g)/.9 if htop > .9 else push
            r[f'{nm}_{wn}'] = dict(mass_kg=round(M, 1), com_mm=round(hc*1000), tips_at_deg=round(tilt, 1), push_at_top_N=round(push, 1))
    for k_, P in PUMPS.items(): r[k_] = {f'{w_}_line_L_h': round(flow(P, n, z_)) for w_, z_ in (('low', .125), ('full', .193))}; r[k_]['dish_mm'] = round(dish(flow(P, n, .193)), 1); r[k_]['per_plant_L_h'] = round(flow(P, n, .125)/3/n)
    M_b = 25*(n*H+H)+3*n*.6*g*.05; r['bending_at_tank_lid_Nm'] = round(M_b, 1); r['lift_per_lug_N'] = round(max(0, 2*M_b/(3*.082)/1.0-(m_tier*n+m_crown+m_top+3*n*.29)*g/3)); out.append(r)
    print(json.dumps(r))
json.dump(out, open(sys.argv[1], 'w'), indent=1)
