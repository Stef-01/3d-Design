"""The weight room under the station: the lid goes in, slides, carries the weight with no glue, and nothing drains into it."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import station as st, station2 as s2
from manifold3d import Manifold
D = s2.D; cr = s2.cradle(); lid, op, key, room = s2.weight_lid(), s2.weight_lid(True), s2.weight_key(), s2.weight_room(); bad = 0
def ok(c, t):
    global bad; bad += not c; print('PASS' if c else 'FAIL', t)
v = lambda m: (m ^ cr).volume()
ok(max(v(op.translate((0, 0, -z))) for z in (0, .5, 1, 1.6, 2, 3, 5, 8)) < .5, 'lid goes straight in past the lugs')
ok(max(v(op.translate((-x, 0, 0))) for x in np.arange(0, 12.1, 1)) < .5, 'lid slides 12 mm to lock')
d = lid.translate((0, 0, -.6)); ok(v(d) > 40, f'locked lid can not drop: 0.6 mm down it bites {v(d):.0f} mm3 of lug'); u = v(lid.translate((0, 0, .6))); ok(u > 1, f'and the stops hold it from going up: {u:.0f} mm3')
ok(v(key) < .5 and (key ^ lid).volume() < .5, 'the end piece fits behind it, so it can not slide back'); d = (key ^ lid.translate((1.0, 0, 0))).volume(); ok(d > 5, f'end piece blocks the way back: {d:.0f} mm3')
W = 1.81*9.81*3                                                      # three times the weight: picking it up briskly or setting it down hard
n = 10; F = W/n; s = 6*F*2.0/(10*1.6**2); ok(25/s >= 2, f'{n} lugs, {F:.1f} N each at 3x the weight: {s:.1f} MPa in the lug, {25/s:.0f}x margin, no glue counted')
b = 47.0; L = 37.0; m = W/5*L/8; s = 6*m/(b*2.8**2)*1.5; ok(25/s >= 2, f'lid bending between the lugs: {s:.1f} MPa, {25/s:.0f}x margin')
apex = room.bounding_box()[5]; ok(D['zb']-4.2-apex > 3, f'{D["zb"]-4.2-apex:.1f} mm of plastic between the top pockets and the room'); t = st.mk(st.Point(*D['jar']).buffer(20), D['jz']-60, D['jz']+1) ^ room; ok(D['jz']-t.bounding_box()[5] > 3, f'{D["jz"]-t.bounding_box()[5]:.1f} mm under the Kiehl\'s seat')
print('ALL PASS' if not bad else f'{bad} FAILED')
print('   room', round(room.volume()/1000), 'ml')
