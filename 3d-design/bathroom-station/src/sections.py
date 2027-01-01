"""Cuts through each unit, drawn flat, to look at joints, falls and clearances. sections.py OUT.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from shapes import *; import bath, things
U = {u: f() for u, f in bath.UNITS.items()}; a, b = U['teeth'][1], U['shave'][1]
cuts = [('teeth', a['paste'][0], 'toothpaste'), ('teeth', a['floss'][0]+8, 'floss and lifting bar'), ('teeth', a['mouth'][0], 'mouthwash'), ('shave', b['soap'][0], 'soap'), ('shave', b['blade'][0], 'straight razor'), ('shave', b['razor'][0], 'razor')]
f, axs = plt.subplots(2, 3, figsize=(21, 24)); col = dict(base='#C9D6DF', holder='#F0D9B5', tray='#8FB996', grid='#4F2C1D', axle='#B5651D', knob='#7A3E1D', click='#D98A3D', ink='k')
def draw(ax, m, x, c, z=1, al=1, lw=.4):
    s = m.rotate((0, 0, -90)).rotate((90, 0, 0))                              # x -> depth
    g = tm(m).section([1, 0, 0], [x, 0, 0])
    if g is None: return
    for e in g.discrete: ax.plot(e[:, 1], e[:, 2], c='k', lw=lw, zorder=z+1)
    P = None
    for e in g.discrete: q = Polygon(e[:, 1:3]).buffer(0); P = q if P is None else P.symmetric_difference(q)
    for q in (P.geoms if hasattr(P, 'geoms') else [P]):
        from matplotlib.path import Path; from matplotlib.patches import PathPatch
        rs = [q.exterior]+list(q.interiors); ax.add_patch(PathPatch(Path.make_compound_path(*[Path(np.array(r.coords)) for r in rs]), fc=c, ec='none', alpha=al, zorder=z))
for ax, (u, x, n) in zip(axs.flat, cuts):
    W, at, P = U[u]; ax.set_title(f'{u}: {n}, x={x:.1f}'); ax.set_aspect('equal')
    for k, m in P.items(): draw(ax, m, x, col.get(k, 'r'))
    for t, L in things.placed(u, at).items():
        for m, c in L: draw(ax, m, x, '#77AAFF', 0, .25, .2)
    ax.set_xlim(-97, 46); ax.set_ylim(-2, 190)
    if n in ('soap', 'mouthwash'): y = at['soap' if n == 'soap' else 'mouth'][1]-40; ax.plot([y, y], [160, 14], 'b--', lw=2, zorder=9); ax.text(y-3, 100, 'drops from a pump that reaches 40 mm', rotation=90, va='center', ha='right', fontsize=11, color='b')
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=60)
