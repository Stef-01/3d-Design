"""Second, separate version of the crop, filter and pump sums on the simulation page: python sim_crops.py OUT.json
Written again in Python so src/tests_crops.mjs can compare it with simulation/model.js. A calculation, nothing here was measured."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from compare_pumps import need, rp15, rp24
G, HOLE, CD, SIG = 9.81, .0048, .6, .072
A1 = math.pi*HOLE**2/4*CD; START = 4*SIG/(1000*G*HOLE)                       # m of water one hole needs
def pump_head(c, Q):
    for (q0, h0), (q1, h1) in zip(c, c[1:]):
        if q0 <= Q <= q1: return h0+(h1-h0)*(Q-q0)/(q1-q0)
    return 0
def head_of(p): return (lambda Q: pump_head(p, Q)) if not callable(p) else p
REEFE = lambda P, top: [(0, top)]+[(q, h) for q, h in reversed(list(zip(P, (0, .25, .5, .75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.4)))) if q > 0]
RP15 = REEFE((1500, 1350, 1200, 1000, 850, 700, 500, 250, 0, 0, 0), 2); RP24 = REEFE((2300, 2200, 2000, 1750, 1600, 1350, 1150, 850, 600, 300, 0), 2.4)
K = dict(none=0, sponge=.05/1000**2, disc=.42/1136**2, can=1.1/750**2); LIFE = dict(sponge=42, disc=14, can=90)
def clog(f, d): return min(.92, .8*d/LIFE[f]) if f in LIFE else 0
def flow(curve, f, c):
    lo, hi = 0., curve[-1][0]
    for _ in range(60):
        Q = (lo+hi)/2; lo, hi = (Q, hi) if pump_head(curve, Q) > need(Q, b=.015, L=0)+K[f]/(1-c)**2*Q*Q else (lo, Q)
    return lo
def running(Q, n): return n if (Q/3.6e6/(n*A1))**2/2/G >= START else min(n, int(Q/(3.6e6*A1*math.sqrt(2*G*START))))
C = dict(lettuce=dict(A=181, K=.202, T=19.6, ready=150, move=14, last=70, cap=1.12, hot=(24.5, .011), cold=16), spinach=dict(A=135, K=.19, T=27.1, ready=70, move=14, last=70, cap=1.12, hot=(24, .05), cold=14, crash=28), cabbage=dict(A=380, K=.15, T=34.2, ready=250, move=14, last=90, cap=1.12, hot=(26, .02), cold=14), kale=dict(A=420, K=.17, T=26.3, ready=200, move=21, last=90, cap=1.12, hot=(24, .02), cold=12), basil=dict(A=160, K=.13, T=32.4, ready=55, move=14, last=84, cap=1.25, hot=(30, .03), cold=21), strawberry=dict(A=95, K=.06, T=30, move=0, last=180, first=75, R=1.7, cap=1.12, hot=(22, .03), cold=10))
def dry_min(gm, air): dg = max(.3, .202*gm*(1-gm/181)); return (8+.12*gm)/(dg*8*(1+.115*max(0, air-22))/14*2.2)*60
def season(crop, curve=RP15, W=20, filt='sponge', rinse=14, dli=16, air=24, duty=.25, gap=45):
    c = C[crop]; tw = air+W*duty/6.2; F = max(.05, 1-c['hot'][1]*max(0, tw-c['hot'][0])-.03*max(0, c['cold']-tw))*(.4 if tw > c.get('crash', 99) else 1)
    P = [(lv, (1+i+2*k) % 6) for i, lv in enumerate((.8, .93, 1.07, 1.2)) for k in range(3)]; tau = [0.]*12; fruit = [0.]*12; ready = None; since = 0; w = lambda t: c['A']/(1+math.exp(-c['K']*(t-c['T'])))
    for d in range(c['last']+1):
        t = d-c['move']
        if t > 0 and since >= rinse: since = 0
        Q = flow(curve, filt, clog(filt, since)); n = 48-min(47, int(.3*since)) if filt == 'none' else 48; run = running(Q, n); avg = sum(w(x) for x in tau)/12 if t >= 0 else .02+3.3*(d/c['move'])**3
        if ready is None and (t >= c['first'] if 'R' in c else avg >= c['ready']): ready = d
        if 'R' not in c and ready == d or d == c['last']:
            if 'R' not in c: return dict(kg=round(avg*12/1000, 3), day=ready)
        if t >= 0:
            dm = dry_min(min(150, max(4, avg)), air+4); rest = max(.45, math.sqrt(dm/gap)) if gap > dm else 1
            for i, (lv, g) in enumerate(P):
                wet = min(1, 2*max(0, min(1, (run-g*n/6)/(n/6)))); f = F*(.3+.7*wet)*rest; tau[i] += min(c['cap'], (dli*lv/16)**.47)*f
                if 'R' in c and t >= c['first']: fruit[i] += c['R']*max(0, min(dli*lv, 22)-4)/14*f
            since += 1
    return dict(kg=round(sum(fruit)/1000, 3), day=ready)
R = dict(flow={f'{f} {c}': round(flow(RP15, f, c), 1) for f in K for c in (0, .5, .8)}, season={c: season(c) for c in C}, window={c: season(c, dli=4) for c in C}, canister={c: season(c, filt='can') for c in C}, warm={c: season(c, air=30) for c in C}, never={c: season(c, rinse=999) for c in C}, big_pump={c: season(c, curve=RP24, W=40) for c in C})
if __name__ == '__main__': json.dump(R, open(sys.argv[1], 'w'), indent=1)
