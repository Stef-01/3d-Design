"""Drains, sleeves, magnets, walls and clearances of the dune, worked out from the finished solids."""
import dune as D, station as st, station2 as s2, numpy as np, trimesh
from dune import *
P, T = D.parts(.9); b = P['body']; ok = True
def line(good, t): global ok; ok &= bool(good); print('PASS' if good else 'FAIL', t)
# 1. every pump seat runs out downhill: a 4 mm ball rolls down the worn hole and into the front hollow
for n, (dx, dy, ze) in D.DRAIN.items():
    (x, y), z, k = IT[n]; A = np.array([x, y, z+2.4]); E = np.array([x+dx, y+dy, ze]); w = E-A; L = np.linalg.norm(w); balls = add([Manifold.sphere(2.0, 16).translate(tuple(A+w*t)) for t in np.linspace(0, 1, 40)]); v = (balls ^ b).volume(); slope = (A[2]-E[2])/L*100
    line(v < .5 and slope > 1.5, f'{n}: water runs out through its hole, {slope:.0f}% downhill, blocked {v:.2f} mm3')
# 2. sleeves: air in the seat, reach for the finger pads, grip, stress; magnets hold more than the fingers grip
EP, MU = 2750., .25                                          # PLA
for n in IT:
    s = P['sleeve_'+n].translate((0, 0, .02)); v = (s ^ b).volume(); up = max((s.translate((0, 0, h)) ^ (b+add(T.values()))).volume() for h in (0, 2, 8, 20, 45)); line(v < .5 and up < .5, f'{n}: sleeve sits free in its seat and lifts out ({v:.2f}, {up:.2f} mm3)')
    if IT[n][2] == 'mist': continue
    t, nf = .95, 6; l = D.FING(D.SH[IT[n][2]] if n != 'Sunscreen' else 29.0)-5.25; k_ = EP*11*t**3/(4*l**3); r = []
    for off in (-.25, 0, .15): d = max(0, D.NIP-D.SG+off); r.append((round(nf*k_*d*MU, 1), round(3*EP*t*d/(2*l*l))))
    room_ = (1.5-t)+.2; hold = 2*4.6; line(r[1][0] < hold and r[2][1] < 15 and D.NIP-D.SG+.15 <= room_+.01, f'{n}: grip on a bottle 0.5 mm thinner, as assumed, 0.3 mm thicker: {[q[0] for q in r]} N, finger stress {[q[1] for q in r]} MPa before the corners, of about 31 across the layers; magnets keep the sleeve down with about {hold:.0f} N')
# 3. plastic over the steel and round the seats
for k in D.ROOMS:
    R = D.room(k)
    for n in IT: line((R ^ mk(D.outline(IT[n]), IT[n][1]-3.2, 99)).volume() < .1, f'room {k}: at least 3.2 mm of floor under the {n.lower()} seat')
    for c, r_, z, n in ((D.JAR[0], D.RJ, D.JAR[1], "Kiehl's"), (D.TUB[0], D.RT, D.TUB[1], 'Vaseline')): line((R ^ mk(Point(*c).buffer(r_+2), 0, 99)).volume() < .1, f'room {k}: 2 mm or more to the {n} seat')
    pk = add([D.pockets(IT[n][0], IT[n][1]+0) for n in IT if IT[n][2] != 'mist']); line((R ^ pk.translate((0, 0, -.8))).volume() < .1, f'room {k}: clear of the magnet pockets')
line(sum((D.room(a) ^ D.room(b_)).volume() for a, b_ in ((1, 2), (1, 3), (2, 3))) < .01, 'the three steel rooms stay apart'); m = D.lid(1, False)
for k in D.ROOMS:
    v = max((D.lid(k, True).translate((0, 0, -h)) ^ b).volume() for h in (0, 2, 6)); s = max((D.lid(k).translate((D.LS*f, 0, 0)) ^ b).volume() for f in (0, .5)); d = (D.lid(k).translate((0, 0, -2.5)) ^ b).volume(); line(v < 1 and s < 1 and d > 40, f'lid {k}: goes in ({v:.1f}), slides ({s:.1f}), then cannot drop out ({d:.0f} mm3 in the way), end piece overlap {(D.key(k) ^ b).volume():.1f}'); line((D.key(k) ^ b).volume() < .5, f'end piece {k} fits')
print('ALL', 'PASS' if ok else 'FAIL')
