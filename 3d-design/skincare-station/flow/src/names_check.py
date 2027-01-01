"""Names measured on the finished letters: centre against the item, level, gaps to neighbours, to edges, and what stands in front of them from straight ahead"""
import dune as D, numpy as np, sys, shapely
P, T = D.parts(.9); ok = 1; box_ = {}
for n, q in T.items():
    b = q.bounding_box(); want = D.word2d(n).bounds; ix = (D.IT[n][0] if n in D.IT else (D.JAR if n[0] == 'K' else D.TUB)[0])[0]; box_[n] = b; off = (b[0]+b[3])/2-ix; lost = (want[2]-want[0])-(b[3]-b[0]); k = len(q.decompose()); d = b[4]-b[1]
    g = abs(off) <= .5 and abs(lost) < .3; ok &= g; print('PASS' if g else 'FAIL', f'{n}: {b[3]-b[0]:.1f} wide, off centre {off:+.2f} mm, cut off {lost:.2f} mm, from z {b[2]:.1f} to {b[5]:.1f}, depth change over the word {d:.1f} mm, {k} pieces')
for row in (D.BACK, ("Kiehl's", 'Vaseline', 'Sunscreen')):
    e = [box_[n] for n in row]; print('gaps in the row', [round(float(b[0]-a[3]), 1) for a, b in zip(e[:-1], e[1:])], 'to the ends of the station', round(float(e[0][0]-D.base().bounds[0]), 1), round(float(D.base().bounds[2]-e[-1][3]), 1))
r = [(n, x-w, x+w, t) for n, x, w, t in ((k, it[0][0], D.SMALL['d']/2, 200) for k, it in D.IT.items() if k == 'Sunscreen')]+[("Kiehl's", D.JAR[0][0]-33, D.JAR[0][0]+33, D.JAR[1]+50), ('Vaseline', D.TUB[0][0]-28, D.TUB[0][0]+28, D.TUB[1]+42)]
for n in D.BACK:
    b = box_[n]; hid = [f for f, a, c, t in r if a < b[3] and c > b[0] and t > b[2]]; ok &= not hid; print('PASS' if not hid else 'FAIL', n, 'seen from straight in front, hidden by', hid or 'nothing')
print('NAMES', 'PASS' if ok else 'FAIL')
