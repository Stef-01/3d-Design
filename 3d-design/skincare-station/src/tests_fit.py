"""Slides every part in and out in the order of assembly, with the bottles as solid stand-ins. PASS = under 0.5 mm3 of plastic through plastic."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import station as st
from manifold3d import Manifold
from shapely.geometry import box
L, P = st.build(); C = st.C; bad = 0
def add(a): return Manifold.batch_boolean(list(a), st.m3.OpType.Add)
def big(i, press=0): return add(st.big_bottle(press)).translate((L['big'][i], 0, L['z_big']))
def small(i, press=0): return add(st.small_bottle(press)).translate((L['small'][i], C['y_small'], L['z_small']))
def slide(name, fixed, mov, d, reach, limit=.5, steps=None):
    global bad
    d = np.array(d, float); ts = np.r_[0, .3, .6, 1, 1.5, 2, 3, 4, 5, 6.5, np.arange(8, reach, 3)] if steps is None else steps; fixed = fixed if isinstance(fixed, list) else [fixed]; w = [(round(sum((f ^ mov.translate(tuple(d*t))).volume() for f in fixed), 2), t) for t in ts]
    m = max(w); ok = m[0] <= limit; bad += not ok
    print(('PASS' if ok else 'FAIL'), f'{name}: gap when home {min(f.min_gap(mov, 5) for f in fixed):.2f} mm' + ('' if ok else f', worst {m[0]} mm3 at {m[1]:.1f} mm out; catches at '+str([float(t) for v, t in w if v > limit][:12])))
cr = P['cradle']; la = st.latch(L)
home = cr
for i in range(2): slide(f'big bottle {i+1} lifts out', home, big(i).translate((0, 0, .02)), (0, 0, 1), 150)
for i in range(4): slide(f'small bottle {i+1} lifts out', home, small(i).translate((0, 0, .02)), (0, 0, 1), 130)
bots = [q.translate((0, 0, .02)) for q in [big(i) for i in range(2)]+[small(i) for i in range(4)]]; hook = add([st.mk(st.hook_plan(L, C, i).buffer(.05), L['deck0']-1, L['deck1']+1) for i in (0, 1)]); inn = st.outline(L, C).buffer(-C['wall']-.6)
hook = hook-st.mk(inn, 0, 200)
bar = P['deck']
slide('lock bar slides out, hook lifted, all six bottles in', [home]+bots, bar-hook, (0, -1, 0), 110); la = st.latch(L)
v = (cr ^ bar.translate((0, -1.0, 0))).volume(); print('latch bites when the bar is pulled 1 mm forward:', round(v, 1), 'mm3', 'PASS' if v > 3 else 'FAIL'); bad += v <= 3
tr = P['tray']; gr = P['grid']; slide('tray and grid lift out together, bar and bottles in place', [cr, bar]+bots, tr+gr, (0, 0, 1), 130); slide('grid lifts out of the tray', tr, gr, (0, 0, 1), 30)
cup = P['tubcup']; a, b = st.tub(); tb = (a+b).translate((*L['tub'], C['floor']+5.05))
slide('station lifts off the Vaseline cup (small click bead allowed)', cr, cup, (0, 0, -1), 40, limit=3)
print('   cup pulled sideways is blocked:', round((cr ^ cup.translate((1.2, 0, 0))).volume(), 1), 'mm3; pushed back:', round((cr ^ cup.translate((0, 1.2, 0))).volume(), 1), 'mm3')
slide('Vaseline tub lifts out', cup, tb, (0, 0, 1), 60)
# play: how far the locked bar can tip up or droop at its front edge
hk = st.mk(st.box(-1e3, -1e3, 1e3, 1e3), 0, 200); core = bar-hook
for sgn, w in ((1, 'up'), (-1, 'down')):
    best = 0
    for a in np.arange(.1, 5, .1):
        ok_ = False
        for yy in (12, 22, 30, 37):
            for dz in (-.25, -.1, 0, .1, .25):
                if ok_: continue
                m_ = core.translate((0, -yy, -L['deck0'])).rotate((-sgn*a, 0, 0)).translate((0, yy, L['deck0']+dz))
                ok_ = (cr ^ m_).volume() < .3
        if not ok_: break
        best = a
    print(f'play of the locked bar {w}: {best:.1f} degrees, about {np.radians(best)*55:.1f} mm at its front edge')
# held bottles: how far each can rise or be pulled forward before the bar stops it
def free(m, d, hi=40):
    for t in np.arange(0, hi, .1):
        if sum((f ^ m.translate(tuple(np.array(d)*t))).volume() for f in (cr, bar)) > .3: return round(float(t), 1)
    return None
for n, m in (('big', big(0)), ('small', small(1))): print(f'{n} bottle, bar in: rises {free(m, (0, 0, 1))} mm, forward {free(m, (0, -1, 0))}, sideways {free(m, (1, 0, 0))}, back {free(m, (0, 1, 0))}')
def gapto(m, r): return min(f.min_gap(m, r) for f in (cr, bar))
# pumps
for i in range(2): h = st.big_bottle(st.BIG['travel']); print(f'big pump {i+1} pressed: nearest plastic {gapto(h[2].translate((L["big"][i], 0, L["z_big"])), 60):.1f} mm')
h = st.small_bottle(st.SMALL['travel']); print(f'small pump pressed: nearest plastic {gapto(h[2].translate((L["small"][1], C["y_small"], L["z_small"])), 60):.1f} mm; nearest other pump head {small(2).min_gap(h[2].translate((L["small"][1], C["y_small"], L["z_small"])), 90):.1f} mm')
for n, B, z, y in (('big', st.BIG, L['z_big'], 0), ('small', st.SMALL, L['z_small'], C['y_small'])): print(f'{n} nozzle: {z+B["tip_z"]-B["travel"]-L["deck1"]:.0f} mm above the bar when pressed, drips {C["bar_front"]-(y-B["tip"]):.1f} mm in front of the bar and {(y-B["tip"])-(C["y_front"]+C["wall"]):.0f} mm behind the front lip')
import trimesh
g = tr.to_mesh(); full = st.mk(st.trough(L)[0], C['floor']+.2, C['big_floor']-.5)-tr; print('tray holds', round(full.volume()/1000), 'ml before it reaches the pocket drains')
# can the labels be read? rays from the eye to every letter, past the lip, grid, bar and bottles
T = trimesh.util.concatenate([st.tm(b) for b in bots+[bar, gr, cr]]); ray = trimesh.ray.ray_triangle.RayMeshIntersector(T)
for eye, nm in (((-1000, 40), 'eye level, 1 m away'), ((-900, 300), 'sitting, 0.9 m'), ((-600, 750), 'standing at the counter')):
    out = []
    for x0, x1, z0, z1, y, words in st.plates(L)[:1]:
        for w, x in words:
            g = st.text(w, x, (z0+z1)/2, C['cap']); q = np.array([p for p in np.array(np.meshgrid(np.arange(g.bounds[0], g.bounds[2], .7), np.arange(g.bounds[1], g.bounds[3], .7))).reshape(2, -1).T if g.contains(st.Point(p))])
            q = np.c_[q[:, 0], np.full(len(q), y-C['raise_']-.05), q[:, 1]]; d = np.array([140.0, *eye])-q; d /= np.linalg.norm(d, axis=1)[:, None]; out.append(f'{w} {100-100*np.mean(ray.intersects_any(q+d*.1, d)):.0f}%')
    print('visible lettering,', nm+':', ', '.join(out))
for n, tgt in (('a', cr), ('b', cup)): s_ = P['strip_'+n]; print(f'name strip {n}: overlap in place {(s_ ^ tgt).volume():.2f} mm3 (click bumps), gap {tgt.min_gap(s_, 3):.2f}; pulled 1 mm out {(s_.translate((0, -1, 0)) ^ tgt).volume():.2f} mm3')
print('ALL PASS' if not bad else f'{bad} FAILED')
