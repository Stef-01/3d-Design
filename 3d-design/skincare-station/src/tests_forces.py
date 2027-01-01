"""Tipping, sliding and hold-down sums. Weights are the slicer's grams; bottles empty to full of lotion (1.0 g/ml)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import station as st
from scipy.spatial import ConvexHull
L, P = st.build(); C = st.C; g = 9.81; bad = 0
BIG_ML, BIG_G, SM_ML, SM_G = 360, 90, 100, 22      # contents and empty weights: assumed, not weighed. 360 ml = what the outside size allows
G = dict(cradle=382, deck=95, tray=45, grid=19, strip=12)
def cen(m): t = st.tm(m); return np.array(t.center_mass)
def station(fill_b, fill_s):
    w, r = [], []
    for k, gr in G.items(): w.append(gr/1000); r.append(cen(P['strip_a' if k == 'strip' else k]))
    for x, f in zip(L['big'], fill_b): w += [BIG_G/1000, BIG_ML*f/1000]; r += [np.array([x, 0, L['z_big']+80]), np.array([x, 0, L['z_big']+2+50*f])]
    for x, f in zip(L['small'], fill_s): w += [SM_G/1000, SM_ML*f/1000]; r += [np.array([x, C['y_small'], L['z_small']+75]), np.array([x, C['y_small'], L['z_small']+2+42*f])]
    w = np.array(w); return w.sum(), (w[:, None]*np.array(r)).sum(0)/w.sum()
F = np.array(st.feet(L, C)); F = np.vstack([F+5.5*np.array([np.cos(q), np.sin(q)]) for q in np.arange(0, 6.28, .4)]); H = F[ConvexHull(F).vertices]
edges = [(H[i], H[(i+1) % len(H)]) for i in range(len(H))]
def margin(loads, M, c):
    """smallest holding / tipping ratio over the edges of the feet. loads = [(point, force N)]"""
    out = 99
    for a, b in edges:
        t = (b-a)/np.linalg.norm(b-a); n = np.array([t[1], -t[0]])
        if n @ (H.mean(0)-a) > 0: n = -n                       # n points outwards
        hold = M*g*(-(c[:2]-a) @ n); tip = 0
        for p, f in loads:
            p, f = np.array(p, float), np.array(f, float); arm = (p[:2]-a) @ n
            v = -f[2]*arm; tip += max(v, 0); hold += max(-v, 0); h = (f[:2] @ n)*p[2]; tip += max(h, 0); hold += max(-h, 0)
        if tip > 1e-6: out = min(out, hold/tip)
    return out
def say(n, m, lim=1.5):
    global bad; ok = m >= lim; bad += not ok; print('PASS' if ok else 'FAIL', f'{n}: {min(m, 99):.1f}x')
for nm, fb, fs in (('all full', (1, 1), (1, 1, 1, 1)), ('all nearly empty', (.05, .05), (.05,)*4)):
    M, c = station(fb, fs); print(f'{nm}: {M:.2f} kg, balance point y {c[1]:.0f}, {c[2]:.0f} mm up')
    m = 99
    for x, y, z, B in [(x, 0, L['z_big'], st.BIG) for x in L['big']]+[(x, C['y_small'], L['z_small'], st.SMALL) for x in L['small']]:
        for ty in (0, -B['tip']+8): m = min(m, margin([((x, y+ty, z+B['total']), (0, -6, -35))], M, c), margin([((x, y+ty, z+B['total']), (0, 6, -35))], M, c), margin([((x, y+ty, z+B['total']), (6, 0, -35))], M, c), margin([((x, y+ty, z+B['total']), (-6, 0, -35))], M, c))
    say(f'press any pump, 35 N down with 6 N sideways in any direction', m)
    k = []
    for d, p in (((0, 1), (150, -20, 180)), ((0, -1), (150, 20, 180)), ((1, 0), (0, 0, 180)), ((-1, 0), (310, 0, 180))):
        lo = 0
        for f in np.arange(.5, 60, .25):
            if margin([(p, (d[0]*f, d[1]*f, 0))], M, c) < 1: break
            lo = f
        k.append((lo, d))
    print('   push at pump height that starts to tip it: back %.1f N, forward %.1f N, right %.1f N, left %.1f N' % tuple(x[0] for x in k))
    print(f'   slides on silicone feet (grip 0.6) at {0.6*M*g:.1f} N when not pressed, {0.6*(M*g+35):.0f} N while pressing')
# Pulling one bottle up: what the bar and its tabs carry
E, S = 1500., 25.                                        # PETG across layers: stiffness MPa, stress to stay under MPa (printed flat bar bends along layers, 40 there)
M, _ = station((1, 1), (1, 1, 1, 1)); print(f'lifting the station by one bottle: {M*g:.0f} N; a hard 60 N tug also counted')
T = st.tenons(L, C)
def tabs(xs, width): return [t for t in T if abs(t[0]-xs) <= width]
for nm, xs, sp in (('big', L['big'][1], 30), ('small', L['small'][1], 24)):
    t = tabs(xs, sp); A = sum((w-4.6)*9+0*1 for _, w, *_ in t); per = 60/len(t)
    arm = 2.0; Z = [(w*9**2/6) for _, w, *_ in t]; s = per*arm/min(Z)
    print(f'   {nm}: {len(t)} tabs nearest, {per:.0f} N each, shear {per/min((w*9*.8) for _, w, *_ in t):.2f} MPa, bending {s:.2f} MPa')
print('ALL PASS' if not bad else f'{bad} FAILED')
