"""Two-row station: tipping, sliding and lifting sums. Printed weights are the slicer's grams; bottle weights and fill are assumed (1.0 g/ml)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import station as st, station2 as s2
from scipy.spatial import ConvexHull
D, P = s2.build(); g = 9.81; bad = 0
G = dict(cradle=451, bar_front=48, bar_back=26, tray=20, grid=10, spray_sleeve=14, jar_ring=6, weight_lid=36)
ROOM = st.tm(s2.weight_room()); STEEL = float(sys.argv[1]) if len(sys.argv) > 1 else 1.2          # -1 = never filled. kg of steel nuts or washers in the base, topped up with dry sand
SAND = (ROOM.volume/1000*.93-STEEL/7.85*1000)*1.55/1000; SAND = 0 if STEEL < 0 else SAND; STEEL = max(STEEL, 0); BALLAST = STEEL+SAND        # packed 1.55 g/ml, 7 % left empty
WALL = False                                                                        # Stefan's counter is open: nothing behind it
cen = lambda m: np.array(st.tm(m).center_mass)
# name: x, y, base height, millilitres when full, empty grams, height of the empty bottle's weight, height of a full column, top of the pump
B = {'glycolic': (D['xb'][0], D['ys'], D['zb']+12, 120, 25, 75, 102, 156), 'toner': (D['xb'][1], D['yb'], D['zb'], 100, 22, 75, 85, 147), 'face cream': (D['xb'][2], D['yb'], D['zb'], 100, 22, 75, 85, 147),
     'body cream': (0, 0, D['zB'], 360, 90, 80, 100, 168), 'sunscreen': (D['xf'][0], D['yf'], D['zf'], 100, 22, 75, 85, 147), "Kiehl's": (*D['jar'], D['jz']+3, 50, 60, 25, 35, 50), 'vaseline': (*D['tub'], 8, 50, 15, 20, 30, 42)}
TOP = ('glycolic', 'toner', 'face cream')
def load(fill):
    w, r = [], []
    for k, a in G.items(): w.append(a/1000); r.append(cen(P[k]))
    w.append(BALLAST); r.append(np.array(ROOM.center_mass))
    for k, (x, y, z, ml, e, he, col, _) in B.items():
        f = fill(k)
        if f is None: continue
        w += [e/1000, ml*f/1000]; r += [np.array([x, y, z+he]), np.array([x, y, z+2+col*f/2])]
    w = np.array(w); return w.sum(), (w[:, None]*np.array(r)).sum(0)/w.sum()
F = np.array(s2.feet()); F = np.vstack([F+5.5*np.array([np.cos(q), np.sin(q)]) for q in np.arange(0, 6.28, .4)]); H = F[ConvexHull(F).vertices]
def margin(loads, M, c, wall=WALL):
    out = 99
    for a, b in zip(H, np.roll(H, -1, 0)):
        t = (b-a)/np.linalg.norm(b-a); n = np.array([t[1], -t[0]]); n = -n if n @ (H.mean(0)-a) > 0 else n
        if wall and n[1] > .5: continue
        hold = M*g*(-(c[:2]-a) @ n); tip = 0
        for p, f in loads:
            p, f = np.array(p, float), np.array(f, float)
            for v in (-f[2]*((p[:2]-a) @ n), (f[:2] @ n)*p[2]): tip += max(v, 0); hold += max(-v, 0)
        if tip > 1e-6: out = min(out, hold/tip)
    return out
def say(n, m, lim=1.5):
    global bad; ok = m >= lim; bad += not ok; print('PASS' if ok else 'FAIL', f'{n}: {min(m, 99):.1f}x')
print(f'in the base: {STEEL:.1f} kg steel + {SAND:.2f} kg sand = {BALLAST:.2f} kg in {ROOM.volume/1000:.0f} ml')
cases = {'all full': lambda k: 1, 'all nearly empty': lambda k: .05, 'top row full, front row nearly empty': lambda k: 1 if k in TOP else .05, 'top row full, body cream and jars taken out': lambda k: 1 if k in TOP else None if k in ('body cream', "Kiehl's", 'vaseline') else .05}
for nm, fl in cases.items():
    M, c = load(fl); print(f'{nm}: {M:.2f} kg, balance point {c[1]-(D["y0"]):.0f} mm from the front, {c[2]:.0f} mm up')
    for k, tip in (('toner', st.SMALL['tip']), ('face cream', st.SMALL['tip']), ('sunscreen', st.SMALL['tip']), ('body cream', st.BIG['tip'])):
        if fl(k) is None: continue
        x, y, z, *_, top = B[k]; N = 35 if k == 'body cream' else 25; h = N*.17                      # a finger pressing 10 degrees off straight down
        say(f'  pressing {k} with {N} N, 10 degrees off straight in any direction', min(margin([((x, y+t, z+top), (h*np.cos(a), h*np.sin(a), -N))], M, c) for t in (0, -tip+8) for a in np.arange(0, 6.28, .4)))
    x, y, z = B['glycolic'][:3]; say('  spray rubbing as it lifts out, 3 N up', margin([((x, y, z+130), (0, 0, 3))], M, c, False))
    k = []
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        f = .1
        while margin([((60, 0, 238), (d[0]*f, d[1]*f, 0))], M, c, False) >= 1 and f < 60: f += .1

        k.append(f)
    say('  a firm 3 N push at the very top of the pumps, straight back', k[0]/3); say('  the same push sideways', min(k[2:])/3); say('  the same push forwards', k[1]/3)
    print(f'   pushed below {(H[:,1].max()-c[1])/.6:.0f} mm up, it slides instead of tipping')
    print('   knock at pump-head height that starts to tip it, on open counter: backwards %.1f N, forwards %.1f N, right %.1f N, left %.1f N' % tuple(k)); print(f'   slides at {.6*M*g:.0f} N on silicone feet (grip 0.6 assumed)')
print('ALL PASS' if not bad else f'{bad} FAILED')
