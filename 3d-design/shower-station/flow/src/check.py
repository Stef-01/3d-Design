"""Quick checks that neither concept is a fantasy.  python check.py"""
from flow import *; import wave, line
g = 9.81
for nm, C in (('A wave', wave), ('B line', line)):
    Q = C.build(); A = U(list(Q.values())); print('==', nm, 'size', [round(b-a) for a, b in zip(A.bounding_box()[:3], A.bounding_box()[3:])], 'cm3', {k: round(m.volume()/1000) for k, m in Q.items()})
    v = lambda m, d=(0, 0, 0): round((m.translate(d) ^ A).volume(), 1)
    for n, k, x, y, z in [w[:5] for w in C.W]:
        b = U(list(bottle(k))); b = hull(b) if 0 else b; up = max(v(b, (x, y, z+t)) for t in np.arange(0, 60 if C is line else 150, 4)); fw = max(v(b, (x, y-t, z+(48 if C is line else 150))) for t in np.arange(0, 130, 8)); others = min([U(list(bottle(q[1]))).translate((q[2], q[3], q[4])).min_gap(b.translate((x, y, z)), 60) for q in C.W if q[0] != n])
        top = z+dict(big=168, med=185, small=147)[k]; col = mk(box(x-28, y-48, x+28, y+30), top+1, top+140); hit = col ^ A; room = (hit.bounding_box()[2]-top) if hit.volume() > .5 else 140
        print(f'  {n}: overlap {v(b, (x, y, z))}, lifts out {max(up, fw)}, gap to next bottle {others:.0f} mm, room above the pump for a hand {room:.0f} mm')
    for nn, m, (x, z), dy, dz in (('hair brush', U(list(hair_brush())), C.HOOK['hair'], C.HY['hair'], -68), ('body scrubber', U(list(body_brush())), C.HOOK['body'], C.HY['body'], 7)):
        d = settle(A, m, x, dy, z+dz); print(f'  {nn}: rests {d} mm above the drawn seat, lift needed to take it off', comes_off(A, m, x, dy, z+dz+d), 'mm')
    t = mitt(*C.MITT[0], **C.MITT[1]); lo, hi = t.bounds; c = mk(box(lo[0]+4, lo[1]+3, hi[0]-4, min(hi[1]-3, -2)), hi[2], hi[2]+225); print('  mitt', np.round(t.bounds, 0).tolist(), 'free path above it, blocked', round((c ^ A).volume()))
