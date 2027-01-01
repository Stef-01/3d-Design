"""Do the parts go together? Moves the real solids through the insert-and-twist path and measures any overlap; draws the joint section."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from parts import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
out = sys.argv[1]; os.makedirs(out, exist_ok=True); res = {}
t = tier(); cr = crown(); lid = tank_lid(); top = top_lid(); dish = shower(); bk = basket(); bl = blank()
lo_top = t.trim_by_plane((0, 0, 1), H-45).translate((0, 0, -H)); cr_top = cr.trim_by_plane((0, 0, 1), H-45).translate((0, 0, -H)); up = t.trim_by_plane((0, 0, -1), -20); cu = cr.trim_by_plane((0, 0, -1), -20)
def ov(a, b): return round((a ^ b).volume(), 2)
def path(lower, upper, lock, name):
    r = {}
    r['locked, mm3'] = ov(lower, upper.rotate((0, 0, lock))); r['locked, lifted 0.4 mm (should be held)'] = ov(lower, upper.rotate((0, 0, lock)).translate((0, 0, .4)))
    r['drop in at +20 deg'] = max(ov(lower, upper.rotate((0, 0, lock+20)).translate((0, 0, z))) for z in (.0, .5, 4, 8, 12, 16, 20, 25))
    r['twist, mm3 at each step'] = [ov(lower, upper.rotate((0, 0, lock+a)).translate((0, 0, dz))) for a, dz in ((18, 0), (14, 0), (11, 0), (8, 0), (5, 0), (2, 0), (-1, 0))]
    res[name] = r
path(lo_top, up, 60, 'segment on segment'); path(lo_top, cu, 60, 'crown on segment'); path(cr_top, top, 60, 'cap on crown'); path(lid, up, LROT, 'segment on tank lid')
res['shower in crown'] = ov(cr, dish); res['basket in pocket'] = ov(t, pocket_frame(bk, 0)); res['blank in pocket'] = ov(t, pocket_frame(bl, 0))
tk = tank().translate((0, 0, -T['H']-T['lid'])); res['lid on tank'] = ov(tk, lid); res['hatch on tank'] = ov(tk, hatch()); res['hatch against lid'] = ov(lid, hatch())
print(json.dumps(res, indent=1)); json.dump(res, open(f'{out}/fit.json', 'w'), indent=1)
def sect(m, ang):     # vertical slice at an angle, r-z plane, with polar unroll not needed: plane through the axis
    s = m.rotate((0, 0, -ang)).rotate((-90, 0, 0)).slice(0.); return s.to_polygons()
fig, ax = plt.subplots(1, 3, figsize=(15, 7))
for a, (ang, ttl) in zip(ax, ((120., 'through a lug and its catch'), (90., 'between lugs'), (0., 'through a pocket'))):
    for m, col in ((lo_top if ang else t.translate((0, 0, -H)), '#8fa3b0'), (up.rotate((0, 0, 60)), '#d9822b')):
        for i, p in enumerate(sect(m, ang)):
            p = np.asarray(p); A = np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); a.fill(p[:, 0], p[:, 1]*-1 if False else p[:, 1], color=col if A > 0 else 'white', lw=0)
    a.set_title(ttl); a.set_aspect('equal'); a.set_xlim(72, 94) if ang else a.set_xlim(20, 170); a.set_ylim(-42, 12) if ang else a.set_ylim(-190, 25)
plt.tight_layout(); plt.savefig(f'{out}/joint_section.png', dpi=80)
