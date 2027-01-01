"""How the whole tower works, in numbers: python sim_system.py OUT.json
The interactive page uses the same formulas; checks/parity.txt compares the two. Everything is a calculation, nothing here was measured."""
import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from compare_pumps import flow, need, rp24, rp15, line
g = 9.81; SIG = .072; CD = .6
# ---- shower
def start_mm(d): return 4*SIG/(1000*g*d/1000)*1000                          # mm of water a hole of d mm needs before it drips (surface tension)
def depth(Q, n, d): return 1000*(Q/3.6e6/(n*math.pi*(d/2000)**2*CD))**2/2/g  # mm standing over n holes of d mm at Q L/h
def Qat(h, n, d): return 3.6e6*n*math.pi*(d/2000)**2*CD*math.sqrt(2*g*h/1000)
SH = {f'{n} holes of {d} mm': dict(starts_mm=round(start_mm(d), 1), needs_L_h=round(Qat(start_mm(d), n, d)), spills_over_at_L_h=round(Qat(34, n, d))) for n, d in ((48, 4.8), (36, 4.8), (24, 4.8), (24, 4.), (12, 4.8))}
# ---- where the power goes
def power(Q, W, w=.125):
    lift = .231+.64+.028-w; tot = need(Q, b=.015, L=0); k = 1000*g*Q/3.6e6
    return dict(flow_L_h=round(Q), plug_W=W, lifting_W=round(k*lift, 2), pipe_friction_and_jet_W=round(k*(tot-lift), 2), lost_as_heat_in_pump_W=round(W-k*tot, 1), lifting_pct=round(100*k*lift/W, 1))
Q24, Q15 = flow(rp24, b=.015, L=0), flow(rp15, b=.015, L=0)
PW = {'40 W pump': power(Q24, 40), '20 W pump': power(Q15, 20), 'just enough for 48 holes': dict(lifting_W=round(9810*Qat(start_mm(4.8), 48, 4.8)/3.6e6*.774, 2))}
# ---- plants: logistic curve fitted to three points in Agronomy 14(12) 2949: 32 g day 12, 128 g day 24, 170 g day 33 after transplanting
def fit():
    best = None
    for a in range(150, 215):
        for k in range(120, 320, 2):
            for t in range(120, 240, 2):
                e = sum((a/(1+math.exp(-k/1000*(x-t/10)))-y)**2/y for x, y in ((12, 32), (24, 128), (33, 170)))
                if best is None or e < best[0]: best = (e, a, k/1000, t/10)
    return best[1:]
A, K, T0 = fit()
def rate(dli, tw): return min(1.12, (max(dli, .1)/16.)**.47)*(1-.011*max(0, tw-24.5))      # .47 from +27 to 36% weight for DLI 11.5 to 14.4; heat from 9 to 21% less at 29.5 C (Horticulturae 8(8) 749)
def grow(dli, tw, days, lv=1.): tau = rate(dli*lv, tw)*days; return A/(1+math.exp(-K*(tau-T0)))
LV = (.80, .93, 1.07, 1.20)                                                 # light by level, bottom to top (upper heads 16% heavier than average in Horticulturae 10(2) 117)
def drink(dgdt, tair): return dgdt*8*(1+.115*max(0, tair-22))               # mL a day: 8 mL a gram from that study's 40 to 50 mL a plant, up to 20 mL a gram in heat (my scaling)
GR = {f'light {d}, water {t} C': [round(sum(grow(d, t, x, l) for l in LV)/4) for x in (7, 14, 21, 28, 35)] for d, t in ((16, 23), (16, 30), (8, 23), (4, 23))}
# ---- tank temperature over a day
UA = 6.2
def heat(W, duty, tmean, swing=4., L=14.):
    T = tmean; hi = 0; C = L*4186
    for i in range(int(5*86400/60)): Ta = tmean+swing*math.sin(2*math.pi*(i/1440-.375)); T += 60/C*(UA*(Ta-T)+W*duty); hi = max(hi, T) if i > 4*1440 else hi
    return round(hi, 1)
HT = {f'{W} W, {n}': heat(W, d, 25) for W in (20, 40) for n, d in (('always on', 1), ('15 on 45 off', .25), ('15 on 15 off', .5), ('3 on 12 off', .2))}; HT['no pump'] = heat(0, 0, 25)
# ---- roots between waterings: water held on wet roots against what the plant pulls through its leaves
def dry_minutes(gm, tair):                                                  # roots weigh about 10% of the head (14.6 g on 148.6 g) and I assume they hold 1.2 times their weight on the surface, and the plug has 8 mL to give
    held = 8+.10*gm*1.2; x = drink(max(.3, K*gm*(1-gm/A)), tair)/14*2.2; return round(60*held/x)      # drinking happens in about 14 h, with a midday peak 2.2 times the mean
DR = {f'{m} g head, {t} C air': dry_minutes(m, t) for m in (5, 40, 150) for t in (22, 28, 35)}
# ---- start-up: seconds from switch-on to water at each point, 20 W pump
q = Q15/3600; up = math.pi*.00865**2*1000*.75; dish_L = math.pi*.0745**2*1000*.0098
ST = dict(pipe_full_s=round(up/q, 1), shower_running_s=round((up+dish_L*.61)/q, 1), first_drops_in_tank_s=round((up+dish_L*.61)/q+math.sqrt(2*.65/g), 1), litres_in_transit=round(up+dish_L+q*.6, 2))
# ---- blocked holes: how many can clog before water spills over the shower's inner rim
BL = {k: max(x for x in range(n) if depth(Q, n-x, 4.8) < 34) for k, Q, n in (('40 W, 48 holes', Q24, 48), ('20 W, 48 holes', Q15, 48), ('20 W, 36 holes', Q15, 36))}
# ---- energy
EN = {n: dict(kWh_day=round(W*d*24/1000, 2)) for n, W, d in (('40 W always on', 40, 1), ('40 W 15 on 45 off', 40, .25), ('20 W 15 on 45 off', 20, .25), ('20 W 3 on 12 off', 20, .2))}
crop = 12*grow(16, 23, 28)/1; mol = crop/14; EN['grow light, if indoors'] = dict(kWh_day=round(mol/2.6*1e6/3.6e6/.5/28, 2), note='14 g a mol, 2.6 umol/J lamp, half the light lands on leaves: my assumptions')
pumped = Q15*6; EN['litres pumped a day, 20 W 15 on 45 off'] = round(pumped); EN['litres 12 plants drink a day'] = [round(12*drink(4.5, 22)/1000, 2), round(12*drink(9, 33)/1000, 2)]
R = dict(shower=SH, power=PW, growth_fit=dict(a=A, k=K, t0=T0), growth_g_at_day_7_14_21_28_35=GR, tank_peak_C_on_a_21_to_29_day=HT, minutes_until_roots_dry=DR, start_up=ST, holes_that_can_block=BL, energy=EN, holes_matter={'evenness, level': '48, 36, 24 and 12 holes all give 0.07 to 0.08', 'worst plant leaning 2 degrees': dict(h48=.66, h36=.71, h24=.75, h12=.76), 'note': '600 drops a case, equal flow from each open hole assumed'})
if __name__ == '__main__': json.dump(R, open(sys.argv[1], 'w'), indent=1); print(json.dumps(R, indent=1))
